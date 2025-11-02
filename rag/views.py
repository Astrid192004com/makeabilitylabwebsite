"""
API views for RAG system
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from .serializers import (
    SearchQuerySerializer, SearchResultSerializer,
    IndexStatusSerializer, DocumentEmbeddingSerializer
)
from .vector_store import get_default_vector_store
from .models import DocumentEmbedding


class RAGQueryView(APIView):
    """
    API endpoint for querying the RAG system
    
    POST /api/rag/query/
    {
        "query": "haptic feedback for blind users",
        "top_k": 5,
        "document_types": ["publication", "talk"]  // optional
    }
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        # Validate input
        serializer = SearchQuerySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        query = serializer.validated_data['query']
        top_k = serializer.validated_data.get('top_k', 5)
        document_types = serializer.validated_data.get('document_types', None)
        
        try:
            # Get vector store
            vector_store = get_default_vector_store()
            
            # Load index if not already loaded
            if vector_store.index is None:
                if not vector_store.load_index():
                    return Response(
                        {'error': 'Vector index not found. Please run indexing first.'},
                        status=status.HTTP_503_SERVICE_UNAVAILABLE
                    )
            
            # Perform search
            results = vector_store.search(query, top_k=top_k)
            
            # Filter by document types if specified
            if document_types:
                results = [
                    (doc, score) for doc, score in results
                    if doc.document_type in document_types
                ]
            
            # Format results
            formatted_results = []
            for rank, (doc, score) in enumerate(results, 1):
                formatted_results.append({
                    'document': DocumentEmbeddingSerializer(doc).data,
                    'similarity_score': score,
                    'rank': rank
                })
            
            return Response({
                'query': query,
                'total_results': len(formatted_results),
                'results': formatted_results
            })
            
        except Exception as e:
            return Response(
                {'error': f'Search failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RAGIndexStatusView(APIView):
    """
    API endpoint to check the status of the RAG index
    
    GET /api/rag/status/
    """
    permission_classes = [AllowAny]
    
    @method_decorator(cache_page(60 * 5))  # Cache for 5 minutes
    def get(self, request):
        try:
            vector_store = get_default_vector_store()
            
            # Try to load index
            vector_store.load_index()
            
            # Get stats
            stats = vector_store.get_stats()
            
            serializer = IndexStatusSerializer(stats)
            return Response(serializer.data)
            
        except Exception as e:
            return Response(
                {'error': f'Failed to get index status: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RAGIndexRebuildView(APIView):
    """
    API endpoint to trigger index rebuild
    
    POST /api/rag/rebuild/
    
    Note: This is a long-running operation and should ideally be run as a background task
    """
    permission_classes = [AllowAny]  # In production, restrict this to admin users
    
    def post(self, request):
        try:
            vector_store = get_default_vector_store()
            
            # Rebuild index
            vector_store.rebuild_index()
            
            # Get updated stats
            stats = vector_store.get_stats()
            
            return Response({
                'message': 'Index rebuilt successfully',
                'stats': IndexStatusSerializer(stats).data
            })
            
        except Exception as e:
            return Response(
                {'error': f'Index rebuild failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class RAGDocumentsView(APIView):
    """
    API endpoint to list all indexed documents
    
    GET /api/rag/documents/?document_type=publication&limit=10
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        # Get query parameters
        document_type = request.query_params.get('document_type', None)
        limit = int(request.query_params.get('limit', 100))
        
        # Query documents
        queryset = DocumentEmbedding.objects.all()
        
        if document_type:
            queryset = queryset.filter(document_type=document_type)
        
        queryset = queryset.order_by('-created_at')[:limit]
        
        # Serialize
        serializer = DocumentEmbeddingSerializer(queryset, many=True)
        
        return Response({
            'total': queryset.count(),
            'documents': serializer.data
        })

"""
Serializers for RAG API
"""
from rest_framework import serializers
from .models import DocumentEmbedding, VectorStoreMetadata


class DocumentEmbeddingSerializer(serializers.ModelSerializer):
    """Serializer for DocumentEmbedding model"""
    
    class Meta:
        model = DocumentEmbedding
        fields = [
            'id', 'document_type', 'title', 'content', 
            'embedding_model', 'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SearchResultSerializer(serializers.Serializer):
    """Serializer for search results"""
    document = DocumentEmbeddingSerializer()
    similarity_score = serializers.FloatField()
    rank = serializers.IntegerField()


class SearchQuerySerializer(serializers.Serializer):
    """Serializer for search query input"""
    query = serializers.CharField(required=True, help_text="Search query text")
    top_k = serializers.IntegerField(
        default=5, 
        min_value=1, 
        max_value=50,
        help_text="Number of results to return (1-50)"
    )
    document_types = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        help_text="Filter by document types (e.g., ['publication', 'talk'])"
    )


class VectorStoreMetadataSerializer(serializers.ModelSerializer):
    """Serializer for VectorStoreMetadata model"""
    
    class Meta:
        model = VectorStoreMetadata
        fields = [
            'index_name', 'total_documents', 'embedding_model',
            'embedding_dimension', 'last_indexed', 'index_path'
        ]
        read_only_fields = fields


class IndexStatusSerializer(serializers.Serializer):
    """Serializer for index status"""
    index_name = serializers.CharField()
    model_name = serializers.CharField()
    embedding_dimension = serializers.IntegerField()
    total_vectors = serializers.IntegerField()
    total_documents = serializers.IntegerField()
    index_exists = serializers.BooleanField()
    last_indexed = serializers.DateTimeField(allow_null=True)
    db_total_documents = serializers.IntegerField()

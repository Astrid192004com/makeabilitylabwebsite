"""
Tests for RAG system
"""
from django.test import TestCase
from django.contrib.contenttypes.models import ContentType
from unittest.mock import Mock, patch

from .models import DocumentEmbedding, VectorStoreMetadata
from .document_processors import BaseDocumentProcessor


class DocumentEmbeddingModelTest(TestCase):
    """Test DocumentEmbedding model"""
    
    def test_create_document_embedding(self):
        """Test creating a document embedding"""
        # Create a mock content type
        content_type = ContentType.objects.get_for_model(DocumentEmbedding)
        
        embedding = DocumentEmbedding.objects.create(
            content_type=content_type,
            object_id=1,
            document_type='publication',
            title='Test Publication',
            content='This is test content',
            metadata={'test': 'data'}
        )
        
        self.assertEqual(embedding.document_type, 'publication')
        self.assertEqual(embedding.title, 'Test Publication')
        self.assertEqual(embedding.metadata['test'], 'data')
    
    def test_unique_constraint(self):
        """Test that content_type + object_id is unique"""
        content_type = ContentType.objects.get_for_model(DocumentEmbedding)
        
        DocumentEmbedding.objects.create(
            content_type=content_type,
            object_id=1,
            document_type='publication',
            title='Test 1',
            content='Content 1'
        )
        
        # Creating another with same content_type and object_id should fail
        with self.assertRaises(Exception):
            DocumentEmbedding.objects.create(
                content_type=content_type,
                object_id=1,
                document_type='publication',
                title='Test 2',
                content='Content 2'
            )


class VectorStoreMetadataModelTest(TestCase):
    """Test VectorStoreMetadata model"""
    
    def test_create_metadata(self):
        """Test creating vector store metadata"""
        metadata = VectorStoreMetadata.objects.create(
            index_name='test_index',
            total_documents=100,
            embedding_model='all-MiniLM-L6-v2',
            embedding_dimension=384,
            index_path='/path/to/index'
        )
        
        self.assertEqual(metadata.index_name, 'test_index')
        self.assertEqual(metadata.total_documents, 100)
        self.assertEqual(metadata.embedding_dimension, 384)


class BaseDocumentProcessorTest(TestCase):
    """Test BaseDocumentProcessor"""
    
    def test_base_processor_abstract_methods(self):
        """Test that base processor requires implementation of abstract methods"""
        
        class MockModel:
            pass
        
        processor = BaseDocumentProcessor(MockModel)
        
        mock_obj = Mock()
        
        with self.assertRaises(NotImplementedError):
            processor.extract_text(mock_obj)
        
        with self.assertRaises(NotImplementedError):
            processor.extract_metadata(mock_obj)
        
        with self.assertRaises(NotImplementedError):
            processor.get_title(mock_obj)


class DocumentProcessorIntegrationTest(TestCase):
    """Integration tests for document processors"""
    
    @patch('rag.document_processors.Publication')
    def test_publication_processor(self, mock_publication_model):
        """Test publication processor"""
        from rag.document_processors import PublicationProcessor
        
        # Create mock publication
        mock_pub = Mock()
        mock_pub.id = 1
        mock_pub.title = 'Test Publication'
        mock_pub.book_title = 'Test Conference'
        mock_pub.date = '2025-01-01'
        mock_pub.pub_venue_type = 'Conference'
        mock_pub.peer_reviewed = True
        
        # Mock relationships
        mock_pub.authors.all.return_value = []
        mock_pub.keywords.all.return_value = []
        mock_pub.projects.all.return_value = []
        
        processor = PublicationProcessor(mock_publication_model)
        
        # Test title extraction
        title = processor.get_title(mock_pub)
        self.assertEqual(title, 'Test Publication')
        
        # Test text extraction
        text = processor.extract_text(mock_pub)
        self.assertIn('Test Publication', text)
        self.assertIn('Test Conference', text)
        
        # Test metadata extraction
        metadata = processor.extract_metadata(mock_pub)
        self.assertEqual(metadata['type'], 'publication')
        self.assertEqual(metadata['venue_type'], 'Conference')
        self.assertTrue(metadata['peer_reviewed'])


class VectorStoreManagerTest(TestCase):
    """Test VectorStoreManager"""
    
    @patch('rag.vector_store.faiss')
    @patch('rag.vector_store.SentenceTransformer')
    def test_create_index(self, mock_transformer, mock_faiss):
        """Test creating a new index"""
        from rag.vector_store import VectorStoreManager
        
        # Mock the transformer
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_transformer.return_value = mock_model
        
        # Mock FAISS
        mock_index = Mock()
        mock_faiss.IndexFlatL2.return_value = mock_index
        
        manager = VectorStoreManager()
        manager.create_index()
        
        self.assertIsNotNone(manager.index)
        self.assertEqual(len(manager.document_ids), 0)
        mock_faiss.IndexFlatL2.assert_called_once_with(384)


class RAGAPITest(TestCase):
    """Test RAG API endpoints"""
    
    def test_query_endpoint_validation(self):
        """Test query endpoint input validation"""
        from rest_framework.test import APIClient
        
        client = APIClient()
        
        # Test missing query
        response = client.post('/api/rag/query/', {})
        self.assertEqual(response.status_code, 400)
        
        # Test invalid top_k
        response = client.post('/api/rag/query/', {
            'query': 'test',
            'top_k': 100  # Max is 50
        })
        self.assertEqual(response.status_code, 400)
    
    def test_status_endpoint(self):
        """Test status endpoint"""
        from rest_framework.test import APIClient
        
        client = APIClient()
        response = client.get('/api/rag/status/')
        
        # Should return 200 or 500 depending on index state
        self.assertIn(response.status_code, [200, 500])

from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class DocumentEmbedding(models.Model):
    """
    Stores document embeddings for RAG system.
    Uses generic foreign key to link to any model (Publication, Talk, News, etc.)
    """
    # Generic foreign key to link to any content type
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    # Document metadata
    document_type = models.CharField(max_length=50, db_index=True)  # publication, talk, news, project, person
    title = models.TextField()
    content = models.TextField()  # The actual text content that was embedded
    
    # Embedding data
    embedding_model = models.CharField(max_length=100, default='all-MiniLM-L6-v2')
    embedding_dimension = models.IntegerField(default=384)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Metadata for search
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'rag_document_embedding'
        indexes = [
            models.Index(fields=['document_type', 'created_at']),
            models.Index(fields=['content_type', 'object_id']),
        ]
        unique_together = ['content_type', 'object_id']
    
    def __str__(self):
        return f"{self.document_type}: {self.title[:50]}"


class VectorStoreMetadata(models.Model):
    """
    Stores metadata about the vector store index
    """
    index_name = models.CharField(max_length=100, unique=True)
    total_documents = models.IntegerField(default=0)
    embedding_model = models.CharField(max_length=100)
    embedding_dimension = models.IntegerField()
    last_indexed = models.DateTimeField(auto_now=True)
    index_path = models.CharField(max_length=500)
    
    class Meta:
        db_table = 'rag_vector_store_metadata'
        verbose_name_plural = 'Vector Store Metadata'
    
    def __str__(self):
        return f"{self.index_name} ({self.total_documents} docs)"

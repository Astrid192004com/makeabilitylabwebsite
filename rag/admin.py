from django.contrib import admin
from .models import DocumentEmbedding, VectorStoreMetadata


@admin.register(DocumentEmbedding)
class DocumentEmbeddingAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_type', 'embedding_model', 'created_at', 'updated_at']
    list_filter = ['document_type', 'embedding_model', 'created_at']
    search_fields = ['title', 'content']
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('content_type')


@admin.register(VectorStoreMetadata)
class VectorStoreMetadataAdmin(admin.ModelAdmin):
    list_display = ['index_name', 'total_documents', 'embedding_model', 'last_indexed']
    readonly_fields = ['last_indexed']

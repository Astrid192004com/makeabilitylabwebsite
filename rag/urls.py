"""
URL configuration for RAG API
"""
from django.urls import path
from .views import (
    RAGQueryView, RAGIndexStatusView, 
    RAGIndexRebuildView, RAGDocumentsView
)

app_name = 'rag'

urlpatterns = [
    path('query/', RAGQueryView.as_view(), name='query'),
    path('status/', RAGIndexStatusView.as_view(), name='status'),
    path('rebuild/', RAGIndexRebuildView.as_view(), name='rebuild'),
    path('documents/', RAGDocumentsView.as_view(), name='documents'),
]

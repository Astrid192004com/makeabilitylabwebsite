"""
Vector store manager using FAISS for efficient similarity search
"""
import os
import pickle
import numpy as np
from typing import List, Dict, Any, Tuple
from pathlib import Path

try:
    import faiss
    from sentence_transformers import SentenceTransformer
except ImportError:
    faiss = None
    SentenceTransformer = None

from django.conf import settings
from .models import DocumentEmbedding, VectorStoreMetadata


class VectorStoreManager:
    """
    Manages FAISS vector store for document embeddings
    """
    
    def __init__(self, index_name: str = 'makeability_lab', 
                 model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the vector store manager
        
        Args:
            index_name: Name of the index
            model_name: Name of the sentence transformer model
        """
        if faiss is None or SentenceTransformer is None:
            raise ImportError(
                "Required packages not installed. "
                "Install with: pip install sentence-transformers faiss-cpu"
            )
        
        self.index_name = index_name
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.embedding_dimension = self.model.get_sentence_embedding_dimension()
        
        # Set up paths
        self.base_path = Path(settings.MEDIA_ROOT) / 'rag_indexes'
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.index_path = self.base_path / f'{index_name}.faiss'
        self.metadata_path = self.base_path / f'{index_name}_metadata.pkl'
        
        # Initialize index
        self.index = None
        self.document_ids = []  # Maps FAISS index positions to DocumentEmbedding IDs
        
    def create_index(self):
        """Create a new FAISS index"""
        # Using IndexFlatL2 for exact search (can be changed to IndexIVFFlat for faster approximate search)
        self.index = faiss.IndexFlatL2(self.embedding_dimension)
        self.document_ids = []
        print(f"Created new FAISS index with dimension {self.embedding_dimension}")
    
    def load_index(self) -> bool:
        """
        Load existing index from disk
        
        Returns:
            True if index was loaded successfully, False otherwise
        """
        if not self.index_path.exists() or not self.metadata_path.exists():
            print(f"Index files not found at {self.index_path}")
            return False
        
        try:
            # Load FAISS index
            self.index = faiss.read_index(str(self.index_path))
            
            # Load metadata
            with open(self.metadata_path, 'rb') as f:
                metadata = pickle.load(f)
                self.document_ids = metadata['document_ids']
            
            print(f"Loaded index with {self.index.ntotal} vectors")
            return True
        except Exception as e:
            print(f"Error loading index: {e}")
            return False
    
    def save_index(self):
        """Save index to disk"""
        if self.index is None:
            raise ValueError("No index to save")
        
        # Save FAISS index
        faiss.write_index(self.index, str(self.index_path))
        
        # Save metadata
        metadata = {
            'document_ids': self.document_ids,
            'model_name': self.model_name,
            'embedding_dimension': self.embedding_dimension,
        }
        with open(self.metadata_path, 'wb') as f:
            pickle.dump(metadata, f)
        
        # Update database metadata
        VectorStoreMetadata.objects.update_or_create(
            index_name=self.index_name,
            defaults={
                'total_documents': len(self.document_ids),
                'embedding_model': self.model_name,
                'embedding_dimension': self.embedding_dimension,
                'index_path': str(self.index_path),
            }
        )
        
        print(f"Saved index with {len(self.document_ids)} documents to {self.index_path}")
    
    def add_documents(self, documents: List[DocumentEmbedding]):
        """
        Add documents to the index
        
        Args:
            documents: List of DocumentEmbedding objects
        """
        if not documents:
            return
        
        if self.index is None:
            self.create_index()
        
        # Extract text content
        texts = [doc.content for doc in documents]
        
        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} documents...")
        embeddings = self.model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
        
        # Add to FAISS index
        self.index.add(embeddings.astype('float32'))
        
        # Store document IDs
        self.document_ids.extend([doc.id for doc in documents])
        
        print(f"Added {len(documents)} documents to index")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[DocumentEmbedding, float]]:
        """
        Search for similar documents
        
        Args:
            query: Search query text
            top_k: Number of results to return
            
        Returns:
            List of tuples (DocumentEmbedding, similarity_score)
        """
        if self.index is None or self.index.ntotal == 0:
            print("Index is empty or not loaded")
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # Search in FAISS
        distances, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Retrieve documents
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.document_ids):
                doc_id = self.document_ids[idx]
                try:
                    doc = DocumentEmbedding.objects.get(id=doc_id)
                    # Convert L2 distance to similarity score (inverse)
                    similarity = 1 / (1 + distance)
                    results.append((doc, float(similarity)))
                except DocumentEmbedding.DoesNotExist:
                    print(f"Document {doc_id} not found in database")
        
        return results
    
    def rebuild_index(self):
        """Rebuild the entire index from database"""
        print(f"Rebuilding index '{self.index_name}'...")
        
        # Create new index
        self.create_index()
        
        # Get all documents from database
        documents = DocumentEmbedding.objects.all()
        total = documents.count()
        
        if total == 0:
            print("No documents found in database")
            return
        
        print(f"Found {total} documents to index")
        
        # Process in batches
        batch_size = 100
        for i in range(0, total, batch_size):
            batch = list(documents[i:i + batch_size])
            self.add_documents(batch)
            print(f"Processed {min(i + batch_size, total)}/{total} documents")
        
        # Save index
        self.save_index()
        print("Index rebuild complete!")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the index"""
        stats = {
            'index_name': self.index_name,
            'model_name': self.model_name,
            'embedding_dimension': self.embedding_dimension,
            'total_vectors': self.index.ntotal if self.index else 0,
            'total_documents': len(self.document_ids),
            'index_exists': self.index_path.exists(),
        }
        
        # Get database stats
        try:
            db_metadata = VectorStoreMetadata.objects.get(index_name=self.index_name)
            stats['last_indexed'] = db_metadata.last_indexed
            stats['db_total_documents'] = db_metadata.total_documents
        except VectorStoreMetadata.DoesNotExist:
            stats['last_indexed'] = None
            stats['db_total_documents'] = 0
        
        return stats


def get_default_vector_store() -> VectorStoreManager:
    """Get the default vector store instance"""
    return VectorStoreManager()

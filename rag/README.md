# RAG System for Makeability Lab Website

A Retrieval-Augmented Generation (RAG) system that enables semantic search across publications, talks, news, projects, and people in the Makeability Lab website.

## Features

- **Semantic Search**: Search across all content types using natural language queries
- **Vector Embeddings**: Uses sentence-transformers for high-quality embeddings
- **Efficient Retrieval**: FAISS-powered vector similarity search
- **REST API**: Easy-to-use API endpoints for querying
- **Multiple Content Types**: Indexes publications, talks, news, projects, and people

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

The RAG system requires:
- `sentence-transformers` - For generating embeddings
- `faiss-cpu` - For vector similarity search
- `langchain` - For RAG orchestration
- `numpy` - For numerical operations

### 2. Add to Django Settings

Add `'rag'` to your `INSTALLED_APPS` in `settings.py`:

```python
INSTALLED_APPS = [
    # ... other apps
    'rag',
]
```

### 3. Update URL Configuration

Add RAG URLs to your main `urls.py`:

```python
from django.urls import path, include

urlpatterns = [
    # ... other patterns
    path('api/rag/', include('rag.urls')),
]
```

### 4. Run Migrations

```bash
python manage.py makemigrations rag
python manage.py migrate
```

### 5. Build the Index

Index all content and build the vector store:

```bash
python manage.py build_rag_index
```

Options:
- `--clear`: Clear existing embeddings before rebuilding
- `--models publication talk news`: Index only specific models
- `--skip-vector-build`: Only create embeddings, skip FAISS index

## Usage

### API Endpoints

#### 1. Query the RAG System

**POST** `/api/rag/query/`

Search for relevant documents using natural language:

```bash
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{
    "query": "haptic feedback for blind users",
    "top_k": 5,
    "document_types": ["publication", "talk"]
  }'
```

Response:
```json
{
  "query": "haptic feedback for blind users",
  "total_results": 5,
  "results": [
    {
      "document": {
        "id": 1,
        "document_type": "publication",
        "title": "Evaluating Angular Accuracy of Wrist-based Haptic...",
        "content": "...",
        "metadata": {
          "authors": ["Jonggi Hong", "Lee Stearns"],
          "date": "2016-05-01",
          "keywords": ["haptics", "accessibility"]
        }
      },
      "similarity_score": 0.87,
      "rank": 1
    }
  ]
}
```

#### 2. Check Index Status

**GET** `/api/rag/status/`

Get information about the current index:

```bash
curl http://localhost:8571/api/rag/status/
```

Response:
```json
{
  "index_name": "makeability_lab",
  "model_name": "all-MiniLM-L6-v2",
  "embedding_dimension": 384,
  "total_vectors": 150,
  "total_documents": 150,
  "index_exists": true,
  "last_indexed": "2025-11-02T10:30:00Z"
}
```

#### 3. Rebuild Index

**POST** `/api/rag/rebuild/`

Trigger a full index rebuild:

```bash
curl -X POST http://localhost:8571/api/rag/rebuild/
```

⚠️ **Note**: This is a long-running operation. In production, consider running this as a background task.

#### 4. List Indexed Documents

**GET** `/api/rag/documents/`

List all indexed documents:

```bash
curl "http://localhost:8571/api/rag/documents/?document_type=publication&limit=10"
```

### Python Usage

You can also use the RAG system directly in Python:

```python
from rag.vector_store import get_default_vector_store

# Get vector store
vector_store = get_default_vector_store()

# Load index
vector_store.load_index()

# Search
results = vector_store.search("accessibility research", top_k=5)

for doc, score in results:
    print(f"{doc.title} (score: {score:.2f})")
```

## Architecture

### Components

1. **Models** (`models.py`)
   - `DocumentEmbedding`: Stores document content and metadata
   - `VectorStoreMetadata`: Tracks index statistics

2. **Document Processors** (`document_processors.py`)
   - Extract and format content from different models
   - Processors for: Publication, Talk, News, Project, Person

3. **Vector Store** (`vector_store.py`)
   - Manages FAISS index
   - Generates embeddings using sentence-transformers
   - Handles search and retrieval

4. **API Views** (`views.py`)
   - REST endpoints for querying and management
   - Serializers for request/response formatting

5. **Management Commands** (`management/commands/`)
   - `build_rag_index`: Build/rebuild the index

### Data Flow

```
Content Models (Publication, Talk, etc.)
    ↓
Document Processors (extract text + metadata)
    ↓
DocumentEmbedding (store in database)
    ↓
Sentence Transformer (generate embeddings)
    ↓
FAISS Index (vector similarity search)
    ↓
API Endpoints (query interface)
```

## Configuration

### Embedding Model

The default embedding model is `all-MiniLM-L6-v2` (384 dimensions). To use a different model:

```python
from rag.vector_store import VectorStoreManager

vector_store = VectorStoreManager(
    index_name='makeability_lab',
    model_name='all-mpnet-base-v2'  # 768 dimensions, higher quality
)
```

### Storage Location

Vector indexes are stored in `MEDIA_ROOT/rag_indexes/`. Make sure this directory is writable.

## Maintenance

### Updating the Index

When content is added or modified, rebuild the index:

```bash
python manage.py build_rag_index
```

Or use the API:

```bash
curl -X POST http://localhost:8571/api/rag/rebuild/
```

### Monitoring

Check index status regularly:

```bash
curl http://localhost:8571/api/rag/status/
```

## Performance

- **Indexing**: ~100 documents/minute (depends on hardware)
- **Search**: <100ms for typical queries
- **Memory**: ~1MB per 1000 documents (with 384-dim embeddings)

## Troubleshooting

### "No module named 'sentence_transformers'"

Install dependencies:
```bash
pip install sentence-transformers faiss-cpu
```

### "Vector index not found"

Build the index:
```bash
python manage.py build_rag_index
```

### Slow search performance

Consider using approximate search with IVF index for large datasets (>10k documents).

## Future Enhancements

- [ ] Background task queue for index rebuilding
- [ ] Incremental index updates
- [ ] Multi-language support
- [ ] Query expansion and reranking
- [ ] Integration with LLM for answer generation
- [ ] Caching for frequent queries

## License

Same as the main Makeability Lab website project.

# RAG System Quick Start Guide

Get the RAG system up and running in 5 minutes!

## Prerequisites

- Django project is set up and running
- Python 3.6+ installed
- At least 2GB RAM available

## Quick Setup

### 1. Install Dependencies (1 minute)

```bash
pip install sentence-transformers faiss-cpu langchain langchain-community numpy
```

### 2. Configure Django (1 minute)

Add to `makeabilitylab/settings.py`:

```python
INSTALLED_APPS = [
    # ... existing apps
    'rag',
]
```

Add to `makeabilitylab/urls.py`:

```python
urlpatterns = [
    # ... existing patterns
    path('api/rag/', include('rag.urls')),
]
```

### 3. Run Migrations (30 seconds)

```bash
python manage.py makemigrations rag
python manage.py migrate
```

### 4. Build Index (2-5 minutes)

```bash
python manage.py build_rag_index
```

This will:
- Extract content from publications, talks, news, projects, and people
- Generate embeddings (first run downloads the model ~80MB)
- Build FAISS vector index

### 5. Test It! (30 seconds)

```bash
# Check status
curl http://localhost:8571/api/rag/status/

# Search for something
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "accessibility research", "top_k": 5}'
```

## Docker Setup

If using Docker:

```bash
# Enter container
docker exec -it makeabilitylabwebsite_website_1 bash

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations rag
python manage.py migrate

# Build index
python manage.py build_rag_index

# Exit
exit
```

## Example Queries

Try these example queries:

```bash
# Search for haptic research
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "haptic feedback for blind users", "top_k": 3}'

# Search only publications
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "machine learning", "top_k": 5, "document_types": ["publication"]}'

# Search for people
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "accessibility researcher", "document_types": ["person"]}'
```

## Python Usage

```python
from rag.vector_store import get_default_vector_store

# Load vector store
vs = get_default_vector_store()
vs.load_index()

# Search
results = vs.search("wearable devices", top_k=5)

for doc, score in results:
    print(f"{doc.title} (score: {score:.2f})")
```

## Common Commands

```bash
# Rebuild index
python manage.py build_rag_index --clear

# Index only specific models
python manage.py build_rag_index --models publication talk

# Check index status
curl http://localhost:8571/api/rag/status/

# List indexed documents
curl http://localhost:8571/api/rag/documents/?limit=10
```

## Troubleshooting

### "No module named 'sentence_transformers'"
```bash
pip install sentence-transformers faiss-cpu
```

### "Vector index not found"
```bash
python manage.py build_rag_index
```

### "Out of memory"
Close other applications or use a machine with more RAM. The embedding model needs ~500MB RAM.

## Next Steps

1. **Read the full documentation**: `rag/README.md`
2. **Integration guide**: `rag/INTEGRATION.md`
3. **Try examples**: `python rag/example_usage.py search`
4. **Build a frontend**: Create a search UI for your users

## API Endpoints Summary

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/rag/query/` | POST | Search for documents |
| `/api/rag/status/` | GET | Get index status |
| `/api/rag/rebuild/` | POST | Rebuild index |
| `/api/rag/documents/` | GET | List documents |

## Performance Tips

- First query is slower (loads model into memory)
- Subsequent queries are fast (<100ms)
- Index rebuild takes ~1-2 minutes per 100 documents
- Use `document_types` filter to narrow search

## Support

- Full docs: `rag/README.md`
- Examples: `rag/example_usage.py`
- Tests: `python manage.py test rag`

Happy searching! 🔍

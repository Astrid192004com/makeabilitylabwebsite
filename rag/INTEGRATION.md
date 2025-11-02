# RAG System Integration Guide

This guide explains how to integrate the RAG system into the Makeability Lab website.

## Step 1: Add to INSTALLED_APPS

Edit `/vercel/sandbox/makeabilitylab/settings.py` and add `'rag'` to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'website',
    'rag',  # Add this line
]
```

## Step 2: Update URL Configuration

Edit `/vercel/sandbox/makeabilitylab/urls.py` to include RAG URLs:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('website.urls')),  # Existing API
    path('api/rag/', include('rag.urls')),  # Add this line
    # ... other patterns
]
```

## Step 3: Run Migrations

Create and apply database migrations for the RAG models:

```bash
# If using Docker
docker exec -it makeabilitylabwebsite_website_1 bash
python manage.py makemigrations rag
python manage.py migrate

# If running locally
python manage.py makemigrations rag
python manage.py migrate
```

## Step 4: Install Dependencies

The dependencies are already added to `requirements.txt`. Install them:

```bash
# If using Docker
docker exec -it makeabilitylabwebsite_website_1 bash
pip install -r requirements.txt

# If running locally
pip install -r requirements.txt
```

## Step 5: Build the Initial Index

Index all existing content:

```bash
# If using Docker
docker exec -it makeabilitylabwebsite_website_1 bash
python manage.py build_rag_index

# If running locally
python manage.py build_rag_index
```

This will:
1. Extract content from all publications, talks, news, projects, and people
2. Generate embeddings using sentence-transformers
3. Build a FAISS vector index for fast similarity search

## Step 6: Test the API

Once the index is built, test the API endpoints:

### Test Query Endpoint

```bash
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "accessibility research", "top_k": 5}'
```

### Test Status Endpoint

```bash
curl http://localhost:8571/api/rag/status/
```

### Test Documents Endpoint

```bash
curl http://localhost:8571/api/rag/documents/?limit=10
```

## Step 7: Configure Permissions (Production)

For production, you should restrict access to certain endpoints. Edit `rag/views.py`:

```python
from rest_framework.permissions import IsAuthenticated, IsAdminUser

class RAGIndexRebuildView(APIView):
    permission_classes = [IsAdminUser]  # Only admins can rebuild
    # ...
```

## Step 8: Set Up Periodic Reindexing (Optional)

To keep the index up-to-date, set up a periodic task using cron or Celery:

### Using Cron

Add to crontab:
```bash
# Rebuild index daily at 2 AM
0 2 * * * cd /path/to/project && python manage.py build_rag_index
```

### Using Celery (if available)

```python
# In your celery tasks
from celery import shared_task
from django.core.management import call_command

@shared_task
def rebuild_rag_index():
    call_command('build_rag_index')
```

## Docker-Specific Instructions

### Update docker-compose.yml (if needed)

If you need to persist the RAG indexes across container restarts, add a volume:

```yaml
services:
  website:
    volumes:
      - ./db:/code/db
      - ./media:/code/media  # RAG indexes are stored here
```

### Build Index in Docker

```bash
# Start containers
docker-compose up -d

# Enter container
docker exec -it makeabilitylabwebsite_website_1 bash

# Build index
python manage.py build_rag_index

# Exit container
exit
```

## Troubleshooting

### Issue: "No module named 'sentence_transformers'"

**Solution**: Install dependencies
```bash
pip install sentence-transformers faiss-cpu
```

### Issue: "Vector index not found"

**Solution**: Build the index
```bash
python manage.py build_rag_index
```

### Issue: "Permission denied" when saving index

**Solution**: Ensure media directory is writable
```bash
chmod -R 755 media/
```

### Issue: Out of memory during indexing

**Solution**: Process in smaller batches or use a machine with more RAM. The default batch size is 100 documents.

## API Documentation

Once integrated, the RAG API will be available at:

- **Query**: `POST /api/rag/query/`
- **Status**: `GET /api/rag/status/`
- **Rebuild**: `POST /api/rag/rebuild/`
- **Documents**: `GET /api/rag/documents/`

See `rag/README.md` for detailed API documentation.

## Next Steps

1. **Frontend Integration**: Create a search interface in the website frontend
2. **LLM Integration**: Connect to an LLM (OpenAI, Anthropic, etc.) for answer generation
3. **Analytics**: Track search queries and popular topics
4. **Optimization**: Fine-tune the embedding model for better results

## Support

For issues or questions, refer to:
- `rag/README.md` - Main documentation
- `rag/example_usage.py` - Code examples
- GitHub issues for the main project

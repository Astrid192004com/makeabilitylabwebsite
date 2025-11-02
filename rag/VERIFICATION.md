# RAG System Verification Checklist

Use this checklist to verify that the RAG system is properly installed and working.

## Pre-Installation Checklist

- [ ] Python 3.6+ is installed
- [ ] Django project is running
- [ ] At least 2GB RAM available
- [ ] At least 500MB disk space available

## Installation Verification

### Step 1: Check Files

Verify all files are present:

```bash
ls -la /vercel/sandbox/rag/
```

Expected files:
- [ ] `__init__.py`
- [ ] `apps.py`
- [ ] `models.py`
- [ ] `admin.py`
- [ ] `views.py`
- [ ] `urls.py`
- [ ] `serializers.py`
- [ ] `document_processors.py`
- [ ] `vector_store.py`
- [ ] `tests.py`
- [ ] `example_usage.py`
- [ ] `management/commands/build_rag_index.py`
- [ ] `README.md`
- [ ] `QUICKSTART.md`
- [ ] `INTEGRATION.md`
- [ ] `ARCHITECTURE.md`

### Step 2: Check Dependencies

Verify dependencies in requirements.txt:

```bash
grep -A 5 "RAG System Dependencies" /vercel/sandbox/requirements.txt
```

Expected output:
```
# RAG System Dependencies
sentence-transformers==2.2.2
faiss-cpu==1.7.4
langchain==0.1.0
langchain-community==0.0.10
numpy==1.21.6
```

### Step 3: Install Dependencies

```bash
pip install sentence-transformers faiss-cpu langchain langchain-community numpy
```

Verify installation:
```bash
python -c "import sentence_transformers; print('✓ sentence-transformers')"
python -c "import faiss; print('✓ faiss')"
python -c "import langchain; print('✓ langchain')"
python -c "import numpy; print('✓ numpy')"
```

Expected output:
```
✓ sentence-transformers
✓ faiss
✓ langchain
✓ numpy
```

### Step 4: Django Integration

Check if 'rag' is in INSTALLED_APPS:

```bash
grep -A 20 "INSTALLED_APPS" /vercel/sandbox/makeabilitylab/settings.py | grep rag
```

If not found, add it:
```python
INSTALLED_APPS = [
    # ... other apps
    'rag',
]
```

### Step 5: Run Migrations

```bash
python manage.py makemigrations rag
python manage.py migrate
```

Expected output:
```
Migrations for 'rag':
  rag/migrations/0001_initial.py
    - Create model DocumentEmbedding
    - Create model VectorStoreMetadata
Operations to perform:
  Apply all migrations: rag
Running migrations:
  Applying rag.0001_initial... OK
```

Verify tables exist:
```bash
python manage.py dbshell
```

In SQLite shell:
```sql
.tables
-- Should see: rag_document_embedding, rag_vector_store_metadata
.quit
```

### Step 6: Test Imports

```bash
python manage.py shell
```

In Django shell:
```python
# Test model imports
from rag.models import DocumentEmbedding, VectorStoreMetadata
print("✓ Models imported")

# Test processor imports
from rag.document_processors import get_all_processors
processors = get_all_processors()
print(f"✓ Found {len(processors)} processors")

# Test vector store import
from rag.vector_store import get_default_vector_store
vs = get_default_vector_store()
print(f"✓ Vector store initialized: {vs.model_name}")

# Exit
exit()
```

Expected output:
```
✓ Models imported
✓ Found 5 processors
✓ Vector store initialized: all-MiniLM-L6-v2
```

### Step 7: Build Index

```bash
python manage.py build_rag_index
```

Expected output (example):
```
Starting RAG index build...

Processing Publication...
Found 50 Publication objects
  Completed Publication: 50 documents

Processing Talk...
Found 30 Talk objects
  Completed Talk: 30 documents

Processing News...
Found 20 News objects
  Completed News: 20 documents

Processing Project...
Found 15 Project objects
  Completed Project: 15 documents

Processing Person...
Found 25 Person objects
  Completed Person: 25 documents

Document processing complete: 140 created, 0 updated

Building FAISS vector index...
Generating embeddings for 140 documents...
Added 140 documents to index
Saved index with 140 documents to .../media/rag_indexes/makeability_lab.faiss

Index build complete!
Total vectors: 140
Model: all-MiniLM-L6-v2
Dimension: 384

RAG index build complete!
```

Verify index files exist:
```bash
ls -lh media/rag_indexes/
```

Expected files:
- [ ] `makeability_lab.faiss`
- [ ] `makeability_lab_metadata.pkl`

### Step 8: Test API Endpoints

Start the server (if not already running):
```bash
python manage.py runserver 8571
```

In another terminal, test endpoints:

#### Test Status Endpoint
```bash
curl http://localhost:8571/api/rag/status/
```

Expected response:
```json
{
  "index_name": "makeability_lab",
  "model_name": "all-MiniLM-L6-v2",
  "embedding_dimension": 384,
  "total_vectors": 140,
  "total_documents": 140,
  "index_exists": true,
  "last_indexed": "2025-11-02T18:45:00Z",
  "db_total_documents": 140
}
```

#### Test Query Endpoint
```bash
curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "accessibility research", "top_k": 3}'
```

Expected response:
```json
{
  "query": "accessibility research",
  "total_results": 3,
  "results": [
    {
      "document": {
        "id": 1,
        "document_type": "publication",
        "title": "...",
        "content": "...",
        "metadata": {...}
      },
      "similarity_score": 0.85,
      "rank": 1
    },
    ...
  ]
}
```

#### Test Documents Endpoint
```bash
curl http://localhost:8571/api/rag/documents/?limit=5
```

Expected response:
```json
{
  "total": 5,
  "documents": [
    {
      "id": 1,
      "document_type": "publication",
      "title": "...",
      ...
    },
    ...
  ]
}
```

### Step 9: Run Tests

```bash
python manage.py test rag
```

Expected output:
```
Creating test database...
...........
----------------------------------------------------------------------
Ran 11 tests in 2.345s

OK
Destroying test database...
```

### Step 10: Test Example Scripts

```bash
cd /vercel/sandbox/rag
python example_usage.py search
```

Expected output:
```
Loading vector store...
============================================================
Query: haptic feedback for blind users
============================================================

1. Evaluating Angular Accuracy of Wrist-based Haptic...
   Type: publication
   Score: 0.872
   Content preview: ...

2. HandSight: A Wearable System for...
   Type: project
   Score: 0.845
   Content preview: ...
...
```

## Verification Summary

### ✅ All Checks Passed

If all steps above completed successfully:

- [x] Files are present
- [x] Dependencies installed
- [x] Django integration complete
- [x] Migrations applied
- [x] Imports working
- [x] Index built successfully
- [x] API endpoints responding
- [x] Tests passing
- [x] Examples working

**Status: RAG System is fully operational! 🎉**

### ❌ Troubleshooting

If any step failed, check:

1. **Import Errors**
   ```bash
   pip install -r requirements.txt
   ```

2. **Migration Errors**
   ```bash
   python manage.py migrate --run-syncdb
   ```

3. **Index Build Errors**
   - Check available RAM (need ~500MB)
   - Check disk space (need ~500MB)
   - Check database has content to index

4. **API Errors**
   - Verify 'rag' in INSTALLED_APPS
   - Verify URLs are configured
   - Check server is running

5. **Search Returns No Results**
   - Rebuild index: `python manage.py build_rag_index --clear`
   - Check index files exist in media/rag_indexes/

## Performance Benchmarks

Run these to verify performance:

### Indexing Speed
```bash
time python manage.py build_rag_index --clear
```

Expected: ~1-2 minutes per 100 documents

### Query Speed
```bash
time curl -X POST http://localhost:8571/api/rag/query/ \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "top_k": 5}'
```

Expected: <100ms (after first query)

### Memory Usage
```bash
ps aux | grep python | grep manage.py
```

Expected: ~500MB RSS

## Next Steps

Once verification is complete:

1. **Production Setup**
   - Configure permissions
   - Set up monitoring
   - Schedule periodic reindexing

2. **Frontend Integration**
   - Create search UI
   - Display results
   - Add filters

3. **Optimization**
   - Fine-tune embedding model
   - Add caching
   - Implement query analytics

## Support

If you encounter issues:

1. Check logs: `tail -f media/debug.log`
2. Review documentation: `rag/README.md`
3. Try examples: `python rag/example_usage.py`
4. Run tests: `python manage.py test rag -v 2`

## Verification Complete

Date: _______________
Verified by: _______________
Status: ☐ Pass  ☐ Fail
Notes: _______________________________________________

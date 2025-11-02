# RAG System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     Makeability Lab Website                      │
│                         (Django Project)                         │
└─────────────────────────────────────────────────────────────────┘
                                 │
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        ▼
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│ Publications │        │    Talks     │        │     News     │
└──────────────┘        └──────────────┘        └──────────────┘
        │                        │                        │
        │                        │                        │
        ▼                        ▼                        ▼
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│   Projects   │        │    People    │        │   Keywords   │
└──────────────┘        └──────────────┘        └──────────────┘
                                 │
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
            ┌───────────────┐        ┌───────────────┐
            │   Document    │        │   RAG API     │
            │  Processors   │        │   Endpoints   │
            └───────────────┘        └───────────────┘
                    │                         │
                    │                         │
                    ▼                         │
            ┌───────────────┐                │
            │  Sentence     │                │
            │ Transformers  │                │
            │  (Embeddings) │                │
            └───────────────┘                │
                    │                         │
                    │                         │
                    ▼                         │
            ┌───────────────┐                │
            │ DocumentEmbedding              │
            │    (Database)  │◄──────────────┘
            └───────────────┘
                    │
                    │
                    ▼
            ┌───────────────┐
            │  FAISS Index  │
            │ (Vector Store)│
            └───────────────┘
                    │
                    │
                    ▼
            ┌───────────────┐
            │    Search     │
            │   Results     │
            └───────────────┘
```

## Component Details

### 1. Data Sources (Website Models)

```
Publication Model
├── title
├── authors (M2M)
├── abstract
├── keywords (M2M)
├── projects (M2M)
└── pdf_file

Talk Model
├── title
├── speakers (M2M)
├── venue
├── abstract
└── keywords (M2M)

News Model
├── title/headline
├── content
├── date
└── url

Project Model
├── name
├── about
├── keywords (M2M)
└── members (M2M)

Person Model
├── first_name
├── last_name
├── bio
├── position
└── email
```

### 2. Document Processors

```python
BaseDocumentProcessor
├── get_all_documents()
├── extract_text(obj)
├── extract_metadata(obj)
├── get_title(obj)
└── process_document(obj)

PublicationProcessor(BaseDocumentProcessor)
TalkProcessor(BaseDocumentProcessor)
NewsProcessor(BaseDocumentProcessor)
ProjectProcessor(BaseDocumentProcessor)
PersonProcessor(BaseDocumentProcessor)
```

**Flow:**
```
Model Object → Processor → Structured Document
                              ├── title
                              ├── content (text)
                              ├── metadata (dict)
                              ├── content_type
                              └── object_id
```

### 3. Embedding Generation

```
Text Content
    │
    ▼
Sentence Transformer (all-MiniLM-L6-v2)
    │
    ▼
384-dimensional Vector
    │
    ▼
DocumentEmbedding (Database)
```

**Model:** all-MiniLM-L6-v2
- **Dimensions:** 384
- **Size:** ~80MB
- **Speed:** ~50ms per query
- **Quality:** High (trained on 1B+ sentence pairs)

### 4. Vector Store (FAISS)

```
FAISS Index (IndexFlatL2)
├── Vectors: [n_docs × 384]
├── Document IDs: [n_docs]
└── Metadata: pickle file

Storage Location:
└── media/rag_indexes/
    ├── makeability_lab.faiss
    └── makeability_lab_metadata.pkl
```

**Index Type:** IndexFlatL2 (exact search)
- **Pros:** Perfect accuracy
- **Cons:** Linear time complexity O(n)
- **Alternative:** IndexIVFFlat for approximate search (faster, slightly less accurate)

### 5. API Layer

```
REST API Endpoints
│
├── POST /api/rag/query/
│   ├── Input: {query, top_k, document_types}
│   └── Output: {results: [{document, score, rank}]}
│
├── GET /api/rag/status/
│   └── Output: {index_name, total_docs, last_indexed}
│
├── POST /api/rag/rebuild/
│   └── Output: {message, stats}
│
└── GET /api/rag/documents/
    └── Output: {total, documents: [...]}
```

## Data Flow

### Indexing Flow

```
1. Management Command
   └─> python manage.py build_rag_index

2. Get All Documents
   └─> For each model (Publication, Talk, etc.)
       └─> processor.get_all_documents()

3. Process Documents
   └─> For each document
       ├─> extract_text()
       ├─> extract_metadata()
       └─> create DocumentEmbedding

4. Generate Embeddings
   └─> SentenceTransformer.encode(texts)
       └─> Returns: numpy array [n_docs × 384]

5. Build FAISS Index
   └─> index.add(embeddings)
       └─> Saves to: media/rag_indexes/

6. Update Metadata
   └─> VectorStoreMetadata.objects.update_or_create()
```

### Query Flow

```
1. User Query
   └─> POST /api/rag/query/
       └─> {"query": "haptic feedback"}

2. Load Index
   └─> VectorStoreManager.load_index()
       ├─> Load FAISS index
       └─> Load document IDs

3. Generate Query Embedding
   └─> SentenceTransformer.encode([query])
       └─> Returns: [1 × 384] vector

4. Similarity Search
   └─> FAISS.search(query_vector, top_k)
       └─> Returns: distances, indices

5. Retrieve Documents
   └─> For each index
       └─> DocumentEmbedding.objects.get(id=doc_id)

6. Format Results
   └─> Calculate similarity scores
       └─> Return ranked results
```

## Database Schema

```sql
-- DocumentEmbedding Table
CREATE TABLE rag_document_embedding (
    id INTEGER PRIMARY KEY,
    content_type_id INTEGER,
    object_id INTEGER,
    document_type VARCHAR(50),
    title TEXT,
    content TEXT,
    embedding_model VARCHAR(100),
    embedding_dimension INTEGER,
    metadata JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE(content_type_id, object_id)
);

-- VectorStoreMetadata Table
CREATE TABLE rag_vector_store_metadata (
    id INTEGER PRIMARY KEY,
    index_name VARCHAR(100) UNIQUE,
    total_documents INTEGER,
    embedding_model VARCHAR(100),
    embedding_dimension INTEGER,
    last_indexed TIMESTAMP,
    index_path VARCHAR(500)
);
```

## File Structure

```
rag/
├── models.py                    # Django models
│   ├── DocumentEmbedding
│   └── VectorStoreMetadata
│
├── document_processors.py       # Content extraction
│   ├── BaseDocumentProcessor
│   ├── PublicationProcessor
│   ├── TalkProcessor
│   ├── NewsProcessor
│   ├── ProjectProcessor
│   └── PersonProcessor
│
├── vector_store.py              # FAISS management
│   └── VectorStoreManager
│       ├── create_index()
│       ├── load_index()
│       ├── save_index()
│       ├── add_documents()
│       ├── search()
│       └── rebuild_index()
│
├── views.py                     # API endpoints
│   ├── RAGQueryView
│   ├── RAGIndexStatusView
│   ├── RAGIndexRebuildView
│   └── RAGDocumentsView
│
├── serializers.py               # API serialization
│   ├── DocumentEmbeddingSerializer
│   ├── SearchResultSerializer
│   ├── SearchQuerySerializer
│   └── IndexStatusSerializer
│
└── management/commands/
    └── build_rag_index.py       # Index building
```

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Typical Time |
|-----------|-----------|--------------|
| Index Build | O(n × d) | 1-2 min/100 docs |
| Query Embedding | O(d) | ~50ms |
| FAISS Search | O(n × d) | <50ms for 1000 docs |
| Total Query | O(n × d) | <100ms |

Where:
- n = number of documents
- d = embedding dimension (384)

### Space Complexity

| Component | Size |
|-----------|------|
| Model (cached) | ~80MB |
| Embedding per doc | ~1.5KB (384 × 4 bytes) |
| Metadata per doc | ~500 bytes |
| FAISS index | ~1KB per doc |

**Example:** 1000 documents ≈ 3MB total

## Scaling Considerations

### Current Setup (< 10k documents)
- **Index Type:** IndexFlatL2 (exact search)
- **Search Time:** <100ms
- **Memory:** <500MB

### Medium Scale (10k - 100k documents)
- **Index Type:** IndexIVFFlat (approximate)
- **Search Time:** <50ms
- **Memory:** <2GB
- **Trade-off:** 95-99% accuracy

### Large Scale (> 100k documents)
- **Index Type:** IndexIVFPQ (compressed)
- **Search Time:** <20ms
- **Memory:** <1GB
- **Trade-off:** 90-95% accuracy
- **Consider:** Distributed search (multiple shards)

## Security Considerations

1. **API Access Control**
   - Currently: AllowAny (development)
   - Production: Add authentication/authorization

2. **Index Rebuild**
   - Restrict to admin users only
   - Consider rate limiting

3. **Query Validation**
   - Input sanitization
   - Query length limits
   - Rate limiting

4. **Data Privacy**
   - Embeddings don't expose raw data
   - But metadata might contain sensitive info
   - Consider filtering in production

## Monitoring & Maintenance

### Metrics to Track
- Query latency
- Index size
- Query frequency
- Popular search terms
- Error rates

### Maintenance Tasks
- Rebuild index when content changes
- Monitor disk space
- Update embedding model periodically
- Clean up old embeddings

### Logging
```python
# Add to settings.py
LOGGING = {
    'loggers': {
        'rag': {
            'level': 'INFO',
            'handlers': ['file'],
        }
    }
}
```

## Future Architecture Improvements

1. **Async Processing**
   ```
   User Request → Queue → Background Worker → Index Update
   ```

2. **Caching Layer**
   ```
   Query → Cache Check → FAISS (if miss) → Cache Store
   ```

3. **LLM Integration**
   ```
   Query → RAG Retrieval → LLM Context → Generated Answer
   ```

4. **Multi-Index Support**
   ```
   Publications Index
   Talks Index        } → Merged Results
   Projects Index
   ```

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | Django | 2.1.15 |
| API | Django REST Framework | Latest |
| Embeddings | sentence-transformers | 2.2.2 |
| Vector DB | FAISS | 1.7.4 |
| Orchestration | LangChain | 0.1.0 |
| Numerical | NumPy | 1.21.6 |

## References

- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [Sentence Transformers](https://www.sbert.net/)
- [LangChain](https://python.langchain.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)

"""
Example usage of the RAG system

This script demonstrates how to use the RAG system programmatically.
"""

def example_search():
    """Example: Search for documents"""
    from rag.vector_store import get_default_vector_store
    
    print("Loading vector store...")
    vector_store = get_default_vector_store()
    
    # Load the index
    if not vector_store.load_index():
        print("Error: Index not found. Please run: python manage.py build_rag_index")
        return
    
    # Example queries
    queries = [
        "haptic feedback for blind users",
        "accessibility research",
        "wearable devices",
        "machine learning for health",
    ]
    
    for query in queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print('='*60)
        
        results = vector_store.search(query, top_k=3)
        
        if not results:
            print("No results found")
            continue
        
        for i, (doc, score) in enumerate(results, 1):
            print(f"\n{i}. {doc.title}")
            print(f"   Type: {doc.document_type}")
            print(f"   Score: {score:.3f}")
            print(f"   Content preview: {doc.content[:150]}...")


def example_index_stats():
    """Example: Get index statistics"""
    from rag.vector_store import get_default_vector_store
    
    print("Getting index statistics...")
    vector_store = get_default_vector_store()
    vector_store.load_index()
    
    stats = vector_store.get_stats()
    
    print("\nIndex Statistics:")
    print(f"  Index Name: {stats['index_name']}")
    print(f"  Model: {stats['model_name']}")
    print(f"  Embedding Dimension: {stats['embedding_dimension']}")
    print(f"  Total Vectors: {stats['total_vectors']}")
    print(f"  Total Documents: {stats['total_documents']}")
    print(f"  Index Exists: {stats['index_exists']}")
    print(f"  Last Indexed: {stats.get('last_indexed', 'N/A')}")


def example_process_documents():
    """Example: Process documents from a specific model"""
    from rag.document_processors import get_processor
    from rag.models import DocumentEmbedding
    
    print("Processing publications...")
    
    # Get processor for publications
    processor = get_processor('publication')
    
    # Get all publications
    publications = processor.get_all_documents()[:5]  # Just first 5 for demo
    
    print(f"Found {publications.count()} publications")
    
    for pub in publications:
        # Process document
        doc_data = processor.process_document(pub)
        
        print(f"\nTitle: {doc_data['title']}")
        print(f"Content length: {len(doc_data['content'])} chars")
        print(f"Metadata: {doc_data['metadata']}")


def example_api_query():
    """Example: Query using the API (requires requests library)"""
    import requests
    import json
    
    url = "http://localhost:8571/api/rag/query/"
    
    payload = {
        "query": "haptic feedback for accessibility",
        "top_k": 5,
        "document_types": ["publication", "talk"]
    }
    
    print(f"Sending query to {url}...")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        
        print(f"\nResults: {data['total_results']} documents found")
        
        for result in data['results']:
            doc = result['document']
            print(f"\n{result['rank']}. {doc['title']}")
            print(f"   Type: {doc['document_type']}")
            print(f"   Score: {result['similarity_score']:.3f}")
            
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    import sys
    
    examples = {
        'search': example_search,
        'stats': example_index_stats,
        'process': example_process_documents,
        'api': example_api_query,
    }
    
    if len(sys.argv) > 1 and sys.argv[1] in examples:
        examples[sys.argv[1]]()
    else:
        print("RAG System Examples")
        print("=" * 60)
        print("\nAvailable examples:")
        print("  python example_usage.py search   - Search for documents")
        print("  python example_usage.py stats    - Show index statistics")
        print("  python example_usage.py process  - Process documents")
        print("  python example_usage.py api      - Query via API")
        print("\nOr run all examples:")
        
        for name, func in examples.items():
            print(f"\n{'='*60}")
            print(f"Running: {name}")
            print('='*60)
            try:
                func()
            except Exception as e:
                print(f"Error: {e}")

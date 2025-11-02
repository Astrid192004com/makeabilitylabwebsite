"""
Management command to build/rebuild the RAG index
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from rag.models import DocumentEmbedding
from rag.document_processors import get_all_processors
from rag.vector_store import get_default_vector_store


class Command(BaseCommand):
    help = 'Build or rebuild the RAG vector index from website content'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing embeddings before rebuilding',
        )
        parser.add_argument(
            '--models',
            nargs='+',
            help='Specific models to index (publication, talk, news, project, person)',
        )
        parser.add_argument(
            '--skip-vector-build',
            action='store_true',
            help='Only create document embeddings, skip building FAISS index',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting RAG index build...'))
        
        # Clear existing embeddings if requested
        if options['clear']:
            self.stdout.write('Clearing existing embeddings...')
            DocumentEmbedding.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Cleared all embeddings'))
        
        # Get processors
        processors = get_all_processors()
        
        # Filter processors if specific models requested
        if options['models']:
            requested_models = [m.lower() for m in options['models']]
            processors = [
                p for p in processors 
                if p.model_class.__name__.lower() in requested_models
            ]
            self.stdout.write(f"Processing only: {', '.join(requested_models)}")
        
        # Process each model
        total_created = 0
        total_updated = 0
        
        for processor in processors:
            model_name = processor.model_class.__name__
            self.stdout.write(f'\nProcessing {model_name}...')
            
            documents = processor.get_all_documents()
            count = documents.count()
            self.stdout.write(f'Found {count} {model_name} objects')
            
            if count == 0:
                continue
            
            # Process each document
            for i, obj in enumerate(documents, 1):
                try:
                    # Process document
                    doc_data = processor.process_document(obj)
                    
                    # Create or update embedding record
                    embedding, created = DocumentEmbedding.objects.update_or_create(
                        content_type=doc_data['content_type'],
                        object_id=doc_data['object_id'],
                        defaults={
                            'document_type': model_name.lower(),
                            'title': doc_data['title'],
                            'content': doc_data['content'],
                            'metadata': doc_data['metadata'],
                        }
                    )
                    
                    if created:
                        total_created += 1
                    else:
                        total_updated += 1
                    
                    # Progress indicator
                    if i % 10 == 0:
                        self.stdout.write(f'  Processed {i}/{count}...', ending='\r')
                
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error processing {model_name} {obj.id}: {e}')
                    )
            
            self.stdout.write(
                self.style.SUCCESS(f'  Completed {model_name}: {count} documents')
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nDocument processing complete: '
                f'{total_created} created, {total_updated} updated'
            )
        )
        
        # Build FAISS index
        if not options['skip_vector_build']:
            self.stdout.write('\nBuilding FAISS vector index...')
            try:
                vector_store = get_default_vector_store()
                vector_store.rebuild_index()
                
                stats = vector_store.get_stats()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\nIndex build complete!\n'
                        f'Total vectors: {stats["total_vectors"]}\n'
                        f'Model: {stats["model_name"]}\n'
                        f'Dimension: {stats["embedding_dimension"]}'
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error building vector index: {e}')
                )
        else:
            self.stdout.write(
                self.style.WARNING('Skipped vector index build (--skip-vector-build)')
            )
        
        self.stdout.write(self.style.SUCCESS('\nRAG index build complete!'))

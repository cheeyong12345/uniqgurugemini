"""
Django management command to ingest data into vector store
Usage: python manage.py ingest_data
"""
from django.core.management.base import BaseCommand
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from scripts.ingest_data import DataIngestion


class Command(BaseCommand):
    help = 'Ingest documents into vector store for RAG'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path',
            type=str,
            help='Path to specific file or directory to ingest',
        )
        parser.add_argument(
            '--url',
            type=str,
            help='URL to ingest content from',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force recreate vector store (deletes existing data)',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data ingestion...'))

        try:
            ingestion = DataIngestion()

            # URL ingestion
            if options['url']:
                self.stdout.write(f'Loading content from URL: {options["url"]}')
                documents = ingestion.load_from_url(options['url'])

                if documents:
                    ingestion.create_vector_store(documents, force_recreate=options['force'])
                    ingestion.log_ingestion(options['url'], 'url', len(documents))
                    self.stdout.write(self.style.SUCCESS(
                        f'Successfully ingested {len(documents)} documents from URL'
                    ))
                else:
                    self.stdout.write(self.style.ERROR('Failed to load URL'))
                return

            # Specific path ingestion
            if options['path']:
                path = Path(options['path'])

                if path.is_file():
                    self.stdout.write(f'Loading file: {path}')
                    documents = ingestion.load_documents(str(path))
                elif path.is_dir():
                    self.stdout.write(f'Loading directory: {path}')
                    documents = ingestion.process_directory(str(path))
                else:
                    self.stdout.write(self.style.ERROR(f'Path not found: {path}'))
                    return

                if documents:
                    ingestion.create_vector_store(documents, force_recreate=options['force'])
                    ingestion.log_ingestion(str(path), 'document', len(documents))
                    self.stdout.write(self.style.SUCCESS(
                        f'Successfully ingested {len(documents)} documents'
                    ))
                else:
                    self.stdout.write(self.style.ERROR('No documents loaded'))
                return

            # Default: ingest from data folders
            self.stdout.write('Ingesting from data/documents/ and data/structured/')
            ingestion.ingest_from_documents_folder()
            ingestion.ingest_from_structured_folder()

            self.stdout.write(self.style.SUCCESS('Data ingestion completed!'))
            self.stdout.write(self.style.WARNING(
                '\nNext steps:\n'
                '1. Test the RAG engine: python manage.py test_rag\n'
                '2. Start the server: python manage.py runserver\n'
            ))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ingestion failed: {e}'))
            raise

"""
Django management command to test RAG engine interactively
Usage: python manage.py test_rag
"""
from django.core.management.base import BaseCommand
from src.rag_engine import get_rag_engine
from loguru import logger


class Command(BaseCommand):
    help = 'Test RAG engine with interactive queries'

    def add_arguments(self, parser):
        parser.add_argument(
            '--query',
            type=str,
            help='Single query to test (non-interactive mode)',
        )
        parser.add_argument(
            '--session-id',
            type=str,
            default='test_session',
            help='Session ID for conversation context',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Initializing RAG Engine...'))

        try:
            rag_engine = get_rag_engine()

            if not rag_engine.vector_store:
                self.stdout.write(self.style.ERROR(
                    'Vector store not initialized! Please run: python scripts/ingest_data.py'
                ))
                return

            self.stdout.write(self.style.SUCCESS('RAG Engine ready!'))
            self.stdout.write(f'LLM Provider: {rag_engine.llm.__class__.__name__}')
            self.stdout.write(f'Vector Store: {rag_engine.vector_store.__class__.__name__}')
            self.stdout.write('-' * 60)

            # Single query mode
            if options['query']:
                self._process_query(rag_engine, options['query'], options['session_id'])
                return

            # Interactive mode
            self.stdout.write(self.style.WARNING(
                'Interactive Mode - Type your questions (or "quit" to exit)\n'
            ))

            session_id = options['session_id']

            while True:
                try:
                    query = input('\nYou: ').strip()

                    if query.lower() in ['quit', 'exit', 'q']:
                        self.stdout.write(self.style.SUCCESS('\nGoodbye!'))
                        break

                    if not query:
                        continue

                    self._process_query(rag_engine, query, session_id)

                except KeyboardInterrupt:
                    self.stdout.write(self.style.SUCCESS('\n\nGoodbye!'))
                    break
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'Error: {e}'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to initialize RAG engine: {e}'))
            logger.error(f'RAG initialization error: {e}')

    def _process_query(self, rag_engine, query, session_id):
        """Process a single query"""
        self.stdout.write(self.style.WARNING(f'\nQuerying RAG engine...'))

        result = rag_engine.query(query, session_id=session_id)

        # Display results
        self.stdout.write('\n' + '=' * 60)
        self.stdout.write(self.style.SUCCESS('Bot Response:'))
        self.stdout.write(result['answer'])
        self.stdout.write('\n' + '-' * 60)
        self.stdout.write(f'Confidence: {result["confidence"]:.2f}')
        self.stdout.write(f'Should Escalate: {result["escalate"]}')

        if result.get('sources'):
            self.stdout.write(f'\nRelevant Sources ({len(result["sources"])}):')
            for i, source in enumerate(result['sources'][:2], 1):
                self.stdout.write(f'\n  [{i}] {source[:150]}...')

        self.stdout.write('=' * 60)

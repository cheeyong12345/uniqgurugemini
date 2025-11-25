"""
REST API Views for Chatbot
Provides JSON API endpoints for Next.js frontend
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from src.rag_engine import get_rag_engine
from src.database import SessionLocal, save_conversation, get_or_create_session, get_conversation_history
from src.i18n import validate_language, SUPPORTED_LANGUAGES
from loguru import logger
from config import settings


@api_view(['POST'])
@permission_classes([AllowAny])
def chat_api(request):
    """
    API endpoint for chat messages

    POST /api/chat/
    Body: {
        "message": "User's question",
        "session_id": "optional_session_id",
        "language": "en" | "ms" | "zh"  (optional, defaults to "en")
    }

    Returns: {
        "response": "Bot's answer",
        "confidence": 0.85,
        "escalate": false,
        "session_id": "abc123",
        "language": "en",
        "sources": ["preview of sources..."]
    }
    """
    try:
        # Get request data
        message = request.data.get('message', '').strip()
        session_id = request.data.get('session_id', 'web_default')
        language = validate_language(request.data.get('language', 'en'))

        if not message:
            return Response(
                {'error': 'Message is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        logger.info(f"API chat request: session={session_id}, language={language}, message={message[:50]}...")

        # Get RAG engine and query with language support
        rag_engine = get_rag_engine()
        result = rag_engine.query(message, session_id=session_id, language=language)

        # Save to database
        db = SessionLocal()
        try:
            session = get_or_create_session(db, session_id)
            save_conversation(
                db,
                session_id,
                message,
                result['answer'],
                result.get('confidence')
            )
        finally:
            db.close()

        # Return JSON response
        return Response({
            'response': result['answer'],
            'confidence': result.get('confidence', 0.0),
            'escalate': result.get('escalate', False),
            'session_id': session_id,
            'language': language,
            'sources': result.get('sources', [])
        })

    except Exception as e:
        logger.error(f"Error in chat API: {str(e)}")
        return Response(
            {'error': 'Internal server error', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check_api(request):
    """
    Health check endpoint

    GET /api/health/

    Returns: {
        "status": "healthy",
        "vector_store": "loaded",
        "llm_provider": "ollama",
        "llm_model": "qwen2.5:1.5b",
        "version": "1.0.0"
    }
    """
    try:
        rag_engine = get_rag_engine()
        vector_status = "loaded" if rag_engine.retriever else "not_loaded"

        return Response({
            'status': 'healthy',
            'vector_store': vector_status,
            'llm_provider': settings.llm_provider,
            'llm_model': getattr(settings, f'{settings.llm_provider}_model', 'unknown'),
            'embedding_model': settings.embedding_model,
            'version': '1.0.0'
        })
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return Response(
            {'status': 'unhealthy', 'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def chat_history_api(request, session_id):
    """
    Get chat history for a session

    GET /api/chat/history/<session_id>/

    Returns: {
        "session_id": "abc123",
        "conversations": [
            {
                "id": 1,
                "user_message": "Hello",
                "bot_response": "Hi there!",
                "confidence": 0.85,
                "created_at": "2024-01-01T12:00:00"
            }
        ]
    }
    """
    db = SessionLocal()
    try:
        conversations = get_conversation_history(db, session_id, limit=50)

        return Response({
            'session_id': session_id,
            'conversations': [
                {
                    'id': conv.id,
                    'user_message': conv.user_message,
                    'bot_response': conv.bot_response,
                    'confidence': conv.confidence_score,
                    'created_at': conv.created_at.isoformat() if conv.created_at else None
                }
                for conv in conversations
            ]
        })
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        return Response(
            {'error': 'Failed to fetch chat history'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    finally:
        db.close()


@api_view(['GET'])
@permission_classes([AllowAny])
def languages_api(request):
    """
    Get supported languages

    GET /api/languages/

    Returns: {
        "supported_languages": ["en", "ms", "zh"],
        "default_language": "en"
    }
    """
    from src.i18n import LANGUAGE_NAMES, DEFAULT_LANGUAGE

    return Response({
        'supported_languages': SUPPORTED_LANGUAGES,
        'default_language': DEFAULT_LANGUAGE,
        'language_names': LANGUAGE_NAMES
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def api_info(request):
    """
    API information endpoint

    GET /api/

    Returns information about available endpoints
    """
    return Response({
        'name': 'Chatbot API',
        'version': '1.0.0',
        'endpoints': {
            '/api/': 'This information page',
            '/api/health/': 'Health check',
            '/api/chat/': 'POST - Send chat message',
            '/api/chat/history/<session_id>/': 'GET - Chat history',
            '/api/languages/': 'GET - Supported languages',
        },
        'documentation': '/docs/'
    })

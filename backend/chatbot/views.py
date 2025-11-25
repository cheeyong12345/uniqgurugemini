"""
Django views for WhatsApp webhook handling and web chat interface
"""
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from twilio.twiml.messaging_response import MessagingResponse
from twilio.request_validator import RequestValidator
from loguru import logger
import json

from config import settings
from src.rag_engine import get_rag_engine
from src.database import (
    SessionLocal,
    save_conversation,
    get_or_create_session,
    update_session_history,
    create_escalation
)


def validate_twilio_request(request):
    """Validate that request is from Twilio"""
    validator = RequestValidator(settings.twilio_auth_token)
    url = request.build_absolute_uri()
    signature = request.META.get('HTTP_X_TWILIO_SIGNATURE', '')
    post_data = request.POST.dict()

    return validator.validate(url, post_data, signature)


@csrf_exempt
@require_http_methods(["POST"])
def whatsapp_webhook(request):
    """
    Handle incoming WhatsApp messages from Twilio

    This endpoint receives POST requests from Twilio when users send WhatsApp messages
    """
    # Validate Twilio request (optional but recommended for production)
    # if not settings.debug and not validate_twilio_request(request):
    #     logger.warning("Invalid Twilio request signature")
    #     return HttpResponse("Forbidden", status=403)

    # Extract message data from Twilio request
    user_phone = request.POST.get('From', '').replace('whatsapp:', '')
    user_message = request.POST.get('Body', '').strip()
    message_sid = request.POST.get('MessageSid', '')

    logger.info(f"Received message from {user_phone}: {user_message}")

    if not user_message:
        return HttpResponse("No message received", status=400)

    # Create Twilio response
    twilio_response = MessagingResponse()

    try:
        # Get database session
        db = SessionLocal()

        # Get or create user session
        user_session = get_or_create_session(db, user_phone)
        session_id = user_session.session_id

        # Get RAG engine
        rag_engine = get_rag_engine()

        # Query RAG system
        result = rag_engine.query(user_message, session_id=session_id)

        answer = result['answer']
        confidence = result['confidence']
        should_escalate = result['escalate']

        logger.info(f"RAG response - Confidence: {confidence:.2f}, Escalate: {should_escalate}")

        # Save conversation to database
        save_conversation(
            db=db,
            user_phone=user_phone,
            user_message=user_message,
            bot_response=answer,
            confidence_score=confidence,
            retrieved_context=str(result.get('sources', []))[:500]
        )

        # Update session history
        update_session_history(db, session_id, user_message, answer)

        # Create escalation if needed
        if should_escalate:
            create_escalation(
                db=db,
                user_phone=user_phone,
                session_id=session_id,
                reason="Low confidence or no relevant information",
                last_user_message=user_message
            )
            logger.info(f"Created escalation for user {user_phone}")

        # Send response via WhatsApp
        twilio_response.message(answer)

        # Close database session
        db.close()

        logger.info(f"Sent response to {user_phone}")

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        twilio_response.message(
            "I apologize, but I'm experiencing technical difficulties. "
            "Please try again or contact our support team."
        )

    # Return TwiML response
    return HttpResponse(str(twilio_response), content_type='text/xml')


@api_view(['GET'])
def health_check(request):
    """Health check endpoint"""
    try:
        rag_engine = get_rag_engine()
        vector_store_ready = rag_engine.vector_store is not None

        return Response({
            "status": "healthy",
            "vector_store_ready": vector_store_ready,
            "llm_provider": settings.llm_provider,
            "embedding_provider": settings.embedding_provider
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return Response({
            "status": "unhealthy",
            "error": str(e)
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)


@api_view(['POST'])
def test_query(request):
    """Test endpoint for RAG queries (for testing without WhatsApp)"""
    question = request.data.get('question', '')

    if not question:
        return Response(
            {"error": "No question provided"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        rag_engine = get_rag_engine()
        result = rag_engine.query(question)

        return Response({
            "question": question,
            "answer": result['answer'],
            "confidence": result['confidence'],
            "should_escalate": result['escalate'],
            "sources": result.get('sources', [])
        })
    except Exception as e:
        logger.error(f"Error in test query: {e}")
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@csrf_exempt
@require_http_methods(["GET"])
def twilio_status_callback(request):
    """Handle Twilio status callbacks (optional)"""
    message_sid = request.GET.get('MessageSid', '')
    message_status = request.GET.get('MessageStatus', '')

    logger.info(f"Message {message_sid} status: {message_status}")

    return HttpResponse("OK", status=200)


# Web Chat Interface Views

def web_chat_interface(request):
    """Render the web chat interface"""
    try:
        rag_engine = get_rag_engine()
        vector_status = "Ready" if rag_engine.vector_store else "Not Initialized"
    except Exception as e:
        vector_status = f"Error: {str(e)}"

    context = {
        'llm_provider': settings.llm_provider.upper(),
        'vector_status': vector_status
    }

    return render(request, 'chat.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def web_chat_message(request):
    """Handle web chat messages (AJAX endpoint)"""
    try:
        # Parse JSON body
        body = json.loads(request.body)
        user_message = body.get('message', '').strip()
        session_id = body.get('session_id', 'web_default')

        if not user_message:
            return JsonResponse({
                'error': 'No message provided'
            }, status=400)

        logger.info(f"Web chat message from {session_id}: {user_message}")

        # Get database session
        db = SessionLocal()

        # Get or create user session (use session_id as user_phone for web)
        user_session = get_or_create_session(db, session_id)

        # Get RAG engine
        rag_engine = get_rag_engine()

        # Query RAG system
        result = rag_engine.query(user_message, session_id=session_id)

        answer = result['answer']
        confidence = result['confidence']
        should_escalate = result['escalate']

        logger.info(f"RAG response - Confidence: {confidence:.2f}, Escalate: {should_escalate}")

        # Save conversation to database
        save_conversation(
            db=db,
            user_phone=session_id,
            user_message=user_message,
            bot_response=answer,
            confidence_score=confidence,
            retrieved_context=str(result.get('sources', []))[:500]
        )

        # Update session history
        update_session_history(db, user_session.session_id, user_message, answer)

        # Create escalation if needed
        if should_escalate:
            create_escalation(
                db=db,
                user_phone=session_id,
                session_id=user_session.session_id,
                reason="Low confidence or no relevant information",
                last_user_message=user_message
            )

        # Close database session
        db.close()

        # Return response
        return JsonResponse({
            'response': answer,
            'confidence': confidence,
            'escalate': should_escalate,
            'sources': result.get('sources', [])
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        logger.error(f"Error in web chat: {e}")
        return JsonResponse({
            'error': 'Internal server error',
            'response': 'I apologize, but I encountered an error. Please try again.',
            'confidence': 0.0,
            'escalate': True
        }, status=500)

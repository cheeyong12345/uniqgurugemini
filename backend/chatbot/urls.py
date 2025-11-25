"""
URL configuration for chatbot app
"""
from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    # Web Chat Interface (Browser-based testing)
    path('', views.web_chat_interface, name='web_chat'),
    path('chat/', views.web_chat_message, name='web_chat_message'),

    # WhatsApp webhook endpoint (Twilio will POST here)
    path('whatsapp/', views.whatsapp_webhook, name='whatsapp_webhook'),

    # Status callback endpoint
    path('status/', views.twilio_status_callback, name='status_callback'),

    # Health check endpoint
    path('health/', views.health_check, name='health_check'),

    # Test query endpoint (for testing RAG without WhatsApp)
    path('test/', views.test_query, name='test_query'),
]

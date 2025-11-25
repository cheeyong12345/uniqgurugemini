"""
API URL Configuration for Chatbot
Routes for REST API endpoints
"""
from django.urls import path
from . import api_views

app_name = 'api'

urlpatterns = [
    # Main API info
    path('', api_views.api_info, name='api_info'),

    # Chat endpoints
    path('chat/', api_views.chat_api, name='chat_api'),
    path('chat/history/<str:session_id>/', api_views.chat_history_api, name='chat_history_api'),

    # Health check
    path('health/', api_views.health_check_api, name='health_api'),

    # Languages
    path('languages/', api_views.languages_api, name='languages_api'),
]

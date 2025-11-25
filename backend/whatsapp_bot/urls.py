"""
URL configuration for WhatsApp Customer Service Bot project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('chatbot.api_urls')),  # REST API endpoints for Next.js
    path('', include('chatbot.urls')),  # Web chat interface at root (still works)
    path('webhook/', include('chatbot.urls')),  # WhatsApp webhook endpoints (backward compatible)
]

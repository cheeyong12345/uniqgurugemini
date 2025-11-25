"""
Tests for WhatsApp chatbot
"""
from django.test import TestCase, Client
from unittest.mock import patch, MagicMock
import json


class WhatsAppWebhookTest(TestCase):
    """Test WhatsApp webhook functionality"""

    def setUp(self):
        self.client = Client()

    @patch('chatbot.views.get_rag_engine')
    @patch('chatbot.views.SessionLocal')
    def test_whatsapp_webhook_success(self, mock_session, mock_rag):
        """Test successful WhatsApp message processing"""
        # Mock RAG engine response
        mock_rag_instance = MagicMock()
        mock_rag_instance.query.return_value = {
            'answer': 'We are open Monday to Friday 9 AM - 6 PM',
            'confidence': 0.85,
            'escalate': False,
            'sources': []
        }
        mock_rag.return_value = mock_rag_instance

        # Mock database session
        mock_db = MagicMock()
        mock_session.return_value = mock_db

        # Simulate Twilio webhook POST
        response = self.client.post('/webhook/whatsapp/', {
            'From': 'whatsapp:+1234567890',
            'Body': 'What are your business hours?',
            'MessageSid': 'SM1234567890'
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn('text/xml', response['Content-Type'])

    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/webhook/health/')
        self.assertEqual(response.status_code, 200)

        data = json.loads(response.content)
        self.assertIn('status', data)

    @patch('chatbot.views.get_rag_engine')
    def test_test_query_endpoint(self, mock_rag):
        """Test the test query endpoint"""
        mock_rag_instance = MagicMock()
        mock_rag_instance.query.return_value = {
            'answer': 'Test answer',
            'confidence': 0.9,
            'escalate': False,
            'sources': []
        }
        mock_rag.return_value = mock_rag_instance

        response = self.client.post(
            '/webhook/test/',
            {'question': 'What is your return policy?'},
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertIn('answer', data)
        self.assertIn('confidence', data)

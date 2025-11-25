# Uniqguru AI Assistant with Gemini 2.0

**Version:** 2.0.0
**Date:** November 25, 2025

A multilingual AI chatbot powered by Google Gemini 2.0 Flash Lite with language selector and RAG (Retrieval-Augmented Generation).

## 🎯 Key Features

✅ **Google Gemini 2.0 Flash Lite** - Fast, accurate AI responses
✅ **3-Language Support** - English, Bahasa Melayu, 中文 with selector
✅ **Concise Responses** - Maximum 2 sentences per reply
✅ **Language-Aware UI** - Complete translations for all interface elements
✅ **RAG-Powered** - Context-aware responses from knowledge base
✅ **Modern Stack** - Next.js frontend + Django REST API backend
✅ **Uniqguru Branding** - Red theme with official logo
✅ **Deepgram Ready** - Pre-configured for future voice features (STT/TTS)

---

## 📁 Project Structure

```
uniqgurugemini/
├── backend/           # Django REST API
│   ├── chatbot/      # Main chatbot app with API views
│   ├── src/          # RAG engine & i18n system
│   │   ├── rag_engine.py    # Gemini integration
│   │   ├── i18n.py          # 3-language translations
│   │   └── database.py      # Session management
│   ├── data/         # Knowledge base documents
│   ├── config/       # Settings (Gemini API key)
│   ├── requirements.txt
│   └── manage.py
├── frontend/          # Next.js UI
│   ├── app/          # Next.js pages
│   ├── components/   # ChatInterface with language selector
│   ├── lib/          # API client
│   ├── public/       # Uniqguru logo
│   └── package.json
└── README.md         # This file
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Google Gemini API key (already configured)
- Deepgram API key (already configured for future use)

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# .env is already configured with:
# - Gemini 2.0 Flash Lite (LLM)
# - Deepgram API keys (for future voice features)
# - Multilingual embeddings

# 5. Add language column to database
python3 -c "import sqlite3; conn = sqlite3.connect('db.sqlite3'); conn.execute('CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, user_phone TEXT, session_id TEXT, conversation_history TEXT, preferred_language TEXT DEFAULT \"en\", is_active BOOLEAN, started_at TIMESTAMP, last_activity_at TIMESTAMP, ended_at TIMESTAMP)'); conn.commit(); conn.close()"

# 6. Run migrations
python manage.py migrate

# 7. Ingest knowledge base
python manage.py ingest_data

# 8. Start Django server
python manage.py runserver 8000
```

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Start Next.js
npm run dev
```

### Access

- **Frontend:** http://localhost:3000
- **API:** http://localhost:8000/api/
- **API Health:** http://localhost:8000/api/health/

---

## 🌐 Language Selector

The chatbot features a dropdown selector supporting:

### Supported Languages
- **English** (`en`) - Default
- **Bahasa Melayu** (`ms`) - Malaysian language
- **中文** (`zh`) - Simplified Chinese

### How It Works
1. User selects language from dropdown above chat input
2. **UI instantly updates**: headers, buttons, placeholders translate
3. **Bot responds in selected language**: All responses in user's language
4. **Language preference saved**: Stored per session in database

### What Changes with Language
- Header title (Uniqguru Assistant → Pembantu Uniqguru → Uniqguru助手)
- Status text (Online → Dalam Talian → 在线)
- Input placeholder (Type your message... → Taip mesej anda... → 输入您的消息...)
- Send button (Send → Hantar → 发送)
- Bot responses (all in selected language)
- Error messages (localized)

---

## 💬 Response Guidelines

**All bot responses are limited to maximum 2 sentences** for quick, concise communication.

Example responses:
- **English:** "Uniqguru is an educational platform designed to enhance the classroom experience. It offers various interactive tools for both teachers and students."
- **Malay:** "Uniqguru adalah platform pendidikan yang direka untuk meningkatkan pengalaman bilik darjah. Ia menawarkan pelbagai alat interaktif untuk guru dan pelajar."
- **Chinese:** "Uniqguru是一个旨在增强课堂体验的教育平台。它为教师和学生提供各种互动工具。"

---

## 🔧 Configuration

### Backend Configuration (.env)

The `.env.example` file contains all necessary configuration:

```bash
# Google Gemini Configuration
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIzaSyAe6118BgKCbjcfL9cqQf4OV-S4vq8x0lA
GEMINI_MODEL=gemini-2.0-flash-lite

# Deepgram Configuration (for future voice features)
DEEPGRAM_API_KEY=81d25ef82bc4a0dfafb8e7646921d15d6c470491
DEEPGRAM_STT_MODEL=nova-2
DEEPGRAM_TTS_MODEL=aura-asteria-en

# Multilingual Embeddings
EMBEDDING_PROVIDER=huggingface
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

### Key Configuration Files

**Backend:**
- `config/settings.py` - Gemini & Deepgram settings
- `src/i18n.py` - All language translations & prompts
- `src/rag_engine.py` - Gemini 2.0 integration
- `.env` - API keys and configuration

**Frontend:**
- `components/ChatInterface.tsx` - Language selector & UI translations
- `lib/api.ts` - API client with language parameter
- `.env.local` - API URL configuration

---

## 📚 Knowledge Base Management

Add your documents to `backend/data/documents/`:

### Supported Formats
- `.txt` - Plain text FAQs (recommended)
- `.md` - Markdown documents
- `.json` - Structured data

### Current Documents
- `uniqguru_faq.txt` - Uniqguru platform FAQ
- `sample_faq.txt` - Sample business FAQ
- `multilingual_faq.txt` - Multilingual content examples

### Adding New Content

```bash
# 1. Add your FAQ file
echo "Q: Your question here
A: Your answer here" > backend/data/documents/my_faq.txt

# 2. Reingest the knowledge base
cd backend
python manage.py ingest_data

# 3. Restart Django server
python manage.py runserver 8000
```

---

## 🔌 API Endpoints

### POST /api/chat/
Send a message to the chatbot.

**Request:**
```json
{
  "message": "What is Uniqguru?",
  "session_id": "user123",
  "language": "en"
}
```

**Parameters:**
- `message` (required): User's question
- `session_id` (optional): Session identifier
- `language` (optional): `en`, `ms`, or `zh` (defaults to `en`)

**Response:**
```json
{
  "response": "Uniqguru is an educational platform. It offers interactive tools for teachers and students.",
  "confidence": 0.85,
  "escalate": false,
  "session_id": "user123",
  "language": "en",
  "sources": ["..."]
}
```

### GET /api/languages/
Get supported languages.

**Response:**
```json
{
  "supported_languages": ["en", "ms", "zh"],
  "default_language": "en",
  "language_names": {
    "en": "English",
    "ms": "Bahasa Melayu",
    "zh": "中文"
  }
}
```

### GET /api/health/
Check system status.

**Response:**
```json
{
  "status": "healthy",
  "vector_store": "loaded",
  "llm_provider": "gemini",
  "llm_model": "gemini-2.0-flash-lite",
  "embedding_model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
  "version": "1.0.0"
}
```

### GET /api/chat/history/<session_id>/
Get conversation history for a session.

---

## 🎤 Future Voice Features (Deepgram)

**Status:** Pre-configured and ready for implementation

The chatbot is already configured with Deepgram API for future voice capabilities:

### What's Ready
- ✅ Deepgram API key configured
- ✅ STT model: `nova-2` (Speech-to-Text)
- ✅ TTS model: `aura-asteria-en` (Text-to-Speech)
- ✅ Python SDK installed (`deepgram-sdk`)

### Planned Features
- 🎙️ **Voice Input**: Users speak questions instead of typing
- 🔊 **Voice Output**: Bot reads responses aloud
- 🌐 **Multilingual Voice**: Support for all 3 languages

### Implementation Steps (When Ready)
1. Install Deepgram SDK: Already done ✅
2. Create `/api/voice/stt/` endpoint for speech-to-text
3. Create `/api/voice/tts/` endpoint for text-to-speech
4. Add microphone button to frontend UI
5. Add audio playback component
6. Test with all 3 languages

---

## 🐛 Troubleshooting

### Backend Not Starting

```bash
# Check Python version
python3 --version  # Should be 3.10+

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check for port conflicts
lsof -i :8000
```

### Frontend Not Starting

```bash
# Clear cache
rm -rf .next node_modules
npm install
npm run dev
```

### Gemini API Errors

If you see "model not found" errors:
- Current model: `gemini-2.0-flash-lite`
- Alternative models: `gemini-pro`, `gemini-1.5-flash`
- Update `GEMINI_MODEL` in `.env` if needed

### CORS Errors

Make sure `backend/whatsapp_bot/settings.py` has:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

---

## 📦 Deployment

### Production Deployment

**Backend (Django):**
- Use Gunicorn: `gunicorn whatsapp_bot.wsgi:application --bind 0.0.0.0:8000`
- Set `DEBUG=False` in `.env`
- Use PostgreSQL instead of SQLite
- Configure proper `SECRET_KEY`

**Frontend (Next.js):**
- Deploy to Vercel (recommended)
- Or build: `npm run build && npm run start`
- Update `NEXT_PUBLIC_API_URL` for production

---

## 🛠️ Tech Stack

**Frontend:**
- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- Axios

**Backend:**
- Django 5.2
- Django REST Framework
- LangChain (with Google Genai integration)
- ChromaDB (vector database)
- SQLite / PostgreSQL

**AI/ML:**
- **Google Gemini 2.0 Flash Lite** (LLM)
- Multilingual MiniLM (embeddings - 50+ languages)
- RAG (Retrieval-Augmented Generation)
- **Deepgram** (pre-configured for STT/TTS)

---

## 📝 Changelog

### Version 2.0.0 (November 25, 2025)

**New Features:**
- ✅ Integrated Google Gemini 2.0 Flash Lite
- ✅ Added 3-language selector (English, Malay, Chinese)
- ✅ Complete UI translations for all languages
- ✅ Limited responses to 2 sentences maximum
- ✅ Pre-configured Deepgram for future voice features
- ✅ Updated branding with Uniqguru red theme

**Improvements:**
- Enhanced system prompts for concise responses
- Added language preference to session storage
- Improved API with language parameter
- Updated documentation

**Technical:**
- Switched from Ollama to Gemini 2.0 Flash Lite
- Added `src/i18n.py` for translations
- Updated `ChatInterface.tsx` with language selector
- Modified database schema for language preference

---

## 🆘 Support

For issues:
1. Check troubleshooting section above
2. Review API logs: `backend/django.log`
3. Check browser console for frontend errors
4. Verify API health: `curl http://localhost:8000/api/health/`

---

## 📖 Additional Documentation

See `backend/docs/` for detailed guides:
- `MULTILINGUAL_GUIDE.md` - Language implementation details
- `NEXTJS_INTEGRATION_GUIDE.md` - Frontend setup
- `CUSTOMIZATION_GUIDE.md` - Branding customization

---

## 🎉 Quick Test

Start both servers and visit http://localhost:3000:

1. **Test Language Selector:**
   - Switch between English, Bahasa Melayu, and 中文
   - Watch UI update instantly

2. **Test Chat in Each Language:**
   - **English:** "What is Uniqguru?"
   - **Malay:** "Apakah itu Uniqguru?"
   - **Chinese:** "什么是Uniqguru?"

3. **Verify Response Length:**
   - All responses should be maximum 2 sentences
   - Responses in selected language

Enjoy your multilingual AI assistant! 🚀

---

**© 2025 Uniqguru - Powered by Google Gemini 2.0 Flash Lite**

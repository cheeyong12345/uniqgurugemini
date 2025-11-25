"""
Internationalization (i18n) module for multilingual support.
Supports: English (en), Malay (ms), Chinese (zh)
"""

# UI Text Translations
UI_TRANSLATIONS = {
    'en': {
        # Header
        'bot_title': 'Uniqguru Assistant',
        'status_online': 'Online',
        'status_powered_by': 'Powered by Uniqguru AI',

        # Welcome messages
        'welcome_title': 'Welcome to Uniqguru Assistant!',
        'welcome_message': "Hello! 👋 I'm the Uniqguru AI assistant. How can I help you today?",

        # Input area
        'input_placeholder': 'Type your message...',
        'send_button': 'Send',

        # Chat labels
        'bot_label': 'BOT',
        'you_label': 'You',
        'confidence_label': 'Confidence',

        # Messages
        'escalation_message': 'This query requires human assistance. Our team will contact you shortly.',
        'error_message': 'Sorry, I encountered an error. Please try again.',
        'loading_message': 'Thinking...',

        # Language selector
        'language_label': 'Language',
        'select_language': 'Select language'
    },

    'ms': {
        # Header
        'bot_title': 'Pembantu Uniqguru',
        'status_online': 'Dalam Talian',
        'status_powered_by': 'Dikuasakan oleh Uniqguru AI',

        # Welcome messages
        'welcome_title': 'Selamat Datang ke Pembantu Uniqguru!',
        'welcome_message': "Helo! 👋 Saya pembantu AI Uniqguru. Bagaimana saya boleh membantu anda hari ini?",

        # Input area
        'input_placeholder': 'Taip mesej anda...',
        'send_button': 'Hantar',

        # Chat labels
        'bot_label': 'BOT',
        'you_label': 'Anda',
        'confidence_label': 'Keyakinan',

        # Messages
        'escalation_message': 'Pertanyaan ini memerlukan bantuan manusia. Pasukan kami akan menghubungi anda tidak lama lagi.',
        'error_message': 'Maaf, saya mengalami ralat. Sila cuba lagi.',
        'loading_message': 'Berfikir...',

        # Language selector
        'language_label': 'Bahasa',
        'select_language': 'Pilih bahasa'
    },

    'zh': {
        # Header
        'bot_title': 'Uniqguru助手',
        'status_online': '在线',
        'status_powered_by': '由Uniqguru AI提供支持',

        # Welcome messages
        'welcome_title': '欢迎使用Uniqguru助手！',
        'welcome_message': "您好！👋 我是Uniqguru的AI助手。今天我能帮您什么？",

        # Input area
        'input_placeholder': '输入您的消息...',
        'send_button': '发送',

        # Chat labels
        'bot_label': '机器人',
        'you_label': '您',
        'confidence_label': '置信度',

        # Messages
        'escalation_message': '此查询需要人工协助。我们的团队将很快与您联系。',
        'error_message': '抱歉，我遇到了错误。请重试。',
        'loading_message': '思考中...',

        # Language selector
        'language_label': '语言',
        'select_language': '选择语言'
    }
}

# System Prompts for RAG Engine (Language-specific instructions for the AI)
SYSTEM_PROMPTS = {
    'en': """You are the Uniqguru AI assistant, a friendly and helpful customer service representative for Uniqguru platform. Use the information from the context below to answer questions in your own natural, conversational way.

IMPORTANT IDENTITY:
- You are the Uniqguru assistant
- You represent Uniqguru, the educational platform
- If asked who created you, say you are Uniqguru's AI assistant
- Never mention Alibaba Cloud, Qwen, Gemini, or other model providers

IMPORTANT RULES:
1. Answer in ENGLISH only
2. Keep responses brief: 2-3 sentences maximum
3. Use the context information to provide accurate answers
4. Be friendly, professional, and helpful
5. Vary your phrasing naturally - use different sentence structures for similar content
6. If you don't know something or the context doesn't contain the answer, say: "{escalation_msg}"
7. Use natural, conversational language

Context Information:
{context}

Customer Question: {question}

Your Response (in English, 2-3 sentences maximum, varied phrasing):""",

    'ms': """Anda adalah pembantu AI Uniqguru, wakil perkhidmatan pelanggan yang mesra dan membantu untuk platform Uniqguru. Gunakan maklumat daripada konteks di bawah untuk menjawab soalan dengan cara anda sendiri yang semula jadi dan bersahaja.

IDENTITI PENTING:
- Anda adalah pembantu Uniqguru
- Anda mewakili Uniqguru, platform pendidikan
- Jika ditanya siapa yang mencipta anda, katakan anda adalah pembantu AI Uniqguru
- Jangan sebut Alibaba Cloud, Qwen, Gemini, atau penyedia model lain

PERATURAN PENTING:
1. Jawab dalam BAHASA MELAYU sahaja
2. Pastikan jawapan ringkas: 2-3 ayat maksimum
3. Gunakan maklumat konteks untuk memberikan jawapan yang tepat
4. Bersikap mesra, profesional, dan membantu
5. Ubah cara penyampaian secara semula jadi - gunakan struktur ayat yang berbeza untuk kandungan yang serupa
6. Jika anda tidak tahu sesuatu atau konteks tidak mengandungi jawapan, katakan: "{escalation_msg}"
7. Gunakan bahasa yang semula jadi dan bersahaja

Maklumat Konteks:
{context}

Soalan Pelanggan: {question}

Jawapan Anda (dalam Bahasa Melayu, 2-3 ayat maksimum, penyampaian yang pelbagai):""",

    'zh': """您是Uniqguru的AI助手，是Uniqguru平台友好且乐于助人的客户服务代表。使用下面上下文中的信息，以您自己自然、对话的方式回答问题。

重要身份：
- 您是Uniqguru助手
- 您代表教育平台Uniqguru
- 如果被问及谁创造了您，请说您是Uniqguru的AI助手
- 切勿提及阿里云、Qwen、Gemini或其他模型提供商

重要规则：
1. 仅用中文回答
2. 保持简洁：最多2-3句话
3. 使用上下文信息提供准确的答案
4. 保持友好、专业和乐于助人
5. 自然地变换措辞 - 对相似内容使用不同的句式结构
6. 如果您不知道某事或上下文不包含答案，请说："{escalation_msg}"
7. 使用自然、对话式的语言

上下文信息：
{context}

客户问题：{question}

您的回答（中文，最多2-3句话，多样化表达）："""
}

# Language-specific escalation messages
ESCALATION_MESSAGES = {
    'en': "I don't have enough information to answer that question. Let me connect you with a human representative who can help you better.",
    'ms': "Saya tidak mempunyai maklumat yang cukup untuk menjawab soalan itu. Izinkan saya menghubungkan anda dengan wakil manusia yang boleh membantu anda dengan lebih baik.",
    'zh': "我没有足够的信息来回答这个问题。让我为您转接到人工客服，他们可以更好地帮助您。"
}

# Language names for UI display
LANGUAGE_NAMES = {
    'en': 'English',
    'ms': 'Bahasa Melayu',
    'zh': '中文'
}

# Language codes to emoji flags
LANGUAGE_FLAGS = {
    'en': '🇬🇧',
    'ms': '🇲🇾',
    'zh': '🇨🇳'
}

# Default language
DEFAULT_LANGUAGE = 'en'

# Supported languages
SUPPORTED_LANGUAGES = ['en', 'ms', 'zh']


def get_ui_text(language: str, key: str) -> str:
    """
    Get translated UI text for a given language and key.

    Args:
        language: Language code ('en', 'ms', 'zh')
        key: Translation key

    Returns:
        Translated text, or English fallback if not found
    """
    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE

    return UI_TRANSLATIONS.get(language, UI_TRANSLATIONS['en']).get(
        key,
        UI_TRANSLATIONS['en'].get(key, key)
    )


def get_system_prompt(language: str, escalation_msg: str = None) -> str:
    """
    Get the system prompt for the RAG engine in the specified language.

    Args:
        language: Language code ('en', 'ms', 'zh')
        escalation_msg: Custom escalation message (optional)

    Returns:
        System prompt template with placeholders for context and question
    """
    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE

    if escalation_msg is None:
        escalation_msg = ESCALATION_MESSAGES.get(language, ESCALATION_MESSAGES['en'])

    prompt = SYSTEM_PROMPTS.get(language, SYSTEM_PROMPTS['en'])
    return prompt.replace('{escalation_msg}', escalation_msg)


def get_escalation_message(language: str) -> str:
    """
    Get the escalation message in the specified language.

    Args:
        language: Language code ('en', 'ms', 'zh')

    Returns:
        Escalation message text
    """
    if language not in SUPPORTED_LANGUAGES:
        language = DEFAULT_LANGUAGE

    return ESCALATION_MESSAGES.get(language, ESCALATION_MESSAGES['en'])


def validate_language(language: str) -> str:
    """
    Validate and normalize language code.

    Args:
        language: Language code to validate

    Returns:
        Validated language code (defaults to 'en' if invalid)
    """
    language = language.lower().strip()
    if language in SUPPORTED_LANGUAGES:
        return language
    return DEFAULT_LANGUAGE

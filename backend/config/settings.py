"""
Configuration settings for WhatsApp Customer Service Bot
Loads and validates environment variables
"""
from pydantic_settings import BaseSettings
from typing import Literal, Optional
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # LLM Provider Configuration
    llm_provider: Literal["openai", "anthropic", "ollama", "gemini"] = "gemini"

    # Google Gemini Configuration
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-2.0-flash-lite"

    # OpenAI Configuration
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-3.5-turbo"

    # Anthropic Configuration
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-sonnet-20240229"

    # Ollama Configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"

    # Embedding Configuration
    embedding_provider: Literal["huggingface", "openai"] = "huggingface"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Vector Store Configuration
    vector_store_type: Literal["chromadb", "faiss"] = "chromadb"
    vector_store_path: str = "./data/vectorstore"

    # MySQL Database Configuration
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str
    mysql_database: str = "whatsapp_bot"

    # Twilio WhatsApp API Configuration
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_whatsapp_number: str

    # RAG Configuration
    confidence_threshold: float = 0.7
    max_retrieval_results: int = 3
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Application Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True

    # Escalation Settings
    escalation_message: str = "I don't have that information in my knowledge base. Let me connect you to a live agent who can help you better."
    live_agent_phone: Optional[str] = None

    # Deepgram Configuration (STT/TTS)
    deepgram_api_key: Optional[str] = None
    deepgram_stt_model: str = "nova-2"
    deepgram_tts_model: str = "aura-asteria-en"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def mysql_url(self) -> str:
        """Generate database connection URL (MySQL or SQLite)"""
        import os
        use_sqlite = os.getenv('USE_SQLITE', 'True').lower() == 'true'

        if use_sqlite:
            # Use SQLite for local development
            from pathlib import Path
            db_path = Path(__file__).parent.parent / 'db.sqlite3'
            return f"sqlite:///{db_path}"
        else:
            # Use MySQL for production
            return f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"

    def validate_llm_config(self) -> bool:
        """Validate that required LLM API keys are present"""
        if self.llm_provider == "openai" and not self.openai_api_key:
            raise ValueError("OpenAI API key is required when using OpenAI provider")
        if self.llm_provider == "anthropic" and not self.anthropic_api_key:
            raise ValueError("Anthropic API key is required when using Anthropic provider")
        if self.llm_provider == "gemini" and not self.gemini_api_key:
            raise ValueError("Gemini API key is required when using Gemini provider")
        return True

    def get_vector_store_path(self) -> Path:
        """Get vector store path as Path object"""
        path = Path(self.vector_store_path)
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global settings instance
settings = Settings()

# Validate LLM configuration on import
settings.validate_llm_config()

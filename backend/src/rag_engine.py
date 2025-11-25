"""
RAG (Retrieval-Augmented Generation) Engine using LangChain 1.0
Core brain of the WhatsApp chatbot
"""
from typing import Dict, Optional, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import Chroma, FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.documents import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from loguru import logger

from config import settings
from src.i18n import get_system_prompt, get_escalation_message, validate_language


class RAGEngine:
    """RAG Engine for question answering with strict context adherence"""

    def __init__(self):
        """Initialize RAG engine with LLM and vector store"""
        self.llm = self._initialize_llm()
        self.embeddings = self._initialize_embeddings()
        self.vector_store = self._initialize_vector_store()
        self.retriever = None
        if self.vector_store:
            # Use MMR (Maximum Marginal Relevance) for better short query handling
            self.retriever = self.vector_store.as_retriever(
                search_type="mmr",  # Better for diverse, relevant results
                search_kwargs={
                    "k": settings.max_retrieval_results,
                    "fetch_k": 10,  # Fetch more candidates for MMR
                    "lambda_mult": 0.7  # Balance relevance vs diversity
                }
            )
        self.memory = {}  # Session-based memory storage

        logger.info(f"RAG Engine initialized with {settings.llm_provider} LLM")

    def _initialize_llm(self):
        """Initialize LLM based on configuration"""
        if settings.llm_provider == "openai":
            return ChatOpenAI(
                model=settings.openai_model,
                api_key=settings.openai_api_key,
                temperature=0.8,
                top_p=0.9,
                frequency_penalty=0.3,
            )
        elif settings.llm_provider == "anthropic":
            return ChatAnthropic(
                model=settings.anthropic_model,
                api_key=settings.anthropic_api_key,
                temperature=0.8,
                top_p=0.9,
            )
        elif settings.llm_provider == "gemini":
            return ChatGoogleGenerativeAI(
                model=settings.gemini_model,
                google_api_key=settings.gemini_api_key,
                temperature=0.8,
                top_p=0.9,
            )
        elif settings.llm_provider == "ollama":
            return ChatOllama(
                model=settings.ollama_model,
                base_url=settings.ollama_base_url,
                temperature=0.8,
                top_p=0.9,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")

    def _initialize_embeddings(self):
        """Initialize embedding model"""
        if settings.embedding_provider == "openai":
            return OpenAIEmbeddings(api_key=settings.openai_api_key)
        else:  # huggingface
            return HuggingFaceEmbeddings(
                model_name=settings.embedding_model
            )

    def _initialize_vector_store(self):
        """Initialize vector store (ChromaDB or FAISS)"""
        try:
            if settings.vector_store_type == "chromadb":
                return Chroma(
                    persist_directory=str(settings.get_vector_store_path()),
                    embedding_function=self.embeddings,
                    collection_name="knowledge_base"
                )
            elif settings.vector_store_type == "faiss":
                vector_store_path = settings.get_vector_store_path() / "faiss_index"
                if vector_store_path.exists():
                    return FAISS.load_local(
                        str(vector_store_path),
                        self.embeddings,
                        allow_dangerous_deserialization=True
                    )
                else:
                    logger.warning("FAISS index not found. Please run data ingestion first.")
                    return None
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            return None

    def _create_rag_chain(self, language: str = "en"):
        """
        Create RAG chain using LangChain 1.0 LCEL with language-specific prompts

        Args:
            language: Language code ('en', 'ms', 'zh')
        """
        # Get language-specific system prompt and escalation message
        language = validate_language(language)
        escalation_msg = get_escalation_message(language)
        template = get_system_prompt(language, escalation_msg)

        prompt = ChatPromptTemplate.from_template(
            template.format(
                context="{context}",
                question="{question}"
            )
        )

        def format_docs(docs):
            return "\n\n".join([doc.page_content for doc in docs])

        rag_chain = (
            {"context": self.retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )

        return rag_chain

    def query(self, question: str, session_id: str = "default", language: str = "en") -> Dict:
        """
        Query the RAG system with a question

        Args:
            question: User's question
            session_id: Session ID for conversation memory
            language: Language code ('en', 'ms', 'zh')

        Returns:
            Dict with 'answer', 'confidence', 'escalate' flag, and 'sources'
        """
        # Validate and normalize language
        language = validate_language(language)
        escalation_msg = get_escalation_message(language)

        if not self.retriever:
            logger.error("Vector store not initialized. Please run data ingestion first.")
            return {
                "answer": "System is not ready. Knowledge base is not loaded.",
                "confidence": 0.0,
                "escalate": True,
                "sources": []
            }

        try:
            # Retrieve relevant documents
            docs = self.retriever.invoke(question)

            if not docs:
                logger.info(f"No relevant documents found for: {question}")
                return {
                    "answer": escalation_msg,
                    "confidence": 0.0,
                    "escalate": True,
                    "sources": []
                }

            # Improved confidence calculation
            # If we have docs, assume good confidence (MMR already filtered relevance)
            # Base confidence on having any relevant documents
            if len(docs) >= 2:
                confidence = 0.85  # High confidence with multiple docs
            elif len(docs) == 1:
                confidence = 0.75  # Medium confidence with one doc
            else:
                confidence = 0.0  # No docs found

            # Lower threshold check - if we got documents, trust the RAG engine
            # Only escalate if we truly have no relevant information
            if len(docs) == 0:
                logger.info(f"No documents retrieved for: {question}")
                return {
                    "answer": escalation_msg,
                    "confidence": confidence,
                    "escalate": True,
                    "sources": []
                }

            # Create and invoke RAG chain with language-specific prompt
            rag_chain = self._create_rag_chain(language=language)
            answer = rag_chain.invoke(question)

            # Check if answer triggers escalation
            should_escalate = escalation_msg.lower() in answer.lower()

            return {
                "answer": answer,
                "confidence": confidence,
                "escalate": should_escalate,
                "sources": [doc.page_content[:200] for doc in docs[:2]]
            }

        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            return {
                "answer": "I encountered an error processing your request. Let me connect you to a live agent.",
                "confidence": 0.0,
                "escalate": True,
                "sources": []
            }

    def clear_memory(self, session_id: str):
        """Clear conversation memory for a session"""
        if session_id in self.memory:
            del self.memory[session_id]
            logger.info(f"Cleared memory for session: {session_id}")


# Global RAG engine instance
_rag_engine = None


def get_rag_engine() -> RAGEngine:
    """Get or create global RAG engine instance"""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine

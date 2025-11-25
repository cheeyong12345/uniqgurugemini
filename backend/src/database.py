"""
Database models and connection management for WhatsApp Customer Service Bot
Uses SQLAlchemy ORM for MySQL interaction
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, Date, Enum, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, List
import json

from config import settings

# Create database engine
engine = create_engine(
    settings.mysql_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=settings.debug
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


# Database Models

class Conversation(Base):
    """Model for storing WhatsApp conversations"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_phone = Column(String(20), nullable=False, index=True)
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=True)
    retrieved_context = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now(), index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_phone": self.user_phone,
            "user_message": self.user_message,
            "bot_response": self.bot_response,
            "confidence_score": self.confidence_score,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Session_(Base):
    """Model for tracking chat sessions"""
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_phone = Column(String(20), nullable=False, unique=True, index=True)
    session_id = Column(String(100), nullable=False, unique=True, index=True)
    conversation_history = Column(JSON, nullable=True)
    preferred_language = Column(String(10), default='en', nullable=False)  # Language preference (en, ms, zh)
    is_active = Column(Boolean, default=True, index=True)
    started_at = Column(DateTime, default=func.now())
    last_activity_at = Column(DateTime, default=func.now(), onupdate=func.now())
    ended_at = Column(DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_phone": self.user_phone,
            "session_id": self.session_id,
            "conversation_history": self.conversation_history,
            "preferred_language": self.preferred_language,
            "is_active": self.is_active,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None
        }


class Escalation(Base):
    """Model for tracking escalations to live agents"""
    __tablename__ = "escalations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_phone = Column(String(20), nullable=False, index=True)
    session_id = Column(String(100), ForeignKey("sessions.session_id", ondelete="CASCADE"), nullable=False)
    reason = Column(String(255), nullable=True)
    last_user_message = Column(Text, nullable=True)
    escalated_at = Column(DateTime, default=func.now(), index=True)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(String(100), nullable=True)
    status = Column(Enum('pending', 'in_progress', 'resolved', name='escalation_status'), default='pending', index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_phone": self.user_phone,
            "session_id": self.session_id,
            "reason": self.reason,
            "status": self.status,
            "escalated_at": self.escalated_at.isoformat() if self.escalated_at else None
        }


class KnowledgeUpdate(Base):
    """Model for tracking knowledge base updates"""
    __tablename__ = "knowledge_updates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    update_type = Column(Enum('document', 'structured', 'url', name='update_type'), nullable=False, index=True)
    source_path = Column(String(500), nullable=False)
    file_hash = Column(String(64), nullable=True)
    num_chunks = Column(Integer, nullable=True)
    status = Column(Enum('processing', 'completed', 'failed', name='update_status'), default='processing', index=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now(), index=True)
    completed_at = Column(DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "update_type": self.update_type,
            "source_path": self.source_path,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class Analytics(Base):
    """Model for storing daily analytics"""
    __tablename__ = "analytics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, unique=True, index=True)
    total_messages = Column(Integer, default=0)
    successful_responses = Column(Integer, default=0)
    escalations = Column(Integer, default=0)
    avg_confidence_score = Column(Float, nullable=True)
    unique_users = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            "date": self.date.isoformat() if self.date else None,
            "total_messages": self.total_messages,
            "successful_responses": self.successful_responses,
            "escalations": self.escalations,
            "avg_confidence_score": self.avg_confidence_score,
            "unique_users": self.unique_users
        }


# Database helper functions

def get_db() -> Session:
    """Get database session (dependency for FastAPI)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables in the database"""
    Base.metadata.create_all(bind=engine)


def save_conversation(db: Session, user_phone: str, user_message: str, bot_response: str,
                      confidence_score: Optional[float] = None,
                      retrieved_context: Optional[str] = None) -> Conversation:
    """Save a conversation to the database"""
    conversation = Conversation(
        user_phone=user_phone,
        user_message=user_message,
        bot_response=bot_response,
        confidence_score=confidence_score,
        retrieved_context=retrieved_context
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_or_create_session(db: Session, user_phone: str) -> Session_:
    """Get existing session or create new one for user"""
    session = db.query(Session_).filter(
        Session_.user_phone == user_phone,
        Session_.is_active == True
    ).first()

    if not session:
        import uuid
        session = Session_(
            user_phone=user_phone,
            session_id=str(uuid.uuid4()),
            conversation_history=[]
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    return session


def update_session_history(db: Session, session_id: str, message: str, response: str):
    """Update conversation history for a session"""
    session = db.query(Session_).filter(Session_.session_id == session_id).first()
    if session:
        history = session.conversation_history or []
        history.append({
            "message": message,
            "response": response,
            "timestamp": datetime.now().isoformat()
        })
        session.conversation_history = history
        session.last_activity_at = datetime.now()
        db.commit()


def create_escalation(db: Session, user_phone: str, session_id: str,
                     reason: Optional[str] = None,
                     last_user_message: Optional[str] = None) -> Escalation:
    """Create an escalation record"""
    escalation = Escalation(
        user_phone=user_phone,
        session_id=session_id,
        reason=reason,
        last_user_message=last_user_message
    )
    db.add(escalation)
    db.commit()
    db.refresh(escalation)
    return escalation


def get_conversation_history(db: Session, user_phone: str, limit: int = 10) -> List[Conversation]:
    """Get recent conversation history for a user"""
    return db.query(Conversation).filter(
        Conversation.user_phone == user_phone
    ).order_by(Conversation.created_at.desc()).limit(limit).all()

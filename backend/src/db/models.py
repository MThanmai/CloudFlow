from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from src.db.database import Base


# ============ USER MODEL ============
class User(Base):
    """User account model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    queries = relationship("QueryLog", back_populates="user", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")


# ============ QUERY LOG MODEL ============
class QueryLog(Base):
    """Log of all user queries"""
    __tablename__ = "query_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    query = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    confidence = Column(String, nullable=False)  # HIGH, MEDIUM, LOW, REJECTED
    similarity_score = Column(Float, nullable=False)
    retrieved_faq_ids = Column(String, nullable=True)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="queries")
    feedbacks = relationship("Feedback", back_populates="query", cascade="all, delete-orphan")


# ============ FEEDBACK MODEL ============
class Feedback(Base):
    """User feedback on query answers"""
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("query_logs.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(String, nullable=False)  # helpful, not_helpful
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    query = relationship("QueryLog", back_populates="feedbacks")
    user = relationship("User", back_populates="feedbacks")
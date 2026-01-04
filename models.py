"""
SQLAlchemy database models for IntelliPrep.
Defines three main tables: users, questions, and attempts.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """
    User model storing user information.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    target_role = Column(String(50))  # e.g., "Software Engineer", "Data Scientist"
    skill_level = Column(String(20))  # e.g., "Beginner", "Intermediate", "Advanced"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    attempts = relationship("Attempt", back_populates="user", cascade="all, delete-orphan")


class Question(Base):
    """
    Question model storing question bank data.
    """
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    domain = Column(String(50), nullable=False)  # "Aptitude" or "Technical"
    topic = Column(String(100), nullable=False)  # e.g., "Mathematics", "Python", "Data Structures"
    difficulty = Column(String(20), nullable=False)  # "Easy", "Medium", "Hard"
    correct_answer = Column(String(10), nullable=False)  # "A", "B", "C", or "D"
    option_a = Column(Text, nullable=False)
    option_b = Column(Text, nullable=False)
    option_c = Column(Text, nullable=False)
    option_d = Column(Text, nullable=False)

    # Relationships
    attempts = relationship("Attempt", back_populates="question", cascade="all, delete-orphan")


class Attempt(Base):
    """
    Attempt model storing user question attempts.
    Critical for ML feature engineering and adaptive logic.
    """
    __tablename__ = "attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    attempt_no = Column(Integer, nullable=False)  # Sequential attempt number for this user
    user_answer = Column(String(10))  # "A", "B", "C", or "D"
    is_correct = Column(Boolean, nullable=False)
    time_taken = Column(Float, nullable=False)  # Time in seconds
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="attempts")
    question = relationship("Question", back_populates="attempts")


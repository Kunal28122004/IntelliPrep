"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


# User schemas
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    target_role: Optional[str] = None
    skill_level: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    target_role: Optional[str]
    skill_level: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# Question schemas
class QuestionResponse(BaseModel):
    id: int
    text: str
    domain: str
    topic: str
    difficulty: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    class Config:
        from_attributes = True


# Attempt schemas
class AttemptCreate(BaseModel):
    question_id: int
    user_answer: str
    time_taken: float


class AttemptResponse(BaseModel):
    id: int
    user_id: int
    question_id: int
    attempt_no: int
    user_answer: str
    is_correct: bool
    time_taken: float
    timestamp: datetime

    class Config:
        from_attributes = True


# Assessment schemas
class AssessmentStart(BaseModel):
    mode: str  # "diagnostic" or "adaptive"


class NextQuestionResponse(BaseModel):
    question: QuestionResponse
    attempt_no: int
    total_attempts: int


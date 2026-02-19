"""
Schemas للتمارين
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class ExerciseBase(BaseModel):
    vocabulary_id: int
    exercise_type: str
    question: str
    correct_answer: str

class ExerciseCreate(ExerciseBase):
    book_id: Optional[int] = None
    options: Optional[str] = None
    explanation: Optional[str] = None

class ExerciseResponse(ExerciseBase):
    id: int
    book_id: Optional[int]
    options: Optional[str]
    explanation: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ExerciseUpdate(BaseModel):
    question: Optional[str] = None
    correct_answer: Optional[str] = None
    options: Optional[str] = None
    explanation: Optional[str] = None

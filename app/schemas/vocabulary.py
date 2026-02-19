"""
Schemas للكلمات
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class VocabularyBase(BaseModel):
    word: str
    definition: str
    part_of_speech: str
    difficulty_level: Optional[int] = 1

class VocabularyCreate(VocabularyBase):
    example: Optional[str] = None
    category: Optional[str] = None

class VocabularyResponse(VocabularyBase):
    id: int
    example: Optional[str]
    category: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class VocabularyUpdate(BaseModel):
    definition: Optional[str] = None
    example: Optional[str] = None
    difficulty_level: Optional[int] = None
    category: Optional[str] = None

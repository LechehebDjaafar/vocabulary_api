from sqlalchemy import Column, Integer, String, Enum, DateTime, Text, Boolean
#                                ↑ أضف Boolean هنا
from sqlalchemy.sql import func
import enum
from app.database import Base

class GradeLevel(str, enum.Enum):
    FIRST_MIDDLE = "1am"
    SECOND_MIDDLE = "2am"
    THIRD_MIDDLE = "3am"
    FOURTH_MIDDLE = "4am"

class Subject(str, enum.Enum):
    ARABIC = "arabic"
    FRENCH = "french"
    ENGLISH = "english"
    MATH = "math"
    PHYSICS = "physics"
    SCIENCE = "science"
    HISTORY = "history"
    GEOGRAPHY = "geography"
    ISLAMIC = "islamic"

class Book(Base):
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    subject = Column(Enum(Subject), nullable=False)
    grade_level = Column(Enum(GradeLevel), nullable=False)
    content = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    cover_image = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)

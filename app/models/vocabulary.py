from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Vocabulary(Base):
    __tablename__ = "vocabulary"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # الكلمة
    word = Column(String, index=True, nullable=False)
    
    # المعاني (يمكن أن يكون JSON أو نص بسيط)
    meanings = Column(Text, nullable=False)
    
    # الأمثلة
    examples = Column(Text, nullable=True)
    
    # السياق (الجملة التي وردت فيها)
    context = Column(Text, nullable=True)
    
    # الجذر اللغوي
    root = Column(String, nullable=True)
    
    # ارتباط بالكتاب
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    
    # الدرس (اختياري)
    lesson_name = Column(String, nullable=True)
    
    # من أضافها؟
    added_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # التواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    is_active = Column(Boolean, default=True)
    
    # العلاقات
    book = relationship("Book")
    added_by = relationship("User")

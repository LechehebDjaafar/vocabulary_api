from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base

class ExerciseType(str, enum.Enum):
    MULTIPLE_CHOICE = "multiple_choice"  # اختيار من متعدد
    FILL_BLANK = "fill_blank"           # ملء الفراغ
    TRUE_FALSE = "true_false"           # صح أو خطأ
    MATCHING = "matching"               # مطابقة

class Exercise(Base):
    __tablename__ = "exercises"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # السؤال
    question = Column(Text, nullable=False)
    
    # نوع التمرين
    exercise_type = Column(Enum(ExerciseType), nullable=False)
    
    # الخيارات (JSON string مثل: ["خيار1", "خيار2", "خيار3"])
    options = Column(Text, nullable=True)
    
    # الإجابة الصحيحة
    correct_answer = Column(String, nullable=False)
    
    # شرح الإجابة (اختياري)
    explanation = Column(Text, nullable=True)
    
    # ارتباطات
    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=True)  # تمرين خاص بكلمة
    book_id = Column(Integer, ForeignKey("books.id"), nullable=True)            # تمرين عام
    
    # من أضافه؟
    created_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # مستوى الصعوبة
    difficulty = Column(String, default="medium")  # easy, medium, hard
    
    # التواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    is_active = Column(Boolean, default=True)
    
    # العلاقات
    vocabulary = relationship("Vocabulary")
    book = relationship("Book")
    created_by = relationship("User")

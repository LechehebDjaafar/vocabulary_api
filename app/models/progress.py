from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class StudentProgress(Base):
    __tablename__ = "student_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # الطالب
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # الكلمة
    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)
    
    # عدد مرات البحث عن الكلمة
    search_count = Column(Integer, default=0)
    
    # هل أتقن الكلمة؟
    mastered = Column(Boolean, default=False)
    
    # آخر وصول
    last_accessed = Column(DateTime(timezone=True), server_default=func.now())
    
    # العلاقات
    student = relationship("User", foreign_keys=[student_id])
    vocabulary = relationship("Vocabulary")


class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # الطالب
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # الكلمة
    vocabulary_id = Column(Integer, ForeignKey("vocabulary.id"), nullable=False)
    
    # تاريخ الإضافة
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # العلاقات
    student = relationship("User", foreign_keys=[student_id])
    vocabulary = relationship("Vocabulary")


class ExerciseAttempt(Base):
    __tablename__ = "exercise_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # الطالب
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # التمرين
    exercise_id = Column(Integer, ForeignKey("exercises.id"), nullable=False)
    
    # الإجابة المقدمة
    submitted_answer = Column(String, nullable=False)
    
    # هل الإجابة صحيحة؟
    is_correct = Column(Boolean, nullable=False)
    
    # النقاط المكتسبة
    points_earned = Column(Integer, default=0)
    
    # الوقت المستغرق (بالثواني)
    time_spent = Column(Integer, nullable=True)
    
    # التاريخ
    attempted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # العلاقات
    student = relationship("User", foreign_keys=[student_id])
    exercise = relationship("Exercise")


class StudentStats(Base):
    __tablename__ = "student_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # الطالب (واحد لكل طالب)
    student_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # إحصائيات عامة
    total_points = Column(Integer, default=0)
    total_exercises_completed = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    wrong_answers = Column(Integer, default=0)
    
    # ساعات الاستخدام (بالدقائق)
    total_time_minutes = Column(Integer, default=0)
    
    # عدد الكلمات المتقنة
    mastered_words_count = Column(Integer, default=0)
    
    # التواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # العلاقات
    student = relationship("User", foreign_keys=[student_id])

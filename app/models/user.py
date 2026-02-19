from sqlalchemy import Column, Integer, String, Enum, DateTime, Boolean
from sqlalchemy.sql import func
import enum
from app.database import Base

class UserRole(str, enum.Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # معلومات أساسية
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    # الدور
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    
    # للأستاذ: البطاقة المهنية
    teacher_card_image = Column(String, nullable=True)  # مسار الصورة
    teacher_approved = Column(Boolean, default=False)   # هل تمت الموافقة؟
    
    # للمدير: ID خاص
    admin_id = Column(String, nullable=True, unique=True)
    
    # التواريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # حالة الحساب
    is_active = Column(Boolean, default=True)

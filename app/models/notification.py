from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # من؟ (الأستاذ)
    from_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # إلى؟ (المدير)
    to_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # العنوان
    title = Column(String, nullable=False)
    
    # المحتوى
    content = Column(Text, nullable=False)
    
    # هل تم قراءتها؟
    is_read = Column(Boolean, default=False)
    
    # التاريخ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # العلاقات
    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])

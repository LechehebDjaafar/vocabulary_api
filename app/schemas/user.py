from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.user import UserRole

# ==============================
# تسجيل مستخدم جديد
# ==============================

class UserRegister(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    confirm_password: str

# ==============================
# تسجيل الدخول
# ==============================

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# ==============================
# طلب الانضمام كأستاذ
# ==============================

class TeacherRequest(BaseModel):
    teacher_card_image: str  # مسار الصورة بعد الرفع

# ==============================
# طلب الانضمام كمدير
# ==============================

class AdminRequest(BaseModel):
    admin_id: str  # الـ ID الخاص

# ==============================
# بيانات المستخدم في الرد
# ==============================

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    role: UserRole
    teacher_approved: Optional[bool] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# ==============================
# الـ Token
# ==============================

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

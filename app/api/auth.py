from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from datetime import timedelta
import os, shutil
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.database import get_db
from app.models.user import User, UserRole
from app.models.progress import StudentStats
from app.schemas.user import UserRegister, UserLogin, Token, UserResponse, AdminRequest
from app.core.security import hash_password, verify_password, create_access_token
from app.core.dependencies import get_current_user
from app.config import settings

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# ==============================
# تسجيل مستخدم جديد (تلميذ)
# ==============================
@router.post("/register", response_model=UserResponse)
def register(user_data: UserRegister, db: Session = Depends(get_db)):

    # التحقق من تطابق كلمتي المرور
    if user_data.password != user_data.confirm_password:
        raise HTTPException(
            status_code=400,
            detail="كلمتا المرور غير متطابقتين"
        )

    # التحقق من عدم وجود الإيميل مسبقاً
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="هذا الإيميل مستخدم مسبقاً"
        )

    # إنشاء المستخدم
    new_user = User(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role=UserRole.STUDENT
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # إنشاء إحصائيات الطالب
    stats = StudentStats(student_id=new_user.id)
    db.add(stats)
    db.commit()

    return new_user


# ==============================
# تسجيل الدخول (كل الأدوار)
# ==============================
from fastapi.security import OAuth2PasswordRequestForm

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # البحث عن المستخدم (username هو الإيميل)
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="الإيميل أو كلمة المرور غير صحيحة"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="حسابك موقوف، تواصل مع المدير"
        )

    token = create_access_token(
        data={"sub": str(user.id), "role": user.role},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )

    return {"access_token": token, "token_type": "bearer", "user": user}

# ==============================
# طلب الانضمام كأستاذ
# ==============================
@router.post("/request-teacher")
def request_teacher(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # التحقق أنه تلميذ حالياً
    if current_user.role != UserRole.STUDENT:
        raise HTTPException(
            status_code=400,
            detail="أنت مسجل كأستاذ أو مدير مسبقاً"
        )

    # حفظ صورة البطاقة
    os.makedirs("uploads/teacher_cards", exist_ok=True)
    file_path = f"uploads/teacher_cards/{current_user.id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # تحديث بيانات المستخدم
    current_user.teacher_card_image = file_path
    current_user.role = UserRole.TEACHER
    current_user.teacher_approved = False  # ينتظر موافقة المدير
    db.commit()

    return {
        "message": "تم إرسال طلبك للمدير، انتظر الموافقة",
        "status": "pending"
    }


# ==============================
# طلب الانضمام كمدير
# ==============================
@router.post("/request-admin")
def request_admin(
    data: AdminRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # التحقق من الـ ID السري
    if data.admin_id != settings.admin_default_id:
        raise HTTPException(
            status_code=403,
            detail="الـ ID غير صحيح"
        )

    # تحديث الدور
    current_user.role = UserRole.ADMIN
    current_user.admin_id = data.admin_id
    db.commit()

    return {"message": "تم ترقيتك كمدير بنجاح"}


# ==============================
# معلومات المستخدم الحالي
# ==============================
@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

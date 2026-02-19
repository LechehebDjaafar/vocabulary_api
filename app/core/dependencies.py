from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import decode_access_token
from app.models.user import User, UserRole

# مسار الـ login
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# ==============================
# الحصول على المستخدم الحالي
# ==============================

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """الحصول على المستخدم من الـ token"""
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="غير مصرح لك بالدخول",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: int = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise credentials_exception
    
    return user

# ==============================
# التحقق من الأدوار
# ==============================

def get_current_student(
    current_user: User = Depends(get_current_user)
) -> User:
    """التحقق أن المستخدم تلميذ"""
    if current_user.role not in [UserRole.STUDENT, UserRole.TEACHER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="هذه الخدمة للتلاميذ فقط"
        )
    return current_user

def get_current_teacher(
    current_user: User = Depends(get_current_user)
) -> User:
    """التحقق أن المستخدم أستاذ معتمد"""
    if current_user.role not in [UserRole.TEACHER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="هذه الخدمة للأساتذة فقط"
        )
    if current_user.role == UserRole.TEACHER and not current_user.teacher_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="حسابك كأستاذ لم يتم اعتماده بعد"
        )
    return current_user

def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """التحقق أن المستخدم مدير"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="هذه الخدمة للمدير فقط"
        )
    return current_user

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User, UserRole
from app.models.book import Book, GradeLevel, Subject
from app.models.notification import Notification
from app.core.dependencies import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])


# ==============================
# قائمة كل المستخدمين
# ==============================
@router.get("/users")
def get_all_users(
    role: Optional[UserRole] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    query = db.query(User)
    if role:
        query = query.filter(User.role == role)

    users = query.all()
    return {
        "total": len(users),
        "users": [
            {
                "id": u.id,
                "name": f"{u.first_name} {u.last_name}",
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "teacher_approved": u.teacher_approved,
                "joined": u.created_at
            }
            for u in users
        ]
    }


# ==============================
# تفعيل/تعطيل مستخدم
# ==============================
@router.put("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")

    # لا يمكن تعطيل نفسك
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="لا يمكنك تعطيل حسابك الخاص")

    user.is_active = not user.is_active
    db.commit()

    status = "مفعّل" if user.is_active else "موقوف"
    return {"message": f"تم تغيير حالة {user.first_name} إلى {status}"}


# ==============================
# الموافقة على أستاذ
# ==============================
@router.put("/teachers/{teacher_id}/approve")
def approve_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    teacher = db.query(User).filter(
        User.id == teacher_id,
        User.role == UserRole.TEACHER
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="الأستاذ غير موجود")

    if teacher.teacher_approved:
        raise HTTPException(status_code=400, detail="هذا الأستاذ معتمد مسبقاً")

    teacher.teacher_approved = True
    db.commit()

    return {"message": f"تم اعتماد الأستاذ {teacher.first_name} {teacher.last_name} بنجاح"}


# ==============================
# رفض/حذف أستاذ
# ==============================
@router.put("/teachers/{teacher_id}/reject")
def reject_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    teacher = db.query(User).filter(
        User.id == teacher_id,
        User.role == UserRole.TEACHER
    ).first()

    if not teacher:
        raise HTTPException(status_code=404, detail="الأستاذ غير موجود")

    # إرجاعه لطالب عادي
    teacher.role = UserRole.STUDENT
    teacher.teacher_approved = False
    teacher.teacher_card_image = None
    db.commit()

    return {"message": f"تم رفض طلب {teacher.first_name} {teacher.last_name}"}


# ==============================
# الملاحظات الواردة من الأساتذة
# ==============================
@router.get("/notifications")
def get_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    notifications = db.query(Notification).filter(
        Notification.to_user_id == current_user.id
    ).order_by(Notification.created_at.desc()).all()

    # تحديد كل الملاحظات كمقروءة
    for n in notifications:
        n.is_read = True
    db.commit()

    return {
        "total": len(notifications),
        "unread": sum(1 for n in notifications if not n.is_read),
        "notifications": [
            {
                "id": n.id,
                "from_user_id": n.from_user_id,
                "title": n.title,
                "content": n.content,
                "is_read": n.is_read,
                "received_at": n.created_at
            }
            for n in notifications
        ]
    }


# ==============================
# إحصائيات عامة للنظام
# ==============================
@router.get("/dashboard")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    total_students = db.query(User).filter(User.role == UserRole.STUDENT).count()
    total_teachers = db.query(User).filter(User.role == UserRole.TEACHER).count()
    pending_teachers = db.query(User).filter(
        User.role == UserRole.TEACHER,
        User.teacher_approved == False
    ).count()
    total_books = db.query(Book).filter(Book.is_active == True).count()
    total_vocab = db.query(Book).count()
    unread_notifications = db.query(Notification).filter(
        Notification.to_user_id == current_user.id,
        Notification.is_read == False
    ).count()

    return {
        "users": {
            "total_students": total_students,
            "total_teachers": total_teachers,
            "pending_teachers": pending_teachers,
        },
        "content": {
            "total_books": total_books,
            "total_vocabulary": total_vocab,
        },
        "notifications": {
            "unread": unread_notifications
        }
    }

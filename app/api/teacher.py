from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User, UserRole
from app.models.vocabulary import Vocabulary
from app.models.progress import StudentStats, StudentProgress
from app.models.notification import Notification
from app.core.dependencies import get_current_user, get_current_teacher

router = APIRouter(prefix="/api/teacher", tags=["Teacher"])


# ==============================
# قائمة الطلاب مع تقدمهم
# ==============================
@router.get("/students")
def get_all_students(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    students = db.query(User).filter(
        User.role == UserRole.STUDENT,
        User.is_active == True
    ).all()

    result = []
    for student in students:
        stats = db.query(StudentStats).filter(
            StudentStats.student_id == student.id
        ).first()

        result.append({
            "id": student.id,
            "name": f"{student.first_name} {student.last_name}",
            "email": student.email,
            "joined": student.created_at,
            "stats": {
                "total_points": stats.total_points if stats else 0,
                "exercises_completed": stats.total_exercises_completed if stats else 0,
                "correct_answers": stats.correct_answers if stats else 0,
                "mastered_words": stats.mastered_words_count if stats else 0,
            }
        })

    return {
        "total_students": len(result),
        "students": result
    }


# ==============================
# تفاصيل تقدم طالب محدد
# ==============================
@router.get("/students/{student_id}/progress")
def get_student_progress(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    student = db.query(User).filter(
        User.id == student_id,
        User.role == UserRole.STUDENT
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="الطالب غير موجود")

    stats = db.query(StudentStats).filter(
        StudentStats.student_id == student_id
    ).first()

    progress = db.query(StudentProgress).filter(
        StudentProgress.student_id == student_id
    ).all()

    return {
        "student": {
            "id": student.id,
            "name": f"{student.first_name} {student.last_name}",
            "email": student.email
        },
        "stats": {
            "total_points": stats.total_points if stats else 0,
            "exercises_completed": stats.total_exercises_completed if stats else 0,
            "correct_answers": stats.correct_answers if stats else 0,
            "wrong_answers": stats.wrong_answers if stats else 0,
            "mastered_words": stats.mastered_words_count if stats else 0,
            "total_time_minutes": stats.total_time_minutes if stats else 0,
        },
        "vocabulary_progress": {
            "total_searched": len(progress),
            "mastered": sum(1 for p in progress if p.mastered)
        }
    }


# ==============================
# إرسال ملاحظة للمدير
# ==============================
@router.post("/send-notification")
def send_notification_to_admin(
    title: str,
    content: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    # البحث عن أي مدير
    admin = db.query(User).filter(
        User.role == UserRole.ADMIN,
        User.is_active == True
    ).first()

    if not admin:
        raise HTTPException(status_code=404, detail="لا يوجد مدير في النظام بعد")

    notification = Notification(
        from_user_id=current_user.id,
        to_user_id=admin.id,
        title=title,
        content=content
    )
    db.add(notification)
    db.commit()

    return {"message": "تم إرسال الملاحظة للمدير بنجاح"}


# ==============================
# قائمة الملاحظات المرسلة
# ==============================
@router.get("/my/notifications")
def get_sent_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    notifications = db.query(Notification).filter(
        Notification.from_user_id == current_user.id
    ).all()

    return {
        "total": len(notifications),
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "content": n.content,
                "is_read": n.is_read,
                "sent_at": n.created_at
            }
            for n in notifications
        ]
    }


# ==============================
# طلبات الأساتذة المعلقة (للموافقة)
# ==============================
@router.get("/pending-teachers")
def get_pending_teachers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    pending = db.query(User).filter(
        User.role == UserRole.TEACHER,
        User.teacher_approved == False,
        User.is_active == True
    ).all()

    return {
        "total": len(pending),
        "pending_teachers": [
            {
                "id": t.id,
                "name": f"{t.first_name} {t.last_name}",
                "email": t.email,
                "card_image": t.teacher_card_image,
                "requested_at": t.created_at
            }
            for t in pending
        ]
    }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.progress import StudentStats, StudentProgress, Favorite
from app.models.user import User, UserRole
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/student", tags=["Student"])


# ==============================
# إحصائيات الطالب الحالي
# ==============================
@router.get("/my/stats")
def get_my_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stats = db.query(StudentStats).filter(
        StudentStats.student_id == current_user.id
    ).first()

    if not stats:
        raise HTTPException(status_code=404, detail="لا توجد إحصائيات بعد")

    return {
        "student": {
            "id": current_user.id,
            "name": f"{current_user.first_name} {current_user.last_name}",
        },
        "stats": {
            "total_points": stats.total_points,
            "total_exercises_completed": stats.total_exercises_completed,
            "correct_answers": stats.correct_answers,
            "wrong_answers": stats.wrong_answers,
            "mastered_words_count": stats.mastered_words_count,
            "total_time_minutes": stats.total_time_minutes,
            "success_rate": round(
                (stats.correct_answers / stats.total_exercises_completed * 100)
                if stats.total_exercises_completed > 0 else 0, 1
            )
        }
    }


# ==============================
# Leaderboard (ترتيب الطلاب)
# ==============================
@router.get("/leaderboard")
def get_leaderboard(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # جلب أعلى الطلاب نقاطاً
    top_students = db.query(StudentStats, User).join(
        User, StudentStats.student_id == User.id
    ).filter(
        User.role == UserRole.STUDENT,
        User.is_active == True
    ).order_by(
        desc(StudentStats.total_points)
    ).limit(limit).all()

    leaderboard = []
    for rank, (stats, user) in enumerate(top_students, start=1):
        leaderboard.append({
            "rank": rank,
            "name": f"{user.first_name} {user.last_name}",
            "total_points": stats.total_points,
            "exercises_completed": stats.total_exercises_completed,
            "mastered_words": stats.mastered_words_count,
            # هل هو أنت؟
            "is_me": user.id == current_user.id
        })

    return {
        "leaderboard": leaderboard,
        "total_students": len(leaderboard)
    }


# ==============================
# تقدم الطالب مع الكلمات
# ==============================
@router.get("/my/progress")
def get_my_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    progress = db.query(StudentProgress).filter(
        StudentProgress.student_id == current_user.id
    ).all()

    return {
        "total_words_searched": len(progress),
        "mastered_words": sum(1 for p in progress if p.mastered),
        "progress": [
            {
                "vocabulary_id": p.vocabulary_id,
                "search_count": p.search_count,
                "mastered": p.mastered,
                "last_accessed": p.last_accessed
            }
            for p in progress
        ]
    }


# ==============================
# تحديث وقت الاستخدام
# ==============================
@router.post("/my/update-time")
def update_usage_time(
    minutes: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stats = db.query(StudentStats).filter(
        StudentStats.student_id == current_user.id
    ).first()

    if not stats:
        raise HTTPException(status_code=404, detail="لا توجد إحصائيات")

    stats.total_time_minutes += minutes
    db.commit()

    return {
        "message": "تم تحديث وقت الاستخدام",
        "total_time_minutes": stats.total_time_minutes
    }

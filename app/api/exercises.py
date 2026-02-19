from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import json

from app.database import get_db
from app.models.exercise import Exercise, ExerciseType
from app.models.progress import ExerciseAttempt, StudentStats
from app.models.user import User
from app.core.dependencies import get_current_user, get_current_teacher

router = APIRouter(prefix="/api/exercises", tags=["Exercises"])


# ==============================
# تمارين خاصة بكلمة محددة
# ==============================
@router.get("/vocabulary/{vocab_id}")
def get_exercises_by_vocabulary(
    vocab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exercises = db.query(Exercise).filter(
        Exercise.vocabulary_id == vocab_id,
        Exercise.is_active == True
    ).all()
    if not exercises:
        raise HTTPException(status_code=404, detail="لا توجد تمارين لهذه الكلمة")
    return exercises


# ==============================
# تمارين عامة (حسب كتاب أو مستوى)
# ==============================
@router.get("/general")
def get_general_exercises(
    book_id: Optional[int] = None,
    difficulty: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Exercise).filter(Exercise.is_active == True)

    if book_id:
        query = query.filter(Exercise.book_id == book_id)
    if difficulty:
        query = query.filter(Exercise.difficulty == difficulty)

    exercises = query.all()
    if not exercises:
        raise HTTPException(status_code=404, detail="لا توجد تمارين")
    return exercises


# ==============================
# إضافة تمرين (أستاذ فقط)
# ==============================
@router.post("/add")
def add_exercise(
    question: str,
    exercise_type: ExerciseType,
    correct_answer: str,
    difficulty: str = "medium",
    options: Optional[str] = None,       # JSON string: ["خيار1","خيار2","خيار3","خيار4"]
    explanation: Optional[str] = None,
    vocabulary_id: Optional[int] = None, # تمرين خاص بكلمة
    book_id: Optional[int] = None,       # تمرين عام
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    # يجب أن يكون مرتبط بكلمة أو بكتاب
    if not vocabulary_id and not book_id:
        raise HTTPException(
            status_code=400,
            detail="يجب تحديد كلمة (vocabulary_id) أو كتاب (book_id) للتمرين"
        )

    exercise = Exercise(
        question=question,
        exercise_type=exercise_type,
        correct_answer=correct_answer,
        difficulty=difficulty,
        options=options,
        explanation=explanation,
        vocabulary_id=vocabulary_id,
        book_id=book_id,
        created_by_user_id=current_user.id
    )
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    return {"message": "تمت إضافة التمرين بنجاح", "exercise": exercise}


# ==============================
# حل تمرين وحساب النقاط
# ==============================
@router.post("/{exercise_id}/submit")
def submit_answer(
    exercise_id: int,
    answer: str,
    time_spent: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # جلب التمرين
    exercise = db.query(Exercise).filter(
        Exercise.id == exercise_id,
        Exercise.is_active == True
    ).first()
    if not exercise:
        raise HTTPException(status_code=404, detail="التمرين غير موجود")

    # التحقق من الإجابة
    is_correct = answer.strip() == exercise.correct_answer.strip()

    # حساب النقاط
    points = 0
    if is_correct:
        if exercise.difficulty == "easy":   points = 5
        elif exercise.difficulty == "medium": points = 10
        elif exercise.difficulty == "hard":   points = 20

    # حفظ المحاولة
    attempt = ExerciseAttempt(
        student_id=current_user.id,
        exercise_id=exercise_id,
        submitted_answer=answer,
        is_correct=is_correct,
        points_earned=points,
        time_spent=time_spent
    )
    db.add(attempt)

    # تحديث إحصائيات الطالب
    stats = db.query(StudentStats).filter(
        StudentStats.student_id == current_user.id
    ).first()

    if stats:
        stats.total_exercises_completed += 1
        stats.total_points += points
        if is_correct:
            stats.correct_answers += 1
        else:
            stats.wrong_answers += 1
    
    db.commit()

    return {
        "is_correct": is_correct,
        "correct_answer": exercise.correct_answer if not is_correct else None,
        "explanation": exercise.explanation,
        "points_earned": points,
        "message": "إجابة صحيحة! 🎉" if is_correct else "إجابة خاطئة، حاول مرة أخرى"
    }


# ==============================
# سجل محاولات الطالب
# ==============================
@router.get("/my/attempts")
def get_my_attempts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    attempts = db.query(ExerciseAttempt).filter(
        ExerciseAttempt.student_id == current_user.id
    ).all()
    return attempts

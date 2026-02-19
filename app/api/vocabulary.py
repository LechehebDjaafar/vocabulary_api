from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db
from app.models.vocabulary import Vocabulary
from app.models.book import Book, GradeLevel, Subject
from app.models.progress import StudentProgress, Favorite
from app.models.user import User
from app.core.dependencies import get_current_user, get_current_teacher

router = APIRouter(prefix="/api/vocabulary", tags=["Vocabulary"])


# ==============================
# بحث عن كلمة (بسيط)
# ==============================
@router.get("/search")
def search_word(
    word: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    results = db.query(Vocabulary).filter(
        Vocabulary.word.contains(word),
        Vocabulary.is_active == True
    ).all()

    if not results:
        raise HTTPException(status_code=404, detail="لم يتم العثور على الكلمة")

    # تسجيل البحث في التقدم
    for result in results:
        progress = db.query(StudentProgress).filter(
            StudentProgress.student_id == current_user.id,
            StudentProgress.vocabulary_id == result.id
        ).first()

        if progress:
            progress.search_count += 1
        else:
            progress = StudentProgress(
                student_id=current_user.id,
                vocabulary_id=result.id,
                search_count=1
            )
            db.add(progress)

    db.commit()
    return results


# ==============================
# بحث متقدم
# ==============================
@router.get("/advanced-search")
def advanced_search(
    word: Optional[str] = None,
    grade_level: Optional[GradeLevel] = None,
    subject: Optional[Subject] = None,
    lesson_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Vocabulary).join(Book).filter(Vocabulary.is_active == True)

    if word:
        query = query.filter(Vocabulary.word.contains(word))
    if grade_level:
        query = query.filter(Book.grade_level == grade_level)
    if subject:
        query = query.filter(Book.subject == subject)
    if lesson_name:
        query = query.filter(Vocabulary.lesson_name.contains(lesson_name))

    results = query.all()

    if not results:
        raise HTTPException(status_code=404, detail="لا توجد نتائج")

    return results


# ==============================
# تفاصيل كلمة محددة
# ==============================
@router.get("/{vocab_id}")
def get_vocabulary(
    vocab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    vocab = db.query(Vocabulary).filter(
        Vocabulary.id == vocab_id,
        Vocabulary.is_active == True
    ).first()

    if not vocab:
        raise HTTPException(status_code=404, detail="الكلمة غير موجودة")

    return vocab


# ==============================
# إضافة كلمة جديدة (أستاذ فقط)
# ==============================
@router.post("/add")
def add_vocabulary(
    word: str,
    meanings: str,
    book_id: int,
    examples: Optional[str] = None,
    context: Optional[str] = None,
    root: Optional[str] = None,
    lesson_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    # التحقق من وجود الكتاب
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="الكتاب غير موجود")

    new_vocab = Vocabulary(
        word=word,
        meanings=meanings,
        examples=examples,
        context=context,
        root=root,
        lesson_name=lesson_name,
        book_id=book_id,
        added_by_user_id=current_user.id
    )
    db.add(new_vocab)
    db.commit()
    db.refresh(new_vocab)

    return {"message": "تمت إضافة الكلمة بنجاح", "vocabulary": new_vocab}


# ==============================
# تعديل كلمة (أستاذ فقط)
# ==============================
@router.put("/{vocab_id}")
def update_vocabulary(
    vocab_id: int,
    meanings: Optional[str] = None,
    examples: Optional[str] = None,
    context: Optional[str] = None,
    root: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_teacher)
):
    vocab = db.query(Vocabulary).filter(Vocabulary.id == vocab_id).first()
    if not vocab:
        raise HTTPException(status_code=404, detail="الكلمة غير موجودة")

    if meanings: vocab.meanings = meanings
    if examples: vocab.examples = examples
    if context:  vocab.context = context
    if root:     vocab.root = root

    db.commit()
    return {"message": "تم تعديل الكلمة بنجاح"}


# ==============================
# إضافة/حذف من المفضلة
# ==============================
@router.post("/{vocab_id}/favorite")
def toggle_favorite(
    vocab_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(Favorite).filter(
        Favorite.student_id == current_user.id,
        Favorite.vocabulary_id == vocab_id
    ).first()

    if existing:
        db.delete(existing)
        db.commit()
        return {"message": "تم حذف الكلمة من المفضلة", "favorited": False}
    else:
        fav = Favorite(student_id=current_user.id, vocabulary_id=vocab_id)
        db.add(fav)
        db.commit()
        return {"message": "تمت إضافة الكلمة للمفضلة", "favorited": True}


# ==============================
# قائمة المفضلة
# ==============================
@router.get("/my/favorites")
def get_favorites(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    favorites = db.query(Favorite).filter(
        Favorite.student_id == current_user.id
    ).all()

    return favorites

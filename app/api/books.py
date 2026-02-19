from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.book import Book, GradeLevel, Subject
from app.models.user import User
from app.core.dependencies import get_current_user, get_current_admin

router = APIRouter(prefix="/api/books", tags=["Books"])


# ==============================
# قائمة كل الكتب
# ==============================
@router.get("/")
def get_all_books(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    books = db.query(Book).filter(Book.is_active == True).all()
    if not books:
        raise HTTPException(status_code=404, detail="لا توجد كتب")
    return books


# ==============================
# كتب حسب المستوى الدراسي
# ==============================
@router.get("/grade/{grade_level}")
def get_books_by_grade(
    grade_level: GradeLevel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    books = db.query(Book).filter(
        Book.grade_level == grade_level,
        Book.is_active == True
    ).all()
    if not books:
        raise HTTPException(status_code=404, detail="لا توجد كتب لهذا المستوى")
    return books


# ==============================
# كتب حسب المادة
# ==============================
@router.get("/subject/{subject}")
def get_books_by_subject(
    subject: Subject,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    books = db.query(Book).filter(
        Book.subject == subject,
        Book.is_active == True
    ).all()
    if not books:
        raise HTTPException(status_code=404, detail="لا توجد كتب لهذه المادة")
    return books


# ==============================
# تفاصيل كتاب محدد
# ==============================
@router.get("/{book_id}")
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    book = db.query(Book).filter(
        Book.id == book_id,
        Book.is_active == True
    ).first()
    if not book:
        raise HTTPException(status_code=404, detail="الكتاب غير موجود")
    return book


# ==============================
# إضافة كتاب (مدير فقط)
# ==============================
@router.post("/")
def add_book(
    title: str,
    subject: Subject,
    grade_level: GradeLevel,
    description: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    # التحقق من عدم وجود نفس الكتاب
    existing = db.query(Book).filter(
        Book.title == title,
        Book.grade_level == grade_level,
        Book.subject == subject
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="هذا الكتاب موجود مسبقاً")

    book = Book(
        title=title,
        subject=subject,
        grade_level=grade_level,
        description=description
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return {"message": "تمت إضافة الكتاب بنجاح", "book": book}


# ==============================
# تعطيل كتاب قديم (مدير فقط)
# ==============================
@router.delete("/{book_id}")
def deactivate_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="الكتاب غير موجود")

    book.is_active = False
    db.commit()
    return {"message": f"تم إيقاف الكتاب: {book.title}"}

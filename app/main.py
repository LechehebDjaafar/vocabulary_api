from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.database import engine, Base
from app.api import auth, vocabulary

# إنشاء التطبيق
app = FastAPI(
    title="Smart Interactive Dictionary API",
    description="API for Smart Interactive Dictionary - Middle School Algeria",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI
    redoc_url="/redoc"      # ReDoc
)

# CORS (للسماح للـ Frontend بالاتصال)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # في الإنتاج حدد الدومين
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# إنشاء مجلد الرفع
os.makedirs("uploads/teacher_cards", exist_ok=True)

# ربط الـ APIs
app.include_router(auth.router)
app.include_router(vocabulary.router)
from app.api import auth, vocabulary, books   # أضف books هنا

# وأضف هذا السطر بعد include_router الموجودة:
app.include_router(books.router)
from app.api import auth, vocabulary, books, exercises  # أضف exercises

app.include_router(exercises.router)  # أضف هذا السطر

from app.api import auth, vocabulary, books, exercises, student

app.include_router(student.router)

from app.api import auth, vocabulary, books, exercises, student, teacher

app.include_router(teacher.router)
from app.api import auth, vocabulary, books, exercises, student, teacher, admin

app.include_router(admin.router)


# الصفحة الرئيسية
@app.get("/")
def root():
    return {
        "message": "Smart Dictionary API is running!",
        "docs": "/docs",
        "version": "1.0.0",
        "company": "justStart",
        "developer": "Djaafar Lecheheb"
    }

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# إنشاء المحرك
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False}  # ضروري لـ SQLite فقط
)

# إنشاء الجلسة
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class للـ Models
Base = declarative_base()

# Dependency للحصول على database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

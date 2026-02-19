"""
نص لتهيئة قاعدة البيانات وإنشاء النماذج
"""
from app.database import Base, engine
from app.models import User, Vocabulary, Book, Exercise, Progress

def init_db():
    """إنشاء جميع جداول قاعدة البيانات"""
    Base.metadata.create_all(bind=engine)
    print("✅ تم إنشاء جميع الجداول بنجاح!")

if __name__ == "__main__":
    init_db()

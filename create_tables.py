from app.database import engine, Base
from app.models import *  # استيراد كل الـ Models

# إنشاء كل الجداول
Base.metadata.create_all(bind=engine)

print("✅ تم إنشاء جميع الجداول بنجاح!")

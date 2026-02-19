from app.database import SessionLocal
from app.models.book import Book, GradeLevel, Subject
from app.models.vocabulary import Vocabulary

db = SessionLocal()

# ==============================
# إضافة كتاب تجريبي
# ==============================
book = Book(
    title="كتاب اللغة العربية - السنة الأولى متوسط",
    subject=Subject.ARABIC,
    grade_level=GradeLevel.FIRST_MIDDLE,
    description="الكتاب المدرسي للغة العربية للسنة الأولى متوسط"
)
db.add(book)
db.commit()
db.refresh(book)
print(f"✅ تمت إضافة الكتاب: {book.title} (id={book.id})")

# ==============================
# إضافة مفردات تجريبية
# ==============================
words = [
    {
        "word": "الفصاحة",
        "meanings": "جودة التعبير وحسن البيان باللغة العربية",
        "examples": "يتميز الشاعر بفصاحة لسانه",
        "context": "كانت الفصاحة من أهم صفات العرب في الجاهلية",
        "root": "فصح",
        "lesson_name": "الدرس الأول - اللغة والبيان"
    },
    {
        "word": "الاستعارة",
        "meanings": "مجاز لغوي يُستعار فيه لفظ لمعنى آخر لوجود مشابهة بينهما",
        "examples": "رأيت أسداً يخطب في الناس (يقصد رجلاً شجاعاً)",
        "context": "الاستعارة من أجمل أساليب البلاغة العربية",
        "root": "عير",
        "lesson_name": "الدرس الثاني - البلاغة"
    },
    {
        "word": "المجاز",
        "meanings": "استخدام الكلمة في غير معناها الحقيقي لعلاقة بينهما",
        "examples": "يد الدهر أصابتني (أي الزمن)",
        "context": "يُكثر الشعراء من استخدام المجاز في قصائدهم",
        "root": "جوز",
        "lesson_name": "الدرس الثاني - البلاغة"
    },
    {
        "word": "التشبيه",
        "meanings": "عقد مقارنة بين شيئين يشتركان في صفة أو أكثر",
        "examples": "العلم كالنور يضيء الطريق",
        "context": "التشبيه يجعل الكلام أكثر وضوحاً وجمالاً",
        "root": "شبه",
        "lesson_name": "الدرس الثالث - التشبيه"
    },
    {
        "word": "الكناية",
        "meanings": "لفظ أُطلق وأُريد به لازم معناه مع جواز إرادة المعنى الأصلي",
        "examples": "فلان طويل النجاد (يعني طويل القامة)",
        "context": "الكناية أبلغ من التصريح في كثير من الأحيان",
        "root": "كنى",
        "lesson_name": "الدرس الرابع - الكناية"
    }
]

for w in words:
    vocab = Vocabulary(
        word=w["word"],
        meanings=w["meanings"],
        examples=w["examples"],
        context=w["context"],
        root=w["root"],
        lesson_name=w["lesson_name"],
        book_id=book.id
    )
    db.add(vocab)

db.commit()
print(f"✅ تمت إضافة {len(words)} مفردات تجريبية!")
print("\n🚀 قاعدة البيانات جاهزة للاختبار!")
db.close()

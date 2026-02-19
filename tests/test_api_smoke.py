from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register_login_and_search():
    # 1) Register
    email = "smoke@test.com"
    password = "test1234"

    r = client.post("/api/auth/register", json={
        "first_name": "Smoke",
        "last_name": "Test",
        "email": email,
        "password": password,
        "confirm_password": password
    })

    # لو الإيميل موجود من قبل، نتجاوز (لأن هذا Smoke Test)
    assert r.status_code in (200, 400)

    # 2) Login (form)
    r = client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert token

    # 3) Call protected endpoint
    headers = {"Authorization": f"Bearer {token}"}
    r = client.get("/api/auth/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == email

    # 4) Vocabulary search (requires token)
    r = client.get("/api/vocabulary/search", params={"word": "الفصاحة"}, headers=headers)
    # لو seed_data لم يُشغّل يرجع 404، لذلك نقبل الاثنين
    assert r.status_code in (200, 404)
def test_books_api():
    # Login أولاً
    r = client.post(
        "/api/auth/login",
        data={"username": "smoke@test.com", "password": "test1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # جلب كل الكتب
    r = client.get("/api/books/", headers=headers)
    assert r.status_code in (200, 404)

    # كتب المستوى الأول
    r = client.get("/api/books/grade/1am", headers=headers)
    assert r.status_code in (200, 404)

    # تفاصيل كتاب
    r = client.get("/api/books/1", headers=headers)
    assert r.status_code in (200, 404)

    print("✅ Books API tests passed!")
def test_exercises_api():
    # Login
    r = client.post(
        "/api/auth/login",
        data={"username": "smoke@test.com", "password": "test1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # تمارين كلمة
    r = client.get("/api/exercises/vocabulary/1", headers=headers)
    assert r.status_code in (200, 404)

    # تمارين عامة
    r = client.get("/api/exercises/general", headers=headers)
    assert r.status_code in (200, 404)

    # سجل المحاولات
    r = client.get("/api/exercises/my/attempts", headers=headers)
    assert r.status_code == 200

    print("✅ Exercises API tests passed!")
def test_student_progress_api():
    # Login
    r = client.post(
        "/api/auth/login",
        data={"username": "smoke@test.com", "password": "test1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # إحصائيات الطالب
    r = client.get("/api/student/my/stats", headers=headers)
    assert r.status_code in (200, 404)

    # Leaderboard
    r = client.get("/api/student/leaderboard", headers=headers)
    assert r.status_code == 200
    assert "leaderboard" in r.json()

    # تقدم الكلمات
    r = client.get("/api/student/my/progress", headers=headers)
    assert r.status_code == 200

    print("✅ Student Progress API tests passed!")


def test_teacher_api():
    # Teacher APIs تحتاج أستاذ معتمد
    # نختبر فقط أن الـ endpoints موجودة وترفض غير الأستاذ

    # Login كطالب عادي
    r = client.post(
        "/api/auth/login",
        data={"username": "smoke@test.com", "password": "test1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # طالب عادي يحاول الوصول لـ Teacher API → يجب أن يرفض (403)
    r = client.get("/api/teacher/students", headers=headers)
    assert r.status_code == 403

    # قائمة الطلاب المعلقين
    r = client.get("/api/teacher/pending-teachers", headers=headers)
    assert r.status_code == 403

    print("✅ Teacher API protection works!")
def test_admin_api():
    # طالب عادي يحاول الوصول → يجب أن يرفض (403)
    r = client.post(
        "/api/auth/login",
        data={"username": "smoke@test.com", "password": "test1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = r.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # طالب لا يملك صلاحية Admin
    r = client.get("/api/admin/users", headers=headers)
    assert r.status_code == 403

    r = client.get("/api/admin/dashboard", headers=headers)
    assert r.status_code == 403

    r = client.get("/api/admin/notifications", headers=headers)
    assert r.status_code == 403

    print("✅ Admin API protection works!")

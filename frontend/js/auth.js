// ─── Register ────────────────────────────────────────────────
async function register(event) {
    event.preventDefault();
    const data = {
        first_name: document.getElementById("first_name").value,
        last_name:  document.getElementById("last_name").value,
        email:      document.getElementById("email").value,
        password:   document.getElementById("password").value,
        confirm_password: document.getElementById("confirm_password").value
    };

    try {
        const res = await fetch(`${API_URL}/api/auth/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        const result = await res.json();
        if (res.ok) {
            showAlert("تم إنشاء حسابك بنجاح! سجّل الدخول الآن", "success");
            setTimeout(() => showLogin(), 1500);
        } else {
            showAlert(result.detail || "حدث خطأ", "error");
        }
    } catch (e) {
        showAlert("تعذّر الاتصال بالسيرفر", "error");
    }
}

// ─── Login ───────────────────────────────────────────────────
async function login(event) {
    event.preventDefault();
    const formData = new FormData();
    formData.append("username", document.getElementById("login_email").value);
    formData.append("password", document.getElementById("login_password").value);

    try {
        const res = await fetch(`${API_URL}/api/auth/login`, {
            method: "POST",
            body: formData
        });
        const result = await res.json();
        if (res.ok) {
            localStorage.setItem("access_token", result.access_token);
            localStorage.setItem("user", JSON.stringify(result.user));
            showAlert("تم تسجيل الدخول بنجاح!", "success");
            setTimeout(() => window.location.href = "dashboard.html", 1000);
        } else {
            showAlert(result.detail || "الإيميل أو كلمة المرور غير صحيحة", "error");
        }
    } catch (e) {
        showAlert("تعذّر الاتصال بالسيرفر", "error");
    }
}

// ─── Show/Hide Forms ─────────────────────────────────────────
function showLogin() {
    document.getElementById("login-form").style.display = "block";
    document.getElementById("register-form").style.display = "none";
    document.getElementById("tab-login").classList.add("active");
    document.getElementById("tab-register").classList.remove("active");
}

function showRegister() {
    document.getElementById("login-form").style.display = "none";
    document.getElementById("register-form").style.display = "block";
    document.getElementById("tab-login").classList.remove("active");
    document.getElementById("tab-register").classList.add("active");
}

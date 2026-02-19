// ─── API Configuration ───────────────────────────────────────
// غيّر هذا الرابط عند الاستضافة
const API_URL = "http://127.0.0.1:8000";

// ─── Helper: Get Token ───────────────────────────────────────
function getToken() {
    return localStorage.getItem("access_token");
}

// ─── Helper: Auth Headers ────────────────────────────────────
function authHeaders() {
    return {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${getToken()}`
    };
}

// ─── Helper: Check Login ─────────────────────────────────────
function requireLogin() {
    if (!getToken()) {
        window.location.href = "index.html";
    }
}

// ─── Helper: Logout ──────────────────────────────────────────
function logout() {
    localStorage.clear();
    window.location.href = "index.html";
}

// ─── Helper: Show Alert ──────────────────────────────────────
function showAlert(message, type = "success") {
    const alertBox = document.getElementById("alert");
    if (!alertBox) return;
    alertBox.className = `alert alert-${type}`;
    alertBox.textContent = message;
    alertBox.style.display = "block";
    setTimeout(() => alertBox.style.display = "none", 4000);
}

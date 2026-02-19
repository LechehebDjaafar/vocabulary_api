// ─── Load Student Stats ──────────────────────────────────────
async function loadStats() {
    try {
        const res = await fetch(`${API_URL}/api/student/my/stats`, {
            headers: authHeaders()
        });
        if (!res.ok) return;
        const data = await res.json();
        const s = data.stats;

        document.getElementById("stat-points").textContent     = s.total_points || 0;
        document.getElementById("stat-exercises").textContent  = s.total_exercises_completed || 0;
        document.getElementById("stat-correct").textContent    = s.correct_answers || 0;
        document.getElementById("stat-rate").textContent       = (s.success_rate || 0) + "%";
    } catch (e) {}
}

// ─── Load Leaderboard ─────────────────────────────────────────
async function loadLeaderboard() {
    const lbDiv = document.getElementById("leaderboard-list");
    if (!lbDiv) return;

    try {
        const res = await fetch(`${API_URL}/api/student/leaderboard?limit=10`, {
            headers: authHeaders()
        });
        const data = await res.json();

        if (data.leaderboard.length === 0) {
            lbDiv.innerHTML = '<p class="no-results">لا يوجد ترتيب بعد</p>';
            return;
        }

        lbDiv.innerHTML = data.leaderboard.map(s => `
            <div class="lb-row ${s.is_me ? 'lb-me' : ''}">
                <span class="lb-rank">${getRankIcon(s.rank)}</span>
                <span class="lb-name">${s.name} ${s.is_me ? '(أنا)' : ''}</span>
                <span class="lb-points">${s.total_points} نقطة</span>
                <span class="lb-exercises">${s.exercises_completed} تمرين</span>
            </div>
        `).join("");
    } catch (e) {}
}

function getRankIcon(rank) {
    if (rank === 1) return "🥇";
    if (rank === 2) return "🥈";
    if (rank === 3) return "🥉";
    return `#${rank}`;
}

// ─── Load User Info in Navbar ─────────────────────────────────
function loadUserInfo() {
    const user = JSON.parse(localStorage.getItem("user") || "{}");
    const nameEl = document.getElementById("user-name");
    const roleEl = document.getElementById("user-role");
    if (nameEl) nameEl.textContent = `${user.first_name || ""} ${user.last_name || ""}`;
    if (roleEl) roleEl.textContent = translateRole(user.role);
}

function translateRole(role) {
    const roles = { student: "تلميذ", teacher: "أستاذ", admin: "مدير" };
    return roles[role] || role;
}

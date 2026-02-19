// ─── Search Vocabulary ───────────────────────────────────────
async function searchWord(event) {
    event.preventDefault();
    const word = document.getElementById("search_input").value.trim();
    if (!word) return;

    const resultsDiv = document.getElementById("results");
    resultsDiv.innerHTML = '<p class="loading">جاري البحث...</p>';

    try {
        const res = await fetch(`${API_URL}/api/vocabulary/search?word=${encodeURIComponent(word)}`, {
            headers: authHeaders()
        });
        const data = await res.json();

        if (res.ok && data.length > 0) {
            resultsDiv.innerHTML = data.map(v => renderWordCard(v)).join("");
        } else {
            resultsDiv.innerHTML = '<p class="no-results">لم يتم العثور على نتائج</p>';
        }
    } catch (e) {
        resultsDiv.innerHTML = '<p class="no-results">تعذّر الاتصال بالسيرفر</p>';
    }
}

// ─── Render Word Card ─────────────────────────────────────────
function renderWordCard(vocab) {
    return `
    <div class="word-card">
        <div class="word-header">
            <h2 class="word-title">${vocab.word}</h2>
            <button class="fav-btn" onclick="toggleFavorite(${vocab.id}, this)" title="إضافة للمفضلة">
                ♥
            </button>
        </div>
        <div class="word-body">
            <div class="word-section">
                <span class="label">المعنى:</span>
                <p>${vocab.meanings}</p>
            </div>
            ${vocab.examples ? `
            <div class="word-section">
                <span class="label">مثال:</span>
                <p class="example">"${vocab.examples}"</p>
            </div>` : ""}
            ${vocab.context ? `
            <div class="word-section">
                <span class="label">السياق:</span>
                <p>${vocab.context}</p>
            </div>` : ""}
            ${vocab.root ? `
            <div class="word-section">
                <span class="label">الجذر:</span>
                <span class="root-badge">${vocab.root}</span>
            </div>` : ""}
            ${vocab.lesson_name ? `
            <div class="word-section">
                <span class="label">الدرس:</span>
                <span class="lesson-badge">${vocab.lesson_name}</span>
            </div>` : ""}
        </div>
    </div>`;
}

// ─── Toggle Favorite ──────────────────────────────────────────
async function toggleFavorite(vocabId, btn) {
    try {
        const res = await fetch(`${API_URL}/api/vocabulary/${vocabId}/favorite`, {
            method: "POST",
            headers: authHeaders()
        });
        const data = await res.json();
        if (res.ok) {
            btn.classList.toggle("favorited", data.favorited);
            showAlert(data.message, "success");
        }
    } catch (e) {
        showAlert("تعذّر التنفيذ", "error");
    }
}

// ─── Load Favorites ───────────────────────────────────────────
async function loadFavorites() {
    const favDiv = document.getElementById("favorites-list");
    if (!favDiv) return;

    try {
        const res = await fetch(`${API_URL}/api/vocabulary/my/favorites`, {
            headers: authHeaders()
        });
        const data = await res.json();
        if (res.ok && data.length > 0) {
            favDiv.innerHTML = data.map(f => `
                <span class="fav-tag" onclick="quickSearch('${f.vocabulary_id}')">
                    ♥ ${f.vocabulary_id}
                </span>
            `).join("");
        } else {
            favDiv.innerHTML = '<p class="no-results">لا توجد كلمات في المفضلة بعد</p>';
        }
    } catch (e) {}
}

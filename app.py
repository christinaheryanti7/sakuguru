import streamlit as st
from streamlit_option_menu import option_menu

from database import init_db
from auth import login_page
from pages_content.home import show_home
from pages_content.materi import page_materi
from pages_content.bank_soal_guru import page_bank_soal_guru
from pages_content.kuis_siswa import page_kuis_siswa
from pages_content.games.page import page_games

st.set_page_config(page_title="SakuGuru", page_icon="🎒", layout="wide", initial_sidebar_state="expanded")

# Inisialisasi database SQLite lokal otomatis (cepat, tanpa internet)
init_db()


def inject_custom_css():
    """
    CSS global SakuGuru -- tema standar website (terang, kontras tinggi,
    profesional), BUKAN tema playful Duolingo.

    Perbaikan dibanding versi sebelumnya, berdasar bukti visual dari screenshot:
    1. AUTOFILL BROWSER (penyebab utama kotak nama/username jadi navy gelap
       dengan teks putih): Chrome/Edge memakai mekanisme internal khusus
       (pseudo-class -webkit-autofill) untuk mewarnai field yang di-autofill,
       yang TIDAK bisa ditimpa lewat `background-color`/`color` biasa --
       harus lewat trik `-webkit-box-shadow inset` + `-webkit-text-fill-color`.
       Ini ditangani di bagian (2) di bawah.
    2. Base theme sekarang sudah diset di `.streamlit/config.toml` (theme.base
       = "light" + palet warna eksplisit), jadi komponen bawaan Streamlit
       (input, radio, selectbox, alert) dibangun terang sejak awal -- CSS di
       sini hanya lapisan penguat/fallback, bukan lagi andalan utama.
    3. Palet warna diganti total dari Duolingo (biru cerah/hijau neon, sangat
       rounded, shadow tebal) menjadi palet standar website profesional:
       slate/navy untuk teks, biru #2563EB untuk aksen, radius sedang, shadow
       tipis.
    """
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', sans-serif !important;
        }
        [data-testid="stSidebarNav"] {display: none;}
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #F8FAFC !important;
            color-scheme: light !important;
        }

        /* ===========================================================
           0) ANIMASI GLOBAL -- setiap halaman/menu yang dimuat tampil
              dengan fade+slide halus (bukan langsung "meloncat" kaku),
              dan setiap widget/kartu punya transisi hover yang konsisten
              di seluruh aplikasi.
           =========================================================== */
        @keyframes pageFadeIn {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }
        [data-testid="stAppViewContainer"] .main .block-container {
            animation: pageFadeIn 0.35s ease-out both;
        }
        [data-testid="stVerticalBlockBorderWrapper"],
        .stTabs, .stExpander, .stTextInput, .stSelectbox, .stTextArea,
        .stDataFrame, .stImage, .stAlert {
            animation: pageFadeIn 0.3s ease-out both;
        }
        * { scroll-behavior: smooth; }

        /* ===========================================================
           1) KONTRAS TEKS UTAMA -- PAKSA GELAP (fallback/penguat)
           =========================================================== */
        h1, h2, h3, h4, h5, h6,
        p, span, small, li, label,
        .stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stMarkdownContainer"] span,
        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        [data-testid="stWidgetLabel"] span,
        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"],
        .stRadio label,
        .stRadio [data-testid="stMarkdownContainer"] p,
        [data-testid="stRadio"] label p,
        [data-testid="stRadio"] label span,
        .stCheckbox label,
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span,
        section[data-testid="stSidebar"] label {
            color: #0F172A !important;
            font-weight: 600 !important;
        }
        h1, h2, h3 { font-weight: 800 !important; }

        button[data-baseweb="tab"],
        button[data-baseweb="tab"] p,
        button[data-baseweb="tab"] div {
            color: #64748B !important;
            font-weight: 700 !important;
        }
        button[aria-selected="true"],
        button[aria-selected="true"] p,
        button[aria-selected="true"] div {
            color: #2563EB !important;
        }

        /* ===========================================================
           2) FORM: INPUT PUTIH, TEKS HITAM PEKAT, PLACEHOLDER KONTRAS,
              + FIX AUTOFILL BROWSER (root cause bug navy-box)
           =========================================================== */
        input[type="text"], input[type="password"], input[type="number"],
        textarea,
        .stTextInput input, .stTextArea textarea, .stNumberInput input {
            background-color: #FFFFFF !important;
            color: #1A1A1A !important;
            font-weight: 600 !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 8px !important;
        }
        input::placeholder, textarea::placeholder {
            color: #64748B !important;
            opacity: 1 !important;
        }
        input:focus, textarea:focus {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
        }

        /* --- FIX KHUSUS AUTOFILL (Chrome/Edge) ---
           Browser memakai UA-styling internal utk field autofill yang TIDAK
           bisa ditimpa via color/background-color biasa. Wajib pakai trik
           box-shadow inset + text-fill-color di bawah ini. */
        input:-webkit-autofill,
        input:-webkit-autofill:hover,
        input:-webkit-autofill:focus,
        input:-webkit-autofill:active {
            -webkit-text-fill-color: #1A1A1A !important;
            -webkit-box-shadow: 0 0 0px 1000px #FFFFFF inset !important;
            box-shadow: 0 0 0px 1000px #FFFFFF inset !important;
            caret-color: #1A1A1A !important;
            transition: background-color 5000s ease-in-out 0s !important;
            font-weight: 600 !important;
        }

        /* Dropdown / selectbox */
        [data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 8px !important;
        }
        [data-baseweb="select"] div, [data-baseweb="select"] span {
            color: #1A1A1A !important;
            font-weight: 600 !important;
        }
        [data-baseweb="select"] [class*="placeholder"] {
            color: #64748B !important;
            opacity: 1 !important;
        }
        [data-baseweb="popover"] li, [data-baseweb="popover"] li *,
        [role="option"], [role="option"] * {
            color: #1A1A1A !important;
            background-color: #FFFFFF !important;
            font-weight: 600 !important;
        }
        [data-baseweb="popover"] li:hover, [role="option"]:hover {
            background-color: #EFF6FF !important;
        }

        /* Radio & checkbox: pastikan bulatan/kotaknya terlihat di light bg */
        [data-baseweb="radio"] div:first-child, [data-baseweb="checkbox"] div:first-child {
            border-color: #94A3B8 !important;
        }

        /* ===========================================================
           3) TOMBOL AKSI -- BIRU STANDAR, TEKS PUTIH, RADIUS SEDANG
           =========================================================== */
        button[data-testid="stFormSubmitButton"],
        button[data-testid="stFormSubmitButton"] p,
        button[data-testid="stFormSubmitButton"] div {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: none !important;
            font-weight: 700 !important;
            border-radius: 8px !important;
            transition: background-color 0.15s ease, transform 0.1s ease, box-shadow 0.15s ease !important;
        }
        button[data-testid="stFormSubmitButton"]:hover {
            background-color: #1D4ED8 !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.25);
        }
        button[data-testid="stFormSubmitButton"]:active { transform: translateY(0); }
        .register-box button[data-testid="stFormSubmitButton"],
        .register-box button[data-testid="stFormSubmitButton"] p {
            background-color: #16A34A !important;
            color: #FFFFFF !important;
        }
        .register-box button[data-testid="stFormSubmitButton"]:hover {
            background-color: #15803D !important;
            box-shadow: 0 4px 10px rgba(22, 163, 74, 0.25);
        }

        .stButton > button {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            font-weight: 700 !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 8px !important;
            transition: border-color 0.15s ease, color 0.15s ease, transform 0.1s ease, box-shadow 0.15s ease !important;
        }
        .stButton > button:hover {
            border-color: #2563EB !important;
            color: #2563EB !important;
            transform: translateY(-1px);
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.12);
        }
        .stButton > button:active { transform: translateY(0); }
        .stButton > button p { color: inherit !important; }
        .stButton > button[kind="primary"],
        .stButton > button[kind="primary"] p {
            background-color: #2563EB !important;
            color: #FFFFFF !important;
            border: none !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #1D4ED8 !important;
            box-shadow: 0 4px 10px rgba(37, 99, 235, 0.3);
        }

        /* ===========================================================
           4) KOTAK NOTIFIKASI -- multi-fallback selector supaya tahan
              terhadap perbedaan versi Streamlit (testid vs class)
           =========================================================== */
        [data-testid="stAlertContentError"], [data-testid="stAlertContentError"] *,
        .stException, .stException * {
            color: #7F1D1D !important;
            font-weight: 700 !important;
        }
        [data-testid="stAlertContentSuccess"], [data-testid="stAlertContentSuccess"] * {
            color: #14532D !important;
            font-weight: 700 !important;
        }
        [data-testid="stAlertContentWarning"], [data-testid="stAlertContentWarning"] * {
            color: #78350F !important;
            font-weight: 700 !important;
        }
        [data-testid="stAlertContentInfo"], [data-testid="stAlertContentInfo"] * {
            color: #1E3A8A !important;
            font-weight: 700 !important;
        }
        /* Fallback generik: kalau testid di atas tidak cocok dgn versi
           streamlit yang dipakai, minimal teks tetap gelap & tebal */
        div.stAlert, div.stAlert p, div.stAlert span, div.stAlert li,
        div[data-testid="stAlert"], div[data-testid="stAlert"] p, div[data-testid="stAlert"] span {
            color: #1F2937 !important;
            font-weight: 700 !important;
        }

        /* ===========================================================
           Komponen visual SakuGuru -- palet standar profesional
           (bukan lagi gradient/bright ala Duolingo)
           =========================================================== */
        .hero-section {
            background: linear-gradient(135deg, #1E293B 0%, #2563EB 100%);
            padding: 2.2rem; border-radius: 16px; color: white; margin-bottom: 1.6rem;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12);
            display: flex; align-items: center; justify-content: space-between; gap: 2rem;
        }
        .hero-badge {
            display:inline-block; background:rgba(255,255,255,0.15); padding:4px 12px; border-radius:6px;
            font-size:0.78rem; font-weight:700 !important; margin-bottom:10px; color:#FFFFFF !important;
        }
        .hero-text { flex: 1; text-align: left; }
        .hero-section h1, .hero-section h1 * { font-size: 2.1rem; font-weight: 800 !important; margin: 0; color: #FFFFFF !important; }
        .hero-section p, .hero-section p * { font-size: 1.0rem; opacity: 0.92; margin-top: 0.6rem !important; line-height: 1.6; color: #FFFFFF !important; font-weight: 500 !important; }
        .hero-image-container { flex: 0 0 auto; display:flex; justify-content:center; }
        .hero-avatar { width: 100px; height: 100px; border-radius: 50%; border: 3px solid rgba(255,255,255,0.5); box-shadow: 0 6px 16px rgba(0,0,0,0.2); }

        .section-title { font-weight: 800 !important; font-size: 1.25rem; color: #0F172A !important; margin: 1.5rem 0 1rem 0; }

        .stat-card {
            background: white; padding: 1.1rem; border-radius: 10px; text-align:center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.04); border: 1px solid #E2E8F0;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            animation: cardPopIn 0.35s ease-out both;
        }
        .stat-card:hover { transform: translateY(-3px); box-shadow: 0 8px 18px rgba(0,0,0,0.08); }
        .stat-card div { color: #0F172A !important; }

        .feature-box {
            background: white; padding: 1.8rem 1.3rem; border-radius: 12px; text-align: center;
            border: 1px solid #E2E8F0 !important; box-shadow: 0 2px 8px rgba(0,0,0,0.03); height: 100%;
            transition: box-shadow 0.2s ease, transform 0.2s ease;
            animation: cardPopIn 0.35s ease-out both;
        }
        .feature-box:hover { box-shadow: 0 10px 22px rgba(0,0,0,0.08); transform: translateY(-3px); }
        .feature-icon { font-size: 1.5rem; margin: 0 auto 1rem auto; display:flex; align-items:center; justify-content:center; width: 48px; height: 48px; border-radius: 10px; }
        .badge-blue { background-color: #EFF6FF; }
        .badge-purple { background-color: #F5F3FF; }
        .badge-green { background-color: #F0FDF4; }
        .feature-box h3 { font-size: 1.15rem; font-weight: 700 !important; color: #0F172A !important; margin-top: 0.4rem; }
        .feature-box p { color: #475569 !important; }

        /* ---------- Materi ---------- */
        .materi-tag { display:inline-block; background:#EFF6FF; color:#1D4ED8 !important; font-size:0.72rem; font-weight:700 !important; padding:3px 10px; border-radius:6px; margin-right:6px; }
        .materi-tag-kelas { display:inline-block; background:#F0FDF4; color:#15803D !important; font-size:0.72rem; font-weight:700 !important; padding:3px 10px; border-radius:6px; }
        .materi-title { font-size:1.1rem; font-weight:800 !important; color:#0F172A !important; margin: 10px 0 6px 0; }
        .yt-btn, .yt-btn * { display:inline-flex; align-items:center; gap:6px; background:#DC2626; color:#FFFFFF !important; padding:8px 16px; border-radius:8px; font-weight:700 !important; font-size:0.82rem; text-decoration:none; margin-top:8px; }
        .yt-btn:hover { background:#B91C1C; }

        /* ---------- Games ---------- */
        @keyframes cardPopIn {
            from { opacity: 0; transform: translateY(12px) scale(0.98); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        /* Bungkus kartu game (st.container(border=True)) -- tinggi seragam
           per baris supaya grid rapi & presisi, dengan animasi masuk halus
           dan efek angkat (lift) saat di-hover. */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.game-card) {
            border-radius: 14px !important;
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
            animation: cardPopIn 0.35s ease-out both;
        }
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.game-card):hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 22px rgba(15, 23, 42, 0.10) !important;
            border-color: #93C5FD !important;
        }
        .game-card { display:flex; flex-direction:column; min-height:168px; animation: cardPopIn 0.35s ease-out both; }
        .game-card-icon { font-size: 2rem; line-height:1; }
        .game-card-title { font-weight:800; color:#0F172A !important; font-size:1.0rem; margin:8px 0 2px 0; }
        .game-card-tag { font-size:0.75rem; color:#1D4ED8 !important; font-weight:700; }
        .game-card-desc { font-size:0.82rem; color:#64748B !important; margin-top:6px; line-height:1.45; flex-grow:1; }
        .game-card-badge { font-size:0.7rem; color:#16A34A !important; font-weight:800; margin-top:8px; }

        /* ---------- Kuis Siswa ---------- */
        .pill-kuis { display:inline-block; background:#DCFCE7; color:#15803D !important; font-weight:800 !important; font-size:0.85rem; padding:5px 14px; border-radius:6px; margin-bottom:6px; }

        /* ---------- Sidebar ---------- */
        section[data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E2E8F0; }
        section[data-testid="stSidebar"] a[data-testid="stMenuItem"],
        section[data-testid="stSidebar"] li {
            transition: background-color 0.15s ease, transform 0.1s ease !important;
        }
        section[data-testid="stSidebar"] a[data-testid="stMenuItem"]:hover {
            transform: translateX(2px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _logout():
    """Membersihkan SELURUH session state pengguna (isolasi sesi & anti data-leak
    antar akun jika komputer dipakai bergantian)."""
    for key in [
        "logged_in", "username", "nama_lengkap", "role", "game_aktif", "edit_game_id", "kuis_state",
        "kuis_link_state", "draft_soal_kuis", "kuis_terakhir_dibuat", "base_url_app",
    ]:
        st.session_state.pop(key, None)


# CSS diinjeksikan lebih dulu, SEBELUM pengecekan status login, supaya
# halaman login/daftar (auth.py) juga ikut mendapat kontras teks yang benar.
inject_custom_css()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.nama_lengkap = None

if not st.session_state.logged_in:
    login_page()
else:
    role = st.session_state.get("role", "siswa")

    with st.sidebar:
        st.markdown("<h2 style='margin-top:0; font-weight:800; color:#0F172A; text-align:center; padding-bottom:0.6rem;'>🎒 SakuGuru</h2>", unsafe_allow_html=True)
        st.markdown(
            f"<p style='text-align:center; color:#475569; font-size:0.85rem; margin-top:-0.6rem;'>"
            f"{'🧑‍🏫 Akun Guru' if role=='guru' else '🎓 Akun Siswa'} — {st.session_state.get('nama_lengkap','')}</p>",
            unsafe_allow_html=True
        )

        if role == "guru":
            options = ["Dashboard Utama", "Materi Pembelajaran", "Bank Soal", "Zona Permainan", "Keluar (Logout)"]
            icons = ["house-door-fill", "journal-richtext", "folder-fill", "joystick", "box-arrow-right"]
        else:
            options = ["Dashboard Utama", "Materi Pembelajaran", "Kuis Interaktif", "Zona Permainan", "Keluar (Logout)"]
            icons = ["house-door-fill", "journal-richtext", "pencil-square", "joystick", "box-arrow-right"]

        menu = option_menu(
            menu_title=None,
            options=options,
            icons=icons,
            default_index=0,
            styles={
                "container": {"padding": "0px!important", "background-color": "transparent"},
                "icon": {"color": "#475569", "font-size": "15px"},
                "nav-link": {
                    "font-size": "14px", "font-weight": "600", "color": "#0F172A", "text-align": "left",
                    "margin": "8px 0px", "padding": "12px 16px", "--hover-color": "#F1F5F9",
                    "transition": "all 0.15s ease", "border-radius": "8px"
                },
                "nav-link-selected": {"background-color": "#EFF6FF", "color": "#1D4ED8", "font-weight": "700"}
            }
        )

    if menu == "Dashboard Utama":
        show_home()
    elif menu == "Materi Pembelajaran":
        page_materi()
    elif menu == "Bank Soal" and role == "guru":
        page_bank_soal_guru()
    elif menu == "Kuis Interaktif" and role == "siswa":
        page_kuis_siswa()
    elif menu == "Zona Permainan":
        page_games()
    elif menu == "Keluar (Logout)":
        _logout()
        st.rerun()

import streamlit as st
from database import hitung_total_materi, hitung_total_soal
from pages_content.games.registry import GAMES
from utils_image import url_avatar


def show_home():
    nama = st.session_state.get("nama_lengkap", "Sahabat SakuGuru")
    role = st.session_state.get("role", "siswa")
    username = st.session_state.get("username", "guest")

    # Statistik REAL-TIME langsung dari database -- otomatis ikut berkurang
    # begitu guru menghapus materi atau soal, TIDAK memakai angka statis lagi.
    try:
        total_materi = hitung_total_materi()
    except Exception:
        total_materi = 0
    try:
        total_soal = hitung_total_soal()
    except Exception:
        total_soal = 0

    sapaan_role = "Guru" if role == "guru" else "Siswa"

    st.markdown(f"""
        <div class="hero-section">
            <div class="hero-text">
                <div class="hero-badge">👋 Halo, {sapaan_role}!</div>
                <h1>Selamat Datang, {nama}!</h1>
                <p>Yuk jelajahi materi seru, kerjakan kuis, dan mainkan {len(GAMES)} game edukatif interaktif
                di SakuGuru — media belajar digital yang cepat, ceria, dan ramah anak.</p>
            </div>
            <div class="hero-image-container">
                <img class="hero-avatar" src="{url_avatar(username)}" alt="Avatar">
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<h3 class='section-title'>✨ Statistik SakuGuru</h3>", unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    stat_items = [
        (s1, "📚", total_materi, "Topik Materi", "#1CB0F6"),
        (s2, "🛠️", total_soal, "Soal di Bank Soal", "#FF9600"),
        (s3, "🎮", len(GAMES), "Mini-Game Seru", "#58CC02"),
    ]
    for col, icon, val, label, warna in stat_items:
        with col:
            st.markdown(f"""
                <div class="stat-card" style="border-top: 5px solid {warna};">
                    <div style="font-size:1.7rem;">{icon}</div>
                    <div style="font-size:1.6rem; font-weight:800; color:#1e293b;">{val}</div>
                    <div style="font-size:0.82rem; color:#64748b; font-weight:600;">{label}</div>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<h3 class='section-title'>🧭 Navigasi Fitur Utama</h3>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    fitur_guru = [
        (col1, "📚", "badge-blue", "Materi Pembelajaran", "Materi tersusun sistematis lengkap dengan rangkuman, gambar, dan video YouTube."),
        (col2, "🛠️", "badge-purple", "Bank Soal", "Buat dan kelola soal kuis untuk dikerjakan siswa."),
        (col3, "🎮", "badge-green", "Zona Permainan", f"{len(GAMES)} game interaktif seru untuk siswa kelas 1-6."),
    ]
    fitur_siswa = [
        (col1, "📚", "badge-blue", "Materi Pembelajaran", "Materi tersusun sistematis lengkap dengan rangkuman, gambar, dan video YouTube."),
        (col2, "📝", "badge-purple", "Kuis Interaktif", "Kerjakan soal dari gurumu, soal otomatis berganti setiap kamu menjawab."),
        (col3, "🎮", "badge-green", "Zona Permainan", f"{len(GAMES)} game interaktif seru untuk kelas 1-6."),
    ]
    fitur = fitur_guru if role == "guru" else fitur_siswa

    for col, icon, badge, judul, desk in fitur:
        with col:
            st.markdown(f"""
                <div class="feature-box">
                    <div class="feature-icon {badge}">{icon}</div>
                    <h3>{judul}</h3>
                    <p style="color:#64748b; font-size:0.9rem; line-height:1.5;">{desk}</p>
                </div>
            """, unsafe_allow_html=True)

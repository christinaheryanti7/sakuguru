import streamlit as st
from database import login_user, daftar_user_baru
from utils_image import url_avatar

def _inject_login_css():
    st.markdown(
        """
        <style>
        header {visibility: hidden !important;}
        footer {visibility: hidden !important;}
        [data-testid="stToolbar"] {visibility: hidden !important;}
        .stApp { background: linear-gradient(160deg, #eff6ff 0%, #f0fdf4 100%) !important; }
        .brand-icon { font-size: 3.6rem; margin-bottom: 0.3rem; }
        .duo-title { font-size: 2.3rem; font-weight: 800; color: #1e3a8a; margin-bottom: 0.2rem; letter-spacing: -0.5px; }
        .duo-subtitle { font-size: 1rem; color: #64748b; font-weight: 600; margin-bottom: 1.6rem; }
        button[data-baseweb="tab"] { font-size: 1rem !important; font-weight: 700 !important; color: #94a3b8 !important; border-bottom-width: 4px !important; }
        button[aria-selected="true"] { color: #1CB0F6 !important; border-bottom-color: #1CB0F6 !important; }
        div[data-testid="stForm"] {
            border: 2px solid #e5e5e5 !important; border-radius: 22px !important; padding: 2rem !important;
            background-color: #ffffff !important; box-shadow: 0 10px 30px rgba(30,58,138,0.06) !important; margin-top: 1.2rem;
        }
        div[data-testid="stTextInput"] label { color: #4b4b4b !important; font-weight: 700 !important; font-size: 0.85rem !important; text-transform: uppercase; letter-spacing: 0.6px; }
        div[data-testid="stTextInput"] input {
            border-radius: 14px !important; border: 2px solid #e5e5e5 !important; padding: 0.7rem 1rem !important;
            background-color: #f8fafc !important; font-weight: 600; font-size: 0.98rem !important;
        }
        div[data-testid="stTextInput"] input:focus { border-color: #1CB0F6 !important; background-color: #ffffff !important; }
        button[data-testid="stFormSubmitButton"] {
            background-color: #1CB0F6 !important; color: white !important; border: none !important;
            border-bottom: 4px solid #1899d6 !important; padding: 0.8rem 2rem !important; border-radius: 16px !important;
            font-weight: 800 !important; font-size: 0.98rem !important; text-transform: uppercase; letter-spacing: 0.5px;
            margin-top: 0.6rem !important; width: 100%;
        }
        button[data-testid="stFormSubmitButton"]:active { transform: translateY(3px) !important; border-bottom: 0px solid #1899d6 !important; }
        .register-box button[data-testid="stFormSubmitButton"] { background-color: #58CC02 !important; border-bottom: 4px solid #46a302 !important; }
        .avatar-preview { text-align:center; margin-bottom: 0.6rem; }
        .avatar-preview img { border-radius: 50%; border: 3px solid #bfdbfe; width: 72px; height: 72px; }
        </style>
        """,
        unsafe_allow_html=True
    )

def login_page():
    _inject_login_css()
    _, col_center, _ = st.columns([1, 1.4, 1])

    with col_center:
        st.markdown(
            """
            <div style="text-align: center; margin-top: 1.6rem;">
                <div class="brand-icon">🎒</div>
                <div class="duo-title">SakuGuru</div>
                <div class="duo-subtitle">Ruang Belajar Ceria untuk Guru & Siswa SD</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        tab_masuk, tab_daftar = st.tabs(["🔒 MASUK", "📝 DAFTAR BARU"])

        # Masuk ke tab_masuk
        with tab_masuk:
            with st.form("form_login"):
                username_input = st.text_input("Nama Pengguna", placeholder="Ketik nama penggunamu...")
                if username_input.strip():
                    st.markdown(
                        f"<div class='avatar-preview'><img src='{url_avatar(username_input.strip())}'></div>",
                        unsafe_allow_html=True
                    )
                password_input = st.text_input("Kata Sandi", type="password", placeholder="Ketik kata sandimu...")
                tombol_masuk = st.form_submit_button("MASUK SEKARANG 🚀")

                if tombol_masuk:
                    if username_input.strip() == "" or password_input == "":
                        st.error("Waduh, kolomnya tidak boleh ada yang kosong ya!")
                    else:
                        user = login_user(username_input.strip(), password_input)
                        if user:
                            st.session_state.logged_in = True
                            st.session_state.username = user["username"]
                            st.session_state.nama_lengkap = user["nama_lengkap"]
                            st.session_state.role = user["role"]
                            st.success(f"Hore! Selamat datang kembali, {user['nama_lengkap']}!")
                            st.rerun()
                        else:
                            st.error("Nama pengguna atau kata sandi salah. Coba cek kembali ya!")

        # Masuk ke tab_daftar (Pindahkan ke sini agar berada dalam scope fungsi)
        with tab_daftar:
            st.markdown('<div class="register-box">', unsafe_allow_html=True)
            with st.form("form_daftar", clear_on_submit=True):
                peran = st.radio("Daftar sebagai:", ["Siswa", "Guru"], horizontal=True)
                nama_lengkap = st.text_input("Nama Lengkap", placeholder="Contoh: Citra Ayu Lestari")
                reg_username = st.text_input("Buat Nama Pengguna", placeholder="Contoh: citra_ayu")
                reg_pwd = st.text_input("Buat Kata Sandi", type="password", placeholder="Gunakan sandi yang aman (min. 6 karakter)...")
                reg_confirm = st.text_input("Konfirmasi Kata Sandi", type="password", placeholder="Ketik ulang kata sandi...")
                tombol_daftar = st.form_submit_button("BUAT AKUN SAKUGURU 🎉")

                if tombol_daftar:
                    if len(reg_pwd) < 6:
                        st.error("Kata sandi minimal 6 karakter demi keamanan akunmu.")
                    elif reg_pwd != reg_confirm:
                        st.error("Kata sandi konfirmasi tidak cocok dengan kata sandi utama!")
                    else:
                        ok, msg = daftar_user_baru(reg_username, nama_lengkap, reg_pwd, peran.lower())
                        if ok:
                            st.success(msg + " Silakan pindah ke tab MASUK.")
                        else:
                            st.error(msg)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown(
                """
                <p style="text-align:center; color:#94a3b8; font-size:0.78rem; margin-top:1.2rem;">
                🔐 Kata sandi disimpan dengan enkripsi PBKDF2 — tidak pernah tersimpan sebagai teks biasa.
                </p>
                """,
                unsafe_allow_html=True
            )
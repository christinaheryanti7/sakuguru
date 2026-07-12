"""
database.py
============
Lapisan database SQLite untuk SakuGuru.

Keamanan:
- Password TIDAK PERNAH disimpan sebagai plaintext. Memakai PBKDF2-HMAC-SHA256
  (bawaan modul `hashlib` Python, tanpa dependensi eksternal) dengan salt acak
  unik per pengguna (`hashlib.pbkdf2_hmac`, 260.000 iterasi -- setara standar
  rekomendasi OWASP untuk PBKDF2-SHA256).
- Setiap akun punya `role` ('guru' atau 'siswa') yang menentukan hak akses
  di level UI (lihat app.py) -- guru mengelola Bank Soal, siswa hanya
  mengerjakan.

Performa:
- 100% lokal (file `data/sakuguru.db`), tanpa panggilan jaringan sama sekali,
  sehingga baca/tulis data berlangsung dalam hitungan milidetik -- penting
  untuk demo lomba yang mengandalkan jaringan venue yang bisa saja lambat.
"""

import sqlite3
import os
import hashlib
import hmac
import secrets
import random
from contextlib import contextmanager

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "sakuguru.db")

PBKDF2_ITERASI = 260_000


# ---------------------------------------------------------------------------
# Utilitas hashing password
# ---------------------------------------------------------------------------
def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    """Mengembalikan (hash_hex, salt_hex). Jika salt tidak diberikan, dibuat baru."""
    if salt is None:
        salt_bytes = secrets.token_bytes(16)
    else:
        salt_bytes = bytes.fromhex(salt)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, PBKDF2_ITERASI)
    return hash_bytes.hex(), salt_bytes.hex()


def verifikasi_password(password: str, hash_tersimpan: str, salt_tersimpan: str) -> bool:
    hash_baru, _ = hash_password(password, salt_tersimpan)
    return hmac.compare_digest(hash_baru, hash_tersimpan)


# ---------------------------------------------------------------------------
# Koneksi & inisialisasi skema
# ---------------------------------------------------------------------------
@contextmanager
def get_conn():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Membuat seluruh tabel yang dibutuhkan aplikasi (idempoten -- aman
    dipanggil berkali-kali setiap kali app di-rerun) lalu melakukan seeding
    data demo sekali saja jika tabel-tabel terkait masih kosong."""
    with get_conn() as conn:
        c = conn.cursor()

        # --- Tabel konfigurasi soal kustom untuk Zona Permainan (Fitur Edit) ---
        c.execute("""
            CREATE TABLE IF NOT EXISTS game_configs (
                game_id TEXT PRIMARY KEY,
                data_json TEXT
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                nama_lengkap TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('guru', 'siswa'))
            )
        """)

        # 1. Update Tabel Bank Soal (Tambah paket_kuis)
        c.execute("""
            CREATE TABLE IF NOT EXISTS bank_soal (
                id_soal TEXT PRIMARY KEY,
                paket_kuis TEXT NOT NULL,
                mapel TEXT NOT NULL,
                kelas TEXT NOT NULL,
                pertanyaan TEXT NOT NULL,
                gambar_url TEXT,
                pilihan_a TEXT NOT NULL,
                pilihan_b TEXT NOT NULL,
                pilihan_c TEXT,
                pilihan_d TEXT,
                jawaban_benar TEXT NOT NULL,
                dibuat_oleh TEXT
            )
        """)

        # 2. Tabel Baru Untuk Materi
        c.execute("""
            CREATE TABLE IF NOT EXISTS materi (
                id_materi INTEGER PRIMARY KEY AUTOINCREMENT,
                judul TEXT NOT NULL,
                mapel TEXT NOT NULL,
                kelas TEXT NOT NULL,
                rangkuman TEXT NOT NULL,
                link_youtube TEXT,
                dibuat_oleh TEXT
            )
        """)

        # --- Skema baru: Kuis via Link & QR Code ---
        c.execute("""
            CREATE TABLE IF NOT EXISTS kuis (
                id_kuis TEXT PRIMARY KEY,
                judul_kuis TEXT NOT NULL,
                mapel TEXT,
                dibuat_oleh TEXT,
                dibuat_pada TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS pertanyaan (
                id_pertanyaan INTEGER PRIMARY KEY AUTOINCREMENT,
                id_kuis TEXT NOT NULL,
                tipe_soal TEXT NOT NULL CHECK(tipe_soal IN ('pilihan_ganda','isian')),
                pertanyaan TEXT NOT NULL,
                pilihan_a TEXT,
                pilihan_b TEXT,
                pilihan_c TEXT,
                pilihan_d TEXT,
                jawaban_benar TEXT NOT NULL,
                FOREIGN KEY (id_kuis) REFERENCES kuis(id_kuis) ON DELETE CASCADE
            )
        """)

        # Pengecekan tabel kosong untuk melakukan seeding data demo
        c.execute("SELECT COUNT(*) n FROM users")
        if c.fetchone()["n"] == 0:
            _seed_akun_demo(c)

        c.execute("SELECT COUNT(*) n FROM bank_soal")
        if c.fetchone()["n"] == 0:
            _seed_bank_soal_demo(c)

        c.execute("SELECT COUNT(*) n FROM materi")
        if c.fetchone()["n"] == 0:
            _seed_materi_demo(c)


# ---------------------------------------------------------------------------
# Fungsi Konfigurasi Soal Kustom Zona Permainan
# ---------------------------------------------------------------------------
def save_game_config(game_id: str, json_data: str):
    """Menyimpan (atau menimpa) data soal kustom sebuah game sebagai teks JSON."""
    with get_conn() as conn:
        conn.execute(
            "REPLACE INTO game_configs (game_id, data_json) VALUES (?, ?)",
            (game_id, json_data),
        )


def get_game_config(game_id: str):
    """Mengembalikan string JSON data soal kustom sebuah game, atau None jika
    guru belum pernah menyimpan kustomisasi untuk game tersebut."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT data_json FROM game_configs WHERE game_id = ?", (game_id,)
        ).fetchone()
        return row["data_json"] if row else None


def hapus_game_config(game_id: str):
    """Mengembalikan game ke data bawaan (default) dengan menghapus kustomisasi guru."""
    with get_conn() as conn:
        conn.execute("DELETE FROM game_configs WHERE game_id = ?", (game_id,))


def _seed_akun_demo(cursor):
    demo_users = [
        ("guru_ani", "Bu Ani Setiawan", "guru123", "guru"),
        ("siswa_budi", "Budi Santoso", "siswa123", "siswa"),
    ]
    for username, nama, pw, role in demo_users:
        h, s = hash_password(pw)
        cursor.execute(
            "INSERT INTO users (username, nama_lengkap, password_hash, salt, role) VALUES (?, ?, ?, ?, ?)",
            (username, nama, h, s, role),
        )


def _seed_bank_soal_demo(cursor):
    contoh = [
        ("Matematika", "Kelas 3", "Berapakah hasil dari 6 x 7?", "40", "42", "48", "36", "B"),
        ("IPAS", "Kelas 4", "Planet yang dijuluki Planet Merah adalah?", "Venus", "Mars", "Jupiter", "Saturnus", "B"),
        ("Bahasa Indonesia", "Kelas 2", "Lawan kata dari 'tinggi' adalah?", "Besar", "Rendah", "Pendek", "Kecil", "C"),
    ]
    for mapel, kelas, p, a, b, c_, d, j in contoh:
        # Perbaikan: Kolom paket_kuis diisi 'Latihan Umum' agar pas dengan struktur tabel baru
        cursor.execute(
            """INSERT INTO bank_soal (id_soal, paket_kuis, mapel, kelas, pertanyaan, gambar_url, pilihan_a, pilihan_b, pilihan_c, pilihan_d, jawaban_benar, dibuat_oleh)
               VALUES (?, 'Latihan Umum', ?, ?, ?, NULL, ?, ?, ?, ?, ?, 'sistem')""",
            (f"SQ-{random.randint(10000,99999)}", mapel, kelas, p, a, b, c_, d, j),
        )


def _seed_materi_demo(cursor):
    # Impor data kamus MATERI dan fungsi pembuat link YouTube dari data_materi.py
    from data_materi import MATERI, link_youtube

    # Melakukan perulangan (looping) untuk mengekstrak seluruh materi otomatis
    for mapel, kelas_dict in MATERI.items():
        for kelas, daftar_topik in kelas_dict.items():
            for item in daftar_topik:
                # PERBAIKAN BUG: key yang benar di data_materi.py adalah "topik",
                # BUKAN "judul" -- sebelumnya ini menyebabkan KeyError (app crash)
                # setiap kali seluruh materi dihapus habis lalu aplikasi
                # di-restart/rerun (karena seeding otomatis jalan ulang saat
                # tabel materi kosong).
                judul = item["topik"]
                poin_teks = "\n".join([f"- {p}" for p in item["poin"]])
                rangkuman_full = f"{item['ringkasan']}\n\nPoin Penting:\n{poin_teks}"

                # Membuat link youtube dinamis sesuai data topik
                yt_link = link_youtube(judul, mapel, kelas)

                # Eksekusi insert ke database
                cursor.execute(
                    """INSERT INTO materi (judul, mapel, kelas, rangkuman, link_youtube, dibuat_oleh)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (judul, mapel, kelas, rangkuman_full, yt_link, 'sistem')
                )


# ---------------------------------------------------------------------------
# Fungsi User / Auth
# ---------------------------------------------------------------------------
def ambil_user_by_username(username: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username.strip(),)).fetchone()
        return dict(row) if row else None


def daftar_user_baru(username: str, nama_lengkap: str, password: str, role: str) -> tuple[bool, str]:
    username = username.strip()
    if not username or not password or not nama_lengkap.strip():
        return False, "Semua kolom wajib diisi."
    if ambil_user_by_username(username):
        return False, "Nama pengguna sudah dipakai, coba nama lain."
    if role not in ("guru", "siswa"):
        return False, "Peran tidak valid."
    h, s = hash_password(password)
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO users (username, nama_lengkap, password_hash, salt, role) VALUES (?, ?, ?, ?, ?)",
            (username, nama_lengkap.strip(), h, s, role),
        )
    return True, "Akun berhasil dibuat!"


def login_user(username: str, password: str):
    """Mengembalikan dict user jika kredensial valid, None jika tidak."""
    user = ambil_user_by_username(username)
    if not user:
        return None
    if verifikasi_password(password, user["password_hash"], user["salt"]):
        return user
    return None


# ---------------------------------------------------------------------------
# Fungsi Bank Soal
# ---------------------------------------------------------------------------
def tambah_soal(paket_kuis, mapel, kelas, pertanyaan, a, b, c_, d, jawaban, dibuat_oleh, gambar_url=None):
    id_soal = f"SQ-{random.randint(10000, 99999)}"
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO bank_soal 
               (id_soal, paket_kuis, mapel, kelas, pertanyaan, gambar_url, pilihan_a, pilihan_b, pilihan_c, pilihan_d, jawaban_benar, dibuat_oleh) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (id_soal, paket_kuis, mapel, kelas, pertanyaan, gambar_url, a, b, c_, d, jawaban, dibuat_oleh),
        )
    return id_soal


def hapus_soal(id_soal):
    with get_conn() as conn:
        conn.execute("DELETE FROM bank_soal WHERE id_soal = ?", (id_soal,))


def hapus_paket_soal(paket_kuis):
    """Menghapus SEMUA soal yang tergabung dalam satu Paket Kuis sekaligus
    (dipakai tombol 'Hapus Paket Ini' di halaman Bank Soal Klasik)."""
    with get_conn() as conn:
        conn.execute("DELETE FROM bank_soal WHERE paket_kuis = ?", (paket_kuis,))


def semua_soal():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM bank_soal ORDER BY mapel, kelas").fetchall()
        return [dict(r) for r in rows]


def ambil_soal(mapel=None, kelas=None):
    query = "SELECT * FROM bank_soal WHERE 1=1"
    params = []
    if mapel and mapel != "Semua Mapel":
        query += " AND mapel = ?"
        params.append(mapel)
    if kelas and kelas != "Semua Kelas":
        query += " AND kelas = ?"
        params.append(kelas)
    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def daftar_mapel_tersedia():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT mapel FROM bank_soal ORDER BY mapel").fetchall()
        return [r["mapel"] for r in rows]


def daftar_kelas_tersedia():
    with get_conn() as conn:
        rows = conn.execute("SELECT DISTINCT kelas FROM bank_soal ORDER BY kelas").fetchall()
        return [r["kelas"] for r in rows]


def hitung_ringkasan():
    with get_conn() as conn:
        total_soal = conn.execute("SELECT COUNT(*) n FROM bank_soal").fetchone()["n"]
        total_guru = conn.execute("SELECT COUNT(*) n FROM users WHERE role='guru'").fetchone()["n"]
        total_siswa = conn.execute("SELECT COUNT(*) n FROM users WHERE role='siswa'").fetchone()["n"]
    return total_soal, total_guru, total_siswa


def hitung_total_materi() -> int:
    """Jumlah materi SAAT INI di database (real-time) -- otomatis berkurang
    begitu guru menghapus materi lewat hapus_materi_db(), TIDAK seperti
    total_topik() di data_materi.py yang cuma angka statis hardcoded dan
    tidak pernah berubah."""
    try:
        with get_conn() as conn:
            row = conn.execute("SELECT COUNT(*) n FROM materi").fetchone()
            return row["n"]
    except Exception:
        return 0


def hitung_total_soal() -> int:
    """Jumlah soal SAAT INI (real-time), digabung dari KEDUA kemungkinan
    tempat penyimpanan soal yang dipakai aplikasi:
    - tabel `bank_soal` (Bank Soal / Paket Kuis biasa)
    - tabel `pertanyaan` (Paket Kuis via Link & QR Code)
    Supaya statistik dashboard selalu sinkron dengan kondisi nyata,
    termasuk setelah soal/paket dihapus dari salah satu maupun kedua sumber."""
    try:
        with get_conn() as conn:
            a = conn.execute("SELECT COUNT(*) n FROM bank_soal").fetchone()["n"]
            b = conn.execute("SELECT COUNT(*) n FROM pertanyaan").fetchone()["n"]
            return a + b
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# Fungsi Kuis via Link & QR Code (skema baru: tabel `kuis` + `pertanyaan`)
# ---------------------------------------------------------------------------
def _kode_kuis_unik(panjang: int = 6) -> str:
    """Membuat kode unik pendek untuk id_kuis, mis. 'A1B2C3' -- dipakai di
    URL (?kuis_id=A1B2C3) dan QR Code. secrets.token_hex menghasilkan hex
    acak yang aman secara kriptografis (bukan cuma random.randint biasa)."""
    return secrets.token_hex(max(panjang // 2, 3)).upper()[:panjang]


def buat_kuis_baru(judul_kuis: str, mapel: str, daftar_pertanyaan: list, dibuat_oleh: str) -> str:
    """Menyimpan satu set kuis (judul + semua pertanyaannya) dalam satu
    transaksi. daftar_pertanyaan: list of dict dengan key
    tipe_soal/pertanyaan/pilihan_a..d/jawaban_benar.
    Mengembalikan id_kuis yang baru dibuat (dipakai untuk link & QR)."""
    id_kuis = _kode_kuis_unik()
    with get_conn() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO kuis (id_kuis, judul_kuis, mapel, dibuat_oleh) VALUES (?, ?, ?, ?)",
            (id_kuis, judul_kuis, mapel, dibuat_oleh),
        )
        for s in daftar_pertanyaan:
            c.execute(
                """INSERT INTO pertanyaan
                   (id_kuis, tipe_soal, pertanyaan, pilihan_a, pilihan_b, pilihan_c, pilihan_d, jawaban_benar)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    id_kuis, s["tipe_soal"], s["pertanyaan"],
                    s.get("pilihan_a"), s.get("pilihan_b"), s.get("pilihan_c"), s.get("pilihan_d"),
                    s["jawaban_benar"],
                ),
            )
    return id_kuis


def ambil_kuis(id_kuis: str):
    """Mengembalikan dict info kuis, atau None jika tidak ditemukan / terjadi
    masalah apapun (mis. database belum ter-init, tabel kosong, dsb) --
    dibungkus try-except supaya halaman siswa TIDAK PERNAH crash walau
    linknya salah/kadaluarsa."""
    try:
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM kuis WHERE id_kuis = ?", (id_kuis,)).fetchone()
            return dict(row) if row else None
    except Exception:
        return None


def ambil_pertanyaan_kuis(id_kuis: str) -> list:
    """Mengembalikan list soal milik satu kuis. Selalu list (bisa kosong),
    tidak pernah melempar exception ke pemanggil."""
    try:
        with get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM pertanyaan WHERE id_kuis = ? ORDER BY id_pertanyaan", (id_kuis,)
            ).fetchall()
            return [dict(r) for r in rows]
    except Exception:
        return []


def daftar_kuis_milik_guru(username: str) -> list:
    """Riwayat kuis yang pernah dibuat seorang guru, terbaru dulu."""
    try:
        with get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM kuis WHERE dibuat_oleh = ? ORDER BY dibuat_pada DESC", (username,)
            ).fetchall()
            return [dict(r) for r in rows]
    except Exception:
        return []


def hapus_kuis(id_kuis: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM pertanyaan WHERE id_kuis = ?", (id_kuis,))
        conn.execute("DELETE FROM kuis WHERE id_kuis = ?", (id_kuis,))


# Tambahkan Fungsi Materi Baru di Paling Bawah File:
def tambah_materi_db(judul, mapel, kelas, rangkuman, link_youtube, dibuat_oleh):
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO materi (judul, mapel, kelas, rangkuman, link_youtube, dibuat_oleh) VALUES (?, ?, ?, ?, ?, ?)",
            (judul, mapel, kelas, rangkuman, link_youtube, dibuat_oleh)
        )


def semua_materi_db():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM materi ORDER BY id_materi DESC").fetchall()
        return [dict(r) for r in rows]


def hapus_materi_db(id_materi):
    with get_conn() as conn:
        conn.execute("DELETE FROM materi WHERE id_materi = ?", (id_materi,))

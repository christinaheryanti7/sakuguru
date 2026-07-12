# 🎒 SakuGuru — Media Pembelajaran Interaktif SD (v2)

Rebuild total sesuai spesifikasi revisi: UI Duolingo-style, materi lengkap
teks+gambar, Bank Soal & Kuis Interaktif baru, 30 mini-game modular, password
hashing, isolasi sesi guru/siswa, dan tanpa satupun dependensi file lokal
untuk aset gambar.

## 1️⃣ Ringkasan Perubahan dari Spesifikasi

| # | Permintaan | Implementasi |
|---|------------|---------------|
| 1 | UI/UX Duolingo, dashboard menawan, login modern | `auth.py` (login card modern + avatar Robohash live), `app.py` (CSS custom penuh: gradient hero, stat card, feature card animasi hover) |
| 2 | Materi + teks + gambar (bukan cuma link YT) | `data_materi.py` + `pages_content/materi.py`: tiap topik punya rangkuman, poin-poin, gambar ilustrasi (`placehold.co`), dan link YouTube |
| 2 | Hapus Zona Kuis Siswa & Analisis Nilai lama | Dihapus total; digantikan desain baru **Kuis Interaktif** (poin 3) yang lebih baik |
| 3 | Guru input Bank Soal terpisah dari kuis | `pages_content/bank_soal_guru.py` (khusus role guru) |
| 3 | Soal otomatis berganti + indikator "Soal X dari Y" | `pages_content/kuis_siswa.py` — auto-lanjut lewat session state `kuis_state`, indikator jelas di atas soal |
| 4 | Puzzle wajib ada | 2 game jigsaw puzzle (`engine_jigsaw_puzzle`) — ubin di-generate PIL 100% lokal |
| 4 | ~30 game, template/modular | `pages_content/games/engines.py` (15 mesin generik) + `registry.py` (30 game memakai mesin tsb) |
| 5 | Anti file lokal untuk gambar | `utils_image.py`: placehold.co, Robohash, generator PIL base64 |
| 5 | Session state guru/siswa/skor/game aman | Key terpisah: `game_aktif`, `kuis_state`, role-based routing, logout membersihkan semua key |
| 5 | Password hashing | PBKDF2-HMAC-SHA256 + salt acak per user (`database.py`) |
| 6 | Struktur folder + requirements.txt | Lihat bagian 2 & 3 di bawah |
| 6 | Panduan deploy Streamlit Cloud | Lihat bagian 5 |

## 2️⃣ Struktur Project

```
sakuguru/
├── app.py                        # Entry point, routing berbasis role, CSS global
├── auth.py                       # Login & daftar akun (guru/siswa), hashing password
├── database.py                   # SQLite: users (hashed pw), bank_soal
├── data_materi.py                # 31 topik materi + rangkuman + gambar + YouTube
├── utils_image.py                # Generator/URL gambar (anti FileNotFound)
├── requirements.txt
├── data/                         # sakuguru.db dibuat otomatis saat pertama jalan
└── pages_content/
    ├── home.py                   # Dashboard bergaya Duolingo
    ├── materi.py                 # Halaman Materi Pembelajaran
    ├── bank_soal_guru.py         # CRUD Bank Soal (khusus guru)
    ├── kuis_siswa.py             # Kuis dinamis (khusus siswa)
    └── games/
        ├── engines.py            # 15 mesin game generik (template)
        ├── registry.py           # 30 game terdaftar (mesin + data)
        └── page.py               # Halaman Zona Permainan
```

## 3️⃣ requirements.txt

```
streamlit>=1.32.0
streamlit-option-menu>=0.3.12
pandas>=2.0.0
Pillow>=10.0.0
```

## 4️⃣ Cara Menjalankan Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

Akun demo yang sudah tersedia otomatis saat pertama kali dijalankan:
- **Guru**: `guru_ani` / `guru123`
- **Siswa**: `siswa_budi` / `siswa123`

Atau daftar akun baru sendiri lewat tab "DAFTAR BARU" (pilih peran Guru/Siswa).

## 5️⃣ Panduan Deploy ke Streamlit Community Cloud

1. **Siapkan akun & repository GitHub**
   - Buat akun di [github.com](https://github.com) jika belum punya.
   - Buat repository baru (boleh publik/private), misalnya `sakuguru-app`.
   - Upload seluruh isi folder `sakuguru/` ke repository tersebut (via web upload,
     GitHub Desktop, atau `git push`). Pastikan `app.py` dan `requirements.txt`
     ada di root repository (bukan di dalam subfolder).

2. **Buat akun Streamlit Community Cloud**
   - Buka [share.streamlit.io](https://share.streamlit.io).
   - Klik "Sign up" / "Continue with GitHub", lalu login dengan akun GitHub yang
     sama dengan langkah 1. Berikan izin akses ke repository kamu.

3. **Deploy aplikasi baru**
   - Klik tombol **"New app"**.
   - Pilih repository `sakuguru-app`, branch `main` (atau branch tempat kode
     kamu berada), dan **Main file path** isi dengan `app.py`.
   - Klik **"Deploy!"**.

4. **Tunggu proses build**
   - Streamlit Cloud akan otomatis membaca `requirements.txt` dan menginstal
     semua library (streamlit, streamlit-option-menu, pandas, Pillow).
   - Proses ini biasanya memakan waktu 1-3 menit untuk pertama kali.

5. **Aplikasi online!**
   - Setelah build selesai, aplikasi bisa diakses lewat URL publik berformat
     `https://<nama-app>-<username>.streamlit.app`.
   - Bagikan link ini ke siapa saja — bisa dibuka dari HP maupun laptop tanpa
     instalasi apapun.

6. **Catatan penting soal data (SQLite di cloud)**
   - Streamlit Community Cloud memakai *ephemeral storage* — file `data/sakuguru.db`
     akan **ter-reset setiap aplikasi di-restart/redeploy** (misalnya setelah
     tidak diakses beberapa hari, atau saat kamu push perubahan kode baru).
   - Untuk **demo/lomba**, ini biasanya tidak masalah karena akun demo & soal
     contoh otomatis ter-generate ulang lewat `_seed_akun_demo()` dan
     `_seed_bank_soal_demo()` di `database.py` setiap database kosong.
   - Jika ke depannya butuh data yang benar-benar permanen (dipakai jangka
     panjang oleh banyak guru), pertimbangkan migrasi ke database eksternal
     seperti Supabase/PostgreSQL — namun untuk kebutuhan lomba, SQLite lokal
     sudah paling ideal (cepat & tanpa setup akun tambahan).

7. **Update aplikasi setelah deploy**
   - Setiap kali kamu `git push` perubahan baru ke repository, Streamlit Cloud
     otomatis mendeteksi dan me-redeploy aplikasi dalam hitungan menit — tidak
     perlu setting ulang dari awal.

## 6️⃣ Standar Keamanan yang Diterapkan

- **Password hashing**: PBKDF2-HMAC-SHA256, 260.000 iterasi, salt acak 16-byte
  per pengguna (modul `hashlib` bawaan Python, tanpa dependensi eksternal).
  Password mentah **tidak pernah** disimpan maupun di-log.
- **Isolasi sesi guru vs siswa**: hak akses menu (`Bank Soal` vs `Kuis Interaktif`)
  diperiksa dua lapis — di routing `app.py` (menu tidak muncul di sidebar) dan
  di dalam fungsi halaman itu sendiri (`if st.session_state.get("role") != "guru"`).
- **Anti data-leak antar pengguna**: fungsi logout menghapus SELURUH session
  state terkait pengguna (`username`, `role`, `game_aktif`, `kuis_state`, dst.)
  sehingga tidak ada sisa data sesi sebelumnya saat akun lain login di
  perangkat yang sama.

## 7️⃣ Status Pengujian

Karena sandbox pembuatan tidak memiliki akses internet untuk `pip install
streamlit`, seluruh kode diuji dengan dua cara:

1. **`py_compile`** pada seluruh file `.py` — lolos tanpa syntax error.
2. **Simulasi fungsional penuh** memakai stub/mock Streamlit buatan sendiri
   (mensimulasikan `st.columns`, `st.form`, `st.session_state`, `st.rerun`, dsb)
   untuk menjalankan alur nyata: halaman login, pendaftaran akun baru, login
   dengan password ter-hash, navigasi seluruh menu untuk role guru & siswa,
   bermain game (termasuk puzzle), mengerjakan kuis sampai auto-lanjut soal
   dan layar skor akhir, submit form tambah soal oleh guru, serta logout yang
   membersihkan session. **Semua skenario di atas berhasil tanpa error.**
3. Modul `database.py`, `data_materi.py`, `engines.py` (15 mesin), dan
   `registry.py` (30 game) juga sudah diuji langsung tanpa stub sama sekali
   (fungsi murni Python), dan seluruhnya berjalan benar.

⚠️ **Tetap disarankan** menjalankan `streamlit run app.py` di komputermu
sendiri sebelum hari-H untuk memastikan tampilan visual akhir (bukan hanya
alur logika) sudah sesuai harapan — stub testing memverifikasi *tidak ada
crash*, tapi tidak bisa menampilkan rendering visual sungguhan.

## 8️⃣ Daftar 30 Mini-Game

| # | Game | Mesin (Engine) | Mapel | Kelas |
|---|------|-----------------|-------|-------|
| 1 | Balap Angka | Sequence Click | Matematika | 1-2 |
| 2 | Cocokkan Gambar & Kata | Memory Match | Bahasa Indonesia | 1-2 |
| 3 | Tebak Suku Kata | Sequence Click | Bahasa Indonesia | 1-2 |
| 4 | Kuis Cepat Matematika | MCQ Timer | Matematika | 2-3 |
| 5 | Petualangan Perkalian | MCQ Lives | Matematika | 3-4 |
| 6 | Susun Kalimat Acak | Sequence Click | Bahasa Indonesia | 3-5 |
| 7 | Sortir Sampah Daur Ulang | Drag Sort | IPAS | 3-6 |
| 8 | Labirin Pecahan | Path Maze | Matematika | 4-6 |
| 9 | Roda Keberuntungan Kuis | Spin Wheel | Semua Mapel | 1-6 |
| 10 | Urutkan Sila Pancasila | Sequence Click | Pendidikan Pancasila | 1-3 |
| 11 | Teka-Teki Istilah IPAS | Typing Fill | IPAS | 4-6 |
| 12 | Puzzle Gambar Hewan | **Jigsaw Puzzle** | IPAS | 1-3 |
| 13 | Puzzle Angka Nusantara | **Jigsaw Puzzle** | Pendidikan Pancasila | 4-6 |
| 14 | Tembak Angka Genap | Odd One Out | Matematika | 2-3 |
| 15 | Tangkap Huruf Vokal | Odd One Out | Bahasa Indonesia | 1-2 |
| 16 | Ejaan Cepat | Typing Fill | Bahasa Indonesia | 3-4 |
| 17 | Benar atau Salah IPAS | True/False | IPAS | 3-5 |
| 18 | Cari Bentuk yang Beda | Odd One Out | Matematika | 1-3 |
| 19 | Ingat Pola Warna | Simon Pattern | Logika | 2-4 |
| 20 | Hitung Buah-buahan | Counting Click | Matematika | 1-2 |
| 21 | Jodohkan Ibu Kota Provinsi | Pairing Columns | IPAS | 5-6 |
| 22 | Acak Kata IPA | Word Scramble | IPAS | 4-6 |
| 23 | Balon Lawan Kata | MCQ Timer | Bahasa Indonesia | 3-5 |
| 24 | Kuis Cepat IPAS | MCQ Timer | IPAS | 3-4 |
| 25 | Petualangan Pembagian | MCQ Lives | Matematika | 4-5 |
| 26 | Susun Urutan Metamorfosis | Sequence Click | IPAS | 3-4 |
| 27 | Roda Kuis Bahasa & Sastra | Spin Wheel | Bahasa Indonesia | 4-6 |
| 28 | Sortir Huruf Vokal & Konsonan | Drag Sort | Bahasa Indonesia | 1-2 |
| 29 | Labirin Perbandingan | Path Maze | Matematika | 5-6 |
| 30 | Cocokkan Alat Musik Tradisional | Memory Match | Seni Budaya | 2-4 |

Menambah game ke-31 dst cukup menambah satu entri baru di `registry.py` yang
memanggil salah satu dari 15 mesin di `engines.py` — tidak perlu menulis
HTML/JS dari nol.

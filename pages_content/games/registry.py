"""
registry.py
============
Pendaftaran 30 game edukatif.

PERUBAHAN PENTING dibanding versi sebelumnya:
Sebelumnya tiap game didaftarkan sebagai `lambda: e.engine_xxx(...)` dengan
SEMUA data soal "dibekukan" (hardcode) di dalam lambda itu sendiri. Akibatnya
walaupun guru berhasil menyimpan soal kustom lewat menu Edit, soal itu TIDAK
PERNAH benar-benar tampil di game -- karena lambda-nya tidak menerima
argumen apapun (`lambda: ...`) sedangkan `page.py` memanggilnya dengan
`fungsi(data_obj)`. Ini akar masalah "soal tidak berganti-ganti".

Sekarang setiap game disimpan sebagai dict data (bukan cuma fungsi tertutup):
- `default_data`  : data soal bawaan (dipakai kalau guru belum mengedit)
- `tipe_data`      : penanda jenis skema soal (dipakai page.py untuk
                      menampilkan formulir edit yang sesuai jenis game)
- `jalankan(data)` : fungsi yang MENERIMA data override opsional dan benar-
                      benar meneruskannya ke engine yang sesuai.

Dengan begini, soal yang diedit & disimpan guru akan benar-benar dipakai
saat game dimainkan siswa.
"""

from . import engines as e

# ---------------------------------------------------------------------------
# Helper generator data labirin (dieksekusi sekali saat modul di-import)
# ---------------------------------------------------------------------------

def _soal_maze_pecahan(jumlah=10):
    import random
    hasil = []
    for _ in range(jumlah):
        opsi = []
        for _ in range(3):
            pen = random.choice([2, 3, 4, 5, 6, 8, 10])
            pem = random.randint(1, pen - 1)
            opsi.append(f"{pem}/{pen}")
        nilai = lambda s: int(s.split("/")[0]) / int(s.split("/")[1])
        jawaban = max(opsi, key=nilai)
        hasil.append({"opsi": opsi, "jawaban": jawaban})
    return hasil


def _soal_maze_perbandingan(jumlah=10):
    import random
    hasil = []
    for _ in range(jumlah):
        opsi = []
        for _ in range(3):
            a = random.randint(1, 20)
            b = random.randint(1, 20)
            opsi.append(f"{a}:{b}")
        nilai = lambda s: int(s.split(":")[0]) / int(s.split(":")[1])
        jawaban = max(opsi, key=nilai)
        hasil.append({"opsi": opsi, "jawaban": jawaban})
    return hasil


GAMES = []


def _daftarkan(id_, judul, icon, mapel, kelas, deskripsi, instruksi, engine_fn,
               tipe_data, default_data, extra=None):
    """Mendaftarkan satu game.

    engine_fn   : referensi fungsi engine di engines.py (BUKAN lambda tanpa
                  argumen) -- dipanggil ulang setiap kali game dimainkan.
    tipe_data   : kunci skema data untuk keperluan form edit guru. Salah satu
                  dari: mcq, mcq_mapel, sequence, items_bins, memory_pairs,
                  typing, true_false, odd_one_out, counting, pairs_2col,
                  maze, none.
    default_data: data bawaan (dipakai jika guru belum pernah menyimpan
                  kustomisasi untuk game ini).
    extra       : dict argumen tambahan yang tidak berubah (mis. durasi,
                  nyawa_awal, kolom, ukuran, nama_hewan, dsb).
    """
    extra = extra or {}

    def jalankan(data_kustom=None, instruksi_kustom=None):
        data_pakai = data_kustom if data_kustom is not None else default_data
        instruksi_pakai = instruksi_kustom if instruksi_kustom else instruksi
        _RUNNER[tipe_data](engine_fn, judul, icon, instruksi_pakai, data_pakai, extra)

    GAMES.append({
        "id": id_, "judul": judul, "icon": icon, "mapel": mapel, "kelas": kelas,
        "deskripsi": deskripsi, "instruksi": instruksi,
        "tipe_data": tipe_data, "default_data": default_data, "extra": extra,
        "jalankan": jalankan,
    })


# ---------------------------------------------------------------------------
# "Runner" per tipe_data -- menerjemahkan data (default ATAU hasil edit guru)
# menjadi pemanggilan engine yang sesuai.
# ---------------------------------------------------------------------------
_RUNNER = {
    "mcq": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data, durasi=ex.get("durasi", 30)) if "durasi" in ex
           else fn(j, i, ins, data, nyawa_awal=ex.get("nyawa_awal", 3)) if "nyawa_awal" in ex
           else fn(j, i, ins, data),
    "mcq_mapel": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "sequence": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data, kolom=ex.get("kolom", 3)),
    "items_bins": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data, ex["bins"]),
    "memory_pairs": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "typing": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "true_false": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "odd_one_out": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "counting": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "pairs_2col": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data),
    "maze": lambda fn, j, i, ins, data, ex: fn(j, i, ins, data, total_langkah=ex.get("total_langkah", 8)),
    "puzzle": lambda fn, j, i, ins, data, ex: fn(j, i, ins, ex["nama_hewan"], ukuran=ex.get("ukuran", 3),
                                                  gambar_svg=e.gambar_svg_hewan(ex["nama_hewan"])),
    "none": lambda fn, j, i, ins, data, ex: fn(j, i, ins, **ex),
}

# Jenis data yang BISA diedit guru lewat form (dipakai page.py)
TIPE_DATA_BISA_EDIT = {
    "mcq", "mcq_mapel", "sequence", "items_bins", "memory_pairs", "typing",
    "true_false", "odd_one_out", "counting", "pairs_2col", "maze",
}


# 1. Balap Angka
_daftarkan("balap_angka", "Balap Angka", "🏁", "Matematika", "Kelas 1-2",
           "Klik angka 1 sampai 12 secara urut dari yang terkecil secepat mungkin.",
           "Klik angka dari yang paling kecil ke paling besar!",
           e.engine_sequence_click, "sequence",
           [str(i) for i in range(1, 13)], extra={"kolom": 4})

# 2. Cocokkan Gambar & Kata
_daftarkan("cocok_gambar", "Cocokkan Gambar & Kata", "🧩", "Bahasa Indonesia", "Kelas 1-2",
           "Permainan memori mencocokkan gambar hewan dengan namanya yang tepat.",
           "Klik dua kartu untuk mencari pasangan gambar dan nama yang sesuai!",
           e.engine_memory_match, "memory_pairs",
           [["🐱", "Kucing", "kucing"], ["🐶", "Anjing", "anjing"],
            ["🐘", "Gajah", "gajah"], ["🦋", "Kupu-kupu", "kupu"]])

# 3. Tebak Suku Kata
_daftarkan("suku_kata", "Tebak Suku Kata", "🔤", "Bahasa Indonesia", "Kelas 1-2",
           "Menyusun suku kata acak secara berurutan menjadi sebuah kata yang benar.",
           "Klik suku kata secara urut untuk membentuk kata SEKOLAH!",
           e.engine_sequence_click, "sequence",
           ["SE", "KO", "LAH"])

# 4. Kuis Cepat Matematika
_daftarkan("kuis_cepat_mtk", "Kuis Cepat Matematika", "⏱️", "Matematika", "Kelas 2-3",
           "Menjawab soal hitung campuran sebanyak-banyaknya dalam 30 detik.",
           "Jawab soal hitung secepat mungkin sebelum waktu habis!",
           e.engine_mcq_timer, "mcq",
           [{"soal": "7 + 8 = ?", "opsi": ["13", "15", "16", "14"], "jawaban": "15"},
            {"soal": "9 - 4 = ?", "opsi": ["5", "6", "4", "3"], "jawaban": "5"},
            {"soal": "6 x 3 = ?", "opsi": ["18", "16", "20", "12"], "jawaban": "18"},
            {"soal": "20 - 8 = ?", "opsi": ["10", "12", "14", "11"], "jawaban": "12"}],
           extra={"durasi": 30})

# 5. Petualangan Perkalian
_daftarkan("perkalian", "Petualangan Perkalian", "🚀", "Matematika", "Kelas 3-4",
           "Latihan perkalian 1-10 dengan sistem nyawa, makin lancar makin tinggi skor.",
           "Jawab soal perkalian, hati-hati nyawamu terbatas!",
           e.engine_mcq_lives, "mcq",
           [{"soal": "3 x 4 = ?", "opsi": ["12", "10", "14", "9"], "jawaban": "12"},
            {"soal": "5 x 6 = ?", "opsi": ["30", "25", "35", "24"], "jawaban": "30"},
            {"soal": "7 x 8 = ?", "opsi": ["54", "56", "58", "49"], "jawaban": "56"},
            {"soal": "9 x 3 = ?", "opsi": ["27", "24", "21", "30"], "jawaban": "27"}],
           extra={"nyawa_awal": 3})

# 6. Susun Kalimat Acak
_daftarkan("susun_kalimat", "Susun Kalimat Acak", "✏️", "Bahasa Indonesia", "Kelas 3-5",
           "Menyusun kata-kata acak menjadi kalimat yang benar dan bermakna.",
           "Klik kata secara urut untuk membentuk kalimat: 'Andi pergi ke sekolah'",
           e.engine_sequence_click, "sequence",
           ["Andi", "pergi", "ke", "sekolah"])

# 7. Sortir Sampah Daur Ulang
_daftarkan("sortir_sampah", "Sortir Sampah Daur Ulang", "♻️", "IPAS", "Kelas 3-6",
           "Seret sampah ke tempat sampah organik, anorganik, atau B3 yang benar.",
           "Seret setiap sampah ke tempat yang sesuai!",
           e.engine_drag_sort, "items_bins",
           [{"n": "🍌 Kulit Pisang", "j": "organik"}, {"n": "📰 Kertas Bekas", "j": "anorganik"},
            {"n": "🥤 Botol Plastik", "j": "anorganik"}, {"n": "🔋 Baterai Bekas", "j": "b3"},
            {"n": "🥬 Sisa Sayur", "j": "organik"}, {"n": "💊 Obat Kadaluarsa", "j": "b3"}],
           extra={"bins": [{"id": "organik", "label": "Organik", "warna": "#16a34a", "icon": "🍂"},
                            {"id": "anorganik", "label": "Anorganik", "warna": "#2563eb", "icon": "🧴"},
                            {"id": "b3", "label": "B3 Berbahaya", "warna": "#dc2626", "icon": "☢️"}]})

# 8. Labirin Pecahan
_daftarkan("labirin_pecahan", "Labirin Pecahan", "🧭", "Matematika", "Kelas 4-6",
           "Memilih pecahan terbesar di setiap langkah untuk menyelesaikan labirin.",
           "Pilih pecahan yang TERBESAR di setiap langkah untuk maju!",
           e.engine_path_maze, "maze",
           _soal_maze_pecahan(12), extra={"total_langkah": 8})

# 9. Roda Keberuntungan Kuis
_daftarkan("roda_kuis", "Roda Keberuntungan Kuis", "🎡", "Semua Mapel", "Kelas 1-6",
           "Putar roda untuk mendapat soal acak dari berbagai mata pelajaran.",
           "Putar roda untuk soal acak dari berbagai pelajaran!",
           e.engine_spin_wheel, "mcq_mapel",
           [{"mapel": "Matematika", "soal": "Berapakah 7 + 8?", "opsi": ["13", "15", "16", "14"], "jawaban": "15"},
            {"mapel": "IPAS", "soal": "Planet terdekat dengan Matahari?", "opsi": ["Bumi", "Mars", "Merkurius", "Venus"], "jawaban": "Merkurius"},
            {"mapel": "Bahasa Indonesia", "soal": "Lawan kata 'besar' adalah?", "opsi": ["Tinggi", "Kecil", "Panjang", "Luas"], "jawaban": "Kecil"},
            {"mapel": "Pendidikan Pancasila", "soal": "Lambang sila pertama Pancasila?", "opsi": ["Bintang", "Rantai", "Pohon Beringin", "Padi Kapas"], "jawaban": "Bintang"},
            {"mapel": "IPAS", "soal": "Proses tumbuhan membuat makanan disebut?", "opsi": ["Respirasi", "Fotosintesis", "Transpirasi", "Fermentasi"], "jawaban": "Fotosintesis"}])

# 10. Urutkan Sila Pancasila
_daftarkan("urutkan_pancasila", "Urutkan Sila Pancasila", "🇮🇩", "Pendidikan Pancasila", "Kelas 1-3",
           "Mengklik sila Pancasila secara urut dari sila pertama hingga kelima.",
           "Klik sila-sila berikut secara urut dari sila ke-1 sampai ke-5!",
           e.engine_sequence_click, "sequence",
           ["Ketuhanan Yang Maha Esa", "Kemanusiaan yang Adil dan Beradab", "Persatuan Indonesia",
            "Kerakyatan yang Dipimpin oleh Hikmat Kebijaksanaan", "Keadilan Sosial bagi Seluruh Rakyat Indonesia"],
           extra={"kolom": 2})

# 11. Teka-Teki Istilah IPAS
_daftarkan("teka_teki_ipas", "Teka-Teki Istilah IPAS", "🔎", "IPAS", "Kelas 4-6",
           "Menebak istilah IPAS yang tepat berdasarkan petunjuk yang diberikan.",
           "Baca petunjuknya, lalu ketik jawaban yang tepat!",
           e.engine_typing_fill, "typing",
           [{"petunjuk": "Proses tumbuhan mengolah cahaya matahari menjadi makanan.", "jawaban": "Fotosintesis"},
            {"petunjuk": "Perubahan bentuk hewan dari telur hingga dewasa.", "jawaban": "Metamorfosis"},
            {"petunjuk": "Planet yang dijuluki Planet Merah.", "jawaban": "Mars"},
            {"petunjuk": "Kumpulan makhluk hidup dan lingkungan yang saling berinteraksi.", "jawaban": "Ekosistem"}])

# 12. Puzzle Gambar Hewan -- Kucing (WAJIB - puzzle, tema hewan)
_daftarkan("puzzle_hewan", "Puzzle Gambar Kucing", "🐱", "IPAS", "Kelas 1-3",
           "Susun potongan gambar kucing menjadi utuh kembali dengan menukar posisi ubin.",
           "Klik dua ubin untuk menukar posisinya sampai gambar hewannya tersusun utuh!",
           e.engine_jigsaw_puzzle, "puzzle",
           None, extra={"nama_hewan": "Kucing", "ukuran": 3})

# 13. Puzzle Gambar Hewan -- Gajah (WAJIB - puzzle, ukuran lebih besar)
_daftarkan("puzzle_gajah", "Puzzle Gambar Gajah", "🐘", "IPAS", "Kelas 4-6",
           "Susun potongan gambar gajah (ukuran 4x4, lebih menantang) menjadi utuh kembali.",
           "Klik dua ubin untuk menukar posisinya sampai gambar hewannya tersusun utuh!",
           e.engine_jigsaw_puzzle, "puzzle",
           None, extra={"nama_hewan": "Gajah", "ukuran": 4})

# 14. Tembak Angka Genap
_daftarkan("tembak_genap", "Tembak Angka Genap", "🎯", "Matematika", "Kelas 2-3",
           "Cari dan klik bilangan genap di antara bilangan-bilangan lain dalam grid.",
           "Klik SATU bilangan GENAP di antara bilangan-bilangan ganjil berikut!",
           e.engine_odd_one_out, "odd_one_out",
           [{"items": ["3", "7", "8", "5", "9", "11"], "index_beda": 2},
            {"items": ["13", "21", "17", "16", "9", "5"], "index_beda": 3},
            {"items": ["2", "5", "9", "7", "3", "11"], "index_beda": 0}])

# 15. Tangkap Huruf Vokal
_daftarkan("huruf_vokal", "Tangkap Huruf Vokal", "🔡", "Bahasa Indonesia", "Kelas 1-2",
           "Cari dan klik huruf vokal (A, I, U, E, O) di antara huruf konsonan lainnya.",
           "Klik SATU huruf VOKAL di antara huruf-huruf konsonan berikut!",
           e.engine_odd_one_out, "odd_one_out",
           [{"items": ["B", "C", "A", "D", "F", "G"], "index_beda": 2},
            {"items": ["K", "L", "M", "N", "I", "P"], "index_beda": 4},
            {"items": ["U", "S", "T", "V", "W", "X"], "index_beda": 0}])

# 16. Ejaan Cepat
_daftarkan("ejaan_cepat", "Ejaan Cepat", "⌨️", "Bahasa Indonesia", "Kelas 3-4",
           "Mengetik ulang kata sesuai petunjuk makna yang diberikan.",
           "Ketik kata yang sesuai dengan petunjuknya!",
           e.engine_typing_fill, "typing",
           [{"petunjuk": "Tempat murid belajar bersama guru.", "jawaban": "Sekolah"},
            {"petunjuk": "Alat untuk menulis di atas kertas.", "jawaban": "Pensil"},
            {"petunjuk": "Orang yang mengajar di kelas.", "jawaban": "Guru"},
            {"petunjuk": "Kumpulan lembar kertas berisi tulisan untuk dibaca.", "jawaban": "Buku"}])

# 17. Benar atau Salah IPAS
_daftarkan("benar_salah_ipas", "Benar atau Salah IPAS", "✅", "IPAS", "Kelas 3-5",
           "Menjawab cepat pernyataan sains: benar atau salah.",
           "Baca pernyataannya, lalu putuskan cepat: BENAR atau SALAH!",
           e.engine_true_false, "true_false",
           [{"pernyataan": "Matahari terbit dari arah timur.", "benar": True},
            {"pernyataan": "Ikan bernapas menggunakan paru-paru.", "benar": False},
            {"pernyataan": "Air akan membeku jika didinginkan.", "benar": True},
            {"pernyataan": "Tumbuhan tidak membutuhkan cahaya matahari.", "benar": False},
            {"pernyataan": "Bumi mengelilingi Matahari.", "benar": True},
            {"pernyataan": "Besi lebih ringan daripada kapas dalam volume sama.", "benar": False}])

# 18. Cari yang Beda (Bentuk)
_daftarkan("cari_beda_bentuk", "Cari Bentuk yang Beda", "🔷", "Matematika", "Kelas 1-3",
           "Mengasah ketelitian dengan mencari satu bentuk geometri yang berbeda dari lainnya.",
           "Klik SATU bentuk yang berbeda dari yang lainnya!",
           e.engine_odd_one_out, "odd_one_out",
           [{"items": ["⚫", "⚫", "⬛", "⚫", "⚫", "⚫"], "index_beda": 2},
            {"items": ["🔺", "🔺", "🔺", "🔵", "🔺", "🔺"], "index_beda": 3},
            {"items": ["🟩", "🟩", "🟩", "🟩", "🟨", "🟩"], "index_beda": 4}])

# 19. Ingat Pola Warna
_daftarkan("ingat_pola", "Ingat Pola Warna", "🎨", "Logika", "Kelas 2-4",
           "Melatih daya ingat dengan mengulang pola warna yang menyala secara berurutan.",
           "Perhatikan warna yang menyala, lalu klik ulang urutannya!",
           e.engine_simon_pattern, "none",
           None, extra={})

# 20. Hitung Buah-buahan
_daftarkan("hitung_buah", "Hitung Buah-buahan", "🍎", "Matematika", "Kelas 1-2",
           "Menghitung jumlah objek yang tampil lalu memilih angka yang tepat.",
           "Hitung jumlah buah yang muncul, lalu klik angka yang benar!",
           e.engine_counting_click, "counting",
           [{"emoji": "🍎", "jumlah": 4}, {"emoji": "🍌", "jumlah": 6},
            {"emoji": "🍇", "jumlah": 3}, {"emoji": "🍊", "jumlah": 7},
            {"emoji": "🍉", "jumlah": 2}])

# 21. Jodohkan Ibu Kota Provinsi
_daftarkan("jodoh_ibukota", "Jodohkan Ibu Kota Provinsi", "🏙️", "IPAS", "Kelas 5-6",
           "Mencocokkan nama provinsi dengan ibu kotanya yang tepat.",
           "Klik provinsi di kiri, lalu klik ibu kotanya yang sesuai di kanan!",
           e.engine_pairing_columns, "pairs_2col",
           [["Jawa Barat", "Bandung"], ["Jawa Timur", "Surabaya"], ["Sumatra Utara", "Medan"],
            ["Bali", "Denpasar"], ["Sulawesi Selatan", "Makassar"]])

# 22. Acak Kata IPA
_daftarkan("acak_kata_ipa", "Acak Kata IPA", "🧬", "IPAS", "Kelas 4-6",
           "Menyusun kembali huruf acak menjadi istilah sains yang benar.",
           "Susun ulang huruf acak berikut menjadi istilah IPA yang benar!",
           e.engine_word_scramble, "typing",
           [{"jawaban": "Ekosistem", "petunjuk": "Interaksi makhluk hidup dan lingkungannya"},
            {"jawaban": "Fotosintesis", "petunjuk": "Proses tumbuhan membuat makanan"},
            {"jawaban": "Gravitasi", "petunjuk": "Gaya tarik bumi"},
            {"jawaban": "Metamorfosis", "petunjuk": "Perubahan bentuk tubuh hewan"}])

# 23. Balon Kata Bahasa (lawan kata)
_daftarkan("balon_lawan_kata", "Balon Lawan Kata", "🎈", "Bahasa Indonesia", "Kelas 3-5",
           "Memilih lawan kata (antonim) yang tepat dari beberapa pilihan balon jawaban.",
           "Klik balon dengan lawan kata yang tepat sebelum waktu habis!",
           e.engine_mcq_timer, "mcq",
           [{"soal": "Lawan kata 'panas' adalah?", "opsi": ["Dingin", "Hangat", "Sejuk", "Basah"], "jawaban": "Dingin"},
            {"soal": "Lawan kata 'tinggi' adalah?", "opsi": ["Besar", "Rendah", "Panjang", "Lebar"], "jawaban": "Rendah"},
            {"soal": "Lawan kata 'cepat' adalah?", "opsi": ["Lambat", "Kuat", "Jauh", "Berat"], "jawaban": "Lambat"},
            {"soal": "Lawan kata 'terang' adalah?", "opsi": ["Gelap", "Redup", "Suram", "Kelam"], "jawaban": "Gelap"}],
           extra={"durasi": 30})

# 24. Kuis Cepat IPAS
_daftarkan("kuis_cepat_ipas", "Kuis Cepat IPAS", "🔬", "IPAS", "Kelas 3-4",
           "Menjawab soal seputar sains dasar secepat mungkin dalam waktu terbatas.",
           "Jawab soal IPAS sebanyak-banyaknya sebelum waktu habis!",
           e.engine_mcq_timer, "mcq",
           [{"soal": "Hewan yang bertelur disebut?", "opsi": ["Vivipar", "Ovipar", "Ovovivipar", "Herbivor"], "jawaban": "Ovipar"},
            {"soal": "Air berubah menjadi es disebut?", "opsi": ["Mencair", "Menguap", "Membeku", "Mengembun"], "jawaban": "Membeku"},
            {"soal": "Sumber energi utama bumi adalah?", "opsi": ["Bulan", "Bintang", "Matahari", "Angin"], "jawaban": "Matahari"}],
           extra={"durasi": 30})

# 25. Petualangan Pembagian
_daftarkan("pembagian", "Petualangan Pembagian", "➗", "Matematika", "Kelas 4-5",
           "Latihan pembagian bilangan dengan sistem nyawa yang menantang.",
           "Jawab soal pembagian, hati-hati nyawamu terbatas!",
           e.engine_mcq_lives, "mcq",
           [{"soal": "36 : 6 = ?", "opsi": ["5", "6", "7", "8"], "jawaban": "6"},
            {"soal": "48 : 8 = ?", "opsi": ["5", "6", "7", "9"], "jawaban": "6"},
            {"soal": "63 : 7 = ?", "opsi": ["8", "9", "10", "7"], "jawaban": "9"},
            {"soal": "72 : 9 = ?", "opsi": ["6", "7", "8", "9"], "jawaban": "8"}],
           extra={"nyawa_awal": 3})

# 26. Susun Urutan Metamorfosis
_daftarkan("urutan_metamorfosis", "Susun Urutan Metamorfosis", "🦋", "IPAS", "Kelas 3-4",
           "Mengurutkan tahapan metamorfosis kupu-kupu dari awal hingga akhir.",
           "Klik tahapan metamorfosis kupu-kupu secara urut dari awal!",
           e.engine_sequence_click, "sequence",
           ["Telur", "Ulat (Larva)", "Kepompong (Pupa)", "Kupu-kupu Dewasa"], extra={"kolom": 2})

# 27. Roda Kuis Bahasa & Sastra
_daftarkan("roda_bahasa", "Roda Kuis Bahasa & Sastra", "📖", "Bahasa Indonesia", "Kelas 4-6",
           "Putar roda untuk mendapat soal seputar bahasa, sastra, dan kosakata.",
           "Putar roda untuk soal seputar bahasa dan sastra Indonesia!",
           e.engine_spin_wheel, "mcq_mapel",
           [{"mapel": "Bahasa Indonesia", "soal": "Kalimat yang berisi ajakan disebut kalimat?", "opsi": ["Tanya", "Perintah", "Ajakan", "Berita"], "jawaban": "Ajakan"},
            {"mapel": "Bahasa Indonesia", "soal": "Sinonim dari kata 'senang' adalah?", "opsi": ["Sedih", "Gembira", "Marah", "Takut"], "jawaban": "Gembira"},
            {"mapel": "Bahasa Indonesia", "soal": "Karya yang berisi cerita khayalan disebut?", "opsi": ["Fiksi", "Fakta", "Berita", "Laporan"], "jawaban": "Fiksi"},
            {"mapel": "Bahasa Indonesia", "soal": "Pantun biasanya terdiri dari berapa baris?", "opsi": ["2", "4", "6", "8"], "jawaban": "4"}])

# 28. Sortir Huruf Vokal & Konsonan
_daftarkan("sortir_huruf", "Sortir Huruf Vokal & Konsonan", "🔠", "Bahasa Indonesia", "Kelas 1-2",
           "Menyeret huruf ke kelompok vokal atau konsonan yang sesuai.",
           "Seret setiap huruf ke kelompok yang benar!",
           e.engine_drag_sort, "items_bins",
           [{"n": "A", "j": "vokal"}, {"n": "B", "j": "konsonan"}, {"n": "I", "j": "vokal"},
            {"n": "C", "j": "konsonan"}, {"n": "U", "j": "vokal"}, {"n": "D", "j": "konsonan"}],
           extra={"bins": [{"id": "vokal", "label": "Huruf Vokal", "warna": "#1CB0F6", "icon": "🔵"},
                            {"id": "konsonan", "label": "Huruf Konsonan", "warna": "#FF9600", "icon": "🟠"}]})

# 29. Labirin Perbandingan
_daftarkan("labirin_perbandingan", "Labirin Perbandingan", "📐", "Matematika", "Kelas 5-6",
           "Memilih rasio/perbandingan terbesar di setiap langkah untuk menyelesaikan labirin.",
           "Pilih perbandingan (rasio) yang PALING BESAR nilainya di setiap langkah!",
           e.engine_path_maze, "maze",
           _soal_maze_perbandingan(12), extra={"total_langkah": 8})

# 30. Cocokkan Alat Musik Tradisional
_daftarkan("cocok_alat_musik", "Cocokkan Alat Musik Tradisional", "🎵", "Seni Budaya", "Kelas 2-4",
           "Permainan memori mencocokkan gambar alat musik tradisional dengan namanya.",
           "Klik dua kartu untuk mencari pasangan alat musik dan namanya!",
           e.engine_memory_match, "memory_pairs",
           [["🥁", "Gendang", "gendang"], ["🎻", "Rebab", "rebab"],
            ["🪘", "Bedug", "bedug"], ["🎶", "Angklung", "angklung"]])

"""
data_materi.py
===============
Bank materi pembelajaran SD kelas 1-6. Setiap topik kini punya TIGA komponen
(sesuai revisi spesifikasi):
1. Rangkuman teks materi (`ringkasan` + `poin`) -- bukan cuma judul.
2. Gambar ilustrasi (`gambar`) -- URL publik placehold.co yang dibuat otomatis
   dari judul topik (lihat `utils_image.url_placeholder`), jadi TIDAK PERNAH
   404/FileNotFound karena tidak bergantung file lokal maupun API pihak
   ketiga yang bisa rate-limit.
3. Link pencarian YouTube otomatis (`youtube`) -- lihat penjelasan di
   `link_youtube`.
"""

from urllib.parse import quote_plus
from utils_image import url_placeholder

WARNA_MAPEL = {
    "Matematika": "1CB0F6",
    "Bahasa Indonesia": "FF9600",
    "IPAS": "58CC02",
    "Pendidikan Pancasila": "CE82FF",
    "Seni Budaya": "FF86D0",
}


def link_youtube(topik: str, mapel: str, kelas: str) -> str:
    """Link pencarian YouTube otomatis. Sengaja BUKAN video id yang di-hardcode:
    video tunggal berisiko mati/diprivat sewaktu-waktu, sedangkan link
    pencarian selalu menampilkan video terbaru & relevan untuk topik itu."""
    query = f"{topik} {mapel} {kelas} SD pembelajaran"
    return f"https://www.youtube.com/results?search_query={quote_plus(query)}"


def gambar_materi(topik: str, mapel: str) -> str:
    warna = WARNA_MAPEL.get(mapel, "1CB0F6")
    return url_placeholder(topik, width=600, height=340, warna_bg=warna)


MATERI = {
    "Matematika": {
        "Kelas 1": [
            {"topik": "Mengenal Bilangan 1-20",
             "ringkasan": "Siswa belajar membaca, menulis, dan mengurutkan bilangan 1 sampai 20 menggunakan benda konkret di sekitar seperti jari tangan, kelereng, atau gambar buah.",
             "poin": ["Membilang maju dan mundur", "Menulis lambang bilangan", "Membandingkan besar-kecil bilangan"]},
            {"topik": "Penjumlahan dan Pengurangan Dasar",
             "ringkasan": "Konsep penjumlahan dan pengurangan bilangan 1-20 dengan bantuan gambar dan jari tangan, dimulai dari soal cerita sederhana yang dekat dengan kehidupan siswa.",
             "poin": ["Penjumlahan sampai 20", "Pengurangan sampai 20", "Soal cerita sederhana"]},
            {"topik": "Mengenal Bentuk Bangun Datar",
             "ringkasan": "Pengenalan bentuk dasar lingkaran, segitiga, persegi, dan persegi panjang melalui benda-benda yang ada di dalam kelas maupun di rumah.",
             "poin": ["Ciri-ciri bentuk", "Mencari bentuk di sekitar kelas"]},
        ],
        "Kelas 2": [
            {"topik": "Perkalian sebagai Penjumlahan Berulang",
             "ringkasan": "Memperkenalkan konsep perkalian melalui penjumlahan berulang dengan benda nyata, misalnya 3 kelompok berisi 4 apel sama dengan 3 x 4.",
             "poin": ["Perkalian 1-5", "Tabel perkalian dasar"]},
            {"topik": "Pengukuran Panjang dan Berat",
             "ringkasan": "Mengenal satuan baku (cm, m, kg, gram) dan cara mengukur benda sehari-hari menggunakan penggaris dan timbangan sederhana.",
             "poin": ["Alat ukur panjang", "Alat ukur berat", "Perbandingan satuan"]},
        ],
        "Kelas 3": [
            {"topik": "Perkalian dan Pembagian",
             "ringkasan": "Hubungan antara perkalian dan pembagian sebagai operasi kebalikan, dilatih melalui tabel perkalian 1-10 dan soal pembagian bilangan dua angka.",
             "poin": ["Tabel perkalian 1-10", "Pembagian bilangan dua angka"]},
            {"topik": "Pecahan Sederhana",
             "ringkasan": "Mengenal pecahan 1/2, 1/3, 1/4 melalui pembagian benda konkret seperti kue atau kertas yang dilipat menjadi beberapa bagian sama besar.",
             "poin": ["Membaca lambang pecahan", "Membandingkan pecahan sederhana"]},
        ],
        "Kelas 4": [
            {"topik": "Pecahan Senilai dan Operasinya",
             "ringkasan": "Menyederhanakan pecahan, mencari pecahan senilai, dan operasi penjumlahan pecahan sejenis dengan bantuan garis bilangan.",
             "poin": ["Pecahan senilai", "Penjumlahan & pengurangan pecahan sejenis"]},
            {"topik": "Keliling dan Luas Bangun Datar",
             "ringkasan": "Menghitung keliling dan luas persegi, persegi panjang, dan segitiga melalui aktivitas mengukur benda nyata di lingkungan sekolah.",
             "poin": ["Rumus keliling", "Rumus luas", "Soal penerapan"]},
        ],
        "Kelas 5": [
            {"topik": "Operasi Hitung Pecahan Campuran",
             "ringkasan": "Penjumlahan, pengurangan, perkalian, dan pembagian pecahan biasa dan campuran, termasuk teknik menyamakan penyebut.",
             "poin": ["Menyamakan penyebut", "Perkalian & pembagian pecahan"]},
            {"topik": "Volume Bangun Ruang",
             "ringkasan": "Menghitung volume kubus dan balok menggunakan satuan kubik melalui percobaan menyusun kubus-kubus kecil.",
             "poin": ["Rumus volume kubus", "Rumus volume balok"]},
        ],
        "Kelas 6": [
            {"topik": "Skala dan Perbandingan",
             "ringkasan": "Menerapkan konsep skala pada peta dan perbandingan senilai/berbalik nilai dalam konteks kehidupan sehari-hari.",
             "poin": ["Menghitung skala peta", "Perbandingan senilai", "Perbandingan berbalik nilai"]},
            {"topik": "Statistika Dasar",
             "ringkasan": "Membaca dan menyajikan data dalam bentuk tabel, diagram batang, dan diagram garis, serta menghitung rata-rata sederhana.",
             "poin": ["Mengumpulkan data", "Diagram batang & garis", "Rata-rata (mean) sederhana"]},
        ],
    },
    "Bahasa Indonesia": {
        "Kelas 1": [
            {"topik": "Mengenal Huruf dan Suku Kata",
             "ringkasan": "Pengenalan huruf alfabet dan cara merangkai suku kata menjadi kata sederhana melalui nyanyian dan permainan kartu huruf.",
             "poin": ["Huruf vokal & konsonan", "Merangkai suku kata"]},
        ],
        "Kelas 2": [
            {"topik": "Menulis Kalimat Sederhana",
             "ringkasan": "Menyusun kalimat sederhana dengan susunan Subjek-Predikat-Objek beserta penggunaan tanda baca dasar.",
             "poin": ["Struktur kalimat", "Tanda baca dasar"]},
        ],
        "Kelas 3": [
            {"topik": "Menulis Karangan Sederhana",
             "ringkasan": "Menyusun paragraf pendek berdasarkan gambar seri atau pengalaman pribadi dengan memperhatikan kalimat utama dan penjelas.",
             "poin": ["Kalimat utama & penjelas", "Kerangka karangan"]},
        ],
        "Kelas 4": [
            {"topik": "Teks Petunjuk dan Laporan",
             "ringkasan": "Memahami struktur teks petunjuk (langkah-langkah) dan teks laporan hasil pengamatan sederhana.",
             "poin": ["Ciri teks petunjuk", "Struktur teks laporan"]},
        ],
        "Kelas 5": [
            {"topik": "Menemukan Ide Pokok Paragraf",
             "ringkasan": "Teknik menemukan ide pokok dan ide penjelas dalam sebuah bacaan, dilatih lewat berbagai contoh teks pendek.",
             "poin": ["Ide pokok vs ide penjelas", "Latihan meringkas teks"]},
        ],
        "Kelas 6": [
            {"topik": "Teks Pidato dan Debat Sederhana",
             "ringkasan": "Menyusun dan menyampaikan teks pidato singkat, serta mengenal argumen pro-kontra dalam diskusi kelas.",
             "poin": ["Struktur teks pidato", "Teknik berbicara di depan umum"]},
        ],
    },
    "IPAS": {
        "Kelas 1": [
            {"topik": "Anggota Tubuh dan Panca Indra",
             "ringkasan": "Mengenal bagian tubuh manusia dan fungsi panca indra dalam kehidupan sehari-hari melalui pengamatan langsung.",
             "poin": ["Nama anggota tubuh", "Fungsi 5 panca indra"]},
        ],
        "Kelas 2": [
            {"topik": "Hewan dan Tumbuhan di Sekitar",
             "ringkasan": "Mengelompokkan hewan dan tumbuhan berdasarkan ciri-ciri dan tempat hidupnya, misalnya hewan darat, air, dan udara.",
             "poin": ["Ciri-ciri hewan", "Ciri-ciri tumbuhan", "Habitat"]},
        ],
        "Kelas 3": [
            {"topik": "Perubahan Wujud Benda",
             "ringkasan": "Mengamati perubahan wujud benda seperti mencair, membeku, menguap, dan mengembun melalui percobaan sederhana.",
             "poin": ["Contoh perubahan wujud", "Faktor penyebab perubahan"]},
        ],
        "Kelas 4": [
            {"topik": "Siklus Hidup Hewan dan Daur Air",
             "ringkasan": "Memahami tahapan metamorfosis hewan dan proses siklus/daur air di alam melalui diagram bergambar.",
             "poin": ["Metamorfosis sempurna & tidak sempurna", "Tahapan daur air"]},
        ],
        "Kelas 5": [
            {"topik": "Ekosistem dan Rantai Makanan",
             "ringkasan": "Mengenal komponen ekosistem serta hubungan makan-dimakan dalam rantai makanan dan jaring-jaring makanan.",
             "poin": ["Komponen biotik & abiotik", "Rantai makanan", "Jaring-jaring makanan"]},
        ],
        "Kelas 6": [
            {"topik": "Tata Surya dan Perputaran Bumi",
             "ringkasan": "Mengenal planet-planet tata surya, rotasi, dan revolusi bumi beserta akibatnya bagi kehidupan di Bumi.",
             "poin": ["Urutan planet", "Akibat rotasi bumi", "Akibat revolusi bumi"]},
        ],
    },
    "Pendidikan Pancasila": {
        "Kelas 1": [
            {"topik": "Mengenal Simbol Pancasila",
             "ringkasan": "Mengenal lambang Garuda Pancasila dan makna sederhana dari setiap sila melalui gambar dan cerita.",
             "poin": ["5 lambang sila", "Makna sederhana tiap sila"]},
        ],
        "Kelas 3": [
            {"topik": "Hak dan Kewajiban di Sekolah",
             "ringkasan": "Memahami hak dan kewajiban sebagai siswa di lingkungan sekolah melalui contoh kegiatan sehari-hari.",
             "poin": ["Contoh hak siswa", "Contoh kewajiban siswa"]},
        ],
        "Kelas 5": [
            {"topik": "Keberagaman Budaya Indonesia",
             "ringkasan": "Mengenal dan menghargai keberagaman suku, agama, dan budaya di Indonesia sebagai kekayaan bangsa.",
             "poin": ["Contoh keberagaman", "Sikap menghargai perbedaan"]},
        ],
        "Kelas 6": [
            {"topik": "Nilai-Nilai Persatuan dan Kesatuan",
             "ringkasan": "Memahami pentingnya persatuan dan kesatuan dalam kehidupan berbangsa, dikaitkan dengan sejarah Sumpah Pemuda.",
             "poin": ["Contoh sikap persatuan", "Sumpah Pemuda"]},
        ],
    },
    "Seni Budaya": {
        "Kelas 2": [
            {"topik": "Mengenal Alat Musik Tradisional",
             "ringkasan": "Mengenal berbagai alat musik tradisional Indonesia dan cara memainkannya, dari angklung hingga gamelan.",
             "poin": ["Contoh alat musik daerah", "Cara memainkan"]},
        ],
        "Kelas 4": [
            {"topik": "Menggambar Ragam Hias Nusantara",
             "ringkasan": "Berlatih menggambar motif ragam hias khas daerah di Indonesia sebagai bentuk apresiasi budaya lokal.",
             "poin": ["Jenis ragam hias", "Teknik menggambar motif"]},
        ],
    },
}


def daftar_mapel():
    return list(MATERI.keys())


def daftar_kelas(mapel):
    return list(MATERI.get(mapel, {}).keys())


def cari_materi(mapel=None, kelas=None, kata_kunci=None):
    hasil = []
    mapel_list = [mapel] if mapel else MATERI.keys()
    for m in mapel_list:
        if m not in MATERI:
            continue
        kelas_list = [kelas] if kelas else MATERI[m].keys()
        for k in kelas_list:
            if k not in MATERI[m]:
                continue
            for item in MATERI[m][k]:
                if kata_kunci and kata_kunci.lower() not in item["topik"].lower() and kata_kunci.lower() not in item["ringkasan"].lower():
                    continue
                hasil.append({
                    "mapel": m,
                    "kelas": k,
                    "topik": item["topik"],
                    "ringkasan": item["ringkasan"],
                    "poin": item["poin"],
                    "gambar": gambar_materi(item["topik"], m),
                    "youtube": link_youtube(item["topik"], m, k),
                })
    return hasil


def total_topik():
    return sum(len(k) for m in MATERI.values() for k in m.values())

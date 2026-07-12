"""
utils_image.py
===============
Semua kebutuhan visual aplikasi HARUS lewat modul ini -- tidak ada satupun
path file lokal (mis. 'assets/gambar.png') yang dipanggil di seluruh
codebase. ANTI-ERROR by design: dua jalur yang tersedia:

1. URL gambar publik (Unsplash, placehold.co, Robohash) -- dipakai untuk
   ilustrasi materi & avatar, ringan dan tidak butuh komputasi lokal.
2. Generator gambar dummy dengan PIL/Pillow (fungsi `buat_gambar_placeholder`)
   -- dipakai sebagai fallback tanpa jaringan sama sekali (mis. untuk ubin
   puzzle jigsaw supaya game tetap 100% bisa dimainkan walau internet mati
   saat demo lomba). Hasilnya dikembalikan sebagai data-URI base64 yang bisa
   langsung ditempel ke tag <img src="..."> di HTML manapun.
"""

import base64
import io
import random
from urllib.parse import quote_plus

from PIL import Image, ImageDraw, ImageFont

# Palet warna cerah ala Duolingo untuk placeholder
PALET_WARNA = [
    "#58CC02", "#1CB0F6", "#FF9600", "#CE82FF", "#FF4B4B",
    "#FFC800", "#2B70C9", "#FF86D0", "#8549BA", "#00CD9C",
]


def url_unsplash(kata_kunci: str, width: int = 600, height: int = 400) -> str:
    """URL gambar publik dari Unsplash Source berdasarkan kata kunci topik."""
    q = quote_plus(kata_kunci)
    return f"https://source.unsplash.com/{width}x{height}/?{q}"


def url_placeholder(teks: str, width: int = 600, height: int = 400, warna_bg: str | None = None, warna_teks: str = "FFFFFF") -> str:
    """URL gambar placeholder publik dari placehold.co -- selalu tersedia,
    tidak pernah 404, cocok untuk ilustrasi materi/soal yang butuh teks."""
    bg = (warna_bg or random.choice(PALET_WARNA)).lstrip("#")
    t = quote_plus(teks)
    return f"https://placehold.co/{width}x{height}/{bg}/{warna_teks}?text={t}&font=poppins"


def url_avatar(seed: str) -> str:
    """URL avatar unik dan konsisten dari Robohash berdasarkan seed (mis. username)."""
    return f"https://robohash.org/{quote_plus(seed)}.png?set=set4&size=200x200"


def buat_gambar_placeholder(teks: str, width: int = 400, height: int = 300, warna_bg: str | None = None) -> str:
    """Generate gambar dummy 100% lokal memakai PIL (tanpa internet sama
    sekali), dikembalikan sebagai data-URI base64 siap pakai di src="...".
    Dipakai sebagai fallback anti-error dan untuk aset game (mis. ubin puzzle)
    supaya game tetap berfungsi walau tidak ada koneksi jaringan."""
    bg_hex = (warna_bg or random.choice(PALET_WARNA)).lstrip("#")
    bg_rgb = tuple(int(bg_hex[i:i + 2], 16) for i in (0, 2, 4))

    img = Image.new("RGB", (width, height), color=bg_rgb)
    draw = ImageDraw.Draw(img)

    # Sedikit dekorasi lingkaran transparan-ish supaya tidak flat polos
    for _ in range(4):
        r = random.randint(20, 60)
        x = random.randint(0, width)
        y = random.randint(0, height)
        shade = tuple(min(255, c + 25) for c in bg_rgb)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=shade)

    try:
        font = ImageFont.load_default(size=max(14, width // 18))
    except TypeError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), teks, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((width - tw) / 2, (height - th) / 2), teks, fill="white", font=font)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/png;base64,{b64}"


def buat_ubin_puzzle(label: str, width: int = 150, height: int = 150, warna_bg: str | None = None) -> str:
    """Alias generator khusus untuk ubin puzzle jigsaw -- gambar kecil persegi
    dengan nomor/label besar di tengah, dibuat 100% lokal via PIL."""
    return buat_gambar_placeholder(label, width, height, warna_bg)

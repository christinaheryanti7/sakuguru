import json
import re

import pandas as pd
import streamlit as st

from .registry import GAMES, TIPE_DATA_BISA_EDIT
from database import get_game_config, save_game_config, hapus_game_config


def page_games():
    st.markdown("<h2 style='font-weight:800; color:#58CC02;'>🎮 Zona Permainan Interaktif</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:#64748b; margin-top:-8px;'>{len(GAMES)} mini-game edukatif untuk siswa kelas 1-6. Pilih game sesuai kelas dan mata pelajaran favoritmu!</p>",
        unsafe_allow_html=True
    )

    if "edit_game_id" in st.session_state:
        _halaman_edit_soal()
        return

    if st.session_state.get("game_aktif"):
        _halaman_main_game()
        return

    _halaman_daftar_game()


# ---------------------------------------------------------------------------
# Ambil konfigurasi kustom guru dari database (kalau ada & valid): soal DAN
# keterangan/instruksi game. Mengembalikan None kalau guru belum pernah
# menyimpan apapun untuk game ini (artinya "pakai semua bawaan").
#
# Kompatibel dengan format lama (sebelum fitur edit-keterangan ada), di mana
# seluruh isi tersimpan sebagai data soal mentah (list) tanpa instruksi kustom
# -- data lama itu tetap dibaca sebagai valid, hanya instruksi-nya None.
# ---------------------------------------------------------------------------
def _ambil_config_kustom(game):
    mentah = get_game_config(game["id"])
    if not mentah:
        return None
    try:
        parsed = json.loads(mentah)
    except Exception:
        return None

    if isinstance(parsed, dict) and set(parsed.keys()) <= {"data", "instruksi"}:
        return {"data": parsed.get("data"), "instruksi": parsed.get("instruksi")}

    # Format lama: seluruh isi adalah data soal itu sendiri.
    return {"data": parsed, "instruksi": None}


# ---------------------------------------------------------------------------
# MODE MAIN GAME
# ---------------------------------------------------------------------------
def _halaman_main_game():
    game_id = st.session_state.game_aktif
    game = next((g for g in GAMES if g["id"] == game_id), None)

    st.button("⬅️ Kembali ke Menu Game", on_click=lambda: st.session_state.update({"game_aktif": None}))

    if not game:
        st.error("Ups, game ini tidak ditemukan (mungkin sudah dihapus dari daftar).")
        return

    konfig = _ambil_config_kustom(game)
    data_kustom = konfig["data"] if konfig else None
    instruksi_kustom = konfig["instruksi"] if konfig else None
    try:
        # data_kustom & instruksi_kustom benar-benar diteruskan ke engine game
        # (bukan diabaikan seperti versi sebelumnya) -- inilah perbaikan utamanya.
        game["jalankan"](data_kustom, instruksi_kustom)
    except Exception:
        st.warning("Soal/keterangan kustom yang tersimpan sepertinya tidak sesuai format, menampilkan bawaan sebagai gantinya.")
        game["jalankan"](None, None)


# ---------------------------------------------------------------------------
# MODE DAFTAR GAME
# ---------------------------------------------------------------------------
def _halaman_daftar_game():
    col1, col2 = st.columns(2)
    with col1:
        filter_kelas = st.selectbox("Filter Kelas", ["Semua Kelas"] + sorted(set(g["kelas"] for g in GAMES)), key="filter_kelas_game")
    with col2:
        filter_mapel = st.selectbox("Filter Mata Pelajaran", ["Semua Mapel"] + sorted(set(g["mapel"] for g in GAMES)), key="filter_mapel_game")

    daftar = [
        g for g in GAMES
        if (filter_kelas == "Semua Kelas" or g["kelas"] == filter_kelas)
        and (filter_mapel == "Semua Mapel" or g["mapel"] == filter_mapel)
    ]

    st.markdown("<br>", unsafe_allow_html=True)
    if not daftar:
        st.info("Tidak ada game untuk filter ini.")
        return

    cols = st.columns(3)
    for i, g in enumerate(daftar):
        with cols[i % 3]:
            ada_kustom = get_game_config(g["id"]) is not None
            badge_kustom = (
                "<div class='game-card-badge'>✏️ Sudah dikustomisasi guru</div>" if ada_kustom else ""
            )
            delay = (i % 3) * 0.06
            with st.container(border=True):
                st.markdown(f"""
                    <div class="game-card" style="animation-delay:{delay}s;">
                        <div class="game-card-icon">{g['icon']}</div>
                        <div class="game-card-title">{g['judul']}</div>
                        <div class="game-card-tag">{g['mapel']} • {g['kelas']}</div>
                        <div class="game-card-desc">{g['deskripsi']}</div>
                        {badge_kustom}
                    </div>
                """, unsafe_allow_html=True)

                if st.button("▶️ Mainkan", key=f"main_{g['id']}", use_container_width=True, type="primary"):
                    st.session_state.game_aktif = g["id"]
                    st.rerun()

                if st.session_state.get("role") == "guru":
                    if st.button("✏️ Edit Soal", key=f"edit_{g['id']}", use_container_width=True):
                        st.session_state.edit_game_id = g["id"]
                        st.rerun()


# ---------------------------------------------------------------------------
# MODE EDIT SOAL (GURU) -- form berbeda menyesuaikan tipe_data tiap game,
# supaya guru mengedit dengan format yang memang sesuai jenis game itu,
# bukan JSON mentah yang gampang salah ketik.
# ---------------------------------------------------------------------------
def _halaman_edit_soal():
    # Lapisan keamanan kedua (defense-in-depth): tombol "Edit Soal" memang
    # hanya ditampilkan untuk role='guru', TAPI kalau session_state
    # 'edit_game_id' entah bagaimana masih tersisa (mis. sebelum perbaikan ini,
    # key tersebut belum ikut dibersihkan saat logout di komputer yang dipakai
    # bergantian), halaman ini WAJIB tetap menolak akses siswa.
    if st.session_state.get("role") != "guru":
        st.error("Halaman ini khusus untuk akun Guru.")
        st.session_state.pop("edit_game_id", None)
        return

    g_id = st.session_state.edit_game_id
    game = next((g for g in GAMES if g["id"] == g_id), None)

    if st.button("⬅️ Kembali ke Daftar Game"):
        del st.session_state.edit_game_id
        st.rerun()

    if not game:
        st.error("Game tidak ditemukan.")
        return

    st.subheader(f"✏️ Edit Soal: {game['icon']} {game['judul']}")
    tipe = game["tipe_data"]

    konfig_tersimpan = _ambil_config_kustom(game)
    sedang_pakai_kustom = konfig_tersimpan is not None
    instruksi_aktif = (konfig_tersimpan.get("instruksi") if sedang_pakai_kustom else None) or game["instruksi"]
    data_tersimpan = konfig_tersimpan.get("data") if sedang_pakai_kustom else None

    # ---------------- Keterangan / Instruksi Game (bisa diedit untuk SEMUA jenis game) ----------------
    st.markdown("#### 📝 Keterangan / Instruksi Game")
    st.caption("Teks petunjuk singkat yang tampil ke siswa di bawah judul game, contoh: \"Klik angka dari yang paling kecil ke paling besar!\"")
    instruksi_baru = st.text_area(
        "Keterangan yang tampil ke siswa", value=instruksi_aktif, key=f"instruksi_{g_id}", height=80,
    )

    if tipe not in TIPE_DATA_BISA_EDIT:
        st.info(
            "Jenis game ini tidak memiliki bank soal berbentuk teks yang bisa diedit "
            "(game ini berbasis gambar/pola acak otomatis, contoh: puzzle atau tebak pola warna). "
            "Kamu tetap bisa mengubah keterangan di atas."
        )
        colA, colB = st.columns(2)
        with colA:
            if st.button("💾 Simpan Keterangan", type="primary", use_container_width=True):
                payload = {"data": data_tersimpan, "instruksi": instruksi_baru.strip() or game["instruksi"]}
                save_game_config(g_id, json.dumps(payload, ensure_ascii=False))
                st.success("Keterangan berhasil disimpan!")
                st.rerun()
        with colB:
            if sedang_pakai_kustom:
                if st.button("↩️ Reset ke Keterangan Bawaan", use_container_width=True):
                    hapus_game_config(g_id)
                    st.success("Dikembalikan ke keterangan bawaan.")
                    st.rerun()
        return

    data_aktif = data_tersimpan if data_tersimpan is not None else game["default_data"]

    st.caption(
        "Sedang menampilkan **soal kustom yang kamu simpan sebelumnya**." if data_tersimpan is not None
        else "Sedang menampilkan **soal bawaan** (belum pernah diedit)."
    )

    st.markdown("---")
    st.markdown("#### 🧩 Soal / Konten Game")
    df = _data_ke_tabel(tipe, data_aktif, game["extra"])
    df_edit = st.data_editor(df, num_rows="dynamic", use_container_width=True, key=f"editor_{g_id}")

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("💾 Simpan Perubahan", type="primary", use_container_width=True):
            try:
                data_baru = _tabel_ke_data(tipe, df_edit, game["extra"])
                if len(data_baru) == 0:
                    st.error("Minimal harus ada 1 baris soal yang lengkap.")
                else:
                    payload = {"data": data_baru, "instruksi": instruksi_baru.strip() or game["instruksi"]}
                    save_game_config(g_id, json.dumps(payload, ensure_ascii=False))
                    st.success("Soal & keterangan berhasil disimpan! Perubahan langsung berlaku saat game dimainkan.")
                    st.rerun()
            except ValueError as err:
                st.error(f"Ada data yang belum tepat: {err}")
    with col2:
        if sedang_pakai_kustom:
            if st.button("↩️ Reset ke Bawaan (soal & keterangan)", use_container_width=True):
                hapus_game_config(g_id)
                st.success("Dikembalikan ke soal & keterangan bawaan.")
                st.rerun()
    with col3:
        if st.button("▶️ Coba Mainkan", use_container_width=True):
            del st.session_state["edit_game_id"]
            st.session_state.game_aktif = g_id
            st.rerun()

    if tipe == "items_bins":
        legenda = " • ".join(f"{b['icon']} `{b['id']}` = {b['label']}" for b in game["extra"]["bins"])
        st.caption(f"Kolom 'kategori' harus diisi salah satu dari: {legenda}")


# ---------------------------------------------------------------------------
# Konversi data <-> tabel (pandas DataFrame) per tipe_data
# ---------------------------------------------------------------------------
def _data_ke_tabel(tipe, data, extra):
    if tipe in ("mcq", "mcq_mapel"):
        baris = []
        for s in data:
            opsi = (s.get("opsi") or []) + ["", "", "", ""]
            baris.append({
                **({"mapel": s.get("mapel", "")} if tipe == "mcq_mapel" else {}),
                "soal": s.get("soal", ""),
                "opsi_a": opsi[0], "opsi_b": opsi[1], "opsi_c": opsi[2], "opsi_d": opsi[3],
                "jawaban_benar": s.get("jawaban", ""),
            })
        return pd.DataFrame(baris)

    if tipe == "sequence":
        return pd.DataFrame({"urutan_kata_atau_langkah": list(data)})

    if tipe == "items_bins":
        return pd.DataFrame([{"item": it["n"], "kategori": it["j"]} for it in data])

    if tipe == "memory_pairs":
        return pd.DataFrame([{"emoji_atau_simbol": p[0], "nama_pasangan": p[1]} for p in data])

    if tipe == "typing":
        return pd.DataFrame([{"petunjuk": s["petunjuk"], "jawaban": s["jawaban"]} for s in data])

    if tipe == "true_false":
        return pd.DataFrame([{"pernyataan": s["pernyataan"], "jawaban_benar_true_atau_false": bool(s["benar"])} for s in data])

    if tipe == "odd_one_out":
        baris = []
        for s in data:
            items = s["items"]
            baris.append({
                "daftar_item_pisahkan_koma": ", ".join(items),
                "item_yang_berbeda": items[s["index_beda"]],
            })
        return pd.DataFrame(baris)

    if tipe == "counting":
        return pd.DataFrame([{"emoji": s["emoji"], "jumlah": s["jumlah"]} for s in data])

    if tipe == "pairs_2col":
        return pd.DataFrame([{"kolom_kiri": p[0], "kolom_kanan": p[1]} for p in data])

    if tipe == "maze":
        baris = []
        for s in data:
            opsi = (s.get("opsi") or []) + ["", "", ""]
            baris.append({"opsi_a": opsi[0], "opsi_b": opsi[1], "opsi_c": opsi[2], "jawaban_benar": s.get("jawaban", "")})
        return pd.DataFrame(baris)

    return pd.DataFrame()


def _slug(teks: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", teks.lower()) or "item"


def _tabel_ke_data(tipe, df, extra):
    df = df.fillna("")
    baris = df.to_dict(orient="records")

    if tipe in ("mcq", "mcq_mapel"):
        hasil = []
        for r in baris:
            soal = str(r.get("soal", "")).strip()
            if not soal:
                continue
            opsi = [str(r.get(k, "")).strip() for k in ("opsi_a", "opsi_b", "opsi_c", "opsi_d")]
            opsi = [o for o in opsi if o]
            jawaban = str(r.get("jawaban_benar", "")).strip()
            if len(opsi) < 2:
                raise ValueError(f"Soal '{soal}' butuh minimal 2 pilihan jawaban.")
            if jawaban not in opsi:
                raise ValueError(f"Jawaban benar untuk soal '{soal}' harus sama persis dengan salah satu pilihan.")
            item = {"soal": soal, "opsi": opsi, "jawaban": jawaban}
            if tipe == "mcq_mapel":
                item["mapel"] = str(r.get("mapel", "")).strip() or "Umum"
            hasil.append(item)
        return hasil

    if tipe == "sequence":
        hasil = [str(r.get("urutan_kata_atau_langkah", "")).strip() for r in baris]
        return [h for h in hasil if h]

    if tipe == "items_bins":
        id_valid = [b["id"] for b in extra["bins"]]
        hasil = []
        for r in baris:
            item = str(r.get("item", "")).strip()
            kategori = str(r.get("kategori", "")).strip()
            if not item:
                continue
            if kategori not in id_valid:
                raise ValueError(f"Kategori '{kategori}' untuk item '{item}' tidak dikenali. Gunakan salah satu: {', '.join(id_valid)}.")
            hasil.append({"n": item, "j": kategori})
        return hasil

    if tipe == "memory_pairs":
        hasil = []
        kunci_dipakai = set()
        for r in baris:
            simbol = str(r.get("emoji_atau_simbol", "")).strip()
            nama = str(r.get("nama_pasangan", "")).strip()
            if not simbol or not nama:
                continue
            kunci = _slug(nama)
            asli = kunci
            n = 2
            while kunci in kunci_dipakai:
                kunci = f"{asli}{n}"
                n += 1
            kunci_dipakai.add(kunci)
            hasil.append([simbol, nama, kunci])
        return hasil

    if tipe == "typing":
        hasil = []
        for r in baris:
            petunjuk = str(r.get("petunjuk", "")).strip()
            jawaban = str(r.get("jawaban", "")).strip()
            if petunjuk and jawaban:
                hasil.append({"petunjuk": petunjuk, "jawaban": jawaban})
        return hasil

    if tipe == "true_false":
        hasil = []
        for r in baris:
            pernyataan = str(r.get("pernyataan", "")).strip()
            if not pernyataan:
                continue
            hasil.append({"pernyataan": pernyataan, "benar": bool(r.get("jawaban_benar_true_atau_false", False))})
        return hasil

    if tipe == "odd_one_out":
        hasil = []
        for r in baris:
            mentah = str(r.get("daftar_item_pisahkan_koma", "")).strip()
            beda = str(r.get("item_yang_berbeda", "")).strip()
            if not mentah:
                continue
            items = [x.strip() for x in mentah.split(",") if x.strip()]
            if len(items) < 3:
                raise ValueError(f"Daftar item '{mentah}' minimal harus berisi 3 item dipisah koma.")
            if beda not in items:
                raise ValueError(f"Item berbeda '{beda}' harus sama persis dengan salah satu di daftar item.")
            hasil.append({"items": items, "index_beda": items.index(beda)})
        return hasil

    if tipe == "counting":
        hasil = []
        for r in baris:
            emoji = str(r.get("emoji", "")).strip()
            jumlah = r.get("jumlah", "")
            if not emoji or jumlah == "":
                continue
            try:
                jumlah = int(jumlah)
            except (TypeError, ValueError):
                raise ValueError(f"Jumlah untuk '{emoji}' harus berupa angka.")
            hasil.append({"emoji": emoji, "jumlah": jumlah})
        return hasil

    if tipe == "pairs_2col":
        hasil = []
        for r in baris:
            kiri = str(r.get("kolom_kiri", "")).strip()
            kanan = str(r.get("kolom_kanan", "")).strip()
            if kiri and kanan:
                hasil.append([kiri, kanan])
        return hasil

    if tipe == "maze":
        hasil = []
        for r in baris:
            opsi = [str(r.get(k, "")).strip() for k in ("opsi_a", "opsi_b", "opsi_c")]
            opsi = [o for o in opsi if o]
            jawaban = str(r.get("jawaban_benar", "")).strip()
            if len(opsi) < 2:
                continue
            if jawaban not in opsi:
                raise ValueError(f"Jawaban benar '{jawaban}' harus sama persis dengan salah satu opsi: {opsi}.")
            hasil.append({"opsi": opsi, "jawaban": jawaban})
        return hasil

    return []

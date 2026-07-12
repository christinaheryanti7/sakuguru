import time
import random
import streamlit as st
from database import ambil_soal, daftar_mapel_tersedia, daftar_kelas_tersedia, ambil_kuis, ambil_pertanyaan_kuis
from utils_image import url_placeholder


def page_kuis_siswa():
    """Router utama halaman siswa.

    Jika URL mengandung ?kuis_id=XXXX (dibagikan guru lewat link/QR Code),
    tampilkan kuis KHUSUS itu (fitur baru). Jika tidak ada, tampilkan alur
    Kuis Interaktif klasik seperti sebelumnya (pilih mapel/kelas manual).
    """
    kuis_id_url = st.query_params.get("kuis_id")
    if kuis_id_url:
        _page_kuis_via_link(kuis_id_url)
        return
    _page_kuis_klasik()


# ===========================================================================
# ALUR BARU — Kuis via Link & QR Code
# ===========================================================================
def _mulai_kuis_link(id_kuis, soal_list):
    soal_list = list(soal_list)
    random.shuffle(soal_list)
    st.session_state.kuis_link_state = {
        "id_kuis": id_kuis,
        "soal_list": soal_list,
        "idx": 0,
        "skor": 0,
        "selesai": False,
        "feedback": None,
    }


def _page_kuis_via_link(id_kuis: str):
    # ambil_kuis() dibungkus try-except di database.py sehingga TIDAK PERNAH
    # crash walau id_kuis di URL salah ketik / kuisnya sudah dihapus guru.
    info_kuis = ambil_kuis(id_kuis)
    if not info_kuis:
        st.error("⚠️ Kuis tidak ditemukan. Pastikan link atau QR Code yang kamu gunakan benar, atau minta gurumu membagikan ulang.")
        return

    st.markdown(f"<h2 style='font-weight:800; color:#58CC02;'>📝 {info_kuis['judul_kuis']}</h2>", unsafe_allow_html=True)
    st.caption(f"Mata Pelajaran: {info_kuis['mapel'] or '-'}")

    # State kuis-via-link disimpan dengan key TERPISAH ('kuis_link_state')
    # dari kuis klasik ('kuis_state') supaya kedua alur tidak saling
    # menimpa session state satu sama lain.
    perlu_mulai_ulang = (
        "kuis_link_state" not in st.session_state
        or st.session_state.kuis_link_state is None
        or st.session_state.kuis_link_state.get("id_kuis") != id_kuis
    )
    if perlu_mulai_ulang:
        soal_list = ambil_pertanyaan_kuis(id_kuis)
        if not soal_list:
            st.warning("Kuis ini belum memiliki soal sama sekali.")
            return
        _mulai_kuis_link(id_kuis, soal_list)

    ks = st.session_state.kuis_link_state
    total = len(ks["soal_list"])

    if ks["selesai"]:
        nilai_akhir = int((ks["skor"] / total) * 100) if total else 0
        status = "Lulus 🎉" if nilai_akhir >= 70 else "Semangat Belajar Lagi 💪"
        st.balloons()
        st.success(f"Kuis Selesai! Skor Kamu: **{nilai_akhir} / 100** ({status})")
        st.write(f"Jawaban benar: {ks['skor'] // 10} dari {total} soal.")
        if st.button("🔄 Ulangi Kuis Ini", use_container_width=True):
            _mulai_kuis_link(id_kuis, ambil_pertanyaan_kuis(id_kuis))
            st.rerun()
        return

    soal = ks["soal_list"][ks["idx"]]

    st.markdown(f"<div class='pill-kuis'>Soal {ks['idx'] + 1} dari {total}</div>", unsafe_allow_html=True)
    st.progress(ks["idx"] / total)
    st.markdown(f"### {soal['pertanyaan']}")

    # Feedback sesaat lalu auto-lanjut (pola sama seperti kuis klasik)
    if ks["feedback"] is not None:
        status, teks = ks["feedback"]
        if status == "ok":
            st.success(teks)
        else:
            st.error(teks)
        time.sleep(1.1)
        ks["idx"] += 1
        ks["feedback"] = None
        if ks["idx"] >= total:
            ks["selesai"] = True
        st.rerun()

    if soal["tipe_soal"] == "pilihan_ganda":
        opsi_map = {"A": soal["pilihan_a"], "B": soal["pilihan_b"], "C": soal["pilihan_c"], "D": soal["pilihan_d"]}
        opsi_valid = {k: v for k, v in opsi_map.items() if v}
        cols = st.columns(2)
        for i, (kode, teks_opsi) in enumerate(opsi_valid.items()):
            with cols[i % 2]:
                if st.button(f"{kode}. {teks_opsi}", key=f"link_opsi_{ks['idx']}_{kode}", use_container_width=True):
                    if kode == soal["jawaban_benar"]:
                        ks["skor"] += 10
                        ks["feedback"] = ("ok", "✅ Jawaban benar! Lanjut ke soal berikutnya...")
                    else:
                        ks["feedback"] = ("no", f"❌ Kurang tepat. Jawaban yang benar: {soal['jawaban_benar']}")
                    st.rerun()
    else:
        # Tipe Isian Singkat -- dijawab dengan mengetik, dicocokkan tanpa
        # membedakan huruf besar/kecil dan spasi berlebih.
        jawaban_isian = st.text_input("Ketik jawabanmu:", key=f"link_isian_{ks['idx']}")
        if st.button("✔️ Kirim Jawaban", key=f"link_submit_{ks['idx']}", use_container_width=True):
            benar = jawaban_isian.strip().lower() == str(soal["jawaban_benar"]).strip().lower()
            if benar:
                ks["skor"] += 10
                ks["feedback"] = ("ok", "✅ Jawaban benar! Lanjut ke soal berikutnya...")
            else:
                ks["feedback"] = ("no", f"❌ Kurang tepat. Jawaban yang benar: {soal['jawaban_benar']}")
            st.rerun()


# ===========================================================================
# ALUR LAMA — Kuis Interaktif Klasik (pilih mapel/kelas manual)
# Tidak diubah sama sekali dari versi sebelumnya.
# ===========================================================================
def _mulai_kuis_baru(mapel, kelas):
    soal_list = ambil_soal(mapel=mapel, kelas=kelas)
    random.shuffle(soal_list)
    st.session_state.kuis_state = {
        "soal_list": soal_list,
        "idx": 0,
        "skor": 0,
        "selesai": False,
        "mapel": mapel,
        "kelas": kelas,
        "feedback": None,  # ('ok'|'no', teks) -- ditampilkan sesaat sebelum auto-lanjut
    }


def _page_kuis_klasik():
    st.markdown("<h2 style='font-weight:800; color:#58CC02;'>📝 Kuis Interaktif</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#64748b; margin-top:-8px;'>Kerjakan soal dari Bank Soal yang dibuat gurumu. Soal akan otomatis berganti setelah kamu menjawab!</p>", unsafe_allow_html=True)

    mapel_tersedia = daftar_mapel_tersedia()
    if not mapel_tersedia:
        st.warning("Ups! Belum ada soal yang tersedia. Minta gurumu membuat soal di menu Bank Soal dulu ya!")
        return

    # State kuis disimpan dengan key khusus 'kuis_state' agar TIDAK bentrok
    # dengan session state fitur lain (mis. game_aktif) saat halaman rerun.
    if "kuis_state" not in st.session_state:
        st.session_state.kuis_state = None

    # -------- Layar pemilihan mapel/kelas (belum mulai kuis) --------
    if st.session_state.kuis_state is None:
        col1, col2 = st.columns(2)
        with col1:
            mapel_pilihan = st.selectbox("Pilih Mata Pelajaran:", mapel_tersedia, key="kuis_pilih_mapel")
        with col2:
            kelas_tersedia = ["Semua Kelas"] + daftar_kelas_tersedia()
            kelas_pilihan = st.selectbox("Pilih Kelas:", kelas_tersedia, key="kuis_pilih_kelas")

        soal_cek = ambil_soal(mapel=mapel_pilihan, kelas=None if kelas_pilihan == "Semua Kelas" else kelas_pilihan)
        st.caption(f"Tersedia {len(soal_cek)} soal untuk pilihan ini.")

        if st.button("🚀 Mulai Kuis Sekarang", use_container_width=True, disabled=(len(soal_cek) == 0)):
            _mulai_kuis_baru(mapel_pilihan, None if kelas_pilihan == "Semua Kelas" else kelas_pilihan)
            st.rerun()
        return

    # -------- Sesi kuis sedang berjalan --------
    ks = st.session_state.kuis_state
    total = len(ks["soal_list"])

    if ks["selesai"] or total == 0:
        nilai_akhir = int((ks["skor"] / total) * 100) if total else 0
        status = "Lulus 🎉" if nilai_akhir >= 70 else "Semangat Belajar Lagi 💪"
        st.balloons()
        st.success(f"Kuis Selesai! Skor Kamu: **{nilai_akhir} / 100** ({status})")
        st.write(f"Jawaban benar: {ks['skor']//10} dari {total} soal.")
        if st.button("🔄 Main Kuis Lain", use_container_width=True):
            st.session_state.kuis_state = None
            st.rerun()
        return

    soal = ks["soal_list"][ks["idx"]]

    # Indikator jumlah soal (wajib sesuai spesifikasi)
    st.markdown(f"<div class='pill-kuis'>Soal {ks['idx'] + 1} dari {total}</div>", unsafe_allow_html=True)
    st.progress((ks["idx"]) / total)

    colImg, colSoal = st.columns([1, 2])
    with colImg:
        st.image(soal["gambar_url"] or url_placeholder(soal["mapel"], 300, 200), use_container_width=True)
    with colSoal:
        st.markdown(f"### {soal['pertanyaan']}")

    # Jika baru saja dijawab: tampilkan feedback sesaat, lalu auto-lanjut
    if ks["feedback"] is not None:
        status, teks = ks["feedback"]
        if status == "ok":
            st.success(teks)
        else:
            st.error(teks)
        time.sleep(1.1)
        ks["idx"] += 1
        ks["feedback"] = None
        if ks["idx"] >= total:
            ks["selesai"] = True
        st.rerun()

    opsi_map = {"A": soal["pilihan_a"], "B": soal["pilihan_b"], "C": soal["pilihan_c"], "D": soal["pilihan_d"]}
    opsi_valid = {k: v for k, v in opsi_map.items() if v}

    cols = st.columns(2)
    for i, (kode, teks_opsi) in enumerate(opsi_valid.items()):
        with cols[i % 2]:
            if st.button(f"{kode}. {teks_opsi}", key=f"opsi_{ks['idx']}_{kode}", use_container_width=True):
                if kode == soal["jawaban_benar"]:
                    ks["skor"] += 10
                    ks["feedback"] = ("ok", "✅ Jawaban benar! Lanjut ke soal berikutnya...")
                else:
                    ks["feedback"] = ("no", f"❌ Kurang tepat. Jawaban yang benar: {soal['jawaban_benar']}. {opsi_map[soal['jawaban_benar']]}")
                st.rerun()

import io
import streamlit as st
import qrcode

from database import (
    tambah_soal, hapus_soal, semua_soal, hapus_paket_soal,
    buat_kuis_baru, ambil_kuis, daftar_kuis_milik_guru, hapus_kuis,
)
from utils_image import url_placeholder


def _deteksi_base_url_otomatis():
    """Mendeteksi otomatis URL aplikasi yang SEDANG dipakai guru untuk
    mengakses SakuGuru, memakai `st.context.url` (tersedia sejak Streamlit
    1.37). Ini kunci perbaikan bug "link/QR selalu localhost": begitu guru
    membuka aplikasi versi online (mis. https://sakuguru-xyz.streamlit.app)
    lalu membuat kuis, URL yang terdeteksi otomatis adalah URL online
    tersebut -- BUKAN localhost lagi -- sehingga link & QR yang dibagikan
    ke siswa benar-benar bisa diakses dari perangkat siswa manapun.

    Mengembalikan None jika deteksi gagal (mis. versi Streamlit lama),
    supaya UI bisa fallback ke input manual tanpa membuat aplikasi crash.
    """
    try:
        url = st.context.url
        if not url:
            return None
        return url.rstrip("/")
    except Exception:
        return None


def page_bank_soal_guru():
    """Khusus role='guru' -- pemeriksaan hak akses dilakukan di app.py (routing)
    dan diulang di sini sebagai lapisan keamanan kedua (defense-in-depth)."""
    if st.session_state.get("role") != "guru":
        st.error("Halaman ini khusus untuk akun Guru.")
        return

    st.markdown("<h2 style='font-weight:800; color:#1e3a8a;'>🛠️ Manajemen Bank Soal</h2>", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["📋 Bank Soal Klasik", "🔗 Buat Kuis & QR Code"])
    with tab1:
        _page_bank_soal_klasik()
    with tab2:
        _page_buat_kuis_qr()


# ===========================================================================
# TAB 1 — Bank Soal Klasik (soal satuan, dikerjakan lewat menu Kuis
# Interaktif berdasarkan filter mapel/kelas). Tidak diubah dari versi
# sebelumnya.
# ===========================================================================
def _page_bank_soal_klasik():
    st.markdown("<p style='color:#64748b;'>Soal otomatis tersimpan dan dikelompokkan berdasarkan Paket Kuis.</p>", unsafe_allow_html=True)

    with st.form("form_soal", clear_on_submit=True):
        paket_kuis = st.text_input("Nama Paket Kuis", placeholder="Contoh: Latihan UTS Ganjil", help="Biar soalnya ngumpul jadi satu paket")
        col1, col2 = st.columns(2)
        with col1:
            mapel = st.selectbox("Mata Pelajaran", ["Matematika", "IPAS", "Bahasa Indonesia", "Pendidikan Pancasila", "Seni Budaya"])
        with col2:
            kelas = st.selectbox("Target Kelas", ["Kelas 1", "Kelas 2", "Kelas 3", "Kelas 4", "Kelas 5", "Kelas 6"])

        pertanyaan = st.text_area("Butir Pertanyaan Soal")
        colA, colB = st.columns(2)
        with colA:
            a = st.text_input("Pilihan Jawaban A")
            b = st.text_input("Pilihan Jawaban B")
        with colB:
            c = st.text_input("Pilihan Jawaban C")
            d = st.text_input("Pilihan Jawaban D")

        jawaban = st.selectbox("Kunci Jawaban Benar", ["A", "B", "C", "D"])

        if st.form_submit_button("Tambahkan ke Bank Soal 🚀", use_container_width=True):
            if pertanyaan.strip() == "" or a.strip() == "" or paket_kuis.strip() == "":
                st.warning("Nama Paket, Pertanyaan dan minimal Pilihan A & B wajib diisi!")
            else:
                tambah_soal(paket_kuis.strip(), mapel, kelas, pertanyaan.strip(), a.strip(), b.strip(),
                            c.strip() or None, d.strip() or None, jawaban,
                            dibuat_oleh=st.session_state.get("username", "guru"))
                st.success(f"Soal berhasil disimpan di paket '{paket_kuis}'!")
                st.rerun()

    st.markdown("---")
    st.subheader("📋 Koleksi Bank Soal (Berdasarkan Paket)")
    soal_semua = semua_soal()

    if not soal_semua:
        st.info("Belum ada soal kuis yang dibuat.")
        return

    filter_mapel = st.selectbox(
        "Filter tampilan berdasarkan mapel",
        ["Semua Mapel"] + sorted(set(s["mapel"] for s in soal_semua)),
        key="filter_bank_soal",
    )
    soal_tampil = [s for s in soal_semua if filter_mapel == "Semua Mapel" or s["mapel"] == filter_mapel]

    if not soal_tampil:
        st.info("Tidak ada soal untuk filter mapel ini.")
        return

    # Proses Grouping Berdasarkan Paket Kuis (satu-satunya tampilan koleksi
    # soal -- tidak ada lagi daftar terpisah yang menampilkan soal yang sama
    # dua kali, supaya tidak ada fitur ganda / duplikat di halaman ini).
    paket_dict = {}
    for s in soal_tampil:
        pkt = s.get("paket_kuis", "Umum")
        paket_dict.setdefault(pkt, []).append(s)

    for nama_paket, list_soal in paket_dict.items():
        with st.expander(f"📁 Paket Kuis: {nama_paket} ({len(list_soal)} Soal)"):
            for s in list_soal:
                colX, colY = st.columns([1, 2])
                with colX:
                    st.image(s["gambar_url"] or url_placeholder(s["mapel"], 300, 200), use_container_width=True)
                with colY:
                    st.write(f"**Pertanyaan:** {s['pertanyaan']}")
                    st.caption(f"Mapel: {s['mapel']} | {s['kelas']}")
                    st.write(f"A. {s['pilihan_a']}  |  B. {s['pilihan_b']}  |  C. {s['pilihan_c'] or '-'}  |  D. {s['pilihan_d'] or '-'}")
                    st.write(f"**Kunci Jawaban:** {s['jawaban_benar']}")
                    st.caption(f"Dibuat oleh: {s['dibuat_oleh'] or '-'}")
                if st.button("🗑️ Hapus Soal Ini", key=f"hapus_{s['id_soal']}", use_container_width=True):
                    hapus_soal(s["id_soal"])
                    st.success("Soal berhasil dihapus.")
                    st.rerun()
                st.divider()

            slug_paket = "".join(ch if ch.isalnum() else "_" for ch in nama_paket)
            konfirmasi_key = f"konfirmasi_hapus_paket_{slug_paket}"

            if not st.session_state.get(konfirmasi_key):
                if st.button("🗑️ Hapus Paket Ini (semua soal di dalamnya)", key=f"hapus_paket_{slug_paket}", use_container_width=True):
                    st.session_state[konfirmasi_key] = True
                    st.rerun()
            else:
                st.warning(f"Yakin ingin menghapus seluruh {len(list_soal)} soal di paket '{nama_paket}'? Tindakan ini tidak bisa dibatalkan.")
                colY, colN = st.columns(2)
                with colY:
                    if st.button("✅ Ya, Hapus Paket", key=f"confirm_hapus_{slug_paket}", type="primary", use_container_width=True):
                        hapus_paket_soal(nama_paket)
                        st.session_state.pop(konfirmasi_key, None)
                        st.success(f"Paket '{nama_paket}' berhasil dihapus.")
                        st.rerun()
                with colN:
                    if st.button("Batal", key=f"cancel_hapus_{slug_paket}", use_container_width=True):
                        st.session_state.pop(konfirmasi_key, None)
                        st.rerun()


# ===========================================================================
# TAB 2 — Buat Kuis & QR Code (FITUR BARU)
# Guru menyusun kumpulan soal (draft disimpan di session_state agar tidak
# hilang saat halaman rerun), lalu menyimpannya sebagai satu "kuis" dengan
# id unik. Siswa cukup scan QR / buka link (?kuis_id=XXXX) untuk mengerjakan.
# ===========================================================================
def _buat_qr_bytes(data: str) -> bytes:
    """Generate QR Code 100% di memori (io.BytesIO) -- TIDAK menulis file
    apapun ke disk, sehingga aman saat dideploy ke server manapun (termasuk
    Streamlit Community Cloud yang storage-nya ephemeral/read-only)."""
    img = qrcode.make(data)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _page_buat_kuis_qr():
    st.markdown(
        "<p style='color:#64748b;'>Susun beberapa soal jadi satu paket kuis, lalu bagikan ke siswa lewat "
        "link atau QR Code — cocok untuk kuis dadakan/ujian per sesi tanpa perlu siswa memilih mapel/kelas manual.</p>",
        unsafe_allow_html=True
    )

    # Draft soal disimpan di session_state supaya TIDAK hilang saat form
    # di-submit berkali-kali (setiap "Tambah Soal" memicu rerun halaman).
    if "draft_soal_kuis" not in st.session_state:
        st.session_state.draft_soal_kuis = []

    # Deteksi otomatis URL aplikasi SEKALI di awal render halaman, lalu
    # simpan ke session_state sebagai nilai awal -- supaya link & QR Code
    # TIDAK PERNAH menampilkan 'localhost' begitu aplikasi sudah dideploy
    # (guru tidak perlu mengetik URL secara manual lagi).
    if "base_url_app" not in st.session_state:
        terdeteksi = _deteksi_base_url_otomatis()
        st.session_state.base_url_app = terdeteksi or "http://localhost:8501"

    # ---------------- Pemilihan Tipe Soal (DI LUAR form) ----------------
    # PENTING: sengaja diletakkan DI LUAR st.form(). Widget di dalam form
    # baru "hidup" (memicu rerun) setelah tombol submit ditekan -- jadi
    # kalau radio Tipe Soal ada DI DALAM form, memilih "Isian Singkat" TIDAK
    # akan langsung menyembunyikan kolom Pilihan A-D (baru hilang setelah
    # submit, membingungkan guru). Dengan diletakkan di luar form, memilih
    # "Isian Singkat" langsung menyembunyikan kolom pilihan ganda saat itu juga.
    st.markdown("#### ➕ Tambah Soal ke Draft")
    tipe = st.radio("Tipe Soal", ["Pilihan Ganda", "Isian Singkat"], horizontal=True, key="tipe_soal_draft")

    with st.form("form_tambah_soal_draft", clear_on_submit=True):
        pertanyaan = st.text_area("Pertanyaan")

        a = b = c = d = ""
        if tipe == "Pilihan Ganda":
            colA, colB = st.columns(2)
            with colA:
                a = st.text_input("Pilihan A")
                b = st.text_input("Pilihan B")
            with colB:
                c = st.text_input("Pilihan C")
                d = st.text_input("Pilihan D")
            jawaban = st.selectbox("Jawaban Benar", ["A", "B", "C", "D"])
        else:
            jawaban = st.text_input("Jawaban Benar (Isian)", placeholder="Contoh: Jakarta")

        submit_tambah = st.form_submit_button("➕ Tambah Soal Ini ke Daftar", use_container_width=True)

        if submit_tambah:
            if not pertanyaan.strip() or not str(jawaban).strip():
                st.warning("Pertanyaan dan jawaban wajib diisi!")
            else:
                st.session_state.draft_soal_kuis.append({
                    "tipe_soal": "pilihan_ganda" if tipe == "Pilihan Ganda" else "isian",
                    "pertanyaan": pertanyaan.strip(),
                    "pilihan_a": a.strip() or None,
                    "pilihan_b": b.strip() or None,
                    "pilihan_c": c.strip() or None,
                    "pilihan_d": d.strip() or None,
                    "jawaban_benar": str(jawaban).strip(),
                })
                st.success(f"Soal ditambahkan ke draft! Total sekarang: {len(st.session_state.draft_soal_kuis)} soal.")
                st.rerun()

    # ---------------- Daftar soal yang sudah masuk draft ----------------
    if st.session_state.draft_soal_kuis:
        st.markdown(f"#### 📝 Daftar Soal Draft ({len(st.session_state.draft_soal_kuis)} soal)")
        for i, s in enumerate(st.session_state.draft_soal_kuis):
            colX, colY = st.columns([5, 1])
            with colX:
                label_tipe = "Pilihan Ganda" if s["tipe_soal"] == "pilihan_ganda" else "Isian"
                st.write(f"**{i + 1}. [{label_tipe}]** {s['pertanyaan']}  \n✅ Jawaban: `{s['jawaban_benar']}`")
            with colY:
                if st.button("🗑️", key=f"hapus_draft_{i}", help="Hapus soal ini dari draft"):
                    st.session_state.draft_soal_kuis.pop(i)
                    st.rerun()

        st.markdown("---")
        st.markdown("#### 🚀 Simpan Sebagai Kuis & Buat Link + QR Code")

        judul_kuis = st.text_input("Judul Kuis", placeholder="Contoh: Ulangan Harian Matematika Bab Pecahan")
        mapel_kuis = st.selectbox(
            "Mata Pelajaran", ["Matematika", "IPAS", "Bahasa Indonesia", "Pendidikan Pancasila", "Seni Budaya"],
            key="mapel_kuis_qr"
        )

        # URL dasar aplikasi -- sudah DIISI OTOMATIS lewat deteksi st.context.url
        # di atas (anti-localhost saat sudah dideploy). Tetap bisa diedit
        # manual sebagai jaring pengaman kalau deteksi meleset (mis. di
        # balik custom domain/proxy).
        base_url_saat_ini = st.session_state.base_url_app
        if "localhost" in base_url_saat_ini or "127.0.0.1" in base_url_saat_ini:
            st.caption("⚠️ Terdeteksi kamu masih membuka aplikasi versi lokal (localhost). Link/QR ini HANYA akan berfungsi di komputer ini. Setelah aplikasi dideploy online, buka lagi halaman ini agar URL publik terdeteksi otomatis, atau isi manual di bawah.")
        else:
            st.caption(f"🌐 URL aplikasi terdeteksi otomatis dari browser kamu: `{base_url_saat_ini}`")

        base_url = st.text_input(
            "URL Aplikasi Kamu",
            value=base_url_saat_ini,
            help="Terisi otomatis dari URL yang sedang kamu buka. Ubah manual hanya jika hasil deteksinya keliru."
        )
        st.session_state.base_url_app = base_url

        if st.button("🚀 Simpan & Buat Link + QR Code", type="primary", use_container_width=True):
            if not judul_kuis.strip():
                st.warning("Judul kuis wajib diisi!")
            else:
                id_kuis_baru = buat_kuis_baru(
                    judul_kuis.strip(), mapel_kuis,
                    st.session_state.draft_soal_kuis,
                    dibuat_oleh=st.session_state.get("username", "guru"),
                )
                st.session_state.draft_soal_kuis = []
                st.session_state.kuis_terakhir_dibuat = id_kuis_baru
                st.rerun()
    else:
        st.info("Belum ada soal di draft. Tambahkan soal lewat form di atas terlebih dahulu.")

    # ---------------- Tampilkan link + QR kuis yang baru saja dibuat ----------------
    if st.session_state.get("kuis_terakhir_dibuat"):
        id_kuis = st.session_state.kuis_terakhir_dibuat
        info_kuis = ambil_kuis(id_kuis)
        if info_kuis:
            base = st.session_state.get("base_url_app", "http://localhost:8501").rstrip("/")
            link_lengkap = f"{base}/?kuis_id={id_kuis}"

            st.success(f"🎉 Kuis '{info_kuis['judul_kuis']}' berhasil dibuat!")
            st.markdown("**Bagikan link ini ke siswa:**")
            st.code(link_lengkap, language=None)

            qr_bytes = _buat_qr_bytes(link_lengkap)
            st.image(qr_bytes, caption=f"📱 Scan untuk mengerjakan: {info_kuis['judul_kuis']}", width=260)

            if st.button("Tutup Notifikasi Ini"):
                st.session_state.kuis_terakhir_dibuat = None
                st.rerun()

    # ---------------- Riwayat kuis yang pernah dibuat guru ini ----------------
    st.markdown("---")
    st.markdown("#### 📚 Riwayat Kuis yang Kamu Buat")
    daftar_kuis = daftar_kuis_milik_guru(st.session_state.get("username", ""))

    if not daftar_kuis:
        st.caption("Belum ada kuis yang dibuat lewat fitur ini.")
        return

    for k in daftar_kuis:
        with st.expander(f"{k['judul_kuis']} — ID: {k['id_kuis']}"):
            base = st.session_state.get("base_url_app", "http://localhost:8501").rstrip("/")
            link = f"{base}/?kuis_id={k['id_kuis']}"
            st.code(link, language=None)
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📱 Tampilkan QR Code", key=f"qr_{k['id_kuis']}", use_container_width=True):
                    st.image(_buat_qr_bytes(link), width=220)
            with col2:
                if st.button("🗑️ Hapus Kuis Ini", key=f"del_{k['id_kuis']}", use_container_width=True):
                    hapus_kuis(k["id_kuis"])
                    st.success("Kuis berhasil dihapus.")
                    st.rerun()

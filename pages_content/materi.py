import streamlit as st
from database import tambah_materi_db, semua_materi_db, hapus_materi_db

def page_materi():
    st.markdown("<h2 style='font-weight:800; color:#1e3a8a;'>📚 Materi Pembelajaran</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#64748b; margin-top:-8px;'>Materi tersusun sistematis per kelas & mapel — lengkap dengan rangkuman dan link video YouTube.</p>",
        unsafe_allow_html=True
    )

    # ==========================================
    # 1. FORM TAMBAH MATERI (KHUSUS ROLE GURU)
    # ==========================================
    if st.session_state.get("role") == "guru":
        with st.expander("➕ Tambah Materi Baru (Khusus Guru)", expanded=False):
            with st.form("form_tambah_materi", clear_on_submit=True):
                judul = st.text_input("Judul / Topik Materi", placeholder="Contoh: Pecahan Sederhana")
                col1, col2 = st.columns(2)
                with col1:
                    mapel = st.selectbox("Mata Pelajaran", ["Matematika", "IPAS", "Bahasa Indonesia", "Pendidikan Pancasila", "Seni Budaya"])
                with col2:
                    kelas = st.selectbox("Target Kelas", ["Kelas 1", "Kelas 2", "Kelas 3", "Kelas 4", "Kelas 5", "Kelas 6"])
                
                rangkuman = st.text_area("Rangkuman Materi", placeholder="Ketik ringkasan materi di sini...")
                link_youtube = st.text_input("Link YouTube (Opsional)", placeholder="Contoh: https://youtube.com/watch?v=...")
                
                if st.form_submit_button("Simpan Materi 🚀", use_container_width=True):
                    if judul.strip() == "" or rangkuman.strip() == "":
                        st.error("Judul dan Rangkuman wajib diisi!")
                    else:
                        tambah_materi_db(judul, mapel, kelas, rangkuman, link_youtube, st.session_state.get("username", "guru"))
                        st.success("Materi berhasil disimpan di Database!")
                        st.rerun()

    st.markdown("---")

    # ==========================================
    # 2. FITUR FILTER & PENCARIAN 
    # ==========================================
    col1, col2, col3 = st.columns([1, 1, 1.4])
    with col1:
        mapel_pilih = st.selectbox("Mata Pelajaran", ["Semua Mapel", "Matematika", "IPAS", "Bahasa Indonesia", "Pendidikan Pancasila", "Seni Budaya"], key="materi_mapel")
    with col2:
        kelas_pilih = st.selectbox("Kelas", ["Semua Kelas", "Kelas 1", "Kelas 2", "Kelas 3", "Kelas 4", "Kelas 5", "Kelas 6"], key="materi_kelas")
    with col3:
        kata_kunci = st.text_input("🔍 Cari topik materi...", placeholder="Contoh: pecahan, ekosistem...", key="materi_cari")

    # Ambil SEMUA data dari database
    materi_db = semua_materi_db()
    
    # Proses Pencarian & Filter pakai Python
    hasil = []
    for m in materi_db:
        cocok_mapel = (mapel_pilih == "Semua Mapel") or (m["mapel"] == mapel_pilih)
        cocok_kelas = (kelas_pilih == "Semua Kelas") or (m["kelas"] == kelas_pilih)
        cocok_kunci = True
        
        if kata_kunci.strip():
            kunci_lower = kata_kunci.lower()
            cocok_kunci = (kunci_lower in m["judul"].lower()) or (kunci_lower in m["rangkuman"].lower())
            
        if cocok_mapel and cocok_kelas and cocok_kunci:
            hasil.append(m)

    st.markdown(f"<p style='color:#94a3b8; font-size:0.85rem;'>Menampilkan {len(hasil)} topik</p>", unsafe_allow_html=True)

    if not hasil:
        st.info("Tidak ada materi yang cocok dengan pencarian atau belum ada materi di Database.")
        return

    # ==========================================
    # 3. MENAMPILKAN KARTU MATERI & TOMBOL HAPUS
    # ==========================================
    for m in hasil:
        with st.container():
            st.markdown(f"""
                <span class="materi-tag">{m['mapel']}</span>
                <span class="materi-tag-kelas">{m['kelas']}</span>
                <div class="materi-title" style="font-size:1.2rem; font-weight:bold; margin-top:8px;">{m['judul']}</div>
                <p style="color:#475569; font-size:0.93rem; line-height:1.5;">{m['rangkuman']}</p>
            """, unsafe_allow_html=True)
            
            if m['link_youtube']:
                st.markdown(f"""<a class="yt-btn" href="{m['link_youtube']}" target="_blank" style="text-decoration:none; color:#1e3a8a; font-weight:bold;">▶ Tonton Video Pembahasan di YouTube</a>""", unsafe_allow_html=True)
            
            # === TOMBOL HAPUS DITARUH DI SINI ===
            # Hanya muncul jika akun adalah guru
            if st.session_state.get("role") == "guru":
                # Kita gunakan popover agar muncul kotak konfirmasi
                with st.popover("🗑️ Hapus Materi"):
                    st.warning(f"Yakin ingin menghapus materi '{m['judul']}'?")
                    if st.button("Ya, Hapus Sekarang", key=f"konfirmasi_hapus_{m['id_materi']}"):
                        hapus_materi_db(m['id_materi'])
                        st.success("Materi berhasil dihapus!")
                        st.rerun() # Refresh untuk update tampilan

            st.markdown("<hr style='border-color:#f1f5f9; margin: 1.4rem 0;'>", unsafe_allow_html=True)
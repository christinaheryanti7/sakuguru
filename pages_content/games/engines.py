"""
engines.py
==========
PENDEKATAN TEMPLATE/MODULAR untuk 30 game (sesuai spesifikasi).

Alih-alih menulis 30 blok HTML/JS terpisah dari nol, modul ini berisi
~15 "mesin" (engine) permainan generik yang masing-masing menerima payload
data (JSON) berbeda. Satu mesin bisa dipakai ulang untuk beberapa game
dengan konten & tema berbeda -- persis seperti cara Wordwall/Quizizz bekerja.
`registry.py` lalu memasangkan tiap satu dari 30 game ke salah satu mesin ini
beserta datanya masing-masing.

Setiap fungsi engine menerima **kwargs berisi konfigurasi (judul, instruksi,
data soal/konten) lalu mengembalikan string HTML+JS siap render lewat
streamlit.components.v1.html.

Semua aset visual (jika ada) lewat utils_image (URL publik / PIL) -- tidak
ada file lokal yang dipanggil sama sekali.
"""

import json
import streamlit.components.v1 as components

BASE_STYLE = """
<style>
  * { box-sizing: border-box; font-family: 'Inter', 'Segoe UI', 'Plus Jakarta Sans', sans-serif; }
  html, body { margin:0; padding:0; }
  body { overflow-x:hidden; }

  @keyframes gameFadeIn { from { opacity:0; transform: translateY(10px); } to { opacity:1; transform: translateY(0); } }
  @keyframes popIn { 0% { opacity:0; transform: scale(.85); } 100% { opacity:1; transform: scale(1); } }
  @keyframes shakeWrong { 10%, 90% { transform: translateX(-2px); } 20%, 80% { transform: translateX(3px); } 30%, 50%, 70% { transform: translateX(-5px); } 40%, 60% { transform: translateX(5px); } }
  @keyframes pulseCorrect { 0% { transform: scale(1); } 40% { transform: scale(1.05); } 100% { transform: scale(1); } }

  .game-wrap {
    background: linear-gradient(135deg, #f0f9ff 0%, #eff6ff 100%);
    border: 1px solid #dbeafe;
    border-radius: 20px; padding: 24px; min-height: 100%;
    animation: gameFadeIn .35s ease-out both;
  }
  .game-header {
    display:flex; justify-content:space-between; align-items:center;
    margin-bottom:16px; flex-wrap:wrap; gap:10px;
    animation: gameFadeIn .4s ease-out both;
  }
  .game-title { font-size:1.28rem; font-weight:800; color:#1e3a8a; letter-spacing:-0.01em; }
  .score-badge, .info-badge {
    background:white; border:2px solid #bfdbfe; color:#1e40af; font-weight:700;
    padding:6px 14px; border-radius:999px; font-size:0.88rem;
    box-shadow: 0 2px 6px rgba(30,64,175,0.08);
    transition: transform .15s ease;
  }
  .score-badge:hover, .info-badge:hover { transform: translateY(-1px); }
  .game-instr {
    color:#475569; margin: 0 0 16px 0; font-size: 0.95rem; line-height:1.5;
    background: rgba(255,255,255,0.6); border-left: 3px solid #93c5fd;
    padding: 8px 12px; border-radius: 8px;
    animation: gameFadeIn .45s ease-out both;
  }

  .game-btn {
    background:#1CB0F6; color:white; border:none; padding:10px 22px; border-radius:12px;
    font-weight:700; font-size:0.92rem; cursor:pointer; box-shadow: 0 3px 0 #1899d6;
    transition: filter .12s ease, transform .12s ease, box-shadow .12s ease;
  }
  .game-btn:hover { filter:brightness(1.07); transform: translateY(-1px); }
  .game-btn:active { transform: translateY(3px); box-shadow:none; }
  .game-btn.green { background:#58CC02; box-shadow:0 3px 0 #46a302; }
  .game-btn.red { background:#FF4B4B; box-shadow:0 3px 0 #d63c3c; }
  .game-btn.orange { background:#FF9600; box-shadow:0 3px 0 #d67e00; }

  .feedback { font-weight:700; margin-top:10px; font-size:1.0rem; min-height:24px; transition: color .15s ease; }
  .feedback.ok { color:#58CC02; animation: popIn .25s ease-out both; }
  .feedback.no { color:#FF4B4B; animation: popIn .25s ease-out both; }

  .grid-1 { display:grid; grid-template-columns:1fr; gap:10px; }
  .grid-2 { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; }
  .grid-3 { display:grid; grid-template-columns:repeat(3,1fr); gap:10px; }
  .grid-4 { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }

  .card-btn {
    background:white; border:2px solid #e2e8f0; border-radius:14px; padding:14px;
    font-size:1.05rem; font-weight:700; color:#1e293b; cursor:pointer; text-align:center;
    transition: transform .15s ease, border-color .15s ease, box-shadow .15s ease, background-color .15s ease;
    box-shadow: 0 2px 6px rgba(15,23,42,0.04);
    animation: popIn .3s ease-out both;
  }
  .card-btn:hover { border-color:#93c5fd; transform: translateY(-3px); box-shadow: 0 6px 14px rgba(28,176,246,0.18); }
  .card-btn:active { transform: translateY(0); }
  .card-btn.correct { background:#dcfce7; border-color:#58CC02; color:#2f7a02; animation: pulseCorrect .35s ease-out; }
  .card-btn.wrong { background:#fee2e2; border-color:#FF4B4B; color:#b91c1c; animation: shakeWrong .4s ease-out; }
  .card-btn.flipped { background:#dbeafe; border-color:#1CB0F6; }
  .card-btn.matched { background:#dcfce7; border-color:#58CC02; opacity:0.55; }

  .bin { transition: border-color .15s ease, background-color .15s ease, transform .1s ease; }

  .progress-bar-bg { background:#e2e8f0; border-radius:999px; height:10px; overflow:hidden; margin: 6px 0 14px 0; }
  .progress-bar-fill { background: linear-gradient(90deg, #1CB0F6, #58CC02); height:100%; transition: width .35s ease; border-radius: 999px; }

  .pill { display:inline-block; background:#eff6ff; color:#1e40af; font-size:0.72rem; font-weight:700; padding:2px 9px; border-radius:999px; }

  input[type=text].game-input {
    border:2px solid #e2e8f0; border-radius:12px; padding:10px 14px; font-size:1.05rem;
    font-weight:700; width:100%; text-align:center; color:#1e293b;
    transition: border-color .15s ease, box-shadow .15s ease;
  }
  input[type=text].game-input:focus { outline:none; border-color:#1CB0F6; box-shadow: 0 0 0 3px rgba(28,176,246,0.15); }

  ::-webkit-scrollbar { width: 8px; height: 8px; }
  ::-webkit-scrollbar-thumb { background: #bfdbfe; border-radius: 999px; }
  ::-webkit-scrollbar-track { background: transparent; }
</style>
"""


def _render(html_body, height=560):
    components.html(BASE_STYLE + html_body, height=height, scrolling=True)


def _j(data):
    return json.dumps(data, ensure_ascii=False)


# ===========================================================================
# ENGINE 1: MCQ TIMER RACE -- jawab sebanyak mungkin soal pilihan ganda
# dalam batas waktu tertentu. payload: list soal {soal, opsi[], jawaban}
# ===========================================================================
def engine_mcq_timer(judul, icon, instruksi, soal_list, durasi=30, height=520):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div style="display:flex; gap:8px;">
          <div class="info-badge" id="waktu">⏳ {durasi}s</div>
          <div class="score-badge" id="score">Skor: 0</div>
        </div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="text-align:center; margin:16px 0;">
        <div style="font-size:1.5rem; font-weight:800; color:#1e293b;" id="soalTeks">-</div>
      </div>
      <div class="grid-2" id="board"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <button class="game-btn" style="margin-top:10px;" onclick="mulaiGame()">🔄 Main Lagi</button>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let skor=0, waktu={durasi}, timerId=null, soalIdx=null;
      function acak(a){{ return [...a].sort(()=>Math.random()-0.5); }}
      function soalBaru(){{
        soalIdx = Math.floor(Math.random()*BANK.length);
        const s = BANK[soalIdx];
        document.getElementById('soalTeks').innerText = s.soal;
        const board = document.getElementById('board');
        board.innerHTML='';
        acak(s.opsi).forEach(o=>{{
          const el = document.createElement('div');
          el.className='card-btn';
          el.innerText=o;
          el.onclick=()=>jawab(o, el);
          board.appendChild(el);
        }});
      }}
      function jawab(o, el){{
        if(o === BANK[soalIdx].jawaban){{
          skor += 10;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          setTimeout(soalBaru, 350);
        }} else {{
          el.classList.add('wrong');
          setTimeout(()=>el.classList.remove('wrong'), 300);
        }}
      }}
      function mulaiGame(){{
        skor=0; waktu={durasi};
        document.getElementById('score').innerText='Skor: 0';
        document.getElementById('fb').innerText='';
        clearInterval(timerId);
        timerId = setInterval(()=>{{
          waktu--;
          document.getElementById('waktu').innerText='⏳ '+waktu+'s';
          if(waktu<=0){{
            clearInterval(timerId);
            document.getElementById('board').innerHTML='';
            document.getElementById('soalTeks').innerText='⏰ Waktu Habis!';
            document.getElementById('fb').className='feedback ok';
            document.getElementById('fb').innerText='Skor akhir kamu: '+skor;
          }}
        }}, 1000);
        soalBaru();
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 2: MCQ LIVES -- jawab soal pilihan ganda dengan sistem nyawa
# ===========================================================================
def engine_mcq_lives(judul, icon, instruksi, soal_list, nyawa_awal=3, height=520):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div style="display:flex; gap:8px;">
          <div class="info-badge" id="nyawa">{'❤️'*nyawa_awal}</div>
          <div class="score-badge" id="score">Skor: 0</div>
        </div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="text-align:center; margin:16px 0;">
        <div style="font-size:1.5rem; font-weight:800; color:#1e293b;" id="soalTeks">-</div>
      </div>
      <div class="grid-2" id="board"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <button class="game-btn" style="margin-top:10px;" onclick="mulaiGame()">🔄 Main Lagi</button>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      const NYAWA_AWAL = {nyawa_awal};
      let skor=0, nyawa=NYAWA_AWAL, soalIdx=null;
      function acak(a){{ return [...a].sort(()=>Math.random()-0.5); }}
      function soalBaru(){{
        soalIdx = Math.floor(Math.random()*BANK.length);
        const s = BANK[soalIdx];
        document.getElementById('soalTeks').innerText = s.soal;
        const board = document.getElementById('board');
        board.innerHTML='';
        acak(s.opsi).forEach(o=>{{
          const el = document.createElement('div');
          el.className='card-btn';
          el.innerText=o;
          el.onclick=()=>jawab(o, el);
          board.appendChild(el);
        }});
      }}
      function jawab(o, el){{
        if(o === BANK[soalIdx].jawaban){{
          skor += 10;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          setTimeout(soalBaru, 350);
        }} else {{
          el.classList.add('wrong');
          nyawa--;
          document.getElementById('nyawa').innerText = '❤️'.repeat(Math.max(nyawa,0)) + '🖤'.repeat(NYAWA_AWAL-Math.max(nyawa,0));
          if(nyawa<=0){{
            document.getElementById('board').innerHTML='';
            document.getElementById('soalTeks').innerText='💥 Game Over!';
            document.getElementById('fb').className='feedback no';
            document.getElementById('fb').innerText='Skor akhir kamu: '+skor+'. Coba lagi ya!';
          }}
        }}
      }}
      function mulaiGame(){{
        skor=0; nyawa=NYAWA_AWAL;
        document.getElementById('score').innerText='Skor: 0';
        document.getElementById('nyawa').innerText='❤️'.repeat(NYAWA_AWAL);
        document.getElementById('fb').innerText='';
        soalBaru();
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 3: MEMORY MATCH -- mencocokkan pasangan kartu
# payload: list pasangan [[tampilan1, id], [tampilan2, id]] -> pairs: [[a,b,id],...]
# ===========================================================================
def engine_memory_match(judul, icon, instruksi, pasangan, height=520):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Cocok: 0/{len(pasangan)}</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div class="grid-4" id="board"></div>
    </div>
    <script>
      const PASANGAN = {_j(pasangan)};
      let kartu = [];
      PASANGAN.forEach(p=>{{ kartu.push({{v:p[0], id:p[2]}}); kartu.push({{v:p[1], id:p[2]}}); }});
      kartu.sort(()=>Math.random()-0.5);
      let terbuka=[], cocok=0, mengunci=false;
      const board = document.getElementById('board');
      kartu.forEach((k)=>{{
        const el = document.createElement('div');
        el.className='card-btn';
        el.innerText='❓';
        el.dataset.value=k.v; el.dataset.id=k.id; el.dataset.state='tutup';
        el.onclick=()=>bukaKartu(el);
        board.appendChild(el);
      }});
      function bukaKartu(el){{
        if(mengunci || el.dataset.state !== 'tutup') return;
        el.innerText = el.dataset.value;
        el.classList.add('flipped'); el.dataset.state='buka';
        terbuka.push(el);
        if(terbuka.length===2){{
          mengunci=true;
          setTimeout(()=>{{
            const [a,b]=terbuka;
            if(a.dataset.id===b.dataset.id){{
              a.classList.add('matched'); b.classList.add('matched');
              a.dataset.state='cocok'; b.dataset.state='cocok';
              cocok++;
              document.getElementById('score').innerText='Cocok: '+cocok+'/{len(pasangan)}';
            }} else {{
              a.innerText='❓'; b.innerText='❓';
              a.classList.remove('flipped'); b.classList.remove('flipped');
              a.dataset.state='tutup'; b.dataset.state='tutup';
            }}
            terbuka=[]; mengunci=false;
          }}, 700);
        }}
      }}
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 4: SEQUENCE CLICK -- klik item secara urut sesuai urutan yang benar
# payload: urutan_benar = list of string (urutan target)
# ===========================================================================
def engine_sequence_click(judul, icon, instruksi, urutan_benar, height=520, kolom=3):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="background:white; border:2px solid #e2e8f0; border-radius:14px; padding:12px; min-height:44px; font-weight:700; color:#1e3a8a; margin-bottom:12px;" id="susunan"></div>
      <div class="grid-{kolom}" id="board"></div>
      <div class="feedback" id="fb"></div>
      <button class="game-btn" style="margin-top:10px;" onclick="mulaiGame()">🔄 Ulangi</button>
    </div>
    <script>
      const URUTAN = {_j(urutan_benar)};
      let target=0, skor=0;
      function acak(a){{ return [...a].sort(()=>Math.random()-0.5); }}
      function mulaiGame(){{
        target=0; skor=0;
        document.getElementById('score').innerText='Skor: 0';
        document.getElementById('susunan').innerText='';
        document.getElementById('fb').innerText='';
        const board = document.getElementById('board');
        board.innerHTML='';
        acak(URUTAN).forEach(item=>{{
          const el = document.createElement('div');
          el.className='card-btn';
          el.innerText=item;
          el.style.fontSize='0.85rem';
          el.onclick=()=>pilih(item, el);
          board.appendChild(el);
        }});
      }}
      function pilih(item, el){{
        if(el.classList.contains('correct')) return;
        if(item === URUTAN[target]){{
          el.classList.add('correct');
          target++; skor+=10;
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('susunan').innerText = 'Langkah '+target+': '+item;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Tepat, lanjutkan!';
          if(target===URUTAN.length){{
            document.getElementById('fb').innerText='🎉 Selesai! Semua urutan benar!';
          }}
        }} else {{
          el.classList.add('wrong');
          setTimeout(()=>el.classList.remove('wrong'), 400);
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Belum tepat, cari urutan ke-'+(target+1)+'.';
        }}
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 5: DRAG SORT -- seret item ke dalam kategori/bin yang benar
# payload: items=[{n, j}], bins=[{id, label, warna}]
# ===========================================================================
def engine_drag_sort(judul, icon, instruksi, items, bins, height=560):
    bins_html = "".join([
        f"""<div class="bin" id="bin-{b['id']}" data-jenis="{b['id']}"
             style="flex:1; min-width:130px; background:{b['warna']}22; border:2px dashed {b['warna']}; border-radius:14px; padding:14px; text-align:center; font-weight:700; color:{b['warna']}; min-height:100px;">
             {b['icon']}<br>{b['label']}</div>"""
        for b in bins
    ])
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div id="itemBox" style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:18px;"></div>
      <div style="display:flex; gap:14px; flex-wrap:wrap;">{bins_html}</div>
      <div class="feedback" id="fb"></div>
    </div>
    <script>
      const ITEMS = {_j(items)};
      let skor=0, totalBenar=0;
      const itemBox = document.getElementById('itemBox');
      ITEMS.forEach((s,i)=>{{
        const el = document.createElement('div');
        el.className='card-btn';
        el.draggable=true;
        el.innerText=s.n;
        el.id='item-'+i;
        el.dataset.jenis=s.j;
        el.style.cursor='grab';
        el.addEventListener('dragstart',(e)=>{{ e.dataTransfer.setData('text', el.id); }});
        itemBox.appendChild(el);
      }});
      document.querySelectorAll('.bin').forEach(bin=>{{
        bin.addEventListener('dragover',(e)=>e.preventDefault());
        bin.addEventListener('drop',(e)=>{{
          e.preventDefault();
          const id = e.dataTransfer.getData('text');
          const el = document.getElementById(id);
          if(!el) return;
          if(el.dataset.jenis === bin.dataset.jenis){{
            skor+=10; totalBenar++;
            document.getElementById('score').innerText='Skor: '+skor;
            el.remove();
            document.getElementById('fb').className='feedback ok';
            document.getElementById('fb').innerText='✅ Tepat sekali!';
            if(totalBenar === ITEMS.length){{
              document.getElementById('fb').innerText='🎉 Semua berhasil disortir dengan benar!';
            }}
          }} else {{
            document.getElementById('fb').className='feedback no';
            document.getElementById('fb').innerText='❌ Coba lagi, itu bukan tempatnya.';
          }}
        }});
      }});
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 6: PATH MAZE -- pilih opsi "terbaik" (terbesar/tercepat/tertepat) di
# tiap langkah untuk maju menyusuri labirin. generator_fn dieksekusi di
# Python untuk membuat soal (karena melibatkan logika perbandingan angka).
# payload: soal_list = list of {opsi: [...], jawaban: "..."} (pra-generate)
# ===========================================================================
def engine_path_maze(judul, icon, instruksi, soal_list, total_langkah=8, height=560):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div style="display:flex; gap:8px;">
          <div class="info-badge" id="posisi">Langkah: 0/{total_langkah}</div>
          <div class="score-badge" id="score">Skor: 0</div>
        </div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div class="progress-bar-bg"><div class="progress-bar-fill" id="bar" style="width:0%;"></div></div>
      <div class="grid-3" id="board"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <button class="game-btn" style="margin-top:10px;" onclick="mulaiGame()">🔄 Main Lagi</button>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      const TOTAL = {total_langkah};
      let langkah=0, skor=0;
      function soalBaru(){{
        const s = BANK[Math.floor(Math.random()*BANK.length)];
        const board = document.getElementById('board');
        board.innerHTML='';
        [...s.opsi].sort(()=>Math.random()-0.5).forEach(o=>{{
          const el = document.createElement('div');
          el.className='card-btn';
          el.innerText=o;
          el.onclick=()=>jawab(o, s.jawaban, el);
          board.appendChild(el);
        }});
      }}
      function jawab(o, jawabanBenar, el){{
        if(o === jawabanBenar){{
          skor+=10; langkah++;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('posisi').innerText='Langkah: '+langkah+'/'+TOTAL;
          document.getElementById('bar').style.width=(langkah/TOTAL*100)+'%';
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Maju satu langkah!';
          if(langkah>=TOTAL){{
            document.getElementById('board').innerHTML='';
            document.getElementById('fb').innerText='🏆 Selamat! Kamu berhasil sampai di ujung labirin!';
          }} else {{
            setTimeout(soalBaru, 450);
          }}
        }} else {{
          el.classList.add('wrong');
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Coba lagi!';
          setTimeout(()=>el.classList.remove('wrong'), 400);
        }}
      }}
      function mulaiGame(){{
        langkah=0; skor=0;
        document.getElementById('score').innerText='Skor: 0';
        document.getElementById('posisi').innerText='Langkah: 0/'+TOTAL;
        document.getElementById('bar').style.width='0%';
        document.getElementById('fb').innerText='';
        soalBaru();
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 7: SPIN WHEEL QUIZ -- putar roda lalu jawab soal acak dari bank campur
# payload: soal_list = [{mapel, soal, opsi[], jawaban}]
# ===========================================================================
def engine_spin_wheel(judul, icon, instruksi, soal_list, height=580):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="text-align:center; margin:14px 0;">
        <div style="font-size:2.8rem;" id="roda">🎡</div>
        <button class="game-btn green" onclick="putarRoda()">🎯 Putar Roda</button>
      </div>
      <div id="areaSoal" style="display:none;">
        <div class="info-badge" id="mapelSoal">Mapel</div>
        <div style="font-size:1.15rem; font-weight:800; color:#1e293b; margin:12px 0;" id="teksSoal"></div>
        <div class="grid-2" id="board"></div>
      </div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let skor=0, soalAktif=null;
      function putarRoda(){{
        document.getElementById('roda').style.transition='transform 0.8s';
        document.getElementById('roda').style.transform='rotate('+(360*3+Math.random()*360)+'deg)';
        document.getElementById('fb').innerText='';
        setTimeout(()=>{{
          soalAktif = BANK[Math.floor(Math.random()*BANK.length)];
          document.getElementById('areaSoal').style.display='block';
          document.getElementById('mapelSoal').innerText = soalAktif.mapel;
          document.getElementById('teksSoal').innerText = soalAktif.soal;
          const board = document.getElementById('board');
          board.innerHTML='';
          [...soalAktif.opsi].sort(()=>Math.random()-0.5).forEach(o=>{{
            const el = document.createElement('div');
            el.className='card-btn';
            el.innerText=o;
            el.onclick=()=>jawab(o, el);
            board.appendChild(el);
          }});
        }}, 800);
      }}
      function jawab(o, el){{
        if(o === soalAktif.jawaban){{
          skor+=10;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Benar! Putar lagi untuk soal baru.';
        }} else {{
          el.classList.add('wrong');
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Belum tepat, coba lagi.';
        }}
      }}
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 8: JIGSAW PUZZLE (WAJIB) -- gambar dipecah jadi ubin, siswa klik dua
# ubin untuk menukar posisi sampai tersusun benar. Gambar ubin di-generate
# 100% lokal lewat PIL (utils_image.buat_ubin_puzzle) supaya game tetap bisa
# dimainkan walau tanpa koneksi internet sama sekali.
# ===========================================================================
def engine_jigsaw_puzzle(judul, icon, instruksi, nama_hewan, ukuran=3, gambar_svg=None, height=620):
    """Puzzle ubin bertema HEWAN (bukan lagi kotak angka polos).

    Cara kerja: satu gambar hewan utuh (SVG, dibuat 100% di kode -- tidak
    perlu file/aset dari luar sehingga tidak akan gagal saat dideploy)
    dipotong menjadi ukuran x ukuran ubin memakai teknik CSS
    `background-position` (satu gambar besar, tiap ubin cuma menampilkan
    "jendela" potongannya) -- sama seperti puzzle geser klasik. Siswa
    menukar posisi 2 ubin dengan mengklik masing-masing satu kali sampai
    gambar hewan tersusun utuh kembali.
    """
    if not gambar_svg:
        gambar_svg = _svg_hewan_default()
    # Data-URI: SVG di-encode via urlencode (bukan base64) supaya tetap
    # ringan dan tidak butuh library tambahan.
    from urllib.parse import quote
    data_uri = "data:image/svg+xml," + quote(gambar_svg)
    persen_langkah = 100 / (ukuran - 1) if ukuran > 1 else 0

    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Langkah: 0</div>
      </div>
      <div style="background:#eff6ff; border:1.5px solid #bfdbfe; border-radius:12px; padding:12px 14px; margin-bottom:14px; display:flex; gap:14px; align-items:center; flex-wrap:wrap;">
        <img src="{data_uri}" style="width:84px; height:84px; border-radius:10px; border:2px solid white; box-shadow:0 2px 8px rgba(0,0,0,0.12); flex-shrink:0;">
        <div style="font-size:0.88rem; color:#1e3a8a; font-weight:600; line-height:1.5;">
          {instruksi}<br>
          🐾 Gambar yang harus kamu susun: <b>{nama_hewan}</b> (contoh kecil di samping ini).<br>
          🔢 Urutan ubin yang BENAR dibaca dari <b>kiri ke kanan</b>, lalu lanjut ke baris berikutnya di bawahnya (persis seperti membaca tulisan) -- ubin nomor 1 di pojok kiri atas, ubin terakhir di pojok kanan bawah.<br>
          👉 Cara main: klik SATU ubin (akan bertanda oranye), lalu klik ubin lain untuk menukar posisi keduanya. Ulangi sampai gambar {nama_hewan}-nya utuh kembali!
        </div>
      </div>
      <label style="display:flex; align-items:center; gap:6px; font-size:0.85rem; font-weight:700; color:#1e3a8a; margin-bottom:10px; cursor:pointer;">
        <input type="checkbox" id="toggleNomor" onchange="toggleNomorBantuan()" checked> Tampilkan nomor bantuan di tiap ubin
      </label>
      <div id="puzzleBoard" style="display:grid; grid-template-columns:repeat({ukuran}, 1fr); gap:4px; max-width:{ukuran*110}px; margin:0 auto; aspect-ratio:1/1;"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <div style="text-align:center;"><button class="game-btn" style="margin-top:12px;" onclick="acakPuzzle()">🔄 Acak Ulang</button></div>
    </div>
    <script>
      const UKURAN = {ukuran};
      const GAMBAR = "{data_uri}";
      const LANGKAH_PERSEN = {persen_langkah};
      let posisi = [], terpilih = null, langkah = 0, tampilNomor = true;
      function acakArr(a){{ for(let i=a.length-1;i>0;i--){{const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}} return a; }}
      function urutanBenar(){{ return [...Array(UKURAN*UKURAN).keys()]; }}
      function sudahBenar(){{ return posisi.every((v,i)=>v===i); }}
      function posisiCSS(idxUbinAsli){{
        const baris = Math.floor(idxUbinAsli / UKURAN);
        const kolom = idxUbinAsli % UKURAN;
        return (kolom*LANGKAH_PERSEN)+'% '+(baris*LANGKAH_PERSEN)+'%';
      }}
      function render(){{
        const board = document.getElementById('puzzleBoard');
        board.innerHTML = '';
        posisi.forEach((idxUbinAsli, slotIdx)=>{{
          const el = document.createElement('div');
          el.style.width = '100%';
          el.style.aspectRatio = '1/1';
          el.style.borderRadius = '8px';
          el.style.cursor = 'pointer';
          el.style.border = '3px solid white';
          el.style.position = 'relative';
          el.style.backgroundImage = "url('"+GAMBAR+"')";
          el.style.backgroundSize = (UKURAN*100)+'% '+(UKURAN*100)+'%';
          el.style.backgroundPosition = posisiCSS(idxUbinAsli);
          el.dataset.slot = slotIdx;
          if(tampilNomor){{
            const label = document.createElement('span');
            label.innerText = (idxUbinAsli+1);
            label.style.position='absolute'; label.style.top='2px'; label.style.left='4px';
            label.style.background='rgba(255,255,255,0.85)'; label.style.color='#1e3a8a';
            label.style.fontSize='0.72rem'; label.style.fontWeight='800';
            label.style.padding='0px 5px'; label.style.borderRadius='6px';
            el.appendChild(label);
          }}
          el.onclick = ()=> pilihUbin(slotIdx, el);
          board.appendChild(el);
        }});
      }}
      function toggleNomorBantuan(){{
        tampilNomor = document.getElementById('toggleNomor').checked;
        render();
      }}
      function pilihUbin(slotIdx, el){{
        if(terpilih === null){{
          terpilih = slotIdx;
          el.style.border = '3px solid #FF9600';
        }} else if(terpilih === slotIdx){{
          terpilih = null;
          el.style.border = '3px solid white';
        }} else {{
          [posisi[terpilih], posisi[slotIdx]] = [posisi[slotIdx], posisi[terpilih]];
          terpilih = null;
          langkah++;
          document.getElementById('score').innerText = 'Langkah: '+langkah;
          render();
          if(sudahBenar()){{
            document.getElementById('fb').className='feedback ok';
            document.getElementById('fb').innerText='🎉 Gambar {nama_hewan} berhasil disusun dalam '+langkah+' langkah!';
          }}
        }}
      }}
      function acakPuzzle(){{
        langkah = 0;
        document.getElementById('score').innerText = 'Langkah: 0';
        document.getElementById('fb').innerText = '';
        terpilih = null;
        do {{
          posisi = acakArr(urutanBenar());
        }} while (sudahBenar());
        render();
      }}
      acakPuzzle();
    </script>
    """
    _render(html, height=height)


# ---------------------------------------------------------------------------
# Gambar hewan bawaan (SVG dibuat langsung di kode Python -- TIDAK ada
# panggilan jaringan/aset eksternal sama sekali, supaya puzzle selalu bisa
# tampil walau di server yang tidak punya akses internet).
# ---------------------------------------------------------------------------
def _svg_hewan_kucing():
    return """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 400'>
      <rect width='400' height='400' fill='#DFF3FF'/>
      <rect y='300' width='400' height='100' fill='#BFEFC8'/>
      <ellipse cx='200' cy='250' rx='110' ry='90' fill='#F4A94A'/>
      <polygon points='110,150 90,60 160,140' fill='#F4A94A'/>
      <polygon points='290,150 310,60 240,140' fill='#F4A94A'/>
      <polygon points='113,145 100,90 148,135' fill='#F7CB93'/>
      <polygon points='287,145 300,90 252,135' fill='#F7CB93'/>
      <circle cx='200' cy='180' r='95' fill='#F7C98D'/>
      <circle cx='165' cy='170' r='14' fill='#2C2C2C'/>
      <circle cx='235' cy='170' r='14' fill='#2C2C2C'/>
      <circle cx='170' cy='166' r='4' fill='white'/>
      <circle cx='240' cy='166' r='4' fill='white'/>
      <polygon points='200,195 188,212 212,212' fill='#E8708A'/>
      <path d='M200 212 Q200 222 185 222' stroke='#5A3B27' stroke-width='4' fill='none'/>
      <path d='M200 212 Q200 222 215 222' stroke='#5A3B27' stroke-width='4' fill='none'/>
      <line x1='120' y1='190' x2='60' y2='180' stroke='#5A3B27' stroke-width='3'/>
      <line x1='120' y1='205' x2='55' y2='205' stroke='#5A3B27' stroke-width='3'/>
      <line x1='280' y1='190' x2='340' y2='180' stroke='#5A3B27' stroke-width='3'/>
      <line x1='280' y1='205' x2='345' y2='205' stroke='#5A3B27' stroke-width='3'/>
      <path d='M300 260 Q360 240 350 170' stroke='#F4A94A' stroke-width='22' fill='none' stroke-linecap='round'/>
    </svg>"""


def _svg_hewan_gajah():
    return """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 400'>
      <rect width='400' height='400' fill='#E6F0FF'/>
      <rect y='320' width='400' height='80' fill='#CFE8CF'/>
      <ellipse cx='210' cy='230' rx='120' ry='95' fill='#A9B7C6'/>
      <ellipse cx='120' cy='190' rx='55' ry='65' fill='#A9B7C6'/>
      <circle cx='118' cy='175' r='10' fill='#2C2C2C'/>
      <path d='M95 235 Q80 300 105 340 Q120 350 130 335 Q112 300 118 240 Z' fill='#A9B7C6'/>
      <ellipse cx='55' cy='160' rx='34' ry='46' fill='#93A2B3'/>
      <rect x='150' y='300' width='28' height='60' rx='10' fill='#98A6B6'/>
      <rect x='230' y='300' width='28' height='60' rx='10' fill='#98A6B6'/>
      <rect x='190' y='300' width='28' height='60' rx='10' fill='#8C9AAA'/>
      <rect x='270' y='300' width='28' height='60' rx='10' fill='#8C9AAA'/>
      <path d='M320 190 Q345 200 335 240 Q325 260 305 250' stroke='#A9B7C6' stroke-width='18' fill='none' stroke-linecap='round'/>
    </svg>"""


_HEWAN_TERSEDIA = {
    "kucing": _svg_hewan_kucing,
    "gajah": _svg_hewan_gajah,
}


def gambar_svg_hewan(nama_hewan: str) -> str:
    """Mengembalikan SVG gambar hewan sesuai nama (fallback ke kucing kalau
    nama tidak dikenali, supaya tidak pernah error)."""
    pembuat = _HEWAN_TERSEDIA.get(nama_hewan.strip().lower(), _svg_hewan_kucing)
    return pembuat()


def _svg_hewan_default():
    return _svg_hewan_kucing()


# ===========================================================================
# ENGINE 9: TYPING FILL -- siswa mengetik jawaban teks (bukan pilihan ganda)
# payload: soal_list = [{petunjuk, jawaban}]
# ===========================================================================
def engine_typing_fill(judul, icon, instruksi, soal_list, height=500):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="background:white; border:2px solid #e2e8f0; border-radius:14px; padding:16px; margin-bottom:14px;">
        <div style="font-weight:700; color:#1e293b;" id="petunjuk">-</div>
      </div>
      <input type="text" class="game-input" id="inputJawaban" placeholder="Ketik jawabanmu di sini..." onkeydown="if(event.key==='Enter') cekJawaban()">
      <div style="text-align:center; margin-top:12px;">
        <button class="game-btn green" onclick="cekJawaban()">✔️ Cek Jawaban</button>
        <button class="game-btn" onclick="soalBaru()">➡️ Lewati</button>
      </div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let idx=0, skor=0;
      function soalBaru(){{
        idx = Math.floor(Math.random()*BANK.length);
        document.getElementById('petunjuk').innerText = '💡 ' + BANK[idx].petunjuk;
        document.getElementById('inputJawaban').value='';
        document.getElementById('fb').innerText='';
        document.getElementById('inputJawaban').focus();
      }}
      function normalisasi(s){{ return s.trim().toLowerCase(); }}
      function cekJawaban(){{
        const jawab = document.getElementById('inputJawaban').value;
        if(normalisasi(jawab) === normalisasi(BANK[idx].jawaban)){{
          skor += 10;
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Benar! Jawabannya: '+BANK[idx].jawaban;
          setTimeout(soalBaru, 900);
        }} else {{
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Belum tepat, coba lagi!';
        }}
      }}
      soalBaru();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 10: TRUE/FALSE SWIPE -- jawab cepat benar/salah
# payload: soal_list = [{pernyataan, benar (bool)}]
# ===========================================================================
def engine_true_false(judul, icon, instruksi, soal_list, height=480):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div style="display:flex; gap:8px;">
          <div class="info-badge" id="progres">Soal 1/{len(soal_list)}</div>
          <div class="score-badge" id="score">Skor: 0</div>
        </div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="background:white; border:2px solid #e2e8f0; border-radius:14px; padding:22px; margin:14px 0; text-align:center; font-size:1.2rem; font-weight:800; color:#1e293b;" id="pernyataan">-</div>
      <div style="display:flex; gap:14px; justify-content:center;">
        <button class="game-btn green" style="min-width:120px;" onclick="jawab(true)">✅ BENAR</button>
        <button class="game-btn red" style="min-width:120px;" onclick="jawab(false)">❌ SALAH</button>
      </div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <div style="text-align:center;"><button class="game-btn" style="margin-top:12px;" onclick="mulaiGame()">🔄 Ulangi dari Awal</button></div>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let idx=0, skor=0, urutan=[];
      function acak(a){{ return [...a].sort(()=>Math.random()-0.5); }}
      function tampilkan(){{
        if(idx >= urutan.length){{
          document.getElementById('pernyataan').innerText = '🏁 Selesai!';
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText = 'Skor akhir kamu: '+skor+' dari '+ (urutan.length*10);
          return;
        }}
        document.getElementById('pernyataan').innerText = urutan[idx].pernyataan;
        document.getElementById('progres').innerText = 'Soal '+(idx+1)+'/'+urutan.length;
        document.getElementById('fb').innerText='';
      }}
      function jawab(pilihan){{
        if(idx >= urutan.length) return;
        if(pilihan === urutan[idx].benar){{
          skor += 10;
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Tepat!';
        }} else {{
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Kurang tepat.';
        }}
        idx++;
        setTimeout(tampilkan, 500);
      }}
      function mulaiGame(){{
        idx=0; skor=0;
        urutan = acak(BANK);
        document.getElementById('score').innerText='Skor: 0';
        tampilkan();
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 11: ODD ONE OUT -- cari satu item yang berbeda dari grid
# payload: soal_list = [{items: [...8 sama...], beda, index_beda}]
# ===========================================================================
def engine_odd_one_out(judul, icon, instruksi, soal_list, height=520):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div class="grid-3" id="board"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <button class="game-btn" style="margin-top:10px;" onclick="soalBaru()">➡️ Soal Berikutnya</button>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let idx=0, skor=0;
      function soalBaru(){{
        idx = Math.floor(Math.random()*BANK.length);
        const s = BANK[idx];
        const board = document.getElementById('board');
        board.innerHTML='';
        document.getElementById('fb').innerText='';
        s.items.forEach((it, i)=>{{
          const el = document.createElement('div');
          el.className='card-btn';
          el.innerText=it;
          el.onclick=()=>jawab(i, s.index_beda, el);
          board.appendChild(el);
        }});
      }}
      function jawab(i, jawabanBenar, el){{
        if(i === jawabanBenar){{
          skor+=10;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Tepat, itu yang berbeda!';
        }} else {{
          el.classList.add('wrong');
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Coba lihat lagi baik-baik.';
        }}
      }}
      soalBaru();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 12: SIMON PATTERN -- ingat & ulangi pola warna yang menyala
# ===========================================================================
def engine_simon_pattern(judul, icon, instruksi, warna_list=None, height=560):
    warna_list = warna_list or ["#FF4B4B", "#1CB0F6", "#58CC02", "#FF9600"]
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div style="display:flex; gap:8px;">
          <div class="info-badge" id="level">Level: 1</div>
          <div class="score-badge" id="score">Skor: 0</div>
        </div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div class="grid-2" id="board" style="max-width:340px; margin:0 auto;"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
      <div style="text-align:center;"><button class="game-btn" style="margin-top:12px;" onclick="mulaiGame()">▶️ Mulai / Ulangi</button></div>
    </div>
    <script>
      const WARNA = {_j(warna_list)};
      let pola=[], giliranUser=0, mengunci=true, skor=0;
      const board = document.getElementById('board');
      WARNA.forEach((w,i)=>{{
        const el = document.createElement('div');
        el.style.background=w; el.style.height='90px'; el.style.borderRadius='14px';
        el.style.cursor='pointer'; el.style.opacity='0.55'; el.style.transition='opacity .15s';
        el.dataset.idx=i;
        el.onclick=()=>klikWarna(i, el);
        board.appendChild(el);
      }});
      function nyalakan(i){{
        const el = board.children[i];
        el.style.opacity='1';
        setTimeout(()=>{{ el.style.opacity='0.55'; }}, 400);
      }}
      async function tampilkanPola(){{
        mengunci=true;
        document.getElementById('fb').innerText='👀 Perhatikan urutannya...';
        for(let i=0;i<pola.length;i++){{
          await new Promise(r=>setTimeout(r, 500));
          nyalakan(pola[i]);
        }}
        await new Promise(r=>setTimeout(r, 500));
        mengunci=false;
        giliranUser=0;
        document.getElementById('fb').innerText='🎯 Giliranmu! Ulangi urutannya.';
      }}
      function klikWarna(i, el){{
        if(mengunci) return;
        nyalakan(i);
        if(i === pola[giliranUser]){{
          giliranUser++;
          if(giliranUser === pola.length){{
            skor += pola.length*10;
            document.getElementById('score').innerText='Skor: '+skor;
            document.getElementById('level').innerText='Level: '+(pola.length+1);
            document.getElementById('fb').className='feedback ok';
            document.getElementById('fb').innerText='✅ Hebat! Lanjut ke level berikutnya...';
            setTimeout(()=>{{ pola.push(Math.floor(Math.random()*WARNA.length)); tampilkanPola(); }}, 900);
          }}
        }} else {{
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Kurang tepat! Skor akhir: '+skor+'. Tekan Mulai/Ulangi.';
          mengunci=true;
        }}
      }}
      function mulaiGame(){{
        pola=[Math.floor(Math.random()*WARNA.length)];
        skor=0; giliranUser=0;
        document.getElementById('score').innerText='Skor: 0';
        document.getElementById('level').innerText='Level: 1';
        tampilkanPola();
      }}
      mulaiGame();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 13: COUNTING CLICK -- hitung jumlah objek lalu pilih angka yang benar
# payload: soal_list = [{emoji, jumlah}]
# ===========================================================================
def engine_counting_click(judul, icon, instruksi, soal_list, height=520):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="font-size:2rem; text-align:center; margin:16px 0; line-height:1.6;" id="objekArea"></div>
      <div class="grid-4" id="board"></div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let idx=0, skor=0;
      function soalBaru(){{
        idx = Math.floor(Math.random()*BANK.length);
        const s = BANK[idx];
        document.getElementById('objekArea').innerText = s.emoji.repeat(s.jumlah);
        document.getElementById('fb').innerText='';
        let opsi = [s.jumlah];
        while(opsi.length<4){{
          let salah = s.jumlah + (Math.floor(Math.random()*6)-3);
          if(salah>0 && salah!==s.jumlah && !opsi.includes(salah)) opsi.push(salah);
        }}
        opsi.sort(()=>Math.random()-0.5);
        const board = document.getElementById('board');
        board.innerHTML='';
        opsi.forEach(o=>{{
          const el=document.createElement('div');
          el.className='card-btn';
          el.innerText=o;
          el.onclick=()=>jawab(o, s.jumlah, el);
          board.appendChild(el);
        }});
      }}
      function jawab(o, benar, el){{
        if(o===benar){{
          skor+=10;
          el.classList.add('correct');
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Tepat sekali!';
          setTimeout(soalBaru, 700);
        }} else {{
          el.classList.add('wrong');
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Hitung lagi baik-baik yuk.';
        }}
      }}
      soalBaru();
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 14: PAIRING COLUMNS -- klik satu item kiri lalu pasangannya di kanan
# payload: pasangan = [[kiri, kanan], ...]
# ===========================================================================
def engine_pairing_columns(judul, icon, instruksi, pasangan, height=560):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Cocok: 0/{len(pasangan)}</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="display:flex; gap:16px;">
        <div class="grid-1" id="kolomKiri" style="flex:1; display:flex; flex-direction:column; gap:8px;"></div>
        <div class="grid-1" id="kolomKanan" style="flex:1; display:flex; flex-direction:column; gap:8px;"></div>
      </div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
    </div>
    <script>
      const PASANGAN = {_j(pasangan)};
      let kiriList = PASANGAN.map((p,i)=>({{teks:p[0], id:i}}));
      let kananList = [...PASANGAN.map((p,i)=>({{teks:p[1], id:i}}))].sort(()=>Math.random()-0.5);
      let pilihKiri=null, cocok=0;
      const kolomKiri = document.getElementById('kolomKiri');
      const kolomKanan = document.getElementById('kolomKanan');
      kiriList.forEach(item=>{{
        const el = document.createElement('div');
        el.className='card-btn'; el.innerText=item.teks; el.dataset.id=item.id;
        el.style.fontSize='0.85rem';
        el.onclick=()=>pilihKiriFn(item.id, el);
        kolomKiri.appendChild(el);
      }});
      kananList.forEach(item=>{{
        const el = document.createElement('div');
        el.className='card-btn'; el.innerText=item.teks; el.dataset.id=item.id;
        el.style.fontSize='0.85rem';
        el.onclick=()=>pilihKananFn(item.id, el);
        kolomKanan.appendChild(el);
      }});
      function pilihKiriFn(id, el){{
        if(el.classList.contains('matched')) return;
        document.querySelectorAll('#kolomKiri .card-btn').forEach(e=>e.style.borderColor='#e2e8f0');
        pilihKiri = id;
        el.style.borderColor = '#FF9600';
      }}
      function pilihKananFn(id, el){{
        if(pilihKiri===null || el.classList.contains('matched')) return;
        if(id === pilihKiri){{
          el.classList.add('matched');
          document.querySelectorAll('#kolomKiri .card-btn').forEach(e=>{{
            if(e.dataset.id==id) e.classList.add('matched');
          }});
          cocok++;
          document.getElementById('score').innerText='Cocok: '+cocok+'/{len(pasangan)}';
          if(cocok==={len(pasangan)}){{
            document.getElementById('fb').className='feedback ok';
            document.getElementById('fb').innerText='🎉 Semua pasangan berhasil dicocokkan!';
          }}
        }} else {{
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Bukan pasangannya, coba lagi.';
        }}
        pilihKiri=null;
      }}
    </script>
    """
    _render(html, height=height)


# ===========================================================================
# ENGINE 15: WORD SCRAMBLE TYPE -- susunan huruf acak, ketik kata yang benar
# payload: soal_list = [{acak, jawaban, petunjuk}]
# ===========================================================================
def engine_word_scramble(judul, icon, instruksi, soal_list, height=500):
    html = f"""
    <div class="game-wrap">
      <div class="game-header">
        <div class="game-title">{icon} {judul}</div>
        <div class="score-badge" id="score">Skor: 0</div>
      </div>
      <p class="game-instr">{instruksi}</p>
      <div style="text-align:center; background:white; border:2px solid #e2e8f0; border-radius:14px; padding:20px; margin-bottom:12px;">
        <div style="font-size:1.6rem; font-weight:800; letter-spacing:4px; color:#1e3a8a;" id="acakKata">-</div>
        <div style="color:#94a3b8; font-size:0.85rem; margin-top:8px;" id="petunjukKata"></div>
      </div>
      <input type="text" class="game-input" id="inputJawaban" placeholder="Ketik jawabanmu..." onkeydown="if(event.key==='Enter') cekJawaban()">
      <div style="text-align:center; margin-top:12px;">
        <button class="game-btn green" onclick="cekJawaban()">✔️ Cek Jawaban</button>
        <button class="game-btn" onclick="soalBaru()">🔀 Acak Lagi</button>
      </div>
      <div class="feedback" id="fb" style="text-align:center;"></div>
    </div>
    <script>
      const BANK = {_j(soal_list)};
      let idx=0, skor=0;
      function acakHuruf(kata){{
        let arr = kata.split('');
        for(let i=arr.length-1;i>0;i--){{ const j=Math.floor(Math.random()*(i+1)); [arr[i],arr[j]]=[arr[j],arr[i]]; }}
        return arr.join(' ');
      }}
      function soalBaru(){{
        idx = Math.floor(Math.random()*BANK.length);
        document.getElementById('acakKata').innerText = acakHuruf(BANK[idx].jawaban.toUpperCase());
        document.getElementById('petunjukKata').innerText = '💡 ' + BANK[idx].petunjuk;
        document.getElementById('inputJawaban').value='';
        document.getElementById('fb').innerText='';
      }}
      function normalisasi(s){{ return s.trim().toLowerCase(); }}
      function cekJawaban(){{
        const jawab = document.getElementById('inputJawaban').value;
        if(normalisasi(jawab) === normalisasi(BANK[idx].jawaban)){{
          skor+=10;
          document.getElementById('score').innerText='Skor: '+skor;
          document.getElementById('fb').className='feedback ok';
          document.getElementById('fb').innerText='✅ Benar!';
          setTimeout(soalBaru, 900);
        }} else {{
          document.getElementById('fb').className='feedback no';
          document.getElementById('fb').innerText='❌ Belum tepat, coba lagi!';
        }}
      }}
      soalBaru();
    </script>
    """
    _render(html, height=height)

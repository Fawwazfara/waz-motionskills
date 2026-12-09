---
name: waz-motionskills
license: PolyForm Noncommercial 1.0.0 (engine & library derived from github.com/feitangyuan/onetake; see LICENSE)
description: Alur kerja lengkap membuat video promo dan demo aplikasi web dari kode proyek sampai MP4 (overview 20-35 detik, walkthrough 60-100 detik, dengan atau tanpa naskah & narasi suara AI bahasa Indonesia + subtitle). Menggabungkan gaya visual khas pemilik (kamera mengikuti kursor, sorotan blur-fokus/glowRing, transisi bervariasi, teks kinetik, wash warna) dengan engine film HTML deterministik onetake (motion.js, ui_kit.js, shutter motion blur, probe, legible, verify). Gunakan setiap kali pengguna meminta video demo, promo website, motion graphic, walkthrough, presentasi fitur, video dari naskah, atau revisi video yang sudah ada.
---

# WAZ Motion Skills — Web Demo & Promo Video Pipeline

Skill terpadu yang menggabungkan **alur kerja demo web, gaya visual pemilik, dan TTS Bahasa Indonesia (`edge-tts`)** dengan **engine film deterministik `onetake`** (`lib/motion.js`, `lib/ui_kit.js`, `scripts/render.py`, `probe.py`, `legible.py`, `verify_promo.py`, `look.py`).

Semua skrip dan library berada di dalam folder skill ini (`scripts/`, `lib/`, `looks/`, `templates/`, `references/`). Jangan mengandalkan path eksternal `.agents/skills/onetake`. Jalankan `python scripts/check_env.py` bila ragu soal dependensi.

---

## 1. Input & Mode Kerja

Prompt pengguna cukup singkat. Parameter (opsional kecuali **Subjek** atau **Naskah**):

- **Mode**: `overview` (default — promo motion graphic 20–35 detik untuk fitur besar) atau `walkthrough` (demo alur nyata 60–100 detik).
- **Naskah**:
  - Jika pengguna menulis naskah -> aktifkan **Mode Naskah** (urutan & durasi mengikuti naskah).
  - Jika pengguna meminta narasi/suara/subtitle **tanpa** menyertakan naskah -> aktifkan **Auto-Naskah**: baca proyek (`FEATURES.md`), susun draf naskah promo Bahasa Indonesia yang ringkas ke `video-demo/naskah.md`, lalu lanjutkan seperti Mode Naskah.
  - Jika pengguna hanya memberi subjek tanpa meminta suara -> tanpa voiceover (musik/SFX + teks kinetik).
- **Suara**: `wanita` (`id-ID-GadisNeural`, default) atau `pria` (`id-ID-ArdiNeural`).
- **Subtitle**: `ya` atau `tidak` (default `tidak`, aktifkan `ya` jika diminta).
- **Platform**: `desktop` (default, kanvas `1920x1080` 16:9, viewport capture `1440x900`) atau `hp` (`1080x1920` 9:16 atau bingkai ponsel di tengah 16:9; viewport capture `390x844`).
- **Musik**: path file audio jika disediakan pengguna (atau track bebas royalti jika disetujui).
- **Penonton**: memengaruhi diksi layar (default: Bahasa Indonesia).

### Eksekusi Default: Mode Langsung sampai MP4

- **Jalankan semua fase berurutan sampai `video-demo/draft.mp4` selesai**, tanpa berhenti meminta persetujuan konsep/storyboard di tengah jalan.
- Tulis 3 konsep visual berbeda di `video-demo/STORYBOARD.md`, pilih konsep terbaik beserta alasannya, lalu langsung eksekusi.
- Catat progres setiap akhir fase di `video-demo/PROGRESS.md` (fase selesai, file keluaran, keputusan, langkah berikut). Jika konteks terputus atau pengguna meminta "lanjutkan", baca `PROGRESS.md` terlebih dahulu.
- **Berhenti dan tanya HANYA jika:**
  1. Membutuhkan `sudo`/hak admin, instalasi paket sistem, `npm run build`, atau `composer install` (memasang paket Python ke venv diperbolehkan).
  2. Harus menyentuh `.env` atau database utama, atau bukti isolasi database demo gagal.
  3. Internet tidak tersedia untuk `edge-tts` (atau semua opsi TTS gagal) saat narasi diminta.
  4. Render final 4K60 (`--final`) diminta tetapi draft belum disetujui.

---

## 2. Gaya Pemilik & Aturan Teknis (Wajib Dipatuhi)

Aturan gaya pemilik menang untuk preferensi visual (seperti bentuk sorotan `blur-fokus` dan transisi `wash warna`), **tetapi kontrak teknis `onetake` tidak boleh dilanggar** agar `probe.py`, `legible.py`, dan `render.py` lolos bersih:

1. **Kamera mengikuti kursor (`OM.camera`)**:
   - Kamera 2D terkuantisasi (`translate + scale`, **tanpa `rotateX`/`rotateY` pada bidang UI yang dibaca** agar teks tidak buram/bergetar).
   - Kamera bergerak sedikit lebih dulu (~0.1 s) ke tujuan kursor, lalu **DIAM** saat klik dan selama jendela baca (`__meta.read`). Zoom mendekat saat aksi detail, melebar saat butuh konteks.
2. **Sorotan saat klik (satu aktif pada satu waktu)**:
   - **Blur-fokus** (default `overview`): elemen target membesar halus, elemen sekitar diburamkan secukupnya, dengan glow lembut berwarna merek di belakang target.
   - **glowRing / marker sapuan** (`UIK.glowRing` — default `walkthrough`): rounded rectangle menyala mengikuti ukuran konten DOM (`UIK.domLocal`), bukan garis tipis/lingkaran polos/underline/stiker.
3. **Transisi & Carry wajib di setiap batas beat**:
   - Dilarang hard cut berulang (kecuali burst hit cepat/end card) atau fade polos antar layar.
   - Pilih sesuai relasi visual: `morphRect`, `zoomThrough`, `pan` kamera di satu bidang kontinu, `hop`, `gather` -> `seal`, `iris`, atau **wash warna** (blob/swoosh warna merek menyapu layar menjadi latar adegan berikutnya). Jenis yang sama maksimal 2 kali berturut-turut.
4. **Mode Overview (Promo Fitur Besar)**:
   - Struktur: (1) Pembuka masalah di latar warna merek -> (2) Perkenalan logo + nama aplikasi (blur-in / wordRise) -> (3) 3–5 fitur besar @ 4–6 detik (kartu ikon + label fitur nyata, teks kinetik 2–5 kata per layar, 1–3 mockup layar asli, maksimal 1–2 momen kursor bintang) -> (4) End card (logo + tagline, tanpa foto orang).
   - Gunakan `wordRise` / `letterDrop` / `typeOn` dari `lib/motion.js` untuk teks kinetik; jangan re-implement spring/ease manual.
5. **Mode Walkthrough (Demo Layar Bergerak)**:
   - Alur pengguna nyata, satu aksi inti per beat, rasio durasi beat terpanjang:terpendek ≥ 4× (kecuali dikunci naskah).
   - Caption manfaat satu baris (jika tanpa naskah) tidak boleh menimpa konten UI.
6. **Kontrak Teknis Anti-Buram & Deterministik (`onetake`)**:
   - `window.__seek(t)` harus **deterministik** (`OM.rng(seed)`, tanpa `Math.random()`, tanpa CSS `transition`/`animation` real-time).
   - Elemen tidak aktif wajib `display: none` (bukan `opacity: 0` atau `clip-path` sisa yang memicu layer promotion di Chrome).
   - Jangan taruh `<canvas>` di belakang teks UI DOM yang harus dibaca. Jika ada gerak kamera lambat di atas teks UI kecil, render dengan `render.py --plate 2` dan implementasikan kontrak `ST` / `window.__cam(t)`.
   - Daftarkan semua jendela baca ke `window.__meta.read`, semua elemen penting ke `window.__meta.inFrame`, dan implementasikan `window.__motion(t0, t1)` yang selalu mengembalikan angka finite (tidak boleh `NaN`/`null`).
   - Daftarkan `window.__legible(t)` untuk pengecekan keterbacaan via `scripts/legible.py` (minimal 24–26 px pada layar, squash ≥ 0.6, tidak tertutup kotak subtitle).

---

## 3. Alur Kerja Fase per Fase

### Fase 0: Pahami Proyek (Read-Only)
- Baca struktur kode aplikasi; abaikan `node_modules`, `vendor`, `storage`, output build, dan folder backup. **DILARANG membaca atau menampilkan `.env`.**
- Tulis `video-demo/FEATURES.md`: tujuan aplikasi, stack teknologi, route/halaman per peran, alur klik-ke-hasil tiap fitur nyata, seeder yang ada, dan cara menjalankan server lokal.
- Semua artefak kerja dibuat di dalam folder `video-demo/`. Jangan mengubah kode aplikasi inti.

### Fase 1a: Narasi & Subtitle Bahasa Indonesia (jika Mode Naskah / Auto-Naskah)
- Simpan naskah bersih di `video-demo/naskah.md` (satu segmen per klausa/kalimat pendek).
- Jika perlu penyesuaian lafal singkatan/nama brand (mis. `"TU"` -> `"Te U"`), buat `video-demo/pronounce.json` agar audio terdengar pas sementara teks di layar tetap memakai ejaan asli.
- Jalankan TTS Bahasa Indonesia (`edge-tts`):
  ```bash
  python scripts/tts_id.py synth video-demo/naskah.md --out video-demo/ --voice wanita --gap 0.45
  ```
  (Tambahkan `--pronounce video-demo/pronounce.json` jika ada; tambahkan `--whisper-fallback` jika butuh fallback `faster-whisper`).
- Keluaran: `video-demo/audio/narasi/NN.mp3`, `video-demo/naskah.json` (durasi terukur `ffprobe`, timestamp kata, cache hash), dan `video-demo/subs.json` (`[[t0, t1, text], ...]`, siap pakai oleh `UIK.subAt`).
- Jika pengguna meletakkan rekaman suara manual di `video-demo/audio/narasi/`, ukur dengan `ffprobe` dan bangun `naskah.json` tanpa menimpa file tersebut.
-*(Opsional multi-bahasa EN/JA: gunakan `scripts/vo_tools.py` + `UIK.timeWarp` sesuai `references/product-demo.md`.)*

### Fase 1: Storyboard (`video-demo/STORYBOARD.md`)
1. Tulis 3 konsep visual berbeda (satu kalimat tentang *gambarnya*, bukan 3 cerita dengan kartu yang sama) + pilihan look (`scripts/look.py list` atau ekstrak warna dari aplikasi via `look.py from-shot`).
2. Nyatakan konsep terpilih & alasannya.
3. Susun **Beat Sheet**: waktu mulai-selesai, gerak kamera, teks kinetik/caption/kata kunci, jenis transisi, dan **benda carry** di setiap batas beat. Pada Mode Naskah, sertakan tabel pemetaan: `segmen naskah | jenis (halaman nyata / abstrak / daftar / penutup) | visual | transisi | durasi audio`. Klaim yang tidak ada di `FEATURES.md` tidak boleh digambar sebagai UI palsu — gunakan visual terdekat yang nyata dan catat di laporan akhir.
4. Daftar screenshot yang dibutuhkan per halaman/state beserta route-nya.
5. Rencana database demo terpisah & data fiktif.

### Fase 2: Data Demo Terpisah & Screenshot
- **Isolasi Database**: jalankan server demo memakai database terpisah (mis. SQLite khusus demo via env/command sementara) tanpa mengubah `.env` maupun kode aplikasi. **Buktikan** server memakai DB demo sebelum aksi POST/seed apa pun.
- **Privasi & Data Fiktif**: semua nama orang, nomor telepon, email, nominal, dan dokumen harus fiktif. Tanpa foto wajah asli (gunakan siluet vektor/kotak gradasi). Kosongkan token/API key pihak ketiga; simulasikan status terkirim langsung di DB demo. URL lokal (`127.0.0.1`, `localhost`, `:8000`) tidak boleh muncul di frame mana pun (crop address bar atau pakai URL/label fiktif/domain app).
- **Capture Screenshot**: gunakan `scripts/capture_shots.py` (DPR 2, tunggu `document.fonts.ready` agar ikon tidak muncul sebagai teks ligatur mentah). Verifikasi semua hasil lewat **1 contact sheet** (`shots/contact_sheet.png`) — jangan membuka PNG besar satu per satu.

### Fase 3: Bangun `video-demo/comp.html`
- Salin `lib/motion.js`, `lib/ui_kit.js`, dan mulai dari `templates/comp.html` (atau struktur bersih yang mengimplementasikan kontrak `__ready`, `__seek`, `__motion`, `__meta`, `__track`, `__legible`).
- Generate `video-demo/look.js` dari preset (`looks/looks.json`) atau screenshot aplikasi (`scripts/look.py from-shot` + `scripts/look.py apply`), lalu muat `<script src="look.js"></script>` sebelum script utama agar font ter-inline untuk `file://`.
- Bangun **bertahap per 1–2 beat** dengan edit terarah. Data berulang (baris tabel/kartu) di-loop dari array.
- Setiap teks, angka, dan badge yang meniru UI aplikasi **harus cocok dengan screenshot asli** (hanya nama/tanggal/jam contoh yang fiktif).
- Pada Mode Naskah, baca waktu segmen & kata dari `naskah.json` (dan subtitle dari `subs.json` jika `Subtitle: ya`), bukan hardcode angka mati.
- Setiap 2 beat, jalankan verifikasi cepat sebelum lanjut:
  ```bash
  python scripts/stills.py video-demo/comp.html --times 0.5,3.2,7.5 --out video-demo/stills.png
  python scripts/probe.py video-demo/comp.html
  python scripts/legible.py video-demo/comp.html --cpu
  ```
  (Jika subtitle aktif, sertakan `--zones video-demo/zones.json` pada `legible.py` untuk memastikan teks utama tidak tertutup kotak subtitle).

### Fase 4: Render Draft MP4
- Render draft 1080p30 dengan motion blur shutter 180° (`render.py` berjalan lintas platform Windows/Linux/macOS):
  ```bash
  python scripts/render.py video-demo/comp.html --out video-demo/draft_silent.mp4
  ```
  *(Jika memakai replika teks UI kecil dengan kamera pelan, tambahkan `--plate 2`; jika WebGL/3D, tambahkan `--gpu`.)*
- Selama proses berjalan, cukup pantau ringkas (tampilkan 3 baris log terakhir bila memakai background).
- Periksa hasil dengan `verify_promo.py` (tambahkan `--narrated` untuk video bernarasi terus-menerus agar `quiet_ratio` hanya menjadi `WARN` bukan `FAIL`):
  ```bash
  python scripts/verify_promo.py video-demo/draft_silent.mp4 --comp video-demo/comp.html --shots 0,4.2,8.5 --narrated
  ```
- Buat contact sheet 24 frame merata dari `draft_silent.mp4` bila perlu inspeksi cepat. Jika `read_ok` gagal (`*.FAILED.mp4`), perbaiki 1 kali penyebab yang jelas lalu render ulang; jika tetap gagal, laporkan apa adanya.

### Fase 5: Audio & Remux Akhir (`video-demo/draft.mp4`)
- **Mode Naskah / Auto-Naskah**:
  - Campur narasi (`naskah.json`), musik latar opsional (otomatis di-duck di bawah narasi + fade-out di akhir), dan SFX opsional, ter-master di `-16 LUFS` / true peak `-3.5 dBTP`:
    ```bash
    python scripts/tts_id.py mix video-demo/naskah.json --out video-demo/mix.wav --music path/bgm.mp3
    ```
- **Tanpa Naskah**:
  - Susun musik (`scripts/music_map.py` untuk grid BPM/drop-out) dan foley halus berbasis `window.__events()` via `scripts/sfx_palette.py` (`Score`, `Score.gate`), hindari suara synth murahan.
- Remux audio ke video **tanpa render ulang video**:
  ```bash
  cp video-demo/draft_silent.mp4 video-demo/draft.mp4
  python scripts/render.py --remux video-demo/draft.mp4 --sfx video-demo/mix.wav
  ```
- Render final `--final` (4K 60 fps) **HANYA** jika diminta eksplisit setelah draft disetujui.

---

## 4. Mode Revisi

Jika pengguna meminta revisi ("ubah beat 3", "ganti kalimat naskah", "UI berubah", "tambah fitur X"):
1. Baca `video-demo/PROGRESS.md` dan `STORYBOARD.md`. Backup `comp.html` ke `comp.pre-revisi-N.html`.
2. Jika naskah berubah: edit `naskah.md`, jalankan ulang `tts_id.py synth` (segmen yang tidak berubah otomatis memakai cache hash), perbarui timing beat terkait.
3. Jika UI aplikasi berubah: jalankan `capture_shots.py --only <shot>` (verifikasi DB demo lagi), lalu update replika di area terdampak saja.
4. Edit hanya beat terdampak + perbarui batas carry. Verifikasi `stills.py`, `probe.py`, `legible.py` di rentang terdampak.
5. Render ulang hanya jika perubahan visual dilakukan, lalu remux audio (`render.py --remux`). Perbarui `STORYBOARD.md` & `PROGRESS.md`.

---

## 5. Referensi Teknis On-Demand (Baca Hanya Bila Perlu)

Jangan membaca semua file `references/` di awal agar hemat konteks; buka seperlunya:
- `references/motion-library.md` — daftar & parameter 44 fungsi `window.OM` (`lib/motion.js`).
- `references/composition.md` — arsitektur `f(t)`, kamera operator, hand path, foto dengan SVG filter.
- `references/product-demo.md` — teknik replika UI dari screenshot, `--plate 2`, multi-bahasa `timeWarp`, anti-jitter.
- `references/ui-reel.md` — komponen UI bergantian tampil + defocus/color baton.
- `references/rhythm.md` & `references/reference-deconstruction.md` — ritme & carry (atau analisis video referensi TikTok/launch via `scripts/analyze_ref.py`).
- `references/sound.md` — tata suara, foley rekaman, pembagian pita frekuensi dengan musik bas.
- `references/3d.md` *(opsional)* — model Blender -> GLB -> Three.js di `comp.html`, `scripts/step_record.py`, render `--gpu`.

---

## 6. Laporan Akhir (Maksimal 10 Baris)

Sertakan ringkasan padat:
- Path output (`video-demo/draft.mp4`) & durasi total.
- Status gerbang (`probe`, `legible`, `verify_promo`, `read_ok`).
- Mode, look, dan suara TTS yang dipakai (jika Mode Naskah).
- Asumsi yang diambil atau klaim naskah yang tidak ditemukan di aplikasi (jika ada).
- Catatan singkat: jika memakai `edge-tts` (klien tidak resmi Microsoft Edge) dan engine `onetake` (lisensi PolyForm Noncommercial 1.0.0), perhatikan ketentuan pemakaian apabila video dipakai secara komersial.


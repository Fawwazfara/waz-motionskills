---
name: waz-motionskills
license: PolyForm Noncommercial 1.0.0 (engine & library derived from github.com/feitangyuan/onetake; see LICENSE)
description: Alur kerja lengkap membuat video promo dan demo aplikasi web dari kode proyek sampai MP4 (overview - motion graphic promo cepat berenergi ala TikTok/launch video; walkthrough - demo alur layar bergerak; dengan atau tanpa naskah & narasi suara AI bahasa Indonesia + subtitle). Menggabungkan gaya khas pemilik dari 3 video referensi (teks kinetik besar, dark contrast beat, mockup dengan ikon mengorbit, blur-fokus saat klik, wash warna gelombang, kamera zoom mengikuti kursor) dengan engine film HTML deterministik onetake (motion.js, ui_kit.js, shutter motion blur, probe, legible, verify). Gunakan setiap kali pengguna meminta video demo, promo website, motion graphic, walkthrough, presentasi fitur, video dari naskah, atau revisi video yang sudah ada.
---

# WAZ Motion Skills — Web Demo & Promo Video Pipeline

Skill terpadu yang menggabungkan **gaya visual promo 3 video referensi pemilik + alur demo web aman + TTS Bahasa Indonesia (`edge-tts`)** dengan **engine film deterministik `onetake`** (`lib/motion.js`, `lib/ui_kit.js`, `scripts/render.py`, `probe.py`, `legible.py`, `verify_promo.py`, `look.py`).

Semua skrip dan library berada di dalam folder skill ini (`scripts/`, `lib/`, `looks/`, `templates/`, `references/`). Jalankan `python scripts/check_env.py` bila ragu soal dependensi.

**Sebelum menyusun `comp.html` untuk mode `overview`**, baca `references/reference-grammar.md` untuk memastikan komposisi mengikuti resep visual 3 video referensi (bukan slideshow jendela browser 1x).

---

## 1. Input & Mode Kerja

Prompt pengguna cukup singkat. Parameter (opsional kecuali **Subjek** atau **Naskah**):

- **Mode**:
  - `overview` (default) — video promo motion graphic berenergi tinggi: **teks kinetik besar + kartu ikon fitur + mockup mengorbit/fanned + close-up area UI (zoom 1.5x–2.2x)**, BUKAN deretan jendela browser 1x penuh. Target durasi tanpa naskah 20–35 detik; dengan naskah ideal 35–55 detik (usahakan <= 60 detik bila memungkinkan).
  - `walkthrough` — demo alur pengguna nyata (60–100 detik) dengan replika/layar penuh dan zoom kamera ke setiap langkah klik.
- **Naskah**:
  - Jika pengguna menulis naskah -> aktifkan **Mode Naskah** (urutan & durasi mengikuti naskah).
  - Jika pengguna meminta narasi/suara/subtitle **tanpa** menyertakan naskah -> aktifkan **Auto-Naskah**: baca proyek (`FEATURES.md`), susun draf naskah promo Bahasa Indonesia yang padat ke `video-demo/naskah.md`, lalu lanjutkan seperti Mode Naskah.
  - Jika pengguna hanya memberi subjek tanpa meminta suara -> tanpa voiceover (musik/SFX + teks kinetik).
- **Suara**: `wanita` (`id-ID-GadisNeural`, default) atau `pria` (`id-ID-ArdiNeural`). Gunakan `--rate +6%` s.d. `+10%` pada `overview` agar tempo narasi terasa enerjik dan tidak lambat.
- **Subtitle**: `ya` atau `tidak` (default `tidak`, aktifkan `ya` jika diminta).
- **Musik**: path file audio jika disediakan pengguna. Jika mode bernarasi atau promo dan pengguna tidak memberi file musik, tanyakan atau cari track CC0/bebas royalti bila tersedia (atau minimal beri foley klik/transisi ringan agar audio tidak terasa kosong).
- **Platform**: `desktop` (default, kanvas `1920x1080` 16:9, viewport capture `1440x900`) atau `hp` (`1080x1920` 9:16 atau bingkai ponsel di tengah 16:9; viewport capture `390x844`).

### Eksekusi Default: Mode Langsung sampai MP4

- **Jalankan semua fase berurutan sampai `video-demo/draft.mp4` selesai**, tanpa berhenti meminta persetujuan konsep/storyboard di tengah jalan.
- Tulis 3 konsep visual berbeda di `video-demo/STORYBOARD.md`, pilih konsep terbaik beserta alasannya, lalu langsung eksekusi.
- Catat progres setiap akhir fase di `video-demo/PROGRESS.md`. Jika konteks terputus atau pengguna meminta "lanjutkan", baca `PROGRESS.md` terlebih dahulu.
- **Berhenti dan tanya HANYA jika:**
  1. Membutuhkan `sudo`/hak admin, instalasi paket sistem, `npm run build`, atau `composer install` (memasang paket Python ke venv diperbolehkan).
  2. Harus menyentuh `.env` atau database utama, atau bukti isolasi database demo gagal.
  3. Internet tidak tersedia untuk `edge-tts` saat narasi diminta.
  4. Render final 4K60 (`--final`) diminta tetapi draft belum disetujui.

---

## 2. Gaya Pemilik & Aturan Anti-Slideshow (Wajib Dipatuhi)

Aturan gaya pemilik menang untuk preferensi visual (`blur-fokus`, `wash warna`, pil kartu fitur), **tetapi kontrak teknis `onetake` tidak boleh dilanggar** agar `probe.py`, `legible.py`, dan `render.py` lolos bersih:

1. **DILARANG menjadi slideshow jendela browser 1x statis:**
   - Pada mode `overview`, **dilarang** menampilkan seluruh halaman web dalam jendela browser ukuran 1x yang hanya digeser kiri-kanan dari satu segmen ke segmen lain.
   - Padukan: (a) pembuka warna merek/putih bersih dengan **kata kunci raksasa**, (b) **1 beat kontras gelap** untuk pain point, (c) **kartu ikon besar / pil 2-baris** yang bisa di-zoom, (d) **mockup ponsel/desktop dengan lingkaran ikon fitur mengorbit** atau **3 layar fanned**, dan (e) **close-up UI ter-zoom (`1.4x–2.2x`)** yang langsung menyorot komponen kunci (mis. panel QRIS, tombol konfirmasi, grafik kas).
   - **Target keaktifan (`verify_promo.py`):** `still_ratio` di rentang **`0.15 – 0.38`**, **DILARANG** `still_ratio > 0.48` atau ada segmen/end card yang diam total **> 2.5 detik** saat audio masih berjalan!
2. **Kamera mengikuti kursor & zoom dinamis (`OM.camera`)**:
   - Kamera 2D terkuantisasi (`translate + scale`, **tanpa `rotateX`/`rotateY` pada bidang UI yang dibaca** agar teks tidak buram/bergetar).
   - Kamera bergerak sedikit lebih dulu (~0.1 s) ke tujuan kursor, zoom mendekat saat klik/membaca bagian kecil, melebar saat butuh konteks, dan **DIAM** tepat pada jendela baca (`__meta.read`) selama ~0.6–1.2 detik.
3. **Sorotan saat klik (WAJIB akurat terhadap DOM — DILARANG menebak koordinat!)**:
   - Hanya satu sorotan aktif pada satu waktu.
   - **Blur-fokus** (default `overview`, terinspirasi Ref B): elemen target membesar halus (`scale 1.04`) dan tetap tajam dengan glow merek, sementara elemen saudara/latar di sekitarnya diburamkan (`blur(4px)`). Tempelkan langsung ke kelas/ID elemen DOM target sehingga posisinya **tidak mungkin meleset**.
   - **glowRing / marker sapuan** (`UIK.glowRing` — default `walkthrough` atau penekanan teks): **WAJIB** diukur dari DOM nyata memakai `UIK.domLocal(el, rootClass)` dan `stage.box(...)`. **DILARANG** menebak atau meng-hardcode angka `(x, y, w, h)` secara manual! Jika di `stills.png` kotak sorotan tampak meleset atau memotong teks tetangga, wajib perbaiki sebelum render.
4. **Transisi bervariasi & Carry wajib di setiap batas beat**:
   - Dilarang hard cut berulang (kecuali burst hit cepat/end card) atau fade polos antar layar.
   - Pilih sesuai relasi visual: **wash warna gelombang/ribbon SVG**, `zoomThrough` (masuk ke dalam kartu/tombol), `morphRect` (pil/tombol berubah menjadi layar hasil), `pan` kamera di satu kanvas kontinu, `hop`, `gather` -> `seal`, atau `iris`. Jenis yang sama maksimal 2 kali berturut-turut.
5. **End card tidak boleh membeku lama**:
   - Jika penutup memiliki narasi panjang (harapan + ajakan kolaborasi + nomor kontak), pecah visual penutup menjadi 2–3 sub-momen (mis. kartu fitur menyatu ke logo -> kartu ajakan/kontak muncul saat kalimat CTA mulai -> pil nomor telepon membesar/berdenyut saat nomor disebut) dan sisakan frame diam hanya `1.0–1.5 detik` terakhir.
6. **Kontrak Teknis Anti-Buram & Deterministik (`onetake`)**:
   - Mulai visual dari `t = 0.0` (dilarang layar kosong gelap/putih > 0.4 detik di awal!).
   - `window.__seek(t)` harus **deterministik** (`OM.rng(seed)`, tanpa `Math.random()`, tanpa CSS `transition`/`animation` real-time).
   - Elemen tidak aktif wajib `display: none` (bukan `opacity: 0` atau `clip-path` sisa yang memicu layer promotion di Chrome).
   - Jangan taruh `<canvas>` di belakang teks UI DOM yang harus dibaca. Jika ada gerak kamera lambat di atas teks UI kecil, render dengan `render.py --plate 2` dan implementasikan kontrak `ST` / `window.__cam(t)`.
   - Daftarkan semua jendela baca ke `window.__meta.read`, semua elemen penting ke `window.__meta.inFrame`, dan implementasikan `window.__motion(t0, t1)` yang selalu mengembalikan angka finite.
   - Daftarkan `window.__legible(t)` untuk pengecekan keterbacaan via `scripts/legible.py` (minimal 24–26 px pada layar, squash >= 0.6, tidak tertutup kotak subtitle).

---

## 3. Alur Kerja Fase per Fase

### Fase 0: Pahami Proyek (Read-Only)
- Baca struktur kode aplikasi; abaikan `node_modules`, `vendor`, `storage`, output build, dan folder backup. **DILARANG membaca atau menampilkan `.env`.**
- Tulis `video-demo/FEATURES.md`: tujuan aplikasi, stack teknologi, route/halaman per peran, alur klik-ke-hasil tiap fitur nyata, seeder yang ada, dan cara menjalankan server lokal.
- Semua artefak kerja dibuat di dalam folder `video-demo/`. Jangan mengubah kode aplikasi inti.

### Fase 1a: Narasi & Subtitle Bahasa Indonesia (jika Mode Naskah / Auto-Naskah)
- Simpan naskah bersih di `video-demo/naskah.md` (satu segmen per klausa/kalimat pendek).
- Jika perlu penyesuaian lafal singkatan/nama/nomor (mis. `"QRIS"` -> `"Kiuris"`, `"085156296580"` -> `"nol delapan lima satu..."`), buat `video-demo/pronounce.json` agar audio terdengar pas sementara teks di layar & subtitle tetap memakai teks asli.
- Jalankan TTS Bahasa Indonesia (`edge-tts`):
  ```bash
  python scripts/tts_id.py synth video-demo/naskah.md --out video-demo/ --voice wanita --rate +8% --gap 0.35
  ```
  (Tambahkan `--pronounce video-demo/pronounce.json` jika ada; sesuaikan `--rate` dan `--gap` agar tempo tetap enerjik).
- Keluaran: `video-demo/audio/narasi/NN.mp3`, `video-demo/naskah.json` (durasi terukur `ffprobe`, timestamp kata, cache hash), dan `video-demo/subs.json` (`[[t0, t1, text], ...]`, siap pakai oleh `UIK.subAt`).

### Fase 1: Storyboard (`video-demo/STORYBOARD.md`)
1. Baca `references/reference-grammar.md` dan tulis 3 konsep visual berbeda (satu kalimat tentang *gambarnya*) + pilihan look (`scripts/look.py list` atau `look.py from-shot`).
2. Nyatakan konsep terpilih & alasannya.
3. Susun **Beat Sheet**: waktu mulai-selesai, resep visual yang dipakai (Opener / Dark Pain Beat / Pil 2-baris / Orbiting Mockup / Close-up `blur-fokus` / Wave Wash / End Card Hidup), gerak kamera + level zoom, teks kinetik, jenis transisi, dan **benda carry** di setiap batas beat. Pada Mode Naskah, sertakan tabel pemetaan: `segmen naskah | jenis | resep visual & zoom | transisi/carry | durasi audio`. Klaim yang tidak ada di `FEATURES.md` tidak boleh digambar sebagai UI palsu.
4. Daftar screenshot yang dibutuhkan per halaman/state beserta route-nya.
5. Rencana database demo terpisah & data fiktif.

### Fase 2: Data Demo Terpisah & Screenshot
- **Isolasi Database**: jalankan server demo memakai database terpisah (mis. SQLite khusus demo via env/command sementara) tanpa mengubah `.env` maupun kode aplikasi. **Buktikan** server memakai DB demo sebelum aksi POST/seed apa pun.
- **Privasi & Data Fiktif**: semua nama, nomor, email, nominal, dan dokumen harus fiktif. Tanpa foto wajah asli (gunakan siluet vektor/kotak gradasi). Kosongkan token/API key pihak ketiga. URL lokal (`127.0.0.1`, `localhost`, `:8000`) tidak boleh muncul di frame mana pun.
- **Capture Screenshot**: gunakan `scripts/capture_shots.py` (DPR 2, tunggu `document.fonts.ready` agar ikon tidak muncul sebagai teks ligatur mentah). Verifikasi semua hasil lewat **1 contact sheet** (`shots/contact_sheet.png`).

### Fase 3: Bangun `video-demo/comp.html`
- Salin `lib/motion.js`, `lib/ui_kit.js`, dan mulai dari `templates/comp.html` (atau struktur bersih yang mengimplementasikan kontrak `__ready`, `__seek`, `__motion`, `__meta`, `__track`, `__legible`).
- Generate `video-demo/look.js` dari preset (`looks/looks.json`) atau screenshot aplikasi (`scripts/look.py from-shot` + `scripts/look.py apply`), lalu muat `<script src="look.js"></script>` sebelum script utama agar font ter-inline untuk `file://`.
- Bangun **bertahap per 1–2 beat** dengan edit terarah. Data berulang (baris tabel/kartu) di-loop dari array.
- Setiap teks, angka, dan badge yang meniru UI aplikasi **harus cocok dengan screenshot asli**.
- Pada Mode Naskah, baca waktu segmen & kata dari `naskah.json` (dan subtitle dari `subs.json` jika `Subtitle: ya`).
- Setiap 2 beat, jalankan verifikasi dan **periksa visualnya di `stills.png`** (pastikan tidak ada `glowRing` meleset, teks kepotong, atau frame kosong):
  ```bash
  python scripts/stills.py video-demo/comp.html --times 0.4,3.2,7.5,12.0 --out video-demo/stills.png
  python scripts/probe.py video-demo/comp.html
  python scripts/legible.py video-demo/comp.html --cpu
  ```
  (Sertakan `--zones video-demo/zones.json` pada `legible.py` bila subtitle aktif).

### Fase 4: Render Draft MP4
- Render draft 1080p30 dengan motion blur shutter 180°:
  ```bash
  python scripts/render.py video-demo/comp.html --out video-demo/draft_silent.mp4
  ```
  *(Tambahkan `--plate 2` jika kamera bergerak pelan di atas teks UI kecil; tambahkan `--gpu` bila WebGL/3D.)*
- Periksa hasil dengan `verify_promo.py` (tambahkan `--narrated` bila memakai narasi):
  ```bash
  python scripts/verify_promo.py video-demo/draft_silent.mp4 --comp video-demo/comp.html --shots 0,4.2,8.5 --narrated
  ```
- **Periksa angka `still_ratio` dan `longest_quiet_s`:** jika `still_ratio > 0.48` atau `longest_quiet_s > 5.0` atau `continuity < 0.5`, JANGAN langsung dianggap selesai — perbaiki ritme/gerak/transisi pada beat yang terlalu statis lalu render ulang draft.

### Fase 5: Audio & Remux Akhir (`video-demo/draft.mp4`)
- **Mode Naskah / Auto-Naskah**:
  - Campur narasi (`naskah.json`), musik latar lembut (sangat disarankan agar video tidak kering; otomatis di-duck di bawah narasi + fade-out di akhir), dan SFX halus, ter-master di `-16 LUFS` / true peak `-3.5 dBTP`:
    ```bash
    python scripts/tts_id.py mix video-demo/naskah.json --out video-demo/mix.wav --music path/bgm.mp3
    ```
- **Tanpa Naskah**:
  - Susun musik (`scripts/music_map.py`) dan foley halus berbasis `window.__events()` via `scripts/sfx_palette.py` (`Score`, `Score.gate`).
- Remux audio ke video **tanpa render ulang video**:
  ```bash
  cp video-demo/draft_silent.mp4 video-demo/draft.mp4
  python scripts/render.py --remux video-demo/draft.mp4 --sfx video-demo/mix.wav
  ```
- Render final `--final` (4K 60 fps) **HANYA** jika diminta eksplisit setelah draft disetujui.

---

## 4. Mode Revisi

Jika pengguna meminta revisi ("ubah beat 3", "ganti kalimat naskah", "UI berubah", "terlalu statis", "sorotan meleset"):
1. Baca `video-demo/PROGRESS.md` dan `STORYBOARD.md`. Backup `comp.html` ke `comp.pre-revisi-N.html`.
2. Jika naskah berubah: edit `naskah.md`, jalankan ulang `tts_id.py synth` (cache hash hanya me-render ulang segmen yang berubah), perbarui timing beat terkait.
3. Jika UI aplikasi berubah: jalankan `capture_shots.py --only <shot>`, lalu update replika di area terdampak saja.
4. Edit hanya beat terdampak + perbarui batas carry. Verifikasi `stills.py`, `probe.py`, `legible.py` di rentang terdampak.
5. Render ulang bila visual berubah, lalu remux audio (`render.py --remux`). Perbarui `STORYBOARD.md` & `PROGRESS.md`.

---

## 5. Referensi Teknis On-Demand (Baca Bila Perlu)

- `references/reference-grammar.md` — **wajib dibaca untuk mode `overview`** (resep visual 3 video referensi & angka ritme).
- `references/motion-library.md` — daftar & parameter 44 fungsi `window.OM` (`lib/motion.js`).
- `references/composition.md` — arsitektur `f(t)`, kamera operator, hand path, foto dengan SVG filter.
- `references/product-demo.md` — teknik replika UI dari screenshot, `--plate 2`, multi-bahasa `timeWarp`, anti-jitter.
- `references/ui-reel.md` — komponen UI bergantian tampil + defocus/color baton.
- `references/rhythm.md` & `references/reference-deconstruction.md` — ritme & carry, atau analisis video referensi via `scripts/analyze_ref.py`.
- `references/sound.md` — tata suara, foley rekaman, pembagian pita frekuensi dengan musik bas.
- `references/3d.md` *(opsional)* — model Blender -> GLB -> Three.js di `comp.html`, `scripts/step_record.py`, render `--gpu`.

---

## 6. Laporan Akhir (Maksimal 10 Baris)

Sertakan ringkasan padat:
- Path output (`video-demo/draft.mp4`) & durasi total.
- Status gerbang (`probe`, `legible`, `verify_promo` incl. `still_ratio` & `longest_quiet_s`, `read_ok`).
- Mode, look, musik/SFX, dan suara TTS yang dipakai.
- Asumsi atau klaim naskah yang tidak ada di aplikasi (jika ada).
- Catatan singkat lisensi (`edge-tts` klien tidak resmi + engine `onetake` PolyForm Noncommercial 1.0.0) bila video untuk penggunaan komersial.

# Reference Visual Grammar (`waz-motionskills`)

Hasil dekonstruksi 3 video referensi pemilik (2 promo motion graphic produk ~14–26 detik + 1 video perbandingan Gojek ~20 detik). Gunakan dokumen ini sebagai **standar rasa visual & ritme** untuk setiap mode `overview`, bukan sekadar membuat deretan jendela browser statis.

---

## 1. Angka Ritme Terukur dari 3 Referensi

| Metrik (`analyze_ref.py`) | Ref A (Gojek compare, 20.3 s) | Ref B (Gojek 14.4 s) | Ref C (Jiwa+ 25.9 s) | Target Promo `waz-motionskills` |
|---|---:|---:|---:|---|
| `still_ratio` (< 0.5 diff) | `0.348` (34.8%) | `0.237` (23.7%) | `0.113` (11.3%) | **`0.15 – 0.38`** (DILARANG > `0.48`) |
| `low_ratio` (< 2.0 diff) | `0.594` | `0.422` | `0.203` | `0.25 – 0.55` |
| `longest_quiet_s` | `4.25 s` (end card) | `1.83 s` | `3.08 s` | **`<= 3.5 s`** (end card tidak boleh beku > 2.5 s saat VO bicara) |
| `mean_energy` | `5.72` | `6.61` | `10.35` | `>= 5.0` |

**Diagnosis kegagalan umum (`draft.mp4` 87.4s yang ditolak):** `still_ratio = 0.679` (67.9% diam!) dan `longest_quiet = 12.0 s` karena setiap segmen menampilkan jendela browser 1x statis digeser kiri-kanan dan end card membeku 12 detik. **Jangan ulangi pola itu.**

---

## 2. Enam Resep Visual Khas dari 3 Referensi

Pilih dan kombinasikan resep-resep berikut (jangan cuma menaruh screenshot/replika penuh di tengah layar):

### A. Opener Penuh Warna Merek + Kata Raksasa
- Mulai langsung di detik `0.0–0.2` (jangan layar kosong 2 detik!).
- Latar warna merek penuh atau putih bersih 70%+, munculkan kata kunci besar (1–4 kata) dengan `wordRise` / scale-zoom cepat (`Meet ...`, `Masih manual?`).
- Sisipkan 1 beat kontras gelap (`#0b0f19`) untuk kalimat masalah inti (seperti `clarity disappears`) agar pergeseran dari "masalah" ke "solusi" terasa tajam.

### B. Teks Kinetik & Pil Manfaat 2-Baris
- Untuk menyatakan manfaat atau daftar fitur, jangan tulis paragraf panjang di atas layar penuh:
  - Gunakan **2–3 pil kartu besar** (ikon bulat warna aksen + judul pendek + subjudul 3–5 kata, seperti `Bayar Online? QRIS aja!`, `Titip Tunai? Ke Wali Kelas!`).
  - Animasi masuk staggered dengan `popIn` / `OM.spring`, lalu **satu pil dipilih/dizoom** menjadi adegan berikutnya (`zoomThrough` / `morphRect`).

### C. Mockup Ponsel / Desktop dengan Ikon Mengorbit
- Ketika memperkenalkan ekosistem aplikasi (bukan satu klik detail):
  - Taruh 1 mockup utama (atau 3 layar menyebar miring lembut / fanned spread seperti Ref C `t=14.1s`) di atas soft glow warna merek.
  - Kelilingi dengan **lingkaran ikon fitur** yang mengorbit/memantul halus (`OM.sim.follow` / `OM.spring`), bukan daftar teks kecil.

### D. `blur-fokus` Saat Memilih Item / Klik (Ciri Khas Utama)
- Saat menunjukkan interaksi daftar atau tombol (seperti pemilihan *Stasiun Klakah* di Ref B `t=7.9s`):
  - **Zoom kamera mendekat (`1.4x–2.2x`)** ke daftar/tombol target.
  - Elemen target: `transform: scale(1.03–1.06)`, tajam (`filter: none`), diberi shadow lembut berwarna merek.
  - Elemen tetangga/latar di sekitar target: `filter: blur(3px–5px)` dan sedikit redup (`opacity: 0.65`) — gunakan elemen terpisah yang aktif hanya saat fokus agar teks target tidak ikut buram.
  - Kursor datang, berhenti sejenak, klik (`OM.press`), lalu elemen target langsung memicu perubahan visual (`morphRect` / ganti state).
- Jika memakai `UIK.glowRing`, **dilarang menebak koordinat** — wajib ukur dari elemen DOM dengan `UIK.domLocal(el, rootClass)` dan `stage.box(...)`.

### E. Wash Warna & Pita Gelombang Organik (`Swoosh / Wave Wash`)
- Gunakan SVG path lengkung atau gelombang blob berwarna merek (`accent` / `ground` merek) yang menyapu melintasi frame (Ref B `t=6.6s` & `t=10.4s`, Ref C `t=11.8s–14.1s`):
  - Menjadi latar baru untuk adegan berikutnya (carry visual yang sah).
  - Selang-seling dengan `zoomThrough` (masuk ke dalam kartu fitur) dan `pan` kamera di satu kanvas lebar; maksimal 2 kali berurutan untuk jenis transisi yang sama.

### F. End Card Hidup (Dilarang Beku Panjang)
- Jika narasi masih berjalan di penutup (misal ucapan harapan + nomor kontak), end card tetap harus punya dinamika:
  - Masuknya logo, masuknya kartu kontak/CTA pill (muncul tepat saat kata kunci kontak disebut), pulse lembut cincin CTA, dan pergeseran halus elemen latar (`lattice` / orbit ikon pudar) sebelum freeze penuh hanya pada `1.0–1.5 detik` paling akhir.

---

## 3. Aturan Skala Kamera di Mode `overview` vs `walkthrough`

- **Overview dengan naskah (35–55 detik ideal, maksimal ~60 detik):**
  - Gunakan 60% porsi visual berupa **teks kinetik + kartu ikon besar + mockup menyebar + close-up area UI yang di-crop/di-zoom (`1.5x–2.2x`)**.
  - **Jangan** menampilkan jendela browser ukuran 1x penuh berturut-turut di tengah layar untuk setiap kalimat naskah! Setiap layar UI yang muncul harus langsung fokus ke bagian yang dibicarakan (misal hanya kartu QRIS + detail nominal, atau hanya baris konfirmasi setoran guru yang di-zoom dan di-`blur-fokus`).
- **Walkthrough (60–100 detik):**
  - Boleh menampilkan alur penuh antar halaman, tetapi kamera wajib bergerak (`OM.camera`: wide konteks -> zoom-in 1.5x–2.5x ke aksi -> diam 0.6–1.2s di `__meta.read` -> pan/zoom-out ke langkah berikutnya).


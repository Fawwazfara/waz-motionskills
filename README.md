# waz-motionskills

Skill Antigravity / agentic coding terpadu untuk membuat **video promo (`overview`)** dan **video demo aplikasi web (`walkthrough`)** langsung dari kode proyek sampai **MP4 bersuara + subtitle** (Bahasa Indonesia via `edge-tts`), lintas platform (**Windows, Linux, macOS**).

Menggabungkan:
- **Alur kerja, gaya visual, keamanan DB demo, & mode naskah Bahasa Indonesia** (`waz-motionskills`)
- **Engine film HTML deterministik, motion library, UI kit, motion blur shutter, & quality gate** dari [`feitangyuan/onetake`](https://github.com/feitangyuan/onetake)

---

## Instalasi ke Antigravity

Salin folder `waz-motionskills/` ke direktori skill proyek atau global Antigravity:

- **Per-proyek:** `<root-proyek>/.agents/skills/waz-motionskills/`
- **Global (Linux/macOS):** `~/.gemini/antigravity/skills/waz-motionskills/`
- **Global (Windows):** `%USERPROFILE%\.gemini\antigravity\skills\waz-motionskills\`

---

## Persiapan Environment (Windows & Linux)

1. Pastikan **Python 3.10+**, **Node.js**, serta **`ffmpeg` & `ffprobe`** sudah terpasang dan masuk `PATH`.
   - Di Windows cepat pakai winget:
     ```powershell
     winget install Gyan.FFmpeg OpenJS.NodeJS.LTS Python.Python.3.12
     ```
2. Pasang dependensi Python (disarankan di virtual environment):
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # Linux/macOS:        source .venv/bin/activate

   pip install playwright numpy scipy Pillow opencv-python fonttools brotli matplotlib edge-tts
   python -m playwright install chromium
   ```
   *(Opsional untuk fallback alignment kata jika diperlukan: `pip install faster-whisper`)*
3. Cek kesiapan environment:
   ```bash
   python scripts/check_env.py
   ```

---

## Skrip Tambahan & Perubahan Lintas Platform

- `scripts/tts_id.py` — TTS Bahasa Indonesia (`edge-tts`: `id-ID-GadisNeural` / `id-ID-ArdiNeural`), hash cache, `naskah.json`, `subs.json`, dan `mix` dengan auto-ducking musik (-16 LUFS / -3.5 dBTP).
- `scripts/capture_shots.py` — Screenshot Playwright DPR 2 + verifikasi + 1 contact sheet berlabel.
- `scripts/check_env.py` — Cek dependensi Windows/Linux/macOS.
- Patch lintas platform pada `render.py`, `stills.py`, `probe.py`, `legible.py`, `frame_diff.py`, `step_record.py`, `gallery.py` (`pathlib.Path.as_uri()`, deteksi RAM Windows/Linux/macOS, flag GPU non-Metal di Windows/Linux) dan flag `--narrated` pada `verify_promo.py`.

---

## Lisensi

> Required Notice: Copyright (c) 2026 Patrick. onetake is free for noncommercial use only.

Komponen engine, library (`lib/motion.js`, `lib/ui_kit.js`), looks, referensi, dan skrip dasar berasal dari [`feitangyuan/onetake`](https://github.com/feitangyuan/onetake) di bawah lisensi **PolyForm Noncommercial License 1.0.0** (lihat [`LICENSE`](LICENSE) / <https://polyformproject.org/licenses/noncommercial/1.0.0>) — gratis untuk penggunaan nonkomersial, edukasi/kampus, organisasi nirlaba/keagamaan, dan eksperimen pribadi.

Font di `looks/fonts/` menggunakan lisensi SIL OFL 1.1 (lihat [`looks/fonts/LICENSES.txt`](looks/fonts/LICENSES.txt)).


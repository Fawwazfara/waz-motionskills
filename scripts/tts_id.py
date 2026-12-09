#!/usr/bin/env python3
"""tts_id.py — Indonesian TTS narration (edge-tts), word timestamps, subtitles, and audio mix.

Subcommands:
  synth   Generate per-segment MP3s, naskah.json, and subs.json (compatible with UIK.subAt).
  mix     Combine segment narration with optional background music (ducked) and master to -16 LUFS / -3.5 dBTP.

Examples:
  python3 scripts/tts_id.py synth naskah.md --out video-demo/ --voice wanita --gap 0.45
  python3 scripts/tts_id.py synth naskah.md --out video-demo/ --pronounce pronounce.json --max-sub 44
  python3 scripts/tts_id.py mix video-demo/naskah.json --out video-demo/mix.wav --dur 32.5 --music bgm.mp3
"""
import argparse, asyncio, hashlib, json, os, pathlib, re, subprocess, sys, tempfile

VOICES = {
    "wanita": "id-ID-GadisNeural",
    "pria": "id-ID-ArdiNeural",
}


def resolve_voice(v):
    return VOICES.get(v.lower(), v)


def read_segments(path):
    """Read lines from naskah.md/.txt or a JSON list of strings/{id, display, spoken}."""
    p = pathlib.Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".json":
        data = json.loads(text)
        segs = []
        for idx, item in enumerate(data, 1):
            if isinstance(item, str):
                segs.append({"id": f"{idx:02d}", "display": item.strip(), "spoken": item.strip()})
            else:
                disp = (item.get("display") or item.get("text") or "").strip()
                spok = (item.get("spoken") or disp).strip()
                segs.append({"id": str(item.get("id") or f"{idx:02d}"), "display": disp, "spoken": spok})
        return [s for s in segs if s["display"]]

    segs = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("<!--"):
            continue
        line = re.sub(r"^\d+[\.\)]\s+", "", line)
        segs.append({"id": f"{len(segs) + 1:02d}", "display": line, "spoken": line})
    return segs


def apply_pronounce(text, pmap):
    out = text
    for k in sorted(pmap, key=len, reverse=True):
        out = re.sub(rf"\b{re.escape(k)}\b", pmap[k], out)
    return out


def ffprobe_dur(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def proportional_words(text, dur):
    tokens = text.split()
    if not tokens:
        return []
    weights = [max(1, len(re.sub(r"[^\w]", "", w))) for w in tokens]
    total = sum(weights)
    t = 0.0
    out = []
    for tok, w in zip(tokens, weights):
        dt = dur * (w / total)
        out.append({"word": tok, "start": round(t, 3), "end": round(t + dt, 3)})
        t += dt
    return out


def whisper_words(mp3_path, lang="id"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(mp3_path), language=lang, word_timestamps=True)
    words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in (s.words or [])]
    return words or None


async def edge_synth(spoken, voice, rate, out_mp3):
    import edge_tts
    comm = edge_tts.Communicate(spoken, voice=voice, rate=rate)
    audio = bytearray()
    words = []
    async for chunk in comm.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio.extend(chunk["data"])
        elif ctype == "WordBoundary":
            # edge-tts offsets/durations are in 100-nanosecond ticks
            st = chunk["offset"] / 1e7
            du = chunk.get("duration", 0) / 1e7
            words.append({"word": chunk["text"], "start": round(st, 3), "end": round(st + du, 3)})
    pathlib.Path(out_mp3).write_bytes(bytes(audio))
    return words


def align_display_words(display_text, raw_words, dur):
    """Map spoken word timings onto display tokens when counts match, else keep clean proportional fallback."""
    disp = display_text.split()
    if not raw_words:
        return proportional_words(display_text, dur)
    if len(disp) == len(raw_words):
        return [{"word": d, "start": w["start"], "end": w["end"]} for d, w in zip(disp, raw_words)]
    return raw_words


def chunk_subtitles(display_text, words, seg_start, seg_dur, max_chars=44):
    """Split a segment into readable subtitle chunks timed against word boundaries."""
    tokens = display_text.split()
    if not tokens:
        return []
    # Split on clause punctuation first, then pack up to max_chars
    parts = re.findall(r"[^,.;:?!]+[,.;:?!]*\s*", display_text)
    clauses = [p.strip() for p in parts if p.strip()] or [display_text]
    packed = []
    for cl in clauses:
        if packed and not re.search(r"[.?!]$", packed[-1]) and len(packed[-1]) + 1 + len(cl) <= max_chars:
            packed[-1] = packed[-1] + " " + cl
        elif len(cl) <= max_chars:
            packed.append(cl)
        else:
            cur = []
            for tok in cl.split():
                cand = " ".join(cur + [tok])
                if cur and len(cand) > max_chars:
                    packed.append(" ".join(cur))
                    cur = [tok]
                else:
                    cur.append(tok)
            if cur:
                packed.append(" ".join(cur))

    n_disp = len(tokens)
    subs = []
    idx = 0
    for j, chunk in enumerate(packed):
        k = len(chunk.split())
        if words and idx < len(words):
            s0 = seg_start + max(0.0, words[idx]["start"] - (0.04 if j == 0 else 0.0))
        else:
            s0 = seg_start + seg_dur * (idx / max(1, n_disp))
        next_idx = idx + k
        if j + 1 < len(packed):
            if words and next_idx < len(words):
                e0 = seg_start + words[next_idx]["start"]
            else:
                e0 = seg_start + seg_dur * (next_idx / max(1, n_disp))
        else:
            e0 = seg_start + seg_dur + 0.05
        subs.append([round(s0, 2), round(max(s0 + 0.25, e0), 2), chunk])
        idx = next_idx
    return subs


def cmd_synth(a):
    out_dir = pathlib.Path(a.out)
    audio_dir = out_dir / "audio" / "narasi"
    audio_dir.mkdir(parents=True, exist_ok=True)
    voice = resolve_voice(a.voice)
    pmap = json.loads(pathlib.Path(a.pronounce).read_text(encoding="utf-8")) if a.pronounce else {}
    segs = read_segments(a.naskah)
    if not segs:
        sys.exit(f"tts_id.py: no segments found in {a.naskah}")

    naskah_path = out_dir / "naskah.json"
    prev_by_id = {}
    if naskah_path.exists():
        try:
            old = json.loads(naskah_path.read_text(encoding="utf-8"))
            prev_by_id = {str(s["id"]): s for s in old.get("segments", [])}
        except Exception:
            prev_by_id = {}

    t_cur = a.lead
    out_segs = []
    all_subs = []
    for i, seg in enumerate(segs):
        sid = seg["id"]
        disp = seg["display"]
        spok = apply_pronounce(seg["spoken"], pmap) if pmap else seg["spoken"]
        h = hashlib.sha256(f"{voice}|{a.rate}|{spok}".encode("utf-8")).hexdigest()[:16]
        mp3_rel = f"audio/narasi/{sid}.mp3"
        mp3_abs = out_dir / mp3_rel

        cached = prev_by_id.get(sid)
        if cached and cached.get("hash") == h and mp3_abs.exists() and mp3_abs.stat().st_size > 200 and not a.force:
            dur = float(cached["dur"])
            words = cached.get("words") or proportional_words(disp, dur)
            status = "cached"
        else:
            raw_words = asyncio.run(edge_synth(spok, voice, a.rate, mp3_abs))
            dur = round(ffprobe_dur(mp3_abs), 3)
            if not raw_words and a.whisper_fallback:
                raw_words = whisper_words(mp3_abs, lang="id") or []
            words = align_display_words(disp, raw_words, dur)
            status = "generated"

        if i > 0:
            t_cur += a.gap
        seg_start = round(t_cur, 3)
        seg_end = round(t_cur + dur, 3)
        t_cur = seg_end

        wc = len(disp.split())
        wps = wc / max(dur, 0.1)
        print(f"  [{status:9s}] {sid}.mp3  {dur:5.2f}s  ({wps:.1f} w/s)  {disp[:60]}")
        out_segs.append({
            "id": sid,
            "display": disp,
            "spoken": spok,
            "hash": h,
            "audio": mp3_rel,
            "dur": dur,
            "start": seg_start,
            "end": seg_end,
            "words": words,
        })
        all_subs.extend(chunk_subtitles(disp, words, seg_start, dur, max_chars=a.max_sub))

    total_dur = round(t_cur + a.tail, 3)
    naskah_obj = {
        "voice": voice,
        "rate": a.rate,
        "lead": a.lead,
        "gap": a.gap,
        "tail": a.tail,
        "total_dur": total_dur,
        "segments": out_segs,
    }
    naskah_path.write_text(json.dumps(naskah_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    subs_path = out_dir / "subs.json"
    subs_path.write_text(json.dumps(all_subs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {naskah_path} & {subs_path} | segments={len(out_segs)} | total_dur={total_dur:.2f}s")


def cmd_mix(a):
    import numpy as np
    from scipy.io import wavfile

    npath = pathlib.Path(a.naskah_json).resolve()
    base = npath.parent
    data = json.loads(npath.read_text(encoding="utf-8"))
    segs = data.get("segments", [])
    dur = float(a.dur or data.get("total_dur") or 30.0)
    sr = 48000
    n_tot = int(round(dur * sr))
    vo = np.zeros((n_tot, 2), dtype=np.float32)

    with tempfile.TemporaryDirectory() as tmp:
        def load_audio(p):
            wav = pathlib.Path(tmp) / f"{hashlib.md5(str(p).encode()).hexdigest()}.wav"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(p), "-ac", "2", "-ar", str(sr), "-c:a", "pcm_s16le", str(wav)],
                check=True,
            )
            _, arr = wavfile.read(str(wav))
            arr = arr.astype(np.float32) / 32768.0
            if arr.ndim == 1:
                arr = np.stack([arr, arr], axis=1)
            return arr

        for seg in segs:
            ap = base / seg["audio"]
            if not ap.exists():
                sys.exit(f"tts_id.py mix: missing audio {ap}")
            arr = load_audio(ap)
            i0 = int(round(float(seg["start"]) * sr))
            i1 = min(n_tot, i0 + len(arr))
            if i1 > i0:
                vo[i0:i1] += arr[: i1 - i0]

        # Build smooth voice-activity ducking envelope
        mono_vo = np.abs(vo).mean(axis=1)
        win = int(0.08 * sr)
        env = np.convolve(mono_vo, np.ones(win, dtype=np.float32) / win, mode="same")
        active = (env > 0.012).astype(np.float32)
        # Smooth attack/release ~250ms
        rel = int(0.28 * sr)
        smooth = np.convolve(active, np.ones(rel, dtype=np.float32) / rel, mode="same")
        smooth = np.clip(smooth * 1.8, 0.0, 1.0)

        mix = vo.copy()
        if a.music:
            mus = load_audio(pathlib.Path(a.music).resolve())
            if len(mus) < n_tot:
                reps = int(np.ceil(n_tot / max(1, len(mus))))
                mus = np.tile(mus, (reps, 1))
            mus = mus[:n_tot].copy()
            # Fade out music cleanly at the end
            fade_n = min(n_tot, int(a.fade_out * sr))
            if fade_n > 0:
                mus[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
            duck_db = a.duck_db
            idle_gain = 10 ** (a.music_db / 20.0)
            duck_gain = 10 ** ((a.music_db - duck_db) / 20.0)
            gain = idle_gain * (1.0 - smooth) + duck_gain * smooth
            mix += mus * gain[:, None]

        if a.sfx:
            sfx = load_audio(pathlib.Path(a.sfx).resolve())
            m = min(n_tot, len(sfx))
            mix[:m] += sfx[:m] * (10 ** (a.sfx_db / 20.0))

        raw_wav = pathlib.Path(tmp) / "raw_mix.wav"
        peak = float(np.abs(mix).max())
        if peak > 0.95:
            mix = mix * (0.95 / peak)
        wavfile.write(str(raw_wav), sr, (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16))

        out_path = pathlib.Path(a.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # Two-pass loudnorm to target -16 LUFS and -3.5 dBTP ceiling (leaves headroom for AAC encode)
        p1 = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav),
             "-af", "loudnorm=I=-16:TP=-3.5:LRA=11:print_format=json", "-f", "null", os.devnull],
            capture_output=True, text=True, check=True,
        )
        m = re.search(r"\{[\s\S]*\}", p1.stderr)
        if m:
            st = json.loads(m.group(0))
            af = (f"loudnorm=I=-16:TP=-3.5:LRA=11:measured_I={st['input_i']}:"
                  f"measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}:"
                  f"measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true")
        else:
            af = "loudnorm=I=-16:TP=-3.5:LRA=11"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_wav), "-af", af, "-ar", str(sr), str(out_path)], check=True)
        print(f"wrote {out_path} ({dur:.2f}s, mastered -16 LUFS / -3.5 dBTP)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    p = sp.add_parser("synth", help="Generate Indonesian TTS segments, naskah.json, and subs.json")
    p.add_argument("naskah", help="Path to naskah.md/.txt or segments JSON")
    p.add_argument("--out", required=True, help="Output folder (e.g. video-demo/)")
    p.add_argument("--voice", default="wanita", help="wanita | pria | edge-tts voice id")
    p.add_argument("--rate", default="+0%", help="edge-tts speaking rate, e.g. +5%% or -5%%")
    p.add_argument("--lead", type=float, default=0.4, help="Lead silence before segment 1 (s)")
    p.add_argument("--gap", type=float, default=0.45, help="Pause between segments (s)")
    p.add_argument("--tail", type=float, default=1.2, help="End-card tail after final segment (s)")
    p.add_argument("--pronounce", help="Optional JSON map {\"TU\": \"Te U\"} for TTS-only pronunciation")
    p.add_argument("--max-sub", type=int, default=44, help="Max characters per subtitle chunk")
    p.add_argument("--whisper-fallback", action="store_true", help="Use faster-whisper if edge-tts returns no word boundaries")
    p.add_argument("--force", action="store_true", help="Ignore hash cache and regenerate all audio")
    p.set_defaults(f=cmd_synth)

    m = sp.add_parser("mix", help="Mix naskah.json audio with optional music (ducked) and SFX")
    m.add_argument("naskah_json", help="Path to video-demo/naskah.json")
    m.add_argument("--out", required=True, help="Output WAV path (e.g. video-demo/mix.wav)")
    m.add_argument("--dur", type=float, default=None, help="Total duration in seconds (default: naskah.json total_dur)")
    m.add_argument("--music", default=None, help="Optional background music path")
    m.add_argument("--music-db", type=float, default=-16.0, help="Music level when no voice is speaking (dB)")
    m.add_argument("--duck-db", type=float, default=12.0, help="Additional attenuation while voice speaks (dB)")
    m.add_argument("--fade-out", type=float, default=1.8, help="Music fade-out duration at the end (s)")
    m.add_argument("--sfx", default=None, help="Optional foley/SFX WAV rendered at the same timeline")
    m.add_argument("--sfx-db", type=float, default=-3.0, help="SFX mix trim (dB)")
    m.set_defaults(f=cmd_mix)

    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()


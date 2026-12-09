#!/usr/bin/env python3
"""check_env.py — verify cross-platform dependencies (Windows, Linux, macOS) for waz-motionskills."""
import importlib, platform, shutil, subprocess, sys

PKGS = [
    ("playwright", "playwright", True),
    ("numpy", "numpy", True),
    ("scipy", "scipy", True),
    ("PIL", "Pillow", True),
    ("cv2", "opencv-python", True),
    ("fontTools", "fonttools", True),
    ("brotli", "brotli", True),
    ("matplotlib", "matplotlib", True),
    ("edge_tts", "edge-tts", True),
    ("faster_whisper", "faster-whisper", False),
]


def check_cmd(cmd):
    p = shutil.which(cmd)
    if not p:
        return False, "NOT FOUND"
    try:
        r = subprocess.run([p, "-version" if cmd != "node" else "-v"], capture_output=True, text=True, timeout=5)
        first = (r.stdout or r.stderr).splitlines()[0][:60]
        return True, first
    except Exception as e:
        return True, str(e)


def main():
    print(f"OS: {platform.system()} {platform.release()} | Python: {sys.version.split()[0]}")
    missing_pip = []
    missing_sys = []

    for cmd in ("ffmpeg", "ffprobe", "node"):
        ok, info = check_cmd(cmd)
        print(f"  [{'OK' if ok else 'MISS':4s}] {cmd:10s} {info}")
        if not ok:
            missing_sys.append(cmd)

    for mod, pip_name, req in PKGS:
        try:
            importlib.import_module(mod)
            print(f"  [OK  ] {pip_name}")
        except ImportError:
            tag = "MISS" if req else "OPT "
            print(f"  [{tag}] {pip_name}")
            if req:
                missing_pip.append(pip_name)

    pw_ok = False
    if "playwright" not in missing_pip:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                exe = p.chromium.executable_path
                import pathlib
                pw_ok = pathlib.Path(exe).exists()
                print(f"  [{'OK' if pw_ok else 'MISS':4s}] chromium   {exe}")
        except Exception as e:
            print(f"  [MISS] chromium   {e}")

    if missing_pip or not pw_ok or missing_sys:
        print("\nSetup hints:")
        if missing_pip:
            print("  pip install " + " ".join(missing_pip))
        if not pw_ok:
            print("  python -m playwright install chromium")
        if missing_sys:
            print("  Install missing system tools on PATH:", ", ".join(missing_sys))
        sys.exit(1 if (missing_pip or missing_sys or not pw_ok) else 0)
    print("\nAll required dependencies are ready.")


if __name__ == "__main__":
    main()


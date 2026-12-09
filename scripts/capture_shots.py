#!/usr/bin/env python3
"""capture_shots.py — idempotent DPR=2 Playwright screenshot & contact-sheet runner for web demos.

  python3 scripts/capture_shots.py shots.json --out video-demo/shots/
  python3 scripts/capture_shots.py shots.json --out video-demo/shots/ --only dashboard,form

shots.json example:
{
  "base_url": "http://127.0.0.1:8000",
  "viewport": [1440, 900],
  "dpr": 2,
  "login": [
    {"goto": "/login"},
    {"fill": ["input[name=email]", "demo@example.test"]},
    {"fill": ["input[name=password]", "secret"]},
    {"click": "button[type=submit]"},
    {"wait_ms": 800}
  ],
  "shots": [
    {"name": "dashboard", "url": "/dashboard", "wait_ms": 600, "full_page": false},
    {"name": "laporan", "url": "/laporan", "wait_selector": "table", "full_page": true}
  ]
}
"""
import argparse, asyncio, json, pathlib, sys


def full_url(base, u):
    if u.startswith(("http://", "https://", "file://")):
        return u
    return base.rstrip("/") + "/" + u.lstrip("/")


async def run_actions(pg, base, actions):
    for st in actions or []:
        if "goto" in st:
            await pg.goto(full_url(base, st["goto"]), wait_until="networkidle")
        elif "fill" in st:
            sel, val = st["fill"]
            await pg.fill(sel, str(val))
        elif "click" in st:
            await pg.click(st["click"])
        elif "click_text" in st:
            await pg.get_by_text(st["click_text"]).first.click()
        elif "wait_selector" in st:
            await pg.wait_for_selector(st["wait_selector"], timeout=15000)
        elif "wait_ms" in st:
            await pg.wait_for_timeout(int(st["wait_ms"]))
        elif "eval" in st:
            await pg.evaluate(st["eval"])


def check_image(path):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    std = float(arr.std())
    return im.size, round(std, 1), path.stat().st_size


def build_contact_sheet(paths, out_path, cols=3, tile_w=640):
    from PIL import Image, ImageDraw
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        th = max(180, min(900, round(tile_w * im.height / im.width)))
        im = im.resize((tile_w, th), Image.LANCZOS)
        draw = ImageDraw.Draw(im)
        draw.rectangle([0, 0, tile_w, 28], fill=(18, 18, 18))
        draw.text((10, 7), p.stem, fill=(255, 255, 255))
        tiles.append(im)
    if not tiles:
        return
    max_h = max(t.height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (tile_w * cols, max_h * rows), (30, 30, 30))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * tile_w, (i // cols) * max_h))
    sheet.save(out_path)


async def main_async(a):
    from playwright.async_api import async_playwright
    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    base = cfg.get("base_url", "")
    vw, vh = cfg.get("viewport", [1440, 900])
    dpr = cfg.get("dpr", 2)
    only = set(a.only.split(",")) if a.only else None

    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        ctx = await br.new_context(
            viewport={"width": vw, "height": vh},
            device_scale_factor=dpr,
            extra_http_headers=cfg.get("headers") or {},
        )
        pg = await ctx.new_page()
        if cfg.get("login"):
            await run_actions(pg, base, cfg["login"])

        saved = []
        for s in cfg.get("shots", []):
            name = s["name"]
            if only and name not in only:
                continue
            if s.get("headers"):
                await ctx.set_extra_http_headers({**(cfg.get("headers") or {}), **s["headers"]})
            await pg.goto(full_url(base, s["url"]), wait_until="networkidle")
            if s.get("wait_selector"):
                await pg.wait_for_selector(s["wait_selector"], timeout=15000)
            await run_actions(pg, base, s.get("actions"))
            await pg.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            for sel in s.get("hide_selectors") or []:
                await pg.evaluate("(sel) => document.querySelectorAll(sel).forEach(el => el.style.visibility = 'hidden')", sel)
            await pg.wait_for_timeout(int(s.get("wait_ms", 400)))
            dest = out / f"{name}.png"
            await pg.screenshot(path=str(dest), full_page=bool(s.get("full_page", False)))
            size, std, nbytes = check_image(dest)
            flag = "WARN_BLANK" if std < 3.0 or nbytes < 4000 else "OK"
            print(f"  [{flag:10s}] {dest.name}  {size[0]}x{size[1]}  std={std}  {nbytes // 1024} KB")
            saved.append(dest)
        await br.close()

    all_pngs = sorted(p for p in out.glob("*.png") if p.name != "contact_sheet.png")
    sheet = out / "contact_sheet.png"
    build_contact_sheet(all_pngs, sheet)
    print(f"wrote {len(saved)} shots and {sheet}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", help="JSON shot configuration")
    ap.add_argument("--out", default="video-demo/shots", help="Output directory")
    ap.add_argument("--only", default="", help="Comma-separated shot names to re-capture")
    asyncio.run(main_async(ap.parse_args()))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Render what you built, so you can look at it: a local HTML file or a URL, at desktop (1440) and mobile (390),
and optionally side by side with a library reference at the same scale.

    python3 shot.py index.html --ref linear-landing     # review.png: your fold | the reference's fold, then
                                                        # your whole page at 1440 and at 390
    python3 shot.py http://localhost:3000/pricing --out shots
    python3 shot.py concept-2.html --fold concept-2         # only the first screen: concept-2.png (1440x900)
                                                        # and concept-2-mobile.png, to compare concepts

Open review.png with the Read tool: one image holds everything to review. The side-by-side is the honest test: if a designer had to pick one of the
two folds, would they pick yours? If not, say what the reference does that yours does not (scale, contrast,
one bold decision, real material) and change the page, then shoot again.

Needs Playwright:  pip install playwright pillow && python3 -m playwright install chromium
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent / "library"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="an HTML file or a URL")
    ap.add_argument("--out", default=".", help="folder for the PNGs (default: here)")
    ap.add_argument("--ref", help="a library id (from find_refs.py) to set beside your fold")
    ap.add_argument("--wait", type=int, default=900, help="ms to wait after load, for fonts and motion")
    ap.add_argument("--fold", metavar="NAME", help="only render the first screen, as NAME.png and NAME-mobile.png")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
        from PIL import Image
    except ImportError:
        sys.exit("Playwright or Pillow is missing. Install them, then run this again:\n"
                 "  pip install playwright pillow && python3 -m playwright install chromium\n"
                 "Do not skip the review: a page nobody looked at is not reviewed.")

    t = a.target
    url = t if "://" in t else Path(t).resolve().as_uri()
    out = Path(a.out)
    if out.resolve().is_relative_to(HERE.parent):
        sys.exit("Run this from the project you are building, or pass --out with a folder outside the skill: "
                 "the shots must not land in the skill's folder.")
    out.mkdir(parents=True, exist_ok=True)
    notes = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, w, h, mobile in (("desktop", 1440, 900, False), ("mobile", 390, 844, True)):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                                is_mobile=mobile, has_touch=mobile, reduced_motion="no-preference")
            pg = ctx.new_page()
            errors = []
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(url, wait_until="networkidle", timeout=45000)
            pg.wait_for_timeout(a.wait)
            if a.fold:
                pg.screenshot(path=str(out / (f"{a.fold}.png" if name == "desktop" else f"{a.fold}-mobile.png")))
                ctx.close()
                continue
            pg.screenshot(path=str(out / f"shot-{name}.png"))
            # Lazy images only load near the viewport: a full-page shot would show them blank. Make them eager,
            # walk down the page so scroll-triggered content runs too, then wait for every image.
            pg.evaluate("""async () => {
                document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager');
                for (let y = 0; y < document.documentElement.scrollHeight; y += innerHeight * 0.8) {
                    scrollTo(0, y); await new Promise(r => setTimeout(r, 120));
                }
                scrollTo(0, 0);
                await Promise.all([...document.images].filter(i => !i.complete)
                    .map(i => new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 5000); })));
            }""")
            pg.wait_for_timeout(300)
            blank = pg.evaluate("[...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).map(i => i.getAttribute('src'))")
            notes += [f"{name}: image did not load: {src[:120]}" for src in blank]
            pg.screenshot(path=str(out / f"shot-{name}-full.png"), full_page=True)
            over = pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            if over > 1:
                notes.append(f"{name}: the page scrolls sideways by {over}px")
            notes += [f"{name}: script error: {e[:160]}" for e in errors]
            ctx.close()
        b.close()

    if a.fold:
        for n in notes:
            print(f"! {n}")
        print(f"fold: {(out / (a.fold + '.png')).resolve()}  and  {(out / (a.fold + '-mobile.png')).resolve()}")
        return

    # one image to open: your fold beside the reference's (or your mobile fold), then both whole pages
    W, H = 1200, 750
    mine = Image.open(out / "shot-desktop.png").convert("RGB").resize((W, H))
    right, right_label = None, "mobile, first screen"
    if a.ref:
        idx = json.loads((LIB / "index.json").read_text())
        it = next((x for x in idx if x.get("id") == a.ref), None)
        if not it:
            notes.append(f"no library screen with id {a.ref}")
        else:
            ref = Image.open(LIB / it["screens"]["desktop"]["file"]).convert("RGB")
            right = ref.crop((0, 0, ref.width, min(ref.height, round(ref.width * H / W)))).resize((W, H))
            right_label = f"reference: {it.get('site')} ({a.ref})"
    if right is None:
        mob = Image.open(out / "shot-mobile.png").convert("RGB")
        right = Image.new("RGB", (W, H), "white")
        mob = mob.resize((round(mob.width * H / mob.height), H)); right.paste(mob, ((W - mob.width) // 2, 0))
    full_d = Image.open(out / "shot-desktop-full.png").convert("RGB")
    full_m = Image.open(out / "shot-mobile-full.png").convert("RGB")
    pad, lab = 24, 30
    Wt = W * 2 + pad * 3
    # The whole page, never cut: each full shot is scaled down and split into columns of the same height,
    # laid out left to right (desktop columns, then mobile ones), wrapping to a new row when needed.
    DW, MW, COL = 560, 240, 1300
    tiles = []
    for label, im, w in (("1440", full_d, DW), ("390", full_m, MW)):
        im = im.resize((w, round(im.height * w / im.width)))
        n = -(-im.height // COL)
        for i in range(n):
            tiles.append((f"yours, whole page at {label}" + (f" ({i + 1}/{n})" if n > 1 else ""),
                          im.crop((0, i * COL, w, min(im.height, (i + 1) * COL)))))
    rows, row, x = [], [], pad
    for t in tiles:
        if row and x + t[1].width > Wt - pad:
            rows.append(row); row, x = [], pad
        row.append(t); x += t[1].width + pad
    rows.append(row)
    Ht = lab + H + pad + sum(lab + max(t[1].height for t in r) + pad for r in rows)
    sheet = Image.new("RGB", (Wt, Ht), (236, 236, 236))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), "yours, desktop first screen (1440)", fill="black"); d.text((pad * 2 + W, 8), right_label, fill="black")
    sheet.paste(mine, (pad, lab)); sheet.paste(right, (pad * 2 + W, lab))
    y = lab + H + pad
    for r in rows:
        x = pad
        for label, im in r:
            d.text((x, y + 8), label, fill="black"); sheet.paste(im, (x, y + lab)); x += im.width + pad
        y += lab + max(t[1].height for t in r) + pad
    review = out / "review.png"
    sheet.save(review)

    for n in notes:
        print(f"! {n}")
    print(f"review: {review.resolve()}")
    print("Open review.png (one Read) and review it against references/anti-slop.md. "
          "The full-size files shot-desktop.png, shot-mobile.png and shot-*-full.png are there if you need a closer look.")


if __name__ == "__main__":
    main()

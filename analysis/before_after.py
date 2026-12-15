"""Before/after for design-tokens-check: the 18 text/background pairs of a token file as swatches, then with the checker's verdict.

  python analysis/before_after.py
"""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

W, PAD, PH = 1600, 40, 620  # canvas width, padding, panel image height
BG, PANEL, FG, DIM = (24, 24, 27), (39, 39, 42), (244, 244, 245), (161, 161, 170)


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), size)


def grid(imgs, cols=2, w=380, h=300):
    """Tile images into a grid of cells (each fitted into w x h on white)."""
    rows = -(-len(imgs) // cols)
    g = Image.new("RGB", (cols * w, rows * h), "white")
    for i, im in enumerate(imgs):
        im = im.convert("RGB")
        im.thumbnail((w - 8, h - 8))
        g.paste(im, ((i % cols) * w + (w - im.width) // 2, (i // cols) * h + (h - im.height) // 2))
    return g


def compose(before, after, cap_before, cap_after, out):
    """Two labelled panels on a dark background, a short caption under each."""
    pw = (W - 3 * PAD) // 2
    ims = []
    for im in (before, after):
        im = im.convert("RGB")
        im.thumbnail((pw - 24, PH - 24))
        ims.append(im)
    ph = max(im.height for im in ims) + 24
    canvas = Image.new("RGB", (W, PAD + 70 + ph + 120), BG)
    d = ImageDraw.Draw(canvas)
    for k, (im, label, cap, col) in enumerate(zip(ims, ("Before", "After"), (cap_before, cap_after),
                                                  ((239, 120, 70), (52, 211, 153)))):
        x = PAD + k * (pw + PAD)
        d.text((x, PAD), label, font=_font(34, True), fill=col)
        d.rounded_rectangle((x, PAD + 70, x + pw, PAD + 70 + ph), 12, fill=PANEL)
        canvas.paste(im, (x + (pw - im.width) // 2, PAD + 70 + (ph - im.height) // 2))
        d.multiline_text((x, PAD + 70 + ph + 18), "\n".join(textwrap.wrap(cap, 62)), font=_font(19), fill=DIM, spacing=6)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)

ROOT = Path(__file__).resolve().parents[1]
r = subprocess.run([sys.executable, str(ROOT / "design_tokens_check.py"), str(ROOT / "examples" / "tidepool-bad.json"), "--json"],
                   capture_output=True, text=True)  # exit code 1 = some pair fails, expected here
pairs = json.loads(r.stdout)
COLS, CW, CH = 2, 370, 56


def swatches(verdict):
    rows = -(-len(pairs) // COLS)
    img = Image.new("RGB", (COLS * CW, rows * CH), (24, 24, 27))
    d = ImageDraw.Draw(img)
    for i, p in enumerate(pairs):
        x, y = (i % COLS) * CW, (i // COLS) * CH
        d.rectangle((x + 4, y + 4, x + CW - 4, y + CH - 4), fill=p["bg_hex"])
        d.text((x + 16, y + 14), f"Aa {p['fg']}/{p['bg']} {p['theme'][0].upper()}", font=_font(17), fill=p["fg_hex"])
        if verdict:
            col = (52, 211, 153) if p["ok"] else (248, 113, 113)
            d.rectangle((x + CW - 126, y + 4, x + CW - 4, y + CH - 4), fill=(24, 24, 27))
            d.text((x + CW - 118, y + 15), f"{p['ratio']:.2f} " + ("pass" if p["ok"] else "FAIL"), font=_font(18, True), fill=col)
    return img


bad = sum(not p["ok"] for p in pairs)
compose(swatches(False), swatches(True),
        f"{len(pairs)} text/background pairs from tidepool-bad.json, as a designer sees them (L = light, D = dark)",
        f"Same pairs after design_tokens_check: ratio and verdict per pair, {bad} fail their WCAG level (exit code 1)",
        ROOT / "assets" / "before-after.png")

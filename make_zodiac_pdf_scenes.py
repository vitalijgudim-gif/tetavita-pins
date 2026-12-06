"""Life scenes for the video pin 192: printable Animal Zodiac calendar 2027 PDF (Etsy 4626863490), 6.12.2026
(owner rule: every video shows the product in use). OUR real pages from the US Letter PDF, printed-paper look
(single sheets with washi tape, no wire binding - it is a print-at-home PDF), placed into the Leonardo rooms of
calendar_eu_promo/ads with its place() (shadow + room light). AI people (z2) -> pin gets AI + AI person labels.
    python make_zodiac_pdf_scenes.py   -> zodiac_pdf_scenes/z1.jpg z2.jpg z4.jpg (1776x1296)
"""
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SHOP = HERE.parent
ROOMS = SHOP / "calendar_eu_promo" / "ads"
sys.path.insert(0, str(ROOMS))
import make_calendar_ads as mca  # noqa: E402

S = mca.S
PDF = fitz.open(SHOP / "digital/zodiac_calendar/final/Funny_Animal_Zodiac_Calendar_2027_US_Letter.pdf")
OUT = HERE / "zodiac_pdf_scenes"
TAPE = (236, 214, 160)


def sheet(n, h, tape=True):
    """page n of the PDF (0 cover, 1-12 months, 13 year at a glance) as a printed sheet h px tall, RGBA"""
    pg = PDF[n]
    z = h / pg.rect.height
    pix = pg.get_pixmap(matrix=fitz.Matrix(z, z))
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("RGBA")
    if not tape:
        return im
    pad = int(h * 0.03)
    out = Image.new("RGBA", (im.width, im.height + pad), (0, 0, 0, 0))
    out.paste(im, (0, pad))
    tl = Image.new("RGBA", (int(im.width * 0.2), int(h * 0.05)), TAPE + (205,))
    for cx, rot in ((0.12, 28), (0.88, -28)):
        t = tl.rotate(rot, expand=True, resample=Image.BICUBIC)
        out.alpha_composite(t, (int(im.width * cx - t.width / 2), max(0, int(pad - t.height * 0.35))))
    return out


def room(name):
    p = ROOMS / f"{name}_x4.jpg"
    src = Image.open(p) if p.exists() else Image.open(ROOMS / f"{name}.jpg").resize((1184 * S, 864 * S), Image.LANCZOS)
    return np.asarray(src.convert("RGB")).astype(np.float32)


def save(out, key):
    OUT.mkdir(exist_ok=True)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((1776, 1296), Image.LANCZOS).save(OUT / f"{key}.jpg", quality=93)
    print(key)


def z1():
    """wall above the console: the generated calendar erased, our December page taped up"""
    out = mca.erase(room("k1_wall"), [(425, 10, 772, 575)])
    out = mca.place(out, sheet(12, 300 * S), 512 * S, 70 * S)
    save(out, "z1")


def z2():
    """friends laughing and pointing at the wall: our Leo page (August) taped where they point"""
    import make_zodiac_video_pin as Z               # same clean-up as pin 178: gibberish sweater print, face in the frame
    src = Image.open(ROOMS / "k2_party_x4.jpg").convert("RGB")
    out = np.asarray(Z.clean_k2(src)).astype(np.float32)
    out = mca.place(out, sheet(8, 250 * S), 908 * S, 165 * S, rot=2)
    save(out, "z2")


def z4():
    """gift-wrapping table from above: freshly printed pages fanned out next to the scissors"""
    out = room("k4_gift")
    for n, x, y, r in ((0, 330, 140, 9), (1, 470, 175, -4), (7, 610, 160, -12)):
        out = mca.place(out, sheet(n, 330 * S, tape=False), x * S, y * S, rot=r, flat=True)
    save(out, "z4")


if __name__ == "__main__":
    for f in (z1, z2, z4):
        f()

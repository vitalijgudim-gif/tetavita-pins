"""Video pin 175 - My First Christmas Activity Book PDF (Etsy 4624076778), 6.12.2026.
Replaces image pin 47 (6.12 16:30, owner: "make a video for this product, use all the ad photos").
All ad photos of the digital listing + 3 kids scenes (owner: "obligatory photos with children, from our base") (`раб.тетрать 1/digital/etsy/`):
  hero  seedream product photo (AI) - book by the Christmas tree   + hook text
  02 peek_inside, 05 themes, 03 what_you_get, 04 how_it_works, 06 perfect_for, 01 main (end card)
Each 4:3 photo sits on the brand cream background as a card with a slow zoom; the photos keep
their own headings, so the frame only adds a top line and a bottom line.
Silent, H.264, 1080x1920, 30 fps.
    python make_activity_video.py          -> pins/175_4624076778.mp4 + _cover.jpg
    python make_activity_video.py frames   -> pins/_vframes_175.jpg
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import imageio_ffmpeg

HERE = Path(__file__).parent
SHOP = HERE.parent
SRC = SHOP / "раб.тетрать 1" / "digital" / "etsy"
HERO = SRC / "seedream-5.0-flash_Professional_product_photography_of_a_children_s_Christmas_activity_book_with_a_-0.jpg"
LOGO = SHOP / "logos" / "tetavita-logo-1000.png"
OUT = HERE / "pins"
NAME = "175_4624076778"
FONTS = Path("C:/Windows/Fonts")

W, H, FPS = 1080, 1920, 30
CX = W / 2
XF = 0.35
CREAM = (246, 239, 228)
TERRA = (181, 96, 59)
GREEN = (62, 92, 74)
INK = (52, 38, 30)
WHITE = (255, 255, 255)

# (start, end, scene)
# kleuter_2 dropped after review (AI legs behind the teacher); c4 / c5 from the coloring-book library (owner 6.12)
SEQ = [("hero", 2.8), ("kleuter_3", 2.5), ("02_peek_inside", 2.2), ("c4", 2.5), ("05_themes", 2.1),
       ("kleuter_1", 2.5), ("03_what_you_get", 2.1), ("c5", 2.5), ("04_how_it_works", 2.0), ("06_perfect_for", 2.1),
       ("end", 3.2)]
CUTS, _t = [], 0.0
for _n, _d in SEQ:
    CUTS.append((round(_t, 2), round(_t + _d, 2), _n))
    _t += _d
DUR = CUTS[-1][1]
LINES = {  # top line, bottom line under the card
    "kleuter_3": ("Little hands, busy hands", "mazes · tracing numbers 1–5"),
    "kleuter_1": ("Color, trace, giggle", "real pages from the book"),
    "c4": ("Color it, trace it, solve it", "coloring pages · mazes · tracing"),
    "c5": ("Family fun at the table", "ages 3–5 · home, preschool & homeschool"),
    "02_peek_inside": ("50 Christmas activities", "coloring · tracing · mazes · counting"),
    "05_themes": ("10 fun themes", "fine motor skills · early math · letters"),
    "03_what_you_get": ("What you get", "US Letter & A4 · bonus certificate"),
    "04_how_it_works": ("Print at home", "download · print · play"),
    "06_perfect_for": ("Screen-free fun", "Christmas break · car rides · Christmas Eve box"),
}


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F_HEAD = font("georgiab.ttf", 74)
F_HOOK = font("georgiab.ttf", 86)
F_SUB = font("segoeui.ttf", 44)
F_PILL = font("segoeuib.ttf", 40)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def prog(t, a, b):
    return clamp((t - a) / (b - a))


def fit(s, fnt, maxw):
    while fnt.getlength(s) > maxw and fnt.size > 20:
        fnt = ImageFont.truetype(fnt.path, fnt.size - 2)
    return fnt


def text(fr, xy, s, fnt, fill, alpha=1.0, plate=None, pad=(36, 16), maxw=980):
    if alpha <= 0:
        return
    fnt = fit(s, fnt, maxw - (2 * pad[0] if plate else 0))
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if plate:
        x0, y0, x1, y1 = d.textbbox(xy, s, font=fnt, anchor="mm")
        d.rounded_rectangle((x0 - pad[0], y0 - pad[1], x1 + pad[0], y1 + pad[1]),
                            radius=(y1 - y0 + 2 * pad[1]) // 2, fill=plate[:3] + (int(plate[3] * alpha),))
    d.text(xy, s, font=fnt, fill=fill[:3] + (int(255 * alpha),), anchor="mm")
    fr.alpha_composite(lay)


def make_bg():
    bg = Image.new("RGBA", (W, H), CREAM + (255,))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((-200, 600, W + 200, 1500), fill=GREEN + (30,))
    bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    # candy-cane stripe at the bottom, like the listing photos
    d = ImageDraw.Draw(bg)
    for x in range(-40, W + 40, 36):
        d.polygon([(x, H - 26), (x + 18, H - 26), (x + 30, H - 12), (x + 12, H - 12)], fill=(200, 40, 50, 255))
    return bg


BG = make_bg()
PHOTOS = {n: Image.open(SRC / f"{n}.jpg").convert("RGB") for n in
          ("01_main", "02_peek_inside", "03_what_you_get", "04_how_it_works", "05_themes", "06_perfect_for")}
# kids scenes: our AI classroom photos with the real book pages on the sheets (make_activity_scenes.py)
PHOTOS.update({n: Image.open(HERE / "activity_scenes" / f"{n}.jpg").convert("RGB")
               for n in ("kleuter_1", "kleuter_3", "c4", "c5")})
HERO_IMG = Image.open(HERO).convert("RGB")
LOGO_IMG = Image.open(LOGO).convert("RGBA")
LOGO_IMG.thumbnail((220, 220))

CARD_W = 1020


def card(img, t, dur, zoom=(1.0, 1.07)):
    """4:3 photo as a rounded card, slow zoom inside the card."""
    cw, ch = CARD_W, round(CARD_W * img.height / img.width)
    z = zoom[0] + (zoom[1] - zoom[0]) * ease(t / dur)
    iw, ih = img.width / z, img.height / z
    box = ((img.width - iw) / 2, (img.height - ih) / 2, (img.width + iw) / 2, (img.height + ih) / 2)
    ph = img.resize((cw, ch), Image.LANCZOS, box=box).convert("RGBA")
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw, ch), 28, fill=255)
    out = Image.new("RGBA", (cw + 80, ch + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 54, 40 + cw, 54 + ch), 28, fill=(40, 30, 20, 80))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    out.paste(ph, (40, 40), mask)
    return out


def scene_hero(t):
    fr = BG.copy()
    dur = CUTS[0][1]
    # square AI product photo, slow push-in
    side = W
    z = 1.0 + 0.10 * ease(t / dur)
    s = HERO_IMG.width / z
    o = (HERO_IMG.width - s) / 2
    ph = HERO_IMG.resize((side, side), Image.LANCZOS, box=(o, o * 1.2, o + s, o * 1.2 + s)).convert("RGBA")
    fr.alpha_composite(ph, (0, 450))
    a = ease(prog(t, 0.0, 0.4))
    text(fr, (CX, 190), "Christmas Preschool", F_HOOK, INK, a)
    text(fr, (CX, 290), "Worksheets", F_HOOK, INK, a)
    text(fr, (CX, 385), "printable activity book PDF · ages 3–5", F_SUB, INK, a)
    b = ease(prog(t, 0.6, 1.0))
    text(fr, (CX, 1680), "50 pages to print at home", F_PILL, WHITE, b, plate=GREEN + (255,), pad=(48, 22))
    return fr


def scene_photo(t, name):
    a0, a1 = next((a, b) for a, b, n in CUTS if n == name)
    fr = BG.copy()
    top, bottom = LINES[name]
    c = card(PHOTOS[name], t, a1 - a0)
    a = ease(prog(t, 0.0, 0.4))
    dy = int((1 - a) * 60)
    y0 = 520 if c.height < 1000 else 400
    fr.alpha_composite(c, (int(CX - c.width / 2), y0 + dy))
    text(fr, (CX, y0 - 220), top, F_HEAD, INK, a)
    text(fr, (CX, max(1450, y0 + c.height + 60)), bottom, F_SUB, INK, ease(prog(t, 0.3, 0.7)))
    return fr


def scene_end(t):
    fr = BG.copy()
    c = card(PHOTOS["01_main"], t, CUTS[-1][1] - CUTS[-1][0], zoom=(1.0, 1.03))
    fr.alpha_composite(c, (int(CX - c.width / 2), 330))
    a = ease(prog(t, 0.2, 0.6))
    text(fr, (CX, 200), "My First Christmas Activity Book", F_HEAD, INK, 1.0)
    text(fr, (CX, 1210), "Instant Download · US Letter & A4", F_PILL, WHITE, a, plate=GREEN + (255,))
    b = ease(prog(t, 0.6, 1.0))
    lg = LOGO_IMG.copy()
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * b)))
    fr.alpha_composite(lg, (int(CX - lg.width / 2), 1340))
    text(fr, (CX, 1660), "TetaVitaArtPress on Etsy", F_PILL, WHITE, b, plate=TERRA + (255,))
    return fr


def scene(name, t):
    if name == "hero":
        return scene_hero(t)
    if name == "end":
        return scene_end(t)
    return scene_photo(t, name)


def frame(t):
    for i, (a, b, n) in enumerate(CUTS):
        if t < b or i == len(CUTS) - 1:
            fr = scene(n, t - a)
            if i > 0 and t < a + XF:
                pa, _, pn = CUTS[i - 1]
                fr = Image.blend(scene(pn, t - pa), fr, ease((t - a) / XF))
            return fr.convert("RGB")


def main():
    OUT.mkdir(exist_ok=True)
    if "frames" in sys.argv:
        ts = [1.6] + [a + 1.5 for a, b, n in CUTS[1:]]
        sheet = Image.new("RGB", (len(ts) * 270, 480), "white")
        for i, t in enumerate(ts):
            sheet.paste(frame(t).resize((270, 480)), (i * 270, 0))
        sheet.save(OUT / "_vframes_175.jpg", quality=88)
        return
    frame(1.6).save(OUT / f"{NAME}_cover.jpg", quality=92)
    mp4 = OUT / f"{NAME}.mp4"
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print(mp4, round(mp4.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()

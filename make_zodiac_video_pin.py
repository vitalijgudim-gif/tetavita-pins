"""Video pin 178 (6.12): Party Animals zodiac wall calendar 2027, Etsy US 4611879729.
Made from our ad photos (calendar_eu_promo/ads/k*_ad_x4.jpg: Leonardo rooms + our real calendar page)
and the real calendar pages (calendar_eu_promo/pages). Free tools only: Pillow + ffmpeg (imageio_ffmpeg).
Replaces the image pin of 6.12 20:30 (same title, board Christmas Gift Ideas).
Silent, H.264, 1000x1500, 30 fps, ~14 s.
    python make_zodiac_video_pin.py          -> pins/178_4611879729.mp4 + _cover.jpg
    python make_zodiac_video_pin.py frames   -> pins/_vframes_178.jpg (key frames to check)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import imageio_ffmpeg

HERE = Path(__file__).parent
SHOP = HERE.parent
ADS = SHOP / "calendar_eu_promo/ads"
PAGES = SHOP / "calendar_eu_promo/pages"
OUT = HERE / "pins"
NUM, LID = 178, 4611879729
W, H, FPS = 1000, 1500, 30
CREAM, TERRA, GREEN, INK = (246, 239, 228), (181, 96, 59), (62, 92, 74), (52, 38, 30)
GEO = lambda s: ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", s)
SEG = lambda s: ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", s)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


_cache = {}


def clean_k2(im):
    """AI artefacts in the party scene: gibberish print on the middle sweater (inpainted away)
    and the warped face in the wall frame (blurred)"""
    import cv2
    import numpy as np
    a = np.asarray(im).copy()
    m = np.zeros(a.shape[:2], np.uint8)
    m[1915:2040, 1645:2012] = 255
    a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    im = Image.fromarray(a)
    box = (1780, 868, 1936, 1254)
    im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(28)), box[:2])
    return im


def img(name):
    if name not in _cache:
        im = Image.open(ADS / f"{name}.jpg").convert("RGB")
        _cache[name] = clean_k2(im) if name == "k2_ad_x4" else im
    return _cache[name]


def pan(name, t, c0, c1, z0, z1):
    """2:3 window over a 4:3 photo; c = (fx, fy) window centre as fraction, z = zoom (1 = full height)"""
    im = img(name)
    e = ease(t)
    z = lerp(z0, z1, e)
    ch = im.height / z
    cw = ch * W / H
    cx = lerp(c0[0], c1[0], e) * im.width
    cy = lerp(c0[1], c1[1], e) * im.height
    x0 = clamp(cx - cw / 2, 0, im.width - cw)
    y0 = clamp(cy - ch / 2, 0, im.height - ch)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def caption(fr, lines, a=1.0, y=70, sub=None, ship=False):
    """big text on a cream rounded card (3-6 words), fades in with a"""
    if a <= 0:
        return fr
    lay = Image.new("RGBA", fr.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = GEO(78)
    fs = SEG(42)
    ws = [d.textlength(l, font=f) for l in lines]
    bw = max(ws + ([d.textlength(sub, font=fs)] if sub else [])) + 80
    bh = len(lines) * 92 + (62 if sub else 0) + (88 if ship else 0) + 44
    x0 = (W - bw) / 2
    d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=28, fill=CREAM + (int(255 * a),))
    for i, l in enumerate(lines):
        d.text((W / 2, y + 24 + i * 92), l, font=f, fill=INK + (int(255 * a),), anchor="mt")
    if sub:
        d.text((W / 2, y + 24 + len(lines) * 92 + 8), sub, font=fs, fill=TERRA + (int(255 * a),), anchor="mt")
    if ship:
        yb = y + bh - 100
        st = ship if isinstance(ship, str) else "FREE SHIPPING US & CA"
        hw = d.textlength(st, font=SEG(40)) / 2 + 40
        d.rounded_rectangle([W / 2 - hw, yb, W / 2 + hw, yb + 66], radius=33, fill=GREEN + (int(255 * a),))
        d.text((W / 2, yb + 33), st, font=SEG(40), fill=CREAM + (int(255 * a),), anchor="mm")
    return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")


def page_scene(t, n):
    """flip through the 12 real months on a cream wall, one page each n-th of the time"""
    fr = Image.new("RGB", (W, H), CREAM)
    k = min(int(t * 12), 11) + 1
    p = Image.open(PAGES / f"page_{k:02d}.jpg").convert("RGB")
    ph = 1180
    pw = round(p.width * ph / p.height)
    p = p.resize((pw, ph), Image.LANCZOS)
    x, y = (W - pw) // 2, 270
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + pw + 10, y + ph + 16], fill=(0, 0, 0, 70))
    fr = Image.alpha_composite(fr.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
    fr.paste(p, (x, y))
    d = ImageDraw.Draw(fr)
    d.text((W / 2, 70), "12 Party Animals", font=GEO(80), fill=INK, anchor="mt")
    d.text((W / 2, 175), "a funny zodiac animal every month", font=SEG(42), fill=TERRA, anchor="mt")
    return fr


def end_card(t):
    fr = pan("k1_ad_x4", 1.0, (0.64, 0.36), (0.64, 0.36), 1.6, 1.6)
    fr = Image.blend(fr, Image.new("RGB", (W, H), CREAM), 0.15)
    a = ease(t * 3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([90, 960, W - 90, 1400], radius=32, fill=CREAM + (int(255 * a),))
    d.text((W / 2, 1000), "Funny Wall", font=GEO(84), fill=INK + (int(255 * a),), anchor="mt")
    d.text((W / 2, 1095), "Calendar 2027", font=GEO(84), fill=TERRA + (int(255 * a),), anchor="mt")
    d.rounded_rectangle([200, 1215, W - 200, 1285], radius=35, fill=GREEN + (int(255 * a),))
    d.text((W / 2, 1250), "FREE SHIPPING US & CA", font=SEG(36), fill=CREAM + (int(255 * a),), anchor="mm")
    d.text((W / 2, 1330), "Shop on Etsy · TetaVitaArtPress", font=SEG(36), fill=INK + (int(255 * a),), anchor="mt")
    return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")


# (seconds, frame function of local t 0..1)
SCENES = [
    # hook: close on the crab cover face, pull back to the gift flat lay
    (2.6, lambda t: caption(pan("k4_ad_x4", t, (0.535, 0.40), (0.53, 0.50), 3.0, 1.25),
                            ["Funny Wall", "Calendar 2027"], 1.0, y=1110, ship=True)),
    # friends laughing, pan from them to the calendar on the wall
    (3.0, lambda t: caption(pan("k2_ad_x4", t, (0.42, 0.55), (0.86, 0.42), 1.15, 1.6),
                            ["The White Elephant", "Gift Everyone Wants"], ease(t * 4), y=1200)),
    # the 12 months
    (3.6, lambda t: page_scene(t, 12)),
    # office: one laugh every month
    (2.6, lambda t: caption(pan("k3_ad_x4", t, (0.36, 0.42), (0.36, 0.38), 1.25, 1.75),
                            ["A Laugh", "Every Month"], ease(t * 4), y=1120, sub="5.5 × 16.5 in · wire binding")),
    (2.4, end_card),
]
FADE = 0.35


def frame_at(T):
    t0 = 0.0
    for i, (dur, fn) in enumerate(SCENES):
        if T < t0 + dur or i == len(SCENES) - 1:
            lt = clamp((T - t0) / dur)
            fr = fn(lt)
            # crossfade into the next scene during the last FADE seconds
            if i < len(SCENES) - 1 and T > t0 + dur - FADE:
                nxt = SCENES[i + 1][1](0.0)
                fr = Image.blend(fr, nxt, (T - (t0 + dur - FADE)) / FADE)
            return fr
        t0 += dur


def main():
    total = sum(d for d, _ in SCENES)
    OUT.mkdir(exist_ok=True)
    if "frames" in sys.argv:
        ts = [0.05, 1.5, 3.0, 5.0, 6.5, 8.5, 10.5, 12.0, total - 0.05]
        sheet = Image.new("RGB", (len(ts) * 250, 375), CREAM)
        for i, T in enumerate(ts):
            sheet.paste(frame_at(T).resize((250, 375)), (i * 250, 0))
        sheet.save(OUT / f"_vframes_{NUM}.jpg", quality=88)
        return
    out = OUT / f"{NUM}_{LID}.mp4"
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           "-preset", "medium", "-movflags", "+faststart", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = int(total * FPS)
    for k in range(n):
        fr = frame_at(k / FPS)
        if k == 0:
            fr.save(OUT / f"{NUM}_{LID}_cover.jpg", quality=92)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    print(out, f"{total:.1f}s", n, "frames")


if __name__ == "__main__":
    main()

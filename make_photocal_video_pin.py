"""Video pin 179 (6.12): personalized family photo calendar 2027, Etsy 4620971144.
Our ad photos (photo_calendar/ads/p1-p3: Leonardo rooms + our real calendar page) and pin 165 (12 months).
Same look and helpers as make_zodiac_video_pin.py. Replaces the image pin 165 of 6.12 18:30.
Silent, H.264, 1000x1500, 30 fps, ~14 s.
    python make_photocal_video_pin.py          -> pins/179_4620971144.mp4 + _cover.jpg
    python make_photocal_video_pin.py frames   -> pins/_vframes_179.jpg
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import imageio_ffmpeg
import make_zodiac_video_pin as Z

HERE = Path(__file__).parent
ADS = HERE.parent / "photo_calendar/ads"
OUT = HERE / "pins"
NUM, LID = 179, 4620971144
W, H, FPS = Z.W, Z.H, Z.FPS
ease, lerp, clamp, caption = Z.ease, Z.lerp, Z.clamp, Z.caption
_cache = {}


def img(path):
    if path not in _cache:
        _cache[path] = Image.open(path).convert("RGB")
    return _cache[path]


def pan(name, t, c0, c1, z0, z1):
    im = img(ADS / f"{name}.jpg")
    e = ease(t)
    z = lerp(z0, z1, e)
    ch = im.height / z
    cw = ch * W / H
    cx = lerp(c0[0], c1[0], e) * im.width
    cy = lerp(c0[1], c1[1], e) * im.height
    x0 = clamp(cx - cw / 2, 0, im.width - cw)
    y0 = clamp(cy - ch / 2, 0, im.height - ch)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def months(t):
    """pin 165 (12 months on one picture), slow push-in"""
    im = img(HERE / "pins/165_4620971144.jpg")
    z = lerp(1.0, 1.05, ease(t))
    cw, ch = im.width / z, im.height / z
    x0, y0 = (im.width - cw) / 2, (im.height - ch) * 0.5
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def end_card(t):
    fr = pan("p1_3000x2250", 1.0, (0.69, 0.42), (0.69, 0.42), 1.3, 1.3)
    fr = Image.blend(fr, Image.new("RGB", (W, H), Z.CREAM), 0.15)
    a = ease(t * 3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([90, 960, W - 90, 1400], radius=32, fill=Z.CREAM + (int(255 * a),))
    d.text((W / 2, 1000), "Your Family", font=Z.GEO(84), fill=Z.INK + (int(255 * a),), anchor="mt")
    d.text((W / 2, 1095), "Photo Calendar", font=Z.GEO(84), fill=Z.TERRA + (int(255 * a),), anchor="mt")
    d.rounded_rectangle([200, 1215, W - 200, 1285], radius=35, fill=Z.GREEN + (int(255 * a),))
    d.text((W / 2, 1250), "FREE SHIPPING US & CA", font=Z.SEG(36), fill=Z.CREAM + (int(255 * a),), anchor="mm")
    d.text((W / 2, 1330), "Shop on Etsy · TetaVitaArtPress", font=Z.SEG(36), fill=Z.INK + (int(255 * a),), anchor="mt")
    return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")


SCENES = [
    # hook: close on the family + golden retriever in the December page, pull back to the gift table
    (2.6, lambda t: caption(pan("p3_3000x2250", t, (0.56, 0.36), (0.56, 0.48), 3.0, 1.2),
                            ["Photo Calendar", "2027"], 1.0, y=1110, ship=True)),
    # 12 months of your photos (pin 165, has its own title)
    (3.2, months),
    # on the wall
    (3.0, lambda t: caption(pan("p1_3000x2250", t, (0.69, 0.30), (0.69, 0.40), 1.8, 1.3),
                            ["The Gift Grandma", "Looks At Every Day"], ease(t * 4), y=1200)),
    # office, July page
    (2.8, lambda t: caption(pan("p2_3000x2250", t, (0.37, 0.32), (0.37, 0.42), 1.7, 1.25),
                            ["Send Us 13 Photos"], ease(t * 4), y=1180, sub="free digital proof · 8.5 × 11 in")),
    (2.4, end_card),
]
FADE = 0.35


def frame_at(T):
    t0 = 0.0
    for i, (dur, fn) in enumerate(SCENES):
        if T < t0 + dur or i == len(SCENES) - 1:
            fr = fn(clamp((T - t0) / dur))
            if i < len(SCENES) - 1 and T > t0 + dur - FADE:
                fr = Image.blend(fr, SCENES[i + 1][1](0.0), (T - (t0 + dur - FADE)) / FADE)
            return fr
        t0 += dur


def main():
    total = sum(d for d, _ in SCENES)
    if "frames" in sys.argv:
        ts = [0.05, 1.5, 3.0, 5.0, 6.5, 8.0, 10.0, 11.5, total - 0.05]
        sheet = Image.new("RGB", (len(ts) * 250, 375), Z.CREAM)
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

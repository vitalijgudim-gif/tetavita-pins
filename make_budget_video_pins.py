"""Video pins 172-174 for Budget Planner (Etsy 4629140857), 6.12.2026.
Source: the promo video digital/budget_app/listing/video/budget_promo.mp4 (1080x1920, 19.2 s,
made by digital/budget_app/listing/make_promo_video.py). Pinterest takes 9:16 video as is.
  172  the whole promo (hook "Where did my money go?" -> 3 app screens -> sofa -> end card), 19.2 s
  173  only the real app screens + end card ("Know what you can spend" / savings / debt), ~11.9 s, no AI frames
  174  sofa clip "Feel calm about money" + end card, ~5.9 s
All silent (Pinterest autoplays muted; the Flow clip has only a short ambient sound), H.264, 30 fps.
AI: 172 and 174 contain the Google Flow clips (AI person in 174 and 172; 172 also the AI desk clip).
    python make_budget_video_pins.py        -> pins/<n>_4629140857.mp4 + _cover.jpg
"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

HERE = Path(__file__).parent
SHOP = HERE.parent
SRC = SHOP / "digital" / "budget_app" / "listing" / "video" / "budget_promo.mp4"
OUT = HERE / "pins"
LID = 4629140857
FF = imageio_ffmpeg.get_ffmpeg_exe()

# segments (start, end) in seconds of the promo; cuts follow CUTS in make_promo_video.py
# crossfades last 0.3 s (XF) -> 173/174 start after them so no AI frame leaks into 173
# clip 0-3.4, overview 3.4-7, goals 7-10, debts 10-13, sofa 13-16.2, end 16.2-19.2
PINS = {
    172: dict(parts=[(0.0, 19.2)], cover=1.8),
    173: dict(parts=[(3.75, 13.0), (16.55, 19.2)], cover=0.9),
    174: dict(parts=[(13.35, 19.2)], cover=1.3),
}


def build(n):
    p = PINS[n]
    out = OUT / f"{n}_{LID}.mp4"
    chains, labels = [], []
    for i, (a, b) in enumerate(p["parts"]):
        chains.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}]")
        labels.append(f"[v{i}]")
    fc = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=1:a=0[out]"
    cmd = [FF, "-y", "-v", "error", "-i", str(SRC), "-filter_complex", fc, "-map", "[out]", "-an",
           "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-crf", "20",
           "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    cover = OUT / f"{n}_{LID}_cover.jpg"
    subprocess.run([FF, "-y", "-v", "error", "-ss", str(p["cover"]), "-i", str(out), "-frames:v", "1",
                    "-q:v", "2", str(cover)], check=True)
    print(out.name, cover.name)


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or list(PINS)
    for n in nums:
        build(n)

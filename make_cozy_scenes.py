"""Kids/family scenes for the Cozy Moments video pin 191 (Etsy 4624058793), 6.12.2026 (owner: photos 4, 5, 6, 7).
Our AI scenes with blank sheets/books with the REAL Cozy Moments pages warped onto them - same code as
make_activity_scenes.py (pin 175). AI people -> pin gets AI + AI person labels.
    python make_cozy_scenes.py   -> cozy_scenes/c5.jpg, c4.jpg, gm.jpg (classroom() - color_1, dropped by reviewer:
    a teacher with our pages reads like a school licence; listing is personal use only)
"""
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SHOP = HERE.parent
PNG = SHOP / "cozy_moments/01_Исходники/png"
OUT = HERE / "cozy_scenes"


def cozy(n, h):
    im = Image.open(PNG / f"page_{n:02d}.png").convert("RGB")
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def classroom():
    sys.path.insert(0, str(SHOP / "instagram_nl"))
    import make_reels_v2 as R
    R.page = lambda _k, n, h, wm=False: cozy(n, h)
    R.SCENE_OF[100] = "color_1"
    im = R.scene_image(dict(n=100, k="cz", scene_pages=[1, 5], pages=[1, 5]), size=1400)
    im.save(OUT / "color_1.jpg", quality=93)


JOBS = {"c5": [10, 3]}   # c4 -> kid_hand(); c5: compact pages survive the low angle
GM_PAGES = [1, 5]
f = lambda pts: [(round(x * 1.024), round(y * 1.024)) for x, y in pts]   # measured on a 1000 px view
GM_PAGES = [1, 5]


def books():
    sys.path.insert(0, str(SHOP / "раскраска по фото" / "ads"))
    import make_scene_ads as C
    tmp = Path(tempfile.mkdtemp())
    pages = {}
    for key, nums in JOBS.items():
        job = C.JOBS[key]
        shutil.copy(SHOP / "раскраска по фото" / "ads" / f"{job['src']}_x4.jpg", tmp / f"{job['src']}_x4.jpg")
        job["book"] = None
        job["contain"] = False
        boxes = [g for _, g in job["keep"]]
        job["keep"] = [(kind, b) for b in boxes for kind in ("skin", "pencil")]
        for n in nums:
            pages[f"cz{n}"] = n
        job["quads"] = [(quad, f"cz{n}") for (quad, _), n in zip(job["quads"], nums)]
    C.page = lambda name: np.asarray(cozy(pages[name], 2400))
    C.HERE = tmp
    for key in JOBS:
        C.main(key)
        im = Image.open(tmp / f"{key}_ad_x4.jpg")
        im.resize((1776, 1296), Image.LANCZOS).save(OUT / f"{key}.jpg", quality=93)
        print(key)
    shutil.rmtree(tmp, ignore_errors=True)


def composite(big, S, quads, pages, hand_polys, tip_polys, light_fn, contain=0.94, skin_v=110, edge=1.2):
    """our pages warped onto the generated pages with an even light (the old picture must not shine through);
    hand + red pencil from the original kept on top (skin/red in hand_polys, red/wood in tip_polys)"""
    import cv2
    H, W = big.shape[:2]
    out = big.copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = light_fn(xx / W, yy / H)
    for quad, n in zip(quads, pages):
        q = np.float32(quad) * S
        w = int(np.linalg.norm(q[1] - q[0])); h = int(np.linalg.norm(q[3] - q[0]))
        pg = np.asarray(cozy(n, 2400))
        ih, iw = pg.shape[:2]
        k = min(w / iw, h / ih) * contain
        nw, nh = int(iw * k), int(ih * k)
        page = np.full((h, w, 3), 255, np.uint8)
        page[(h - nh) // 2:(h - nh) // 2 + nh, (w - nw) // 2:(w - nw) // 2 + nw] = cv2.resize(pg, (nw, nh), interpolation=cv2.INTER_AREA)
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q)
        rgb = cv2.warpPerspective(page, M, (W, H), flags=cv2.INTER_AREA).astype(np.float32)
        m = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (W, H)).astype(np.float32) / 255
        rgb = cv2.GaussianBlur(rgb * light, (0, 0), 0.5 * S)
        mm = cv2.GaussianBlur(m, (0, 0), 0.6 * S)[..., None]
        out = out * (1 - mm) + np.clip(rgb, 0, 255) * mm
    hsv = cv2.cvtColor(big.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(int)
    hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    skin = (hh >= 3) & (hh <= 20) & (ss > 45) & (ss < 175) & (vv > skin_v)
    red = ((hh <= 6) | (hh >= 168)) & (ss > 110)
    wood = (hh >= 5) & (hh <= 25) & (ss > 70) & (vv > 110)

    def poly(ps):
        z = np.zeros((H, W), np.uint8)
        for p_ in ps:
            cv2.fillPoly(z, [np.int32(np.array(p_) * S)], 1)
        return z > 0
    k = (poly(hand_polys) & (skin | red)) | (poly(tip_polys) & (red | wood))
    k = cv2.morphologyEx(k.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    k = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 200 * S]).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(k.astype(np.float32), (0, 0), edge)[..., None]
    return np.clip(out * (1 - a) + big * a, 0, 255).astype(np.uint8)


def kid_hand():
    """photo 4 (c4): top view, child's hand with a red pencil over the open book"""
    src = Image.open(SHOP / "раскраска по фото/ads/c4_child_x4.jpg").convert("RGB")   # 4736x3456 = 1184x864 x4
    big = np.asarray(src).astype(np.float32)
    quads = [[(331, 268), (592, 270), (592, 652), (331, 652)], [(594, 270), (862, 272), (862, 652), (594, 652)]]
    light = lambda x, y: (0.95 + 0.04 * x - 0.03 * y)[..., None] * np.float32([1.0, 0.99, 0.97])
    res = composite(big, 4, quads, [6, 12], hand_polys=[[(780, 560), (1000, 560), (1000, 864), (760, 864)]],
                    tip_polys=[[(700, 500), (860, 560), (860, 640), (700, 560)]], light_fn=light, contain=0.96, skin_v=165, edge=3.0)
    Image.fromarray(res).resize((1776, 1296), Image.LANCZOS).save(OUT / "c4.jpg", quality=93)
    print("c4")


def grandma():
    """photo 6: girl and grandma, our pages over the old photo-book spread (warm candle light)"""
    src = Image.open(SHOP / "05_Etsy_Photos/coloring_book/src/grandma_girl_coloring.jpg").convert("RGB")
    S = 3
    big = np.asarray(src.resize((1024 * S, 1024 * S), Image.LANCZOS)).astype(np.float32)
    quads = [f([(100, 551), (492, 546), (474, 855), (45, 833)]), f([(495, 554), (822, 572), (880, 878), (480, 858)])]
    light = lambda x, y: (0.86 + 0.08 * x - 0.05 * (y - 0.55))[..., None] * np.float32([1.0, 0.96, 0.89])
    res = composite(big, S, quads, GM_PAGES, hand_polys=[f([(335, 520), (428, 545), (428, 586), (345, 572)])],
                    tip_polys=[f([(400, 520), (452, 560), (452, 589), (400, 583)])], light_fn=light)
    Image.fromarray(res).resize((1600, 1600), Image.LANCZOS).save(OUT / "gm.jpg", quality=93)
    print("gm")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    books()      # c5
    kid_hand()   # c4
    grandma()    # gm

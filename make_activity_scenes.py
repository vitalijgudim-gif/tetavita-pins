"""Kids scenes for video pin 175 (activity book 4624076778), 6.12.2026.
Our AI classroom scenes with blank sheets (instagram_nl/scenes, made for the NL reels) with the REAL English
pages of My First Christmas Activity Book warped onto the sheets - same code as instagram_nl/make_reels_v2.py
(brand-looking crayon boxes recolored, AI pseudo-text removed).  AI people -> pin gets the AI + AI person labels.
    python make_activity_scenes.py       -> activity_scenes/kleuter_*.jpg (1400x1400)
    python make_activity_scenes.py book  -> activity_scenes/c4.jpg, c5.jpg (child's hand, family)
"""
import sys
from pathlib import Path

import fitz
from PIL import Image

HERE = Path(__file__).parent
SHOP = HERE.parent
sys.path.insert(0, str(SHOP / "instagram_nl"))
import make_reels_v2 as R  # noqa: E402

PDF = SHOP / "раб.тетрать 1" / "digital" / "final" / "My_First_Christmas_Activity_Book_US_Letter.pdf"
DOC = fitz.open(PDF)
# scene -> book pages (0-based) on its sheets
PICK = {"kleuter_1": [2, 9], "kleuter_3": [19, 39], "kleuter_2": [3, 15]}


def page(_k, n, h, wm=False):
    pg = DOC[n]
    pix = pg.get_pixmap(matrix=fitz.Matrix(h / pg.rect.height, h / pg.rect.height))
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


R.page = page

if __name__ == "__main__" and "book" not in sys.argv and "round3" not in sys.argv:
    out = HERE / "activity_scenes"
    out.mkdir(exist_ok=True)
    for i, (name, pages) in enumerate(PICK.items()):
        n = 100 + i
        R.SCENE_OF[n] = name
        im = R.scene_image(dict(n=n, k="ab", scene_pages=pages, pages=pages), size=1400)
        im.save(out / f"{name}.jpg", quality=93)
        print(name)


# ---- 2nd round (owner 6.12: "yes, do it"): scenes from the coloring-book library (ai_photos/coloring_book)
# c4 child's hand with a pencil over an open book, c5 family coloring together; our pages warped onto the book
# with the code of раскраска по фото/ads/make_scene_ads.py (lighting, hands and pencils kept on top).
# The generated red book edges stay red (our cover is red); kleuter_2 dropped (reviewer: AI legs behind the teacher).
BOOK_JOBS = {"c4": [2, 18], "c5": [3, 9]}  # c5 left: snowman (digits got squashed)


def book_scenes():
    import shutil
    import tempfile
    import numpy as np
    sys.path.insert(0, str(SHOP / "раскраска по фото" / "ads"))
    import make_scene_ads as C
    tmp = Path(tempfile.mkdtemp())
    for key in BOOK_JOBS:
        src = C.JOBS[key]["src"]
        shutil.copy(SHOP / "раскраска по фото" / "ads" / f"{src}_x4.jpg", tmp / f"{src}_x4.jpg")
    pages = {}
    for key, nums in BOOK_JOBS.items():
        job = C.JOBS[key]
        job["book"] = None
        # c4: page seen from above -> keep proportions; c5: low angle, the flat quad IS the foreshortened page
        job["contain"] = key == "c4"
        if key == "c4":  # hand (skin) + red pencil only; the generic 'nonwhite' hole fill kept a white patch
            job["keep"] = [("skin", (760, 505, 1000, 864)),
                           ("poly", [(760, 514), (774, 511), (846, 574), (832, 590)])]
        else:  # c5: same boxes, but skin + pencil only (the hole fill left white blobs on the pages)
            boxes = [g for _, g in job["keep"]]
            job["keep"] = [(kind, b) for b in boxes for kind in ("skin", "pencil")]
        for (quad, old), n in zip(job["quads"], nums):
            pages[f"ab{n}"] = n
        job["quads"] = [(quad, f"ab{n}") for (quad, _), n in zip(job["quads"], nums)]
    C.page = lambda name: np.asarray(page(None, pages[name], 2400))
    C.HERE = tmp
    out = HERE / "activity_scenes"
    for key in BOOK_JOBS:
        C.main(key)
        Image.open(tmp / f"{key}_ad_x4.jpg").resize((1776, 1296), Image.LANCZOS).save(out / f"{key}.jpg", quality=93)
        print(key)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__" and "book" in sys.argv:
    book_scenes()


# ---- 3rd round (6.12, video pin 9.12 12:00): other NL scenes with blank sheets, other pages of the book.
# The listing allows "one family or one classroom", so classroom scenes are fine here.
#     python make_activity_scenes.py round3   -> activity_scenes/class_a1.jpg, class_puzzle.jpg, color_2.jpg
PICK3 = {"class_a1": [5, 12, 25], "class_puzzle": [30, 22], "color_2": [8, 34, 44, 47]}

if __name__ == "__main__" and "round3" in sys.argv:
    out = HERE / "activity_scenes"
    for i, (name, pages) in enumerate(PICK3.items()):
        n = 200 + i
        R.SCENE_OF[n] = name
        im = R.scene_image(dict(n=n, k="ab", scene_pages=pages, pages=pages), size=1400)
        im.save(out / f"{name}.jpg", quality=93)
        print(name)

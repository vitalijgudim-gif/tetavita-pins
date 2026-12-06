"""Life scenes for the Kawaii video pin 193 (Etsy 4623325332), 6.12.2026 (owner rule: every video shows the product in use).
Our AI scenes from ai_photos/coloring_book (raskraska po foto/ads, Leonardo) with the REAL kawaii pages warped onto the
blank pages - same code as make_cozy_scenes.books() / make_scene_ads.py. c4, c5, gm already went to Cozy 191 (8.12),
so here the other four: c2 grandma + girl, c1 flat lay, c6 couple holding a page, c3 gift box.
AI people -> pin gets AI + AI person labels.
    python make_kawaii_scenes.py   -> kawaii_scenes/c1.jpg c2.jpg c3.jpg c6.jpg (1776x1296)
"""
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SHOP = HERE.parent
KWP = SHOP / "digital/kawaii/etsy/src/pages"
ADS = SHOP / "раскраска по фото" / "ads"
OUT = HERE / "kawaii_scenes"

# scene -> our pages, in the order of the scene's quads (left page, right page)
JOBS = {
    "c2": ["panda_train", "dog"],                  # grandma + girl coloring at the table
    "c1": ["goat_tree_coloured", "goat_tree"],     # open on the table: coloured next to the line art
    "c6": ["cover"],                               # couple on the sofa holding the book (owner 6.12: our REAL cover)
    "c3": ["cover"],                               # the book in a red gift box (our real cover)
}


COVER = SHOP / "digital/kawaii/etsy/src/elements/Kawaii_Christmas_Animals_cover_A4.jpg"


def kawaii(name):
    if name.startswith("cover@"):            # our real cover, cropped to the book's shape in the scene (no stretching)
        r = float(name[6:])
        im = Image.open(COVER).convert("RGB")
        w, h = im.size
        if w / h > r:
            nw = round(h * r)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = round(w / r)
            top = round((h - nh) * 0.35)
            im = im.crop((0, top, w, top + nh))
        return np.asarray(im)
    return np.asarray(Image.open(KWP / f"{name}.png").convert("RGB"))


def main():
    sys.path.insert(0, str(ADS))
    import make_scene_ads as C
    OUT.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    for key, names in JOBS.items():
        job = C.JOBS[key]
        src = ADS / f"{job['src']}_x4.jpg"
        if src.exists():
            shutil.copy(src, tmp / src.name)
        else:
            shutil.copy(ADS / f"{job['src']}.jpg", tmp / f"{job['src']}.jpg")
        job["contain"] = names[0] != "cover"         # pages: keep proportions (white margins); cover: fills the book
        qs = []
        for (quad, _), n in zip(job["quads"], names):
            if n == "cover":
                q = np.float32(quad)
                n = "cover@%.4f" % (np.linalg.norm(q[1] - q[0]) / np.linalg.norm(q[3] - q[0]))
            qs.append((quad, n))
        job["quads"] = qs
    C.page = kawaii
    C.HERE = tmp
    for key in JOBS:
        C.main(key)
        Image.open(tmp / f"{key}_ad_x4.jpg").resize((1776, 1296), Image.LANCZOS).save(OUT / f"{key}.jpg", quality=93)
        print(key)
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()

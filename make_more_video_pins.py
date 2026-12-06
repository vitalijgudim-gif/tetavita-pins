"""Video pins from ad photos, replacing scheduled image pins in the same slots (owner 6.12: "instead of a photo - a video").
Same look as make_zodiac_video_pin.py (pan/zoom over our ad photos, cream caption cards, end card). Free: Pillow + ffmpeg.
    180  Gift Tags for Family (Etsy 4627065765, PDF)       -> 7.12 09:00, replaces pin 84
    181  Mr & Mrs ornament (Etsy 4612755942)                -> 7.12 10:30, replaces pin 169 (no-cap photos only!)
    python make_more_video_pins.py 180 181          -> pins/<n>_<listing>.mp4 + _cover.jpg
    python make_more_video_pins.py frames 180 181   -> pins/_vframes_<n>.jpg
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import imageio_ffmpeg
import make_zodiac_video_pin as Z

HERE = Path(__file__).parent
SHOP = HERE.parent
OUT = HERE / "pins"
W, H, FPS = Z.W, Z.H, Z.FPS
ease, lerp, clamp, caption = Z.ease, Z.lerp, Z.clamp, Z.caption
GT = SHOP / "digital/gift_tags/listing"
MM = HERE / "mr_mrs_ads"
PC = SHOP / "photo_calendar"
CG = SHOP / "digital/christmas_games"
KW = SHOP / "digital/kawaii/etsy"
NO = SHOP / "05_Etsy_Photos/name_ornament"
MG = SHOP / "05_Etsy_Photos/initial_mug"
CD = SHOP / "cards"
CZ = SHOP / "cozy_moments/03_Etsy/Digital_listing"
CZP = SHOP / "cozy_moments/01_Исходники/png"


def reveal(name, t, lines, sub=None, ship=False):
    """a real kawaii page on a cream table: line art colours itself in with a diagonal wipe"""
    from PIL import ImageFilter
    fr = Image.new("RGB", (W, H), Z.CREAM)
    line = img(KW / f"src/pages/{name}.png")
    col = img(KW / f"src/pages/{name}_coloured.png")
    ph = 1060
    pw = round(line.width * ph / line.height)
    x, y = (W - pw) // 2, 400
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + pw + 10, y + ph + 16], fill=(0, 0, 0, 70))
    fr = Image.alpha_composite(fr.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
    a, b = line.resize((pw, ph), Image.LANCZOS), col.resize((pw, ph), Image.LANCZOS)
    e = ease(clamp((t - 0.22) / 0.6))
    edge = lerp(-0.35, 1.35, e) * (pw + ph)
    m = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(m).polygon([(0, 0), (edge, 0), (edge - ph, ph), (0, ph)], fill=255)
    a.paste(b, (0, 0), m.filter(ImageFilter.GaussianBlur(18)))
    fr.paste(a, (x, y))
    return caption(fr, lines, 1.0, y=60, sub=sub, ship=ship)
_cache = {}


def flip(t, pages, l1, sub):
    """real cozy coloring pages flipping on a cream table, one after another"""
    from PIL import ImageFilter
    fr = Image.new("RGB", (W, H), Z.CREAM)
    k = min(int(t * len(pages)), len(pages) - 1)
    p = img(CZP / f"page_{pages[k]:02d}.png")
    ph = 1080
    pw = round(p.width * ph / p.height)
    x, y = (W - pw) // 2, 340
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + pw + 10, y + ph + 16], fill=(0, 0, 0, 70))
    fr = Image.alpha_composite(fr.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
    fr.paste(p.resize((pw, ph), Image.LANCZOS), (x, y))
    d = ImageDraw.Draw(fr)
    d.text((W / 2, 70), l1, font=Z.GEO(80), fill=Z.INK, anchor="mt")
    d.text((W / 2, 175), sub, font=Z.SEG(42), fill=Z.TERRA, anchor="mt")
    return fr


def img(path):
    if path not in _cache:
        _cache[path] = Image.open(path).convert("RGB")
    return _cache[path]


def pan(path, t, c0, c1, z0, z1):
    im = img(path)
    e = ease(t)
    z = lerp(z0, z1, e)
    ch = im.height / z
    cw = ch * W / H
    if cw > im.width:                       # wide zoom-out on a 4:3 photo: limit by width
        cw = im.width
        ch = cw * H / W
    cx = lerp(c0[0], c1[0], e) * im.width
    cy = lerp(c0[1], c1[1], e) * im.height
    x0 = clamp(cx - cw / 2, 0, im.width - cw)
    y0 = clamp(cy - ch / 2, 0, im.height - ch)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def end_card(bg, l1, l2, pill, sub="Shop on Etsy · TetaVitaArtPress"):
    def f(t):
        fr = Image.blend(bg(), Image.new("RGB", (W, H), Z.CREAM), 0.15)
        a = ease(t * 3)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([90, 960, W - 90, 1400], radius=32, fill=Z.CREAM + (int(255 * a),))
        d.text((W / 2, 1000), l1, font=Z.GEO(80), fill=Z.INK + (int(255 * a),), anchor="mt")
        d.text((W / 2, 1095), l2, font=Z.GEO(80), fill=Z.TERRA + (int(255 * a),), anchor="mt")
        hw = d.textlength(pill, font=Z.SEG(36)) / 2 + 40
        d.rounded_rectangle([W / 2 - hw, 1215, W / 2 + hw, 1285], radius=35, fill=Z.GREEN + (int(255 * a),))
        d.text((W / 2, 1250), pill, font=Z.SEG(36), fill=Z.CREAM + (int(255 * a),), anchor="mm")
        d.text((W / 2, 1330), sub, font=Z.SEG(36), fill=Z.INK + (int(255 * a),), anchor="mt")
        return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")
    return f


JOBS = {
    180: dict(listing=4627065765, scenes=[
        # hook: the "For Mom" tag on a kraft gift, pull back
        (2.6, lambda t: caption(pan(GT / "03_gift_for_mom.jpg", t, (0.45, 0.46), (0.5, 0.48), 2.3, 1.25),
                                ["Gift Tags", "for Family"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # a tag for everyone: glide along the rows of named tags
        (3.4, lambda t: pan(GT / "05_for_everyone.jpg", t, (0.18, 0.46), (0.82, 0.5), 1.55, 1.55)),
        # From Santa on the dark wrapped gift
        (2.6, lambda t: caption(pan(GT / "02_gift_from_santa.jpg", t, (0.5, 0.42), (0.5, 0.5), 2.0, 1.3),
                                ["Print, Cut and Tie"], ease(t * 4), y=1220)),
        # all 100 tags
        (2.6, lambda t: caption(pan(GT / "04_all_100.jpg", t, (0.3, 0.5), (0.7, 0.5), 1.25, 1.25),
                                ["100 Printable", "Gift Tags"], ease(t * 4), y=1110, sub="PDF · US Letter and A4")),
        (2.4, end_card(lambda: pan(GT / "01_main.jpg", 0, (0.5, 0.3), (0.5, 0.3), 1.6, 1.6),
                       "100 Christmas", "Gift Tags", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    181: dict(listing=4612755942, scenes=[
        # hook: close on the names on the heart, by the tree, pull back
        (2.6, lambda t: caption(pan(MM / "m1_nocap.jpg", t, (0.5, 0.5), (0.5, 0.45), 1.7, 1.0),
                                ["Our First Christmas"], 1.0, y=1180, ship=True)),
        # hands hanging it on the tree
        (2.8, lambda t: caption(pan(MM / "m2_nocap.jpg", t, (0.42, 0.45), (0.42, 0.5), 1.25, 1.6),
                                ["Mr and Mrs", "Keepsake Ornament"], ease(t * 4), y=1150)),
        # gift box with a red bow (image of pin 169, no badge)
        (2.8, lambda t: caption(pan(HERE / "pins/169_4612755942.jpg", t, (0.56, 0.47), (0.56, 0.52), 1.3, 1.12),
                                ["Wedding Gift", "for the Couple"], ease(t * 4), y=1150, sub="your names + the year")),
        # by the wedding album
        (2.6, lambda t: caption(pan(MM / "m5_nocap.jpg", t, (0.49, 0.38), (0.49, 0.42), 1.4, 1.0),
                                ["A Keepsake", "for Years"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(MM / "m1_nocap.jpg", 0, (0.5, 0.42), (0.5, 0.42), 1.0, 1.0),
                       "Mr and Mrs", "Ornament", "FREE SHIPPING US & CA")),
    ]),
    182: dict(listing=4620971144, scenes=[
        # hook: the July page with the family photo, pull back
        (2.6, lambda t: caption(pan(PC / "src/06.jpg", t, (0.78, 0.42), (0.78, 0.45), 1.55, 1.25),
                                ["Family Photo", "Calendar 2027"], 1.0, y=1110, ship=True)),
        # how it works: glide across steps 1-2-3
        (4.0, lambda t: pan(PC / "src/02.jpg", t, (0.17, 0.55), (0.83, 0.55), 1.5, 1.5)),
        # your cover, your words
        (2.8, lambda t: caption(pan(PC / "src/05.jpg", t, (0.5, 0.5), (0.5, 0.52), 1.5, 1.35),
                                ["Your Names", "on the Cover"], ease(t * 4), y=1150)),
        # the gift
        (2.6, lambda t: caption(pan(PC / "src/07.jpg", t, (0.74, 0.42), (0.74, 0.46), 1.6, 1.3),
                                ["A Gift for", "Grandparents"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(PC / "ads/p1_3000x2250.jpg", 0, (0.69, 0.42), (0.69, 0.42), 1.3, 1.3),
                       "Photo Calendar", "2027", "FREE SHIPPING US & CA")),
    ]),
    183: dict(listing=4628251389, scenes=[
        # hook: the bright red cover, pull back
        (2.6, lambda t: caption(pan(CG / "listing/11_cover.jpg", t, (0.47, 0.42), (0.47, 0.48), 1.1, 1.0),
                                ["Print at Home"], 1.0, y=1250, ship="INSTANT DOWNLOAD")),
        # family playing at the table
        (2.8, lambda t: caption(pan(CG / "ads/family1_ad_2000.jpg", t, (0.45, 0.35), (0.5, 0.6), 1.25, 1.1),
                                ["Fun for the", "Whole Family"], ease(t * 4), y=60)),
        # bingo cards
        (2.6, lambda t: caption(pan(CG / "listing/03_bingo.jpg", t, (0.4, 0.5), (0.6, 0.5), 1.08, 1.08),
                                ["Bingo, Quizzes", "and Puzzles"], ease(t * 4), y=1150, sub="answer keys included")),
        # friends party
        (2.6, lambda t: caption(pan(CG / "ads/friends1_ad_2000.jpg", t, (0.5, 0.4), (0.5, 0.55), 1.3, 1.1),
                                ["Games for", "Grown-Ups Too"], ease(t * 4), y=60)),
        (2.4, end_card(lambda: pan(CG / "ads/flatlay1_ad_2000.jpg", 0, (0.5, 0.42), (0.5, 0.42), 1.0, 1.0),
                       "50 Christmas", "Party Games", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    184: dict(listing=4623325332, scenes=[
        (2.9, lambda t: reveal("dog", t, ["Christmas", "Coloring Pages"], ship="INSTANT DOWNLOAD")),
        (2.6, lambda t: reveal("goat_tree", t, ["Print It, Color It!"])),
        (2.6, lambda t: reveal("panda_train", t, ["For Kids, Teens", "and Grown-Ups"])),
        (2.8, lambda t: caption(pan(KW / "updated/etsy_2_inside.jpg", t, (0.5, 0.5), (0.5, 0.5), 1.0, 1.0),
                                ["51 Kawaii Animals"], ease(t * 4), y=1200, sub="US Letter and A4 PDF")),
        (2.4, end_card(lambda: pan(KW / "src/elements/Kawaii_Christmas_Animals_cover_A4.jpg", 0, (0.5, 0.42), (0.5, 0.42), 1.0, 1.0),
                       "Kawaii Christmas", "Coloring Pages", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    185: dict(listing=4611960140, scenes=[
        # hook: Sophia on our tree (pin 168), push in on the ornament; top crop hides the old pin mark
        (2.7, lambda t: caption(pan(HERE / "pins/168_4611960140.jpg", t, (0.5, 0.6), (0.5, 0.52), 1.15, 1.6),
                                ["Name Ornament", "2026"], 1.0, y=1110, ship=True)),
        (2.7, lambda t: caption(pan(NO / "out/4611960140_6.jpg", t, (0.3, 0.38), (0.7, 0.38), 1.15, 1.15),
                                ["One for Every", "Family Member"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(NO / "src/4611960140_3.jpg", t, (0.35, 0.6), (0.65, 0.6), 1.15, 1.15),
                                ["20 Letters"], ease(t * 4), y=1200, sub="your name and the year")),
        (2.6, lambda t: caption(pan(NO / "out/4611960140_5.jpg", t, (0.64, 0.5), (0.64, 0.5), 1.0, 1.0),
                                ["Clear Acrylic, 3 in"], ease(t * 4), y=1220, sub="red ribbon included")),
        (2.4, end_card(lambda: pan(HERE / "pins/168_4611960140.jpg", 0, (0.5, 0.75), (0.5, 0.75), 1.45, 1.45),
                       "Name Ornament", "2026", "FREE SHIPPING US & CA")),
    ]),
    186: dict(listing=4613295284, scenes=[
        # hook: the gold E mug, front and back
        (2.7, lambda t: caption(pan(MG / "4613295284_15.jpg", t, (0.55, 0.6), (0.55, 0.52), 1.3, 1.0),
                                ["Gold Initial Mug", "with Name"], 1.0, y=60, ship=True)),
        (2.8, lambda t: caption(pan(MG / "4613295284_03.jpg", t, (0.5, 0.45), (0.5, 0.6), 1.2, 1.05),
                                ["A Mug for", "Everyone"], ease(t * 4), y=60)),
        (2.8, lambda t: caption(pan(MG / "4613295284_04.jpg", t, (0.3, 0.5), (0.7, 0.5), 1.0, 1.0),
                                ["Any Letter A–Z"], ease(t * 4), y=1200, sub="your name on both sides")),
        (2.4, lambda t: caption(pan(MG / "4613295284_12.jpg", t, (0.42, 0.52), (0.58, 0.52), 1.85, 1.85),
                                ["11 oz Ceramic Mug"], ease(t * 4), y=60)),
        (2.4, end_card(lambda: pan(MG / "4613295284_11.jpg", 0, (0.45, 0.5), (0.45, 0.5), 1.85, 1.85),
                       "Gold Initial", "Christmas Mug", "FREE SHIPPING US & CA")),
    ]),
    187: dict(listing=4611960140, scenes=[
        # hook: Olivia wrapped with candy canes (pin 170), push in
        (2.7, lambda t: caption(pan(HERE / "pins/170_4611960140.jpg", t, (0.5, 0.62), (0.5, 0.52), 1.15, 1.55),
                                ["Kids Ornament", "with Name"], 1.0, y=1110, ship=True)),
        (3.0, lambda t: caption(pan(NO / "out/4611960140_6.jpg", t, (0.7, 0.38), (0.3, 0.38), 1.15, 1.15),
                                ["For the Whole", "Family"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(NO / "out/4611960140_2.jpg", t, (0.5, 0.38), (0.5, 0.4), 1.5, 1.2),
                                ["A Keepsake", "for Every Year"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(NO / "out/4611960140_7.jpg", t, (0.5, 0.33), (0.5, 0.36), 1.4, 1.2),
                                ["Baby's First", "Christmas"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(NO / "out/4611960140_5.jpg", 0, (0.64, 0.5), (0.64, 0.5), 1.0, 1.0),
                       "Personalized", "Kids Ornament", "FREE SHIPPING US & CA")),
    ]),
    188: dict(listing=4627065765, scenes=[
        # hook: the vintage Santa tag up close, pull back to the whole fan of tags
        (2.6, lambda t: caption(pan(GT / "01_main.jpg", t, (0.45, 0.38), (0.45, 0.42), 1.75, 1.3),
                                ["Vintage Christmas", "Gift Tags"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # From Santa / North Pole / Elves tags, glide along the row
        (3.4, lambda t: caption(pan(GT / "06_from_santa.jpg", t, (0.2, 0.56), (0.8, 0.56), 1.45, 1.45),
                                ["From Santa", "and the Elves"], ease(t * 4), y=1180)),
        # on a kraft paper gift
        (2.6, lambda t: caption(pan(GT / "mock_gift_dark.jpg", t, (0.5, 0.42), (0.5, 0.48), 2.2, 1.25),
                                ["Print, Cut, Tie"], ease(t * 4), y=1230)),
        # coloring tags for kids
        (2.6, lambda t: caption(pan(GT / "07_kids_color.jpg", t, (0.35, 0.58), (0.65, 0.58), 1.3, 1.3),
                                ["Tags Kids", "Can Color"], ease(t * 4), y=1110)),
        (2.4, end_card(lambda: pan(GT / "mock_gift_white.jpg", 0, (0.55, 0.42), (0.55, 0.42), 1.25, 1.25),
                       "100 Vintage", "Gift Tags", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    189: dict(listing=4619719883, scenes=[
        # hook: the card with the family photo, pull back to the festive table
        (2.6, lambda t: caption(pan(CD / "main_scene_2000.jpg", t, (0.5, 0.34), (0.5, 0.42), 2.1, 1.0),
                                ["Your Photo", "Christmas Cards"], 1.0, y=1110, ship=True)),
        # open card: glide from the front to the message inside
        (3.2, lambda t: caption(pan(CD / "inside-preview.jpg", t, (0.76, 0.5), (0.76, 0.47), 1.3, 1.6),
                                ["Ready to Sign"], ease(t * 4), y=1180, sub="left side blank for your note")),
        # the pack: 10 identical cards
        (2.6, lambda t: caption(pan(CD / "mock-pack.jpg", t, (0.3, 0.48), (0.7, 0.48), 1.8, 1.8),
                                ["10 Cards +", "10 Envelopes"], ease(t * 4), y=1110, sub="folded 5 × 7 in · glossy")),
        # any photo: couple + dog
        (2.6, lambda t: caption(pan(CD / "mock-example2.jpg", t, (0.27, 0.3), (0.27, 0.3), 2.4, 2.1),
                                ["Family, Couple", "or Pets"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(CD / "outside-family.jpg", 0, (0.7, 0.45), (0.7, 0.45), 1.15, 1.15),
                       "Custom Photo", "Christmas Cards", "PRINTED · FREE SHIPPING US & CA")),
    ]),
    190: dict(listing=4620971144, scenes=[
        # hook: the cover photo (family + dog), pull back to the calendar
        (2.6, lambda t: caption(pan(PC / "src/01.jpg", t, (0.16, 0.5), (0.16, 0.5), 1.3, 1.15),
                                ["Family Photo", "Calendar 2027"], 1.0, y=1050, sub="a photo for every month", ship=True)),
        # 12 months: glide over the grid
        (4.0, lambda t: pan(PC / "src/04.jpg", t, (0.15, 0.52), (0.85, 0.52), 1.4, 1.4)),
        # your photo, caption and dates
        (2.6, lambda t: caption(pan(PC / "src/05.jpg", t, (0.2, 0.52), (0.8, 0.52), 1.5, 1.5),
                                ["Your Family Name", "on the Cover"], ease(t * 4), y=1150)),
        # December page
        (2.6, lambda t: caption(pan(PC / "src/07.jpg", t, (0.73, 0.4), (0.73, 0.45), 1.4, 1.2),
                                ["A Gift for", "Grandparents"], ease(t * 4), y=1110)),
        (2.4, end_card(lambda: pan(PC / "src/01.jpg", 0, (0.16, 0.5), (0.16, 0.5), 1.15, 1.15),
                       "Family Photo", "Calendar 2027", "FREE SHIPPING US & CA")),
    ]),
    191: dict(listing=4624058793, scenes=[
        # (owner 6.12: rebuilt from ad photos with kids/family + our real pages, make_cozy_scenes.py)
        # hook: girl and grandma coloring our fireplace / cat-and-dog pages, pull back from the book
        (2.8, lambda t: caption(pan(HERE / "cozy_scenes/gm.jpg", t, (0.45, 0.58), (0.5, 0.52), 1.55, 1.0),
                                ["Cozy Coloring", "Pages"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # family coloring together at the table
        (3.0, lambda t: caption(pan(HERE / "cozy_scenes/c5.jpg", t, (0.5, 0.45), (0.5, 0.52), 1.0, 1.25),
                                ["Color Together"], ease(t * 4), y=60)),
        # the real pages flipping
        (3.4, lambda t: flip(t, [1, 5, 6, 11, 12, 22], "50 Cozy Scenes", "bold, easy lines")),
        # top view: child's hand coloring socks + sleeping cat
        (3.0, lambda t: caption(pan(HERE / "cozy_scenes/c4.jpg", t, (0.55, 0.55), (0.55, 0.5), 1.6, 1.25),
                                ["Print Tonight,", "Color and Relax"], ease(t * 4), y=60, sub="US Letter and A4 PDF")),
        (2.4, end_card(lambda: pan(CZ / "01_main.jpg", 0, (0.32, 0.36), (0.32, 0.36), 1.2, 1.2),
                       "Cozy Moments", "Coloring Book", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
}
FADE = 0.35


def frame_at(scenes, T):
    t0 = 0.0
    for i, (dur, fn) in enumerate(scenes):
        if T < t0 + dur or i == len(scenes) - 1:
            fr = fn(clamp((T - t0) / dur))
            if i < len(scenes) - 1 and T > t0 + dur - FADE:
                fr = Image.blend(fr, scenes[i + 1][1](0.0), (T - (t0 + dur - FADE)) / FADE)
            return fr
        t0 += dur


def build(num, frames=False):
    job = JOBS[num]
    sc = job["scenes"]
    total = sum(d for d, _ in sc)
    if frames:
        ts = [0.05, 1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 11.0, total - 0.05]
        sheet = Image.new("RGB", (len(ts) * 250, 375), Z.CREAM)
        for i, T in enumerate(ts):
            sheet.paste(frame_at(sc, T).resize((250, 375)), (i * 250, 0))
        sheet.save(OUT / f"_vframes_{num}.jpg", quality=88)
        return
    out = OUT / f"{num}_{job['listing']}.mp4"
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
           "-preset", "medium", "-movflags", "+faststart", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = int(total * FPS)
    for k in range(n):
        fr = frame_at(sc, k / FPS)
        if k == 0:
            fr.save(OUT / f"{num}_{job['listing']}_cover.jpg", quality=92)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    print(out, f"{total:.1f}s", n, "frames")


if __name__ == "__main__":
    fr = "frames" in sys.argv
    nums = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(JOBS)
    for n in nums:
        build(n, fr)

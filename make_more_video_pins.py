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

from PIL import Image, ImageDraw, ImageFilter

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
SK = SHOP / "digital/santa_kit"
OR = SHOP / "digital/silvester_orakel"
ZD = SHOP / "digital/zodiac_calendar/etsy"
AB = SHOP / "раб.тетрать 1/digital/etsy"
E = HERE / "src_etsy_1206"                     # current Etsy listing photos (API, 6.12)
CUSTOM = "Custom orders in any language"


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


def zflip(t):
    """the 12 real months of the printable zodiac calendar (US Letter PDF) flipping on a cream table"""
    import fitz
    from PIL import ImageFilter
    global _ZDOC
    if "_ZDOC" not in globals():
        _ZDOC = fitz.open(SHOP / "digital/zodiac_calendar/final/Funny_Animal_Zodiac_Calendar_2027_US_Letter.pdf")
    k = min(int(t * 12), 11) + 1
    key = ("zpdf", k)
    if key not in _cache:
        pg = _ZDOC[k]
        z = 1080 / pg.rect.height
        pix = pg.get_pixmap(matrix=fitz.Matrix(z, z))
        _cache[key] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    p = _cache[key]
    fr = Image.new("RGB", (W, H), Z.CREAM)
    x, y = (W - p.width) // 2, 330
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 10, y + 16, x + p.width + 10, y + p.height + 16], fill=(0, 0, 0, 70))
    fr = Image.alpha_composite(fr.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
    fr.paste(p, (x, y))
    d = ImageDraw.Draw(fr)
    d.text((W / 2, 70), "12 Party Animals", font=Z.GEO(80), fill=Z.INK, anchor="mt")
    d.text((W / 2, 175), "a funny animal every month", font=Z.SEG(42), fill=Z.TERRA, anchor="mt")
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


def fit(path, t, z0=1.0, z1=1.05, dy=0):
    """whole photo, full width, slow zoom, on a blurred copy of itself (nothing cut at the sides)"""
    im = img(path)
    bg = pan(path, 0, (0.5, 0.5), (0.5, 0.5), 1.0, 1.0).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(bg, Image.new("RGB", (W, H), Z.CREAM), 0.35)
    z = lerp(z0, z1, ease(t))
    w = int(W * z * 0.94)
    h = int(im.height * w / im.width)
    bg.paste(im.resize((w, h), Image.LANCZOS), ((W - w) // 2, (H - h) // 2 + dy))
    return bg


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
    # ---- 192-198 (6.12): image pins 8.12 20:30 - 10.12 09:00 -> video, every one with life scenes (owner rule 6.12)
    192: dict(listing=4611960140, scenes=[
        # hook: James in the snowy window (make_name_scenes.py n3), push in
        (2.7, lambda t: caption(pan(NO / "scenes/n3_2000.jpg", t, (0.29, 0.45), (0.29, 0.4), 1.05, 1.45),
                                ["Kids Ornament", "with Name"], 1.0, y=1110, ship=True)),
        # on the tree next to the puppy
        (2.8, lambda t: caption(pan(NO / "scenes/n4_2000.jpg", t, (0.62, 0.55), (0.72, 0.4), 1.0, 1.4),
                                ["A Stocking", "Stuffer They Keep"], ease(t * 4), y=1150)),
        # the 20 letters
        (2.6, lambda t: caption(pan(NO / "src/4611960140_3.jpg", t, (0.35, 0.6), (0.65, 0.6), 1.15, 1.15),
                                ["Initial, Name", "and Year"], ease(t * 4), y=1150, sub="the initial matches the name")),
        # one for every family member
        (2.6, lambda t: caption(pan(NO / "out/4611960140_6.jpg", t, (0.7, 0.4), (0.3, 0.4), 1.15, 1.15),
                                ["One for Every Kid"], ease(t * 4), y=1220)),
        (2.4, end_card(lambda: pan(NO / "out/4611960140_2.jpg", 0, (0.5, 0.45), (0.5, 0.45), 1.15, 1.15),
                       "Personalized", "Kids Ornament", "FREE SHIPPING US & CA")),
    ]),
    193: dict(listing=4627151772, scenes=[
        # hook: girl reading her letter from Santa by the tree
        (2.7, lambda t: caption(pan(SK / "ads/girl_letter_ad_x4.jpg", t, (0.5, 0.42), (0.5, 0.5), 1.7, 1.05),
                                ["Letter from Santa", "with Their Name"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # writing at the table: letter, Nice List, envelope
        (2.8, lambda t: caption(pan(SK / "ads/flatlay_ad_x4.jpg", t, (0.4, 0.35), (0.55, 0.5), 1.4, 1.05),
                                ["Type the Name,", "Print at Home"], ease(t * 4), y=60)),
        # milk and cookies by the fireplace
        (2.6, lambda t: caption(pan(SK / "ads/g1_ad_x4.jpg", t, (0.35, 0.6), (0.6, 0.6), 1.3, 1.3),
                                ["Christmas Eve", "Magic"], ease(t * 4), y=60)),
        # Nice List certificate
        (2.6, lambda t: caption(pan(SK / "listing/03_certificate.jpg", t, (0.5, 0.45), (0.5, 0.45), 1.3, 1.45),
                                ["Official", "Nice List"], ease(t * 4), y=1180)),
        (2.4, end_card(lambda: pan(SK / "ads/g4_ad_x4.jpg", 0, (0.45, 0.5), (0.45, 0.5), 1.05, 1.05),
                       "Letter from", "Santa Kit", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    194: dict(listing=4624076778, scenes=[
        # hook: kids and teacher at the table with our worksheets (make_activity_scenes.py round3)
        (2.8, lambda t: caption(pan(HERE / "activity_scenes/class_a1.jpg", t, (0.45, 0.75), (0.45, 0.55), 1.6, 1.05),
                                ["Christmas", "Worksheets"], 1.0, y=60, ship="INSTANT DOWNLOAD")),
        # shadow match + connect the dots
        (2.8, lambda t: caption(pan(HERE / "activity_scenes/class_puzzle.jpg", t, (0.45, 0.7), (0.5, 0.5), 1.5, 1.05),
                                ["Mazes, Counting", "and Tracing"], ease(t * 4), y=60)),
        # the whole table
        (2.8, lambda t: caption(pan(HERE / "activity_scenes/color_2.jpg", t, (0.62, 0.72), (0.5, 0.5), 1.6, 1.05),
                                ["At Home or", "in the Classroom"], ease(t * 4), y=60)),
        (2.6, lambda t: caption(pan(AB / "02_peek_inside.jpg", t, (0.3, 0.6), (0.7, 0.6), 1.35, 1.35),
                                ["50 Activity", "Pages"], ease(t * 4), y=1150, sub="US Letter and A4 PDF")),
        (2.4, end_card(lambda: pan(AB / "01_main.jpg", 0, (0.35, 0.4), (0.35, 0.4), 1.3, 1.3),
                       "My First Christmas", "Activity Book", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    195: dict(listing=4632276995, scenes=[
        # hook: the cards on the party plate with a sparkler
        (2.7, lambda t: caption(pan(OR / "pin_src/pin_table.jpg", t, (0.5, 0.5), (0.5, 0.5), 1.35, 1.0),
                                ["New Year's Eve", "Party Game"], 1.0, y=60, ship="INSTANT DOWNLOAD")),
        # how it works
        (2.8, lambda t: caption(pan(OR / "listing/02_how.jpg", t, (0.3, 0.53), (0.3, 0.53), 1.4, 1.5),
                                ["First 3 Words", "= Your 2027"], ease(t * 4), y=60)),
        # 4 designs on the table
        (2.6, lambda t: caption(pan(OR / "listing/03_motifs_kraft.jpg", t, (0.3, 0.6), (0.7, 0.6), 1.3, 1.3),
                                ["Every Guest", "Gets a Card"], ease(t * 4), y=1150, sub="12 different grids")),
        # 4 languages
        (2.6, lambda t: caption(pan(OR / "listing/06_languages.jpg", t, (0.7, 0.6), (0.3, 0.6), 1.3, 1.3),
                                ["EN · DE · NL · FR"], ease(t * 4), y=1180, sub="other languages on request")),
        (2.4, end_card(lambda: pan(OR / "pin_src/pin_hero.jpg", 0, (0.5, 0.4), (0.5, 0.4), 1.0, 1.0),
                       "New Year's Eve", "Oracle 2027", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    196: dict(listing=4626863490, scenes=[
        # hook: friends laughing at the Leo page on the wall (make_zodiac_pdf_scenes.py z2)
        (2.8, lambda t: caption(pan(HERE / "zodiac_pdf_scenes/z2.jpg", t, (0.72, 0.42), (0.56, 0.45), 1.0, 1.0),
                                ["Funny Animal", "Calendar 2027"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # printed pages on the gift table
        (2.8, lambda t: caption(pan(HERE / "zodiac_pdf_scenes/z4.jpg", t, (0.6, 0.35), (0.6, 0.42), 1.6, 1.2),
                                ["Print Tonight,", "Gift Tomorrow"], ease(t * 4), y=1150)),
        # the 12 months
        (3.0, lambda t: zflip(t)),
        # December page on the wall
        (2.6, lambda t: caption(pan(HERE / "zodiac_pdf_scenes/z1.jpg", t, (0.52, 0.28), (0.52, 0.4), 1.7, 1.2),
                                ["A Laugh", "Every Month"], ease(t * 4), y=1110, sub="US Letter, A4 + desk 5×7")),
        (2.4, end_card(lambda: pan(ZD / "07_print_at_home.jpg", 0, (0.3, 0.5), (0.3, 0.5), 1.05, 1.05),
                       "Printable", "Calendar 2027", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    197: dict(listing=4623325332, scenes=[
        # hook: our panda train page in a gift box (make_kawaii_scenes.py c3)
        (2.7, lambda t: caption(pan(HERE / "kawaii_scenes/c3.jpg", t, (0.5, 0.45), (0.5, 0.55), 1.35, 1.0),
                                ["Christmas Eve", "Box Idea"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # grandma and girl coloring
        (2.8, lambda t: caption(pan(HERE / "kawaii_scenes/c1.jpg", t, (0.55, 0.5), (0.68, 0.5), 1.3, 1.1),
                                ["Print It, Color It!"], ease(t * 4), y=1220)),
        # page colours itself in
        (2.6, lambda t: reveal("dog", t, ["51 Kawaii Animals"])),
        # couple with the finished page
        (2.6, lambda t: caption(pan(HERE / "kawaii_scenes/c6.jpg", t, (0.3, 0.45), (0.38, 0.5), 1.4, 1.05),
                                ["For Kids, Teens", "and Grown-Ups"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(HERE / "kawaii_scenes/c2.jpg", 0, (0.4, 0.4), (0.4, 0.4), 1.05, 1.05),
                       "Kawaii Christmas", "Coloring Pages", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    198: dict(listing=4627151772, scenes=[
        # hook: grandma with three grandkids holding their letters
        (2.7, lambda t: caption(pan(SK / "ads/v3_ad_x4.jpg", t, (0.5, 0.4), (0.5, 0.5), 1.45, 1.0),
                                ["A Santa Letter", "for Every Grandkid"], 1.0, y=1110, ship="INSTANT DOWNLOAD")),
        # type each name
        (2.8, lambda t: caption(pan(SK / "listing/02_personalize.jpg", t, (0.27, 0.42), (0.27, 0.55), 1.3, 1.15),
                                ["Type Each Name"], ease(t * 4), y=60, sub="print as many as you need")),
        # grandma hands out the letters
        (2.8, lambda t: caption(pan(SK / "ads/family1_ad_x4.jpg", t, (0.35, 0.5), (0.55, 0.5), 1.35, 1.05),
                                ["Christmas Morning", "Surprise"], ease(t * 4), y=60)),
        # everything in the kit
        (2.6, lambda t: caption(pan(SK / "listing/04_everything.jpg", t, (0.3, 0.5), (0.7, 0.5), 1.5, 1.5),
                                ["10-Page Kit"], ease(t * 4), y=1200, sub="letter, Nice List, envelope, tags")),
        (2.4, end_card(lambda: pan(SK / "ads/g3_ad_x4.jpg", 0, (0.6, 0.45), (0.6, 0.45), 1.05, 1.05),
                       "Santa Letters", "for Grandkids", "PRINTABLE PDF · INSTANT DOWNLOAD")),
    ]),
    # ---- 199-206 (6.12, owner: "videos for the 6 products without any video pin"); photos = current Etsy listing
    # images via API (src_etsy_1206/<id>_<rank>.jpg). End card: custom orders line (owner rule 6.12).
    # 199-201 photo coloring book: replace the image pins 12/18/22.12 16:30 (3 different cuts, no repeats)
    199: dict(listing=4620382703, scenes=[
        # hook: family coloring their own pages at the table
        (2.8, lambda t: caption(pan(E / "4620382703_12.jpg", t, (0.32, 0.5), (0.5, 0.5), 1.0, 1.0),
                                ["Coloring Book", "from Your Photos"], 1.0, y=1150, ship=True)),
        # your photo -> your coloring page
        (3.0, lambda t: caption(pan(E / "4620382703_09.jpg", t, (0.2, 0.55), (0.8, 0.55), 1.35, 1.35),
                                ["Your Photo Becomes", "a Coloring Page"], ease(t * 4), y=60)),
        # the open book with pencils
        (2.8, lambda t: caption(pan(E / "4620382703_06.jpg", t, (0.45, 0.45), (0.55, 0.5), 1.5, 1.2),
                                ["Color Your", "Own Memories"], ease(t * 4), y=1150)),
        # grandma and granddaughter
        (2.6, lambda t: caption(pan(E / "4620382703_03.jpg", t, (0.4, 0.45), (0.5, 0.5), 1.4, 1.2),
                                ["Print at Home", "or We Print It"], ease(t * 4), y=1150, sub="pages drawn in 1-2 days")),
        (2.4, end_card(lambda: pan(E / "4620382703_04.jpg", 0, (0.55, 0.5), (0.55, 0.5), 1.0, 1.0),
                       "Custom Photo", "Coloring Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    200: dict(listing=4620382703, scenes=[
        # hook: couple holding their page by the tree
        (2.8, lambda t: caption(pan(E / "4620382703_05.jpg", t, (0.35, 0.4), (0.45, 0.5), 1.6, 1.15),
                                ["Your Family", "as a Coloring Page"], 1.0, y=1150)),
        # inside: photo + coloring page on every spread
        (3.0, lambda t: caption(pan(E / "4620382703_08.jpg", t, (0.32, 0.45), (0.68, 0.45), 1.7, 1.7),
                                ["Every Memory", "Gets Its Own Page"], ease(t * 4), y=60)),
        # the open book on the table with pencils
        (2.8, lambda t: caption(pan(E / "4620382703_06.jpg", t, (0.55, 0.45), (0.5, 0.5), 1.5, 1.2),
                                ["Real Faces,", "Real Moments"], ease(t * 4), y=1150)),
        # whole family coloring
        (2.6, lambda t: caption(pan(E / "4620382703_04.jpg", t, (0.65, 0.5), (0.45, 0.5), 1.3, 1.3),
                                ["10 of Your Photos"], ease(t * 4), y=1200, sub="printed book or PDF")),
        (2.4, end_card(lambda: pan(E / "4620382703_02.jpg", 0, (0.5, 0.5), (0.5, 0.5), 1.25, 1.25),
                       "Personalized", "Coloring Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    201: dict(listing=4620382703, scenes=[
        # hook: grandma coloring with the granddaughter (22.12: no Christmas delivery promise)
        (2.8, lambda t: caption(pan(E / "4620382703_06.jpg", t, (0.55, 0.5), (0.5, 0.45), 1.5, 1.2),
                                ["A Gift for", "Grandparents"], 1.0, y=1150)),
        # couple + dog: photo next to the page
        (3.0, lambda t: caption(pan(E / "4620382703_12.jpg", t, (0.3, 0.5), (0.7, 0.5), 1.0, 1.0),
                                ["Pets Welcome"], ease(t * 4), y=1220)),
        # the open book with pencils
        (2.8, lambda t: caption(pan(E / "4620382703_03.jpg", t, (0.45, 0.4), (0.45, 0.5), 1.5, 1.2),
                                ["Send Photos,", "We Draw, You Color"], ease(t * 4), y=1150)),
        # couple with the page
        (2.6, lambda t: caption(pan(E / "4620382703_05.jpg", t, (0.4, 0.5), (0.4, 0.45), 1.2, 1.4),
                                ["A Keepsake", "for Every Visit"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(E / "4620382703_02.jpg", 0, (0.5, 0.5), (0.5, 0.5), 1.25, 1.25),
                       "Family Photo", "Coloring Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    # 202-206: no scheduled pins -> new slots (owner decides); physical, no "by Christmas" promise after 10.12
    202: dict(listing=4619413538, scenes=[
        # hook: three kids doing the activities
        (2.8, lambda t: caption(fit(E / "4619413538_02.jpg", t, 1.0, 1.04, dy=110),
                                ["Christmas Activity", "Book for Kids 3-5"], 1.0, y=60, ship=True)),
        # crayon on the maze
        (2.6, lambda t: caption(pan(E / "4619413538_05.jpg", t, (0.55, 0.4), (0.5, 0.5), 1.2, 1.0),
                                ["Mazes, Tracing", "and Coloring"], ease(t * 4), y=1150)),
        # what's inside
        (2.8, lambda t: caption(pan(E / "4619413538_08.jpg", t, (0.3, 0.6), (0.7, 0.6), 1.3, 1.3),
                                ["50 Fun", "Activities"], ease(t * 4), y=1150)),
        # cocoa, candy canes, the open book
        (2.6, lambda t: caption(pan(E / "4619413538_01.jpg", t, (0.5, 0.35), (0.5, 0.5), 1.25, 1.0),
                                ["Big 8.5 × 11 in", "Printed Pages"], ease(t * 4), y=1150, sub="easy for small hands")),
        (2.4, end_card(lambda: fit(E / "4619413538_07.jpg", 0, 1.0, 1.0, dy=-255),
                       "My First Christmas", "Activity Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    203: dict(listing=4611405820, scenes=[
        # hook: girl with the book by the fireplace
        (2.8, lambda t: caption(pan(E / "4611405820_01.jpg", t, (0.5, 0.45), (0.5, 0.55), 1.3, 1.0),
                                ["Cozy Coloring Book", "for Adults"], 1.0, y=60, ship=True)),
        # 4 designs on every page
        (3.0, lambda t: caption(pan(E / "4611405820_06.jpg", t, (0.3, 0.6), (0.7, 0.6), 1.3, 1.3),
                                ["4 Small Designs", "on Every Page"], ease(t * 4), y=60)),
        # hands on the light table
        (2.6, lambda t: caption(pan(E / "4611405820_02.jpg", t, (0.55, 0.5), (0.5, 0.5), 1.2, 1.0),
                                ["Finish One", "in One Sitting"], ease(t * 4), y=1150)),
        # garden scenes
        (2.6, lambda t: caption(pan(E / "4611405820_08.jpg", t, (0.3, 0.5), (0.35, 0.5), 1.3, 1.45),
                                ["52 Home and", "Garden Scenes"], ease(t * 4), y=1150, sub="printed book 8.5 × 11 in")),
        (2.4, end_card(lambda: pan(E / "4611405820_04.jpg", 0, (0.5, 0.45), (0.5, 0.45), 1.1, 1.1),
                       "Cozy Moments", "Coloring Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    204: dict(listing=4615547527, scenes=[
        # hook: Rock N Roll Santa on the grey tee
        (2.6, lambda t: caption(pan(E / "4615547527_01.jpg", t, (0.4, 0.36), (0.4, 0.4), 1.7, 1.4),
                                ["Rock 'n' Roll", "Santa Tee"], 1.0, y=1150, ship=True)),
        # model in light blue
        (2.8, lambda t: caption(pan(E / "4615547527_04.jpg", t, (0.55, 0.4), (0.55, 0.55), 1.4, 1.05),
                                ["Santa Rocks", "Christmas"], ease(t * 4), y=60)),
        # 9 colours
        (2.8, lambda t: caption(fit(E / "4615547527_03.jpg", t),
                                ["9 Colors · S-5XL"], ease(t * 4), y=1220)),
        # the print close
        (2.6, lambda t: caption(pan(E / "4615547527_06.jpg", t, (0.5, 0.5), (0.5, 0.6), 1.7, 1.5),
                                ["For Dads, Rockers", "and Guitar Lovers"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(E / "4615547527_05.jpg", 0, (0.27, 0.5), (0.27, 0.5), 1.4, 1.4),
                       "Rock 'n' Roll", "Santa T-Shirt", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    205: dict(listing=4613191071, scenes=[
        # hook: couple with their named mugs by the fire
        (2.8, lambda t: caption(pan(E / "4613191071_01.jpg", t, (0.62, 0.45), (0.64, 0.5), 1.35, 1.0),
                                ["Personalized", "Latte Mug"], 1.0, y=1150, ship=True)),
        # Merry & Bright wreath, your text
        (2.8, lambda t: caption(pan(E / "4613191071_02.jpg", t, (0.5, 0.35), (0.5, 0.6), 1.5, 1.2),
                                ["Your Name", "and Your Words"], ease(t * 4), y=1180)),
        # both sides on the table
        (2.6, lambda t: caption(pan(E / "4613191071_03.jpg", t, (0.3, 0.465), (0.7, 0.465), 2.0, 2.0),
                                ["Tall 17 oz", "Latte Mug"], ease(t * 4), y=60)),
        # handle view
        (2.6, lambda t: caption(pan(E / "4613191071_05.jpg", t, (0.4, 0.5), (0.4, 0.5), 1.05, 1.0),
                                ["A Cozy Gift", "for Her"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(E / "4613191071_01.jpg", 0, (0.64, 0.5), (0.64, 0.5), 1.0, 1.0),
                       "Custom Text", "Latte Mug", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    206: dict(listing=4612596949, scenes=[
        # hook: the ornament in a hand by the tree
        (2.8, lambda t: caption(pan(E / "4612596949_01.jpg", t, (0.45, 0.5), (0.45, 0.55), 1.3, 1.0),
                                ["Watercolor Portrait", "Ornament"], 1.0, y=1150, ship=True)),
        # how it works
        (3.0, lambda t: caption(pan(E / "4612596949_06.jpg", t, (0.5, 0.48), (0.5, 0.48), 1.85, 1.6),
                                ["Made from", "Your Photo"], ease(t * 4), y=1150, sub="portrait ready in 1-2 days")),
        # on the tree
        (2.6, lambda t: caption(pan(E / "4612596949_03.jpg", t, (0.5, 0.45), (0.5, 0.5), 1.25, 1.0),
                                ["Your Names", "and Year"], ease(t * 4), y=1150)),
        # faceted glass, details
        (2.6, lambda t: caption(pan(E / "4612596949_09.jpg", t, (0.5, 0.45), (0.5, 0.5), 1.4, 1.15),
                                ["Faceted Glass, 3 in"], ease(t * 4), y=1220, sub="up to 4 people, pets welcome")),
        (2.4, end_card(lambda: pan(E / "4612596949_03.jpg", 0, (0.5, 0.45), (0.5, 0.45), 1.0, 1.0),
                       "Couple Portrait", "Ornament", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    # 207-213 (7.12): products with no video yet -> new slots (owner decides); physical, no "by Christmas" promise
    207: dict(listing=4608931952, scenes=[
        (2.8, lambda t: caption(fit(E / "4608931952_02.jpg", t, 1.0, 1.04, dy=110),
                                ["Cozy Coloring Book", "for Adults"], 1.0, y=60, ship=True)),
        (2.6, lambda t: caption(pan(E / "4608931952_04.jpg", t, (0.35, 0.62), (0.45, 0.6), 1.35, 1.25), ["49 Cozy Scenes"], ease(t * 4), y=1150,
                                sub="printed paperback 8.5 × 11 in")),
        (2.8, lambda t: caption(pan(E / "4608931952_05.jpg", t, (0.3, 0.62), (0.7, 0.62), 1.35, 1.35),
                                ["One Large Design", "per Page"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(E / "4608931952_01.jpg", t, (0.35, 0.5), (0.5, 0.5), 1.2, 1.0),
                                ["Bold, Easy Lines", "to Relax"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: fit(E / "4608931952_02.jpg", 0, 1.0, 1.0, dy=-255),
                       "Cozy Moments", "Coloring Book", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    208: dict(listing=4615510325, scenes=[
        (2.8, lambda t: caption(pan(E / "4615510325_01.jpg", t, (0.5, 0.45), (0.5, 0.5), 1.35, 1.05),
                                ["Funny Santa", "Christmas Hoodie"], 1.0, y=1150, ship=True)),
        (2.6, lambda t: caption(pan(E / "4615510325_04.jpg", t, (0.5, 0.45), (0.5, 0.5), 1.3, 1.05),
                                ["Soft Organic", "Cotton Hoodie"], ease(t * 4), y=1150)),
        (2.8, lambda t: caption(fit(E / "4615510325_08.jpg", t), ["6 Santa Designs"], ease(t * 4), y=1220)),
        (2.6, lambda t: caption(fit(E / "4615510325_09.jpg", t), ["Front + Back Print"], ease(t * 4), y=1220)),
        (2.4, end_card(lambda: pan(E / "4615510325_01.jpg", 0, (0.5, 0.4), (0.5, 0.4), 1.15, 1.15),
                       "Santa Breaks", "Through Hoodie", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    209: dict(listing=4613377512, scenes=[
        (2.8, lambda t: caption(pan(E / "4613377512_17.jpg", t, (0.3, 0.5), (0.65, 0.5), 1.0, 1.0),
                                ["Graffiti Bear", "Hoodie"], 1.0, y=1150, ship=True)),
        (2.6, lambda t: caption(pan(E / "4613377512_02.jpg", t, (0.5, 0.4), (0.5, 0.45), 1.15, 1.0),
                                ["Bold Bear", "on the Back"], ease(t * 4), y=1150)),
        (2.8, lambda t: caption(fit(E / "4613377512_11.jpg", t), ["7 Bear Designs"], ease(t * 4), y=1220)),
        (2.6, lambda t: caption(pan(E / "4613377512_18.jpg", t, (0.3, 0.5), (0.7, 0.5), 1.0, 1.0),
                                ["8 Hoodie Colors"], ease(t * 4), y=1220)),
        (2.4, end_card(lambda: pan(E / "4613377512_03.jpg", 0, (0.5, 0.42), (0.5, 0.42), 1.2, 1.2),
                       "Graffiti Bear", "Hoodie", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    210: dict(listing=4613955482, scenes=[
        (2.8, lambda t: caption(pan(E / "4613955482_08.jpg", t, (0.5, 0.4), (0.5, 0.45), 1.4, 1.1),
                                ["Custom Photo Poster", "with Names"], 1.0, y=1150, ship=True)),
        (2.8, lambda t: caption(fit(E / "4613955482_05.jpg", t), ["Your Names", "and Date"], ease(t * 4), y=60)),
        (2.6, lambda t: caption(pan(E / "4613955482_01.jpg", t, (0.6, 0.45), (0.6, 0.5), 1.3, 1.1),
                                ["Framed and", "Ready to Hang"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(E / "4613955482_12.jpg", t, (0.62, 0.45), (0.62, 0.45), 1.08, 1.0),
                                ["5 × 7 in up to A0"], ease(t * 4), y=1220, sub="vertical or horizontal")),
        (2.4, end_card(lambda: pan(E / "4613955482_08.jpg", 0, (0.5, 0.42), (0.5, 0.42), 1.05, 1.05),
                       "Family Photo", "Poster", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    211: dict(listing=4613453689, scenes=[
        (2.8, lambda t: caption(pan(E / "4613453689_02.jpg", t, (0.5, 0.35), (0.5, 0.45), 1.4, 1.05),
                                ["Retro Sunset", "Embroidered Cap"], 1.0, y=1150, ship=True)),
        (2.6, lambda t: caption(pan(E / "4613453689_01.jpg", t, (0.5, 0.5), (0.5, 0.55), 1.3, 1.05),
                                ["Real Stitched", "Embroidery"], ease(t * 4), y=1150)),
        (2.8, lambda t: caption(pan(E / "4613453689_04.jpg", t, (0.3, 0.45), (0.7, 0.45), 1.0, 1.0),
                                ["3 Designs,", "11 Cap Colors"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(E / "4613453689_10.jpg", t, (0.5, 0.4), (0.5, 0.45), 1.3, 1.05),
                                ["80s Synthwave", "Style"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(E / "4613453689_03.jpg", 0, (0.5, 0.4), (0.5, 0.4), 1.0, 1.0),
                       "Retro Sunset", "Dad Hat", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    212: dict(listing=4612794146, scenes=[
        (2.8, lambda t: caption(pan(E / "4612794146_04.jpg", t, (0.5, 0.7), (0.5, 0.7), 1.2, 1.2),
                                ["Color Changing", "Christmas Mug"], 1.0, y=60, ship=True)),
        (2.8, lambda t: caption(pan(E / "4612794146_05.jpg", t, (0.5, 0.7), (0.5, 0.7), 1.2, 1.25),
                                ["Pour Something Hot,", "Your Text Appears"], ease(t * 4), y=60)),
        (2.6, lambda t: caption(pan(E / "4612794146_09.jpg", t, (0.45, 0.5), (0.45, 0.55), 1.4, 1.1),
                                ["Your Name", "and Your Words"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(pan(E / "4612794146_08.jpg", t, (0.5, 0.45), (0.5, 0.5), 1.1, 1.0),
                                ["Add Your Name"], ease(t * 4), y=1220, sub="plus up to 4 lines of your text")),
        (2.4, end_card(lambda: pan(E / "4612794146_01.jpg", 0, (0.45, 0.45), (0.45, 0.45), 1.0, 1.0),
                       "Magic Christmas", "Mug", "FREE SHIPPING US & CA", sub=CUSTOM)),
    ]),
    213: dict(listing=4612819148, scenes=[
        (2.8, lambda t: caption(pan(E / "4612819148_04.jpg", t, (0.4, 0.5), (0.35, 0.5), 1.2, 1.0),
                                ["Your Photo on", "a Phone Case"], 1.0, y=1150, ship=True)),
        (2.6, lambda t: caption(pan(E / "4612819148_05.jpg", t, (0.3, 0.5), (0.35, 0.5), 1.0, 1.0),
                                ["A Gift Full of", "Family Memories"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(fit(E / "4612819148_06.jpg", t),
                                ["Print Wraps", "Around the Sides"], ease(t * 4), y=1150)),
        (2.6, lambda t: caption(fit(E / "4612819148_07.jpg", t),
                                ["Tough Case,", "Glossy Finish"], ease(t * 4), y=1150)),
        (2.4, end_card(lambda: pan(E / "4612819148_04.jpg", 0, (0.33, 0.45), (0.33, 0.45), 1.0, 1.0),
                       "Custom Photo", "Phone Case", "FREE SHIPPING US & CA", sub=CUSTOM)),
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

"""Pins in the new standard (research/pinterest_pin_standard_2026-12-04.md).

Layouts:
  full_bleed  - photo on the whole pin, big headline on a soft panel, small brand mark top-left
  checklist   - big keyword headline, 3-4 benefit lines with ticks, product screens
  tips        - "useful" pin: a short how-to / explainer, product shown small at the bottom

Usage: python make_pins_v2.py <num> [<num> ...]   (only builds the numbers given)
Writes pins/<num>_<listing>.jpg and v2_batch.json (texts for Metricool), plus a preview sheet.
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent
OUT = HERE / "pins"

CREAM = (246, 239, 228)
TERRA = (181, 96, 59)
GREEN = (62, 92, 74)
INK = (52, 38, 30)
WHITE = (255, 255, 255)
SAGE = (214, 225, 214)
BLUSH = (240, 220, 205)
FONTS = Path("C:/Windows/Fonts")
F_HEAD = str(FONTS / "georgiab.ttf")
F_BODY = str(FONTS / "segoeui.ttf")
F_SEMI = str(FONTS / "segoeuisl.ttf")
F_BOLD = str(FONTS / "segoeuib.ttf")
W, H = 1000, 1500
BRAND = "TetaVitaArtPress"


def font(path, size):
    return ImageFont.truetype(path, size)


def cover(img, w, h, fx=0.5, fy=0.5, zoom=1.0):
    """Scale to cover w x h (times zoom), crop around focus (fx, fy)."""
    s = max(w / img.width, h / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = min(max(round(img.width * fx - w / 2), 0), img.width - w)
    y = min(max(round(img.height * fy - h / 2), 0), img.height - h)
    return img.crop((x, y, x + w, y + h))


def text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def centered(d, y, s, f, fill, w=W):
    d.text(((w - text_w(d, s, f)) / 2, y), s, font=f, fill=fill)


def brand_mark(im, dark=False):
    d = ImageDraw.Draw(im)
    f = font(F_BOLD, 26)
    tw = text_w(d, BRAND, f)
    box = (40, 40, 40 + tw + 36, 40 + 48)
    d.rounded_rectangle(box, 24, fill=(INK if dark else CREAM))
    d.text((58, 46), BRAND, font=f, fill=(CREAM if dark else INK))


def pill(d, x, y, s, f, bg, fg, pad=26, h=None):
    tw = text_w(d, s, f)
    bb = d.textbbox((0, 0), s, font=f)
    hh = h or (bb[3] - bb[1] + 30)
    d.rounded_rectangle((x, y, x + tw + 2 * pad, y + hh), hh // 2, fill=bg)
    d.text((x + pad, y + (hh - (bb[3] - bb[1])) / 2 - bb[1]), s, font=f, fill=fg)
    return x + tw + 2 * pad


def shadow_paste(base, img, xy, radius=28, blur=24, offset=(0, 16), alpha=90):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width, img.height), radius, fill=255)
    sh = Image.new("L", (img.width + blur * 4, img.height + blur * 4), 0)
    ImageDraw.Draw(sh).rounded_rectangle((blur * 2, blur * 2, blur * 2 + img.width, blur * 2 + img.height), radius, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.paste((40, 30, 20), (xy[0] - blur * 2 + offset[0], xy[1] - blur * 2 + offset[1]), sh)
    base.paste(img, xy, mask)


def phone(screen_path, width):
    """Real app screen in a simple dark phone frame."""
    sc = Image.open(screen_path).convert("RGB")
    sw = width - 24
    sc = sc.resize((sw, round(sc.height * sw / sc.width)), Image.LANCZOS)
    fr = Image.new("RGB", (width, sc.height + 24), (30, 30, 32))
    m = Image.new("L", sc.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, sc.width, sc.height), 34, fill=255)
    fr.paste(sc, (12, 12), m)
    return fr


def wrap_lines(d, s, f, maxw):
    out, cur = [], ""
    for wd in s.split():
        t = (cur + " " + wd).strip()
        if text_w(d, t, f) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = wd
    out.append(cur)
    return out


# ---------- layouts ----------

def full_bleed(p):
    im = cover(Image.open(SHOP / p["src"]).convert("RGB"), W, H, p.get("fx", 0.5), p.get("fy", 0.5), p.get("zoom", 1.0))
    d = ImageDraw.Draw(im, "RGBA")
    fh = font(F_HEAD, p.get("head_size", 96))
    lines = p["head"]
    lh = fh.size + 14
    top = p.get("panel_y", 150)
    sub_f = font(F_SEMI, 42)
    ph = 60 + lh * len(lines) + (70 if p.get("sub") else 0) + 30
    if top == "bottom":
        top = H - ph - 50
    d.rounded_rectangle((50, top, W - 50, top + ph), 36, fill=CREAM + (p.get("panel_alpha", 236),))
    y = top + 40
    for ln in lines:
        centered(d, y, ln, fh, INK)
        y += lh
    if p.get("sub"):
        centered(d, y + 10, p["sub"], sub_f, TERRA)
    if p.get("device"):  # real app screen, large, so the product is clearly visible
        dev = phone(SHOP / p["device"], p.get("device_w", 440))
        x, y = p.get("device_xy", (W - dev.width - 50, H - dev.height - 60))
        shadow_paste(im, dev, (x, y), radius=40, blur=30, alpha=130)
    brand_mark(im)
    if p.get("badge"):
        d = ImageDraw.Draw(im)
        pill(d, 50, p.get("badge_y", H - 150), p["badge"], font(F_BOLD, 36), GREEN, WHITE)
    return im


def checklist(p):
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 900, W, H), fill=SAGE)
    fh = font(F_HEAD, 122)
    y = 130
    for ln in p["head"]:
        centered(d, y, ln, fh, INK)
        y += 136
    centered(d, y + 6, p["sub"], font(F_SEMI, 44), TERRA)
    y += 100
    fi = font(F_BOLD, 46)
    x0 = 150
    for item in p["items"]:
        d.ellipse((x0, y + 6, x0 + 50, y + 56), fill=GREEN)
        d.line((x0 + 13, y + 32, x0 + 23, y + 43, x0 + 39, y + 20), fill=WHITE, width=7, joint="curve")
        d.text((x0 + 76, y), item, font=fi, fill=INK)
        y += 84
    shots = p["screens"]
    pw = 300
    xs = [W // 2 - pw - 30, W // 2 + 30] if len(shots) == 2 else [W // 2 - pw // 2]
    for i, (s, x) in enumerate(zip(shots, xs)):
        ph = phone(SHOP / s, pw)
        shadow_paste(im, ph, (x, y - 20 + (40 if i else 0)), radius=40)
    brand_mark(im)
    if p.get("badge"):
        d = ImageDraw.Draw(im)
        f = font(F_BOLD, 34)
        tw = text_w(d, p["badge"], f) + 52
        pill(d, (W - tw) // 2, H - 110, p["badge"], f, GREEN, WHITE)
    return im


def tips(p):
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    fh = font(F_HEAD, p.get("head_size", 100))
    y = 120
    for ln in p["head"]:
        centered(d, y, ln, fh, INK)
        y += fh.size + 14
    if p.get("sub"):
        centered(d, y + 4, p["sub"], font(F_SEMI, 40), TERRA)
        y += 70
    y += 30
    cols = p.get("cols")
    if cols:  # side-by-side boxes (e.g. 50 / 30 / 20 or snowball / avalanche)
        n = len(cols)
        gap = 24
        bw = (W - 100 - gap * (n - 1)) // n
        bh = p.get("box_h", 470)
        for i, c in enumerate(cols):
            x = 50 + i * (bw + gap)
            d.rounded_rectangle((x, y, x + bw, y + bh), 30, fill=c["bg"])
            cy = y + 34
            fb = font(F_HEAD, c.get("big_size", 110))
            centered_x = lambda s, f, yy, col: d.text((x + (bw - text_w(d, s, f)) / 2, yy), s, font=f, fill=col)
            centered_x(c["big"], fb, cy, c.get("fg", INK))
            cy += fb.size + 30
            fl = font(F_BOLD, c.get("label_size", 50))
            centered_x(c["label"], fl, cy, c.get("fg", INK))
            cy += fl.size + 26
            fs = font(F_BODY, c.get("text_size", 34))
            for ln in c["text"]:
                for part in wrap_lines(d, ln, fs, bw - 40):
                    centered_x(part, fs, cy, c.get("fg", INK))
                    cy += fs.size + 10
        y += bh + 40
    steps = p.get("steps")
    side = p.get("side_screen")  # big phone on the right, steps in a narrower left column
    steps_y = y
    if steps:
        fn = font(F_HEAD, 52 if side else 58)
        ft = font(F_BOLD, 38 if side else 44)
        fd = font(F_BODY, 30 if side else 34)
        x0, cx = (40, 130) if side else (60, 180)
        dd = 80 if side else 90
        maxw = W - 440 - cx if side else W - cx - 40
        for i, (t, desc) in enumerate(steps, 1):
            d.ellipse((x0, y, x0 + dd, y + dd), fill=GREEN)
            s = str(i)
            d.text((x0 + dd / 2 - text_w(d, s, fn) / 2, y + 4), s, font=fn, fill=WHITE)
            ty = y
            for part in wrap_lines(d, t, ft, maxw):
                d.text((cx, ty), part, font=ft, fill=INK)
                ty += ft.size + 8
            for part in wrap_lines(d, desc, fd, maxw):
                d.text((cx, ty + 4), part, font=fd, fill=(95, 80, 70))
                ty += fd.size + 8
            y = max(y + dd, ty) + 34
        y += 10
    # product strip at the bottom
    strip_y = p.get("strip_y", 1130)
    d.rectangle((0, strip_y, W, H), fill=SAGE)
    if side:
        ph = phone(SHOP / p["screen"], 360)
        ph = ph.crop((0, 0, ph.width, min(ph.height, H - steps_y + 40)))
        shadow_paste(im, ph, (W - 360 - 40, steps_y), radius=40, blur=28, alpha=120)
    elif p.get("screen"):
        ph = phone(SHOP / p["screen"], 310)
        ph = ph.crop((0, 0, ph.width, min(ph.height, H - strip_y + 40)))
        shadow_paste(im, ph, (W - 360, strip_y - 60), radius=36)
    d = ImageDraw.Draw(im)
    fy = strip_y + 70
    for ln in p["foot"]:
        d.text((60, fy), ln, font=font(F_HEAD, 50), fill=INK)
        fy += 66
    pill(d, 60, fy + 24, p["badge"], font(F_BOLD, 32), GREEN, WHITE)
    brand_mark(im)
    return im


LAYOUTS = dict(full_bleed=full_bleed, checklist=checklist, tips=tips)

BP = 4629140857
BOARD_BP = "Budget Planner & Money Tips"
BP_PHOTOS = "digital/budget_app/listing/photos/"
BP_SCREENS = "digital/budget_app/listing/screens/"

PINS = {
    102: dict(listing=BP, layout="checklist",
              head=["Budget", "Planner App"], sub="for phone, tablet & computer",
              items=["Know what you can spend today", "Pay off debt with a clear plan",
                     "Savings goals with a date", "Works offline, no bank login"],
              screens=[BP_SCREENS + "phone_overview.png", BP_SCREENS + "phone_goals.png"],
              badge="One-time purchase · No subscription",
              title="Budget Planner App for Phone and Computer – Offline Budget Tracker, No Subscription",
              desc="A calm budget planner app for your phone, tablet and computer. See what you can safely spend today, track expenses with quick add, plan savings goals and pay off debt with a clear plan. One-time purchase, no subscription and no bank login: your numbers stay on your device. Monthly budget planner and expense tracker for 2027.",
              alt="Budget planner app checklist with two phone screens showing a monthly overview and savings goals",
              ai=False, ai_person=False),
    103: dict(listing=BP, layout="tips",
              head=["50/30/20", "Budget Rule"], sub="a simple way to split your income",
              cols=[dict(big="50", label="Needs", text=["rent, bills,", "groceries,", "insurance"], bg=GREEN, fg=WHITE),
                    dict(big="30", label="Wants", text=["eating out,", "hobbies,", "shopping"], bg=BLUSH),
                    dict(big="20", label="Savings", text=["emergency fund,", "goals,", "extra debt"], bg=SAGE)],
              box_h=520, strip_y=1080,
              foot=["Check your 50/30/20", "split in our app"],
              screen=BP_SCREENS + "phone_overview.png", badge="Budget Planner App",
              title="50/30/20 Budget Rule Explained – Simple Monthly Budget for Beginners",
              desc="The 50/30/20 budget rule in one picture: about 50% of your income for needs, 30% for wants and 20% for savings and extra debt payments. An easy way to start a monthly budget for 2027. Our Budget Planner app checks your 50/30/20 split for you on your phone or computer, no subscription. Save this budgeting tip for later.",
              alt="Infographic of the 50/30/20 budget rule: 50 percent needs, 30 percent wants, 20 percent savings, with a budget app on a phone",
              ai=False, ai_person=False),
    104: dict(listing=BP, layout="full_bleed", src=BP_PHOTOS + "01_laptop_overview.jpg", fx=0.485,
              head=["Budget Planner", "App for 2027"], sub="your month at a glance",
              panel_y="bottom", panel_alpha=255, badge_y=110,
              badge="No subscription · Works offline",
              title="Budget Planner App 2027 – Monthly Budget Tracker for Laptop and Phone",
              desc="Start 2027 with a budget planner app that shows your month at a glance: money left, a safe amount to spend per day, spending charts and smart insights. Works on laptop, tablet and phone, also offline. One-time purchase, no subscription, no bank login. A calm way to track expenses and plan your monthly budget.",
              alt="Budget planner app open on a laptop on a wooden desk with a monthly overview and spending chart",
              ai=True, ai_person=False),
    105: dict(listing=BP, layout="tips",
              head=["Debt Snowball", "vs Avalanche"], sub="two ways to pay off debt", head_size=104,
              cols=[dict(big="Snowball", big_size=64, label="Smallest first", label_size=40,
                         text=["Pay the smallest", "balance first.", "Quick wins keep", "you motivated."], bg=SAGE),
                    dict(big="Avalanche", big_size=64, label="Highest rate first", label_size=40,
                         text=["Pay the highest", "interest first.", "You pay less", "interest overall."], bg=BLUSH)],
              box_h=470, strip_y=1080,
              foot=["See your debt-free", "date in our app"],
              screen=BP_SCREENS + "phone_debts.png", badge="Budget Planner App",
              title="Debt Snowball vs Debt Avalanche – Which Debt Payoff Method Is Right for You",
              desc="Debt snowball or debt avalanche? Snowball pays the smallest balance first for quick wins, avalanche pays the highest interest rate first so you pay less interest. Our Budget Planner app builds either debt payoff plan, shows your debt-free date and reminds you before every due date. Save this debt payoff tip for your 2027 money goals.",
              alt="Comparison of the debt snowball and debt avalanche methods with a debt payoff screen on a phone",
              ai=False, ai_person=False),
    106: dict(listing=BP, layout="full_bleed", src=BP_PHOTOS + "04_sofa_tablet.jpg", fx=1.0,
              head=["Budget Planner", "That Feels Calm"], sub="know what you can spend today",
              panel_y="bottom", panel_alpha=255, badge_y=110, head_size=92,
              badge="Phone · Tablet · Computer",
              title="Calm Budget Planner App – Know What You Can Spend Today, No Subscription",
              desc="A budget planner that feels calm instead of stressful. Open the app and see what you can safely spend today, how your savings goals grow and when your debt will be paid off. Works on phone, tablet and computer, offline and private, with no bank login and no subscription. A gentle budget tracker for 2027.",
              alt="Smiling woman relaxing on a sofa by the window, budget planner app with a monthly overview open on a tablet on the side table",
              ai=True, ai_person=True),
    107: dict(listing=BP, layout="tips",
              head=["New Year", "Budget Reset"], sub="4 simple steps for January", head_size=110,
              steps=[("List your income", "every paycheck and side income"),
                     ("Set monthly budgets", "a limit for each category"),
                     ("Pick one debt to beat", "snowball or avalanche"),
                     ("Give savings a date", "a goal and a monthly amount")],
              strip_y=1160, side_screen=True,
              foot=["Do all 4 in our", "Budget Planner app"],
              screen=BP_SCREENS + "phone_overview.png", badge="No subscription · Works offline",
              title="New Year Budget Reset – 4 Simple Steps to Start Your 2027 Budget",
              desc="A new year budget reset in 4 simple steps: list your income, set monthly budgets by category, pick one debt to pay off first and give your savings goal a date. Easy budgeting for beginners for January 2027. Our Budget Planner app does all four on your phone or computer, no subscription and no bank login.",
              alt="Four-step new year budget reset checklist with a monthly overview screen on a phone",
              ai=False, ai_person=False),
}


def build(num):
    p = PINS[num]
    im = LAYOUTS[p["layout"]](p)
    out = OUT / f"{num}_{p['listing']}.jpg"
    im.save(out, quality=92)
    return out


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or sorted(PINS)
    files = [build(n) for n in nums]
    batch = []
    for n in nums:
        p = PINS[n]
        batch.append(dict(num=n, listing=p["listing"], board=BOARD_BP if p["listing"] == BP else p.get("board"), file=f"pins/{n}_{p['listing']}.jpg", title=p["title"],
                          description=p["desc"], alt=p["alt"], ai=p["ai"], ai_person=p["ai_person"],
                          link=f"https://tetavitaartpress.etsy.com/listing/{p['listing']}"))
        assert len(p["title"]) <= 100, (n, len(p["title"]))
        assert len(p["desc"]) <= 500, (n, len(p["desc"]))
    (HERE / "v2_batch.json").write_text(json.dumps(batch, indent=1, ensure_ascii=False), encoding="utf-8")
    # preview: full size row + thumbnail row (236 px wide, as in the Pinterest feed)
    ims = [Image.open(f) for f in files]
    tw = 236
    big = 400
    sheet = Image.new("RGB", (len(ims) * (big + 20) + 20, 600 + 20 + round(tw * 1.5) + 40), (230, 226, 220))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((big, 600), Image.LANCZOS), (20 + i * (big + 20), 20))
        sheet.paste(im.resize((tw, round(tw * 1.5)), Image.LANCZOS), (20 + i * (big + 20), 640))
    sheet.save(HERE / "preview_budget_v2.jpg", quality=88)
    print("ok", [f.name for f in files])

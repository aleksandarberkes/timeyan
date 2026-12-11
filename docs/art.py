"""Pixel-art concept images for the TIMEYAN design document.

Everything is drawn at native low resolution (like the real game would be),
then scaled up with nearest-neighbour so it stays crisp in the PDF.

Run:  .venv/bin/python art.py      (needs Pillow)
Out:  img/*.png
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
OUT = ROOT / "img"
OUT.mkdir(exist_ok=True)
FONT = ImageFont.truetype(str(ROOT / "fonts/Silkscreen-Regular.ttf"), 8)
FONTB = ImageFont.truetype(str(ROOT / "fonts/Silkscreen-Bold.ttf"), 8)
FONTB16 = ImageFont.truetype(str(ROOT / "fonts/Silkscreen-Bold.ttf"), 16)

# ---------------------------------------------------------------- palette
P = dict(
    ink="#111c1b", ink2="#1a2a29", night="#172524", plum="#263c3c", plum2="#30494a",
    wood0="#3b2219", wood1="#5a3424", wood2="#7a4a31", wood3="#a0663f", wood4="#c98a55",
    floor0="#3e271f", floor1="#5a3a2b", floor2="#654231", floor3="#704a36",
    amber="#f2b84b", amber2="#ffd98a", amberd="#b9792a", cream="#f6e7c8", creams="#d8c39b",
    white="#fff7e8", paper="#f3e6c9", papers="#d9c7a3",
    pink="#ff4f8b", pink2="#ffa3c4", pinkd="#8e1f4c",
    teal="#3fd0c0", teal2="#b5f5ec", teald="#1d6f6a",
    green0="#24432d", green1="#3c7148", green2="#67a65a", chalk="#22302a",
    red="#e0443e", red2="#ff7a6b", redd="#8f2424", orange="#f08a3c", yellow="#f5d04a",
    blue="#4f8fd8", blue2="#a8d4ff", navy="#232c4a", navy2="#34436d",
    grey0="#2e3a39", grey1="#5a6866", grey2="#98a5a1", grey3="#d3dbd8",
    steel0="#4c5561", steel1="#7f8b98", steel2="#b9c4ce", steel3="#e2e8ee",
    bread="#e2a95e", breadd="#b9773a", lettuce="#7cc14f", patty="#6a3a24", tomato="#e5503e",
    beer="#f0a92e", beerd="#c47a1c", coffee="#5a3320", glass="#cfe9f5",
)


def col(c):
    if isinstance(c, tuple):
        return c
    h = P.get(c, c).lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def shade(c, f):
    r, g, b, a = col(c)
    return (max(0, min(255, int(r * f))), max(0, min(255, int(g * f))), max(0, min(255, int(b * f))), a)


class Cv:
    def __init__(s, w, h, bg=None):
        s.w, s.h = w, h
        s.im = Image.new("RGBA", (w, h), col(bg) if bg else (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
        s.d.fontmode = "1"

    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h:
            s.im.putpixel((x, y), col(c) if c else (0, 0, 0, 0))

    def rect(s, x, y, w, h, c):
        if w > 0 and h > 0:
            s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=col(c))

    def box(s, x, y, w, h, c):
        s.d.rectangle([x, y, x + w - 1, y + h - 1], outline=col(c))

    def rbox(s, x, y, w, h, fill, line="ink"):
        """Rounded (1px corner cut) box with outline."""
        s.rect(x + 1, y, w - 2, h, line)
        s.rect(x, y + 1, w, h - 2, line)
        s.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def text(s, x, y, t, c, bold=False, big=False, shadow=None):
        f = FONTB16 if big else (FONTB if bold else FONT)
        y -= 8 if big else 4  # y is the top of the capital letters
        if shadow:
            s.d.text((x + 1, y + 1), t, font=f, fill=col(shadow))
        s.d.text((x, y), t, font=f, fill=col(c))
        return int(f.getlength(t))

    def ctext(s, cx, y, t, c, bold=False, big=False, shadow=None):
        return s.text(cx - tw(t, bold, big) // 2, y, t, c, bold, big, shadow)

    def paste(s, other, x, y):
        layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        layer.paste(other.im if isinstance(other, Cv) else other, (x, y))
        s.im.alpha_composite(layer)

    def tint(s, c, a, box=None):
        layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x0, y0, x1, y1 = box or (0, 0, s.w, s.h)
        r, g, b, _ = col(c)
        d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=(r, g, b, a))
        s.im.alpha_composite(layer)

    def glow(s, cx, cy, rx, ry, c, alphas=(14, 14, 16)):
        """Banded radial light (pixel-art style), outer band first."""
        r, g, b, _ = col(c)
        for i, a in enumerate(alphas):
            f = 1 - i / len(alphas)
            layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
            ImageDraw.Draw(layer).ellipse(
                [cx - rx * f, cy - ry * f, cx + rx * f, cy + ry * f], fill=(r, g, b, a))
            s.im.alpha_composite(layer)

    def save(s, name, scale):
        s.im.resize((s.w * scale, s.h * scale), Image.NEAREST).save(OUT / f"{name}.png", optimize=True)


def tw(t, bold=False, big=False):
    return int((FONTB16 if big else (FONTB if bold else FONT)).getlength(t))


def outline(cv, c="ink"):
    src = cv.im.load()
    w, h = cv.im.size
    pts = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        pts.append((x, y))
                        break
    for p in pts:
        src[p] = col(c)
    return cv


def grid(rows, pal):
    """Sprite from text rows; '.' is transparent."""
    w = max(len(r) for r in rows)
    cv = Cv(w, len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                cv.px(x, y, pal[ch])
    return cv


def flip(cv):
    out = Cv(cv.w, cv.h)
    out.im = cv.im.transpose(Image.FLIP_LEFT_RIGHT)
    out.d = ImageDraw.Draw(out.im)
    return out


# ---------------------------------------------------------------- items (12x12)
IPAL = dict(k=P["ink"], w=P["white"], W=P["grey3"], g=P["glass"], b=P["blue2"], B=P["blue"],
            r=P["red"], R=P["redd"], y=P["yellow"], Y=P["amber"], o=P["bread"], O=P["breadd"],
            l=P["lettuce"], p=P["patty"], t=P["tomato"], a=P["beer"], A=P["beerd"],
            c=P["coffee"], n=P["wood3"], s=P["steel2"], f=P["white"], m=P["cream"], M=P["creams"])

ITEMS = {
    "water": [
        "............",
        "..kkkkkkkk..",
        "..kgggggwk..",
        "..kgbbbbbk..",
        "..kbwbbbBk..",
        "..kbwbbbBk..",
        "..kbwbbbBk..",
        "...kbbbBk...",
        "...kbbbBk...",
        "...kBBBBk...",
        "...kkkkkk...",
        "............",
    ],
    "soda": [
        "........kk..",
        ".......kwk..",
        "......kwk...",
        "..kkkkkwkk..",
        "..kWWWWWWk..",
        "..kkkkkkkk..",
        "...krwrrk...",
        "...krwrRk...",
        "...krrrRk...",
        "...kwwwRk...",
        "...krrrRk...",
        "....kkkk....",
    ],
    "coffee": [
        "...w..w.....",
        "....w..w....",
        "...w..w.....",
        ".kkkkkkkk...",
        ".kwccccwkkk.",
        ".kwwwwwwk.k.",
        ".kwwwwwwk.k.",
        ".kwwwwwwkkk.",
        ".kWwwwwWk...",
        "..kWWWWk....",
        "...kkkk.....",
        "............",
    ],
    "beer": [
        "..kkkkkk....",
        ".kffffffk...",
        "kfffffffk...",
        ".kffffffkkk.",
        ".kaaawaak.k.",
        ".kaaawaak.k.",
        ".kaaawaak.k.",
        ".kaaaaaakkk.",
        ".kAaaaaak...",
        ".kAAAAAAk...",
        ".kkkkkkkk...",
        "............",
    ],
    "fries": [
        "..kk.kk.kk..",
        "..kyk.ykyk..",
        "..kyykyykyk.",
        "..kykykyyk..",
        ".kkkkkkkkkk.",
        ".krrrrrrrRk.",
        ".krwrwwrrRk.",
        "..krrrrrRk..",
        "..krwwrrRk..",
        "..krrrrrRk..",
        "...kkkkkk...",
        "............",
    ],
    "sandwich": [
        "............",
        "............",
        "...kkkkkk...",
        "..koooooOk..",
        ".kooooooooOk",
        ".klllllllllk",
        ".kttktttkttk",
        ".kyyyyyyyyyk",
        ".kmmmmmmmmMk",
        ".kooooooooOk",
        "..kkkkkkkkk.",
        "............",
    ],
    "burger": [
        "............",
        "...kkkkkk...",
        "..koowoooOk.",
        ".koooooowoOk",
        ".kowooooooOk",
        ".klllllllllk",
        ".kyyyyyyyyyk",
        ".kpppppppppk",
        ".kppppppppPk".replace("P", "p"),
        ".kOOOOOOOOOk",
        "..kkkkkkkkk.",
        "............",
    ],
}
ITEM_NAMES = dict(water="WATER", soda="SODA", coffee="COFFEE", beer="BEER",
                  fries="FRIES", sandwich="SANDW.", burger="BURGER")


def item(name):
    return grid(ITEMS[name], IPAL)


# tiny 7x7 icons for HUD / emotes
EPAL = dict(k=P["ink"], r=P["red"], y=P["amber"], Y=P["yellow"], w=P["white"], g=P["green2"],
            t=P["teal"], c=P["cream"], b=P["blue"], p=P["pink"])
ICONS = {
    "dots": [".......", ".......", ".......", ".k.k.k.", ".......", ".......", "......."],
    "note": ["...kkk.", "...k.k.", "...k.k.", "...k.k.", ".kkk.k.", "kkkk...", ".kk...."],
    "clock": [".kkkkk.", "k..k..k", "k..k..k", "k..kkkk", "k.....k", "k.....k", ".kkkkk."],
    "vein": ["..r.r..", ".rr.rr.", ".......", ".......", ".rr.rr.", "..r.r..", "......."],
    "bang": [".rr.rr.", ".rr.rr.", ".rr.rr.", ".rr.rr.", ".......", ".rr.rr.", "......."],
    "heart": [".......", ".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."],
    "coin": ["..YYY..", ".YkkkY.", "YkYYYYY", "YYkkkYY", "YYYYYkY", ".YkkkY.", "..YYY.."],
    "door": ["kkkk...", "k..k...", "k..k.k.", "k..kkkk", "k..k.k.", "k..k...", "kkkk..."],
    "person": ["..kk...", ".kkkk..", "..kk...", ".kkkk..", "kkkkkk.", ".kkkk..", ".k..k.."],
    "fork": ["k.k.k..", "k.k.k..", "kkkkk..", ".kkk...", "..k....", "..k....", "..k...."],
    "cup": ["kkkkk..", "k...kk.", "k...k.k", "k...kk.", "k...k..", ".kkk...", "......."],
    "clockw": [".wwwww.", "w..w..w", "w..w..w", "w..wwww", "w.....w", "w.....w", ".wwwww."],
}


def icon(name, recolor=None):
    pal = dict(EPAL)
    if recolor:
        pal.update(recolor)
    return grid(ICONS[name], pal)


def emote(name, border="ink"):
    """11x13 thought bubble with 7x7 icon and a small tail."""
    cv = Cv(11, 13)
    cv.rbox(0, 0, 11, 11, "white", border)
    cv.px(3, 11, border)
    cv.px(2, 12, border)
    cv.px(3, 10, "white")
    cv.px(4, 10, "white")
    cv.px(4, 11, border)
    cv.paste(icon(name), 2, 2)
    return cv


# ---------------------------------------------------------------- people
PEOPLE = {
    "server": dict(skin="#f1c49c", skin_s="#d39d76", hair="#8a3b22", hair_s="#5e2614", style="bun",
                   top="#2d2636", top_s="#1f1a27", sleeve="white", sleeve_s="#d8cdbb",
                   pants="#2a2230", shoes="#1b1220", apron=True, bowtie=True),
    "student": dict(skin="#c98f5f", skin_s="#a87047", hair="#2b1d1a", hair_s="#1b1210", style="short",
                    top="#36a58f", top_s="#257a69", pants="#3b5a8a", shoes="#e8e0d0",
                    hat="beanie", hat_c="#e8b23c", hat_s="#b98522", hood=True),
    "regular": dict(skin="#f1c49c", skin_s="#d39d76", hair="#7a5a3c", hair_s="#5a3f28", style="short",
                    top="#b83a2e", top_s="#7e2219", pants="#5a4632", shoes="#3b2a20",
                    hat="cap", hat_c="#3e6a48", hat_s="#2a4a32", beard=True, flannel=True),
    "business": dict(skin="#9a6440", skin_s="#7a4a2e", hair="#18110f", hair_s="#0e0908", style="slick",
                     top="#34436d", top_s="#232c4a", pants="#232c4a", shoes="#140e12",
                     tie=True, watch=True),
    "quiet": dict(skin="#f6d6bb", skin_s="#e0b08f", hair="#c9a45e", hair_s="#a07c3c", style="long",
                  top="#8a78b0", top_s="#655487", pants="#45465a", shoes="#2b2633",
                  glasses=True, stripes=True),
    "party": dict(skin="#d9a172", skin_s="#b77d50", hair="#d0573a", hair_s="#9a3a22", style="curly",
                  top="#e85a9e", top_s="#b23a74", pants="#2e3a6a", shoes="#f5d04a",
                  hat="party", hat_c="#3fd0c0", hat_s="#f5d04a"),
}


def mini(kind):
    if kind == "beer":
        return grid(["kkkkk.", "kfffk.", "kaaakk", "kaaak.", "kAAAk.", "kkkkk."],
                    dict(k=P["ink"], f=P["white"], a=P["beer"], A=P["beerd"]))
    if kind == "plate":
        return grid(["..kkkk..", ".kooook.", ".kllllk.", ".kppppk.", "kwwwwwwk", ".kkkkkk."],
                    dict(k=P["ink"], o=P["bread"], l=P["lettuce"], p=P["patty"], w=P["white"]))
    if kind == "coffee":
        return grid(["kkkkk.", "kccck.", "kwwwkk", "kwwwk.", "kWWWk.", "kkkkk."],
                    dict(k=P["ink"], c=P["coffee"], w=P["white"], W=P["grey3"]))


def person(sp, view="down", frame=0, seated=False, carry=None, mood=None):
    cv = Cv(18, 28)
    ox, oy = 1, 5

    def r(x, y, w, h, c):
        cv.rect(ox + x, oy + y, w, h, c)

    def p(x, y, c):
        cv.px(ox + x, oy + y, c)

    sk, sks = sp["skin"], sp["skin_s"]
    hr, hrs = sp["hair"], sp["hair_s"]
    tp, tps = sp["top"], sp["top_s"]
    sl, sls = sp.get("sleeve", tp), sp.get("sleeve_s", tps)
    pn, pns, sh = sp["pants"], shade(sp["pants"], 0.75), sp["shoes"]

    # ---- legs
    if not seated:
        if view in ("down", "up"):
            l = [0, 0]
            if frame == 1:
                l = [-1, 0]
            elif frame == 2:
                l = [0, -1]
            r(4, 16, 8, 1, pn)
            r(5, 17, 2, 2 + l[0], pn)
            r(5, 19 + l[0], 2, 1, sh)
            r(9, 17, 2, 2 + l[1], pn)
            r(9, 19 + l[1], 2, 1, sh)
            r(7, 16, 2, 1, pns)
        else:
            r(6, 16, 4, 1, pn)
            if frame == 0:
                r(6, 17, 2, 2, pns); r(8, 17, 2, 2, pn)
                r(6, 19, 2, 1, sh); r(8, 19, 3, 1, sh)
            else:
                a, b = (5, 9) if frame == 1 else (6, 8)
                r(a, 17, 2, 2, pns); r(b, 17, 2, 2, pn)
                r(a, 19, 2, 1, sh); r(b, 19, 3, 1, sh)

    # ---- torso + arms
    if view in ("down", "up"):
        r(4, 10, 8, 6, tp)
        r(11, 10, 1, 6, tps)
        if sp.get("flannel"):
            for yy in range(10, 16):
                for xx in range(4, 12):
                    if xx % 3 == 1 or yy % 3 == 2:
                        p(xx, yy, tps)
        if sp.get("stripes"):
            r(4, 12, 8, 1, tps); r(4, 14, 8, 1, tps)
        if carry:
            r(3, 10, 1, 3, sl); r(12, 10, 1, 3, sls)
            p(3, 13, sl); p(12, 13, sls)
        else:
            sw = (1 if frame == 1 else 0, 1 if frame == 2 else 0)
            r(3, 10, 1, 5 - sw[0], sl); p(3, 15 - sw[0], sk)
            r(12, 10, 1, 5 - sw[1], sls); p(12, 15 - sw[1], sks)
            if sp.get("stripes"):
                p(3, 12, tps); p(12, 12, tps)
            if sp.get("watch"):
                p(3, 14 - sw[0], "yellow")
    else:  # side, facing right
        r(6, 10, 5, 6, tp)
        r(6, 10, 1, 6, tps)
        if sp.get("apron"):
            r(10, 12, 1, 6, "cream")
        if carry:
            r(9, 11, 3, 2, sl); p(12, 11, sk)
        else:
            sw = {0: 0, 1: -1, 2: 1}[frame]
            r(8, 10, 2, 4, sls); p(8 + max(0, sw), 14, sk)

    # ---- head
    if view == "down":
        r(4, 2, 8, 8, sk)
        r(5, 9, 6, 1, sks)
        p(4, 9, None); p(11, 9, None)
        if mood == "happy":
            p(6, 6, "ink"); p(9, 6, "ink"); p(5, 7, "ink"); p(7, 7, "ink"); p(8, 7, "ink"); p(10, 7, "ink")
            p(6, 7, sk); p(9, 7, sk)
            p(5, 8, "#e8907a"); p(10, 8, "#e8907a")
        elif mood == "angry":
            r(6, 6, 1, 2, "ink"); r(9, 6, 1, 2, "ink"); p(5, 5, "ink"); p(10, 5, "ink")
            r(7, 8, 2, 1, shade(sks, 0.7))
        else:
            r(6, 6, 1, 2, "ink"); r(9, 6, 1, 2, "ink")
        # hair
        st = sp["style"]
        r(5, 1, 6, 1, hr); r(4, 2, 8, 2, hr)
        p(4, 4, hr); p(11, 4, hr)
        r(6, 3, 3, 1, hrs)
        if st == "slick":
            r(4, 2, 8, 1, hrs); p(9, 2, hr); p(10, 3, hr)
        if st == "long":
            r(3, 3, 1, 9, hr); r(12, 3, 1, 9, hr); r(4, 4, 1, 6, hr); r(11, 4, 1, 6, hrs)
        if st == "bun":
            r(6, -1, 4, 2, hr); r(7, -1, 2, 1, hrs)
        if st == "curly":
            r(3, 1, 10, 3, hr); r(4, 0, 8, 1, hr); p(3, 4, hr); p(12, 4, hr); p(3, 5, hr); p(12, 5, hr)
            for xx in (4, 7, 10):
                p(xx, 1, hrs)
        if sp.get("beard"):
            r(4, 8, 8, 2, hr); r(4, 6, 1, 2, hr); r(11, 6, 1, 2, hr); r(6, 8, 4, 1, hrs)
            p(4, 9, None); p(11, 9, None)
        if sp.get("glasses"):
            r(5, 6, 6, 1, "ink"); p(6, 6, "#cdeeff"); p(9, 6, "#cdeeff"); r(6, 7, 1, 1, "ink"); r(9, 7, 1, 1, "ink")
    elif view == "up":
        r(4, 2, 8, 8, hr)
        r(5, 1, 6, 1, hr)
        r(5, 9, 6, 1, hrs)
        r(5, 3, 2, 1, shade(hr, 1.25))
        if sp["style"] == "bun":
            r(6, -1, 4, 2, hr)
        if sp["style"] == "long":
            r(3, 3, 1, 9, hr); r(12, 3, 1, 9, hr); r(4, 10, 8, 2, hr)
        if sp["style"] == "curly":
            r(3, 1, 10, 7, hr)
    else:  # side
        r(5, 2, 7, 8, sk)
        r(6, 9, 5, 1, sks)
        p(12, 6, sk)
        r(10, 6, 1, 2, "ink")
        r(5, 1, 6, 1, hr); r(5, 2, 7, 2, hr); r(5, 4, 3, 4, hr); r(5, 8, 2, 1, hrs)
        if sp["style"] == "bun":
            r(3, 1, 2, 3, hr)

    # ---- hats
    hat = sp.get("hat")
    if hat and view != "side":
        hc, hs = sp["hat_c"], sp["hat_s"]
        if hat == "beanie":
            r(4, 0, 8, 3, hc); r(5, -1, 6, 1, hc); r(4, 3, 8, 1, hs); r(7, -2, 2, 1, hs)
        elif hat == "cap":
            r(4, 0, 8, 3, hc); r(5, -1, 6, 1, hc)
            if view == "down":
                r(3, 3, 10, 1, hs)
        elif hat == "party":
            for i, (x0, w) in enumerate([(7, 2), (7, 2), (6, 4), (6, 4), (5, 6), (5, 6)]):
                r(x0, -4 + i, w, 1, hc if i % 2 == 0 else hs)
            r(7, -5, 2, 1, "pink")

    # ---- outfit details (front)
    if view == "down":
        if sp.get("hood"):
            r(4, 10, 8, 1, tps); p(6, 11, "white"); p(6, 12, "white"); p(9, 11, "white"); p(9, 12, "white")
            r(5, 14, 6, 1, tps)
        if sp.get("tie"):
            p(6, 10, "white"); p(9, 10, "white"); r(7, 10, 2, 1, "redd"); r(7, 11, 2, 4, "red")
            p(8, 14, "redd")
        if sp.get("apron"):
            r(7, 10, 2, 2, "white")
            if sp.get("bowtie"):
                p(6, 10, "red"); p(9, 10, "red"); r(7, 10, 2, 1, "redd")
            r(5, 12, 6, 2, "cream")
            r(4, 14, 8, 1, "creams")
            if not seated:
                r(4, 15, 8, 3, "cream"); r(11, 15, 1, 3, "creams"); r(6, 16, 2, 1, "creams")
            else:
                r(4, 15, 8, 1, "cream")
    if view == "up" and sp.get("apron"):
        p(5, 11, "cream"); p(10, 11, "cream"); p(6, 12, "cream"); p(9, 12, "cream"); r(7, 13, 2, 1, "cream")
        r(4, 14, 8, 1, "creams")

    if seated:
        cv.rect(0, oy + 16, cv.w, cv.h, (0, 0, 0, 0))
        cv.im.paste((0, 0, 0, 0), (0, oy + 16, cv.w, cv.h))

    outline(cv)
    if carry:
        m = mini(carry)
        if view == "side":
            cv.paste(m, 12, oy + 7)
        else:
            cv.paste(m, (cv.w - m.w) // 2, oy + 9)
    return cv


def person_at(scene, pv, cx, feet_y):
    """Paste a person sprite so its feet line sits on feet_y."""
    scene.paste(pv, cx - pv.w // 2, feet_y - 25)


# ---------------------------------------------------------------- props
def bottle(cv, x, y, c, h=9):
    cv.rect(x + 1, y, 1, 3, shade(c, 0.8))
    cv.rect(x, y + 3, 3, h - 3, c)
    cv.px(x, y + 4, shade(c, 1.4))
    cv.rect(x, y + h - 3, 3, 1, "cream")


def shelf_with_bottles(cv, x, y, w, seed=1):
    rnd = random.Random(seed)
    cols = ["#3f8a52", "#c27a2a", "#3fb8b0", "#b83a3a", "#cfd8e0", "#7a4ab0", "#e0b040", "#5a3020"]
    xx = x + 2
    while xx < x + w - 4:
        h = rnd.choice([8, 9, 10, 11])
        bottle(cv, xx, y - h, rnd.choice(cols), h)
        xx += rnd.choice([4, 5, 5, 6])
    cv.rect(x, y, w, 2, "wood3")
    cv.rect(x, y + 2, w, 1, "wood0")


def lamp(cv, x, y_cord_end, cord_from=0):
    cv.rect(x, cord_from, 1, y_cord_end - cord_from, "ink")
    cv.rect(x - 4, y_cord_end, 9, 3, "amberd")
    cv.rect(x - 5, y_cord_end + 3, 11, 2, "amberd")
    cv.rect(x - 3, y_cord_end, 7, 1, "amber")
    cv.rect(x - 2, y_cord_end + 5, 5, 1, "amber2")


def plank_floor(cv, x0, y0, x1, y1, seed=3):
    rnd = random.Random(seed)
    y = y0
    row = 0
    while y < y1:
        hgt = 6
        x = x0 - rnd.randint(0, 30)
        while x < x1:
            ln = rnd.randint(26, 48)
            c = rnd.choice(["floor1", "floor2", "floor2", "floor3"])
            cv.rect(max(x, x0), y, min(ln, x1 - max(x, x0)), hgt, c)
            cv.rect(max(x, x0), y, min(ln, x1 - max(x, x0)), 1, shade(P[c], 1.08))
            if x + ln < x1:
                cv.rect(x + ln - 1, y, 1, hgt, "floor0")
            x += ln
        cv.rect(x0, y + hgt - 1, x1 - x0, 1, "floor0")
        y += hgt
        row += 1


def wallpaper(cv, x0, y0, x1, y1):
    cv.rect(x0, y0, x1 - x0, y1 - y0, "plum")
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x // 2) % 6 == 0:
                cv.px(x, y, "plum2")
            if (x + 3) % 12 == 0 and (y - y0) % 8 == 4:
                cv.px(x, y, "#6a4060")


def wainscot(cv, x0, y0, x1, y1):
    cv.rect(x0, y0, x1 - x0, y1 - y0, "wood1")
    cv.rect(x0, y0, x1 - x0, 2, "wood3")
    cv.rect(x0, y0 + 2, x1 - x0, 1, "wood0")
    for x in range(x0 + 4, x1, 16):
        cv.box(x, y0 + 5, 12, y1 - y0 - 8, "wood0")
        cv.rect(x + 1, y0 + 6, 10, 1, "wood2")
    cv.rect(x0, y1 - 2, x1 - x0, 2, "wood0")


def table(cv, cx, top_y, num=None, w=30, h=13):
    x0 = cx - w // 2
    # shadow
    cv.d.ellipse([x0 + 2, top_y + h + 1, x0 + w - 3, top_y + h + 7], fill=(20, 10, 15, 110))
    # legs
    cv.rect(x0 + 4, top_y + h + 3, 2, 4, "wood0")
    cv.rect(x0 + w - 6, top_y + h + 3, 2, 4, "wood0")
    # front face
    cv.rbox(x0, top_y + 2, w, h + 3, "wood1")
    cv.rect(x0 + 1, top_y + h + 2, w - 2, 1, "wood0")
    # top surface
    cv.rbox(x0, top_y, w, h, "wood3")
    cv.rect(x0 + 2, top_y + 1, w - 4, 1, "wood4")
    cv.rect(x0 + 1, top_y + h - 2, w - 2, 1, "wood2")
    if num is not None:
        # little tent card with the table number
        tx, ty = x0 + w - 9, top_y + 1
        cv.rbox(tx, ty, 7, 9, "paper")
        cv.text(tx + 1, ty + 2, str(num), "ink")


def chair_back(cv, cx, y):
    """Chair seen from the front: backrest behind a seated customer."""
    cv.rect(cx - 6, y, 12, 2, "ink")
    cv.rect(cx - 6, y + 1, 1, 14, "ink"); cv.rect(cx + 5, y + 1, 1, 14, "ink")
    cv.rect(cx - 5, y + 1, 10, 1, "wood3")
    cv.rect(cx - 5, y + 2, 1, 13, "wood2"); cv.rect(cx + 4, y + 2, 1, 13, "wood2")


def chair_front(cv, cx, y):
    """Empty chair on the near side of a table (seat + backrest toward viewer)."""
    cv.rbox(cx - 6, y, 12, 7, "wood2")
    cv.rect(cx - 5, y + 1, 10, 1, "wood3")
    cv.rbox(cx - 6, y + 6, 12, 4, "wood1")
    cv.rect(cx - 5, y + 10, 1, 3, "wood0"); cv.rect(cx + 4, y + 10, 1, 3, "wood0")


def plant(cv, x, y):
    pot = grid(["..kkkkkk..", ".kOOOOOOk.", ".koooooOk.", "..koooOk..", "..kkkkkk.."],
               dict(k=P["ink"], o="#b8603a", O="#d9804f"))
    leaves = Cv(16, 14)
    rnd = random.Random(x * 7 + y)
    for i in range(26):
        lx, ly = rnd.randint(2, 13), rnd.randint(1, 12)
        leaves.rect(lx, ly, 2, 2, rnd.choice(["green1", "green2", "green1"]))
    leaves.rect(6, 6, 4, 8, "green1")
    outline(leaves)
    cv.paste(leaves, x - 8, y - 18)
    cv.paste(pot, x - 5, y - 5)


def register(cv, x, y):
    reg = Cv(22, 18)
    reg.rect(1, 6, 20, 10, "grey1")
    reg.rect(1, 6, 20, 1, "grey2")
    reg.rect(3, 8, 3, 2, "grey3"); reg.rect(7, 8, 3, 2, "grey3"); reg.rect(11, 8, 3, 2, "grey3")
    reg.rect(3, 11, 3, 2, "grey3"); reg.rect(7, 11, 3, 2, "grey3"); reg.rect(11, 11, 3, 2, "red")
    reg.rect(15, 8, 4, 5, "grey0")
    reg.rect(5, 0, 12, 6, "grey0")
    reg.rect(6, 1, 10, 4, "#2a7a5a")
    reg.rect(7, 2, 5, 1, "#8ff0b0")
    reg.rect(1, 15, 20, 2, "grey0")
    outline(reg)
    cv.paste(reg, x, y)


def bell(cv, x, y):
    b = grid(["...k...", "..kYk..", ".kYYyk.", ".kYYYk.", "kkkkkkk"],
             dict(k=P["ink"], Y=P["amber"], y=P["amber2"]))
    cv.paste(b, x, y)


def sign(cv, x, y, label, icon_name, fg="amber"):
    w = tw(label) + 14
    cv.rbox(x, y, w, 11, "ink2", "ink")
    cv.box(x + 1, y + 1, w - 2, 9, "wood2")
    cv.paste(icon(icon_name, {"k": P[fg]}), x + 3, y + 2)
    cv.text(x + 11, y + 3, label, fg)
    return w


def speech(cv, x, y, lines, tail_x, border="ink"):
    w = max(tw(l) for l in lines) + 10
    h = 9 * len(lines) + 4
    cv.rbox(x, y, w, h, "white", border)
    cv.rbox(x + 1, y + 1, w - 2, h - 2, "white", "white")
    for i, l in enumerate(lines):
        cv.text(x + 5, y + 4 + i * 9, l, "ink")
    # tail
    for i in range(4):
        cv.rect(tail_x - 3 + i, y + h - 1 + i, max(1, 6 - 2 * i), 1, "white")
        cv.px(tail_x - 4 + i, y + h - 1 + i, border)
        cv.px(tail_x + 3 - i, y + h - 1 + i, border)
    return w, h


def panel(cv, x, y, w, h, fill="ink2", line="amber"):
    cv.rect(x + 2, y + 2, w, h, (10, 5, 10, 140))
    cv.rbox(x, y, w, h, fill, "ink")
    cv.box(x + 1, y + 1, w - 2, h - 2, line)
    cv.box(x + 2, y + 2, w - 4, h - 4, shade(P[line], 0.5))


def keycap(cv, x, y, label, c="cream"):
    w = tw(label) + 5
    cv.rbox(x, y, w, 10, "ink2", c)
    cv.rect(x + 1, y + 8, w - 2, 1, shade(P[c] if c in P else c, 0.6))
    cv.text(x + 3, y + 2, label, c)
    return w


# ---------------------------------------------------------------- scenes
def gameplay(hud=True, bubble=True):
    W, H = 384, 216
    cv = Cv(W, H, "night")
    # back wall
    cv.rect(0, 16, W, 4, "ink2")
    wallpaper(cv, 0, 20, W, 44)
    wainscot(cv, 0, 44, W, 58)
    plank_floor(cv, 6, 58, W - 6, 210)
    # side & bottom walls (top-down thickness)
    cv.rect(0, 16, 6, H - 16, "ink2"); cv.rect(5, 20, 1, H - 26, "ink")
    cv.rect(W - 6, 16, 6, H - 16, "ink2"); cv.rect(W - 6, 20, 1, H - 26, "ink")
    cv.rect(0, 210, W, 6, "ink2"); cv.rect(6, 209, W - 12, 1, "ink")

    # entrance (gap in bottom wall) + doormat
    cv.rect(20, 209, 32, 7, "floor1")
    cv.rect(20, 213, 32, 3, (255, 215, 140, 255))
    cv.glow(36, 216, 30, 18, "amber2", (16, 18, 20))
    cv.rbox(22, 198, 28, 10, "#7a2e2e")
    cv.box(24, 200, 24, 6, "#a8483c")

    # ---- kitchen pass (FOOD)
    cv.rect(16, 28, 80, 18, "ink")
    cv.rect(17, 29, 78, 16, "grey0")
    cv.rect(17, 29, 78, 3, "steel0")
    for hx in (26, 40, 70, 84):   # hanging pans
        cv.rect(hx, 32, 1, 3, "ink")
        cv.rect(hx - 3, 35, 7, 3, "steel1")
    cv.glow(56, 33, 30, 8, "orange", (18, 18, 22))
    cv.rect(13, 45, 86, 6, "steel2")
    cv.rect(13, 45, 86, 1, "steel3")
    cv.rect(13, 51, 86, 5, "steel0")
    cv.box(12, 44, 88, 13, "ink")
    plate = Cv(16, 8)
    plate.d.ellipse([0, 2, 15, 7], fill=col("white"), outline=col("ink"))
    cv.paste(plate, 28, 41)
    cv.paste(item("burger"), 30, 36)
    bell(cv, 80, 41)
    sign(cv, 34, 20 - 1 + 2, "FOOD", "fork")

    # ---- register
    cv.rbox(144, 50, 36, 18, "wood1")
    cv.rbox(144, 46, 36, 8, "wood3")
    cv.rect(146, 47, 32, 1, "wood4")
    register(cv, 151, 31)
    cv.paste(Cv(1, 1), 0, 0)

    # ---- window + chalkboard between stations
    cv.rect(108, 24, 24, 18, "ink")
    cv.rect(109, 25, 22, 16, "#1c2a4a")
    cv.rect(109, 25, 22, 16, "#1c2a4a")
    cv.rect(119, 25, 1, 16, "wood1"); cv.rect(109, 32, 22, 1, "wood1")
    cv.px(113, 27, "white"); cv.px(126, 29, "white"); cv.px(123, 36, "#ffe9a8")
    cv.rect(127, 26, 2, 2, "#ffe9a8")
    cv.rect(192, 24, 14, 18, "wood0")
    cv.rect(193, 25, 12, 16, "chalk")
    for i, yy in enumerate(range(27, 40, 3)):
        cv.rect(195, yy, 8 - (i % 3) * 2, 1, "cream")

    # ---- bar (DRINKS)
    shelf_with_bottles(cv, 216, 33, 150, seed=4)
    shelf_with_bottles(cv, 216, 42, 150, seed=9)
    cv.rbox(212, 58, 158, 14, "wood1")
    cv.rbox(212, 52, 158, 9, "wood3")
    cv.rect(214, 53, 154, 1, "wood4")
    for x in range(222, 368, 18):
        cv.box(x, 63, 12, 7, "wood0")
    # taps
    for tx in (232, 240, 248):
        cv.rect(tx, 45, 2, 8, "steel1"); cv.rect(tx - 1, 44, 4, 2, "amber")
        cv.px(tx, 52, "ink")
    # coffee machine
    cm = Cv(16, 16)
    cm.rect(1, 1, 14, 14, "steel1"); cm.rect(1, 1, 14, 2, "steel2"); cm.rect(4, 6, 8, 5, "ink2")
    cm.rect(5, 4, 2, 1, "red"); cm.rect(9, 4, 2, 1, "green2")
    outline(cm)
    cv.paste(cm, 336, 38)
    cv.paste(item("coffee"), 300, 42)
    cv.paste(item("beer"), 262, 42)
    sign(cv, 280, 21, "DRINKS", "cup", fg="teal")

    # ---- tables, chairs, customers
    T = {1: (118, 104), 2: (262, 104), 3: (118, 166), 4: (262, 166)}
    seated = {1: ("business", None), 2: ("student", "clock"), 3: ("party", "heart"), 4: ("quiet", "bang")}
    lamps = [(118, 104), (262, 104), (118, 166), (262, 166)]
    for (lx, ly) in lamps:
        cv.glow(lx, ly + 4, 44, 26, "amber2", (10, 10, 12))
    for n, (cx, ty) in T.items():
        chair_back(cv, cx, ty - 20)
        who, emo = seated[n]
        mood = "happy" if emo == "heart" else ("angry" if emo == "bang" else None)
        pv = person(PEOPLE[who], "down", seated=True, mood=mood)
        cv.paste(pv, cx - 9, ty - 20)
        table(cv, cx, ty, num=n)
        chair_front(cv, cx, ty + 17)
        if emo:
            border = "red" if emo == "bang" else "ink"
            cv.paste(emote(emo, border), cx + 6, ty - 31)
    # T3: served items on the table
    cv.paste(item("burger"), 103, 164)
    cv.paste(item("beer"), 114, 162)

    # entrance queue customer
    pv = person(PEOPLE["regular"], "up")
    pv = person(PEOPLE["regular"], "down")
    person_at(cv, pv, 36, 196)
    cv.paste(emote("dots"), 41, 166)

    # player near table 1, carrying a beer
    pl = person(PEOPLE["server"], "down", carry="beer")
    person_at(cv, pl, 78, 126)

    # plants
    plant(cv, 368, 82)
    plant(cv, 20, 84)
    plant(cv, 368, 200)

    # ---- speech bubble (order being taken at table 1)
    if bubble:
        speech(cv, 52, 56, ["COFFEE AND A", "SANDWICH, PLEASE!"], 116)
        keycap(cv, 150, 80, "E OK")

    # ---- HUD
    if hud:
        cv.rect(0, 0, W, 16, "ink")
        cv.rect(0, 15, W, 1, "amberd")
        cv.paste(icon("clockw", {"w": P["amber"]}), 6, 4)
        cv.text(16, 5, "04:12", "amber", bold=True)
        cv.text(52, 5, "SHIFT", "grey2")
        # centre status (no order contents, only counts)
        x = 136
        cv.paste(icon("person", {"k": P["cream"]}), x, 4); cv.text(x + 9, 5, "WAITING 2", "cream"); x += 66
        cv.paste(icon("fork", {"k": P["amber"]}), x, 4); cv.text(x + 8, 5, "1", "amber"); x += 20
        cv.paste(icon("cup", {"k": P["teal"]}), x, 4); cv.text(x + 9, 5, "1", "teal")
        cv.paste(icon("coin"), W - 44, 4)
        cv.text(W - 35, 5, "$ 37", "amber2", bold=True)
        # carry slots
        px0 = W // 2 - 31
        cv.rect(px0 + 2, 186 + 2, 62, 24, (10, 5, 10, 140))
        cv.rbox(px0, 186, 62, 24, "ink2", "ink")
        cv.text(px0 + 4, 189, "HANDS 1/2", "grey2")
        cv.rbox(px0 + 4, 196, 26, 12, "plum", "amber")
        cv.paste(item("beer"), px0 + 5, 196)
        cv.text(px0 + 17, 200, "T2", "cream")
        cv.rbox(px0 + 32, 196, 26, 12, "plum", "grey1")
        cv.text(W - 58, 200, "ESC PAUSE", "grey2", shadow="ink")
    return cv


def title_bg():
    W, H = 320, 180
    cv = Cv(W, H, "night")
    wallpaper(cv, 0, 0, W, 120)
    # pendant lamps
    for lx in (52, 268):
        cv.glow(lx, 26, 54, 40, "amber2", (12, 12, 14))
        lamp(cv, lx, 18)
    # shelves
    for sx in (8, 222):
        shelf_with_bottles(cv, sx, 70, 90, seed=sx)
        shelf_with_bottles(cv, sx, 98, 90, seed=sx + 5)
    wainscot(cv, 0, 112, W, 134)
    return cv


def title_screen():
    W, H = 320, 180
    cv = title_bg()
    # neon sign
    txt = "TIMEYAN"
    tw16 = tw(txt, bold=True, big=True)
    x0, y0 = (W - tw16) // 2, 14
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((x0, y0), txt, font=FONTB16, fill=255)
    from PIL import ImageFilter
    halo2 = mask.filter(ImageFilter.MaxFilter(7))
    halo1 = mask.filter(ImageFilter.MaxFilter(3))
    for m, c, a in ((halo2, "amberd", 110), (halo1, "amber", 170)):
        layer = Image.new("RGBA", (W, H), col(c)[:3] + (0,))
        layer.putalpha(m.point(lambda v, a=a: a if v else 0))
        cv.im.alpha_composite(layer)
    layer = Image.new("RGBA", (W, H), col("white"))
    layer.putalpha(mask)
    cv.im.alpha_composite(layer)
    # neon frame
    fx0, fy0, fx1, fy1 = x0 - 12, y0 - 7, x0 + tw16 + 12, y0 + 22
    cv.glow((fx0 + fx1) // 2, (fy0 + fy1) // 2, (fx1 - fx0) // 2 + 14, 26, "amber", (8, 8, 10))
    for d, c in ((1, "amberd"), (0, "amber2")):
        cv.box(fx0 - d, fy0 - d, fx1 - fx0 + 2 * d, fy1 - fy0 + 2 * d, c)
    cv.box(fx0 + 1, fy0 + 1, fx1 - fx0 - 2, fy1 - fy0 - 2, "amberd")
    # cocktail glass neon
    g = grid(["ttttttt", ".ttttt.", "..ttt..", "...t...", "...t...", "..ttt.."], dict(t=P["amber2"]))
    cv.paste(g, fx1 + 6, fy0 + 9)
    cv.paste(g, fx0 - 13, fy0 + 9)
    cv.ctext(W // 2, fy1 + 9, "A SHIFT TO REMEMBER", "amber2", shadow="ink")

    # chalkboard menu
    bx, by, bw, bh = 112, 62, 96, 52
    cv.rect(bx + 2, by + 2, bw, bh, (10, 5, 10, 140))
    cv.rbox(bx, by, bw, bh, "wood2")
    cv.rect(bx + 3, by + 3, bw - 6, bh - 6, "chalk")
    cv.rect(bx + 3, by + 3, bw - 6, 1, "#2f4238")
    opts = ["START SHIFT", "SETTINGS", "QUIT"]
    for i, o in enumerate(opts):
        y = by + 12 + i * 14
        if i == 0:
            cv.rect(bx + 6, y - 3, bw - 12, 11, "#33473c")
            cv.text(bx + 9, y, ">", "amber", bold=True)
            cv.ctext(bx + bw // 2 + 3, y, o, "amber", bold=True)
        else:
            cv.ctext(bx + bw // 2 + 3, y, o, "cream")

    # server behind the bar, polishing a glass
    pv = person(PEOPLE["server"], "down", carry="beer")
    cv.paste(pv, 246, 104)
    # bar counter
    cv.rect(0, 128, W, 10, "wood3")
    cv.rect(0, 128, W, 1, "wood4")
    cv.rect(0, 137, W, 1, "wood0")
    cv.rect(0, 138, W, 42, "wood1")
    for x in range(6, W, 40):
        cv.box(x, 142, 34, 22, "wood0")
        cv.rect(x + 1, 143, 32, 1, "wood2")
    cv.rect(0, 166, W, 2, "amberd")
    # things on the counter
    cv.paste(item("coffee"), 58, 118)
    cv.paste(item("beer"), 82, 118)
    bell(cv, 104, 124)
    cv.paste(item("soda"), 222, 118)
    # stools
    for sx in (40, 120, 200, 280):
        cv.d.ellipse([sx - 14, 170, sx + 14, 186], fill=col("ink"))
        cv.d.ellipse([sx - 13, 171, sx + 13, 185], fill=col("redd"))
        cv.d.ellipse([sx - 11, 172, sx + 11, 180], fill=col("red"))
    # footer hints
    keycap(cv, 8, 150, "E")
    cv.text(18, 152, "SELECT", "cream", shadow="ink")
    keycap(cv, 62, 150, "ESC")
    cv.text(82, 152, "BACK", "cream", shadow="ink")
    cv.text(W - 42, 152, "V 1.0", "creams", shadow="ink")
    return cv


def register_ui():
    base = gameplay(hud=True, bubble=False)
    cv = Cv(320, 180)
    cv.paste(base, -32, -18)
    cv.tint("ink", 170)
    x, y, w, h = 18, 14, 284, 152
    panel(cv, x, y, w, h)
    cv.rect(x + 3, y + 3, w - 6, 13, "plum")
    register(cv, x + 6, y - 2) if False else None
    cv.text(x + 8, y + 7, "REGISTER", "amber", bold=True)
    cv.text(x + w - 76, y + 7, "STEP 2 OF 3", "grey2")
    # table list (identity only, never contents)
    cv.text(x + 8, y + 24, "TABLE", "grey2")
    rows = [("T1", "NOT SENT", True), ("T4", "NOT SENT", False)]
    for i, (t, st, sel) in enumerate(rows):
        ry = y + 32 + i * 16
        cv.rbox(x + 6, ry, 68, 13, "plum2" if sel else "ink2", "amber" if sel else "grey1")
        cv.text(x + 10, ry + 4, t, "amber" if sel else "cream", bold=True)
        cv.text(x + 26, ry + 4, st, "cream" if sel else "grey2")
    cv.rect(x + 80, y + 22, 1, 100, "grey0")
    for i, l in enumerate(["NO TICKET.", "TRUST YOUR", "MEMORY."]):
        cv.text(x + 8, y + 92 + i * 9, l, "grey2")
    # food / drink choices
    def tiles(label, names, sel, ty, fg):
        cv.text(x + 88, ty, label, fg)
        for i, nm in enumerate(names):
            tx = x + 88 + i * 47
            s = nm == sel
            cv.rbox(tx, ty + 8, 45, 26, "plum2" if s else "ink2", "amber" if s else "grey1")
            cv.paste(item(nm), tx + 16, ty + 10)
            cv.ctext(tx + 23, ty + 25, ITEM_NAMES[nm], "amber" if s else "cream")
    tiles("FOOD", ["fries", "sandwich", "burger"], "sandwich", y + 24, "orange")
    tiles("DRINK", ["water", "soda", "coffee", "beer"], "coffee", y + 66, "teal")
    # footer
    fy = y + h - 22
    cv.rect(x + 3, fy - 3, w - 6, 1, "grey0")
    cv.text(x + 8, fy + 4, "1 TABLE AT A TIME", "grey2")
    k = keycap(cv, x + w - 112, fy + 1, "E SUBMIT", "amber")
    keycap(cv, x + w - 112 + k + 4, fy + 1, "ESC BACK", "cream")
    return cv


def results_screen():
    cv = title_bg()
    cv.rect(0, 112, 320, 68, "wood1")
    cv.tint("ink", 150)
    # receipt
    x, y, w, h = 92, 6, 136, 168
    cv.rect(x + 3, y + 3, w, h, (10, 5, 10, 150))
    cv.rect(x, y, w, h, "paper")
    for i in range(0, w, 4):  # zigzag tear at the bottom
        cv.rect(x + i, y + h, 2, 2, "paper")
    cv.rect(x, y, w, 1, "papers")
    cv.ctext(x + w // 2, y + 8, "TIMEYAN", "ink", bold=True)
    cv.ctext(x + w // 2, y + 17, "SHIFT REPORT", "grey1")
    def dash(yy):
        for i in range(x + 6, x + w - 6, 4):
            cv.rect(i, yy, 2, 1, "grey2")
    dash(y + 25)
    rows = [("TIPS", "$84"), ("SERVED", "14"), ("LEFT EARLY", "2"), ("AVG. MOOD", "78%"),
            ("CORRECT", "12"), ("MISTAKES", "3"), ("BEST TIP", "$15")]
    for i, (k, v) in enumerate(rows):
        yy = y + 31 + i * 10
        cv.text(x + 8, yy, k, "ink", bold=(i == 0))
        cv.text(x + w - 8 - tw(v, i == 0), yy, v, "redd" if i == 0 else "ink", bold=(i == 0))
        for dx in range(x + 10 + tw(k, i == 0), x + w - 12 - tw(v, i == 0), 3):
            cv.px(dx, yy + 4, "grey2")
    dash(y + 102)
    star = grid(["...k...", "..kyk..", "kkyyykk", ".kyyyk.", ".kykyk.", "kk...kk"],
                dict(k=P["ink"], y=P["amber"]))
    star0 = grid(["...k...", "..kgk..", "kkgggkk", ".kgggk.", ".kgkgk.", "kk...kk"],
                 dict(k=P["ink"], g=P["papers"]))
    for i in range(5):
        cv.paste(star if i < 4 else star0, x + w // 2 - 24 + i * 10, y + 107)
    for i, l in enumerate(["A CALM START, BUT THE", "DINNER RUSH CAUGHT", "UP WITH YOU."]):
        cv.ctext(x + w // 2, y + 120 + i * 9, l, "grey0")
    dash(y + 148)
    k = keycap(cv, x + 8, y + 153, "E RESTART", "amber")
    keycap(cv, x + 12 + k, y + 153, "ESC MENU", "cream")
    return cv


def settings_screen():
    cv = title_bg()
    cv.rect(0, 112, 320, 68, "wood1")
    cv.tint("ink", 160)
    x, y, w, h = 50, 14, 220, 152
    panel(cv, x, y, w, h)
    cv.rect(x + 3, y + 3, w - 6, 13, "plum")
    cv.text(x + 8, y + 7, "SETTINGS", "amber", bold=True)
    rows = [("MUSIC", 6), ("AMBIENCE", 4), ("SOUND FX", 8), ("BUBBLE TIME", "4 S"),
            ("DISMISS WITH E", "ON"), ("UI SCALE", "100%"), ("MUTE ALL", "OFF")]
    for i, (k, v) in enumerate(rows):
        yy = y + 27 + i * 15
        sel = i == 3
        if sel:
            cv.rect(x + 5, yy - 3, w - 10, 11, "plum2")
            cv.text(x + 8, yy, ">", "amber", bold=True)
        cv.text(x + 16, yy, k, "amber" if sel else "cream")
        if isinstance(v, int):
            for j in range(10):
                cv.rect(x + 120 + j * 9, yy, 7, 5, "amber" if j < v else "grey0")
        else:
            cv.text(x + 120, yy, "<", "grey2")
            cv.ctext(x + 160, yy, v, "amber" if sel else "cream", bold=True)
            cv.text(x + 196, yy, ">", "grey2")
    cv.text(x + 8, y + h - 12, "ORDER BUBBLE STAYS 4 SECONDS", "grey2")
    return cv


def pause_screen():
    base = gameplay(hud=True, bubble=False)
    cv = Cv(320, 180)
    cv.paste(base, -32, -18)
    cv.tint("ink", 170)
    x, y, w, h = 100, 34, 120, 112
    panel(cv, x, y, w, h)
    cv.ctext(x + w // 2, y + 10, "PAUSED", "amber", bold=True)
    for i, o in enumerate(["RESUME", "RESTART SHIFT", "SETTINGS", "MAIN MENU"]):
        yy = y + 32 + i * 18
        if i == 0:
            cv.rect(x + 8, yy - 3, w - 16, 11, "plum2")
            cv.text(x + 12, yy, ">", "amber", bold=True)
        cv.ctext(x + w // 2 + 3, yy, o, "amber" if i == 0 else "cream")
    cv.ctext(x + w // 2, y + h - 14, "TIMERS FROZEN", "grey2")
    return cv


def props_sheet():
    cv = Cv(200, 60, "floor1")
    plank_floor(cv, 0, 0, 200, 60, seed=11)
    table(cv, 26, 20, num=1)
    chair_front(cv, 26, 37)
    register(cv, 56, 22)
    bell(cv, 86, 34)
    plant(cv, 106, 46)
    # bar segment
    cv.rbox(122, 34, 70, 14, "wood1")
    cv.rbox(122, 28, 70, 9, "wood3")
    cv.rect(124, 29, 66, 1, "wood4")
    for tx in (132, 140):
        cv.rect(tx, 21, 2, 8, "steel1"); cv.rect(tx - 1, 20, 4, 2, "amber")
    cv.paste(item("beer"), 150, 18)
    cv.paste(item("coffee"), 166, 18)
    return cv


# ---------------------------------------------------------------- export
def export():
    gameplay().save("gameplay", 6)
    title_screen().save("title", 6)
    register_ui().save("register", 6)
    results_screen().save("results", 6)
    settings_screen().save("settings", 6)
    pause_screen().save("pause", 6)
    props_sheet().save("props", 8)

    for name in ITEMS:
        item(name).save(f"item_{name}", 10)
    for name in ICONS:
        pass
    for name in ["dots", "note", "clock", "vein", "bang", "heart", "coin", "door"]:
        emote(name, "red" if name == "bang" else "ink").save(f"emote_{name}", 10)

    for who in PEOPLE:
        person(PEOPLE[who], "down").save(f"char_{who}", 10)
    s = PEOPLE["server"]
    frames = {
        "down_0": person(s, "down", 0), "down_1": person(s, "down", 1), "down_2": person(s, "down", 2),
        "up_0": person(s, "up", 0), "up_1": person(s, "up", 1),
        "side_0": person(s, "side", 0), "side_1": person(s, "side", 1), "side_2": person(s, "side", 2),
        "carry_beer": person(s, "down", carry="beer"), "carry_plate": person(s, "down", carry="plate"),
        "carry_side": person(s, "side", carry="coffee"),
    }
    for k, v in frames.items():
        v.save(f"server_{k}", 10)
    # mood strip for one customer
    b = PEOPLE["business"]
    person(b, "down", mood="happy").save("char_business_happy", 10)
    person(b, "down", mood="angry").save("char_business_angry", 10)
    person(b, "up").save("char_business_leaving", 10)


if __name__ == "__main__":
    export()
    print("ok", len(list(OUT.glob("*.png"))), "images")

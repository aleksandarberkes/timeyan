"""HD (2x) game art for Timeyan: the waiter, his carry poses, room tiles and the back wall.

Everything is drawn pixel by pixel at real size:
  - tiles are 32 x 32
  - character frames are 48 x 64 (feet on the bottom rows, centred at x = 24)
  - the back wall is one 1088 x 140 picture (34 tiles wide, 4 tall + a shadow strip)

Run:  .venv/bin/python export_sprites.py   (it calls export() below)
"""
import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
GAME = ROOT.parent / "assets" / "art"
REF = ROOT / "reference"


# ---------------------------------------------------------------- colour helpers
def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def shade(c, f):
    return tuple(max(0, min(255, int(c[i] * f))) for i in range(3)) + (c[3],)


class Cv:
    def __init__(s, w, h, bg=None):
        s.w, s.h = w, h
        s.im = Image.new("RGBA", (w, h), bg or (0, 0, 0, 0))
        s.p = s.im.load()

    def px(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h and c is not None:
            s.p[x, y] = c

    def get(s, x, y):
        if 0 <= x < s.w and 0 <= y < s.h:
            return s.p[x, y]
        return (0, 0, 0, 0)

    def rect(s, x0, y0, x1, y1, c):
        """Filled rectangle, corners inclusive."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s.px(x, y, c)

    def hline(s, x0, x1, y, c):
        s.rect(x0, y, x1, y, c)

    def vline(s, x, y0, y1, c):
        s.rect(x, y0, x, y1, c)

    def blend(s, x, y, c, a):
        if 0 <= x < s.w and 0 <= y < s.h:
            o = s.p[x, y]
            if o[3] == 0:
                return
            s.p[x, y] = tuple(int(o[i] + (c[i] - o[i]) * a) for i in range(3)) + (o[3],)

    def ellipse(s, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    s.px(x, y, c)

    def paste(s, other, x, y):
        layer = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        layer.paste(other.im, (x, y))
        s.im.alpha_composite(layer)
        s.p = s.im.load()

    def save(s, path, scale=1):
        path.parent.mkdir(parents=True, exist_ok=True)
        im = s.im if scale == 1 else s.im.resize((s.w * scale, s.h * scale), Image.NEAREST)
        im.save(path, optimize=True)


def soft_outline(cv, f=0.55):
    """A soft outline: each edge pixel outside the figure takes a darker shade of
    the colour it touches, instead of one hard black line."""
    add = []
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.get(x, y)[3]:
                continue
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                n = cv.get(x + dx, y + dy)
                if n[3]:
                    add.append((x, y, shade(n, f)))
                    break
    for x, y, c in add:
        cv.px(x, y, c)


# ---------------------------------------------------------------- palette
SKIN = dict(l=C("fbdcc4"), m=C("f1c6a3"), d=C("d9a17f"), dd=C("b97d5c"))
HAIR = dict(l=C("8c5c38"), m=C("6b4428"), d=C("4c2e1a"))
BEARD = dict(l=C("93613d"), m=C("74492b"), d=C("56351f"))
SHIRT = dict(l=C("ffffff"), m=C("f0ede5"), d=C("d2cdc2"), dd=C("aea89c"))
APRON = dict(l=C("4a4c54"), m=C("2b2c31"), d=C("1c1d21"))
PANTS = dict(l=C("4d525b"), m=C("3a3e46"), d=C("2a2d33"))
SHOE = dict(l=C("4a4a50"), m=C("232327"), d=C("141417"))
EYE = C("2b1f19")
LIP = C("a4614a")

PLATE = dict(l=C("ffffff"), m=C("eceae4"), d=C("c9c6bd"))
TRAY = dict(l=C("b9c0c4"), m=C("8c9498"), d=C("5c6366"))
FOOD = dict(meat=C("8e4a26"), meat_l=C("b8693a"), gold=C("e3a33c"), gold_l=C("f6cf6a"),
            green=C("5f9b3c"), green_l=C("8cc45a"), red=C("d2483a"))
BEER = dict(m=C("eea43a"), l=C("f8c95e"), d=C("c07a1e"), foam=C("fff6e2"))
LEMON = dict(m=C("f2df7a"), l=C("fbf0b0"), d=C("d4b94a"))
GLASS = C("d9eef2")


# ---------------------------------------------------------------- the waiter
def _legs_front(cv, frame, back=False):
    """Trousers and shoes seen from the front or back. frame 1/2 lifts one foot."""
    for i, (x0, x1) in enumerate(((17, 22), (25, 30))):
        lift = 3 if (frame == 1 and i == 1) or (frame == 2 and i == 0) else 0
        bottom = 58 - lift
        cv.rect(x0, 42, x1, bottom, PANTS["m"])
        cv.vline(x0, 42, bottom, PANTS["l"])
        cv.vline(x1, 42, bottom, PANTS["d"])
        sx0, sx1 = (x0 - 1, x1) if i == 0 else (x0, x1 + 1)
        cv.rect(sx0, bottom + 1, sx1, bottom + 4, SHOE["m"])
        cv.hline(sx0, sx1, bottom + 4, SHOE["d"])
        if not back:
            cv.hline(sx0 + 1, sx1 - 1, bottom + 1, SHOE["l"])
    # seat / crotch shading
    cv.rect(17, 42, 30, 44, PANTS["m"])
    cv.hline(17, 30, 42, PANTS["d"])


def _torso_front(cv):
    cv.rect(16, 24, 31, 24, SHIRT["m"])
    cv.rect(14, 25, 33, 41, SHIRT["m"])
    cv.vline(14, 26, 41, SHIRT["d"])
    cv.vline(33, 26, 41, SHIRT["d"])
    cv.vline(32, 27, 41, SHIRT["d"])
    cv.hline(16, 22, 25, SHIRT["l"])


def _arm_front(cv, side, dy):
    """Hanging arm. side -1 = screen left, +1 = screen right. dy moves the hand."""
    x0 = 11 if side < 0 else 34
    cv.rect(x0, 26, x0 + 2, 33, SHIRT["m"])
    cv.vline(x0 if side < 0 else x0 + 2, 26, 33, SHIRT["d"])
    cv.hline(x0, x0 + 2, 33 + max(dy, -1), SHIRT["d"])  # rolled cuff
    end = 38 + dy
    cv.rect(x0, 34 + max(dy, -1), x0 + 2, end, SKIN["m"])
    cv.vline(x0 if side < 0 else x0 + 2, 34, end, SKIN["d"])
    cv.rect(x0, end + 1, x0 + 2, end + 3, SKIN["m"])
    cv.hline(x0, x0 + 2, end + 3, SKIN["d"])


def _apron_front(cv):
    # neck strap
    for i, (x, y) in enumerate(((18, 27), (19, 26), (20, 25), (21, 24))):
        cv.px(x, y, APRON["m"]); cv.px(47 - x, y, APRON["m"])
    # bib
    cv.rect(18, 28, 29, 38, APRON["m"])
    cv.vline(18, 28, 38, APRON["l"])
    cv.vline(29, 28, 38, APRON["d"])
    cv.hline(18, 29, 28, APRON["l"])
    # waist ties
    cv.rect(14, 38, 33, 39, APRON["d"])
    # skirt
    cv.rect(15, 39, 32, 51, APRON["m"])
    cv.vline(15, 39, 51, APRON["l"])
    cv.vline(32, 39, 51, APRON["d"])
    cv.hline(15, 32, 51, APRON["d"])
    # pocket
    cv.hline(19, 28, 43, APRON["l"])
    cv.vline(23, 44, 47, APRON["d"])
    cv.vline(19, 43, 47, APRON["d"]); cv.vline(28, 43, 47, APRON["d"])


def _head_front(cv):
    # face shape
    cv.rect(17, 11, 30, 20, SKIN["m"])
    cv.hline(18, 29, 21, SKIN["m"])
    cv.hline(20, 27, 22, SKIN["m"])
    cv.rect(29, 12, 30, 20, SKIN["d"])
    cv.vline(17, 12, 18, SKIN["l"])
    # ears
    cv.rect(16, 13, 16, 16, SKIN["m"]); cv.px(16, 14, SKIN["d"])
    cv.rect(31, 13, 31, 16, SKIN["d"])
    # buzz cut: hugs the skull, hairline fades into skin
    cv.hline(19, 28, 7, HAIR["m"])
    cv.hline(18, 29, 8, HAIR["m"])
    cv.rect(17, 9, 30, 10, HAIR["m"])
    for x in range(17, 31):
        if x in (17, 30) or x % 2 == 1:
            cv.px(x, 11, HAIR["m"])
    cv.hline(19, 23, 8, HAIR["l"]); cv.hline(18, 21, 9, HAIR["l"])
    cv.vline(30, 9, 11, HAIR["d"]); cv.vline(29, 9, 10, HAIR["d"])
    # brows, eyes, nose
    cv.hline(19, 21, 12, HAIR["d"]); cv.hline(26, 28, 12, HAIR["d"])
    cv.rect(20, 14, 21, 15, EYE); cv.rect(26, 14, 27, 15, EYE)
    cv.px(20, 14, C("6a4a3a")); cv.px(26, 14, C("6a4a3a"))
    cv.px(24, 16, SKIN["d"]); cv.px(24, 17, SKIN["d"]); cv.px(23, 17, SKIN["dd"])
    # short, trimmed beard: thin sideburns, jaw, chin and moustache
    for y in range(15, 23):
        for x in range(17, 31):
            if cv.get(x, y)[3] == 0:
                continue
            side = (x == 17 or x == 30) and y >= 15
            jaw = y >= 20 or (y == 19 and (x <= 19 or x >= 28))
            if side or jaw:
                c = BEARD["m"]
                if x >= 29 or y == 22:
                    c = BEARD["d"]
                elif y == 20 and (x + y) % 2 == 0:
                    c = BEARD["l"]
                cv.px(x, y, c)
    cv.hline(21, 26, 18, BEARD["m"])                      # moustache
    cv.px(21, 19, BEARD["m"]); cv.px(26, 19, BEARD["m"])
    cv.hline(22, 25, 19, LIP)
    # neck
    cv.rect(21, 23, 26, 24, SKIN["d"])


def _head_back(cv):
    cv.rect(17, 9, 30, 18, HAIR["m"])
    cv.hline(19, 28, 7, HAIR["m"]); cv.hline(18, 29, 8, HAIR["m"])
    cv.hline(18, 29, 19, HAIR["m"])
    cv.hline(19, 23, 8, HAIR["l"]); cv.rect(18, 9, 21, 11, HAIR["l"])
    cv.rect(28, 9, 30, 19, HAIR["d"])
    for y in (17, 18, 19):  # buzz cut thins out towards the neck
        for x in range(18, 30):
            if (x + y) % 2 == 0 and cv.get(x, y)[3]:
                cv.px(x, y, mix(HAIR["m"], SKIN["d"], 0.45))
    # nape fades to skin
    cv.rect(19, 20, 28, 22, SKIN["m"])
    for x in range(19, 29, 2):
        cv.px(x, 20, HAIR["m"])
    cv.rect(27, 20, 28, 22, SKIN["d"])
    cv.rect(16, 13, 16, 16, SKIN["m"]); cv.rect(31, 13, 31, 16, SKIN["d"])
    cv.rect(21, 23, 26, 24, SKIN["d"])


def _back_body(cv):
    _torso_front(cv)
    cv.vline(23, 27, 37, SHIRT["d"])  # back seam
    # neck strap behind the neck
    cv.hline(20, 27, 24, APRON["m"])
    # apron wraps round the hips
    cv.rect(14, 38, 33, 39, APRON["m"])
    cv.rect(14, 40, 15, 50, APRON["m"]); cv.rect(32, 40, 33, 50, APRON["d"])
    # trousers seat
    cv.rect(16, 40, 31, 44, PANTS["m"])
    cv.vline(23, 42, 44, PANTS["d"])
    # bow and tails
    cv.rect(23, 37, 24, 40, APRON["d"])
    cv.rect(20, 36, 22, 38, APRON["m"]); cv.rect(25, 36, 27, 38, APRON["m"])
    cv.vline(22, 40, 45, APRON["m"]); cv.vline(25, 40, 46, APRON["m"])


# side view (faces right) ------------------------------------------------------
def _thick_line(cv, x0, y0, x1, y1, w, c, edge=None):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = round(x0 + (x1 - x0) * i / steps)
        y = round(y0 + (y1 - y0) * i / steps)
        cv.rect(x - w // 2, y, x - w // 2 + w - 1, y, c)
        if edge:
            cv.px(x - w // 2 + w - 1, y, edge)


def _legs_side(cv, frame):
    # (hip, knee, foot) x positions for back leg then front leg
    poses = {0: ((24, 24, 24), (24, 24, 24)),
             1: ((23, 21, 19), (25, 27, 29)),
             2: ((25, 27, 29), (23, 21, 19))}
    back, front = poses[frame]
    for (hx, kx, fx), col, edge in ((back, PANTS["d"], PANTS["d"]), (front, PANTS["m"], PANTS["l"])):
        _thick_line(cv, hx, 42, kx, 50, 6, col)
        _thick_line(cv, kx, 50, fx, 58, 6, col)
        lift = 0
        cv.rect(fx - 3, 59 - lift, fx + 4, 62 - lift, SHOE["m"] if col == PANTS["m"] else SHOE["d"])
        cv.hline(fx - 3, fx + 4, 62 - lift, SHOE["d"])
        if col == PANTS["m"]:
            cv.hline(fx - 2, fx + 3, 59, SHOE["l"])


def _body_side(cv):
    cv.rect(19, 25, 29, 41, SHIRT["m"])
    cv.hline(20, 28, 24, SHIRT["m"])
    cv.vline(19, 26, 41, SHIRT["d"])
    # apron: bib on the chest, skirt down to the knees, tie at the back
    cv.rect(26, 27, 30, 38, APRON["m"]); cv.vline(30, 27, 38, APRON["d"])
    cv.rect(21, 38, 31, 51, APRON["m"])
    cv.vline(31, 39, 51, APRON["d"]); cv.hline(21, 31, 51, APRON["d"])
    cv.vline(26, 41, 50, APRON["l"])
    for x, y in ((25, 26), (24, 25), (23, 24)):
        cv.px(x, y, APRON["m"])
    cv.rect(19, 38, 21, 39, APRON["d"])  # ties at the back


def _head_side(cv):
    cv.rect(19, 10, 30, 20, SKIN["m"])
    cv.hline(20, 29, 21, SKIN["m"]); cv.hline(23, 29, 22, SKIN["m"])
    cv.rect(31, 15, 31, 16, SKIN["m"]); cv.px(31, 17, SKIN["d"])  # nose
    cv.vline(30, 12, 14, SKIN["l"])
    cv.rect(19, 15, 21, 20, SKIN["d"])                            # back of the jaw
    # buzz cut: top and back of the head, fading at the nape
    cv.hline(20, 28, 7, HAIR["m"]); cv.hline(19, 29, 8, HAIR["m"])
    cv.rect(18, 9, 30, 10, HAIR["m"])
    cv.rect(18, 11, 21, 14, HAIR["m"])
    cv.px(18, 15, HAIR["m"]); cv.px(20, 15, HAIR["m"])
    cv.hline(21, 26, 8, HAIR["l"]); cv.hline(20, 24, 9, HAIR["l"])
    cv.vline(18, 10, 15, HAIR["d"])
    for x in range(23, 30, 2):
        cv.px(x, 11, HAIR["m"])
    # ear
    cv.rect(22, 13, 23, 16, SKIN["d"]); cv.px(22, 14, SKIN["dd"])
    # brow, eye
    cv.hline(27, 29, 12, HAIR["d"])
    cv.rect(28, 14, 28, 15, EYE)
    # short beard: sideburn, jawline, chin, moustache
    for y in range(16, 23):
        for x in range(21, 31):
            if cv.get(x, y)[3] == 0:
                continue
            sideburn = x in (23, 24) and y >= 17
            jaw = y >= 21 or (y == 20 and x >= 24) or (x >= 28 and y >= 20)
            if sideburn or jaw:
                cv.px(x, y, BEARD["d"] if y == 22 or x == 23 else BEARD["m"])
    cv.hline(28, 30, 18, BEARD["m"])
    cv.px(30, 19, LIP); cv.px(29, 19, LIP)
    cv.rect(22, 23, 26, 24, SKIN["d"])


def _arm_side(cv, swing):
    """Near arm hanging; swing -3..3 moves the hand forward/back."""
    _thick_line(cv, 23, 26, 23 + swing // 2, 33, 4, SHIRT["m"], SHIRT["d"])
    cv.hline(21 + swing // 2, 24 + swing // 2, 33, SHIRT["d"])
    _thick_line(cv, 23 + swing // 2, 34, 23 + swing, 39, 4, SKIN["m"], SKIN["d"])
    cv.rect(22 + swing, 40, 24 + swing, 42, SKIN["m"])
    cv.hline(22 + swing, 24 + swing, 42, SKIN["d"])


# carried things ---------------------------------------------------------------
def plate(cv, cx, cy):
    """Plate with a generic hot meal on it; cx, cy = plate centre."""
    cv.ellipse(cx, cy, 8, 3.5, PLATE["d"])
    cv.ellipse(cx, cy - 0.5, 8, 3, PLATE["m"])
    cv.ellipse(cx, cy - 0.5, 5.5, 2, PLATE["l"])
    # food: a roast, golden sides and greens
    cv.ellipse(cx - 1, cy - 2, 4, 2.5, FOOD["meat"])
    cv.hline(int(cx) - 3, int(cx), int(cy) - 4, FOOD["meat_l"])
    cv.rect(int(cx) + 2, int(cy) - 3, int(cx) + 4, int(cy) - 1, FOOD["gold"])
    cv.px(int(cx) + 3, int(cy) - 3, FOOD["gold_l"])
    cv.px(int(cx) - 4, int(cy) - 1, FOOD["green"]); cv.px(int(cx) - 5, int(cy) - 2, FOOD["green_l"])
    cv.px(int(cx) + 1, int(cy) - 5, FOOD["green_l"]); cv.px(int(cx), int(cy) - 5, FOOD["green"])
    cv.px(int(cx) - 2, int(cy) - 4, FOOD["red"])


def tray(cv, cx, cy, drinks):
    cv.ellipse(cx, cy + 1, 9, 3.5, TRAY["d"])
    cv.ellipse(cx, cy, 9, 3, TRAY["m"])
    cv.ellipse(cx, cy - 0.5, 7, 2, TRAY["l"])
    spots = [(cx - 1, BEER)] if drinks == 1 else [(cx - 4, BEER), (cx + 3, LEMON)]
    for gx, liquid in spots:
        gx = int(gx)
        top = int(cy) - 11
        cv.rect(gx - 2, top + 2, gx + 2, int(cy) - 1, liquid["m"])
        cv.vline(gx - 2, top + 2, int(cy) - 1, liquid["l"])
        cv.vline(gx + 2, top + 2, int(cy) - 1, liquid["d"])
        cv.hline(gx - 2, gx + 2, int(cy) - 1, liquid["d"])
        if liquid is BEER:
            cv.rect(gx - 2, top, gx + 2, top + 2, BEER["foam"])
            cv.px(gx + 3, top + 4, GLASS); cv.px(gx + 3, top + 7, GLASS)
            cv.vline(gx + 4, top + 4, top + 7, GLASS)  # mug handle
        else:
            cv.rect(gx - 2, top + 1, gx + 2, top + 1, GLASS)
            cv.px(gx + 1, top - 1, C("6fbf5a")); cv.px(gx + 1, top, C("6fbf5a"))  # mint leaf
        cv.px(gx - 1, top + 4, C("ffffff"))


def _hand(cv, x, y):
    cv.rect(x, y, x + 2, y + 2, SKIN["m"])
    cv.hline(x, x + 2, y + 2, SKIN["d"])


def _raised_arm_front(cv, x):
    """Right arm raised beside the head to hold a tray (front/back views)."""
    cv.rect(34, 26, 36, 29, SHIRT["m"])
    cv.rect(36, 22, 38, 27, SHIRT["m"]); cv.vline(38, 22, 27, SHIRT["d"])
    cv.rect(37, 18, 39, 21, SKIN["m"]); cv.vline(39, 18, 21, SKIN["d"])


def _carry_front(cv, carry, back=False):
    """Arms and the carried thing, front (back=False) or back view."""
    if carry in ("food1",):
        if back:
            # plate held out on the right side
            cv.rect(34, 26, 36, 33, SHIRT["m"]); cv.vline(36, 26, 33, SHIRT["d"])
            plate(cv, 39, 37)
            _hand(cv, 35, 36)
            _arm_front(cv, -1, 0)
        else:
            for x0 in (11, 34):
                cv.rect(x0, 26, x0 + 2, 32, SHIRT["m"])
            cv.vline(11, 26, 32, SHIRT["d"]); cv.vline(36, 26, 32, SHIRT["d"])
            cv.rect(12, 33, 15, 35, SKIN["m"]); cv.rect(32, 33, 35, 35, SKIN["m"])
            plate(cv, 24, 37)
            _hand(cv, 15, 36); _hand(cv, 30, 36)
    elif carry == "food2":
        for x0, cx, hx in ((11, 8, 9), (34, 39, 36)):
            cv.rect(x0, 26, x0 + 2, 32, SHIRT["m"])
            cv.rect(x0 - (1 if x0 < 24 else -1), 33, x0 + 2 - (1 if x0 < 24 else -1), 35, SKIN["m"])
            plate(cv, cx, 38)
            _hand(cv, hx, 37)
    else:  # drinks1 / drinks2: tray raised on the right hand
        _arm_front(cv, -1, 0)
        _raised_arm_front(cv, 38)
        tray(cv, 38, 17, 1 if carry == "drinks1" else 2)


def _carry_side(cv, carry):
    if carry in ("food1", "food2"):
        if carry == "food2":
            plate(cv, 34, 33)  # second plate, held a bit higher and behind
        _thick_line(cv, 23, 26, 25, 33, 4, SHIRT["m"], SHIRT["d"])
        _thick_line(cv, 25, 34, 30, 36, 3, SKIN["m"])
        plate(cv, 37, 38)
        _hand(cv, 30, 36)
    else:
        _thick_line(cv, 23, 26, 25, 33, 4, SHIRT["m"], SHIRT["d"])
        _thick_line(cv, 25, 34, 32, 33, 3, SKIN["m"])
        tray(cv, 38, 30, 1 if carry == "drinks1" else 2)
        _hand(cv, 32, 32)


def waiter(view, frame=0, carry=None):
    """view: down / up / side. frame 0 = standing, 1 and 2 = walking steps."""
    cv = Cv(48, 64)
    swing = {0: 0, 1: 2, 2: -2}.get(frame, 0)
    if view == "down":
        _legs_front(cv, frame)
        _torso_front(cv)
        _apron_front(cv)
        _head_front(cv)
        if carry:
            _carry_front(cv, carry)
        else:
            _arm_front(cv, -1, swing)
            _arm_front(cv, 1, -swing)
    elif view == "up":
        _legs_front(cv, frame, back=True)
        if carry in ("food2",):
            pass
        _back_body(cv)
        _head_back(cv)
        if carry:
            _carry_front(cv, carry, back=True)
        else:
            _arm_front(cv, -1, swing)
            _arm_front(cv, 1, -swing)
    else:
        _legs_side(cv, frame)
        _body_side(cv)
        _head_side(cv)
        if carry:
            _carry_side(cv, carry)
        else:
            _arm_side(cv, {0: 0, 1: 3, 2: -3}[frame])
    soft_outline(cv)
    return cv


WAITER_FRAMES = {"down": (0, 1, 2), "up": (0, 1), "side": (0, 1, 2)}
CARRY = ("food1", "food2", "drinks1", "drinks2")


# ---------------------------------------------------------------- floors
PARQUET = [C("b9824f"), C("a8733f"), C("c48f5a"), C("9e6838"), C("b27a47")]
PARQUET_SEAM = C("6e4524")
TILE_BG = C("e9e5da")
TILE_GREEN = C("5b8572")
TILE_DARK = C("3e6656")
TILE_MID = C("9bb5a6")
TILE_GREY = C("cfd2ca")
TILE_GROUT = C("cfcbc0")


def chevron(cv, x0, y0, w, h, colw, thick, colors, seam, seed, vseam=None, period=None, glaze=None):
    """Chevron (herringbone-like) boards or tiles. With period set, colours repeat
    so the result tiles seamlessly."""
    rnd = random.Random(seed)
    table = {}
    for y in range(h):
        for x in range(w):
            c = x // colw
            xm = x % colw
            t = y + xm if c % 2 == 0 else y - xm + colw
            k, pos = t // thick, t % thick
            key = (c % 2, k % period) if period else (c, k)
            if key not in table:
                table[key] = rnd.choice(colors)
            col = table[key]
            if pos == 0:
                col = seam
            elif vseam and xm == 0:
                col = vseam
            elif glaze and pos == 1:
                col = mix(col, glaze, 0.45)
            elif pos == thick // 2 and (x * 7 + y * 3) % 11 == 0:
                col = shade(col, 0.92)
            cv.px(x0 + x, y0 + y, col)


def parquet_tile():
    cv = Cv(32, 32)
    chevron(cv, 0, 0, 32, 32, 16, 8, PARQUET, PARQUET_SEAM, 7, vseam=shade(PARQUET_SEAM, 1.1), period=4)
    return cv


def cement_tile(worn=False):
    """Encaustic cement tile in soft sage and cream: a small rosette in the middle;
    the corners join up with the neighbouring tiles into pale circles."""
    cv = Cv(32, 32, TILE_BG)
    for y in range(32):
        for x in range(32):
            fx, fy = x + 0.5, y + 0.5
            dx, dy = fx - 16, fy - 16
            r = math.hypot(dx, dy)
            th = math.atan2(dy, dx)
            col = None
            if r < 7 * (0.45 + 0.55 * abs(math.cos(2 * th))):
                col = TILE_GREEN
            if r < 3:
                col = TILE_DARK
            if r < 1.5:
                col = TILE_BG
            dc = min(math.hypot(fx - cx, fy - cy) for cx in (0, 32) for cy in (0, 32))
            if 6.5 < dc < 8.5:
                col = TILE_GREY
            if dc < 3:
                col = TILE_MID
            dm = min(abs(fx - mx) + abs(fy - my) for mx, my in ((16, 0), (0, 16), (32, 16), (16, 32)))
            if dm < 3.5:
                col = TILE_MID
            if col:
                cv.px(x, y, col)
    rnd = random.Random(3 if worn else 1)
    for _ in range(70 if worn else 30):
        x, y = rnd.randrange(32), rnd.randrange(32)
        cv.px(x, y, mix(cv.get(x, y), C("ffffff") if worn else C("9a988e"), 0.22))
    if worn:
        for _ in range(3):
            x, y = rnd.randrange(4, 28), rnd.randrange(4, 28)
            cv.blend(x, y, C("8f8c80"), 0.35); cv.blend(x + 1, y, C("8f8c80"), 0.25)
    cv.hline(0, 31, 0, TILE_GROUT)
    cv.vline(0, 0, 31, TILE_GROUT)
    return cv


# ---------------------------------------------------------------- walls, door, outside
CAP = C("2b3432")
CAP_L = C("46524f")
CAP_D = C("1c2321")
FACADE = dict(l=C("f1e5c6"), m=C("e4d4ad"), d=C("c9b689"))
PLINTH = dict(l=C("a19d92"), m=C("8a867b"), d=C("6c695f"))
FRAME = dict(l=C("3c4d48"), m=C("23302c"), d=C("141c1a"))
CONCRETE = [C("a5a59e"), C("9d9d96"), C("aaaaa3"), C("979790")]


def _cap_texture(cv, seed):
    rnd = random.Random(seed)
    for _ in range(40):
        cv.px(rnd.randrange(32), rnd.randrange(32), shade(CAP, rnd.choice((0.9, 1.12))))


def wall_solid():
    cv = Cv(32, 32, CAP)
    _cap_texture(cv, 1)
    return cv


def wall_side(room_on_right):
    cv = wall_solid()
    edge = 31 if room_on_right else 0
    inner = 30 if room_on_right else 1
    cv.vline(inner, 0, 31, CAP_L)
    cv.vline(edge, 0, 31, C("f0eee8"))  # white plaster edge of the room
    return cv


def wall_front():
    """Front wall seen from above: dark top, then the cream facade facing the street."""
    cv = Cv(32, 32, CAP)
    _cap_texture(cv, 2)
    cv.hline(0, 31, 0, C("f0eee8"))
    cv.hline(0, 31, 1, CAP_L)
    cv.rect(0, 14, 31, 31, FACADE["m"])
    cv.hline(0, 31, 14, FACADE["l"]); cv.hline(0, 31, 15, FACADE["l"])
    cv.hline(0, 31, 16, FACADE["d"])
    for x in range(0, 32, 2):
        cv.px(x, 21, FACADE["d"])
    cv.rect(0, 25, 31, 31, PLINTH["m"])
    cv.hline(0, 31, 25, PLINTH["l"]); cv.hline(0, 31, 31, PLINTH["d"])
    cv.vline(15, 26, 31, PLINTH["d"])
    return cv


def door_pair():
    """The entrance: two tiles wide. Dark metal frame, open glass doors, stone step."""
    cv = Cv(64, 32)
    cv.rect(0, 0, 63, 13, C("cfcabd"))          # threshold inside the wall
    cv.hline(0, 63, 13, C("b08a4a")); cv.hline(0, 63, 12, C("d8b371"))  # brass strip
    cv.rect(0, 14, 63, 31, C("b4b0a5"))         # stone step
    cv.hline(0, 63, 14, C("d2cec2")); cv.hline(0, 63, 31, C("8e8a7f"))
    for x in range(4, 64, 8):
        cv.px(x, 22, C("a3a094"))
    for x0, x1 in ((0, 5), (58, 63)):           # jambs
        cv.rect(x0, 0, x1, 31, FRAME["m"])
        cv.vline(x0 if x0 else x1, 0, 31, FRAME["d"])
        cv.vline(x1 - 1 if x0 else x0 + 1, 0, 31, FRAME["l"])
    for x in (6, 57):                            # open glass doors against the jambs
        cv.rect(min(x, x + (2 if x < 32 else -2)), 1, max(x, x + (2 if x < 32 else -2)), 29, FRAME["d"])
        cv.vline(x + (1 if x < 32 else -1), 3, 27, C("9fc0c7"))
    cv.rect(2, 3, 3, 9, C("b08a4a")); cv.rect(60, 3, 61, 9, C("b08a4a"))  # handles
    for side in (-1, 1):  # glass leaves swung open onto the step
        hx = 6 if side < 0 else 57
        for i in range(15):
            x = hx - side * (i // 2) * -1
            y = 15 + i
            cv.px(x, y, FRAME["m"])
            cv.px(x + (1 if side < 0 else -1), y, C("a9c6cc"))
            cv.px(x + (2 if side < 0 else -2), y, FRAME["m"])
    return cv


def mat_pair():
    cv = Cv(64, 32)
    cv.paste(cement_tile(), 0, 0); cv.paste(cement_tile(), 32, 0)
    cv.rect(6, 6, 57, 27, C("3a2c20"))
    cv.rect(7, 7, 56, 26, C("6b5238"))
    rnd = random.Random(4)
    for y in range(8, 26):
        for x in range(8, 56):
            if (x + y) % 3 == 0:
                cv.px(x, y, C("5c4630"))
            if rnd.random() < 0.05:
                cv.px(x, y, C("7e6346"))
    cv.rect(10, 10, 53, 23, None)
    return cv


def sidewalk(kind, seed):
    cv = Cv(32, 32)
    rnd = random.Random(seed)
    base = CONCRETE[seed % len(CONCRETE)]
    for y in range(32):
        for x in range(32):
            cv.px(x, y, shade(base, 1 + rnd.uniform(-0.035, 0.035)))
    if kind == "stain":
        cx, cy = rnd.randint(9, 22), rnd.randint(9, 22)
        for y in range(32):
            for x in range(32):
                d = math.hypot(x - cx, (y - cy) * 1.3)
                if d < 7 + rnd.uniform(-1, 1):
                    cv.blend(x, y, C("6b6b66"), 0.25)
    if kind == "crack":
        x, y = 2, rnd.randint(4, 10)
        branch = rnd.randint(8, 14)
        while x < 29 and y < 30:
            cv.px(x, y, C("6a6a64"))
            x += 1
            if rnd.random() < 0.6:
                y += 1
            if x == branch:  # a short side crack
                bx, by = x, y
                for _ in range(5):
                    bx += 1; by -= rnd.choice((0, 1))
                    cv.px(bx, by, C("7a7a74"))
    if kind == "grate":
        cv.rect(6, 9, 25, 22, C("3b3a37"))
        cv.rect(7, 10, 24, 21, C("57554f"))
        for x in range(8, 24, 3):
            cv.rect(x, 11, x + 1, 20, C("1f1e1c"))
        cv.hline(6, 25, 9, C("75736c"))
    cv.hline(0, 31, 0, C("7d7d77")); cv.vline(0, 0, 31, C("7d7d77"))
    cv.hline(1, 31, 1, shade(base, 1.08)); cv.vline(1, 1, 31, shade(base, 1.08))
    return cv


def curb():
    cv = Cv(32, 32)
    cv.rect(0, 0, 31, 11, C("bdbab1"))
    cv.hline(0, 31, 0, C("d8d5cc")); cv.hline(0, 31, 11, C("8d8a82"))
    cv.vline(0, 0, 11, C("9a978f"))
    rnd = random.Random(9)
    for y in range(12, 32):
        for x in range(32):
            cv.px(x, y, shade(C("4a4a4d"), 1 + rnd.uniform(-0.07, 0.07)))
    cv.rect(0, 12, 31, 13, C("2f2f31"))
    return cv


# ---------------------------------------------------------------- the back wall
WALL_W, WALL_H, SHADOW = 1088, 128, 12
PLASTER = C("eeece6")


def back_wall():
    cv = Cv(WALL_W, WALL_H + SHADOW)
    rnd = random.Random(12)
    # plaster everywhere first
    for y in range(WALL_H):
        for x in range(WALL_W):
            cv.px(x, y, shade(PLASTER, 1 + rnd.uniform(-0.012, 0.012)))

    # bar section: dark green glazed tiles in a chevron, like the reference
    greens = [C("2f5a4a"), C("356353"), C("2a5243"), C("3a6b5a")]
    chevron(cv, 0, 20, 384, 102, 12, 5, greens, C("1b3a2f"), 21, glaze=C("8fc2ad"))
    rnd = random.Random(5)
    for _ in range(26):  # soft reflections on the glaze
        gx, gy = rnd.randrange(8, 376), rnd.randrange(26, 110)
        for i in range(rnd.randint(4, 9)):
            cv.blend(gx + i, gy - i, C("bfe3d3"), 0.35)
    cv.rect(384, 20, 387, 121, C("d9d6cc"))  # edge trim

    # white brick on the right, with two framed photos
    bx0 = 640
    for row, y in enumerate(range(20, 122, 7)):
        off = 0 if row % 2 == 0 else 8
        for x in range(bx0 - off, WALL_W, 16):
            tint = 1 + rnd.uniform(-0.03, 0.02)
            for yy in range(y, min(y + 6, 122)):
                for xx in range(max(x, bx0), min(x + 15, WALL_W)):
                    c = shade(C("f3f1ec"), tint)
                    if yy == y + 5:
                        c = shade(c, 0.93)
                    cv.px(xx, yy, c)
            for yy in range(y, min(y + 7, 122)):
                if x + 15 < WALL_W and x + 15 >= bx0:
                    cv.px(x + 15, yy, C("cfcbc0"))
        cv.hline(bx0, WALL_W - 1, min(y + 6, 121), C("cfcbc0"))
    cv.vline(bx0, 20, 121, C("dcd9d0"))
    for fx in (780, 892):
        cv.rect(fx, 44, fx + 39, 95, C("1d1d1d"))
        cv.rect(fx + 3, 47, fx + 36, 92, C("f6f4ee"))
        cv.rect(fx + 7, 51, fx + 32, 88, C("8c8c88"))
        for y in range(51, 89):
            for x in range(fx + 7, fx + 33):
                v = 0.75 + 0.35 * (y - 51) / 38
                cv.px(x, y, shade(C("a9a9a4"), v))
        if fx == 780:  # two figures
            cv.rect(fx + 12, 64, fx + 17, 88, C("3d3d3b")); cv.ellipse(fx + 14.5, 60, 3.5, 4, C("3d3d3b"))
            cv.rect(fx + 21, 67, fx + 26, 88, C("525250")); cv.ellipse(fx + 23.5, 63, 3, 3.5, C("525250"))
        else:  # a street with a tree
            cv.rect(fx + 7, 78, fx + 32, 88, C("6d6d6a"))
            cv.rect(fx + 19, 58, fx + 21, 80, C("3a3a38")); cv.ellipse(fx + 20, 58, 9, 7, C("4a4a47"))
        cv.hline(fx, fx + 39, 96, shade(PLASTER, 0.85))

    # kitchen door in the plaster section
    dx0, dx1, dy0 = 482, 545, 38
    cv.rect(dx0 - 3, dy0 - 3, dx1 + 3, 121, C("cfccc3"))
    cv.rect(dx0, dy0, dx1, 121, C("f6f5f0"))
    cv.vline(dx1, dy0, 121, C("dedcd4")); cv.vline(dx0 + 31, dy0, 121, C("dedcd4"))
    cv.vline(dx0 + 32, dy0, 121, C("c9c6bd"))
    for wx in (dx0 + 15, dx0 + 48):  # round windows
        cv.ellipse(wx + 0.5, 58.5, 7, 7, C("8b8f8c"))
        cv.ellipse(wx + 0.5, 58.5, 5.5, 5.5, C("9db5ba"))
        cv.px(wx - 2, 56, C("d9ecef")); cv.px(wx - 1, 55, C("d9ecef"))
    cv.rect(dx0 + 4, 108, dx0 + 27, 120, C("b9bec1")); cv.rect(dx0 + 36, 108, dx0 + 59, 120, C("b9bec1"))
    cv.rect(dx0 + 26, 80, dx0 + 29, 90, C("9aa0a3")); cv.rect(dx0 + 35, 80, dx0 + 38, 90, C("9aa0a3"))
    cv.hline(dx0 - 3, dx1 + 3, dy0 - 3, C("b8b5ab"))

    # warm wooden ceiling and a black track with spotlights
    for y in range(0, 18):
        for x in range(WALL_W):
            c = C("c8662e") if (y // 4) % 2 == 0 else C("bb5c28")
            if y % 4 == 3:
                c = C("8d3f1b")
            if (x * 13 + y * 7) % 37 == 0:
                c = shade(c, 1.1)
            cv.px(x, y, c)
    cv.rect(0, 18, WALL_W - 1, 19, C("6d3417"))
    cv.hline(0, WALL_W - 1, 21, C("1b1b1b"))
    for x in range(40, WALL_W, 96):
        cv.rect(x, 22, x + 2, 23, C("1b1b1b"))
        cv.rect(x - 1, 24, x + 3, 28, C("262626")); cv.hline(x, x + 2, 28, C("ffe7a8"))
        for i, a in enumerate((0.16, 0.10, 0.06)):
            for yy in range(29 + i * 8, 37 + i * 8):
                for xx in range(x - 3 - i * 3 - (yy - 29) // 3, x + 6 + i * 3 + (yy - 29) // 3):
                    cv.blend(xx, yy, C("fff1c8"), a)

    # skirting board
    cv.rect(0, 122, WALL_W - 1, 127, C("3e403d"))
    cv.hline(0, WALL_W - 1, 122, C("5d605c"))
    # soft shadow the wall casts on the floor
    for i in range(SHADOW):
        a = int(110 * (1 - i / SHADOW) ** 1.6)
        for x in range(WALL_W):
            cv.px(x, WALL_H + i, (12, 20, 18, a))
    return cv


# ---------------------------------------------------------------- tile sheet and room
TILE_POS = {
    "parquet": (0, 0), "cement": (1, 0), "cement_worn": (2, 0), "mat_left": (3, 0), "mat_right": (4, 0), "wall": (5, 0),
    "wall_left": (0, 1), "wall_right": (1, 1), "wall_front": (2, 1), "door_left": (3, 1), "door_right": (4, 1), "curb": (5, 1),
    "sidewalk": (0, 2), "sidewalk_stain": (1, 2), "sidewalk_crack": (2, 2), "sidewalk_grate": (3, 2), "sidewalk_2": (4, 2),
}
SOLID = ("wall", "wall_left", "wall_right", "wall_front", "curb")


def make_tiles():
    t = {"parquet": parquet_tile(), "cement": cement_tile(), "cement_worn": cement_tile(worn=True),
         "wall": wall_solid(), "wall_left": wall_side(True), "wall_right": wall_side(False),
         "wall_front": wall_front(), "curb": curb(),
         "sidewalk": sidewalk("plain", 0), "sidewalk_stain": sidewalk("stain", 1),
         "sidewalk_crack": sidewalk("crack", 2), "sidewalk_grate": sidewalk("grate", 3),
         "sidewalk_2": sidewalk("plain", 5)}
    for name, big in (("mat", mat_pair()), ("door", door_pair())):
        for side, x in (("left", 0), ("right", 32)):
            half = Cv(32, 32)
            half.im = big.im.crop((x, 0, x + 32, 32))
            half.p = half.im.load()
            t[f"{name}_{side}"] = half
    return t


def tile_sheet(t):
    cv = Cv(6 * 32, 3 * 32)
    for name, (c, r) in TILE_POS.items():
        cv.paste(t[name], c * 32, r * 32)
    return cv


ROOM_W, ROOM_H = 36, 26
DOOR_COLS = (16, 17)


def room_layout():
    """Tile name for every cell of the room (36 x 26 tiles)."""
    rnd = random.Random(8)
    grid = {}
    for y in range(ROOM_H):
        for x in range(ROOM_W):
            if y <= 21 and x in (0, 35):
                name = "wall_left" if x == 0 else "wall_right"
                if y == 21:
                    name = "wall_front"
            elif y <= 3:
                name = "wall"
            elif y <= 20:
                if 1 <= x <= 12 and y <= 10:
                    name = "parquet"
                else:
                    name = "cement_worn" if rnd.random() < 0.12 else "cement"
                if y == 20 and x in DOOR_COLS:
                    name = "mat_left" if x == DOOR_COLS[0] else "mat_right"
            elif y == 21:
                name = "wall_front"
                if x in DOOR_COLS:
                    name = "door_left" if x == DOOR_COLS[0] else "door_right"
            elif y <= 24:
                roll = rnd.random()
                name = ("sidewalk_stain" if roll < 0.12 else "sidewalk_crack" if roll < 0.2
                        else "sidewalk_2" if roll < 0.5 else "sidewalk")
                if (x, y) in ((9, 23), (27, 23)):
                    name = "sidewalk_grate"
            else:
                name = "curb"
            grid[(x, y)] = name
    return grid


def room_preview(t, wall, people):
    cv = Cv(ROOM_W * 32, ROOM_H * 32)
    for (x, y), name in room_layout().items():
        cv.paste(t[name], x * 32, y * 32)
    cv.paste(wall, 32, 0)
    for spr, x, y in people:
        cv.paste(spr, x - 24, y - 64)
    return cv


# ---------------------------------------------------------------- export
def export():
    chars = GAME / "characters" / "server"
    for view, frames in WAITER_FRAMES.items():
        for f in frames:
            waiter(view, f).save(chars / f"{view}_{f}.png")
            for carry in CARRY:
                waiter(view, f, carry).save(chars / "carry" / f"{carry}_{view}_{f}.png")
    t = make_tiles()
    tile_sheet(t).save(GAME / "tiles" / "room_tiles.png")
    wall = back_wall()
    wall.save(GAME / "walls" / "back_wall.png")

    # reference pictures for the docs
    sheet = Cv(48 * 9, 64 * 5, C("e7e1d1"))
    for r, carry in enumerate((None,) + CARRY):
        i = 0
        for view, frames in WAITER_FRAMES.items():
            for f in frames:
                sheet.paste(waiter(view, f, carry), i * 48, r * 64)
                i += 1
    sheet.save(REF / "waiter_hd.png", 4)
    preview = room_preview(t, wall, [(waiter("down", 0), 544, 632), (waiter("side", 1, "drinks2"), 700, 300),
                                     (waiter("down", 2, "food2"), 260, 420)])
    preview.save(REF / "room_hd.png")
    labeled_tiles(t).save(REF / "room_tiles_labeled.png")


def labeled_tiles(t):
    """The tile sheet enlarged, with each tile's name, for painting the room in Godot."""
    from PIL import ImageDraw, ImageFont
    S, pad, lab = 4, 14, 26
    cell = 32 * S
    out = Image.new("RGBA", (6 * (cell + pad) + pad, 3 * (cell + lab + pad) + pad + 30), (245, 241, 232, 255))
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype(str(ROOT / "fonts/AtkinsonHyperlegible-Regular.ttf"), 15)
    bold = ImageFont.truetype(str(ROOT / "fonts/AtkinsonHyperlegible-Bold.ttf"), 17)
    d.text((pad, 8), "room_tiles.png  -  bold = solid, the waiter can't walk through it (doors: only the dark frame)", font=bold, fill=(38, 60, 60))
    for name, (c, r) in TILE_POS.items():
        x, y = pad + c * (cell + pad), 30 + pad + r * (cell + lab + pad)
        out.paste(t[name].im.resize((cell, cell), Image.NEAREST), (x, y))
        d.rectangle([x - 1, y - 1, x + cell, y + cell], outline=(38, 60, 60))
        solid = name in SOLID or name.startswith("door")
        d.text((x + cell // 2, y + cell + 5), name,
               font=bold if solid else font, fill=(38, 60, 60), anchor="mt")
    return _wrap(out)


def _wrap(im):
    cv = Cv(im.width, im.height)
    cv.im = im
    cv.p = im.load()
    return cv


if __name__ == "__main__":
    export()
    print("ok")

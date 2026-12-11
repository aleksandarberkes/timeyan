"""Exports the game's sprites at their real (1x) size into ../assets/art/.

art.py draws everything at native resolution; img/ holds enlarged copies for the
PDF, this script saves the same drawings 1:1 for Godot.

Run:  .venv/bin/python export_sprites.py
"""
import random
from pathlib import Path

from art import (Cv, ITEMS, P, PEOPLE, bell, chair_back, chair_front, emote, item,
                 person, plant, register, shade, table)

ART = Path(__file__).resolve().parent.parent / "assets" / "art"
EMOTES = ["dots", "note", "clock", "vein", "bang", "heart", "coin", "door"]


def save(cv, rel):
    path = ART / f"{rel}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    cv.im.save(path, optimize=True)


def prop(w, h, draw):
    cv = Cv(w, h)
    draw(cv)
    return cv


# ---------------------------------------------------------------- tiles
T = 16  # tile size in px

# Where each tile sits in bar_tiles.png (column, row). Godot's TileSet uses the same grid.
TILE_POS = {
    "floor_0": (0, 0), "floor_1": (1, 0), "floor_2": (2, 0), "floor_3": (3, 0),
    "floor_shadow": (0, 1), "wallpaper": (1, 1), "wainscot": (2, 1), "wall": (3, 1),
    "wall_left": (0, 2), "wall_right": (1, 2), "wall_bottom": (2, 2),
    "mat_left": (0, 3), "mat_right": (1, 3), "door_left": (2, 3), "door_right": (3, 3),
}

# Suggested room: 20 x 11 tiles = 320 x 176 px (the screen is 320 x 180).
ROOM_KEY = {"W": "wall", "P": "wallpaper", "S": "wainscot", "s": "floor_shadow",
            "L": "wall_left", "R": "wall_right", "B": "wall_bottom",
            "M": "mat_left", "m": "mat_right", "D": "door_left", "d": "door_right"}
ROOM = ["W" * 20, "L" + "P" * 18 + "R", "L" + "S" * 18 + "R", "L" + "s" * 18 + "R"]
ROOM += ["L" + "." * 18 + "R"] * 5
ROOM += ["L.Mm" + "." * 15 + "R", "WBDd" + "B" * 15 + "W"]


def plank_tile(seed):
    """Three long planks (5, 6 and 5 px tall). Every row starts and ends in its
    base colour, so any floor tile can sit next to any other: planks run on across
    tiles, and only an occasional board between two joints changes colour."""
    rnd = random.Random(seed)
    cv = Cv(T, T)
    y = 0
    for h, base in ((5, "floor2"), (6, "floor1"), (5, "floor2")):
        kind = rnd.choice(["none", "none", "joint", "board"])
        parts, joints = [(0, T, base)], []
        if kind == "joint":
            joints = [rnd.randint(3, 12)]
        elif kind == "board":
            j0 = rnd.randint(1, 4)
            j1 = rnd.randint(j0 + 8, 14)
            mid = rnd.choice([c for c in ("floor1", "floor2", "floor3") if c != base])
            joints = [j0, j1]
            parts = [(0, j0, base), (j0 + 1, j1, mid), (j1 + 1, T, base)]
        for x0, x1, c in parts:
            cv.rect(x0, y, x1 - x0, h, c)
            cv.rect(x0, y, x1 - x0, 1, shade(P[c], 1.08))
        for j in joints:
            cv.rect(j, y, 1, h - 1, "floor0")
        cv.rect(0, y + h - 1, T, 1, "floor0")
        y += h
    return cv


def wall_tile(edge=None):
    """Top of a wall seen from above, with a lit edge on the side facing the room."""
    cv = Cv(T, T, "ink2")
    lit = shade(P["ink2"], 1.35)
    if edge == "right":
        cv.rect(14, 0, 1, T, lit); cv.rect(15, 0, 1, T, "ink")
    elif edge == "left":
        cv.rect(1, 0, 1, T, lit); cv.rect(0, 0, 1, T, "ink")
    elif edge == "top":
        cv.rect(0, 1, T, 1, lit); cv.rect(0, 0, T, 1, "ink")
    return cv


def make_tiles():
    tiles = {f"floor_{i}": plank_tile(seed) for i, seed in enumerate((3, 8, 21, 34))}

    shadow = plank_tile(3)
    for y, a in ((0, 120), (1, 90), (2, 60), (3, 30)):
        shadow.tint("ink", a, (0, y, T, y + 1))
    tiles["floor_shadow"] = shadow

    wp = Cv(T, T, "plum")
    for x in (3, 11):
        wp.rect(x, 0, 1, T, "plum2")
    for x, y in ((7, 5), (15, 12)):
        wp.px(x, y, shade(P["plum2"], 1.4))
    wp.rect(0, 0, T, 1, "ink")
    wp.rect(0, 1, T, 1, "ink2")
    tiles["wallpaper"] = wp

    ws = Cv(T, T, "wood1")
    ws.rect(0, 0, T, 2, "wood3")
    ws.rect(0, 0, T, 1, "wood4")
    ws.rect(0, 2, T, 1, "wood0")
    ws.box(2, 5, 12, 6, "wood0")
    ws.rect(3, 6, 10, 1, "wood2")
    ws.rect(0, 13, T, 1, "wood2")
    ws.rect(0, 14, T, 2, "wood0")
    tiles["wainscot"] = ws

    tiles["wall"] = wall_tile()
    tiles["wall_left"] = wall_tile("right")   # left wall, room is to its right
    tiles["wall_right"] = wall_tile("left")
    tiles["wall_bottom"] = wall_tile("top")

    # Doormat and the open doorway are each two tiles wide: draw once, then cut.
    mat = Cv(2 * T, T)
    mat.paste(plank_tile(8), 0, 0); mat.paste(plank_tile(21), T, 0)
    mat.rbox(3, 4, 26, 10, "#7a2e2e")
    mat.box(5, 6, 22, 6, "#a8483c")
    door = Cv(2 * T, T)
    door.paste(plank_tile(34), 0, 0); door.paste(plank_tile(3), T, 0)
    for y0, a in ((6, 30), (10, 45), (13, 70)):
        door.tint("amber2", a, (0, y0, 2 * T, T))
    door.rect(0, 0, 1, T, "ink"); door.rect(2 * T - 1, 0, 1, T, "ink")
    for name, big in (("mat", mat), ("door", door)):
        for side, x in (("left", 0), ("right", T)):
            half = Cv(T, T)
            half.im = big.im.crop((x, 0, x + T, T))
            tiles[f"{name}_{side}"] = half
    return tiles


def tile_sheet(tiles):
    cv = Cv(4 * T, 4 * T)
    for name, (c, r) in TILE_POS.items():
        cv.paste(tiles[name], c * T, r * T)
    return cv


def room_preview(tiles):
    """The suggested room painted with the tiles (floor variants picked at random)."""
    rnd = random.Random(5)
    cv = Cv(20 * T, 180, "plum")
    for r, line in enumerate(ROOM):
        for c, ch in enumerate(line):
            name = ROOM_KEY.get(ch) or f"floor_{rnd.randint(0, 3)}"
            cv.paste(tiles[name], c * T, r * T)
    return cv


def export():
    # Waiter: walk cycles + carrying. Side frames face RIGHT (flip for left).
    s = PEOPLE["server"]
    for k, cv in {
        "down_0": person(s, "down", 0), "down_1": person(s, "down", 1), "down_2": person(s, "down", 2),
        "up_0": person(s, "up", 0), "up_1": person(s, "up", 1),
        "side_0": person(s, "side", 0), "side_1": person(s, "side", 1), "side_2": person(s, "side", 2),
        "carry_beer": person(s, "down", carry="beer"), "carry_plate": person(s, "down", carry="plate"),
        "carry_side": person(s, "side", carry="coffee"),
    }.items():
        save(cv, f"characters/server/{k}")

    # Customers: standing, seated, mood faces, walking away.
    for who, sp in PEOPLE.items():
        if who == "server":
            continue
        save(person(sp, "down"), f"characters/{who}/idle")
        save(person(sp, "down", seated=True), f"characters/{who}/seated")
        save(person(sp, "down", mood="happy"), f"characters/{who}/happy")
        save(person(sp, "down", mood="angry"), f"characters/{who}/angry")
        save(person(sp, "up"), f"characters/{who}/leaving")

    for name in ITEMS:
        save(item(name), f"items/{name}")
    for name in EMOTES:
        save(emote(name, "red" if name == "bang" else "ink"), f"emotes/{name}")

    save(prop(30, 21, lambda c: table(c, 15, 0)), "props/table")
    save(prop(12, 13, lambda c: chair_front(c, 6, 0)), "props/chair_front")
    save(prop(12, 15, lambda c: chair_back(c, 6, 0)), "props/chair_back")
    save(prop(16, 18, lambda c: plant(c, 8, 18)), "props/plant")
    save(prop(22, 18, lambda c: register(c, 0, 0)), "props/register")
    save(prop(7, 5, lambda c: bell(c, 0, 0)), "props/bell")

    tiles = make_tiles()
    save(tile_sheet(tiles), "tiles/bar_tiles")
    preview = room_preview(tiles)
    preview.im = preview.im.resize((preview.w * 4, preview.h * 4), 0)
    preview.im.save(Path(__file__).resolve().parent / "reference" / "bar_room.png")


if __name__ == "__main__":
    export()
    print("ok", len(list(ART.rglob("*.png"))), "sprites in", ART)

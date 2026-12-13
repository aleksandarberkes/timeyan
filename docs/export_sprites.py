"""Exports the game's sprites into ../assets/art/.

- art_hd.py (2x art): the waiter and his carry poses, room tiles, back wall.
- art.py (old 1x art, not redrawn yet): customers, items, emotes, props.
  These still come from the PDF drawings and will be redrawn at 2x when the
  game needs them.

Run:  .venv/bin/python export_sprites.py
"""
from pathlib import Path

import art_hd
from art import (Cv, ITEMS, PEOPLE, bell, chair_back, chair_front, emote, item,
                 person, plant, register, table)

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


def export_old_1x():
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


if __name__ == "__main__":
    export_old_1x()
    art_hd.export()
    print("ok", len(list(ART.rglob("*.png"))), "sprites in", ART)

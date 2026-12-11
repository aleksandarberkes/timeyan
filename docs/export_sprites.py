"""Exports the game's sprites at their real (1x) size into ../assets/art/.

art.py draws everything at native resolution; img/ holds enlarged copies for the
PDF, this script saves the same drawings 1:1 for Godot.

Run:  .venv/bin/python export_sprites.py
"""
from pathlib import Path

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


if __name__ == "__main__":
    export()
    print("ok", len(list(ART.rglob("*.png"))), "sprites in", ART)

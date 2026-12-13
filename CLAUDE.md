# Timeyan

A 2D pixel-art time-management game in Godot 4.7 (GDScript), built as a course project. You play the only waiter in a small bar during one 6-minute shift and serve customers from memory.

`docs/timeyan_agent_spec.md` is the source of truth for the game design, architecture and milestones. Read the relevant section before designing or writing any game system.

## How we work: the user is learning Godot

Treat every task as a **lesson**. The user builds and Claude teaches:

- The user does the editor work (scenes, nodes, collision shapes, tiles, the Inspector) and writes the simple scripts. Claude gives step-by-step instructions, explains why each step matters, and reviews what the user made by reading the `.tscn` and `.gd` files.
- Claude prepares art and tooling, and writes the longer systems (customers, orders, tips) only when the user asks, explaining the code afterwards.
- Ask before creating or changing game files. Work in small steps: each one runs in the game before the next starts, and gets a git commit once it works.
- Change a scene the editor has open through Inspector steps for the user, not by editing its `.tscn`: Godot keeps its own copy in memory, shows no reload prompt, and its next save overwrites the outside edit. New files (resources, scripts) are safe to create. `project.godot` has the same problem: after editing it, the user must run **Project → Reload Current Project** before changing any setting, or the editor writes its old copy back.

## Progress

Spec Milestone 1 is split into small learning steps:

0. Project and pixel-art settings. **Done.**
1. Player scene: CharacterBody2D, feet collision, movement script with the Input Map and `move_and_slide()`. **Done** (plus Shift sprint with a stamina bar in a HUD `CanvasLayer`).
2. Bar scene: TileMapLayer floor, walls with collision, the player placed in it. **Done**, rebuilt at 2x from the user's reference photos of a real restaurant (green herringbone tiles, parquet, cement tiles, white brick, street outside).
3. Walking animation with AnimatedSprite2D. **Done** (`scenes/waiter_frames.tres`, including carry animations not used yet).
4. Furniture as StaticBody2D, Y-sorting, and a bell that rings on E (Area2D and signals). **Next.**

Update this list as steps are finished.

## Resolution and sizes (2x art)

- Screen 640×360, window 1280×720, integer scaling. One tile is **32 px**; the room is 36×26 tiles with the camera following the waiter (limits 0, 0, 1152, 832).
- Character frames are **48×64**, feet on the bottom rows, so `AnimatedSprite2D.offset` is `(0, -32)` and the feet collision box is 20×12 at `(0, -6)`.
- Waiter animations are `idle_`/`walk_` + `down`/`up`/`side`, plus a carry suffix `_food1`, `_food2`, `_drinks1`, `_drinks2` (one or two plates; a tray with one or two drinks, which stays at two when carrying three or four). Side frames face right; set `flip_h` for left.
- Room layout: back wall rows 0–3 (solid tiles under one big `BackWall` sprite), floor rows 4–20 (parquet in the bar corner, cement tiles elsewhere), front wall row 21 with the entrance at columns 16–17, sidewalk rows 22–24, curb row 25.

## Art

- `docs/art_hd.py` draws the 2x art in code: the waiter and carry poses, `assets/art/tiles/room_tiles.png`, `assets/art/walls/back_wall.png`. `docs/reference/` has previews (`room_hd.png`, `waiter_hd.png`, `room_tiles_labeled.png`).
- `docs/art.py` is the old 1x art used by the PDF. Customers, items, emotes and props in `assets/art/` still come from it and must be redrawn at 2x in `art_hd.py` before they go into the game.
- Regenerate everything with `docs/.venv/bin/python docs/export_sprites.py`. To recreate the Python environment: `python3 -m venv docs/.venv && docs/.venv/bin/pip install pillow pypdf fonttools`.
- The room scene and waiter SpriteFrames were generated from `art_hd.room_layout()` and `TILE_POS`; if those change, the `.tscn`/`.tres` must be regenerated or repainted.

## Docs

`docs/` contains a `.gdignore`, so Godot skips it. The design PDF (Serbian) is `docs/Timeyan_Dizajn_Igre.pdf`, built from `docs/timeyan.html` by `docs/build_pdf.sh`.

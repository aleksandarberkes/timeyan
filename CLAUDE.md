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
1. Player scene: CharacterBody2D, Sprite2D, feet collision, a movement script with the Input Map and `move_and_slide()`. **Next.**
2. Bar scene: TileMapLayer floor, walls with collision, the player placed in it.
3. Walking animation with AnimatedSprite2D.
4. Furniture as StaticBody2D, Y-sorting, and a bell that rings on E (Area2D and signals).

Update this list as steps are finished.

## Art

- `docs/art.py` draws all the art in code. `docs/export_sprites.py` saves the game sprites at real size into `assets/art/`. `docs/img/` holds enlarged copies used only by the PDF.
- Regenerate with `docs/.venv/bin/python docs/export_sprites.py`. To recreate the Python environment: `python3 -m venv docs/.venv && docs/.venv/bin/pip install pillow pypdf fonttools`.
- Characters are 18×28 px. The waiter's side frames face right; set `flip_h` for left.
- Floor and wall tiles don't exist yet; make them for step 2.

## Docs

`docs/` contains a `.gdignore`, so Godot skips it. The design PDF (Serbian) is `docs/Timeyan_Dizajn_Igre.pdf`, built from `docs/timeyan.html` by `docs/build_pdf.sh`.

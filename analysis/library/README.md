# Ricks Clips library (13 hits, 2026-12-25)

- `characters/<id>/`: one folder per character (46 in all).
  - `info.md` and `info.json`: hair, head, eyes, brows, mouth, extras, dress, colours, body, expressions, actions, effects and colour changes.
  - Also every shot the character is in, with its camera move, sound effects, props and the narration words.
  - `ref.jpg`: real frames from the hit. **For study only. Never put them in our videos.**
  - `drawn.png`: the character drawn in the Ricks Clips look (front + 3/4), by `ricks_draw.py`.
  - `expressions.png`: 6 faces: deadpan, happy, smug, angry, shocked, eyes closed.
- `props/<id>/`: one folder per prop (398 in all). `info.json` lists every shot that uses it; `ref.jpg` shows frames.
- `effects.json`: all 141 effects, with the shots each one appears in.
- `colour_changes.json`: face and body changes, such as purple rage, red glowing eyes, spiral eyes, x-ray body, sweat and steam.
- `sound.json`: for each video, the music style and mood, plus every sound effect (time, type, what it sounds like).
- `camera.json`: the camera move of every shot (push-in or pull-out %, pan, tilt, speed).
- `cast_drawn_sheet.jpg`: all the drawn versions on one page.
- Rebuild everything with `python build_library.py`. Character labels live in `cast_data.py`.
- Shared rules for every character are at the top of `cast_data.py`: head, eyes, mouth and body.
- **Drawer** `ricks_draw.py` + `ricks_specs.py`: round head, egg-shaped body, measured proportions (torso 0.8 head, legs 1.0 head, eyes 0.3 head apart), thick outline, soft lilac shade, bold hats, clothes with seams. 3/4 view = face turned, hat tilted, far arm behind.
- **Emotions** (`emotions.py`): for each character, `emotions/` holds 6 emotions (deadpan, happy, smug, angry, shocked, eyes closed). Each one is saved as the full head plus separate transparent pieces: eyes, brows, mouth, and the three together. The pieces line up when stacked. `emotions_sheet.png` shows them all.
- **Eyes** (`eyes.py`): for each character, `eyes/` holds all 17 eye types from the hits. Each type is saved as eyes only and as eyes + brows. `eyes_sheet.png` shows them all.
  - The 17 types: half, open, wide, blank, happy, closed, sleepy, squint, wink, sad, angry, look left, look right, red glow, blue glow, spiral, dizzy.

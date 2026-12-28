# Pass 17: the full character build, measured, and an original character made from it

**Data:**
- all 85 detected heads, cropped and scaled so every head is the same size on a grid (`scripts/body_norm_sheets.py`);
- 8 full-body front views, read off a grid in tenths of a head width (D), by eye, accurate to about ±0.05 D (`character_body_proportions.csv`).

## 1. The base body (every video, every role)
| Part | Measured | Range |
|---|---|---|
| Head | white circle (fill L ≈ 93), almost flat shading, outline 5% of D in #231421 | width:height about 1.0 |
| Eyes | **0.29 D apart**, on the head's **middle line** when there is a hat or hair (0.50–0.53 down); higher (~0.27) on a bare head | gap 0.28–0.31 |
| Eye shape | half-lid oval about 0.16 × 0.12 D (81%), or dots (19%) | |
| Brows | separate thick arcs (0.04 D) about 0.15 D above the eyes; they carry the emotion | |
| Mouth | small, about 0.72 down the head; only when it says something or reacts | |
| Nose / ears / neck | **none**: the head sits straight on the torso and hides its top | |
| Torso | smooth **bean**: narrower shoulders, widest low down, round bottom. **0.85 D wide** | 0.58–1.09 (thin clerk → fat inmate) |
| Torso height below the head | **0.92 D** | 0.75–1.09 |
| Arms | single dark strokes 0.045 D thick from the torso sides, about 0.2 D under the head, ~0.75 D long, ending in **round dot hands 0.12 D** | |
| Legs | strokes 0.045 D, **0.25–0.35 D apart**, ~0.9 D long (0.54 when seen from above), small dark oval feet | |
| Total height | **about 2.7–2.9 heads** | 2.4 (high angle) to 3.0 |
| Identity | hat or hair + one clothing colour + facial hair for authority (see `character_deep_dive.md`) | |

Body type is the only shape that changes between characters: torso width goes from 0.58 D (thin clerk) to 1.09 D (big inmate). The head, face template and limbs stay the same.

## 2. Corrections to earlier reports
- **"Head about 3 times the torso width" (character_deep_dive.md §6) is wrong.** The torso is 0.6–1.1 × the head width, median 0.85.
- **"Eyes 42% down" (pass 7)** was measured against the detected head circle, which is only about 83% of the real head. Against the full outline, the eyes sit on the middle line under a hat or hair. On a bare head they sit higher. Use 0.50 for hatted characters.
- **"3–3.5 heads tall" (character_analysis.md)** is a little high: the measured range is 2.4–3.0, typically about 2.8.

## 3. Your character: Milo (original; same base body, own identity)
- **Look:** a mustard bucket hat (his silhouette mark), an orange hoodie with a darker pocket, and brown side hair.
- **Why these choices (the lead rules):** warm, light colours and no facial hair. That is how the hits mark the clever lead; navy, khaki and moustaches mark authority figures.
- **Character sheet:** `my_character/character_sheet.png` shows:
  - the front view with proportions marked, plus a back view;
  - 3 poses: point, arms up, shrug;
  - 5 expressions: deadpan, smug, shocked, happy, angry;
  - the palette and the build rules.
- **Scene:** `my_character/scene_well_milo.png` (no caption: captions are off unless asked; add `--captions` to scene_builder.py) scores **11/12** on `frame_check`. Real hit frames score 7–11.
- **Code:**
  - `scripts/character_kit.py`: `character()` takes any expression, arm and leg pose, and front or back view.
  - `scripts/scene_builder.py`: `milo()` places him in a lit set.

## 4. Supporting cast with the same kit
Change only these per role: the hat or hair, one clothing colour, the torso width (0.6–1.1 D), and a moustache for authority or villain roles. Never change the head, face template or limbs. That consistency is what makes the hits read instantly.

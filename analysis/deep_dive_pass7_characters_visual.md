# Pass 7: character face geometry, headroom, colour contrast, line hierarchy

All values are measured unless marked "by eye".

Files:
- Check sheet: `character_face_geometry_check.jpg` (the detected eyes are circled in red on every measured face, so you can verify them)
- Scripts: `scripts/face.py`, `scripts/vis7.py`

## 1. Face geometry (36 front-facing heads with both eyes detected)
Values are fractions of the head width (head circle = 1.0).

| Measure | Median | Middle 50% |
|---|---|---|
| Distance between eye centres | **0.315** | 0.298–0.324 |
| Eye height (from the top of the head circle) | **0.42** (just above the middle) | 0.39–0.43 |
| Horizontal centre of the eye pair | 0.49 (centred) | 0.44–0.55 |
| Oval eye width | 0.23 | |
| Eye height (size) | 0.15 | 0.14–0.16 |
| **Spread in eye spacing across all characters** | **±8% (coefficient of variation)** | |

- **Every character uses the same face template.** The eyes are about one-third of the head width apart, sitting 42% down the head, centred. Spacing varies by only ±8% across all 11 videos and every character, so faces are placed by template, not drawn freehand.
- The faces sit in the **upper-middle of the head**. The lower third is left for the mouth and mustache, or left empty. That empty "chin space" is what makes the heads look round and baby-like.
- **Two eye styles:**
  - **Oval eyes with a half-lid** (81% of detected faces): a white oval, a black pupil, and a flat upper lid line. This creates the deadpan look.
  - **Dot eyes** (19%): small black dots, used for goofy, happy or simple characters (guards, the inmate, the coaster inventor, the boss). They sit a bit higher (0.38) and slightly wider apart (0.32).
  - In shock, the oval opens into a full circle with a small pupil (Instinct sheriff, Second Draw, Cart).
- **No nose on any character.** The mouth only appears when it says something (open = talking or shock, grin = scheme, flat line = deadpan).
- **Brows are separate short arcs** above the eyes, never connected to them. Moving only the brows changes the expression without redrawing the eyes.

## 2. Headroom (how far down the frame the top of the head sits, 85 heads)
| Shot size | Top of head (% of frame height) | Middle 50% |
|---|---|---|
| Close-up | **27%** | 27–28% |
| Medium | **38%** | 35–43% |
| Wide | **46%** | 43–53% |

- **No measured head is ever cut by the top of the frame** (0 of 85). Even close-ups keep the whole head in frame, with about a quarter of the frame as sky or set above it.
- This is very different from live-action vertical video, where close-ups crop the forehead. Here, **the head shape is the brand**, so it is always shown whole.
- With the caption at about 70% and head tops at 27–46%, the face always sits between the top of the frame and the caption. The eye travels face → caption → face in a short vertical loop.

## 3. Do characters wear the opposite colour to the background? **No (correction)**
The clothing colour (85 torso samples) was compared with the average colour of the background around each character (the character box and caption band were excluded).

| Measure | Result |
|---|---|
| Colour difference, clothing vs background (LAB ΔE) | median **71** (91% are above 30, a clearly visible difference) |
| Hue difference, coloured clothing only (n = 58) | median **39°** |
| Near-complementary (>120° apart) | **17%** |
| Same hue family (<30° apart) | **38%** |
| Clothing brighter than the background | 58% (and 67% differ in brightness by more than 15 points) |

**Characters stand out by brightness and saturation, not by opposite hue.** A navy guard in a blue prison and a red cashier in a warm shop are both common.

The earlier statement in `character_deep_dive.md` (the lead wears the "complement" of the set) was **wrong and has been corrected** there. The real rules:
1. The white head is always brighter than the scene (+41 L, measured in pass 3).
2. Thick dark outlines (next section).
3. Clothing is at least clearly different in brightness or saturation, even when the hue matches the set.

## 4. Line hierarchy: characters vs sets
Thin dark lines were measured in shots **with no characters** (pure set and prop shots) and compared with the character outlines (pass 1).

| | Line thickness (px, 720-wide frame) |
|---|---|
| **Character outlines** | **median 7.5 px** (about 5% of head width) |
| Set and prop lines (all videos) | **1.9–3.3 px** (median ≈2) |

**Characters get lines about 3–4 times thicker than the world.** This is a deliberate visual hierarchy: the eye finds the figure first, even in busy scenes (army crowds, prize halls, coaster lattices).

Line *density* in the sets varies a lot: from 0.75% of pixels (Pink Prison, smooth walls) to 6.3% (Roller Coasters, track lattices). That depends on the content, so it is not a style difference.

By eye, there are two set treatments:
- **Toon-outlined sets** with flat colours: Storm Oil, Window, Cashiers, Burglar, Job Japan, Grave Bell, Brain, Second Draw, Random Numbers.
- **Softer, more realistic 3D sets** with lighting, grass and sky: Instinct, Roller Coasters, Railroads, Cart, partly Pink Prison.

Both treatments have 10M+ hits, so **the set style can vary as long as the characters keep their thick outlines**.

## 5. Character kit (by eye, all 14 videos)
| Part | Rule |
|---|---|
| Head | a perfect circle, white or cream, flat fill, thick dark-purple outline (#231421) |
| Eyes | template position (0.31 apart, 0.42 down); oval with a lid, or dots |
| Brows | separate arcs; the main emotion carrier |
| Nose | never |
| Mouth | only when speaking or reacting |
| Facial hair | mustache = authority, schemer or older man (sheriff, captain, rail boss, buried man, Eddie, the Japan boss) |
| Headwear | about half of all leads and most authority figures wear one: chef hat, bicorne, police cap, cowboy hat, bowler, top hat, beanie, cap, headband, helmet. **The hat is the job label.** |
| Hair | a simple cap shape (bowl, bun, side-part), so the head silhouette stays round |
| Body | bean torso in uniform colours, black stick limbs, about 3–3.5 heads tall |
| Hands | small round ends; props float beside them rather than being gripped |

## 6. New rules
1. **Use one face template:** eyes 0.31 of head width apart, 42% down, centred. Change only the brows and mouth.
2. **Never crop the head.** Head top at about 27% (close-up), 38% (medium) or 46% (wide) down the frame.
3. **Contrast comes from brightness, not opposite colours.** White head brighter than the scene, and clothing clearly lighter or more saturated than its surroundings.
4. **Character outline about 7.5 px, set lines about 2 px** (at 720-wide). Keep the 3–4× line hierarchy.
5. **Hat = job, mustache = authority.** Keep the head silhouette round.

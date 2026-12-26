# Ricks Clips – character build, colour, outline, turning, mistakes, and buildings (11 Shorts)

**Method.** An automatic detector found round, light-filled shapes enclosed by a dark outline in 2 frames of every shot. I checked each detection by eye and kept **85 confirmed character heads** from 10 of the 11 videos. The 41 props it also caught (portholes, plates, clocks, glasses) were removed. In *Railroads* no head passed the checks: those heads sit against busy textured backgrounds. For every confirmed head I measured brightness, tint, shading, outline thickness and colour, shape and size. Body build, turning, mistakes and buildings were checked by eye on full-resolution crops, 10-frames-per-second strips, and contact sheets of all 295 shots.

Files:
- `character_heads.jpg` – gallery of all 85 measured heads, labelled with brightness (L) and outline thickness (o)
- `character_head_measurements.csv` – one row per head, every measurement
- `character_closeups.png`, `character_turning.png`, `character_issue_examples.png` – example images

---

## 1. Character build (the "Ricks Clips" model) *(observed and measured)*
| Part | Design |
|---|---|
| **Head** | Large round or egg-shaped head (roundness 0.79, width/height ratio ~0.74). **Plain white fill.** Usually no nose and no ears. |
| **Face** | Two dot or oval eyes (sometimes half-lidded and "sleepy", sometimes glasses), thick dark eyebrows that carry most of the expression, a simple line or open mouth (teeth drawn as a grid when grinning). Moustaches and blush are added as separate shapes. |
| **Hair / hats** | Coloured shapes on top of the head with their own outline. **Hats and caps are textured 3D objects** with stitching and shading (red cap, sheriff hat, chef hat, bicorne, police cap), so they look more solid than the flat face. |
| **Body** | Small rounded-capsule torso in clothing colours (with a tie, apron or vest), **stick arms and legs drawn as single thick dark lines**, small simple hands and feet. |
| **Proportions** | About **3–3.5 heads tall**: the head is roughly 30% of the total height. A chibi build, so the face stays readable even in wide shots. |
| **Size on screen** | Median head width = **19% of frame width** (10th–90th percentile 11–33%). |
| **Where the head sits** | Head centre at a median of **45% down the frame** (39–56%). Above the captions at 70%. |
| **Identity** | Each role is marked by **hat / hair / one clothing colour**: chef hat, bicorne, sheriff hat and sunglasses, striped engineer cap, bowler hat, nightcap, red cap, black mask, grey hair and tie, orange curly hair. The same base body is reused for everyone. |
| **Consistency** | **No off-model characters found:** within each video every character keeps the same hat, hair, colours and proportions across all their shots (checked on every shot sheet). |

## 2. Character brightness & colour (measured on 85 heads)
| Measure | Value | Meaning |
|---|---|---|
| Head brightness (L, 0–100) | **median 93** (10th–90th percentile 68–97) | Near-white |
| Brightness variation inside the head | median 10 | This is mostly the face features; the fill itself is flat |
| Shading top vs bottom | **+1 L** (10th–90th percentile −3.5 to +5) | **Basically no light gradient (flat shading)** |
| Tint | neutral overall (a +2.3, b −1.0); 11 heads blue-tinted, 12 warm, 15 pinkish | A few videos tint characters with the scene light (*Pink Prison* pink/blue, *Grave Bell* warm, *Job* blue/pink) |
| **Head vs scene brightness link** | **correlation 0.13** (almost none) | **Characters stay bright even in dark scenes:** heads average 91 in the darkest scenes and 95 in normal ones |

**What this means:** the characters are lit almost independently of the set. They are flat white faces that "glow" on top of dark, moody backgrounds. That is why they always stand out and stay readable on a small phone screen. The downside is covered in section 5.

Per video (median head brightness): *Instinct* 82 · *Storm Oil* 97 · *Window* 50 (one head, lit by neon) · *Pink Prison* 88 · *Grave Bell* 89 · *Coasters* 93 · *Cashiers* 91 · *Burglar* 95 · *Brain* 80 · *Job* 64 (tinted).

## 3. Outline (measured)
| Measure | Value |
|---|---|
| Colour | **Very dark purple-brown, about #231421 (RGB 35, 20, 29). Not pure black**, which keeps it softer next to colours |
| Thickness | median **7.5 px** at 720p (10th–90th percentile 4–16 px) |
| **Scaling** | Thickness **scales with character size** (correlation 0.81): **about 5.3% of head width.** Small far-away heads ≈ 5 px, big close-ups ≈ 14 px |
| Look | Clean, smooth, slightly varying line weight like inked vector art; closed around every part (head, hair, hat, body, limbs) |

**What this means:** because the line scales with the character instead of staying a fixed screen width, a character looks the same drawn object at every distance, like a 2D drawing moved closer and further away *(inferred)*. **No broken or missing outlines were found** in any close-up checked.

## 4. How characters turn (`character_turning.png`)
- **Turns are done with a "face slide".** The round head keeps the same outline, while the eyes, brows and mouth slide across it toward the edge. Then the face disappears completely for the back view (a plain head, as with the burglar's black mask at 0.0–1.0 s). In between, the 3/4 views just show the features shifted to one side *(observed at 10 fps)*.
- **A full front-to-back turn takes about 0.3–0.4 s (3–4 frames at 10 fps).** It is quick, so no in-between drawing is held long enough to look odd.
- The **body silhouette barely changes** during a turn (capsule torso, stick limbs), so no profile body drawing is needed.
- Most shots use **front or 3/4 views facing the camera**, even from high and low angles. Characters are posed toward the lens, which keeps the faces readable.
- **Why it works:** a round head with no nose or ears looks right from any direction. Only the face has to move, which keeps the animation cheap and very consistent.

## 5. Mistakes and weak points found
| # | Issue | Where (examples) | How bad | How to fix |
|---|---|---|---|---|
| 1 | **Dissolve ghosting:** two characters overlap semi-transparently during cross-dissolves | 89 dissolves × ~0.36 s = **~32 s of double exposure (5% of all runtime)**, e.g. *Burglar* 2.75 s (two burglars overlapping), 5.6 s (dad ghosted over the ruler) | Medium; it looks messy for a few frames | Keep dissolves under 6 frames, or dissolve only between shots where the subject sits in a different spot; or use the camera-travel transition instead |
| 2 | **Lighting mismatch:** white faces don't darken in night or dark scenes (correlation 0.13) | *Instinct* rainy-night finale, *Brain* dark room, *Window* alley | Low–medium; it's a style choice, but they can look "pasted on" | Add a slight tint or darkening to characters from the scene light (−10 to −20 L at night), or a rim light matching the scene colour, as *Pink Prison* and *Job* already do |
| 3 | **Style clash:** flat 2D characters inside near-photoreal 3D sets | *Instinct* (realistic grass, haze), *Roller Coasters* | Low–medium | Push the sets toward toon shading, or give characters a cast shadow and slight ambient colour |
| 4 | **Weak or missing contact shadows:** characters can look like they float | Many wide shots (e.g. *Instinct* man on the grass, *Railroads* engineer on the tracks) | Low | Add a soft dark ellipse under the feet or a projected shadow |
| 5 | **Object overlapping a face** | *Storm Oil* ≈20 s: the grappling hook's lines cross in front of the chef's face | Low (one shot) | Reorder layers or move the prop so faces stay clear |
| 6 | **Caption over a character** | Only **1 of 85** measured heads sits in the caption band (*Storm Oil* shot 7); seen by eye in *Grave Bell* 5.5 s ("coffin" over the buried man) and *Cashiers* 23.3 s (next to the face of the man lying in bed) | Low (rare) | When a face must be low in frame, move the caption up for that shot, or frame the face higher |
| 7 | **Very large heads get cut off at the frame edge** in tight close-ups | *Job* 52 s, *Coasters* close-up | Very low; intentional for impact | Fine as a punch moment; avoid cutting off the eyes |

Nothing found: off-model characters, broken outlines, wrong colours between shots, or flicker. The character work is very consistent.

## 6. Buildings & environment types *(observed)*
| Video | Environment type | Build style |
|---|---|---|
| Instinct | Rural farmland, two-lane highway, small-town main street (brick storefronts, sheriff's office), factory chimney | **Near-photoreal 3D** (grass, haze, clouds) |
| Storm Oil | Wooden sailing ships (decks, masts, rigging), galley with portholes, open sea | Stylised 3D, painterly toon textures |
| Window | Japanese back-alley (concrete, AC units, neon), pachinko hall, prize counter | Stylised 3D with neon lighting |
| Pink Prison | Cinder-block prison (barred windows, cell doors, 2-tier "POD C"), lab, farmland from the air | Stylised 3D, clean flat colours |
| Railroads | Desert canyon, timber trestle bridge, Victorian station with glass roof, wooden passenger car | Stylised 3D, strong textures |
| Grave Bell | 1800s frontier town (clapboard houses, porches, picket fences), graveyard, cabin interiors, underground cutaway | Painterly toon 3D |
| Roller Coasters | Early-1900s amusement park (coaster, ferris wheel, booths), countryside road | Semi-realistic 3D |
| Cashiers | Small-town bait-and-lotto shop (wood panelling, green walls), bedroom, highway, lottery office | Flat cel-shaded 3D with outlines |
| Burglar | American suburban house (siding, lawn), living room, checker-floor kitchen, bedroom | Flat cel-shaded 3D with outlines |
| Brain | Dim vintage room with swirl rug and single bulb, Edison's library | Moody stylised 3D |
| Job Japan | Modern Japanese office (drop ceiling, blue carpet, desks), windowless room, glass tower at night | Flat cel-shaded 3D with outlines |

Common build *(inferred)*: simple 3D-modelled sets (low-to-medium detail) with hand-painted or toon textures, strong lighting (sun, neon, bulbs, moonlight), and depth effects (haze, vignette, occasional background blur). Sets are dressed with **props that state the story in text** (signs, labels, calendars).

---

## How to build characters like this (checklist)
1. Round white head (~30% of body height), **no nose or ears**, dot eyes plus **thick brows for the expression**.
2. Capsule torso in one clothing colour; **stick limbs as thick lines**; one **hat or hair shape** to identify each role.
3. **Dark purple-brown outline (~#231421), about 5% of head width**, scaling with the character.
4. **Flat fill, no gradient.** Keep the head at L ≈ 90–97 so it pops, and add only a light scene tint at night.
5. Turn characters by **sliding the face across the head** (0.3–0.4 s), with the back view as a plain head.
6. Pose them **facing the camera**, head **at 40–55% of frame height**, clear of the captions at 70%.
7. Avoid the mistakes in section 5: short dissolves, contact shadows, no props crossing faces, a slight scene tint.

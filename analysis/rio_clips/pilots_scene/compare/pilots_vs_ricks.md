# Pilots' meal stills vs Ricks Clips (14 hits, 295 shot frames)

All 17 stills (16 shots, shot 16 split into 16a eat + 16b wink) measured with `tool/frame_check.py`, against the p10-p90 range of the middle frame of every shot in the 14 hits.

| Check | Ricks median | Ricks range | Ours median | Ours inside |
|---|---|---|---|---|
| Brightness L | 49.7 | 27-66 | 56.5 | 12/17 |
| Contrast (L std) | 21.3 | 15-27 | 26.9 | 6/17 |
| **Saturation %** | **47.4** | **30-64** | **21.4** | **2/17** |
| Main colour share | 0.50 | 0.39-0.63 | 0.51 | 11/17 |
| Black level | 7.2 | 1-16 | 4.0 | 16/17 |
| Clipped white % | 0.2 | 0-2.7 | 0.3 | 13/17 |
| Smooth gradients | 0.47 | 0.39-0.57 | 0.53 | 10/17 |
| Hard edges | 0.07 | 0.03-0.17 | 0.06 | 15/17 |
| Highlight warmth | 5.3 | -12-26 | 1.0 | 17/17 |
| Shadow warmth | -6.6 | -26-8 | -12.7 | 17/17 |
| Vignette | -14.6 | -36-3 | -9.1 | 13/17 |
| Grain | 0.82 | 0.5-1.4 | 0.59 | 13/17 |

## What is close
- Black lines, edges, white face, highlight/shadow warmth, grain: inside Ricks range on almost every still.
- Uniform navy, food colours, expressions (grin, teeth, sweat, wink) read clearly.
- Shot length plan (avg 1.63 s) is near Ricks (avg ~2.0 s, median ~1.7 s).

## Biggest gaps (by size)
1. **Colour is too grey.** Saturation 21% vs Ricks 47%. Only 2/17 stills inside. Cockpit walls are flat grey/beige; Ricks sets are full of strong colour (red, blue, orange, teal).
2. **Characters too big in frame.** Most of our shots are chest-up close-ups that fill 60-70% of the frame. Ricks mostly shows the character smaller inside a detailed place (medium/wide), and saves close-ups for reactions.
3. **Sets look empty / flat.** Ricks rooms are deep 3D with lots of props and strong directional light (sun beams, lamp pools, coloured light). Our cockpit back wall is plain grey with a beige door.
4. **Too much contrast** in cockpit close-ups (27 vs 21): black outlines + navy uniform on a light grey wall.
5. **Sky/outside shots blow out** (shots 2 and 5): 35-42% clipped white, brightness 90. Ricks skies are deep blue with clouds, never white.
6. **Outside nose shots (1, 3, 16b)**: half the frame is a blank white fuselage.

## Suggested fixes (not done yet)
- Re-colour the cockpit: deep blue-teal panels, warm orange seat leather, coloured screens glowing, sun beam through the window; target saturation 40-50%.
- Pull the camera back on 6-8 shots so the whole cockpit shows; keep close-ups only for 10, 12, 16b.
- Fill the back wall with props: circuit-breaker panels, coloured lights, headsets, a cap hook, coffee cups.
- Skies: deeper blue, lower exposure, clouds with shading (target clipped white < 3%).
- Outside nose: fill with sky and a bigger part of the plane, less flat white.

---
# Pass 2 (after fixes) + 2 new Ricks-style scenes

Changes: teal cockpit walls, tan-orange seats, blue carpet, wood door, coloured breaker lights, mustard locker, red extinguisher,
yellow oxygen box, headset, warm sun patch on the back wall; two-shots moved inside (wide view, whole room);
cameras pulled back on shots 8, 9, 13, 16a; wink shot moved inside; alarm shot inside; skies deeper blue; sky seam line fixed in the engine.
New scenes: N1 airport stand (catering truck lifting the meal box to the door, tug, cones, terminal, both pilots small in front),
N2 cabin aisle (rows of passengers, attendant pushing a cart with a chicken tray and a pasta tray).

| Check | Before (17 stills) | After (19 stills) |
|---|---|---|
| Saturation inside Ricks range | 2/17 (median 21%) | 14/19 (median 37%) |
| Contrast inside | 6/17 | 10/19 |
| Brightness inside | 12/17 | 15/19 |
| Clipped white inside | 13/17 | 17/19 |
| Main colour share inside | 11/17 | 14/19 |
| Vignette inside | 13/17 | 19/19 |

Still behind: saturation median 37% vs Ricks 47%; contrast a little high on close-ups (black outlines on light walls);
galley + tray top views stay grey steel.

---
# Pass 3: Ricks colour match (`scripts/ricks_match.py`, last step of every scene script)

Palette measured on all 295 shot frames of the 14 hits vs our 18 stills (`palette_ricks_before_after.png`: Ricks / ours before / ours after).

| | Ricks | Ours before | Ours after |
|---|---|---|---|
| Lightness median | 45.6 | 59.7 | 47.3 |
| Deep shadows (L p10) | 7.4 | 18.6 | 10.5 |
| Grey pixels | 21 % | 35 % | 20 % |
| Blue share of colour | 35 % | 29 % | 35 % |
| Purple share | 12 % | 0 % | 11 % |
| Teal share | 1 % | 8 % | 0 % |
| Yellow-orange share | 12 % | 22 % | 13 % |
| Saturation % (frame_check) | 47 | 37 | 50 |

How: one smooth tone curve + one chroma curve for all stills (pooled quantiles, ours -> Ricks), teal pulled to blue,
yellow-orange pulled to orange, shadows tinted blue-purple, greys tinted cool lavender; white faces and black lines untouched.
Left: contrast a bit high (L std 28 vs 21) because the walls are now darker next to white faces.

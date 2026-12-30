# Pass 47: how the backgrounds are built (26 videos, 312 frames, 2026-12-29)

14 Ricks-style hits + 12 other story Shorts the user uploaded. 12 evenly spaced frames per video, all looked at by eye on contact sheets, 9 at full size.
Numbers: `background_measure.csv`, scripts `scripts/background_frames.py` and `scripts/background_measure.py`.
Limits: frames, not shots, so long shots count more; whole frames (people and captions included), so "calm area" is a little too LOW for them (captions add edges, our stills have none). Patterns only: this does not prove what brings views.

## 1. Numbers (median, 10-90 % range) and our three story pictures
| | Ricks 14 | Other 12 | Tree house | Train | Airport |
|---|---|---|---|---|---|
| Calm area, % of the picture with almost no detail | **28** (10-55) | 22 (6-45) | 8 | 8 | **5** |
| Edges, top third | 12 | 18 | 26 | 16 | 21 |
| Edges, middle | 26 | 35 | 36 | 50 | 43 |
| Edges, bottom | 19 | 20 | 43 | 33 | 22 |
| Different colours (of 512 boxes) | 64 (41-96) | 75 | 78 | 82 | 94 |
| Colour strength (chroma) | 28 (15-49) | 25 | 29 | 25 | 20 |
| Bright parts warmer than dark parts (b) | **+9** (-8 to +38) | +13 | -13 | -11 | -2 |
| Bottom third lightness | 42 (21-67) | 47 | 44 | 45 | 65 |
| Contrast | 69 | 71 | 71 | 71 | 82 |

Only 18 of the 312 frames are as busy as our airport picture. 
**Main finding ★★: our pictures are too busy, not too empty. The hits put detail in ONE zone and leave the rest calm.**

## 2. What the backgrounds do (by eye)
1. **Calm is not blank.** The calm part is a coloured wall, sky, snow, floor or water with a light patch or soft gradient on it. Never plain white.
2. **One detail zone.** Shelf, counter, window or machine sits beside or behind the person; wall above and floor below stay simple.
3. **Two or three main colours per place**, then one accent. Examples: yellow wall + teal kitchen + red phone; steel blue prison + one pink cell; orange cliffs + deep blue shade. The story object usually owns the accent colour.
4. **The person's clothes stand out from the wall behind** (teal on yellow, orange on cream, red on green).
5. **A light patch from a window** on wall or floor is the most common trick: slanted, warm, with the window bars in it.
6. **Warm light, blue shade.** Shadows are navy or violet, not grey or black.
7. **Night = one strong blue or violet over everything + one warm lamp or window** next to the action.
8. **Depth in 3 layers:** something soft and cut at the edge close to the lens, sharp person, softer paler background. In close-ups the background is clearly blurred.
9. **Far things lose colour and lines** (haze). Trees and hills far away are pale.
10. **Floors carry a big simple pattern** that shows depth: checks, boards, carpet diamonds, tiles with thin dark lines.
11. **Tilted rooms:** the camera looks a little up or down and rolls 2-5 degrees, so wall and ceiling lines run slanted. Rarely a flat front view.
12. **Thin dark lines on set edges**, thinner than on people. This ties flat people to a 3D room.
13. **Story clues live in the wall:** calendar, notes, photos, tally marks, a sign. (We draw no words or numbers: use pictures, objects, marks.)
14. **Outdoors:** one big sky with 2-4 clouds, one ground, one landmark. Real wear on walls (missing plaster, cracks, moss, tyre marks).

## 3. Ricks compared with the others
- Ricks: simpler, 2-3 colours, more calm area, deep blue nights, drawn lines on the sets.
- Others: more real-looking 3D textures, more props and crowds, more objects in the front, often without lines on the set. The bridge video is the busiest (calm 7 %), so busy can exist, but it is the exception.
- Same in both: contrast about 70, light range about 62, warm light, one landmark.

## 4. Mistakes in our pictures
- **Airport:** full ceiling of dark slats, window bars, washing line, sign, three lamps, seats, rug, cloth and tiles all fight. Floor too bright. Colours spread over the whole rainbow. No light patch from the big window. Camera straight on.
- **Tree house / train:** detail at the same strength everywhere; no calm place; bright parts are cold, not warm.

## 5. Checklist for every new background
- [ ] Calm area 20-35 % (wide shots with a crowd: 10 % or more), coloured, never plain white or blank
- [ ] One detail zone; the area right behind each face is calm
- [ ] 2-3 main colours + 1 accent on the story object
- [ ] Slanted warm window patch or lamp pool; blue-violet shade; bright parts warmer than dark parts (+3 to +30)
- [ ] 3 depth layers; far things paler and softer
- [ ] Camera a little up or down, 2-5 degree roll
- [ ] Bottom third darker than the middle, simple floor pattern
- [ ] One picture clue on a wall; some real wear
- [ ] Run `scripts/background_measure.py` before sending

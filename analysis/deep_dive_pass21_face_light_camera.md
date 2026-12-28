# Pass 21: face light (tone) and camera, measured shot by shot (all 14 hits)

**Method.** `scripts/shot_light_camera.py` looks at every shot (380 shots, 3 frames each = 1,140 frames). In each frame it finds the head (round, flat-filled, ringed by a dark outline, with eyes inside) and measures:
- the face colour (Lab)
- the whole-scene colour
- how much darker the bottom of the head is than the top (face shading)
- head position and size

The automatic detector still picks some windows, bells and lamps, so **every detection was checked by eye** on close-up crops. **87 shots with a correct face** are kept (`verified` column in `shot_light_camera.csv`). Each shot is also matched to its location and light label from the pass 18 timeline.

Because the heads are drawn white, **the measured face colour is the colour of that shot's light**: the head works like a photographer's grey card.

## 1. Face brightness and tone: what changes, and when
| Finding | Measured |
|---|---|
| **The face stays bright even in dark scenes** | Face L median **91** (IQR 86–97). Scene L median **49**. The face is about **42 L brighter** than the scene. The two correlate only 0.36, so night shots keep the face at L 90+ (e.g. "night (blue)" face L 96). |
| **The light changes the face's COLOUR, not its brightness** | Face tint b (blue− / yellow+) ranges −30 to +44, median +6 (slightly warm). Warm interiors b +15 to +23. Blue boards and night b −9 to −13. Violet nights a +15 / b −20. |
| **The tone stays fixed inside a shot** | Median change from the start of the shot to the end is **0.6 L**. Only 2 % of shots change more than 8 L. |
| **The tone jumps at the cuts** | Face colour change between consecutive face shots: median ΔE **8–11**. **27 % of cuts change by more than 15 ΔE**. It happens even in the **same location** (75th percentile ΔE 20), so the light is **re-graded for each camera angle**. |
| **Big tone changes mark story beats** | Brain: warm brown "fall asleep" → **cold blue dream** (ΔE 53). Grave Bell: peach day → **lavender night** (ΔE 32–48) → warm again. Cashiers 12: pink-red light on the "winner" moment (L 75). |
| **The face is NOT shaded** | Top minus bottom L median **−0.2** (IQR −1.8 to +0.1). The light tints the whole face evenly. The 3D look comes from the set, light streaks (Grave Bell 16 and 25) and the outline, not from shading on the face. *This corrects pass 20 gap #3 ("soft 3D lighting on the character"): for the face it is a flat tint per shot.* |

**5 face-light presets** (clusters of the 86 lit faces; the purple-skinned Railroads 11 character is left out) are in `my_character/face_light_presets.json` and shown on Milo in `milo_face_light.png`:

| Preset | Face Lab | Scene L | Shots | Typical labels |
|---|---|---|---|---|
| neutral day | 97 / +1 / +2 | 57 | 39 | day, warm interior |
| soft warm | 91 / +6 / +13 | 48 | 26 | low warm lamp, day |
| warm lamp | 87 / +7 / +26 | 41 | 12 | warm night interior |
| violet night | 83 / +15 / −20 | 34 | 6 | night, dawn |
| cool blue | 72 / 0 / −13 | 46 | 3 | blue/cork board, night |

## 2. Camera and the character (verified face shots)
| Finding | Measured |
|---|---|
| Where the face sits | Centred: x **0.50** (IQR 0.42–0.57), y **0.44** (0.37–0.49), so slightly above the middle (room for captions below) |
| Framing of face shots | Medium **48 %**, close-up (head > 44 % of width) **41 %**, wide **10 %** |
| The face grows during the shot | Head size change start→end: median **+17 %** (IQR −1 % to +51 %). Push-ins win. |
| Camera vs character (49 shots measurable) | Both move: 20. Camera follows the character: 11. Push/pull with the face held in place: 11. Character moves, camera still: 5. Locked off: 2. **The frame is almost never still.** |

## 3. Rules to copy
1. Draw the head white, then **tint the whole head with the shot's light colour**. Keep face L about 85–97 even at night, and never shade the face.
2. **Pick one light per shot.** Change it at the cut, not during the shot. About 1 in 4 cuts should shift the tone clearly (ΔE > 15), even in the same room.
3. Use a **big tone flip** (warm ↔ cold/violet) for a story turn: sleep/dream, day/night, the reveal.
4. Keep the face near the centre, a little high. Push in (+15–50 %) or follow the character, and avoid a locked camera.

Files:
- `shot_light_camera.csv` (380 shots)
- `face_tone_by_shot.jpg` (verified faces in order, each with its measured colour and the ΔE jump)
- `face_light_chart.png`
- `scripts/face_light_presets.py`

# Pass 32: Ricks-style wave, and Ricks clarity / levels on every scene

## How Ricks draws water
Source: Storm Oil sea shots, `rio_clips/ricks_storm_waves_reference.jpg`.
- **No black outlines on the water.** Characters and props have outlines; water never does.
- **Colour:** bright blue. Light cyan at the top of each wave, deep blue at the bottom.
- **Depth:** storm sea is stacked wave ridges, one behind another.
- **Foam:**
  - a thin light line along each crest;
  - a few white streaks sliding down the face;
  - small flat lace patches near the top;
  - flat white slashes on calm water.
- **Extras:** small sparkles on the water, and rain streaks in storms.

Our old wave was one flat dark-teal wall with puffy outlined foam and hard vertical streaks. It now follows all of the above (`wave_tex`, `wave_layers`, `sea_tex`, storm rain in `rio_3d_tsunami.py`).

## Clarity, colour and levels
Measured with `scripts/look_compare.py` on 196 Ricks frames (14 per video, caption band hidden).

| Measure | Ricks p25–p75 | Ours before | Ours now |
|---|---|---|---|
| Darkest 1% (L) | 4–12 | 23–28 on the train set (hazy) | 5–11 |
| Brightest 1% (L) | 87–97 | 98–100 (faces and clouds blown out) | 94–96 |
| Clarity (local contrast) | 7.7–15 | 11–15.5 | 10–16 |
| Sharpness | 325–963 | mostly inside | mostly inside (day wide shot too sharp from texture grain) |
| Saturation | 36–56% | | 39–50%. The storm shot (E3) is still 70%: deep blue reads very saturated. |

What we learned:
- Ricks pictures look clear because of deep darks plus no clipped whites. The face tops out around L 93, not pure white.

`ricks_tone.levels()` now sets black at 0.07 and white at 0.95. `ricks_tone.match_final()` runs after bloom, vignette and grain on all three sets (day, train, tsunami).

## How Ricks keeps colour and brightness consistent
Measured inside one video, shot to shot (median over the 14 hits):

| What changes | Spread between shots |
|---|---|
| Brightness | 12 |
| Tint (yellow–blue) | 15 |
| Tint (red–green) | 7 |

He does change mood between scenes. But each situation always gets the same recipe: contrast around 20–23 everywhere, plus the per-situation tone in `tone_by_situation.csv`. So the same kind of scene always looks the same across videos. We follow that by grading every shot with its situation.

# STYLE.md — Ricks Clips look, measured (14 hit Shorts)
All 14 hit Shorts (10M+ views; you said ten, I used all 14). Colour, light and camera: every frame. Line weight: 1 frame per second (2 per second for heads). Raw numbers: `style_numbers.csv`.
★★★ = checked by eye, ★★ = automatic plus a spot check, ★ = automatic only.

## 01 Colour ★★
L = lightness 0–100 (Lab). Sat = mean saturation 0–100. Warmth = yellow-minus-blue balance (+ warm, − cool). Colourful = colourfulness score. Top = most common main colour.

| Video | L | Sat | Warmth | Colourful | Top 3 main colours |
|---|---|---|---|---|---|
| Brain | 26.5 | 47.99 | 9.45 | 17.11 | #140c0d #150d0d #271f1a |
| Burglar | 58.73 | 44.39 | 0.77 | 37.78 | #d1d3dc #cdcab6 #e2d1d2 |
| Cart | 47.11 | 38.08 | 4.21 | 27.83 | #241f32 #443541 #231f32 |
| Cashiers | 56.19 | 44.59 | 2.17 | 35.36 | #d2d3db #d2d2da #47adc6 |
| Grave Bell | 43.86 | 51.92 | -3.15 | 34.97 | #edbbb3 #2a2d4a #331f31 |
| Instinct | 45.95 | 27.92 | 3.67 | 21.14 | #1d1b1d #b0bed4 #1b1a1f |
| Job Japan | 56.85 | 42.4 | -7.05 | 36.32 | #e3e5ea #e2e4ea #e5c3b0 |
| Pink Prison | 55.74 | 36.8 | -1.6 | 24.0 | #30495c #f09dbb #3d5b78 |
| Railroads | 49.7 | 48.49 | 11.03 | 34.47 | #6f4738 #da7630 #bac4e2 |
| Random Numbers | 62.89 | 37.83 | 20.77 | 25.43 | #d0bca1 #f5c98b #d5b892 |
| Roller Coasters | 45.22 | 49.41 | -11.49 | 34.69 | #386fce #2a72cf #2b73d0 |
| Second Draw | 46.37 | 47.83 | 3.0 | 31.53 | #2889f8 #2a8bf8 #0a1240 |
| Storm Oil | 44.87 | 63.38 | -6.02 | 39.77 | #373b62 #321c22 #422926 |
| Window | 36.71 | 50.33 | 4.19 | 26.22 | #dbc0a9 #dbc0aa #dcc1aa |
| **Median** | **46.74** | **46.21** | **2.58** | **33.0** | **—** |
| Range | 26.5–62.9 | 27.9–63.4 | -11.5–20.8 | 17.1–39.8 |  |

**Targets:** frame L about 47 (45–63; only dark or night videos go lower, e.g. Brain 26). Saturation about 46. Warmth about +3 overall (warm sun, cool shadows). Colourfulness about 33. Each video has 1–2 signature colours (Roller Coasters blue, Pink Prison pink, Random Numbers gold).

## 02 Line weight ★★ (heads checked by eye on 7 crops)
Character outline = dark stroke round the white face, as % of head width. Set lines = median width of all thin dark strokes in the frame, in px at 1080 wide (captions masked out).

| Video | Character outline (% head width) | Set lines (px @1080) |
|---|---|---|
| Brain | 3.63 | 4.0 |
| Burglar | 3.68 | 2.8 |
| Cart | 3.23 | 4.0 |
| Cashiers | 4.17 | 5.8 |
| Grave Bell | 3.69 | 6.0 |
| Instinct | 3.41 | 6.0 |
| Job Japan | 4.01 | 4.0 |
| Pink Prison | 3.18 | 4.0 |
| Railroads | 3.57 | 2.0 |
| Random Numbers | 3.4 | 2.0 |
| Roller Coasters | 2.95 | 4.0 |
| Second Draw | 2.8 | 4.0 |
| Storm Oil | 4.04 | 4.0 |
| Window | — | 4.0 |
| **Median** | **3.57** | **4.0** |
| Range | 2.8–4.2 | 2.0–6.0 |

**Targets:** character outline about **3.6% of head width** (a 300 px head gets a ~11 px line). Set lines thin, about **4 px at 1080**, so characters always read bolder than the world (matches pass 16: ~7.5 px character, ~2 px set).
Notes: the head finder needs a white-face plus dark-ring check. Hair and hats touch the ring and push some values up. Set-line widths come in 2 px steps (source pixel grid). Window has no usable face frames.

## 03 Light ★★
Contrast = spread of L. Clipped = % pixels at L > 97. Deep shadow = % pixels at L < 8. Highlight / shadow b = yellow (+) or blue (−) of the brightest 15% and darkest 15% of pixels.

| Video | Contrast | Clipped % | Deep shadow % | Highlight b | Shadow b |
|---|---|---|---|---|---|
| Brain | 20.14 | 0.04 | 24.47 | 11.0 | 0.9 |
| Burglar | 20.73 | 3.19 | 2.05 | 4.2 | -16.4 |
| Cart | 18.29 | 1.34 | 3.33 | 9.3 | -1.1 |
| Cashiers | 19.34 | 1.37 | 3.17 | 1.8 | -10.7 |
| Grave Bell | 18.65 | 0.26 | 3.42 | -3.3 | -13.6 |
| Instinct | 19.29 | 0.75 | 3.91 | 7.1 | 1.3 |
| Job Japan | 18.88 | 2.1 | 2.14 | — | -23.2 |
| Pink Prison | 17.36 | 2.33 | 1.89 | — | -10.9 |
| Railroads | 18.72 | 1.42 | 0.85 | 1.7 | -4.7 |
| Random Numbers | 17.76 | 0.56 | 0.11 | 20.6 | 11.4 |
| Roller Coasters | 16.46 | 0.79 | 4.06 | -6.6 | -9.8 |
| Second Draw | 19.96 | 0.43 | 3.61 | 14.5 | -8.5 |
| Storm Oil | 20.92 | 5.0 | 6.11 | -14.0 | -17.5 |
| Window | 20.99 | 1.15 | 7.54 | 6.4 | -4.2 |
| **Median** | **19.08** | **1.25** | **3.38** | **5.3** | **-9.15** |
| Range | 16.5–21.0 | 0.0–5.0 | 0.1–24.5 | -14.0–20.6 | -23.2–11.4 |

**Targets:** contrast about 19 (soft). Almost nothing burnt: about **1.2% clipped**. A few real darks: about **3.4% deep shadow** ("dark places"). Split toning: highlights warmer than shadows in **12 of 12** videos, by about **10.2 b units** (warm sun, blue-violet shadows).

## 04 Camera move ★★ (optical flow, frames with tracking confidence > 0.3)
Moving = % frames with pan, zoom or roll. Push in / pull out = % frames zooming in / out. Pan only = sideways with no zoom. Speed = median pan speed (px/s). Roll = median roll speed (°/s).

| Video | Moving % | Push in % | Pull out % | Pan only % | Speed px/s | Roll °/s |
|---|---|---|---|---|---|---|
| Brain | 80.2 | 53.5 | 21.59 | 1.79 | 9.34 | 0.68 |
| Burglar | 80.93 | 54.48 | 19.76 | 4.17 | 14.11 | 1.17 |
| Cart | 83.74 | 48.78 | 28.03 | 4.19 | 16.65 | 1.89 |
| Cashiers | 70.67 | 43.65 | 15.82 | 1.5 | 4.75 | 0.81 |
| Grave Bell | 83.81 | 55.35 | 25.1 | 1.85 | 13.99 | 0.81 |
| Instinct | 80.93 | 50.81 | 20.98 | 3.03 | 9.55 | 1.47 |
| Job Japan | 91.9 | 65.84 | 23.58 | 1.49 | 17.72 | 1.08 |
| Pink Prison | 82.27 | 61.27 | 17.32 | 1.53 | 6.33 | 0.81 |
| Railroads | 79.59 | 49.72 | 22.15 | 4.14 | 20.59 | 2.7 |
| Random Numbers | 82.59 | 53.86 | 23.92 | 3.61 | 14.64 | 0.63 |
| Roller Coasters | 82.22 | 55.46 | 20.74 | 3.75 | 22.14 | 1.11 |
| Second Draw | 74.2 | 35.91 | 33.12 | 3.15 | 17.0 | 1.17 |
| Storm Oil | 93.34 | 55.96 | 24.99 | 3.46 | 11.45 | 2.43 |
| Window | 96.37 | 76.61 | 15.25 | 3.63 | 6.22 | 0.69 |
| **Median** | **82.24** | **54.17** | **21.87** | **3.3** | **14.05** | **1.1** |
| Range | 70.7–96.4 | 35.9–76.6 | 15.2–33.1 | 1.5–4.2 | 4.8–22.1 | 0.6–2.7 |

**Targets:** camera moving in about **82%** of frames. Push-in is the main move, about **54%** of frames; pull-out about 22% (quick reveals). Pure sideways pans are rare (about 3%): travels come with a push. Slow drift about 14 px/s with a roll of about 1.1°/s.

## 05 Shot length ★★ (380 shots; windowed-change detector, ~97% precise / ~95% recall, checked by eye in pass 13)

| Video | Shots | Median s | Mean s | % ≥ 5 s | Longest s | Video s |
|---|---|---|---|---|---|---|
| Brain | 14 | 2.78 | 2.79 | 14.29 | 6.8 | 39.03 |
| Burglar | 27 | 1.8 | 2.16 | 3.7 | 6.43 | 58.33 |
| Cart | 39 | 1.4 | 1.71 | 2.56 | 5.27 | 66.8 |
| Cashiers | 26 | 1.7 | 2.22 | 3.85 | 11.13 | 57.7 |
| Grave Bell | 30 | 1.68 | 1.98 | 0.0 | 4.57 | 59.47 |
| Instinct | 32 | 1.5 | 1.86 | 3.12 | 5.3 | 59.4 |
| Job Japan | 37 | 1.33 | 1.64 | 0.0 | 3.9 | 60.47 |
| Pink Prison | 26 | 1.92 | 2.51 | 7.69 | 8.6 | 65.2 |
| Railroads | 31 | 1.87 | 2.1 | 3.23 | 5.97 | 65.13 |
| Random Numbers | 17 | 2.6 | 2.77 | 5.88 | 10.53 | 47.07 |
| Roller Coasters | 28 | 1.78 | 2.26 | 3.57 | 6.27 | 63.13 |
| Second Draw | 29 | 1.3 | 1.93 | 0.0 | 4.87 | 56.03 |
| Storm Oil | 31 | 1.87 | 2.08 | 3.23 | 8.2 | 64.53 |
| Window | 13 | 2.77 | 3.46 | 15.38 | 10.1 | 45.0 |
| **Median** | **28.5** | **1.79** | **2.13** | **3.4** | **6.35** | **59.44** |
| Range | 13–39 | 1.3–2.8 | 1.6–3.5 | 0.0–15.4 | 3.9–11.1 | 39.0–66.8 |

**Targets:** about **28.2 shots per minute**. Median shot **1.8 s**, mean about 2.1 s. Only about 3% of shots last 5 s or more (one long shot per video, 4–11 s). Most shot changes are soft (dissolves, camera travels), so runs of 2–3 shots play as one move.
Note: the tips video (pass 43) says "about half the time one long shot of 5 s+". These numbers disagree: single shots of 5 s+ are rare. The joined travels likely explain the claim.

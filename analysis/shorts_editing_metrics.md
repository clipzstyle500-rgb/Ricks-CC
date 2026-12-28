# Ricks Clips – editing & camera metrics (11 Shorts)

Measured automatically from the 720p files (30 fps): frame-by-frame scene-change detection + optical-flow camera-motion tracking (caption band masked out). See "Method & accuracy" at the end.

## Averages across all 11

| Metric | Value |
|---|---|
| Total runtime | 638 s |
| Shots per video | 26.8 |
| Avg shot length | **2.16 s** (median 1.74 s) |
| Shot length range | 0.23 – 11.13 s |
| Shots under 1.5 s / 1.5–3 s / over 3 s | 41% / 37% / 22% |
| A new shot every | 2.16 s |
| Camera travels to the next thing (push/pull/whip into next shot) | 165 total = 15.0 per video (58% of transitions) |
| Fades / cross-dissolves | 89 total = 8.1 per video (31% of transitions) |
| Hard cuts | 30 total = 2.7 per video (11% of transitions) |
| Fades to black/white | 0 (none used) |
| Camera moves (all) | 41.8 per video = **one every 1.39 s** (43/min) |
| Time the camera is moving (inside shots) | 58% |

## Per video

| Video | Len (s) | Shots | Avg shot (s) | Median | Shortest–longest | Hard cuts | Fades/dissolves | Camera travels | In-shot moves | Camera moves every (s) | % time moving |
|---|---|---|---|---|---|---|---|---|---|---|---|
| The Instinct That Makes You Crash | 59 | 32 | 1.86 | 1.5 | 0.67–5.3 | 13 | 2 | 16 | 30 | 1.29 | 50.6% |
| Why Sailors Carried Storm Oil | 65 | 31 | 2.08 | 1.87 | 0.46–8.2 | 5 | 7 | 18 | 29 | 1.37 | 59.1% |
| The Window That Breaks Japans Gambling Law | 45 | 13 | 3.46 | 2.74 | 1.3–10.1 | 0 | 11 | 1 | 14 | 3.0 | 80.8% |
| The Pink Prison Cell Experiment | 65 | 26 | 2.51 | 1.93 | 0.7–8.6 | 1 | 9 | 15 | 32 | 1.39 | 62.4% |
| Why Perfect Railroads Dont Work | 65 | 31 | 2.1 | 1.87 | 0.5–5.97 | 2 | 6 | 22 | 32 | 1.21 | 52.5% |
| What the Grave Bell Really Meant | 60 | 30 | 1.98 | 1.67 | 0.47–4.54 | 0 | 9 | 20 | 35 | 1.08 | 56.6% |
| This Shape Saved Roller Coasters | 63 | 28 | 2.26 | 1.79 | 1.0–6.24 | 3 | 8 | 16 | 28 | 1.44 | 59.9% |
| Why Cashiers Keep Winning The Lottery | 58 | 26 | 2.22 | 1.7 | 0.54–11.13 | 1 | 6 | 18 | 21 | 1.48 | 39.0% |
| The Burglar Who Only Moved Furniture | 58 | 27 | 2.16 | 1.8 | 0.46–6.43 | 2 | 12 | 12 | 28 | 1.46 | 60.0% |
| Your Brains Secret Idea Zone | 39 | 14 | 2.79 | 2.79 | 0.53–6.8 | 1 | 8 | 4 | 16 | 1.95 | 54.7% |
| The Job Nobody Wants in Japan | 60 | 37 | 1.64 | 1.33 | 0.23–3.9 | 2 | 11 | 23 | 30 | 1.14 | 64.7% |

## Type of in-shot camera moves (all 11)

| Move | Count |
|---|---|
| zoom in | 107 |
| zoom in + pan (up/down) | 47 |
| zoom in + pan (side) | 46 |
| zoom out + pan (side) | 25 |
| zoom out | 20 |
| zoom out + pan (up/down) | 14 |
| pan (side) | 14 |
| drift | 11 |
| pan (up/down) | 11 |

## Method & accuracy

- **Shot boundary**: big change between frames 6 before / 6 after (pixels + colour histogram).
- **Camera travel**: boundary where the tracked camera motion is fast (pan > ~10 px/frame at 720p, or zoom > 2%/frame) for at least 6 frames around it – the camera physically flies/pushes/whips into the next shot.
- **Hard cut**: change happens in 1–2 frames with no fast camera motion.
- **Fade/dissolve**: change spread over 3+ frames (these Shorts use quick ~0.2–0.5 s cross-dissolves; no fade to black/white was found).
- **In-shot camera move**: slow pan / zoom (Ken Burns style) lasting ≥ 0.33 s inside a shot.
- Accuracy: checked by eye on contact sheets of 2 videos; counts are good to roughly ±10%. Two boundaries < 0.4 s apart are merged into one, so very fast double transitions are slightly under-counted. The full per-transition timestamps are in `shorts_editing_timeline.json`.

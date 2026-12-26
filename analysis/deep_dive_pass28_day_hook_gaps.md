# Pass 28: what Milo still misses vs Ricks, plus a day hook set with a 911-style car

All numbers come from the 14 hits (380 shots, `scene_inventory.csv`, `shot_light_camera.csv`, `first_3_seconds.csv`).

## Gaps found, with numbers
| Area | Ricks (hits) | Milo before | Fix in this pass |
|---|---|---|---|
| Day vs night | ~60% of shots are day, scene L ~50 | night and storm only | new Set C sunny street (`milo_3d_day.py`) |
| Shot-1 hook | character doing an odd action with a hero prop in frame 1 | slow crane-in | C1: low angle, the car's lamp fills half the frame, Milo waving |
| Effects | 62% of shots have one (speed lines, sweat, dust, flash) | rain only | speed lines, dust, sweat drop, sun flare |
| Hero props | 1–2 hero props + ~2 set details per shot | few | car, cones, palms, cafe tables, news stand, bench, cat |
| In-world text | ~47% of shots | some | CAFE/GELATO/PARTS/NEWS signs, MILO 1 plate |
| People | 2+ characters in only 17% of shots; crowds in just 4% | 1 | 3–8 background people, never crowding the hero |
| Face light | face L 86–97, warm (b +13..+29) | grey-blue | cream face, L ~90 |
| Limbs | about 0.045 of head size | 0.03 | 0.042 for Milo, 0.045 for extras |
| Colour | saturation p10 30% | 28–30% | ×1.3 saturation; now inside the range |

## frame_check on the day stills
- C1: 11/12 (the white clouds and the lamp clip a little)
- C2: 11/12 (smooth-gradient pixels 0.57, right on the edge)
- C3: 11/12 (smooth-gradient pixels 0.57, right on the edge)
- C4: 12/12

## Car
A classic rear-engine sports coupe *style*, drawn from scratch:
- round lamps up on the front fenders;
- raked screen and a fastback;
- wide rear hips and engine-lid louvres.

It has no maker logo or name. The plate reads **MILO 1**.

## Still missing
- **Voice and sound:** waiting on the user's OK for credits.
- **Captions:** off until the user asks.
- **Day video:** the day set has not been rendered as a video yet. The user said "not render now".

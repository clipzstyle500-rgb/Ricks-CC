# Pass 26: real camera movement (after the user rated the test clip 1/100)

The user said: "Very very bad, no camera movement." That was right. Test clip v1 zoomed a **flat picture**, so nothing in
the frame moved against anything else.

## New measuring tool (same tool for Ricks and for us)
`scripts/camera_measure.py` takes every frame pair at 180×320. It fits one global camera move (pan, zoom, roll). Then it
takes what is left in the dense optical flow after that fit: this is **parallax plus character motion**. That
leftover is the thing a flat zoom can never have.

The old per-shot numbers (`per_shot_from_frames.csv`, e.g. "zoom 35 % per shot") came from a noisy tracker. With this
fit, Ricks zooms only about **6 % per shot** (median). Zoom size was never the problem.

`scripts/camera_summary.py` turns the per-frame numbers into per-video numbers (`camera_measure/_summary.csv`).

## What Ricks really does (median of 14 videos; p25–p75)
| metric (px/frame at 180 px wide) | Ricks | v1 flat zoom | v2 3D camera |
|---|---|---|---|
| how much the picture moves (flow) | 0.64 (0.48–0.73) | 0.19 | 0.97 |
| parallax: near vs far | 0.25 (0.20–0.31) | **0.05** | 0.37 |
| camera speed, typical | 0.30 | 0.16 | 0.34 |
| camera speed bursts (p90) | 1.61 | **0.32** | 1.95 |
| frames with the camera moving | 50 % | 14 % | 55 % |
| frames with some roll | 19 % | **0.3 %** | 34 % |
| handheld shake | 0.014 | 0.003 | 0.019 |
| zoom per shot | 6.4 % | 8.7 % | 6.8 % |

- **52 % of Ricks shots have a speed burst**: about 0.3 s faster than 1.5 px/frame. These are crane moves, whips and travels.
  Inside a shot, speed peaks around 20–30 % of the way through and is lowest at the cut.
- Example frames are in `camera_measure/ricks_motion_examples.jpg`; the flow heat map is the right column.
  1. Crane-down dolly-in: the track in the foreground rushes past while the far trees barely move.
  2. Orbit round the character: the canyon wall slides behind him.
  3. A hand pushes a phone into the lens.
  4. The ship bobs while the water moves on its own.
- So the "camera feel" = **a 3D set + a flat 2D character standing in it + a moving camera**. It is not a big zoom.

## The fix: `scripts/cam3d.py` + `milo_3d_sets.py` + `milo_3d_clip.py`
- A small 3D engine:
  - a pinhole camera (position, look-at, roll, field of view);
  - a panorama sky;
  - textured 3D planes for floors, walls and the sea;
  - flat cut-outs for Milo and props, always facing the camera, just as Ricks does it;
  - 3D rain and dust;
  - depth fog and depth-of-field blur from real depth;
  - motion blur on fast moves (up to 7 samples per frame).
- Shots (10 s, 5 shots, about 2 s each):
  1. Crane-down dolly-in on a night street.
  2. Orbit arc while Milo talks.
  3. Milo pushes the ticket "PIER 9 · BOARD 2:00 AM" into the lens, then a whip pan with motion blur.
  4. Low truck on a ship deck in a storm: the ship rocks, lightning, rain.
  5. Push-in close-up with handheld shake, blink, then a smirk.
- Milo is animated in every shot:
  - the mouth track from a real hit;
  - blinks;
  - head slide/tilt turns;
  - arm gestures;
  - a body lean with the ship.
- Sound: synth music bed, rain, sea, street hum, a whoosh on the whip, 2 thunder cracks, a paper flick. Loudness −14.7 LUFS.

## Result
- Chart: `camera_measure/camera_ricks_vs_milo.png`.
- v2 now moves at least as much as Ricks on every camera metric. Speed, bursts, moving share, shake, zoom and pan sit
  inside the Ricks range.
- It is still about 1.5× **above** Ricks on flow, parallax and roll. The causes are the 3D rain, the rocking ship, and a
  10 s clip with no calm "hold" shots (about 30 % of Ricks shots are near-holds). In a full video, add calm holds
  between the moving shots.

## Still missing (honest)
- No voice: Milo's mouth moves with no words. A real voice needs TTS credits, and I'm waiting for the user's OK.
- The sets are flat-painted planes. Ricks sets are full 3D models with real light, so they are richer.
- No captions, per the user's instruction.

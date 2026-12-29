# Pass 24: My scenes vs Ricks Clips: what was bad and how it was fixed

Method:
- 13 hit frames were studied by eye: feet and shadows, camera, set, pose.
- `scripts/scene_compare.py` measured 70 hit frames (5 per video, mid-shot) against my v1 and v2 scenes.
  - The measures are colour count, corner darkness, saturation, detail per third and empty blocks.
  - Baseline: `scene_compare_baseline.csv`. Results: `scene_compare_v1_v2.csv`.
- Head size comes from the 87 verified shots in `shot_light_camera.csv`.

Outputs:
- `my_character/costume_scenes/compare_ricks_v1_v2.jpg`
- `scene_*_v2.png`
- `scripts/costume_scenes_v2.py`

## What was bad in v1 (and the evidence)

| # | Problem in v1 | What the hits do | Fix in v2 |
|---|---|---|---|
| 1 | **Big box-shaped shadow** on the floor | Characters cast almost **no shadow**, at most a faint soft smudge under the feet. Props get soft darkening at the base (13 frames checked). | Soft oval contact smudge only |
| 2 | **Milo too small**: head 0.26 of frame width | Head radius median 0.20 W, so the head is **~0.40 of frame width** (IQR 0.32–0.51) | Milo is 1.45× bigger, framed as a real medium shot |
| 3 | **Flat front camera**, centred horizon | A 3D camera: low and high angles, floors in perspective, small roll | Perspective floors, low angle (ship), high angle (street), corner view (barn), 2–4° roll |
| 4 | Set objects had **no outlines** | Thin dark ink outline on 3D set objects too (signs, rails, crates) | Every set shape gets a thin outline |
| 5 | **Too few colours**: 199–379 | Median 472 distinct colours | More coloured props: shop goods, awning, sail, digger, bucket, calendar. Now 286–490 |
| 6 | **Corners too dark**: vignette 19–41 L | Median 13 L | Lighter vignette. Now 4–20 L |
| 7 | Background as sharp as the character | Medium shots blur the background softly | Background blur (σ 2–2.5) |
| 8 | **Stick arms straight out** | Arms bend at the elbow to hold things | 2-part arms, prop held in the hand |

frame_check results (12 measures):

| Scene | v1 | v2 |
|---|---|---|
| Sailor | 10 | **12** |
| Detective | 8 | **11** |
| Builder | 10 | 10 |
| Farmer | 10 | 10 |

## Still not as good as the hits (honest)
- The hits' sets are real 3D renders with texture on every surface: rugs, wallpaper, pebbles, wood grain. Mine are code-drawn shapes, so they are flatter. To close this gap, use real 3D (Blender) or painted backgrounds.
- The hits mix framing: about 48% medium, 41% close-up and 10% wide. All 4 v2 samples are medium. A real video must mix them.
- The hits turn characters 3/4 and bend their legs when walking. Milo is still front-on.

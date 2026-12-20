# Pass 11: frame-by-frame tracking (every 33 ms, all 14 videos)

**Resolution:** the videos are 30 frames per second, so one frame = **33.3 ms**. That is the smallest step that exists. The picture does not change between frames, so finer tracking (for example 0.5 ms) is impossible.

**24,233 frames were tracked, with 27 measurements each:**
- **Camera:** pan x/y, zoom, rotation, tracking confidence.
- **Motion:** motion inside the scene, total frame change.
- **Light and colour:** brightness, contrast, saturation, warmth, hue, colourfulness, the 3 main colours (hex) and the main colour's share.
- **Picture:** sharpness, detail, visual-weight centre.
- **Context:** shot number, transition, and the word being spoken.

**Files**
- `frame_timeline/<video>.csv`: one row per frame.
- `per_shot_from_frames.csv`: 380 shots summarised from the frames (camera path, zoom, colours, words).
- `frame_barcodes_camera.png`: average colour of every frame plus camera speed and transitions for all 14 videos.
- `travel_easing_curve.png`, `camera_roll_check.jpg`.

## 1. How the camera moves, frame by frame
| Finding | Number |
|---|---|
| **Camera shake** (frame-to-frame jitter) | **0.025 px**: zero. A perfectly smooth virtual camera, never handheld |
| **Camera travel speed curve** | Ramps up over ~0.6 s, **peaks exactly on the switch frame** (6.1 px/frame, 5× normal), ramps down over ~0.6 s. Half-peak width: **24 frames = 0.8 s** (−400 ms to +370 ms) |
| **Dissolves** | The camera stays almost still for the whole dissolve (0.5 px/frame) |
| **Hard cuts** | Still before the cut. **The new shot starts moving ~400 ms after the cut** (speed ×3 within 1 s) |
| **Push-in speed** | **0.5% zoom per frame = about 15% per second**. A typical push-in adds about 20% zoom in total |
| **Pull-out speed** | 0.84%/frame, about **1.7× faster than a push-in** |
| **Speed inside a move** | Starts faster and settles: start 1.19 → middle 1.08 → end 0.90 (ease-out). Only 22% of moves are constant speed |
| **Camera roll (tilted "dutch" angle)** | **52 real roll moves**, ~4 per video, ~7.5° per second. Checked by eye: ship rolling, card-table close-up, tilting living room, roller-coaster orbit. Most in Storm Oil and Railroads (9 each, sea and rail motion). Slightly more at the twist and in the explanation |
| **Frozen frames** (nothing changes) | **0.9%**. The picture is almost never still |

**What this means**
- **Travels are eased, never linear.** They accelerate into the switch and decelerate out, so the change happens at top speed, where the eye can't read it. That is why travels look smooth: the join happens at peak speed, even though there is no motion blur.
- **Push-ins are slow (15%/s) and pull-outs are fast.** A push-in builds attention gently. A pull-out is a quick reveal (pass 8: twist = pull back to show everything).
- **After a hard cut, the shot holds still for ~0.4 s, then moves.** The viewer reads the new picture first, then the camera brings it to life.
- **Rolls are rare (4 per video) and tied to the story:** sea, a tilting room, a fast ride. Rolling is never decoration.

## 2. Colour and light, frame by frame
| Measure | Median |
|---|---|
| Brightness (L, 0–100) | 49 |
| Contrast (brightness spread) | **19, low, a soft "pastel 3D" look** |
| Saturation | 43% |
| Main colour's share of the frame | **49%: one colour fills half the picture** |
| Colour jump across a transition (warmth) | travel 9.4, dissolve 9.9, hard cut **5.3** |
| Brightness jump across a transition | travel 7.1, dissolve 8.7, hard cut 6.7 |

- **One dominant colour per frame (49% of the picture)**, on a soft, low-contrast image. That is why a frame reads in under a second on a phone.
- **Hard cuts change colour less than travels or dissolves.** Cuts are mostly used inside the same set (closer or wider). Big colour changes (new place, day to night) are always hidden in a travel or dissolve.
- Colour moves both ways (46% of transitions go cooler, 54% warmer). There is no fixed direction.
- **Barcode view** (`frame_barcodes_camera.png`): each video has **2–4 colour "chapters"**, long blocks of one colour family:
  - Storm Oil: grey deck → deep blue storm → gold → blue.
  - Pink Prison: grey → pink → grey → pink.
  - Cashiers: tan shop → purple night → teal → tan.
  - A chapter change usually lines up with a story beat (setup → story → twist). The barcode also shows that camera-speed bursts cluster in the story and the explanation.

## 3. Composition check (honest note)
- The "visual-weight centre" (where the contrasting colour is) stays in the **middle of the frame in 93% of frames** (x 0.44–0.55, y 0.35–0.54).
  - That confirms frames are balanced and centred, matching pass 7's head positions.
  - This measure averages the whole frame, so it is **not** a subject tracker. Per-shot subject positions come from the hand-checked head data in pass 7.

## 4. New rules (camera timing in frames, at 30 fps)
1. **Travel:** ease in about 18 frames, switch at peak speed, ease out about 18 frames (≈1.2 s total, 0.8 s at high speed).
2. **Push-in:** about 0.5% per frame (15%/s), about 20% total, starting a little faster and settling.
3. **Pull-out:** about 0.8% per frame, for reveals.
4. **Hard cut:** only inside the same set or colour. Hold about 12 frames (0.4 s), then start a move.
5. **Dissolve:** keep the camera still during it.
6. **Roll:** up to about 7° per second, only when the story moves (sea, crash, ride), about 4 per video.
7. **Colour:** one main colour of about 50% of the frame, low contrast (~19), 2–4 colour chapters per video. Big colour changes go in travels or dissolves, never in hard cuts.
8. **Never freeze:** under 1% still frames, and zero shake.

# Pass 19: frame-by-frame face tracking (mouth, eyes, brows, fake-3D turns)

> **Corrected in pass 20** (`deep_dive_pass20_reverse_engineer_check.md`). Labelling every frame by eye showed:
> - the talking mouth changes almost every frame (not every 3);
> - Cashiers 25 is acting, not talking;
> - blinks are 3 frames and hide expression swaps;
> - turns use 1 tilted in-between frame.
>
> The mouth numbers below came from a tracker that jumped between head fits.

**Method.** `scripts/face_tracking.py` follows the head in 16 dialogue shots. It works at 30 fps and measures every frame in a head-normalised crop:
- eye area and height
- mouth area and height
- the centre of the dark features (this is the "face slide")
- head position and size
- how much the drawing changed since the last frame

Each strip was checked by eye. Only **505 verified frames (16.8 s, 11 shots)** were kept; the `ok` column in `face_tracking_frames.csv` marks them. Five shots were rejected because the tracker locked onto a lamp, a hat or a body: Job Japan 36, Storm Oil 8 and 10, Grave Bell 20, and Pink Prison 20. Per-shot numbers are in `face_tracking_summary.csv`, and there is a chart in `face_tracking_chart.png`. `face_tracking_strips/` holds the frame strips.

## What moves, and how often
| Part | What the hits do | Measured |
|---|---|---|
| **Mouth (talking)** | Swaps between a few drawings: closed line, small oval, open oval with tongue, wide D, teeth grid, smile. No in-between frames. | 8 talking shots. Median 4.1 shape changes per second (up to 12 in fast talk). A drawing is held about **3 frames** at 30 fps, so roughly 10 drawings per second. |
| **Mouth (listening)** | A line or a smile held still | held 9–25 frames (Cashiers 7, Storm Oil 6) |
| **Eyes** | Blinks are rare and quick. A squint is used as an "acting" beat: eyes narrow while the brows drop (Cashiers 25, frames 10–12 and 28–30). | 10 eye dips in 16.8 s. Each dip is 1–2 frames on its own, or about 4 frames as squint→closed→squint. |
| **Pupils** | Slide to the side **before** the head turns (Cashiers 25, frames 32–36) | 1 frame ahead |
| **Brows** | Lines that go up on surprised or loud words, and drop into a V for smug or angry | change together with the mouth accents |
| **Head tilt** | The whole head, hair or hat included, rotates about **8–15°** around the neck on a gag or a reaction (Cashiers 25, frames 8 and 14) | 2–4 frames to tilt, then held |
| **Fake 3D turn** | The outline stays the same. Eyes, brows and mouth **slide toward one edge**, the far eye gets smaller, and the spacing between features shrinks. | Slide of 0.07–0.32 head widths (median about 0.12). Up to 14 fast-slide frames in a shot. Done in about 5 frames, then held. |
| **Scale** | The camera keeps pushing in, so the head grows during the shot | +20–40 % per shot (up to +114 % in the long Pink Prison 25 shot) |
| **On ones or twos?** | The *camera and body* move almost every frame, but the *face drawings* are held 2–4 frames | 78–100 % of frames change overall |

**Why it looks 3D but is still cheap:** the head is a flat drawing. The 3D feel comes from four tricks used together:
1. the face slides to one side;
2. the head tilts;
3. the pupils lead the turn;
4. the camera never stops moving, on a lit 3D set (pass 16).

Nothing is ever drawn in true profile.

## Grabbed for Milo
- `scripts/milo_animation.py` is a face rig for the tall-dome Milo. It has:
  - 8 mouths, 5 eye states plus a left/right look, and brows (raise and V);
  - the slide plus far-eye shrink;
  - a tilt around the neck.
- `my_character/milo_face_rig.png` shows every shape.
- `my_character/milo_animation.mp4` / `.gif` is a 4 s test at 30 fps with the measured timings. No captions. It contains:
  - a blink (4 frames);
  - talk with mouth drawings held 3 frames, plus a head bob on the loud shapes;
  - a 5-frame eased turn with the pupils leading, then a squint and a smirk;
  - a snap back to a happy face with a scale pop;
  - a slow camera push the whole time.

## Rules to copy
1. When talking, change the mouth every **2–4 frames**. Never tween it, and use 6–8 shapes.
2. Use blinks rarely and quickly (one every few seconds). Use **squints** as acting.
3. To turn: pupils first, then slide the face about 0.12–0.15 head widths over about 5 frames, add a small tilt, and hold.
4. Keep the camera moving (a push of 20–40 % per shot) so the held face drawings never look frozen.

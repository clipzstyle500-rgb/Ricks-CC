# Pass 20: reverse-engineering check (rebuild a real hit shot, then compare)

**Test:** rebuild two real shots from *Why Cashiers Keep Winning The Lottery* with our own code and compare them frame by frame with the originals:
- Shot 4: a close-up, talking.
- Shot 25: a wide shot with no talking (acting only).

What the rebuild uses:
- **Camera:** the measured head path for each frame (position and size).
- **Face timing:** a mouth, eye and brow label for every frame, labelled by eye in `reverse_check_labels.csv`.
- **Colours:** measured from the shot.
- **Character:** Milo, our own character. Only the timing, camera, colours and layout are copied, never the hit's character.

Script: `scripts/reverse_check.py`. Output in `reverse_check/`:
- `reverse_check_cashiers_4.mp4` and `reverse_check_cashiers_25.mp4` (original | rebuild)
- `reverse_check_sheet.jpg`

## 1. The check found mistakes in pass 19 (now fixed)
| Pass 19 said | Every frame labelled by eye shows | Why pass 19 was wrong |
|---|---|---|
| Talking mouth held about 3 frames (about 4 changes/s) | **The mouth changes almost every frame.** Median hold is 1 frame (mean 1.85). That is 15.6 changes/s over the whole line and 19/s in the busy part. There are 6 shapes: line, flat dark slot, teeth, open with tongue, big open with tongue, small. | The automatic tracker missed changes between similar shapes. This looks like audio-driven lip sync (visemes), not hand-timed holds. |
| Cashiers 25 "talks" at 10.9 changes/s | **Shot 25 has no talking.** The mouth changes 3 times in 1.1 s: smirk, smile, smirk, small "o". | The head detector jumped to the hair top for 1–2 frames, which moved the mouth band. This is now fixed with a 5-frame median-smoothed head path. 16 such jumps were found in this shot. |
| Blink = 4 frames, rare | **Blink = squint, closed, squint (3 frames).** It is used to **hide an instant expression swap**: shot 25, frames 10–12 smug→happy and 28–30 happy→smug. In shot 4, frames 32–34, the blink lands on an arm move and a size pop. | Not visible at every-2nd-frame sampling. |
| Turn = 5-frame eased slide | **The turn is 1 tilted, smeared in-between frame** (shot 25, frame 31, about 12° tilt). Then the new pose (look right, face slid about 0.14 head widths) is held while the camera pushes in and pans. | Seen only when every frame is checked. |
| (not seen) | **3–4 frame cross-dissolves** between these shots (shot 4 frames 0–3 and 52–54, shot 25 frames 0–2) | |

After the fix, the automatic tracker still under-counts talking (8/s against 15.6/s labelled by eye). Use it for head path, scale and slide. Check mouth timing by eye.

## 2. How close the rebuild gets
| Check (frame_check, hit range p10–p90) | Shot 4 original | Shot 4 rebuild | Shot 25 original | Shot 25 rebuild |
|---|---|---|---|---|
| Brightness / contrast / saturation | 60 / 22 / 38 | 55 / 24 / 38 | 51 / 23 / 62 | 52 / 20 / 56 |
| Main colour share, black level, vignette | OK | OK | OK | OK |
| Smooth gradients | 0.55 | **0.34 (low)** | 0.51 | 0.53 |
| Hard-edge pixels | 0.07 | **0.03 (low)** | 0.07 | **0.01 (low)** |
| Grain | 0.56 | **0.28 (low)** | 0.55 | **0.37 (low)** |
| Score | 11/12 | 9/12 | 10/12 | 9/12 |
| Colour layout difference (9×16 blocks, median ΔE) | | 13.6 | | 6.1 |

**What matches:**
- camera path and scale for each frame
- face timing
- overall brightness, colour and warmth
- the blurry background (depth of field)

**What is still missing to make it look like the hits (the "secret sauce" left):**
1. **A real set with sharp mid-ground props:** counter, lottery boards, posters, lamp. The background is blurred, but the props near the character are sharp. This is the hard-edge gap.
2. **Foreground layers in front of the character:** the counter and the bait sign hide the body in the wide shot. Our Milo stands in the open with his legs showing.
3. *(Corrected in pass 21: the face is NOT shaded. It gets a flat tint per shot, so the gap is the per-shot light colour on the head plus some gradient on the body.)* **Soft 3D lighting on the character:** a gradient on the head and body, plus warm light from the lamp. This is the smooth-gradient gap in the close-up.
4. **Fine grain:** about 0.5 noise std. Ours is too clean.
5. **Props in the hands:** the ticket, the fishing reel. The arm poses change with them.

## 3. Changes to Milo
- `milo_animation.py` now plays the **real 48-frame mouth track** from shot 4, mapped onto Milo's mouths.
  - New mouths: `flat` and `big`. New states: `look_r`, `brows=one_up/none`.
- Blinks are squint, closed, squint, and they hide instant expression swaps.
- The turn is a single tilted in-between frame, then a hold while the camera pushes in.

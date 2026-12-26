# Ricks Clips – camera tracking, smoothness & angles (11 Shorts, 295 shots)

How this was measured: optical-flow tracking on every frame (pan speed, zoom speed, wobble, where the zoom aims). For angles, the middle frame of every one of the 295 shots was labelled by hand for shot size and camera angle.

---

## 1. The camera is almost never still
- **Only about 2% of shots are locked off** (camera not moving). Every other shot has a slow push, drift or pan running through it.
- The camera is moving about **58% of the time** inside shots. Most of the remaining time is spent in transitions that are themselves camera moves.
- **Why:** a frame that never stops moving gives the eye something new every second, so nothing feels static enough to swipe past. It also makes flat 2D/3D cartoon sets feel like real spaces with depth.

## 2. How each shot moves: fast in, slow drift, fast out
Average camera speed across a shot (start → end, 1.0 = the shot's average):

| Start | | | | Middle | | | | | End |
|---|---|---|---|---|---|---|---|---|---|
| **2.1** | 1.5 | 1.0 | 0.9 | **0.7** | 0.8 | 0.6 | 0.7 | 0.8 | **1.0** |

- **Every shot arrives at speed.** The camera is still moving fast from the travel move that brought it in, then **eases out** (slows down) over the first third of the shot.
- **The middle is a slow, steady drift** while the narration line lands.
- **It speeds up again at the end** to throw into the next shot.
- **Why:** shots read as one continuous camera flight instead of separate pictures, so there is no "dead" moment between shots where a viewer could leave.

## 3. How smooth it is
| Measure | Typical value | What it means |
|---|---|---|
| Wobble / shake | **0.3 px** at 720p (median) | Almost none. This is a virtual camera on a spline path, not handheld. |
| In-shot zoom speed | ~**9% per second** (middle half of moves: 0–21%/s) | Slow, steady Ken-Burns push |
| In-shot pan speed | ~**64 px/s** (middle half of moves: 27–131 px/s) | Gentle drift |
| Speed steadiness during a move | varies by ~30% | Constant speed with soft ramps, no jerks |
| Total push per shot | ~**9%** typical, up to ~37% | The subject grows noticeably but gently |
| Travel transition | about **16 frames (0.5 s)**, peaks at ~23 px/frame or ~5% zoom per frame | A fast but short, smooth whoosh |

Easing on individual moves: 39% run at constant speed, 30% ease out, 23% ease in and 8% ease both ends. Most of the easing happens *across the shot boundary*, as shown in section 2.

## 4. Where the camera points
- I calculated the zoom focus point (the spot the camera is pushing toward) for 252 zoom moves. For the 168 where that point falls inside the frame:
  - Horizontally: **69% centre third**, 13% left third, 18% right third
  - Vertically: **79% middle third**, 14% top, 7% bottom
- **What sits on that point**, checked on the contact sheets:
  - Usually **the character's face/head**.
  - Or **the exact object the narrator is saying at that moment**. Examples: the wallet on "his wallet", the bin on "elbow", the bell on "bell", the finger on "finger", the flashing sign on "flashing".
- **Why:** the camera steers the eye to the word being spoken. Captions are word-by-word in the centre, and the subject is also kept centre, so the viewer's eye never has to search the 9:16 frame. That matters on a phone screen.
- Faces also stay clear of the caption band (lower-middle third). Most framing keeps heads in the upper-middle part of the frame.

## 5. Every angle used
### Camera angle (share of shots / share of screen time)
| Angle | Shots | % of shots | % of time |
|---|---|---|---|
| High angle (looking down) | 83 | 28% | 28% |
| Low angle (looking up) | 80 | 27% | 29% |
| Eye level | 79 | 27% | 27% |
| Top-down / bird's-eye | 23 | 8% | 7% |
| Ground level (camera on the floor or road) | 19 | 6% | 7% |
| POV (first person: driver, peephole, phone) | 5 | 2% | 2% |
| Over-the-shoulder | 5 | 2% | 1% |
| Graphic / diagram | 1 | <1% | <1% |

**Eye level is only about a quarter of the shots.** The editors deliberately push the camera up and down, giving a near-equal three-way split between high, low and eye level.

### Shot size
| Size | Shots | % of shots | Avg length |
|---|---|---|---|
| Medium (waist-up, 1–3 characters) | 119 | 40% | 2.2 s |
| Wide (whole character + set) | 94 | 32% | 2.3 s |
| Extreme wide / establishing | 27 | 9% | 2.8 s (longest) |
| Insert / detail (object close-up) | 30 | 10% | 1.5 s (shortest) |
| Close-up (face) | 25 | 8% | 1.7 s |

Establishing shots are held longest, so the viewer can take in the place. Inserts and close-ups are the quickest, used as punctuation.

### How angles change from shot to shot
- **87% of transitions change the angle, the shot size, or both.** The angle changes 71% of the time and the size 67%.
- The same angle never repeats more than **6 shots** in a row; on average it lasts 1.4 shots.
- Most common size moves: Medium→Medium (with a new angle), **Wide↔Medium**, Establishing→Medium, Wide→Insert→Wide.
- Every video uses 3–6 different angle types. The Instinct, Roller Coasters, Burglar and Job in Japan videos use 6.

### Why so many angles
- **High angles** show the layout of the place and make characters look small or helpless, e.g. a victim, someone trapped, or a worker stuck in a room.
- **Low angles** make characters, machines and structures (coasters, trains, the tree, the officer) look big, important or funny-heroic.
- **Ground-level and top-down shots** reveal the "secret" detail the story depends on, e.g. the couch leg moved an inch, the gap in the rail, the coin on the track, the ticket.
- **POV** puts the viewer inside the action (driving at the tree, looking through the peephole).
- Changing the angle on nearly every shot resets attention each time, which helps keep people watching.

---

## Quick recipe to copy the style
1. Never lock off. Keep a slow push of about **5–10% per second** (or a slow pan) on every shot.
2. Aim the push at the **face or at the object being named in that exact word**, kept in the **centre** of the frame.
3. **Enter fast and ease out**, drift through the middle, then **speed up into a ~0.5 s push, pull or whip** into the next shot.
4. Change the angle on almost every shot: **⅓ high, ⅓ low, ⅓ eye level**, plus a top-down or ground-level detail shot every ~8 shots.
5. Shot sizes: about 40% medium, 30% wide, 10% each of inserts, close-ups and establishing. Hold establishing shots longest (~2.8 s) and inserts shortest (~1.5 s).
6. Keep the camera perfectly smooth (no shake). Use real hard cuts only rarely, for a punchline.

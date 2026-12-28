# Pass 3: what was still missing

New in this pass:
- technical specs
- **character animation timing** (measured)
- character size per shot type
- head colour by video
- how much head brightness stands out from the scene (contrast)
- whether the narration matches who is shown
- how videos open and close on characters

Chart: `character_motion_tint.png`. Script: `scripts/anim.py`.

## 1. Technical specs (all 11 files, as uploaded)
| | value |
|---|---|
| Video | H.264 Main, **720×1280 (9:16), 30 fps constant** |
| Video bitrate | 1.0–2.2 Mbps (median ≈1.4) |
| Audio | AAC-LC, 44.1 kHz stereo, 128 kbps |
| Length | 39–65 s (median 59.6 s). Two videos run past 60 s: 63–65 s. |

These are YouTube 720p downloads, so the masters were probably 1080p or higher. Bitrate is highest in the detailed sets (Grave Bell 2.2, Cashiers 2.1) and lowest in the flat-colour videos (Job Japan, Brain ≈1.0).

## 2. Character animation timing (measured, 68 heads tracked over 1.2 s each)
The head was tracked frame by frame, and the camera's own motion at that point was subtracted. What remains is how much the character itself moves.

| Result | Value | Meaning |
|---|---|---|
| Frame-to-frame correlation of motion (lag-1 autocorrelation) | **+0.32** median | Motion is **smooth, on ones** (30 fps). Hand-drawn "on twos" would give a negative number. Only 1 of 68 heads looked stepped. |
| Frames where the character is completely frozen | **8.6%** median | Characters are **never fully still**. There is always a slow drift, bob or sway. |
| Shots where the character barely moves (<0.8% head width per frame) | 34% | Only a slow idle sway, "posed" |
| Light motion (0.8–3%) | 47% | Sway, lean, small slide |
| Big motion (>3%) | 19% | Walks, jumps, falls, being thrown |
| Character speed vs camera speed | 1.3 vs 1.2 (% head width per frame) | The character and the camera move about the same amount, so both add to the sense of motion. |

How it is made: the characters are **2D cut-out drawings placed inside a 3D scene** and moved by the engine on every frame. They are not frame-by-frame drawings.

That is why motion is buttery smooth, but bodies don't bend: no arcs, no squash and stretch. Expression changes are **instant swaps** of the face drawing (see the face-slide in the earlier report), not in-between drawings.

Copy this: keep characters as rigid cut-outs and give every shot a slow drift or bob of about 1% of head width per frame. A completely still character looks dead next to the moving camera.

## 3. Character size per shot type (head width as % of frame width)
| Shot size | Heads | Median | Range |
|---|---|---|---|
| Close-up | 5 | **53%** | 51–62% |
| Medium | 56 | **21%** | 8–49% |
| Wide | 24 | **15%** | 8–20% |

Very small heads (under about 7%) are not detected, so the wide and establishing figures lean large.

The jumps are about **×1.4 from wide to medium and ×2.5 from medium to close-up**. Close-ups are true face-fills: the head is half the screen.

Head height in the frame stays at about **45% down from the top** for low, high and eye-level angles. Only top-down shots push it lower (60%). The camera angle changes, but the face stays at the same reading height, just above the captions at 70%.

## 4. Head colour and contrast by video
| Video | Heads | Head brightness (L) | Tint (chroma) | Head minus scene brightness |
|---|---|---|---|---|
| Storm Oil | 33 | 97 | **2.3** (pure white) | +48 |
| Roller Coasters | 7 | 93 | 2.0 | +42 |
| Burglar | 4 | 95 | 2.7 | +23 |
| Pink Prison | 15 | 88 | 8.9 | +27 |
| Cashiers | 9 | 91 | 9.4 (warm) | +38 |
| Instinct | 5 | 82 | 9.5 | +25 |
| Grave Bell | 7 | 89 | **13.7 (warm yellow, b=+13)** | +28 |
| Brain | 2 | 80 | 12.9 (blue) | +64 |
| Job Japan | 2 | 64 | **17.7 (red/purple)** | +27 |
| Window | 1 | 50 | **21.4 (purple)** | +27 |

- **The head is brighter than the background in 99% of samples**, by about +41 L units on average. This is the main reason the faces always read on a phone screen.
- The measurement confirms the earlier visual note: some videos keep **pure white heads** (Storm Oil, Coasters, Burglar), while others **tint heads with the room light** (Grave Bell warm, Job Japan and Window purple). The house style is not consistent here.
- Outline thickness is 4–7% of head width in most videos. Its variation within a video (coefficient of variation) is 0.2–0.3, rising to about 0.45 in Pink Prison and Brain. So the outline scale is mostly consistent, with a little drift in those two.

## 5. Does the picture follow the narration?
For each shot, I checked whether the narration names a person (he, she, you, the cook, the boss…) and whether a character is on screen.

| | Character on screen | No character |
|---|---|---|
| Narration names a person | 118 | 35 |
| No person named | 99 | 43 |

- When a person is named, a character is shown **77%** of the time. When nobody is named, it is still **70%**.
- So the picture does **not** strictly follow the pronouns. Characters stay on screen almost all the time, and **23% of "person" lines cut away to the object or place** being described instead (the sign, the bell, the roller coaster loop).
- What drives the picture is the **noun in the line** (show the thing being described), with a character placed in front by default.

## 6. How each video opens and closes on characters
- **10 of 11 open on a character's face in shot 1.** Only Roller Coasters opens on the loop. The expressions in shot 1 are 3× smug/happy, 2× deadpan, 1× angry, 1× shocked, 1× asleep.
- **9 of 11 end on a character.** Instinct and Storm Oil end on the set or prop instead.
- **4 videos bookend: the same character and the same face first and last.**
  - Cashiers: Kyle, smug → smug
  - Burglar: the burglar
  - Brain: the sleeper, asleep → grinning
  - Job Japan: "you", deadpan → deadpan in the room

  This makes the loop back to the start feel complete when the Short replays.
- The final face is usually the "winner" face: smug (wife, Kyle, cook), grinning (sleeper) or angry (the inmate's payoff).

## 7. Summary of new rules
1. Characters are **2D cut-outs in 3D, animated on ones** at 30 fps, and never fully still.
2. **Wide 15% → medium 21% → close-up 53%** head width. The face stays about 45% down the frame.
3. **Head is always brighter than the scene (+41 L).** Pick one tint rule and keep it in every video.
4. The picture shows the **noun**, not the pronoun. A character in front is the default.
5. **Open on a face (10/11). End on the winner's face (9/11).** Bookend the same character when the story loops.

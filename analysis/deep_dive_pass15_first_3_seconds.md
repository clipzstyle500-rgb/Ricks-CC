# Pass 15: the first 3 seconds, frame by frame (the swipe decision)

- The research says "viewed vs swiped away" is YouTube's main Shorts signal, and that decision happens in the first seconds.
- Here is exactly what the 14 hits do from frame 0, measured every 33 ms.
- Files:
  - `first_3_seconds.csv`: per-video numbers.
  - `first_3_seconds_frames.jpg`: frames at 0, 0.5, 1.5 and 3 s for all 14.
  - `first_3_seconds_curve.png`: picture change and camera speed.

## 1. What is on frame 0
| Check | Result |
|---|---|
| First word starts at | **0 ms in 14/14**. No silence, logo, title card or music intro |
| A character on frame 0 | **13/14**. Random Numbers opens on a cheque and pen, with the character by 0.5 s |
| Frame 0 shows the action the first words describe | **About 12/14**: "If you **plant** a tree" (planting), "He **poured** cooking oil" (pouring), "They **painted** the cell pink" (painting), "He **sawed** gaps" (sawing), "He **drilled** 82 holes" (drilling) |
| Frame 0 brighter or darker than its video's average by more than 9 L | **79% (11/14)**, vs 48% of all frames. The opening frame stands out in brightness: either a bright day or a dark, moody shot |
| Frame 0 simpler than the video's median detail | **10/14** |

- **Rule:** show the strange action itself on frame 0, said by word 1, in a simple frame with a striking light level.
- The viewer gets the picture and the words of the oddity together, with zero lead-in.

## 2. Motion in the first 3 seconds
| Measure | Median (range) |
|---|---|
| Camera starts moving | **33 ms, on frame 1** (9/14); the rest within 0.7–2 s |
| First transition | **1.15 s** (0.23–3.73 s); 14/14 are camera travels (12) or dissolves (2), none a hard cut |
| Words before the first transition | 4.5 (1–15) |
| Transitions in the first 3 s | 1.5 (0–3) |
| Share of the first 3 s with the camera moving | 58% |

- **The curve** (`first_3_seconds_curve.png`) goes: a calm, readable frame 0 → change builds → first big change at about 1.1 s → a short settle (~1.8 s) → a second wave at 2.5–3 s.
- **The first second shows one clear picture, then the camera carries the viewer to a second picture.** Nothing is static, but frame 0 is never chaotic.

## 3. Sound in the first 3 seconds
| Time | Level vs the video's median |
|---|---|
| 0–0.25 s | −7.4 dB (the first syllable rising) |
| 0.75–1.25 s | **+1.5 to +2.1 dB, the loudest stretch of the video** |
| 1.75–2.5 s | −2 to −3 dB |

- Together with pass 13 (the first 5 words have the highest pitch), **the voice peaks in energy around 1 second**, at the same moment as the first scene change.

## 4. The hook sentence
- It is **13.5 words long** and ends at **3.5 s** (median). 11/14 hooks finish by 4.3 s.
- **Outlier:** Cart, 31 words ending at 9.3 s. Its scorecard flagged this too.
- Typical shape: one short sentence, a strange act, and a specific detail ("every 39 feet", "with a bell tied to his finger").

## 5. Rules for the first 3 seconds (frame numbers at 30 fps)
1. **Frame 0:** the character is already doing the odd action, in a simple frame with a bold light level (clearly bright or clearly dark).
2. **Frame 0:** first word. No intro, logo or silence.
3. **Frame 1:** the camera starts drifting or pushing in.
4. **Frames ~30–35 (1.0–1.2 s):** the first scene change, as a travel or dissolve, landing on the loudest, brightest part of the voice.
5. **By frame ~105 (3.5 s):** the hook sentence is finished (about 13 words), so the setup can start.
6. **Never a hard cut in the first second.** 0 of 14 hits do it.

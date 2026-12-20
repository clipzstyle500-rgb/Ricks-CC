# Ricks Clips – deep-dive pass 2 (pacing curves, hook frames, voice, readability, full shot list)

New files: `full_shot_list.csv` / `full_shot_list.md` (all 295 shots, every column), `pacing_curves.png`, `hook_first_3s.png`.

## 1. Full shot list (every moment)
`full_shot_list.md` has one row per shot, all 295. Columns: start–end time, length, transition into the shot (with its direction: push-in, pull-out, whip left/right/up/down), shot size, angle, subject, 3×3 grid position, sharp or blurred background, main camera move, and **the exact words spoken during that shot**.
- **Each shot carries about 7–8 spoken words** (median 7). That is roughly one short clause per picture.
- Ways a shot starts, across all 295: dissolve 89 · push-in 65 · pull-out 36 · hard cut 30 · whip left 20 · whip up 18 · whip right 14 · whip down 12 · (video start 11).

## 2. Pacing curves – what changes across the video (`pacing_curves.png`)
Each video was split into 20 equal slices (5% each) and the values averaged across all 11.
| Signal | Hook (0–10%) | Setup / story (10–55%) | Twist (55–65%) | Reveal (70–85%) | Ending (last 5%) |
|---|---|---|---|---|---|
| Camera speed | **4.7** (fastest) | 2.6 | 4.0 | 3.6 | 2.4 |
| Cuts per second | 0.50 | 0.45 | 0.40 | 0.42 | 0.37 |
| Narration words/s | 3.60 | 3.70 | 3.71 | 3.74 | **3.17** (slowest) |
| Narrator pitch (Hz) | 201 | 202 | 196 | 194 | **179** (lowest) |
| Character animation | 5.1 | 4.7 | 4.5 | 4.8 | 3.6 |
| Brightness | 0.40 | 0.45 | 0.43 | 0.46 | 0.43 |

**What the curves show:**
- **The hook has the fastest camera of the whole video** (about 2× the story average). The opening is the most energetic moment.
- **The camera calms down for the story, then speeds up again into the twist and reveal** (60–75%), with the big flying moves and payoff action. It settles once more for the final explanation.
- **Cuts stay at a steady ~0.45 per second** (one every ~2.2 s) the whole way through, with a slight dip in the explanation zone. Fewer cuts while the fact is explained helps it land.
- **The narration runs at a constant ~3.7 words/s and only slows in the last 5%,** with the pitch dropping to its lowest point: a falling, "final" cadence on the last line, then an immediate cut to the end.
- The opening slice is the darkest on average and the frame brightens once the story is set up. Brightness shows a small bump around the reveal. These two effects are small and vary a lot between videos.

## 3. The first 3 seconds, frame by frame (`hook_first_3s.png`, 4 frames per second)
Patterns seen in all 11 *(observed)*:
1. **Frame 1 already shows the main character doing the hook action.** Planting the tree, pouring the oil, painting the cell, sawing the rail, standing at the grave, swinging the hammer, scanning the ticket, sneaking up, sitting with the steel balls, the boss at the FIRE button. There is no establishing pause.
2. **The picture literally acts out each word as it is said.** "plant" → digging, "a tree" → the tree pops up, "into the sea" → the camera follows the oil down to the water, "a pirate ship" → whip to the ship, "pink" → the paint swatch, "lottery ticket" → push into the ticket, "Fire" → the button.
3. **The first camera move starts in the first 0.2–2.3 s** (typically about 1–2 s), and **the first transition comes between 0.2 and 3.7 s.** By 3 s most hooks have used 2–3 shots.
4. **The main prop is on screen within ~1.5 s** (tree, oil, paint, rail, bell and coffin, loop, ticket, house, steel balls, FIRE button).
5. **A caption is on screen from frame 1**, so the viewer is reading before they decide to swipe.
6. **Fast visual time-jumps compress the setup:** the tree grows instantly, a hole becomes a buried coffin, the loop gets bent out of shape.

## 4. The narrator's voice (measured pitch)
| Video | Median pitch | Low (p10) | High (p90) | Pitch range | Voiced % of time |
|---|---|---|---|---|---|
| The Instinct That Makes You Crash | 206.5 Hz | 139.4 | 298.9 | 16.1 semitones | 54% |
| Why Sailors Carried Storm Oil | 205.3 Hz | 140.3 | 290.4 | 15.2 semitones | 61% |
| The Window That Breaks Japans Gambling Law | 210.1 Hz | 136.3 | 292.1 | 16.0 semitones | 57% |
| The Pink Prison Cell Experiment | 203.0 Hz | 128.6 | 295.5 | 18.0 semitones | 59% |
| Why Perfect Railroads Dont Work | 205.3 Hz | 137.5 | 309.4 | 16.8 semitones | 61% |
| What the Grave Bell Really Meant | 172.7 Hz | 114.8 | 271.0 | 17.7 semitones | 63% |
| This Shape Saved Roller Coasters | 194.9 Hz | 137.0 | 287.1 | 15.9 semitones | 55% |
| Why Cashiers Keep Winning The Lottery | 193.8 Hz | 137.0 | 293.8 | 16.5 semitones | 61% |
| The Burglar Who Only Moved Furniture | 175.7 Hz | 124.2 | 266.3 | 17.2 semitones | 59% |
| Your Brains Secret Idea Zone | 192.7 Hz | 141.1 | 293.8 | 15.5 semitones | 61% |
| The Job Nobody Wants in Japan | 188.3 Hz | 128.6 | 277.3 | 16.9 semitones | 62% |

- **The pitch is very consistent across videos** (median about 195 Hz in every video, 173–210 Hz). This suggests the **same narrator voice for all 11**.
- **It is very expressive: 15–18 semitones of range** (more than an octave). A flat reading voice uses about 6–10. The delivery swings up for drama and down for punchlines.
- The voice is talking about **54–63% of the runtime**; the rest is word gaps, breaths, and music between syllables.
- **Correction to the master report:** a median around 195 Hz falls where a higher, energetic male voice overlaps a lower female voice. The pitch alone cannot settle whether the narrator is male, so treat "male narrator" in the master report as unconfirmed. If it is a male voice, it is delivered high and animated, or pitch-shifted.

## 5. Music tempo (estimate – low confidence)
- Tempo was estimated from the rhythmic part of the mix: The Instinct Th ≈ 134, Why Sailors Car ≈ 134, The Window That ≈ 110, The Pink Prison ≈ 117, Why Perfect Rai ≈ 110, What the Grave  ≈ 117, This Shape Save ≈ 110, Why Cashiers Ke ≈ 134, The Burglar Who ≈ 110, Your Brains Sec ≈ 110, The Job Nobody  ≈ 144 BPM.
- **The range is ~110–145 BPM, an upbeat, light background tempo.** The narration is louder than the music and also rhythmic, so these numbers are only a rough guide. Two values keep recurring (≈110 and ≈134 BPM), which hints at a small set of reused music tracks.

## 6. Script readability
| Video | Reading grade | Reading ease | Long words (3+ syllables) | Shortest–longest sentence |
|---|---|---|---|---|
| Instinct | grade 4.1 | 85 | 4.6% | 4–22 words |
| Storm Oil | grade 2.7 | 92 | 3.3% | 3–19 words |
| Window | grade 6.9 | 72 | 5.6% | 10–21 words |
| Pink Prison | grade 4.5 | 85 | 5.1% | 2–30 words |
| Railroads | grade 5.7 | 75 | 9.6% | 1–24 words |
| Grave Bell | grade 4.2 | 87 | 5.0% | 2–29 words |
| Roller Coasters | grade 5.5 | 84 | 2.5% | 2–27 words |
| Cashiers | grade 9.1 | 65 | 9.0% | 3–33 words |
| Burglar | grade 5.9 | 83 | 6.8% | 5–28 words |
| Brain | grade 6.0 | 81 | 4.1% | 5–32 words |
| Job Japan | grade 5.7 | 81 | 7.1% | 4–21 words |

- **Average reading level is about grade 5.5, and ease is about 81 ("easy").** That is understandable to a 10–11-year-old. Only 2.5–9.6% of words have 3+ syllables.
- **Sentence length swings from 1–5 words up to 20–33 words.** Very short punch sentences ("Wait, what?", "Rail touching rail.", "Not really.") sit next to long run-on action sentences that pile up events with "and… and… so…". The short ones reset attention; the long ones build momentum.
- The easiest scripts (*Storm Oil*, *Grave Bell*, *Instinct*) are pure stories. The hardest (*Cashiers*, *Window*) have the most explanation, legal or statistical.

## 7. Character animation
- **Movement inside the frame that is *not* camera motion** (characters, props, effects) stays at a steady level throughout. Something on screen is always moving even when the camera drifts slowly *(measured: in-shot motion left over after removing the camera move)*.
- Typical animation *(observed on contact sheets)*: limited, pose-to-pose cartoon acting with big expression swaps (smug → shocked → furious). Bodies squash and lean; props move (oil pours, bell swings, couch slides, sign flashes). Effects are added at the climaxes: red lightning cracks, explosions, god rays, splashes, motion streaks.
- No lip-sync check was possible (mouths are tiny, simple shapes). Characters' lines are delivered by the narrator rather than acted with matching mouths.

## Method
Pacing curves come from the per-frame camera, cut and brightness signals already computed, the word timestamps from the transcript, and pitch tracking with librosa pYIN. Tempo comes from the rhythmic part of the audio (separated from the tonal part) and is flagged as low confidence. Readability uses Flesch–Kincaid on the transcripts. The hook and animation observations were checked on 4-frames-per-second strips and on contact sheets of every shot.

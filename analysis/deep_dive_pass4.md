# Pass 4: image finish, light, voice timing, word patterns

New in this pass:
- motion blur
- vignette / centre light
- black and white levels
- haze
- day/night structure per shot
- in-world text (signs)
- voice pauses and speed
- "turn" words in the script

Charts: `day_night_strip.png`, `average_frames.png`.
Scripts: `scripts/post.py`, `scripts/post2.py`, `scripts/voice.py`.

## 1. Motion blur: none
Sharpness (variance of the Laplacian, caption band masked) was measured on every 2nd frame (about 9,800 frames). Each frame was divided by the median sharpness of its own shot, then fast-camera frames (>6 px/frame at 180-wide scale) were compared with still frames.

| Video | Fast frames | Sharpness, fast ÷ slow |
|---|---|---|
| Instinct | 154 | 0.99 |
| Storm Oil | 110 | 1.05 |
| Pink Prison | 116 | 1.01 |
| Railroads | 221 | 0.95 |
| Grave Bell | 105 | 0.98 |
| Roller Coasters | 104 | 1.06 |
| Cashiers | 105 | 1.19 |
| Burglar | 83 | 0.90 |
| Job Japan | 109 | 0.92 |
| Brain | 42 | 0.50 (exception: its fast moves dive into a dark, blurred dream tunnel) |

The correlation between camera speed and sharpness is about 0 (−0.2 to +0.18).

So even the 64 whip moves are rendered **with no motion blur**: every frame is crisp. Whips feel fast because they are short (6–10 frames) and the line art stays readable mid-move. Copy this: switch off motion blur in the 3D engine. Thick outlines strobe less than blurred ones on a phone.

## 2. Centre light / vignette
Averaging every frame of each video (`average_frames.png`) gives a **bright centre blob with darker edges** in all 11 videos.

| | Corner ÷ centre brightness |
|---|---|
| Median | **0.72** |
| Darkest corners | Window 0.46, Brain 0.35 (spotlight rooms) |
| Lightest corners | Burglar 0.87, Railroads 0.81 |

This comes partly from composition (the subject is lit and centred) and partly from a vignette or edge darkening. From averages alone the two cannot be separated. Either way, the light always pulls the eye to the centre column, which matches the focus finding (subject in the centre column in 91% of shots).

The caption sits at exactly the same spot in every video. It is the only sharp shape left in the average image.

## 3. Exposure and grade (mid-frame of all 295 shots)
| Measure | Median | 10th–90th percentile | Meaning |
|---|---|---|---|
| Darkest 1% of pixels (0–255) | **18** | 5–32 | **Blacks are lifted.** Almost never pure black. |
| Pixels crushed to ≤5 | 0.3% | 0.15–1.1% | |
| Brightest 1% of pixels | 242 | 202–255 | Highlights are bright but… |
| Pixels clipped at ≥250 | 0.5% | 0.2–4.2% | …almost never blown out (only glows and skies). |
| Saturation | 120/255 | 76–165 | Medium-strong colour, never neon |
| Haze (top third less contrasty than bottom) | 53% of shots | – | **No aerial perspective.** Distance is not faded. |

This is a **soft, lifted-black "storybook" grade**: no crushed shadows and no blown highlights. That keeps faces and outlines readable at every brightness level.

## 4. Day / dim / night structure (`day_night_strip.png`)
| | Shots | % |
|---|---|---|
| Bright / day (L ≥ 50) | 146 | 49% |
| Dim (35–50) | 92 | 31% |
| Night / dark (< 35) | 57 | 19% |

Dark shots are **blue-shifted**: LAB b = −7.7, against +2.3 in bright shots. Night = blue, never grey or black.

Where the dark shots fall:
- **Instinct:** dark at the end (storm, night drive, the crash at the stump). Darkness is the payoff.
- **Roller Coasters:** a dark block in the middle (secretly building at night), then back to day for the opening.
- **Grave Bell:** dark at about 75% (the wife's night watch), then bright snowy morning for the twist.
- **Storm Oil:** dark storm in the middle and last third, then a warm galley for the explanation.
- **Window and Brain:** dark-world stories (gambling alley, sleep). Mostly dark throughout.
- **Pink Prison, Cashiers, Burglar, Job Japan:** almost all bright, with one dark beat (the break-in, the empty night office).

Rule: **one dark section per story, placed at the tension or the secret**. Then return to light (or warm interior light) for the reveal. This confirms the colour arc noted in the master report.

## 5. In-world text: signs explain the idea
Counted by eye from the contact sheets, so the figure is approximate: about **45 of 295 shots (≈15%)** show readable text built into the 3D world. Examples:

| Video | Text built into the scene |
|---|---|
| Instinct | "DAYS SINCE LAST CRASH 0", "HIT THIS TREE", "SHERIFF'S OFFICE", a "TARGET FIXATION" road sign, a speed sign |
| Window | PRIZE HALL, PRIZE COUNTER, THANK YOU, NEW MACHINES |
| Pink Prison | the "P-618 Baker-Miller Pink" recipe card, POD C |
| Railroads | "FIRST LINE IN GETS IT ALL!", a calendar (MAY 1880), a newspaper |
| Grave Bell | the S. HOLT name tag, a certificate of death |
| Roller Coasters | OPENING TOMORROW, GRAND OPENING, FIRST!, UPSIDE-DOWNER |
| Cashiers | REEL BIG CASH, the KYLE name tag, PRIZE CLAIMS, OUR WINNERS, "EVERYONE ELSE" vs "CLERKS" |
| Brain | HYPNAGOGIA, AWAKE / LIGHT / DEEP SLEEP |
| Job Japan | FIRE EMPLOYEE button, CAREER DEVELOPMENT ROOM, Inbox (0), NOV FRI 18 |

The **key term from the narration becomes a sign in the world**, for example "target fixation" as a road sign, rather than a pop-up title. It teaches the concept without breaking the 3D scene. There are no lower-thirds or graphic overlays apart from the captions.

## 6. Voice timing
Word timestamps come from Whisper, which tends to close up gaps, so real pauses are a bit longer than shown.

| Measure | Value |
|---|---|
| Gaps between words that are under 0.05 s | 85% |
| Gaps over 0.3 s | only **2.4%** |
| Pause at the end of a sentence (median) | **0.22 s** |
| Pause at a comma (median) | 0.20 s |
| Longest pause in any video | 0.34–0.98 s (Cashiers 0.98 s, the one dramatic beat) |
| Time the voice is talking | **88%** of runtime |
| Speech rate by quarter (words/s) | 3.68 → 3.68 → 3.75 → 3.65: **flat** |

- The voiceover is **edited tight**. Breaths and pauses are cut to about 0.2 s, and sentence ends get almost no more space than commas. There is no dead air, so the viewer has no exit point.
- Speed does **not** ramp. It stays steady at about 3.7 words/s from start to finish.
- Where it changes, it's deliberate:
  - **Burglar speeds up** at the end (4.3–4.5 words/s, the punchline rush).
  - **Cashiers slows down** (3.0) with the longest pause (0.98 s) before its reveal.

## 7. Turn words (what keeps people watching)
Across 2,300+ words of narration, per 100 words:

| Word | Per 100 words | About per video |
|---|---|---|
| so | 1.20 | 2.5 |
| but | 0.99 | 2 |
| every | 0.60 | 1.3 |
| then | 0.56 | 1.2 |
| nobody | 0.30 | 0.6 |
| because / until | 0.26 each | 0.5 each |
| never, instead, now, even, only | 0.13–0.17 | ~0.3 each |

- **"So" and "but" carry the story.** There is roughly one turn word every 7–8 seconds:
  - "so" = consequence, escalation
  - "but" = twist, problem

  This is the "but / therefore" chain storytellers use, instead of "and then".
- Extreme words ("every", "nobody", "never", "everyone") appear about 2–3 times per video. They make claims sound absolute and surprising ("nobody wants this job").
- Numbers are used lightly (1–5 per video). The exception is Pink Prison with 11: paint ratios, minutes, ages.

## 8. New rules from this pass
1. **No motion blur**, even on whips. Crisp frames with thick outlines.
2. **Centre-weighted light.** Keep corners about 30% darker than the centre.
3. **Lifted blacks (about 18/255), no clipping, medium saturation.** A soft storybook grade.
4. **One blue night section** at the tension or the secret, then back to light for the reveal.
5. **Put the key term on a sign inside the 3D world** (about 15% of shots), not as an overlay.
6. **Tight voice edit:** about 0.2 s gaps, 88% talk time, a steady 3.7 words/s. Break the rhythm only once, for the reveal.
7. **A "so" or "but" about every 7–8 seconds.** Add 2–3 absolute words per script.

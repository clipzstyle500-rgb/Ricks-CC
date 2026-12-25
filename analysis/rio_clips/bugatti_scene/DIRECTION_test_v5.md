# DIRECTION: Bugatti test v5, six shots (0–13.95 s, frames 0–418, 30 fps)
Rule (USER_RULES 01, Shot list): every shot is 2–3 s long. Each cut falls in a pause between words (never inside a word), slightly before the key word.
Sets, car, props and camera paths come from the approved v4/v5 Blender sets. The cast is the new Ricks-style rig (`bug_thief`, `bug_girl`), and each character's turn follows the real 3D camera angle.
A = anticipation, X = action, O = overshoot, S = settle. Reactors follow the USER_RULES 01 delays: hat +2 frames, arms +2–3, camera +3–4.

## Shot list

| # | Time (frames) | Words | Action | Expression | Camera move |
|---|---|---|---|---|---|
| 1 | 0.00–2.94 s (0–87), 2.94 s | "This thief stole the exact same Bugatti 365" | Thief walks in to the driver door: A 0–3 weight back, X 4–30 walk, O 31–33 leans past, S 34–40. Then he turns to us (5 frames) and waves (A 4 / X 5 / O 3 / S 4), on "365". | Smug. Blink at 55 → happy grin. | Low angle. Push in from a wide shot of the car to his face (head 0.38 → 0.52 of frame width), with a slight roll −3° → 0. |
| 2 | 2.94–4.96 s (88–148), 2.02 s | "times, and every single night" | The car pops in and out on the beat (every 6 frames). Car in: he hops. Car gone: he jerks back. | Car in: happy. Car gone: shocked (snap, no blink). Last 12 frames: settles happy. | High orbit over the parking spot, 40° around, slowly lowering. Travel cut in (9 frames ease). |
| 3 | 4.96–7.50 s (149–224), 2.54 s | "he brought it back with a full tank of gas. The first time," | The car drives in with its lights on and stops: A small nose dip, O rock forward, S. Macro on the real fuel nozzle. Thief beside it raises a fist: A dip 4, X 3, O 3, S 5. | Side glance at the car → blink 190 → happy. | Ground level: pans with the car, then a macro on the nozzle at "full tank" (5.9 s), then pulls back to the thief (+3 frames after his fist). |
| 4 | 7.50–9.72 s (225–291), 2.22 s | "the young billionaire called the police. But before they finished" | Day. The girl, phone at her ear, shifts her weight; free hand jabs on "police". On "But", she squashes 3 frames, then snaps up (X 4, O 2, S 6). | Angry → shocked snap on "But" (9.1 s). | Dissolve into day. Arc 22° around her while pushing in (head 0.37 → 0.52). The push jumps +3 frames after the snap. |
| 5 | 9.72–11.72 s (292–351), 2.00 s | "the report, the car was back, washed," | The car is back on its spot, gleaming. The thief pops up from behind the car with a cloth and wipes on "washed" (2 strokes on twos). | Proud happy, eyes closed on the wipes. Blink 330 → smug. | Low front three-quarter view of the car, slowly orbiting 25°, rising to reveal the thief. Travel cut in. |
| 6 | 11.72–13.95 s (352–417), 2.23 s | "vacuumed with a brand new air freshener on the mirror." | Macro: the air freshener swings on the mirror (A, then swing out, overshoot, a 3-swing settle). The thief's hand flicks it at the start. | Hand only (no face). | Macro inside the car. Push in on the air freshener (+15 %), with a shallow depth of field on the mirror. |

## Word timings (from `voice/bugatti_rio_fast_words.json`; seconds, and frames at 30 fps)

### Shot 1 (0.00–2.94 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| This | 0.00 | 0.24 | 0–7 |
| thief | 0.24 | 0.44 | 7–13 |
| stole | 0.44 | 0.66 | 13–20 |
| the | 0.66 | 0.84 | 20–25 |
| exact | 0.84 | 1.24 | 25–37 |
| same | 1.24 | 1.52 | 37–46 |
| Bugatti | 1.52 | 1.90 | 46–57 |
| 365 | 1.90 | 2.94 | 57–88 |

### Shot 2 (2.94–4.96 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| times, | 2.94 | 3.86 | 88–116 |
| and | 4.08 | 4.18 | 122–125 |
| every | 4.18 | 4.50 | 125–135 |
| single | 4.50 | 4.74 | 135–142 |
| night | 4.74 | 4.96 | 142–149 |

### Shot 3 (4.96–7.50 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| he | 4.96 | 5.22 | 149–157 |
| brought | 5.22 | 5.34 | 157–160 |
| it | 5.34 | 5.46 | 160–164 |
| back | 5.46 | 5.62 | 164–169 |
| with | 5.62 | 5.76 | 169–173 |
| a | 5.76 | 5.90 | 173–177 |
| full | 5.90 | 6.08 | 177–182 |
| tank | 6.08 | 6.26 | 182–188 |
| of | 6.26 | 6.40 | 188–192 |
| gas. | 6.40 | 6.64 | 192–199 |
| The | 6.92 | 7.02 | 208–211 |
| first | 7.02 | 7.16 | 211–215 |
| time, | 7.16 | 7.46 | 215–224 |

### Shot 4 (7.50–9.72 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| the | 7.58 | 7.66 | 227–230 |
| young | 7.66 | 7.82 | 230–235 |
| billionaire | 7.82 | 8.12 | 235–244 |
| called | 8.12 | 8.36 | 244–251 |
| the | 8.36 | 8.50 | 251–255 |
| police. | 8.50 | 8.74 | 255–262 |
| But | 9.10 | 9.14 | 273–274 |
| before | 9.14 | 9.40 | 274–282 |
| they | 9.40 | 9.54 | 282–286 |
| finished | 9.54 | 9.72 | 286–292 |

### Shot 5 (9.72–11.72 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| the | 9.72 | 9.84 | 292–295 |
| report, | 9.84 | 10.10 | 295–303 |
| the | 10.38 | 10.44 | 311–313 |
| car | 10.44 | 10.58 | 313–317 |
| was | 10.58 | 10.70 | 317–321 |
| back, | 10.70 | 10.98 | 321–329 |
| washed, | 11.18 | 11.40 | 335–342 |

### Shot 6 (11.72–13.95 s)

| Word | Start s | End s | Frames |
|---|---|---|---|
| vacuumed | 11.72 | 12.20 | 352–366 |
| with | 12.20 | 12.32 | 366–370 |
| a | 12.32 | 12.44 | 370–373 |
| brand | 12.44 | 12.70 | 373–381 |
| new | 12.70 | 12.86 | 381–386 |
| air | 12.86 | 13.02 | 386–391 |
| freshener | 13.02 | 13.36 | 391–401 |
| on | 13.36 | 13.46 | 401–404 |
| the | 13.46 | 13.54 | 404–406 |
| mirror. | 13.54 | 13.72 | 406–412 |

## Reactions
- Hat (beanie): +2 frames after every head move.
- Car body: +2 frames after the stop (rocks, then settles).
- Air freshener: +2 frames after the hand flick, then swings 3 times, each smaller.
- Camera: +3–4 frames after a big action (the fist, the shock).

Checks after rendering: `tool/style_check.py --short`, `tool/outline_check.py bug_thief bug_girl`, and the contact sheet by eye. Numbers stay in the voice only; nothing is written on screen.

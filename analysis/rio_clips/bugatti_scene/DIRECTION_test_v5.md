# DIRECTION: Bugatti test v5, six shots (0–14.0 s, frames 0–419, 30 fps)
Rule (USER_RULES 01, Shot list): every shot is 2–3 s long. Each cut falls in a pause, slightly before the key word.
Sets, car, props and camera paths come from the approved v4/v5 Blender sets. The cast is the new Ricks-style rig (`bug_thief`, `bug_girl`), and each character's turn follows the real 3D camera angle.
A = anticipation, X = action, O = overshoot, S = settle. Reactors follow the USER_RULES 01 delays: hat +2 frames, arms +2–3, camera +3–4.

## Shot list

| # | Time (frames) | Words | Action | Expression | Camera move |
|---|---|---|---|---|---|
| 1 | 0.0–2.9 s (0–86) | "This thief stole the exact same Bugatti 365 times" | Thief walks in to the driver door: A 0–3 weight back, X 4–30 walk, O 31–33 leans past, S 34–40. Then he turns to us (5 frames) and waves (A 4 / X 5 / O 3 / S 4), on "365". | Smug. Blink at 55 → happy grin. | Low angle. Push in from a wide shot of the car to his face (head 0.38 → 0.52 of frame width), with a slight roll −3° → 0. |
| 2 | 2.9–5.0 s (87–149) | "times, and every single night" | The car pops in and out on the beat (every 6 frames). Car in: he hops. Car gone: he jerks back. | Car in: happy. Car gone: shocked (snap, no blink). Last 12 frames: settles happy. | High orbit over the parking spot, 40° around, slowly lowering. Travel cut in (9 frames ease). |
| 3 | 5.0–7.4 s (150–221) | "he brought it back with a full tank of gas. The first time," | The car drives in with its lights on and stops: A small nose dip, O rock forward, S. Macro on the real fuel nozzle. Thief beside it raises a fist: A dip 4, X 3, O 3, S 5. | Side glance at the car → blink 190 → happy. | Ground level: pans with the car, then a macro on the nozzle at "full tank" (5.9 s), then pulls back to the thief (+3 frames after his fist). |
| 4 | 7.4–9.8 s (222–293) | "the young billionaire called the police. But before they finished" | Day. The girl, phone at her ear, shifts her weight; free hand jabs on "police". On "But", she squashes 3 frames, then snaps up (X 4, O 2, S 6). | Angry → shocked snap on "But" (9.1 s). | Dissolve into day. Arc 22° around her while pushing in (head 0.37 → 0.52). The push jumps +3 frames after the snap. |
| 5 | 9.8–12.0 s (294–359) | "report, the car was back, washed, vacuumed" | The car is back on its spot, gleaming. The thief pops up from behind the car with a cloth and wipes on "washed" (2 strokes on twos). | Proud happy, eyes closed on the wipes. Blink 330 → smug. | Low front three-quarter view of the car, slowly orbiting 25°, rising to reveal the thief. Travel cut in. |
| 6 | 12.0–14.0 s (360–419) | "with a brand new air freshener on the mirror." | Macro: the air freshener swings on the mirror (A, then swing out, overshoot, a 3-swing settle). The thief's hand flicks it at the start. | Hand only (no face). | Macro inside the car. Push in on the air freshener (+15 %), with a shallow depth of field on the mirror. |

## Reactions
- Hat (beanie): +2 frames after every head move.
- Car body: +2 frames after the stop (rocks, then settles).
- Air freshener: +2 frames after the hand flick, then swings 3 times, each smaller.
- Camera: +3–4 frames after a big action (the fist, the shock).

Checks after rendering: `tool/style_check.py --short`, `tool/outline_check.py bug_thief bug_girl`, and the contact sheet by eye. Numbers stay in the voice only; nothing is written on screen.

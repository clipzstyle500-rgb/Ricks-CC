# DIRECTION: Bugatti test v5 (0–9.1 s, frames 0–272, 30 fps)
Sets, car, props and camera paths are the approved v4/v5 Blender sets (sets v3 "Ok", v4 "Great", v5 "Good").
New: characters are Ricks-style rig drawings (`bug_thief`, `bug_girl`), placed in 3D. Each one turns by the real camera angle, so the face turns as the camera moves around.
A = anticipation, X = action, O = overshoot, S = settle. Reactors follow the USER_RULES 01 delays.

| Shot | Frames | Words | Who | Direction |
|---|---|---|---|---|
| 1 hook | 0–37 | "This thief stole" | car | The car launches off its spot toward the gate. The camera swoops from high to low, with a roll. No people. |
| 2 driver | 38–86 | "the exact same Bugatti 365 times" | thief | **38–41 A**: weight back. **42–56 X**: walks in from the side (12-frame steps) to stand by the driver door. **57–59 O**: leans 4° forward past the stop. **60–65 S**: settles, breathing. Smug face. **69–71 blink** → happy. **72–86**: wave (A 4 dip, X 5 rise, O 3, S 4, then waves). Hat (beanie) +2 frames. Camera pushes in from low; head at 0.38 → 0.52 of frame width. |
| 3 counter | 87–122 | "times" | thief + car | The car pops in and out every 6 frames. Car on: thief hops (celebrate), happy. Car off: shock snaps (round eyes, small "o"). A shock snaps, so no blink. High orbit camera. |
| 4 back | 123–167 | "and every single night he brought it back" | car, then thief | The car drives in with its lights on (123–159). Thief leans, eyes following the car (side glance, turned toward it). **150–152 blink** → happy. **153–156 A** fist dips, **157–159 X** fist up by the shoulder, **160–162 O**, **163–167 S**. The camera reacts +3 frames: pans from the car onto the thief. |
| 5 fuel | 168–206 | "with a full tank of gas" | thief | Macro on the real nozzle, then pull back to the thief. Happy, breathing, fist still up (held from shot 4). |
| 6 police | 207–272 | "the first time, the young billionaire called the police" | girl | Day. The girl stands with the phone at her ear (real 3D phone over her hand). Angry, breathing, head turned 20° toward the camera's right. **246–248 A**: small squash. **249 snap** → shocked (round eyes, "o"). **249–252 X**: head back, body lifts. **253–254 O**, **255–260 S**. The phone stays at the ear. Camera push +3 frames after the snap. |

Checks after rendering: `tool/style_check.py --short` (sections 01–04), `tool/outline_check.py bug_thief bug_girl`, and look at the contact sheet by eye.

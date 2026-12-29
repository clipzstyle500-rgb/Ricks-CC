# DIRECTION: actions test (rail_boss), frame by frame
30 fps, 1 frame = 33 ms. Total 577 frames (19.2 s). Frame numbers are global (frame 0 = video start).
Each action has 4 parts: **A** anticipation (small move the other way), **X** action, **O** overshoot (goes a little past), **S** settle (comes back and rests, but never freezes: breathing keeps going).

## Measured Ricks timing (the base for every number below)
| Fact | Ricks | Source |
|---|---|---|
| Head turn | 5–6 eased frames; hat turns and tilts ~10° with the head | pass 42, frames 316–322 |
| Blink | 3 frames: squint, closed, squint. Hides an expression swap | pass 20, shot 25 frames 10–12 |
| Expression hold (not talking) | 7–12+ frames, then an instant swap | PLAYBOOK |
| Shock | head goes back, eyes become round, body lifts, about 4 frames | pass 42, frames 1080–1084 |
| Mouth while talking | changes nearly every frame (~16/s) | pass 20 |
| Camera travel | ~18 frames speeding up, ~18 slowing down; zero shake | PLAYBOOK |
| Body | never fully freezes; small sway between beats | pass 42 |

## Who reacts (one character in this test)
The **reactors** are the secondary parts and the camera. Each one follows the main move a set number of frames later:
| Reactor | Follows | Delay | What it does |
|---|---|---|---|
| Hat | head | **+2 frames** | tilts opposite the move (up to 6–10°), overshoots, settles in 4 frames |
| Hair tufts | head | +1 frame | small swing the same way as the hat |
| Arms (when not the action) | body | +2–3 frames | swing behind the body move, then settle |
| Eyes / expression | action start | at the blink (3 frames) | a new face lands on the blink's last frame |
| Sweat drop (scared) | shock | +4 frames | appears, slides down |
| Water ripples (swim) | hand hits water | +2 frames | ring grows and fades over 30 frames |
| Camera | action peak | **+3–4 frames** | eases into a push (or pull on every 3rd shot), never a shake |

**More than one character (next scenes):** the listener reacts **6–8 frames** after the speaker's action peak. First the eyes move (+6 frames), then the head turns (+8 frames, a 5–6 frame eased turn), then the body (+10–12 frames). A big shock spreads faster: everyone reacts within **3–4 frames**. (Frames 6–8 are our animation standard. Ricks measured only that the listener looks at the speaker, pass 42.)

---

## Shot 1: full 360° turn, frames 0–83 (84 f)
| Frames | Who | A / X / O / S | Action |
|---|---|---|---|
| 0–11 | rail_boss | S | front view, breathing; camera push starts on frame 1 |
| 12–14 | rail_boss | A | head and body turn back 8° (the opposite way) |
| 15–20 | rail_boss | X | eased turn to 90° (side view), 6 frames |
| 21–23 | rail_boss | O | goes 6° past (96°) |
| 24–27 | rail_boss | S | settles back to 90° |
| 17–29 | hat | reaction +2 | tilts −6°, overshoots, settles |
| 28–43 | rail_boss | A X O S | the same 16-frame beat: 90° → 180° (back of head) |
| 44–59 | rail_boss | A X O S | 180° → 270° |
| 60–75 | rail_boss | A X O S | 270° → 360° (front again) |
| 73–75 | eyes | blink | squint, closed, squint; lands back on front |
| 76–83 | rail_boss | S | front view, breathing |

## Shot 2: close up, breathing and blink, frames 84–143 (60 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 84–143 | rail_boss | S | breathing cycle every 48 frames: chest up, shoulders up, head bobs 0.012 D |
| 114–116 | eyes | blink | squint, closed, squint; swaps deadpan → smug |
| 117–143 | rail_boss | S | smug held (27 frames, more than the 7–12 minimum) |
| 87 → | camera | +3 | slow push, about 0.5 % a frame |

## Shot 3: walk, frames 144–207 (64 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 144–147 | rail_boss | A | weight shifts back, lean −3° |
| 148– | rail_boss | X | walk cycle of 16 frames: contact (f 0), down with squash 0.97 (f 2), passing (f 4), up (f 6); then the other foot |
| 149– | arms | +1–2 | swing opposite the legs, outside the body |
| 150– | hat | +2 | bobs after the head on each step |
| 144– | camera | track | follows at the walk speed; the room scrolls behind |

## Shot 4: run, frames 208–267 (60 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 208–211 | rail_boss | A | crouch, lean back 4° |
| 212–214 | rail_boss | X | launch forward, lean 12° |
| 215– | rail_boss | X | run cycle of 12 frames: arms pump at 90°, knees high |
| 216– | hat | +2 | tilts back −3° on every stride |
| 208– | expression | — | angry (lands on the blink at 208–210) |

## Shot 5: jump, frames 268–303 (36 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 268–275 | rail_boss | **A** | crouch 8 frames: hips drop 0.22 D, squash 0.92, arms swing back |
| 276–279 | rail_boss | **X** | launch 4 frames: stretch 1.10, arms up |
| 280–294 | rail_boss | X | in the air 15 frames: top at 287 with knees tucked |
| 278–296 | hat | +2 | stays low on the launch, tilts −6° at the top |
| 284 | expression | blink 282–284 | deadpan → happy at the top |
| 295–298 | rail_boss | **O** | land squash 4 frames: 0.88, knees bent, arms out |
| 299–303 | rail_boss | **S** | settles 5 frames to standing |
| 298–301 | camera | +3 | eases into a small push after the landing (no shake) |

## Shot 6: swim, frames 304–363 (60 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 304–363 | rail_boss | X | treading water: arm strokes in a 30-frame cycle, body bobs in 15 frames |
| stroke +2 | ripples | reaction | ring grows from the hands and fades |
| 304– | expression | — | shocked (round eyes, small o mouth) |
| head and shoulders | — | rule | always above the water line |

## Shot 7: sneak, frames 364–411 (48 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 364–367 | rail_boss | A | sinks into a crouch (hips −0.14 D) |
| 368– | rail_boss | X | step cycle of 24 frames: slow lift (8 f), toe hold in the air (4 f), soft plant (6 f), hold (6 f) |
| 368– | hands | — | up by the chest, small finger wiggle |
| 364– | expression | — | suspicious (side look) |

## Shot 8: wave, frames 412–456 (45 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 412–414 | eyes | blink | lands happy on 414 |
| 412–415 | arm | **A** | dips down and back 4 frames |
| 416–420 | arm | **X** | rises 5 frames |
| 421–423 | arm | **O** | goes 10 % above the wave height |
| 424–427 | arm | **S** | settles at the wave height |
| 428–451 | hand | X | three waves, 8 frames each |
| 418– | head | +2 | tilts toward the waving hand, 3° |
| 452–456 | arm | S | starts to come down |

## Shot 9: point, frames 457–492 (36 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 457–459 | eyes | blink | angry brows land on 459 |
| 457–461 | arm + body | **A** | arm pulls back to the chest, body leans back 3°, 5 frames |
| 462–464 | arm | **X** | shoots out to point, 3 frames (fast) |
| 465–467 | arm + body | **O** | arm 10 % past, body leans forward 5° |
| 468–473 | arm + body | **S** | settles back to a straight point, 6 frames |
| 466–470 | hat | +2 | tips forward, then settles |
| 465–468 | camera | +3 | eases into a push toward the face |
| 474–492 | rail_boss | S | point held, breathing |

## Shot 10: celebrate, frames 493–540 (48 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 493–495 | eyes | blink | laughing face lands on 495 |
| every 16 f | rail_boss | A X O S | crouch 3 f → up 5 f → top 2 f → down 4 f → land squash 2 f (3 hops) |
| hop +2 | fists | reaction | pump up after the body |
| hop +2 | hat | reaction | tilts ±5° |

## Shot 11: scared, frames 541–576 (36 f)
| Frames | Who | Part | Action |
|---|---|---|---|
| 541–543 | rail_boss | **A** | small squash down, 3 frames |
| 544 | eyes | snap | round eyes on 1 frame. No blink: a shock is instant |
| 544–547 | rail_boss | **X** | shock, 4 frames (Ricks 1080–1084): head back, body lifts 0.06 D |
| 546–547 | hands | +2 | fly up by the face |
| 548–549 | rail_boss | **O** | lifts 2 frames past |
| 550–555 | rail_boss | **S** | settles into knees together |
| 548 | sweat drop | +4 | appears and slides down |
| 556–576 | rail_boss | S | fast shiver, 6 shakes a second (body only, camera still steady) |
| 547–550 | camera | +3 | quick push in on the face |

## Checks before sending
- Every action shows all four parts (A, X, O, S). No pose starts or stops dead.
- The hat reacts 2 frames late on every head move. The camera reacts 3–4 frames late, with no shake.
- A new expression lands only on a blink. The one exception is a shock, which snaps.
- `tool/style_check.py` and `tool/outline_check.py` have no FAIL (USER_RULES 00).

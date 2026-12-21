# Why pilots v3 was bad next to Ricks Clips (user: "very bad, no camera tracking, no character turning")

The user was right. v3 repeated the mistake from pass 26 (Milo test clip v1, rated 1/100): it **zoomed and slid
finished pictures**. A flat picture has no depth, so nothing in the frame moves against anything else, and nobody moves.

## Measured with the same tool as Ricks (scripts/camera_measure.py, 14 hits)
| What | Ricks (median) | v3 | Meaning |
|---|---|---|---|
| Depth movement (parallax) | 0.25 | **0.07** | near things never slid past far things |
| Fast camera moves (p90 speed) | 1.6 | **0.25** | no crane, whip or orbit; only slow zooms |
| Frames with the camera moving | 50 % | **7 %** | the slow zoom was too small to count |
| Frames with roll | 19 % | 6 % | |
| Mouth moving with the voice | every frame (16 changes/s) | **never** | frozen faces |
| Blinks, head turns, arm moves | yes | **none** | characters were stickers |

## The mistakes, one by one
1. **Stills, not shots.** Every shot was one picture. Ricks renders a 3D set and moves a real camera through it.
2. **Frozen characters.** No lip sync, no blinks, no turns (Ricks: one tilted in-between frame, then the new pose),
   no gestures. "Thumbs up", "shrug", "eats pasta" were frozen poses.
3. **Camera speed curve wrong.** v3 zoomed at an even slow speed. Ricks moves fast early (speed peak ~25 % into the
   shot) and settles at the cut.
4. **No depth layers in inserts.** The tray top views were one flat layer.
5. **Whoosh on every slide.** The playbook already said: sparse SFX, no whoosh on every travel.
6. I scored v3 with the edit scorecard only (cuts, transitions, loudness). That tool cannot see parallax or
   character motion, so it looked "OK". The camera tool from pass 26 should have been run before sending.

## v4 fix (scripts/pilots_video_3d.py)
- Every frame rendered in 3D: dolly, crane-down, orbit arcs, trucks, fast pull-out reveals, rolls; Ricks speed curve.
- Rio's mouth follows the voice loudness every frame (6 shapes). 3-frame blinks. Head turns with a tilted smear frame.
  Eased arms: lifts the tray, shrug then point, thumb up, fork to mouth in a loop, chewing on the hook, sick sway,
  attendant walks in and pushes the cart, stink lines and fly move.
- Top views: counter and trays move at different speeds (parallax); the hand slides the trays apart.
- Sky: cloud puffs at different depths so the plane moves against them.
- Sound: only 2 whooshes (the two dives) + alarm beeps; music bed ~20 dB under the voice; -14 LUFS.

## Result (same camera tool, 14 Ricks hits)
| What | Ricks median (p25-p75) | v3 (flat stills) | v5 (3D, animated) |
|---|---|---|---|
| Picture movement (flow) | 0.64 (0.48-0.73) | 0.20 | 0.76 |
| Depth movement (parallax) | 0.25 (0.20-0.31) | 0.07 | **0.31** |
| Fast camera moves (p90) | 1.61 (1.49-2.31) | 0.25 | **1.41** |
| Frames camera moving | 50 % (40-55) | 7 % | 72 % |
| Frames with roll | 19 % (16-28) | 6 % | 37 % |
| Lip sync / blinks / turns / gestures | yes | none | yes |

v4 had too much roll (50 %) and an arm that swung across the body in the shrug; v5 fixed both and calmed 6 shots.
Still a bit busier than Ricks (typical speed 0.62 vs 0.30); next step would be 2-3 true hold shots.
Edit scorecard: 20/36 (travel 57 %, camera moving 61 %, -14.2 LUFS in range). The cut detector reads some
dissolves/sprite swaps as cuts. Still off for script reasons: 26 s length, no "you", captions off by user rule.

## v6: transitions and sound effects (user: "transition look bad, sound effect on things not transition")
- v5 slid flat panels across the screen and used 12-frame dissolves. Ricks never does that: frame-by-frame
  (Instinct video, `ricks_travel.jpg`) shows the camera flying continuously through the 3D world, and dissolves are 3-5 frames.
- v6, scene by scene:
  - same set (cockpit 8→9, 9→10, 11→12, 13→14, 15b→16a, 16a→16b): ONE 3D camera move from shot A's framing to shot B's,
    eased, cranes up a little mid-move, poses switch at peak speed
  - new place (1→2, 2→3, 4→5, 5→6, 7→8, 14→15a, 15a→15b): the camera whips up/down/left/right out of A, 4-frame blend at
    peak speed, B's camera settles (cockpit tilts up into the sky, sky tilts down onto the airport, ...)
  - 3→4, 6→7, 10→11, 12→13: 4-frame dissolves with both shots still moving
- Sound effects on the things on screen, not on transitions (ElevenLabs SFX, rio_clips/sfx/): bites, plane dive, airport,
  trays sliding, fly-by, kitchen ding, tray clacks, sparkles, fly buzz, stomach gurgle, thumbs-up ting, alarm, cart,
  fork + slurp, wink.
- Scorecard 22/36: travel 64 %, dissolve 23 %, cut 14 % (reads some fast whips as cuts), camera moving 61 %, -14.2 LUFS: all in range.

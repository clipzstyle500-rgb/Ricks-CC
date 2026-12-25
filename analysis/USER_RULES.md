# USER RULES — read before EVERY scene, image, sound or video (strict)

The user's standing order (2026-12-22):
> "If I tell a mistake, don't make it in another video. All videos in Ricks Clips format and style.
> If I say good, keep it. If not good, delete it. Every time I tell you something, don't repeat the mistake; add all the details I told."

How to use this file:
- Before building anything, check every NEVER and KEEP line below.
- When the user flags a new mistake, add it here in the same turn, then commit.
- When the user says "good" or "ok", move that thing to KEEP.
- When the user says something is bad, delete that output (or replace it) and add the reason to NEVER.

## 00. STRICT STYLE NUMBERS: every video, every test (user, 2026-12-25: "This rules so strict ... every single I asked")
All numbers come from STYLE.md (the 14 Ricks hits, every frame). Before sending ANY test or final video:
1. Run `python analysis/tool/style_check.py VIDEO.mp4 --out <video>_style.md` (`--short` for a test clip under 20 s skips section 05).
2. Run `python analysis/tool/outline_check.py <character ids>` for every character in the video.
3. Every FAIL gets fixed before sending. If one can't be fixed, say which one and why, in the reply.

| Section | Must be (Ricks median, OK range) |
|---|---|
| 01 Colour | frame L 47 (40–63), saturation 46 (35–58), warmth +3 (−4 to +12), colourfulness 33 (24–40), 1–2 signature colours per video |
| 02 Line weight | character outline 3.6 % of head width (2.8–4.2); set lines about 4 px at 1080 (2–6), always thinner than character lines |
| 03 Light | contrast 19 (15–23), clipped ≤ 3 % (aim 1.2), deep shadow about 3.4 % (0.1–10), highlights warmer than shadows by about 10 b (3–30) |
| 04 Camera move | moving 82 % of frames (70–97), push-in 54 % (36–77), pull-out 22 % (8–34), pan-only ≤ 8 % (3); drift about 14 px/s, roll about 1.1°/s |
| 05 Shot length | 28 shots per minute (20–39), median shot 1.8 s (1.3–2.8), shots of 5 s or more ≤ 15 % (about 1 per video) |
| Characters (every one, user: "I tell characters also") | outline 3.6 % of head width (2.8–4.2), `tool/outline_check.py all` must be ALL PASS; face WHITE L 85–97, no grey; eyes 0.30 D apart, 0.51 D down; torso width 0.83 D (0.58–1.09), torso height 0.93 D; limbs 0.045 D thick (0.04–0.055), hands 0.12 D, leg gap 0.27 D (`character_body_proportions.csv`) |

## 0. Format: every video
- Ricks Clips format: vertical 1080x1920, 30 fps, about 55–65 s, narrator starts at 0.0 s, about 210–235 words at about 3.7 words/s.
- Hook in the first 3 s, with a picture of the end result.
- Last shot medium or wide, looping back to the hook.
- Run `tool/ricks_scorecard.py` and `tool/frame_check.py` before sending. Target 30+/36 (the hits score 25–35).
- Sound master at **−14 LUFS**, peak at or below −1 dB.
- Brand: **Rio Clips** (never "Milo").

## 1. NEVER (mistakes the user already flagged)
- NEVER numbers in scenes or pop-ups (no 365, 7:00, $10,000, day counters): no words, letters, names, logos OR numbers on screen ("Don't add number in scene", 2026-12-24; this replaces the earlier yes to numbers).
- NEVER the v4 test look (Bugatti, "Still bad look lik le ricks clips style"). Gaps vs the Ferrari ref, checked side by side: (1) villa too plain and flat, cream too yellow, few depth layers; ref has rusticated quoins, deep window recesses, fan bars, thick cornices; (2) sky too saturated blue, ref is pale hazy; (3) car looks like a toy with a glowing cyan plate under it, ref car is glossy and real; (4) colours too saturated (Standard view), ref is soft filmic; (5) characters: ref draws thin stick limbs, tall bean body, costume detail lines.
- NEVER ask the user to find mistakes. Check every frame yourself against the Ricks reference; when you see a mistake, fix it before sending ("Don't make mistakes if you think mistakes fix it don't ask me", "I need exactly ricks clips so carefully handled every scene making", 2026-12-24).
- NEVER read "make it like that video and improve ok" as approval. It means "do what I asked first: match the reference look". Only "good"/"ok" about a shown result counts as approval, and ask if unsure (Bugatti v3 look, "No no scene bad").
- NEVER the v3 look sets: peach toy villa with teal shutters and flat-lit courtyard were still "scene bad" even with photo textures. Scenes must look like the user's Ferrari reference: realistic 3D villa (warm brown/ochre plaster, cream stone arches all along both floors, black iron railings, dark wood doors, red tile roof edge), dark irregular flagstone ground, cypress trees, warm low sun with long soft shadows, rich depth (Bugatti v3, 2026-12-24).
- NEVER small characters far from the camera in character shots. Ricks frames (Ferrari ref 9.5 s, 31 s, 41 s) put the camera very close and a little LOW, wide lens: the head fills about 0.50-0.65 of the frame width, top of head near the top edge, body cut at the knees or shins, background villa big and behind. v2 test had head ~0.25 of frame with lots of floor ("Sill bad", Bugatti v2 test, deleted).
- NEVER toy-like plastic sets next to Ricks: Ricks sets use realistic textures (real stone, brick, wood, real-looking plants and warm sun) with the flat cartoon characters on top. Match that contrast (Bugatti v2 test).
- NEVER render a whole video before a short test is approved. First render a ~10 s test of 3-4 shots with the real camera + character animation, check it against Ricks frames side by side, send it, get "ok", THEN render the rest ("you waste lot of tym", Bugatti v1, deleted).
- NEVER a camera that just slides past a set. The camera TRACKS the character: face locked near x 0.50, y 0.44, head about 0.40 of frame width in medium shots, push-in +17 % on the face through the shot, pans/travels follow the character as it moves, and cuts to the reaction face ("Camara tracking character eye and mouth and all body", "No Camara moment look like ricks clips style", Bugatti v1).
- NEVER silent mouths while the narrator talks: the character in shot talks (mouth swaps nearly every frame, 6 shapes, driven by the voice), eyes blink and look at the action, the head turns (pass 42), the body moves (arms gesture, shock = head back, round eyes, body lifts). Do every item in the Camera and edit rules below; skipping one is a repeat mistake (Bugatti v1).
- NEVER silly shots: no car filling the frame edge as it passes the lens, no empty set shots with tiny or no characters, no shots where nothing happens, no props floating. Every shot has a character or a clear story object doing the story beat (Bugatti v1).
- NEVER over-lit scenes: no blown white windows, walls or shop fronts. Check every still: under 2% of pixels clipped (>250), except the white faces ("some scene over lighting check", Bugatti v3).
- NEVER an arm pose that folds the hand onto the chest or across the dress (arm angle -140 to -160 in milo_sprite). Use natural poses: rest, point (20), wave (60), phone at the ear (80, 0.42, hold='phone'). Give a character the prop the story says (phone for a call, coffee and croissant for the guards). Never cut a character in half at the frame edge ("some scene mistake character check", Bugatti v3).
- NEVER plain white/empty backgrounds: build sets rich and detailed like Ricks Clips, with eye-catching colour (warm walls, roof tiles, flowers, plants, patterned stone, lamps), not white only ("Background look bad more detailed add like ricks clips and color add eye catching not white only", Bugatti v1).
- NEVER a toy/blob car: a named car must look like that car (Bugatti = low wide hypercar, matte grey + bright cyan accents, horseshoe grille, sharp LED headlights, big dark multi-spoke wheels with cyan rims, rear wing) but with NO badge or logo ("car look bad Bugatti look this", user photo, Bugatti v1).
- NEVER random camera angles for a story set: build every scene like the user's reference video (one fixed hero angle with the car centred, the same angle for day/night, car close-up inserts, a shop row with only the sign changing), in Rio Clips style ("All scene build like I send video but my style", Bugatti).
- (tech) NEVER overlap two flat ground planes at the same height in Cycles: the overlap renders pure black (Bugatti set, 2026-12-23).
### Camera and edit
- MUST follow the 14-video camera rules (user, 2026-12-22, "Must Ricks Clips 14 video style camera travel"):
  - travels eased about 18 frames in and 18 frames out, with the switch at peak speed;
  - camera moving about 58 % of the time; push-ins about 0.5 % per frame (about 20 % a shot);
  - ZERO shake and NO motion blur. Rolls only on big story moments (up to about 7°/s, about 4 per video);
  - never more than 4–5 s without a cut or a move; keep the camera still during a dissolve;
  - about 10 % insert shots (a close-up of an object or action, e.g. boots on planks, the bolt);
  - face near x 0.50, y 0.44; frame 0 bright and bold; camera moving from frame 1.
- NEVER a slideshow or 2D zoom on still pictures. Use a real 3D moving camera in every shot ("no Camara moment", "slide show don't add").
- NEVER bad or obvious transitions. Use camera travel, dissolves and whips, like Ricks.
- NEVER put sound effects only on transitions. Put SFX on on-screen actions (steps, snap, crash, splash, laugh, whistle…).
- NEVER heads that always face the camera. Heads TURN to look at the speaker or the action: face slides on the head, the hat turns with it, 5–6 eased frames with a blink at the swap (pass 42, cart video).
- NEVER paper-standing characters that do nothing (user, 2026-12-22). Every character has idle life: blinks on its own rhythm, breathing bob, body sway, arm swing on the march, hand gestures and chatting when standing.
- NEVER flat still pictures of people in a set (the bridge villagers were PNG planes). Every person is a live cast card with head turns and idle life.
- NEVER keep characters stiff. Add character turning, blinks, mouth moving and 3D feel.
- NEVER flicker or blur problems.
- NEVER too many far-away shots with small characters. Aim for about 40 % medium, 8 % close-up and 10 % insert shots, and keep Rio big (head about 0.40 of frame width) in many shots. (Comparison of 2026-12-22: v5 had 65 % wide.)
- NEVER frames that are mostly water or sky. One colour should cover at most about 60 % of the frame.

### Sound
- NEVER background noise or hiss (ambience beds of river, town or wind under the voice). Keep the background clean: voice, soft music and action SFX only.
- NEVER louder than −14 LUFS. Music bed about 20 dB under the voice (hits 17–25 dB), never silent.
- NEVER pitch-shift or change the user's picked voice (bridge v6: raising it 2 semitones to 198 Hz was called "voice bad, replace my previous voice"). Use the original Rio voice as recorded (`bridge_rio_fast.mp3` style: fast, no pitch change). Make a new voice only if the user asks, and get a yes on a sample first.
- NEVER a slow voice. Speed it to about 210–225 words per minute.

### Look, light and colour
- NEVER a grey or dark face. The face stays WHITE and bright (L 85–97), with no shading on it.
- NEVER wrong shadows: the shadow side must follow the sun, and there are no box-shaped shadows.
- NEVER scene colours that don't match. Each scene needs the Ricks colour tone and warm sun light, kept the same through the scene.
- NEVER crushed black or a burnt white sky. Lift blacks, avoid shooting into the sun, and keep clipped white under 3 %.
- NEVER weak or empty backgrounds. Add houses, trees, props, people and detail ("add some house or whatever look great").
- NEVER too few people. Beach 30–50, train station 20–30, main road 3–10 people with cars, bikes and a bus. Close story scenes have 1–5 people.

### Characters and dress
- NEVER bad dress colours or flat dresses. Use dress-code colours with detail (straps, belt, seams, buckle) and good fit. Every scene and story gets a new, unique dress.
- NEVER dress brightness too high. Keep it lower, with a little contrast.
- NEVER thick arms and legs. Use 2B (arms 0.052, hands 0.13 of head width).
- NEVER straight-stick legs only. Bend the knees in walk, sit and crouch poses.
- NEVER food or props that look fake. Use real food on plates and real detail.

### Content
- NEVER names, letters, words or logos in scenes. Signs and banners are blank.
- NEVER copy Ricks' characters, footage, music, lines or voice. Copy only the techniques.
- NEVER wrong-period items (1831: no hard hats and so on).
- NEVER captions until the user says so ("Captions not add now after I tell").
- NEVER spend vidIQ credits without a quote and a "yes". The user said "No thanks".

| NEVER a stiff, front-facing, full-body pose for an action close-up (western draw v1 vs Ricks: user "not match", 2026-12-25). Action close-up = camera very close (head ~70% of frame width, cut at the chest), body + head tilted, bendy rubber arm, the prop (gun) big in the foreground, big painted aura behind, background heavily blurred/painted. |
| NOTE: user asked for the Ricks cowboy outfit and gun-draw scene ("This out fit this like person", 2026-12-25). Built as Rio's own version: red western shirt with own yoke stitching, black hat with gold band, holster, golden aura, sweat drops, pebbles; Rio's face and hair kept; no exact copy of their shirt pattern or shot. |

| NEVER mention, ask about or use Rio (colour picks, outfits, western Rio, Rio in scenes) until the user says to (user: "Not riooooo", "Don't make mistake", 2026-12-25). Rio questions are off the table. Build casts in the Ricks look as our own characters, not 1:1 copies. |
| NOTE (2026-12-25, user: "Ricks clips character I tell not mine"): library drawn.png looked like OUR kit, not Ricks. The user wants the Ricks look. Limit: no 1:1 copies of their characters as assets for our videos (copyright / channel strike risk). Their real characters stay in the library as study files (ref.jpg + full details). Next step offered: rebuild the kit to match the Ricks drawing style closely. |

## 2. KEEP (user said good or ok)
- Bugatti sets v5 ("Good"): car close-ups as their own macro sets: pine-tree freshener on red string under mirror, black GPS tracker with green LED under cyan seat, envelope with red wax seal on grey bonnet under wiper, villa blurred behind.
- Bugatti sets v4 ("Great"): toned-down lighting (<2% clipped), unmirrored character cards, girl phone at ear, gold hair stick, guards with coffee + croissant, natural arm poses (point 20 / 160, wave 60, phone 80), characters fully in frame.
- Bugatti sets v3 ("Ok"): Riviera villa courtyard with furniture, living room, shop street, garage, car inserts, grey+cyan hypercar (bugatti_set.py, bugatti_props.py, bugatti_car.py).
| What | User said |
|---|---|
| Head shape 6: tall dome, flat jaw | "6 great" |
| Rio: white face, green hair, now MESSY hair (E); outfit = Ricks-style one-colour pullover (colour pick pending). Trendy jacket (5) dropped: user said "No no ricks clips outfit" | user pick "E" (2026-12-25) |
| Face brightness (bridge stills) | "This brightness face good" |
| Arms and hands 2B (asked for thicker, then settled on 2B) | pass 41 |
| Sit and crouch poses like Ricks | asked for and added |
| Bridge soldier: red coat (4), white X straps, hat 7 (black shako) | "4", "7" |
| Fast voice (pauses cut, sped up) | "Fast ok" |
| Bugatti girl 1: long red silk dress (user photo style: mandarin collar, frog buttons, flower print, slit), black bun + pin (`bugatti_cast.GIRL`) | "Girl one ok" (2026-12-23) |
| Thief look 1 (striped shirt, black beanie, black eye mask, green hair showing), in EVERY scene (no suit change) | "Theif one ok", "Every scene" (2026-12-23) |
| Rio Narrator voice 2 (G38Bs…), fast recipe, NO pitch change: Bugatti test voice | "Yes" (2026-12-23) |
| Narrator voice 2 (about 197 Hz, lively) | "voice 2 save" |
| Ship scene look | "Ship ok" |
| Wave and character improvement | "Good improvement" |
| Bridge v5 video: 3D camera travel, action SFX, no ambience, −14 LUFS | "now video ok but normal" (OK, but needs to be better than normal) |

## 3. Open: next fixes for the bridge video (from `scorecards/bridge_v5_vs_ricks.md`)
- Move closer, or put Rio or a soldier face in front, on shots 4, 8, 9, 16, 17, 20 and 25.
- Grade: softer S-curve, lifted blacks, no burnt sky.
- Less water in the frame. Fix the dusk shot (17).
- Hold the camera still for about 1 s on 2–3 shots.
- Voice: DONE 2026-12-23. The pitched voice was rejected; the bridge uses the user's previous voice (bridge_rio_fast.mp3) again.

## 4. Audit after every version
- Check every request from the session in a table (see `scorecards/bridge_v6_audit.md`) before sending a video.

| NEVER move a character's mouth with the narrator all the time. The mouth talks ONLY when that character's own voice/line is playing; otherwise expressions only (smirk, happy, shock, deadpan). User 2026-12-24. |
| NEVER leave characters standing still. Characters move: walk, lean, bounce, gesture, turn. "Character moving add because it's look cool." |
| NEVER let the camera stop or hold still inside a shot ("some scene little camera stuck"). The camera moves every frame: push, arc, drift, track. |
| NEVER put a small 3D phone on top of a drawn phone ("phone look bad"). One phone only, sized for the hand, held in the hand. |
| NEVER use mostly hard cuts. Ricks: camera TRAVELS ~60% (eased fly from shot to shot, switch at peak speed), dissolves ~30%, cuts under 10%; high angles + low angles + small rolls; camera moves every frame. User 2026-12-24: "Camara angle and camara travel ricks clips style more need". |
| NEVER make a plain fake 3D gauge/dial for a story beat (fuel gauge test was "bad look"). Show the real action with real objects instead. |
| NEVER give a character a fake or flat phone. Use a real 3D phone model in the hand. |
| NEVER leave sound effects too quiet to hear. Every key action gets an audible SFX (engine, screech, fuel, phone), still not a whoosh on every travel. |
| NEVER open with a slow or plain hook shot (a parked wheel close-up). The first 1-2 s must grab: action from frame 1, high-angle fast camera, the story object doing something strange. |
| NEVER use a Sketchfab model unless its licence is CC Attribution or CC0 (no NonCommercial, NoDerivs or Editorial). Credit every CC-BY author in the description. The user's picks: car = Bugatti Bolide (2026-12-24). |
| NEVER let a held prop (cup, card, key, croissant) cover a face. The prop sits in the drawn hand; arms are written as raise angles (0 hang, 90 out, 180 up) and converted for the sprite kit. Check one frame per held prop before the full render. |
| NEVER leave a plain, empty or white background (empty ground to the horizon, white walls, grey floor). Every set is colourful and full like Ricks Clips: grass, trees, streets, neighbour buildings, warm walls, wood floors, rugs, plants (user 2026-12-24: "Some scene still blank and white background"). |
| NEVER let a car or prop poke into a close-up as a big blob at the frame edge (dentist close-up, 2026-12-24). NEVER show an empty sky or sea through a window: put a garden, trees or a street outside. NEVER leave plain white wall panels: paint them with colour. |
| NEVER fly the camera through a character (living-room push went through her head) or let paper props glow like lamps or float over a gap; gifts rest on the car surface (ray-cast drop). NEVER let a garage floor blow out white, or let a character overlap a machine behind them (self-check 2026-12-24). |

| NEVER leave a room model open at a corner (tree trunk and sky showed behind her in the living room, 2026-12-24): close every room with walls up past the ceiling, a dark wood band low, art on the wall; the wall behind a head is calm. NEVER put a whoosh on a cut or camera move (tips video: Ricks has none). |
| NEVER put a bench or table in front of characters' legs like a bare shelf (coffee shot, 2026-12-24): furniture goes behind them, with colour (cafe set, flowers). NEVER use a dirty, grey set model with graffiti letters (garage): build a clean, bright, colourful set with warm light. NEVER leave a prop cut at the frame edge as a blob. |
| NEVER let the voice drift higher than the approved Rio take (Bugatti v2 voice came out ~197 Hz vs the bridge 163 Hz, and the speed-up raised pitch): user said "Voice need previous" (2026-12-25). Generate Rio Narrator (G38Bs...) plain text, pick the deepest take, speed with atempo only (scripts/voice_align.py), check pitch before use. |
| NEVER put a new voice take into a video without the user's pick: every take of the same voice sounds different. Send 5-second samples first (user 2026-12-25: "give 5 second voice check") and use only the take they pick. |
| KEEP the v3 test style (user: "Good", 2026-12-24): action hook with car launch + swooping camera, camera travels between shots, real nozzle, loud SFX, Bolide villa at night. |
| KEEP the v4 test (user: "Great all", 2026-12-24): real Sketchfab phone in the hand, characters always moving (walk-in, hop, bounce, pace), expressions only during narration, camera moving every frame. Build every other scene the same way, with real Sketchfab props for realism. |

- NOTE (turn test, 2026-12-25): a blink keeps the OLD mouth and pose; the new expression and pose arrive together right after the blink. The first test showed a one-frame smile inside the blink (fixed). Character close shots use head = 0.50 of frame width (rule 27); the first turn test at 0.10 was too far (redone).
- NOTE (turn test 25/100): user wants FULL 360 turn incl. back of head, plus breathing, walk, run, jump, swim, other actions. Rig = analysis/library/ricks_rig.py. Hair must wrap the head smoothly by angle (no sudden block). Swim: head + shoulders above water, never only the hat.
- NEVER thin outlines (user "Measure outline miss", 2026-12-25). Character outline = 3.6 % of head width (Ricks median 3.57, range 2.8-4.2, STYLE.md 02). The old drawer drew only HALF the set width (1.9 %). Set/background lines stay thin, about 4 px at 1080 (2-3 px at 720), always thinner than character lines. Measure the outline on every new render.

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

## 01. DIRECTION + ANIMATION RULES: every video (user, 2026-12-25: "Add this all rules because don't make mistake")
Read `library/animation/DIRECTION_actions.md` as the example. Write a DIRECTION file for every new video BEFORE rendering.

### Direction file (must have)
- Frame by frame at 30 fps: who does what, in which frames.
- Every action has 4 parts: **A** anticipation (a small move the other way first), **X** action, **O** overshoot (a little past), **S** settle. NEVER start or stop a move dead.
- List who reacts and how many frames later (the reaction table).

### Shot list (user, 2026-12-25: "Split the script into six shots. Aim for 2-3 seconds each. List the action, expression and camera move." + "Rules this")
- Before every render, split the script into shots of **2–3 s each** (NEVER under 2 s or over 3 s). Cut in a pause between words, slightly before the key word (the picture leads).
- Mark the start and end of every word in seconds (and frames) under the shot list (user: "Mark the start and end of each word in seconds"). NEVER cut inside a word (mistake seen: 4 cuts landed inside "he", "time", "the" and "vacuumed").
- For every shot, list: time, words, **action** (with A/X/O/S), **expression** (and the blink where it changes), and **camera move** (push, pull, orbit, travel, with start and end framing).
- **Say-show:** each shot shows what its words say, and the camera tracks that action (user: "camera tracking of what the word tells, look like Ricks Clips").
- **More action + expression** (user: "need more expression and also more action"): every shot is a chain of 3–5 actions (e.g. walk to the car → open the door → get in → drive off) and 3+ expressions. NEVER a character just standing and posing for a whole shot.
- One beat per word group: action, expression and camera listed per word group, with frames.
- Put the list at the top of the DIRECTION file. The test video = the first six shots.

### Frame-by-frame check (user, 2026-12-25: "Don't make mistake every scene highly look every frame by frame ... don't make small mistake")
- Before sending ANY render, look at EVERY frame: contact sheets of all frames (every frame, not one per shot), 10 per row, and also play the cuts.
- Check list per frame: character whole and on the set floor (no float, no clipping through the car or walls); outline full width; face white; eyes, mouth and hat in place; hands hold the prop; no pops or jumps between frames; no empty or white background; no text or numbers; camera not stuck; lighting not blown.
- Fix every small mistake and re-render those frames. Log any new mistake here. Only then send.

### Review + render pipeline (user, 2026-12-25)
- Inspect frames UP CLOSE (crops at 2-3x on faces, hands, props, edges). Fix the weakest detail first, then the next.
- A second agent reviews every test like a picky animation director: two rounds (review -> fix -> review -> fix) before sending.
- Render optimised: all CPU cores (threads = nproc), persistent data, adaptive sampling + denoise, no wasted samples.
- Export each shot as its own video file (shot01.mp4 ... shotNN.mp4) plus the joined test.
- Camera travel (Ricks, PLAYBOOK 5): ~60% travels, ~30% dissolves, <=10% hard cuts; travels eased ~18 frames in / ~18 out with the switch at peak speed; travels mid-sentence, dissolves on sentence starts or set/colour changes (camera still in a dissolve); push-ins ~0.5%/frame, pull-outs ~1.7x faster for reveals; hold ~0.4 s after a hard cut; NO shake, NO motion blur, rolls <=7 deg/s only when the story moves.

### Reaction recipe (from the user's cartoon-shorts zip notes, `teardowns/cartoon_shorts_skill_notes.md`)
- Eyes find it -> head follows 2-3 frames later with overshoot -> 2-frame blink at ~+15 frames -> new face with a head pop -> arms/body 2 frames after -> leftover face. ~0.5 s of nothing before the big face; hold the last face ~1 s.
- Camera 0.4-0.8 m to the side of the face, chest height, head ~25 % of the width; creep while acting, fly ~1 s between framings; next shot changes size or angle by >30 deg.

### Timing (measured from Ricks)
- Head turn: 5–6 eased frames. Features slide 0.15–0.2 head widths, and the hat turns and tilts ~10° with it.
- Blink: 3 frames (squint, closed, squint). A new expression lands ONLY on a blink, except a shock.
- The blink keeps the OLD mouth and pose. The new face arrives right after it. (Mistake seen: a smile inside the blink.)
- Hold an expression 7–12+ frames before changing (when not talking). Talking mouth changes nearly every frame (~16/s).
- Shock: snaps instantly, no blink. Head back, round eyes, body lifts in 4 frames, then overshoot 2 and settle 6.
- Turn beat: A 3 frames (8° the other way) → X 6 → O 3 (6° past) → S 4.
- Jump: crouch 8 → launch 4 (stretch 1.10) → air ~15 (tuck at top) → land squash 4 (0.88) → settle 5.
- Point: arm to chest + lean back 5 → shoot 3 → 10 % past + lean forward 3 → settle 6.
- Wave: dip 4 → rise 5 → 10 % over 3 → settle 4 → waves of 8 frames.
- Walk 16-frame cycle, run 12, sneak 24. Each travel starts with a 4-frame wind-up (weight back, or sink).
- The body NEVER freezes: breathing (48-frame cycle) and small sway keep going in every hold.

### Reactions (who follows, how many frames later)
- Hat +2 frames after the head (tilts the other way, overshoots, settles in 4). Hair +1. Arms +2–3 after the body.
- Sweat drop +4 after a shock. Water ripples +2 after a hand hits the water.
- Camera +3–4 after the action peak: eases into a push. ZERO shake, ever.
- Two or more characters: the listener reacts 6–8 frames after the speaker's peak (eyes +6, head turn +8, body +10–12). A big shock spreads to everyone within 3–4 frames.

### Rig and drawing
- Rig = `library/ricks_rig.py` (full 360° turn, 180–360 is the mirror). Every turn shows the back of the head.
- Hair wraps the head smoothly by angle. NEVER a sudden hair block popping in. (Mistake seen at 45°.)
- Swim: head and shoulders always above the water. NEVER only the hat. (Mistake seen.)
- Outline = 3.6 % of head width. NEVER thin outlines. The old drawer drew only HALF the width (1.9 %). (User: "Measure outline miss".)
- Set lines: thin (~4 px at 1080, 2–3 px at 720) and DARK (they must read as lines), always thinner than character lines.
- Sets: rich colour (saturation ~46). NEVER a grey or beige plain room (mistakes: beige room L 65 and too warm; grey wall saturation 26).
- Close shots: head 0.50–0.65 of frame width. NEVER far away (the first turn test at 0.10 was too far).

### Camera and shots (to pass STYLE.md 04 + 05)
- A new shot about every 1.8 s, alternating close/wide, cut at action changes.
- After each cut, the camera holds still about 6 frames, then pushes in. Every 3rd shot pulls out instead (not 84 % push-ins; mistake seen).
- Travels: the camera tracks with a push, never a plain sideways pan (pan-only ≤ 8 %).

### Process (every pass)
1. Write or update the DIRECTION file.
2. Test the poses on a strip, and look at it by eye.
3. Render.
4. Run `tool/style_check.py` (no FAIL) and `tool/outline_check.py all` (ALL PASS).
5. Look at the contact sheet by eye.
6. Fix every FAIL before sending. NEVER send a FAIL without saying which one and why.
7. Commit and push, then send the video, the direction and the check report.
- A render over ~25 min gets stopped by the time limit: keep one heavy process, and make it faster (cv2 outlines) instead of waiting.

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
- NEVER let a seated character's body show outside the car or over the door sill. The sill must hide the lower body, and they must sit INSIDE the cabin (user flagged Bugatti v5 frames 128/140, 2026-12-25: "Mistakes").
- NEVER let a hose, cable or rope sink into the ground or end in mid-air. It must sag ABOVE the floor and plug into something real: a pump, a jerry can or the car (user flagged Bugatti v5 frames 172-182).
- NEVER let a held or plugged prop float off its surface. A nozzle sits IN the filler on the car body, and a prop in a hand sits IN the hand. Raycast the surface, don't guess (user flagged Bugatti v5 frames 172-182).
- NEVER let a set piece (gate pillar, post, wall) fill the frame during a camera travel. Check every travel frame for objects near the camera path (Bugatti v5 frames 143-154).
- NEVER film a walking beat from behind, so only the back of the head shows. The camera leads in front, and the character turns 3/4 to camera. An arm touching something beside them reaches SIDEWAYS (left arm = negative x in the rig), never forward across the body.
- NEVER draw a patterned shirt's pattern only in front view. Stripes and prints show at every angle (side and back too).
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
| Bugatti v5 shots 3, 4, 5 (camera moves, acting, jerry can fuel gag) | "Ok other clips" (2026-12-26) |
| Bugatti v5 shots 1, 2, 6 after fixes: camera always moving (slow arcs + pushes), thief seated low in the cabin with legs + arms visible (low footwell, no cushion in front, soft grey limb edge at night), low rear-quarter cabin camera, her face in frame in the freshener macro | "Great" (2026-12-26) |
| Bugatti v5 sound (bugatti_sound5.py): untouched voice at gain 1.0 + under-track (music bed ~20 dB under, SFX on on-screen actions only, each ~3.5 dB under the voice, limited to the voice's headroom), no whoosh on travels, no ambience | "Great" (2026-12-26) |
| Bugatti v5 full part 1, shots 7-11 (bugatti_full5.py): wall clock (hands only), dust-puff vanish, gate ta-da + clang, remote behind his back, GPS insert cuts; dissolves where a travel would cross the gate wall or the car | "Ok" (2026-12-26) |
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
| NEVER let the camera crawl so slowly it reads as stuck (Bugatti v5 shots 1, 2, 6: "still stuck"). Measure: every frame turns or moves the view >= ~0.3 deg/frame equivalent; also keep moving through dissolves. |
| NEVER let body parts vanish: arms must stay visible outside the torso in side and 3/4 views (no arms tucked in front of the chest or behind the body), seated characters keep hands above the door sill, and roof/door never cuts the head (Bugatti v5: "character body part disappeared"). |
| NEVER hide a seated character's legs: no floor slab or seat cushion between the camera and the card's legs; footwell floor low, legs bend down to it, only the door sill may cover the shins (Bugatti v5: legs marked missing in the car). |
| NEVER put a small 3D phone on top of a drawn phone ("phone look bad"). One phone only, sized for the hand, held in the hand. |
| NEVER use mostly hard cuts. Ricks: camera TRAVELS ~60% (eased fly from shot to shot, switch at peak speed), dissolves ~30%, cuts under 10%; high angles + low angles + small rolls; camera moves every frame. User 2026-12-24: "Camara angle and camara travel ricks clips style more need". |
| NEVER make a plain fake 3D gauge/dial for a story beat (fuel gauge test was "bad look"). Show the real action with real objects instead. |
| NEVER give a character a fake or flat phone. Use a real 3D phone model in the hand. |
| NEVER leave sound effects too quiet to hear. Every key action gets an audible SFX (engine, screech, fuel, phone), still not a whoosh on every travel. |
| NEVER process the approved voice when adding SFX/music: no stereo delay (8 ms roll = hollow comb voice), no ducking or peak-normalising of the voice, no dynamic loudnorm over it. Mix = the untouched voice file + a separate SFX/music track under it, one fixed gain only (Bugatti v5: "this is very bad voice", previous clean voice was ok). |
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
| NEVER a whip / motion-blur smear transition (looks like a slide transition). Bugatti v5 part 2 montage had a horizontal blur smear + whoosh on each cut: user "No this shot look slide transition what my rules" (2026-12-26). Change places with a dissolve (or a real 3D camera travel), no blur, no whoosh on the cut. |
| NEVER a montage of places joined by cuts/dissolves/whips with no camera travel. User on Bugatti v5 part 2: "Camara travel where?" + "Previous video ok this shot bad" (2026-12-26, part 2 deleted). Places in one 3D world: the camera FLIES from place to place (eased, crane up over roofs, switch at peak speed, small roll), short hold on each place. Dissolve only on a set change. |
| NEVER ANY SLIDE transition (user: "Don't slide add this is rules", 2026-12-26). No sideways push/slide/wipe of the picture, no whip smear, and no camera that just translates sideways from one place to the next (that reads as a slide too). A travel = the camera FLIES FORWARD: rises, turns to face where it is going, swoops down onto the next character. |
| Bugatti v5 part 2 redo (fly travels over empty grass/roads, thief small, dentist 1.5 s with only the car and half-frame empty ground, guards small behind her): user "Bad look at that" (2026-12-26), deleted. NEVER fly the camera over empty land between sets; NEVER a character shot with the cast small and half the frame floor; NEVER over 1 s with no character. |
| NEVER a fast camera travel (user: "Transition look fast fast high fast", "Bad so check what mistake", Bugatti v5 part 2, 2026-12-26). My mistakes: travels were only 9 frames (rule: ~18 frames ease-in + ~18 ease-out), they jumped 100 m between far-apart sets (a blur), and places changed every ~1 s (rule: shots 2-3 s). A travel moves a SHORT distance (a few metres, max ~15 m) slowly, at least 36 frames; sets that the camera travels between are built as close neighbours. |
| KEEP the smoothness of the approved part 1 (shots 1-11) in every new part: every frame good, slow eased camera, no jumps (user: "Scene look frame by frame good and smoothly previous shot like", 2026-12-26). Check camera move per frame in a dry-run (no spikes) and look at every frame. |
| KEEP part 3 v2 (user: "Great", 2026-12-27): guards always acting at the table with props in hand (cup/croissant only in poses whose hand marker is found; mirrored raised poses lose the prop), handover to the NEAREST character (no prop jump), a character who would be sliced by a push walks out of frame first, real tyre-change steps (roll in, lift on, air wrench shake + spinning spoked rim, sparks, oil can). |
| KEEP part 3 v3 coffee fix (user: "Ok", 2026-12-27): live moving dissolve pre-rolls (incoming shot already moving), outgoing character still acting through the dissolve, 38 deg camera arc + push with edges checked by projection, chew cycle >= 9 frames. Use this for every dissolve from now on. |
| KEEP part 4 (user: "Great", 2026-12-27): sneak + shock with big readable poses, prop close-up across the windshield with her whole head in frame, envelope stuck to the glass (ray cast hits only the car), gifts one by one with a push, double take instead of a still hold, arms kept clear of the black car (black arm on black car vanishes), framing tuned so she fills the frame (no half-frame bonnet), live pre-rolls on every dissolve. |
| Bugatti v5 full part 2, shots 12-14 (bugatti_full5.py): ONE slow single-travel street shot (car parked in plain sight, strut+wave, croissant, airplane-arms gag), dissolve to dentist (wait, walk out, grin+sparkle), guards march + day-to-night | "Ok" (2026-12-26) |
| SELF-CHECK (part 3 tests, 2026-12-26): ray-cast camera to target before rendering (villa has an outer stone wall at y -22.2: cameras behind it gave black frames); a crane over the gate showed only floor/gate close-ups, so use a dissolve to a new slow shot instead; keep every character whole in frame (no half guard at the edge); a held prop must sit between the hands and in front of the body, never behind it. |
| Bugatti v5 part 3 v1 "Still mistake character 4s after bad check camera moment and character stuck ... tire change look cheap ... scene loop mistake check" (2026-12-26). NEVER characters standing still for a beat (guards at the table, the flashback trio) and NEVER a camera that barely moves: every character does a big, readable action every ~1 s (lean, laugh, toast, walk in, shake) and the camera move must be visible. NEVER a cheap prop gag (tyre floating in the air then popping into a wheel that was already there): a tyre change shows the real steps (car up on the lift, old wheel off, roll the new tyre in, lift it on, air wrench with body shake, spin). Check every frame and the per-frame motion numbers for stuck stretches and repeated idle loops before sending. |
| Coffee scene "little camera and scene transition failed" (2026-12-27). NEVER a dissolve over a HELD (frozen) first frame of the next shot: the incoming shot must already be moving under the dissolve (render live pre-rolls), and the outgoing character must still act during it (no frozen settle). NEVER a near-still camera: the arc must read (>=35 deg) while every character stays whole (check edges by projection every frame). NEVER a fast squash cycle (period < 8 frames): it reads as jitter; check the per-frame difference for an odd/even zig-zag. |
| Bugatti part 5 test "Mistake" (2026-12-27): girl sunk into the sofa to fake sitting - the sofa cut her body off (half a person, no lap, no legs). NEVER hide a character's body inside furniture to fake a pose. The rig cannot sit (long dress): keep the WHOLE body visible - she stands at a desk/counter beside it (desk next to her, never in front of her body), or use a pose the rig can really draw. |
| Bugatti part 5 v1 "Bad" (2026-12-27): "add any moment and scene, mistake hand look, why reaction, laptop screen add real scene, expressions, camera travel need" + "action add anything". My mistakes: (1) the camera stayed in one medium shot by the desk for 7 s - no travel into the screen, no screen close-ups; (2) the laptop screen was a tiny flat page of yellow star rows - the viewer never sees WHY she reacts; (3) typing arms were long black sticks with the hand balls lost behind the laptop, the other hand a loose ball at her hip; (4) same 2-3 faces (squint/shocked) and small actions; (5) bare empty shelves behind her. NEVER a reaction without first showing what she reacts to: screen content is a REAL rendered scene (car, people, faces) shown big in a screen close-up the camera travels into, then the camera travels to her face. NEVER hands hidden behind a laptop/desk or stretched sticks: she stands close, hands visible ON the keys. Every shot: a new expression + a big action (card flip, slap down, finger wind-up click, hop back). Dress every shelf (books, plants, vases). |
| KEEP part 5 redo (user: "Ok", 2026-12-27): real screen pages (rendered scene + faces + gold stars, no letters), screen inserts joined to her reaction shots by cuts (each shot with its own slow move, whole head, camera <= 3 cm/frame), a new big action and face every ~1 s (card tap, slap down, fast typing, jolt with star glints, finger wind-up click, jaw drop, hands on head, eye twitch), prop stays where it was put down (card on the desk), dressed shelves. |
| KEEP car engine SFX (user: "Ok", 2026-12-27): ElevenLabs hypercar roar-away on the vanish, deep rev on the photo reveal, car launch/arrive gains up; voice untouched. Bugatti v5 full video DONE. |
| KEEP garden test "The carrot" picture and movement (user: "Ok great", 2026-12-28): own body shape per character (egg / bell / tube), bendy limbs at 2B thickness, whole-body action, wind-up 0.33 s -> hit 0.1 s -> reactions a few frames later, one small world with two colour sides, real textures + flat thick-line characters, split-tone grade. |
| NEVER boring, few or generic sound effects (user on "The carrot": "sound effects very boring ... real scene real sound effects in that videos", 2026-12-28). My mistake: ~20 re-used generic clips (creak, click, popup, boom) from the Bugatti folder. Every visible action gets its OWN real sound made for that object (hands gripping leaves, soil cracking, rubber stretch, grunt, each footstep on soil, belly laugh, glasses, leg swing, thud on a carrot, soil rain, carrot spinning, heavy thud, hat landing), layered (body + detail), about 8-13 sounds per 10 s like the 7 other story Shorts, plus character voice noises (grunts, gasps, giggles; no words). |
| KEEP night soup stand picture (user: "Ok pic", 2026-12-28): night town, bowl tower, wet stones, warm windows, 3 body shapes (`rio_clips/stills/night_soup_stand.png`). |
| KEEP carrot video sounds (user: "Ok ... sounds", 2026-12-28): one real sound made for each on-screen action, voice noises without words, music ducks under every sound. Use this way for every video. |
| KEEP script "Why He Painted a Wi-Fi Password on the Road" (user: "Ok script good", 2026-12-28): `rio_clips/wifi_road/script.txt`. Check every new script for lines shared with studied videos (no 5 words in a row). |
| KEEP voice test A for the Wi-Fi road video (user: "A great ok", 2026-12-28): Rio Narrator, about 163 Hz, 3.7 words/s, no pitch change (`rio_clips/voice/check/wifi_voice_A.mp3`). The full take must sound like this one. |
| KEEP full voice take 2 of the Wi-Fi road video as the NARRATOR (user: "Good", 2026-12-28): `rio_clips/voice/wifi_road_fast.mp3`. User idea: the rich man and other people should speak their own lines sometimes, like the studied videos. |
| KEEP rich man voice 1 "proud" (user: "Rich 1", 2026-12-28): Charlie V1ThYH2bR7pWHIpXpKPj, `rio_clips/voice/characters/rich1_proud.mp3`. In story videos the people speak their own short lines (rich man says the repeated line), the narrator says the rest. |
| WI-FI ROAD VIDEO ONLY (user: "Not WiFi sign WiFi password like (WiFi password strawberry)", 2026-12-28): the road shows real painted words WIFI / PASSWORD / STRAWBERRY, no Wi-Fi symbol, no picture password. This is an exception to "no letters on screen"; signs, buses and shops stay blank and there are still no numbers. |
| Wi-Fi road video (user: "Not buggat car add Porsche 911 gt3", 2026-12-28): the rich man's race car is a Porsche 911 GT3, never the Bugatti (that car belongs to the thief video). |
| KEEP for the Wi-Fi road video (user: "2 perfect", 2026-12-28): the rich man's car = white Porsche 911 GT3 RS (992) with red wheels, Sketchfab 99c74d8fa7df42d984903868f6e593f6 by Mona x Supercars, CC-BY (credit needed in the description). |
| Wi-Fi road set (user: "road back view not match ... add another side way looks like this but not this", 2026-12-28, with a picture of a winding road to a city): NEVER end a road at a tree or a hill. The road winds into the distance with white edge lines and dashes, has a side road, and leads to a real place. Take the idea, not a copy: strawberry and flower fields + old small town with windmills (not wheat + skyscrapers + cones). |
| Outdoor day scenes (user sent the Mayor's Road video, 2026-12-28): bright and colourful like the measured numbers in PLAYBOOK pass 46. NEVER grey sky, dull dark grass or thin dark trees. |
| KEEP Wi-Fi road picture (user: "Ok start the 15 second test video", 2026-12-28): `rio_clips/stills/wifi_road.png` = the look of the street, words, car and people for the whole video. |
| My own check found (2026-12-28, Wi-Fi road test): the passing cars drove BACKWARDS (tail first). For every car, check in a close frame that headlights and grille come first in the driving direction before the full render. Also: a person at the frame edge must walk out or be framed whole, never stay cut in half. |
| KEEP Wi-Fi road 15 s test, story, acting, voice and sounds (user: "Great but ...", 2026-12-28): `rio_clips/wifi_road/video/wifi_test_15s.mp4`. |
| CHANGE for the Wi-Fi road video (user: "add more people ... text color yellow to change red ... add more thinks look beautiful and hookable ... Camara travel ... more look great", 2026-12-28): the painted words, roller and paint are RED, never yellow; the street is full of living people (every one moving); more beautiful things; a stronger first second; bigger, richer camera travel with things close to the camera (still eased, never fast or sliding). Use this for all shots 7-32 too. |
| My own check found (2026-12-28, Wi-Fi road v2): the ice cream jumped BELOW the cone for 4 frames before it flew. Anything thrown must stay on the hand until the top of the swing, then leave from that exact place; check every throw frame by frame. Also check the paint colour in ALL frames after parallel renders (12 frames came out pink). |
| KEEP Wi-Fi road 15 s test v2 (user: "Ok", 2026-12-28): red words, townspeople, balloons, doves, sounds and look of `rio_clips/wifi_road/video/wifi_test_15s.mp4` = the look for shots 7-32. |
| Wi-Fi road shots 7-32 (user: "next all shot need high travel Camara moment look like ricks clips", 2026-12-28): EVERY shot has a big, clear camera travel (low to high, push in, arc round the person, follow the action), eased and smooth. Never a small drift only, never a slide, whip or still camera. |
| Wi-Fi road shots 9-11 (user: "No no 4th bus", 2026-12-28): the bus = picture number 4, the orange-yellow SCHOOL BUS (Sketchfab d22d36e8883943cf8733120fde611c48 "School bus" by alban, CC-BY). NOT four buses: two buses as in the voice ("the bus", "the bus behind the bus"). The scan has holes, dark closed windows and a real school name, so `blender/wifi_bus.py` is a clean bus with the SAME design (orange-yellow, black lines, white roof, dark bonnet, many small windows), open windows with people, no words, no numbers, no stop sign. My mistake: I read "4 bus" as four buses; the user picks by number ("Rich 1", "2 perfect", "4 bus"). |
| Wi-Fi road shots 7-11 test pictures (user: "Lot of mistake every scene check", 2026-12-28; I had wrongly called them clean). NEVER a driver as a cut-off body pasted on a car door: he stands up inside an open-top car (the real door hides his lower half) or stands WHOLE beside the car. NEVER park a car on the painted words. NEVER a person half behind a car, glass or another person's head. NEVER a pale ghost face behind a windscreen. In bus windows every head + hat fits whole inside its window; phones have a coloured case and a camera, never a black block. No black half disc over a bus wheel. NEVER a high shot with empty road or a sharp bare corner in the lower half. Look at every test frame at FULL zoom and list its mistakes BEFORE saying it is good or starting a full render. ALSO (own check of the finished frames, same day): a stopped car keeps clear road between its nose and the letters until the LAST frame (a slow creep moved it onto them); no window post across a driver's face; two people side by side never overlap. |
| KEEP Wi-Fi road 23 s test, shots 7-11 (user: "Ok", 2026-12-28): `rio_clips/wifi_road/video/wifi_test_23s.mp4`. Open-top blue car with the driver standing in it, two school buses with whole people in the windows, rich man walking beside the Porsche, one long camera travel per take. Shots 12-32 are made the same way. |
| NEVER in any video (found in my own check, 2026-12-28, Wi-Fi road shots 12-15): a model name or logo pressed into a car body (bump maps too: zoom on doors, wheels, plates); dust that ends as separate see-through balls or floats over a person |
| NEVER in any video (found in my own check, 2026-12-28, Wi-Fi road shots 16-19): smoke puffs with a visible round edge (use the soft smoke material in `wifi_anim4.py`); exhaust flames that touch or cover a face; a sitting person without visible bent legs and both feet; a prop standing in front of a foot; a thrown thing passing over the face |
| KEEP Wi-Fi road 32 s test, shots 12-15 (user: "Next" after I asked if it is ok, 2026-12-28): golden horn, jet car, monster truck, roof line, sounds and camera of `rio_clips/wifi_road/video/wifi_test_32s.mp4` |
| KEEP Wi-Fi road 39 s test, shots 16-19 (user: "Good", 2026-12-28): painter with lettuce and gold watch, truck launch with soft smoke and pipe fire, fist, sounds and camera of `rio_clips/wifi_road/video/wifi_test_39s.mp4` |
| KEEP Wi-Fi road 49 s test, shots 20-24 (user: "Ok good", 2026-12-28): one unbroken camera travel, the peek at the red words, the truck braking, reading with the finger, the giant wheel, the tiny old turtle with gold glasses, sounds and camera of `rio_clips/wifi_road/video/wifi_test_49s.mp4` |
| NEVER in any video (found in my own check, 2026-12-28, Wi-Fi road shots 25-28): music that stops before the video ends (measure the music in EVERY second, up to the last frame); people cut at the picture edge while they act; sad faces whose brows tilt inward (that looks angry); a hand or arm on the turtle's cap or face; a petal or leaf flying right in front of the camera |
| KEEP Wi-Fi road 59 s test, shots 25-28 (user: "Great", 2026-12-29): plain red spinning sign with the dove, camera flying back over the happy slow line, phones turning with the sad Wi-Fi sign, the painter's candle-lit room and the turtle in her tiny bed with the blue night cap, sounds and camera of `rio_clips/wifi_road/video/wifi_test_59s.mp4` |
| NEVER in any video (found in my own check, 2026-12-29, Wi-Fi road shots 29-32): a prop beside the hand instead of in it; a tear or drop that does not move with the head; a shocked mouth that looks like a smile; an important sound (the big bite) below -25 dB: measure every key sound in the mix |
| NEVER a toy-town background (user, 2026-12-29: "Why my look cartoon like background", full Wi-Fi road video). Seen side by side with 4 Ricks videos: our trees and bushes are smooth balls, clouds are plastic puffs, houses are clean blocks in candy colours, grass is a flat green sheet, light is even. Ricks: leafy trees with holes and dark insides, soft painted clouds, rough ground (stones, grass blades), wood/rock texture, strong light and shade, few colours. Measured (top 60% of frame, median, 24 Ricks / 12 ours): lightness 55 vs 64, dark area 15% vs 7%, very strong colour 14% vs 20%; average saturation is equal (39 vs 40). Before a new video: make one background picture and compare it with Ricks frames first. |
| NEVER in any video (found in my own check, 2026-12-28, Wi-Fi road shots 20-24): a flag line or prop crossing a face; balloons or props floating with nobody holding them; a hood hiding half a face when the camera comes up |
| Story picture "The flying cow" (user: "Bad", 2026-12-29), deleted; do not use this picture or idea again. Reason from the user: "Air plane look bad not 3d". My mistake: I painted the airliner plain white over its real details, so it looked like a flat paper shape. NEVER a plane, car or train with its details painted away: keep doors, cockpit glass, panel lines, engines, wheels and stripes, erase only the letters, and light it from the side so one half is in shade. Also wrong by my own look: the farmer is small (one sixth of the picture), wood bars, wires and wheels cross everything, a real-photo cow does not match the flat white-face people, nobody reacts, and there is no single clear thing to look at. NEVER a story picture with small people behind bars and wires. Like the approved night soup picture: 3 BIG people (about one third of the picture height), one clear strange thing in the middle, a face that reacts, warm light, shiny floor. |
| Backgrounds in every new picture and video (user: "Ricks clips and other videos analys how backgrounds and and other details", 2026-12-29): follow the checklist in `deep_dive_pass47_backgrounds.md`. NEVER strong detail everywhere (our airport had 5 % calm area, Ricks 28 %). One detail zone, calm coloured wall/sky/floor with a warm light patch, 2-3 main colours + 1 accent, blue-violet shade, 3 depth layers, slightly tilted camera. Calm is never blank or plain white. |
| KEEP airport picture 1 (user: "Before good", 2026-12-29, comparing 1 before / 2 now; then "Good" again): `rio_clips/stills/airport_home.png` = the look for airport scenes: big glass front, the WHOLE airplane with wing and tail, bright clean clothes on the line, wood slats, round lamps, bright shiny floor. |
| NEVER (user circled the clothes and the airplane in picture 2, 2026-12-29): dark ink lines round clothes, airplanes or other real 3D things (`blender/ink_lines.py` is not used any more); dull shaded clothes; an airplane cut in half by a wall. The user's pick beats the calm-area number of pass 47: do not take away the big view to get a calm wall. |

- Script ideas (user, 2026-12-29: "Not airport idea find high viral ideas anything but my content like"): NEVER keep the ideas to one place or to the last picture. Give ideas from any topic, each with a real viral video as proof, in our funny clever-trick style.
- NEVER spend vidIQ credits without asking first (done once on 2026-12-29, 25 credits).
- KEEP zebra cows script (user: "Ok script good", 2026-12-29): `rio_clips/zebra_cows/script.txt`.
- Zebra cows voice (user: "Ok but can you increase little speed", 2026-12-29): narrator take ok, but a little faster than the Wi-Fi voice: tempo x1.24, about 4.2 words/s, no pitch change.
- KEEP zebra cows lady voice 1 "spoiled" and the faster speed (user: "1ok", 2026-12-29): `rio_clips/voice/check/zebra_fast_lady1_spoiled.mp3`.
- Camera (user, 2026-12-29, zebra cows plan: "Camara moment and travel need high smoothly and ricks clips style"): long unbroken camera paths, 2-4 shots in one take, very smooth curves (about 18 frames speed-up and slow-down, no corner, no stop, no spike), a big clear travel in every shot, as few joins as possible. Measure camera speed in every frame before the full render.
- KEEP zebra cows full voice (user: "Ok start shot plan", 2026-12-29) and the shot plan `rio_clips/zebra_cows/SHOTS.md` (user: "Ok start the farm picture", 2026-12-29).
- NEVER in any video (my own check, 2026-12-29, farm picture): letters or numbers on a downloaded prop (the milk can had both; repaint it plain, zoom on every new model); a pointing hand over the cow's nose; a truck floating above the grass; grass in straight rows on a hill.
- KEEP the farm look picture `rio_clips/stills/zebra_farm.png` (user: "Great but check mistakes", 2026-12-29): painted cow, farmer, lady in red, zoo truck, golden hill = the look of the zebra cows video.
- NEVER in any video (found when the user said "check mistakes", 2026-12-29, farm picture): a foot hidden in grass; one animal that looks like it stands on another one's back; an arm with a gap to the body (narrow dress: `sho_k=.25`); a truck or car with no driver; an animal's face hidden or turned away when it is the story clue; an empty paint bucket; a dark ball showing in a tree; a flower touching a head; one person's arm behind another person. After changing a character's clothes or face, give it a NEW key name (old pictures are cached).
- NEVER in any video (my own check, 2026-12-29, zebra cows test shots 1-6): a thrown thing passing in front of a face (send it BEHIND the head); a person who falls into a tub with the head outside it (hips in the tub centre, tip 34 degrees or less); the hero cut at the picture edge at the key action; a kiss that leans away; an animal hiding other people; two posts or boxes in the same place (they render black); an empty hill in the lower half.
- NEVER in any video (my own check, 2026-12-30, zebra cows shots 19-30): the camera leaving a person before their action and reaction are finished (sponge breaks, farmer half cut at the edge); hats or shoes touching the picture edge in a pulling or leaning pose; a head that turns in one frame; a background person who appears from nowhere inside a shot (they must walk or run in). Look at the frame of EVERY key action at full zoom in the small preview, before the full render.
- KEEP zebra cows test look, acting and sounds, shots 1-6 (user: "Good good", 2026-12-29). BUT zooms were too slow (same message: "compare zoom and zoom out time little bit fast need look like ricks clip"). Measured with `scripts/zoom_compare.py` against the 14 Ricks hits: zoom IN about 0.8 % per frame, about 0.7 s, about +24 %; zoom OUT about 1.4 % per frame, about 0.5 s. Ours was 0.25 % in, and one 1.8 s zoom out. From now on: every shot has a clear zoom in or zoom out at about these speeds, still smooth (no whip, no jump), and run `zoom_compare.py` before every full render.
- KEEP the zoom speed of zebra cows version 2 (user: "Ok great", 2026-12-29): zoom in about 1.0 % per frame, first zoom out about 1.9 %, later zoom outs about 0.8 %, one long smooth travel with no cut. Use it for every next part.
- KEEP zebra cows shots 7-10 (user: "Ok", 2026-12-29): cartoon flies with big eyes, kicking and running brown cows, lady tied in ropes, one milk drop, chewing zebra cows, own real sound for each action, one long camera path. `rio_clips/zebra_cows/video/zebra_23s.mp4`.
- KEEP zebra cows shots 11-12 (user: "Great", 2026-12-29): evil smile and big lever pull, giant fan shown by a camera that flies back, lady hanging on the lever like a flag, hat spins off, chickens fly and one wears the hat, own real sound for each action. `rio_clips/zebra_cows/video/zebra_26s.mp4`.
- NEVER in any video (user: "Check mistakes" with red circles, 2026-12-30, zebra cows shot 15): an animal or thing sunk into someone's hair or head (body behind the hair, feet poking through); an animal hanging in the air beside a pointed post. Anything that sits on something needs a flat place big enough for all its feet, touches it, and is fully in front of the drawn person. Same check found and also banned: a frog on the thin rim or outer wall of a bathtub, an eyebrow drawn over the hair, shoes sunk into the ground, a mat or grass. Zoom in on EVERY contact point (sits on, stands on, holds) before the full render.
- KEEP zebra cows shots 13-15 (user: "Ok start shots 16 to 18", 2026-12-30): shaking crate, a hundred jumping frogs, bathtub on the lawn, pink bathrobe, frog sitting on top of her curls, farmer waving flowers, flowers in front of the lawn. `rio_clips/zebra_cows/video/zebra_33s.mp4`.
- KEEP zebra cows shots 16-18 (user: "Great now all shot start", 2026-12-30): blue night with big cream moon, lantern, fence climb and torn dress, warm barn, things thrown out of the chest, slow glide to the black paint beside black stripes. `rio_clips/zebra_cows/video/zebra_39s.mp4`. Same message = go ahead with all remaining shots (19-30) without a stop after each part.
- KEEP penguin look picture (user: "Ok", 2026-12-30): `rio_clips/stills/penguin_bow.png` = the look of the penguin video: real king penguin with red cape, feather hat and gold medals, tall soldier with the empty hook, wide crying Commander, teal guards, stone castle, blue carpet, flower petals.
- NEVER start a splash after the body is already in the water (found in self-check, penguin test, 2026-12-30): drops, ring and sound start on the frame of first contact. A moving hand of one person must not cross another person's face.
- NEVER in any video (user, 2026-12-30, penguin test v1: "Camara slow", "scene one 3 second", red circles on the medal): a medal or any prop that hangs in the air. The hand AND the whole arm that carry it must be seen in every frame, in FRONT of the body they reach over (use the real 3D arm `arm3` in `penguin_anim.py`). First frame: hat complete, nobody cut in half, no ghost head behind another head, no cobweb in the air.
- NEVER send a video whose zoom is slower than the approved speed: run `scripts/zoom_compare.py` and fix BEFORE sending (zoom in about 1.0 % per frame, out about 1.4, first reveal about 1.9). Penguin v1 had 0.45 in and 0.62 out: wrong.
- NEVER end a zoom on half a head (found in self-check, penguin test v2, 2026-12-30): the people beside the hero in the LAST frame of a close shot must have whole heads and whole hats in the picture; let them step in if needed. Puffed cheeks never cover a moustache, and a moustache is never so pale that it cannot be seen.
- KEEP penguin test video v2, shots 1-6 (user: "Great", 2026-12-30): `rio_clips/penguin_general/video/penguin_test_11s.mp4`. Camera speed (in 0.72-1.3 %, out 1.42 % per frame), medal with the 3D arm, guards with puffed cheeks, slide and splash. Same message = start shots 7 to 10.
- KEEP penguin shots 7-10 (user: "Ok", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_19s.mp4`. Golden zoo, two whole guards with ice cream, melting ice cream on the jacket, five penguins in a line, seagull standing on a head, hand on his heart, own real sound for each action. Same message = start shots 11 to 15.
- NEVER show only half a person at the start of a shot (found in self-check, penguin shot 7, 2026-12-30): better two whole people than three with one cut. Eyes must look AT the thing (down to small things: pupil y is positive for down). A bird that sits stands on its feet, on top, not flat.
- NEVER let a falling thing (cape, hat) start inside the picture: it must come in from above the frame. An arm must not cross the face when it puts something down. No story person half cut at the last frame of a shot (found in self-check, penguin shots 11-15, 2026-12-31).
- KEEP penguin shots 11-15 (user: "Great", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_27s.mp4`. Stone stair with blue carpet and flowers, one hop + one medal on each word, the soldier older each time, sword on both shoulders, cape and hat falling from above, wide view with the castle, shout with birds. Same message = start shots 16 to 18.
- NEVER put tears on the eye or on the nose: one small drop UNDER each eye (`weep` in ricks_draw.py). A close view that holds a person and a prop shows both eyes, the moustache and the mouth whole. Own sound with a voice in it (sigh, laugh) only in a gap between the narrator's words. Work out the zoom from the camera table (max 2.3 % per frame) BEFORE the first preview (found in self-check, penguin shots 16-18, 2026-12-31).
- KEEP penguin shots 16-18 (user: "Ok", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_33s.mp4`. Warm evening bedroom full of polish tins, socks on a line, fast boot brushing with the tongue out, sad face in the shiny boot that gets foggy, empty medal hook, penguin and fish seen through the window, evil smile on "plan". Same message = start shots 19 to 21.
- NEVER (found in self-check after the user asked "Mistakes check", penguin shots 19-21, 2026-12-31): a thing never floats up by itself: the body bends down and takes it. A music instrument never covers the player's mouth. No half face of a background person beside the hero's head: move the CAMERA sideways until that person is fully seen or fully hidden. Hat top never touches the picture edge in a close view. Small thought bubbles stay plain, no tiny picture inside.
- NEVER let a small detail cut by an edge look like a number or letter (the empty medal hook looked like a "3", found in self-check, penguin shots 19-21, 2026-12-31): show it whole or hide it. Hidden background people keep arms in, so no extra hand shows beside the hero. A background person beside a close view walks away out of the picture. Every expression a scene uses, also in a blink, is defined in that scene's own file.
- KEEP penguin shots 19-21 (user: "Ok", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_40s.mp4`. Penguin general inspects the scared guard line to a drum beat, fish hidden in the pocket with a sly grin, dream cloud with penguin on the Commander's head, tuba falling, guards running.
- NEVER leave a hand showing alone while its arm is behind something in front (soldier's hand beside the penguin's hat, found in self-check, penguin shot 25, 2026-12-31): lift or move the arm so arm and hand are both seen. NEVER blink in the same moment as the big reaction.
- KEEP penguin shots 22-25 (user: "Good", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_48s.mp4`. Penguin passes the scared men, stops with a foot in the air, looks up and at the pocket, pulls the fish by the tail in two pulls and bows; the soldier throws his whole arm up, the Commander walks in and sees it.
- MISTAKES penguin 48 s video (user: "Mistake fix", 2026-12-31), never again: (1) a person standing half cut at the picture edge for more than about 10 frames while the camera passes: let him step in quickly or frame him whole; (2) hat feather going out of the picture in the bow: check the longest tip at the end pose; (3) a person walking in must be whole within about 10 frames; (4) sweat drop never on or touching an eye: use `sweat_x` in the expression to put it on the empty side of the forehead; (5) beak or prop never over a chin or mouth; (6) wing tips stay inside the picture. Test edges with numbers (project the points with the camera) BEFORE rendering.

- NEVER let a person's raised arm cross or hide behind the face of the person beside him; raise only the arm on the free side (found in own check, penguin shots 26-28).
- KEEP penguin shots 26-28 (user: "Good", 2026-12-31): `rio_clips/penguin_general/video/penguin_test_53s.mp4`. Camera along the row of round cheeks, penguin rises from his bow, close view of the crying Commander alone with the waterfall behind him, "Promoted!" with one fist up and a hand on his heart, soldiers lift their hats, camera falls back.

- NEVER move far from the story when the user sends a video and says "recreate, little change": keep the SAME story and order, change only words, people, room and a few small ideas (user: "Not exact copy but same story small improvement or change little", 2026-12-31).
- KEEP ice road policeman voice 3 "country boy" (user: "3", 2026-12-31): `rio_clips/voice/check/ice_police3_country_boy.mp3`.
- KEEP ice road full voice (user: "Ok", 2026-12-31): `rio_clips/voice/ice_road_dialogue.mp3`.
- RULE (user, 2026-12-31): the audience is the UK. Use British words (lorry, miles an hour, "put your foot down"), British humour, things people in the UK know.
- RULE (user, 2026-12-31): the hook must GRAB. The previous video had a weak hook and very low retention. Every script: first sentence is a rule or fact that sounds impossible, with danger and action in frame 1; no calm list of facts in the first 20 s; one open question until the payoff; stop on the payoff.
- NEVER say Canadian ice road drivers leave the seat belt off: official advice there is to wear it. (Estonia's ice road does ban belts.)
- RULE (user's numbers, 2026-12-31: 63 % hook loss from 1 to 3 s): follow `rio_clips/HOOK_FIX.md` for every hook. Strange dangerous thing already happening in frame 1, new event every 0.6-0.8 s, big emotion, no closed eyes, no half person, no calm start. Test the 3-second hook alone with the user first.
- KEEP ice road script v2 UK with hook 1 "On this road, wearing a seat belt is illegal" (user: "Ok start the 3 second hook test", 2026-12-31): `rio_clips/ice_road/SCRIPT_v2_UK.md`.
- NEVER (self-check, ice hook): a flag, pole or lamp directly behind a hat, so it looks like it grows out of it. Check it on MOVING shots too, frame by frame (found again in the driving shot, frames 500-515). Pure white flashes on wet things (ice, car): turn the sun's shine off (`visible_glossy = False`). Letters sewn on a 3D model's seats or badges: remove them.
- KEEP ice road hook (user: "Ok start the shot plan", 2026-12-31): `rio_clips/ice_road/video/ice_hook_test.mp4`. Giant scissors cut the belt, crack under the red car, road falls behind, policeman jumps in, car races at us. Same people, car, sunset sea, voice take and sound mix for the rest.
- KEEP ice road 17-shot plan (user: "Ok start the look picture", 2026-12-31): `rio_clips/ice_road/SHOTS.md`.
- NEVER (self-check, ice look picture): car wheels in the air over a bent road (make the top of the hill wide, sink the car 3 cm). A loose dark hand by the shoulder (put that arm down inside the car). Weed that seems to grow out of a fish or pokes through a wave. A scanned animal model must be moved to the middle (x, z = 0) before it is bent.
- NEVER (user: "This scene look like cartoon and not best", 2026-12-31, ice look picture v1, everything under the ice): a drawn wave with stripes and a white tube edge, foam made of balls, an animal with toy eyes and a drawn smile, a ball fish, flat ribbon weed. Only the PEOPLE are drawn; water, foam, animals, fish, rocks and ice must look REAL (real textures, real models, real light in the water).
- NEVER let a driver's arm run across his chest: it looks like a seat belt (near elbow on the door, hand up beside the head, in front of something light).
- NEVER let a head look squashed flat when the camera looks down on a person: lay the person's card back to the camera (`lean_cards` in `blender/ice_sea.py`).
- KEEP ice road look picture v2 (user: "Ok", 2027-01-01): `rio_clips/ice_road/pictures/look_shot11.png`. Real water, real foam, real seal with a grumpy face, real herring; drawn driver with tea cup on top.
- KEEP ice road shots 1-7 (user: "Good", 2027-01-01): `rio_clips/ice_road/video/ice_part1_20s.mp4`. Calm gold and blue morning drive, far pull-back to a tiny red car, tea cup on the dashboard, real seal under clear ice, crack, hat hop, own real sound for each action.
- NEVER (self-check, ice road shots 12 and 15-17, 2027-01-01): a person walking past a car so close that the car cuts into the head (check zoomed in, move them nearer to us); a stick or pad in front of the fist (the fist goes in FRONT of the thing it holds); an animal or prop over the chin of the person who speaks; flying paper over a face; a hat that slips over the eyes when it flies off; plain smooth toy houses close to the camera (use boards, window frames, snow, icicles, and put them further away).
- User 2027-01-01: "If you all done make other all shots": when one part is approved and the rest is planned, make all the other shots without stopping to ask.

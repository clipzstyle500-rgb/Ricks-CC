# One-page checklist (read first, every time)
Short version of `USER_RULES.md`. That file has the details and the reasons. **If two rules disagree, the newest user rule wins.**

## Before you build
- [ ] Script checked: no 5 words in a row from a studied video, 210–235 words, 55–65 s (long video: about 2,200 words for 10 min), no numbers shown on screen.
- [ ] Voice: only the take the user picked. Rio Narrator, about 170 Hz (pyin, frame length 1024), about 4.2 words/s (tempo x1.24, zebra cows), no pitch change. New voice = send 5-second samples first.
- [ ] DIRECTION file: every shot 2–3 s, with words, action, expression and camera move. Never cut inside a word.
- [ ] A short test (10–15 s) goes to the user first. Render the rest only after "ok" or "good".

## Every shot
- [ ] **Camera moves in every frame**, smooth, with one clear zoom in every shot: in about 1.0 % per frame, out about 0.8 % (first big reveal 1.9 %). No shake, no blur, no hold. Check with `scripts/zoom_compare.py`.
- [ ] **Changing shots:** travel (36+ frames, a few metres, flies forward) or dissolve with both shots moving. Few hard cuts. **Never** a slide, whip or smear.
- [ ] **Size:** head 0.50–0.65 of the width in close shots, about 0.40 in medium. No tiny cast, no half frame of empty floor.
- [ ] **Acting:** a new big action about every second, 3+ expressions per shot. Show what they react to first, then the face.
- [ ] **Mouth** moves only for that character's own line.
- [ ] **Body:** whole, on the ground, arms and hands visible, props in the hand. Nobody cut by a door, sofa or frame edge.
- [ ] **Character look:** white face, outline 3.6 % of head width, 2B arms and hands, own body shape and dress.
- [ ] **Set:** full and colourful, warm sun, close things in front. No grey, plain or white background, nothing burnt out.
- [ ] **Background:** never toy-town (ball trees, candy houses, flat green grass). Leafy trees, rough ground, light and shade; detail in one zone, a calm coloured area for the rest.
- [ ] **Contact:** zoom in on every place where something sits, stands or is held. No dark ink lines on real 3D things.
- [ ] **Cars** drive nose first. Roads lead to a real place.
- [ ] **No captions, words, numbers or logos** (only exception: the painted words in the Wi-Fi road video).
- [ ] **No Rio character** until the user says so. The brand name Rio Clips and the Rio voice are fine.

## Sound
- [ ] Voice file untouched. Music about 20 dB under it. −14 LUFS, peak −1 dB or lower.
- [ ] One real sound for each visible action, 8–13 per 10 s. No whoosh on camera moves, no background hiss.

## Before you send
- [ ] Look at **every frame** at full zoom. List the mistakes, fix them, look again.
- [ ] `style_check.py`: no FAIL (`--short` under 20 s). `outline_check.py all`: ALL PASS.
- [ ] Full video: `ricks_scorecard.py --no-captions` 27+/32, and `frame_check.py` on a few frames (hits 7–11/12).
- [ ] Any FAIL left? Say which one and why.
- [ ] 3D models: CC-BY or CC0 only, and credit the author. vidIQ credits: ask first.

## After the user answers
- [ ] "Good" or "ok" about a shown result → KEEP in USER_RULES. A mistake → NEVER, in the same turn. Then commit and push.

Making a video: `.claude/skills/rio-clips-video/SKILL.md` (Shorts, and long videos in its section 12). Setup and commands for the checks: `.claude/skills/ricks-shorts-analysis/SKILL.md`. Finished videos, pictures and voice files stay on the branch `claude/happy-cannon-dbrth2`; get one with `git checkout origin/claude/happy-cannon-dbrth2 -- <path>`, and don't commit it here.

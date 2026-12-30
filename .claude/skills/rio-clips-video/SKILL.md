---
name: rio-clips-video
description: Make a Rio Clips animated story video (a Short of about 60 s, or a long video of about 10 min, Ricks Clips style) from idea to finished video - script, voice, shot plan, 3D look picture, moving test parts, sounds, checks, title and description. Use when the user asks for a new video idea, script, voice test, scene picture, shot plan, test video, next shots, sound effects, a fix to a scene, or a title and description for Rio Clips.
---

# Rio Clips video: the whole way of working

Paths below are from the project folder; short `scripts/...` means `analysis/scripts/...`. In the packaged copy of this skill the same files are in `references/`, `scripts/` and `library/` beside this file; the scene scripts, models and voices are only in the project.

## 1. Before anything
1. Read `analysis/USER_RULES.md` in full. Every NEVER and KEEP line counts. **When two lines disagree, the newer date wins.** Section 3 here lists the rules that changed.
2. Read `analysis/STYLE.md` (numbers) and the newest finished example: `analysis/rio_clips/zebra_cows/SHOTS.md`.
3. The user writes short, simple English. Answer the same way: short, plain, no technical words. Send files, not paths. Commit and push every pass.
4. The user picks by number: "2 thing" means number 2.

## 2. Order of work: one step, send, wait for "ok", next step
Never skip a step and never build the whole video before the short test is approved.

| Step | Make | Send |
|---|---|---|
| 1 Idea | 5 or so new ideas with a strange thing anyone understands in one second | short numbered list |
| 2 Script | about 210-235 words, hook in the first 3 s, a twist, last line loops to the start | the text |
| 3 Voice test | a few seconds of narrator, and 3 choices for each speaking character | short clips |
| 4 Full voice | approved voices only, plus start and end time of every word | the voice file |
| 5 Shot plan | `SHOTS.md`: time, words, action, faces, camera, sound for every shot; which shots share one camera path | short table |
| 6 Look picture | one still: 3 BIG people (a third of the picture height), one clear strange thing, one reacting face, warm light, full background | picture |
| 7 Test video | the first shots, 10-15 s, with sound | video |
| 8 Next parts | 2-4 shots at a time | video each time |
| 9 Full video | join, all checks | video |
| 10 Title | 3 titles (say which one is best and why), description, tags, model credits | text to copy |

- **"ok / good / great"** = approved: write it under KEEP, start the next step.
- **"bad / not good / mistake"** = fix or replace it now, and write the reason under NEVER in the same turn. If they circle something in a picture, look for the same mistake everywhere else too.
- "Make it like that and improve" is NOT an approval.
- The user can allow running to the end ("all shot start"). Then do not stop for an ok after each part, but still do every check.
- Fix mistakes yourself without asking. Ask only for choices that are theirs (idea, voice, title, spending money).

## 3. Rules in force now (they replace older lines)
- Screen: **no captions** until the user says so. No words, letters, numbers, names or logos in the scene. A painted word is allowed only if the story is about it and the user said yes.
- **No main character "Rio" and no questions about Rio** until the user says so. "Rio Narrator" is only the voice name.
- Mouths move ONLY in that character's own spoken line (laugh, gasp and chewing are fine). They do not follow the narrator.
- Faces stay white. Dark outline round the drawn people only, never round clothes details, planes or other real 3D things.
- Backgrounds: real-looking 3D, rich and colourful. Day scenes have blue sky, big leafy trees, flowers, something in the lower half. Never plain, grey, toy-like or empty.
- Copy only the techniques of studied videos. Never their characters, sets, scripts or lines (no 5 words in a row the same). Never put their frames in our videos or commit them.
- Every video needs new people, a new place and a new story.

## 4. Voice
- Narrator: **Rio Narrator**, ElevenLabs voice `G38BsNAqHBFI2rWWNSEl`, model `eleven_v4`, tag `[playful, dry storytelling]`. No tag comes out too high (203-233 Hz); `[calm, dry, low voice]` comes out too deep.
- Speed up with tempo only (ffmpeg `atempo`; 1.24 was approved for zebra cows). **Never change the pitch.** Check with pyin, frame length 1024: about 170 Hz median, the same as the approved full takes.
- Other people get their own real voice and say 2-3 short lines. The user picks from 3.
- Never use a new take without the user's pick. After approval the voice file is never processed again: the mix is the untouched voice at one fixed level, everything else under it.
- Word times: `scripts/asr.py` / faster-whisper. Example build: `scripts/zebra_dialogue.py`.
- Never cut a shot inside a word. The picture comes slightly before the key word.

## 5. Picture
- Blender (`bpy`) scripts in `analysis/blender/`, run with `python3 file.py`. Cycles on the processor. 30 fps.
- Drawn people: `analysis/library/ricks_draw.py` (look), `ricks_rig.py` (pose, full turn), used as flat cards standing in the 3D set. Outline 3.6 % of head width.
- Copy the shape of the newest set: `zebra_kit.py` (people, feet, grass, camera, render loop) and one take file such as `zebra_count.py` or `zebra_valley.py`. Each take file has `build()` (the set), `apply(frame)` (movement) and camera `KEYS`.
- Pose facts: angle over 180 looks left and is mirrored, so arm +1 is on the picture's left. When a turn crosses 0 degrees swap the arm keys. Drawings are saved by name: a changed look needs a new name.
- Models: Sketchfab, only **CC Attribution** or CC0; Poly Haven (CC0). Get one with `scripts/fetch_models.py UID`. Write name, author and id into SHOTS.md the moment it is used. Zoom on every new model: letters, numbers, badges and a fake look are common.
- Put things ON surfaces (raycast, do not guess). Two flat grounds at the same height render black.

### Action
- Each shot is a chain of 3-5 actions and 2-3 faces, shows what its words say, and has cause before reaction.
- Every action: small move the other way, action, a bit too far, settle. Nobody ever freezes (breathing, sway).
- Head turn 5-10 smooth frames, never one. New face on a 3-frame blink; a shock may snap.
- Knees bend. Shoes stand on the grass, not in it. Hands really hold the thing. A held thing never covers a face.
- Anyone who joins inside a shot walks or runs in; nobody appears from nowhere.

### Camera
- One long smooth path for 2-4 shots (cubic spline through keys). Join takes with a dissolve of about 11 frames while both sides move. Hard cuts are rare. No slide, whip, shake or motion blur.
- Every shot has one clear zoom in or out and moves in every frame. About 1.0 % per frame in, 0.8 % out (first big reveal 1.9 %). Never more than about 2.3 %.
- `python3 take.py --cam` prints the speed: no sudden steps. `scripts/zoom_compare.py VIDEO` compares with the 14 hits.
- The camera stays with a person until their action AND reaction are finished. Nobody is cut at the edge while acting. Never through a person, over empty land, or behind someone's head.

## 6. Render without wasting time
1. **Stills** of each key action, full zoom. List the mistakes before calling it good.
2. **Small moving preview** of every frame: `X="--take K" bash analysis/scripts/render_range.sh zebra_count.py /tmp/prev 1675 1927 3 25 4`. Look at it, run the checks in section 8, fix.
3. **Full size**, only after that: same command with `2 66.67 6`, in the background. 720x1280 frames, made 1080x1920 in the join. About 16-20 s per frame, so 250 frames is a bit over an hour.
- At most 2 full-size processes. Background jobs stop after 2 hours: start the same command again, finished frames are skipped.
- To fix a few frames move only those files away and render the range again. If the camera changed, blend the new path into the old one so the ends still match (see `OLD` in `zebra_count.py`).

## 7. Sound
- A sound only for something seen on screen, and each action gets its OWN real sound (cow bell, wet brush, sponge squeak). Never the same boring stock sound, never a whoosh on a cut, no background noise bed.
- Made with ElevenLabs sound effects. Saved in `analysis/rio_clips/sfx/<video>/`.
- Key sounds not quieter than -25 dB. Music about 20 dB under the voice, dips under sounds, runs to the last frame.
- Master -14 LUFS, peak -0.9 dB or lower. Example: `sound()` in `zebra_join.py`.

## 8. Checks before sending (all of them)
| Check | How |
|---|---|
| Jumps, still or dark frames | `scripts/jump_check.py DIR K 1675 1927` |
| Things that pop in or flip in one frame | `scripts/pop_check.py DIR K:1675:1927`, then look at the frames |
| By eye, every frame | `scripts/contact_sheet.py DIR out.png 10 200 K1700 ...` |
| By eye, big | every key action, face, hand, shoe, edge and join |
| Style numbers | `python analysis/tool/style_check.py VIDEO.mp4 --short` |
| Outlines | `python analysis/tool/outline_check.py <ids>` |
| Finished file | frame count = seconds x 30, 1080x1920, loudness, sound in every second, under 50 MB |

Look for: cut-off or hidden body parts; feet in the ground; things floating or sunk into hair; things in front of a face; two people overlapping; props not in the hand; face flipping; empty corners; letters on models; black patches; burnt white.
Fix, render those frames again, check again. Then send. If a number still fails, say which one in plain words. A shot that looks right to the user beats a number.

## 9. Title and description
- 3 titles, under about 50 letters, curious, not giving away the ending. No lies.
- Two short lines with emojis, one true fact if there is one, tags: `#shorts #animation #story #funny #cartoon ... #RioClips`.
- Then every CC Attribution model: "Name by Author", plus "Some models were changed" and "Textures: Poly Haven (CC0)". Search the scripts for all model ids; do not trust the list alone.
- Example: `analysis/rio_clips/zebra_cows/TITLE_DESCRIPTION.md`.

## 10. Money, privacy and safety
- vidIQ research costs credits: check the balance (free), say the cost, wait for a yes. YouTube search pages are free.
- ElevenLabs speech and sounds are allowed. Never make the same thing again only to retry: it charges again. ElevenLabs pictures: the user said no.
- Never ask for passwords or keys in the chat, never write them in files, never put the user's email or name in files or requests.
- Do not start a render of many hours without a yes.

## 11. Git
- Work only on the branch given for the session. No pull request unless asked. Commit and push after every pass.
- Models (`blender/sf`, `blender/ph`) and studied videos stay out of git.
- After a join, put back earlier approved clips that were only encoded again (`git checkout -- <file>`).

## 12. Long videos (added 2026-12-30)
Sections 1-11 are for Shorts. For a long video (about 10 min) the same rules and the same step order count, with these changes:

| | Short | Long |
|---|---|---|
| Script | 210-235 words | about 2,200 words for 10 min, formula and idea score in `analysis/long_form/TOI_ANALYSIS.md` (sections 7-9) |
| Ending | loops to the start | last joke that teases the next video |
| Subscribe line | none | one joke inside the story, at about 10-25 % |
| Picture | 1080x1920 | 1920x1080 is the plan; ask the user before the look picture |
| Example | `rio_clips/zebra_cows/` | `long_form/little_sister/` |
| Description | #shorts | no #shorts |

- Speaking characters: list all of them with their number of lines before the voice test, and offer 3 voices for the main ones only.
- Make it in chapters of about 1 minute. Reuse the same people and places; count the sets before the shot plan.
- Render time: 16-20 s per frame means 10 min of video (18,000 frames) takes about 80-100 hours. Say this and get a yes before the look picture leads to a full render.
- Scene scripts are in `analysis/blender/`. The models (`blender/sf`, `blender/ph`), voices, sounds and finished videos are not here: get models with `scripts/fetch_models.py`, the rest from the branch `claude/happy-cannon-dbrth2`.

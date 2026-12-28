---
name: ricks-shorts-analysis
description: Analyse or score animated story YouTube Shorts (Ricks Clips style) - edit, camera, captions, voice, characters, script, titles, thumbnails, variety risk - against the 14-video 10M+ baseline. Use when the user uploads Shorts and asks for analysis, "more analysis", a comparison with Ricks Clips, or a check of their own video before posting.
---

# Ricks Clips Shorts analysis

## Start every request here
0. **Read `analysis/CHECKLIST.md` (one page), then `analysis/USER_RULES.md` (strict user rules: NEVER and KEEP) before making anything.** User rules beat every hit number in this file; settled clashes are in its section 0A.
   - Set up the tools once per session (see "Setup").
1. **Read `analysis/PLAYBOOK.md` first.** It is the single source of truth: all rules, evidence levels (★★★/★★/★) and the corrections log.
2. **Before calling a finding "new", grep the earlier reports.** In pass 13, "cuts follow the words" turned out to be already measured in `camera_moves_sync_sound.md`.
   - Command: `grep -ril "<keyword>" analysis/*.md`
3. When you add a pass, also:
   - Update PLAYBOOK.md (rule, number, level).
   - Add any correction to its log.
   - Add measurable rules to `tool/ricks_scorecard.py`.
4. The user writes short, simple English. Reply with a short summary, send the files, and commit and push every pass.

## Setup (once per session, about 1 minute)
```
uv venv --python 3.12 analysis/tool/.venv
uv pip install --python analysis/tool/.venv/bin/python -r analysis/tool/requirements.txt
```
Use `analysis/tool/.venv/bin/python` for every command below. ffmpeg is also needed. The first scorecard run downloads the Whisper `small.en` model.

## Fast path: score or check a video
```
python analysis/tool/ricks_scorecard.py VIDEO.mp4 --no-captions --out analysis/scorecards      # OUR videos: skips the 4 caption checks, 32 metrics
python analysis/tool/style_check.py VIDEO.mp4 --out VIDEO_style.md                            # colour, light, camera, shots (--short under 20 s)
python analysis/tool/outline_check.py all                                                     # character outlines (about 1 min alone; slower beside other tools)
python analysis/tool/ricks_scorecard.py VIDEO.mp4 --title "Title" --out analysis/scorecards   # ~40 s, 36 metrics vs hits
python analysis/tool/variety_check.py script.txt --family A --recent B,C,A                     # sameness / outcome-family check
python analysis/tool/frame_check.py scene.png                                                 # one still/frame vs 343 hit shots (12 render checks)
```
- frame_check: real hit frames score 7–11/12; a flat 2D drawing scored 6 (no 3D shading). Recalibrate with `--calibrate per_shot_from_frames.csv *.mp4`.
- Our videos have no captions, so use `--no-captions`: the 14 hits score 21–31/32 (median 27). Aim for 27+.
- With captions (studying other videos): the hits score 25–35/36 (median 31).
- `voice_pitch_hz` shows CHECK for the approved Rio Narrator voice, which is deeper than the hits. That is expected: never change the approved voice to pass it.
- Rebuild the baseline with `--build-baseline` and the 14 hit mp4s.

## Data already built (reuse it; don't recompute)
| File | What |
|---|---|
| `analysis/frame_timeline/<video>.csv` | Every frame of the 14 hits: camera pan/zoom/roll, colour, light, detail, the word spoken |
| `analysis/per_shot_from_frames.csv` | 380 shots: camera path, zoom, main colours, words |
| `analysis/full_shot_list.csv` | Hand-labelled shot size, angle, subject (11 originals) |
| `analysis/character_body_proportions.csv`, `scripts/character_kit.py` | Measured base body (in head widths); a kit that draws characters on it (pass 17) |
| `analysis/narrator_words_prosody.csv` | 2,961 words: pitch, loudness and length z-scores |
| `analysis/first_3_seconds.csv` | Hook timing per video |
| `analysis/thumbs_titles_35.csv`, `channel_compare/story_shorts.csv` | 35 story Shorts: views, titles, thumbnail features |
| `analysis/script_language.csv`, `tool/hit_scripts.json` | Script text and language metrics |
| Scratch (may be gone) | `/tmp/claude-0/s/*/work*/` sig_*.json, words_*.json, au_*.wav |

## Methods that work
- **Render forensics** (`scripts/render_forensics.py`): gradient classes, outline-vs-head-size, bloom ring, radial vignette, split toning. Results are in pass 16.
- **Shots:** windowed change (frame i−6 vs i+6) plus a histogram, with the caption band (y 60–80%) masked. About 97–100% precise and ~95% recall, checked by eye. **Don't use PySceneDetect alone**: it misses dissolves and slow travels.
- **Camera:** LK optical flow plus `estimateAffinePartial2D` (RANSAC). Trust frames with inliers over 0.3–0.45.
- **Roll:** sum it over 1 s, then check the frames by eye. The 52 events found were real.
- **Speech:** faster-whisper `small.en` with word timestamps, fed a librosa 16 kHz array.
- **Pitch:** pYIN works, but it runs on the full mix (voice plus music). Report averages, never single words.
- **Loudness:** ffmpeg `ebur128`.
- **Captions:** in the band y 860–945 at 720p, take white text (>225) next to a dark outline (<50); a caption change is when more than 50% of pixels flip.
- **Thumbnails:** `https://i.ytimg.com/vi/<id>/oar2.jpg` (vertical 1080×1920; `oardefault` sometimes returns 120×90).
- **Characters, sets, angles, expressions:** label by eye from contact sheets and save the labels to txt/csv.

## Accuracy rules (learned the hard way)
- **Check every automatic result by eye** before reporting it: shots, rolls, repeats. Pass 14 thumbnails disproved two "repeat" claims from pass 12.
- **Match files by ID prefix**, never by sorted index. Match titles after normalising the text, so apostrophes don't break the match.
- n = 14 hits gives patterns, not causes. Hit-vs-flop tests need p values, and n = 35 rarely reaches p < 0.05. Say "hint".
- The saliency centroid is **not** a subject tracker. Use the hand-checked head data instead.
- Cast numpy types to `float` before `json.dump`.
- Never name a script `dis.py`, `json.py` or any other stdlib name (that caused a circular-import crash).
- vidIQ tools cost credits: check `vidiq_balance` (free), quote the total, and wait for a yes. The balance was 0 until 2027-01-16.
- Measure character proportions against the **full head outline**, not the detected circle (it is ~83% of the head).
- **Correct yourself openly** and add each correction to the PLAYBOOK log.

## Backlog (not done yet; needs data)
- Frame-level comparison with flops. Needs uploads: Samurai, Astronauts, Painkillers, Prisoner, Every Memory, and The Ancient Jar (the biggest hit).
- Retention curves and swipe rate. Needs YouTube Studio exports or vidIQ credits.
- Comment themes. Needs vidIQ credits.


## Face animation check (pass 20)
Use scripts/face_tracking.py (median-smoothed head path) for head position, scale and face slide only. **Check mouth and eye timing by eye, frame by frame**: the auto tracker under-counts talking by about half and once faked "talking" from detector jumps. Hit targets: the talking mouth changes almost every frame (about 16 per second, 6 shapes); a 3-frame blink hides an instant expression swap; a turn is 5–6 eased frames (pass 42) with a camera push.
To test a recipe, rebuild a real shot with scripts/reverse_check.py and compare frame_check scores and colour-layout ΔE side by side.

## Face light check (pass 21)
Run scripts/shot_light_camera.py, then verify the detected heads by eye on crops (the detector also catches bells, windows and lamps). The white head shows the shot's light colour. Hit targets: face L 85-97 whatever the scene brightness; one tint per shot; tone jumps at cuts (27% of cuts above ΔE 15); no face shading; face at x 0.50, y 0.44; +17% push per shot.

## Scene content check (pass 22)
Compare a new video's shots with scene_inventory.csv. Hit targets: about 25% of shots with no character, 90% with props, about 37% with in-world text, about 46% with effects, about 44% with a foreground layer, and one hero object repeated in 25-55% of shots with its own macro shot.

## Say-show and shot grammar check (pass 23)
Run `scripts/say_show_grammar.py` logic on a new video (needs scene labels and word timings). Hit targets: about 40% of shots show a noun said in that shot; the noun is said about 0.8 s after the cut (picture leads); insert followed by a close-up; no wide-to-close-up jumps; same-size cuts change the angle; the last shot is medium or wide.

## reverse-video skill (pass 25)
To tear down a new Short, run `.claude/skills/reverse-video` (fetch, measure, listen, compare). Then read `analysis/teardowns/ricksclips-style/teardown.md` for the 14-hit baseline. The skill's cut count misses camera travels and dissolves in this style, so use the hand shot list for pacing. Its `measure.py` was patched for ffmpeg 6 (`-filter_script:v`).

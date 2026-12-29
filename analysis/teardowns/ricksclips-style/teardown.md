# Ricks Clips: animated "why" story Shorts, style teardown

Source: 14 local files (11 originals + Cart, Second Draw, Random Numbers) · YouTube Shorts · 39–67 s · 9:16 animated story with voiceover
Performance: each 10M+ views (from the user). This teardown has no per-video view data (local files).
Analysed: 2026-12-20 with the reverse-video skill (fetch, measure, listen, strips, compare on all 14).
Cross-checked against our own passes 1–24 (`../../PLAYBOOK.md`).

Tags: **(measured)** from the skill's `measures.json`; **(heard)** from `listen.json`; **(seen m:ss)** from a frame or strip; **(ours)** from our earlier hand-checked passes; **(inferred)**.

## The style in one paragraph

One calm male narrator talks with no gaps for about 60 s at ~223 wpm. Over a tense, soft music bed, the picture is a 3D-rendered toy world with flat 2D characters (white round heads), always moving: the camera drifts, pushes and pulls, and scenes change by short dissolves and "camera travels" as well as cuts. A single white lowercase word with a black outline sits at 70.5% height, flashing in 0.13 s before each spoken word. There are very few added sound effects, and those are small cartoon "coin / chime / pop" accents. The look changes every video; the edit, voice, captions, loudness and music stay the same.

**What defines it**, ranked by how much each changes the feel:
1. Wall-to-wall voice: talking 98.7% of the time, longest pause 0.54 s in any video, ~223 wpm (measured, STEADY 14/14).
2. Picture never still: the camera moves in every shot ("handheld push/pull" is the main move in 14/14) and the scene changes every ~2.3 s (ours: 295 shots / 11 videos).
3. One-word captions: 1 word, held 0.33 s, at y 70.5%, 4.3% of frame height, 0.13 s before the voice (measured, STEADY 14/14).
4. A tense, soft music bed under 100% of the video, ~20.7 dB below the voice (heard + measured).
5. 3D set + flat 2D cast with white heads, a unique costume per story (ours, passes 16–22).

## Hard numbers (median of 14; full table `compare_14.md`)

| Metric | Value | Spread / note |
|---|---|---|
| Length | 59.6 s | 39–67 s (measured) |
| Talking | 98.7% of the time | 96.8–99.7 (measured) |
| Speech rate | 223 wpm while talking | 201–244, STEADY (measured) |
| Words in first 3 s | 11 | 9–14; first word at 0.0 s (measured) |
| Pauses over 0.25 s | ~3 / min | longest 0.54 s; none over 0.7 s in any video (measured) |
| Words per sentence | 15.1 | 11.5–24.6 (measured) |
| Captions | 1 word, 0.33 s hold | 61–81% single-word; ~170 captions/min (measured) |
| Caption position / size | y 70.5%, 4.3% of frame height (~59 px caps at 1080 w) | STEADY (measured) |
| Caption lead | −0.13 s | captions come on before the word (measured) |
| Caption colours | fill #FBFAF9, outline #0A0707 | every video (measured) |
| Scene changes | ~26 / min, median 1.6–2.3 s | ours (hand-checked, counts travels and dissolves) |
| Skill cut count | 11 / min (4.7–21.8) | undercounts: misses travels and dissolves (see 4) |
| Cuts on a word start | 84% | 62–100 (measured) |
| Loudness | −14.1 LUFS | −14.0 to −15.6, STEADY (measured) |
| Music bed | 100% of the time, −20.7 dB under voice | −16.8 to −25.3 (measured + heard) |
| Music style | "tense suspense" top call in 13/14 (CLAP 0.57–0.92), "dreamy" second | Instinct: phonk 0.65 (heard) |
| Added SFX named with confidence | median 3 per video (0–12) | coin, chime, bubble pop, punch (heard) |

![pacing](img/pacing_map_instinct.png)

## 1. Script and structure

Archetype: **story explainer**. The film opens on a strange event, runs a story of escalating attempts, then reveals the real reason ("it's called …"), and ends on a twist or callback.

| Time | Beat | What's said (paraphrase) | On screen | Device |
|---|---|---|---|---|
| 0–3 s | Hook | A strange fact stated as a scene ("if you do X, Y happens") | the odd thing, already moving | in-media-res + curiosity gap (ours, pass 15) |
| 3–40 s | Escalation | Characters try fixes, each makes it worse | new location/action every ~2 s | rule of three, irony (ours, pass 10) |
| ~40–50 s | Reveal | "It's called …" / "You see, …" + the real mechanism | close-ups, inserts, diagram-like shots | named concept (ours) |
| last 5–10 s | Payoff | Twist or callback to the opening image | return to the hero object | loop back (ours, pass 10) |

**Hook anatomy**: the first word comes at 0.0 s, 11 words in 3 s, no title card (measured). Captions are on screen from frame 1 (99.6% of frames have text; measured).
**Retention devices**: no dead air (longest pause 0.54 s); the scene changes every ~2 s; a picture lands about 0.8 s before its noun is spoken (ours, pass 23).
**Language**: 223 wpm, 15 words per sentence, about one question per video. "I" is almost never used (0–0.5 per 100 words); "you" varies (0–9.7 per 100 words), and 2nd-person framing is used in some videos (measured).
**CTA**: none spoken (measured transcript: no subscribe or follow line).

**The formula** (new words):
1. Hook: "If you [ordinary action], [absurd result] happens."
2. Setup: "[Person] tries [fix]." But "[it backfires]."
3. Escalate twice: "So they [bigger fix]…", "Then [worse result]."
4. Reveal: "It's called [named effect]. [One-line mechanism]."
5. Payoff: "[Twist that reuses the opening object]."

Closest known format: this matches our `10M_FORMULA.md` story beats; the skill adds nothing that contradicts them.

## 2. Pacing

- Voice-led rhythm. Speech never stops, so the edit has no breathing gaps (measured).
- The skill's cut detector finds 11 cuts/min (VARIES 4.7–21.8). Our hand count finds ~26 scene changes/min, because most changes are camera travels or 3–4 frame dissolves, which the skill reads as camera motion.
- 84% of the cuts it does find land on a word start (measured), which agrees with our "cuts on sentence starts, 2.5× chance".

## 3. Shots, framing and layouts

One layout only: full-frame 3D scene, characters in frame, caption over it (seen, all boards). No split screens, faces of real people, screen recordings or title cards (measured: face model n/a for cartoons; the shot boards show none).
Framing mix: medium 48%, close-up 41%, wide 10% (ours, pass 21). Head width is about 0.40 of frame width (ours, pass 24).

## 4. Editing

- Cut types the skill measured: "new" most, jump 15.5% and punch-in 2% (median). Many "jump" cuts are a held scene with a camera reframe (inferred from the boards).
- **Transition seen**: a 3-frame cross-dissolve, then a fast pull-back on the new shot that eases out over ~10 frames (seen 0:09.4 Instinct, `img/strip_dissolve_pullback.jpg`).
- **Camera language**: "handheld push/pull" is the main move in 14/14 (measured). For a rendered 3D world this means a camera that never locks off: slow drift, push and pull (inferred). Instinct also has 6 snap zooms inside shots (measured).

## 5. Motion graphics and animation

| Element | Trigger | Entrance | Frames @30 | Easing | Hold | Exit | Evidence |
|---|---|---|---|---|---|---|---|
| Caption word | each spoken word, 0.13 s early | hard cut on (no pop, no scale) | 0 | — | 0.33 s | hard cut to the next word | `img/strip_caption_swap.jpg` (seen 0:02.6) |
| Scene change | sentence start or mid-sentence travel | 3–4 frame dissolve, or a camera travel | 3–4 / 10–17 | ease-out after the dissolve | — | — | `img/strip_dissolve_pullback.jpg` |
| Camera push/pull | inside every shot | continuous | — | ease-in-out (ours, pass 11) | — | — | measured |

There are no other motion graphics (no arrows, boxes, stickers or counters). Text in the world is part of the 3D set: signs, labels, screens (ours, pass 22: 37% of shots).

## 6. Typography and captions

**Captions**:
- Font: a rounded heavy sans, mixed/lower case (all-caps 0.6%). Closest free match: Nunito Black or Montserrat ExtraBold. This is a match, not confirmed.
- Fill #FBFAF9 with a thick #0A0707 outline and a soft drop shadow (seen, `img/text_crops_stormoil.jpg`).
- Height 4.3% of frame, centred at x 50%, y 70.5%.
- 1 word per caption (2 for short pairs like "And up"), held 0.33 s, 0.13 s ahead of the voice, cut on, one line (measured).

**Other type**: only in-world signs, which use bold slab/display faces painted into the set (seen 0:49 Storm Oil).

## 7. Colour and look

- Brightness 0.44 (0.26–0.59), saturation 0.41, warmth +0.04 (VARIES by story) (measured).
- The palette changes per video (14 different top-4 sets, `compare_14.md`), so there is no house palette. Colour follows the story's place and time (ours, passes 11 and 21).
- Faces are a flat white tinted by the scene light (ours, pass 21). Bloom, vignette and grain come from the render (ours, pass 16).

## 8. Sound

- **Voice**: one male narrator (heard). Loudness −14.1 LUFS with a small range; low end boosted (+8.8 dB re 1 kHz in Instinct) (measured).
- **Music**: a bed under 100% of the time in 12/14 videos (93–96% in the others), about 20.7 dB under the voice. Its style is "tense suspense" with "dreamy" second (heard). Tempo varies (80–208 BPM) and cuts don't follow the beat (33% vs 30% chance in Instinct; ours p = 0.43).
- **Music drops**: short 1–2 s stops in Instinct (0:16, 0:31) and Burglar (0:18–0:20) (heard). These line up with story turns (inferred; check with strips).
- **SFX**: sparse. Median 3 named with confidence per video: video-game coin, notification chime, bubble pop, punch impact. Instinct has the most (12) (heard). Most candidates were music notes.
- **Correction to our playbook**: we had "music 8–15 dB under the voice". The skill splits the voice from the music with Demucs and measures 16.8–25.3 dB (median 20.7). Demucs measures the separated stem directly, so trust the skill's number. The playbook is updated.

## 9. Packaging

There is no metadata for local files. Earlier work covers titles and thumbnails (ours, pass 14: "Why/The/How + odd object" titles).

## 10. Why it works

- **Load-bearing**: no dead air plus constant picture motion (STEADY 14/14 in every measure the skill could take); one-word captions that pull the eye down to 70% on every word; story beats (ours).
- **Taste**: per-video palette, music tempo, costume colours (all VARIES).

## 11. Recreate it (for Milo, in our Python pipeline)

| Element | Build with | Exists today? | Settings | Effort |
|---|---|---|---|---|
| Voice | TTS or own read | no (vidIQ/ElevenLabs need the user's OK for credits) | ~220 wpm, no pauses over 0.5 s, −14 LUFS | cheap |
| Music bed | royalty-free "tense suspense / dreamy" track | no | under 100% of the video, −20 dB vs voice, 1–2 s drop at a story turn | cheap |
| SFX | 2–4 cartoon accents (coin, chime, pop) | no | only on reveals/gags, not on every cut | cheap |
| Captions | `scene_builder.caption()` | yes, **OFF** by the user's rule | 1 word, 0.33 s, y 70.5%, 4.3% height, white #FBFAF9 + black outline + soft shadow, 0.13 s early | cheap |
| Scene changes | ffmpeg xfade + camera keyframes | partly (`milo_animation.py` pushes) | a change every ~2 s; 3–4 frame dissolves, travels mid-sentence | medium |
| Camera | per-shot zoom/pan in the renderer | partly | never locked; push ~4%/s; ease in-out | medium |
| Scenes | `costume_scenes_v2.py` | yes | pass 24 rules | medium–heavy (real 3D would close the last gap) |

**Clash with the user's rules**: captions are part of the style (on screen 99.6% of frames), but the user said captions stay off until they ask. The caption spec is recorded in `style.json` but not applied. Adopting it is the user's call.
**Suggested first test**: a 10-s Milo clip with 5 scene changes, a moving camera in each, a music bed at −20 dB, and voice at 220 wpm with no gaps.

## 12. Confidence and open questions

Measured: timing, speech, captions, loudness, bed level, palettes · Heard: music style and mood, SFX names (model judgements) · Seen: caption entrance, dissolve · Ours: shot count, framing, scene content.
Couldn't measure:
- Face framing: the YuNet download was blocked, and a real-face detector doesn't fit cartoons anyway. Our own head tracker covers it (pass 21).
- The skill's cut count (misses travels and dissolves).
- Whether the music drops are deliberate.

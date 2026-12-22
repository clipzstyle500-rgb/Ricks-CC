# Bridge Short v5 vs Ricks Clips: detailed comparison

Video: `rio_clips/bridge_scene/video/bridge_rio_v5_travel.mp4` (63.5 s, 26 shots, 3D camera travel, ambience removed).
Baseline: the 14 Ricks hits, each with 10M+ views (`tool/ricks_scorecard.py`, `tool/frame_check.py`, `full_shot_list.csv`, PLAYBOOK).

## 1. Score
- **Scorecard: 28/36.** The hits score 25–35 (median 31).
- 4 of the 8 misses are captions, which are off on purpose. Counting only the 32 non-caption metrics, the score is **28/32**.
- **Frame check (11 sampled frames): 7–12/12, median 9.** Real hit frames score 7–11, so the look per frame is in the hit range.

## 2. What already matches the hits (scorecard)
| Area | Ours | Hits (median) |
|---|---|---|
| Length | 63.5 s | 59.5 s |
| Shots / avg shot | 29 / 2.19 s | 27 / 2.13 s |
| Hook shot speed | 1.27 s | 1.79 s |
| Camera travel between shots | 68 % | 60 % |
| Dissolves | 32 % | 31 % |
| Hard cuts / fades | 0 / 0 | ~5 % / 0 |
| Push-in share of moves | 58 % | 67 % |
| First move / first transition | 0.5 s / 0.77 s | 0.03 s / 1.15 s |
| Words / words per second | 235 / 3.72 | 220 / 3.69 |
| Talk starts / end after last word | 0.0 s / 0.35 s | 0.0 s / 0.28 s |
| Longest pause | 0.48 s | 0.51 s |
| Grade level / "you" / "so" / "you see" | 6.9 / 4 / 2 / 1 | 6.6 / 2 / 2 / 1 |
| Dark shots | 21 % | 14 % |

## 3. What does not match yet
| # | Problem | Ours | Hits | Fix |
|---|---|---|---|---|
| 1 | **Too many wide shots; Rio is small** (by eye, 26 shots) | wide + establishing 65 %, medium 23 %, close-up 4 %, insert 4 % | wide + establishing 41 %, medium 40 %, close-up 8 %, insert 10 % | Turn about 6 wide shots into medium or close-up on Rio or a soldier face (head about 0.40 of frame width). Add 2 inserts (boot on plank, cracking bolt). |
| 2 | **Rio is big on screen in only 3 shots** (11, 22, 26) | 3/26 | Narrator character in most shots | Put Rio in the front, in focus, in about half the shots. |
| 3 | **Blacks crushed, whites clipped** (frame check) | black level 0.1–0.3, clipped white up to 18 % (into the sun) | black 1–16, clipped 0–3 % | Softer S-curve in the grade, lift blacks, sky not burnt out. Avoid shooting into the sun (shots 7, 10, 22). |
| 4 | **One colour fills the frame** | water blue or grass green covers 64–79 % | 39–63 % | Less water in the frame (shots 8, 9, 17, 20, 21, 25). Frame the bridge and people, with the water as a strip. |
| 5 | **Dusk shot (17) is empty, half water** | — | — | Closer: cracked deck plus a lamp, or a soldier in the foreground. |
| 6 | **Voice pitch is low** | 125 Hz | 162–206 Hz (median 189) | Optional: Rio's voice is deeper than the hit narrators'. Pitch up about 3–4 semitones, or keep it as the Rio brand voice. |
| 7 | **A bit loud** | −13.1 LUFS | −14.1 | Master at −14 LUFS (easy). |
| 8 | Camera moving slightly too much | 67 % | 50–64 % | Hold 2–3 shots still for 1 s (punchline, landing). |
| 9 | Captions off | 0 % | 100 % (1 word, white with black outline) | Off on purpose until you say. |

## 4. Shot-by-shot (by eye)
| Shot | Size | Note |
|---|---|---|
| 1 | wide | Good hook: soldiers on the bridge. Could start closer on boots. |
| 2 | wide | Splash and fall: good action. |
| 3 | establishing | Town, 1831: good, rich detail. |
| 4 | wide | Rio is tiny by the tower; needs to be closer. |
| 5 | medium | Cart: good. |
| 6 | wide | Marching crowd: fine. |
| 7 | medium | Faces are good, but into the sun (white sky). |
| 8 | wide top view | Mostly water; zoom closer. |
| 9 | wide | Soldiers too far; weak. |
| 10 | medium | Good rows of faces. |
| 11 | medium | Rio talking: good, the most Ricks-like. |
| 12 | wide | OK. |
| 13 | insert | Bolt with sparks: good insert. |
| 14 | establishing | Bridge falling: good. |
| 15 | wide | Swimmers: good. |
| 16 | wide | Wet soldiers small; go closer. |
| 17 | establishing | Dusk, empty, half water: weakest shot. |
| 18 | medium-wide | Swing: OK; closer would be better. |
| 19 | wide | Rows: good depth. |
| 20 | wide | Very far, mostly water: weak. |
| 21 | wide | OK. |
| 22 | close-up | Rio close: good. |
| 23 | wide | Officer group: OK. |
| 24 | establishing | London stone bridge: good. |
| 25 | wide | Tiny soldier, mostly water: weak. |
| 26 | medium | Rio ending with a wink: good last shot (medium, as in the hits). |

## 5. Summary
- Edit rhythm, camera travel, transitions, script pace and words now match the hits.
- The main gap is **shot size**: too many far-away shots, too few faces and close-ups. Ricks keeps the characters big and close.
- Then: grade (crushed blacks, burnt sky), too much water, the dusk shot, and loudness.
- Fixing shots 4, 8, 9, 16, 17, 20 and 25 plus the grade should move the video from about 28 to 30+ and look much closer to Ricks.

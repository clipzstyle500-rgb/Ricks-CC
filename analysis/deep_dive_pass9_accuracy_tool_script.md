# Pass 9: accuracy check, a one-command scorecard, and script language

## 1. How accurate is the shot detection? (checked by eye)
- I ran a second, independent detector (PySceneDetect, content mode) on all 14 videos and compared it with mine.
- Where both agree, the shot change is treated as real.
- I then **looked at every disagreement frame by frame** in 2 videos: Pink Prison (worst agreement) and Railroads (57 disagreements). Each disagreement got a 4-frame strip, at −0.6, −0.2, +0.2 and +0.6 s. Example: `shot_check_example.jpg`.

| | My detector | PySceneDetect |
|---|---|---|
| False shot changes (Pink Prison / Railroads) | 0 / 1 (one travel counted twice) | 4 / ~13 |
| Real shot changes missed | 1 / 2 | 7 dissolves + slow travels in Pink Prison alone |
| **Precision** (detections that are real) | **97–100%** | ~70–85% |
| **Recall** (real changes found) | **94–96%** | much lower on dissolves |

**What this means**
- The earlier numbers stand.
  - Average shot 2.1–2.2 s; the true value may be about 5% shorter because a few changes were missed.
  - Travel/dissolve/cut shares unchanged.
- **Off-the-shelf detectors don't work on this style.** They miss dissolves and slow camera travels, and they fire on push-ins, paint swirls, explosions and fast action inside one shot.
  - If you use a tool like that on your own videos, the shot count will be wrong.
  - This happens because this channel has almost no hard cuts (about 5%).
- The two detectors mark a travel at different moments: mine at the peak of the move, theirs at its start. Expect 0.3–0.9 s offsets.

## 2. New tool: one-command scorecard
```
python analysis/tool/ricks_scorecard.py MY_VIDEO.mp4 --title "My Title" --out analysis/scorecards
```
- It takes about 40 seconds per video.
- It measures 30 features and compares each with the p10–p90 range of the 14 hits (`tool/baseline.json`). Each row shows **OK** or **CHECK**, with a fix hint.
- Features measured:
  - Shots, hook pace, travel/dissolve/cut %, fades, camera moving %, push-in share, longest still gap.
  - Loudness, pitch, words/s, pace flatness, pauses, start/end timing.
  - First sentence length, "you", "so", "you see", reading grade.
  - Caption coverage, words per caption, caption sync.
  - Dark shots.
- **Calibration:**
  - The 14 hits themselves score **20–29 of 30 (median 26)**, so a score of 24+ means "made like the hits".
  - A score is about style, not proof of views.
- **Reproduces earlier passes:**
  - Average shot 2.13 s, travel 60%, camera moving 58%, −14.1 LUFS, 3.69 words/s, caption lead −20 ms.
- Example: Cart scores 24/30. It fails on:
  - Length 66.8 s.
  - 36 shots.
  - A 31-word first sentence.
  - No "you".
  - No "You see".
  These are the same weaknesses found by hand in pass 6. File: `scorecards/`.

## 3. Script language (14 hits, `script_language.csv`)
| Feature | Median | Range |
|---|---|---|
| Sentences | 14.5 | 9–27 |
| Words per sentence | 14.8 | 9–20 |
| Longest sentence | 26.5 words | 19–33 |
| Reading grade (Flesch–Kincaid) | **6.8** | 3.3–10 |
| One-syllable words | **69%** | 60–76% |
| Questions | 1 | 0–3 |
| "But / instead / actually…" (turns) | 3 | 1–6 |
| Exclamation marks | 0 | almost never |

- **Grade 6–7 English, 7 of 10 words one syllable.** The script sounds like talking, not reading.
- **About 1 question per video.** The narrator tells; he rarely asks.
- **No shouting.** Only 2 exclamation marks in 14 scripts.
- **Most common sentence openers:** "But" 21, "So" 21, "The" 21, "You" 16, "He" 13, "And" 12, "Then" 8.
  - "But" and "So" drive the story: turn, then consequence.
  - That is about 1.5 "So" per video. The flop Samurai had 6.

### Inside the hits: which language goes with more views? (Spearman, n = 14)
| Feature | Correlation with views |
|---|---|
| **Count of numbers in the script** | **−0.77** |
| Title words repeated in the script | −0.62 |
| Longest sentence | −0.44 |
| Proper names (places, people) | +0.59 |
| "You" | +0.43 |

- **Fewer numbers → more views.**
  - Railroads (35M) uses 3 numbers; Random Numbers (9.8M) uses 16; Pink Prison (12M) uses 11; Cart (11.6M) uses 9.
  - A number-heavy script sounds like a lesson. Use one memorable number, not many.
- **Don't keep repeating the title words.** Hits that say the title topic less, and show it instead, did better.
- **Name a real place or people** (Japan, Vanderbilt…), which adds +0.59.
- **Caveat:** these are 14 videos, all already hits, and the topic drives some of this (a video about numbers must say numbers). Treat these as hints, not rules.

## 4. New rules added
1. Check the video with `ricks_scorecard.py` before posting; aim for 24+/30.
2. If you use a shot detector, don't trust a default one on dissolve-heavy edits; check by eye.
3. Write at grade 6–7, about 70% one-syllable words, about 15 words per sentence, and no sentence over about 30 words.
4. Use at most 1–2 numbers per script, and make each one count.
5. Use "But" for each turn and "So" for the consequence, but no more than about 3 "So" openers.
6. Name a real place or person. Show the topic; don't keep saying the title.

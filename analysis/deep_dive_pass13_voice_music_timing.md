# Pass 13: how the narrator performs, and what the cuts follow

- All 2,961 spoken words of the 14 hits were measured: pitch (pYIN), loudness and duration per syllable. Each is z-scored within its video (0 = that narrator's average).
- Data: `narrator_words_prosody.csv`. Scripts: `scripts/pros.py`, `scripts/beat.py`.
- **Caveat:** pitch is measured on the final mix (voice plus quiet music). Single-word values are noisy; the averages over thousands of words are reliable.

## 1. Which words the narrator stresses
- Stressed words are the top 10% by pitch + loudness + length.
  - **82% are content words** (nouns, verbs, adjectives), compared with 60% of all words.
  - **Numbers get stressed about half the time (48% vs a 10% base rate):** "**15** minutes", "**82** holes", "**two** seconds". The few numbers in the script are punched.
- **"But" is said low and fast** (stress −0.82). The stress falls on the words right after it: the next 3 words reach 0.61, against 0.43 for a random 3-word window. "But" is a quiet hinge; the new fact after it is the loud part.
- **"You see" and "Well,"** are lifted in pitch (+1.0 and +1.3 z). The narrator marks the turn to the explanation with a higher voice.
- **Ironic words get the highest pitch:** "**perfect** railroad", "**perfect** circle" (+1.6 z).

## 2. Sentence melody
| Position | Pitch | Length |
|---|---|---|
| First word of a sentence | slightly low | normal |
| **Last word of a statement** | **falls (−0.51 z)** | **stretched (+0.52 z)** |
| Last word of a question | rises (+0.68 z) | — |

- This is a clean, confident storyteller's melody: every statement lands with a falling, stretched last word. That gives each sentence an end point, which is part of why ~0.2 s pauses are enough (pass 4).

## 3. Energy across the video
| Beat | Pitch | Loudness | Pitch spread (semitones) |
|---|---|---|---|
| **First 5 words** | **+0.66 z** | **+0.38 z** | — |
| Hook (0–7%) | +0.30 | +0.08 | **5.9, most expressive** |
| Setup | +0.14 | −0.06 | 4.9 |
| Story | +0.03 | +0.02 | 4.8 |
| Twist (62–69%) | −0.03 | −0.04 | **5.2, second most expressive** |
| Explanation | −0.15 | +0.02 | 4.7 |
| Payoff | −0.15 | −0.06 | 4.9 |
| **Last 3 words of the video** | **−0.79 z** | −0.07 | — |

- **The voice starts high and bright and finishes low and calm.** The first 5 words are the highest and loudest of the video, and the last 3 words are the lowest.
- That matches the picture (pass 10: saturated hook, calm ending), and it makes the hard stop feel finished instead of cut off.
- **The pitch range is wide:** about ±6.5 semitones (p10–p90), roughly an octave. This is an animated storyteller, not a flat documentary read. The speed is flat (pass 4), but the melody is not.
- Expression peaks twice: at the **hook** and at the **twist**.

## 4. What the cuts follow

> **Note (consistency check):** the earlier report `camera_moves_sync_sound.md` already measured this in more detail, by transition type. Cuts and dissolves land on sentence starts 2.5× more than chance (median offset 0.00 s), while camera travels run mid-sentence. The +0.1 s offset below mixes all transition types, and a travel's timestamp is the peak of its motion, so it reads slightly late. Both results agree: the edit follows the voice.
| Test | Result |
|---|---|
| Transition on a **music beat** (within 15% of a beat) | 32.5% vs 30.2% random, **p = 0.43, no sync** |
| Transition within 0.3 s of a **sentence or clause start** | **46% vs 33% random** |
| Median distance to a clause start | 0.34 s vs 0.48 s random |
| Timing when near a clause start | Picture changes a median **0.1 s after** the first word starts (65% after, 35% before) |

- **The edit is cut to the voice, not to the music.** A new picture arrives just as a new clause starts, about 3 frames after its first word, so the picture "answers" the words.
- The music is a bed under the voice (tempo 108–144 BPM by beat tracking); the picture ignores its beat. Beat tracking ran on a mix that includes the voice, so "no sync" is moderately reliable, not certain.

## 5. New rules
1. Read numbers, ironic words and the word **after** "But" with stress. Keep "but" itself quiet.
2. Lift the voice on "You see" and "Well,".
3. End every statement with a falling, slightly stretched last word, and let questions rise.
4. Make the first 5 words the brightest and loudest, and the last 3 the lowest. Be most expressive at the hook and the twist.
5. Use about an octave of pitch range at a steady speed.
6. **Cut on the clause, not the beat:** change the picture about 0.1 s (3 frames) after a new sentence or clause starts.

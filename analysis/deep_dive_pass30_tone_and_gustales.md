# Pass 30: Ricks colour tone for every situation + the @gustales3200 channel

## 1. Colour tone by situation (all 380 Ricks shots)
Each shot's light label is mapped to a situation. The Lab stats of its mid-shot frame are measured, and the median per situation is the target.
Files: `tone_by_situation.csv`, `tone_by_situation.png`, `tone_shots.csv`.

| Situation | Share | Bright L | Contrast | Colour % | Tint (a/b) | Shadow b | Light b |
|---|---|---|---|---|---|---|---|
| day | 38% | 56 | 22 | 40 | +4 / +2 (neutral) | −2 | +5 |
| indoor warm | 20% | 48 | 23 | 47 | +11 / +8 | +1 | +15 |
| indoor cool | 11% | 56 | 21 | 41 | −2 / −11 | −16 | −3 |
| sunset | 8% | 59 | 20 | 45 | +12 / +14 | +6 | +21 |
| night | 7% | 30 | 20 | 60 | +15 / −27 | −20 | −18 |
| night + warm lights | 5% | 38 | 21 | 59 | +16 / −23 | −22 | −5 |
| storm | 6% | 35 | 19 | 58 | +16 / −9 | −12 | −2 |
| pink / dream | 6% | 58 | 20 | 43 | +23 / −10 | −9 | −3 |

Rules:
- **Same contrast everywhere.** Lighting contrast is about 20–23 in every situation.
- **Mood comes from three things:**
  - brightness: night 30, day 56;
  - tint: night is blue with a red push (a +15), sunset and indoor warm are orange;
  - colour strength: night and storm are the most saturated (about 60%).
- **Day is almost neutral.** Our earlier day set was too pastel and bright.
- **Faces stay near white in every situation.**

The `scripts/ricks_tone.py` `grade(img, situation)` function moves any render to its situation's target and keeps faces white. The day and train scenes now use it.

Day and sunset stills now sit within about 5 points of target on brightness, contrast, saturation and overall tint. The sunset stills' light tint (b) still runs warmer than target (25–33 vs 21).

Note: the grade sets the tone only. A night shot still needs a night sky and lamps from the set itself (see `rio_clips/tone_demo_8_situations.jpg`).

## 2. @gustales3200
The channel has 18 Shorts and 15.1K subscribers. It uses the same art style as Ricks: white round heads, stick limbs, 3D sets.

Sources: titles and views from the channel page, and public thumbnails. YouTube blocked video downloads from this machine, so the videos themselves were not analysed.

- **Hits:** the top 4 videos (10M, 8.3M, 3.2M, 1.3M) hold about 98% of all views. The median video gets about 40K.
- **Title shape:**
  - "Why [person/thing] …" titles: median about 385K (4 videos, including the 10M one).
  - "The [legend] Who/That [impossible feat]" titles: 3 hits (Samurai 8.3M, Two Emperors 3.2M, Shield 1.3M).
  - "He [did a small, odd job]" titles: median about 27K (7 videos; only the wagon one passed 100K).
- **Subject:** legendary, extreme power (samurai, emperors, an unbreakable shield, a giant gold statue) beats small everyday trades (toilet, cue tip, potato, ice).
- **First frame / thumbnail:**
  - the top 3 open on one big, beautiful, clean image (giant gold statue in a sunny field, cherry-blossom temple, full moon over still water) with little or no text;
  - 7 of the bottom 10 use big yellow "?!" text cards;
  - the low performers are often dim, busy interiors.
- **Colour of the thumbnails:**

  | Group | Brightness | Colour |
  |---|---|---|
  | Top 4 | 54 | 43% |
  | Bottom 10 | 49 | 51% |

  The hits are brighter and calmer, close to Ricks' day median (56 / 40%). The low performers are over-saturated.
- **Off-model:** the "Ice" video uses orange-headed characters, which breaks the brand look. It got 11K.

## 3. What Rio Clips should do
1. **Titles:** use "The ___ That Never ___" or "Why ___ Refused/Hated ___". Avoid "He did a small job" titles.
   - Train idea: "The Train That Never Stopped" or "Why He Refused to Board".
2. **First frame:** one epic, clean, bright image with a hero prop (a huge train at sunset, a giant statue, a moon over water). No text card at the start.
3. **Subject:** extreme, legendary or impossible, not small daily-life jobs.
4. **Colour:** grade each scene with `ricks_tone.grade` for its situation. Keep the opening calm and bright, not over-saturated.
5. **Brand:** keep the white face and the same character in every video.

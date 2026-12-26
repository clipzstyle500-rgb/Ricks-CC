# 3 new videos, analysed and compared with the original 11

Videos:
- **Cart**: How One Cart Stopped an Entire Army (66.8 s)
- **Second Draw**: Why the Second Draw Always Wins (56.1 s)
- **Random Numbers**: Why Humans Can't Pick Random Numbers (47.1 s)

Methods: the same as for the 11 originals (shot detection, camera motion, caption sync, motion blur, brightness per shot, Whisper words, by-eye labels for every shot).

Files:
- `metrics.json`, `edit_results.json`
- `transcripts/`
- `character_labels_raw.txt`
- `contact_sheet_0/1/2.jpg`
- `new_vs_baseline.png`
- script: `../scripts/new_videos_metrics.py`

## 1. Headline: same channel, same formula
Style distance from the 11-video average (root mean square of the 9 z-scores; the originals range from 0.48 to 1.83):

| Video | Distance | Verdict |
|---|---|---|
| Cart | **0.66** | typical |
| Random Numbers | 0.70 | typical |
| Second Draw | 0.85 | typical, only the voice is faster (+1.3 SD) |

None of the three is an outlier. They match on things that would be hard to fake by chance:

| Measure | Originals | Cart | Second Draw | Random Numbers |
|---|---|---|---|---|
| Format | 720×1280, 30 fps | same | same | same |
| Loudness | −14 LUFS | −14.1 | −14.0 | −15.1 |
| Narrator pitch (median) | 173–210 Hz | 196 | 191 | 197 |
| Caption lead (median) | −20 ms | −13 ms | −33 ms | −20 ms |
| Words per caption | 1.27 | 1.22 | 1.39 | 1.15 |
| Captions within ±3 frames of the word | 77% | 76% | 80% | 78% |
| Motion blur (sharpness, fast ÷ slow) | ≈1.0 | 1.01 | 1.10 | 0.86 |
| Gaps between words over 0.3 s | 2.4% | 1.7% | 3.2% | 4.9% |
| Silence after the last word | 0.03–0.43 s | 0.35 s | 0.13 s | **≈0 s** (ends on the word) |
| Visual events per second | 0.58–1.09 | 1.05 | 0.91 | 0.79 |
| Characters looking at the camera | 72% | 76% | 77% | 85% |

Same narrator pitch range, same −14 LUFS master, same caption engine and timing, same no-motion-blur render. **This is the same production pipeline.**

## 2. Edit and camera
| | Originals (avg) | Cart | Second Draw | Random Numbers |
|---|---|---|---|---|
| Shots | 26.8 | **39** (most of all 14) | 29 | **17** (fewest but one) |
| Average shot | 2.28 s | **1.71 s** | 1.93 s | 2.77 s |
| Median shot | 1.74 s | 1.40 s | 1.27 s | 2.60 s |
| Travels / dissolves / cuts | 54 / 36 / 10% | 55 / 42 / 3% | **71 / 29 / 0%** | 50 / 44 / 6% |
| Camera moving | 58% | 49% | 52% | 63% |
| In-shot moves with a push-in | 68% | 47% | 55% | 57% |
| In-shot moves with a pull-out | 20% | **41%** | 30% | 24% |
| Average shot in the hook | 1.57 s | 1.87 s | **1.08 s** | 2.10 s |

- **Cart** is the fastest-cut video of all 14 (39 shots, 1.4 s median). It earns it: an army charge plus an 82-rocket finale.
- **Second Draw** has **zero hard cuts**. Everything is travels and dissolves, and it has the fastest hook edit of all 14 (1.08 s per shot).
- **Random Numbers** is the slowest. It is an explainer, so it holds longer shots while the viewer reads elevator buttons and coin grids.
- **New trend:** more **pull-outs**. In Cart, 41% of in-shot moves pull out, against 20% in the originals. Pull-outs reveal scale (the fort, the army, the cart of rockets).

## 3. Story structure (by reading the transcripts)
| Beat (% of runtime) | Originals (median) | Cart | Second Draw | Random Numbers |
|---|---|---|---|---|
| Hook ends | ~7 | **14** (one 9.5 s sentence) | 7 | 8 |
| First turn ("But…") | 17 | 19 ("But it gets weirder") | 24 | 21 ("But how?") |
| Climax | 55 | 55 (the army charges) | 55 (the clue: "he stares at your hand") | 75 |
| Explanation starts | 69 | 76 (*shown*: the rockets fire) | **65** ("You see, think about your phone…") | **23** ("Well, picture a building…") |
| Payoff line | 91 | 95 | 91 | 91 |

- **Second Draw** follows the formula almost exactly: hook, "Imagine you're…", you lose, "How is that possible?", the clue, "You see…" plus an everyday analogy (a phone sliding off a table), payoff.
- **Cart** is a **show-don't-tell** story, like Railroads: no "You see", and the mechanism (gunpowder arrows = rockets) is revealed through action at 76%.
- **Random Numbers** is the **only explainer-first video of all 14**. The explanation starts at 23%, and the "story" (the check fraud) is just a frame around two facts: Benford's law (the elevator) and streaks (coin flips).
- **Hook types match the originals:**
  - Cart: weird action ("He drilled 82 holes…")
  - Second Draw: paradox rule ("Never draw first")
  - Random Numbers: "If you…" (like Instinct and Brain)
- **The callback ending is used in all 3:**
  - "82 holes" → "All 82 blast off… not a single one misses"
  - "Never draw first" → "Eddie never decides anything"
  - "there's a way to tell" → "there's almost always a way to tell"
- **Weak point:** the Cart hook is a single 9.5-second sentence (31 words). The originals land their hook in about 4 s. It is the longest hook of all 14, and the most likely place for a viewer to swipe away.

## 4. Narration
| | Originals | Cart | Second Draw | Random Numbers |
|---|---|---|---|---|
| Words/s | 3.69 | 3.53 | **3.91** | 3.50 |
| Speed by quarter | flat | 3.4 → 3.8 → 3.6 → 3.4 | 3.9 → 3.9 → 4.1 → 3.8 | 3.6 → 3.5 → 3.3 → 3.7 |
| "so" + "but" | 2–9 (median 4) | 5 | 3 | 5 |
| "you/your" | 1–18 | 0 | **18** | 2 |

- **Second Draw is told in the second person** ("Imagine you're standing in the street…"), like Job Japan (also 18 "you"). In both, the viewer is the victim, which makes the twist land on *you*.
- **Cart uses zero "you"**: a pure third-person war story.
- Speed stays flat, as in the originals. Second Draw is the fastest voice of the 3.

## 5. Characters (all 85 new shots labelled by eye)
| | Originals | Cart | Second Draw | Random Numbers |
|---|---|---|---|---|
| Runtime with a character on screen | 74.5% | 73.9% | **94.2%** | 79.3% |
| Solo shots | 50% | **21%** | 66% | 59% |
| Neutral / deadpan faces | 47% | 60% | 42% | 46% |
| **Shocked faces** | 7% | 16% | **35%** | 31% |
| Face change rate | 0.69 | 0.67 | 0.56 | 0.58 |

- **Cart is a crowd story.** Only 21% of shots are solo (the originals: 50%). There are armies of 20+ figures, groups of soldiers, and the enemy general under a parasol.
- **Shock is used far more in the new videos** (16–35% vs 7%):
  - Second Draw: "you" keeps getting shot, and the challengers die with their tongues out.
  - Random Numbers: the fraudster sweats in 3 shots in a row.

  The original rule "shock once at the turn" is broken here. The face is used as the running gag.
- **Cast design follows the house rules:**
  - The hero is plain-faced, in a warm colour: the red-tunic engineer, the yellow-vest fraudster.
  - Authority and threat wear mustaches and dark or military colours: Eddie (mustache, cowboy hat), the armoured commander, the police.
  - A new archetype: **the auditor** (purple, bun, glasses) as the "expert who catches you". She plays the same role as the lottery lady in Cashiers.
- **Screen direction:**
  - Second Draw keeps **Eddie on the right** in every two-shot (shots 5, 15, 16, 29). That is perfect 180° discipline for a duel.
  - Cart flips commander and engineer between shot 27 (commander left) and shot 32 (commander right), with rocket inserts in between. This is a mild break; the inserts hide it.

## 6. Light and colour
| | Day / dim / night per shot | Dark shots |
|---|---|---|
| Cart | `DDDDDdNdNdNddddddNNdddDDdDDDDDDDDDDDDDD` | 13% |
| Second Draw | `DDDdDDDDDDDdDDddNNNNNDNdddNNN` | 31% |
| Random Numbers | `DDDDDDDDDDDDdDDDd` | **0%** |

- **Cart** follows the house rule exactly: bright day → **one dark section at the tension** (the rainy night, lying on the cart, "one drop and we're all dead") → bright day for the charge and the payoff.
- **Second Draw** goes the other way: a bright desert duel, then **dark indoor scenes (saloon, telegraph office) for the explanation and the ending**. In this video, dark = "inside your head", not tension.
- **Random Numbers** is warm sunset desert throughout (peach / teal). It is the only all-bright video of the 14 apart from Pink Prison's near-total brightness.
- **Explosion finale motif:** Cart ends with mushroom clouds, as do Roller Coasters (shot 28) and Railroads (shot 31). 3 of 14 videos end on a big explosion. It is a recurring payoff image.

## 7. Errors and weak points in the new videos
1. **The Cart hook is too long** (9.5 s, one sentence). Split it: "He drilled 82 holes into the wood." / "Because an army was marching for his fort."
2. **Second Draw switches world without an anchor:** street → saloon (poker players) → a telegraph office with a **new, unintroduced character** (the green-visor clerk, shots 23–26) for the explanation. Viewers may wonder who he is.
3. **Random Numbers ends exactly on the last word** (0 s tail). The last syllable risks being clipped by the loop. The originals leave about 0.3 s.
4. **Cart:** a mild 180° flip between shots 27 and 32. Cart also has a 7.7 s run with no character (the rocket close-ups, shots 28–31). That is within the originals' range (0–14.7 s), but it is the longest stretch with no face in the climax.
5. **Shock overuse** in Second Draw (35% of faces). The face reaction gets weaker each time.

## 8. What the new videos add to the rulebook
- **Crowd stories can drop solo shots to about 20%**, if the cut is faster (1.4 s median) and pull-outs show the scale.
- **Second-person "Imagine you're…" + the viewer loses** is a second proven story mode (Job Japan, Second Draw).
- **An explainer-first structure works for pure-fact topics** (Random Numbers), but it is shorter (47 s) and slower-cut. Use it only when there is no strong character story.
- **An everyday analogy in the explanation** (the phone sliding off a table, elevator buttons, coin flips) is now in 5 of 14 videos (with Storm Oil's soup and Roller Coasters' car on a hairpin). Make it standard: one analogy from daily life per explanation.

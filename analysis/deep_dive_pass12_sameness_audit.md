# Pass 12: sameness audit (the "inauthentic content" risk)

The deep research found YouTube can demonetize a whole channel for templated videos, or for "characters put in the same situation over and over again with the same outcome". So I measured how alike the 14 hits are, layer by layer.

## 1. Results by layer
| Layer | How measured | Result | Risk |
|---|---|---|---|
| **Words** | TF-IDF cosine between every pair of scripts (0 = nothing shared, 1 = same) | Median **0.03**, max 0.10 (Roller Coasters vs Cart) | **Low** |
| **Phrases** | Shared 3-word phrases | Only "the next morning" appears in 4 scripts. "You see" is the one signature phrase (13/14) | **Low** |
| **Colour** | Hue × brightness histogram from every frame (0 = same palette, 1 = no overlap) | Median distance **0.69**. Closest pair: Railroads and Second Draw (0.32, both orange desert) | **Low** |
| **Sets** | By eye (`character_style_all14.jpg`) | Every video has new places: canyon, sea, casino street, prison, cemetery, theme park, office, castle, Wild West… | **Low** |
| **Characters** | By eye | **The same base character** in all 14: round white head, stick body, same face template. Each video gives it new costumes and hair (chef, cowboy, guard, knight…). No recurring named hero or mascot | **Medium**: a consistent art style is allowed, but a reused base model reads as a template |
| **Story skeleton** | Pass 5 and pass 10 | Hook → doubter → about 3 escalations → "You see" → payoff in almost all | **Medium**: a shared structure is normal storytelling, but it adds to the template look |
| **Outcome** | Hand-labelled from each script | See below: **one outcome family 4 times in 12 days** | **High** |

## 2. Outcome families (14 hits, labelled from the scripts)
| Family | Outcome | Hits | Dates |
|---|---|---|---|
| **A** | Mocked inventor's weird trick wins, and the rival or enemy is destroyed | Storm Oil, Railroads, Roller Coasters, Cart (+ Second Draw is close) | Oct 30, Nov 1, Nov 6, Nov 11 |
| B | Cheater caught by a sting or by statistics | Cashiers, Random Numbers | Oct 23, Oct 14 |
| C | Hidden motive revealed (the schemer wins or betrays) | Grave Bell, Burglar | Oct 24, Oct 21 |
| D | A system or loophole explained | Window, Job Japan | Oct 15, Oct 22 |
| E | Body or brain phenomenon | Instinct, Brain, Pink Prison, (Second Draw) | various |

- **Family A ran 4 times in 12 days, plus Samurai (Nov 17), which the research notes describe as a copy of Cart's plot.**
- Views inside family A fell after the first two: 18.1M → **35.2M** → 16.0M → 11.6M → 1.9M (Samurai).
- That is exactly the "same situation, same outcome" pattern the policy names. It is also a fatigue risk for viewers who already saw it.

## 3. Repeating a premise (all 35 story Shorts)
**Direct repeats of a premise (judged from titles and the scripts we have):**
| Original | Repeat | Gap | Views |
|---|---|---|---|
| Why Cashiers Keep Winning The Lottery (14.4M) | He Could Spot Winning Tickets Just by Looking | 2 days | **6.9M (−52%)** |
| How One Cart Stopped an Entire Army (11.6M) | Why Samurai Feared The Flying Thunder | 6 days | **1.9M (−84%)** |
| The Instinct That Makes You Crash (tree; 14.7M) | The Strangest Tree of World War I | 3 weeks | **0.5M** |

- Every clear repeat did much worse than the original. **Caveat:** all 5 videos after Nov 15 got ≤1.9M whatever their topic, so a channel-wide drop overlaps with this.
- **An opposite case to check:** "This Tree Hates You" (Oct 10: 69 s, vague title, **1.1M**) may be an early version of the tree story that became "The Instinct That Makes You Crash" (Nov 15: 60 s, "The X That" title, **14.7M**).
  - If true, a remake with a new title and a shorter cut turned a flop into a hit.
  - I couldn't confirm it: vidIQ credits are 0 until Jan 16. **Upload "This Tree Hates You" and I will compare the two frame by frame.**

## 4. The channel-wide drop after Nov 15
| | Videos | Median views |
|---|---|---|
| Oct 7 – Nov 15 | 30 | about 9.8M |
| Nov 17 – Dec 7 | 5 | **1.4M** (none above 1.9M) |

- The drop hits every family and topic, so it is not just repetition.
- Possible causes:
  - Posting slowed (gaps of 3 days, then 14 days).
  - Viewer fatigue with the format.
  - Weaker premises.
  - Limited distribution or monetization action.
- None can be proven from outside. **Check in YouTube Studio:**
  - Traffic source "Shorts feed" share before and after Nov 15.
  - The "viewed vs swiped away" trend.
  - Any monetization or policy emails.

## 5. New tool
```
python analysis/tool/variety_check.py my_script.txt --family A --recent B,A,C,D,E
```
- It compares a new script with the 14 hit scripts, flags anything over 0.12 similarity (hits never go above 0.10), and warns when an outcome family is reused within the last 5 uploads.

## 6. Variety rules
**Keep fixed (this is the brand):**
- Art style, narrator voice, captions, edit grammar, the "You see" turn.

**Rotate every upload:**
1. **Outcome family:** no family twice in any 5 uploads, and family A at most once in 10.
2. **Protagonist type:** inventor, victim, schemer, the viewer ("Imagine you"), a whole system.
3. **Era and setting:** the closest-palette pair shows that two desert/western stories in a row look alike.
4. **Lead character design:** give each lead a distinct silhouette (hat, body shape, colour) so the shared base model is less obvious.
5. **Never copy a premise or mechanism within a month.** Repeats lost 52–84%.
6. **Remaking a flop is fine if you change it:** a new title in the "The X That…" form, cut to 60–65 s, and a sharper hook. Confirm with the tree pair first.

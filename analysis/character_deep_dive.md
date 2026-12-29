# Character deep dive: what the earlier report missed

All 295 shots were labelled by eye (cast, number of characters, main face, eye direction, left/right side). Per-shot data is in `character_shot_labels.csv`.

Clothing colour was measured on the 85 heads detected earlier (`character_clothing_colors.csv`, `character_clothing_swatches.jpg`).

## 1. How much screen time characters get
| | value |
|---|---|
| Runtime with at least 1 character on screen | **74.5%** (475 s of 638 s) |
| Shots with no character (prop, place, map, POV) | 78 of 295 (26%) |
| Solo shots (1 character) | **149 (50%)**, 50% of runtime |
| 2-character shots | 48 (16%) |
| 3 or more characters (groups, crowds) | 20 (7%) |

Rule: **one character, one idea per shot.** Two-shots are only used for a conflict or a hand-off (boss vs worker, captain vs cook). Groups are only used for a "whole town" beat.

### Screen time per video (main character first)
| Video | Characters on screen | Lead (% of runtime) | 2nd | 3rd |
|---|---|---|---|---|
| Instinct | 47% | planter 29% | sheriff 16% | tow guy 9% |
| Storm Oil | 61% | cook 39% | crew 23% | captain 21% |
| Window | 100% | you 71% | purple customer 60% | shop worker 32% |
| Pink Prison | 87% | guards 39% | big inmate 38% | scientist 22% |
| Railroads | 71% | engineer 33% | rival 22% | boss 19% |
| Grave Bell | 83% | wife 40% | buried man 26% | neighbours 25% |
| Roller Coasters | 51% | inventor 31% | rival 23% | crowd 6% |
| Cashiers | 76% | Kyle 67% | customer 13% | lottery lady 12% |
| Burglar | 97% | dad 65% | burglar 25% | mom 18% |
| Brain | 84% | sleeper 77% | Edison 7% | – |
| Job Japan | 74% | boss 33% | you 22% | coworkers 19% |

What this shows:
- The lead gets **30–77%** of the runtime.
- In 3 videos the "twist" character, not the title subject, has the most screen time:
  - **Grave Bell:** the wife has more than the buried man.
  - **Burglar:** the dad has more than the burglar.
  - **Job Japan:** the boss has more than "you".

  The reveal character is built up on screen before the payoff.
- Videos whose subject is a place or object (Instinct, Roller Coasters) drop to about 50% character time. The other half is set and prop shots.
- **Each video has only 3–4 named characters.** Never more.

## 2. Expressions (main character, 217 shots that have a character)
| Face | Shots | % | Screen time |
|---|---|---|---|
| Neutral / deadpan (half-closed lids, flat mouth) | 103 | **47%** | 227 s |
| Happy / big grin | 40 | 18% | 93 s |
| Smug / side-eye (one brow up, half smile) | 25 | 12% | 46 s |
| Angry / determined (V-brows) | 20 | 9% | 40 s |
| Shocked / worried (round eyes, open mouth, sweat drop) | 15 | 7% | 33 s |
| Eyes closed (sleep, bliss) | 14 | 6% | 37 s |

- **The deadpan face is the house style.** Almost half of all faces are calm and unbothered, even during absurd events. This makes the comedy dry: the narration is wild and the face does not react.
- The **big grin** is saved for the scheme working (cook, Kyle, boss, inventor).
- **Shock** is rare (7%) and used once or twice per video at the turn of the story, so it still has impact.
- **Smug** marks whoever is secretly winning (cook, Kyle, burglar, wife at the end).
- Expression change rate: on average **0.69**. In 7 of 10 cuts between character shots, the face is different from the shot before. The highest are Roller Coasters 0.94 and Instinct 0.89; the lowest is Storm Oil 0.47 (the cook stays deadpan on purpose).
- Faces are drawn, not animated, within a shot. One expression is held per shot (no lip sync). An expression change = a new shot or a quick face swap.

## 3. Eye direction
| Gaze | Shots | % |
|---|---|---|
| **Looking at the camera / viewer** | 156 | **72%** |
| No face visible (back view, tiny, POV, hands) | 56 | 26% |
| Looking to the side / at another character | 5 | **2%** |

- Characters **almost never look at each other**. Even in two-shots, both faces point at the viewer, like a stage play.
- This works for narration shorts: the viewer is "talked to" by every character, and the face reads instantly on a phone.
- Side gaze is used only for action (the sheriff chopping, the captain yelling at the cook, the burglar holding the key).

## 4. Screen direction (180° rule)
There are 44 two-shots with clear left/right positions. A pair swaps sides in **consecutive shots** 4 times:

| Video | Shots | Pair | Problem? |
|---|---|---|---|
| Burglar | 7 → 8 | officer / dad | Camera jumps to the reverse angle, so the officer goes from left to right. **Real 180° break**, a small jolt. |
| Burglar | 10 → 11 | mom / dad | Mom left → right. **Real break**, but softened by the push-in onto the bed. |
| Storm Oil | 20 → 21 | cook / crew | Camera travels around the ship, so the motion explains it. OK. |
| Roller Coasters | 14 → 15 | rival / inventor | Crowd shot from the other side of the cart. Minor. |

The other 40 two-shots keep the same sides. **Consistency is about 91%.** The breaks happen only when the camera orbits.

Fix: when you cut to a reverse angle, keep the hero on the same side, or show the camera traveling around (as Storm Oil does).

## 5. Clothing and colour coding (measured)
Torso colour was sampled under each head (85 samples; repeated characters are counted more than once):

| Colour family | Samples |
|---|---|
| white / cream (chef, lab coat, shirts) | 27 |
| blue / navy (captain, guards, police, office workers) | 20 |
| orange / brown (khaki sheriff, vests, "you" in orange) | 15 |
| red (Kyle's shirt, pirate captain, coaster rival's family) | 10 |
| teal / cyan (planter, engineer vest, dad) | 7 |
| pink / magenta (pink-prison inmate) | 5 |
| green | 1 |

- Median clothing saturation is 120 of 255; median brightness is 194 of 255. That is **mid-saturated and bright, never neon and never dark**.
- **The uniform tells the job in 1 frame:**
  - chef hat and apron
  - navy and gold = authority
  - khaki and star = sheriff
  - red polo with a name tag = cashier
  - beanie and black = burglar
  - bowler and gold vest = boss
- **Authority / antagonist = dark, cool colours** (navy, black, khaki), plus a **mustache**. The sheriff, captain, rail boss, buried man and Japan boss all have one. A mustache = schemer or authority figure.
- **Lead / clever character = light or warm colours** (white, teal, orange, red) and a **plain face with no facial hair**.
- **Corrected in pass 7 (measured):** an earlier version said the lead wears the *complementary* colour of the set. Measuring 85 characters does not support that. The median hue difference between clothing and background is only 39°, and just 17% are near-complementary. Characters stand out through **brightness and saturation contrast** instead: the colour difference is 71 units (LAB ΔE) and is clear (>30) in 91% of samples.

## 6. Character design rules (from the swatch sheet)
- **Same base body in every video:**
  - round head; torso is about 0.85 of the head width (corrected in pass 17; an earlier "3 times" was wrong)
  - thin black stick limbs
  - bean torso
  - 2 dot eyes and line brows
  - **no nose**
  - mouth only when expressive
- Identity comes from **hat, hair, facial hair, glasses and uniform only**. Same head, different props: cheap to make, instantly readable.
- Brows carry 80% of the emotion: flat = deadpan, V = angry, raised = shocked, one up = smug.
- Blush cheeks are used only for soft or happy characters (Grave Bell wife and man, Pink Prison inmate when calm).
- **Effects on the face:** glowing red eyes (sheriff, angry inmate), a sweat drop (Kyle, "you"), cracks and lightning around rage (Pink Prison 26). These are 2D overlays, not changes to the model.

## 7. Errors and weak points (new, beyond the first report)
1. **Head tint is inconsistent between videos.**
   - In Pink Prison and Job Japan, heads take on the room colour: pink, or grey-blue / purple.
   - In Instinct and Storm Oil, heads stay pure white in every light.

   Pick one rule. Our measurement says the brightness stays high (+93 L), but the hue drifts in some videos.
2. **Same-looking side characters.** The Railroads "boss with mustache" (shot 17) and the newspaper man (shot 18) both wear a bowler hat and look alike. Viewers can confuse who is who.
3. **No reaction shots between characters**, because gaze to the side is only 2%. In conflicts (captain vs cook, boss vs worker) both look at the camera, so the argument feels staged.
4. **Hands rarely hold things convincingly.** Props float beside the stick arm (cook's pot, Kyle's ticket). This is accepted in the style but visible in close-ups.
5. **Faces are cut off by the frame or out of focus** in about 26% of character shots (back views, tiny figures, POV). Fine for pacing, but it means a quarter of character shots carry no expression.
6. The **180° breaks** in Burglar (2) are listed above.

## 8. How to copy it (checklist)
- [ ] 3–4 characters per video. Give the lead 30–70% of screen time and put the twist character on screen before the reveal.
- [ ] One character per shot by default (50%). Use two-shots only for conflict.
- [ ] About half the faces deadpan. Grin = plan works. Shock = once at the turn. Smug = secret winner.
- [ ] Change the face on about 70% of cuts.
- [ ] Characters look at the camera in about 70% of shots. Use side gaze only for action.
- [ ] Uniform + hat = job. Mustache + dark cool colours = authority or antagonist. Light or warm, high-contrast (not necessarily complementary) colour = lead.
- [ ] Keep sides fixed in two-shots. If the camera crosses, show it traveling.
- [ ] Decide on one head-tint rule (stay white vs take the room colour) and use it in every video.

Files:
- `character_shot_labels.csv`
- `character_labels_raw.txt`
- `character_clothing_colors.csv`
- `character_clothing_swatches.jpg`
- `scripts/chardeep.py`
- `scripts/torso.py`

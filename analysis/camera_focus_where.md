# Ricks Clips – where the camera focuses (11 Shorts, 295 shots)

Two ways of measuring "where":
1. **Where the main subject sits.** The middle frame of every shot was checked by eye against a 3×3 grid. Each shot was also labelled with what the subject is, and whether the background or foreground is blurred.
2. **Where the push-in aims.** Optical flow gives the exact point each zoom moves toward (168 zoom moves with a target inside the frame).

See `focus_heatmap.png` (left: subject position; right: push-in targets; blue = caption band).

---

## 1. Where in the frame
| | Left | Centre | Right |
|---|---|---|---|
| **Top third** | 1% | **23%** | 0% |
| **Middle third** | 3% | **68%** | 1% |
| **Bottom third** | 1% | 2% | 0% |

- **91% of shots put the subject in the centre column**, usually in the middle cell (68%) or the top-centre cell (23%).
- **Left and right thirds are almost never used** (about 6% combined). The rule of thirds is ignored on purpose.
- **The bottom third is nearly empty (4%).** That area holds the word-by-word captions (about 60–80% down the frame) and the YouTube UI.
- **Push-in targets agree.** They cluster in a tight spot just above the centre (median target at x = 0.51, y = 0.48 of the frame). The densest point sits right above the caption band.
- Across a cut the subject stays in the **same cell 62% of the time**, so the eye doesn't have to jump when the shot changes.

**Why centre?** A 9:16 phone frame is narrow. A subject on a third would sit close to the screen edge and near the like/comment buttons on the right. Keeping it centre and slightly high means:
- the eye lands on the subject instantly,
- the captions read straight underneath it,
- no UI covers it.

## 2. What the camera focuses on
| Subject | Shots | Share of shots | Share of screen time |
|---|---|---|---|
| **One character** (face or body) | 140 | **47%** | 51% |
| **Object / vehicle** (the story prop) | 87 | **29%** | 26% |
| Group of 2+ characters | 38 | 13% | 13% |
| Text / sign / graphic | 19 | 6% | 6% |
| Place / landscape | 11 | 4% | 4% |

- **Characters:** usually the **face** in the top-centre or middle cell, with the body running down into the caption area.
- **Objects:** each story has a "hero prop" and the camera keeps coming back to it. Examples: the tree and the "Hit This Tree" sign, the bell, the fire button, the lottery ticket, the couch leg and ruler, the pot of oil, the gap in the rail.
- **Within a shot, the push-in aims at the thing being said** (wallet on "his wallet", bell on "bell", finger on "finger").
- Focus by shot size:
  - **Establishing shots** focus on an object or place (25 of 27), such as the loop of track, the ship or the road.
  - **Medium shots** focus on characters (103 of 119).
  - **Inserts** focus on props or text (all 30).

## 3. Optical focus: sharp or blurred backgrounds?
| | Share of shots |
|---|---|
| **Everything sharp (deep focus)** | **91%** |
| Background or foreground blurred (shallow depth of field) | 9% (26 shots) |
| Focus pulls during a shot (rack focus) | ~0–2%, essentially none |

- **Most of the time everything is sharp.** The cartoon sets are clean, and the camera move and centring do the job of pointing your eye, not blur.
- **Blur is saved for close-ups.** 36% of close-ups have a blurred background, compared with 6–8% of wide and medium shots.
- **Blur also signals a mood or a "look at this tiny thing" moment:**
  - *Grave Bell* (9 of 30 shots): dark night interiors with soft backgrounds behind the waiting woman.
  - *Job in Japan*: the red **FIRE** button sharp with the boss blurred behind it. In shot 33 the face in front is blurred and the fire alarm behind is sharp, so the focus is on the object, not the face.
  - *Burglar*: the stolen **key** sharp with the face blurred behind it.
  - *Brain*: the drooping **eyes / steel balls**.
  - *Cashiers*: over-the-shoulder shots with the customer blurred in the foreground.
- **Fast camera travels add motion blur.** This isn't focus, but it softens the whole frame for about 0.5 s and hides the jump.

## 4. Why focus works this way, and why it never "misses"
1. **Centre plus slight push-in** gives one obvious point of interest every shot. Nothing competes with it, because the sets are simple and the subject is the biggest, brightest, highest-contrast thing in frame.
2. **Focus follows the voice.** The camera aims at the noun or character being talked about at that moment, so what you hear and what you see always match.
3. **Captions and subject are stacked vertically.** You read the word and see the thing without moving your eyes left or right.
4. **No missed focus** (inferred from the look): the scenes appear to be rendered with a virtual camera, so focus distance and aim are set exactly in software. There is no focus puller or autofocus that can miss. That is why 91% of shots are fully sharp, and the 9% that use blur do it deliberately.

## Quick rules to copy
- Put the subject in the **centre column**, with the face in the **upper-middle** of the frame, and keep the bottom third for captions.
- Every shot gets **one subject**: a character face (about half), the story prop (about 30%), a group, sign or place for the rest.
- Push in **toward the face or the prop named in the line**.
- Keep everything sharp. Use background blur only on **close-ups and prop inserts** (about 1 shot in 10), to say "look at this".
- Keep the subject in the same screen spot across cuts when you can (about 60% of cuts do).

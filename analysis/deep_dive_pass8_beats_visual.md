# Pass 8: how the picture changes from beat to beat

All 295 shots of the 11 original videos were assigned to the story beats from pass 5:
- hook
- setup
- story
- **twist ±3 s**
- explanation
- payoff

Shot size, angle and expression come from the by-eye labels. Camera speed and frame difference come from the per-frame signals. Script: `scripts/beats2.py`.

## 1. Beat-by-beat picture recipe
| Beat | Shots | Average shot | Most common size | Most common angle | Most common face | Camera speed (px/frame) |
|---|---|---|---|---|---|---|
| **Hook** | 28 | **1.57 s** | wide 36%, **close-up 18%** (highest) | **high angle 54%** | deadpan 41%, smug 18% | **3.83** (fastest) |
| **Setup** | 39 | 2.28 s | **wide 46% + establishing 10%** | low 33%, high 31% | deadpan 46%, **happy 32%** | 2.34 (calmest) |
| **Story** | 125 | 2.17 s | **medium 49%** | low 30%, **ground 12%** | deadpan 52%, **angry 16%** | 2.39 |
| **Twist ±3 s** | 34 | 2.18 s | wide 35%, **establishing 21%** (highest) | high 38%, eye 32% | **smug 26%** (highest) | 2.84 |
| **Explanation** | 41 | 2.29 s | medium 37%, **insert 22%** (highest) | eye 29%, low 29%, **top-down 17%** | deadpan 52% | 2.70 |
| **Payoff** | 28 | 2.38 s | **medium 50%** | **eye level 43%** | smug 19%, happy 19%, **eyes closed 14%** | 3.29 (rises again) |

### What each beat does with the camera
- **Hook: look *down* at something odd, fast.** High angle in more than half the shots, the most close-ups, the fastest camera and the biggest frame changes. The viewer is placed above the weird action, like a spectator ("look at this guy").
- **Setup: show the world.** Wide and establishing shots make up 56%. The camera is at its calmest, and happy faces (32%) set up a "normal" world before the problem.
- **Story: get into the conflict.** Mostly medium shots, many low and ground-level angles (characters look bigger and more threatening), and angry faces rise to 16%.
- **Twist: pull back to reveal.** Establishing shots jump to 21%. The camera widens to show the full situation, and the **smug face peaks (26%)**: the winner reveals themself.
- **Explanation: show the mechanism.** Inserts (props, signs, diagrams) peak at 22%, with top-down "diagram" views at 17%. The camera drops to eye level, a calm "teacher" angle.
- **Payoff: settle at eye level, then speed up.** Eye level peaks (43%), the medium shot returns, and eyes-closed faces (relief, bliss, sleep) peak at 14%. Camera speed rises for the final travel, so the ending has energy without an outro.

## 2. Do transitions match colours ("match cuts")? Rarely
The colour histogram distance across every transition (284) was compared with random pairs of non-neighbouring shots in the same video (0 = identical, 1 = completely different).

| | Median distance | Very similar (<0.35) |
|---|---|---|
| Across a camera travel | 0.75 | 1% |
| Across a dissolve | 0.75 | 3% |
| Across a hard cut | 0.69 | 7% |
| Random shot pairs | 0.86 | 1% |

- Neighbouring shots are only slightly more alike than random ones (0.74 vs 0.86).
- **Almost no colour match cuts.** Every transition brings a clearly new picture, which fits the earlier finding that 87% of transitions change angle and/or size.
- Continuity comes from the **camera travel** (the eye follows the motion) and the **caption** (always the same spot), not from matching colours.

## 3. Pan direction: no left-to-right rule
- In-shot horizontal pans and drifts: content moves right in **49**, left in **47**. That is an even split.
- There is no "progress = left-to-right" convention. Pan direction follows where the next subject is, not a story rule.
- In horizontal camera travels between shots, content moves right somewhat more often (21 vs 13), but the sample is small.

## 4. New rules
1. **Hook:** high angle, at least one close-up, fastest camera (~1.6 s shots).
2. **Setup:** wide and establishing shots, calm camera, "normal world" happy faces.
3. **Story:** medium, low and ground angles, angry faces for the conflict.
4. **Twist:** pull back to an establishing shot and show the smug winner.
5. **Explanation:** inserts plus top-down diagram views at eye level; put the key term on a sign.
6. **Payoff:** eye-level medium shot, relief or smug face, one last fast camera travel, then a hard stop.
7. Don't spend time on colour match cuts. **Each shot should look clearly new.** The camera motion and the fixed caption keep it connected.

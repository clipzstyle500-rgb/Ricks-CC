# Bridge v2 vs Ricks Clips

Video: `bridge_rio_v2.mp4` (63.45 s, 27 shots). Frames side by side: `compare_v2_vs_ricks.jpg` (top row: bridge v2; bottom row: Ricks hits).

## Score
| | Style match (36 metrics) |
|---|---|
| Pilots v6 | 22/36 |
| Bridge v1 | 23/36 |
| **Bridge v2** | **27/36** |
| 14 Ricks hits | 25–35 (median 31) |

v2 is now inside the range of the hits; it scores above the weakest one.

## Fixed in v2 (now match Ricks)
| Metric | v1 | v2 | Ricks median |
|---|---|---|---|
| Travel share | 81% (too high) | 69% | 60% |
| Dissolve share | 19% (too low) | 28% | 31% |
| Push-in share | 80% (too high) | 71% | 67% |
| Dark shots | 0% | 5% | 14% |
| End after last word | 0.88 s | 0.37 s | 0.28 s |
| Pan shots | 9% | 19% | 15% |
| Hold share (camera still) | 48% | 38% | 30% |

## Still different from Ricks (measured)
| Metric | v2 | Ricks | Why / fix |
|---|---|---|---|
| Shots counted | 37 | 27 | We planned 27 shots, but the detector counts each fast camera travel as a cut. Fix: slower, smoother travels, or fewer of them. |
| Average shot | 1.72 s | 2.13 s | Same cause as above. |
| Hook shot | 1.08 s | 1.79 s | The first move happens too early. Fix: hold the hook ~0.6 s longer before the pull-out. |
| Longest shot | 4.73 s | 6.5 s | Just under the range (4.76). Fix: one ~6 s hold. |
| Fast camera moves (p90 speed) | 0.96 | 1.61 | Ricks whips the camera harder. Fix: bigger, quicker moves on action beats. |
| Camera moving share | 32% | 50% | Too many slow drifts read as "still". Fix: every shot gets a clear move. |
| Frame 0 brightness | same as the rest | clearly brighter or darker | Fix: start on a high-contrast frame (dark close-up or bright flash). |
| Voice pitch | 125 Hz | 189 Hz | A lower voice than the hits. This is a voice choice, not an error. |
| Captions | off | always on | OFF on purpose (your rule). |

## Visual comparison (what the eye sees)
1. **Lighting depth:** Ricks frames look like real 3D renders, with soft shading, bounced light and strong sky gradients. Ours are flatter cut-outs on planes. This is the biggest gap.
2. **Colour richness:** Ricks pushes deep blues and purples with warm highlights, and every frame has a strong colour mood. Ours is mostly bright daylight blue and green; the dusk and bolt shots are the closest to Ricks.
3. **Character size:** Ricks keeps 1–3 characters big in frame (waist-up) most of the time. We have many wide shots where the soldiers are tiny.
4. **Set detail:** Ricks sets are full of props (signs, lamps, tables, windows, trees with real leaves). Our grass and bank areas are empty. The bridge itself is now detailed (planks, rivets, railing).
5. **Character look:** both use white round heads with simple faces. Ours matches the style well.
6. **Horse:** it now reads as a cartoon horse. It is still a flat side view, while Ricks would turn it in 3D.

## Next fixes (v3)
- Hold the hook longer and start on a high-contrast first frame.
- Slow down the in-between travels so they don't count as cuts. Make the action moves faster and bigger.
- More waist-up shots of Rio and two or three soldiers; fewer tiny wide shots.
- Add props on the banks (fences, lamp posts, barrels, bushes, a small cottage, all with no words).
- A stronger colour mood per scene: golden morning for 1831, dusk for the explanation, cold blue for the collapse.

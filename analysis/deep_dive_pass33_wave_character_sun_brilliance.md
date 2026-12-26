# Pass 33: wave, character, sun and brilliance vs Ricks Clips

Stills only (no video render). No words or names in any scene.

## Character
- Outlines are thinner: 0.034 head widths (was 0.05). Ricks is about 0.03. `character_kit.OUTLINE` is the shared setting.
- The head is now a white sphere: brightest at upper-left, soft grey toward the lower-right edge (`sphere_shade`).
- Clothes have cylinder shading (darker toward the sides), so they look round instead of flat.
- The dark rim at the edges is thinner, so it no longer reads as a fat outline.
- Outlines stay near-black under any colour grade (they no longer turn maroon or purple).
- Faces stay neutral white with grey shading, never cream (final step in `ricks_tone.brilliance`).

## Wave
- The crest line is now made of uneven rolling peaks, like mountains, instead of regular stacked bands.
- Each peak has a lit side and a shadow side that fades down the face, so there are no flat panels.
- Far ridges fade into a pale sky haze.
- Foam is a few big soft diagonal slashes in lavender-white, plus a soft crest band. There are no small dots or beads.
- A light soft mist sits on the high peaks only.

## Sun tricks
- Ricks' sunny shots have long shadows on the floor from every person and prop, all pointing the same way, plus a warm wash of light from one corner.
- `Frame.cast_shadow` in cam3d gives every standing object a soft shadow on the ground in day shots (tsunami E1/E2 and day C1-C4).
- `sun_glow` adds a warm screen-blend glow from the sun corner, warmer lights and a small bloom. Faces are protected.

## Brightness and brilliance
I measured 120+ Ricks day and sunset shots with `brilliance_check.py`:

| Measure | Ricks p25 | Ricks median | Ricks p75 |
|---|---|---|---|
| Brightness (L) | 49 | 57 | 64 |
| Shadows (p10) | 17 | 26 | 36 |
| Highlights (p90) | 77 | 84 | 91 |
| Detail pop | 5.1 | 6.8 | 8.0 |
| Colour in lit areas | 17 | 26 | 33 |

Before this pass, detail pop on our stills was 4.2-5.0 on E1, E2, E4, C1 and C4 (flat and soft). E2's highlights were 73, which is dull.

The new `brilliance()` step runs at the end of `match_final`. It adds local contrast, lifts the lights and boosts colour where light falls. Each one is raised only up to Ricks' median.

After this pass:
- Detail pop is 5.4-7.1 on every shot, all inside Ricks' range.
- E2's highlights went from 73 to 80.

Full numbers are in `rio_clips/brilliance_pass33.txt`.

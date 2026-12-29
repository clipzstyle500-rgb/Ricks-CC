# Pass 34: shadows and white faces vs Ricks Clips

Stills only. Comparison sheets: `rio_clips/faces_ricks_vs_ours_pass34.jpg` (top row Ricks, bottom row ours) and `rio_clips/all_scenes_pass34.jpg`.

## White face
Problem: the scene colour grade, sun glow and brilliance steps tinted our faces cream or brown at the edges. Eyebrows and mouths turned maroon.

Ricks close-ups have:
- a face fill that is near-white (L about 98) and neutral;
- only a light, cool grey at the rim;
- pure black lines.

Fix:
- `Tex(..., skin=True)` builds a mask of each character sprite's colourless parts: white face, grey shading and black lines. Dark-grey trousers are left out.
- `Frame` carries that mask through every layer, so things in front of a character hide it.
- `post()` hands the mask to the grade as `cam3d.LAST_FM`.
- `ricks_tone.ricks_faces()` runs last, after the grade, bloom, sun glow and brilliance. Inside the mask it rebuilds the face from brightness only:
  - the white goes up to 0.95 (about L 98);
  - lines go to near-black;
  - the rim shading gets a slight cool grey tint;
  - all colour cast is removed.
- The sphere shading on the head is lighter (7.5% at the rim, was 13%), as Ricks shades faces only lightly.

## Shadows
Ricks' shadows are soft, cool purple-grey (not black), darkest where the feet touch the ground and fading out further away.

Each standing object's shadow now has:
- a sharp, dark contact pool under the feet;
- a fade toward the head end, which is lighter and blurrier;
- a cool tint (30, 28, 62) instead of near-black.

The train scene (sunset) now has long, low-sun shadows, stretched 1.5x. The day and beach scenes keep their sun direction.

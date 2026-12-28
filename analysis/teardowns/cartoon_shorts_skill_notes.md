# Notes: "cartoon-shorts" skill zip (user upload, 2026-12-25)
What it is: a paid Claude Code skill (Caffeinated AI Studio) with a C++20 / OpenGL engine that renders Ricks-like inked cut-out Shorts (1080x1920, 30 fps) in real 3D sets. Own cast (max, ivy, gus, leo), 30 faces, 26 standing poses, 9 car poses, city street, rooms, fields, weather, cars, blasts.
Licence: videos are free to use and sell; the skill itself must NOT be shared, uploaded or put in a repo. So the zip is NOT committed here; it stays in the session scratchpad only.

## Techniques worth copying (our own words)
- **Reaction, frame by frame:** eyes find it (0.00, 2-3 frames) -> head follows +0.07 s and overshoots -> 2-frame blink at +0.50 -> new face +0.53 with a head pop -> arms/body +0.60 with overshoot -> leftover face (nervous, sweat) +1.6. Half a second of nothing before the big face; hold the last face ~1 s (the laugh).
- **Cause then reaction:** eyes 2-4 frames after the cause; people further away later.
- **Framing:** head 15-40 % of the frame width (usually ~25 %), a bit above centre; camera at chest height 1.3-1.5 m; camera 0.4-0.8 m to the side, never dead in front; aim a little below the face.
- **Camera:** rests or creeps (0.1-0.2 m/s) while someone acts, then flies ~0.8-1.2 s (soft ease) to the next framing; close shots always push in a little (about 1.5x over the shot); roll up to ~0.03 rad. Between shots change size clearly or direction by more than 30 deg.
- **Acting:** something new every few frames: eyes first, head 2-3 frames later, then arms. Face changes hide behind a blink. Nothing stops dead. Startled = small jump up and settle. A braking car dives.
- **Look:** faces nearly white, shadows blue, sun warm, no blur. 10-28 separate things in a street picture: close things detailed, far things simple and hazy.
- **Workflow:** shot list (1.5-4 s shots) -> stills -> name the worst thing, fix, re-render (3-6 rounds) -> contact sheet (~25 frames incl. first and last of each shot) -> half-size preview -> full film, one mp4 per shot + the joined film.
- Engine build: C++20 -O2, all cores in parallel; needs EGL + OpenGL 4.1 (Mesa software GL exists in this container, so it could run here, slowly).

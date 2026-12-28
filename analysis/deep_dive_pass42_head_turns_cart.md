# Pass 42: head turns and character animation in "How One Cart Stopped an Entire Army"

The frames were checked by eye, every frame, in two scenes: 10–11.5 s (commander and worker) and 33–36 s (man on the cart and a soldier).
Picture: `ricks_head_turns_cart.jpg` (top: each frame of one turn; middle: commander 300–346; bottom: cart scene 990–1084).

## How a Ricks head turns
1. **The head is a 3D ball, and the face is painted on it.** On a turn, the eyes, brows and mouth slide around the ball. They do not flip.
   - In a 3/4 view, the features sit about 0.15–0.20 head widths to one side.
   - Hair or the back of the head shows on the other side.
   - The far eye gets a little narrower.
2. **The hat or helmet turns and tilts with the head**, as one piece (about 10° of tilt, frames 316–320).
3. **Turn speed:** about 5–6 frames (0.2 s), eased. In frames 316→322 the commander goes from a 3/4 right view to the front.
4. **A blink hides the swap.** At frame 322 the eyes squint shut, and at 323–324 a new expression arrives (angry brows). The turn and the new expression land together.
5. **Characters look at each other:**
   - the worker's face points up-left at the commander the whole time;
   - the soldier below turns his face up to the man on the cart (frames 1028–1036).
   - The narrator-like character looks at the camera only when speaking to the viewer.
6. **The head tilt changes with the emotion:**
   - shock: the head goes back, the eyes become big round circles and the body lifts (frames 1080–1084);
   - thinking: the head tilts to one side.
7. **The body moves with it:** leaning, lying on the cart, a hand up on shock, bending over the box while drilling.
   - The body never fully freezes; small sways continue between beats.
8. While the characters talk, the camera keeps pushing in slowly, and the faces stay bright and white.

## What our Rio videos (bridge v5) do
- The renderer (`blender/bridge_anim.py`) uses flat face-camera cards and **never calls the head turn**.
- `milo_3d_sets.milo_sprite()` already has `look`, `slide` and `tilt` inputs.
- Result: Rio and the soldiers always look straight at the camera, never at each other and never at the action. **This is a main reason the video feels "normal".**

## Rule (add to every video)
- **Every character shot:**
  - Heads look at the speaker or the action. Eyes, brows and mouth slide on the head (slide about 0.15–0.2 head widths), and the head tilts 5–12°.
  - A turn takes 5–6 frames with ease, with a blink at the swap, and the new expression comes after the blink.
  - The hat turns with the head.
  - Use 1–2 head turns per character shot. On a shock, the head goes back with round eyes.
- **The narrator character (Rio):** looks at the camera on lines to the viewer, and at the action otherwise.

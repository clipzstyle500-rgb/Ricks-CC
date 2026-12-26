# Pass 35: one sun moves glow, shadow and lit side together

The user asked: when the sun changes side, the shadow must change too.

Before this pass, the sun glow position and the shadow direction were set separately, so they could disagree.

Now one setting, `sun_dir` (the world direction toward the sun), drives everything in the tsunami set:
- **Sun glow on screen:** `cam3d.sun_screen()` projects the sun through the camera.
  - A sun in view gets a glow and a sun disc.
  - A sun off-screen gets a glow hugging that edge, stronger.
  - A sun behind the camera gets only a soft wash from that side, with no disc.
- **Shadows:** `cam3d.sun_shadow()` sets their direction and length.
  - Shadows point directly away from the sun along the ground.
  - Length = 1 / tan(sun height), limited to 0.35-1.6. A low sun gives long shadows, a high sun short ones.
- **Character lit side:** `side` is worked out from where the sun is on screen compared with Rio.
  - The highlight on the head moves toward the sun.
  - The far side of the body is up to 15% darker.

Demo: `rio_sun_demo.py`, output in `rio_clips/sun_demo/sun_moves_sheet.jpg`. Two shots (E2 wide, E1 hook), each with four suns: left, ahead and high, right, behind and low.

Known limits:
- In the E1 close-up, a sun from the left or right throws thin sideways shadows that are hard to see.
- The change in Rio's lit side is visible but small (kept subtle like Ricks).
- The day street and train sets still use a fixed sun.

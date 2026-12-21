# Pass 40: walk, poses, arm/hand size (vs Ricks Clips)

**Ricks walk and pose reference:** frame strips in `walk_pose/strip_*.jpg`, every second frame of the walking and posing shots.

## What the hits do

| Situation | What Ricks does |
|---|---|
| Walking | Seen from the front or 3/4, with small steps. One foot lifts and that knee bends, while the other leg stays straight. The body bobs a little. The arms swing outside the body and never go behind it. |
| Standing | The knees are soft, never ruler-straight. Hands go on the hips, or one arm makes a gesture. |
| Working / crouching (guard painting) | Both knees bend and the body leans. |
| Sitting | The knees bend at 90° and the hands rest in the lap. |
| Running | The arms pump up and down, one foot is high, and the eyes go wide. |

## Rio now

**Arms and hands:** the user picked **4C**.
- Arms and legs are 0.075 head widths thick.
- Hand dots are 0.16 head widths across.
- Feet are 0.16 across.
- The pick sheet is `rio_clips/arm_hand_pick_sheet.jpg`.

**Knees:**
- Soft relaxed knees: `character_kit.KNEE_BEND = 0.035` on Rio.
- A leg can be given as `(swing, lift)`. A lifted foot means a walking step, and that knee bends outward.

**Pose library:** `scripts/pose_sheet.py` → `rio_clips/pose_sheet_pass40.jpg`. Poses: stand, walk 1, walk 2, hips, wave, point, shrug, run.

**Used in scenes:**

| Shot | Pose |
|---|---|
| D2 (platform) | walk 1 |
| E3 (everyone runs) | run |
| D4 (station close-up) | hips (from pass 39) |
| C2 (street) | arms up, now with bent elbows |

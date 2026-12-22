# What the main chat changed (read 22 Dec) and what it means for the oil Short

## New direction: 2D characters in real 3D sets
The main chat stopped using the flat 2.5D engine (`cam3d.py`, cut-out planes) and moved to **Blender (Cycles), real 3D sets + flat 2D cartoon characters** on top. This is the Ricks look: the background is a real game-like 3D world, the people are flat drawings.

New files on `claude/happy-cannon-dbrth2` (`analysis/blender/`):
- `WHY_RICKS_LOOKS_GOOD.md`: 8 rules from 5 studied Ricks frames
  1. Real 3D set, cartoon people (the contrast is the style)
  2. Real-looking nature (3D trees, fine grass, gravel, fields)
  3. One strong light (low sun / moon / one bulb), long shadows
  4. Deep perspective (roads, rails, decks run to the horizon)
  5. Depth blur + haze
  6. One main colour per scene + one opposite accent
  7. Simple area behind the face (sky, sand, dark wall)
  8. Real skies (big clouds, moon, a bird)
- `ship3d.py` + `ship_vs_ricks.jpg`: **ship deck at sea**, 3D hull, mast, striped sail, rigging, ocean modifier waves, island, black Freestyle outlines, flat Rio (sailor) + captain. Closest set to our oil story.
- `bridge_real.py`, `bridge3d.py` + `bridge_real_8shots.jpg`: bridge rebuilt in 3D (stone towers, chains, real grass blades, trees, lamps, fences, real shadows, sunset shot).
- `scenes5.py` + `five_frames_vs_ricks.jpg`: 5 copies of Ricks frame types (road, rails, moonlit rails, desert street, bulb room).
- Character PNGs (`rio*.png`, `captain.png`, `soldier.png`, `br/*.png`) used as flat cards in 3D.
- `SPEED_TEST.md`: CPU only. Full size 32 s/frame (~18 h per video); half size 8 samples 4.9 s/frame (~3 h per video, then upscale). EEVEE does not run here.

## What this means for the oil Short
- My oil storm stills so far were made with the old 2.5D engine: **old style, drop them** (you said "Bad").
- Rebuild the oil Short in Blender, starting from `ship3d.py`:
  - 3D wooden lifeboat (hull, thwarts, oars), 3D ocean waves at night, moon/lightning as the one strong light, rain
  - 3D steam yacht (white hull, gold stripe, funnel, smoke), 3D wreck on 3D rocks
  - Oil trail = a smooth glassy strip in the 3D ocean (calm lane), shiny under the moon
  - Day explanation: 3D park pond with real grass and trees, sun shadows
  - Rio + crew + captains as flat 2D cards (yellow oilskin, sou'wester), Freestyle outlines on the set
- Render half size (about 3 h for the whole video on this machine), keep shot list v3 + voice as they are.

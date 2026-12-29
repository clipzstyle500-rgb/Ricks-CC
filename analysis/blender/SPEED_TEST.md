# Blender real-3D speed test (bridge set)

Machine: 4 CPU cores, no graphics card. Blender 5.3 (bpy), Cycles CPU renderer.

| Setting | Time per frame | Whole video (~2100 frames) |
|---|---|---|
| Full size 1080x1920, 16 samples, denoise | 32 s | ~18.5 hours |
| Half size 540x960, 8 samples, denoise (then upscaled) | 4.9 s | ~3 hours |
| EEVEE (fast engine) | does not run: it needs a graphics card / OpenGL | - |

Test scene: river, grass banks with stone walls, two stone towers, plank deck, iron railings (200 posts), two chains,
38 hangers, 12 trees, 4 cottages, 3 mills, far hills, 40 flat soldier cut-outs, sun with soft shadows, sky.
Real 3D shadows work: the railing and chains throw real shadows on the water; soldiers stand in the 3D world.

To do before a full render: fix exposure/colour (first test washed out), arches, roofs, richer materials.

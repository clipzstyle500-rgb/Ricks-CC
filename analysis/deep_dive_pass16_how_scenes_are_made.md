# Pass 16: How the scene images are made (reverse-engineered from the pixels)

**Question:** How is a Ricks Clips scene image built, and can I build one the same way?
**Data:**
- `scripts/render_forensics.py` run on 182 shot-middle frames from the 14 hits;
- `tool/frame_check.py` calibrated on 343 shot frames;
- frame-by-frame data from pass 11;
- by-eye checks of the Railroads and Burglar frames (`render_style_examples.jpg`).

**Caution:** The pixels show *what* the image is. Which software made it is my **guess** (marked *inference*).

## 1. The image is 3 layers
| Layer | What the numbers show | Evidence |
|---|---|---|
| **A. 3D world (sets)** | Soft lit shading: 49% smooth-gradient pixels, 29% flat, only 8% hard edges. It is not flat cartoon fill. It has real light (headlight glow, moonlight pools, cast shadows) and a wide, low camera. The textures carry painted ink lines (canyon cracks, house siding). | gradient classes; by eye |
| **B. 2D characters on top** | The head is flat. Inside the head, brightness varies by only 10 L, and top vs bottom differs by 1.0 L, so no 3D light falls on it. The thick outline grows with head size (Spearman 0.75, p = 8e-17; outline ≈ 5.3% of the head width). That makes the outline part of the drawing, not a screen-space filter. | head L_std; outline-vs-head test |
| **C. Finish (post effects)** | Mild bloom: +7.6 grey levels around bright spots. Corners are darker than the centre by about 15 L. Highlights are warm (b +10) and shadows neutral or cool (hue ~198°). The haze makes far areas lower in contrast (−8). Black levels are slightly lifted. Grain is close to zero (0.9) and motion blur is close to zero. | forensics |

So a scene is a **flat 2D cut-out character standing inside a softly lit 3D cartoon set**, filmed by a moving virtual camera, then lightly graded.

## 2. Likely way to make it (*inference*)
- **3D set:** Blender (EEVEE) or Unity/Unreal with stylised textures. You can also use an AI image or video generator told to make a "3D cartoon set, soft lighting, hand-inked texture lines".
- **Character:** a 2D rig: Blender Grease Pencil, Moho, Toon Boom, Spine or After Effects puppet, placed in the set as a camera-facing plane. The same base character is reused in all 14 videos (pass 12).
- **Camera:** keyframed virtual moves with easing: push-in ~0.5%/frame, pull-out 0.84%/frame, travels that peak on the cut frame, almost no shake (pass 11).
- **Grade:** bloom, a vignette, warm highlights, cool shadows, a small black lift, and no film grain.

## 3. Measured targets for one frame (p10–p90 of 343 hit shots)
| Check | Hits range |
|---|---|
| Brightness (Lab L) | 27 – 66 |
| Contrast (L std) | 15 – 27 |
| Saturation | 30 – 64% |
| Main colour share | 0.39 – 0.63 |
| Black level (L p1) | 1 – 16 |
| Clipped white | 0 – 2.7% |
| Smooth-gradient pixels | 0.39 – 0.57 |
| Hard-edge pixels | 0.03 – 0.17 |
| Highlight warmth (b) | −12 – 26 |
| Shadow warmth (b) | −26 – 8 |
| Vignette (corner − centre L) | −36 – 3 |
| Grain | 0.5 – 1.4 |

Tool: `python analysis/tool/frame_check.py my_scene.png`. Random real hit frames score **7–11/12**.

## 4. Test: my free drawing vs the real thing
`example_scene_clean.png` is a flat PIL drawing. It scored **6/12**, and the checker caught exactly what is missing:
- **No smooth shading:** 0.04 vs 0.39+. The set needs 3D lighting, not flat fill. This is the biggest gap.
- **One colour fills too much:** 0.88 vs ≤0.63. The set needs more props and a second colour.
- **Contrast too low:** 13.9 vs 15+.
- **No vignette:** corners are brighter than the centre.
- **Highlights too warm** (+30), and the image is **too clean** (grain 0.28; real renders have a little texture noise).

Lesson: **you can't fake this look with flat 2D drawing**. The set must be lit 3D (or AI-rendered 3D). Only the characters are flat.

## 5. Recipe checklist for one scene
1. Build or generate a 3D cartoon set with soft light, one main colour (~50%), and painted ink lines in the textures.
2. Put the flat 2D character in front, outlined thickly (about 5% of head width), with the head brighter than the background.
3. Use a wide, low camera, and start moving on frame 1.
4. Add a light bloom, a vignette, warm highlights, cool shadows and lifted blacks. Use no grain and no motion blur.
5. Put the caption in the band at 67–74% of the frame height, in white with a black outline (pass 6).
6. Run `frame_check.py` and aim for 9+/12.

## Files
- `tool/frame_check.py`, `tool/frame_targets.json`
- `scripts/render_forensics.py`
- `render_style_examples.jpg`
- `example_scene_frame0.png` (annotated example) and `example_scene_clean.png`

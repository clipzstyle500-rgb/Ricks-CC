# Pass 29: colour vs Ricks, a new dress, no names, and a train scene (Rio Clips)

## Colour check
Measured on 168 frames from the 14 hits with `scripts/colour_compare.py`.

| Measure | Ricks p25–p75 | Our day set before | Train set now |
|---|---|---|---|
| Brightness L | 39–63 | 63 (too bright) | 37–47 |
| Saturation | 34–54% | 35% | 36–49% |
| Top-3 hues share | 69–89% | 66% (rainbow) | 64–77% |
| Hue spread | 1.8–2.7 bits | 2.9 | 2.4–3.0 |
| Colour cast | 11–26 | 6 (no mood tint) | 15–24 |

Rules taken from this:
- Every Ricks scene has a mood tint: warm lights and cool shadows.
- Each scene uses about 3 colour families.
- Faces stay near white under every tint (face L 86–97). `face_keep()` protects them, and the head is drawn pure white.

## Dress
The Ricks leads wear real clothes: a jacket or shirt with a collar, a tie, buttons, a belt and darker trousers. The colours are muted (navy, maroon, khaki, olive) and there are never letters on them. The old hoodie with the big M was a flat sack.

New outfits in `wardrobe.py`, both with cloth shading from top to bottom:
- **Traveller:** olive jacket, lapels, red tie, brass buttons, belt, flat cap.
- **Everyday:** blue shirt with collar and buttons, belt.

## No names
- No words, letters or names anywhere in the scenes.
- The M is gone, the number plate is blank, and the signs are blank boards.

## Train scene (`scripts/rio_3d_train.py`)
Sunset station: brick building, iron canopy, clock with no numbers, lamps, benches, a luggage trolley, pigeons, 6 passengers, and a maroon train with cream lining.

| Shot | What it shows |
|---|---|
| D1 hook | Rio holds a suitcase over his head while the train comes at him (headlight glare) |
| D2 | Wide shot of the platform |
| D3 | The train rushes past (motion blur and speed lines) |
| D4 | Close-up of Rio |

## Day set
- Warm-plus-teal palette instead of a rainbow.
- Mood tint added.
- Everyday outfit, white face.

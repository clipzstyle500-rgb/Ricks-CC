# Pass 38: dress code, body fit, eyes, teeth, brightness (Rio Clips vs Ricks Clips)

Source: one frame per character role from the hits (single-character shots, 34 roles, 11 videos).
Files: `dress_code/roles_*.jpg` (contact sheets), `dress_code/ricks_dress_code.csv` (by-eye table), `scripts/dress_code_ricks.py`.

## Dress code: what the hits wear and when
- **The outfit is the job or the place.** You can read each role in one look: chef = white coat + toque, captain = navy coat + bicorne,
  cop = navy uniform + cap, burglar = dark + beanie, engineer = striped cap + vest + suspenders, tycoon = bowler + mustard waistcoat + cane,
  boss = navy suit + red tie, inventor = denim overalls + cap, 1800s night = nightshirt + striped nightcap.
- **Same character, new place, new outfit.** Kyle wears a brown suit at the shop and a captain cap on the yacht. The dad wears a sweater in the day, and a head torch with a bat at night.
- **Headwear on 22 of 34 roles (65%).** The hat is the strongest role cue. Characters without a hat show coloured hair.
- **Office, school and home roles:** shirt + tie, or a plain shirt (blue, teal, white).
- **Outdoor work:** caps and work shirts (teal, khaki). **Old times (1800s):** bowler, top hat, waistcoat, nightcap.
- **Details:** 2–4 per outfit that you can read at phone size: collar, tie or neckerchief, buttons (often gold), a pocket, suspenders, a badge, a belt. One prop often adds to it (cane, newspaper, bat, camera).

## Colour
- **Ricks' torso colours** (85 samples, `character_clothing_colors.csv`): median saturation 47%, median value (brightness) 76%. So the clothes are clear mid-bright colours, not dark.
- **Hue mix:** blue/navy is the most common (~20%). Then warm reds, oranges and mustard. Then teal. Purple is rare. White is used for coats and shirts. Trousers are darker than the top.
- **Ours before this pass:** the station jacket was olive at value 41% (too dark), and the street shirt was at 61%.
- **Ours now:**
  - street shirt: blue (98,142,196), value 77%;
  - station coat: camel (196,146,84), value 77%;
  - beach shirt: red print (214,96,84), value 84%.
  
  None of them sits close to the green hair colour, so the hair mask stays clean.

## Body fit
- **Ricks' torsos are slim capsules**, 0.58–0.97 head widths across, with a median of about 0.8. The sides are almost straight, the shoulders round and the bottom round. The head sits right on the body.
- **Ours was a bean, 0.85 wide**, with the top at 74% of the bottom width, so it looked like a pot belly.
- **Now:** 0.8 wide, with the top at 86% (`character_kit.TOR_W, TOR_TOP`). This applies to everyone, extras included.

## Rio's outfits (dress changes by situation, as in the hits)

| Situation | Outfit | Readable details |
|---|---|---|
| Street (daily life) | blue button shirt, dark trousers | collar, placket, 3 buttons, chest pocket with flap, waist folds, belt with buckle |
| Train station (travel) | camel coat, cream shirt, red tie, brown flat cap | lapels, deep V, tie, gold buttons, pocket flaps, belt |
| Beach | open red flower-print shirt, white tee, khaki shorts, no hat | print, open collar, sunglasses hooked on the tee, drawstring |

The green spiky hair stays the same on every look. It is Rio's own mark, the way a hat is for the hits.

## Eyes and teeth
- **Eyes:** the hits' eyes are warm near-black (RGB about 30,20,18), with no coloured iris and no shine dot. The surprised version is a white eyeball with a thick black ring and a black pupil.
  We added `eyes='wide'`, used on the train hook (D1) and the running shot (E3).
- **Teeth:** pure white blocks in a black grid. The face white measures 0.96–0.99.
  - `mouth='grin'`: open D-shaped grin with a top row of white teeth (C2, D3).
  - `mouth='teeth'`: boxed clenched grin (E4).
  - The face/teeth white level after grading went from 0.95 to 0.97 in day, sunset and indoor scenes.

## Brightness

| Shots | L before | L after | Ricks range (p25–median–p75) |
|---|---|---|---|
| 10 day/sunset shots | 52–57 | 60.0–61.3 | 49–57–64 |
| E3/E4 storm shots | — | ~38 | — (dark on purpose) |

The mid tones go up and the blacks and whites are kept (`ricks_tone.MEAN_L = 60`).

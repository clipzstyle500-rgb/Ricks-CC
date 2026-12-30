# Shot plan: The farmer who painted his cows like zebras
Voice: `rio_clips/voice/zebra_cows_dialogue.mp3` (63.6 s). 30 fps. Every shot change sits between two words. Picture runs to 64.2 s.
Status: plan approved ("Ok start the farm picture", 2026-12-29). Look picture `rio_clips/stills/zebra_farm.png` (`blender/zebra_farm.py`, painted cow in `blender/farm_cow.py`) approved ("Great but check mistakes", 2026-12-29); mistakes fixed and sent again.

Test video, shots 1-6 (12.4 s, one take, no cut): `video/zebra_test_12s.mp4`, made with `blender/zebra_anim.py` + `blender/zebra_join.py`; sounds in `rio_clips/sfx/zebra/`. User on version 1: "Good good", but zooms a little too slow. Version 2 has quicker zooms, measured on the finished video: in 0.98 %/frame (Ricks 0.81), out 0.76 (Ricks 1.41; our first one 1.92). User on version 2: "Ok great" (2026-12-29) = approved, start the next part (take C, shots 7-10).

Shots 1-10 (22.6 s): `video/zebra_23s.mp4`; take C made with `blender/zebra_anim2.py`. User: "Ok" (2026-12-29) = approved. Checks: no jumps, no still frames, -14 LUFS. Measured zoom: shot 7 out 1.26 %/frame; shots 8-9 read lower (0.2-0.6 in) because the tool is confused by the cows crossing. style_check: warmer and more zoom out than Ricks (sunny farm look and camera are user-approved). Next: take D, shots 11-12.

Shots 1-12 (26.3 s): `video/zebra_26s.mp4`; take D (shots 11-12) made with `blender/zebra_anim3.py`. User: "Great" (2026-12-29) = approved. Changes from the plan: she holds the lever (not a post), and one chicken catches her hat and wears it. Checks: 790 frames, no jumps, no still frames, -14 LUFS. Zoom tool: shot 11 out 0.92 %/frame; shot 12 in reads low (0.35-0.38) because it follows the far background, while the lady herself grows faster. style_check: 7 pass, 6 fail (warmth, clipped, split tone, moving, pull out, pan), the same six as at 22.6 s.

## Camera (user, 2026-12-29: "Camara moment and travel need high smoothly and ricks clips style")
10 takes, 30 shots. Inside a take there is ONE unbroken camera path: shots flow into each other with no cut. Takes join by a live dissolve (both sides moving), or by a match (the camera ends close on a thing and the next take starts close on a similar thing).
1. One smooth curve per take: speed-up about 18 frames, slow-down about 18 frames, never a sharp corner, never a stop.
2. The camera moves in every frame, also under dissolves. Between travels it keeps a slow push or arc.
3. Every shot has a BIG clear move: low to high, arc round the person, push in to a face, or fall back to show a surprise. Push-ins most often, pull-outs only for a reveal.
4. A travel goes forward through things close to the camera (fence, flowers, cow backs), at most about 15 m and at least 36 frames.
5. Small roll (1-3 degrees) in the curves, always back to level on a face.
6. Never a sideways slide, whip, blur, jump, or flight over empty land. Never through a person, cow or wall.
7. Check before the full render: camera speed and turn measured in every frame (no still frame, no spike), whole people at every edge, then a small moving preview watched frame by frame.

## Shots
| # | Time | Words | What happens | Face | Camera | Sounds |
|---|---|---|---|---|---|---|
| 1 | 0.00-2.05 | A farmer paints all his cows like zebras, | wet brush pulls a fat black stripe over a cow's side; cow looks back | tongue out, busy | starts TOUCHING-close on the wet brush, flies back and up: a whole row of striped cows | wet brush, cow bell |
| 2 | 2.05-3.70 | and the whole village laughs at him. | village people at the fence laugh, slap knees, point | big laughs | keeps falling back past the fence, arcs along the laughing faces | crowd laugh |
| 3 | 3.70-5.92 | The lady next door, who wins best cow every year, | lady in a red dress kisses her shiny brown cow with a gold cup and ribbon | very proud | sinks over the fence and half circles her and the cow | kiss, cup ring |
| 4 | 5.92-8.10 | laughs so hard, she falls into her own milk. | bends back laughing, heel slips, falls into a wide low milk tub, legs up | laugh to shock | arcs with her fall, ends low at the tub | slip, big milk splash |
| 5 | 8.10-10.75 | **Nice zebras!** | LADY SPEAKS: stands up dripping, milk on her hair, points at his cows | mean laugh | from the tub up to her face, slow push | drips, her laugh |
| 6 | 10.75-12.35 | Even the zoo truck slows down to look. | zoo truck rolls by slowly, driver leans out; a REAL zebra looks out of the back at the painted cows | round eyes | past her pointing hand to the lane, travels with the truck, ends on the zebra | truck brakes, short zebra snort |
| 7 | 12.35-15.18 | You see, every summer, this valley fills up with biting flies. | a dark buzzing cloud of cartoon flies comes over the sunflowers | flies: greedy | flies WITH the cloud, low through the sunflowers, up over the fence | growing buzz |
| 8 | 15.18-18.05 | So all day long, the cows kick, jump and run in circles. | her cows kick (kick), hop (jump), run round her (circles); she spins, held by three ropes | dizzy | half circle round the running cows, against their direction | hooves, thump, moo |
| 9 | 18.05-20.00 | And a dancing cow gives almost no milk. | she holds an empty bucket; one single drop falls | sad | comes down from above her, pushes in to the drop | one tiny drip |
| 10 | 20.00-22.62 | But the farmer's cows? They just stand there. Chewing. | striped cows in a calm row, all chew together; farmer leans on one and chews grass too; six full buckets | bored, happy | rises over the fence, long smooth glide close past the chewing heads, ends on the farmer | slow chewing |
| 11 | 22.62-24.40 | So the lady buys a giant fan. | giant fan is dropped on her yard, she pulls the lever | evil smile | from her hand on the lever, back and up: the fan is as tall as her house | clunk, motor starts |
| 12 | 24.40-26.25 | It blows away her hat, and then her chickens. | hat flies on "hat", chickens fly past flapping on "chickens"; she holds on to a post | hair flat, eyes wide | half circle round her with the wind, then up after the chickens | strong wind, chicken clucks |
| 13 | 26.25-27.85 | So she buys a hundred frogs. | she opens a crate, frogs jump out everywhere | hopeful | low in front of the crate, falls back as the frogs jump over and past it | lid creak, plops, ribbits |
| 14 | 27.85-29.32 | They all move into her bathtub. | she stands by the bathtub in a bathrobe, foot lifted; frogs fill the tub, one wears her shower cap | frozen | follows the last frog up over the tub edge | splash, many ribbits |
| 15 | 29.32-32.55 | **Nice zebras,** she says again, but not so loud. | LADY SPEAKS over the fence, frog on her head; farmer waves kindly | angry, teeth together | close on her, then slow arc past her to the farmer's wave | one ribbit |
| 16 | 32.55-35.08 | That night, she climbs over his fence to steal his secret. | moonlight; she climbs over with a lantern, dress catches, she tips over and lands on her feet. Far behind: the zoo truck stands with its back door OPEN | sneaky | low in the grass, climbs up and over the fence with her | cloth rip, soft landing, owl |
| 17 | 35.08-36.98 | She looks for a spray. She looks for a net. | in the barn: left hand throws out a boot (spray), right hand throws out a rope (net) | eyes narrow, fast | goes in at the barn door, circles her | clatter, thud |
| 18 | 36.98-38.58 | But there is only a bucket of paint. | lantern light falls on one bucket, brush across it | mouth open | past her shoulder, long push to the bucket, down INTO the black paint | lantern squeak, paint drop |
| 19 | 38.58-40.80 | Because flies are terrible at landing on stripes. | very close: a fly comes in like a plane, its eyes spin, it misses and bumps off | dizzy fly | behind the fly, along the black and white stripes | tiny plane buzz, bonk |
| 20 | 40.80-44.08 | Scientists really painted cows to test it, and about half the flies stayed away. | three scientists in white coats by one striped and one brown cow; flies split, half turn away; one falls off the stool | clever, then surprised | follows the flies in, long arc round both cows and the scientists | pen click, buzz going away |
| 21 | 44.08-45.95 | By morning, she has painted everything. | sunrise; she stands with a dripping brush, black paint on her nose, hair wild | crazy happy | from the drip on the brush up to her face | drip, rooster |
| 22 | 45.95-48.06 | Her cows. Her dog. Even her pyjamas. | striped cow, striped dog shakes, she turns in striped pyjamas: one on each word | proud | one smooth curve: cow, dog, pyjamas | moo, dog shake, cloth |
| 23 | 48.06-50.10 | And soon, the whole valley is striped, | striped houses, hay bales, chickens, windmill; villagers with brushes everywhere | happy | THE BIG ONE: from the pyjamas up and back, high over the full valley | many brushes, windmill creak |
| 24 | 50.10-51.62 | and nobody knows whose cow is whose. | four villagers pull one striped cow, cow does not move | confused | comes down in a curve to the four and the cow | ropes, bored moo |
| 25 | 51.62-54.78 | So the farmer counts his. Nine. Ten. Eleven. | farmer walks along the cows and taps one back on each number | calm, then slow | travels with him close past the cow backs, slower at eleven | three soft pats |
| 26 | 54.78-56.05 | But he only has ten. | stops, looks at his fingers, looks back | one eyebrow up | push in to his face | short head scratch |
| 27 | 56.05-58.82 | So he washes them, one by one, until the stripes come off. | sponge and foam: stripes run down, brown cow under it; cow after cow | working hard | long smooth travel along the row: striped cows turn brown as it passes | sponge, water |
| 28 | 58.82-60.05 | All except one. | he scrubs the last one very fast, sponge falls apart; stripes stay. The zebra slowly turns its head | jaw drops | half circle round the zebra to its face | squeaky rubbing, stop |
| 29 | 60.05-61.22 | She looks over the fence. | she comes to the low open fence in her striped pyjamas | tired | from the zebra's ear over to her | wood creak |
| 30 | 61.22-64.20 | **Nice... zebra.** | LADY SPEAKS. Farmer, lady and zebra look at each other; the zebra chews. Behind them the empty zoo truck, driver searching with a carrot | shocked, whole face | slow push to her, then falls back to all three and the truck; still moving on the last frame | carrot crunch by the zebra |

## Camera paths
| Take | Shots | Seconds | One path | Join to the next |
|---|---|---|---|---|
| A | 1-3 | 0.0-5.9 | wet brush > back over the cows > past the laughing people > down round the lady | same place, no join |
| B | 4-6 | 5.9-12.4 | round her fall > up from the tub to her face > past her hand to the truck and the zebra | dissolve, truck dust to fly cloud |
| C | 7-10 | 12.4-22.6 | with the flies through the sunflowers > round the running cows > down to the drop > up over the fence, past the chewing heads | dissolve |
| D | 11-12 | 22.6-26.3 | lever > back and up the fan > round her in the wind > up after the chickens | dissolve |
| E | 13-15 | 26.3-32.6 | crate > with a frog into the bathtub; bathroom to fence is a dissolve at 29.32 > her face > farmer's wave | dissolve, day to night |
| F | 16-18 | 32.6-38.6 | grass > over the fence with her > in at the barn door, round her > into the black paint | match: black paint to black stripe |
| G | 19-20 | 38.6-44.1 | behind the fly along the stripes > away with the flies > round cows and scientists | dissolve |
| H | 21-24 | 44.1-51.6 | paint drip > face > cow, dog, pyjamas > high over the striped valley > down to the four villagers | dissolve |
| I | 25-28 | 51.6-60.1 | along the cow backs > his face > along the washing > round the zebra | same place, no join |
| J | 29-30 | 60.1-64.2 | zebra's ear > the lady > back to all three and the empty truck | end |

A+B and I+J are filmed as one path each, so there are only 8 joins in the whole video (7 dissolves and 1 match).

## Look
- One small valley, all places close together: his farm left, low open wooden fence, her pretty farm right, lane in front, village and windmill on the hill. No empty land.
- Colours: warm gold grass and light, blue sky, black and white stripes as the hero, RED only for the lady and small accents. Night: blue moon and one warm lantern.
- Real leafy trees and sunflowers (like the new background test), calm sky and hill behind faces, detail near the ground.
- People: white faces, whole bodies, white gloves as before. Farmer: straw hat, blue overalls, grey moustache. Lady: red dress, big hat, pearls.
- Story logic: his cows are BROWN under the paint. Truck clue three times: zebra looks out (6), open door at night (16), empty truck (30).
- No words, letters, numbers or logos. Zoo truck shows painted animals only. Counting is with taps, never with written numbers.
- Mouths move only for the lady's 3 lines, laughs and gasps. The farmer never speaks.

## 3D models in use (Sketchfab, all CC Attribution: credit every author in the description)
| Thing | Model | Author | ID |
|---|---|---|---|
| Cow (walks, own paint) | Cow | kenchoo | 4fe2c9d43532498081a30f1794758954 |
| Zebra (7 movements) | Cartoon Zebra with 7 animations | jungle_jim | c77056f81b564805a1001f3933d5d0fc |
| Zoo truck (repainted) | 1938 Vairogs V8 flatbed truck | robinmikart | 1986239266ee44c788fd6effe4055704 |
| Barn (recoloured) | Red Barn | volvor | 906b74a1b8d7443eb66545dcc8a1b1c7 |
| Milk can (repainted, no letters) | Milk churn | Teemu_D | 19cc737aa275493885465828473a8e25 |
| Giant fan | Vintage Fan | donnichols | 75aef1cc5aca4330bc7eaa26754b87fd |
| Chickens (own movements) | Chicken Character | JordanBrayne | 000d148dfb07452eb890dccd2b2552aa |
| Frogs (own movements) | Frog | Micow.Chiang | ebc42901b4d44ef284da6df23c401312 |
| Bathtub | Classic Bathtub | renderartestudio | 7427e2c0c32c44b89deb058f6583742a |
| Dog (repainted) | cartoon dog | berti_buchsbaum | 31af844f2b794926bda6336487e81951 |
| Trophy (gold, one cup only) | Antique Trophy Goblets | Mad_Lobster_Workshop | 07b46238d3d34842af48ad817f38f341 |

The striped windmill is only in shots 21-24.

## Order of work
1. One still picture of the farm with the farmer, lady, cows and zebra truck, for the user's OK.
2. First test video: takes A and B, shots 1-6 (0 to 12.4 s), with sounds.
3. The other takes one by one, each sent for an OK.

## Part 4: shots 13-15 (26.3-32.7 s), `video/zebra_33s.mp4`, user: "Ok", 2026-12-30
- `zebra_anim4.py` takes E and F (225 frames, no jumps, no black), `frog_kit.py` (own frog jumps and croak), five new sounds in `sfx/zebra/`.
- Farmer waves a bunch of flowers (added: his bare hand got lost in front of the zebra stripes).
- Style check whole clip: 10 PASS, 3 FAIL (clipped 3.45, split tone 1.63, pull out 44 %). Zoom in measures 0.56 %/frame in shots 13-15 (target about 1.0; the far background lowers this number), zoom out 0.97.

## Part 5: shots 16-18 (32.7-38.6 s), `video/zebra_39s.mp4`, user: "Great now all shot start", 2026-12-30
- `zebra_night.py` take G: one unbroken path from the fence, in at the barn door, to the bucket. Seven new sounds in `sfx/zebra/`.
- Story clues in the picture: the zebra truck with its ramp behind her, zebra-cows in the stalls, a torn piece of her dress on the fence, black paint right beside black stripes.
- Changed from the plan: no dive to full black. That needed 4.9 % zoom a frame (too fast); the camera now glides to a close bucket at 2.3 %. Join to shot 19 is a dissolve from black paint to black stripes.
- Night props, all Poly Haven CC0: Lantern_01, rubber_boots, watering_can_metal_01, garden_gnome, plunger, treasure_chest, barrel_03, wooden_barrels_01, wooden_ladder, rusted_spade_01, wooden_broom, wooden_axe, garden_hose_wall_mounted_01, wicker_basket_01, wooden_bucket_01.
- Checks: 180 night frames, no jumps, no black; -14.0 LUFS, peak -1.0 dB; 44.8 MB. Style check whole clip: 9 PASS, 4 FAIL (warmth 12.26 with limit 12, clipped 3.20, split tone 2.60, pull out 40 %). Zoom in 0.93, 2.14 (walk into the barn) and 2.26 (bucket) %/frame.

## Part 6: shots 19-30 (38.6-64.2 s, the end), `video/zebra_cows_full.mp4`, sent for an OK
- Takes: H shots 19-20 (`zebra_fly.py`), I shots 21-23 and L shot 24 (`zebra_valley.py`), J shots 25-26 and K shots 27-30 (`zebra_count.py`). Joined and mixed with `zebra_join.py`.
- Joins are dissolves: 1146, 1322, 1498, 1540, 1678. Inside each take the camera never cuts.
- 15 new sounds in `sfx/zebra/`: fly_plane, bonk, pen, flies_leave, rooster, dog_shake, valley_paint, tug, moo_bored, cow_pat, sponge, squeaky, sponge_drop, fence_creak, carrot.
- Changed from the plan: two villagers pull the striped cow (four were too crowded).
- Fixed in my own check after the first full render: the farmer was half cut at the left edge when his sponge broke; the boy's hat and the baker's shoe touched the edges in the rope shot.
- Also fixed: the zoo driver popped in at frame 1851 (now he runs in from the right with his carrot); the lady's head flipped sides in one frame at 1434 (now a smooth turn).
- Checks on the finished file: 1926 frames, 64.2 s, 1080x1920, 48.7 MB, no jumps, no dark frames; -14.0 LUFS, peak -0.9 dB, sound in every second. Style check: 10 PASS, 3 FAIL (contrast 23.7 with limit 23, clipped 3.47 with limit 3, pull out 42 % with limit 34).

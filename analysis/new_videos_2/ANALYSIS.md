# 7 new story Shorts, measured (2026-12-27)

The user says these videos have millions of views. The files carry no view counts or channel names, so that is not checked here.
All frames and all words were measured. All 263 shots were labelled by eye from one still each, plus 0.1 s strips for 25 actions. Ricks = our 14 Ricks Clips hits, measured with the same code.

| Short name | Title | Place |
|---|---|---|
| gold | The Man Who Painted His Gold Grey | sunny suburb, pool |
| thief | The Thief Who Always Brought It Back | street, market, ATM |
| rust | Why He Painted Rust on His New Car | snowy street, night |
| wifi | Why He Painted Wi-Fi on His House | suburb, blue house |
| sheriff | The Sheriff Tried to Steal the Farm With One Extra Notch | winter farm, court |
| chopsticks | Why Emperors Trusted Silver Chopsticks | Chinese palace |
| bridge | She Sawed a Slice Out of a Brand-New Bridge | canal town |

## 1. What they do differently from Ricks
| Measure | gold | thief | rust | wifi | sheriff | chop | bridge | Ricks median |
|---|---|---|---|---|---|---|---|---|
| Length s | 63 | 63 | 74 | 75 | 65 | 65 | 79 | 59 |
| Shots | 41 | 38 | 38 | 40 | 24 | 43 | 39 | 27 |
| Average shot s | 1.55 | 1.66 | 1.94 | 1.87 | 2.70 | 1.51 | 2.03 | 2.13 |
| Words per second | 3.6 | 3.5 | 3.6 | 3.2 | 3.7 | 3.7 | 3.6 | 3.7 |
| Voice pitch Hz | 149 | 149 | 154 | 149 | 148 | 160 | 160 | 189 |
| Reading grade | 3.8 | 5.6 | 2.8 | 3.3 | 3.5 | 3.2 | 3.9 | 6.6 |
| Frames with fast camera % | 30 | 26 | 9 | 20 | 17 | 39 | 11 | 11 |
| Colour strength % | 54 | 26 | 40 | 45 | 62 | 61 | 45 | 47 |
| Darkest tone (0 = black) | 1 | 3 | 5 | 6 | 7 | 4 | 3 | 9 |
| Voice above music, dB | 23 | 27 | 24 | 14 | 19 | 15 | 24 | ~20 |

- **More shots, shorter shots** in 6 of 7 (sheriff is the slow one).
- **Simpler words** in 7 of 7: short sentences of 3-6 words ("He waxes it.").
- **Deeper voice** in 7 of 7.
- **More fast camera travel** in 5 of 7 (rust and bridge are the same as Ricks). Clear motion blur seen in gold, wifi, chopsticks and bridge. *This breaks our own rules (no whip, no fast travel): do not copy it unless the user says so.*
- Joins (tool count): mostly camera travel; rust is the exception with about 65% hard cuts.
- Captions: 1-4 words, white with black edge, about 77% down in gold/thief/rust, 70% in the others. wifi and sheriff move the caption to the top when it would cover a face or hands.

## 2. Backgrounds and how they are built
See `backgrounds_colour_board.jpg` (29 sets) and `backgrounds.json` (6 colours with share for each set).
- **One small 3D world per video, seen from many sides.** gold = two gardens and one fence. bridge = one canal with two bridges. wifi = two houses. Only 2-5 sets per video.
- **The two sides have two colours**, so you always know where you are: gold yellow house / red house; rust wood cabin / blue house; wifi blue house / pink house; bridge green bridge / red-gold bridge.
- **Depth in 3 layers:** near (fence, fire, table, ducks), middle (character), far (houses, trees, hills in haze). The far layer is soft blurred.
- **Materials look real** (wood planks, grass blades, brick, snow, leather, wet reflections). Characters stay flat with thick lines. This contrast is the look.
- **Hard sun:** long clear shadows on grass and walls. Night = strong blue plus orange windows, fire or lamp.
- **Time jumps by light only, same set:** day -> sunrise (gold), night -> white morning (rust), day -> night (wifi, bridge), blue winter -> orange autumn (sheriff).
- **Tiny extra jokes in the back:** gnome, pigeons, ducks with napkins, tally marks, scarecrow, crowd in windows.

| Mood | Main colours (share) |
|---|---|
| Sunny garden and pool | road #5f504a 28%, wood #c0a46f 20%, grass #76ae1b 19%; pool set: sky #758da8 33%, deck #cba843 23%, water #95c3bf 16% |
| Snow night | snow #a2b3d7 37%, sky #3b5bad 33%, warm wood #997e6d |
| Snow morning | sky #5686c3 38%, snow #efeedf 28%, sand #dad2bc 20% |
| Campfire night | blues #122e84 #324fbb #6882eb = 71%, fire #d77f54 |
| Sunset orchard | brown #723c22 33%, orange #d89d69 19%, red #963713 18% |
| Palace day | gold #e1b423 21%, red #a7260b 18%, green #7b785a 19% |
| Palace night | orange #c17a48 22%, brown #8c573b 18%, wine #902129 16% |
| Canal town | teal #5f797e 29%, sage #99a796 20%, brick #a76343 14%, blue #434f8d 14% |
| Orange hall | tan #c4a885 30%, brown #985822 21%, orange #c18042 19% |

## 3. Character bodies
See `characters_board.jpg` and `body_sizes.csv` (read from a grid, about +/-5%).
- Same base as Ricks: round white head, thick black line, bean body, stick arms and legs, dot hands, small shoes.
- **But every character gets its own body shape.** Ricks uses one bean. Here: fat egg (rich man), narrow tube (quiet man), bell (bathrobe), A-dress (girl), V chest (champion), floor robe (minister). You know who it is from the shadow alone.
- **Legs 0.4 to 1.45 heads long** (Ricks 0.9). Long legs = walks and kicks read well. Short legs = funny, solid.
- **Thicker arms and legs:** 0.06-0.09 heads (Ricks 0.045). Hands stay visible.
- **Heads are not all circles:** bald with grey side hair, square jaw, wide face.
- **Light touches the characters:** hat shadow on the face, blue side at night, warm side near the fire, real ground shadow. Faces stay near white by day.
- **One big readable item each:** hard hat + cast + crutch, purple top hat + feather, spiky orange hair + goggles, chef hat, hawaii shirt.
- Main two characters always have opposite colours (orange dungarees / teal robe; green / purple; white / purple).

## 4. Movement: hands, legs, head
Strips are in `action_strips/`. Every shot with the times is in `shots_all_263.csv`.

| Action | What happens | Time |
|---|---|---|
| Kick (Santa) | stands -> head and body lean back, leg back -> leg hits -> back to thinking pose | wind-up 0.33 s, hit 0.1 s |
| Reaction of the reindeer | eyes go wide after the hit | 0.2 s later |
| Limp walk | whole body drops on the good leg, cast swings, crutch leads | one cycle 0.67 s |
| Sneak | knees high, one arm out for balance, body bobs | one cycle about 0.47 s |
| Paint | knees bend with the brush, whole body goes down and up, bucket swings late | one cycle 1.0 s |
| Laugh | body rocks a little left and right, eyes swap between ^^ and ><, mouth open | swap every 0.1-0.2 s |
| Shock | smile -> round eyes in 1 step, head dips then pops up | under 0.15 s |
| Head on the horn | laugh 0.3 s -> hits the wheel -> bounces back with round eyes | 0.1 s |
| Throw | bends down, picks up, turns away (back to us), then throws | 1.0 s |

- **The whole body acts, not only the arm.** Knees, hips and head move with each hand action.
- **Hands always do a job:** hold a tool, a bag, a phone, a bill, a belly, or rest on the hip. Idle pose = one hand on hip, other hand working.
- **Others react too:** a second character or animal reacts right after the main action (reindeer, mayor, lawn crowd). The 0.2 s delay is measured on one example, the kick.
- **Faces change often**, and they swap in one step, not slowly.
- **Props act:** ATM tips, safe drops, vault flies, hat flies, tickets burst, antennas pop up.

## 5. Shots
263 shots: 44% medium, 21% object only, 19% wide, 11% close, 5% pure travel.
- Object shots are short (1.5 s), medium and wide about 2.0 s, close 1.75 s.
- 21-51% of shots per video have no face: object close-ups carry the story (key in the door, brick, bill, counter 14,400).
- Pattern: **say it -> show the object close -> show the face react.**

## 6. Story
- **First frame = the strange action already happening** (spray on gold, brush on car, saw in bridge, ATM tipping). First word at 0 s in 7 of 7.
- **gold, rust and wifi use one story plan:** a quiet man does something stupid -> the rich neighbour laughs so hard that something happens to him -> he buys bigger and bigger -> it goes wrong -> we learn the quiet man planned it -> a last joke with the bill.
- **A repeated line said 2-3 times, with a new meaning at the end:** "Real money needs a real safe" -> "...a real barbecue". Also "Sticks don't lie", "Silver never lies", "Real internet costs real money".
- **3 steps that get bigger:** fridge safe -> car safe -> bank vault; router -> 12 antennas -> tower; night 3 -> 6 -> 9.
- **Clue shown early, explained late:** the limp (thief), the flat tyre and failed sleigh (rust), the soup (chopsticks).
- **Last line is a short joke of 2-7 words:** "The camel is extra." "Hey, look, his leg's better."
- "You see" science part only in sheriff and chopsticks. The other 5 are pure story.

## 7. Sound
- Loudness about -14 LUFS in 6 of 7. The sheriff file is -25 (probably this copy, not the original).
- Music and effects sit 14-27 dB under the voice, almost never silent.
- Effect and drum hits do **not** land on scene changes more than by chance (5-28% against 14-26% chance). They land on actions. This agrees with our rule: no whoosh on cuts.

## 8. Use for Rio Clips
1. Give each character its own body shape and leg length.
2. Make arms and legs thicker: 0.07 heads.
3. Action rule: wind-up 0.3 s -> hit 0.1 s -> second character reacts 0.2 s later.
4. Move knees, hips and head with every hand action.
5. Build one small world with two colour sides. Change time with light, not a new set.
6. Real materials in the set + flat thick-line characters + hard sun shadows.
7. Object close-up in about 1 of 5 shots, 1.5 s, then the face.
8. Script: grade 3-5 words, one repeated line, 3 bigger steps, clue early, joke last.

**Do not copy:** their characters, names, sets, scripts or lines. Take the method only.
**Against our own rules, so keep ours:** fast blurred travels (gold, wifi, chopsticks, bridge), backs of heads (rust, thief), heads cut by the frame edge (gold, chopsticks), numbers and words on signs (thief, wifi, bridge).

## Limits
- 7 videos show patterns, not proof of why they got views.
- The label for each shot comes from one still, so small moves inside a shot can be missing. The timed table in part 4 comes from strips.
- Shot counts come from our tool. In this style it finds about 95% of changes in Ricks videos; it was not re-checked by hand here.
- The caption numbers of the tool were dropped: it looks at one height only and these captions sit in other places.
- "Effect hits" can include music drums.

# Pass 18: what time, what character, what scene, what outfit (all 14 hits), plus head styles for Milo

**Data:** `scene_character_timeline.csv` has 78 time segments across all 14 videos. For each segment it gives the location, the light, every character with their outfit, and the story part.
- I labelled each shot by eye from a still of its middle frame (`per_shot_from_frames.csv`).
- A segment is a run of shots in the same place and story part. The cut points are my choice, so counts are approximate.

## 1. Scenes over time
| Finding | Number |
|---|---|
| Locations (settings) per video | median **5** (4–7) |
| How long the story stays in one place | median **10 s** (p10–p90 5–16 s) |
| Videos whose light changes from start to end (e.g. day → night) | **11/14** |
| Videos with a night section | **11/14** |
| Videos with a special-colour world (storm, neon, pink cell, dream) | 5/14 |

**Usual order:**
1. A bright, clear place for the hook, such as a road, a ship deck, a shop counter or a canyon.
2. A second place where a doubter appears, such as an office or a town.
3. A darker or stranger place for the climax: night, a storm, a pink cell, or 3 am.
4. A diagram or close-up world for the explanation: top-down rows, an x-ray body, a soup-bowl macro, rails in the heat.
5. A return to the first place, or a last calm shot, for the ending: the stump, the bait shop, the grave at dawn.

## 2. Characters over time
- **Cast:** 2–4 named roles per video, plus a crowd: the lead, the doubter or authority figure, sometimes a rival, and one-shot extras.
- **The lead's outfit never changes** within a video. The exceptions are story jokes: Kyle in pyjamas for one shot, and the burglar reveal.
- **Lead headwear:** 7/14 leads wear something on their head:
  - red trucker cap (Instinct)
  - chef hat (Storm Oil)
  - black beanie (Burglar)
  - striped railroad cap (Railroads)
  - red baseball cap (Roller Coasters)
  - headband (Cart)
  - black cowboy hat (Second Draw)

  The other 7 are marked by **hair only**: Kyle's curl, the scientist's side part, the forger's bob, the sleeper's brown hair, the ginger buried man.
- **Lead top colours:** red ×3, teal ×2, white ×2, black ×2, blue ×2, light blue, orange, mustard. Mostly warm, light or clean colours.
- **Doubter / authority looks:**
  - navy uniform + cap (police, guards, captain)
  - khaki + wide hat (sheriff)
  - black suit + red tie (boss)
  - bowler or top hat (tycoons)
  - armour + plume (commander)
  - a moustache on most of them
- **Where the lead is shown:** in the first segment (hook) in 13/14 videos. Brain opens on the sleeper's face. Grave Bell opens on the buried man at the grave.

Full per-video table: `scene_character_timeline.csv`.

## 3. Head styles for Milo (pick one)
`my_character/head_styles.png` puts 6 head designs on the same measured body:

| Option | Change | Trade-off |
|---|---|---|
| **A. Classic** | the hits' head: white, half-lid eyes, bucket hat | closest to what is proven, but looks most like Ricks Clips |
| **B. Big eyes** | egg head, warm skin, big shiny eyes, tiny nose | most expressive and "cute"; warm skin is a little less bright than white on dark scenes |
| **C. Hair quiff** | no hat: a big orange swoosh of hair as the logo shape; ears; blush | strongest unique silhouette |
| **D. Glasses** | round glasses + freckles under the bucket hat | reads as "the clever one", which suits explainer stories |
| **E. Beanie** | wide head, warm skin, ears, pompom beanie, sleepy eyes | cosy and different, but the least bright head |
| **F. Backwards cap** | white head, backwards cap, plaster on the cheek | cheeky troublemaker energy |

Rule from the hits: keep the head **brighter than the scene**; their white heads are +41 L brighter than the background. B and E use warm skin, so give them a light rim or brighter sets at night.

## 4. Update after the user's picks: tall-dome head + a new costume per story
- **The data confirms the costume rule:**
  - all 14 hit leads wear a **unique costume**: cook, burglar, cashier, engineer, inventor and so on;
  - the colour families repeat (red 3 times), but the costume is always new;
  - characters inside one video differ by median Lab dE 52, so they are clearly different from each other.
- **Milo's system:** the tall-dome head stays the same (it is his mark), and each story gets a new costume.
- **8 starting costumes** (`my_character/wardrobe.png`, code `scripts/wardrobe.py`):

  | Costume | Stand-out vs the 380 hit shots |
  |---|---|
  | Builder | 95% |
  | Inventor | 93% |
  | Office worker | 77% |
  | Detective | 61% |
  | Farmer | 94% |
  | Sailor | 64% |
  | Explorer | 98% |
  | Everyday Milo | 91% |

  The smallest colour difference between any two costumes is dE 30, so no two look alike.
- **Rules for new costumes:**
  - one main colour + one job detail + a hat;
  - main colour stand-out ≥ 75% where possible;
  - don't reuse the costume colours of the last 3 videos.

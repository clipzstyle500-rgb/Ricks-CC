# Pass 22: everything inside every scene (380 shots, checked by eye)

Every shot of the 14 hits (the middle frame of each shot) was looked at by eye and written down in `scene_inventory.csv`, with these columns:
- **setting**
- **characters** (who, pose, expression)
- **props**
- **set details** (background parts)
- **in-world text** (signs, labels, screens, not the captions)
- **effects**
- **foreground layer** (anything close to the lens)
- **light**

There is one row per shot (380 rows), matched to video, shot number and start time.

## 1. What a shot contains
| Element | Share of 380 shots |
|---|---|
| A character in the shot | **75 %** |
| Object or place only (no character): macros, inserts, establishing shots | **25 %** |
| At least one prop | **90 %**. Median 1 prop (mean 1.5); the prop *is* the joke or the fact. |
| Named set details | median 2 per shot: wall pictures, lamps, windows, signs, shelves |
| **In-world text** (signs, labels, tickets, screens, calendars) | **37 %**. Cashiers 81 %, Random Numbers 82 %, Window 69 %. Cart and Storm Oil only 3 %. |
| **Visual effect** | **46 %** |
| **Foreground layer close to the lens** | **44 %**: a character's head or shoulder (91 shots), a prop (66), a set piece such as grass, rail, door frame or dashboard (57) |

**Effects used (count of shots):**
- glow from a light source: 49
- light beams, streaks and window-blind stripes: 28
- smoke, dust and fog: 27
- rain and snow: 22
- depth blur: 15
- explosions, fire and sparks: 13
- sweat drops and blush: 11
- debris and cracks: 10
- motion and speed lines: 9
- spiral or glowing eyes: 6

**Light in the inventory** (one shot can carry several labels):
- day / bright: 147
- warm interior / lamp: 93
- night blue: 73
- sunset, dusk, dawn or golden: 43
- storm / rain: 22

## 2. Every video has ONE hero object that keeps coming back
| Video | Hero object (seen in) |
|---|---|
| Cart | the 82-arrow cart (**56 %** of shots) |
| Instinct | the tree + the flashing "DON'T HIT THIS TREE" arrow sign (34 %) |
| Grave Bell | the bell on the post + the shovel (30 %) |
| Cashiers | the REEL BIG CASH scratch ticket (27 %) |
| Pink Prison | the P-618 pink paint + the stopwatch (27 %+) |
| Storm Oil | the cook's pot of oil (26 %) |
| Brain | the steel balls and metal plates (43 %) |
| Burglar | the sofa and furniture dents + the key |
| Job Japan | the empty desk / CAREER DEVELOPMENT ROOM door |
| Railroads | the rail (gap, heat, bend) |
| Random Numbers | the cheque amount |
| Roller Coasters | the loop (round vs teardrop) |
| Second Draw | the holster and revolver |
| Window | the pachinko machine and the prize window |

The hero object gets its own **macro or insert shot** (ticket, key, bullet, cheque, stopwatch, fuse, soup), often **held toward the lens** as a foreground layer.

## 3. Recurring building blocks (seen across many videos)
- **Labelled signs that state the joke or the fact:** DON'T HIT THIS TREE, DAYS SINCE LAST CRASH, CAREER DEVELOPMENT ROOM, FIRST LINE IN GETS IT ALL!, THINK BEFORE YOU DRAW, FIRE / LABOR LAW, P-618 note, PATROL LOG: GAMBLING NONE ✓, OUR WINNERS, PRIZE HALL. The sign *is* the punchline.
- **Calendars and clocks for time jumps:** NOV FRI 18, APR MON 7/28, CALENDAR 1880 MAY, the bunny clock at 3:00, wall clocks.
- **Light sources visible in frame:** bare bulbs, pendant lamps, lanterns, candles, neon, moon and sun. Each one gets a glow.
- **Cutaways and special views:** an underground cutaway (Grave Bell), an x-ray body (Brain), a peephole fisheye (Burglar), a driver's POV through the dashboard (Instinct), an infographic depth chart (Brain), top-down desk or table shots (Job Japan, Pink Prison, Cashiers).
- **Weather and atmosphere:** rain, snow, fog, smoke and dust on about a quarter of shots.
- **Emotion add-ons:** sweat drops, steam from the ears, a purple rage face, red glowing eyes, spiral eyes, blush.
- **Big payoff effects:** a mushroom explosion (Cart, Railroads, Roller Coasters), arrows fanning out with golden glow (Cart), a soup macro (Storm Oil).
- **Background extras:** crowds and queues (Cart army, Grave Bell townspeople, pachinko players) to show scale.

## 4. Checklist for a Milo scene (copy this)
1. **Setting:** a 3D set with at least 2 named details (a window, lamp, wall picture or sign) and one visible light source with a glow.
2. **Hero object:** one prop that carries the story. Repeat it in about 25–50 % of shots and give it at least one macro or insert shot.
3. **In-world text:** put the key fact or punchline on a sign, label, screen or calendar (about 1 in 3 shots).
4. **Foreground layer** in about 45 % of shots: a head or shoulder, the hero prop, grass, a door frame or a dashboard close to the lens.
5. **An effect** in about half the shots: glow, beams or stripes, smoke or dust, rain or snow, a sweat drop.
6. **No character** in about 1 in 4 shots: an establishing shot, an object macro, or a cutaway/POV/infographic.
7. **Light per shot** (pass 21): pick one face-light preset and change it at the cut.

Files:
- `scene_inventory.csv`
- `scene_inventory_chart.png`

# Pass 23: Say-show sync and shot grammar

Data: 295 shots from the 11 originals (`scene_inventory.csv` joined with word timings in `transcripts/`), plus 284 cut pairs from `full_shot_list.csv`.
Script: `scripts/say_show_grammar.py`. Outputs: `say_show_sync.csv`, `say_show_grammar_summary.json`, `say_show_grammar_chart.png`.

Earlier passes already showed that cuts land on sentence starts (`camera_moves_sync_sound.md`). This pass asks two new questions:
1. Does the picture show the thing being said, and when is it said?
2. Which shot size follows which?

## 1. Say-show: picture matches the words

Method: a shot "shows a spoken word" when a word said during that shot matches an object, character, place or sign labelled in that shot's picture (simple stem match, with common filler words removed). It is a keyword match, so a few hits are adjectives ("white", "straight"). Treat the numbers as close, not exact.

| Measure | Result |
|---|---|
| Shots whose picture shows a thing named in that shot | **42%** |
| Same test with pictures shuffled at random | 18% |
| Lift over random | **2.3×** |
| Share of content words that are on screen | 16% |
| Shots of 2 s or longer that show a spoken thing | 60% |
| Shots under 0.6 s that show one | 36% |
| By video | Window 69%, Instinct 56% … Grave Bell 33%, Job Japan 27% |

**Timing: show first, say second.**
- Inside the shot, the thing is named a median **0.83 s after the cut** (middle half: 0.36–1.31 s). That is 36% of the way into the shot.
- The first content word of a shot comes at 15% of the shot, so the "named thing" word comes later than the first word. It is not the opening word.
- Only **4%** (5 of 125) of shown things were named in the 1.5 s before the cut.

So the picture lands first and the voice confirms it about 0.8 s (≈ 24 frames) later. The viewer sees the boss, the door or the tree, then hears "boss", "door", "tree". The eye gets ahead of the ear, which feels like "I got it" instead of "they told me".

**What the other 58% of shots do.** They show the *result or feeling* of the line rather than the noun: a reaction face, the action, or the setting. The picture is never random, but it is literal only about 2 shots in 5.

Most-shown spoken words: boss, road, door, loop, house, tree, sheriff, captain, street, guard, rails, shovel, ticket, desk, car. These are nearly all **concrete nouns: people, places and objects**. Abstract words (fixation, instinct, law) are never "shown" literally.

## 2. Shot grammar: what size follows what

Sizes were grouped as wide (wide + establishing), medium, close-up and insert.

| From \ To | wide | medium | close-up | insert |
|---|---|---|---|---|
| **wide** | 50 (×1.1) | 49 (×1.0) | 7 (×0.7) | 11 (×0.9) |
| **medium** | 46 (×1.0) | 49 (×1.1) | 7 (×0.7) | 10 (×0.8) |
| **close-up** | 7 (×0.7) | 11 (×1.1) | 3 (×1.4) | 4 (×1.5) |
| **insert** | 12 (×1.0) | 6 (×0.5) | 7 (×2.8) | 5 (×1.6) |

(×1.0 = as often as chance)

Findings:
- **An insert is followed by a close-up 2.8× more than chance.** The pattern is "object, then face": show the thing, then show the reaction to it.
- **An insert rarely cuts back to a medium shot** (×0.5).
- **Wide and medium shots rarely jump straight to a close-up** (×0.7). Close-ups come out of inserts and other close-ups, as a small "detail cluster" of 2–3 tight shots, then the edit opens back out to wide or medium.
- **Same size, new angle.** 38% of cuts keep the same size, but only **14%** keep both size and angle. When the size stays, the angle changes (high ↔ low flips: 39 of 284 cuts).
- **The subject changes on 63% of cuts.**
- **Size runs are short.** Mean run 1.6 shots, longest 7 (a wide/medium chain during a fast montage).
- **Opening shot:** wide 6, medium 4, close-up 1 of 11. **Last shot:** medium 7, wide 4. No video ends on a close-up or insert; the ending pulls back to show the outcome.
- Angles are spread evenly: high 83, low 80, eye 79, top 23, ground 19. No single "house angle".

## 3. New rules for Milo videos

1. **2 in 5 shots literal.** About 40% of shots should show the exact concrete noun the narrator says in that shot. Use the rest for reaction, action or mood.
2. **Show, then say.** Cut to the object about 0.8 s (≈ 24 frames at 30 fps) *before* the narrator says its name. Never name it first and cut to it after.
3. **Pick concrete nouns to draw.** When writing the script, mark 1 noun per sentence (a person, place or object) to put on screen. Abstract words get a reaction shot, not a literal image.
4. **Object → face.** After every insert, cut to a close-up reaction.
5. **Do not jump wide → close-up.** Go wide/medium → insert → close-up, or wide → medium → close-up.
6. **Same size? Change the angle.** If two shots in a row are the same size, flip high ↔ low or change the subject.
7. **Open wide, end medium or wide.** Never end on an insert.

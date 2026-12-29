# Pass 14: thumbnails and titles of all 35 story Shorts (hits and flops)

- This is the first comparison that includes flops: 35 story Shorts, from 0.2M to 36.7M views.
- Thumbnails were downloaded from YouTube's public image server in vertical 1080×1920 (`thumbnails_35_by_views.jpg`).
- Data: `thumbs_titles_35.csv`.

## 1. The thumbnails are plain video frames
- **None of the 35 is a custom thumbnail.** Each is a frame from the video, including whatever caption word was on screen ("the", "with", "but", "It's").
- For the 14 hits, I matched each thumbnail to its exact frame. They come from **34–63% of the way in (median 41%)**, the middle of the story, never the hook or the payoff.

## 2. Thumbnail looks show no link to views
| Thumbnail measure | Correlation with views (Spearman, n = 35) |
|---|---|
| Brightness | +0.18 (p = 0.30) |
| Contrast | −0.03 |
| Saturation | −0.18 |
| Colourfulness | +0.03 |
| Detail | −0.01 |

- **No link at all.** This fits how Shorts spread: most views come from the swipe feed, where the video autoplays and the thumbnail is never seen (deep research: "viewed vs swiped away" is the key signal).
- Thumbnails matter only in search, the Shorts shelf and the channel page. They are a small lever, but a free one: choosing a frame with a clear character and a meaningful caption word costs nothing.

## 3. Title wording vs views (35 titles)
| Title feature | Titles | Median views with / without | Correlation (all 35) | Correlation (55–67 s, before Nov 16, n = 20) |
|---|---|---|---|---|
| "The X That/Who…" | 5 | **14.7M / 7.2M** | +0.28 (p = 0.10) | +0.38 (p = 0.10) |
| Starts with "Why" | 8 | 10.1M / 7.4M | +0.13 | +0.19 |
| Starts with "How" | 4 | 7.0M / 9.8M | −0.14 | −0.28 |
| Ends with "?" | 2 | 5.7M / 9.8M | −0.09 | −0.38 (p = 0.10) |
| Danger / negative word (hates, feared, warned, breaks, crash, nobody…) | 14 | 9.8M / 7.4M | +0.13 | **+0.42 (p = 0.07)** |
| A real place (Japan, empire, West, space…) | 5 | **16.9M / 7.8M** | +0.14 | — |
| Science/textbook word (science, actually, works, effect) | 4 | **1.1M / 9.8M** | −0.23 | +0.34 (n tiny, sign flips) |
| "You/your" | 4 | 9.3M / 8.1M | +0.04 | −0.12 |
| A number | 0 | — | — | — |

**What holds up**
- Every title feature points the same way as the 32,488 Upworthy headline tests in the deep research:
  - Hidden "The X That…" forms: up.
  - Negative or danger words: up.
  - Questions: down.
  - Tutorial words: down.
- **But nothing reaches p < 0.05 with 35 videos.** These are consistent hints, not proof.
- The "science" result even flips sign when only same-length videos are compared, so ignore it on its own.
- **Untested lever:** no title has ever used a number, although numbers helped in the Upworthy tests.

## 4. Corrections to pass 12
- "The Strangest Tree of World War I" is **not** a copy of the Instinct tree story (trench soldiers in its thumbnail). It is removed from the repeat list.
- "This Tree Hates You" is **not** an early version of Instinct either (beach scene, likely a poison tree). That hypothesis is dropped.
- That leaves 2 clear premise repeats (lottery, Cart → Samurai). Both lost 52–84%.

## 5. New rules
1. **Pick the thumbnail frame yourself:**
   - The lead character's face large.
   - The key object visible.
   - A meaningful caption word, or none.
   - Take it from the twist (~60%), not a random middle frame.
   It is cheap, though not proven to matter for Shorts.
2. Titles:
   - Keep the "The X That/Who…" hidden-thing form.
   - Add a danger or negative word.
   - Name a real place when you can.
   - Avoid questions and textbook words.
3. **Test one title with a single number** (for example "The 82 Holes That Stopped an Army"). It is the one proven headline lever never tried here.

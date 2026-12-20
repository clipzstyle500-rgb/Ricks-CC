# Pass 6: caption timing, Shorts screen zones, gaps between events, music by beat

New in this pass:
- caption timing to the frame
- caption grouping and animation
- the YouTube Shorts on-screen buttons and text zones
- time between visual events ("dull spots")
- music level per story beat

Image: `caption_frame_by_frame.png` (the first 40 frames of Instinct, caption band only).
Script: `scripts/capsync.py`.

## 1. Caption timing (every frame of all 11 videos)
Caption changes were detected by the caption-band text mask (white text with a black outline) changing between frames. Each change was matched to the nearest Whisper word start.

| Measure | Value |
|---|---|
| Caption changes | 1,831 for 2,342 words, so **1.27 words per caption** (1.17 to 1.38 per video) |
| Time a caption is on screen | **100%** of every video, never empty |
| Caption appears relative to the spoken word | **20 ms early** (median). Middle 50%: 67 ms early to 20 ms late |
| Within ±1 frame (33 ms) | 40% |
| Within ±3 frames (100 ms) | **77%** |
| Early vs late (more than 1 frame) | 41% early, 19% late |

Whisper's own timing error is about ±50 ms, so this is as close to perfect sync as can be measured. The small early bias (about half a frame) is deliberate good practice: the eye reads the word just before the ear hears it.

### How captions look and move (frame by frame, see image)
- **Hard swap, with no animation:** no pop, bounce, scale or fade. The text is full size on its first frame, in 71% of measured events by width, and by eye in the strip.
- **Grouping:**
  - Short function words are joined to the next word: "If you", "a tree".
  - Content words stand alone: "plant", "beside", "road,".
- Punctuation is kept: commas and full stops show.
- Captions follow the original casing (sentence case), not ALL CAPS.
- Style:
  - bold rounded sans
  - white fill
  - thick black outline plus a soft drop shadow
  - no background box
  - no colour highlighting on key words
- Position is fixed at the same spot for the whole video: centred horizontally, middle of the text about 70% down the frame.

**Takeaway:** the captions are deliberately plain. Movement comes from the camera, so the captions stay still and readable. They change about 3 times a second (1.27 words per caption at 3.7 words/s).

## 2. YouTube Shorts screen zones
On a phone, Shorts covers:
- the **right edge** (like, comment, share, remix buttons): roughly x > 85%, y 45–85%
- the **bottom** (channel name, title, sound): roughly y > 78%
- a small **top bar**

| Check | Result |
|---|---|
| Caption middle | about 70% down, so **above the bottom text block** |
| Caption width | median about 38% of the frame width, centred, so **clear of the right button column** in normal shots |
| Measured heads in the right button column | **1 of 85** |
| Measured heads in the bottom text zone | **1 of 85** |
| Heads in the top bar | 0 |
| Shots whose main subject sits in the bottom third of the 3×3 grid | 11 of 295 (**4%**) |
| Subject in the middle row | 212 (72%) |
| Subject in the top row | 72 (24%) |

Everything important (faces, captions, the key prop) sits in a **safe box from about 10% to 75% down, kept to the centre column**. Nothing is hidden behind the Shorts buttons or title.

Caption width could not be measured cleanly at the very edges: white characters with outlines in the same band fool the mask. The right-edge numbers are therefore only checked for heads and subjects.

## 3. Time between visual events
A visual event here = a transition or the start of a camera move. (Caption changes happen about every 0.3 s on top of this.)

| | Value |
|---|---|
| Events per second | **0.58–1.09** (median ≈0.9) |
| Median gap between events | **0.8 s** |
| 90th percentile gap | 2.4 s |
| Gaps over 3 s | 4.9% |

The longest gap in each video is placed on purpose:

| Video | Longest gap | Where |
|---|---|---|
| Window | 9.9 s @ 27 s | the reveal / explanation shot ("You see, that window isn't part of the hall") |
| Cashiers | 7.7 s @ 36 s | **"So he waits… five minutes, then ten"**: a still, suspenseful hold before the twist |
| Pink Prison | 7.0 s @ 58 s | the explanation and the "exact opposite" payoff |
| Roller Coasters | 6.0 s @ 46 s | the physics explanation |
| Burglar | 4.8 s @ 9 s | the fridge blocking the door (the setup gag) |
| Storm Oil | 4.7 s @ 56 s | the payoff (the wave lifts the ship) |
| Brain | 4.5 s @ 4 s | the method demo |
| Instinct, Railroads, Grave Bell, Job Japan | 3.2–3.6 s | setup or payoff |

**Rule:** something new happens on screen about every 0.8 s. The only long holds (4–10 s) are saved for **explanations and suspense**, when the viewer needs to listen or wait. Even then the camera keeps a slow drift and the captions keep changing, so no frame is truly static.

## 4. Music level by story beat (rough proxy)
Low-end energy (30–120 Hz, mostly music bed and impacts, below the voice) was measured per beat. Values are dB relative to each video's median.

| Beat | Average change |
|---|---|
| Hook | **+1.5 dB** |
| Setup | **−1.4 dB** |
| Story | +0.3 dB |
| Explanation | **−1.0 dB** |
| Payoff | +0.5 dB |

- **The hook hits hardest** (Roller Coasters +7.6, Job Japan +3.0, Instinct and Grave Bell +2.7). The music dips under the setup and the explanation so the voice carries the information, then lifts slightly for the payoff.
- **No consistent music sting at the twist:** the average change is −0.1 dB. 3 videos rise ≥2 dB at the twist (Storm Oil, Job Japan, Pink Prison) and 2 drop (Instinct −6.7: the music cuts out for "So how does this keep happening?"; Brain). The twist is carried by the **words and the picture, not by a music cue**.
- This is a proxy only. There is no clean music stem, and low frequencies also contain impacts and some voice.

## 5. New rules
1. Captions: **1–2 words, hard swap, 20 ms before the word**, never off screen, no animation, no highlight colour.
2. Join short words to the next word ("a tree"). Keep punctuation. Use sentence case.
3. Keep faces, captions and key props **in the centre column, 10–75% down**, away from the Shorts buttons and title area.
4. **A new visual event every ~0.8 s.** Allow long holds (4–10 s) only for explanation or suspense, and keep a slow drift going.
5. **Music loudest in the hook**, ducked under setup and explanation, a small lift at the payoff. No need for a music sting on the twist.

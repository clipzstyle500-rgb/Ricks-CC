# Ricks Clips – most-used camera moves, timing with the voice, smoothness, sound

Data: 291 in-shot camera moves, 165 camera-travel transitions and 284 transitions in total across the 11 Shorts. The narration was transcribed with word-level timestamps (Whisper), and the audio spectrum was analysed around every transition.

---

## 1. Most-used camera moves (ranked)
| # | Move | Count | Where it's used |
|---|---|---|---|
| 1 | **Slow push-in (zoom in)** inside a shot | 107 (+93 combined with a pan = **200 of 291 in-shot moves, 69%**) | Almost every shot, aimed at a face or the key object |
| 2 | **Push-in travel** (camera flies into the next shot) | 65 | Moving from a wide view into a detail or a new place |
| 3 | **Whip pan** into the next shot | 64 (left 20, up 18, right 14, down 12) | Moving sideways to the next character or thing; whips up and down go from sky to ground or floor to face |
| 4 | Slow pull-out + pan | 39 | Revealing more of the scene, e.g. the consequence or the crowd |
| 5 | **Pull-out travel** | 36 | Big reveals: the empty road, the whole town, the loop of track |
| 6 | Plain pan (side or up/down) | 25 | Following a character or scanning a set |
| 7 | Slow plain zoom-out | 20 | End-of-beat reveal |
| 8 | Gentle drift | 11 | Holding shots, like the narrator talking |

**Why push-in wins:** a slow push-in feels like "lean in, this matters." It builds attention without distracting, it keeps the subject growing, and it hides how simple the set is. Pull-outs are kept for reveals, so they hit harder because they're rarer.

## 2. Why the moves sit at those points: matching with the narration
The narration is dense: **3.7 words per second**, with only 2% of word gaps longer than 0.3 s. So almost any moment is near a word onset. The useful test is whether transitions land on **sentence starts**, compared with random moments:

| Transition | Lands within 0.35 s of a **sentence** start | Within 0.35 s of a **clause** start (after . , ; ?) |
|---|---|---|
| Hard cut | **53%** | 67% |
| Dissolve | **48%** | 72% |
| Camera travel | 22% | 38% |
| *Random moment (baseline)* | *19%* | *39%* |

- **Cuts and dissolves are timed to the script.** They land on new sentences about **2.5× more often than chance**, on words like "But", "So", "Eventually", "They", "He". Overall **56% of sentences start on a new shot**.
- **Camera travels run mid-sentence.** Their timing is no closer to sentence starts than random. They keep the picture moving *while the sentence keeps going*, so one long line becomes 2–3 shots. Within a shot, the push-in aims at the thing being said (section 4 of the angles report: wallet on "his wallet", bell on "bell"). I tested whether travels specifically land on motion words ("into", "down", "behind"): they don't, at 21% vs 20% random.
- **How tight the timing is:** when a transition lands next to a word, the median offset from that word's start is **0.00 s**, and half of all transitions fall within ±0.07 s (about 2 frames). The edit is cut to the voice track at frame accuracy.
- **Why match it this way:** a new sentence brings a new picture (a new idea gets a new shot). Inside a sentence, the camera keeps moving so the eye never sits still. The viewer's ear and eye get "something new" at the same moment, which feels satisfying and keeps them watching.

## 3. Why the camera is so smooth, with no tracking errors
Measured: shake is **~0.3 px** at 720p, the speed of a move varies by only ~30%, and every shot eases in and out (see the angles report).

The reasons are inferred from the look of the footage, not measured:
1. **It's a virtual camera in a 3D scene, not a real one.** Sets and characters appear to be rendered 3D (toon-shaded). The camera is animated with keyframes along smooth curves, so there's no hand shake, no wobble from a gimbal and no motion-tracking drift.
2. **Focus can't miss.** The renderer knows exactly where every object is. The camera is aimed at the subject (a "look-at" target, or keyframes placed on it), so the subject stays exactly where it was placed, usually the centre (69% of push-in targets are in the centre third).
3. **Easing curves** (slow start, slow end) are standard in animation software, which is why moves start and stop gently instead of jerking.
4. **Fast moves are hidden with motion blur and dissolves.** During ~0.5 s travels the frame blurs, so even a very fast move reads as smooth.
5. **Nothing is tracked after the fact.** Real footage has to be stabilised or tracked in post, which adds errors. Here the camera path *is* the source, so there is nothing to correct.

## 4. Sound effects: used or not?
| Layer | Result |
|---|---|
| **Voice-over** | Starts at 0.00 s and runs to the last ~0.3 s in every video. It is the loudest layer and almost never pauses. |
| **Music bed** | **Yes, always.** Between words the audio never drops to silence (0% silent frames). The background sits about **8–15 dB under the voice** and is tonal (low spectral flatness), so it is music rather than noise. |
| **Whoosh / hit on transitions** | **Not used much, or kept very quiet.** At camera travels, high-frequency "whoosh" bursts show up 13% of the time vs 11% at random moments, and low "hit" bursts 28% vs 24%. That is basically chance. |
| **Scene ambience / effects** | **Sometimes.** For example, the storm-and-waves section of *Storm Oil* (54–64 s) has a rising broadband noise under the voice. Effects follow the *story* (storm, crash) rather than the *edit*. |

Caveat: a quiet whoosh mixed well under a loud voice can be hard to detect, so "not used" really means "not used loudly or consistently." See `audio_spectrograms.png` (cyan = travel, green = dissolve, red = cut).

**Why they likely skip transition whooshes:**
- The voice is talking almost all the time (3.7 words/s). A whoosh every ~2 s would fight the narration and make the words harder to follow.
- The camera moves are smooth eased flights, not hard smash-cuts, so they don't *need* a sound to sell them.
- The music bed provides the energy. Sound effects are saved for story moments, so they mean something when they appear.

**If you add sound effects, a suggestion:**
- Add a soft whoosh (−18 to −24 dB under the voice) only on **whip pans** and **big pull-out reveals** (about 5–8 per video, not on all 15+ travels).
- Add hits or impacts on the **punchline cut** and on story actions such as a crash, slam or bell.
- Duck the music by about 3–6 dB under the voice, and never put an effect on top of a key word.

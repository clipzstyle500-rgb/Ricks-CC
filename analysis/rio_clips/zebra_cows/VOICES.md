# Zebra cows voices (test 2026-12-29, waiting for the user's pick)
Narrator: Rio Narrator G38BsNAqHBFI2rWWNSEl, eleven_v4, prompt tag "[playful, dry storytelling]". Take `voice/check/zebra_narrator_raw.mp3`: 146 Hz median (pyin), approved Wi-Fi test voice A = 149 Hz with the same measure. Tempo x1.12, no pitch change.
Rejected takes: no tag = 203-233 Hz (too high); "[calm, dry, low voice]" = 102-110 Hz (too deep, flat).

| Lady | Voice | File |
|---|---|---|
| 1 spoiled | Jen Frankie a5zfmqTslZJBP0jutmVY | `voice/check/zebra_lady1_spoiled.mp3` |
| 2 posh | Blondie si0svtk05vPEuvwAW93c | `voice/check/zebra_lady2_posh.mp3` |
| 3 sassy | Kathie o9B86nZP8mMLaT5FBEzP | `voice/check/zebra_lady3_sassy.mp3` |

Built with `scripts/zebra_voice_test.py`. The quiet second "Nice zebras" is recorded but not in the test clips.

Faster version (user: "Ok but can you increase little speed", 2026-12-29): narrator tempo x1.24, lady x1.10, files `voice/check/zebra_fast_lady*.mp3`. Lady not picked yet.

Correction: the 146 Hz above came from one unstable pyin setting (the voice jumps between two pitch areas). With frame length 1024: chosen take 170 Hz, after tempo x1.24 170 Hz, approved full Wi-Fi narrator 169 Hz, Wi-Fi test A 148 Hz. So it matches the full Wi-Fi narrator, not test A. Always check pitch with frame length 1024.

**Picked (user: "1ok", 2026-12-29):** lady 1 spoiled (Jen Frankie), fast version. Full voice: `voice/zebra_cows_dialogue.mp3` (63.6 s) + `voice/zebra_cows_dialogue_words.json`, built by `scripts/zebra_dialogue.py`. Lady lines at 8.27-10.68, 29.45-30.75, 61.31-63.31 s. Waiting for the user's OK, then shot plan.

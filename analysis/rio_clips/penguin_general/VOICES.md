# Penguin general voices (test 2026-12-30, Commander 3 picked)
Narrator: Rio Narrator G38BsNAqHBFI2rWWNSEl, eleven_v4, tag "[playful, dry storytelling]", tempo x1.24, no pitch change. Raw take `voice/check/penguin_narrator_raw.mp3`.
Pitch (pyin median, frame length 1024): this take 153 Hz (other two takes 150 and 147); first 25 s of the zebra raw voice 184 Hz. So this test is a little deeper than the zebra voice. For the full voice, choose a take closer to the zebra one.

| Commander | Voice | Test file | Raw take |
|---|---|---|---|
| 1 tough sergeant | Admiral Action GLSWsaquVBsIPLPPRi2s | `voice/check/penguin_commander1_tough_sergeant.mp3` | `voice/characters/commander1.mp3` |
| 2 posh British | Timothy Pemberton Smythe qkG6pQFWpZTnYnoQZGFs | `voice/check/penguin_commander2_posh_british.mp3` | `voice/characters/commander2.mp3` |
| 3 theatre, big | Charlie V1ThYH2bR7pWHIpXpKPj | `voice/check/penguin_commander3_theatre_big.mp3` | `voice/characters/commander3.mp3` |

Commander tempo x1.10, 1 dB over the narrator. Each raw take has three "Promoted!": proud, louder, almost crying (used in this order in the script). The test uses the first and the last.
Checked: all words heard right by speech-to-text; loudness -16 LUFS, peak -1.6 dB (the final video mix goes to -14).
Built with `scripts/penguin_voice_test.py`.

**Picked (user: "3", 2026-12-30):** Commander 3, theatre voice (Charlie).
Full voice: `voice/penguin_general_dialogue.mp3` (59.6 s) + `voice/penguin_general_dialogue_words.json`, built by `scripts/penguin_dialogue.py` from `voice/penguin_general_raw.mp3`.
Narrator take 3 of 3 chosen: 167 Hz raw median (others 160, 160; zebra full raw 177). Commander at 4.65-5.51, 26.12-27.18, 52.12-53.07 s.
Checked: all script words heard, longest gap 0.37 s, -16.5 LUFS, peak -1.7 dB. User: "Ok start shot plan" (2026-12-30) = full voice and speed approved.

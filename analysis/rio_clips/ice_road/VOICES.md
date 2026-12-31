# Ice road voices (policeman 3 picked, 2026-12-31)
Narrator: Rio Narrator G38BsNAqHBFI2rWWNSEl, eleven_v4, "[playful, dry storytelling]", tempo x1.24, no pitch change. Raw take 159 Hz (other take 138: too deep).
Policeman (tempo x1.10): 1 tough = George GLSWsaquVBsIPLPPRi2s | 2 raspy funny = Ozzy VjgsT5aF5XmdS15rVG4F | 3 country boy = Erby E7uAgeSKSsOacGzAHhex
Tests: `voice/check/ice_police*.mp3`, built by `scripts/ice_voice_test.py`. All words heard right by speech-to-text.

**Picked (user: "3", 2026-12-31):** policeman 3, country boy (Erby). Take `voice/characters/ice_police3.mp3`.
Full voice: `voice/ice_road_dialogue.mp3` (49.6 s) + `voice/ice_road_dialogue_words.json`, built by `scripts/ice_dialogue.py` from `voice/ice_road_raw.mp3`.
Narrator take 3 of 3: 151 Hz raw median (others 143, 141; test take 159). It gets a little deeper from the middle on. Policeman at 4.24-6.15 and 39.98-41.59 s.
Checked: every script word heard, -16.4 LUFS, peak -1.5 dB. Approved by the user ("Ok", 2026-12-31).

## UK version (v2 script) - replaces the voice above
- Narrator take 1 of 3 (`voice/ice_uk_raw.mp3`, middle pitch 171 Hz; the others were 165 and 163). Policeman = the approved "3".
- Full voice: `voice/ice_uk_dialogue.mp3`, 45.8 s. Policeman speaks at 20.7-22.6 s and 40.6-42.2 s. Waiting for the user to hear it in the hook test.
- Models in the hook scene (CC Attribution, credit in the description): "Triumph Spitfire MKIII" by Yakpower, "tailors_scissors" by ap-school, "Snowy Pine Tree" by keatura.
- Models in the under-ice scene (CC Attribution): "Spotted Harbor Seal" by c4rn4g3, "School of Herring" by radiator, "Cup and Saucer" by stealth86. Rock and sand photos: Poly Haven (CC0). Water: own (`blender/water_real.py`). Look picture: `pictures/look_shot11.png`, made by `blender/ice_under.py`.

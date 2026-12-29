# Milo test clip (10 s), built by `scripts/milo_test_clip.py`

Checked with the same reverse-video skill used on the 14 hits (`teardowns/milo-test/work/summary.md`, not committed):

| Measure | Milo clip | Hits (median of 14) | Match |
|---|---|---|---|
| Shot length | 2.0 s | ~2.3 s by hand (skill: 3.2 s, it misses travels) | yes |
| Camera | moving 100% (push in 39%, pull out 61%) | always moving ("handheld push/pull") | partly: ours is smooth, theirs also has a small constant drift |
| Push rate | 3.5 %/s | 4.4 %/s | yes |
| Brightness / saturation | 0.48 / 0.40 | 0.44 / 0.41 | yes |
| Music bed | 100% of the time | 100% | yes |
| Voice | none | 223 wpm, talking 99% | **missing** (needs TTS credits, ask first) |
| Loudness | -19.4 LUFS (preview, no voice) | -14 LUFS with the voice | set the bed 20 dB under the voice once it is added |
| Captions | off | 1 word, y 70.5% | off by the user's rule |

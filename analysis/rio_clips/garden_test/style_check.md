# Style check: garden_test.mp4  (9.2 s, 4 shots)

| Section / number | Ours | Ricks median | Ricks OK range | Result |
|---|---|---|---|---|
| 01 L (lightness) | 57.24 | 46.7 | 40–63 | PASS |
| 01 Saturation | 38.01 | 46.2 | 35–58 | PASS |
| 01 Warmth (b) | 9.09 | 2.6 | -4–12 | PASS |
| 01 Colourfulness | 28.92 | 33.0 | 24–40 | PASS |
| 02 Char outline % head | nan | 3.57 | 2.8–4.2 | hint only (0 faces) - exact: tool/outline_check.py |
| 02 Set lines px @1080 | 4.39 | 4.0 | 2.0–6.0 | PASS |
| 03 Contrast (L spread) | 21.08 | 19.1 | 15–23 | PASS |
| 03 Clipped % (L>97) | 0.95 | 1.25 | 0–3.0 | PASS |
| 03 Deep shadow % (L<8) | 1.56 | 3.4 | 0.1–10 | PASS |
| 03 Split tone (hi b - lo b) | 5.99 | 10.2 | 3–30 | PASS |
| 04 Moving % | 83.64 | 82.2 | 70–97 | PASS |
| 04 Push in % | 51.64 | 54.2 | 36–77 | PASS |
| 04 Pull out % | 25.09 | 21.9 | 8–34 | PASS |
| 04 Pan only % | 6.91 | 3.3 | 0–8 | PASS |
| 05 Shots per minute | 26.18 | 28.2 | 20–39 | skip (test clip) |
| 05 Median shot s | 2.23 | 1.79 | 1.3–2.8 | skip (test clip) |
| 05 % shots >= 5 s | 0.00 | 3.4 | 0–15.4 | skip (test clip) |

**13 PASS, 0 FAIL**

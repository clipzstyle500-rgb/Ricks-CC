---
name: ricks-shorts-analysis
description: Analyse or score animated story YouTube Shorts (Ricks Clips style) - edit, camera, captions, voice, characters, script - against the 14-video 10M+ baseline. Use when the user uploads Shorts and asks for analysis, "more analysis", a comparison with Ricks Clips, or a check of their own video before posting.
---

# Ricks Clips Shorts analysis

## Fast path: score a video
```
python analysis/tool/ricks_scorecard.py VIDEO.mp4 --title "Video title" --out analysis/scorecards
```
- This runs in about 2 minutes per video on CPU.
- It writes a markdown table: each metric, the hits' range (p10–p90), and OK/CHECK with a fix hint.
- To rebuild the baseline: `--build-baseline` followed by the 14 hit videos. This writes `analysis/tool/baseline.json`.

## Deep analysis method (what worked)
1. **Find shots with windowed change**, not frame-to-frame:
   - Compare frame i−6 with frame i+6.
   - Mask the caption band (y 60–80%), otherwise every caption swap looks like a cut.
   - Classify each transition: travel (camera moving across it), cut (one-frame spike), dissolve (gradual), fade (near black/white).
2. **Measure camera motion** with LK optical flow + `estimateAffinePartial2D` (RANSAC). Only trust frames with inliers above 0.45.
3. **Speech**: faster-whisper `small.en` with word timestamps. Load the audio with librosa at 16 kHz and pass the array (no file path).
4. **Loudness**: ffmpeg `ebur128`.
5. **Captions**: in the band y 860–945 at 720p, take white text (>225) next to a dark outline (<50). A caption change is when more than 50% of mask pixels flip.
6. **Characters and shot sizes**: label by eye from contact sheets (mid-frame of every shot). Numbers that need judgement get labelled by eye, and the labels are saved to a txt/csv.

## Accuracy rules (learned the hard way)
- **Check every automatic method against your own eyes.**
  - Pass 9: the shot detector was checked against PySceneDetect, and every disagreement was looked at frame by frame.
  - Result: our detector is about 97–100% precise and finds about 94–96% of shots.
  - PySceneDetect misses most dissolves and slow travels. It also falsely fires on push-ins, paint swirls, explosions and in-shot action. **Don't use it alone on this style.**
- **Match files by ID prefix, never by sorted position.** The uploads folder grows, and sorted indexes shift.
- Don't claim a cause from 14 hits. Shared patterns ≠ proof. Say "hits do X", not "X makes hits".
- **Correct yourself publicly** when a later measurement disagrees. Examples so far:
  - "Lead wears the complementary colour" was wrong (median hue gap 39°).
  - "Travels land on motion words" was rejected.
  - "Whoosh on every travel" was rejected.
- Before saving JSON, cast numpy floats to `float`, or `json.dump` fails.
- vidIQ tools cost credits: quote the total and wait for a yes.

## Where things are
- Reports: `analysis/deep_dive_pass*.md`, `analysis/10M_FORMULA.md`, `analysis/character_*.md`.
- Shot list: `analysis/full_shot_list.csv`.
- Channel data: `analysis/channel_compare/`.
- Scripts: `analysis/scripts/`.
- Scorecard tool: `analysis/tool/`.

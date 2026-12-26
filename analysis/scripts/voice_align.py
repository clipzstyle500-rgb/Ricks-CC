"""Fit a new take of the narration onto the old take's sentence timings (keeps every cut in sync).
Each sentence chunk is time-stretched with ffmpeg atempo (keeps pitch: user rule, never pitch-shift the voice).
usage: python voice_align.py NEW.mp3 OLD_words.json OUT.mp3"""
import sys, json, re, difflib, subprocess, os, tempfile
import numpy as np, librosa, soundfile as sf
from faster_whisper import WhisperModel
new, oldj, out = sys.argv[1:4]
SR = 44100
y, _ = librosa.load(new, sr=SR)
m = WhisperModel('small.en', compute_type='int8')
segs, _ = m.transcribe(librosa.resample(y, orig_sr=SR, target_sr=16000), word_timestamps=True)
nw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
ow = json.load(open(oldj))
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
sm = difflib.SequenceMatcher(a=[norm(w[0]) for w in ow], b=[norm(w[0]) for w in nw], autojunk=False)
pairs = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): pairs[a + k] = b + k
anch = [(0.0, 0.0)]
for i in range(1, len(ow)):
    if re.search(r'[.?!:,]$', ow[i - 1][0]) and i in pairs and (i - 1) in pairs:
        o = ow[i][1]; n_ = nw[pairs[i]][1]
        if o > anch[-1][0] + 0.4 and n_ > anch[-1][1] + 0.3: anch.append((o, n_))
total_old = ow[-1][2] + 0.15; anch.append((total_old, len(y) / SR))
print(len(ow), 'old words', len(nw), 'new words', len(pairs), 'matched', len(anch) - 2, 'anchors')
def squeeze(seg, keep=0.10):
    # pauses longer than `keep` are cut down to it (the Ricks-pace recipe: pauses cut, no pitch change)
    hop = 441; e = np.sqrt(np.convolve(seg ** 2, np.ones(hop) / hop, 'same'))[::hop]; quiet = e < max(1e-3, 0.03 * e.max())
    keepn = int(keep * SR / hop); out = []; run = 0
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run <= keepn: out.append(seg[i * hop:(i + 1) * hop])
    return np.concatenate(out) if out else seg
td = tempfile.mkdtemp(); parts = []
for k in range(len(anch) - 1):
    (o0, n0), (o1, n1) = anch[k], anch[k + 1]
    seg = squeeze(y[int(n0 * SR):int(n1 * SR)]); r = (len(seg) / SR) / max(o1 - o0, 0.05)
    p = os.path.join(td, f'{k}.wav'); q = os.path.join(td, f'{k}s.wav'); sf.write(p, seg, SR)
    f = []; rr = max(r, 1.0)                                                   # never slow speech down: a short line gets a pause after it instead
    while rr > 2.0: f.append('atempo=2.0'); rr /= 2
    while rr < 0.5: f.append('atempo=0.5'); rr /= 0.5
    f.append(f'atempo={rr:.5f}')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-af', ','.join(f), q], check=True)
    z, _ = sf.read(q); want = int(round((o1 - o0) * SR)); z = np.pad(z, (0, max(0, want - len(z))))[:want]
    parts.append(z); print(f'{o0:6.2f} ratio {r:.3f}')
outw = np.concatenate(parts); w = out + '.wav'; sf.write(w, outw, SR)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(SR), '-b:a', '192k', out], check=True); os.remove(w)

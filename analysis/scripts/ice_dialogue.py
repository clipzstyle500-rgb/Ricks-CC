"""Full voice of the ice road video: one narrator take (tempo x1.24 and cuts only) + policeman 3 (tempo x1.10), with word times.
usage: python ice_dialogue.py RAW_WORDS.json   ([[word,start,end],...] of voice/ice_road_raw.mp3)"""
import sys, os, re, json, subprocess, tempfile, numpy as np, soundfile as sf
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rio_clips/voice/'); SR = 44100; T = 1.24; TC = 1.10; D = tempfile.mkdtemp()
def load(f, t): subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', V + f, '-af', f'atempo={t}', '-ar', str(SR), '-ac', '1', D + '/a.wav'], check=True); return sf.read(D + '/a.wav')[0]
N = load('ice_road_raw.mp3', T); Y = load('characters/ice_police3.mp3', TC); W = [(w, a / T, b / T) for w, a, b in json.load(open(sys.argv[1]))]
def valley(y, a, b): h = int(.005 * SR); e = [np.sqrt((y[i:i + 4 * h] ** 2).mean()) for i in range(int(a * SR), int(b * SR), h)]; return a + (int(np.argmin(e)) * h + 2 * h) / SR
def trim(y, a, b): i = np.where(np.abs(y[int(a * SR):int(b * SR)]) > .012)[0]; return max(a, a + i[0] / SR - .03), min(b, a + i[-1] / SR + .06)
def cut(y, a, b): y = y[int(a * SR):int(b * SR)].copy(); f = 300; y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y
rms = lambda y: np.sqrt((y[np.abs(y) > .02] ** 2).mean()); c_ = lambda s: re.sub(r'\W', '', s.lower())
def after(a, b): i = next(i for i in range(len(W) - 1) if c_(W[i][0]) == a and c_(W[i + 1][0]) == b); return valley(N, W[i][2] - .08, W[i + 1][1] + .12)
c = [0, after('lake', 'because'), after('radar', 'twentysix'), len(N) / SR]; q = valley(Y, 1.8 / TC, 2.52 / TC); L = [cut(Y, *trim(Y, 0, q)), cut(Y, *trim(Y, q, len(Y) / SR))]; L = [x * rms(N) * 1.12 / rms(x) for x in L]
out, words, t = [], [], 0.
def add(y): global t; out.append(y); t += len(y) / SR
for i in range(3):
    a, b = trim(N, c[i], c[i + 1]); words += [dict(w=w, s=round(max(0, p - a) + t, 2), e=round(min(r, b) - a + t, 2), who='narrator') for w, p, r in W if c[i] <= (p + r) / 2 < c[i + 1]]; add(cut(N, a, b))
    if i < 2:
        add(np.zeros(int(.05 * SR))); words.append(dict(w=('Slowly! Slowly!', 'Do you know how fast you were going?')[i], s=round(t, 2), e=round(t + len(L[i]) / SR, 2), who='policeman')); print('policeman %.2f-%.2f' % (t, t + len(L[i]) / SR)); add(L[i]); add(np.zeros(int((.12, .22)[i] * SR)))
add(np.zeros(int(.15 * SR))); z = np.concatenate(out); sf.write(D + '/z.wav', z * min(1, .95 / np.abs(z).max()), SR)
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', D + '/z.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(SR), '-b:a', '192k', V + 'ice_road_dialogue.mp3'], check=True)
json.dump(words, open(V + 'ice_road_dialogue_words.json', 'w')); print('total %.2f' % t, 'cuts', [round(x, 2) for x in c])

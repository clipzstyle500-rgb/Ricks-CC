"""Voice test of the ice road script: one narrator take (cut + tempo only, no pitch change) with 3 policeman voices.
usage: python ice_voice_test.py FOLDER (n1/n2.mp3 narrator, p1-p3.mp3 policeman)"""
import sys, os, subprocess, numpy as np, soundfile as sf, librosa
D = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rio_clips/voice/check/'); SR = 44100; T, TC = 1.24, 1.10
def load(f, t): subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{D}/{f}.mp3', '-af', f'atempo={t}', '-ar', str(SR), '-ac', '1', D + '/tmp_f.wav'], check=True); return sf.read(D + '/tmp_f.wav')[0]
def pitch(f): y, s = librosa.load(f'{D}/{f}.mp3', sr=16000); p = librosa.pyin(y, fmin=70, fmax=350, sr=s, frame_length=1024)[0]; return float(np.nanmedian(p))
def quiet(y, a, b): k = 441; r = [(np.abs(y[i:i + k]).mean(), i) for i in range(int(a * SR), int(b * SR), k)]; return min(r)[1] / SR      # stillest 10 ms between two times
rms = lambda y: np.sqrt((y[np.abs(y) > .02] ** 2).mean()); g = lambda s: np.zeros(int(s * SR))
def cut(y, a, b):
    y = y[int(a * SR):int(b * SR)]; i = np.where(np.abs(y) > .012)[0]; y = y[max(0, i[0] - 1300):i[-1] + 2600].copy(); f = 300; y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y
P = {f: pitch(f) for f in ('n1', 'n2')}; best = min(P, key=lambda f: abs(P[f] - 172)); print(P, '->', best)
Q = {'n1': ((5.0, 5.62), (20.0, 20.6)), 'n2': ((4.85, 5.4), (20.2, 20.85))}[best]; N = load(best, T); c = [quiet(N, a / T, b / T) for a, b in Q]; n = [cut(N, *q) for q in ((0, c[0]), (c[0], c[1]), (c[1], len(N) / SR))]
for k, f, m in (('1_tough', 'p1', (1.9, 2.62)), ('2_raspy_funny', 'p2', (1.7, 2.46)), ('3_country_boy', 'p3', (1.8, 2.52))):
    y = load(f, TC); q = quiet(y, m[0] / TC, m[1] / TC); v = [cut(y, 0, q), cut(y, q, len(y) / SR)]; v = [x * rms(N) * 1.12 / rms(x) for x in v]
    z = np.concatenate([n[0], g(.05), v[0], g(.12), n[1], g(.12), v[1], g(.22), n[2], g(.2)]); w = f'{D}/z{k}.wav'; sf.write(w, z * min(1, .95 / np.abs(z).max()), SR)
    o = O + f'ice_police{k}.mp3'; subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', w, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', str(SR), '-b:a', '192k', o], check=True); print(k, round(len(z) / SR, 1), 's')

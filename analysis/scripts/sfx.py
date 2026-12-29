import json, numpy as np, librosa, collections
res = json.load(open('results.json'))
rng = np.random.default_rng(2)
SR = 32000; HOP = 320  # 10 ms
out = {}
allz = collections.defaultdict(list)
for r in res:
    y, _ = librosa.load(f"au_{r['name']}.wav", sr=SR)
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=HOP)) ** 2
    fr = librosa.fft_frequencies(sr=SR, n_fft=1024)
    band = lambda lo, hi: 10 * np.log10(S[(fr >= lo) & (fr < hi)].sum(0) + 1e-10)
    hf = band(5000, 14000); lo = band(20, 150); sp = band(300, 3400)
    flat = librosa.feature.spectral_flatness(S=np.sqrt(S))[0]
    onset = librosa.onset.onset_strength(S=librosa.power_to_db(S), sr=SR, hop_length=HOP)
    words = json.load(open(f"words_{r['name']}.json"))
    def z(sig, t, w=(-0.35, 0.25)):
        i = int(t * 100); a, b = max(0, i + int(w[0]*100)), i + int(w[1]*100)
        ctx = sig[max(0, i-300):i+300]
        return (sig[a:b].max() - np.median(ctx)) / (np.std(ctx) + 1e-6)
    per = collections.defaultdict(list)
    for tr in r['transitions']:
        per[tr['kind']].append((z(hf, tr['t']), z(onset, tr['t']), z(lo, tr['t'])))
    for t in rng.uniform(1, r['dur'] - 1, 200):
        per['random'].append((z(hf, t), z(onset, t), z(lo, t)))
    for k, v in per.items(): allz[k] += v
    # sound before first / after last word, and low-band floor during speech
    first, last = words[0]['s'], words[-1]['e']
    pre = sp[:int(first*100)]; post = sp[int(last*100)+5:]
    out[r['name']] = dict(first_word=first, tail=round(r['dur']-last, 2),
        pre_db=float(np.mean(pre)) if len(pre) else None, post_db=float(np.mean(post)) if len(post) > 5 else None,
        speech_db=float(np.median(sp)), hf_db=float(np.median(hf)), low_db=float(np.median(lo)))
for k, v in allz.items():
    v = np.array(v); print(f"{k:14s} n={len(v):4d} HF-burst z>2: {100*np.mean(v[:,0]>2):4.0f}%  onset z>2: {100*np.mean(v[:,1]>2):4.0f}%  bass-hit z>2: {100*np.mean(v[:,2]>2):4.0f}%   median HFz {np.median(v[:,0]):.2f}")
for k, v in out.items(): print(k[9:40], {a: (round(b, 1) if isinstance(b, float) else b) for a, b in v.items()})

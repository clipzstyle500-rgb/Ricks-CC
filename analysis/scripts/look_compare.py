#!/usr/bin/env python3
"""How clean / clear / consistent the hits look vs our stills (pass 32).
Per frame: sharpness, edge density, noise, clarity (local contrast), black + white level, saturation.
Per hit video: how much brightness / tint move from shot to shot (consistency), and face brightness spread.
    python look_compare.py IMG [IMG ...]"""
import sys, glob, os
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ricks_tone as rt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def look(bgr):
    im = cv2.resize(bgr, (540, 960), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    keep = np.ones_like(g, bool); keep[int(0.6 * 960):int(0.8 * 960)] = False                  # caption band hidden
    lap = cv2.Laplacian(g, cv2.CV_32F)
    hp = g - cv2.GaussianBlur(g, (0, 0), 1.0); flat = (np.abs(cv2.Sobel(cv2.GaussianBlur(g, (0, 0), 2), cv2.CV_32F, 1, 1)) < 1.5) & keep
    edges = cv2.Canny(im, 60, 160) > 0
    clar = np.abs(g - cv2.GaussianBlur(g, (0, 0), 8))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    L = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) / 2.55
    return dict(sharp=lap[keep].var(), edges=edges[keep].mean() * 100, noise=hp[flat].std() if flat.sum() > 500 else np.nan,
                clarity=clar[keep].mean(), black=np.percentile(L[keep], 1), white=np.percentile(L[keep], 99), sat=hsv[..., 1][keep].mean() / 2.55)


def ricks_frames():
    rows = []
    for v, fn in rt.FILES.items():
        f = glob.glob(rt.U + '*' + fn + '*')[0]; c = cv2.VideoCapture(f); n = int(c.get(7))
        for k in np.linspace(30, n - 30, 14).astype(int):
            c.set(1, k); ok, fr = c.read()
            if ok: rows.append(dict(video=v, **look(fr), **{k_: v_ for k_, v_ in rt.lab_stats(fr).items() if k_ in ('L', 'a', 'b')}))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    R = ricks_frames(); R.to_csv(os.path.join(ROOT, 'look_ricks_frames.csv'), index=False)
    cols = ['sharp', 'edges', 'noise', 'clarity', 'black', 'white', 'sat']
    O = pd.DataFrame([dict(name=os.path.basename(f)[:20], **look(cv2.imread(f))) for f in sys.argv[1:]])
    print('%-22s' % 'measure' + '%-16s' % 'Ricks p25-p75' + ''.join('%-9s' % n[:8] for n in O.name))
    for c in cols:
        lo, hi = R[c].quantile(0.25), R[c].quantile(0.75)
        print('%-22s' % c + '%-16s' % ('%.1f-%.1f' % (lo, hi)) + ''.join('%-9s' % ('%.1f%s' % (v, '' if lo <= v <= hi else ('+' if v > hi else '-'))) for v in O[c]))
    cons = R.groupby('video').agg(L_spread=('L', 'std'), a_spread=('a', 'std'), b_spread=('b', 'std'))
    print('\nShot-to-shot spread inside one hit video (median of 14 videos): brightness %.1f, tint a %.1f, tint b %.1f' % tuple(cons.median()))
    S = pd.read_csv(os.path.join(ROOT, 'shot_light_camera.csv'))
    fc = [c for c in S.columns if 'face' in c.lower() and 'l' in c.lower()][:1]
    if fc: print('Face brightness across all hit shots: median %.1f, spread (std) %.1f  vs scene brightness spread %.1f' % (S[fc[0]].median(), S[fc[0]].std(), R.L.std()))

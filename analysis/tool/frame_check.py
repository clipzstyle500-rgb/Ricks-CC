#!/usr/bin/env python3
"""Check one scene image (PNG/JPG) or a video frame against the Ricks Clips look.

    python frame_check.py scene.png
    python frame_check.py video.mp4 --t 0
    python frame_check.py --calibrate ../per_shot_from_frames.csv hit1.mp4 hit2.mp4 ...   # rebuild targets

Targets = p10-p90 of the middle frame of every shot in the 14 hits (pass 16).
"""
import os, re, sys, json, argparse
import cv2, numpy as np

H = os.path.dirname(os.path.abspath(__file__))


def measure(im):
    im = cv2.resize(im, (720, 1280)).astype(np.float32)
    lab = cv2.cvtColor(im / 255, cv2.COLOR_BGR2LAB)
    L, B = lab[..., 0], lab[..., 2]
    m = np.ones(L.shape, bool); m[860:945] = False          # skip caption band
    hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    gm = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    px = cv2.resize(im, (90, 160)).reshape(-1, 3)
    _, lb, _ = cv2.kmeans(px, 3, None, (3, 10, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    yy, xx = np.mgrid[0:1280, 0:720]; r = np.hypot((xx - 360) / 360, (yy - 640) / 640)
    sh, hi = m & (L < 25), m & (L > 75)
    flat = (gm < 8) & m
    return [
        ('Brightness L (mean)', float(L[m].mean())),
        ('Contrast (L std)', float(L[m].std())),
        ('Saturation %', float(hsv[..., 1][m].mean() / 2.55)),
        ('Main colour share', float(np.bincount(lb.ravel()).max() / len(lb))),
        ('Black level (L p1)', float(np.percentile(L[m], 1))),
        ('Clipped white %', float(100 * np.mean(g[m] > 250))),
        ('Smooth-gradient pixels', float(np.mean((gm[m] >= 2) & (gm[m] < 30)))),
        ('Hard-edge pixels', float(np.mean(gm[m] >= 120))),
        ('Highlight warmth (b of L>75)', float(B[hi].mean()) if hi.sum() > 500 else np.nan),
        ('Shadow warmth (b of L<25)', float(B[sh].mean()) if sh.sum() > 500 else np.nan),
        ('Vignette (corner - centre L)', float(L[r > 1.2].mean() - L[r < 0.3].mean())),
        ('Grain (noise std, flat areas)', float(np.std((g - cv2.medianBlur(g.astype(np.uint8), 3))[flat])) if flat.sum() > 1000 else np.nan),
    ]


def load(src, t=0.0):
    if src.lower().endswith(('.mp4', '.mov', '.mkv')):
        c = cv2.VideoCapture(src); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); return c.read()[1]
    return cv2.imread(src)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src', nargs='+'); ap.add_argument('--t', type=float, default=0)
    ap.add_argument('--calibrate', action='store_true'); a = ap.parse_args()
    if a.calibrate:
        import pandas as pd
        S = pd.read_csv(a.src[0]); vals = []
        norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
        for v in a.src[1:]:
            key = norm(os.path.basename(v)[9:])
            name = next((n for n in S.video.unique() if norm(n)[:6] in key), None)
            if name is None: continue
            for _, sh in S[S.video == name].iterrows():
                im = load(v, sh.start_s + sh.dur_s / 2)
                if im is not None: vals.append([x[1] for x in measure(im)])
        V = np.array(vals, float); names = [x[0] for x in measure(load(a.src[1], 1))]
        T = {n: [round(float(np.nanpercentile(V[:, i], 10)), 2), round(float(np.nanpercentile(V[:, i], 90)), 2)] for i, n in enumerate(names)}
        json.dump(dict(n_frames=len(V), targets=T), open(os.path.join(H, 'frame_targets.json'), 'w'), indent=1)
        print('calibrated on', len(V), 'shot frames'); sys.exit()
    T = json.load(open(os.path.join(H, 'frame_targets.json')))['targets']
    ok = 0; rows = measure(load(a.src[0], a.t))
    print(f'{"Check":34s} {"Value":>8s}   Hits p10 to p90')
    for n, v in rows:
        lo, hi = T[n]; good = (not np.isnan(v)) and lo <= v <= hi; ok += good
        print(f'{n:34s} {v:8.2f}   {lo:.2f} to {hi:.2f}  {"OK" if good else "CHECK"}')
    print(f'\n{ok}/{len(rows)} inside the p10-p90 range of all shots in the 14 hits (single frames vary; use as a guide).')

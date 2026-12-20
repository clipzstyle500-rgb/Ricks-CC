#!/usr/bin/env python3
"""Compare scene images with the hits: where is a scene too empty, too flat, too dark?

Baseline = middle frame of 70 shots (5 per video, 14 hits). For each image (720x1280):
  sat        mean HSV saturation (0-255)
  edges_top/mid/bot   Canny edge share in the top / middle / bottom third (detail density)
  empty      share of 40x40 blocks with almost no detail (std < 3 and no edges) = blank areas
  colours    number of distinct colours after quantising to 16 levels/channel, in a 90x160 copy
  corner_dark  centre L minus corner L (vignette strength)
  L          mean brightness (Lab L)
    python scene_compare.py OUT.csv img1.png img2.png ...
"""
import os, sys, glob, subprocess, json
import numpy as np, cv2, pandas as pd

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
KEY = {'Storm Oil': '12f3ec2f', 'Pink Prison': '2787ed52', 'Grave Bell': '3d7c5dfc', 'Roller Coasters': '87b20a34',
       'Cashiers': '8c047806', 'Burglar': 'af379a47', 'Job Japan': 'e38d13df', 'Instinct': '089c80d1', 'Brain': 'bd1966d2',
       'Window': '215bc651', 'Railroads': '396e126c', 'Cart': '95f47065', 'Second Draw': 'a5e46eac', 'Random Numbers': 'dc1c5a3c'}


def measure(im):
    im = cv2.resize(im, (720, 1280))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); e = cv2.Canny(g, 60, 140) > 0
    m = np.ones(g.shape, bool); m[860:945] = False                      # skip the caption band of the hits
    third = lambda a, i: a[i * 426:(i + 1) * 426][m[i * 426:(i + 1) * 426]].mean()
    blocks = []
    for y in range(0, 1280 - 40, 40):
        if 860 <= y + 20 <= 945: continue
        for x in range(0, 720, 40):
            b = g[y:y + 40, x:x + 40]; blocks.append(b.std() < 3 and e[y:y + 40, x:x + 40].mean() < 0.002)
    small = cv2.resize(im, (90, 160), interpolation=cv2.INTER_AREA) // 16
    L = lab[..., 0].astype(np.float32) * 100 / 255
    cen = L[480:800, 200:520].mean(); cor = np.mean([L[:160, :120].mean(), L[:160, -120:].mean(), L[-160:, :120].mean(), L[-160:, -120:].mean()])
    return dict(sat=hsv[..., 1][m].mean(), edges_top=third(e, 0), edges_mid=third(e, 1), edges_bot=third(e, 2),
                empty=float(np.mean(blocks)), colours=len({tuple(p) for p in small.reshape(-1, 3)}), corner_dark=cen - cor, L=L[m].mean())


def baseline():
    p = os.path.join(A, 'scene_compare_baseline.csv')
    if os.path.exists(p): return pd.read_csv(p)
    s = pd.read_csv(os.path.join(A, 'per_shot_from_frames.csv')); rows = []
    for v, g in s.groupby('video'):
        f = glob.glob(U + KEY[v] + '*.mp4')[0]
        for _, r in g[g.dur_s > 0.8].sample(5, random_state=1).iterrows():
            t = r.start_s + r.dur_s / 2
            out = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
            im = cv2.imdecode(np.frombuffer(out, np.uint8), 1)
            rows.append(dict(video=v, shot=r.shot, t=t, **measure(im)))
    b = pd.DataFrame(rows); b.to_csv(p, index=False); return b


if __name__ == '__main__':
    out = sys.argv[1]; b = baseline(); rows = []
    for f in sys.argv[2:]:
        rows.append(dict(image=os.path.basename(f), **measure(cv2.imread(f))))
    d = pd.DataFrame(rows); cols = [c for c in d.columns if c != 'image']
    lo, med, hi = b[cols].quantile(.1), b[cols].median(), b[cols].quantile(.9)
    d.loc[len(d)] = dict(image='HITS p10', **lo); d.loc[len(d)] = dict(image='HITS median', **med); d.loc[len(d)] = dict(image='HITS p90', **hi)
    d.round(3).to_csv(out, index=False); print(d.round(3).to_string())

#!/usr/bin/env python3
"""Scene colour vs the 14 hits (pass 29): brightness, saturation, how few colour families, colour cast.
    python colour_compare.py IMG [IMG ...]"""
import sys, glob, cv2, numpy as np
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'


def stats(img):
    img = cv2.resize(img, (270, 480))[:400]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(float); lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(float)
    s = hsv[:, 1] > 60; h = np.histogram(hsv[s, 0], 18, (0, 180))[0] + 1e-9; p = h / h.sum()
    return [lab[:, 0].mean() / 2.55, hsv[:, 1].mean() / 2.55, np.sort(p)[-3:].sum() * 100, -(p * np.log2(p)).sum(), np.hypot(lab[:, 1].mean() - 128, lab[:, 2].mean() - 128)]


R = []
for f in glob.glob(U + '*.mp4'):
    c = cv2.VideoCapture(f); n = int(c.get(7))
    for k in np.linspace(30, n - 30, 12).astype(int):
        c.set(1, k); ok, fr = c.read()
        if ok: R.append(stats(fr))
R = np.array(R)
names = ['brightness L', 'saturation %', 'top-3 hues %', 'hue spread bits', 'colour cast']
print('%-22s %-18s' % ('', 'Ricks p25-p75') + ''.join('%-9s' % f.split('/')[-1][:8] for f in sys.argv[1:]))
O = [stats(cv2.imread(f)) for f in sys.argv[1:]]
for i, n in enumerate(names):
    lo, hi = np.percentile(R[:, i], 25), np.percentile(R[:, i], 75)
    print('%-22s %5.1f-%-12.1f' % (n, lo, hi) + ''.join('%-9s' % ('%.1f%s' % (o[i], '' if lo <= o[i] <= hi else '*')) for o in O))

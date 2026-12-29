"""Crop every detected head's character, scaled so head width = 100 px, with a grid every 0.25 head width.
Lets body proportions be read off in head units (by eye), then measured."""
import pandas as pd, cv2, numpy as np, glob, re, os, sys
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
out = sys.argv[1]
D = pd.read_csv('character_head_measurements.csv')
norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
files = {norm(os.path.basename(f)[9:]): f for f in glob.glob(U + '*.mp4')}
tiles = []
for i, r in D.iterrows():
    f = next(v for k, v in files.items() if k.startswith(norm(r.video)[:12]))
    c = cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_MSEC, r.time_s * 1000); ok, im = c.read()
    h, w = im.shape[:2]; cx, cy, hw = r.centre_x_pct / 100 * w, r.centre_y_pct / 100 * h, r.head_width_pct_of_frame / 100 * w
    s = 100 / hw; im2 = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    X, Y = int(cx * s), int(cy * s); pad = 500
    big = cv2.copyMakeBorder(im2, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(40, 40, 40))
    t = big[Y + pad - 100:Y + pad + 300, X + pad - 150:X + pad + 150].copy()   # 1 head above centre .. 3 heads below
    for k in range(0, 17):   # grid every 0.25 head, label in head units below centre
        y = k * 25; col = (0, 255, 255) if k % 4 == 0 else (0, 140, 255)
        cv2.line(t, (0, y), (300 if k % 4 == 0 else 12, y), col, 1)
        if k % 4 == 0: cv2.putText(t, f'{(y-100)/100:+.0f}', (2, y - 2), 0, 0.35, col, 1)
    for x in range(0, 301, 25): cv2.line(t, (x, 0), (x, 6), (0, 255, 255), 1)
    cv2.circle(t, (150, 100), 50, (255, 0, 255), 1)
    cv2.putText(t, str(i), (250, 395), 0, 0.6, (255, 255, 255), 2)
    tiles.append(t)
for p in range(0, len(tiles), 15):
    g = tiles[p:p + 15]; g += [np.zeros_like(tiles[0])] * (15 - len(g))
    sheet = np.vstack([np.hstack(g[r * 5:(r + 1) * 5]) for r in range(3)])
    cv2.imwrite(f'{out}/body_{p:02d}.jpg', sheet)
print(len(tiles))

"""Ricks-style 3-4 frame cross-dissolves (at 30 fps; 2 frames here at 15 fps) on time/place jumps and whips.
The rest of the cuts stay camera travels / cuts.   python dissolve_oil.py IN_DIR OUT_DIR"""
import os, sys, csv, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 15
DISSOLVE = {4, 9, 13, 17, 20, 22, 23, 24, 28, 32}       # shots that start with a dissolve (~30 % of cuts, as the hits)
rows = list(csv.DictReader(open(os.path.join(HERE, 'shot_list_v3.csv'))))
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
fs = sorted(f for f in os.listdir(src) if f.endswith('.png'))
for f in fs: shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
for r in rows:
    n = int(r['shot'])
    if n not in DISSOLVE: continue
    b = round(float(r['start_s']) * FPS)
    A = np.asarray(Image.open(os.path.join(src, '%04d.png' % (b - 1))), np.float32)
    B = np.asarray(Image.open(os.path.join(src, '%04d.png' % b)), np.float32)
    for k, w in ((b - 1, 1 / 3), (b, 2 / 3)):
        Image.fromarray((A * (1 - w) + B * w).clip(0, 255).astype(np.uint8)).save(os.path.join(dst, '%04d.png' % k))
print('dissolves', len(DISSOLVE))

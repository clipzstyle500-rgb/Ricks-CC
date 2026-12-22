"""Ricks-style 3-4 frame cross-dissolves (at 30 fps; 2 frames here at 15 fps) on time/place jumps and whips.
The rest of the cuts stay camera travels / cuts.   python dissolve_oil.py IN_DIR OUT_DIR"""
import os, sys, csv, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 15
sys.path.insert(0, os.path.join(HERE, '..', '..', 'blender'))
# USER_RULES: no hard cuts, no blur. Shots on the same set join with a rendered 3D camera travel (oil_video.TF);
# every change of set gets a 2-frame (4 at 30 fps) clean cross-dissolve.
SETS = {}
import re
for m in re.finditer(r"^\s+(\d+):\s+\('([0-9a-z_]+)'", open(os.path.join(HERE, '..', '..', 'blender', 'oil_video.py')).read().split('SPEC = {')[1].split('\n}')[0], re.M):
    SETS[int(m.group(1))] = m.group(2)
DISSOLVE = {n for n in SETS if n > 1 and SETS.get(n - 1) != SETS[n]}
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
# frame 0 lightning flash a little softer (hits: frame 0 within ~19 L of the rest)
f0 = os.path.join(dst, '0000.png'); a = np.asarray(Image.open(f0), np.float32) * 0.85
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(f0)
print('dissolves', len(DISSOLVE))

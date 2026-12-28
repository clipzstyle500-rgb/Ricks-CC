"""Exact character outline check, straight from the drawer (no video guessing).
Ricks target: outline = 3.6 % of head width (STYLE.md 02, hits 2.8-4.2).
Usage: python analysis/tool/outline_check.py <character_id> [more ids]   (or 'all')"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library'))
import numpy as np, math, ricks_draw as RD, ricks_rig as RR, ricks_specs as RS
from PIL import Image
SS = RD.SS
def line_px(im):
    """Outline width at the widest row of the head (there the outline is vertical, so the horizontal run = the true width).
    Called on the character with hair, hat, mask and glasses removed: the outline width depends only on head size."""
    bg = Image.new('RGB', im.size, (200, 170, 130)); bg.paste(im, (0, 0), im); L = np.array(bg.convert('L')).astype(int)
    best = None
    for y in range(L.shape[0]):
        w = np.where(L[y] > 215)[0]
        if len(w) < 40: continue
        x0 = w.min(); l = 0
        while L[y, x0 - 1 - l] < 128: l += 1
        if 0 < l < 40 and (best is None or w.max() - x0 > best[0]): best = (w.max() - x0, l)
    return best[1] if best else None
BARE = dict(hair=None, hat=None, eye_mask=False, balaclava=False, sunglasses=False)
NO_FACE = {'burglar_night'}          # masked on purpose: no white face edge to measure
ids = [k for k in RS.S if isinstance(RS.S[k], dict)] if sys.argv[1:] == ['all'] else sys.argv[1:]
bad = 0
for sid in ids:
    sp = dict(RS.S[sid], **BARE); k = sp.get('head_k', 1.0)
    for name, im, D in (('rig', RR.draw_rig(sp, 0, RR.idle(0), 'deadpan', (720, 1200)), 0.42 * 720 * 0.62 * k),
                        ('draw', RD.draw(sp, 'front', 'deadpan', (600, 1000)), 0.42 * 600 * k)):
        l = line_px(im)
        if l is None:
            ok_ = sid in NO_FACE; bad += not ok_; print(f'{sid:16s} {name:4s} face covered (mask)  {"OK" if ok_ else "FAIL"}'); continue
        pct = 100 * l / (D + 2 * l); ok = 2.8 <= pct <= 4.2; bad += not ok
        print(f'{sid:16s} {name:4s} head {D + 2 * l:6.1f}px line {l}px = {pct:.2f}%  {"PASS" if ok else "FAIL"}')
print('ALL PASS' if not bad else f'{bad} FAIL')

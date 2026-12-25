"""Exact character outline check, straight from the drawer (no video guessing).
Ricks target: outline = 3.6 % of head width (STYLE.md 02, hits 2.8-4.2).
Usage: python analysis/tool/outline_check.py <character_id> [more ids]   (or 'all')"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library'))
import numpy as np, ricks_draw as RD, ricks_rig as RR, ricks_specs as RS
from PIL import Image
SS = RD.SS
def line_px(im):
    """Outline at the left edge of the face, measured only on the LOWER half of the face (no hair, hat or brim touch it there).
    Median over those rows. Returns None for a covered face (mask, helmet)."""
    bg = Image.new('RGB', im.size, (200, 170, 130)); bg.paste(im, (0, 0), im); L = np.array(bg.convert('L')).astype(int)
    rows = [y for y in range(L.shape[0]) if (L[y] > 215).sum() > 40]
    if not rows: return None
    wid = {y: np.where(L[y] > 215)[0] for y in rows}; ymax = max(rows, key=lambda y: wid[y].max() - wid[y].min())
    ls = []
    hw = wid[ymax].max() - wid[ymax].min()
    for y in range(ymax, ymax + int(0.12 * hw)):            # close to the widest row: no hair above, no arm near the chin
        if y not in wid: continue
        x0 = wid[y].min(); l = 0
        while L[y, x0 - 1 - l] < 128: l += 1
        if 0 < l < 40: ls.append(l)
    return int(round(np.median(ls))) if ls else None
NO_FACE = {'burglar_night'}          # masked on purpose: no white face edge to measure
ids = [k for k in RS.S if isinstance(RS.S[k], dict)] if sys.argv[1:] == ['all'] else sys.argv[1:]
bad = 0
for sid in ids:
    sp = dict(RS.S[sid], sunglasses=False); k = sp.get('head_k', 1.0)
    for name, im, D in (('rig', RR.draw_rig(sp, 0, RR.idle(0), 'deadpan', (720, 1200)), 0.42 * 720 * 0.62 * k),
                        ('draw', RD.draw(sp, 'front', 'deadpan', (600, 1000)), 0.42 * 600 * k)):
        l = line_px(im)
        if l is None:
            ok_ = sid in NO_FACE; bad += not ok_; print(f'{sid:16s} {name:4s} face covered (mask)  {"OK" if ok_ else "FAIL"}'); continue
        pct = 100 * l / (D + 2 * l); ok = 2.8 <= pct <= 4.2; bad += not ok
        print(f'{sid:16s} {name:4s} head {D + 2 * l:6.1f}px line {l}px = {pct:.2f}%  {"PASS" if ok else "FAIL"}')
print('ALL PASS' if not bad else f'{bad} FAIL')

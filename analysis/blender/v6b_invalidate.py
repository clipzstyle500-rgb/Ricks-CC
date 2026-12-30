"""Delete rendered frames touched by the v6b camera change (Ricks travels 18+18 frames, no shake), so a resumed render redoes them.
    python v6b_invalidate.py A B        -> deletes affected frames A <= f < B in the anim folder"""
import os, sys, csv
A, B = int(sys.argv[1]), int(sys.argv[2])
FR = '/tmp/claude-0/s/543218172822/scratchpad/anim'; FPS = 30; TF = 18
SETS = {'14': 'bolt', '20': 'dusk', '29': 'london'}; SHAKE = {'1', '13', '14', '15', '25', '32'}
rows = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rio_clips/bridge_scene/shot_list_v3.csv'))))
sh = [(r['fn'], int(round(float(r['start_s']) * FPS)), int(round(float(r['end_s']) * FPS)), r['transition_out']) for r in rows]
bad = set()
for j in range(len(sh) - 1):
    if sh[j][3] == 'move' and SETS.get(sh[j][0], 'day') == SETS.get(sh[j + 1][0], 'day'): bad |= set(range(sh[j + 1][1] - TF, sh[j + 1][1] + TF))
for fn, a, b, _ in sh:
    if fn in SHAKE: bad |= set(range(a, b))
n = 0
for f in sorted(bad):
    if A <= f < B:
        for ext in ('png', 'json'):
            p = os.path.join(FR, f'{f:04d}.{ext}')
            if os.path.exists(p): os.remove(p); n += ext == 'png'
print('deleted', n, 'frames; affected in range:', sum(A <= f < B for f in bad))

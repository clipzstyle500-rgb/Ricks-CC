#!/usr/bin/env python3
"""Mark verified frame ranges (ok) in face_tracking_frames.csv and write face_tracking_summary.csv.
Ranges were checked by eye on the strips (pass 19); stats use the smoothed head path (pass 20)."""
import os, numpy as np, pandas as pd
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GOOD = {('Cashiers', 25): (4, 36), ('Cashiers', 3): (36, 48), ('Cashiers', 4): (0, 48), ('Cashiers', 7): (0, 48), ('Instinct', 19): (0, 36),
        ('Pink Prison', 6): (0, 36), ('Pink Prison', 25): (40, 215), ('Roller Coasters', 3): (4, 44), ('Storm Oil', 1): (0, 24),
        ('Storm Oil', 6): (0, 32), ('Burglar', 8): (8, 20)}
D = pd.read_csv(os.path.join(A, 'face_tracking_frames.csv'))
D['ok'] = [GOOD.get((v, s), (1, 0))[0] <= f <= GOOD.get((v, s), (1, 0))[1] for v, s, f in zip(D.video, D.shot, D.frame)]
D.to_csv(os.path.join(A, 'face_tracking_frames.csv'), index=False)
res = []
for (v, s), g in D[D.ok].groupby(['video', 'shot']):
    g = g.sort_values('frame'); sec = len(g) / 30; ma = g.mouth_area.values; op = ma > 0.4
    jump = np.abs(np.diff(g.raw_head_y.values - g.head_y.values)) > 0.015 if 'raw_head_y' in g else np.zeros(len(g) - 1, bool)
    ch = (np.abs(np.diff(ma)) > 0.6) & op[1:]
    holds, c = [], 1
    for a, b in zip(ma[:-1], ma[1:]):
        if abs(b - a) <= 0.6: c += 1
        else: holds.append(c); c = 1
    holds.append(c)
    ea = g.eye_area.values; bl, c = [], 0
    for x in ea < 0.45 * np.median(ea):
        if x: c += 1
        elif c: bl.append(c); c = 0
    sl = g.feat_x.values
    res.append(dict(clip=f'{v} {s}', sec=round(sec, 1), mouth_open_pct=round(op.mean() * 100), mouth_changes_per_s=round(ch.sum() / sec, 1),
                    mouth_hold_fr=float(np.median(holds)), detector_jumps=int(jump.sum()), eye_dips=len(bl),
                    feat_slide=round(np.nanpercentile(sl, 95) - np.nanpercentile(sl, 5), 2),
                    scale_pct=round(np.ptp(g.head_r) / g.head_r.mean() * 100)))
R = pd.DataFrame(res); R.to_csv(os.path.join(A, 'face_tracking_summary.csv'), index=False); print(R.to_string(index=False))
T = R[R.mouth_open_pct > 30]
print('\ntalking shots', len(T), 'median changes/s', T.mouth_changes_per_s.median(), 'median hold', T.mouth_hold_fr.median())

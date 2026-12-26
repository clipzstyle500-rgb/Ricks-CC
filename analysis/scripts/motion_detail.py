"""Per-move smoothness + where the camera points (zoom focus point)."""
import json, numpy as np
from scipy.ndimage import median_filter, uniform_filter1d

W, H = 180, 320
SCALE720 = 720 / W
res = json.load(open('results.json'))
out = []
for r in res:
    D = json.load(open(f"sig_{r['name']}.json")); R = D['rows']; fps = D['fps']
    f = lambda k, d=0.0: np.array([x.get(k, d) for x in R])
    tx, ty, sc, inl = f('tx'), f('ty'), f('scale', 1.0), f('inl')
    moves = []
    for m in r['moves']:
        a, b = int(m['t0'] * fps), int(m['t1'] * fps)
        if b - a < 10: continue
        x, y, s = tx[a:b], ty[a:b], sc[a:b]
        # robust per-frame speeds
        xs, ys, ss = median_filter(x, 5), median_filter(y, 5), median_filter(s, 5)
        pan = np.hypot(xs, ys) * SCALE720           # px/frame at 720p
        zoom = (ss - 1) * 100                        # % per frame
        spd = np.hypot(pan / 10, np.abs(zoom) / 0.4)  # combined, normalised
        sm = uniform_filter1d(spd, 9)
        n = len(spd); e = max(2, n // 5)
        mid = sm[e:n - e].mean() if n - 2 * e > 0 else sm.mean()
        ease_in = sm[:e].mean() / mid if mid > 0 else 1
        ease_out = sm[-e:].mean() / mid if mid > 0 else 1
        cv = sm[e:n - e].std() / mid if mid > 0 else 0
        # jitter: raw frame-to-frame wobble vs smoothed path (px at 720p)
        jit = float(np.median(np.hypot(x - uniform_filter1d(x, 9), y - uniform_filter1d(y, 9))) * SCALE720)
        # zoom focus point (fixed point of the similarity transform)
        fx = fy = None
        sm_s = np.median(s)
        if abs(sm_s - 1) > 0.0015:
            u = np.median(x) / (1 - sm_s); v = np.median(y) / (1 - sm_s)
            fx = float(np.clip((W / 2 + u) / W, -0.5, 1.5)); fy = float(np.clip((H / 2 + v) / H, -0.5, 1.5))
        total_zoom = float((np.prod(s) - 1) * 100)
        total_pan = float(np.hypot(x.sum(), y.sum()) * SCALE720)
        moves.append(dict(t0=m['t0'], t1=m['t1'], type=m['type'], dur=round((b - a) / fps, 2),
                          pan_px_per_s=round(float(np.median(pan)) * fps, 1),
                          zoom_pct_per_s=round(float(np.median(zoom)) * fps, 2),
                          total_zoom_pct=round(total_zoom, 1), total_pan_px=round(total_pan, 0),
                          ease_in=round(float(ease_in), 2), ease_out=round(float(ease_out), 2),
                          speed_cv=round(float(cv), 2), jitter_px=round(jit, 2),
                          focus=None if fx is None else [round(fx, 2), round(fy, 2)]))
    # camera-travel transitions: peak speed
    trav = []
    for t in r['transitions']:
        if t['kind'] != 'camera_travel': continue
        p = int(t['t'] * fps); a, b = max(1, p - 12), min(len(R), p + 13)
        ok = inl[a:b] > 0.12
        pk_pan = float(np.max(np.hypot(tx[a:b], ty[a:b])[ok]) * SCALE720) if ok.any() else 0
        pk_zoom = float(np.max(np.abs(sc[a:b][ok] - 1)) * 100) if ok.any() else 0
        zdir = float(np.median(sc[a:b][ok]) - 1) if ok.any() else 0
        dx, dy = float(np.sum(tx[a:b][ok])), float(np.sum(ty[a:b][ok]))
        if pk_zoom > 2 and abs(zdir) > 0.004 and pk_pan < 40:
            kind = 'push-in' if zdir > 0 else 'pull-out'
        else:
            kind = 'whip ' + (('left' if dx > 0 else 'right') if abs(dx) > abs(dy) else ('up' if dy > 0 else 'down'))
        trav.append(dict(t=t['t'], kind=kind, frames=t['frames'], peak_pan_px_per_frame=round(pk_pan), peak_zoom_pct_per_frame=round(pk_zoom, 1)))
    out.append(dict(name=r['name'], moves=moves, travels=trav))
json.dump(out, open('motion_detail.json', 'w'), indent=1)

allm = [m for o in out for m in o['moves']]; allt = [t for o in out for t in o['travels']]
A = lambda k: np.array([m[k] for m in allm], float)
print('moves', len(allm))
for k in ['dur', 'pan_px_per_s', 'zoom_pct_per_s', 'total_zoom_pct', 'total_pan_px', 'ease_in', 'ease_out', 'speed_cv', 'jitter_px']:
    v = A(k); print(f'{k:16s} median {np.median(v):7.2f}  p25 {np.percentile(v,25):7.2f}  p75 {np.percentile(v,75):7.2f}')
ei, eo = A('ease_in'), A('ease_out')
print('eased both ends (<0.75):', round(100 * ((ei < .75) & (eo < .75)).mean()), '%  ease-in only', round(100*((ei<.75)&(eo>=.75)).mean()), '% ease-out only', round(100*((ei>=.75)&(eo<.75)).mean()), '% linear', round(100*((ei>=.75)&(eo>=.75)).mean()), '%')
F = np.array([m['focus'] for m in allm if m['focus']])
inside = F[(F[:, 0] > 0) & (F[:, 0] < 1) & (F[:, 1] > 0) & (F[:, 1] < 1)]
print('zoom moves with focus', len(F), 'focus inside frame', len(inside))
print('focus x: left third', round(100*(inside[:,0]<1/3).mean()), 'centre', round(100*((inside[:,0]>=1/3)&(inside[:,0]<=2/3)).mean()), 'right', round(100*(inside[:,0]>2/3).mean()))
print('focus y: top third', round(100*(inside[:,1]<1/3).mean()), 'middle', round(100*((inside[:,1]>=1/3)&(inside[:,1]<=2/3)).mean()), 'bottom', round(100*(inside[:,1]>2/3).mean()))
print('focus median', np.median(inside, 0))
import collections
print(collections.Counter(t['kind'] for t in allt))
print('travel frames median', np.median([t['frames'] for t in allt]), 'peak pan median', np.median([t['peak_pan_px_per_frame'] for t in allt]), 'peak zoom', np.median([t['peak_zoom_pct_per_frame'] for t in allt]))

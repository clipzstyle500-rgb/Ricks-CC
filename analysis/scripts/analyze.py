import sys, json, glob, cv2, numpy as np
from scipy.ndimage import median_filter

K = 6
def analyze(name):
    z = np.load(f'th_{name}.npz'); g = z['g'].astype(np.float32); h = z['h']
    D = json.load(open(f'sig_{name}.json')); R = D['rows']; fps = D['fps']
    N = len(g); dur = N / fps
    m = np.ones(g.shape[1:], bool); m[int(160*.6):int(160*.8)] = False
    Sk = np.zeros(N); Hk = np.zeros(N)
    for i in range(K, N - K):
        Sk[i] = np.abs(g[i-K] - g[i+K])[m].mean()
        Hk[i] = cv2.compareHist(h[i-K], h[i+K], cv2.HISTCMP_BHATTACHARYYA)
    f = lambda key, d=0.0: np.array([r.get(key, d) for r in R])
    d1, comp, luma, inl = f('diff'), f('comp'), f('luma'), f('inl')
    tx, ty, sc = f('tx'), f('ty'), f('scale', 1.0)
    mv = np.hypot(tx, ty)

    # --- transitions: peaks of windowed change
    cand = np.where((Sk > 30) & (Hk > 0.30))[0]
    peaks = []
    for i in cand:
        lo, hi = max(0, i - 12), min(N, i + 13)
        if Sk[i] == Sk[lo:hi].max() and (not peaks or i - peaks[-1] > 12):
            peaks.append(i)
    trans = []
    for p in peaks:
        lo, hi = max(1, p - K - 2), min(N, p + K + 3)
        w = comp[lo:hi]; wd = d1[lo:hi]
        top = np.sort(wd)[::-1]
        wl, wh = max(1, p - 12), min(N, p + 13)
        fast = (((mv[wl:wh] > 2.5) | (np.abs(sc[wl:wh] - 1) > 0.02)) & (inl[wl:wh] > 0.12)).sum()
        # length of gradual change: frames with elevated diff
        base = np.median(d1[max(1, p-45):min(N, p+45)])
        thr = base + 0.3 * (wd.max() - base)
        a = b = p
        while a > 1 and d1[a-1] > thr: a -= 1
        while b < N-1 and d1[b+1] > thr: b += 1
        if d1[p] <= thr:
            q = lo + int(np.argmax(wd)); a = b = q
            while a > 1 and d1[a-1] > thr: a -= 1
            while b < N-1 and d1[b+1] > thr: b += 1
        active = b - a + 1
        if fast >= 6:
            kind = 'camera_travel'
        elif (top[0] > 20 and top[1] < 0.4 * top[0]) or active <= 2:
            kind = 'hard_cut'
        elif luma[lo:hi].min() < 18 or luma[lo:hi].max() > 235:
            kind = 'fade_black_white'
        else:
            kind = 'dissolve'
        trans.append(dict(t=round(p / fps, 2), kind=kind, frames=int(active)))

    # --- camera motion inside shots
    mvs = median_filter(mv, 7); scs = median_filter(sc, 7)
    moving = ((mvs > 0.4) | (np.abs(scs - 1) > 0.0015)) & (median_filter(inl, 7) > 0.45)
    intrans = np.zeros(N, bool)
    for p in peaks: intrans[max(0, p - K):p + K + 1] = True
    moving &= ~intrans
    # segments
    segs = []; i = 0
    while i < N:
        if moving[i]:
            j = i
            while j < N and (moving[j] or (j + 6 < N and moving[j:j+6].any())): j += 1
            if j - i >= 10:
                s = np.median(scs[i:j]); x = np.median(tx[i:j]); y = np.median(ty[i:j])
                z_ = abs(s - 1) > 0.0015; pan = np.hypot(x, y) > 0.4
                typ = ('zoom_in' if s > 1 else 'zoom_out') if z_ else ''
                if pan: typ = (typ + '+' if typ else '') + ('pan_' + ('h' if abs(x) > abs(y) else 'v'))
                segs.append(dict(t0=round(i/fps, 2), t1=round(j/fps, 2), type=typ or 'drift'))
            i = j
        else:
            i += 1
    bounds = [0] + [t['t'] for t in trans] + [dur]
    shots = np.diff(bounds)
    return dict(name=name, dur=round(dur, 2), transitions=trans, moves=segs,
                shot_lengths=[round(s, 2) for s in shots],
                moving_pct=round(100 * moving.sum() / N, 1))

if __name__ == '__main__':
    res = [analyze(p[3:-4]) for p in sorted(glob.glob('th_*.npz'))]
    json.dump(res, open('results.json', 'w'), indent=1)
    for r in res:
        k = [t['kind'] for t in r['transitions']]
        print(r['name'][9:45], r['dur'], 'shots', len(r['shot_lengths']), 'avg', round(np.mean(r['shot_lengths']), 2),
              {x: k.count(x) for x in set(k)}, 'moves', len(r['moves']), 'mov%', r['moving_pct'])

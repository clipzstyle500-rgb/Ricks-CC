#!/usr/bin/env python3
"""Compare the zoom in / zoom out timing of our video with the 14 Ricks hits (frame_timeline/*.csv, same measure: LK flow + partial affine).
python zoom_compare.py OUR.mp4"""
import sys, os, glob, csv, numpy as np, cv2
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); cv2.setNumThreads(3)
def ours(p):
    c = cv2.VideoCapture(p); pr = None; out = []
    while True:
        ok, a = c.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(a, (405, 720), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if pr is None: out.append((0, 0)); pr = g; continue
        q = cv2.goodFeaturesToTrack(pr, 500, .01, 7)
        if q is None or len(q) < 12: out.append((0, 0)); pr = g; continue                      # plain black or white picture: nothing to track, no confidence
        n, s, _ = cv2.calcOpticalFlowPyrLK(pr, g, q, None, winSize=(25, 25), maxLevel=4); k = s.ravel() == 1
        if k.sum() < 6: out.append((0, 0)); pr = g; continue
        M, i = cv2.estimateAffinePartial2D(q[k], n[k], ransacReprojThreshold=2.0)
        z = np.hypot(M[0, 0], M[1, 0]) if M is not None else 1; out.append(((z - 1) * 100, float(i.mean()) if M is not None else 0)); pr = g
    return [np.array(out)]
def ricks():
    r = []
    for f in sorted(glob.glob(A + '/frame_timeline/*.csv')):
        d = list(csv.DictReader(open(f))); sh = [x['shot'] for x in d]; z = np.array([(float(x['zoom_pct'] or 0), float(x['track_conf'] or 0)) for x in d]); b = 0
        for i in range(1, len(d) + 1):
            if i == len(d) or sh[i] != sh[b]: r.append(z[b + 1:i]); b = i
    return r
def moves(segs):
    """one zoom move = a run where the smoothed zoom keeps its direction above .12 %/frame"""
    mv = []
    for s in segs:
        if len(s) < 8: continue
        z = np.where(s[:, 1] > .3, s[:, 0], np.nan); i = np.arange(len(z)); ok = ~np.isnan(z)
        if ok.sum() < 6: continue
        z = np.clip(np.interp(i, i[ok], z[ok]), -8, 8); z = np.convolve(np.pad(z, 2, 'edge'), np.ones(5) / 5, 'valid'); g = np.where(z > .12, 1, np.where(z < -.12, -1, 0)); b = 0
        for j in range(1, len(g) + 1):
            if j == len(g) or g[j] != g[b]:
                if g[b] and j - b >= 6: w = z[b:j]; mv.append((g[b], j - b, abs(w).mean(), abs(w).max(), abs((np.prod(1 + w / 100) - 1) * 100), b))
                b = j
    return mv
def show(nm, segs):
    mv = moves(segs); n = sum(map(len, segs))
    for d, t in ((1, 'zoom IN '), (-1, 'zoom OUT')):
        m = np.array([x[1:5] for x in mv if x[0] == d])
        if len(m): q = lambda c, p: np.percentile(m[:, c], p); print('%-6s %s n=%3d share of time %2.0f%% | length s med %.2f (%.2f-%.2f) | speed %%/frame med %.2f (%.2f-%.2f) peak med %.2f p75 %.2f | total %% med %.0f (%.0f-%.0f)' % (nm, t, len(m), 100 * m[:, 0].sum() / n, q(0, 50) / 30, q(0, 25) / 30, q(0, 75) / 30, q(1, 50), q(1, 25), q(1, 75), q(2, 50), q(2, 75), q(3, 50), q(3, 25), q(3, 75)))
    return mv
if __name__ == '__main__':
    show('Ricks', ricks()); o = ours(sys.argv[1]); mv = show('ours', o)
    for d, n, a, p, t, b in mv: print('   ours frame %3d-%3d %s %.2f s  avg %.2f peak %.2f %%/frame  total %.0f %%' % (b, b + n, 'IN ' if d > 0 else 'OUT', n / 30, a, p, t))

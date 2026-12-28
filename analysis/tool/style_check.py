"""STRICT style check: measure a video on all 5 STYLE.md sections and PASS/FAIL each number against the 14 Ricks hits.
01 Colour  02 Line weight  03 Light  04 Camera move  05 Shot length
Usage: python analysis/tool/style_check.py VIDEO.mp4 [--out report.md] [--short]   (--short: skip shot-length targets that need a full video)
Rule (USER_RULES): run on EVERY test and EVERY final video before sending. Any FAIL must be fixed or explained."""
import sys, os, math, argparse
import cv2, numpy as np

# targets = (median, low, high) from STYLE.md (14 hits). Ranges tightened to the hits' common band where STYLE.md says so.
T = {
    '01 L (lightness)':            (46.7, 40, 63),
    '01 Saturation':               (46.2, 35, 58),
    '01 Warmth (b)':               (2.6, -4, 12),
    '01 Colourfulness':            (33.0, 24, 40),
    '02 Char outline % head':      (3.57, 2.8, 4.2),
    '02 Set lines px @1080':       (4.0, 2.0, 6.0),
    '03 Contrast (L spread)':      (19.1, 15, 23),
    '03 Clipped % (L>97)':         (1.25, 0, 3.0),
    '03 Deep shadow % (L<8)':      (3.4, 0.1, 10),
    '03 Split tone (hi b - lo b)': (10.2, 3, 30),
    '04 Moving %':                 (82.2, 70, 100),   # user rule: the camera moves in every frame
    '04 Push in %':                (54.2, 36, 77),
    '04 Pull out %':               (21.9, 8, 34),
    '04 Pan only %':               (3.3, 0, 8),
    '05 Shots per minute':         (28.2, 20, 39),
    '05 Median shot s':            (1.79, 1.3, 2.8),
    '05 % shots >= 5 s':           (3.4, 0, 15.4),
}

def colourful(lab):                     # mean Lab chroma (calibrated: Railroads 32.5 vs STYLE 34.5)
    return 1.15 * float(np.sqrt((lab[..., 1] - 128) ** 2 + (lab[..., 2] - 128) ** 2).mean())   # x1.15: calibrated on Cart + Railroads

DARK = 90
def outline_pct(f):
    """Find white round faces; march outward on 72 rays from the face edge and count dark pixels. Median ray = line width."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); V, S = hsv[..., 2], hsv[..., 1]
    white = ((V > 185) & (S < 70)).astype(np.uint8); dark = V < DARK
    n, lab, st, cen = cv2.connectedComponentsWithStats(white, 8)
    res = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w < 0.08 * f.shape[1] or a < 0.55 * w * h or not 0.7 < h / w < 1.5: continue   # big, round-ish white blob
        cx, cy = cen[i]; R = w / 2; ws = []
        for k in range(72):
            t = 2 * math.pi * k / 72; dx, dy = math.cos(t), math.sin(t)
            if dy < -0.3: continue                       # skip the top (hair / hat touch the ring)
            r = R * 0.5
            while r < R * 1.6:                           # find the face edge on this ray
                px, py = int(cx + dx * r), int(cy + dy * r)
                if not (0 <= px < f.shape[1] and 0 <= py < f.shape[0]) or lab[py, px] != i and not white[py, px]: break
                r += 1
            c = 0
            while c < 0.2 * w:
                px, py = int(cx + dx * (r + c)), int(cy + dy * (r + c))
                if not (0 <= px < f.shape[1] and 0 <= py < f.shape[0]) or not dark[py, px]: break
                c += 1
            if c > 0: ws.append(c)
        if len(ws) > 10: res.append(100 * np.median(ws) / (w + 2 * np.median(ws)))
    return res

def set_lines(f, face_mask=None):
    from skimage.morphology import skeletonize
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); dark = hsv[..., 2] < 55
    dt = cv2.distanceTransform(dark.astype(np.uint8), cv2.DIST_L2, 5); sk = skeletonize(dark) & (dt > 0)
    w = 2 * dt[sk]; w = w[(w >= 2) & (w <= 24)]
    return float(np.median(w)) if len(w) > 200 else None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--out'); ap.add_argument('--short', action='store_true'); A = ap.parse_args()
    cap = cv2.VideoCapture(A.video); fps = cap.get(5) or 30; N = int(cap.get(7))
    M = {k: [] for k in ['L', 'sat', 'warm', 'col', 'con', 'clip', 'deep', 'split', 'ol', 'set']}
    prev = None; hist_prev = None; HS = []; mv = push = pull = pan = 0; fi = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        f = cv2.resize(f, (1080, int(f.shape[0] * 1080 / f.shape[1])))
        g = cv2.cvtColor(cv2.resize(f, (360, int(f.shape[0] / 3))), cv2.COLOR_BGR2GRAY)
        hs = cv2.calcHist([cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2HSV)], [0, 1], None, [30, 16], [0, 180, 0, 256]); cv2.normalize(hs, hs)
        HS.append(hs); cut = hist_prev is not None and cv2.compareHist(hist_prev, hs, cv2.HISTCMP_BHATTACHARYYA) > 0.35
        if prev is not None and not cut:                                   # 04 camera: LK flow + similarity transform
            p0 = cv2.goodFeaturesToTrack(prev, 300, 0.01, 8)
            if p0 is not None and len(p0) > 20:
                p1, stt, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
                good = stt.ravel() == 1
                if good.sum() > 20:
                    Mx, inl = cv2.estimateAffinePartial2D(p0[good], p1[good], method=cv2.RANSAC)
                    if Mx is not None and inl.mean() > 0.3:
                        s = math.hypot(Mx[0, 0], Mx[1, 0]); tx, ty = Mx[0, 2] * 3, Mx[1, 2] * 3
                        zin, zout = s > 1.001, s < 0.999; pn = not zin and not zout and math.hypot(tx, ty) > 5
                        mv += zin or zout or pn; push += zin; pull += zout; pan += pn
        prev, hist_prev = g, hs
        if fi % 3 == 0:                                                    # 01 colour + 03 light (every 3rd frame)
            lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0] * 100 / 255; b = lab[..., 2] - 128
            M['L'].append(L.mean()); M['sat'].append(cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 1].mean() * 100 / 255); M['warm'].append(b.mean())
            M['col'].append(colourful(lab)); M['con'].append(L.std())
            M['clip'].append((L > 97).mean() * 100); M['deep'].append((L < 8).mean() * 100)
            M['split'].append(b[L >= np.percentile(L, 85)].mean() - b[L <= np.percentile(L, 15)].mean())
        if fi % int(fps) == 0:                                             # 02 line weight (1 per second)
            M['ol'] += outline_pct(f); s_ = set_lines(f)
            if s_: M['set'].append(s_)
        fi += 1
    dur = fi / fps; n = len(HS); valid = n
    d = np.array([cv2.compareHist(HS[max(0, i - 6)], HS[min(n - 1, i + 6)], cv2.HISTCMP_BHATTACHARYYA) for i in range(n)])
    cuts = [0]; i = 0
    while i < n:
        if d[i] > 0.2:
            j = i
            while j < n and d[j] > 0.2: j += 1
            c = i + int(np.argmax(d[i:j]))
            if c - cuts[-1] > 12: cuts.append(c)
            i = j
        else: i += 1
    cuts.append(n); sl = np.diff(cuts) / fps
    md = lambda k: float(np.median(M[k])) if M[k] else float('nan')
    V = {'01 L (lightness)': md('L'), '01 Saturation': md('sat'), '01 Warmth (b)': md('warm'), '01 Colourfulness': md('col'),
         '02 Char outline % head': md('ol'), '02 Set lines px @1080': md('set'),
         '03 Contrast (L spread)': md('con'), '03 Clipped % (L>97)': float(np.mean(M['clip'])), '03 Deep shadow % (L<8)': float(np.mean(M['deep'])), '03 Split tone (hi b - lo b)': md('split'),
         '04 Moving %': 100 * mv / max(1, valid), '04 Push in %': 100 * push / max(1, valid), '04 Pull out %': 100 * pull / max(1, valid), '04 Pan only %': 100 * pan / max(1, valid),
         '05 Shots per minute': len(sl) / dur * 60, '05 Median shot s': float(np.median(sl)), '05 % shots >= 5 s': 100 * float((sl >= 5).mean())}
    lines = [f'# Style check: {os.path.basename(A.video)}  ({dur:.1f} s, {len(sl)} shots)', '', '| Section / number | Ours | Ricks median | Ricks OK range | Result |', '|---|---|---|---|---|']
    npass = nfail = 0
    for k, (m, lo, hi) in T.items():
        v = V[k]
        if A.short and k.startswith('05'): r = 'skip (test clip)'
        elif k.startswith('02 Char'): r = f'hint only ({len(M["ol"])} faces) - exact: tool/outline_check.py'
        elif v != v: r = 'n/a'
        else:
            ok_ = lo <= v <= hi; r = 'PASS' if ok_ else 'FAIL'; npass += ok_; nfail += not ok_
        lines.append(f'| {k} | {v:.2f} | {m} | {lo}–{hi} | {r} |')
    lines += ['', f'**{npass} PASS, {nfail} FAIL**']
    txt = '\n'.join(lines); print(txt)
    if A.out: open(A.out, 'w').write(txt + '\n')

if __name__ == '__main__': main()

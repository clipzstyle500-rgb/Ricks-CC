#!/usr/bin/env python3
"""Track a character's head every frame (HoughCircles near the last position) and measure the face inside it.
Per frame, in head units (centre = 0, radius = 1):
  head_x, head_y, head_r      : position and size (bob, sway, scale pops)
  eye_area, eye_h             : dark pixels and height in the eye band (blinks = sudden drop)
  mouth_area, mouth_h         : dark pixels and height in the mouth band (talking = flaps)
  feat_x, feat_y              : centre of all face features (sideways slide = fake 3D head turn; up/down = nod)
  change                      : how much the face crop changed since the last frame (0 = held drawing)
    python face_tracking.py OUTDIR
"""
import os, re, glob, sys
import cv2, numpy as np, pandas as pd

U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..')
norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
FILES = {norm(os.path.basename(f)[9:]): f for f in glob.glob(U + '*.mp4')}
SHOTS = pd.read_csv(os.path.join(A, 'per_shot_from_frames.csv'))
HEADS = pd.read_csv(os.path.join(A, 'character_head_measurements.csv'))
SHORT = {'Storm Oil': 'whysailors', 'Pink Prison': 'thepinkprison', 'Grave Bell': 'whatthegrave', 'Roller Coasters': 'thisshape',
         'Cashiers': 'whycashiers', 'Burglar': 'theburglar', 'Job Japan': 'thejobnobody', 'Instinct': 'theinstinct'}
CLIPS = [('Cashiers', 3), ('Cashiers', 4), ('Cashiers', 7), ('Cashiers', 25), ('Storm Oil', 1), ('Storm Oil', 6), ('Storm Oil', 8),
         ('Storm Oil', 10), ('Pink Prison', 6), ('Pink Prison', 20), ('Pink Prison', 25), ('Grave Bell', 20), ('Roller Coasters', 3),
         ('Burglar', 8), ('Job Japan', 36), ('Instinct', 19)]
N = 160   # normalised crop size: head diameter = N * 0.8


def find_head(g, cx, cy, r, first=False):
    x0, y0 = int(max(0, cx - 2 * r)), int(max(0, cy - 2 * r)); roi = g[y0:int(cy + 2 * r), x0:int(cx + 2 * r)]
    if roi.size == 0: return None
    c = cv2.HoughCircles(cv2.medianBlur(roi, 5), cv2.HOUGH_GRADIENT, 1.2, r, param1=90, param2=28,
                         minRadius=int(r * (0.7 if first else 0.85)), maxRadius=int(r * (1.45 if first else 1.15)))
    if c is None: return None
    best = None
    for x, y, rr in c[0]:
        X, Y = x + x0, y + y0
        m = np.zeros_like(g); cv2.circle(m, (int(X), int(Y)), int(rr * 0.8), 255, -1)
        bright = g[m > 0].mean() if (m > 0).any() else 0
        score = bright - 0.6 * np.hypot(X - cx, Y - cy) / r * 40
        if best is None or score > best[0]: best = (score, X, Y, rr)
    return best[1:]


def measure(crop):
    g = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY).astype(np.float32)
    yy, xx = (np.mgrid[0:N, 0:N] - N / 2) / (N * 0.4)          # head units
    inner = np.hypot(xx, yy) < 0.86
    head_level = np.percentile(g[inner], 80)                      # the head's own white (handles tinted light)
    dark = inner & (g < head_level * 0.45)
    eye = dark & (yy > -0.3) & (yy < 0.18); mouth = dark & (yy > 0.25) & (yy < 0.8)
    def h(m): ys = yy[m]; return float(ys.max() - ys.min()) if m.sum() > 5 else 0.0
    feats = dark & (yy > -0.3)
    return dict(eye_area=float(eye.mean() * 100), eye_h=h(eye), mouth_area=float(mouth.mean() * 100), mouth_h=h(mouth),
                feat_x=float(xx[feats].mean()) if feats.sum() > 10 else np.nan, feat_y=float(yy[feats].mean()) if feats.sum() > 10 else np.nan)


def track(video, shot, out):
    f = next(v for k, v in FILES.items() if k.startswith(SHORT[video]))
    s = SHOTS[(SHOTS.video == video) & (SHOTS.shot == shot)].iloc[0]
    cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS); W = cap.get(3); H = cap.get(4)
    h0 = HEADS[(HEADS.video.map(norm).str.startswith(SHORT[video])) & (HEADS.shot == shot)]
    t0, t1 = s.start_s + 0.04, s.start_s + s.dur_s - 0.04
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000); ok, im = cap.read(); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if len(h0):
        r = h0.iloc[0]; cx, cy, rr = r.centre_x_pct / 100 * W, r.centre_y_pct / 100 * H, r.head_width_pct_of_frame / 100 * W * 0.6
    else:
        cx, cy, rr = W / 2, H * 0.4, W * 0.25
    hit = find_head(g, cx, cy, rr, first=True)
    if hit is None: print('no head', video, shot); return None
    cx, cy, rr = hit
    raw, ims = [], []
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    i = 0
    while True:
        ok, im = cap.read(); t = t0 + i / fps; i += 1
        if not ok or t > t1: break
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); hit = find_head(g, cx, cy, rr)
        lost = hit is None
        if not lost: cx, cy, rr = hit
        raw.append((t, cx, cy, rr, lost)); ims.append(im)
    # pass 20 fix: the circle fit sometimes snaps to the hair/hat top for 1-2 frames, which shifts the
    # mouth band and fakes "mouth flaps". Smooth the head path with a 5-frame running median first.
    P = pd.DataFrame(raw, columns=['t', 'cx', 'cy', 'rr', 'lost'])
    S = P[['cx', 'cy', 'rr']].rolling(5, center=True, min_periods=1).median()
    rows, crops, prev = [], [], None
    for k, im in enumerate(ims):
        t, lost = P.t[k], P.lost[k]; cx, cy, rr = S.cx[k], S.cy[k], S.rr[k]
        M = np.float32([[N * 0.4 / rr, 0, N / 2 - cx * N * 0.4 / rr], [0, N * 0.4 / rr, N / 2 - cy * N * 0.4 / rr]])
        crop = cv2.warpAffine(im, M, (N, N), borderValue=(40, 40, 40))
        m = measure(crop)
        ch = float(np.abs(crop.astype(np.float32) - prev).mean()) if prev is not None else np.nan
        prev = crop.astype(np.float32)
        rows.append(dict(video=video, shot=shot, frame=k, t=round(t, 3), head_x=cx / W, head_y=cy / H, head_r=rr / W,
                         raw_head_y=P.cy[k] / H, lost=lost, change=ch, **m))
        crops.append(crop)
    D = pd.DataFrame(rows)
    # strip: every 2nd frame, up to 60, with frame numbers
    sel = crops[::2][:60]
    tiles = [cv2.putText(c.copy(), str(k * 2), (3, 14), 0, 0.4, (0, 255, 255), 1) for k, c in enumerate(sel)]
    tiles += [np.zeros_like(tiles[0])] * ((-len(tiles)) % 12)
    cv2.imwrite(os.path.join(out, f'strip_{norm(video)}_{shot}.jpg'), np.vstack([np.hstack(tiles[j:j + 12]) for j in range(0, len(tiles), 12)]))
    return D


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); allD = []
    for v, s in CLIPS:
        D = track(v, s, out)
        if D is not None:
            allD.append(D); print(v, s, len(D), 'frames, lost', int(D.lost.sum()))
    pd.concat(allD).to_csv(os.path.join(A, 'face_tracking_frames.csv'), index=False)

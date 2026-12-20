#!/usr/bin/env python3
"""Pass 21: every shot of all 14 hits - face light (the white head works as a grey card) + camera vs character motion.
    python shot_light_camera.py SCRATCH_DIR   -> ../shot_light_camera.csv, contact sheets in SCRATCH_DIR
For each shot, 3 frames (15 %, 50 %, 85 % of the shot):
  scene  : L, a, b means (Lab, 0-100 / signed)
  head   : best bright round shape with a dark outline (HoughCircles + score), its x, y, r
  face   : median Lab of the head's skin pixels (features removed) = colour and strength of the light on the character
  shading: top-half minus bottom-half L of the head (light from above > 0)
Camera vs character: head screen motion inside the shot compared with the measured camera pan/zoom (per_shot_from_frames.csv)."""
import os, re, glob, sys
import cv2, numpy as np, pandas as pd

U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
norm = lambda s: re.sub(r'[^a-z]', '', s.lower())
FILES = {norm(os.path.basename(f)[9:]): f for f in glob.glob(U + '*.mp4')}
KEY = {'Storm Oil': 'whysailors', 'Pink Prison': 'thepinkprison', 'Grave Bell': 'whatthegrave', 'Roller Coasters': 'thisshape',
       'Cashiers': 'whycashiers', 'Burglar': 'theburglar', 'Job Japan': 'thejobnobody', 'Instinct': 'theinstinct', 'Brain': 'yourbrains',
       'Window': 'thewindow', 'Railroads': 'whyperfect', 'Cart': 'howonecart', 'Second Draw': 'whythesecond', 'Random Numbers': 'whyhumans'}


def lab(im):
    l = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); return l


def roi(shape, x, y, r, k=1.15):
    H, W = shape[:2]; x0, y0 = int(max(0, x - k * r)), int(max(0, y - k * r)); x1, y1 = int(min(W, x + k * r + 1)), int(min(H, y + k * r + 1))
    yy, xx = np.mgrid[y0:y1, x0:x1]; return (slice(y0, y1), slice(x0, x1)), np.hypot(xx - x, yy - y), yy


ANG = np.radians(np.arange(0, 360, 10))


def outline_complete(L, x, y, r, skin_L):
    """Share of 36 rays (0.88-1.18 r) that cross a dark outline: real heads are ringed almost all round."""
    H, W = L.shape; hits = 0; n = 0
    for a in ANG:
        rr = np.linspace(0.88, 1.18, 8) * r; xs = (x + rr * np.cos(a)).astype(int); ys = (y + rr * np.sin(a)).astype(int)
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        if ok.sum() < 3: continue
        n += 1; hits += L[ys[ok], xs[ok]].min() < skin_L * 0.55
    return hits / n if n >= 18 else 0.0


def find_head(im):
    """Half-size frame. Head = round, flat-filled, ringed by a dark outline, with a few dark features inside."""
    W = im.shape[1]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); L = lab(im)[..., 0]
    c = cv2.HoughCircles(cv2.medianBlur(g, 5), cv2.HOUGH_GRADIENT, 1.2, W * 0.04, param1=90, param2=24,
                         minRadius=int(W * 0.03), maxRadius=int(W * 0.48))
    if c is None: return None
    best = None
    for x, y, r in c[0][:40]:
        sl, d, _ = roi(im.shape, x, y, r); Lr = L[sl]
        inner = d < 0.7 * r
        if inner.sum() < 50: continue
        li = Lr[inner]; skin_L = np.percentile(li, 70); skin = li[li > np.percentile(li, 35)]
        flat = np.std(skin); feat = np.mean(li < skin_L * 0.5)                 # eyes/mouth share
        comp = outline_complete(L, x, y, r, skin_L)
        if comp < 0.6 or flat > 9 or not (0.005 < feat < 0.25) or skin_L < 25: continue
        contrast = skin_L - np.percentile(Lr[(d > 0.98 * r) & (d < 1.12 * r)], 25)
        score = 40 * comp + contrast - 2 * flat + 0.03 * r
        if best is None or score > best[0]: best = (score, x, y, r, contrast, flat)
    return best


def measure(im, hit):
    H, W = im.shape[:2]; Lb = lab(im)
    out = dict(scene_L=float(Lb[..., 0].mean()), scene_a=float(Lb[..., 1].mean()), scene_b=float(Lb[..., 2].mean()))
    if hit is None: return out
    _, x, y, r, contrast, flat = hit
    sl, d, yy = roi(im.shape, x, y, r); Lr = Lb[sl]; inner = d < 0.75 * r
    li = Lr[..., 0][inner]; keep = li >= np.percentile(li, 35); px = Lr[inner][keep]
    top = Lr[..., 0][inner & (yy < y)]; bot = Lr[..., 0][inner & (yy >= y)]
    sh = float(np.percentile(top, 70) - np.percentile(bot, 70)) if len(top) > 20 and len(bot) > 20 else np.nan
    out.update(head_x=x / W, head_y=y / H, head_r=r / W, face_L=float(np.median(px[:, 0])), face_a=float(np.median(px[:, 1])),
               face_b=float(np.median(px[:, 2])), face_shading=sh,
               face_range=float(np.percentile(px[:, 0], 95) - np.percentile(px[:, 0], 5)), outline_contrast=float(contrast))
    return out


def main(scratch):
    os.makedirs(scratch, exist_ok=True)
    S = pd.read_csv(os.path.join(A, 'per_shot_from_frames.csv')); rows = []; tiles = {}
    for v, g in S.groupby('video', sort=False):
        f = next(p for k, p in FILES.items() if k.startswith(KEY[v])); cap = cv2.VideoCapture(f)
        for _, s in g.iterrows():
            rec = dict(video=v, shot=int(s.shot), start_s=s.start_s, dur_s=s.dur_s)
            for tag, q in (('a', 0.15), ('m', 0.5), ('z', 0.85)):
                cap.set(cv2.CAP_PROP_POS_MSEC, (s.start_s + s.dur_s * q) * 1000); ok, im = cap.read()
                if not ok: continue
                im = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA)
                hit = find_head(im); m = measure(im, hit)
                rec.update({f'{k}_{tag}': val for k, val in m.items()})
                if tag == 'm':
                    t = cv2.resize(im, (90, 160))
                    if hit is not None:
                        H, W = im.shape[:2]; cv2.circle(t, (int(hit[1] / W * 90), int(hit[2] / H * 160)), int(hit[3] / W * 90), (0, 255, 255), 1)
                        cv2.putText(t, f"{m['face_L']:.0f}", (2, 12), 0, 0.4, (0, 255, 255), 1)
                    tiles.setdefault(v, []).append(t)
            rows.append(rec)
        print(v, len(g), flush=True); pd.DataFrame(rows).to_csv(os.path.join(A, 'shot_light_camera.csv'), index=False)
    D = pd.DataFrame(rows); D.to_csv(os.path.join(A, 'shot_light_camera.csv'), index=False)
    for v, t in tiles.items():
        t += [np.zeros_like(t[0])] * ((-len(t)) % 13)
        cv2.imwrite(os.path.join(scratch, f'heads_{norm(v)}.jpg'), np.vstack([np.hstack(t[j:j + 13]) for j in range(0, len(t), 13)]))


if __name__ == '__main__':
    main(sys.argv[1])

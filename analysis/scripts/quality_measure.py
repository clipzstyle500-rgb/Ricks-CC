"""Pass 27: flicker / blur / shimmer per frame, same tool for Ricks and Milo.
dL      = frame-to-frame change of mean brightness (L 0-100)  -> flicker
sharp   = Laplacian variance at 540x960 (bottom caption band ignored) -> blur
edge_w  = mean width of strong edges (px at 540w) -> soft outlines
shimmer = high-pass difference after aligning the previous frame with the global camera fit -> crawling texture
bg_sharp/fg_sharp = sharpness of the top third vs the middle (background blur)
    python quality_measure.py video.mp4 NAME"""
import cv2, numpy as np, sys, os, csv
OUT = '/home/user/Ricks-CC/analysis/quality_measure'; os.makedirs(OUT, exist_ok=True)
def run(path, name):
    cap = cv2.VideoCapture(path); prev = None; rows = []; i = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
        g[600:690] = g[590:600].mean()  # hide the caption band
        L = cv2.cvtColor(cv2.resize(im, (135, 240), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB)[..., 0].mean() / 2.55
        lap = cv2.Laplacian(g, cv2.CV_32F)
        hp = g - cv2.GaussianBlur(g, (0, 0), 2)
        r = dict(frame=i, L=round(float(L), 2), sharp=round(float(lap.var()), 1),
                 bg_sharp=round(float(lap[:320].var()), 1), mid_sharp=round(float(lap[320:640].var()), 1), dL=0, shimmer=0, diff=0)
        if prev is not None:
            pg, php, pL = prev
            r['dL'] = round(abs(L - pL), 3); r['diff'] = round(float(np.abs(g - pg).mean()), 2)
            a = cv2.resize(pg, (180, 320)).astype(np.uint8); b = cv2.resize(g, (180, 320)).astype(np.uint8)
            fl = cv2.calcOpticalFlowFarneback(a, b, None, .5, 3, 15, 3, 5, 1.2, 0)
            fl = cv2.resize(fl, (540, 960)) * 3
            yy, xx = np.mgrid[0:960, 0:540].astype(np.float32)
            warped = cv2.remap(php, xx - fl[..., 0], yy - fl[..., 1], cv2.INTER_LINEAR)
            r['shimmer'] = round(float(np.abs(hp - warped)[20:-20, 20:-20].mean()), 3)
        rows.append(r); prev = (g, hp, L); i += 1
    with open(f'{OUT}/{name}.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2]); print(sys.argv[2])

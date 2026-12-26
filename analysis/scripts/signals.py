"""Extract per-frame signals from a video: frame diff, histogram change,
global (camera) motion via feature tracking + RANSAC, motion-compensated diff,
mean luma. Caption band is masked out."""
import sys, json, cv2, numpy as np

path, out = sys.argv[1], sys.argv[2]
W, H = 180, 320
cap = cv2.VideoCapture(path)
fps = cap.get(cv2.CAP_PROP_FPS)
mask = np.ones((H, W), np.uint8)
mask[int(H*0.60):int(H*0.80), :] = 0  # word-by-word captions live here

def hist(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], mask, [16, 8, 8], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()

rows = []
prev = prevg = prevh = None
while True:
    ok, f = cap.read()
    if not ok:
        break
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    h = hist(f)
    r = {"luma": float(g[mask > 0].mean())}
    if prevg is not None:
        r["diff"] = float(cv2.absdiff(g, prevg)[mask > 0].mean())
        r["hist"] = float(cv2.compareHist(prevh, h, cv2.HISTCMP_BHATTACHARYYA))
        tx = ty = 0.0; sc = 1.0; rot = 0.0; inl = 0.0; comp = r["diff"]
        pts = cv2.goodFeaturesToTrack(prevg, 300, 0.01, 6, mask=mask)
        if pts is not None and len(pts) >= 12:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prevg, g, pts, None, winSize=(21, 21), maxLevel=3)
            st = st.flatten() == 1
            if st.sum() >= 10:
                M, inliers = cv2.estimateAffinePartial2D(pts[st], nxt[st], method=cv2.RANSAC, ransacReprojThreshold=1.0)
                if M is not None:
                    inl = float(inliers.sum() / len(pts))
                    sc = float(np.hypot(M[0, 0], M[1, 0]))
                    rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                    # translation of frame centre
                    c = np.array([W / 2, H / 2])
                    cc = M[:, :2] @ c + M[:, 2]
                    tx, ty = float(cc[0] - c[0]), float(cc[1] - c[1])
                    warped = cv2.warpAffine(prevg, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
                    comp = float(cv2.absdiff(g, warped)[mask > 0].mean())
        r.update(tx=tx, ty=ty, scale=sc, rot=rot, inl=inl, comp=comp)
    rows.append(r)
    prevg, prevh = g, h
json.dump({"fps": fps, "rows": rows}, open(out, "w"))
print(out, len(rows))

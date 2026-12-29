import cv2, numpy as np, glob, json
from skimage.morphology import skeletonize
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
V = dict(Instinct='089c80d1', Storm_Oil='12f3ec2f', Window='215bc651', Pink_Prison='2787ed52', Railroads='396e126c', Grave_Bell='3d7c5dfc',
         Roller_Coasters='87b20a34', Cashiers='8c047806', Burglar='af379a47', Brain='bd1966d2', Job_Japan='e38d13df', Cart='3120503e',
         Second_Draw='a5e46eac', Random_Numbers='dc1c5a3c')
out = {}
for name, uid in V.items():
    p = glob.glob(U + uid + '*')[0]; cap = cv2.VideoCapture(p); fps = cap.get(5); n = int(cap.get(7))
    lw, hi, lo, wh, wl, satv = [], [], [], [], [], []
    for fi in range(int(fps), n, int(fps)):
        cap.set(1, fi); ok, f = cap.read()
        if not ok: break
        f = cv2.resize(f, (1080, int(f.shape[0] * 1080 / f.shape[1])))
        H = f.shape[0]; band = np.ones(f.shape[:2], bool); band[int(0.58 * H):int(0.82 * H)] = False   # caption band out (captions have black outlines)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); lab = cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
        L = lab[..., 0] * 100 / 255
        dark = (hsv[..., 2] < 55) & band
        dt = cv2.distanceTransform(dark.astype(np.uint8), cv2.DIST_L2, 5)
        sk = skeletonize(dark) & (dt > 0)
        w = 2 * dt[sk]; w = w[(w >= 2) & (w <= 24)]                                    # thin strokes only (big dark areas excluded)
        if len(w) > 200: lw.append(float(np.median(w)))
        Lb = L[band]; hi.append(float((Lb > 97).mean() * 100)); lo.append(float((Lb < 8).mean() * 100))
        a, b = lab[..., 1][band] - 128, lab[..., 2][band] - 128
        h = Lb > np.percentile(Lb, 85); s = Lb < np.percentile(Lb, 15)
        wh.append(float(b[h].mean())); wl.append(float(b[s].mean()))
    out[name] = dict(line_px_1080=round(float(np.median(lw)), 2), line_pct_width=round(float(np.median(lw)) / 1080 * 100, 3),
                     clip_hi_pct=round(float(np.mean(hi)), 2), deep_shadow_pct=round(float(np.mean(lo)), 2),
                     highlight_yellow_b=round(float(np.mean(wh)), 1), shadow_yellow_b=round(float(np.mean(wl)), 1), frames=len(hi))
    print(name, out[name], flush=True)
json.dump(out, open('style_extra.json', 'w'), indent=1)

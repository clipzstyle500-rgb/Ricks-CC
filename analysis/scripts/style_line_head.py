import cv2, numpy as np, glob, json
from skimage.morphology import skeletonize
src = open('rk_motion.py').read().split('def pc(')[0]; exec(src)
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
V = json.load(open('style_extra.json'))
P = dict(Instinct='089c80d1', Storm_Oil='12f3ec2f', Window='215bc651', Pink_Prison='2787ed52', Railroads='396e126c', Grave_Bell='3d7c5dfc',
         Roller_Coasters='87b20a34', Cashiers='8c047806', Burglar='af379a47', Brain='bd1966d2', Job_Japan='e38d13df', Cart='3120503e',
         Second_Draw='a5e46eac', Random_Numbers='dc1c5a3c')
crops = []
for name, uid in P.items():
    p = glob.glob(U + uid + '*')[0]; cap = cv2.VideoCapture(p); fps = cap.get(5); n = int(cap.get(7)); ws = []; hw = []
    for fi in range(int(fps), n, int(fps / 2)):
        cap.set(1, fi); ok, f = cap.read()
        if not ok: break
        k = 1080 / f.shape[1]; f = cv2.resize(f, (1080, int(f.shape[0] * k)))
        h = head(f)
        if h is None or not (120 < h[2] < 600): continue
        cx, cy, r = int(h[0]), int(h[1]), h[2] / 2
        ring = np.zeros(f.shape[:2], np.uint8); cv2.circle(ring, (cx, cy), int(r * 1.12), 1, -1); cv2.circle(ring, (cx, cy), int(r * 0.8), 0, -1)
        hsv_ = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        inner = np.zeros(f.shape[:2], np.uint8); cv2.circle(inner, (cx, cy), int(r * 0.6), 1, -1)
        face = ((hsv_[..., 2] > 185) & (hsv_[..., 1] < 60))[inner > 0].mean()
        rim = np.zeros(f.shape[:2], np.uint8); cv2.circle(rim, (cx, cy), int(r * 1.05), 1, max(3, int(r * 0.12)))
        rimdark = (hsv_[..., 2] < 70)[rim > 0].mean()
        if face < 0.55 or rimdark < 0.3: continue                                       # must be a white face inside a dark outline
        dark = (hsv_[..., 2] < 70) & (ring > 0)
        if dark.sum() < 0.5 * r: continue
        dt = cv2.distanceTransform(dark.astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE); sk = skeletonize(dark)
        w = 2 * dt[sk]; w = w[(w > 1.5) & (w < 0.12 * h[2])]
        if len(w) < 40: continue
        ws.append(float(np.mean(w))); hw.append(h[2])
        if len(ws) == 3:
            y0, y1, x0, x1 = max(0, cy - int(r * 1.3)), cy + int(r * 1.3), max(0, cx - int(r * 1.3)), cx + int(r * 1.3)
            c = cv2.resize(f[y0:y1, x0:x1], (200, 200)); cv2.putText(c, f'{name[:10]} {np.mean(w):.1f}', (3, 14), 0, 0.45, (0, 255, 255), 1); crops.append(c)
    if ws:
        V[name]['char_line_px_1080'] = round(float(np.median(ws)), 1); V[name]['char_line_pct_head'] = round(float(np.median(np.array(ws) / np.array(hw))) * 100, 2); V[name]['head_frames'] = len(ws)
    print(name, V[name].get('char_line_px_1080'), V[name].get('char_line_pct_head'), len(ws), flush=True)
json.dump(V, open('style_extra.json', 'w'), indent=1)
cv2.imwrite('line_crops.jpg', np.vstack([np.hstack(crops[i:i + 7]) for i in range(0, len(crops) - len(crops) % 7, 7)]))

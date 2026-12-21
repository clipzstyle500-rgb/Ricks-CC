"""Pass 40: frame strips of Ricks' walking / posing shots (every 2nd frame) to read the walk cycle by eye."""
import cv2, numpy as np, glob, sys
UP = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
SHOTS = [('Cashiers', 6.0, 10.6), ('Cashiers', 32.6, 43.7), ('Job_Nobody', 4.63, 6.23), ('Job_Nobody', 21.43, 24.47), ('Job_Nobody', 42.6, 44.43)] + [tuple(a.split(':')[0:1]) + tuple(map(float, a.split(':')[1:])) for a in sys.argv[1:]]
for key, t0, t1 in SHOTS:
    f = [p for p in glob.glob(UP + '*.mp4') if key in p][0]; cap = cv2.VideoCapture(f); fps = cap.get(5)
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000); fr = []; i = 0
    while cap.get(cv2.CAP_PROP_POS_MSEC) < t1 * 1000 and len(fr) < 24:
        ok, im = cap.read()
        if not ok: break
        if i % 2 == 0: fr.append(cv2.resize(im, (180, 320)))
        i += 1
    rows = [np.hstack(fr[r:r + 12] + [np.zeros_like(fr[0])] * (12 - len(fr[r:r + 12]))) for r in range(0, len(fr), 12)]
    cv2.imwrite(f'../walk_pose/strip_{key}_{t0:.1f}.jpg', np.vstack(rows)); print(key, t0, fps, len(fr))

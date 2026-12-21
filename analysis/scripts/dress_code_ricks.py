"""Pass 38: Ricks' dress code. One frame per character role (single-character shots), labelled, for an eye survey."""
import cv2, numpy as np, pandas as pd, glob, os, sys
UP = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
KEY = {'Instinct': 'Instinct', 'Storm Oil': 'Storm_Oil', 'Window': 'Window', 'Pink Prison': 'Pink_Prison', 'Railroads': 'Railroads',
       'Grave Bell': 'Grave_Bell', 'Roller Coasters': 'Roller_Coasters', 'Cashiers': 'Cashiers', 'Burglar': 'Burglar',
       'Brain': 'Brains', 'Job Japan': 'Job_Nobody'}
OUT = sys.argv[1] if len(sys.argv) > 1 else '../dress_code'
d = pd.read_csv('../character_shot_labels.csv'); d = d[d['count'] == 1]
tiles = []
for (v, ch), g in d.groupby(['video', 'characters']):
    f = [p for p in glob.glob(UP + '*.mp4') if KEY[v] in p][0]
    cap = cv2.VideoCapture(f)
    for _, r in g.sort_values('dur', ascending=False).head(2).iterrows():
        cap.set(cv2.CAP_PROP_POS_MSEC, (r.start + r.dur * 0.5) * 1000); ok, fr = cap.read()
        if not ok: continue
        t = cv2.resize(fr, (240, 426)); cv2.rectangle(t, (0, 0), (240, 22), (0, 0, 0), -1)
        cv2.putText(t, f'{v[:10]}|{ch[:14]}', (3, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)
        tiles.append(t); cv2.imwrite(f'{OUT}/frames/{v}_{ch}_{r.shot}.jpg'.replace(' ', '_').replace('(', '').replace(')', ''), fr)
os.makedirs(OUT, exist_ok=True)
for i in range(0, len(tiles), 16):
    ch = tiles[i:i + 16]; ch += [np.zeros_like(tiles[0])] * (16 - len(ch))
    cv2.imwrite(f'{OUT}/roles_{i // 16}.jpg', np.vstack([np.hstack(ch[r * 8:r * 8 + 8]) for r in range(2)]))
print(len(tiles))

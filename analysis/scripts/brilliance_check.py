"""Pass 33: 'brightness + brilliance' like the hits. Per frame (top 400 px rows of a 270x480 copy, captions below):
L mean, shadow level (L p10), highlight level (L p90), mid-tone share, local contrast (detail pop: |L - blur(L)|),
colour pop (chroma in lit areas). Ricks: all 'day' / 'sunset' shots; ours: rendered stills."""
import os, sys, glob
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); import ricks_tone as rt
ROOT = os.path.join(os.path.dirname(__file__), '..')


def stats(bgr):
    img = cv2.resize(bgr, (270, 480), interpolation=cv2.INTER_AREA)[:400]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); L = lab[..., 0] / 2.55; a, b = lab[..., 1] - 128, lab[..., 2] - 128
    ch = np.hypot(a, b); lit = L > np.percentile(L, 60)
    loc = np.abs(L - cv2.GaussianBlur(L, (0, 0), 6)).mean()
    return dict(L=L.mean(), shadow_p10=np.percentile(L, 10), high_p90=np.percentile(L, 90), mid_share=((L > 35) & (L < 75)).mean() * 100,
                local_contrast=loc, lit_chroma=ch[lit].mean())


def ricks(situs=('day', 'sunset')):
    d = pd.read_csv(os.path.join(ROOT, 'scene_inventory.csv')); t = pd.read_csv(os.path.join(ROOT, 'tone_shots.csv'))
    t = t[t.situation.isin(situs)]; rows = []
    for v, g in t.groupby('video'):
        c = cv2.VideoCapture(glob.glob(rt.U + '*' + rt.FILES[v] + '*')[0])
        for _, r in g.iterrows():
            s = d[(d.video == v) & (d.shot == r.shot)].iloc[0]; c.set(cv2.CAP_PROP_POS_MSEC, (s.start_s + s.dur_s / 2) * 1000); ok, fr = c.read()
            if ok: rows.append(dict(src='Ricks', situ=r.situation, **stats(fr)))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    R = ricks(); R.to_csv(os.path.join(ROOT, 'brilliance_ricks.csv'), index=False)
    q = R.drop(columns=['src', 'situ']).quantile([0.25, 0.5, 0.75]).T.round(1); q.columns = ['p25', 'median', 'p75']; print(q.to_string())
    ours = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'rio_clips', '*_scene', '[A-Z][0-9]_*.jpg'))):
        ours.append(dict(shot=os.path.basename(f)[:-4], **stats(cv2.imread(f))))
    O = pd.DataFrame(ours).set_index('shot').round(1); print(O.to_string())

"""Pass 36: how many people are in each Ricks shot (including tiny background people).
Counts white round heads with a dark outline ring (every Ricks character has one) in the middle frame of each shot."""
import os, sys, glob
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); import ricks_tone as rt
ROOT = os.path.join(os.path.dirname(__file__), '..')


def heads(bgr, draw=False):
    img = bgr[:int(bgr.shape[0] * 0.88)]                       # skip the bottom strip
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); V, S = hsv[..., 2], hsv[..., 1]
    white = ((V > 200) & (S < 45)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(white, 8)
    dark = (V < 70).astype(np.uint8); out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 14 or a > img.shape[0] * img.shape[1] * 0.25: continue
        if not (0.55 < w / h < 1.6): continue
        if a / (w * h) < 0.55: continue                          # round-ish blob
        cnt, _ = cv2.findContours((lab[y:y + h, x:x + w] == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        per = cv2.arcLength(cnt[0], True); circ = 4 * np.pi * a / max(per * per, 1)
        if circ < 0.55: continue
        m = (lab == i).astype(np.uint8); r = max(2, int(0.12 * max(w, h)))
        ring = cv2.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) - m
        if dark[ring > 0].mean() < 0.35: continue               # needs a dark outline around it
        out.append((x, y, w, h))
    if draw:
        for x, y, w, h in out: cv2.rectangle(bgr, (x, y), (x + w, y + h), (0, 0, 255), 2)
    return out


if __name__ == '__main__':
    d = pd.read_csv(os.path.join(ROOT, 'scene_inventory.csv')); rows = []
    for v, g in d.groupby('video'):
        c = cv2.VideoCapture(glob.glob(rt.U + '*' + rt.FILES[v] + '*')[0]); L = g.start_s.max() + g.dur_s.iloc[-1]
        for _, r in g.iterrows():
            c.set(cv2.CAP_PROP_POS_MSEC, (r.start_s + r.dur_s / 2) * 1000); ok, fr = c.read()
            if not ok: continue
            rows.append(dict(video=v, shot=r.shot, start=r.start_s, dur=r.dur_s, pos=r.start_s / L, setting=r.setting, characters=r.characters, people=len(heads(fr))))
    t = pd.DataFrame(rows); t.to_csv(os.path.join(ROOT, 'crowd_count_ricks.csv'), index=False)
    print(t.people.describe().round(2).to_string())

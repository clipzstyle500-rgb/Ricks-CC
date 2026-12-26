#!/usr/bin/env python3
"""Ricks colour tone per situation (pass 30).
measure: every shot of scene_inventory.csv -> situation from its light label -> Lab stats of the mid-shot frame
         -> tone_by_situation.csv + tone_by_situation.png (swatches)
grade(img, situation): moves an image's Lab stats to that situation's hit median (brightness, contrast, colour strength,
         shadow tint, highlight tint), keeping faces near white as the hits do.
    python ricks_tone.py measure
"""
import os, sys, glob, re
import numpy as np, cv2, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
U = '/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
FILES = {'Brain': 'Brains', 'Burglar': 'Burglar', 'Cart': 'Cart', 'Cashiers': 'Cashiers', 'Grave Bell': 'Grave_Bell', 'Instinct': 'Instinct',
         'Job Japan': 'Job_Nobody', 'Pink Prison': 'Pink_Prison', 'Railroads': 'Railroads', 'Random Numbers': 'Random_Numbers',
         'Roller Coasters': 'Roller', 'Second Draw': 'Second_Draw', 'Storm Oil': 'Storm_Oil', 'Window': 'Window'}
SITUATIONS = ['day', 'sunset', 'night', 'night + warm lights', 'indoor warm', 'indoor cool', 'storm', 'pink / dream']


def situation(light):
    l = str(light).lower()
    if any(k in l for k in ('storm', 'rain')): return 'storm'
    if any(k in l for k in ('pink', 'magenta', 'lavender', 'dream')): return 'pink / dream'
    if any(k in l for k in ('sunset', 'golden', 'dusk', 'dawn', 'sunrise', 'evening', 'hot orange')): return 'sunset'
    if any(k in l for k in ('night', 'moon', 'dark blue', 'underwater')):
        return 'night + warm lights' if any(k in l for k in ('warm', 'lamp', 'lantern', 'window', 'bulb', 'neon', 'stripe')) else 'night'
    if any(k in l for k in ('warm', 'bulb', 'lamp', 'candle', 'underground', 'pool of light', 'spotlight')): return 'indoor warm'
    if any(k in l for k in ('cool', 'blue', 'flat', 'office', 'top light')): return 'indoor cool'
    return 'day'


def lab_stats(bgr):
    img = cv2.resize(bgr, (270, 480))[:400]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32); L = lab[:, 0] / 2.55; a = lab[:, 1] - 128; b = lab[:, 2] - 128
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    sh, hi = L < np.percentile(L, 25), L > np.percentile(L, 75)
    return dict(L=L.mean(), L_std=L.std(), sat=hsv[:, 1].mean() / 2.55, chroma=np.hypot(a, b).mean(), a=a.mean(), b=b.mean(),
                sh_a=a[sh].mean(), sh_b=b[sh].mean(), hi_a=a[hi].mean(), hi_b=b[hi].mean(), sh_L=L[sh].mean(), hi_L=L[hi].mean())


def measure():
    d = pd.read_csv(os.path.join(ROOT, 'scene_inventory.csv')); rows = []
    for v, g in d.groupby('video'):
        f = glob.glob(U + '*' + FILES[v] + '*')[0]; c = cv2.VideoCapture(f)
        for _, r in g.iterrows():
            c.set(cv2.CAP_PROP_POS_MSEC, (r.start_s + r.dur_s / 2) * 1000); ok, fr = c.read()
            if not ok: continue
            rows.append(dict(video=v, shot=r.shot, light=r.light, setting=r.setting, situation=situation(r.light), **lab_stats(fr)))
    t = pd.DataFrame(rows); t.to_csv(os.path.join(ROOT, 'tone_shots.csv'), index=False)
    s = t.groupby('situation').median(numeric_only=True).drop(columns=['shot']); s['shots'] = t.situation.value_counts(); s['share_%'] = (s.shots / len(t) * 100).round(1)
    s = s.reindex([x for x in SITUATIONS if x in s.index]).round(2); s.to_csv(os.path.join(ROOT, 'tone_by_situation.csv')); print(s.to_string())
    swatch(s)


def lab2rgb(L, a, b):
    px = np.uint8([[[np.clip(L * 2.55, 0, 255), np.clip(a + 128, 0, 255), np.clip(b + 128, 0, 255)]]]); return cv2.cvtColor(px, cv2.COLOR_LAB2RGB)[0, 0] / 255


def swatch(s):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 0.9 * len(s) + 1.2)); ax.set_xlim(0, 11); ax.set_ylim(0, len(s)); ax.axis('off')
    for i, (name, r) in enumerate(s.iterrows()):
        y = len(s) - 1 - i
        for j, (L, a, b, lab) in enumerate(((r.sh_L, r.sh_a, r.sh_b, 'shadows'), (r.L, r.a, r.b, 'average'), (r.hi_L, r.hi_a, r.hi_b, 'lights'))):
            ax.add_patch(plt.Rectangle((3.2 + j * 1.6, y + 0.1), 1.5, 0.8, color=lab2rgb(L, a, b)))
            if i == 0: ax.text(3.95 + j * 1.6, len(s) + 0.05, lab, ha='center', fontsize=10)
        ax.text(0.05, y + 0.5, f'{name}  ({int(r.shots)} shots, {r["share_%"]:.0f}%)', va='center', fontsize=11, weight='bold')
        ax.text(8.1, y + 0.5, f'bright {r.L:.0f}  contrast {r.L_std:.0f}\ncolour {r.sat:.0f}%  tint a {r.a:+.0f} b {r.b:+.0f}', va='center', fontsize=9.5)
    fig.suptitle('Ricks clips: colour tone by situation (median of every shot)', fontsize=13, y=0.995)
    fig.savefig(os.path.join(ROOT, 'tone_by_situation.png'), dpi=130, bbox_inches='tight')


_T = None


def target(situ):
    global _T
    if _T is None: _T = pd.read_csv(os.path.join(ROOT, 'tone_by_situation.csv'), index_col=0)
    return _T.loc[situ]


def grade(rgb, situ, k=1.0, face_keep=True, L_off=0.0):
    """rgb float 0..1 (H,W,3) -> graded like the hits' median shot of that situation."""
    T = target(situ); x = np.clip(rgb, 0, 1).astype(np.float32)
    lab = cv2.cvtColor(x, cv2.COLOR_RGB2LAB); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    m, s = L.mean(), L.std() + 1e-6
    L2 = (L - m) * (T.L_std / s) + T.L + L_off                                     # brightness + contrast
    w = np.clip((L2 - T.sh_L) / max(T.hi_L - T.sh_L, 1), 0, 1)              # 0 in shadows, 1 in lights
    pa = np.percentile(a, [25, 75]); pb = np.percentile(b, [25, 75])
    sh = L < np.percentile(L, 25); hi = L > np.percentile(L, 75)
    da = (T.sh_a - a[sh].mean()) * (1 - w) + (T.hi_a - a[hi].mean()) * w     # split-tone shift toward the hits' shadow / light tint
    db = (T.sh_b - b[sh].mean()) * (1 - w) + (T.hi_b - b[hi].mean()) * w
    ch = np.hypot(a, b).mean() + 1e-6; g = np.clip(T.chroma / ch, 0.5, 1.6)  # colour strength
    out = np.stack([L * (1 - k) + L2 * k, (a * g + da) * k + a * (1 - k), (b * g + db) * k + b * (1 - k)], -1)
    y = np.clip(cv2.cvtColor(np.clip(out, [0, -127, -127], [100, 127, 127]).astype(np.float32), cv2.COLOR_LAB2RGB), 0, 1)
    if face_keep:                                                           # hits: faces stay near white (L 86-97) in every situation
        Y = x.mean(2, keepdims=True); c_ = x.max(2, keepdims=True) - x.min(2, keepdims=True)
        mk = np.clip((Y - 0.78) / 0.1, 0, 1) * np.clip((0.16 - c_) / 0.08, 0, 1)
        mk = cv2.GaussianBlur(mk[..., 0], (0, 0), 1.5)[..., None]; y = y * (1 - mk) + np.maximum(x, y) * mk
        dk = np.clip((0.16 - Y) / 0.08, 0, 1) * np.clip((0.12 - c_) / 0.06, 0, 1)        # outlines stay near-black, never tinted
        dk = cv2.GaussianBlur(dk[..., 0], (0, 0), 1.0)[..., None]; y = y * (1 - dk) + np.minimum(x, y).mean(2, keepdims=True) * dk
    return levels(y)


BLACK, WHITE = 0.07, 0.95     # hits: darkest 1 % at L 4-12, brightest 1 % at L 87-97 (deep darks, never pure white)


def levels(y):
    Y = y.mean(2); lo, hi = np.percentile(Y, 0.7), np.percentile(Y, 99.5)
    lo = min(lo, BLACK + 0.16)                                              # only pull darks down / whites in, never flatten a scene
    return np.clip((y - lo) / max(hi - lo, 1e-3) * (WHITE - BLACK) + BLACK, 0, WHITE)



def match_final(rgb8, situ, k=0.85):
    """Second pass after bloom / vignette / grain: pull the finished frame onto the hits' numbers again."""
    y = grade(rgb8.astype(np.float32) / 255, situ, k=k)
    return np.clip(ricks_faces(brilliance(y, situ), situ) * 255, 0, 255).astype(np.uint8)


# hits' faces (close-up crops): fill L ~98 neutral (a,b ~ +1/+2), shading a cool light grey only at the rim, features pure black
def ricks_faces(y, situ):
    import cam3d
    m = cam3d.LAST_FM
    if m is None or m.shape != y.shape[:2]: return y
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None]
    Y = y.mean(2, keepdims=True)
    top = 0.97 if situ in ('day', 'sunset', 'pink / dream', 'indoor cool', 'indoor warm') else 0.92   # pass 38: faces/teeth white high (hits' white p50 ~0.96-0.99)
    hi = np.percentile(Y[m[..., 0] > 0.6], 97) if (m > 0.6).sum() > 50 else top
    Yn = np.clip(Y / max(hi, 1e-3) * top, 0, top)                                        # face fill up to the hits' near-white
    Yn = np.where(Yn < 0.25, Yn * 0.45, Yn)                                              # lines / eyes / mouth pure near-black
    face = Yn * np.asarray((0.985, 0.985, 1.0), np.float32) + (Yn < 0.9) * (Yn > 0.25) * np.asarray((-0.01, -0.005, 0.012), np.float32)  # cool grey rim
    y = np.clip(y * (1 - m) + face * m, 0, WHITE)
    hm, col = cam3d.LAST_HM if cam3d.LAST_HM is not None else (None, None)
    if hm is not None and col is not None and hm.shape == y.shape[:2] and (hm > 0.5).sum() > 30:   # main character's hair keeps its own colour
        hm = cv2.GaussianBlur(hm, (0, 0), 0.7)[..., None]; Y = y.mean(2, keepdims=True)
        ref = np.percentile(Y[hm[..., 0] > 0.5], 90); c = np.asarray(col, np.float32) / 255
        hair = np.clip(c * np.clip(Y / max(ref, 1e-3), 0.55, 1.05) * (top / 0.95), 0, WHITE)
        y = y * (1 - hm) + hair * hm
    return y


# hits' 'day'/'sunset' shots (brilliance_check.py, 120+ shots): detail pop |L-blur6| median 6.8 (5.1-8.0),
# colour in lit areas median 25.8 (17-33), highlights L p90 median 84 (77-91)
POP, LIT_CHROMA, HIGH90 = 6.8, 25.8, 82.0
MEAN_L = 60.0


def brilliance(y, situ='day'):
    """'Brilliance' the hits have: crisp local contrast (shapes pop off each other), rich colour where light falls,
    highlights that reach high. Each is pushed only up to the hits' median, never past it."""
    lab = cv2.cvtColor(np.clip(y, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    sm = cv2.resize(L, (270, 480), interpolation=cv2.INTER_AREA)[:400]
    pop = np.abs(sm - cv2.GaussianBlur(sm, (0, 0), 6)).mean()
    if pop < POP:                                                              # local contrast (clarity), medium radius
        sig = 6 * L.shape[1] / 270; det = L - cv2.GaussianBlur(L, (0, 0), sig)
        L = L + det * min(1.2, POP / max(pop, 1e-3) - 1)
    if situ in ('day', 'sunset', 'pink / dream'):
        p90 = np.percentile(sm, 90)
        if p90 < HIGH90: L = L + np.clip((L - 45) / 40, 0, 1) * (HIGH90 - p90) * 0.8     # lift the lights only
        mL = cv2.resize(L, (270, 480), interpolation=cv2.INTER_AREA)[:400].mean()        # pass 38: user asked a little brighter:
        if mL < MEAN_L: L = L + (MEAN_L - mL) * 1.6 * np.sin(np.clip(L, 0, 100) / 100 * np.pi)   # mids up toward 60 (hits median 57, p75 63.5), ends kept
        ch = np.hypot(a, b); lit = L > np.percentile(L, 60); c = ch[lit].mean()
        if c < LIT_CHROMA:
            g = 1 + (min(1.45, LIT_CHROMA / max(c, 1e-3)) - 1) * np.clip((L - 30) / 40, 0, 1) * np.clip(ch / 6, 0, 1)  # skip white/grey (faces)
            a, b = a * g, b * g
    out = cv2.cvtColor(np.stack([np.clip(L, 0, 100), np.clip(a, -127, 127), np.clip(b, -127, 127)], -1).astype(np.float32), cv2.COLOR_LAB2RGB)
    Y = out.mean(2, keepdims=True); c_ = out.max(2, keepdims=True) - out.min(2, keepdims=True)
    fm = np.clip((Y - 0.62) / 0.12, 0, 1) * np.clip((0.24 - c_) / 0.1, 0, 1)                # hits: faces neutral white + grey shading, never cream
    fm = cv2.GaussianBlur(fm[..., 0], (0, 0), 1.2)[..., None] * 0.8
    out = out * (1 - fm) + (Y * np.asarray((0.99, 1.0, 1.01), np.float32) + 0.02) * fm
    return np.clip(out, 0, WHITE)


if __name__ == '__main__':
    if sys.argv[1:2] == ['measure']: measure()

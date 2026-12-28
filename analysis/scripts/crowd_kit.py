"""Pass 36: crowds and traffic sized to the place (user brief: beach 30-50 people, station 20-30, main road 3-10 vehicles
+ 3-10 people). Ricks' own counts (crowd_count_ricks.csv): 70 % of shots show 1-5 people; crowds only when the place or
the story is busy, and the close shots still show 1-2. So: the crowd lives in the world, the camera decides how many we see."""
import math
import numpy as np
from PIL import ImageDraw
import milo_3d_sets as S
from milo_3d_sets import K, rgba, crop_sprite

KINDS = ['purple', 'green', 'red', 'yellow', 'teal', 'grey', 'navy', 'orange']


def poses(rng, mood):
    """mood: 'fun' (beach), 'wait' (station), 'street', 'run'."""
    t = rng.uniform(0, 3)
    if mood == 'run':
        p, _ = S.walk_pose(t, amp=0.22); k = int(rng.integers(3))
        return dict(p, arm_l=(130 + k * 10, 0.8), arm_r=(50 - k * 10, 0.8)), 'shocked'
    menu = {'fun': ['wave', 'arms_up', 'walk', 'talk', 'idle', 'point', 'walk', 'talk'],
            'wait': ['idle', 'idle', 'phone', 'talk', 'walk', 'walk', 'look'],
            'street': ['walk', 'walk', 'talk', 'idle', 'phone']}[mood]
    m = menu[int(rng.integers(len(menu)))]
    if m == 'walk': return S.walk_pose(t)[0], 'deadpan'
    if m == 'talk': return S.talk_pose(t, int(rng.integers(3))), 'deadpan'
    if m == 'wave': return dict(arm_r=(60, 0.8)), 'happy' if hasattr(S, 'HAPPY') else 'deadpan'
    if m == 'arms_up': return dict(arm_l=(140, 0.8), arm_r=(40, 0.8)), 'deadpan'
    if m == 'point': return dict(arm_r=(10, 0.85)), 'deadpan'
    if m == 'phone': return dict(arm_r=(-20, 0.7)), 'deadpan'
    if m == 'look': return dict(arm_l=(-100, 0.6), arm_r=(-80, 0.6)), 'deadpan'
    return dict(), 'deadpan'


def crowd(n, box, seed, mood='fun', avoid=(), gap=0.9, h=(1.35, 1.6), kids=0.15):
    """n people scattered in box=(x0, x1, z0, z1), never closer than `gap` to each other or `avoid` points (x, z, r)."""
    rng = np.random.default_rng(seed); out = []; pts = []
    for _ in range(n * 40):
        if len(out) >= n: break
        x, z = rng.uniform(box[0], box[1]), rng.uniform(box[2], box[3])
        if any(math.hypot(x - ax, z - az) < ar for ax, az, ar in avoid): continue
        if any(math.hypot(x - px, z - pz) < gap for px, pz in pts): continue
        pose, expr = poses(rng, mood); hh = rng.uniform(*h) * (0.68 if rng.random() < kids else 1.0)
        out.append((KINDS[int(rng.integers(len(KINDS)))], (x, 0.0, z), pose, expr, hh)); pts.append((x, z))
    return out


def add_crowd(add, people):
    for kind, P, pose, expr, hh in people:
        add(P, lambda F, k=kind, P=P, pose=pose, e=expr, hh=hh: F.billboard(*S.extra_sprite(k, expr=e, **pose), list(P), hh))


# ---------------------------------------------------------------- traffic (no words, no logos)
def _veh(w, h, draw):
    im = rgba(w, h); draw(ImageDraw.Draw(im)); t, arr = crop_sprite(im)
    return t, (arr.shape[1] / 2, arr.shape[0] - 2)


def _wheels(d, xs, y, r):
    for cx in xs:
        d.ellipse([cx - r, y - r, cx + r, y + r], fill=(30, 30, 34), outline=K, width=10); d.ellipse([cx - r * 0.42, y - r * 0.42, cx + r * 0.42, y + r * 0.42], fill=(185, 185, 195))


def car(col):
    dk = tuple(int(c * 0.75) for c in col)
    def draw(d):
        d.rounded_rectangle([20, 230, 1580, 560], 90, fill=col, outline=K, width=12)
        d.polygon([(330, 240), (470, 60), (1100, 60), (1290, 240)], fill=col, outline=K); d.line([(330, 240), (470, 60), (1100, 60), (1290, 240)], fill=K, width=12)
        d.polygon([(400, 230), (510, 95), (780, 95), (780, 230)], fill=(200, 222, 240), outline=K); d.polygon([(820, 230), (820, 95), (1080, 95), (1210, 230)], fill=(200, 222, 240), outline=K)
        d.rectangle([20, 470, 1580, 560], fill=dk); d.line([(800, 240), (800, 470)], fill=K, width=6)
        d.ellipse([1490, 300, 1575, 370], fill=(255, 240, 180), outline=K, width=6); d.rectangle([22, 300, 70, 360], fill=(220, 50, 40), outline=K, width=5)
        _wheels(d, (350, 1250), 560, 150)
    return _veh(1600, 740, draw)


def bus(col=(240, 190, 50), stripe=(40, 110, 170)):
    def draw(d):
        d.rounded_rectangle([20, 60, 3180, 820], 70, fill=col, outline=K, width=14)
        d.rectangle([20, 560, 3180, 640], fill=stripe)
        for k in range(8): x0 = 360 + k * 340; d.rounded_rectangle([x0, 140, x0 + 290, 440], 20, fill=(200, 225, 245), outline=K, width=8)
        d.rounded_rectangle([60, 140, 300, 760], 20, fill=(200, 225, 245), outline=K, width=8)   # door
        d.ellipse([3100, 600, 3170, 680], fill=(255, 240, 180), outline=K, width=6)
        _wheels(d, (560, 2640), 820, 170)
    return _veh(3200, 1000, draw)


def van(col=(235, 235, 230)):
    def draw(d):
        d.rounded_rectangle([20, 60, 1880, 700], 60, fill=col, outline=K, width=12)
        d.polygon([(1500, 70), (1860, 330), (1860, 360), (1500, 360)], fill=(200, 225, 245), outline=K)
        d.rectangle([20, 600, 1880, 700], fill=tuple(int(c * 0.78) for c in col)); d.line([(1450, 70), (1450, 600)], fill=K, width=6)
        _wheels(d, (380, 1550), 700, 150)
    return _veh(1900, 880, draw)


def scooter(col=(220, 60, 60)):
    def draw(d):
        d.polygon([(250, 420), (620, 420), (700, 250), (760, 250), (700, 480), (200, 480)], fill=col, outline=K); d.line([(700, 250), (650, 60)], fill=K, width=16)
        d.line([(600, 60), (720, 60)], fill=K, width=18); d.rounded_rectangle([230, 330, 520, 400], 30, fill=(40, 40, 44), outline=K, width=6)
        _wheels(d, (230, 700), 520, 90)
    return _veh(900, 640, draw)


def along(F, tex, anchor, P, length, height, dir=1):
    """A vehicle lying along the street (+z), seen at its real angle (not a camera-facing card)."""
    s = height / tex.h
    ax = 0.45 * np.array([0, 0, 1.0]) + 0.55 * F.cam.right_h(); ax /= np.linalg.norm(ax)          # turned 3/4 toward the camera so it reads
    U = ax * dir * (length / tex.w); V = np.array([0, -s, 0.0])
    O = np.asarray(P, float) - anchor[0] * U - anchor[1] * V
    sh = _pad(); w = 1.9; Pz = np.asarray(P, float)
    F.plane(sh, [Pz[0] - w / 2, 0.004, Pz[2] - length / 2 - 0.2], [w / sh.w, 0, 0], [0, 0, (length + 0.4) / sh.h])   # soft shadow under it
    F.plane(tex, O, U, V)


_PAD = []
def _pad():
    if not _PAD:
        import cv2
        from cam3d import Tex
        a = np.zeros((400, 200), np.float32); cv2.ellipse(a, (100, 200), (80, 185), 0, 0, 360, 1, -1); a = cv2.GaussianBlur(a, (0, 0), 14)
        rg = np.zeros((400, 200, 4), np.uint8); rg[..., :3] = (30, 28, 62); rg[..., 3] = (a * 150).astype(np.uint8); _PAD.append(Tex(rg))
    return _PAD[0]

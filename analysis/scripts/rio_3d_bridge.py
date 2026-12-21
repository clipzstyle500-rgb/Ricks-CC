#!/usr/bin/env python3
"""Bridge Short set (1831 chain suspension bridge over a river, England). No words / logos / badges anywhere.

World: river runs along z (water y=0), banks top y=3.2 for |x| > 15.5. Deck spans x -15..15, z -2..2 at y=3.2.
Stone towers on each bank (x = +/-16), chains sag between their tops, hangers drop to the deck edges.
`drop` 0..1 = collapse: the far (+x) end breaks loose and falls into the river (hinge at x=-15), as in 1831.
Run: python rio_3d_bridge.py OUTDIR [shot ...]
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, scene_builder as sb, ricks_tone, ricks_light as RL
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise

YD, X0, X1, ZW = 3.2, -15.0, 15.0, 2.0          # deck height, ends, half width
TX, TT, TH, TZ = 16.0, 1.0, 11.5, 3.2            # tower centre x, half thickness, top y, half width
CH_LOW = 4.7                                     # chain lowest point
T_ = {}
SUN_L = np.array([0.62, -0.6, 0.5]); SUN_L /= np.linalg.norm(SUN_L)   # direction sunlight travels (from high left-behind): shadows fall to +x / +z
SHADOW_DIR = (SUN_L[0], SUN_L[2])
WARM = np.asarray((1.06, 1.0, 0.9), np.float32)


def spr(im):
    t, arr = crop_sprite(im); return t, (arr.shape[1] / 2, arr.shape[0])


def _t(im, k=0.04, seed=3):
    a = np.asarray(im).astype(np.float32); a[..., :3] = grit(a[..., :3] / 255, k, seed) * 255; return Tex(a.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ textures
def water_tex(s=0.1, Wd=31.0, L=260.0):
    w, h = int(Wd / s), int(L / s); img = np.zeros((h, w, 3), np.float32); img[:] = (0.3, 0.6, 0.66)
    img *= (0.85 + 0.25 * noise(h, w, 60, 2) + 0.1 * noise(h, w, 8, 3))[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
    for _ in range(700):                                                           # soft ripple glints along the flow (v1: hard dashes read as road lines)
        x, y = r.uniform(0, w), r.uniform(0, h); L_ = r.uniform(6, 22)
        d.line([(x, y), (x + r.uniform(-1, 1), y + L_)], fill=(120, 190, 205, 255), width=1)
    for x in (2, w - 3): d.line([(x, 0), (x, h)], fill=(210, 230, 230, 255), width=4)  # foam line at the banks
    a = np.asarray(im).astype(np.float32); a[..., :3] = cv2.GaussianBlur(a[..., :3], (0, 0), 1.2)    # no grit: it made dark dots on the water
    return Tex(a.clip(0, 255).astype(np.uint8)), s


def grass_tex(s=0.25, Wd=105.0, L=260.0):
    w, h = int(Wd / s), int(L / s); img = np.zeros((h, w, 3), np.float32); img[:] = (0.44, 0.6, 0.32)
    img *= (0.85 + 0.22 * noise(h, w, 20, 6) + 0.1 * noise(h, w, 3, 7))[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, int(1.2 / s), h], fill=(150, 130, 96, 255))                  # dirt path along the river edge
    return _t(im, 0.05, 8), s


def stone_tex(s=0.04, Wd=8.0, Hh=10.0, col=(206, 196, 172), arch=None):
    """Sandstone blocks; arch=(x0, x1, y_top_of_opening) in metres from the left/bottom makes a see-through arch."""
    w, h = int(Wd / s), int(Hh / s); im = rgba(w, h, col + (255,)); d = ImageDraw.Draw(im); r = np.random.default_rng(int(Wd * 10 + Hh))
    bh = int(0.4 / s)
    for row, y in enumerate(range(0, h, bh)):
        off = (row % 2) * int(0.6 / s)
        for x in range(-off, w, int(1.2 / s)):
            k = r.uniform(0.86, 1.08); c = tuple(int(v * k) for v in col)
            d.rectangle([x + 2, y + 2, x + int(1.2 / s) - 2, y + bh - 2], fill=c + (255,))
        d.line([(0, y), (w, y)], fill=(160, 150, 130, 255), width=2)
    if arch:
        ax0, ax1, ay = (int(v / s) for v in arch); rr = (ax1 - ax0) // 2
        m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
        dm.rectangle([ax0, h - ay + rr, ax1, h], fill=255); dm.ellipse([ax0, h - ay, ax1, h - ay + 2 * rr], fill=255)
        a = np.asarray(im).copy(); mm = np.asarray(m) > 0; a[mm, 3] = 0
        ring = cv2.dilate(mm.astype(np.uint8), np.ones((int(0.5 / s), int(0.5 / s)), np.uint8)).astype(bool) & ~mm   # dressed stone round the arch
        a[ring, :3] = (np.array(col) * 1.08).clip(0, 255); a[cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~mm, :3] = (40, 34, 30)
        im = Image.fromarray(a)
    ImageDraw.Draw(im).rectangle([0, 0, w - 1, h - 1], outline=(40, 34, 30, 255), width=6)
    return _t(im, 0.05, 9), s


def plank_tex(s=0.01, L=30.0, Wd=4.0):
    w, h = int(L / s), int(Wd / s); im = rgba(w, h, (150, 104, 62, 255)); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    pw = int(0.3 / s)
    for x in range(0, w, pw):                                                   # planks laid across the deck
        k = r.uniform(0.82, 1.1); d.rectangle([x, 0, x + pw - 3, h], fill=(int(150 * k), int(104 * k), int(62 * k), 255))
        d.line([(x, 0), (x, h)], fill=(70, 46, 26, 255), width=4)
    for z in (0.1, 0.5, 0.9): d.line([(0, int(h * z)), (w, int(h * z))], fill=(110, 76, 44, 255), width=3)   # nail lines
    return _t(im, 0.06, 3), s


def rail_tex(s=0.01, L=30.0, Hh=1.15):
    """Iron railing: top + bottom bars, thin uprights; see-through."""
    w, h = int(L / s), int(Hh / s); im = rgba(w, h); d = ImageDraw.Draw(im); C = (48, 52, 58, 255)
    d.rectangle([0, 0, w, int(0.07 / s)], fill=C); d.rectangle([0, h - int(0.06 / s), w, h], fill=C); d.rectangle([0, int(0.55 / s), w, int(0.59 / s)], fill=C)
    for x in range(0, w, int(0.3 / s)): d.rectangle([x, 0, x + int(0.035 / s), h], fill=C)
    for x in range(0, w, int(3.0 / s)): d.rectangle([x - int(0.05 / s), 0, x + int(0.07 / s), h], fill=C)   # posts
    return Tex(np.asarray(im)), s


def fascia_tex(s=0.01, L=30.0, Hh=0.5):
    w, h = int(L / s), int(Hh / s); im = rgba(w, h, (96, 66, 40, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, int(0.08 / s)], fill=(70, 74, 82, 255))                         # iron edge
    for x in range(0, w, int(1.5 / s)): d.ellipse([x - 6, h // 2 - 6, x + 6, h // 2 + 6], fill=(60, 60, 64, 255))   # bolts
    d.rectangle([0, 0, w - 1, h - 1], outline=(30, 22, 16, 255), width=4)
    return _t(im, 0.04, 6), s


def chain_tex(n_links=6):
    """One metre of chain: big flat iron links (the Broughton bridge had bar links)."""
    w, h = 600, 120; im = rgba(w, h); d = ImageDraw.Draw(im); C = (58, 60, 66, 255); L_ = w / n_links
    for k in range(n_links):
        x = k * L_; d.rounded_rectangle([x + 4, 18, x + L_ + 6, h - 18], 40, fill=C, outline=(20, 20, 24, 255), width=8)
        d.ellipse([x + L_ - 14, h / 2 - 18, x + L_ + 22, h / 2 + 18], fill=(150, 154, 160, 255), outline=(20, 20, 24, 255), width=5)   # pin
        d.line([(x + 20, 30), (x + L_ - 20, 30)], fill=(120, 124, 134, 255), width=6)                                              # shine
    return Tex(np.asarray(im))


def rod_tex():
    im = rgba(200, 24); d = ImageDraw.Draw(im); d.rectangle([0, 0, 200, 24], fill=(30, 30, 34, 255)); d.rectangle([0, 6, 200, 12], fill=(110, 114, 122, 255))
    return Tex(np.asarray(im))


def far_tex(s=0.1, Wd=420.0, Hh=40.0):
    """Far bank: soft hills, tree line, brick mills with chimneys (plain, no signs)."""
    w, h = int(Wd / s), int(Hh / s); im = rgba(w, h); d = ImageDraw.Draw(im); r = np.random.default_rng(11)
    py = lambda y: int(h - y / s)
    pts = [(0, h)] + [(x, py(14 + 6 * math.sin(x / w * 9) + 3 * math.sin(x / w * 23))) for x in range(0, w + 1, 40)] + [(w, h)]
    d.polygon(pts, fill=(86, 128, 96, 255))
    for _ in range(14):                                                                 # mills: brick blocks + tall chimney
        x = r.uniform(0.05, 0.95) * w; bw, bh = r.uniform(12, 26) / s, r.uniform(6, 11) / s
        d.rectangle([x, py(0) - bh, x + bw, py(0)], fill=(168, 104, 84, 255), outline=(110, 70, 58, 255), width=5)
        for wx in np.arange(x + 1.5 / s, x + bw - 1 / s, 3 / s):
            for wy in np.arange(py(0) - bh + 1.5 / s, py(0) - 1.5 / s, 3 / s): d.rectangle([wx, wy, wx + 1.2 / s, wy + 1.4 / s], fill=(90, 70, 70, 255))
        cx = x + bw * r.uniform(0.2, 0.8); d.rectangle([cx, py(0) - bh - r.uniform(8, 16) / s, cx + 1.6 / s, py(0)], fill=(150, 90, 74, 255), outline=(100, 64, 54, 255), width=5)
    for x in np.arange(0, w, 3.2 / s):                                                  # tree line in front
        rr = r.uniform(2.2, 4.2) / s; y = py(r.uniform(0.5, 2.5))
        d.ellipse([x - rr, y - rr * 1.6, x + rr, y + rr * 0.4], fill=(70 + int(r.integers(0, 30)), 128 + int(r.integers(0, 30)), 70, 255))
    return _t(im, 0.03, 12), s


def tree_sprite(seed=0):
    r = np.random.default_rng(seed); im = rgba(900, 1300); d = ImageDraw.Draw(im)
    d.polygon([(410, 1300), (490, 1300), (480, 700), (420, 700)], fill=(110, 76, 48), outline=K)
    g = (64 + int(r.integers(0, 30)), 140 + int(r.integers(0, 30)), 66)
    for k in range(9):
        x, y, rr = 450 + r.uniform(-230, 230), 480 + r.uniform(-260, 200), r.uniform(170, 260)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=g, outline=K, width=12)
    for k in range(6):
        x, y, rr = 450 + r.uniform(-200, 200), 430 + r.uniform(-240, 150), r.uniform(120, 190)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(min(255, int(v * 1.12)) for v in g))
    return spr(im)


def splash_sprite():
    """Crown of water with shading + outline (v1 was a flat white fan): blue-green at the root, white at the tips."""
    w, h = 1400, 1100; lay = np.zeros((h, w), np.float32); r = np.random.default_rng(3)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for k in range(13):                                                                  # fingers of the crown
        a = math.pi * (0.12 + 0.76 * k / 12) + r.uniform(-0.05, 0.05); L_ = r.uniform(520, 950)
        x1, y1 = 700 + math.cos(a) * L_ * 0.75, 1060 - math.sin(a) * L_
        wd = r.uniform(70, 120); d.polygon([(700 - wd, 1060), (700 + wd, 1060), (x1 + wd * 0.25, y1), (x1 - wd * 0.25, y1)], fill=255)
        rr = wd * 0.45; d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
        for j in range(3):                                                               # drops breaking off the tips
            t_ = 1 + 0.12 * (j + 1); xd, yd = 700 + (x1 - 700) * t_, 1060 + (y1 - 1060) * t_; rd = rr * (0.5 - 0.12 * j)
            d.ellipse([xd - rd, yd - rd, xd + rd, yd + rd], fill=255)
    d.ellipse([260, 930, 1140, 1180], fill=255)                                          # foam skirt at the waterline
    mk = np.asarray(m) > 0
    yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); t = np.clip((yy - 0.15) / 0.8, 0, 1)
    top, root = np.asarray((255, 255, 255), np.float32), np.asarray((96, 186, 204), np.float32)
    col = top * (1 - t[..., None] ** 1.5) + root * t[..., None] ** 1.5
    sh = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 28)                             # soft inner shade = volume
    col *= (0.82 + 0.18 * sh)[..., None]
    col += 30 * np.clip(noise(h, w, 30, 5) - 0.5, 0, 1)[..., None]
    a = np.zeros((h, w, 4), np.uint8); a[..., :3] = col.clip(0, 255); a[..., 3] = mk * 255
    edge = cv2.dilate(mk.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & ~mk
    a[edge, :3] = (40, 96, 112); a[edge, 3] = 255                                        # Ricks-style outline
    im = Image.fromarray(a); return spr(im)


def foam_ring():
    n = 512; yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    al = np.clip(1 - np.abs(rr - 0.82) / 0.16, 0, 1) * (0.7 + 0.3 * noise(n, n, 10, 4)) + 0.25 * (rr < 0.78) * noise(n, n, 18, 9)
    a = np.zeros((n, n, 4), np.uint8); a[..., :3] = (232, 246, 248); a[..., 3] = (np.clip(al, 0, 1) * (rr < 1) * 230).astype(np.uint8)
    return Tex(a)


def droplet():
    im = rgba(60, 90); d = ImageDraw.Draw(im); d.polygon([(30, 4), (52, 56), (8, 56)], fill=(150, 210, 240, 255)); d.ellipse([8, 36, 52, 86], fill=(150, 210, 240, 255))
    d.ellipse([18, 50, 28, 62], fill=(240, 250, 255, 255)); return spr(im)


def horse_cart(k=0):
    """Side view (facing +x): brown horse pulling a two-wheel farm cart. Plain wood, no writing. k = leg frame."""
    im = rgba(2600, 1300); d = ImageDraw.Draw(im); OL = (34, 24, 20, 255); B = (140, 88, 52, 255); Bd = (104, 64, 38, 255)
    # cart (left)
    d.rectangle([80, 520, 1100, 840], fill=(168, 118, 70, 255), outline=OL, width=14)
    for x in range(180, 1100, 160): d.line([(x, 530), (x, 830)], fill=(120, 80, 46, 255), width=10)
    d.rectangle([60, 470, 1120, 530], fill=(130, 88, 52, 255), outline=OL, width=12)
    for cx in (380, 820):
        d.ellipse([cx - 230, 820 - 230, cx + 230, 820 + 230], fill=(120, 80, 46, 255), outline=OL, width=16); d.ellipse([cx - 175, 645, cx + 175, 995], fill=(0, 0, 0, 0))
        for q in range(8):
            a = q * math.pi / 4 + k * 0.4; d.line([(cx, 820), (cx + 190 * math.cos(a), 820 + 190 * math.sin(a))], fill=(96, 62, 36, 255), width=18)
        d.ellipse([cx - 230, 590, cx + 230, 1050], outline=OL, width=16); d.ellipse([cx - 40, 780, cx + 40, 860], fill=(60, 60, 64, 255), outline=OL, width=8)
    d.line([(1100, 700), (1560, 690)], fill=(110, 74, 44, 255), width=30)                 # shafts
    # horse (right)
    legs = ((1520, 1880), (1700, 2060)) if k == 0 else ((1580, 1960), (1640, 1990))
    for i, (a_, b_) in enumerate(legs):
        for x, sw in ((a_, -1), (b_, 1)):
            off = (40 if k == 0 else -40) * sw * (1 if i == 0 else -1)
            d.line([(x, 700), (x + off, 1180)], fill=Bd if i == 0 else B, width=70); d.rectangle([x + off - 42, 1170, x + off + 42, 1230], fill=OL)
    d.ellipse([1430, 480, 2140, 820], fill=B, outline=OL, width=14)
    d.polygon([(2000, 560), (2120, 520), (2260, 240), (2180, 200), (2060, 360), (1980, 480)], fill=B, outline=OL)
    d.polygon([(2180, 190), (2420, 300), (2440, 380), (2380, 410), (2200, 330)], fill=B, outline=OL)
    d.polygon([(2160, 180), (2200, 100), (2230, 190)], fill=B, outline=OL)               # ear
    d.ellipse([2250, 240, 2290, 280], fill=OL); d.ellipse([2410, 340, 2430, 360], fill=OL)
    for q in range(6): d.line([(2170 - q * 30, 210 + q * 45), (2120 - q * 30, 250 + q * 45)], fill=(60, 36, 24, 255), width=26)   # mane
    d.line([(1440, 560), (1360, 760)], fill=(60, 36, 24, 255), width=44)                  # tail
    d.line([(1560, 690), (1700, 560)], fill=(70, 46, 30, 255), width=16)                  # harness
    return spr(im)


def swing_seat():
    im = rgba(500, 90); d = ImageDraw.Draw(im); d.rectangle([4, 10, 496, 80], fill=(150, 104, 62, 255), outline=K, width=8); return spr(im)


def blank_sign():
    """Old iron warning plate on a post: plain cream board, red edge, NO words (user rule)."""
    im = rgba(700, 1500); d = ImageDraw.Draw(im)
    d.rectangle([310, 380, 390, 1500], fill=(46, 48, 54, 255), outline=K, width=8)
    d.rounded_rectangle([40, 40, 660, 460], 30, fill=(236, 226, 196, 255), outline=K, width=12)
    d.rounded_rectangle([80, 80, 620, 420], 20, outline=(176, 50, 44, 255), width=22)
    for x, y in ((70, 70), (630, 70), (70, 430), (630, 430)): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(90, 90, 96, 255))
    return spr(im)


_SWIM = {}


def swimmer(F, costume, pose, P, bob=0.0):
    """Soldier in the river: only head + shoulders above the water, a foam ring round him."""
    sp, anc = S.milo_sprite(S.COST[costume], **pose); key = S.LAST_KEY[0]
    if key not in _SWIM:
        pm = sp.pyr[0].astype(np.float32); al = pm[..., 3:4] / 255; rgb = np.where(al > 0, pm[..., :3] / np.maximum(al, 1e-3), 0)
        cut = int(sp.h * 0.5); arr = np.concatenate([rgb, pm[..., 3:4]], 2)[:cut].clip(0, 255).astype(np.uint8)
        _SWIM[key] = (Tex(arr), (anc[0], cut))
    t, a = _SWIM[key]; ref, _ = S.milo_sprite(S.COST[costume], hold='rifle', arm_r=(-75, 0.55, 0.25)); h = STAND * t.h / ref.h
    r = 0.55; F.plane(T_['foam'], [P[0] - r, 0.02, P[2] - r], [2 * r / T_['foam'].w, 0, 0], [0, 0, 2 * r / T_['foam'].h])
    F.billboard(t, a, [P[0], P[1] - 0.1 + bob, P[2]], h)


def splash_fx(F, add, dist, t, P0):
    """t = 0..1 through the splash: crown rises fast and sinks, foam ring spreads on the water."""
    P0 = np.asarray(P0, float); r = 2.0 + 7.0 * t; ft = T_['foam']; g = max(0.0, 1.0 - 0.6 * t)
    add(dist(P0) + 6, lambda F: F.plane(ft, P0 + [-r, 0.03, -r], [2 * r / ft.w, 0, 0], [0, 0, 2 * r / ft.h], gain=g))
    hgt = 6.5 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7
    if hgt > 0.3:
        sp_, an_ = T_['splash']; add(dist(P0) - 3, lambda F: F.billboard(sp_, an_, list(P0), hgt))


def spray_dots(F, t, P0, n=500):
    """Spray: droplets thrown up and falling back (ballistic), drawn after everything (they catch the light)."""
    rr = np.random.default_rng(17); v = np.stack([rr.normal(0, 2.6, n), rr.uniform(3, 11, n), rr.normal(0, 2.0, n)], 1)
    tau = t * 1.7 * rr.uniform(0.7, 1.1, n)[:, None]
    P = np.asarray(P0, float) + v * tau + np.array([0, -4.9, 0]) * tau ** 2
    ok = P[:, 1] > 0.05
    if ok.any(): F.dots(P[ok], (0.95, 0.98, 1.0), 6.0, size=0.045)


def pano_bridge(pw=2048, ph=1024):
    """Plain bright day sky: blue gradient + a few soft round clouds (no flat white slabs)."""
    el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180; t = np.clip(el / 60, 0, 1)[:, None, None]
    sky = (np.asarray((0.56, 0.78, 0.98)) * (1 - t) + np.asarray((0.16, 0.42, 0.9)) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    r = np.random.default_rng(21); cl = np.zeros((ph, pw), np.float32)
    for _ in range(0):
        cx, cy = r.uniform(0, pw), r.uniform(ph * 0.3, ph * 0.46)
        for k in range(6):
            rr = r.uniform(6, 14); cv2.circle(cl, (int(cx + r.uniform(-60, 60)), int(cy + r.uniform(-10, 8))), int(rr), 1.0, -1)
    cl = cv2.GaussianBlur(cl, (0, 0), 3); cl = np.clip(cl, 0, 1)
    sky = sky * (1 - 0.7 * cl[..., None]) + 0.7 * cl[..., None] * np.asarray((0.98, 0.98, 1.0), np.float32)
    sky[el < 0] = (0.62, 0.7, 0.66)
    return sky


# ------------------------------------------------------------------ geometry helpers
BNC = [0.0, 0.0]                                  # current deck bounce: mode-1 and mode-2 amplitude in metres (set by render)
XB = 3.0                                          # where the deck snaps: the far part swings down on this line


def ang(drop): return math.asin(min(1.0, (YD + 0.5) * drop / (X1 - XB)))


def deck_pt(x, y, z, drop):
    """Point in deck space (x along span, y height above deck, z across) -> world. Near part sags a little,
    the far part (x > XB) swings down into the river as `drop` goes 0 -> 1."""
    y = y + BNC[0] * math.sin(math.pi * min(max((x - X0) / (X1 - X0), 0), 1)) + BNC[1] * math.sin(2 * math.pi * min(max((x - X0) / (X1 - X0), 0), 1))   # deck bounce (mode 1 + 2)
    a0 = math.atan(0.5 * drop / (XB - X0))                                          # near part dips 0.5 m at the break
    def rot(px, py, ox, oy, a): dx, dy = px - ox, py - oy; return ox + dx * math.cos(a) + dy * math.sin(a), oy - dx * math.sin(a) + dy * math.cos(a)
    if x <= XB: X_, Y_ = rot(x, YD + y, X0, YD, a0)
    else:
        bx, by = rot(XB, YD, X0, YD, a0); X_, Y_ = rot(x - XB + bx, by + y, bx, by, a0 + ang(drop))
    return np.array([X_, Y_, z])


def chain_pts(z, drop, n=40):
    """Main chain from tower top to tower top; once the far end breaks loose it hangs from the near tower to the deck end."""
    A = np.array([-TX, TH, z]); B0 = np.array([TX, TH, z]); Bd = deck_pt(X1, 0.6, z, drop)
    B = B0 * (1 - min(1, drop * 1.6)) + Bd * min(1, drop * 1.6)
    pts = []
    for i in range(n + 1):
        t = i / n; P = A * (1 - t) + B * t
        sag = (TH - CH_LOW) * 4 * t * (1 - t) * (1 - 0.7 * min(1, drop * 1.6))
        P = P - np.array([0, sag, 0]); P[1] = max(P[1], 0.15); pts.append(P)
    return pts


def ribbon(F, tex, A, B, width):
    """Flat strip from A to B, `width` metres wide, turned to face the camera."""
    A, B = np.asarray(A, float), np.asarray(B, float); u = B - A; view = (A + B) / 2 - F.cam.C
    side = np.cross(u, view); n = np.linalg.norm(side)
    if n < 1e-9: return
    side = side / n * width / 2
    F.plane(tex, A - side, u / tex.w, 2 * side / tex.h)


def box(F, items, c, half, tex_x, tex_z, cam):
    """Stone box (tower): faces that point to the camera, as painter items."""
    c = np.asarray(c, float); hx, hy, hz = half
    faces = [(np.array([1, 0, 0]), tex_x), (np.array([-1, 0, 0]), tex_x), (np.array([0, 0, 1]), tex_z), (np.array([0, 0, -1]), tex_z)]
    for nrm, (t, s) in faces:
        ctr = c + nrm * np.array([hx, hy, hz])
        if np.dot(cam.C - ctr, nrm) <= 0: continue
        if nrm[0]:                                                   # yz face: u along -z*nx so the texture is not mirrored
            O = ctr + np.array([0, hy, hz * nrm[0]]); U = np.array([0, 0, -nrm[0]]) * s; V = np.array([0, -1, 0]) * s
        else:
            O = ctr + np.array([-hx * nrm[2], hy, 0]); U = np.array([nrm[2], 0, 0]) * s; V = np.array([0, -1, 0]) * s
        g = 1.08 if np.dot(nrm, -SUN_L) > 0 else 0.7                                   # sun side bright, far side in shade
        items.append((np.linalg.norm(ctr - cam.C) + 0.5, lambda F, t=t, O=O, U=U, V=V, g=g: F.plane(t, O, U, V, gain=g)))
    top = c + np.array([0, hy, 0])
    if cam.C[1] > top[1]:
        t, s = T_['cap']; items.append((np.linalg.norm(top - cam.C) + 0.4, lambda F: F.plane(t, top + [-hx - 0.2, 0.01, -hz - 0.2], [s, 0, 0], [0, 0, s])))


# ------------------------------------------------------------------ people
STAND = 1.5


_FXC = {}


def person(F, costume, pose, P, cam, angle=0.0):
    pose = dict(pose); fx = tuple(pose.pop('fx', ()))
    if fx:                                                                           # wink etc. drawn on the sprite (cockpit fx module)
        import rio_3d_cockpit_fx as FX
        S.milo_sprite(S.COST[costume], **pose); ck = (S.LAST_KEY[0], fx)
        if ck not in _FXC: _FXC[ck] = FX.fx_sprite(S.COST[costume], pose, (1, 1, 1), fx)[:2]
        sp, anc = _FXC[ck]
    else: sp, anc = S.milo_sprite(S.COST[costume], **pose)
    ref, _ = S.milo_sprite(S.COST[costume], hold='rifle', arm_r=(-75, 0.55, 0.25))
    h = STAND * sp.h / ref.h
    if P[1] > 0.3 and abs(angle) < 8: F.cast_shadow(sp, anc, list(P), h, sun=SHADOW_DIR, stretch=0.9, strength=0.42)   # long soft shadow on the deck
    F.billboard(sp, anc, list(P), h, angle=angle)


MARCH = [dict(hold='rifle', arm_r=(-75, 0.55, 0.25), legs=(-0.12, 0.12)), dict(hold='rifle', arm_r=(-75, 0.55, 0.25), legs=(0.12, -0.12))]
SCARED = [dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2), legs=(-0.15, 0.15)),
          dict(eyes='wide', mouth='O', arm_l=(150, 0.8, 0.2), arm_r=(35, 0.8, 0.2), legs=(0.15, -0.15))]


def troop(front=9.0, rows=18, gap=0.85, cols=(-1.35, -0.45, 0.45, 1.35), rio=(0, 2)):
    out = []
    for i in range(rows):
        for j, z in enumerate(cols):
            out.append(dict(x=front - i * gap, z=z, row=i, rio=(i, j) == rio))
    return out


# ------------------------------------------------------------------ render
def render(cam, drop=0.0, step=0, rio_pose=None, troops=None, splash=None, focus=10.0, ap=0.6, bounce=(0.0, 0.0), glow=None,
           extras=(), pose_fn=None, hide_chain=None, grade=True):
    """bounce = (mode-1, mode-2) deck lift in metres; glow = wave position 0..1 along the deck (resonance glow) or None;
    extras = [(world point, fn(F))] props sorted with everything else; pose_fn(sd) -> (pose, costume) overrides people."""
    BNC[0], BNC[1] = bounce
    RL.CHARS.clear(); F = Frame(cam); F.sky(T_['day'], gain=0.98)
    t, s = T_['far']; F.plane(t, [-210, 40, -170], [s, 0, 0], [0, -s, 0], gain=0.95)
    t, s = T_['water']; F.plane(t, [-15.5, 0, -200], [s, 0, 0], [0, 0, s])
    t, s = T_['grass']; F.plane(t, [-120.5, YD, -200], [s, 0, 0], [0, 0, s]); F.plane(t, [120.5, YD, -200], [-s, 0, 0], [0, 0, s])
    t, s = T_['bank']
    for sx in (-1, 1):
        if (cam.C[0] - sx * 15.5) * -sx > 0: F.plane(t, [sx * 15.5, YD, -200], [0, 0, s], [0, -s, 0])
    items = []
    add = lambda d_, fn: items.append((d_, fn))
    dist = lambda P: float(np.linalg.norm(np.asarray(P, float) - cam.C))
    for sx in (-1, 1): box(F, items, [sx * TX, (TH + YD) / 2, 0], [TT, (TH - YD) / 2, TZ], T_['tower_x'], T_['tower_z'], cam)
    k_ = (TH - YD) / -SUN_L[1]; off = np.array([SUN_L[0], 0, SUN_L[2]]) * k_            # towers' long shadows on the bank
    for sx in (1,):                                                                    # near-bank tower's shadow would float over the river: far bank only
        base = np.array([sx * TX - TT, YD + 0.02, -TZ])
        F.plane(T_['tower_sh'], base, np.array([2 * TT, 0, 0]) / T_['tower_sh'].w, (off + np.array([0, 0, 2 * TZ])) / T_['tower_sh'].h)
    for k, (tx, tz) in enumerate(((-24, -9), (-34, -4), (-22, -16), (23, -8), (30, -12), (36, -2), (-40, -2), (26, -20))):
        P = [tx, YD, tz]; add(dist(P), lambda F, P=P, k=k: F.billboard(*T_['tree%d' % (k % 3)], P, 6.5 + (k % 3)))
    deck = lambda x, y, z: deck_pt(x, y, z, drop)
    cuts = [X0, XB, X1] if not any(bounce) else sorted(set([X0, XB, X1] + list(np.linspace(X0, X1, 13))))
    segs = list(zip(cuts[:-1], cuts[1:]))
    far_z, near_z = (-ZW, ZW) if cam.C[2] > 0 else (ZW, -ZW)
    # deck = floor: drawn right after the far railing / chain, before anyone standing on it
    pre = []
    for z in (far_z,):
        P = chain_pts(z * 1.2, drop); pre += [lambda F, A=A, B=B: ribbon(F, T_['chain'], A, B, 0.32) for A, B in zip(P[:-1], P[1:])]
        for xh in np.arange(X0 + 1.5, X1 - 1.0, 1.5):
            i = int(round((xh + TX) / (2 * TX) * 40)); top = P[min(40, max(0, i))]; bot = deck(xh, 0.0, z)
            pre.append(lambda F, A=top, B=bot: ribbon(F, T_['rod'], A, B, 0.06))
        for a_, b_ in segs:
            rt = T_['rail'][0]; k = (b_ - a_) / (X1 - X0)
            pre.append(lambda F, z=z, a_=a_, b_=b_, k=k: F.plane(T_['rail'][0], deck(a_, 1.15, z), (deck(b_, 1.15, z) - deck(a_, 1.15, z)) / (rt.w * k),
                                                         (deck(a_, 0, z) - deck(a_, 1.15, z)) / rt.h))
    for a_, b_ in segs:                                                             # deck in pieces (snaps at XB; bends when it bounces)
        t, s = T_['plank']; k = (b_ - a_) / (X1 - X0); Od = deck(a_, 0, -ZW); Ux = (deck(b_, 0, -ZW) - Od) / (t.w * k); Vz = np.array([0, 0, 2 * ZW]) / t.h
        pre.append(lambda F, t=t, Od=Od, Ux=Ux, Vz=Vz: F.plane(t, Od, Ux, Vz))
        for zr in (-ZW, ZW):                                                            # railing shadows lying on the planks
            k_ = 1.15 / -SUN_L[1]; off = np.array([SUN_L[0], 0, SUN_L[2]]) * k_
            A0 = deck(a_, 0.01, zr); A1 = deck(b_, 0.01, zr); tip = off.copy(); tip[2] = np.clip(tip[2], -2 * ZW - zr, 2 * ZW - zr) if zr < 0 else min(tip[2], 0)
            if zr > 0 and SUN_L[2] > 0: continue                                         # near rail's shadow falls off the deck
            st_ = T_['rail_sh']; k2 = (b_ - a_) / (X1 - X0)
            pre.append(lambda F, st_=st_, A0=A0, A1=A1, tip=tip, k2=k2: F.plane(st_, A0 + tip, (A1 - A0) / (st_.w * k2), -tip / st_.h))
        ft, fs = T_['fascia']; Of = deck(a_, 0.0, near_z); Uf = (deck(b_, 0.0, near_z) - Of) / (ft.w * k); Vf = (deck(a_, -0.5, near_z) - Of) / ft.h
        pre.append(lambda F, ft=ft, Of=Of, Uf=Uf, Vf=Vf: F.plane(ft, Of, Uf, Vf))
    if glow is not None:                                                            # resonance: a warm glow running along the deck
        for a_, b_ in segs:
            xm = (a_ + b_) / 2; g_ = math.exp(-((xm - (X0 + glow * (X1 - X0))) / 4.0) ** 2) * 0.85 + 0.15
            gt = T_['glow']; Og = deck(a_, 0.02, -ZW); Ug = (deck(b_, 0.02, -ZW) - Og) / gt.w; Vg = np.array([0, 0, 2 * ZW]) / gt.h
            pre.append(lambda F, gt=gt, Og=Og, Ug=Ug, Vg=Vg, g_=g_: F.plane(gt, Og, Ug, Vg, gain=g_))
    deck_d = dist(deck(0, 0, 0)) + 40
    items.append((deck_d, lambda F: [fn(F) for fn in pre]))
    # near side: chain, hangers, railing, sorted with the soldiers
    P = chain_pts(near_z * 1.2, drop)
    for A, B in ([] if hide_chain else zip(P[:-1], P[1:])): add(dist((A + B) / 2) - 0.2, lambda F, A=A, B=B: ribbon(F, T_['chain'], A, B, 0.32))
    for xh in np.arange(X0 + 1.5, X1 - 1.0, 1.5):
        i = int(round((xh + TX) / (2 * TX) * 40)); top = P[min(40, max(0, i))]; bot = deck(xh, 0.0, near_z)
        add(dist(bot) - 0.3, lambda F, A=top, B=bot: ribbon(F, T_['rod'], A, B, 0.06))
    for x in np.arange(X0, X1, 3.0):                                                     # near railing in 3 m panels so people sort against it
        rt, _ = T_['rail']; seg = int(3.0 / 30.0 * rt.w)
        sub = T_['rail_seg']; A0 = deck(x, 1.15, near_z); A1 = deck(x + 3.0, 1.15, near_z); A2 = deck(x, 0, near_z)
        add(dist(deck(x + 1.5, 0.5, near_z)) - 0.15, lambda F, A0=A0, A1=A1, A2=A2: F.plane(sub, A0, (A1 - A0) / sub.w, (A2 - A0) / sub.h))
    a_deg = math.degrees(ang(drop)); rr = np.random.default_rng(7)
    for sd in (troops if troops is not None else troop()):
        P = deck(sd['x'], 0.0, sd['z']); tumble = 0.0
        if drop > 0.05:
            tumble = -rr.uniform(0, 22) * min(1, drop * 2) * (0.3 + 0.7 * (sd['x'] > XB))
        if sd['rio']: pose, cost = (rio_pose or MARCH[step % 2]), 'Rifleman'
        else: pose, cost = (SCARED[(sd['row'] + step) % 2] if drop > 0.05 else MARCH[(sd['row'] + step) % 2]), 'Soldier'
        if pose_fn: pose, cost = pose_fn(sd, pose, cost)
        bob = 0.04 * ((sd['row'] + sd.get('ph', 0) + step) % 2) if drop == 0 else 0.0
        P = P + np.array([0, bob, 0])
        add(dist(P), lambda F, P=P, pose=pose, cost=cost, an=-(math.degrees(ang(drop)) if sd['x'] > XB else 0.5 * drop) + tumble: person(F, cost, pose, P, cam, an))
    if splash:
        splash_fx(F, add, dist, splash, [X1 - 1.5, 0.0, 0.0])
    for P_, fn in extras: add(dist(P_), fn)
    for _, fn in sorted(items, key=lambda it: -it[0]): fn(F)
    if splash: spray_dots(F, splash, [X1 - 1.5, 0.0, 0.0])
    x = F.post(focus, ap, fog_col=(0.7, 0.8, 0.92), fog_d=220, fog_max=0.3)
    if not grade: return x
    sky_m = ~np.isfinite(F.z)
    x = np.where(sky_m[..., None], x, x * WARM)                                         # warm sunlight on everything lit
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sx, sy = -0.1 * W, -0.06 * H      # soft sun glow from the top-left corner (no beams)
    g = np.exp(-np.hypot(xx - sx, yy - sy) / (0.55 * H))[..., None] * np.asarray((1.0, 0.9, 0.7), np.float32)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - 0.32 * g)
    x = ricks_tone.grade(np.clip(x, 0, 1), 'day', k=0.35)                          # light grade: the full 'day' grade turned the blue sky grey-purple
    return ricks_tone.match_final(sb.finish(x, bloom=0.08, vig=0.12, warm=0.02, cool=0.0, grain=0.6), 'day', k=0.3)


def build():
    T_['day'] = pano_bridge()
    T_['water'] = water_tex(); T_['grass'] = grass_tex(); T_['far'] = far_tex()
    T_['bank'] = stone_tex(s=0.05, Wd=260.0, Hh=YD, col=(150, 136, 112))
    T_['tower_x'] = stone_tex(Wd=2 * TZ, Hh=TH - YD, arch=(TZ - ZW - 0.1, TZ + ZW + 0.1, 4.6))
    T_['tower_z'] = stone_tex(Wd=2 * TT, Hh=TH - YD)
    T_['cap'] = stone_tex(Wd=2 * TT + 0.4, Hh=2 * TZ + 0.4, col=(176, 156, 120))
    T_['plank'] = plank_tex(); T_['rail'] = rail_tex(); T_['fascia'] = fascia_tex()
    rt = T_['rail'][0]; seg = np.asarray(Image.fromarray(rt.pyr[0]).crop((0, 0, int(rt.w * 3 / 30), rt.h))); T_['rail_seg'] = Tex(seg)
    rs = np.asarray(T_['rail'][0].pyr[0]).copy(); rs[..., :3] = (20, 14, 40); rs[..., 3] = (rs[..., 3] * 0.32).astype(np.uint8); T_['rail_sh'] = Tex(rs)
    ts = np.zeros((64, 64, 4), np.uint8); ts[..., :3] = (20, 14, 40); ts[..., 3] = 80; T_['tower_sh'] = Tex(ts)
    T_['chain'] = chain_tex(); T_['rod'] = rod_tex(); T_['splash'] = splash_sprite()
    gl = np.zeros((32, 256, 4), np.uint8); gl[..., :3] = (255, 200, 80); gl[..., 3] = (225 * np.sin(np.linspace(0, np.pi, 32)) ** 0.6)[:, None].astype(np.uint8); T_['glow'] = Tex(gl)
    T_['foam'] = foam_ring(); T_['horse'] = [horse_cart(k) for k in range(2)]; T_['seat'] = swing_seat(); T_['sign'] = blank_sign()
    T_['dropl'] = droplet()
    for k in range(3): T_['tree%d' % k] = tree_sprite(k)


RIO_SCARED = dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2), legs=(-0.15, 0.15))
SHOTS = {
    'B1_wide_marching': lambda: render(Cam([-27.0, 7.5, 13.0], [2.0, 4.6, -1.0], 0, 50), drop=0.0, focus=28, ap=0.3),
    'B2_hook_bridge_falls': lambda: render(Cam([12.0, 1.6, 12.5], [8.0, 3.0, 0.0], -8, 60), drop=0.6, rio_pose=RIO_SCARED, focus=12, ap=0.5),
    'B3_rio_front_row': lambda: render(Cam([12.4, 4.5, 1.3], [9.0, 4.0, 0.9], 0, 50), drop=0.0, focus=3.5, ap=1.2, troops=troop(rio=(0, 3))),
    'B4_splash': lambda: render(Cam([10.0, 1.4, 12.0], [12.5, 1.2, 0.0], 4, 58), drop=1.0, rio_pose=RIO_SCARED, splash=1.0, focus=13, ap=0.5),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build(); ims = []
    for name in sys.argv[2:] or list(SHOTS):
        img = __import__('ricks_match').apply(SHOTS[name]())                         # colour match only: own sun light above (no ricks_light beams)
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        cv2.imwrite(os.path.join(out, 'bridge_sheet.jpg'), cv2.cvtColor(np.hstack([cv2.resize(i, (540, 960)) for i in ims]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

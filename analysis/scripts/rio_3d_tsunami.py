#!/usr/bin/env python3
"""Set E 'tsunami beach' for Rio Clips (pass 31). Stills only.

Story beats (hook rules from Ricks + Gus Tales top hits: one big, clean, epic image first, no text card):
  E1 hook   - Rio calmly licks an ice cream on the beach, a giant wave rising behind him (he has not noticed)
  E2 wide   - the sea has pulled far back: boats and fish on wet sand, people walk out to look (the real warning sign)
  E3 run    - everyone runs up the beach, the wave close behind
  E4 close  - Rio's face, wave shadow, spray
Tones per shot come from ricks_tone (hit medians): E1/E2 'day', E3/E4 'storm'. No words or names anywhere.
    python rio_3d_tsunami.py OUTDIR   -> E1..E4 stills + tsunami_sheet.jpg
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None          # no words on anything
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, milo_3d_day as DY, wardrobe as wd
import scene_builder as sb, ricks_tone, cam3d
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise

X0, X1, Z0, Z1 = -30.0, 30.0, -40.0, 80.0
DRY, WET, SEABED = 18.0, 34.0, 60.0          # z where dry sand ends, wet sand ends, exposed seabed ends (sea pulled back)

wd.COSTUMES.append(dict(name='Beach', main=(192, 94, 76), sec=(240, 232, 214), trousers=(176, 150, 112), detail='casual', hat='straw',
                        hat_col=(226, 200, 140), story='sea, beach, disasters'))
S.COST['Beach'] = wd.COSTUMES[-1]


# ---------------------------------------------------------------- ground + sea + wave
def beach_tex(sea_from, s=0.025):
    w, h = int((X1 - X0) / s), int((Z1 - Z0) / s); r = np.random.default_rng(4)
    zz = Z0 + (np.arange(h) + 0.5) * s
    img = np.zeros((h, w, 3), np.float32)
    dry, wet, bed = np.asarray((0.93, 0.82, 0.6)), np.asarray((0.66, 0.56, 0.44)), np.asarray((0.5, 0.46, 0.4))
    for i, z in enumerate(zz):
        if z < DRY: c = dry
        elif z < WET: c = dry + (wet - dry) * (z - DRY) / (WET - DRY)
        else: c = wet + (bed - wet) * min(1, (z - WET) / (SEABED - WET))
        img[i] = c
    img *= 0.92 + 0.16 * noise(h, w, 30, 2)[..., None]
    ys0 = int((DRY - Z0) / s)
    for y in range(ys0, h, 9):                                                                 # sand ripples on the wet part
        off = int(6 * math.sin(y * 0.05)); cv2.line(img, (0, y + off), (w, y - off), tuple(map(float, img[min(y, h - 1), w // 2] * 0.86)), 2)
    for _ in range(140):                                                                       # tide pools reflecting the sky
        z = r.uniform(WET - 6, SEABED); x = r.uniform(X0, X1); cx, cy = int((x - X0) / s), int((z - Z0) / s)
        cv2.ellipse(img, (cx, cy), (int(r.uniform(20, 110)), int(r.uniform(8, 40))), r.uniform(0, 180), 0, 360, (0.55, 0.72, 0.82), -1, cv2.LINE_AA)
    for _ in range(160):                                                                       # rocks + seaweed on the exposed seabed
        z = r.uniform(WET, SEABED); x = r.uniform(X0, X1); cx, cy = int((x - X0) / s), int((z - Z0) / s); rr = int(r.uniform(6, 26))
        if r.random() < 0.6: cv2.circle(img, (cx, cy), rr, (0.36, 0.34, 0.33), -1, cv2.LINE_AA); cv2.circle(img, (cx, cy), rr, (0.1, 0.08, 0.1), 2, cv2.LINE_AA)
        else: cv2.ellipse(img, (cx, cy), (rr * 2, rr // 2 + 2), r.uniform(0, 180), 0, 360, (0.26, 0.4, 0.22), -1, cv2.LINE_AA)
    for _ in range(40):                                                                        # towels on the dry sand
        z = r.uniform(-6, DRY - 4); x = r.uniform(-14, 14); cx, cy = int((x - X0) / s), int((z - Z0) / s)
        col = [(0.85, 0.3, 0.28), (0.25, 0.45, 0.7), (0.95, 0.8, 0.3), (0.3, 0.6, 0.5)][int(r.integers(4))]
        cv2.rectangle(img, (cx, cy), (cx + 36, cy + 72), col, -1); cv2.rectangle(img, (cx, cy), (cx + 36, cy + 72), (0.1, 0.08, 0.1), 2)
        for k in range(cy + 10, cy + 72, 18): cv2.line(img, (cx, k), (cx + 36, k), (0.96, 0.94, 0.9), 4)
    yp = int((-4 - Z0) / s); img[:yp] = (0.72, 0.7, 0.68); img[:yp] *= 0.92 + 0.14 * noise(yp, w, 20, 5)[..., None]    # promenade
    for y in range(0, yp, int(1.0 / s)): cv2.line(img, (0, y), (w, y), (0.56, 0.54, 0.52), 3)
    cv2.rectangle(img, (0, yp - 8), (w, yp + 8), (0.92, 0.9, 0.86), -1)
    ys = int((sea_from - Z0) / s)
    if ys < h:                                                                                 # water where the sea still is
        img[ys:] = (0.14, 0.42, 0.52); img[ys:] *= 0.9 + 0.2 * noise(h - ys, w, 12, 7)[..., None]
        for y in range(ys, h, 26): cv2.line(img, (0, y + int(8 * math.sin(y))), (w, y), (0.5, 0.78, 0.82), 3)
        cv2.rectangle(img, (0, ys), (w, ys + 30), (0.95, 0.97, 0.96), -1)                      # foam line on the shore
    return Tex(to_rgba(np.clip(grit(img, 0.05, 13), 0, 1.2))), s


def sea_tex(s=0.1):
    w, h = int(300 / s), int(300 / s); r = np.random.default_rng(6); img = np.zeros((h, w, 3), np.float32); img[:] = (0.1, 0.5, 0.82)
    img *= 0.9 + 0.15 * noise(h, w, 30, 3)[..., None]
    for _ in range(2500):                                                                          # flat white foam slashes (toon water)
        x, y = r.uniform(0, w), r.uniform(0, h); L = r.uniform(20, 90); a = r.uniform(-0.3, 0.3)
        cv2.line(img, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), (0.85, 0.96, 1.0), int(r.uniform(2, 5)), cv2.LINE_AA)
    return Tex(to_rgba(img)), s


def wave_tex(width=150.0, height=30.0, s=0.03, seed=2, base_y=0.0, light=1.0, haze=0.0):
    """One wave ridge, Ricks-style water (pass 33): rolling mountain-like crest line with uneven peaks, no outlines;
    pale crest -> bright blue face -> deep blue base; far ridges fade into sky haze; a few big soft lavender-white
    foam slashes instead of many small dots; soft crest band; big painterly light/dark patches."""
    w, h = int(width / s), int(height / s); r = np.random.default_rng(seed)
    xs = np.arange(w); u = xs / w
    prof = np.zeros(w)
    for _ in range(5 + seed % 3):                                                                  # uneven peaks (mountains)
        c, sg, hh = r.uniform(0.05, 0.95), r.uniform(0.05, 0.16), r.uniform(0.35, 1.0)
        prof = np.maximum(prof, hh * np.exp(-np.abs(u - c) / sg) ** 1.3)
    prof += 0.06 * np.abs(np.sin(u * 2 * math.pi * (6 + seed))) + 0.02 * np.sin(u * 2 * math.pi * 23 + seed)
    prof = cv2.GaussianBlur(prof.astype(np.float32).reshape(1, -1), (0, 0), 0.003 * w)[0]                # round the kinks a little
    crest = (0.04 + 0.42 * (1 - prof / prof.max())) * h
    sides = np.clip(np.minimum(xs, w - xs) / (0.12 * w), 0, 1); crest = crest + (1 - sides) ** 1.5 * 0.6 * h
    yy = np.arange(h)[:, None]; dy = (yy - crest[None, :]); body = dy >= 0
    t = np.clip(dy / (h * 0.85), 0, 1)[..., None]
    c_top, c_mid, c_bot = np.asarray((0.66, 0.9, 0.96)), np.asarray((0.15, 0.58, 0.86)), np.asarray((0.04, 0.22, 0.5))
    img = np.where(t < 0.22, c_top + (c_mid - c_top) * (t / 0.22), c_mid + (c_bot - c_mid) * ((t - 0.22) / 0.78)).astype(np.float32) * light
    img = img * np.ones((h, w, 1), np.float32)
    img *= 0.9 + 0.16 * noise(h, w, 160, seed + 4)[..., None]                                     # big painted patches
    img *= 0.97 + 0.05 * noise(h, w, 30, seed + 6)[..., None]
    slope = np.gradient(cv2.GaussianBlur(crest.astype(np.float32).reshape(1, -1), (0, 0), 0.012 * w)[0])  # lit / shadow side of each peak
    img *= 1 + np.clip(-slope * 6, -0.12, 0.12)[None, :, None] * np.exp(-np.clip(dy, 0, None) / (0.18 * h))[..., None]   # fades down the face (no flat panels)
    foam = np.zeros((h, w), np.float32)
    band = np.clip(1 - np.abs(dy - 0.02 * h) / (0.035 * h), 0, 1) ** 1.2 * (dy > -2); foam = np.maximum(foam, band * 0.85)
    for _ in range(max(3, int(w / 420))):                                                          # few big soft diagonal slashes
        x0 = r.uniform(0, w); y0 = crest[int(x0) % w] + r.uniform(0.0, 0.06) * h; L = r.uniform(0.2, 0.55) * h; sl = r.uniform(0.3, 0.8) * r.choice([-1, 1])
        th = r.uniform(0.012, 0.03) * h
        sl_ = np.zeros_like(foam); n = 80
        for k in range(n):                                                                          # tapered soft stroke (dense, no beads)
            q = k / (n - 1); xa, ya = x0 + sl * L * q + 0.03 * h * math.sin(q * 4), y0 + L * q
            cv2.circle(sl_, (int(xa), int(ya)), max(2, int(th * (1 - 0.8 * q))), float(0.8 * (1 - q ** 1.5)), -1, cv2.LINE_AA)
        foam = np.maximum(foam, sl_)
    foam = cv2.GaussianBlur(foam, (0, 0), max(3.0, 0.012 * h))
    foam = np.clip(foam, 0, 1)[..., None]
    img = img * (1 - foam) + foam * np.asarray((0.92, 0.93, 1.0)) * light
    if haze > 0:                                                                                   # atmospheric fade (far ridges)
        hz = haze * (1 - 0.5 * np.clip(dy / h, 0, 1))[..., None]
        img = img * (1 - hz) + np.asarray((0.72, 0.8, 0.88)) * light * hz
    alpha = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1.5)
    sp = np.zeros((h, w), np.float32)
    for _ in range(int(w / 60)):                                                                   # light soft spray mist on peaks
        x = int(r.uniform(0, w))
        if prof[x] / prof.max() < 0.6: continue
        cy = int(crest[x] - abs(r.normal(0, 0.03 * h))); rr = int(r.uniform(0.01, 0.025) * h)
        if cy > 0: cv2.circle(sp, (x, cy), rr, 0.5, -1, cv2.LINE_AA)
    sp = cv2.GaussianBlur(sp, (0, 0), 0.01 * h)
    img = img * (1 - sp[..., None]) + sp[..., None] * np.asarray((0.92, 0.94, 1.0)) * light; alpha = np.maximum(alpha, sp)
    return Tex(to_rgba(np.clip(img, 0, 1.2), (np.clip(alpha, 0, 1) * 255).astype(np.uint8))), s, width, height


def wave_layers():
    """Main wall + two smaller ridges in front (Ricks storm sea = stacked ridges, gives depth / parallax); far wall hazier."""
    return [wave_tex(160.0, 30.0, 0.03, 2, light=1.0, haze=0.28), wave_tex(150.0, 14.0, 0.025, 5, light=1.04, haze=0.12), wave_tex(140.0, 6.0, 0.02, 7, light=1.08)]


# ---------------------------------------------------------------- props
def boat():
    im = rgba(1600, 800); d = ImageDraw.Draw(im)
    d.polygon([(80, 330), (1500, 250), (1350, 620), (250, 700)], fill=(226, 90, 70), outline=K); d.line([(80, 330), (1500, 250), (1350, 620), (250, 700), (80, 330)], fill=K, width=14)
    d.polygon([(110, 360), (1480, 280), (1460, 330), (130, 420)], fill=(245, 240, 228))
    d.line([(700, 300), (560, 20)], fill=(120, 84, 56), width=26); d.line([(700, 300), (560, 20)], fill=K, width=4)
    d.rectangle([380, 470, 470, 520], fill=(250, 210, 80), outline=K, width=6)
    return crop_sprite(im)[0], (800, 690)


def fish():
    im = rgba(400, 200); d = ImageDraw.Draw(im)
    d.ellipse([40, 40, 300, 170], fill=(150, 170, 190), outline=K, width=8); d.polygon([(290, 105), (390, 40), (390, 170)], fill=(130, 150, 170), outline=K)
    d.ellipse([80, 80, 110, 110], fill=(250, 250, 250), outline=K, width=4); d.ellipse([88, 88, 102, 102], fill=K)
    return Tex(np.asarray(im)), (200, 175)


def crab():
    im = rgba(360, 260); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        for k in range(3): d.line([(180 + s * 60, 170), (180 + s * (130 + k * 15), 200 + k * 20)], fill=K, width=10)
        d.ellipse([180 + s * 120 - 45, 40, 180 + s * 120 + 45, 120], fill=(220, 70, 50), outline=K, width=8)
    d.ellipse([90, 100, 270, 220], fill=(220, 70, 50), outline=K, width=10)
    for s in (-1, 1): d.ellipse([180 + s * 30 - 16, 80, 180 + s * 30 + 16, 112], fill=(255, 255, 255), outline=K, width=5)
    return Tex(np.asarray(im)), (180, 250)


def tower():
    im = rgba(900, 1800); d = ImageDraw.Draw(im)
    for x0, x1 in ((180, 120), (720, 780)): d.line([(x0, 700), (x1, 1790)], fill=(240, 236, 226), width=40); d.line([(x0, 700), (x1, 1790)], fill=K, width=6)
    d.line([(150, 1200), (750, 1200)], fill=(240, 236, 226), width=30)
    d.rectangle([100, 360, 800, 720], fill=(232, 72, 60), outline=K, width=12); d.rectangle([180, 430, 720, 600], fill=(130, 180, 210), outline=K, width=8)
    d.polygon([(60, 380), (450, 180), (840, 380)], fill=(250, 246, 236), outline=K); d.line([(60, 380), (450, 180), (840, 380), (60, 380)], fill=K, width=12)
    d.line([(450, 180), (450, 20)], fill=K, width=10); d.polygon([(450, 20), (600, 60), (450, 100)], fill=(250, 200, 60), outline=K)
    return Tex(np.asarray(im)), (450, 1795)


def sandcastle():
    im = rgba(700, 520); d = ImageDraw.Draw(im); sc = (230, 196, 130)
    d.rectangle([60, 260, 640, 500], fill=sc, outline=K, width=10)
    for x in (60, 270, 480): d.rectangle([x, 120, x + 160, 270], fill=sc, outline=K, width=10); [d.rectangle([x + k, 90, x + k + 40, 125], fill=sc, outline=K, width=6) for k in (0, 60, 120)]
    d.pieslice([300, 380, 400, 500], 180, 360, fill=(120, 96, 64)); d.line([(350, 120), (350, 20)], fill=K, width=6); d.polygon([(350, 20), (430, 40), (350, 60)], fill=(230, 70, 60))
    return Tex(np.asarray(im)), (350, 500)


def ball():
    im = rgba(300, 300); d = ImageDraw.Draw(im)
    for k, c in enumerate([(230, 70, 60), (250, 250, 245), (60, 120, 200), (250, 250, 245), (250, 200, 60), (250, 250, 245)]): d.pieslice([10, 10, 290, 290], k * 60, k * 60 + 60, fill=c)
    d.ellipse([10, 10, 290, 290], outline=K, width=10); d.ellipse([120, 120, 180, 180], fill=(250, 250, 245), outline=K, width=5)
    return Tex(np.asarray(im)), (150, 295)


def icecream():
    im = rgba(260, 520); d = ImageDraw.Draw(im)
    d.polygon([(40, 200), (220, 200), (130, 510)], fill=(220, 170, 100), outline=K); d.line([(40, 200), (220, 200), (130, 510), (40, 200)], fill=K, width=10)
    for k in range(4): d.line([(60 + k * 40, 210), (130 + k * 10, 470)], fill=(180, 130, 70), width=5)
    d.ellipse([20, 60, 240, 240], fill=(250, 200, 210), outline=K, width=10); d.ellipse([60, 10, 200, 140], fill=(250, 240, 220), outline=K, width=10)
    d.ellipse([150, 230, 190, 300], fill=(250, 200, 210), outline=K, width=6)                     # drip
    return Tex(np.asarray(im)), (130, 515)


def phone():
    im = rgba(120, 220); d = ImageDraw.Draw(im); d.rounded_rectangle([5, 5, 115, 215], 16, fill=(40, 40, 50), outline=K, width=6); d.rectangle([18, 20, 102, 190], fill=(140, 200, 240))
    return Tex(np.asarray(im)), (60, 215)


# ---------------------------------------------------------------- sun (pass 33)
SUN_POS = {}
def cam_key(cam): return tuple(np.round(cam.C, 2))


def sun_glow(x, pos=(0.9, 0.04), k=0.32, col=(1.0, 0.86, 0.62), disc=True):
    """Hits' sunny look: a warm light wash from the sun's corner (screen blend), lit areas warmer, bright parts bloom a bit."""
    h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]
    edge = not (0 <= pos[0] <= 1 and 0 <= pos[1] <= 1)
    pos = (float(np.clip(pos[0], -0.06, 1.06)), float(np.clip(pos[1], -0.06, 1.06)))   # off-screen sun: glow hugs that edge (hits do this)
    if edge: k = k * 1.25
    d = np.hypot((xx / w - pos[0]) * 0.56, yy / h - pos[1])
    g = (np.exp(-(d / 0.42) ** 2) * k + np.exp(-(d / 0.09) ** 2) * 0.35 * disc)[..., None] * np.asarray(col, np.float32)
    x0 = np.clip(x, 0, 1); Y0 = x0.mean(2, keepdims=True); c0 = x0.max(2, keepdims=True) - x0.min(2, keepdims=True)
    face = np.clip((Y0 - 0.7) / 0.12, 0, 1) * np.clip((0.18 - c0) / 0.08, 0, 1)           # white faces stay white (hits) under the sun
    x = 1 - (1 - x0) * (1 - g * (1 - face) - g.mean(2, keepdims=True) * 0.6 * face)
    Y = x.mean(2, keepdims=True); hi = np.clip((Y - 0.6) / 0.3, 0, 1)
    x = x * (1 + hi * np.asarray((0.04, 0.01, -0.04), np.float32))
    return np.clip(x + cv2.GaussianBlur(np.clip(x - 0.8, 0, 1), (0, 0), 18) * 0.6, 0, 1.0)


# ---------------------------------------------------------------- scene
T_ = {}


def build():
    DY.build()
    T_['beach_far'] = beach_tex(SEABED + 6); T_['beach_near'] = beach_tex(WET - 2); T_['sea'] = sea_tex(); T_['wave'] = wave_layers()
    T_['row'] = DY.facade_day(50.0, 4)
    for n, f in (('boat', boat), ('fish', fish), ('crab', crab), ('tower', tower), ('castle', sandcastle), ('ball', ball), ('ice', icecream), ('phone', phone)): T_[n] = f()
    T_['props'] = S.props_street(); T_['deck'] = S.props_deck()


RIO_C = np.array([0.0, 0.0, 2.0])


SUN_DIR = (-0.45, 0.62, 1.0)     # world direction toward the sun: far and to the left, mid-high


def render(cam, rio, wave_z=74.0, wave_h=1.0, near=False, focus=4.0, ap=1.0, situ='day', speed=0.0, spray=0, ice=True, run=False, sweat=False, rio_c=None, T=0.0, sun_dir=None):
    rc = np.asarray(rio_c if rio_c is not None else RIO_C, float)
    sd = sun_dir if sun_dir is not None else SUN_DIR
    sun_xy, sun_front = cam3d.sun_screen(cam, sd); sh_dir, sh_len = cam3d.sun_shadow(sd)
    rio_x = cam.proj(rc + [0, 1.4, 0])[0][0] / cam3d.W
    rio = dict(dict(side=float(np.round(np.clip((rio_x - sun_xy[0]) * 3, -1, 1) * 2) / 2) or 0.5), **rio)   # lit side faces the sun
    F = Frame(cam); F.sky(DY.PANO, gain=1.0 if situ == 'day' else 0.6)
    st, ss = T_['sea']; F.plane(st, [-200, -0.02, wave_z - 5], [ss, 0, 0], [0, 0, ss])
    bt, bs = T_['beach_near' if near else 'beach_far']; F.plane(bt, [X0, 0, Z0], [bs, 0, 0], [0, 0, bs])
    F.plane(T_['row'], [-14.0, 9, -45.0], [0, 0, 0.008], [0, -0.008, 0])                             # beachfront houses (left)
    F.plane(T_['row'], [14.0, 9, 5.0], [0, 0, -0.008], [0, -0.008, 0])
    for k, (wt, ws, wwid, whei) in enumerate(T_['wave']):                                                # main wall + ridges in front of it
        hh = whei * wave_h; zk = wave_z - k * 11.0
        F.plane(wt, [-wwid / 2 + k * 7.0, hh, zk], [ws, 0, 0], [0, -ws * wave_h, 0])
    items = []; SUN = sh_dir if situ == 'day' else None                                         # hits: sunny shots = long shadows toward camera
    def add(P, fn): items.append((np.asarray(P, float), fn))
    _bb = F.billboard
    def bill(tex, anchor, P, height, **kw):
        if SUN is not None and P[1] < 0.05: F.cast_shadow(tex, anchor, P, height, sun=SUN, stretch=sh_len)
        _bb(tex, anchor, P, height, **kw)
    F.billboard = bill
    bb = lambda key, P, h: add(P, lambda F, key=key, P=P, h=h: F.billboard(T_[key][0], T_[key][1], list(P), h))
    for px, pz in ((-10, -6), (10, -2), (-11, 4), (11, 10), (-12, 14)): add([px, 0, pz], lambda F, px=px, pz=pz: F.billboard(DY.PALM[0], DY.PALM[1], [px, 0, pz], 7.0))
    for P in ((-5.5, 0, 6.0), (6.0, 0, 9.0), (-3.0, 0, 13.0), (8.5, 0, 15.0)): add(P, lambda F, P=P: F.billboard(DY.UMB[0], DY.UMB[1], list(P), 2.4))
    bb('tower', (9.0, 0, 18.0), 4.6); bb('castle', (1.6, 0, 0.4), 0.42); bb('ball', (-1.8, 0, 3.4), 0.36)
    if not near:
        bb('boat', (-4.0, 0, 44.0), 2.6); bb('boat', (7.0, 0, 52.0), 2.4)
        for P in ((-1.0, 0, 38.0), (2.2, 0, 41.0), (4.4, 0, 36.0), (-6.5, 0, 40.0), (0.6, 0, 47.0)): bb('fish', P, 0.32)
        for P in ((3.0, 0, 30.0), (-2.6, 0, 33.0)): bb('crab', P, 0.28)
    else: bb('boat', (-6.0, 0, 18.0), 2.6)
    for P in ((-2.5, 0, 5.0), (3.5, 0, -1.0)): add(P, lambda F, P=P: F.billboard(T_['deck']['bucket'][0], T_['deck']['bucket'][1], list(P), 0.35))
    G = T_['deck']['gull']
    for P in ((-6, 9, 30), (4, 11, 36), (12, 8, 26)): add(P, lambda F, P=P: F.billboard(G[0], G[1], list(P), 0.7))
    if run:      # everyone runs toward the camera / up the beach
        for k, (kind, P) in enumerate((('red', (-2.2, 0, 4.5)), ('yellow', (1.8, 0, 5.5)), ('purple', (-4.5, 0, 8.0)), ('green', (3.8, 0, 9.0)), ('orange', (-0.8, 0, 11.0)),
                                       ('teal', (5.6, 0, 12.5)), ('navy', (-6.0, 0, 13.5)), ('grey', (2.0, 0, 15.0)), ('red', (-3.2, 0, 17.0)))):
            pose, _ = S.walk_pose(T + k * 0.23, amp=0.22); pose = dict(pose, arm_l=(130 + (k % 3) * 10, 0.8), arm_r=(50 - (k % 3) * 10, 0.8))
            add(P, lambda F, k_=kind, P=P, pose=pose: F.billboard(S.extra_sprite(k_, expr='shocked', **pose)[0], S.extra_sprite(k_, expr='shocked', **pose)[1], list(P), 1.5))
    else:        # curious people walk out onto the seabed, one films with a phone
        for kind, P, pose in (('green', (-1.5, 0, 30.0), dict(arm_r=(40, 0.8))), ('red', (1.0, 0, 31.0), S.talk_pose(0.3, 1)), ('yellow', (3.5, 0, 27.0), dict(arm_r=(10, 0.75))),
                              ('teal', (-4.0, 0, 26.0), S.walk_pose(0.4)[0]), ('purple', (5.5, 0, 34.0), dict(arm_l=(-100, 0.6))), ('orange', (-0.5, 0, 22.0), S.walk_pose(0.7)[0]),
                              ('grey', (-7.0, 0, 9.0), dict()), ('navy', (7.0, 0, 7.0), S.talk_pose(0.2, 2)), ('red', (-3.5, 0, 7.5), dict(arm_l=(-160, 0.6), arm_r=(-20, 0.6)))):
            add(P, lambda F, k_=kind, P=P, pose=pose: F.billboard(S.extra_sprite(k_, **pose)[0], S.extra_sprite(k_, **pose)[1], list(P), 1.5))
        bb('phone', (3.75, 1.05, 27.0), 0.16)
    spr, anc = S.milo_sprite(S.COST['Beach'], light=(1.0, 0.98, 0.96), **rio)
    add(rc, lambda F: (F.decal(S.contact_tex(), rc + [0, 0, 0.05], 0.95), F.billboard(spr, anc, list(rc), 1.75)))
    if ice: add(rc + [0, 0, -0.1], lambda F: F.billboard(T_['ice'][0], T_['ice'][1], list(rc + [0.5, 1.02, -0.1]), 0.3))
    if sweat: add(rc + [0, 0, -0.1], lambda F: F.billboard(DY.SWEAT[0], DY.SWEAT[1], list(rc + [0.33, 1.3, -0.1]), 0.13))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    if situ == 'storm':                                                                                  # rain like the hits' storm shots
        r = np.random.default_rng(11); C = cam.C; Q = np.c_[r.uniform(C[0] - 8, C[0] + 8, 2500), r.uniform(0, 9, 2500), r.uniform(C[2] + 1, C[2] + 30, 2500)]
        F.streaks(Q, np.array([0.08, -0.7, 0.05]), (0.85, 0.9, 1.0), 0.35, 1.0)
    if spray:
        r = np.random.default_rng(3); Q = np.c_[r.uniform(-12, 12, spray), r.uniform(0.2, 9, spray), r.uniform(rc[2] - 1, wave_z, spray)]
        F.dots(Q, (0.92, 0.96, 0.98), 0.8, 0.035)
    fog = (0.75, 0.84, 0.92) if situ == 'day' else (0.5, 0.58, 0.66)
    x = F.post(focus, ap, fog_col=fog, fog_d=110, fog_max=0.3)
    if situ == 'day': x = sun_glow(x, sun_xy, disc=sun_front, k=0.32 if sun_front else 0.2)
    if speed: x = DY.speed_lines(x, amt=speed)
    x = ricks_tone.grade(np.clip(x, 0, 1), situ, L_off=-3 if situ == 'day' else 0)
    return ricks_tone.match_final(sb.finish(x, bloom=0.25, vig=0.14, warm=0.03, cool=0.03, grain=0.7), situ)


SHOTS = {
    'E1_hook_wave_behind': dict(cam=Cam([0.3, 0.9, -1.6], [0.0, 5.5, 40.0], -3, 58), rio=dict(eyes='half', mouth='smile', look=0.6, arm_r=(35, 0.8)),
                                wave_z=74.0, wave_h=1.15, focus=3.6, ap=0.9, situ='day'),
    'E2_sea_pulled_back': dict(cam=Cam([-6.0, 8.5, -6.0], [2.0, 0.0, 34.0], 2, 56), rio=dict(eyes='open', mouth='O', look=0.6, brow=0.05, arm_r=(35, 0.8)),
                               wave_z=74.0, wave_h=0.6, focus=30.0, ap=0.3, situ='day', rio_c=[-1.0, 0, 8.0]),
    'E3_everyone_runs': dict(cam=Cam([0.6, 1.1, -2.8], [0.0, 4.0, 30.0], 4, 60), rio=dict(eyes='open', mouth='O', brow=0.16, arm_l=(140, 0.8), arm_r=(40, 0.8), legs=(-0.2, 0.2)),
                             wave_z=34.0, wave_h=1.0, near=True, focus=2.4, ap=1.0, situ='storm', speed=0.35, spray=700, ice=False, run=True, rio_c=[0.2, 0, 0.6]),
    'E4_closeup_rio': dict(cam=Cam([-0.15, 1.2, -1.0], [0.2, 2.1, 8.0], 1.5, 48), rio=dict(eyes='open', mouth='flat', look=0.7, slide=0.1, brows='one_up', arm_r=(35, 0.8)),
                           wave_z=30.0, wave_h=1.0, near=True, focus=1.9, ap=2.2, situ='storm', spray=500, sweat=True, rio_c=[0.0, 0, 1.0]),
}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build()
    ims = []
    for name, sh in SHOTS.items():
        a = {k: v for k, v in sh.items() if k not in ('cam', 'rio')}
        img = render(sh['cam'], sh['rio'], **a)
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    sheet = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims])
    cv2.imwrite(os.path.join(out, 'tsunami_sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

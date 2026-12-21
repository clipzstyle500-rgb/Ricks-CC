#!/usr/bin/env python3
"""Set C 'sunny street' + the hero car, for hook shots (pass 28).

Why (scene_inventory.csv, 380 Ricks shots):
  * ~60 % of shots are day / bright day, scene L ~50. Our sets A and B were both night (L 37-44).
  * Shot 1 of every hit = a character DOING something odd with a hero prop (pouring oil, aiming, painting a wall),
    moving from frame 1, first cut at ~1 s. Ours opened on Milo just standing.
  * Effects in 62 % of shots: sun flare, dust, sweat drops, speed lines, glows, smoke.
  * 1-2 hero props + ~2 set details per shot, in-world text in ~half the shots.
The car is a classic rear-engine sports coupe in the 911 style (round lamps, fastback). No maker logo or name.
    python milo_3d_day.py OUTDIR      -> still images of the hook shots (no video)
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
ImageDraw.ImageDraw.text = lambda *a, **k: None          # pass 29: no words / names on anything (user rule)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cam3d
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, crowd_kit as CK
import scene_builder as sb
import ricks_tone
SITUATION = 'day'
from milo_3d_sets import K, font, rgba, crop_sprite, pool, to_rgba, grit, noise

RED = (206, 28, 34); RED_D = (150, 14, 22); RED_L = (246, 92, 86); CHROME = (210, 214, 222); GLASS = (120, 170, 210)


# ---------------------------------------------------------------- the car
def _spline(pts, n=12):
    """Catmull-Rom through the points (smooth car body lines)."""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.asarray(P[k], float) for k in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(pts[-1])); return out


def car_side(col=RED, dk=RED_D, lt=RED_L):
    """Classic rear-engine coupe profile: lamps up on the front fenders, raked screen, long fastback to the tail."""
    w, h = 2000, 820; im = rgba(w, h); d = ImageDraw.Draw(im); g = 790; fw, rw = 410, 1560
    top = _spline([(60, 610), (48, 530), (85, 445), (160, 352), (290, 330), (390, 362), (640, 378), (860, 205), (1030, 152),
                   (1210, 162), (1500, 272), (1740, 392), (1885, 475), (1912, 570)])
    body = top + [(1890, 650), (130, 650)]
    d.polygon(body, fill=col); d.line(body + [body[0]], fill=K, width=12, joint='curve')
    hl = _spline([(95, 470), (170, 380), (300, 360), (400, 392), (640, 405), (1450, 410), (1760, 425), (1890, 500)])
    d.line(hl, fill=lt, width=28, joint='curve')                                                             # shoulder highlight
    d.polygon([(70, 600), (1905, 600), (1890, 650), (130, 650)], fill=dk)                                     # dark sill
    win = _spline([(690, 378), (868, 212), (1030, 176), (1205, 186), (1385, 282), (1455, 378)], 8)
    d.polygon(win, fill=GLASS); d.line(win + [win[0]], fill=K, width=10, joint='curve')
    d.line([(1140, 180), (1160, 380)], fill=K, width=16)                                                      # B pillar
    d.polygon([(745, 365), (880, 228), (950, 205), (820, 368)], fill=(205, 232, 250))                         # glint
    d.line([(680, 385), (690, 605)], fill=dk, width=8); d.line([(1400, 390), (1410, 570)], fill=dk, width=8)  # door cut
    d.rounded_rectangle([1250, 440, 1350, 460], 8, fill=CHROME, outline=K, width=4)
    d.polygon([(700, 330), (640, 300), (625, 352), (690, 368)], fill=col, outline=K)                         # mirror
    for k in range(6): d.line([(1640 + k * 28, 360 + k * 16), (1655 + k * 28, 392 + k * 16)], fill=dk, width=8)   # engine-lid louvres
    for cx, r, ex in ((fw, 160, 28), (rw, 168, 50)):                                                         # arches (wide rear hips) + wheels
        d.pieslice([cx - r - ex, g - 2 * r - ex - 20, cx + r + ex, g + 30], 180, 360, fill=(30, 24, 30))
        d.arc([cx - r - ex, g - 2 * r - ex - 20, cx + r + ex, g + 30], 180, 360, fill=K, width=10)
        d.ellipse([cx - r, g - 2 * r, cx + r, g], fill=(28, 26, 30), outline=K, width=10)
        d.ellipse([cx - r * 0.64, g - r - r * 0.64, cx + r * 0.64, g - r + r * 0.64], fill=CHROME, outline=K, width=8)
        for k in range(5):
            a = k * 2 * math.pi / 5 + 0.3; d.line([(cx, g - r), (cx + r * 0.58 * math.cos(a), g - r + r * 0.58 * math.sin(a))], fill=(140, 144, 154), width=26)
        d.ellipse([cx - 28, g - r - 28, cx + 28, g - r + 28], fill=(90, 94, 104), outline=K, width=4)
    d.ellipse([140, 338, 280, 430], fill=CHROME, outline=K, width=9); d.ellipse([175, 350, 282, 420], fill=(255, 250, 222))   # lamp on the fender
    d.rounded_rectangle([1835, 498, 1905, 540], 10, fill=(225, 40, 40), outline=K, width=6)                  # tail lamp
    d.rectangle([40, 565, 150, 605], fill=dk, outline=K, width=6); d.rectangle([1830, 565, 1918, 605], fill=dk, outline=K, width=6)
    return Tex(np.asarray(im)), (w / 2, g - 5)


def car_front(col=RED, dk=RED_D, lt=RED_L):
    w, h = 1700, 1000; im = rgba(w, h); d = ImageDraw.Draw(im); cx = w / 2
    for s in (-1, 1):                                                                                         # tyres
        d.rounded_rectangle([cx + s * 620 - 110, 700, cx + s * 620 + 110, 960], 40, fill=(28, 26, 30), outline=K, width=10)
    d.polygon([(cx - 760, 820), (cx - 790, 600), (cx - 640, 520), (cx + 640, 520), (cx + 790, 600), (cx + 760, 820)], fill=col, outline=K)
    d.line([(cx - 760, 820), (cx - 790, 600), (cx - 640, 520), (cx + 640, 520), (cx + 790, 600), (cx + 760, 820), (cx - 760, 820)], fill=K, width=12)
    d.polygon([(cx - 420, 390), (cx + 420, 390), (cx + 590, 540), (cx - 590, 540)], fill=GLASS, outline=K)    # low, wide windscreen
    d.line([(cx - 420, 390), (cx + 420, 390), (cx + 590, 540), (cx - 590, 540), (cx - 420, 390)], fill=K, width=12)
    d.polygon([(cx - 360, 405), (cx - 220, 405), (cx - 330, 525), (cx - 480, 525)], fill=(200, 230, 250))
    d.polygon([(cx - 420, 390), (cx + 420, 390), (cx + 370, 330), (cx - 370, 330)], fill=col, outline=K)      # roof edge
    d.polygon([(cx - 400, 560), (cx + 400, 560), (cx + 300, 720), (cx - 300, 720)], fill=lt, outline=K)       # low bonnet between the fenders
    for s in (-1, 1):                                                                                         # raised fenders + round lamps
        fx = cx + s * 560
        d.ellipse([fx - 200, 410, fx + 200, 800], fill=col, outline=K, width=12)                          # tall fender
        d.ellipse([fx - 125, 440, fx + 125, 660], fill=CHROME, outline=K, width=10)                         # upright lamp on top
        d.ellipse([fx - 98, 462, fx + 98, 640], fill=(255, 252, 228), outline=(150, 150, 160), width=6)
        d.ellipse([fx - 55, 490, fx - 10, 535], fill=(255, 255, 255))
        d.rounded_rectangle([fx - s * 40 - 70, 790, fx - s * 40 + 70, 830], 12, fill=(250, 170, 60), outline=K, width=5)
    d.rectangle([cx - 760, 840, cx + 760, 900], fill=dk, outline=K, width=10)                                 # bumper
    d.rounded_rectangle([cx - 200, 760, cx + 200, 840], 10, fill=(250, 250, 245), outline=K, width=6)
    d.text((cx - 150, 765), 'MILO 1', font=font(62), fill=K)
    return Tex(np.asarray(im)), (w / 2, h - 30)


# ---------------------------------------------------------------- day set textures
DAY = dict(x=6.0, z0=-14.0, z1=40.0, s=0.005)
PASTEL = [(236, 168, 136), (240, 206, 150), (206, 120, 96), (130, 180, 176), (244, 188, 146), (222, 146, 118)]   # pass 29: 2 families (warm + one teal), like the hits
SIGNS_DAY = ['GARAGE', 'GELATO', 'CAFE', 'SURF', 'PARTS', 'FLOWERS', 'RADIO']


def pano_day(pw=4096, ph=2048, sun_az=-35, sun_el=40):
    r = np.random.default_rng(9); el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180
    t = np.clip(el / 70, 0, 1)[:, None, None]
    sky = (np.asarray((0.72, 0.86, 1.0)) * (1 - t) + np.asarray((0.2, 0.5, 0.95)) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    sky[el < 0] = (0.55, 0.62, 0.7)
    sx, sy = (sun_az / 360 + 0.5) * pw, (0.5 - sun_el / 180) * ph
    pool(sky, sx, sy, 160, (1.0, 0.95, 0.7), 0.6); cv2.circle(sky, (int(sx), int(sy)), 40, (1.0, 1.0, 0.92), -1, cv2.LINE_AA)
    for k in range(18):                                                                       # puffy white clouds, crisp rim
        cx = r.uniform(0, pw); cy = (0.5 - r.uniform(8, 32) / 180) * ph; cl = np.zeros((ph, pw), np.uint8)
        for j in range(8):
            rr = int(r.uniform(30, 70)); cv2.circle(cl, (int(cx + r.normal(0, 90)), int(cy + r.normal(0, 14) - rr * 0.3)), rr, 255, -1, cv2.LINE_AA)
        cv2.rectangle(cl, (int(cx - 160), int(cy + 10)), (int(cx + 160), int(cy + 60)), 0, -1)
        m = cl.astype(np.float32)[..., None] / 255
        sky = sky * (1 - m) + np.asarray((0.98, 0.98, 1.0), np.float32) * m
        low = np.clip(m - np.roll(m, -18, 0), 0, 1); sky = sky * (1 - 0.1 * low)                 # light shade on the underside
        rim = cv2.morphologyEx(cl, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        sky = sky * (1 - rim * 0.6) + rim * 0.6 * np.asarray((0.55, 0.65, 0.85), np.float32)
    return np.clip(sky, 0, 1.2).astype(np.float32)


def floor_day():
    S_ = DAY; s = S_['s']; w = int(2 * S_['x'] / s); h = int((S_['z1'] - S_['z0']) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.36, 0.37, 0.42)
    img *= 0.95 + 0.1 * noise(h, w, 60, 3)[..., None]
    road = int(3.6 / s)
    for side in (-1, 1):                                                                       # pavements, kerbs
        xa = w // 2 + side * road; lo, hi = (0, xa) if side < 0 else (xa, w)
        img[:, lo:hi] = (0.82, 0.76, 0.66); img[:, lo:hi] *= 0.9 + 0.2 * noise(h, hi - lo, 20, 4 + side)[..., None]
        for r_ in range(0, h, int(0.5 / s)): cv2.line(img, (lo, r_), (hi, r_), (0.6, 0.55, 0.48), 3)
        for c_ in range(lo, hi, int(0.5 / s)): cv2.line(img, (c_, 0), (c_, h), (0.6, 0.55, 0.48), 3)
        cv2.line(img, (xa, 0), (xa, h), (0.95, 0.93, 0.9), 14); cv2.line(img, (xa - side * 10, 0), (xa - side * 10, h), (0.2, 0.2, 0.24), 6)
    for z in range(0, h, int(3.0 / s)):                                                        # dashed centre line
        cv2.rectangle(img, (w // 2 - 14, z), (w // 2 + 14, z + int(1.5 / s)), (0.98, 0.86, 0.3), -1)
    zc = int((6.0 - S_['z0']) / s)                                                             # zebra crossing
    for k in range(-6, 7): cv2.rectangle(img, (w // 2 + k * int(0.55 / s) - int(0.18 / s), zc), (w // 2 + k * int(0.55 / s) + int(0.18 / s), zc + int(2.2 / s)), (0.95, 0.95, 0.92), -1)
    for _ in range(12):                                                                        # a few oil stains
        x0, y0 = int(np.random.uniform(0.2, 0.8) * w), int(np.random.uniform(0, h)); cv2.ellipse(img, (x0, y0), (int(np.random.uniform(30, 90)), int(np.random.uniform(15, 40))), 0, 0, 360, (0.27, 0.27, 0.31), -1)
    return Tex(to_rgba(np.clip(grit(img, 0.04, 71), 0, 1.2)))


def facade_day(length, seed=0, flip=False, s=0.008):
    r = np.random.default_rng(seed); height = 9.0; w, h = int(length / s), int(height / s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0; k = seed
    while x < w:
        bw = int(r.uniform(5, 8) / s); top = int(r.uniform(0.0, 2.5) / s); c255 = PASTEL[k % len(PASTEL)]; k += 1
        d.rectangle([x, top, x + bw, h], fill=c255, outline=K, width=4)
        d.rectangle([x - 6, top - 14, x + bw + 6, top + 12], fill=tuple(int(v * 0.8) for v in c255), outline=K, width=3)
        shop_top = h - int(3.0 / s)
        for fy in range(top + int(0.8 / s), shop_top - int(1.4 / s), int(2.4 / s)):
            nwin = max(2, int(bw * s / 1.7))
            for j in range(nwin):
                wx = x + int((j + 0.5) * bw / nwin) - int(0.45 / s); ww, wh = int(0.9 / s), int(1.3 / s)
                d.rectangle([wx - 20, fy, wx - 4, fy + wh], fill=(70, 120, 90), outline=K, width=2)        # shutters
                d.rectangle([wx + ww + 4, fy, wx + ww + 20, fy + wh], fill=(70, 120, 90), outline=K, width=2)
                d.rectangle([wx, fy, wx + ww, fy + wh], fill=(130, 180, 220), outline=K, width=4)
                d.polygon([(wx + 6, fy + wh - 6), (wx + ww // 2, fy + 6), (wx + ww // 2 + 20, fy + 6), (wx + 26, fy + wh - 6)], fill=(205, 230, 248))  # sky glint
                d.line([(wx + ww // 2, fy), (wx + ww // 2, fy + wh)], fill=K, width=3)
                if r.random() < 0.35:
                    for q in range(6): d.ellipse([wx + q * ww // 6, fy + wh - 10, wx + q * ww // 6 + 24, fy + wh + 14], fill=[(230, 60, 80), (250, 210, 60), (60, 160, 80)][q % 3], outline=K)
        d.rectangle([x + int(0.3 / s), shop_top + int(0.9 / s), x + bw - int(0.3 / s), h - int(0.4 / s)], fill=(150, 200, 225), outline=K, width=5)
        acol = [(230, 70, 70), (40, 150, 130), (250, 190, 50), (90, 110, 200)][k % 4]
        aw = [(x + 10, shop_top + 40), (x + bw - 10, shop_top + 40), (x + bw + 10, shop_top + int(0.85 / s)), (x - 10, shop_top + int(0.85 / s))]
        d.polygon(aw, fill=acol, outline=K)
        for j in range(0, bw + 20, 60): d.line([(x + j, shop_top + 40), (x + j + 10, shop_top + int(0.85 / s))], fill=(252, 248, 240), width=16)
        name = SIGNS_DAY[k % len(SIGNS_DAY)]; f = font(int(0.55 / s)); tw = d.textlength(name, font=f); bx = x + bw / 2 - tw / 2
        d.rectangle([bx - 20, shop_top - 20, bx + tw + 20, shop_top + int(0.62 / s)], fill=(250, 248, 238), outline=K, width=4)
        d.text((bx, shop_top - 14), name, font=f, fill=(40, 40, 60))
        x += bw
    alpha = np.asarray(im)[..., 3].copy(); img = np.asarray(im)[..., :3].astype(np.float32) / 255
    img *= (0.88 + 0.12 * np.linspace(1, 0, h))[:, None, None]
    img[-int(0.3 / s):] *= np.linspace(1, 0.7, int(0.3 / s))[:, None, None]
    return Tex(to_rgba(np.clip(grit(img, 0.05, seed + 80), 0, 1.2), alpha))


def palm():
    im = rgba(1400, 3000); d = ImageDraw.Draw(im)
    pts = [(700 + 60 * math.sin(t / 3000 * 2.2), t) for t in range(400, 3000, 40)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): d.line([(x0, y0), (x1, y1)], fill=(150, 110, 70), width=90)
    for y in range(440, 3000, 90): d.arc([640 + 60 * math.sin(y / 3000 * 2.2), y - 20, 760 + 60 * math.sin(y / 3000 * 2.2), y + 30], 10, 170, fill=K, width=6)
    for k in range(9):
        a = math.radians(-180 + k * 22); ex, ey = 700 + 640 * math.cos(a), 420 + 300 * math.sin(a) + 200
        leaf = [(700, 420)] + [(700 + (ex - 700) * u, 420 + (ey - 420) * u - 260 * math.sin(u * math.pi)) for u in np.linspace(0.1, 1, 10)]
        d.line(leaf, fill=(50, 150, 70), width=80, joint='curve'); d.line(leaf, fill=K, width=6)
    return crop_sprite(im)[0], (700, 2990 - 0)


def umbrella_table():
    im = rgba(900, 1100); d = ImageDraw.Draw(im)
    d.pieslice([0, 0, 900, 500], 180, 360, fill=(240, 80, 80), outline=K, width=8)
    for k in range(1, 6): d.pieslice([0, 0, 900, 500], 180 + k * 30, 180 + k * 30 + 15, fill=(250, 245, 235))
    d.line([(450, 250), (450, 1080)], fill=K, width=16); d.ellipse([200, 760, 700, 840], fill=(250, 250, 245), outline=K, width=8)
    d.line([(450, 800), (450, 1090)], fill=K, width=20)
    return crop_sprite(im)[0], (450, 1095)


def cone():
    im = rgba(400, 560); d = ImageDraw.Draw(im)
    d.polygon([(200, 10), (300, 480), (100, 480)], fill=(250, 120, 30), outline=K); d.line([(200, 10), (300, 480), (100, 480), (200, 10)], fill=K, width=8)
    for y in (180, 330): d.polygon([(200 - (y - 10) * 0.213, y), (200 + (y - 10) * 0.213, y), (200 + (y + 50) * 0.213, y + 50), (200 - (y + 50) * 0.213, y + 50)], fill=(250, 250, 245))
    d.rectangle([20, 480, 380, 550], fill=(250, 120, 30), outline=K, width=8)
    return Tex(np.asarray(im)), (200, 552)


def sweat():
    im = rgba(120, 180); d = ImageDraw.Draw(im)
    d.polygon([(60, 0), (110, 110), (10, 110)], fill=(150, 210, 250)); d.ellipse([10, 70, 110, 170], fill=(150, 210, 250), outline=K, width=6)
    d.line([(60, 6), (110, 110)], fill=K, width=6); d.line([(60, 6), (10, 110)], fill=K, width=6); d.ellipse([35, 100, 55, 130], fill=(250, 250, 255))
    return Tex(np.asarray(im)), (60, 170)


def cloth():
    im = rgba(300, 220); d = ImageDraw.Draw(im); d.polygon([(10, 40), (280, 10), (290, 180), (30, 210)], fill=(250, 220, 80), outline=K); d.line([(10, 40), (280, 10), (290, 180), (30, 210), (10, 40)], fill=K, width=8)
    return Tex(np.asarray(im)), (150, 110)


# ---------------------------------------------------------------- screen-space effects
def sun_flare(x, cam, sun_dir, k=1.0):
    p, z = cam.proj(cam.C + np.asarray(sun_dir) * 1000)
    if z <= 0: return x
    ov = np.zeros((H, W), np.float32); sx, sy = p
    cv2.circle(ov, (int(sx), int(sy)), 160, 1.0, -1); ov = cv2.GaussianBlur(ov, (0, 0), 90) * 1.4
    cx, cy = W / 2, H / 2
    for f, r_, a in ():   # ghosts along the sun-centre line
        gx, gy = sx + (cx - sx) * f * 1.2, sy + (cy - sy) * f * 1.2
        cv2.circle(ov, (int(gx), int(gy)), r_, a, -1, cv2.LINE_AA)
    return x + k * ov[..., None] * np.asarray((1.0, 0.85, 0.55), np.float32)


def speed_lines(x, n=40, seed=0, amt=0.5):
    r = np.random.default_rng(seed); ov = np.zeros((H, W), np.float32)
    for _ in range(n):
        y = r.uniform(0.2, 0.9) * H; x0 = r.uniform(-200, W); L = r.uniform(200, 700)
        cv2.line(ov, (int(x0), int(y)), (int(x0 + L), int(y)), 1.0, int(r.uniform(2, 6)), cv2.LINE_AA)
    return x * (1 - amt * ov[..., None]) + amt * ov[..., None] * np.asarray((1.0, 1.0, 0.98), np.float32)


# ---------------------------------------------------------------- render one still
CAR_S = CAR_F = PANO = FLOOR = FL = FR = FB = PALM = UMB = SWEAT = CLOTH = None
SUN = np.array([math.sin(math.radians(-35)) * math.cos(math.radians(40)), math.sin(math.radians(40)), math.cos(math.radians(-35)) * math.cos(math.radians(40))])


def build():
    global CAR_S, CAR_F, PANO, FLOOR, FL, FR, FB, PALM, UMB, SWEAT, CLOTH
    CAR_S, CAR_F = car_side(), car_front(); PANO = pano_day(); FLOOR = floor_day()
    L = DAY['z1'] - DAY['z0']; FL = facade_day(L, 2); FR = facade_day(L, 5); FB = facade_day(2 * DAY['x'] + 6, 9)
    PALM, UMB, SWEAT, CLOTH = palm(), umbrella_table(), sweat(), cloth(); globals()['CONE'] = cone()


TRAFFIC = None
MAIN = 'Everyday'                      # dress changes by situation (as the hits do); green spiky hair on every look
MILO_C = np.array([-0.6, 0.0, 4.0]); CAR_C = np.array([2.1, 0.0, 4.4])
PROPS = None


def render_day(cam, milo, car='side', car_pos=None, focus=4.0, ap=1.5, extras=True, sweat_on=False, flare=0.8, speed=0.0, dust=False, T=0.0):
    global PROPS
    if PROPS is None: PROPS = S.props_street()
    F = Frame(cam); F.sky(PANO)
    _bb = F.billboard                                                               # pass 33: sun trick, long shadows on the street
    def _bill(tex, anchor, P, height, **kw):
        if P[1] < 0.05: F.cast_shadow(tex, anchor, P, height, sun=(0.55, -1.0))
        _bb(tex, anchor, P, height, **kw)
    F.billboard = _bill
    s, x, z0, z1 = DAY['s'], DAY['x'], DAY['z0'], DAY['z1']
    F.plane(FLOOR, [-x, 0, z0], [s, 0, 0], [0, 0, s])
    F.plane(FB, [-x - 3, 9, z1], [0.008, 0, 0], [0, -0.008, 0])
    F.plane(FL, [-x, 9, z0], [0, 0, 0.008], [0, -0.008, 0]); F.plane(FR, [x, 9, z1], [0, 0, -0.008], [0, -0.008, 0])
    items = []
    def add(P, fn): items.append((np.asarray(P, float), fn))
    for px, pz in ((-5.3, 2), (5.3, 9), (-5.3, 16), (5.3, 23), (-5.3, 30)): add([px, 0, pz], lambda F, P=(px, pz): F.billboard(PALM[0], PALM[1], [P[0], 0, P[1]], 6.5))
    for cp_ in ((-1.6, 0, -1.2), (-0.7, 0, -0.6), (3.3, 0, 1.0)): add(cp_, lambda F, P=cp_: F.billboard(CONE[0], CONE[1], list(P), 0.55))
    add([4.8, 0, 6.5], lambda F: F.billboard(UMB[0], UMB[1], [4.8, 0, 6.5], 2.3))
    add([-4.9, 0, 11.0], lambda F: F.billboard(UMB[0], UMB[1], [-4.9, 0, 11.0], 2.3))
    for name, P, h in (('mailbox', (-4.6, 0, 6.0), 1.15), ('bike', (4.7, 0, 3.0), 0.95), ('plant', (-5.6, 0, 8.4), 0.9), ('stand', (4.9, 0, 14.0), 1.9),
                       ('bench', (-5.2, 0, 19.0), 0.85), ('cat', (-1.9, 0, 7.5), 0.32), ('booth', (5.5, 0, 18.5), 2.5), ('plant', (5.6, 0, 11.5), 0.9)):
        add(P, lambda F, n=name, P=P, h=h: F.billboard(PROPS[n][0], PROPS[n][1], list(P), h))
    if extras:
        for kind, P, pose, h in (('green', (-4.2, 0, 8.6), S.talk_pose(T, 1), 1.55), ('red', (-3.6, 0, 9.0), S.talk_pose(T + 1, 2), 1.45),
                                 ('yellow', (4.3, 0, 10.0), S.walk_pose(T)[0], 1.55), ('teal', (3.9, 0, 15.5), dict(arm_r=(60, 0.8)), 1.5),
                                 ('orange', (-4.5, 0, 14.5), S.walk_pose(T + 0.3)[0], 1.5), ('grey', (-1.5, 0, 22.0), S.walk_pose(T + 0.6)[0], 1.5),
                                 ('purple', (4.6, 0, 6.6), dict(arm_l=(-100, 0.6), arm_r=(-80, 0.6)), 1.5), ('navy', (2.4, 0, 26.0), S.walk_pose(T + 0.9)[0], 1.5)):
            add(P, lambda F, k=kind, P=P, pose=pose, h=h: F.billboard(S.extra_sprite(k, **pose)[0], S.extra_sprite(k, **pose)[1], list(P), h))
    global TRAFFIC
    if TRAFFIC is None:
        TRAFFIC = dict(blue=CK.car((60, 120, 180)), white=CK.car((236, 236, 232)), taxi=CK.car((246, 196, 40)), green=CK.car((70, 150, 100)),
                       bus=CK.bus(), van=CK.van(), scooter=CK.scooter())
    for key, P, ln, hgt, dr in (('blue', (-2.9, 0, 12.0), 4.3, 1.45, 1), ('white', (-2.9, 0, 19.5), 4.3, 1.45, 1), ('green', (2.95, 0, 21.0), 4.3, 1.45, -1),
                                ('taxi', (1.4, 0, 23.0), 4.3, 1.45, -1), ('bus', (-1.6, 0, 27.0), 10.0, 3.1, 1), ('van', (1.7, 0, 33.0), 5.0, 2.3, -1),
                                ('scooter', (2.9, 0, 9.5), 1.8, 1.2, -1)):
        add(P, lambda F, k=key, P=P, ln=ln, hgt=hgt, dr=dr: CK.along(F, TRAFFIC[k][0], TRAFFIC[k][1], P, ln, hgt, dr))
    add((-3.9, 0, 13.5), lambda F: F.billboard(PROPS['bike'][0], PROPS['bike'][1], [-3.9, 0, 13.5], 0.95))   # pass 36: 9 vehicles in all
    cp = CAR_C if car_pos is None else np.asarray(car_pos, float)
    tex, anc, ln = (CAR_S[0], CAR_S[1], 1.3) if car == 'side' else (CAR_F[0], CAR_F[1], 1.3)
    add(cp, lambda F: (F.decal(S.contact_tex(), cp + [0, 0, 0.1], 4.6 if car == 'side' else 2.0), F.billboard(tex, anc, list(cp), ln)))
    spr, anc_m = S.milo_sprite(S.COST[MAIN], light=(1.0, 0.98, 0.96), **milo)
    add(MILO_C, lambda F: (F.decal(S.contact_tex(), MILO_C + [0, 0, 0.05], 0.95), F.billboard(spr, anc_m, list(MILO_C), 1.75)))
    if sweat_on: add(MILO_C + [0.3, 1.45, -0.1], lambda F: F.billboard(SWEAT[0], SWEAT[1], list(MILO_C + [0.3, 1.45, -0.1]), 0.13))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    if dust:
        rr = np.random.default_rng(4); P = cp + rr.uniform([-2.5, 0, -1], [2.5, 0.8, 1], (500, 3)); F.dots(P, (0.85, 0.78, 0.65), 0.25, 0.02)
    x = F.post(focus, ap, fog_col=(0.75, 0.82, 0.92), fog_d=90, fog_max=0.35)
    import rio_3d_tsunami as _ts; x = _ts.sun_glow(x, (0.1, 0.03), k=0.26)
    x = sun_flare(x, cam, SUN, flare)
    if speed: x = speed_lines(x, amt=speed)
    x = ricks_tone.grade(np.clip(x, 0, 1), SITUATION, L_off=-5)          # pass 30: match the hits' median 'day' tone
    return ricks_tone.match_final(sb.finish(x, bloom=0.25, vig=0.1, warm=0.06, cool=0.03, grain=0.7), SITUATION)


SHOTS = {   # the hook sequence (stills); hero = the car
    'C1_hook_low': dict(cam=Cam([0.2, 0.35, -0.3], [0.2, 0.75, 4.5], -3, 50), car='front', car_pos=[0.9, 0, 2.2],
                        milo=dict(eyes='open', mouth='smirk', look=-0.6, slide=-0.08, arm_r=(40, 0.8)), focus=2.6, ap=1.5),
    'C2_wide_street': dict(cam=Cam([-2.6, 1.7, -3.5], [0.2, 0.9, 5.0], 2, 52), car='side', milo=dict(eyes='open', mouth='grin', arm_l=(150, 0.75, 0.2), arm_r=(30, 0.8, 0.2)),
                           focus=8.5, ap=0.5),
    'C3_car_passes': dict(cam=Cam([-1.5, 0.9, 1.0], [1.0, 0.8, 5.5], -4, 46), car='side', car_pos=[1.6, 0, 6.2], milo=dict(eyes='open', mouth='O', brow=0.05),
                          focus=4.0, ap=1.2, speed=0.45, dust=True),
    'C4_closeup_sweat': dict(cam=Cam([-0.45, 1.35, 1.75], [-0.6, 1.3, 4.0], 1.5, 38), car='side', milo=dict(eyes='open', mouth='flat', look=0.8, slide=0.1, brows='one_up'),
                             focus=2.3, ap=2.0, sweat_on=True),
}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build()
    ims = []
    for name, sh in SHOTS.items():
        img = render_day(sh['cam'], sh['milo'], sh['car'], sh.get('car_pos'), sh['focus'], sh['ap'], sweat_on=sh.get('sweat_on', False),
                         speed=sh.get('speed', 0.0), dust=sh.get('dust', False))
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    sheet = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims])
    cv2.imwrite(os.path.join(out, 'day_hook_sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

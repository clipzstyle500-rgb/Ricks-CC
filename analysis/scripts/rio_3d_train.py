#!/usr/bin/env python3
"""Set D 'sunset train station' for Rio Clips (pass 29). Stills only.

Colour rules taken from 168 frames of the 14 hits (pass 29 colour check):
  * scene brightness L ~51 (p25-p75 39-63)       -> darker than our day set (63)
  * average saturation ~44 %                       -> richer than our day set (35 %)
  * top-3 hues cover ~79 % of coloured pixels      -> few colour families per scene, not a rainbow
  * strong overall colour cast (~17.5 Lab chroma)  -> every scene is graded warm / cool, ours had ~6
No words, names or letters anywhere in the scene (user rule).
    python rio_3d_train.py OUTDIR   -> D1..D4 stills + train_sheet.jpg
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None          # no words on anything
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, crowd_kit as CK
import scene_builder as sb
import ricks_tone
SITUATION = 'sunset'
from milo_3d_sets import K, rgba, crop_sprite, pool, to_rgba, grit, noise

MAROON = (118, 30, 40); MAROON_D = (80, 18, 28); CREAM = (236, 214, 170); BRICK = (170, 82, 56); IRON = (50, 62, 66)
Z0, Z1 = -12.0, 60.0                 # platform runs along +z
EDGE = 1.2                           # platform edge (x); track bed at y = -1.0 beyond it
RAIL_X = 3.0                         # track centre


# ---------------------------------------------------------------- sky + land
def pano_sunset(pw=4096, ph=2048, sun_az=8, sun_el=5):
    el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180
    stops = [(-90, (0.25, 0.18, 0.3)), (0, (1.0, 0.56, 0.4)), (6, (0.98, 0.6, 0.46)), (18, (0.9, 0.46, 0.5)), (40, (0.5, 0.36, 0.6)), (90, (0.16, 0.16, 0.36))]
    col = np.zeros((ph, 3), np.float32)
    for (e0, c0), (e1, c1) in zip(stops, stops[1:]):
        m = (el >= e0) & (el < e1); t = ((el[m] - e0) / (e1 - e0))[:, None]
        col[m] = np.asarray(c0) * (1 - t) + np.asarray(c1) * t
    sky = col[:, None, :] * np.ones((1, pw, 1), np.float32)
    sx, sy = (sun_az / 360 + 0.5) * pw, (0.5 - sun_el / 180) * ph
    pool(sky, sx, sy, 420, (1.0, 0.7, 0.5), 0.45); cv2.circle(sky, (int(sx), int(sy)), 46, (1.0, 0.96, 0.8), -1, cv2.LINE_AA)
    r = np.random.default_rng(3)
    for k in range(14):                                     # long flat sunset clouds, lit underside
        cx = r.uniform(0, pw); cy = (0.5 - r.uniform(9, 30) / 180) * ph; cl = np.zeros((ph, pw), np.uint8)
        for j in range(6): cv2.ellipse(cl, (int(cx + r.normal(0, 140)), int(cy + r.normal(0, 8))), (int(r.uniform(90, 220)), int(r.uniform(10, 22))), 0, 0, 360, 255, -1, cv2.LINE_AA)
        m = cl.astype(np.float32)[..., None] / 255
        sky = sky * (1 - m) + m * np.asarray((0.56, 0.28, 0.4), np.float32)
        low = np.clip(m - np.roll(m, -10, 0), 0, 1); sky = sky * (1 - low) + low * np.asarray((1.0, 0.68, 0.45), np.float32)
        rim = cv2.morphologyEx(cl, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        sky = sky * (1 - rim * 0.5) + rim * 0.5 * np.asarray((0.3, 0.2, 0.3), np.float32)
    for layer, (base, amp, colr) in enumerate(((3.5, 2.0, (0.52, 0.34, 0.46)), (1.8, 1.2, (0.36, 0.24, 0.34)))):   # far hills
        xs = np.arange(pw); hgt = base + amp * (np.sin(xs / pw * 2 * math.pi * 5 + layer) * 0.6 + np.sin(xs / pw * 2 * math.pi * 13 + 2 * layer) * 0.4)
        top = ((0.5 - hgt / 180) * ph).astype(int); hz = ph // 2 + 4
        for x_ in range(0, pw): sky[top[x_]:hz, x_] = colr
    return np.clip(sky, 0, 1.2).astype(np.float32)


def platform_tex(s=0.006):
    w, h = int((EDGE + 6.0) / s), int((Z1 - Z0) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.62, 0.56, 0.52); img *= 0.93 + 0.12 * noise(h, w, 40, 5)[..., None]
    for y in range(0, h, int(1.2 / s)): cv2.line(img, (0, y), (w, y), (0.45, 0.4, 0.38), 3)        # slabs
    for x in range(0, w, int(1.2 / s)): cv2.line(img, (x, 0), (x, h), (0.45, 0.4, 0.38), 3)
    xe = w - 1
    img[:, xe - int(0.25 / s):] = (0.9, 0.88, 0.82)                                                    # white edge stones
    img[:, xe - int(0.75 / s):xe - int(0.6 / s)] = (0.96, 0.78, 0.2)                                   # yellow safety line
    return Tex(to_rgba(np.clip(grit(img, 0.05, 11), 0, 1.2))), s


def trackbed_tex(s=0.006):
    w, h = int(7.0 / s), int((Z1 - Z0) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.42, 0.37, 0.36); img *= 0.85 + 0.3 * noise(h, w, 6, 9)[..., None]
    c = int((RAIL_X - EDGE) / s)
    for y in range(0, h, int(0.65 / s)): cv2.rectangle(img, (c - int(1.3 / s), y), (c + int(1.3 / s), y + int(0.24 / s)), (0.3, 0.22, 0.18), -1)
    for rx in (-0.72, 0.72):
        x = c + int(rx / s); cv2.rectangle(img, (x - 9, 0), (x + 9, h), (0.3, 0.3, 0.32), -1); cv2.line(img, (x - 3, 0), (x - 3, h), (1.0, 0.75, 0.5), 5)   # rails catch the sunset
    return Tex(to_rgba(np.clip(img, 0, 1.2))), s


def edge_face_tex(s=0.006):
    w, h = int((Z1 - Z0) / s), int(1.0 / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.5, 0.42, 0.4); img[: int(0.12 / s)] = (0.85, 0.83, 0.78)
    for x in range(0, w, int(0.4 / s)): cv2.line(img, (x, int(0.12 / s)), (x, h), (0.4, 0.33, 0.32), 3)
    img[int(0.12 / s):] *= np.linspace(1, 0.55, h - int(0.12 / s))[:, None, None]
    return Tex(to_rgba(img)), s


def station_tex(length, s=0.008):
    """Brick station front along the back of the platform: tall arched windows with warm light, doors, blank posters."""
    hgt = 7.0; w, h = int(length / s), int(hgt / s)
    im = Image.new('RGBA', (w, h), BRICK + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, h, 26):
        off = 0 if (y // 26) % 2 else 40
        for x in range(-off, w, 80): d.rectangle([x, y, x + 78, y + 24], outline=(130, 58, 42), width=2)
    d.rectangle([0, 0, w, int(0.5 / s)], fill=(120, 54, 40), outline=K, width=6)
    bay = int(4.0 / s)
    for k, x in enumerate(range(0, w, bay)):
        cx = x + bay // 2; ww = int(1.5 / s); top = int(1.2 / s); bot = h - int(0.6 / s)
        if k % 3 == 1:                                                                                  # double door
            d.rectangle([cx - ww // 2, top + int(1.6 / s), cx + ww // 2, h], fill=(60, 36, 30), outline=K, width=6)
            d.line([(cx, top + int(1.6 / s)), (cx, h)], fill=K, width=5)
            d.rectangle([cx - ww // 2 + 20, top + int(1.8 / s), cx - 20, top + int(3.0 / s)], fill=(255, 196, 110))
            d.rectangle([cx + 20, top + int(1.8 / s), cx + ww // 2 - 20, top + int(3.0 / s)], fill=(255, 196, 110))
        else:                                                                                           # arched window
            d.rectangle([cx - ww // 2, top + ww // 2, cx + ww // 2, bot], fill=(255, 186, 100), outline=K, width=6)
            d.pieslice([cx - ww // 2, top, cx + ww // 2, top + ww], 180, 360, fill=(255, 186, 100), outline=K, width=6)
            d.line([(cx, top), (cx, bot)], fill=K, width=5)
            for yy in range(top + ww // 2, bot, int(0.8 / s)): d.line([(cx - ww // 2, yy), (cx + ww // 2, yy)], fill=K, width=4)
            d.rectangle([cx - ww // 2 - 14, bot, cx + ww // 2 + 14, bot + 22], fill=CREAM, outline=K, width=4)
        if k % 3 == 2:                                                                                  # blank poster (no words)
            px = x + 20; d.rectangle([px, h - int(2.6 / s), px + int(0.9 / s), h - int(1.3 / s)], fill=(60, 110, 120), outline=K, width=4)
            d.ellipse([px + 30, h - int(2.4 / s), px + int(0.9 / s) - 30, h - int(1.8 / s)], fill=(250, 200, 120))
    img = np.asarray(im)[..., :3].astype(np.float32) / 255
    img *= (0.8 + 0.2 * np.linspace(0, 1, h))[:, None, None]
    return Tex(to_rgba(np.clip(grit(img, 0.05, 21), 0, 1.2))), s


def canopy_tex(length, width=6.5, s=0.01):
    w, h = int(width / s), int(length / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.17, 0.19, 0.22)
    for y in range(0, h, int(2.5 / s)): cv2.rectangle(img, (0, y), (w, y + int(0.18 / s)), (0.25, 0.27, 0.31), -1)
    for x in range(0, w, int(1.0 / s)): cv2.line(img, (x, 0), (x, h), (0.1, 0.16, 0.16), 4)
    img[:, -int(0.25 / s):] = (0.85, 0.8, 0.7)                                                           # valance edge, catches light
    return Tex(to_rgba(img)), s


def carriage_tex(n=4, s=0.008):
    """Side of a train: n carriages, maroon + cream band, windows with passengers' heads, doors, bogies."""
    car_len = 20.0; gap = 0.8; hgt = 4.0; w, h = int(n * (car_len + gap) / s), int(hgt / s)
    im = rgba(w, h); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
    ground = h; body_bot = h - int(0.9 / s); body_top = int(0.35 / s)
    for k in range(n):
        x0 = int(k * (car_len + gap) / s); x1 = x0 + int(car_len / s)
        d.rounded_rectangle([x0, body_top, x1, body_bot], 40, fill=MAROON, outline=K, width=8)
        d.rectangle([x0 + 8, body_top + int(0.9 / s), x1 - 8, body_top + int(1.05 / s)], fill=CREAM)       # cream lining
        d.rectangle([x0 + 8, body_bot - int(0.4 / s), x1 - 8, body_bot - int(0.3 / s)], fill=CREAM)
        d.chord([x0, body_top - int(0.35 / s), x1, body_top + int(0.5 / s)], 180, 360, fill=(70, 66, 70), outline=K, width=6)   # roof
        for j in range(9):
            wx = x0 + int((1.6 + j * 1.95) / s); ww = int(1.3 / s); wy = body_top + int(1.2 / s); wh = int(1.0 / s)
            if j in (0, 8):                                                                                  # doors at the ends
                d.rectangle([wx, body_top + int(0.6 / s), wx + int(0.9 / s), body_bot - 10], fill=MAROON_D, outline=K, width=6)
                d.rectangle([wx + 18, body_top + int(1.2 / s), wx + int(0.9 / s) - 18, body_top + int(2.0 / s)], fill=(255, 200, 120), outline=K, width=4)
                continue
            d.rounded_rectangle([wx, wy, wx + ww, wy + wh], 16, fill=(255, 196, 120), outline=K, width=6)
            if r.random() < 0.7:                                                                             # passenger silhouettes
                px = wx + int(r.uniform(0.3, 1.0) / s); d.ellipse([px - 34, wy + wh - 90, px + 34, wy + wh - 10], fill=(110, 70, 60))
                d.rectangle([px - 40, wy + wh - 30, px + 40, wy + wh], fill=(90, 56, 50))
        for bx in (x0 + int(3.0 / s), x1 - int(3.0 / s)):                                                    # bogies + wheels
            d.rectangle([bx - int(1.3 / s), body_bot, bx + int(1.3 / s), body_bot + int(0.35 / s)], fill=(40, 36, 40), outline=K, width=6)
            for wo in (-0.8, 0.8):
                cx = bx + int(wo / s); rr = int(0.45 / s)
                d.ellipse([cx - rr, ground - 2 * rr, cx + rr, ground], fill=(30, 28, 32), outline=K, width=6)
                d.ellipse([cx - rr // 3, ground - rr - rr // 3, cx + rr // 3, ground - rr + rr // 3], fill=(150, 140, 130))
    a = np.asarray(im).astype(np.float32); al = a[..., 3].copy()
    a[..., :3] *= (0.75 + 0.3 * np.linspace(1, 0, h))[:, None, None]
    return Tex(to_rgba(np.clip(grit(a[..., :3] / 255, 0.04, 31), 0, 1.2), al)), s, hgt


def loco_front():
    im = rgba(1400, 1700); d = ImageDraw.Draw(im)
    d.rounded_rectangle([140, 200, 1260, 1450], 260, fill=MAROON, outline=K, width=14)
    d.rounded_rectangle([280, 300, 1120, 700], 90, fill=(70, 100, 120), outline=K, width=12)                # windscreen
    d.polygon([(330, 650), (560, 330), (700, 330), (470, 650)], fill=(150, 180, 200))
    d.line([(700, 300), (700, 700)], fill=K, width=14)
    d.polygon([(140, 900), (700, 1150), (1260, 900), (1260, 1000), (700, 1250), (140, 1000)], fill=CREAM, outline=K)   # cream whisker stripe
    d.ellipse([560, 760, 840, 1040], fill=(255, 250, 220), outline=K, width=12)                             # headlight
    for x in (300, 1100): d.ellipse([x - 70, 1180, x + 70, 1320], fill=(255, 210, 140), outline=K, width=8)
    d.rectangle([160, 1450, 1240, 1560], fill=(40, 36, 40), outline=K, width=10)
    for x in (260, 1140): d.rounded_rectangle([x - 90, 1390, x + 90, 1500], 30, fill=(60, 56, 60), outline=K, width=8)   # buffers
    d.polygon([(250, 1560), (1150, 1560), (1300, 1690), (100, 1690)], fill=(50, 46, 50), outline=K)          # cow-catcher skirt
    return crop_sprite(im)[0], (700, 1690)


def column():
    im = rgba(160, 1800); d = ImageDraw.Draw(im)
    d.rectangle([55, 0, 105, 1800], fill=IRON, outline=K, width=6); d.rectangle([30, 1700, 130, 1800], fill=IRON, outline=K, width=6)
    d.polygon([(80, 60), (160, 0), (0, 0)], fill=IRON, outline=K)
    return Tex(np.asarray(im)), (80, 1798)


def hanging_lamp():
    im = rgba(300, 700); d = ImageDraw.Draw(im)
    d.line([(150, 0), (150, 420)], fill=K, width=8); d.polygon([(60, 520), (240, 520), (190, 420), (110, 420)], fill=IRON, outline=K)
    d.ellipse([90, 500, 210, 600], fill=(255, 230, 160), outline=K, width=6)
    return Tex(np.asarray(im)), (150, 700)


def clock():
    im = rgba(500, 900); d = ImageDraw.Draw(im)
    d.line([(250, 0), (250, 380)], fill=K, width=12)
    d.ellipse([20, 380, 480, 840], fill=(250, 244, 226), outline=K, width=16)
    for k in range(12):
        a = k * math.pi / 6; d.line([(250 + 180 * math.cos(a), 610 + 180 * math.sin(a)), (250 + 205 * math.cos(a), 610 + 205 * math.sin(a))], fill=K, width=10)
    d.line([(250, 610), (250, 470)], fill=K, width=14); d.line([(250, 610), (350, 640)], fill=K, width=12)
    return Tex(np.asarray(im)), (250, 900)


def suitcase():
    im = rgba(700, 560); d = ImageDraw.Draw(im)
    d.arc([230, 0, 470, 160], 180, 360, fill=K, width=28)
    d.rounded_rectangle([20, 80, 680, 540], 50, fill=(150, 96, 56), outline=K, width=14)
    for x in (180, 520): d.rectangle([x - 22, 80, x + 22, 540], fill=(110, 68, 40))
    for x in (110, 590): d.rounded_rectangle([x - 34, 90, x + 34, 140], 10, fill=(220, 180, 90), outline=K, width=6)
    return Tex(np.asarray(im)), (350, 560)


def trolley():
    im = rgba(1100, 800); d = ImageDraw.Draw(im)
    d.rectangle([60, 560, 1040, 620], fill=(60, 60, 64), outline=K, width=8)
    for x in (180, 920): d.ellipse([x - 70, 620, x + 70, 760], fill=(30, 30, 34), outline=K, width=8)
    d.line([(1040, 590), (1090, 260)], fill=K, width=16)
    for (x0, y0, x1, y1, c) in ((100, 340, 480, 560, (120, 80, 50)), (500, 280, 980, 560, (60, 90, 100)), (200, 150, 600, 340, (150, 110, 60))):
        d.rounded_rectangle([x0, y0, x1, y1], 30, fill=c, outline=K, width=10); d.rectangle([(x0 + x1) // 2 - 50, y0 - 30, (x0 + x1) // 2 + 50, y0 + 10], outline=K, width=10)
    return crop_sprite(im)[0], (550, 760)


def pigeon():
    im = rgba(300, 220); d = ImageDraw.Draw(im)
    d.ellipse([40, 70, 240, 200], fill=(130, 130, 150), outline=K, width=8); d.ellipse([170, 30, 270, 120], fill=(110, 110, 130), outline=K, width=8)
    d.polygon([(265, 70), (298, 82), (265, 92)], fill=(230, 170, 60), outline=K); d.ellipse([222, 58, 238, 74], fill=K)
    d.line([(120, 200), (110, 218)], fill=(220, 120, 80), width=8); d.line([(160, 200), (165, 218)], fill=(220, 120, 80), width=8)
    return Tex(np.asarray(im)), (150, 218)


# ---------------------------------------------------------------- effects + grade
def headlight_glare(x, cam, P, k=1.0):
    p, z = cam.proj(np.asarray(P, float))
    if z <= 0: return x
    ov = np.zeros((H, W), np.float32); sx, sy = int(p[0]), int(p[1])
    cv2.circle(ov, (sx, sy), 40, 1.0, -1, cv2.LINE_AA); ov = cv2.GaussianBlur(ov, (0, 0), 50) * 2.2
    st = np.zeros((H, W), np.float32); cv2.line(st, (sx - 900, sy), (sx + 900, sy), 1.0, 6, cv2.LINE_AA)   # anamorphic streak
    ov += cv2.GaussianBlur(st, (0, 0), 6) * 0.9
    return x + k * ov[..., None] * np.asarray((1.0, 0.92, 0.75), np.float32)


def speed_lines(x, n=36, seed=1, amt=0.45):
    r = np.random.default_rng(seed); ov = np.zeros((H, W), np.float32)
    for _ in range(n):
        y = r.uniform(0.15, 0.85) * H; x0 = r.uniform(-200, W); L = r.uniform(250, 800)
        cv2.line(ov, (int(x0), int(y)), (int(x0 + L), int(y)), 1.0, int(r.uniform(2, 5)), cv2.LINE_AA)
    return x * (1 - amt * ov[..., None]) + amt * ov[..., None] * np.asarray((1.0, 0.95, 0.88), np.float32)


def grade_sunset(x, cast=1.0):
    """Hits' scene grade: warm highlights, cool purple-teal shadows (split tone), richer colour."""
    x0 = x.copy(); Y = x.mean(2, keepdims=True)
    t = np.clip(Y / 0.9, 0, 1)
    warm = np.asarray((1.05, 0.93, 0.85), np.float32); cool = np.asarray((0.9, 0.88, 1.06), np.float32)
    x = x * (cool * (1 - t) + warm * t) ** cast
    Y = x.mean(2, keepdims=True); x = Y + (x - Y) * 1.25
    return S.face_keep(x0, x)


# ---------------------------------------------------------------- scene
T_ = {}


def build():
    T_['pano'] = pano_sunset(); T_['plat'] = platform_tex(); T_['bed'] = trackbed_tex(); T_['face'] = edge_face_tex()
    T_['stn'] = station_tex(Z1 - Z0); T_['can'] = canopy_tex(Z1 - Z0); T_['car'] = carriage_tex()
    T_['loco'] = loco_front(); T_['col'] = column(); T_['lamp'] = hanging_lamp(); T_['clock'] = clock()
    T_['case'] = suitcase(); T_['trol'] = trolley(); T_['pig'] = pigeon(); T_['props'] = S.props_street()


RIO_C = np.array([-0.2, 0.0, 4.0])
RIO = 'Traveller'


def render(cam, rio, train='front', train_z=26.0, focus=4.0, ap=1.5, case_up=False, speed=0.0, blur_train=0, glare=1.0, papers=False, rio_c=None):
    RIO_C = np.asarray(rio_c if rio_c is not None else globals()['RIO_C'], float)
    F = Frame(cam); F.sky(T_['pano'])
    _bb = F.billboard                                                               # pass 34: low sunset sun = long shadows (hits' trick)
    def _bill(tex, anchor, P, height, **kw):
        if P[1] < 0.05 and height < 3.0: F.cast_shadow(tex, anchor, P, height, sun=(-0.35, -1.0), stretch=1.5, strength=0.38)
        _bb(tex, anchor, P, height, **kw)
    F.billboard = _bill
    pt, ps = T_['plat']; F.plane(pt, [-6.0, 0, Z0], [ps, 0, 0], [0, 0, ps])
    bt, bs = T_['bed']; F.plane(bt, [EDGE, -1.0, Z0], [bs, 0, 0], [0, 0, bs])
    ft, fs = T_['face']; F.plane(ft, [EDGE, 0, Z0], [0, 0, fs], [0, -fs, 0])
    st, ss = T_['stn']; F.plane(st, [-6.0, 7.0, Z0], [0, 0, ss], [0, -ss, 0])
    ct, cs = T_['can']; F.plane(ct, [-6.0, 4.2, Z0], [cs, 0, 0], [0, 0, cs], gain=1.0)
    items = []
    def add(P, fn): items.append((np.asarray(P, float), fn))
    for z in np.arange(-8, Z1, 6.0):
        add([0.3, 0, z], lambda F, z=z: F.billboard(T_['col'][0], T_['col'][1], [0.3, 0, z], 4.25, facing=False))
        add([-2.0, 0, z + 3], lambda F, z=z: F.billboard(T_['lamp'][0], T_['lamp'][1], [-2.0, 3.45, z + 3], 0.8))
    add([-1.4, 0, 11.0], lambda F: F.billboard(T_['clock'][0], T_['clock'][1], [-1.4, 3.0, 11.0], 1.2))
    if train == 'side':
        tt, ts, th = T_['car']
        if blur_train:                                                                                     # motion: smear along the train
            a = tt.pyr[0].astype(np.float32); k = np.zeros((1, blur_train), np.float32) + 1.0 / blur_train
            a = cv2.filter2D(a, -1, k); al = a[..., 3:4]; a[..., :3] = a[..., :3] * 255 / np.maximum(al, 1); tt = Tex(np.clip(a, 0, 255).astype(np.uint8))
        F.plane(tt, [RAIL_X - 1.45, th - 1.0, train_z], [0, 0, ts], [0, -ts, 0])
    else:
        add([RAIL_X, -1.0, train_z], lambda F: F.billboard(T_['loco'][0], T_['loco'][1], [RAIL_X, -1.0, train_z], 4.3))
    P = T_['props']
    for name, Pp, h in (('bench', (-4.6, 0, 7.5), 0.85), ('bench', (-4.6, 0, 15.0), 0.85), ('plant', (-5.3, 0, 10.0), 0.9)):
        add(Pp, lambda F, n=name, Pp=Pp, h=h: F.billboard(P[n][0], P[n][1], list(Pp), h))
    add([-2.6, 0, 9.0], lambda F: F.billboard(T_['trol'][0], T_['trol'][1], [-2.6, 0, 9.0], 1.0))
    for pp in ((-0.9, 0, 2.6), (-1.3, 0, 3.1), (0.4, 0, 6.0)): add(pp, lambda F, pp=pp: F.billboard(T_['pig'][0], T_['pig'][1], list(pp), 0.22))
    for kind, Pp, pose, h in (('grey', (-4.6, 0, 7.42), dict(legs='sit', arm_l=(-112, 0.72, 0.22), arm_r=(-68, 0.72, 0.22)), 1.08),   # pass 41: sits on the bench (hits' waiting pose)
                              ('teal', (-4.5, 0, 14.92), dict(legs='sit', arm_l=(-112, 0.72, 0.22), arm_r=(-60, 0.6, 0.4)), 1.08),
                              ('yellow', (-2.05, 0, 8.7), dict(legs='crouch', arm_l=(-130, 0.55, 0.3), arm_r=(-50, 0.55, 0.3)), 1.0),   # crouches by the luggage trolley ('navy', (-3.2, 0, 12.0), dict(arm_r=(-20, 0.7)), 1.55),
                              ('orange', (-2.6, 0, 12.4), S.talk_pose(0.4, 2), 1.45), ('purple', (-1.2, 0, 17.0), S.walk_pose(0.3)[0], 1.5),
                              ('red', (-4.0, 0, 21.0), S.walk_pose(0.8)[0], 1.5), ('green', (-0.8, 0, 26.0), dict(arm_l=(-100, 0.6)), 1.5)):
        add(Pp, lambda F, k=kind, Pp=Pp, pose=pose, h=h: F.billboard(S.extra_sprite(k, **pose)[0], S.extra_sprite(k, **pose)[1], list(Pp), h))
    avoid = [(RIO_C[0], RIO_C[2], 1.6), (cam.C[0], cam.C[2], 2.0), (-2.6, 9.0, 0.8), (-4.6, 7.5, 1.0), (-4.6, 15.0, 1.0)] + [(0.3, z, 0.6) for z in np.arange(-8, Z1, 6.0)]
    CK.add_crowd(add, CK.crowd(20, (-4.8, 0.9, 1.0, 46.0), 21, mood='wait', avoid=avoid, gap=1.0))   # pass 36: busy platform (26 people in all)
    spr, anc = S.milo_sprite(S.COST[RIO], light=(1.0, 0.98, 0.96), **rio)
    add(RIO_C, lambda F: (F.decal(S.contact_tex(), RIO_C + [0, 0, 0.05], 0.95), F.billboard(spr, anc, list(RIO_C), 1.75)))
    if case_up: add(RIO_C + [0, 0, -0.05], lambda F: F.billboard(T_['case'][0], T_['case'][1], list(RIO_C + [0.0, 1.6, -0.08]), 0.46))
    else: add(RIO_C + [0.45, 0, 0], lambda F: F.billboard(T_['case'][0], T_['case'][1], list(RIO_C + [0.45, 0, 0]), 0.42))
    for Pp, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    if papers:
        r = np.random.default_rng(7); Q = RIO_C + r.uniform([-1.5, 0.3, -1], [1.5, 2.2, 2], (60, 3)); F.dots(Q, (0.95, 0.9, 0.8), 0.9, 0.03)
    x = F.post(focus, ap, fog_col=(0.95, 0.62, 0.45), fog_d=70, fog_max=0.4)
    if train == 'front' and glare: x = headlight_glare(x, cam, [RAIL_X, 1.4, train_z - 0.3], glare)
    if speed: x = speed_lines(x, amt=speed)
    x = ricks_tone.grade(np.clip(x, 0, 1), SITUATION)          # pass 30: match the hits' median tone for this situation
    return ricks_tone.match_final(sb.finish(x, bloom=0.3, vig=0.14, warm=0.05, cool=0.0, grain=0.7), SITUATION)


SHOTS = {
    'D1_hook_train_coming': dict(cam=Cam([0.9, 0.5, -0.3], [0.2, 1.4, 8.0], -4, 50), rio=dict(eyes='wide', mouth='O', look=0.7, brow=0.08, arm_l=(97, 1.05), arm_r=(83, 1.05)),
                                 train='front', train_z=24.0, focus=3.0, ap=1.0, case_up=True, rio_c=[0.45, 0, 2.6]),
    'D2_wide_platform': dict(cam=Cam([-3.4, 3.1, -4.5], [0.6, 0.6, 8.0], 2, 54), rio=dict(eyes='open', mouth='smirk', look=0.6, legs=((0.0, 0.0), (0.03, 0.15)), arm_l=(-135, 0.72, 0.2), arm_r=(-78, 0.72, 0.15)),
                             train='side', train_z=-6.0, focus=8.5, ap=0.45),
    'D3_train_rushes': dict(cam=Cam([-1.3, 1.0, 1.4], [1.5, 1.2, 6.0], -5, 46), rio=dict(eyes='open', mouth='grin', brow=0.1, arm_l=(150, 0.7), arm_r=(30, 0.7)),
                            train='side', train_z=-20.0, focus=3.0, ap=1.4, speed=0.4, blur_train=70),
    'D4_closeup_rio': dict(cam=Cam([-0.9, 1.25, 1.2], [-0.1, 1.2, 4.2], 1.5, 40), rio=dict(eyes='open', mouth='flat', look=0.8, slide=0.12, brows='one_up', arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1)),
                           train='side', train_z=-10.0, focus=2.4, ap=2.2, blur_train=40),
}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build()
    ims = []
    for name, sh in SHOTS.items():
        img = render(sh['cam'], sh['rio'], sh['train'], sh['train_z'], sh['focus'], sh['ap'], sh.get('case_up', False), sh.get('speed', 0.0),
                     sh.get('blur_train', 0), papers=sh.get('papers', False), rio_c=sh.get('rio_c'))
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    sheet = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims])
    cv2.imwrite(os.path.join(out, 'train_sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

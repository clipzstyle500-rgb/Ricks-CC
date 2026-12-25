#!/usr/bin/env python3
"""Textures, cut-outs and the two 3D sets for the Milo v2 clip (pass 26).
Set A 'street': night street, cobbles, lamp pools baked in, shop fronts, hanging signs, lamps, bins.
Set B 'deck':   ship deck in a storm, wet planks, rails, mast, swinging lantern, endless sea, lightning sky.
All shapes have a thin dark ink line, as the hits draw on their 3D sets (pass 24)."""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cam3d
from cam3d import Tex
import character_kit as ck, wardrobe as wd, head_shapes as hs, milo_animation as ma

FONT = ck.FONT; K = (22, 18, 26)
rng = np.random.default_rng(7)


def font(n): return ImageFont.truetype(FONT, n)


def rgba(w, h, col=(0, 0, 0, 0)): return Image.new('RGBA', (w, h), col)


def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed).random((max(2, h // s), max(2, w // s))).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)


def pool(img, cx, cy, r, col, k):
    """Add a soft light pool (baked lighting) to an RGB float image."""
    h, w = img.shape[:2]; y, x = np.ogrid[:h, :w]
    g = np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))).astype(np.float32)
    img += k * g[..., None] * np.asarray(col, np.float32)


def grit(img, k=0.12, seed=0):
    """Fine painted texture (pass 27: our frames had 70 % smooth-gradient pixels vs 39-57 % in the hits).
    Works on float 0-1 RGB or uint8 RGBA arrays."""
    u8 = img.dtype == np.uint8; x = img[..., :3].astype(np.float32) / (255 if u8 else 1)
    h, w = x.shape[:2]; r = np.random.default_rng(seed)
    n = (cv2.resize(r.random((h // 3 + 1, w // 3 + 1)).astype(np.float32), (w, h)) - 0.5) * 2
    n2 = (cv2.resize(r.random((h // 12 + 1, w // 12 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - 0.5) * 2
    x = x * (1 + k * n[..., None] + 0.6 * k * n2[..., None])
    sp = r.random((h, w)) < 0.004; x[sp] *= 0.75                                   # speckles / chips
    if u8:
        out = img.copy(); out[..., :3] = np.clip(x * 255, 0, 255).astype(np.uint8); return out
    return x


def to_rgba(img_f, alpha=None):
    a = np.full(img_f.shape[:2], 255, np.uint8) if alpha is None else alpha
    return np.dstack([np.clip(img_f * 255, 0, 255).astype(np.uint8), a])


def crop_sprite(im):
    """Crop a PIL RGBA sprite to its alpha box; return (Tex, anchor at bottom-centre)."""
    a = np.asarray(im)[..., 3]; ys, xs = np.nonzero(a > 4)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = np.asarray(im)[y0:y1, x0:x1].copy()
    return Tex(arr), arr


# =================================================================== skies (equirect panoramas, RGB float)
def pano_night(pw=4096, ph=2048, moon_az=-8, moon_el=24, top=(0.05, 0.07, 0.2), hor=(0.32, 0.22, 0.45), seed=1, storm=False):
    el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180
    t = np.clip(el / 60, 0, 1)[:, None, None]
    sky = (np.asarray(hor) * (1 - t) + np.asarray(top) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    sky[el < 0] = np.asarray(hor, np.float32) * 0.45
    az = ((np.arange(pw) + 0.5) / pw - 0.5) * 360
    if not storm:
        st = np.random.default_rng(seed).random((ph, pw)) > 0.9993
        st &= (el > 15)[:, None]; sky[st] = 0.85
    mx, my = (moon_az / 360 + 0.5) * pw, (0.5 - moon_el / 180) * ph
    pool(sky, mx, my, 70, (0.5, 0.55, 0.8), 0.55)
    # clouds: Ricks style = flat lit shapes with a crisp light rim line (pass 27), not soft blur
    for k in range(22 if storm else 12):
        cx = rng.uniform(0, pw); cy = (0.5 - rng.uniform(10, 40) / 180) * ph
        cl = np.zeros((ph, pw), np.uint8)
        for j in range(9):
            cv2.ellipse(cl, (int(cx + rng.normal(0, 130)), int(cy + rng.normal(0, 22))), (int(rng.uniform(70, 200) * (1.5 if storm else 1)), int(rng.uniform(26, 60) * (1.4 if storm else 1))), 0, 0, 360, 255, -1, cv2.LINE_AA)
        m = cl.astype(np.float32)[..., None] / 255
        col = np.asarray((0.2, 0.23, 0.33) if storm else (0.32, 0.38, 0.66), np.float32)
        sky = sky * (1 - m) + col * m
        sh = np.roll(m, 10, axis=0); sky = sky * (1 - 0.25 * np.clip(m - sh, 0, 1))                    # darker underside
        rim = cv2.morphologyEx(cl, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        top_lit = np.clip(m - np.roll(m, -8, axis=0), 0, 1)
        sky = sky * (1 - rim * 0.85) + rim * 0.85 * np.asarray((0.62, 0.66, 0.85) if storm else (0.78, 0.82, 1.0), np.float32)
        sky += top_lit * np.asarray((0.15, 0.17, 0.25), np.float32)
    if not storm:
        cv2.circle(sky, (int(mx), int(my)), 44, (0.98, 0.97, 0.9), -1, cv2.LINE_AA)
        for q in range(6): cv2.circle(sky, (int(mx + rng.normal(0, 16)), int(my + rng.normal(0, 16))), int(rng.uniform(4, 9)), (0.86, 0.86, 0.82), -1, cv2.LINE_AA)
    if not storm:                                                         # far city silhouette with lit windows
        base = int(ph * 0.5); x = 0
        while x < pw:
            bw = int(rng.uniform(30, 90)); bh = int(rng.uniform(15, 70))
            sky[base - bh:base + 2, x:x + bw] = (0.1, 0.08, 0.18)
            for _ in range(bw * bh // 160):
                wx, wy = x + rng.integers(2, max(3, bw - 3)), base - rng.integers(2, max(3, bh - 2))
                sky[wy:wy + 2, wx:wx + 2] = (1.0, 0.8, 0.45)
            x += bw
    return np.clip(grit(sky, 0.05, seed + 60), 0, 1.2).astype(np.float32)


def bolt(pano, az=-18, el=30, seed=3):
    p = pano.copy(); ph, pw = p.shape[:2]; r = np.random.default_rng(seed)
    x, y = (az / 360 + 0.5) * pw, (0.5 - el / 180) * ph; ln = np.zeros(p.shape[:2], np.float32)
    while y < ph * 0.5:
        nx, ny = x + r.normal(0, 14), y + r.uniform(8, 22); cv2.line(ln, (int(x), int(y)), (int(nx), int(ny)), 1, 3, cv2.LINE_AA); x, y = nx, ny
    glow = cv2.GaussianBlur(ln, (0, 0), 18)
    p += ln[..., None] * np.float32(1.2) + glow[..., None] * np.asarray((0.6, 0.7, 1.2), np.float32)
    return p


# =================================================================== set A: street
STREET = dict(x=4.5, z0=-16.0, z1=30.0, s=0.004)
FAC_S = 0.008   # metres; s = metres per floor texel
LAMPS_A = [(-3.5, -9.0), (3.5, -3.0), (-3.5, 4.0), (3.5, 11.0), (-3.5, 18.0), (3.5, 25.0)]
WARM = (1.0, 0.72, 0.4)


def floor_street():
    S = STREET; s = S['s']; w = int(2 * S['x'] / s); h = int((S['z1'] - S['z0']) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.15, 0.16, 0.24)
    n = noise(h, w, 40, 2)[..., None]; img *= 0.85 + 0.3 * n
    # cobbles: brick-laid rounded stones in the road, slabs on the pavements
    road = int((S['x'] - 1.6) / s)
    sw, sh = int(0.2 / s), int(0.14 / s)
    for r_ in range(0, h, sh):
        off = (r_ // sh % 2) * sw // 2
        for c_ in range(w // 2 - road - sw, w // 2 + road + sw, sw):
            x0 = c_ + off; v = rng.uniform(0.75, 1.2)
            col = (0.2 * v, 0.21 * v, 0.3 * v)
            cv2.rectangle(img, (x0 + 3, r_ + 3), (x0 + sw - 3, r_ + sh - 3), col, -1, cv2.LINE_AA)
            cv2.line(img, (x0 + 5, r_ + 5), (x0 + sw - 8, r_ + 5), (0.34 * v, 0.36 * v, 0.48 * v), 3, cv2.LINE_AA)  # wet top edge
    for side in (-1, 1):                                                  # pavements + kerb
        xa = w // 2 + side * road; xb = 0 if side < 0 else w
        lo, hi = min(xa, xb), max(xa, xb)
        img[:, lo:hi] = (0.27, 0.25, 0.3); img[:, lo:hi] *= 0.85 + 0.3 * n[:, lo:hi]
        for r_ in range(0, h, int(0.6 / s)): cv2.line(img, (lo, r_), (hi, r_), (0.12, 0.11, 0.16), 3)
        for c_ in range(lo, hi, int(0.6 / s)): cv2.line(img, (c_, 0), (c_, h), (0.12, 0.11, 0.16), 3)
        cv2.line(img, (xa, 0), (xa, h), (0.45, 0.42, 0.48), 10); cv2.line(img, (xa - side * 8, 0), (xa - side * 8, h), (0.05, 0.05, 0.08), 6)
    # tram rails down the middle (strong lines for parallax)
    for dx in (-0.55, 0.55):
        xr = int(w / 2 + dx / s); cv2.line(img, (xr, 0), (xr, h), (0.55, 0.55, 0.65), 7, cv2.LINE_AA); cv2.line(img, (xr + 6, 0), (xr + 6, h), (0.06, 0.06, 0.1), 4)
    # puddles
    for _ in range(26):
        px, pz = rng.uniform(-2.6, 2.6), rng.uniform(S['z0'], S['z1'])
        m = np.zeros((h, w), np.float32)
        cx, cy = int(w / 2 + px / s), int((pz - S['z0']) / s)
        for j in range(5): cv2.ellipse(m, (cx + int(rng.normal(0, 40)), cy + int(rng.normal(0, 20))), (int(rng.uniform(40, 120)), int(rng.uniform(20, 60))), rng.uniform(0, 180), 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
        img = img * (1 - 0.7 * m) + np.asarray((0.3, 0.32, 0.55), np.float32) * 0.7 * m
    for lx, lz in LAMPS_A:                                                # baked lamp light pools
        pool(img, w / 2 + lx * 0.85 / s, (lz - S['z0']) / s, 1.9 / s, WARM, 0.75)
        pool(img, w / 2 + lx * 0.85 / s, (lz - S['z0']) / s, 0.6 / s, (1, 0.85, 0.6), 0.5)
    pool(img, w / 2 + 0.3 / s, (2.0 - S['z0']) / s, 1.2 / s, WARM, 0.35)   # Milo's spot
    return Tex(to_rgba(np.clip(grit(img, 0.10, 11), 0, 1.3)))


BUILD_COLS = [(0.52, 0.2, 0.22), (0.16, 0.38, 0.4), (0.62, 0.48, 0.2), (0.36, 0.25, 0.48), (0.5, 0.3, 0.18), (0.24, 0.32, 0.5)]
SIGNS = ['HOTEL', 'PAWN', 'BAKERY', 'DINER', 'TICKETS', 'CLOCKS', 'BOOKS', 'TAILOR']


def facade(length, height=11.0, s=FAC_S, seed=0, lamps=(), z_from=0.0, flip=False):
    """A row of buildings: columns = metres along the street."""
    r = np.random.default_rng(seed); w, h = int(length / s), int(height / s)
    img = np.zeros((h, w, 3), np.float32); x = 0; k = seed
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    while x < w:
        bw = int(r.uniform(5.5, 9) / s); top = int(r.uniform(0.0, 3.5) / s)
        col = BUILD_COLS[k % len(BUILD_COLS)]; k += 1
        c255 = tuple(int(v * 255) for v in col)
        d.rectangle([x, top, x + bw, h], fill=c255, outline=K, width=4)
        for yy in range(top + 20, h, int(0.32 / s)): d.line([(x, yy), (x + bw, yy)], fill=tuple(int(v * 0.85) for v in c255), width=2)   # brick rows
        d.rectangle([x - 6, top - 14, x + bw + 6, top + 10], fill=tuple(int(v * 0.6) for v in c255), outline=K, width=3)                  # cornice
        fl = int(3.2 / s); shop_top = h - fl
        nwin = max(2, int(bw * s / 1.6))
        for fy in range(top + int(0.9 / s), shop_top - int(1.6 / s), int(2.6 / s)):
            for j in range(nwin):
                wx = x + int((j + 0.5) * bw / nwin) - int(0.45 / s); ww, wh = int(0.9 / s), int(1.4 / s)
                lit = r.random() < 0.45
                fill = (255, 196, 110) if lit else (40, 46, 78)
                d.rectangle([wx, fy, wx + ww, fy + wh], fill=fill, outline=K, width=4)
                d.line([(wx + ww // 2, fy), (wx + ww // 2, fy + wh)], fill=K, width=3); d.line([(wx, fy + wh // 2), (wx + ww, fy + wh // 2)], fill=K, width=3)
                if lit and r.random() < 0.5: d.rectangle([wx + 4, fy + 4, wx + ww // 2 - 2, fy + wh - 4], fill=(150, 70, 60))   # curtain
                d.rectangle([wx - 8, fy + wh, wx + ww + 8, fy + wh + 12], fill=(200, 200, 210), outline=K, width=2)
                if r.random() < 0.3:                                                               # flower box
                    d.rectangle([wx - 4, fy + wh + 12, wx + ww + 4, fy + wh + 40], fill=(120, 70, 40), outline=K, width=2)
                    for q in range(6): d.ellipse([wx + q * ww // 6, fy + wh - 8, wx + q * ww // 6 + 22, fy + wh + 14], fill=[(220, 60, 80), (250, 200, 60), (60, 150, 70)][q % 3], outline=K)
                elif r.random() < 0.15:                                                            # AC unit
                    d.rectangle([wx + ww // 4, fy + wh + 12, wx + ww * 3 // 4, fy + wh + 60], fill=(180, 184, 190), outline=K, width=3)
                    for q in range(4): d.line([(wx + ww // 4 + 6, fy + wh + 22 + q * 10), (wx + ww * 3 // 4 - 6, fy + wh + 22 + q * 10)], fill=(110, 110, 120), width=2)
        # shop front
        d.rectangle([x + 20, shop_top + 60, x + bw - 20, h], fill=(30, 26, 40), outline=K, width=4)
        sx0, sx1 = x + int(0.4 / s), x + bw - int(0.4 / s)
        d.rectangle([sx0, shop_top + int(0.9 / s), sx1, h - int(0.5 / s)], fill=(255, 205, 130), outline=K, width=5)  # lit window
        for j in range(1, 4): d.line([(sx0 + (sx1 - sx0) * j // 4, shop_top + int(0.9 / s)), (sx0 + (sx1 - sx0) * j // 4, h - int(0.5 / s))], fill=K, width=4)
        aw = [(x + 10, shop_top + 40), (x + bw - 10, shop_top + 40), (x + bw + 10, shop_top + int(0.8 / s)), (x - 10, shop_top + int(0.8 / s))]
        acol = [(200, 60, 60), (60, 140, 120), (230, 180, 60), (120, 80, 170)][k % 4]
        d.polygon(aw, fill=acol, outline=K)
        for j in range(0, bw + 20, 50): d.line([(x + j, shop_top + 40), (x + j + 10, shop_top + int(0.8 / s))], fill=(250, 240, 230), width=12)
        brick = tuple(int(v * 0.72) for v in c255); bh_, bw_ = int(0.16 / s), int(0.34 / s)       # outlined bricks
        for yy in range(top + 20, shop_top - 10, bh_):
            off = (yy // bh_ % 2) * bw_ // 2
            for xx in range(x + off, x + bw, bw_):
                if r.random() < 0.18: d.rectangle([xx + 2, yy + 2, xx + bw_ - 2, yy + bh_ - 2], fill=tuple(int(v * 1.12) for v in c255))
                d.line([(xx, yy), (xx, yy + bh_)], fill=brick, width=2)
        px_ = x + bw - int(0.25 / s)                                                                   # drainpipe
        d.rectangle([px_, top + 10, px_ + int(0.1 / s), h], fill=(70, 74, 84), outline=K, width=3)
        for yy in range(top + 60, h, int(1.2 / s)): d.rectangle([px_ - 6, yy, px_ + int(0.1 / s) + 6, yy + 14], fill=(50, 54, 62), outline=K, width=2)
        if r.random() < 0.6:                                                                           # fire escape zigzag
            fx0, fx1 = x + int(0.6 / s), x + int(3.4 / s)
            for fy in range(top + int(2.4 / s), shop_top - int(1.0 / s), int(2.6 / s)):
                d.rectangle([fx0, fy, fx1, fy + 10], fill=(30, 30, 36))
                for xx in range(fx0, fx1, 22): d.line([(xx, fy - int(0.8 / s)), (xx, fy)], fill=(30, 30, 36), width=3)
                d.line([(fx0, fy - int(0.8 / s)), (fx1, fy - int(0.8 / s))], fill=(30, 30, 36), width=4)
                d.line([(fx0 + 20, fy), (fx1 - 20, fy + int(2.6 / s))], fill=(30, 30, 36), width=8)
        for j in range(r.integers(1, 4)):                                                              # posters
            qx = x + int(r.uniform(0.3, max(0.4, bw * s - 1.2)) / s); qy = shop_top - int(r.uniform(1.4, 2.2) / s)
            pc = [(230, 200, 90), (220, 90, 80), (120, 180, 200), (240, 240, 230)][j % 4]
            d.rectangle([qx, qy, qx + int(0.7 / s), qy + int(1.0 / s)], fill=pc, outline=K, width=3)
            d.rectangle([qx + 12, qy + 14, qx + int(0.7 / s) - 12, qy + int(0.4 / s)], fill=tuple(v // 2 for v in pc))
            for l in range(3): d.line([(qx + 12, qy + int((0.55 + l * 0.12) / s)), (qx + int(0.6 / s), qy + int((0.55 + l * 0.12) / s))], fill=(40, 30, 30), width=4)
        name = SIGNS[k % len(SIGNS)]; f = font(int(0.55 / s))
        tw = d.textlength(name, font=f); bx = x + bw / 2 - tw / 2
        d.rectangle([bx - 20, shop_top - 10, bx + tw + 20, shop_top + int(0.62 / s)], fill=(28, 24, 34), outline=K)
        d.text((bx, shop_top - 4), name, font=f, fill=(255, 225, 150))
        x += bw
    alpha = np.asarray(im)[..., 3].copy()                  # sky shows above the roofs (v2 had a black band)
    img = np.asarray(im)[..., :3].astype(np.float32) / 255  # no mirroring: right-side text used to read backwards
    # baked light: darker up high, lamp glow near the ground, ambient occlusion at the base
    yy = np.linspace(0, 1, h)[:, None, None]
    img *= (0.45 + 0.55 * yy) ** 0.9
    for lz in lamps:
        u = (lz - z_from) / s
        if flip: u = w - u                                  # right wall runs the other way along z
        pool(img, u, h - 3.4 / s, 2.4 / s, WARM, 0.55)
    img[-int(0.3 / s):] *= np.linspace(1, 0.5, int(0.3 / s))[:, None, None]
    win = (img[..., 0] > 0.8) & (img[..., 2] < 0.6)                         # lit windows stay bright
    img[win] = np.maximum(img[win], np.array([1.0, 0.78, 0.45]))
    return Tex(to_rgba(np.clip(grit(img, 0.12, seed + 20), 0, 1.3), alpha))


def back_building(s=0.012):
    w, h = int(14 / s), int(13 / s); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([int(2 / s), int(4 / s), int(12 / s), h], fill=(70, 46, 90), outline=K, width=6)
    d.rectangle([int(5 / s), int(0.5 / s), int(9 / s), int(4.2 / s)], fill=(90, 60, 110), outline=K, width=6)       # clock tower
    cx, cy, r = int(7 / s), int(2.4 / s), int(1.4 / s)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 236, 190), outline=K, width=10)
    for i in range(12):
        a = i * math.pi / 6; d.line([(cx + 0.82 * r * math.cos(a), cy + 0.82 * r * math.sin(a)), (cx + 0.95 * r * math.cos(a), cy + 0.95 * r * math.sin(a))], fill=K, width=8)
    d.line([(cx, cy), (cx, cy - 0.7 * r)], fill=K, width=14); d.line([(cx, cy), (cx + 0.5 * r, cy)], fill=K, width=14)   # 2 o'clock... 3, close enough
    for fy in range(int(5.5 / s), h - int(2 / s), int(2.4 / s)):
        for j in range(4):
            wx = int((3 + j * 2.3) / s); lit = rng.random() < 0.5
            d.rectangle([wx, fy, wx + int(1 / s), fy + int(1.4 / s)], fill=(255, 196, 110) if lit else (36, 40, 70), outline=K, width=5)
    a = np.asarray(im).astype(np.float32); a[..., :3] *= np.linspace(0.6, 1.0, h)[:, None, None]
    return Tex(grit(a.astype(np.uint8), 0.1, 31))


def lamp_sprite():
    im = rgba(260, 1400); d = ImageDraw.Draw(im)
    d.rectangle([118, 300, 142, 1380], fill=(40, 44, 52), outline=K, width=4)
    d.rectangle([96, 1300, 164, 1400], fill=(36, 40, 48), outline=K, width=4)
    d.polygon([(70, 300), (190, 300), (170, 140), (90, 140)], fill=(255, 220, 150), outline=K)
    d.rectangle([80, 120, 180, 145], fill=(40, 44, 52), outline=K, width=4); d.polygon([(85, 120), (175, 120), (130, 70)], fill=(40, 44, 52), outline=K)
    a = np.asarray(im).astype(np.float32)
    g = np.zeros(a.shape[:2], np.float32); cv2.circle(g, (130, 220), 60, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 40)
    a[..., :3] = np.where(a[..., 3:4] > 0, a[..., :3], np.array([255, 200, 120], np.float32))
    a[..., 3] = np.maximum(a[..., 3], g * 150)
    return Tex(a.astype(np.uint8)), (130, 1400)


def bins_sprite():
    im = rgba(900, 620); d = ImageDraw.Draw(im)
    d.rectangle([40, 230, 420, 610], fill=(150, 100, 56), outline=K, width=8)          # crate
    for y in (300, 400, 500): d.line([(40, y), (420, y)], fill=(110, 70, 40), width=6)
    d.line([(40, 230), (420, 610)], fill=(110, 70, 40), width=14)
    d.text((110, 330), 'FISH', font=font(90), fill=(60, 36, 20))
    d.rounded_rectangle([470, 140, 820, 610], 30, fill=(60, 110, 90), outline=K, width=8)   # bin
    d.rectangle([450, 110, 840, 170], fill=(50, 90, 76), outline=K, width=8)
    for x in range(520, 800, 60): d.line([(x, 190), (x, 590)], fill=(40, 80, 64), width=8)
    d.rectangle([200, 120, 380, 230], fill=(170, 120, 70), outline=K, width=6)
    return Tex(np.asarray(im)), (450, 615)


def hanging_sign(text_, col):
    f = font(120); w = int(ImageDraw.Draw(rgba(1, 1)).textlength(text_, font=f)) + 120
    im = rgba(w + 40, 420); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w + 40, 26], fill=(40, 40, 48), outline=K, width=4)
    d.line([(60, 26), (60, 120)], fill=K, width=8); d.line([(w - 20, 26), (w - 20, 120)], fill=K, width=8)
    d.rounded_rectangle([20, 110, w + 20, 330], 24, fill=col, outline=K, width=10)
    d.text((80, 140), text_, font=f, fill=(255, 240, 200))
    a = np.asarray(im).astype(np.float32); g = np.zeros(a.shape[:2], np.float32); g[110:330, 20:w + 20] = 1
    a[..., :3] = np.where(g[..., None] > 0, np.minimum(a[..., :3] * 1.15, 255), a[..., :3])
    return Tex(a.astype(np.uint8)), (0, 0)


def ticket_sprite():
    im = rgba(1100, 640); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 1090, 630], 30, fill=(238, 214, 160), outline=K, width=12)
    for y in range(40, 620, 40): d.ellipse([1040, y, 1060, y + 20], fill=(150, 120, 80))
    d.line([(980, 20), (980, 620)], fill=(150, 120, 80), width=6)
    d.text((70, 60), 'PIER 9', font=font(200), fill=(150, 30, 40))
    d.text((80, 300), 'BOARD 2:00 AM', font=font(96), fill=(40, 30, 30))
    d.text((80, 430), 'ONE WAY  -  NO RETURN', font=font(60), fill=(90, 60, 50))
    d.rectangle([60, 540, 940, 560], fill=(150, 30, 40))
    return Tex(np.asarray(im)), (550, 640)


# =================================================================== set B: deck
DECK = dict(x=3.4, z0=-10.0, z1=16.0, s=0.006)


def floor_deck():
    S = DECK; s = S['s']; w = int(2 * S['x'] / s); h = int((S['z1'] - S['z0']) / s)
    img = np.zeros((h, w, 3), np.float32); pw = int(0.22 / s)
    for i, x in enumerate(range(0, w, pw)):
        v = rng.uniform(0.8, 1.15); img[:, x:x + pw] = (0.42 * v, 0.27 * v, 0.17 * v)
        for z in range(int(rng.uniform(0, 2) / s), h, int(rng.uniform(1.8, 3.2) / s)): cv2.line(img, (x, z), (x + pw, z), (0.12, 0.07, 0.05), 4)
        cv2.line(img, (x, 0), (x, h), (0.1, 0.06, 0.05), 5)
        cv2.line(img, (x + 8, 0), (x + 8, h), (0.6 * v, 0.45 * v, 0.33 * v), 2)
    n = noise(h, w, 30, 5)[..., None]; img *= 0.8 + 0.4 * n
    for _ in range(18):                                                     # wet patches reflecting the sky
        m = np.zeros((h, w), np.float32); cx, cy = int(rng.uniform(0, w)), int(rng.uniform(0, h))
        cv2.ellipse(m, (cx, cy), (int(rng.uniform(60, 200)), int(rng.uniform(80, 300))), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), 20)[..., None]; img = img * (1 - 0.5 * m) + np.asarray((0.3, 0.38, 0.55), np.float32) * 0.5 * m
    pool(img, w / 2 - 2.0 / s, (3.0 - S['z0']) / s, 1.8 / s, WARM, 0.8)     # lantern light
    pool(img, w / 2, (3.0 - S['z0']) / s, 1.4 / s, (0.5, 0.6, 0.9), 0.25)
    return Tex(to_rgba(np.clip(grit(img, 0.12, 41), 0, 1.3)))


def rail_tex(length, s=0.006):
    w, h = int(length / s), int(1.15 / s); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, int(0.1 / s)], fill=(120, 76, 44), outline=K, width=5)
    d.rectangle([0, int(0.55 / s), w, int(0.62 / s)], fill=(100, 62, 38), outline=K, width=4)
    for x in range(0, w, int(0.3 / s)): d.rectangle([x, int(0.1 / s), x + int(0.06 / s), h], fill=(110, 70, 42), outline=K, width=4)
    d.rectangle([0, h - int(0.12 / s), w, h], fill=(80, 50, 32), outline=K, width=4)
    return Tex(np.asarray(im))


def sea_tex(n=1536, seed=4):
    r = np.random.default_rng(seed); img = np.zeros((n, n, 3), np.float32); img[:] = (0.08, 0.25, 0.36)
    nn = sum(noise(n, n, s, seed + s)[..., None] * k for s, k in ((256, 0.5), (64, 0.3), (16, 0.2)))
    img *= 0.6 + 0.8 * nn
    for _ in range(1800):                                                    # wave crests: white strokes
        x, y = r.uniform(0, n), r.uniform(0, n); L = r.uniform(20, 90)
        cv2.ellipse(img, (int(x), int(y)), (int(L), int(L * 0.18)), r.normal(0, 6), 200, 340, (0.7, 0.88, 0.95), 3, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 0.8)
    big = np.zeros_like(img); cv2.ellipse(big, (n // 2, n // 2), (n // 2, n // 7), 0, 0, 360, (1, 1, 1), -1)
    return Tex(to_rgba(np.clip(img, 0, 1)), levels=7)


def mast_sprite():
    im = rgba(1600, 5200); d = ImageDraw.Draw(im)
    d.rectangle([760, 0, 840, 5200], fill=(110, 70, 42), outline=K, width=8)
    d.rectangle([200, 900, 1400, 960], fill=(110, 70, 42), outline=K, width=8)
    d.polygon([(230, 960), (1370, 960), (1450, 3000), (150, 3000)], fill=(222, 210, 180), outline=K)       # furled/blown sail
    for x in (400, 700, 1000, 1250): d.line([(x, 960), (x + (x - 800) * 0.08, 3000)], fill=(180, 165, 140), width=8)
    d.line([(800, 0), (0, 5200)], fill=K, width=6); d.line([(800, 0), (1600, 5200)], fill=K, width=6)   # stays
    return Tex(np.asarray(im)), (800, 5200)


def lantern_sprite():
    im = rgba(420, 900); d = ImageDraw.Draw(im)
    d.line([(210, 0), (210, 300)], fill=K, width=10)
    d.rectangle([110, 300, 310, 340], fill=(50, 50, 56), outline=K, width=5)
    d.rectangle([120, 340, 300, 640], fill=(255, 210, 120), outline=K, width=8)
    for x in (180, 240): d.line([(x, 340), (x, 640)], fill=K, width=6)
    d.rectangle([110, 640, 310, 680], fill=(50, 50, 56), outline=K, width=5)
    a = np.asarray(im).astype(np.float32); g = np.zeros(a.shape[:2], np.float32); cv2.circle(g, (210, 490), 120, 1, -1); g = cv2.GaussianBlur(g, (0, 0), 60)
    a[..., :3] = np.where(a[..., 3:4] > 0, a[..., :3], np.array([255, 200, 120], np.float32)); a[..., 3] = np.maximum(a[..., 3], g * 170)
    return Tex(a.astype(np.uint8)), (210, 0)


def post_sprite():
    im = rgba(200, 2600); d = ImageDraw.Draw(im)
    d.rectangle([70, 0, 130, 2600], fill=(100, 64, 40), outline=K, width=6); d.rectangle([0, 0, 200, 50], fill=(100, 64, 40), outline=K, width=6)
    return Tex(np.asarray(im)), (100, 2600)


def barrels_sprite():
    im = rgba(1000, 700); d = ImageDraw.Draw(im)
    for x0, col in ((40, (150, 92, 50)), (420, (130, 80, 44))):
        d.rounded_rectangle([x0, 180, x0 + 340, 690], 80, fill=col, outline=K, width=8)
        for y in (260, 610): d.rectangle([x0, y, x0 + 340, y + 26], fill=(70, 70, 80), outline=K, width=4)
        d.line([(x0 + 70, 200), (x0 + 70, 680)], fill=(200, 140, 90), width=10)
    d.rectangle([700, 330, 990, 690], fill=(170, 120, 66), outline=K, width=8); d.line([(700, 330), (990, 690)], fill=(120, 80, 44), width=12)
    d.text((300, 420), 'RUM', font=font(110), fill=(60, 30, 20))
    return Tex(np.asarray(im)), (500, 695)


def cabin_tex(s=0.01):
    w, h = int(8 / s), int(3.6 / s); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, int(0.4 / s), w, h], fill=(120, 72, 44), outline=K, width=6)
    for y in range(int(0.4 / s), h, int(0.25 / s)): d.line([(0, y), (w, y)], fill=(90, 54, 32), width=4)
    d.polygon([(-20, int(0.45 / s)), (w + 20, int(0.45 / s)), (w - 60, 0), (60, 0)], fill=(60, 50, 70), outline=K)
    d.rectangle([int(3.4 / s), int(1.3 / s), int(4.6 / s), h], fill=(70, 40, 26), outline=K, width=8)
    for cx in (1.6, 6.4):
        d.ellipse([int((cx - 0.5) / s), int(1.3 / s), int((cx + 0.5) / s), int(2.3 / s)], fill=(255, 205, 120), outline=(60, 60, 70), width=24)
    d.text((int(3.25 / s), int(0.6 / s)), 'No. 9', font=font(int(0.5 / s)), fill=(240, 210, 140))
    a = np.asarray(im).astype(np.float32); a[..., :3] *= np.linspace(0.75, 1.0, h)[:, None, None]
    return Tex(grit(a.astype(np.uint8), 0.12, 51))


def face_keep(before, after, k=1.0):
    """Hits keep faces bright cream under any scene grade (face L 86-97): bright, low-colour pixels keep most of their ungraded colour."""
    Y = before.mean(2, keepdims=True); ch = before.max(2, keepdims=True) - before.min(2, keepdims=True)
    m = np.clip((Y - 0.72) / 0.12, 0, 1) * np.clip((0.2 - ch) / 0.1, 0, 1) * k
    m = cv2.GaussianBlur(m[..., 0], (0, 0), 1.5)[..., None]
    return after * (1 - m) + before * m


def contact_tex():
    t = np.zeros((200, 400), np.float32); cv2.ellipse(t, (200, 100), (150, 60), 0, 0, 360, 1, -1); t = cv2.GaussianBlur(t, (0, 0), 25)
    return Tex(np.dstack([np.zeros((200, 400, 3), np.uint8), (t * 150).astype(np.uint8)]))


# =================================================================== Milo cut-out (animated)
MILO_D = 560
LIMB_W, HAND_R = 0.052, 0.065    # pass 41: 4C was too thick for the user -> 2B (arm/leg 0.052, hand dot 0.13; hits ~0.045 / 0.12)
_cache = {}
LAST_KEY = [None]
PROP_MASK = {}                       # sprite key -> white Tex of the held prop (see keep_props in rio_3d_cockpit)


FACE_WHITE = (255, 255, 254)   # pass 29: user asked for a white face like the hits (their face L 86-97, near white)


HEAD_SCALE = 1.0      # Bugatti v3: Ricks heads are ~1.25x the torso width; set per video
TOR_SCALE = 1.0
LEG_LEN = 0.78


def milo_sprite(costume, eyes='open', mouth='line', look=0.0, slide=0.0, tilt=0.0, brow=0.0, brows='flat',
                arm_l=(-115, 0.75), arm_r=(-65, 0.75), light=(1, 1, 1), hold=None, side=1, legs=(0.0, 0.0)):
    key = (HEAD_SCALE, TOR_SCALE, LEG_LEN, costume['name'], eyes, mouth, round(look, 2), round(slide, 2), round(tilt, 1), brow, brows, arm_l, arm_r, light, hold, side, legs)
    LAST_KEY[0] = key
    if key in _cache: return _cache[key]
    D = MILO_D; Wc, Hc = int(D * 3.4), int(D * 5.6); X, Fy = Wc / 2, Hc - 10
    ck.LIMB, ck.HAND, ck.FOOT = LIMB_W, HAND_R, 0.068        # pass 27: user asked for thicker limbs than 0.03 (hits 0.045)
    ma.RICKS_EYES = True
    ck.LEG = LEG_LEN; ck.KNEE_BEND = 0.035; _tw = ck.TOR_W; ck.TOR_W = _tw * TOR_SCALE
    ck.ARM_BEND = 0.14                                   # pass 39: soft elbows
    ck.OUTLINE = 0.034                                   # pass 33: hits' outlines ~0.03 head widths (ours were 0.05-0.07)
    im = rgba(Wc, Hc)
    keep_h, keep_hat = hs.draw_head, wd.hat
    hs.draw_head = lambda *a, **k: None; wd.hat = lambda *a, **k: None
    try: wd.milo(im, X, Fy, D, costume, arm_l=arm_l, arm_r=arm_r, legs=legs)
    finally: hs.draw_head, wd.hat = keep_h, keep_hat; ck.ARM_BEND = 0.0
    _, _, _, head_bot = wd.torso_pts(X, Fy, D, legs if isinstance(legs, str) else None)
    HD = D * HEAD_SCALE
    ck.OUTLINE = LIT_LINE                                                 # STYLE.md 02: thin line on the lit side ...
    L, neck = ma.head_layer(HD, dict(eyes=eyes, mouth=mouth, look=look, slide=slide, tilt=tilt, brow=brow, brows=brows), c=costume, fill=FACE_WHITE)
    ck.OUTLINE = 0.034
    L = sphere_shade(L, HD, side)
    L = ricks_head_finish(L, HD, side)                                    # ... about 2x on the shadow side + under the chin, lilac crescent
    im.alpha_composite(L, (int(X - neck[0]), int(head_bot - neck[1] + D * 0.04)))
    fl = None
    if hold:                                                               # props on their own layer: its alpha = 'food' mask kept out of the grade
        fl = rgba(*im.size); hands = draw_hold(fl, wd.LAST['hands'], D, hold); im.alpha_composite(fl); dh = ImageDraw.Draw(im)
        for x, y in hands: dh.ellipse([x - D * 0.065, y - D * 0.065, x + D * 0.065, y + D * 0.065], fill=K)
    ck.OUTLINE = 0.05; ck.LEG = 0.9; ck.KNEE_BEND = 0.0; ck.TOR_W = _tw
    a = np.asarray(im).astype(np.float32)
    # soft 3D shading as on the hits' faces/clothes: darker toward the edges and on the shadow side, never flat
    al = (a[..., 3] > 128).astype(np.uint8)
    dist = cv2.distanceTransform(al, cv2.DIST_L2, 5)
    sh = 1 - 0.05 * np.exp(-dist / (0.03 * D))                       # thin edge falloff only (thick dark rim read as fat outline)
    xs = (np.arange(a.shape[1]) - X) / (D * 0.6)
    sh *= (1 - 0.15 * np.clip(xs * side, 0, 1.5))[None, :]                 # far side from the sun darker
    body = (np.arange(a.shape[0]) > head_bot + D * 0.25)[:, None]      # cylinder shading on clothes: round, not flat
    sh *= np.where(body, 1 - 0.24 * np.clip(np.abs(xs) / 0.75, 0, 1) ** 2, 1)   # pass 42: rounder cloth (more contrast)
    a[..., :3] *= sh[..., None]
    a[..., :3] *= np.asarray(light, np.float32)
    a = np.clip(a, 0, 255).astype(np.uint8)
    ys, xs = np.nonzero(a[..., 3] > 4); y0 = ys.min()
    a = a[y0:]; anchor = (X, a.shape[0] - 10)
    if fl is not None:
        fa = np.asarray(fl)[y0:, :, 3]; PROP_MASK[key] = Tex(np.dstack([np.full(fa.shape + (3,), 255, np.uint8), fa]))
    out = (Tex(a, levels=5, skin=True, keep_col=costume.get('hair_col')), anchor, (head_bot - y0 - DOME_H(D)) if False else None)
    _cache[key] = out[:2]
    if len(_cache) > 300: _cache.pop(next(iter(_cache)))
    return out[:2]


def draw_hold(im, hands, D, hold):
    """Props in a hand (pilots' scene): 'drumstick' / 'fork' in the right hand, or 'tray_chicken' / 'tray_pasta' held in both."""
    d = ImageDraw.Draw(im); ol = max(3, int(D * 0.03)); (lx, ly), (rx, ry) = hands
    import food
    if hold == 'drumstick':                                                                                         # food.py drumstick, bone in the hand, meat toward the mouth
        img, (gx, gy) = food.drumstick_img(int(D * 0.62)); im.alpha_composite(img, (int(rx - gx), int(ry - gy)))
    if hold == 'fork':
        d.line([(rx, ry), (rx + D * 0.04, ry - D * 0.34)], fill=(200, 204, 214), width=int(D * 0.03))
        for k in (-1, 0, 1): d.line([(rx + D * 0.04 + k * D * 0.03, ry - D * 0.34), (rx + D * 0.04 + k * D * 0.03, ry - D * 0.44)], fill=(200, 204, 214), width=int(D * 0.018))
        d.ellipse([rx - D * 0.04, ry - D * 0.5, rx + D * 0.12, ry - D * 0.38], fill=(246, 206, 110), outline=K, width=2)    # twirl of pasta
    if hold == 'fork_eat':                                                                                          # fork tipped in toward the mouth, pasta twirl on the end
        ex, ey = rx - D * 0.6, ry - D * 0.1; C = (200, 204, 214)
        d.line([(rx, ry), (ex, ey)], fill=K, width=int(D * 0.045)); d.line([(rx, ry), (ex, ey)], fill=C, width=int(D * 0.026))
        d.ellipse([ex - D * 0.09, ey - D * 0.07, ex + D * 0.07, ey + D * 0.07], fill=(236, 196, 104), outline=K, width=3)
        for k in range(3): d.arc([ex - D * 0.07 + k * 6, ey - D * 0.05, ex + D * 0.05 - k * 6, ey + D * 0.05], 200, 340, fill=(196, 150, 70), width=3)
        d.ellipse([ex - D * 0.02, ey - D * 0.02, ex + D * 0.03, ey + D * 0.03], fill=(200, 52, 40))
    if hold == 'thumb':                                                                                             # thumbs up: wide fist with finger creases, thumb up on the side
        r = D * 0.085; G = (96, 96, 104)
        d.rounded_rectangle([rx - r * 1.05, ry - r * 0.7, rx + r * 1.05, ry + r * 0.9], radius=int(r * 0.45), fill=K)
        for k in (-0.35, 0.05, 0.45): d.line([(rx + k * r * 1.6 - r * 0.25, ry - r * 0.05), (rx + k * r * 1.6 + r * 0.25, ry - r * 0.05)], fill=G, width=max(2, int(r * 0.12)))
        for k in (-0.55, 0.0, 0.55): d.line([(rx + k * r, ry + r * 0.15), (rx + k * r, ry + r * 0.75)], fill=G, width=max(2, int(r * 0.1)))
        d.polygon([(rx - r * 1.05, ry - r * 0.5), (rx - r * 1.35, ry - r * 1.55), (rx - r * 0.45, ry - r * 1.75), (rx - r * 0.2, ry - r * 0.55)], fill=K)
        d.ellipse([rx - r * 1.42, ry - r * 2.05, rx - r * 0.4, ry - r * 1.25], fill=K)
        d.ellipse([rx - r * 1.15, ry - r * 1.9, rx - r * 0.85, ry - r * 1.55], fill=G)                         # shine on the thumb nail
        hands = [(lx, ly)]
    if hold == 'rifle':                                                                                             # bridge scene: long rifle held upright at the side (plain, no marks)
        top_y = ry - D * 1.45; bx = rx + D * 0.02
        d.polygon([(bx - D * 0.08, ry + D * 0.3), (bx + D * 0.1, ry + D * 0.3), (bx + D * 0.05, ry - D * 0.55), (bx - D * 0.03, ry - D * 0.55)], fill=(150, 92, 48), outline=K)   # wooden stock
        d.line([(bx + D * 0.01, ry - D * 0.5), (bx + D * 0.01, top_y)], fill=K, width=int(D * 0.075)); d.line([(bx + D * 0.01, ry - D * 0.5), (bx + D * 0.01, top_y)], fill=(96, 100, 110), width=int(D * 0.04))   # barrel
        d.line([(bx - D * 0.01, ry - D * 0.3), (bx - D * 0.01, top_y + D * 0.2)], fill=(120, 74, 40), width=int(D * 0.022))   # wood under the barrel
    if hold == 'holster':                                                                                           # western: hand on the revolver grip in a hip holster (plain, no marks)
        hx, hy = rx, ry + D * 0.05
        d.polygon([(hx - D * 0.1, hy), (hx + D * 0.12, hy), (hx + D * 0.08, hy + D * 0.5), (hx - D * 0.02, hy + D * 0.55), (hx - D * 0.08, hy + D * 0.2)], fill=(92, 56, 34), outline=K, width=ol)   # holster
        d.line([(hx - D * 0.06, hy + D * 0.08), (hx + D * 0.08, hy + D * 0.08)], fill=(60, 36, 22), width=max(2, ol // 2))
        d.polygon([(hx - D * 0.05, hy + D * 0.02), (hx + D * 0.07, hy - D * 0.02), (hx + D * 0.1, hy - D * 0.24), (hx - D * 0.01, hy - D * 0.26)], fill=(132, 82, 46), outline=K, width=ol)   # grip
        d.rectangle([hx - D * 0.07, hy - D * 0.04, hx + D * 0.11, hy + D * 0.03], fill=(110, 114, 124), outline=K, width=max(2, ol // 2))       # frame
    if hold == 'phone':                                                                                             # Bugatti: phone at the ear (plain black, lit screen edge)
        w, h = D * 0.13, D * 0.24
        d.rounded_rectangle([rx - w / 2, ry - h * 0.85, rx + w / 2, ry + h * 0.15], radius=int(w * 0.25), fill=(24, 24, 28), outline=K, width=ol)
        d.rounded_rectangle([rx - w * 0.32, ry - h * 0.75, rx + w * 0.32, ry + h * 0.05], radius=int(w * 0.15), fill=(70, 150, 230))
    if hold == 'cup':                                                                                               # Bugatti guards: takeaway coffee cup
        w, h = D * 0.16, D * 0.22
        d.polygon([(rx - w / 2, ry - h * 0.7), (rx + w / 2, ry - h * 0.7), (rx + w * 0.38, ry + h * 0.3), (rx - w * 0.38, ry + h * 0.3)], fill=(246, 244, 238), outline=K)
        d.rectangle([rx - w * 0.56, ry - h * 0.85, rx + w * 0.56, ry - h * 0.68], fill=(120, 70, 36), outline=K, width=ol)
        d.rectangle([rx - w * 0.44, ry - h * 0.35, rx + w * 0.42, ry - h * 0.05], fill=(160, 100, 50))
    if hold == 'croissant':                                                                                         # Bugatti guards: golden croissant
        r = D * 0.12
        for k, dx in enumerate((-1.4, -0.7, 0.0, 0.7, 1.4)):
            rr = r * (0.55 if abs(dx) > 1 else 0.8 if abs(dx) > 0.5 else 1.0)
            d.ellipse([rx + dx * r * 0.8 - rr, ry - r * 0.6 - rr * 0.7 + abs(dx) * r * 0.25, rx + dx * r * 0.8 + rr, ry - r * 0.6 + rr * 0.7 + abs(dx) * r * 0.25], fill=(222, 146, 52), outline=K, width=max(2, ol - 1))
    if hold in ('tray_chicken', 'tray_pasta'):                                                                    # food.py tray: real meal on a plate
        w = int(max(abs(rx - lx) + D * 0.5, D * 1.15)); img = food.plate_img('chicken' if hold == 'tray_chicken' else 'pasta', w)
        cx, cy = (lx + rx) / 2, (ly + ry) / 2; im.alpha_composite(img, (int(cx - w / 2), int(cy - img.size[1] * 0.85)))
        hands = [(cx - w * 0.47, cy - img.size[1] * 0.2), (cx + w * 0.47, cy - img.size[1] * 0.2)]                    # hands grip the tray's ends
    return hands


LIT_LINE = 0.02          # STYLE.md 02 (pass 44): hits' head line ~3.5% of head width on average, thin on the lit side
SHADOW_LINE = 0.022      # extra width added on the shadow side / under the chin (total ~2x the lit side)
LILAC_K = 0.9            # strength of the shadow-side face tint (Ricks cast: 0.55)
SPRITE_V = 2             # bump when the sprite look changes (sprite file cache key)


def ricks_head_finish(L, D, side=1.0):
    """Tips video + STYLE.md: outline thicker on the shadow side and under the chin; a soft lilac crescent
    on the face's shadow side (about 1/5 of the face) so the white head reads round. Face stays white."""
    a = np.asarray(L).astype(np.float32); al = a[..., 3] > 128
    if not al.any(): return L
    t = max(1, int(round(D * SHADOW_LINE)))
    sx = t if side > 0 else -t                                              # side=1: sun on the left, shadow to the right
    sh = np.roll(np.roll(al, t, 0), sx, 1) & ~al                            # dark crescent hugging the lower shadow edge
    sh = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), 0.6)
    a[..., :3] = a[..., :3] * (1 - sh[..., None]) + np.array(K[:3], np.float32) * sh[..., None]
    a[..., 3] = np.maximum(a[..., 3], sh * 255)
    white = (a[..., :3].min(2) > 200) & al                                  # the white skin only
    k = int(D * 0.18) | 1
    face = cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(bool)   # eyes/mouth holes filled
    c = int(D * 0.2)
    lit = np.roll(np.roll(face, -int(c * 0.6), 0), -c if side > 0 else c, 1)
    cres = (face & ~lit).astype(np.float32)
    cres = cv2.GaussianBlur(cres, (0, 0), D * 0.035) * white
    lilac = np.array([198, 186, 230], np.float32)                           # soft lilac, as on the hits (face L stays ~80+)
    a[..., :3] = a[..., :3] * (1 - LILAC_K * cres[..., None]) + lilac * LILAC_K * cres[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def sphere_shade(L, D, side=1.0):
    """Hits' heads are white spheres: brightest upper-left, soft grey toward the lower/right rim, never flat paper."""
    a = np.asarray(L).astype(np.float32); al = a[..., 3] > 128
    ys, xs = np.nonzero(al)
    if len(xs) == 0: return L
    cx, cy, rx, ry = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min()) / 2 + 1, (ys.max() - ys.min()) / 2 + 1
    X, Y = np.meshgrid((np.arange(a.shape[1]) - cx) / rx, (np.arange(a.shape[0]) - cy) / ry)
    rr = np.hypot(X + 0.4 * side, Y + 0.32)                            # highlight on the sun's side (side=1: sun on the left)
    sh = 1 - 0.075 * np.clip((rr - 0.45) / 0.85, 0, 1) ** 1.8          # pass 34: hits shade faces only lightly at the rim
    a[..., :3] *= sh[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def DOME_H(D): return 0


COST = {c['name']: c for c in wd.COSTUMES}


def wheel_sprite():
    im = rgba(900, 1500); d = ImageDraw.Draw(im); cx, cy, r = 450, 450, 330
    d.rectangle([400, 450, 500, 1500], fill=(110, 70, 42), outline=K, width=8)
    d.rectangle([330, 1300, 570, 1500], fill=(100, 62, 38), outline=K, width=8)
    for i in range(8):
        a = i * math.pi / 4; x2, y2 = cx + (r + 90) * math.cos(a), cy + (r + 90) * math.sin(a)
        d.line([(cx, cy), (x2, y2)], fill=(140, 92, 52), width=34); d.ellipse([x2 - 30, y2 - 30, x2 + 30, y2 + 30], fill=(140, 92, 52), outline=K, width=6)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=K, width=60); d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], outline=(150, 98, 56), width=40)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(200, 160, 60), outline=K, width=8)
    return Tex(np.asarray(im)), (450, 1500)


def ring_sprite():
    im = rgba(600, 600); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 580, 580], fill=(235, 235, 230), outline=K, width=12); d.ellipse([170, 170, 430, 430], fill=(0, 0, 0, 0), outline=K, width=12)
    for a in (0, 90, 180, 270): d.pieslice([20, 20, 580, 580], a + 25, a + 65, fill=(220, 50, 50))
    d.ellipse([170, 170, 430, 430], fill=(0, 0, 0, 0), outline=K, width=12)
    d.text((215, 30), 'No. 9', font=font(60), fill=K)
    return Tex(np.asarray(im)), (300, 300)


def lighthouse_sprite():
    im = rgba(500, 1800); d = ImageDraw.Draw(im)
    d.polygon([(150, 300), (350, 300), (420, 1700), (80, 1700)], fill=(235, 235, 230), outline=K)
    for y in (600, 1000, 1400): d.polygon([(150 - (y - 300) * 0.05, y), (350 + (y - 300) * 0.05, y), (350 + (y + 150 - 300) * 0.05, y + 150), (150 - (y + 150 - 300) * 0.05, y + 150)], fill=(210, 50, 50))
    d.rectangle([160, 170, 340, 300], fill=(255, 230, 140), outline=K, width=8); d.polygon([(140, 170), (360, 170), (250, 60)], fill=(60, 60, 70), outline=K)
    d.rectangle([40, 1700, 460, 1800], fill=(60, 60, 70), outline=K, width=6)
    return Tex(np.asarray(im)), (250, 1800)


def beam_tex():
    w, h = 2000, 300; t = np.zeros((h, w), np.float32)
    cv2.fillPoly(t, [np.array([[0, 140], [0, 160], [w, 300], [w, 0]], np.int32)], 1); t = cv2.GaussianBlur(t, (0, 0), 18)
    t *= np.linspace(1, 0, w)[None, :] ** 1.5
    return Tex(np.dstack([np.full((h, w, 3), (255, 240, 190), np.uint8), (t * 120).astype(np.uint8)]))



_xcache = {}
EXTRAS = {   # background people: round heads, varied coats / hats / hair (hit scenes are full of extras)
    'purple':  dict(top=(120, 80, 160), hat=(60, 60, 70), hair=None),
    'green':   dict(top=(60, 140, 90), hat=(200, 70, 60), hair=(90, 60, 40)),
    'red':     dict(top=(200, 70, 70), hat=(40, 50, 90), hair=None),
    'yellow':  dict(top=(230, 190, 60), hat=(120, 80, 50), hair=(60, 40, 30)),
    'teal':    dict(top=(50, 140, 150), hat=(230, 230, 220), hair=None),
    'grey':    dict(top=(130, 130, 140), hat=(50, 50, 60), hair=(200, 200, 200)),
    'navy':    dict(top=(40, 60, 120), hat=(30, 30, 40), hair=None),
    'orange':  dict(top=(230, 120, 40), hat=(240, 200, 60), hair=(120, 70, 40)),
    'captain': dict(top=(30, 40, 90), hat=(240, 240, 240), hair=(230, 230, 230)),
    'oilskin': dict(top=(240, 200, 40), hat=(240, 200, 40), hair=None),
}


def extra_sprite(kind, arm_l=(-115, 0.75), arm_r=(-65, 0.75), legs=(0.0, 0.0), expr='deadpan'):
    key = (kind, arm_l, arm_r, legs, expr)
    if key in _xcache: return _xcache[key]
    e = EXTRAS[kind]; D = 260; im = rgba(int(D * 3.2), int(D * 4.6)); d = ImageDraw.Draw(im)
    keep = (ck.LIMB, ck.HAND, ck.FOOT); ck.LIMB, ck.HAND, ck.FOOT = 0.045, 0.055, 0.065
    spec = dict(ck.LEAD, top=e['top'], top_dark=wd.dk(e['top']), hat=e['hat'], hat_dark=wd.dk(e['hat']), hair=e['hair'], head_shape=None)
    ck.character(d, D * 1.6, D * 4.5, D, spec=spec, expr=expr, arm_l=arm_l, arm_r=arm_r, legs=legs)
    ck.LIMB, ck.HAND, ck.FOOT = keep
    a = np.asarray(im).astype(np.float32); al = (a[..., 3] > 128).astype(np.uint8)
    a[..., :3] *= (1 - 0.14 * np.exp(-cv2.distanceTransform(al, cv2.DIST_L2, 5) / (0.07 * D)))[..., None]
    t, arr = crop_sprite(Image.fromarray(a.clip(0, 255).astype(np.uint8))); t = Tex(arr, skin=True)
    out = (t, (arr.shape[1] / 2, arr.shape[0] - 2)); _xcache[key] = out
    if len(_xcache) > 400: _xcache.pop(next(iter(_xcache)))
    return out


def walk_pose(t, rate=1.8, amp=0.12):
    ph = math.sin(t * 2 * math.pi * rate); q = round(ph * amp, 2)
    return dict(legs=(q, -q), arm_l=(int(-115 + q * 150), 0.75), arm_r=(int(-65 + q * 150), 0.75)), abs(ph)


def talk_pose(t, seed=0):
    g = math.sin(t * 3.1 + seed); q = int(round(g * 3)) * 10
    return dict(arm_r=(-20 + q, 0.7) if seed % 2 else (-65, 0.75), arm_l=(-160 - q, 0.7) if seed % 2 == 0 else (-115, 0.75))


# ---------------- extra props (Ricks sets are crowded with things) ----------------
def _prop(w, h, draw, anchor=None):
    im = rgba(w, h); draw(ImageDraw.Draw(im)); t, arr = crop_sprite(im)
    return t, (arr.shape[1] / 2, arr.shape[0] - 2)


def props_street():
    P = {}
    def bench(d):
        d.rectangle([20, 120, 880, 170], fill=(150, 90, 50), outline=K, width=8); d.rectangle([20, 30, 880, 80], fill=(150, 90, 50), outline=K, width=8)
        for x in (80, 800): d.rectangle([x, 170, x + 30, 330], fill=(40, 40, 46), outline=K, width=4); d.rectangle([x, 30, x + 30, 170], fill=(40, 40, 46))
    P['bench'] = _prop(900, 340, bench)
    def mailbox(d):
        d.rounded_rectangle([40, 40, 360, 560], 60, fill=(200, 40, 40), outline=K, width=10); d.rectangle([110, 200, 290, 230], fill=K)
        d.text((110, 300), 'MAIL', font=font(70), fill=(250, 230, 200)); d.rectangle([20, 560, 380, 620], fill=(60, 30, 30), outline=K, width=6)
    P['mailbox'] = _prop(400, 630, mailbox)
    def booth(d):
        d.rectangle([20, 120, 460, 1500], fill=(190, 40, 40), outline=K, width=10); d.rectangle([20, 40, 460, 130], fill=(170, 30, 30), outline=K, width=8)
        d.text((80, 55), 'PHONE', font=font(64), fill=(255, 235, 190))
        for y in range(200, 1300, 220):
            for x in (60, 250): d.rectangle([x, y, x + 170, y + 190], fill=(255, 220, 150), outline=K, width=6)
    P['booth'] = _prop(480, 1510, booth)
    def stand(d):
        d.rectangle([20, 200, 680, 760], fill=(50, 110, 80), outline=K, width=10); d.polygon([(0, 210), (700, 210), (640, 60), (60, 60)], fill=(220, 200, 80), outline=K)
        d.text((150, 90), 'NEWS', font=font(90), fill=(40, 30, 30))
        for i in range(5): d.rectangle([50 + i * 125, 300, 160 + i * 125, 450], fill=[(240, 240, 230), (240, 210, 200), (220, 230, 240)][i % 3], outline=K, width=4)
    P['stand'] = _prop(700, 770, stand)
    def bike(d):
        for cx in (160, 640): d.ellipse([cx - 140, 260, cx + 140, 540], outline=K, width=18)
        d.line([(160, 400), (360, 400), (640, 400), (470, 220), (330, 220), (160, 400)], fill=(40, 120, 200), width=20)
        d.line([(330, 220), (310, 160)], fill=K, width=14); d.rectangle([270, 140, 380, 170], fill=K); d.line([(470, 220), (500, 150), (560, 150)], fill=K, width=14)
    P['bike'] = _prop(800, 560, bike)
    def plant(d):
        d.polygon([(100, 300), (400, 300), (360, 560), (140, 560)], fill=(190, 100, 60), outline=K)
        for i in range(9): a = math.radians(200 + i * 18); d.ellipse([250 + 170 * math.cos(a) - 60, 260 + 170 * math.sin(a) - 30, 250 + 170 * math.cos(a) + 60, 260 + 170 * math.sin(a) + 30], fill=(60, 140, 70), outline=K, width=4)
    P['plant'] = _prop(500, 570, plant)
    def cat(d):
        d.ellipse([60, 140, 360, 330], fill=(40, 36, 40)); d.ellipse([250, 60, 400, 200], fill=(40, 36, 40))
        d.polygon([(265, 90), (285, 20), (310, 80)], fill=(40, 36, 40)); d.polygon([(340, 80), (370, 20), (385, 100)], fill=(40, 36, 40))
        d.ellipse([290, 110, 315, 135], fill=(250, 220, 60)); d.ellipse([345, 110, 370, 135], fill=(250, 220, 60)); d.line([(70, 250), (10, 120)], fill=(40, 36, 40), width=22)
    P['cat'] = _prop(420, 340, cat)
    def car(d):
        d.rounded_rectangle([20, 200, 1580, 560], 80, fill=(60, 120, 170), outline=K, width=12); d.rounded_rectangle([300, 40, 1200, 230], 70, fill=(60, 120, 170), outline=K, width=12)
        for x0 in (360, 790): d.rectangle([x0, 80, x0 + 370, 210], fill=(200, 220, 240), outline=K, width=8)
        for cx in (330, 1270): d.ellipse([cx - 150, 430, cx + 150, 730], fill=(30, 30, 34), outline=K, width=10); d.ellipse([cx - 60, 520, cx + 60, 640], fill=(180, 180, 190))
        d.ellipse([1480, 280, 1570, 360], fill=(255, 240, 180), outline=K, width=6)
    P['car'] = _prop(1600, 740, car)
    return P


def props_deck():
    P = {}
    def rope(d):
        for r_ in range(220, 40, -30): d.ellipse([250 - r_, 200 - r_ * 0.45, 250 + r_, 200 + r_ * 0.45], outline=(200, 170, 110), width=22)
        d.ellipse([20, 90, 480, 310], outline=K, width=6)
    P['rope'] = _prop(500, 330, rope)
    def bucket(d):
        d.polygon([(60, 80), (340, 80), (300, 400), (100, 400)], fill=(150, 160, 170), outline=K); d.ellipse([60, 50, 340, 110], fill=(90, 100, 120), outline=K, width=6)
        d.arc([60, -40, 340, 200], 200, 340, fill=K, width=8)
    P['bucket'] = _prop(400, 410, bucket)
    def net(d):
        d.polygon([(40, 60), (560, 60), (500, 420), (100, 420)], fill=(150, 130, 90), outline=K)
        for x in range(60, 560, 40): d.line([(x, 60), (300, 420)], fill=(90, 80, 60), width=4)
        for y in range(80, 420, 40): d.line([(40, y), (560, y)], fill=(90, 80, 60), width=4)
        for i in range(5): d.ellipse([120 + i * 70, 180 + (i % 2) * 60, 220 + i * 70, 230 + (i % 2) * 60], fill=(200, 200, 210), outline=K, width=4)
    P['net'] = _prop(600, 430, net)
    def crates(d):
        for x0, y0 in ((20, 300), (420, 300), (220, 0)):
            d.rectangle([x0, y0, x0 + 380, y0 + 300], fill=(160, 112, 62), outline=K, width=8); d.line([(x0, y0), (x0 + 380, y0 + 300)], fill=(120, 80, 44), width=12)
        d.text((60, 400), 'TEA', font=font(90), fill=(70, 40, 20))
    P['crates'] = _prop(820, 610, crates)
    def flag(d):
        d.rectangle([0, 0, 24, 900], fill=(110, 70, 42), outline=K, width=4); d.polygon([(24, 20), (520, 80), (24, 300)], fill=(200, 40, 50), outline=K)
        d.text((60, 110), '9', font=font(120), fill=(250, 240, 220))
    P['flag'] = _prop(540, 910, flag)
    def gull(d):
        d.polygon([(0, 80), (120, 40), (160, 90), (200, 40), (320, 80), (200, 70), (160, 110), (120, 70)], fill=(240, 240, 240), outline=K)
    P['gull'] = _prop(330, 130, gull)
    return P

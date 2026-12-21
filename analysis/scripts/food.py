#!/usr/bin/env python3
"""Cartoon food that reads as food at a glance (pilots' meal story): roast chicken leg plate, spaghetti + meatballs plate,
hand-held drumstick. Drawn 3x size then shrunk (smooth edges), black outlines like the rest of the cast.
    python food.py OUT.jpg   -> preview sheet"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
K = (22, 18, 26)
SS = 3                                            # supersampling


def _layer(w, h): return Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))


def _down(im, w, h): return im.resize((w, h), Image.LANCZOS)


def _blob(cx, cy, rx, ry, n=40, wob=0.0, seed=0, rot=0.0):
    r = np.random.default_rng(seed); pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = 1 + wob * math.sin(3 * a + r.uniform(0, 6)) * r.uniform(0.5, 1)
        x, y = rx * k * math.cos(a), ry * k * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


def chicken_leg(d, cx, cy, L, ang=-20, ol=6, seed=1):
    """Roast leg: golden teardrop of meat, crispy darker skin patches, shine streaks, white bone with a two-knob end."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    P = lambda s, t: (cx + ux * s * L + vx * t * L, cy + uy * s * L + vy * t * L)
    bone0, bone1 = P(0.18, 0), P(0.62, 0)
    d.line([bone0, bone1], fill=K, width=int(L * 0.16)); d.line([bone0, bone1], fill=(248, 242, 228), width=int(L * 0.1))
    for t in (-0.07, 0.07):
        x, y = P(0.64, t); r = L * 0.075; d.ellipse([x - r, y - r, x + r, y + r], fill=(248, 242, 228), outline=K, width=ol)
    meat = []
    for i in range(48):                                                     # teardrop: fat end at s=-0.35, thin end at s=0.3
        th = 2 * math.pi * i / 48; s = -0.05 + 0.33 * math.cos(th); w = 0.22 * math.sin(th) * (0.62 + 0.38 * (0.28 - s) / 0.6)
        meat.append(P(s, w))
    d.polygon(meat, fill=(176, 104, 44)); d.line(meat + [meat[0]], fill=K, width=ol, joint='curve')
    inner = [P(-0.05 + 0.27 * math.cos(2 * math.pi * i / 40) - 0.03, 0.16 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    d.polygon(inner, fill=(206, 136, 62))                                    # lighter golden middle
    r = np.random.default_rng(seed)
    for _ in range(5):                                                       # a few crispy brown flecks
        s, t = r.uniform(-0.3, 0.1), r.uniform(-0.12, 0.12); x, y = P(s, t); rr = L * r.uniform(0.012, 0.022)
        d.ellipse([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], fill=(150, 84, 34))
    for k in range(3):                                                       # shine streaks
        x0, y0 = P(-0.22 + 0.1 * k, -0.1); x1, y1 = P(-0.14 + 0.1 * k, -0.15)
        d.line([(x0, y0), (x1, y1)], fill=(250, 220, 160), width=int(L * 0.03))


def mash(d, cx, cy, R, ol):
    pts = _blob(cx, cy, R, R * 0.7, wob=0.08, seed=4)
    d.polygon(pts, fill=(246, 234, 198)); d.line(pts + [pts[0]], fill=K, width=ol, joint='curve')
    for k in range(3): d.arc([cx - R * (0.8 - 0.2 * k), cy - R * (0.55 - 0.15 * k), cx + R * (0.8 - 0.2 * k), cy + R * (0.4 - 0.1 * k)], 200, 330, fill=(190, 168, 120), width=max(2, ol // 2))
    d.rounded_rectangle([cx - R * 0.2, cy - R * 0.45, cx + R * 0.15, cy - R * 0.2], R * 0.05, fill=(255, 214, 80), outline=K, width=max(2, ol // 2))   # butter


def beans_carrots(d, cx, cy, R, ol, seed=3):
    r = np.random.default_rng(seed)
    for k in range(6):                                                       # green beans
        a = r.uniform(-0.8, 0.8); x, y = cx + r.uniform(-R, R) * 0.6, cy + r.uniform(-R, R) * 0.35; l = R * 0.55
        p0, p1 = (x - math.cos(a) * l / 2, y - math.sin(a) * l / 2), (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2)
        d.line([p0, p1], fill=K, width=int(R * 0.2)); d.line([p0, p1], fill=(80, 150, 64), width=int(R * 0.13))
    for k in range(5):                                                       # carrot coins
        x, y = cx + r.uniform(-R, R) * 0.65, cy + r.uniform(-R, R) * 0.4; rr = R * 0.17
        d.ellipse([x - rr, y - rr * 0.8, x + rr, y + rr * 0.8], fill=(240, 128, 44), outline=K, width=max(2, ol // 2))
        d.ellipse([x - rr * 0.4, y - rr * 0.3, x + rr * 0.4, y + rr * 0.3], fill=(232, 150, 84))


def spaghetti(d, cx, cy, R, ol, seed=5):
    r = np.random.default_rng(seed)
    nest = _blob(cx, cy, R * 0.85, R * 0.55, wob=0.05, seed=7)
    d.polygon(nest, fill=(226, 194, 116)); d.line(nest + [nest[0]], fill=K, width=ol, joint='curve')
    for _ in range(60):                                                      # noodle strands
        x, y = cx + r.uniform(-0.7, 0.7) * R, cy + r.uniform(-0.4, 0.4) * R; rr = R * r.uniform(0.15, 0.35); a0 = r.uniform(0, 360)
        d.arc([x - rr, y - rr * 0.6, x + rr, y + rr * 0.6], a0, a0 + r.uniform(120, 260), fill=(186, 140, 64), width=max(2, int(R * 0.03)))
    sauce = _blob(cx + R * 0.02, cy - R * 0.06, R * 0.55, R * 0.32, wob=0.12, seed=9)
    d.polygon(sauce, fill=(200, 52, 40)); d.line(sauce + [sauce[0]], fill=K, width=max(2, ol // 2), joint='curve')
    for (ox, oy) in ((-0.18, -0.1), (0.22, -0.02), (0.02, 0.12)):            # meatballs
        x, y, rr = cx + ox * R, cy + oy * R - R * 0.05, R * 0.17
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(120, 62, 36), outline=K, width=ol)
        d.ellipse([x - rr * 0.55, y - rr * 0.6, x - rr * 0.05, y - rr * 0.2], fill=(176, 104, 62))
    for (ox, oy, a) in ((0.32, -0.25, 20), (0.42, -0.18, -30)):              # basil
        x, y = cx + ox * R, cy + oy * R; pts = _blob(x, y, R * 0.12, R * 0.06, n=16, rot=math.radians(a))
        d.polygon(pts, fill=(60, 150, 60)); d.line(pts + [pts[0]], fill=K, width=max(2, ol // 3))
    for _ in range(14):                                                      # cheese
        x, y = cx + r.uniform(-0.4, 0.4) * R, cy + r.uniform(-0.3, 0.15) * R; d.rectangle([x, y, x + R * 0.04, y + R * 0.03], fill=(252, 246, 220))


def roll(d, cx, cy, R, ol):
    d.ellipse([cx - R, cy - R * 0.7, cx + R, cy + R * 0.7], fill=(200, 136, 70), outline=K, width=ol)
    d.ellipse([cx - R * 0.7, cy - R * 0.55, cx + R * 0.4, cy - R * 0.05], fill=(196, 142, 86))
    for k in (-0.35, 0.05, 0.45): d.arc([cx + k * R - R * 0.3, cy - R * 0.6, cx + k * R + R * 0.3, cy + R * 0.2], 220, 320, fill=(150, 90, 40), width=max(2, ol // 2))


def plate_img(kind, w, h=None):
    """Tray seen from the front-top: grey tray, white plate with the meal, a bread roll, cutlery. Returns RGBA (w x h)."""
    h = h or int(w * 0.62); im = _layer(w, h); d = ImageDraw.Draw(im); W, H = w * SS, h * SS; ol = max(3, int(W * 0.012))
    d.rounded_rectangle([W * 0.02, H * 0.42, W * 0.98, H * 0.97], W * 0.04, fill=(170, 176, 186), outline=K, width=ol)   # tray
    d.rounded_rectangle([W * 0.06, H * 0.46, W * 0.94, H * 0.9], W * 0.03, fill=(196, 202, 210))
    d.ellipse([W * 0.12, H * 0.2, W * 0.78, H * 0.9], fill=(250, 250, 248), outline=K, width=ol)                         # plate
    d.ellipse([W * 0.18, H * 0.27, W * 0.72, H * 0.83], outline=(214, 218, 226), width=max(2, ol // 2))
    if kind == 'chicken':
        mash(d, W * 0.29, H * 0.55, W * 0.13, ol); beans_carrots(d, W * 0.57, H * 0.68, W * 0.16, ol)
        chicken_leg(d, W * 0.47, H * 0.44, W * 0.4, ang=-18, ol=ol)
    else:
        spaghetti(d, W * 0.45, H * 0.52, W * 0.27, ol)
        x0, y0 = W * 0.62, H * 0.62                                                              # fork twirled in the pasta
        x1, y1 = x0 + W * 0.2, y0 - H * 0.42
        d.line([(x0, y0), (x1, y1)], fill=K, width=int(W * 0.03)); d.line([(x0, y0), (x1, y1)], fill=(214, 218, 228), width=int(W * 0.018))
        for k in (-1, 0, 1): d.line([(x0 + k * W * 0.012, y0), (x0 - W * 0.04 + k * W * 0.012, y0 + H * 0.09)], fill=(150, 156, 168), width=int(W * 0.008))   # tines in the pasta
        d.arc([x0 - W * 0.07, y0 - H * 0.04, x0 + W * 0.05, y0 + H * 0.06], 0, 300, fill=(214, 166, 70), width=int(W * 0.012))   # twirl
    roll(d, W * 0.86, H * 0.6, W * 0.07, ol)
    d.rectangle([W * 0.84, H * 0.72, W * 0.9, H * 0.88], fill=(250, 250, 248), outline=K, width=max(2, ol // 2))           # napkin
    return _down(im, w, h)


def drumstick_img(w):
    """Hand-held drumstick: meat end up-left, bone end at the bottom-right (where the hand goes). Returns (RGBA, grip point)."""
    h = w; im = _layer(w, h); d = ImageDraw.Draw(im); W = w * SS; ol = max(3, int(W * 0.022))
    chicken_leg(d, W * 0.42, W * 0.42, W * 0.95, ang=40, ol=ol, seed=2)
    return _down(im, w, h), (int(w * 0.42 + math.cos(math.radians(40)) * 0.55 * w * 0.95), int(w * 0.42 + math.sin(math.radians(40)) * 0.55 * w * 0.95))


if __name__ == '__main__':
    bg = Image.new('RGB', (1500, 520), (226, 232, 240))
    bg.paste(p := plate_img('chicken', 600), (20, 60), p); bg.paste(p := plate_img('pasta', 600), (640, 60), p)
    dm, g = drumstick_img(260); bg.paste(dm, (1240, 120), dm)
    bg.save(sys.argv[1] if len(sys.argv) > 1 else 'food.jpg', quality=92)

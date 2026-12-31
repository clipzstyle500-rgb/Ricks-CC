"""Ricks-look character drawer (2026-12-25, user: draw the library cast in the Ricks Clips look, not our old kit).
Built from measurements (character_body_proportions.csv) + side-by-side checks with hit frames:
  round head D (1.03:1), egg/bean torso 0.8D wide x 0.95D tall under the head, legs 1.0D, limbs 0.045D, ball hands 0.12D,
  eyes 0.30D apart at 0.52D down, thick tapered brows, thick painted outline 0.035D, soft lilac shade on the dark side,
  clothes fill the whole bean (seams, pockets, buttons, belts), hats big and bold.
draw(spec, view='front'|'34', expr='deadpan'|...) -> RGBA image.   Own characters: role look, not 1:1 copies.
"""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

SS = 3                     # supersample
K = (34, 24, 30)           # outline colour
SKIN = (250, 248, 246)
LILAC = (196, 186, 222)


def tk(view):
    """Turn amount: 'front' 0, '34' 1, or any number 0..1 for in-between frames of a head/body turn."""
    return 0.0 if view == 'front' else 1.0 if view == '34' else float(view)


class F255:
    """ImageDraw proxy for masks: every shape call fills with 255 unless told otherwise."""
    def __init__(s, d): s.d = d

    def __getattr__(s, n):
        f = getattr(s.d, n)
        return lambda *a, **k: f(*a, **{'fill': 255, **k})


def dk(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class Canvas:
    def __init__(s, W, H):
        s.W, s.H = W * SS, H * SS; s.im = Image.new('RGBA', (s.W, s.H), (0, 0, 0, 0))

    def mask(s): return Image.new('L', (s.W, s.H), 0)

    def fill(s, m, col, shade=0.22, light=-1, hi=0.06, outline=True, ol=None, x0=None, x1=None):
        """Fill mask with a soft side gradient (light side brighter, far side darker), then a painted outline from the mask edge.
        Works only inside the mask's bounding box (fast)."""
        bb = m.getbbox()
        if not bb: return
        a = np.array(m.crop(bb), dtype=np.float32) / 255
        lo, hi_ = (bb[0] if x0 is None else x0), (bb[2] if x1 is None else x1)
        t = np.clip((np.arange(bb[0], bb[2]) - lo) / max(1, hi_ - lo), 0, 1)
        if light > 0: t = 1 - t
        f = (1 + hi) - (shade + hi) * t ** 1.4
        rgb = np.array(col[:3], np.float32)[None, None, :] * f[None, :, None]
        layer = np.zeros((bb[3] - bb[1], bb[2] - bb[0], 4), np.float32); layer[..., :3] = np.clip(rgb, 0, 255); layer[..., 3] = a * 255
        s.im.alpha_composite(Image.fromarray(layer.astype(np.uint8), 'RGBA'), dest=(bb[0], bb[1]))
        if outline: s.edge(m, ol)

    def edge(s, m, ol=None):
        ol = int(ol or s.ol)
        bb = m.getbbox()
        if not bb: return
        pad = ol + 2; bx = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(s.W, bb[2] + pad), min(s.H, bb[3] + pad))
        mc = m.crop(bx); k_ = 2 * ol + 1          # full line width outside the shape (was half: 1.9% of head vs Ricks 3.6%)
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_, k_)) if getattr(s, 'round', False) else np.ones((k_, k_), np.uint8)      # round pen for the shaped bodies
        big = Image.fromarray(cv2.dilate(np.array(mc), ker))
        e = np.clip(np.array(big, np.int16) - np.array(mc, np.int16), 0, 255).astype(np.uint8)
        lay = Image.new('RGBA', mc.size, K + (0,)); lay.putalpha(Image.fromarray(e)); s.im.alpha_composite(lay, dest=(bx[0], bx[1]))

    def d(s): return ImageDraw.Draw(s.im)


def volume(cv, m, cx, cy, rx, ry, core=0.32, hi=0.35, rim=0.3, keep_light=False):
    """3D form light on one part: key light from top-left, core shadow lower-right, bounce rim on the far edge, soft spec.
    Works only inside mask m. keep_light: the lit side keeps its own colour (white faces stay white)."""
    bb = m.getbbox()
    if not bb: return
    x0, y0, x1, y1 = bb; a = np.array(m.crop(bb), np.float32) / 255
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); nx = (xx - cx) / rx; ny = (yy - cy) / ry
    r2 = np.clip(nx * nx + ny * ny, 0, 1); nz = np.sqrt(1 - r2)
    L = np.array([-0.55, -0.6, 0.58]); L = L / np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], -1, 1)
    dark = np.clip((0.35 - lam) / 0.9, 0, 1) ** 1.3 * core
    edge = np.clip((r2 - 0.72) / 0.28, 0, 1) * np.clip(nx * 0.8 + ny * 0.3, 0, 1)           # far-side bounce
    spec = np.clip((lam - 0.86) / 0.14, 0, 1) ** 2 * hi
    if keep_light: spec = spec * 0.4
    reg = np.array(cv.im.crop(bb), np.float32); rgb = reg[..., :3]
    rgb = rgb * (1 - dark[..., None] * np.array([1.0, 1.0, 0.82]))                            # cool shadow
    rgb = rgb + (np.array([214, 206, 236]) - rgb) * (edge * rim)[..., None]
    rgb = rgb + (255 - rgb) * spec[..., None]
    reg[..., :3] = reg[..., :3] * (1 - a[..., None]) + np.clip(rgb, 0, 255) * a[..., None]
    cv.im.paste(Image.fromarray(reg.astype(np.uint8), 'RGBA'), bb)


def bean(cv, cx, y0, w, h, wt=0.74, lean=0):
    """Egg torso: narrower top (wt*w), widest near 70%, round bottom."""
    m = cv.mask(); dr = ImageDraw.Draw(m); pts = []
    for i in range(41):
        t = i / 40; y = y0 + t * h
        hw = w / 2 * (wt + (1 - wt) * math.sin(min(1, t / 0.72) * math.pi / 2))
        if t > 0.72: hw *= math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2)) * 0.62 + 0.38 * math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2))
        pts.append((cx + lean * t + hw, y))
    pts += [(2 * cx + lean * (p[1] - y0) / h * 2 - p[0] - lean * (p[1] - y0) / h * 2 + lean * (p[1] - y0) / h * 0, p[1]) for p in reversed(pts)]
    pts2 = []
    for i in range(41):
        t = i / 40; y = y0 + t * h
        hw = w / 2 * (wt + (1 - wt) * math.sin(min(1, t / 0.72) * math.pi / 2))
        if t > 0.72: hw *= math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2))
        pts2.append((cx + hw, y))
    pts2 += [(2 * cx - p[0], p[1]) for p in reversed(pts2)]
    dr.polygon(pts2, fill=255)
    return m


def limb(dr, pts, w):
    dr.line(pts, fill=K + (255,), width=int(w), joint='curve')
    for p in (pts[0], pts[-1]): dr.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=K + (255,))



def flower_print(cv, m, D, cols=((236, 196, 92), (250, 214, 220)), step=0.26, r=0.024, seed=3):
    """Small 5-petal flowers scattered inside mask m (silk dress print)."""
    bb = m.getbbox()
    if not bb: return
    lay = Image.new('RGBA', (cv.W, cv.H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rnd = np.random.RandomState(seed); k = 0
    y = bb[1] + step * D * 0.4
    while y < bb[3]:
        x = bb[0] + (step * D * 0.5 if k % 2 else 0) + rnd.uniform(0, step * D * 0.3)
        while x < bb[2]:
            c = cols[(k + int(x)) % len(cols)]; rr = r * D * rnd.uniform(0.8, 1.15)
            for i in range(5):
                a = 2 * math.pi * i / 5 + k; px, py = x + rr * 0.9 * math.cos(a), y + rr * 0.9 * math.sin(a)
                d.ellipse([px - rr * 0.6, py - rr * 0.6, px + rr * 0.6, py + rr * 0.6], fill=c + (235,))
            d.ellipse([x - rr * 0.35, y - rr * 0.35, x + rr * 0.35, y + rr * 0.35], fill=(170, 40, 40, 255))
            x += step * D
        y += step * D * 0.85; k += 1
    a = np.minimum(np.array(lay.getchannel('A')), np.array(m)); lay.putalpha(Image.fromarray(a)); cv.im.alpha_composite(lay)

# ---------------- clothes ----------------
def clothes(cv, m, sp, cx, y0, w, h, view):
    D = cv.D; ol = cv.ol; main = sp['main']; sec = sp.get('sec', (240, 238, 232)); acc = sp.get('accent', (230, 190, 60))
    top = sp.get('top', 'plain'); dr = cv.d(); sx = sp.get('_sx', 0.1 * D * tk(view))      # 3/4: front details shift toward the turn side
    bb = m.getbbox(); lw = max(2, int(ol * 0.55))

    def sub(fn, col, shade=0.2, outline=True):
        mm = cv.mask(); fn(F255(ImageDraw.Draw(mm))); mm = Image.fromarray(np.minimum(np.array(mm), np.array(m)))
        cv.fill(mm, col, shade=shade, outline=outline, ol=lw, x0=bb[0], x1=bb[2])

    def seam(p, q, col=None, width=None): dr.line([p, q], fill=(col or dk(main, 0.62)) + (255,), width=int(width or lw))

    def stitch(p, q, col=(244, 236, 214)):
        n = 9
        for i in range(n):
            if i % 2: continue
            a, b = i / n, (i + 0.7) / n
            dr.line([(p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a), (p[0] + (q[0] - p[0]) * b, p[1] + (q[1] - p[1]) * b)], fill=col + (255,), width=max(2, lw // 2))

    def buttons(x, ys, col=acc, r=0.022):
        for y in ys: dr.ellipse([x - r * D, y - r * D, x + r * D, y + r * D], fill=col + (255,), outline=K + (255,), width=max(2, lw // 2))

    def belt(y, buckle=acc, col=(40, 32, 30), big=False):
        sub(lambda d_: d_.rectangle([0, y, cv.W, y + 0.075 * D]), col, outline=False)
        bw = (0.11 if big else 0.07) * D
        dr.rounded_rectangle([cx + sx - bw, y - 0.012 * D - (0.02 * D if big else 0), cx + sx + bw, y + 0.087 * D + (0.02 * D if big else 0)], int(0.015 * D), fill=buckle + (255,), outline=K + (255,), width=lw)
        if not big: dr.rectangle([cx + sx - bw * 0.45, y + 0.012 * D, cx + sx + bw * 0.45, y + 0.063 * D], fill=dk(col, 1) + (255,))

    cx2 = cx + sx; ch = y0 + 0.2 * h      # chest line (just under the chin)
    if top == 'stripes':
        for i in range(12):
            yy = y0 + i * h / 11
            if i % 2: sub(lambda d_, yy=yy: d_.rectangle([0, yy, cv.W, yy + h / 22]), sec, outline=False)
    if top in ('diamond', 'scales'):
        pl = Image.new('RGBA', (cv.W, cv.H), (0, 0, 0, 0)); dr_keep = dr; dr = ImageDraw.Draw(pl)
    if top == 'diamond':                  # quilted tunic
        for i in range(-8, 9):
            seam((cx + i * 0.13 * D - h, y0 + h), (cx + i * 0.13 * D + h, y0 - h * 0.0), dk(main, 0.75))
            seam((cx + i * 0.13 * D + h, y0 + h), (cx + i * 0.13 * D - h, y0 - h * 0.0), dk(main, 0.75))
    if top == 'scales':                   # scale armour
        for r in range(9):
            for c in range(-6, 7):
                x = cx + c * 0.09 * D + (0.045 * D if r % 2 else 0); y = y0 + r * 0.11 * D
                dr.arc([x - 0.05 * D, y - 0.04 * D, x + 0.05 * D, y + 0.06 * D], 0, 180, fill=dk(main, 0.6) + (255,), width=max(2, lw // 2))
                dr.ellipse([x - 0.01 * D, y + 0.02 * D, x + 0.01 * D, y + 0.04 * D], fill=acc + (255,))
    if top in ('diamond', 'scales'):
        pl.putalpha(Image.fromarray(np.minimum(np.array(pl.getchannel('A')), np.array(m)))); cv.im.alpha_composite(pl); dr = dr_keep
    if top in ('uniform', 'khaki'):
        for s_ in (-1, 1):
            px = cx2 + s_ * 0.2 * D
            dr.rounded_rectangle([px - 0.11 * D, ch + 0.05 * D, px + 0.11 * D, ch + 0.25 * D], int(0.02 * D), fill=dk(main, 0.92) + (255,), outline=dk(main, 0.55) + (255,), width=lw)
            dr.polygon([(px - 0.12 * D, ch + 0.04 * D), (px + 0.12 * D, ch + 0.04 * D), (px + 0.1 * D, ch + 0.11 * D), (px - 0.1 * D, ch + 0.11 * D)], fill=dk(main, 0.8) + (255,), outline=dk(main, 0.5) + (255,))
        seam((cx2, ch - 0.1 * D), (cx2, y0 + 0.78 * h)); buttons(cx2, [ch + 0.08 * D, ch + 0.25 * D, ch + 0.42 * D], dk(main, 0.6) if top == 'khaki' else acc)
        if sp.get('badge'):
            bx, by = cx2 + 0.2 * D, ch - 0.02 * D; star(dr, bx, by, 0.06 * D, acc, lw)
        belt(y0 + 0.78 * h, acc if top == 'uniform' else (200, 170, 90))
    if top == 'suit':
        sub(lambda d_: d_.polygon([(cx2 - 0.26 * D, y0 - 0.1 * D), (cx2 + 0.26 * D, y0 - 0.1 * D), (cx2, ch + 0.34 * D)]), sec, outline=True)
        for s_ in (-1, 1): sub(lambda d_, s_=s_: d_.polygon([(cx2 + s_ * 0.27 * D, y0 - 0.1 * D), (cx2 + s_ * 0.06 * D, ch + 0.24 * D), (cx2 + s_ * 0.02 * D, ch + 0.36 * D), (cx2 + s_ * 0.36 * D, ch + 0.05 * D)]), dk(main, 0.8))
        tie = sp.get('tie')
        if tie == 'bow':
            dr.polygon([(cx2, ch + 0.02 * D), (cx2 - 0.09 * D, ch - 0.04 * D), (cx2 - 0.09 * D, ch + 0.08 * D)], fill=(20, 20, 24, 255)); dr.polygon([(cx2, ch + 0.02 * D), (cx2 + 0.09 * D, ch - 0.04 * D), (cx2 + 0.09 * D, ch + 0.08 * D)], fill=(20, 20, 24, 255))
        elif tie:
            dr.polygon([(cx2 - 0.035 * D, ch - 0.02 * D), (cx2 + 0.035 * D, ch - 0.02 * D), (cx2 + 0.05 * D, ch + 0.45 * D), (cx2, ch + 0.52 * D), (cx2 - 0.05 * D, ch + 0.45 * D)], fill=tie + (255,), outline=K + (255,))
            if sp.get('tie_stripes'):
                for k_ in range(5): seam((cx2 - 0.04 * D, ch + 0.06 * D + k_ * 0.08 * D), (cx2 + 0.045 * D, ch + 0.02 * D + k_ * 0.08 * D), dk(tie, 0.6))
        
        buttons(cx2 + 0.03 * D, [ch + 0.5 * D, ch + 0.62 * D], dk(main, 0.55))
    if top == 'shirt_tie':                # white shirt, no jacket
        seam((cx2, ch), (cx2, y0 + h * 0.95), dk(main, 0.8)); tie = sp.get('tie', (150, 100, 50))
        dr.polygon([(cx2 - 0.035 * D, ch - 0.02 * D), (cx2 + 0.035 * D, ch - 0.02 * D), (cx2 + 0.055 * D, ch + 0.5 * D), (cx2, ch + 0.58 * D), (cx2 - 0.055 * D, ch + 0.5 * D)], fill=tie + (255,), outline=K + (255,))
        for k_ in range(6): seam((cx2 - 0.045 * D, ch + 0.06 * D + k_ * 0.08 * D), (cx2 + 0.05 * D, ch + 0.02 * D + k_ * 0.08 * D), dk(tie, 0.55))
        dr.polygon([(cx2 - 0.13 * D, ch - 0.1 * D), (cx2, ch), (cx2 - 0.06 * D, ch + 0.05 * D)], fill=sec + (255,), outline=dk(main, 0.6) + (255,))
        dr.polygon([(cx2 + 0.13 * D, ch - 0.1 * D), (cx2, ch), (cx2 + 0.06 * D, ch + 0.05 * D)], fill=sec + (255,), outline=dk(main, 0.6) + (255,))
    if top == 'vest':                     # waistcoat over a dark jacket/shirt (sec = shirt/jacket)
        sub(lambda d_: d_.rectangle([0, 0, cv.W, cv.H]), sec, outline=False)
        sub(lambda d_: d_.polygon([(cx2 - 0.4 * D, y0 - 0.1 * D), (cx2 - 0.04 * D, ch + 0.15 * D), (cx2 - 0.04 * D, y0 + h), (cx2 - 0.6 * D, y0 + h)]), main)
        sub(lambda d_: d_.polygon([(cx2 + 0.4 * D, y0 - 0.1 * D), (cx2 + 0.04 * D, ch + 0.15 * D), (cx2 + 0.04 * D, y0 + h), (cx2 + 0.6 * D, y0 + h)]), main)
        if sp.get('vest_mode') == 'open':
            sub(lambda d_: d_.rectangle([cx2 - 0.12 * D, 0, cx2 + 0.12 * D, cv.H]), sp.get('shirt', (60, 170, 170)), outline=True)
        else:
            buttons(cx2, [ch + 0.25 * D + i * 0.12 * D for i in range(4)], acc)
            if sp.get('chain'): dr.arc([cx2 - 0.02 * D, ch + 0.3 * D, cx2 + 0.3 * D, ch + 0.55 * D], 0, 180, fill=acc + (255,), width=lw)
        if sp.get('tie') == 'bow': dr.polygon([(cx2, ch + 0.02 * D), (cx2 - 0.08 * D, ch - 0.03 * D), (cx2 - 0.08 * D, ch + 0.07 * D)], fill=(20, 20, 24, 255)); dr.polygon([(cx2, ch + 0.02 * D), (cx2 + 0.08 * D, ch - 0.03 * D), (cx2 + 0.08 * D, ch + 0.07 * D)], fill=(20, 20, 24, 255))
        if sp.get('neck'): dr.polygon([(cx2 - 0.12 * D, ch - 0.05 * D), (cx2 + 0.12 * D, ch - 0.05 * D), (cx2, ch + 0.16 * D)], fill=sp['neck'] + (255,), outline=K + (255,))
        if sp.get('belt'): belt(y0 + 0.8 * h, (220, 190, 110), big=True)
    if top == 'polo':
        dr.polygon([(cx2 - 0.16 * D, ch - 0.12 * D), (cx2, ch - 0.02 * D), (cx2 - 0.1 * D, ch + 0.06 * D)], fill=dk(main, 0.9) + (255,), outline=K + (255,))
        dr.polygon([(cx2 + 0.16 * D, ch - 0.12 * D), (cx2, ch - 0.02 * D), (cx2 + 0.1 * D, ch + 0.06 * D)], fill=dk(main, 0.9) + (255,), outline=K + (255,))
        seam((cx2, ch - 0.02 * D), (cx2, ch + 0.2 * D)); buttons(cx2, [ch + 0.06 * D, ch + 0.15 * D], (240, 240, 236), 0.016)
        dr.rounded_rectangle([cx2 + 0.14 * D, ch + 0.08 * D, cx2 + 0.32 * D, ch + 0.15 * D], int(0.01 * D), fill=(246, 244, 240, 255), outline=K + (255,), width=max(2, lw // 2))   # blank name tag
    if top == 'fringe':                   # western shirt with cream stitch fringe on the chest
        for s_ in (-1, 1):
            for k_ in range(6):
                x = cx2 + s_ * (0.06 + k_ * 0.045) * D
                stitch((x, ch + 0.0 * D), (x + s_ * 0.0, ch + (0.16 + 0.02 * k_) * D))
        seam((cx2, ch), (cx2, y0 + 0.9 * h)); buttons(cx2, [ch + 0.25 * D, ch + 0.38 * D, ch + 0.51 * D], (244, 236, 214), 0.016)
        if sp.get('belt'): belt(y0 + 0.8 * h, (220, 190, 110), big=True)
    if top == 'chef':
        for s_ in (-1, 1): buttons(cx2 + s_ * 0.09 * D, [ch + 0.05 * D, ch + 0.17 * D, ch + 0.29 * D], (236, 236, 230), 0.02)
        sub(lambda d_: d_.rounded_rectangle([cx2 - 0.3 * D, ch + 0.38 * D, cx2 + 0.3 * D, y0 + h + 0.1 * D], int(0.04 * D)), (250, 250, 248))
        seam((cx2 - 0.3 * D, ch + 0.38 * D), (cx2 - 0.2 * D, ch + 0.12 * D), (60, 60, 64)); seam((cx2 + 0.3 * D, ch + 0.38 * D), (cx2 + 0.2 * D, ch + 0.12 * D), (60, 60, 64))
        dr.rounded_rectangle([cx2 - 0.12 * D, ch + 0.5 * D, cx2 + 0.12 * D, ch + 0.64 * D], int(0.01 * D), outline=(200, 200, 196, 255), width=lw)
        dr.polygon([(cx2 - 0.05 * D, ch - 0.06 * D), (cx2 + 0.05 * D, ch - 0.06 * D), (cx2, ch + 0.04 * D)], fill=(200, 40, 40, 255))
    if top == 'overalls':                 # sec = overall colour, main = shirt
        sub(lambda d_: d_.rectangle([0, y0 + 0.5 * h, cv.W, cv.H]), sec)
        sub(lambda d_: d_.rounded_rectangle([cx2 - 0.2 * D, ch + 0.08 * D, cx2 + 0.2 * D, y0 + 0.6 * h], int(0.03 * D)), sec)
        for s_ in (-1, 1):
            dr.line([(cx2 + s_ * 0.17 * D, ch + 0.1 * D), (cx2 + s_ * 0.3 * D, y0 - 0.05 * D)], fill=sec + (255,), width=int(0.06 * D))
            buttons(cx2 + s_ * 0.15 * D, [ch + 0.13 * D], acc, 0.025)
        dr.rounded_rectangle([cx2 - 0.09 * D, ch + 0.18 * D, cx2 + 0.09 * D, ch + 0.32 * D], int(0.01 * D), outline=dk(sec, 0.55) + (255,), width=lw)
        if sp.get('patch'): dr.rounded_rectangle([cx2 - 0.05 * D, ch + 0.2 * D, cx2 + 0.05 * D, ch + 0.29 * D], 3, fill=sp['patch'] + (255,))
        stitch((cx2 - 0.2 * D, y0 + 0.62 * h), (cx2 + 0.2 * D, y0 + 0.62 * h))
    if top == 'tank':
        for s_ in (-1, 1): sub(lambda d_, s_=s_: d_.ellipse([cx2 + s_ * 0.38 * D - 0.14 * D, y0 - 0.05 * D, cx2 + s_ * 0.38 * D + 0.14 * D, y0 + 0.35 * D]), SKIN, shade=0.15)
        for k_ in range(-5, 6): seam((cx2 + k_ * 0.06 * D, ch + 0.1 * D), (cx2 + k_ * 0.06 * D, y0 + 0.7 * h), dk(main, 0.85), max(2, lw // 2))
        sub(lambda d_: d_.rectangle([0, y0 + 0.7 * h, cv.W, cv.H]), sp.get('bottom', (60, 76, 140)))
        if sp.get('tattoo'): anchor(dr, cx2 - 0.3 * D, ch + 0.05 * D, 0.06 * D, (60, 80, 150), lw)
    if top == 'dress':
        seam((cx2, ch - 0.05 * D), (cx2, y0 + h)); buttons(cx2, [ch + i * 0.1 * D for i in range(7)], dk(main, 0.55), 0.016)
        sub(lambda d_: d_.rectangle([cx2 - 0.12 * D, y0 - 0.2 * D, cx2 + 0.12 * D, ch + 0.02 * D]), dk(main, 0.85))
    if top == 'apron':                    # dotted dress with a cream apron, pocket and bow strap
        for r_ in range(9):
            for c_ in range(-6, 7):
                x_ = cx2 + (c_ + 0.5 * (r_ % 2)) * 0.15 * D; y_ = y0 + (0.06 + r_ * 0.12) * D; dr.ellipse([x_ - 0.017 * D, y_ - 0.017 * D, x_ + 0.017 * D, y_ + 0.017 * D], fill=tuple(acc) + (255,))
        sub(lambda d_: d_.polygon([(cx2 - 0.17 * D, y0 + 0.42 * h), (cx2 + 0.17 * D, y0 + 0.42 * h), (cx2 + 0.27 * D, y0 + 0.88 * h), (cx2 - 0.27 * D, y0 + 0.88 * h)]), sec)
        dr.line([(cx2 - 0.7 * D, y0 + 0.43 * h), (cx2 + 0.7 * D, y0 + 0.43 * h)], fill=tuple(sec) + (255,), width=int(0.045 * D))
        dr.rounded_rectangle([cx2 - 0.1 * D, y0 + 0.56 * h, cx2 + 0.1 * D, y0 + 0.72 * h], int(0.015 * D), outline=dk(sec, 0.6) + (255,), width=lw)
        dr.arc([cx2 - 0.15 * D, y0 - 0.13 * D, cx2 + 0.15 * D, y0 + 0.13 * D], 0, 180, fill=tuple(sec) + (255,), width=int(0.04 * D))
    if top == 'gala':                     # rich lady's party dress: dotted hem band, waist sash, two rows of pearls, gold brooch
        sub(lambda d_: d_.rectangle([0, y0 + 0.84 * h, cv.W, cv.H]), dk(main, 0.80))
        for c_ in range(-7, 8): x_ = cx2 + c_ * 0.115 * D; y_ = y0 + 0.915 * h; dr.ellipse([x_ - 0.022 * D, y_ - 0.022 * D, x_ + 0.022 * D, y_ + 0.022 * D], fill=tuple(sec) + (255,))
        sub(lambda d_: d_.rectangle([0, y0 + 0.44 * h, cv.W, y0 + 0.53 * h]), tuple(acc))
        for x_ in (-0.24, 0.22): seam((cx2 + x_ * 0.9 * D, y0 + 0.56 * h), (cx2 + x_ * 1.35 * D, y0 + 0.82 * h))
        for rw_, n_ in ((0.20, 9), (0.29, 12)):
            for i in range(n_ + 1):
                a_ = math.pi * (0.06 + 0.88 * i / n_); x_ = cx2 + rw_ * 0.95 * D * math.cos(a_); y_ = y0 - 0.02 * D + rw_ * 0.86 * D * math.sin(a_); r_ = 0.029 * D
                dr.ellipse([x_ - r_, y_ - r_, x_ + r_, y_ + r_], fill=(250, 246, 236, 255), outline=(120, 96, 90, 255), width=max(1, lw // 3))
    if top == 'qipao':                    # silk qipao: flower print, mandarin collar, diagonal opening with gold frog buttons
        flower_print(cv, m, D)
        sub(lambda d_: d_.rounded_rectangle([cx2 - 0.15 * D, y0 - 0.06 * D, cx2 + 0.15 * D, y0 + 0.07 * D], int(0.03 * D)), dk(main, 0.8))
        op = [(cx2 - 0.02 * D, y0 + 0.07 * D), (cx2 + 0.08 * D, y0 + 0.16 * D), (cx2 + 0.3 * D, y0 + 0.26 * D)]
        dr.line(op, fill=acc + (255,), width=lw, joint='curve')
        for (bx_, by_) in ((cx2 + 0.03 * D, y0 + 0.11 * D), (cx2 + 0.14 * D, y0 + 0.19 * D), (cx2 + 0.25 * D, y0 + 0.24 * D)):
            dr.line([(bx_ - 0.045 * D, by_), (bx_ + 0.045 * D, by_)], fill=acc + (255,), width=int(lw * 1.3)); dr.ellipse([bx_ - 0.018 * D, by_ - 0.018 * D, bx_ + 0.018 * D, by_ + 0.018 * D], fill=acc + (255,), outline=K + (255,))
    if top == 'hivis':
        sub(lambda d_: d_.polygon([(cx2 - 0.5 * D, y0), (cx2 - 0.08 * D, ch + 0.1 * D), (cx2 - 0.08 * D, y0 + h), (cx2 - 0.6 * D, y0 + h)]), sec)
        sub(lambda d_: d_.polygon([(cx2 + 0.5 * D, y0), (cx2 + 0.08 * D, ch + 0.1 * D), (cx2 + 0.08 * D, y0 + h), (cx2 + 0.6 * D, y0 + h)]), sec)
        for y in (0.55, 0.75): sub(lambda d_, y=y: d_.rectangle([0, y0 + y * h, cv.W, y0 + y * h + 0.05 * D]), (226, 226, 220), outline=False)
    if top == 'sweater':
        sub(lambda d_: d_.rectangle([0, y0 + 0.86 * h, cv.W, cv.H]), dk(main, 0.85))
        for k_ in range(-8, 9): seam((cx + k_ * 0.05 * D, y0 + 0.87 * h), (cx + k_ * 0.05 * D, y0 + h), dk(main, 0.6), max(2, lw // 2))
        dr.arc([cx2 - 0.2 * D, ch - 0.24 * D, cx2 + 0.2 * D, ch + 0.06 * D], 0, 180, fill=dk(main, 0.6) + (255,), width=lw)
        if sp.get('collar'): dr.polygon([(cx2 - 0.14 * D, ch - 0.06 * D), (cx2, ch + 0.04 * D), (cx2 + 0.14 * D, ch - 0.06 * D), (cx2, ch - 0.02 * D)], fill=sp['collar'] + (255,), outline=K + (255,))
    if top == 'robe':                     # soft bathrobe: wide light collar, tied belt with two ends, fluffy hem
        sub(lambda d_: d_.rectangle([0, y0 + 0.88 * h, cv.W, cv.H]), tuple(sec))
        seam((cx2 - 0.02 * D, y0 + 0.44 * h), (cx2 - 0.06 * D, y0 + 0.88 * h))
        for s_ in (1, -1): dr.polygon([(cx2 + s_ * 0.21 * D, y0 - 0.02 * h), (cx2 + s_ * 0.08 * D, y0 - 0.02 * h), (cx2 - s_ * 0.03 * D, y0 + 0.42 * h), (cx2 + s_ * 0.06 * D, y0 + 0.42 * h), (cx2 + s_ * 0.22 * D, y0 + 0.16 * h)], fill=tuple(sec) + (255,), outline=K + (255,))
        sub(lambda d_: d_.rectangle([0, y0 + 0.42 * h, cv.W, y0 + 0.52 * h]), tuple(sec))
        for s_ in (1, -1): dr.polygon([(cx2 - 0.01 * D, y0 + 0.47 * h), (cx2 + s_ * 0.05 * D + 0.03 * D, y0 + 0.74 * h), (cx2 + s_ * 0.05 * D - 0.03 * D, y0 + 0.74 * h)], fill=tuple(sec) + (255,), outline=K + (255,))
        dr.ellipse([cx2 - 0.055 * D, y0 + 0.42 * h, cx2 + 0.055 * D, y0 + 0.53 * h], fill=tuple(sec) + (255,), outline=K + (255,), width=lw)
    if top == 'raincoat':
        seam((cx2, ch - 0.05 * D), (cx2, y0 + h)); buttons(cx2 - 0.04 * D, [ch + 0.1 * D, ch + 0.28 * D, ch + 0.46 * D], dk(main, 0.6), 0.024)
        for s_ in (-1, 1): dr.rounded_rectangle([cx2 + s_ * 0.22 * D - 0.1 * D, y0 + 0.6 * h, cx2 + s_ * 0.22 * D + 0.1 * D, y0 + 0.75 * h], int(0.015 * D), outline=dk(main, 0.55) + (255,), width=lw)
    if top in ('plain', 'pyjama', 'tshirt', 'blouse', 'prison'):
        dr.arc([cx2 - 0.16 * D, ch - 0.22 * D, cx2 + 0.16 * D, ch + 0.04 * D], 0, 180, fill=dk(main, 0.6) + (255,), width=lw)
        if top == 'pyjama': seam((cx2, ch), (cx2, y0 + h)); buttons(cx2, [ch + 0.12 * D, ch + 0.3 * D, ch + 0.48 * D], (236, 232, 220), 0.018)
        if top == 'prison': dr.rectangle([cx2 + 0.12 * D, ch + 0.1 * D, cx2 + 0.3 * D, ch + 0.18 * D], fill=(240, 240, 236, 255), outline=K + (255,), width=max(2, lw // 2))
        if top == 'tshirt' and sp.get('strap'): dr.line([(cx2 - 0.3 * D, ch - 0.05 * D), (cx2 + 0.25 * D, y0 + 0.75 * h)], fill=(30, 30, 30, 255), width=int(0.03 * D))
    if top == 'coat':                     # long navy/brown coat with gold buttons and trim
        seam((cx2, ch - 0.05 * D), (cx2, y0 + h))
        for s_ in (-1, 1): buttons(cx2 + s_ * 0.1 * D, [ch + 0.1 * D + i * 0.13 * D for i in range(4)], acc, 0.022)
        if sp.get('trim'): sub(lambda d_: d_.rectangle([0, y0 + 0.85 * h, cv.W, y0 + 0.9 * h]), sp['trim'], outline=False)
    if top == 'jacket_zip':
        seam((cx2, ch - 0.05 * D), (cx2, y0 + h), (200, 200, 200), max(2, lw // 2))
        for s_ in (-1, 1): seam((cx2 + s_ * 0.12 * D, y0 + 0.55 * h), (cx2 + s_ * 0.28 * D, y0 + 0.62 * h))
    if top == 'blackops':
        seam((cx2 + 0.1 * D, ch + 0.1 * D), (cx2 + 0.25 * D, ch + 0.12 * D), (90, 90, 100)); belt(y0 + 0.78 * h, (70, 70, 80), (20, 20, 24))
    if top in ('guardcoat', 'marshal'):   # own parade coats: gold collar, shoulder pads, two rows of buttons; marshal = wide sash, guardcoat = cream cross straps and a small gold medal hook
        sub(lambda d_: d_.rectangle([0, y0 + 0.9 * h, cv.W, cv.H]), tuple(acc), outline=False)
        if top == 'marshal':
            sub(lambda d_: d_.polygon([(cx2 - 0.62 * D, y0 + 0.02 * h), (cx2 - 0.34 * D, y0 - 0.1 * h), (cx2 + 0.62 * D, y0 + 0.66 * h), (cx2 + 0.62 * D, y0 + 0.9 * h)]), tuple(sec))
            for dx_, dy_, rc in ((0.13, 0.20, (40, 92, 190)), (0.27, 0.24, (244, 240, 226)), (0.41, 0.29, (250, 170, 40))):
                mx_, my_ = cx2 + dx_ * D, y0 + dy_ * h; dr.rectangle([mx_ - 0.042 * D, my_, mx_ + 0.042 * D, my_ + 0.10 * D], fill=rc + (255,), outline=K + (255,), width=max(2, lw // 2)); r_ = 0.056 * D; dr.ellipse([mx_ - r_, my_ + 0.09 * D, mx_ + r_, my_ + 0.09 * D + 2 * r_], fill=tuple(acc) + (255,), outline=K + (255,), width=max(2, lw // 2))
            belt(y0 + 0.74 * h, acc, dk(main, 0.55), big=True)
        else:
            for s_ in (-1, 1): sub(lambda d_, s_=s_: d_.polygon([(cx2 + s_ * 0.36 * D, y0 - 0.05 * h), (cx2 + s_ * 0.22 * D, y0 - 0.05 * h), (cx2 - s_ * 0.36 * D, y0 + 0.74 * h), (cx2 - s_ * 0.24 * D, y0 + 0.74 * h)]), tuple(sec))
            sub(lambda d_: d_.rectangle([0, y0 + 0.72 * h, cv.W, y0 + 0.81 * h]), tuple(sec)); dr.rounded_rectangle([cx2 - 0.075 * D, y0 + 0.705 * h, cx2 + 0.075 * D, y0 + 0.825 * h], int(0.015 * D), fill=tuple(acc) + (255,), outline=K + (255,), width=lw)
            buttons(cx2, [y0 + 0.25 * h, y0 + 0.55 * h], acc, 0.03)
            if sp.get('hook'):                # the empty place for a medal: two sewing holes and a gold hook
                hx_, hy_ = cx2 + 0.24 * D, y0 + 0.42 * h; dr.rounded_rectangle([hx_ - 0.075 * D, hy_ - 0.028 * D, hx_ + 0.075 * D, hy_ + 0.012 * D], int(0.01 * D), fill=tuple(acc) + (255,), outline=K + (255,), width=max(2, lw // 2)); dr.arc([hx_ - 0.04 * D, hy_ + 0.02 * D, hx_ + 0.04 * D, hy_ + 0.115 * D], -95, 190, fill=K + (255,), width=int(0.034 * D)); dr.arc([hx_ - 0.034 * D, hy_ + 0.026 * D, hx_ + 0.034 * D, hy_ + 0.109 * D], -95, 185, fill=tuple(acc) + (255,), width=int(0.02 * D))
            if sp.get('medal1'):
                hx_, hy_ = cx2 + 0.24 * D, y0 + 0.36 * h; dr.rectangle([hx_ - 0.045 * D, hy_, hx_ + 0.045 * D, hy_ + 0.10 * D], fill=(200, 40, 44, 255), outline=K + (255,), width=max(2, lw // 2)); dr.ellipse([hx_ - 0.06 * D, hy_ + 0.09 * D, hx_ + 0.06 * D, hy_ + 0.21 * D], fill=tuple(acc) + (255,), outline=K + (255,), width=max(2, lw // 2))
        for s_ in (-1, 1): sub(lambda d_, s_=s_: d_.ellipse([cx2 + s_ * 0.36 * D - 0.15 * D, y0 - 0.03 * h, cx2 + s_ * 0.36 * D + 0.15 * D, y0 + 0.17 * h]), tuple(acc))
        sub(lambda d_: d_.rounded_rectangle([cx2 - 0.21 * D, y0 - 0.1 * h, cx2 + 0.21 * D, y0 + 0.13 * h], int(0.03 * D)), tuple(acc) if top == 'guardcoat' else tuple(sec))
    if sp.get('belt_plain'): belt(y0 + 0.8 * h, (200, 170, 90))


def star(dr, x, y, r, col, lw):
    pts = [(x + (r if i % 2 == 0 else r * 0.45) * math.sin(i * math.pi / 5), y - (r if i % 2 == 0 else r * 0.45) * math.cos(i * math.pi / 5)) for i in range(10)]
    dr.polygon(pts, fill=col + (255,), outline=K + (255,), width=max(2, lw // 2))


def anchor(dr, x, y, r, col, lw):
    dr.line([(x, y - r), (x, y + r)], fill=col + (255,), width=lw); dr.arc([x - r, y, x + r, y + r * 1.2], 0, 180, fill=col + (255,), width=lw)
    dr.line([(x - r * 0.5, y - r * 0.5), (x + r * 0.5, y - r * 0.5)], fill=col + (255,), width=lw)


# ---------------- face ----------------
EXPR = dict(
    deadpan=dict(eyes='half', brow=0.0, tilt=0.0, mouth='line'),
    happy=dict(eyes='happy', brow=0.03, tilt=-0.3, mouth='grin'),
    smug=dict(eyes='half', brow=0.0, tilt=0.0, mouth='smirk', one_up=True, look=0.4),
    angry=dict(eyes='angry', brow=-0.02, tilt=1.0, mouth='teeth'),
    shocked=dict(eyes='wide', brow=0.06, tilt=-0.8, mouth='o'),
    closed=dict(eyes='closed', brow=0.0, tilt=-0.2, mouth='smile'),
)
EYE_SET = dict(          # every eye type seen in the 13 hits, with the brow that goes with it
    half=dict(brow=0.0, tilt=0.0), open=dict(brow=0.01, tilt=0.0), wide=dict(brow=0.06, tilt=-0.8), blank=dict(brow=0.06, tilt=-0.8),
    happy=dict(brow=0.03, tilt=-0.3), closed=dict(brow=0.0, tilt=-0.2), sleepy=dict(brow=-0.01, tilt=-0.2), squint=dict(brow=-0.01, tilt=0.5),
    wink=dict(brow=0.0, tilt=0.0, one_up=True), sad=dict(brow=0.03, tilt=-1.2), angry=dict(brow=-0.02, tilt=1.0),
    look_l=dict(brow=0.0, tilt=0.0), look_r=dict(brow=0.0, tilt=0.0), glow=dict(brow=-0.02, tilt=1.0), glow_blue=dict(brow=0.02, tilt=0.0),
    spiral=dict(brow=0.04, tilt=-0.5), dizzy=dict(brow=0.03, tilt=-0.6),
    dot=dict(brow=0.02, tilt=0.0), googly=dict(brow=0.05, tilt=-0.6), pain=dict(brow=-0.01, tilt=1.2), side_glance=dict(brow=0.0, tilt=0.3),
    electric=dict(brow=0.06, tilt=-0.8), eyepatch=dict(brow=0.0, tilt=0.4))
MOUTH_SET = ['line', 'smirk', 'smile', 'o', 'grin', 'teeth', 'wavy', 'frown', 'tongue', 'laugh', 'grin_open', 'sneer']
for _k, _v in EYE_SET.items(): EXPR.setdefault('eye_' + _k, dict(_v, eyes=_k, mouth='line'))
for _m in MOUTH_SET: EXPR.setdefault('mouth_' + _m, dict(eyes='half', brow=0.0, tilt=0.0, mouth=_m))
EXPR.update(scared=dict(eyes='wide', brow=0.06, tilt=-0.9, mouth='wavy', sweat=True), crazy=dict(eyes='googly', brow=0.05, tilt=-0.6, mouth='tongue'),
            pain=dict(eyes='pain', brow=-0.01, tilt=1.2, mouth='teeth', sweat=True), laughing=dict(eyes='happy', brow=0.04, tilt=-0.4, mouth='laugh'),
            villain=dict(eyes='glow', brow=-0.02, tilt=1.1, mouth='sneer'), suspicious=dict(eyes='side_glance', brow=0.0, tilt=0.4, mouth='frown'))


class _Null:
    def __getattr__(s, n): return lambda *a, **k: None


NULL = _Null()


def face(cv, sp, X, Y, D, view, expr):
    e = dict(EXPR.get(expr, EXPR['deadpan'])); e.update(sp.get('face', {}).get(expr, {}))
    real = cv.d(); dr = real; ol = cv.ol; fx = 0.16 * D * tk(view)
    P = sp.get('_parts', ('eyes', 'brows', 'mouth'))
    ey = Y + 0.52 * D - D / 2 + (sp.get('eye_drop', 0) * D); gap = 0.15 * D; sq = 1.0 - 0.15 * tk(view)
    eyecol = sp.get('eye_col', (36, 28, 36))
    look = e.get('look', 0) * 0.02 * D
    if sp.get('eye_mask') and 'eyes' in P:           # thief eye mask: black band across the eyes, white holes, knot tails at the back
        mb = cv.mask(); md = ImageDraw.Draw(mb); md.rectangle([X - 0.6 * D, ey - 0.1 * D, X + 0.6 * D, ey + 0.095 * D], fill=255)
        hd_ = cv.mask(); ImageDraw.Draw(hd_).ellipse([X - D / 2 * 1.03, Y - D / 2, X + D / 2 * 1.03, Y + D / 2], fill=255)
        mb = Image.fromarray(np.minimum(np.array(mb), np.array(hd_))); md = ImageDraw.Draw(mb)
        for s_ in (-1, 1):
            ex_ = X + fx + s_ * gap * (sq if s_ < 0 else 1); vis = True
            if '_ang' in sp:
                lon = math.radians(sp['_ang'] + s_ * 19); ex_ = X + 0.47 * D * math.sin(lon); vis = math.cos(lon) > 0.12
            if vis: md.ellipse([ex_ - 0.115 * D, ey - 0.078 * D, ex_ + 0.115 * D, ey + 0.074 * D], fill=0)
        cv.fill(mb, (26, 26, 32), shade=0.2, hi=0.1)
    for s_ in (-1, 1):
        ex = X + fx + s_ * gap * (sq if s_ < 0 else 1) ; ew, eh = 0.075 * D * (sq if s_ < 0 else 1), 0.06 * D
        hid = False
        if '_ang' in sp:                                   # rig: features sit on the ball, slide round it and hide past the edge
            lon = math.radians(sp['_ang'] + s_ * 19); ex = X + 0.47 * D * math.sin(lon); c_l = math.cos(lon)
            hid = c_l < 0.12; ew = ew * max(0.35, c_l) ** 0.6
        kind = e['eyes']; dr = real if ('eyes' in P and not hid) else NULL
        if sp.get('sunglasses'):
            dr.rounded_rectangle([ex - 0.1 * D, ey - 0.06 * D, ex + 0.1 * D, ey + 0.06 * D], int(0.04 * D), fill=(20, 20, 26, 255), outline=K + (255,), width=ol // 2)
            dr.line([(ex - 0.05 * D, ey - 0.03 * D), (ex - 0.0 * D, ey - 0.04 * D)], fill=(120, 120, 140, 255), width=ol // 3)
            kind = '_shades'
        if kind == 'half' or kind == 'angry':
            lid = ey - eh * 0.1; sl = (s_ * 0.03 * D if kind == 'angry' else 0)
            def lidy(x): return lid + sl * (x - ex) / ew * (-1)
            pts = []
            for i in range(49):
                a_ = 2 * math.pi * i / 48; x = ex + look + ew * math.cos(a_); y = ey + eh * math.sin(a_)
                pts.append((x, max(y, lidy(x))))
            dr.polygon(pts, fill=eyecol + (255,))
            dr.line([(ex - ew * 1.25 + look, lidy(ex - ew * 1.25 + look)), (ex + ew * 1.25 + look, lidy(ex + ew * 1.25 + look))], fill=K + (255,), width=int(ol * 0.9))
        elif kind == 'sleepy':
            lid = ey + eh * 0.25
            pts = [(ex + ew * math.cos(2 * math.pi * i / 48), max(ey + eh * math.sin(2 * math.pi * i / 48), lid)) for i in range(49)]
            dr.polygon(pts, fill=eyecol + (255,)); dr.line([(ex - ew * 1.25, lid), (ex + ew * 1.25, lid)], fill=K + (255,), width=int(ol * 0.9))
        elif kind == 'squint':
            dr.line([(ex - ew, ey), (ex + ew, ey)], fill=K + (255,), width=int(ol * 1.1))
        elif kind == 'wink':
            if s_ < 0: dr.arc([ex - ew, ey - eh * 1.4, ex + ew, ey + eh * 0.6], 20, 160, fill=K + (255,), width=int(ol))
            else: dr.ellipse([ex - ew * 0.75, ey - eh * 1.2, ex + ew * 0.75, ey + eh * 1.2], fill=eyecol + (255,))
        elif kind == 'sad':
            dr.ellipse([ex - ew * 0.7, ey - eh * 1.0, ex + ew * 0.7, ey + eh * 1.2], fill=eyecol + (255,))
            dr.polygon([(ex - ew * 1.3, ey - eh * 1.6), (ex + ew * 1.3, ey - eh * 1.6), (ex + s_ * ew * 1.3, ey - eh * 1.6), (ex - s_ * ew * 1.3, ey - eh * 0.1)], fill=SKIN + (255,)) if False else None
        elif kind in ('look_l', 'look_r'):
            sh = (-1 if kind == 'look_l' else 1) * 0.035 * D
            dr.ellipse([ex - ew * 0.75 + sh, ey - eh * 1.2, ex + ew * 0.75 + sh, ey + eh * 1.2], fill=eyecol + (255,))
        elif kind == 'blank':
            r = 0.085 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.8))
        elif kind == 'dot':
            r = 0.04 * D; dr.ellipse([ex - r, ey - r * 1.15, ex + r, ey + r * 1.15], fill=eyecol + (255,))
        elif kind == 'googly':
            r = 0.085 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.8))
            ox, oy = (0.035 * D, -0.03 * D) if s_ < 0 else (-0.02 * D, 0.035 * D); q = 0.03 * D
            dr.ellipse([ex + ox - q, ey + oy - q, ex + ox + q, ey + oy + q], fill=K + (255,))
        elif kind == 'pain':
            a_ = 0.06 * D; w_ = int(ol)
            pts = [(ex + s_ * a_, ey - a_ * 0.8), (ex - s_ * a_ * 0.6, ey), (ex + s_ * a_, ey + a_ * 0.8)]
            dr.line(pts, fill=K + (255,), width=w_, joint='curve')
        elif kind == 'side_glance':
            sh = 0.04 * D; lid = ey - eh * 0.15
            pts = [(ex + sh + ew * 0.8 * math.cos(2 * math.pi * i / 48), max(ey + eh * 1.1 * math.sin(2 * math.pi * i / 48), lid)) for i in range(49)]
            dr.polygon(pts, fill=eyecol + (255,)); dr.line([(ex - ew * 1.2, lid), (ex + ew * 1.2, lid)], fill=K + (255,), width=int(ol * 0.9))
        elif kind == 'electric':
            r = 0.085 * D; dr.ellipse([ex - r * 1.4, ey - r * 1.4, ex + r * 1.4, ey + r * 1.4], fill=(255, 236, 120, 120))
            dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 226, 60, 255), outline=K + (255,), width=ol // 2)
            dr.ellipse([ex - r * 0.3, ey - r * 0.3, ex + r * 0.3, ey + r * 0.3], fill=(255, 255, 240, 255))
            for a_ in (-60, -20, 200, 240):
                c_, s2 = math.cos(math.radians(a_)), math.sin(math.radians(a_))
                dr.line([(ex + c_ * r * 1.3, ey + s2 * r * 1.3), (ex + c_ * r * 1.6 + 0.01 * D, ey + s2 * r * 1.6), (ex + c_ * r * 1.9, ey + s2 * r * 1.9)], fill=(250, 200, 40, 255), width=max(2, ol // 2))
        elif kind == 'eyepatch':
            if s_ < 0:
                r = 0.1 * D; dr.ellipse([ex - r, ey - r * 0.85, ex + r, ey + r * 0.85], fill=K + (255,))
                dr.line([(ex - r * 0.8, ey - r * 0.4), (X - 0.47 * D, ey - 0.1 * D)], fill=K + (255,), width=int(ol * 0.8)); dr.line([(ex + r * 0.8, ey - r * 0.4), (X + 0.47 * D, ey - 0.2 * D)], fill=K + (255,), width=int(ol * 0.8))
            else: dr.ellipse([ex - ew * 0.75, ey - eh * 1.2, ex + ew * 0.75, ey + eh * 1.2], fill=eyecol + (255,))
        elif kind == 'dizzy':
            r = 0.06 * D
            dr.line([(ex - r, ey - r), (ex + r, ey + r)], fill=K + (255,), width=int(ol)); dr.line([(ex - r, ey + r), (ex + r, ey - r)], fill=K + (255,), width=int(ol))
        elif kind == 'glow_blue':
            r = 0.085 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=K + (255,), width=ol // 2)
            dr.ellipse([ex - r * 0.75, ey - r * 0.75, ex + r * 0.75, ey + r * 0.75], fill=(60, 150, 240, 255)); dr.ellipse([ex - r * 0.32, ey - r * 0.32, ex + r * 0.32, ey + r * 0.32], fill=(20, 20, 30, 255))
            dr.ellipse([ex - r * 0.5, ey - r * 0.55, ex - r * 0.2, ey - r * 0.25], fill=(255, 255, 255, 255))
        elif kind == 'open':
            dr.ellipse([ex - ew * 0.75, ey - eh * 1.2, ex + ew * 0.75, ey + eh * 1.2], fill=eyecol + (255,))
        elif kind == 'wide':
            r = 0.085 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.8))
            p = 0.032 * D; qx, qy = (0.045 * D * v_ for v_ in e.get('pupil', (0, 0))); dr.ellipse([ex + qx - p, ey + qy - p, ex + qx + p, ey + qy + p], fill=eyecol + (255,))      # pupil = where he looks (-1..1)
        elif kind == 'happy':
            dr.arc([ex - ew, ey - eh * 0.9, ex + ew, ey + eh * 1.3], 200, 340, fill=K + (255,), width=int(ol))
        elif kind == 'closed':
            dr.arc([ex - ew, ey - eh * 1.4, ex + ew, ey + eh * 0.6], 20, 160, fill=K + (255,), width=int(ol))
        elif kind == 'glow':
            r = 0.08 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=sp.get('glow', (230, 40, 40)) + (255,), outline=K + (255,), width=ol // 2)
        elif kind == 'spiral':
            r = 0.085 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=K + (255,), width=ol // 2)
            for k_ in range(3): rr = r * (0.75 - k_ * 0.22); dr.arc([ex - rr, ey - rr, ex + rr, ey + rr], k_ * 60, k_ * 60 + 270, fill=(200, 60, 40, 255), width=max(2, ol // 3))
        if sp.get('glasses'):
            r = 0.1 * D; dr.ellipse([ex - r, ey - r, ex + r, ey + r], outline=K + (255,), width=int(ol * 0.6))
            if s_ < 0: dr.line([(ex + r, ey), (ex + 2 * gap - r, ey)], fill=K + (255,), width=int(ol * 0.5))
        # brows: thick tapered stroke, inner ends down when angry
        dr = real if ('brows' in P and not hid) else NULL
        by = ey - 0.13 * D - e.get('brow', 0) * D - (0.04 * D if (e.get('one_up') and s_ > 0) else 0)
        inner = e.get('tilt', 0) * 0.04 * D; bw = 0.085 * D
        x_in, x_out = ex - s_ * bw, ex + s_ * bw
        pts = [(x_out, by + 0.01 * D), (ex, by - 0.012 * D), (x_in, by + inner)]
        dr.line(pts, fill=sp.get('brow_col', K) + (255,), width=int(0.045 * D), joint='curve')
        for p in (pts[0], pts[-1]): r_ = 0.02 * D; dr.ellipse([p[0] - r_, p[1] - r_, p[0] + r_, p[1] + r_], fill=sp.get('brow_col', K) + (255,))
    dr = real if 'mouth' in P else NULL
    my = Y + 0.76 * D - D / 2; mx = X + fx * 1.1
    if '_ang' in sp:
        mx = X + 0.43 * D * math.sin(math.radians(sp['_ang']))
        if math.cos(math.radians(sp['_ang'])) < 0.2: dr = NULL
    if sp.get('mustache'):
        mc = sp.get('must_col', (60, 40, 30)); my_ = my - 0.03 * D
        for s_ in (-1, 1):
            cxm = mx + s_ * 0.08 * D
            dr.ellipse([cxm - 0.1 * D, my_ - 0.05 * D, cxm + 0.1 * D, my_ + 0.05 * D], fill=mc + (255,), outline=K + (255,), width=max(2, ol // 2))
        dr.ellipse([mx - 0.06 * D, my_ - 0.055 * D, mx + 0.06 * D, my_ + 0.02 * D], fill=mc + (255,))
        if sp.get('mustache') == 'curly':
            for s_ in (-1, 1): dr.arc([mx + s_ * 0.2 * D - 0.05 * D, my_ - 0.08 * D, mx + s_ * 0.2 * D + 0.05 * D, my_ + 0.02 * D], 0 if s_ > 0 else 90, 180 if s_ > 0 else 270, fill=mc + (255,), width=int(0.03 * D))
        if sp.get('mustache') == 'giant':     # huge swept handlebar, wider than the cheeks
            for s_ in (-1, 1):
                q_ = [(mx, my_ - 0.05 * D), (mx + s_ * 0.13 * D, my_ - 0.075 * D), (mx + s_ * 0.27 * D, my_ - 0.02 * D), (mx + s_ * 0.38 * D, my_ - 0.10 * D), (mx + s_ * 0.42 * D, my_ - 0.17 * D), (mx + s_ * 0.45 * D, my_ - 0.07 * D), (mx + s_ * 0.37 * D, my_ + 0.055 * D), (mx + s_ * 0.22 * D, my_ + 0.10 * D), (mx + s_ * 0.08 * D, my_ + 0.055 * D), (mx, my_ + 0.02 * D)]
                pq = []
                for i in range(len(q_)):                                # smooth closed curve
                    p0, p1, p2, p3 = q_[i - 1], q_[i], q_[(i + 1) % len(q_)], q_[(i + 2) % len(q_)]
                    for u in range(6): u /= 6; pq.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
                dr.polygon(pq, fill=mc + (255,)); dr.line(pq + pq[:2], fill=K + (255,), width=max(2, int(ol * 0.75)), joint='curve')
                for k_ in (0.0, 0.03): dr.line([(mx + s_ * 0.06 * D, my_ - 0.02 * D + k_ * D), (mx + s_ * 0.20 * D, my_ + 0.0 * D + k_ * D), (mx + s_ * 0.33 * D, my_ - 0.02 * D + k_ * D * 0.6)], fill=dk(mc, 0.8) + (255,), width=max(2, ol // 3), joint='curve')
            my = my + 0.075 * D
        my = my + 0.04 * D
    if sp.get('beard'):
        bc = sp.get('must_col', (40, 30, 26)); dr.chord([X + fx - 0.42 * D, Y - 0.05 * D, X + fx + 0.42 * D, Y + 0.5 * D], 0, 180, fill=bc + (255,), outline=K + (255,), width=ol)
    m = e['mouth']; mw = 0.05 * D
    if sp.get('beard'): return
    if m == 'line': dr.line([(mx - mw, my), (mx + mw, my)], fill=K + (255,), width=int(ol * 0.8))
    elif m == 'smirk': dr.arc([mx - mw * 1.4, my - mw * 1.2, mx + mw * 1.4, my + mw * 0.6], 20, 120, fill=K + (255,), width=int(ol * 0.8))
    elif m == 'smile': dr.arc([mx - mw * 1.5, my - mw * 1.4, mx + mw * 1.5, my + mw * 0.7], 20, 160, fill=K + (255,), width=int(ol * 0.8))
    elif m == 'o': dr.ellipse([mx - mw * 0.55, my - mw * 0.5, mx + mw * 0.55, my + mw * 0.9], fill=(60, 30, 36, 255))
    elif m in ('grin', 'teeth'):
        w_, h_ = (0.13 if m == 'grin' else 0.1) * D, 0.075 * D
        if m == 'grin': dr.chord([mx - w_, my - h_ * 0.9, mx + w_, my + h_ * 1.1], 0, 180, fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.7)); dr.line([(mx - w_ * 0.9, my + 0.012 * D), (mx + w_ * 0.9, my + 0.012 * D)], fill=K + (255,), width=max(2, ol // 3))
        else:
            dr.rounded_rectangle([mx - w_, my - h_ / 2, mx + w_, my + h_ / 2], int(0.015 * D), fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.7))
            dr.line([(mx - w_, my), (mx + w_, my)], fill=K + (255,), width=max(2, ol // 3))
        for k_ in range(-2, 3): dr.line([(mx + k_ * w_ / 3, my - h_ / 2 + (0.012 * D if m == 'grin' else 0)), (mx + k_ * w_ / 3, my + h_ / 2 + (0.02 * D if m == 'grin' else 0))], fill=K + (255,), width=max(2, ol // 3))
    elif m == 'wavy':
        pts = [(mx - mw * 1.3 + i * mw * 2.6 / 24, my + 0.012 * D * math.sin(i / 24 * 4 * math.pi)) for i in range(25)]
        dr.line(pts, fill=K + (255,), width=int(ol * 0.7), joint='curve')
    elif m == 'frown': dr.arc([mx - mw * 1.3, my, mx + mw * 1.3, my + mw * 1.6], 200, 340, fill=K + (255,), width=int(ol * 0.8))
    elif m == 'tongue':
        dr.arc([mx - mw * 1.3, my - mw * 1.2, mx + mw * 1.3, my + mw * 0.6], 20, 160, fill=K + (255,), width=int(ol * 0.8))
        dr.chord([mx - mw * 0.55, my - mw * 0.2, mx + mw * 0.55, my + mw * 1.5], 0, 180, fill=(232, 96, 110, 255), outline=K + (255,), width=max(2, ol // 2))
        dr.line([(mx, my + mw * 0.4), (mx, my + mw * 1.0)], fill=(170, 50, 70, 255), width=max(2, ol // 3))
    elif m == 'laugh':
        dr.chord([mx - mw * 1.7, my - mw * 1.0, mx + mw * 1.7, my + mw * 2.2], 0, 180, fill=(70, 26, 34, 255), outline=K + (255,), width=int(ol * 0.7))
        dr.ellipse([mx - mw * 0.8, my + mw * 0.75, mx + mw * 0.8, my + mw * 1.55], fill=(226, 100, 112, 255))
    elif m == 'grin_open':
        dr.chord([mx - mw * 2.0, my - mw * 1.3, mx + mw * 2.0, my + mw * 1.9], 0, 180, fill=(70, 26, 34, 255), outline=K + (255,), width=int(ol * 0.7))
        dr.rectangle([mx - mw * 1.7, my + mw * 0.3, mx + mw * 1.7, my + mw * 0.75], fill=(255, 255, 255, 255))
    elif m == 'shout':                          # very big open mouth: teeth above, tongue below
        a_, b_ = 0.17 * D, 0.12 * D; cy_ = my + 0.03 * D; dr.ellipse([mx - a_, cy_ - b_, mx + a_, cy_ + b_], fill=(70, 22, 30, 255), outline=K + (255,), width=int(ol * 0.8)); dr.chord([mx - a_ * 0.86, cy_ - b_ * 0.86, mx + a_ * 0.86, cy_ + b_ * 0.86], 205, 335, fill=(255, 255, 255, 255)); dr.chord([mx - a_ * 0.72, cy_ + b_ * 0.05, mx + a_ * 0.72, cy_ + b_ * 0.88], 0, 180, fill=(226, 84, 92, 255)); dr.ellipse([mx - a_ * 0.72, cy_ + b_ * 0.22, mx + a_ * 0.72, cy_ + b_ * 0.70], fill=(226, 84, 92, 255))
    elif m == 'sneer':
        w_ = 0.11 * D
        dr.chord([mx - w_, my - w_ * 0.5, mx + w_, my + w_ * 0.7], 0, 180, fill=(255, 255, 255, 255), outline=K + (255,), width=int(ol * 0.7))
        zz = [(mx - w_ * 0.85 + i * w_ * 1.7 / 6, my + (0.0 if i % 2 == 0 else 0.035 * D)) for i in range(7)]
        dr.line(zz, fill=K + (255,), width=max(2, ol // 3))
    if e.get('cheeks') and 'mouth' in P:       # cheeks full of air
        for s_ in (-1, 1): r_ = 0.125 * D; cx_ = mx + s_ * 0.20 * D; dr.ellipse([cx_ - r_, my - r_ * 0.95, cx_ + r_, my + r_ * 0.95], fill=(252, 246, 244, 255)); dr.arc([cx_ - r_, my - r_ * 0.95, cx_ + r_, my + r_ * 0.95], *((-75, 95) if s_ > 0 else (85, 255)), fill=K + (255,), width=int(ol * 0.7)); dr.ellipse([cx_ - r_ * .55, my - r_ * .35, cx_ + r_ * .55, my + r_ * .45], fill=(246, 206, 206, 255))
        if sp.get('mustache') and sp.get('mustache') != 'giant':   # the moustache sits on top of the puffed cheeks, never half hidden
            mc = sp.get('must_col', (60, 40, 30)); my_ = my - 0.105 * D
            for s_ in (-1, 1): cxm = mx + s_ * 0.08 * D; dr.ellipse([cxm - 0.1 * D, my_ - 0.05 * D, cxm + 0.1 * D, my_ + 0.05 * D], fill=mc + (255,), outline=K + (255,), width=max(2, ol // 2))
            dr.ellipse([mx - 0.06 * D, my_ - 0.04 * D, mx + 0.06 * D, my_ + 0.03 * D], fill=mc + (255,))
        dr.ellipse([mx - 0.028 * D, my - 0.02 * D, mx + 0.028 * D, my + 0.026 * D], fill=(60, 30, 36, 255))
    if e.get('tears') and 'eyes' in P:         # happy tears: a big drop under each eye
        for s_ in (-1, 1):
            tx_, ty_ = X + fx * 1.1 + s_ * 0.185 * D, Y + 0.115 * D; r_ = 0.056 * D; dr.polygon([(tx_, ty_ - 0.115 * D), (tx_ - r_ * 0.93, ty_ - r_ * 0.25), (tx_ + r_ * 0.93, ty_ - r_ * 0.25)], fill=(96, 186, 246, 255), outline=K + (255,)); dr.ellipse([tx_ - r_, ty_ - r_, tx_ + r_, ty_ + r_], fill=(96, 186, 246, 255), outline=K + (255,), width=max(2, ol // 2)); dr.polygon([(tx_, ty_ - 0.09 * D), (tx_ - r_ * 0.7, ty_ - r_ * 0.1), (tx_ + r_ * 0.7, ty_ - r_ * 0.1)], fill=(96, 186, 246, 255)); dr.ellipse([tx_ - r_ * 0.5, ty_ - r_ * 0.3, tx_ - r_ * 0.05, ty_ + r_ * 0.3], fill=(236, 248, 255, 255))
    if e.get('weep') and 'eyes' in P:          # sad tears: one drop under each eye, never on the eye or the nose, also when the head is turned; weep 0..1 = how far it has rolled down
        for s_ in (-1, 1):
            ex_ = X + 0.47 * D * math.sin(math.radians(sp['_ang'] + s_ * 19)) if sp.get('_ang') is not None and not sp.get('no_lon') else X + fx + s_ * 0.16 * D
            tx_, ty_ = ex_ + s_ * 0.035 * D, ey + (0.150 + 0.05 * float(e['weep'])) * D; r_ = 0.040 * D; dr = real; dr.polygon([(tx_, ty_ - 0.088 * D), (tx_ - r_ * 0.93, ty_ - r_ * 0.25), (tx_ + r_ * 0.93, ty_ - r_ * 0.25)], fill=(96, 186, 246, 255), outline=K + (255,)); dr.ellipse([tx_ - r_, ty_ - r_, tx_ + r_, ty_ + r_], fill=(96, 186, 246, 255), outline=K + (255,), width=max(2, ol // 3)); dr.polygon([(tx_, ty_ - 0.068 * D), (tx_ - r_ * 0.7, ty_ - r_ * 0.1), (tx_ + r_ * 0.7, ty_ - r_ * 0.1)], fill=(96, 186, 246, 255)); dr.ellipse([tx_ - r_ * 0.5, ty_ - r_ * 0.3, tx_ - r_ * 0.05, ty_ + r_ * 0.3], fill=(236, 248, 255, 255))
    if e.get('sweat') and 'mouth' in P:
        sx, sy = X + fx + float(e.get('sweat_x', 0.36)) * D, Y - 0.08 * D; q = 0.06 * D
        real.polygon([(sx, sy - q * 1.9), (sx - q * 0.9, sy + 0.1 * q), (sx + q * 0.9, sy + 0.1 * q)], fill=(120, 190, 240, 255))
        real.ellipse([sx - q, sy - q * 0.6, sx + q, sy + q * 1.2], fill=(120, 190, 240, 255))
        real.line([(sx - q * 0.9, sy), (sx, sy - q * 1.9), (sx + q * 0.9, sy)], fill=K + (255,), width=max(2, ol // 2)); real.arc([sx - q, sy - q * 0.6, sx + q, sy + q * 1.2], -10, 190, fill=K + (255,), width=max(2, ol // 2))
    if sp.get('straw'): dr.line([(mx + 0.03 * D, my), (mx + 0.22 * D, my - 0.06 * D)], fill=(220, 190, 90, 255), width=int(0.02 * D))
    if sp.get('cigar'): dr.line([(mx + 0.03 * D, my), (mx + 0.2 * D, my + 0.02 * D)], fill=(120, 76, 40, 255), width=int(0.035 * D))


# ---------------- hair + hats ----------------
def hair(cv, sp, X, Y, D, view):
    kind = sp.get('hair'); col = sp.get('hair_col', (110, 72, 44)); dr = cv.d(); ol = cv.ol; top = Y - D / 2; fx = 0.08 * D * tk(view)
    if not kind or kind == 'bald': return
    hm = cv.mask(); h = ImageDraw.Draw(hm); R = D / 2 * 1.03
    if kind in ('cap', 'cowlick', 'side', 'quiff', 'bun', 'bowl', 'tufts'):
        low = {'cap': 0.36, 'cowlick': 0.38, 'side': 0.32, 'quiff': 0.3, 'bun': 0.3, 'bowl': 0.46, 'tufts': 0.22}[kind]
        h.ellipse([X - R, top - 0.03 * D, X + R, top + 2 * R - 0.03 * D], fill=255)
        cut = cv.mask(); c_ = ImageDraw.Draw(cut)
        # fringe line: smooth wave, a side part dips lower on one side
        pts = [(X - R * 1.1, top + low * D + (0.06 * D if kind == 'side' else 0))]
        for i in range(9):
            t = i / 8; x = X - R + 2 * R * t
            y = top + low * D + 0.03 * D * math.sin(t * math.pi * 3) * (kind != 'bowl') + (0.1 * D * (1 - t) if kind in ('side', 'cowlick') else 0)
            pts.append((x + fx, y))
        pts += [(X + R * 1.1, top + low * D), (X + R * 1.1, top + 2 * D), (X - R * 1.1, top + 2 * D)]
        c_.polygon(pts, fill=255); hm = Image.fromarray(np.where(np.array(cut) > 0, 0, np.array(hm)).astype(np.uint8))
        if kind == 'tufts':
            for s_ in (-1, 1):
                h2 = ImageDraw.Draw(hm); tx = X + s_ * 0.44 * D; tr = 0.1 * D
                if s_ == 1: tx = X + (0.44 + 0.06 * tk(view)) * D; tr = (0.1 - 0.03 * tk(view)) * D          # far tuft tucks behind the head edge
                h2.ellipse([tx - tr, top + 0.15 * D, tx + tr, top + 0.42 * D], fill=255)
        if kind == 'quiff':
            ImageDraw.Draw(hm).ellipse([X - 0.3 * D + fx, top - 0.16 * D, X + 0.22 * D + fx, top + 0.18 * D], fill=255)
        if kind == 'bun':
            ImageDraw.Draw(hm).ellipse([X - 0.15 * D, top - 0.26 * D, X + 0.15 * D, top + 0.04 * D], fill=255)
        if sp.get('_ang', 0) > 15:                         # rig: hair covers the part of the ball more than ~105 deg from the face direction
            hb_ = (int(X - R), int(top - 0.03 * D), int(X + R) + 1, int(Y + 0.3 * D))
            yy_, xx_ = np.mgrid[hb_[1]:hb_[3], hb_[0]:hb_[2]].astype(np.float32)
            ys = np.clip((yy_ - Y) / R, -0.999, 0.999); rr = np.sqrt(1 - ys ** 2); xs = (xx_ - X) / R
            inside = np.abs(xs) <= rr; lon = np.degrees(np.arcsin(np.clip(xs / rr, -1, 1)))
            dist = np.abs(lon - sp['_ang'])
            thr = 100 + 45 * np.clip(ys / 0.6, 0, 1) ** 1.5           # hairline curves back toward the nape
            m_ = np.where(inside & (dist > thr), 255, 0).astype(np.uint8)
            arr = np.array(hm); arr[hb_[1]:hb_[3], hb_[0]:hb_[2]] = np.maximum(arr[hb_[1]:hb_[3], hb_[0]:hb_[2]], m_); hm = Image.fromarray(arr)
        cv.fill(hm, col, shade=0.3, hi=0.08)
        if kind == 'bun' and sp.get('bun_sticks', True):
            for dx_ in (-0.02, 0.03): dr.line([(X + dx_ * D - 0.2 * D, top - 0.2 * D), (X + dx_ * D + 0.2 * D, top - 0.02 * D)], fill=(214, 170, 70, 255), width=int(0.022 * D))
        sl = Image.new('RGBA', (cv.W, cv.H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
        for k_ in range(5):                  # strand lines (kept inside the hair)
            x = X - 0.3 * D + k_ * 0.15 * D + fx
            sd.arc([x - 0.2 * D, top + 0.04 * D, x + 0.2 * D, top + 0.5 * D], 200, 250, fill=dk(col, 0.7) + (255,), width=max(2, ol // 3))
        sd.arc([X - 0.3 * D, top + 0.06 * D, X + 0.1 * D, top + 0.34 * D], 200, 260, fill=mix(col, (255, 255, 255), 0.45) + (255,), width=max(2, ol // 2))   # gloss
        k_ = 2 * (ol // 2) + 1; inner = Image.fromarray(cv2.erode(np.array(hm), np.ones((k_, k_), np.uint8)))
        sl.putalpha(Image.fromarray(np.minimum(np.array(sl.getchannel('A')), np.array(inner)))); cv.im.alpha_composite(sl); dr = cv.d()
        if kind == 'cowlick':
            dr.arc([X + 0.0 * D + fx, top - 0.18 * D, X + 0.2 * D + fx, top + 0.06 * D], 150, 360, fill=K + (255,), width=int(0.07 * D))
            dr.arc([X + 0.0 * D + fx, top - 0.18 * D, X + 0.2 * D + fx, top + 0.06 * D], 150, 360, fill=col + (255,), width=int(0.04 * D))
        if kind == 'side': dr.line([(X - 0.18 * D + fx, top + 0.02 * D), (X - 0.12 * D + fx, top + 0.3 * D)], fill=dk(col, 0.6) + (255,), width=max(2, ol // 2))
    if kind == 'curly':
        for i in range(17):
            a = math.pi * (1.05 + 0.9 * i / 16); r = 0.085 * D
            x = X + 0.5 * D * math.cos(a); y = Y + 0.5 * D * math.sin(a) * 0.95
            m = cv.mask(); ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], fill=255); cv.fill(m, col, shade=0.25, ol=ol * 0.6)
        for i in range(7):
            x = X - 0.3 * D + i * 0.1 * D; y = top + 0.12 * D + (i % 2) * 0.05 * D; r = 0.08 * D
            m = cv.mask(); ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], fill=255); cv.fill(m, col, shade=0.2, ol=ol * 0.6)
    if kind == 'spiky':
        R_ = D / 2 * 1.04; cyc = Y; pts = []
        tips = [(-168, 0.08), (-150, 0.14), (-128, 0.1), (-110, 0.17), (-92, 0.12), (-72, 0.18), (-52, 0.11), (-32, 0.15), (-14, 0.07)]
        pts.append((X + R_ * math.cos(math.radians(-180)), cyc - 0.05 * D))
        for a_, L_ in tips:
            for da, rr in ((-9, 1.0), (0, 1.0 + L_ * 2.2), (9, 1.0)):
                ang = math.radians(a_ + da + (4 if L_ > 0.12 else -3) * (da == 0)); pts.append((X + R_ * rr * math.cos(ang), cyc + R_ * rr * math.sin(ang) * 1.0))
        pts.append((X + R_ * math.cos(0), cyc - 0.05 * D))
        for a_ in range(-10, -175, -12):                      # fringe edge, a little wavy
            ang = math.radians(a_); pts.append((X + R_ * 0.98 * math.cos(ang), Y - 0.12 * D + (0.025 * D if (a_ // 12) % 2 else 0)))
        m = cv.mask(); ImageDraw.Draw(m).polygon(pts, fill=255)
        hd = cv.mask(); ImageDraw.Draw(hd).ellipse([X - R_ * 3, Y - R_ * 3, X + R_ * 3, Y + R_ * 3], fill=255)
        cv.fill(m, col, shade=0.3)


def hat(cv, sp, X, Y, D, view):
    kind = sp.get('hat'); col = sp.get('hat_col', (40, 40, 46)); dr = cv.d(); ol = cv.ol; top = Y - D / 2
    if not kind: return
    tl = sp.get('hat_tilt', 0) + (-4 * tk(view))
    lay = Canvas(cv.W // SS, cv.H // SS); lay.ol = ol; lay.D = D; lay.round = getattr(cv, 'round', False)

    def shp(fn, c, shade=0.25):
        m = lay.mask(); fn(F255(ImageDraw.Draw(m))); lay.fill(m, c, shade=shade)
    d2 = lay.d()
    if kind == 'peaked':          # police / guard cap: tall crown wider at top, band, black visor, star
        shp(lambda d: d.polygon([(X - 0.44 * D, top + 0.2 * D), (X - 0.56 * D, top - 0.08 * D), (X + 0.56 * D, top - 0.08 * D), (X + 0.44 * D, top + 0.2 * D)]), col)
        shp(lambda d: d.ellipse([X - 0.58 * D, top - 0.18 * D, X + 0.58 * D, top + 0.02 * D]), mix(col, (255, 255, 255), 0.1))
        shp(lambda d: d.rectangle([X - 0.44 * D, top + 0.12 * D, X + 0.44 * D, top + 0.22 * D]), sp.get('band', dk(col, 0.7)))
        shp(lambda d: d.chord([X - 0.46 * D, top + 0.1 * D, X + 0.5 * D, top + 0.38 * D], 0, 180), (22, 22, 26), 0.1)
        if sp.get('hat_star', True): star(d2, X, top + 0.02 * D, 0.07 * D, sp.get('accent', (240, 196, 48)), ol)
    if kind == 'brushhat':        # own guard hat: tall soft black drum, gold chin band and a short bright brush on top
        shp(lambda d: d.polygon([(X - 0.09 * D, top - 0.30 * D), (X - 0.17 * D, top - 0.62 * D), (X - 0.06 * D, top - 0.70 * D), (X + 0.06 * D, top - 0.70 * D), (X + 0.17 * D, top - 0.62 * D), (X + 0.09 * D, top - 0.30 * D)]), sp.get('brush', (250, 196, 50)), 0.3)
        for k_ in (-2, -1, 0, 1, 2): d2.line([(X + k_ * 0.025 * D, top - 0.34 * D), (X + k_ * 0.05 * D, top - 0.62 * D)], fill=dk(sp.get('brush', (250, 196, 50)), 0.72) + (255,), width=max(2, ol // 3))
        shp(lambda d: (d.rounded_rectangle([X - 0.45 * D, top - 0.36 * D, X + 0.45 * D, top + 0.24 * D], int(0.17 * D))), col, 0.35)
        shp(lambda d: d.rectangle([X - 0.45 * D, top + 0.09 * D, X + 0.45 * D, top + 0.17 * D]), sp.get('accent', (240, 196, 48)))
        shp(lambda d: d.chord([X - 0.46 * D, top + 0.02 * D, X + 0.46 * D, top + 0.33 * D], 0, 180), (26, 24, 30), 0.1)
        shp(lambda d: d.ellipse([X - 0.10 * D, top - 0.20 * D, X + 0.10 * D, top + 0.0 * D]), sp.get('accent', (240, 196, 48)), 0.2)
    if kind == 'bowler':
        shp(lambda d: d.chord([X - 0.4 * D, top - 0.3 * D, X + 0.4 * D, top + 0.36 * D], 180, 360), col)
        shp(lambda d: d.ellipse([X - 0.58 * D, top + 0.0 * D, X + 0.58 * D, top + 0.14 * D]), col)
        d2.arc([X - 0.3 * D, top - 0.22 * D, X + 0.05 * D, top + 0.1 * D], 200, 250, fill=(160, 160, 170, 255), width=ol // 2)
    if kind == 'tophat':
        shp(lambda d: d.rectangle([X - 0.3 * D, top - 0.55 * D, X + 0.3 * D, top + 0.08 * D]), col)
        shp(lambda d: d.rectangle([X - 0.3 * D, top - 0.05 * D, X + 0.3 * D, top + 0.05 * D]), sp.get('band', (120, 30, 30)))
        shp(lambda d: d.ellipse([X - 0.55 * D, top + 0.02 * D, X + 0.55 * D, top + 0.14 * D]), col)
    if kind == 'chef':
        shp(lambda d: d.rounded_rectangle([X - 0.36 * D, top - 0.18 * D, X + 0.36 * D, top + 0.16 * D], int(0.04 * D)), col, 0.12)
        m = lay.mask(); dd = ImageDraw.Draw(m)
        for dx, dy in ((-0.24, 0), (0.24, 0), (0, -0.1), (-0.1, -0.02), (0.12, -0.04)): dd.ellipse([X + (dx - 0.24) * D, top - 0.62 * D + dy * D, X + (dx + 0.24) * D, top - 0.1 * D + dy * D], fill=255)
        dd.rectangle([X - 0.36 * D, top - 0.35 * D, X + 0.36 * D, top - 0.12 * D], fill=255); lay.fill(m, col, shade=0.18)
        for dx in (-0.18, 0, 0.18): d2.line([(X + dx * D, top - 0.3 * D), (X + dx * D * 1.1, top - 0.15 * D)], fill=dk(col, 0.82) + (255,), width=ol // 2)
    if kind in ('cowboy', 'ranger'):
        wide = 0.82 if kind == 'cowboy' else 0.72
        shp(lambda d: d.polygon([(X - 0.32 * D, top + 0.12 * D), (X - 0.27 * D, top - 0.32 * D), (X - 0.08 * D, top - 0.26 * D), (X, top - 0.36 * D), (X + 0.08 * D, top - 0.26 * D), (X + 0.27 * D, top - 0.32 * D), (X + 0.32 * D, top + 0.12 * D)]), col)
        shp(lambda d: d.rectangle([X - 0.31 * D, top - 0.02 * D, X + 0.31 * D, top + 0.08 * D]), sp.get('band', dk(col, 0.55)))
        if kind == 'cowboy':
            shp(lambda d: d.polygon([(X - wide * D, top - 0.08 * D), (X - 0.62 * D, top + 0.08 * D), (X - 0.3 * D, top + 0.13 * D), (X, top + 0.14 * D), (X + 0.3 * D, top + 0.13 * D), (X + 0.62 * D, top + 0.08 * D), (X + wide * D, top - 0.08 * D), (X + 0.7 * D, top + 0.17 * D), (X + 0.35 * D, top + 0.26 * D), (X, top + 0.28 * D), (X - 0.35 * D, top + 0.26 * D), (X - 0.7 * D, top + 0.17 * D)]), col)
        else:
            shp(lambda d: d.ellipse([X - wide * D, top + 0.06 * D, X + wide * D, top + 0.24 * D]), col)
        if sp.get('shades_on_brim'):
            for s_ in (-1, 1): shp(lambda d, s_=s_: d.ellipse([X + s_ * 0.12 * D - 0.1 * D, top - 0.08 * D, X + s_ * 0.12 * D + 0.1 * D, top + 0.04 * D]), (230, 140, 40), 0.2)
    if kind == 'bicorne':
        shp(lambda d: d.chord([X - 0.62 * D, top - 0.42 * D, X + 0.62 * D, top + 0.32 * D], 180, 360), col)
        d2.line([(X - 0.6 * D, top - 0.05 * D), (X + 0.6 * D, top - 0.05 * D)], fill=sp.get('accent', (230, 190, 60)) + (255,), width=ol)
        shp(lambda d: d.ellipse([X - 0.09 * D, top - 0.28 * D, X + 0.09 * D, top - 0.1 * D]), (240, 240, 236), 0.1)
        shp(lambda d: d.ellipse([X - 0.045 * D, top - 0.235 * D, X + 0.045 * D, top - 0.145 * D]), (200, 40, 40), 0.1)
    if kind in ('beanie', 'nightcap'):
        shp(lambda d: d.chord([X - 0.48 * D, top - 0.14 * D, X + 0.48 * D, top + 0.5 * D], 180, 360), col)
        if kind == 'nightcap':
            shp(lambda d: d.polygon([(X - 0.4 * D, top), (X + 0.3 * D, top - 0.12 * D), (X + 0.62 * D, top + 0.22 * D)]), col)
            for k_ in range(4): d2.line([(X - 0.4 * D + k_ * 0.22 * D, top - 0.12 * D), (X - 0.3 * D + k_ * 0.22 * D, top + 0.15 * D)], fill=sp.get('stripe', (240, 240, 236)) + (255,), width=int(0.05 * D))
            shp(lambda d: d.ellipse([X + 0.54 * D, top + 0.16 * D, X + 0.7 * D, top + 0.32 * D]), (240, 240, 236), 0.1)
        shp(lambda d: d.rounded_rectangle([X - 0.5 * D, top + 0.1 * D, X + 0.5 * D, top + 0.24 * D], int(0.03 * D)), dk(col, 0.85))
        if kind == 'beanie':
            for k_ in range(-8, 9): d2.line([(X + k_ * 0.055 * D, top + 0.11 * D), (X + k_ * 0.055 * D, top + 0.23 * D)], fill=dk(col, 0.65) + (255,), width=max(2, ol // 3))
            if sp.get('pompom'): shp(lambda d: d.ellipse([X - 0.09 * D, top - 0.24 * D, X + 0.09 * D, top - 0.06 * D]), (240, 236, 228), 0.1)
    if kind in ('trucker', 'ballcap', 'flatcap', 'engineer', 'visor'):
        if kind != 'visor':
            shp(lambda d: d.chord([X - 0.48 * D, top - 0.16 * D, X + 0.48 * D, top + 0.46 * D], 180, 360), col)
            if kind == 'trucker': shp(lambda d: d.chord([X - 0.3 * D, top - 0.12 * D, X + 0.3 * D, top + 0.4 * D], 180, 360), sp.get('front', (246, 244, 240)))
            if kind == 'engineer':
                for k_ in range(-5, 6): d2.line([(X + k_ * 0.08 * D, top - 0.14 * D + abs(k_) * 0.025 * D), (X + k_ * 0.085 * D, top + 0.15 * D)], fill=(240, 240, 236, 255), width=int(0.03 * D))
                lay.edge(lay.mask(), ol)
            d2.arc([X - 0.48 * D, top - 0.16 * D, X + 0.48 * D, top + 0.46 * D], 180, 360, fill=K + (255,), width=ol)
            d2.ellipse([X - 0.05 * D, top - 0.2 * D, X + 0.05 * D, top - 0.12 * D], fill=col + (255,), outline=K + (255,), width=ol // 2)
        bill = sp.get('bill', 'side' if kind == 'ballcap' else 'front')
        if bill == 'front': shp(lambda d: d.chord([X - 0.5 * D, top + 0.06 * D, X + 0.5 * D, top + 0.32 * D], 0, 180), sp.get('bill_col', dk(col, 0.85)))
        else: shp(lambda d: d.ellipse([X + 0.1 * D, top + 0.04 * D, X + 0.68 * D, top + 0.2 * D]), sp.get('bill_col', dk(col, 0.85)))
    if kind in ('helmet', 'hardhat'):
        shp(lambda d: d.chord([X - 0.48 * D, top - 0.18 * D, X + 0.48 * D, top + 0.5 * D], 180, 360), col, 0.3)
        shp(lambda d: d.ellipse([X - 0.58 * D, top + 0.1 * D, X + 0.58 * D, top + 0.24 * D]), dk(col, 0.92))
        if kind == 'hardhat': d2.line([(X, top - 0.16 * D), (X, top + 0.12 * D)], fill=dk(col, 0.75) + (255,), width=ol)
        d2.arc([X - 0.32 * D, top - 0.12 * D, X + 0.0 * D, top + 0.2 * D], 200, 250, fill=(255, 255, 255, 255), width=ol // 2)
        if sp.get('plume'):
            m = lay.mask(); ImageDraw.Draw(m).ellipse([X - 0.12 * D, top - 0.5 * D, X + 0.12 * D, top - 0.08 * D], fill=255); lay.fill(m, sp['plume'], 0.2)
        if sp.get('spike'): shp(lambda d: d.polygon([(X - 0.05 * D, top - 0.16 * D), (X, top - 0.32 * D), (X + 0.05 * D, top - 0.16 * D)]), dk(col, 0.9))
        if sp.get('horns'):
            for s_ in (-1, 1): shp(lambda d, s_=s_: d.polygon([(X + s_ * 0.12 * D, top - 0.08 * D), (X + s_ * 0.36 * D, top - 0.46 * D), (X + s_ * 0.24 * D, top - 0.06 * D)]), (220, 180, 70), 0.2)
    if kind == 'bucket':
        shp(lambda d: d.polygon([(X - 0.36 * D, top + 0.12 * D), (X - 0.3 * D, top - 0.24 * D), (X + 0.3 * D, top - 0.24 * D), (X + 0.36 * D, top + 0.12 * D)]), col)
        shp(lambda d: d.chord([X - 0.62 * D, top - 0.02 * D, X + 0.62 * D, top + 0.3 * D], 0, 180), dk(col, 0.92))
        for k_, c_ in enumerate([(230, 60, 60), (60, 160, 230), (240, 200, 60)]):
            x = X - 0.18 * D + k_ * 0.17 * D; d2.ellipse([x - 0.035 * D, top - 0.12 * D, x + 0.035 * D, top - 0.04 * D], fill=c_ + (255,), outline=K + (255,), width=ol // 3)
    if kind == 'headband':
        shp(lambda d: d.polygon([(X - 0.5 * D, top + 0.2 * D), (X + 0.5 * D, top + 0.16 * D), (X + 0.5 * D, top + 0.26 * D), (X - 0.5 * D, top + 0.3 * D)]), col, 0.15)
    if kind == 'bandana':
        shp(lambda d: d.chord([X - 0.48 * D, top - 0.08 * D, X + 0.48 * D, top + 0.48 * D], 180, 360), col)
        for k_ in range(5): d2.ellipse([X - 0.3 * D + k_ * 0.14 * D, top + 0.02 * D, X - 0.27 * D + k_ * 0.14 * D, top + 0.05 * D], fill=(250, 250, 250, 255))
        shp(lambda d: d.polygon([(X + 0.42 * D, top + 0.12 * D), (X + 0.62 * D, top + 0.02 * D), (X + 0.58 * D, top + 0.22 * D)]), col)
    if kind == 'strawflat':       # round straw hat: wide brim, soft crown, cloth band, weave lines
        shp(lambda d: d.ellipse([X - 0.80 * D, top + 0.02 * D, X + 0.80 * D, top + 0.30 * D]), col)
        shp(lambda d: d.chord([X - 0.45 * D, top - 0.34 * D, X + 0.45 * D, top + 0.52 * D], 180, 360), mix(col, (255, 255, 255), 0.12))
        for k_ in range(1, 4): d2.arc([X - 0.45 * D + 0.04 * D * k_, top - 0.34 * D + 0.09 * D * k_, X + 0.45 * D - 0.04 * D * k_, top + 0.52 * D], 200, 340, fill=dk(col, 0.78) + (255,), width=max(2, ol // 3))
        shp(lambda d: d.polygon([(X - 0.45 * D, top + 0.02 * D), (X + 0.45 * D, top + 0.02 * D), (X + 0.46 * D, top + 0.13 * D), (X - 0.46 * D, top + 0.13 * D)]), sp.get('band', (150, 44, 40)), 0.15)
        d2.arc([X - 0.66 * D, top + 0.06 * D, X + 0.66 * D, top + 0.25 * D], 20, 160, fill=dk(col, 0.78) + (255,), width=max(2, ol // 3))
    if kind == 'visor':
        shp(lambda d: d.chord([X - 0.52 * D, top + 0.02 * D, X + 0.52 * D, top + 0.34 * D], 0, 180), col, 0.15)
        shp(lambda d: d.rectangle([X - 0.48 * D, top + 0.12 * D, X + 0.48 * D, top + 0.18 * D]), dk(col, 0.7), 0.1)
    if tl: lay.im = lay.im.rotate(tl, center=(X, top + 0.1 * D), resample=Image.BICUBIC)
    cv.im.alpha_composite(lay.im)


# ---------------- whole body ----------------
POSE = dict(   # (elbow dx, dy, hand dx, dy) from the shoulder in head widths, mirrored per side; leg spread
    happy=((0.3, -0.12), (0.44, -0.58), 0.02), shocked=((0.38, -0.02), (0.27, -0.52), 0.05), smug=((0.36, 0.22), (0.12, 0.45), 0.0),
    angry=((0.3, 0.32), (0.44, 0.66), 0.07), closed=((0.22, 0.4), (0.17, 0.8), -0.01))


def draw(sp, view='front', expr='deadpan', size=(600, 1000), pose=None, vol=False):
    W, H = size; cv = Canvas(W, H); D = 0.42 * W * SS * sp.get('head_k', 1.0); cv.D = D; cv.ol = max(3, int(0.034 * D))
    X = cv.W / 2; Y = cv.H * 0.26
    tw = 0.8 * D * sp.get('build', 1.0); th = (0.95 + (0.75 if sp.get('top') == 'dress' else 0)) * D * sp.get('tall', 1.0)
    ty0 = Y + 0.34 * D; legL = (1.0 * D) * sp.get('legs_k', 1.0) - (0.75 * D if sp.get('top') == 'dress' else 0)
    dr = cv.d(); lw = 0.05 * D; by = ty0 + th
    shine = []                                                         # (kind, pts) for 3D shine on limbs, hands, shoes
    if vol:                                                            # soft floor shadow
        sh = Image.new('L', (cv.W, cv.H), 0); fy = by + legL + 0.05 * D
        ImageDraw.Draw(sh).ellipse([X - 0.5 * D, fy - 0.07 * D, X + 0.55 * D, fy + 0.07 * D], fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(0.04 * D)); lay = Image.new('RGBA', (cv.W, cv.H), (40, 30, 50, 0)); lay.putalpha(sh); cv.im.alpha_composite(lay)
    # legs + shoes
    for s_ in (-1, 1):
        x0 = X + s_ * 0.16 * D + 0.04 * D * tk(view); x1 = x0 + s_ * (0.02 + (POSE[pose][2] if pose in POSE else 0)) * D
        limb(dr, [(x0, by - 0.1 * D), (x1, by + legL)], lw)
        dr.ellipse([x1 - 0.09 * D + s_ * 0.04 * D, by + legL - 0.03 * D, x1 + 0.09 * D + s_ * 0.04 * D, by + legL + 0.06 * D], fill=K + (255,))
        shine.append(('limb', [(x0, by + 0.03 * D), (x1, by + legL - 0.04 * D)])); shine.append(('shoe', (x1 + s_ * 0.04 * D, by + legL + 0.01 * D)))
    # far arm behind body in 3/4
    sh_y = ty0 + 0.22 * D
    def arm(s_, behind=False):
        x0 = X + s_ * tw * 0.36; e = (X + s_ * tw * 0.62, sh_y + 0.38 * D); h_ = (X + s_ * tw * 0.66, sh_y + 0.78 * D)
        if pose in POSE:
            (ex_, ey_), (hx_, hy_), _ = POSE[pose]; e = (x0 + s_ * ex_ * D, sh_y + ey_ * D); h_ = (x0 + s_ * hx_ * D, sh_y + hy_ * D)
        if behind: b_ = float(behind); e = (e[0] - s_ * 0.08 * D * b_, e[1]); h_ = (h_[0] - s_ * 0.12 * D * b_, h_[1] - 0.04 * D * b_)
        limb(dr, [(x0, sh_y), e, h_], lw * 0.9); r = 0.065 * D; dr.ellipse([h_[0] - r, h_[1] - r, h_[0] + r, h_[1] + r], fill=K + (255,))
        if not behind: shine.append(('limb', [(x0, sh_y), e, h_])); shine.append(('hand', h_))
    if tk(view) > 0.5: arm(-1, tk(view))
    m = bean(cv, X + 0.03 * D * tk(view), ty0, tw * (1 - 0.06 * tk(view)), th, wt=sp.get('top_w', 0.72))
    cv.fill(m, sp['main'], shade=0.28, light=-1)
    clothes(cv, m, sp, X + 0.03 * D * tk(view), ty0, tw, th, view)
    if vol:
        tcx = X + 0.03 * D * tk(view)
        volume(cv, m, tcx, ty0 + th * 0.55, tw * 0.55, th * 0.62, core=0.42, hi=0.24, rim=0.38)
        cs = Image.new('L', (cv.W, cv.H), 0); ImageDraw.Draw(cs).ellipse([X - 0.42 * D, ty0 - 0.12 * D, X + 0.42 * D, ty0 + 0.14 * D], fill=120)
        cs = cs.filter(ImageFilter.GaussianBlur(0.035 * D)); cs = Image.fromarray((np.array(cs, np.float32) * np.array(m, np.float32) / 255).astype(np.uint8))
        lay = Image.new('RGBA', (cv.W, cv.H), (30, 20, 50, 0)); lay.putalpha(cs); cv.im.alpha_composite(lay)   # head casts shadow on chest
    cv.edge(m)
    dr = cv.d()
    if tk(view) > 0.5: arm(1)
    else: arm(-1); arm(1)
    # head
    if sp.get('balaclava'):
        hm = cv.mask(); ImageDraw.Draw(hm).ellipse([X - D / 2 * 1.03, Y - D / 2, X + D / 2 * 1.03, Y + D / 2], fill=255); cv.fill(hm, (32, 32, 44), shade=0.3)
        fx = 0.14 * D * tk(view)
        sm = cv.mask(); ImageDraw.Draw(sm).rounded_rectangle([X + fx - 0.34 * D, Y - 0.08 * D, X + fx + 0.34 * D, Y + 0.12 * D], int(0.08 * D), fill=255); cv.fill(sm, SKIN, shade=0.15)
        sp2 = dict(sp, eye_drop=0.02); face(cv, sp2, X, Y, D, view, expr)
        return finish(cv, W, H)
    hm = cv.mask(); ImageDraw.Draw(hm).ellipse([X - D / 2 * 1.03, Y - D / 2, X + D / 2 * 1.03, Y + D / 2], fill=255)
    skin = sp.get('skin', SKIN); cv.fill(hm, skin, shade=0.0, outline=False)
    hb = hm.getbbox(); a = np.array(hm.crop(hb), np.float32) / 255; yy, xx = np.mgrid[hb[1]:hb[3], hb[0]:hb[2]].astype(np.float32)
    dshift = np.sqrt(((xx - (X - 0.12 * D)) / (D * 0.52)) ** 2 + ((yy - (Y - 0.1 * D)) / (D * 0.55)) ** 2)
    t = np.clip((dshift - 0.72) / 0.45, 0, 1) * a * 0.85
    lil = np.array(LILAC if 'skin' not in sp else dk(skin, 0.78), np.float32)
    base = np.array(cv.im.crop(hb), np.float32); base[..., :3] = base[..., :3] * (1 - t[..., None]) + lil * t[..., None]; cv.im.paste(Image.fromarray(base.astype(np.uint8), 'RGBA'), hb)
    if vol: volume(cv, hm, X, Y, D * 0.52, D * 0.5, core=0.1, hi=0.0, rim=0.45, keep_light=True)
    cv.edge(hm)
    hair(cv, sp, X, Y, D, view)
    face(cv, sp, X, Y, D, view, expr)
    if vol:                                                            # shine on limbs, hands, shoes (light from top-left)
        d_ = cv.d(); g = (112, 100, 116, 255); o = -0.011 * D
        for k_, v_ in shine:
            if k_ == 'limb': d_.line([(x + o, y + o * 0.3) for x, y in v_], fill=g, width=max(2, int(lw * 0.22)), joint='curve')
            elif k_ == 'hand': r = 0.022 * D; d_.ellipse([v_[0] - 0.03 * D - r, v_[1] - 0.03 * D - r, v_[0] - 0.03 * D + r, v_[1] - 0.03 * D + r], fill=(150, 140, 156, 255))
            else: d_.ellipse([v_[0] - 0.06 * D, v_[1] - 0.025 * D, v_[0] - 0.0 * D, v_[1] - 0.0 * D], fill=(110, 100, 116, 255))
    if sp.get('blush'):
        d_ = cv.d()
        for s_ in (-1, 1): d_.ellipse([X + s_ * 0.28 * D - 0.07 * D, Y + 0.1 * D, X + s_ * 0.28 * D + 0.07 * D, Y + 0.16 * D], fill=(240, 150, 160, 160))
    hat(cv, sp, X, Y, D, view)
    return finish(cv, W, H)


def finish(cv, W, H):
    im = cv.im.resize((W, H), Image.LANCZOS)
    bb = im.getbbox(); return im.crop(bb) if bb else im


def face_piece(sp, expr, parts, size=(600, 1000), view='front'):
    """Only the chosen face parts ('eyes', 'brows', 'mouth') on a transparent canvas, at the same place as on the full head.
    Returns the crop box of the head too, so all pieces line up when stacked."""
    W, H = size; cv = Canvas(W, H); D = 0.42 * W * SS * sp.get('head_k', 1.0); cv.D = D; cv.ol = max(3, int(0.034 * D))
    X = cv.W / 2; Y = cv.H * 0.26
    face(cv, dict(sp, _parts=tuple(parts)), X, Y, D, view, expr)
    im = cv.im.resize((W, H), Image.LANCZOS); r = D / SS * 0.62
    box = (int(X / SS - r), int(Y / SS - r), int(X / SS + r), int(Y / SS + r))
    return im.crop(box)


def head_only(sp, expr, size=(600, 1000), view='front'):
    """Full head (hair, hat, face) cut at the chin, same box as face_piece plus room for hats."""
    sp2 = dict(sp)
    W, H = size; im = draw_uncropped(sp2, view, expr, size); D = 0.42 * W * sp.get('head_k', 1.0); X, Y = W / 2, H * 0.26; r = D * 0.62
    return im.crop((int(X - r * 1.5), int(Y - r * 1.6), int(X + r * 1.5), int(Y + r * 0.95)))


def draw_uncropped(sp, view='front', expr='deadpan', size=(600, 1000), **kw):
    global finish
    keep = finish
    finish = lambda cv, W, H: cv.im.resize((W, H), Image.LANCZOS)
    try: return draw(sp, view, expr, size, **kw)
    finally: finish = keep

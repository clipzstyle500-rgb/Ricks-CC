#!/usr/bin/env python3
"""Milo's wardrobe: same tall-dome head (his mark), a NEW costume per story, as the hits do (14/14 leads in a unique costume).
Each costume = one main colour + a job detail + a hat. Colours are scored for stand-out against the 380 hit shots
and checked to be clearly different from each other (Lab dE).
    python wardrobe.py OUTDIR -> wardrobe.png"""
import math, os, sys, itertools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck, head_shapes as hs, outfit_colours as oc
K = ck.K; FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
DOME = (0.48, 0.5, 0.6, 0.46, 2.4)   # pass 39: rounder dome, near the hits' round heads (was tall bullet 0.42/0.46/0.72/0.42, n=3)


def dk(c, k=0.75): return tuple(int(v * k) for v in c)


def torso_pts(X, Fy, D, mode=None):                     # same geometry as character_kit.character
    tor_h, tor_w = D * 0.95, D * ck.TOR_W; hip = Fy - D * ck.LEG * ck.LEG_SCALE.get(mode, 1.0); head_bot = hip - tor_h; ty0 = head_bot - D * 0.08
    w0, w1 = tor_w * ck.TOR_TOP, tor_w; pts = []
    for i in range(41):
        t = i / 40; y = ty0 + t * tor_h
        hw = (w0 + (w1 - w0) * math.sin(min(t / 0.62, 1) * math.pi / 2)) / 2
        if t > 0.72: hw *= math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2)) * 0.55 + 0.45 * math.cos((t - 0.72) / 0.28 * math.pi / 2) ** 0.5
        pts.append((X + hw, y))
    return pts + [(2 * X - x, y) for x, y in reversed(pts)], ty0, hip, head_bot


# ---------- torso details (drawn inside the torso only) ----------
def detail(d, X, ty0, hip, D, c):
    kind, main, sec = c['detail'], c['main'], c['sec']; h = hip - ty0
    if kind == 'hivis':
        d.rectangle([X - D * 0.08, ty0, X + D * 0.08, hip], fill=sec)                       # shirt in the opening
        for t in (0.5, 0.68): d.rectangle([0, ty0 + h * t, 99999, ty0 + h * t + D * 0.06], fill=(225, 232, 232))
    if kind == 'overalls':
        d.rectangle([0, ty0, 99999, ty0 + h * 0.55], fill=sec)                              # shirt on top
        d.rectangle([X - D * 0.24, ty0 + h * 0.25, X + D * 0.24, hip], fill=main)            # bib
        d.rectangle([0, ty0 + h * 0.58, 99999, hip + 10], fill=main)
        for s in (-1, 1):
            d.line([(X + s * D * 0.2, ty0 + h * 0.27), (X + s * D * 0.3, ty0)], fill=main, width=int(D * 0.07))
            d.ellipse([X + s * D * 0.19 - 6, ty0 + h * 0.3 - 6, X + s * D * 0.19 + 6, ty0 + h * 0.3 + 6], fill=(250, 220, 120), outline=K)
        d.rectangle([X - D * 0.1, ty0 + h * 0.36, X + D * 0.1, ty0 + h * 0.5], outline=dk(main), width=3)
    if kind == 'tie':
        d.polygon([(X - D * 0.12, ty0), (X, ty0 + D * 0.1), (X + D * 0.12, ty0)], fill=(250, 250, 246), outline=K)
        d.polygon([(X - D * 0.05, ty0 + D * 0.08), (X + D * 0.05, ty0 + D * 0.08), (X + D * 0.07, ty0 + h * 0.62), (X, ty0 + h * 0.72), (X - D * 0.07, ty0 + h * 0.62)], fill=sec, outline=K)
        d.rounded_rectangle([X + D * 0.17, ty0 + h * 0.3, X + D * 0.3, ty0 + h * 0.45], 4, fill=(250, 250, 246), outline=K, width=2)
    if kind == 'cowboy':                     # Rio western look (own design): teal shirt, open brown leather vest, mustard bandana, belt + buckle
        lw = max(2, int(D * 0.012)); vest = c.get('vest', (112, 72, 44)); belt = ty0 + h * 0.74
        if c.get('vest'):
            for s_ in (-1, 1):
                d.polygon([(X + s_ * D * 0.08, ty0), (X + s_ * D * 0.6, ty0), (X + s_ * D * 0.6, belt), (X + s_ * D * 0.12, belt)], fill=vest)
                d.line([(X + s_ * D * 0.08, ty0), (X + s_ * D * 0.12, belt)], fill=dk(vest, 0.6), width=lw)
                d.ellipse([X + s_ * D * 0.2 - D * 0.02, ty0 + h * 0.42, X + s_ * D * 0.2 + D * 0.02, ty0 + h * 0.46], fill=(230, 200, 120))    # vest snap
        if c.get('yoke'):                                                  # western shirt yoke: a darker band with a dashed cream stitch line + snap buttons
            yk = ty0 + h * 0.2; d.rectangle([0, ty0, 99999, yk], fill=dk(main, 0.85))
            for k in range(-14, 15, 2): d.line([(X + k * D * 0.04, yk - D * 0.01), (X + (k + 1) * D * 0.04, yk - D * 0.01)], fill=c['yoke'], width=lw * 2)
            for t in (0.32, 0.47, 0.62): d.ellipse([X - D * 0.025, ty0 + h * t - D * 0.025, X + D * 0.025, ty0 + h * t + D * 0.025], fill=c['yoke'], outline=K)
            d.line([(X, ty0 + h * 0.2), (X, belt)], fill=dk(main, 0.7), width=lw)
        d.rectangle([0, belt, 99999, belt + D * 0.07], fill=(52, 34, 24)); d.rectangle([X - D * 0.06, belt - D * 0.005, X + D * 0.06, belt + D * 0.075], fill=(226, 190, 96), outline=K, width=lw)
        d.rectangle([0, belt + D * 0.07, 99999, hip + D], fill=c.get('trousers', (66, 84, 120)))
        bd = c.get('scarf');
        if bd: d.polygon([(X - D * 0.22, ty0 - D * 0.02), (X + D * 0.22, ty0 - D * 0.02), (X, ty0 + h * 0.2)], fill=bd, outline=K)
    if kind == 'trench':
        d.polygon([(X - D * 0.3, ty0), (X, ty0 + h * 0.45), (X - D * 0.05, ty0)], fill=dk(main, 0.85), outline=K)
        d.polygon([(X + D * 0.3, ty0), (X, ty0 + h * 0.45), (X + D * 0.05, ty0)], fill=dk(main, 0.85), outline=K)
        d.rectangle([0, ty0 + h * 0.6, 99999, ty0 + h * 0.7], fill=sec)
        d.rectangle([X - D * 0.05, ty0 + h * 0.59, X + D * 0.05, ty0 + h * 0.71], outline=(230, 200, 90), width=4)
        for s in (-1, 1):
            for t in (0.5, 0.82): d.ellipse([X + s * D * 0.13 - 5, ty0 + h * t - 5, X + s * D * 0.13 + 5, ty0 + h * t + 5], fill=K)
    if kind == 'plaid':
        for k in range(-8, 9):
            x = X + k * D * 0.11; d.line([(x, ty0), (x, hip)], fill=sec, width=int(D * 0.035))
        for k in range(0, 12):
            y = ty0 + k * D * 0.11; d.line([(0, y), (99999, y)], fill=sec, width=int(D * 0.035))
        d.polygon([(X - D * 0.12, ty0), (X, ty0 + D * 0.1), (X + D * 0.12, ty0)], fill=dk(main, 0.8), outline=K)
    if kind == 'stripes':
        for k in range(0, 14, 2):
            y = ty0 + k * D * 0.075; d.rectangle([0, y, 99999, y + D * 0.075], fill=sec)
        d.polygon([(X - D * 0.22, ty0), (X, ty0 + D * 0.2), (X + D * 0.22, ty0)], fill=main, outline=K)
        d.polygon([(X - D * 0.06, ty0 + D * 0.16), (X + D * 0.06, ty0 + D * 0.16), (X, ty0 + D * 0.28)], fill=(220, 50, 50), outline=K)
    if kind == 'explorer':
        for s in (-1, 1):
            d.rectangle([X + s * D * 0.16 - D * 0.09, ty0 + h * 0.18, X + s * D * 0.16 + D * 0.09, ty0 + h * 0.36], fill=dk(main, 0.88), outline=K, width=2)
        d.line([(X, ty0 + D * 0.05), (X, hip)], fill=dk(main, 0.7), width=3)
        d.line([(X - D * 0.35, ty0 + h * 0.15), (X + D * 0.3, ty0 + h * 0.85)], fill=sec, width=int(D * 0.06))   # bag strap
    if kind == 'hoodie':
        d.rounded_rectangle([X - D * 0.25, hip - D * 0.36, X + D * 0.25, hip - D * 0.12], D * 0.04, fill=dk(main, 0.85), outline=K, width=2)
    if kind == 'wanderer':     # pass 37: original wrap-front top, crossed collar, wide sash tied at the side, dark trousers
        trou = c.get('trousers', (52, 48, 58)); sash = c.get('sash', (130, 42, 50)); belt = ty0 + h * 0.62
        d.rectangle([0, belt, 99999, hip + D], fill=trou)
        d.polygon([(X - D * 0.24, ty0), (X + D * 0.24, ty0), (X, ty0 + h * 0.46)], fill=sec, outline=K)                     # cream undershirt V
        d.polygon([(X + D * 0.2, ty0 - D * 0.01), (X + D * 0.34, ty0 + D * 0.03), (X - D * 0.06, belt - D * 0.07), (X - D * 0.24, belt - D * 0.07)],
                  fill=dk(main, 0.8), outline=K)                                                                         # wrap flap crossing over
        d.line([(X - D * 0.24, ty0), (X - D * 0.02, ty0 + h * 0.42)], fill=dk(main, 0.6), width=max(2, int(D * 0.014)))       # under-flap edge
        d.rectangle([0, belt - D * 0.07, 99999, belt + D * 0.07], fill=sash)                                    # wide sash
        d.line([(0, belt - D * 0.02), (99999, belt - D * 0.02)], fill=dk(sash, 0.75), width=max(2, int(D * 0.012)))
        kx = X + D * 0.22
        d.ellipse([kx - D * 0.06, belt - D * 0.06, kx + D * 0.06, belt + D * 0.06], fill=dk(sash, 0.9), outline=K, width=2)   # knot
        for dx, ln in ((-0.02, 0.3), (0.05, 0.24)):                                                             # hanging tails
            d.polygon([(kx + dx * D - D * 0.03, belt + D * 0.04), (kx + dx * D + D * 0.03, belt + D * 0.04), (kx + dx * D + D * 0.05, belt + D * ln), (kx + dx * D - D * 0.01, belt + D * ln)], fill=sash, outline=K)
    if kind in ('jacket', 'casual'):          # pass 29: real clothes like the hits' leads (collar, buttons, belt, trousers), no letters
        trou = c.get('trousers', (58, 52, 60)); belt = ty0 + h * 0.64
        d.rectangle([0, belt, 99999, hip + D], fill=trou)                                          # trousers below the belt
        d.line([(X, belt + D * 0.07), (X, hip + D)], fill=dk(trou, 0.7), width=max(2, int(D * 0.012)))
        d.rectangle([0, belt - D * 0.035, 99999, belt + D * 0.035], fill=(70, 46, 30))              # belt + buckle
        d.rounded_rectangle([X - D * 0.05, belt - D * 0.045, X + D * 0.05, belt + D * 0.045], 3, outline=(226, 186, 90), width=max(2, int(D * 0.014)))
        if kind == 'jacket':
            d.polygon([(X - D * 0.22, ty0), (X, ty0 + h * 0.46), (X + D * 0.22, ty0)], fill=sec, outline=K)       # shirt in the V (deeper: shows below the head)
            d.polygon([(X - D * 0.035, ty0 + D * 0.04), (X + D * 0.035, ty0 + D * 0.04), (X + D * 0.045, ty0 + h * 0.42), (X, ty0 + h * 0.48), (X - D * 0.045, ty0 + h * 0.42)], fill=c.get('tie', (60, 40, 40)), outline=K)
            for s in (-1, 1):                                                                          # lapels
                d.polygon([(X + s * D * 0.2, ty0), (X + s * D * 0.02, ty0 + h * 0.4), (X + s * D * 0.13, ty0 + h * 0.18), (X + s * D * 0.3, ty0)], fill=dk(main, 0.72), outline=K)
                d.line([(X + s * D * 0.16, ty0 + h * 0.5), (X + s * D * 0.3, ty0 + h * 0.5)], fill=dk(main, 0.7), width=max(2, int(D * 0.012)))   # pocket flaps
            for t in (0.46, 0.56):
                d.ellipse([X - D * 0.026, ty0 + h * t - D * 0.026, X + D * 0.026, ty0 + h * t + D * 0.026], fill=(226, 186, 90), outline=K, width=2)
        else:                                  # pass 38: hits' shirts carry 3-5 small readable details (collar, placket, buttons, pocket, folds)
            lw = max(2, int(D * 0.012))
            d.rectangle([X - D * 0.035, ty0 + D * 0.06, X + D * 0.035, belt - D * 0.04], fill=dk(main, 0.9))                # placket
            d.line([(X + D * 0.035, ty0 + D * 0.07), (X + D * 0.035, belt - D * 0.04)], fill=dk(main, 0.65), width=lw)
            for s in (-1, 1): d.polygon([(X, ty0 + D * 0.09), (X + s * D * 0.21, ty0 - D * 0.01), (X + s * D * 0.19, ty0 + D * 0.13)], fill=sec, outline=K)   # collar
            for t in (0.26, 0.4, 0.54): d.ellipse([X - D * 0.022, ty0 + h * t - D * 0.022, X + D * 0.022, ty0 + h * t + D * 0.022], fill=sec, outline=dk(main, 0.55), width=2)
            px0, py0 = X + D * 0.11, ty0 + h * 0.24                                                                     # chest pocket + flap
            d.rectangle([px0, py0, px0 + D * 0.15, py0 + D * 0.15], fill=dk(main, 0.93), outline=dk(main, 0.6), width=lw)
            d.rectangle([px0, py0, px0 + D * 0.15, py0 + D * 0.035], fill=dk(main, 0.82), outline=dk(main, 0.6), width=lw)
            for s in (-1, 1):                                                                                          # cloth folds at the waist
                d.arc([X + s * D * 0.26 - D * 0.1, belt - D * 0.16, X + s * D * 0.26 + D * 0.1, belt - D * 0.02], 200 if s < 0 else 250, 290 if s < 0 else 340, fill=dk(main, 0.72), width=lw)
    if kind == 'qipao':                       # Bugatti girl v4 (user's photo): long fitted silk dress, mandarin collar, frog buttons, flower print, side slit
        import random; rnd = random.Random(c.get('seed', 7)); lw = max(2, int(D * 0.014)); yb = c.get('_yb', hip + D * 0.6)
        trim = c.get('trim', (24, 70, 60)); ty0 = ty0 + D * 0.1   # collar below the chin so it shows
        fl = c.get('flowers', [(232, 96, 110), (246, 170, 150), (196, 40, 52), (70, 90, 170)])
        for _ in range(int(c.get('n_fl', 16))):                                                    # flower print: petals + dark centre + leaves
            fx_, fy_ = X + rnd.uniform(-0.45, 0.45) * D, rnd.uniform(ty0 + D * 0.05, yb); r = rnd.uniform(0.06, 0.1) * D; col_ = rnd.choice(fl)
            for k in range(2):
                ang = rnd.uniform(0, 6.28); lx, ly = fx_ + math.cos(ang) * r * 1.4, fy_ + math.sin(ang) * r * 1.4
                d.ellipse([lx - r * 0.7, ly - r * 0.35, lx + r * 0.7, ly + r * 0.35], fill=(40, 96, 66))
            for k in range(5):
                ang = k * 1.2566; px, py = fx_ + math.cos(ang) * r * 0.55, fy_ + math.sin(ang) * r * 0.55
                d.ellipse([px - r * 0.55, py - r * 0.55, px + r * 0.55, py + r * 0.55], fill=col_, outline=dk(col_, 0.7))
            d.ellipse([fx_ - r * 0.25, fy_ - r * 0.25, fx_ + r * 0.25, fy_ + r * 0.25], fill=(250, 210, 120))
        d.rectangle([X - D * 0.17, ty0 - D * 0.02, X + D * 0.17, ty0 + D * 0.07], fill=trim)                                  # mandarin collar
        d.line([(X - D * 0.17, ty0 + D * 0.07), (X + D * 0.17, ty0 + D * 0.07)], fill=(250, 236, 200), width=lw)
        op = [(X, ty0 + D * 0.07), (X + D * 0.12, ty0 + D * 0.16), (X + D * 0.26, ty0 + D * 0.2), (X + D * 0.33, ty0 + h * 0.4)]   # diagonal opening
        d.line(op, fill=trim, width=lw * 4, joint='curve'); d.line(op, fill=(250, 236, 200), width=lw, joint='curve'); d.line([(X + D * 0.33, ty0 + h * 0.4), (X + D * 0.36, yb)], fill=trim, width=lw * 2)
        for bx_, by_ in op[1:] + [(X + D * 0.34, ty0 + h * 0.62), (X + D * 0.35, ty0 + h * 0.84)]:             # frog buttons
            d.line([(bx_ - D * 0.05, by_), (bx_ + D * 0.05, by_)], fill=(250, 236, 200), width=lw * 2)
            d.ellipse([bx_ - D * 0.022, by_ - D * 0.022, bx_ + D * 0.022, by_ + D * 0.022], fill=(250, 246, 236), outline=dk(trim, 0.8))
        d.rectangle([0, yb - D * 0.05, 99999, yb + D * 0.1], fill=trim)                                                       # hem band
        d.line([(X - D * 0.2, yb), (X - D * 0.2, yb - D * 0.32)], fill=trim, width=lw * 2)                                  # side slit
    if kind == 'pullover':                   # Rio, Ricks-style clothes (2026-12-25): one bold colour pullover, ribbed collar + hem band, a few stitch marks; dark trousers
        lw = max(2, int(D * 0.012)); hem = ty0 + h * 0.78; low = c.get('trousers', (40, 38, 46))
        d.rectangle([0, hem + D * 0.06, 99999, hip + D], fill=low)
        d.rectangle([0, hem - D * 0.01, 99999, hem + D * 0.06], fill=dk(main, 0.82)); d.line([(0, hem - D * 0.01), (99999, hem - D * 0.01)], fill=dk(main, 0.6), width=lw)
        for k in range(-12, 13): d.line([(X + k * D * 0.05, hem + D * 0.005), (X + k * D * 0.05, hem + D * 0.05)], fill=dk(main, 0.7), width=max(1, lw // 2))   # rib
        d.chord([X - D * 0.17, ty0 - D * 0.12, X + D * 0.17, ty0 + D * 0.1], 0, 180, fill=dk(main, 0.8)); d.arc([X - D * 0.17, ty0 - D * 0.12, X + D * 0.17, ty0 + D * 0.1], 0, 180, fill=dk(main, 0.55), width=lw)
        st = c.get('stitch', (240, 232, 214))
        for s_ in (-1, 1):                                             # short stitch dashes down each side of the chest
            for k in range(4): y = ty0 + h * (0.22 + 0.11 * k); d.line([(X + s_ * D * 0.27, y), (X + s_ * D * 0.27, y + h * 0.05)], fill=st, width=lw)
    if kind == 'plaintop':                   # Bugatti girl v3: plain modern top like the hits' women (one colour, soft round neck), jeans or short skirt
        lw = max(2, int(D * 0.012)); belt = ty0 + h * 0.66; low = c.get('bottom', (70, 110, 180))
        d.rectangle([0, belt, 99999, hip + D], fill=low)
        if c.get('jeans'): d.line([(X, belt + D * 0.06), (X, hip + D)], fill=dk(low, 0.7), width=lw)
        d.line([(0, belt), (99999, belt)], fill=dk(low, 0.6), width=lw)
        d.arc([X - D * 0.14, ty0 - D * 0.1, X + D * 0.14, ty0 + D * 0.1], 0, 180, fill=dk(main, 0.7), width=lw)      # round neckline
    if kind == 'trendy':                      # Bugatti girl v2: modern young outfit. Short open jacket over a white top, short skirt or jeans below (no logo)
        lw = max(2, int(D * 0.012)); belt = ty0 + h * 0.6; low = c.get('bottom', (30, 30, 36)); top_c = c.get('top', (250, 250, 248))
        d.rectangle([0, belt, 99999, hip + D], fill=low)                                                                      # skirt / jeans
        if c.get('jeans'): d.line([(X, belt + D * 0.06), (X, hip + D)], fill=dk(low, 0.7), width=lw)
        else:
            for s_ in (-1, 1): d.line([(X + s_ * D * 0.12, belt + D * 0.04), (X + s_ * D * 0.2, hip + D * 0.3)], fill=dk(low, 0.7), width=lw)   # pleats
        d.rectangle([X - D * 0.16, ty0, X + D * 0.16, belt], fill=top_c)                                                     # white top in the open jacket
        d.line([(X - D * 0.16, ty0), (X - D * 0.16, belt)], fill=dk(main, 0.6), width=lw); d.line([(X + D * 0.16, ty0), (X + D * 0.16, belt)], fill=dk(main, 0.6), width=lw)
        for s_ in (-1, 1): d.polygon([(X + s_ * D * 0.16, ty0), (X + s_ * D * 0.28, ty0), (X + s_ * D * 0.17, ty0 + h * 0.22)], fill=dk(main, 0.8), outline=K)   # lapels
        d.arc([X - D * 0.1, ty0 - D * 0.06, X + D * 0.1, ty0 + h * 0.14], 30, 150, fill=(226, 186, 90), width=lw)        # thin necklace
    if kind == 'dress':                       # Bugatti video: billionaire girl's dress. One colour top to hem, V neck with a thin gold chain, gold belt (no logo)
        lw = max(2, int(D * 0.012)); belt = ty0 + h * 0.62; gold = (226, 186, 90)
        d.polygon([(X - D * 0.16, ty0), (X, ty0 + h * 0.26), (X + D * 0.16, ty0)], fill=FACE_SKIN, outline=K)                    # V neck
        d.arc([X - D * 0.15, ty0 - D * 0.1, X + D * 0.15, ty0 + h * 0.2], 30, 150, fill=gold, width=lw)                            # necklace
        d.rectangle([0, belt - D * 0.03, 99999, belt + D * 0.03], fill=gold)
        for s in (-1, 1): d.line([(X + s * D * 0.1, belt + D * 0.05), (X + s * D * 0.2, hip + D * 0.3)], fill=dk(main, 0.72), width=lw)   # skirt folds
    if kind == 'beach':                       # pass 38: beach = open short-sleeve print shirt over a white tee, khaki shorts (role read in one look)
        import random as _r
        rnd = _r.Random(7); lw = max(2, int(D * 0.012)); belt = ty0 + h * 0.7; trou = c.get('trousers', (176, 150, 112))
        for _ in range(26):                                                                                            # flower print
            fx, fy = X + rnd.uniform(-0.45, 0.45) * D, ty0 + rnd.uniform(0.02, 0.68) * h; r = D * rnd.uniform(0.025, 0.04)
            for k in range(5):
                a = k * 1.2566; d.ellipse([fx + math.cos(a) * r - r * 0.7, fy + math.sin(a) * r - r * 0.7, fx + math.cos(a) * r + r * 0.7, fy + math.sin(a) * r + r * 0.7], fill=c.get('print', (250, 214, 120)))
            d.ellipse([fx - r * 0.45, fy - r * 0.45, fx + r * 0.45, fy + r * 0.45], fill=dk(main, 0.7))
        d.polygon([(X - D * 0.15, ty0), (X + D * 0.15, ty0), (X + D * 0.13, belt), (X - D * 0.13, belt)], fill=sec)      # white tee in the opening
        for s in (-1, 1):
            d.line([(X + s * D * 0.15, ty0), (X + s * D * 0.13, belt)], fill=dk(main, 0.6), width=lw * 2)            # open shirt fronts
            d.polygon([(X + s * D * 0.15, ty0), (X + s * D * 0.3, ty0 - D * 0.01), (X + s * D * 0.17, ty0 + D * 0.17)], fill=dk(main, 0.85), outline=K)   # open collar
        d.arc([X - D * 0.12, ty0 - D * 0.08, X + D * 0.12, ty0 + D * 0.08], 20, 160, fill=dk(sec, 0.75), width=lw)    # tee neckline
        for s in (-1, 1): d.ellipse([X + s * D * 0.055 - D * 0.05, ty0 + D * 0.22, X + s * D * 0.055 + D * 0.05, ty0 + D * 0.28], fill=(30, 34, 44))   # sunglasses hooked on the tee
        d.line([(X - D * 0.01, ty0 + D * 0.24), (X + D * 0.01, ty0 + D * 0.24)], fill=(30, 34, 44), width=lw)
        d.rectangle([0, belt, 99999, hip + D], fill=trou)                                                              # shorts
        d.line([(0, belt), (99999, belt)], fill=dk(trou, 0.7), width=lw * 2)
        d.line([(X, belt + D * 0.05), (X, hip + D)], fill=dk(trou, 0.7), width=lw)
        for s in (-1, 1): d.line([(X + s * D * 0.03, belt + D * 0.01), (X + s * D * 0.05, belt + D * 0.12)], fill=(250, 246, 236), width=lw)   # drawstring
    if kind == 'pilot':                       # pilots' scene: airline captain look, read in one glance (no logo, no letters)
        lw = max(2, int(D * 0.012)); gold = (232, 190, 84); trou = c.get('trousers', (34, 40, 66)); hem = ty0 + h * 0.8
        d.rectangle([0, hem, 99999, hip + D], fill=trou)                                                              # trousers below the jacket hem
        d.line([(X, hem + D * 0.05), (X, hip + D)], fill=dk(trou, 0.7), width=lw)
        d.line([(0, hem), (99999, hem)], fill=dk(main, 0.6), width=lw * 2)
        d.polygon([(X - D * 0.18, ty0), (X, ty0 + h * 0.42), (X + D * 0.18, ty0)], fill=sec, outline=K)              # white shirt in the V
        d.polygon([(X - D * 0.032, ty0 + D * 0.04), (X + D * 0.032, ty0 + D * 0.04), (X + D * 0.042, ty0 + h * 0.38), (X, ty0 + h * 0.44), (X - D * 0.042, ty0 + h * 0.38)], fill=c.get('tie', (26, 26, 34)), outline=K)
        for s in (-1, 1):
            d.polygon([(X + s * D * 0.17, ty0), (X + s * D * 0.02, ty0 + h * 0.44), (X + s * D * 0.12, ty0 + h * 0.2), (X + s * D * 0.29, ty0)], fill=dk(main, 0.7), outline=K)   # lapels
            for t in (0.52, 0.64, 0.76):                                                                            # double row of gold buttons
                bx, by = X + s * D * 0.1, ty0 + h * t
                d.ellipse([bx - D * 0.025, by - D * 0.025, bx + D * 0.025, by + D * 0.025], fill=gold, outline=K, width=2)
            ex0, ex1 = X + s * D * 0.19, X + s * D * 0.34; by0 = ty0 + D * 0.15                                  # shoulder boards with gold stripes (below the head)
            d.rectangle([min(ex0, ex1), by0, max(ex0, ex1), by0 + D * 0.08], fill=(24, 24, 30), outline=K, width=2)
            n = c.get('stripes', 4)
            for k in range(n):
                xx = ex0 + (ex1 - ex0) * (k + 0.6) / (n + 0.2)
                d.line([(xx, by0 + D * 0.012), (xx, by0 + D * 0.068)], fill=gold, width=max(2, int(D * 0.016)))
        wx, wy = X - D * 0.25, ty0 + h * 0.38                                                                         # plain gold wings pin (no logo)
        for s in (-1, 1):
            d.polygon([(wx, wy), (wx + s * D * 0.1, wy - D * 0.03), (wx + s * D * 0.085, wy + D * 0.005), (wx + s * D * 0.06, wy + D * 0.02)], fill=gold, outline=dk(gold, 0.6))
        d.ellipse([wx - D * 0.022, wy - D * 0.022, wx + D * 0.022, wy + D * 0.022], fill=gold, outline=dk(gold, 0.6), width=2)
        d.rectangle([X + D * 0.13, ty0 + h * 0.4, X + D * 0.27, ty0 + h * 0.4 + D * 0.03], fill=dk(main, 0.75))     # breast-pocket welt
    if kind == 'attendant':                   # cabin crew: navy jacket, red neck scarf, one row of gold buttons (no badge, no letters)
        lw = max(2, int(D * 0.012)); gold = (232, 190, 84); trou = c.get('trousers', (30, 36, 62)); hem = ty0 + h * 0.8; red = c.get('scarf', (190, 40, 48))
        d.rectangle([0, hem, 99999, hip + D], fill=trou); d.line([(0, hem), (99999, hem)], fill=dk(main, 0.6), width=lw * 2)
        d.polygon([(X - D * 0.16, ty0), (X, ty0 + h * 0.36), (X + D * 0.16, ty0)], fill=sec, outline=K)
        for s in (-1, 1): d.polygon([(X + s * D * 0.15, ty0), (X + s * D * 0.02, ty0 + h * 0.38), (X + s * D * 0.1, ty0 + h * 0.18), (X + s * D * 0.27, ty0)], fill=dk(main, 0.7), outline=K)
        ky = ty0 + D * 0.2                                                                                              # scarf knot + two tails
        d.polygon([(X - D * 0.12, ky - D * 0.06), (X + D * 0.12, ky - D * 0.06), (X, ky + D * 0.04)], fill=red, outline=K)
        d.polygon([(X - D * 0.01, ky), (X - D * 0.13, ky + D * 0.2), (X - D * 0.04, ky + D * 0.21)], fill=red, outline=K)
        d.polygon([(X + D * 0.01, ky), (X + D * 0.11, ky + D * 0.17), (X + D * 0.03, ky + D * 0.2)], fill=dk(red, 0.85), outline=K)
        d.ellipse([X - D * 0.04, ky - D * 0.05, X + D * 0.04, ky + D * 0.03], fill=dk(red, 0.8), outline=K, width=2)
        for t in (0.5, 0.62, 0.74): d.ellipse([X - D * 0.025, ty0 + h * t - D * 0.025, X + D * 0.025, ty0 + h * t + D * 0.025], fill=gold, outline=K, width=2)

    if kind == 'rifleman':                    # bridge scene: 1830s rifleman. Short green coat, black collar, 3 rows of silver buttons, black belt (no badge, no letters)
        lw = max(2, int(D * 0.012)); blk = (22, 24, 24); sil = (214, 218, 222); trou = c.get('trousers', (36, 52, 44)); hem = ty0 + h * 0.88
        d.rectangle([0, hem, 99999, hip + D], fill=trou)                                                              # trousers below the coat
        d.line([(X, hem + D * 0.05), (X, hip + D)], fill=dk(trou, 0.7), width=lw)
        d.line([(0, hem), (99999, hem)], fill=dk(main, 0.55), width=lw * 2)
        d.rectangle([0, ty0, 99999, ty0 + D * 0.09], fill=blk)                                                      # high black collar
        d.line([(0, ty0 + D * 0.09), (99999, ty0 + D * 0.09)], fill=sil, width=lw)                                  # thin silver piping
        for t in (0.24, 0.35, 0.46, 0.57):                                                                          # three rows of silver buttons, joined by black cord
            y = ty0 + h * t
            d.line([(X - D * 0.17, y), (X + D * 0.17, y)], fill=blk, width=max(2, int(D * 0.018)))
            for bx in (-0.17, 0.0, 0.17):
                r = D * 0.026; d.ellipse([X + bx * D - r, y - r, X + bx * D + r, y + r], fill=sil, outline=K, width=2)
        by = ty0 + h * 0.68; d.rectangle([0, by, 99999, by + D * 0.07], fill=blk)                                    # black waist belt
        d.rounded_rectangle([X - D * 0.055, by - D * 0.005, X + D * 0.055, by + D * 0.075], 4, fill=sil, outline=K, width=2)   # plain buckle
    if kind == 'soldier':                     # bridge scene options: one parametric old-army coat (no badge, no letters)
        lw = max(2, int(D * 0.012)); trou = c.get('trousers', (36, 52, 44)); hem = ty0 + h * 0.88
        col_c = c.get('collar', (22, 24, 24)); bc = c.get('belt_col', (245, 245, 240)); btn = c.get('btn_col', (214, 218, 222))
        d.rectangle([0, hem, 99999, hip + D], fill=trou); d.line([(X, hem + D * 0.05), (X, hip + D)], fill=dk(trou, 0.7), width=lw)
        d.line([(0, hem), (99999, hem)], fill=dk(main, 0.55), width=lw * 2)
        if c.get('lapels'):                                                                                        # coloured front panel (plastron)
            d.polygon([(X - D * 0.16, ty0), (X + D * 0.16, ty0), (X + D * 0.13, ty0 + h * 0.62), (X - D * 0.13, ty0 + h * 0.62)], fill=c['lapels'], outline=K)
        d.rectangle([0, ty0, 99999, ty0 + D * 0.09], fill=col_c); d.line([(0, ty0 + D * 0.09), (99999, ty0 + D * 0.09)], fill=K, width=lw)
        bw = D * 0.07; belts = c.get('belts', 'x')
        if belts in ('x', 'one'):
            d.polygon([(X - D * 0.4, ty0 + D * 0.08), (X - D * 0.3, ty0 + D * 0.04), (X + D * 0.4, ty0 + h * 0.7), (X + D * 0.4, ty0 + h * 0.7 + bw * 1.6)], fill=bc, outline=K)
        if belts == 'x':
            d.polygon([(X + D * 0.4, ty0 + D * 0.08), (X + D * 0.3, ty0 + D * 0.04), (X - D * 0.4, ty0 + h * 0.7), (X - D * 0.4, ty0 + h * 0.7 + bw * 1.6)], fill=bc, outline=K)
            r = D * 0.05; cy_ = ty0 + h * 0.36; d.ellipse([X - r, cy_ - r, X + r, cy_ + r], fill=btn, outline=K, width=2)     # plain round plate where they cross
        bt = c.get('buttons', 'single'); r = D * 0.024
        cols = {'single': (0.0,), 'double': (-0.09, 0.09), 'rows3': (-0.17, 0.0, 0.17)}[bt]
        for t in (0.24, 0.36, 0.48, 0.6) if belts != 'x' else (0.5, 0.6):
            y = ty0 + h * t
            if bt == 'rows3': d.line([(X - D * 0.17, y), (X + D * 0.17, y)], fill=(22, 24, 24), width=max(2, int(D * 0.018)))
            for bx in cols: d.ellipse([X + bx * D - r, y - r, X + bx * D + r, y + r], fill=btn, outline=K, width=2)
        by = ty0 + h * 0.72; d.rectangle([0, by, 99999, by + D * 0.07], fill=c.get('waist', bc)); d.line([(0, by), (99999, by)], fill=K, width=2); d.line([(0, by + D * 0.07), (99999, by + D * 0.07)], fill=K, width=2)
        d.rounded_rectangle([X - D * 0.055, by - D * 0.005, X + D * 0.055, by + D * 0.075], 4, fill=btn, outline=K, width=2)

    if kind == 'longcoat':                    # bridge scene: knee-length old-army coat, leather strap across, cloth belt (no badge, no letters)
        lw = max(2, int(D * 0.012)); yb = c.get('_yb', hip + D * 0.4); col_c = c.get('collar', dk(main, 0.6)); btn = c.get('btn_col', (30, 30, 30))
        strap = c.get('strap', (120, 74, 40)); sash = c.get('waist', (110, 70, 40))
        d.line([(X, ty0 + D * 0.08), (X, yb + D * 0.05)], fill=dk(main, 0.55), width=lw * 2)                         # front opening down to the hem
        for k in (-1, 1): d.line([(X + k * D * 0.22, ty0 + h * 0.8), (X + k * D * 0.3, yb)], fill=dk(main, 0.7), width=lw)   # seams on the skirt
        d.polygon([(X - D * 0.22, ty0), (X + D * 0.22, ty0), (X + D * 0.17, ty0 + D * 0.1), (X - D * 0.17, ty0 + D * 0.1)], fill=col_c)   # standing collar
        for t in (0.22, 0.34, 0.46, 0.58): r = D * 0.022; y = ty0 + h * t; d.ellipse([X + D * 0.04 - r, y - r, X + D * 0.04 + r, y + r], fill=btn)
        if c.get('cuff_band'): d.rectangle([0, yb - D * 0.06, 99999, yb], fill=c['cuff_band'])                    # coloured band at the hem
        by = ty0 + h * 0.74; d.rectangle([0, by, 99999, by + D * 0.075], fill=sash)                                    # belt
        d.line([(0, by), (99999, by)], fill=dk(sash, 0.6), width=lw); d.line([(0, by + D * 0.075), (99999, by + D * 0.075)], fill=dk(sash, 0.6), width=lw)
        d.rectangle([X - D * 0.05, by - D * 0.005, X + D * 0.05, by + D * 0.08], outline=(196, 196, 186), width=max(3, int(D * 0.018)))   # open metal buckle
        sw = D * 0.075; P0, P1 = (X - D * 0.36, ty0 + D * 0.02), (X + D * 0.4, by + D * 0.04)                          # leather strap over the shoulder
        d.polygon([(P0[0], P0[1]), (P0[0] + sw * 1.3, P0[1] - sw * 0.3), (P1[0], P1[1] - sw * 1.2), (P1[0], P1[1])], fill=strap)
        d.line([(P0[0], P0[1]), (P1[0], P1[1])], fill=dk(strap, 0.55), width=lw); d.line([(P0[0] + sw * 1.3, P0[1] - sw * 0.3), (P1[0], P1[1] - sw * 1.2)], fill=dk(strap, 0.55), width=lw)
        qx, qy = P0[0] + (P1[0] - P0[0]) * 0.3 + sw * 0.45, P0[1] + (P1[1] - P0[1]) * 0.3 - sw * 0.45; d.rectangle([qx - D * 0.04, qy - D * 0.03, qx + D * 0.04, qy + D * 0.05], outline=(196, 196, 186), width=max(3, int(D * 0.016)))   # strap buckle
        if c.get('strap2'):                                                                                        # second strap: X across the chest
            P0, P1 = (X + D * 0.36, ty0 + D * 0.02), (X - D * 0.4, by + D * 0.04)
            d.polygon([(P0[0], P0[1]), (P0[0] - sw * 1.3, P0[1] - sw * 0.3), (P1[0], P1[1] - sw * 1.2), (P1[0], P1[1])], fill=c['strap2'])
            d.line([(P0[0], P0[1]), (P1[0], P1[1])], fill=dk(c['strap2'], 0.55), width=lw)


# ---------- hats on the dome ----------
def hat(d, X, top, D, kind, c):
    ol = max(3, int(D * ck.OUTLINE)); col = c.get('hat_col', (230, 190, 60))
    if kind in RIO_HAIR: rio_hair(d, X, top, D, c, kind); return
    if c.get('hair_col') and kind != 'spiky':                      # pass 37: green spiky hair is the main character's own; under a hat only a smooth crown + fringe
        spiky_hair(d, X, top, D, c, spikes=kind is None)
    if kind == 'hardhat':
        d.chord([X - D * 0.42, top - D * 0.1, X + D * 0.42, top + D * 0.5], 180, 360, fill=col, outline=K, width=ol)
        d.rounded_rectangle([X - D * 0.55, top + D * 0.16, X + D * 0.55, top + D * 0.24], 6, fill=col, outline=K, width=ol)
        d.line([(X, top - D * 0.08), (X, top + D * 0.17)], fill=dk(col, 0.8), width=ol)
    if kind == 'goggles':
        d.rectangle([X - D * 0.42, top + D * 0.2, X + D * 0.42, top + D * 0.27], fill=(70, 50, 40))
        for s in (-1, 1):
            d.ellipse([X + s * D * 0.15 - D * 0.11, top + D * 0.12, X + s * D * 0.15 + D * 0.11, top + D * 0.34], fill=(150, 210, 230), outline=K, width=ol)
    if kind == 'cowboyhat':                  # Rio western hat (own design): tan, wide curled brim, pinched crown, dark band
        d.chord([X - D * 0.78, top - D * 0.02, X + D * 0.78, top + D * 0.3], 0, 180, fill=dk(col, 0.86), outline=K, width=ol)
        for s_ in (-1, 1): d.ellipse([X + s_ * D * 0.72 - D * 0.07, top + D * 0.03, X + s_ * D * 0.72 + D * 0.07, top + D * 0.13], fill=dk(col, 0.86), outline=K, width=ol)
        d.polygon([(X - D * 0.34, top + D * 0.14), (X - D * 0.3, top - D * 0.22), (X - D * 0.1, top - D * 0.3), (X, top - D * 0.22), (X + D * 0.1, top - D * 0.3),
                   (X + D * 0.3, top - D * 0.22), (X + D * 0.34, top + D * 0.14)], fill=col, outline=K)
        d.line([(X - D * 0.34, top + D * 0.14), (X - D * 0.3, top - D * 0.22), (X - D * 0.1, top - D * 0.3), (X, top - D * 0.22), (X + D * 0.1, top - D * 0.3), (X + D * 0.3, top - D * 0.22), (X + D * 0.34, top + D * 0.14)], fill=K, width=ol, joint='curve')
        d.rectangle([X - D * 0.335, top + D * 0.02, X + D * 0.335, top + D * 0.1], fill=c.get('band', (60, 38, 28)))
    if kind == 'fedora':
        d.ellipse([X - D * 0.62, top + D * 0.08, X + D * 0.62, top + D * 0.22], fill=dk(col, 0.85), outline=K, width=ol)
        d.rounded_rectangle([X - D * 0.34, top - D * 0.2, X + D * 0.34, top + D * 0.16], D * 0.08, fill=col, outline=K, width=ol)
        d.rectangle([X - D * 0.33, top + D * 0.04, X + D * 0.33, top + D * 0.11], fill=(40, 30, 30))
    if kind == 'straw':
        d.ellipse([X - D * 0.7, top + D * 0.06, X + D * 0.7, top + D * 0.24], fill=col, outline=K, width=ol)
        d.chord([X - D * 0.33, top - D * 0.18, X + D * 0.33, top + D * 0.3], 180, 360, fill=col, outline=K, width=ol)
        d.rectangle([X - D * 0.32, top + D * 0.0, X + D * 0.32, top + D * 0.05], fill=(200, 50, 50))
    if kind == 'sailor':
        d.chord([X - D * 0.36, top - D * 0.06, X + D * 0.36, top + D * 0.3], 180, 360, fill=(250, 250, 246), outline=K, width=ol)
        d.rounded_rectangle([X - D * 0.4, top + D * 0.08, X + D * 0.4, top + D * 0.16], 6, fill=(250, 250, 246), outline=K, width=ol)
    if kind == 'pith':
        d.ellipse([X - D * 0.62, top + D * 0.1, X + D * 0.62, top + D * 0.24], fill=dk(col, 0.88), outline=K, width=ol)
        d.chord([X - D * 0.4, top - D * 0.2, X + D * 0.4, top + D * 0.4], 180, 360, fill=col, outline=K, width=ol)
        d.ellipse([X - D * 0.05, top - D * 0.24, X + D * 0.05, top - D * 0.14], fill=col, outline=K, width=2)
    if kind == 'flatcap':
        d.chord([X - D * 0.4, top - D * 0.02, X + D * 0.4, top + D * 0.42], 180, 360, fill=col, outline=K, width=ol)
        d.pieslice([X - D * 0.05, top + D * 0.08, X + D * 0.55, top + D * 0.3], 270, 90, fill=dk(col, 0.8), outline=K, width=ol)   # short brim
        d.line([(X - D * 0.36, top + D * 0.12), (X + D * 0.3, top + D * 0.06)], fill=dk(col, 0.75), width=max(2, ol // 2))
    if kind == 'pilotcap':                    # airline cap: wide flat crown, gold band, black glossy peak, plain gold badge
        gold = (232, 190, 84)
        d.ellipse([X - D * 0.47, top - D * 0.16, X + D * 0.47, top + D * 0.06], fill=dk(col, 1.15), outline=K, width=ol)          # flat top
        d.polygon([(X - D * 0.47, top - D * 0.05), (X + D * 0.47, top - D * 0.05), (X + D * 0.38, top + D * 0.2), (X - D * 0.38, top + D * 0.2)], fill=col, outline=K)
        d.line([(X - D * 0.47, top - D * 0.05), (X - D * 0.38, top + D * 0.2)], fill=K, width=ol); d.line([(X + D * 0.47, top - D * 0.05), (X + D * 0.38, top + D * 0.2)], fill=K, width=ol)
        d.rectangle([X - D * 0.38, top + D * 0.13, X + D * 0.38, top + D * 0.2], fill=gold, outline=K, width=max(2, ol // 2))       # gold band
        d.chord([X - D * 0.4, top + D * 0.1, X + D * 0.4, top + D * 0.34], 0, 180, fill=(22, 22, 28), outline=K, width=ol)        # black peak
        d.arc([X - D * 0.3, top + D * 0.14, X + D * 0.3, top + D * 0.29], 20, 160, fill=(110, 110, 130), width=max(2, ol // 2))   # shine on the peak
        d.ellipse([X - D * 0.07, top - D * 0.04, X + D * 0.07, top + D * 0.1], fill=gold, outline=K, width=max(2, ol // 2))       # plain badge
        for s in (-1, 1): d.polygon([(X + s * D * 0.07, top + D * 0.03), (X + s * D * 0.17, top - D * 0.01), (X + s * D * 0.15, top + D * 0.05)], fill=gold, outline=K)
    if kind == 'crew':                        # dark brown bob (one shape: crown + straight sides to the jaw) + small navy pillbox hat
        hc = c.get('hair', (58, 38, 30)); cy = top + DOME[2] * D
        pts = hs.outline(X, cy, D, DOME); up = [(x, y) for x, y in pts if y < cy - 0.02 * D]
        up.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - X))                           # left -> over the top -> right
        xl, xr = min(p[0] for p in up), max(p[0] for p in up)
        hair = [(xl - 0.04 * D, cy + 0.36 * D)] + up + [(xr + 0.04 * D, cy + 0.36 * D), (X + 0.36 * D, cy + 0.33 * D), (X + 0.35 * D, cy - 0.1 * D),
                (X + 0.12 * D, cy - 0.24 * D), (X - 0.2 * D, cy - 0.2 * D), (X - 0.35 * D, cy - 0.1 * D), (X - 0.36 * D, cy + 0.33 * D)]
        d.polygon(hair, fill=hc); d.line(hair + [hair[0]], fill=K, width=ol, joint='curve')
        d.line([(X + 0.12 * D, cy - 0.24 * D), (X + 0.02 * D, cy - 0.4 * D)], fill=dk(hc, 0.7), width=max(2, ol // 2))   # parting
        d.rounded_rectangle([X - 0.24 * D, top - 0.12 * D, X + 0.14 * D, top + 0.08 * D], 0.05 * D, fill=col, outline=K, width=ol)
        d.rectangle([X - 0.24 * D, top + 0.0 * D, X + 0.14 * D, top + 0.05 * D], fill=c.get('scarf', (190, 40, 48)))
    if kind in ('capbun', 'capponytail', 'capbob'):   # Bugatti girl v3, Ricks hits' young-woman style: thin hair cap on the top of the head only, small bun/tail
        hc = c.get('hair', (226, 120, 56)); cy = top + DOME[2] * D
        pts = hs.outline(X, cy, D, DOME); hl = lambda x: cy - 0.34 * D + 0.22 * D * min(1.0, abs(x - X) / (0.46 * D)) ** 2   # hairline: high, curved
        up = [(x, y) for x, y in pts if y < hl(x)]; up.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - X))
        if kind == 'capponytail':
            tail = [(X + 0.32 * D, cy - 0.46 * D), (X + 0.58 * D, cy - 0.5 * D), (X + 0.7 * D, cy - 0.28 * D), (X + 0.66 * D, cy + 0.05 * D),
                    (X + 0.56 * D, cy + 0.16 * D), (X + 0.58 * D, cy - 0.08 * D), (X + 0.5 * D, cy - 0.3 * D), (X + 0.36 * D, cy - 0.33 * D)]
            d.polygon(tail, fill=hc); d.line(tail + [tail[0]], fill=K, width=ol, joint='curve')
        if kind == 'capbun':
            r = 0.16 * D; bx, by = X + 0.04 * D, top - 0.02 * D
            d.ellipse([bx - r, by - r * 1.6, bx + r, by + r * 0.4], fill=hc, outline=K, width=ol)
            d.line([(bx - r * 1.3, by - r * 0.9), (bx + r * 1.2, by - r * 0.3)], fill=K, width=max(3, ol) + 4)                            # outline so the stick reads as through the bun
            d.line([(bx - r * 1.3, by - r * 0.9), (bx + r * 1.2, by - r * 0.3)], fill=c.get('accent', (250, 214, 90)), width=max(3, ol))   # hair stick
        xl, xr = up[0][0], up[-1][0]; fr = []
        for k in range(13):
            x = xr + (xl - xr) * k / 12; fr.append((x, hl(x)))
        if kind == 'capbob':                                                   # short side locks to the ear line
            up = [(xl - 0.03 * D, cy + 0.08 * D)] + up + [(xr + 0.03 * D, cy + 0.08 * D), (xr - 0.05 * D, cy + 0.06 * D)]
            fr = fr + [(xl + 0.05 * D, cy + 0.06 * D)]
        poly = up + fr; d.polygon(poly, fill=hc); d.line(poly + [poly[0]], fill=K, width=ol, joint='curve')
        d.arc([X - 0.3 * D, cy - 0.5 * D, X + 0.2 * D, cy - 0.2 * D], 200, 300, fill=dk(hc, 0.78), width=max(2, ol // 2))   # one soft strand line
    if kind in ('ponytail', 'bun', 'shortbob'):   # Bugatti girl v2: young hair. Smooth crown + side-swept fringe; a high ponytail / top bun / chin bob
        hc = c.get('hair', (236, 196, 110)); cy = top + DOME[2] * D
        pts = hs.outline(X, cy, D, DOME); up = [(x, y) for x, y in pts if y < cy - 0.02 * D]
        up.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - X))
        xl, xr = min(p[0] for p in up), max(p[0] for p in up)
        if kind == 'ponytail':                                                         # tail out to the side-back, scrunchie at the root
            tail = [(X + 0.3 * D, cy - 0.5 * D), (X + 0.62 * D, cy - 0.55 * D), (X + 0.76 * D, cy - 0.3 * D), (X + 0.72 * D, cy + 0.12 * D),
                    (X + 0.6 * D, cy + 0.3 * D), (X + 0.62 * D, cy - 0.05 * D), (X + 0.52 * D, cy - 0.34 * D), (X + 0.36 * D, cy - 0.36 * D)]
            d.polygon(tail, fill=hc); d.line(tail + [tail[0]], fill=K, width=ol, joint='curve')
            d.line([(X + 0.66 * D, cy - 0.4 * D), (X + 0.68 * D, cy + 0.05 * D)], fill=dk(hc, 0.78), width=max(2, ol // 2))
        if kind == 'bun':
            r = 0.2 * D; d.ellipse([X - r, top - 0.48 * D, X + r, top - 0.48 * D + 2 * r], fill=hc, outline=K, width=ol)
            d.arc([X - r * 0.6, top - 0.4 * D, X + r * 0.6, top - 0.4 * D + r], 200, 340, fill=dk(hc, 0.75), width=max(2, ol // 2))
        lo = cy + (0.42 * D if kind == 'shortbob' else 0.08 * D)
        hair = ([(xl - 0.05 * D, lo), (xl - 0.02 * D, cy - 0.05 * D)] + up + [(xr + 0.02 * D, cy - 0.05 * D), (xr + 0.05 * D, lo),
                (X + 0.38 * D, lo - 0.04 * D), (X + 0.35 * D, cy - 0.06 * D), (X + 0.28 * D, cy - 0.2 * D),
                (X + 0.02 * D, cy - 0.26 * D), (X - 0.24 * D, cy - 0.14 * D), (X - 0.36 * D, cy - 0.02 * D), (X - 0.38 * D, lo - 0.04 * D)])
        d.polygon(hair, fill=hc); d.line(hair + [hair[0]], fill=K, width=ol, joint='curve')
        if kind == 'ponytail': d.ellipse([X + 0.26 * D, cy - 0.56 * D, X + 0.42 * D, cy - 0.4 * D], fill=c.get('accent', (240, 90, 140)), outline=K, width=max(2, ol // 2))   # scrunchie
        if kind == 'shortbob': d.rounded_rectangle([X - 0.36 * D, cy - 0.22 * D, X - 0.2 * D, cy - 0.16 * D], 4, fill=c.get('accent', (240, 90, 140)), outline=K)      # hair clip
        d.line([(X + 0.16 * D, cy - 0.5 * D), (X + 0.02 * D, cy - 0.26 * D)], fill=dk(hc, 0.75), width=max(2, ol // 2))
    if kind == 'longhair':                    # Bugatti video: billionaire girl. Long hair: smooth crown, side-swept fringe, sides falling past the jaw to the shoulders
        hc = c.get('hair', (236, 196, 110)); cy = top + DOME[2] * D
        pts = hs.outline(X, cy, D, DOME); up = [(x, y) for x, y in pts if y < cy - 0.02 * D]
        up.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - X))
        xl, xr = min(p[0] for p in up), max(p[0] for p in up); lo = cy + 0.78 * D
        hair = ([(xl - 0.1 * D, lo), (xl - 0.06 * D, cy + 0.3 * D)] + up + [(xr + 0.06 * D, cy + 0.3 * D), (xr + 0.1 * D, lo),
                (X + 0.38 * D, lo - 0.06 * D), (X + 0.34 * D, cy + 0.1 * D), (X + 0.3 * D, cy - 0.16 * D),
                (X + 0.05 * D, cy - 0.27 * D), (X - 0.22 * D, cy - 0.1 * D), (X - 0.34 * D, cy + 0.05 * D), (X - 0.36 * D, cy + 0.3 * D), (X - 0.38 * D, lo - 0.06 * D)])
        d.polygon(hair, fill=hc); d.line(hair + [hair[0]], fill=K, width=ol, joint='curve')
        for k in (-1, 1): d.line([(X + k * 0.42 * D, cy + 0.2 * D), (X + k * 0.44 * D, lo - 0.1 * D)], fill=dk(hc, 0.78), width=max(2, ol // 2))   # strands
        d.line([(X + 0.18 * D, cy - 0.5 * D), (X + 0.02 * D, cy - 0.27 * D)], fill=dk(hc, 0.75), width=max(2, ol // 2))                        # side parting
    if kind == 'shako':                       # 1830s shako: short black drum, a little wider at the top, black peak, green cord + green tuft (no badge)
        blk = c.get('hat_col', (26, 28, 28)); grn = c.get('ball', (60, 140, 80)); b0, t0 = top + D * 0.2, top - D * 0.16
        drum = [(X - D * 0.3, b0), (X + D * 0.3, b0), (X + D * 0.34, t0), (X - D * 0.34, t0)]
        d.polygon(drum, fill=blk); d.line(drum + [drum[0]], fill=K, width=ol, joint='curve')
        d.ellipse([X - D * 0.34, t0 - D * 0.07, X + D * 0.34, t0 + D * 0.07], fill=dk(blk, 1.7), outline=K, width=ol)   # flat top
        d.rectangle([X - D * 0.3, b0 - D * 0.07, X + D * 0.3, b0], fill=dk(blk, 0.55))                                  # band at the base
        d.rectangle([X - D * 0.315, t0 + D * 0.08, X + D * 0.315, t0 + D * 0.13], fill=grn)                             # green band near the top (plain)
        d.line([(X - D * 0.22, t0 + D * 0.08), (X - D * 0.2, b0 - D * 0.1)], fill=dk(blk, 2.6), width=max(2, ol // 2))  # shine
        d.chord([X - D * 0.34, b0 - D * 0.1, X + D * 0.34, b0 + D * 0.14], 0, 180, fill=(14, 14, 16), outline=K, width=ol)   # black peak
        tuft = [(X - D * 0.08, t0 - D * 0.02), (X - D * 0.05, t0 - D * 0.2), (X, t0 - D * 0.3), (X + D * 0.05, t0 - D * 0.2), (X + D * 0.08, t0 - D * 0.02)]
        d.polygon(tuft, fill=grn); d.line(tuft, fill=K, width=max(2, ol // 2), joint='curve')                         # green tuft on top
    if kind in ('shako2', 'forage', 'bell'):  # bridge scene hat options (no badge)
        blk = c.get('hat_col', (26, 28, 28)); acc = c.get('ball', (60, 140, 80)); hh = c.get('hat_h', 0.36)
        if kind == 'forage':                                                                                        # round soft cap with a peak
            d.ellipse([X - D * 0.42, top - D * 0.12, X + D * 0.42, top + D * 0.14], fill=blk, outline=K, width=ol)
            d.rectangle([X - D * 0.3, top + D * 0.04, X + D * 0.3, top + D * 0.17], fill=dk(blk, 0.8), outline=K, width=ol)
            d.rectangle([X - D * 0.3, top + D * 0.08, X + D * 0.3, top + D * 0.13], fill=acc)
            d.chord([X - D * 0.32, top + D * 0.08, X + D * 0.32, top + D * 0.3], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
        else:
            b0, t0 = top + D * 0.2, top + D * 0.2 - hh * D; tw = 0.4 if kind == 'bell' else 0.33
            drum = [(X - D * 0.29, b0), (X + D * 0.29, b0), (X + D * tw, t0), (X - D * tw, t0)]
            d.polygon(drum, fill=blk); d.line(drum + [drum[0]], fill=K, width=ol, joint='curve')
            d.ellipse([X - D * tw, t0 - D * 0.06, X + D * tw, t0 + D * 0.06], fill=dk(blk, 1.6), outline=K, width=ol)
            d.rectangle([X - D * (tw - 0.01), t0 + D * 0.06, X + D * (tw - 0.01), t0 + D * 0.11], fill=c.get('band', acc))
            d.rectangle([X - D * 0.29, b0 - D * 0.06, X + D * 0.29, b0], fill=dk(blk, 0.55))
            d.chord([X - D * 0.33, b0 - D * 0.1, X + D * 0.33, b0 + D * 0.14], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
            top_k = c.get('topper', 'tuft')
            if top_k == 'tuft':
                tuft = [(X - D * 0.07, t0 - D * 0.02), (X - D * 0.045, t0 - D * 0.18), (X, t0 - D * 0.28), (X + D * 0.045, t0 - D * 0.18), (X + D * 0.07, t0 - D * 0.02)]
                d.polygon(tuft, fill=acc); d.line(tuft, fill=K, width=max(2, ol // 2), joint='curve')
            if top_k == 'ball': d.ellipse([X - D * 0.08, t0 - D * 0.2, X + D * 0.08, t0 - D * 0.04], fill=acc, outline=K, width=max(2, ol // 2))
            if top_k == 'plume':
                pl = [(X - D * 0.05, t0), (X - D * 0.12, t0 - D * 0.22), (X - D * 0.02, t0 - D * 0.42), (X + D * 0.08, t0 - D * 0.24), (X + D * 0.05, t0)]
                d.polygon(pl, fill=acc); d.line(pl + [pl[0]], fill=K, width=max(2, ol // 2), joint='curve')
    if kind in ('h_shako', 'h_cap', 'h_felt', 'h_helmet', 'h_bell', 'h_round') and not c.get('_inner'):   # drawn small, then widened + pulled down so it sits ON the head (hits' hats hug the head)
        base = d._image; sx, sy, dy = c.get('hat_sx', 1.5), c.get('hat_sy', 1.18), c.get('hat_dy', 0.13)
        Wl, Hl = base.size; lay = Image.new('RGBA', (Wl, Hl), (0, 0, 0, 0))
        hat(ImageDraw.Draw(lay), X, top, D, kind, dict(c, _inner=True, hair_col=None))
        bb = lay.getbbox()
        if bb:
            crop = lay.crop(bb); nw, nh = int(crop.width * sx), int(crop.height * sy)
            crop = crop.resize((nw, nh), Image.LANCZOS)
            ox = int(X - (X - bb[0]) * sx); oy = int(top + D * c.get('hat_bot', 0.3 if kind in ('h_felt', 'h_helmet') else 0.4) - nh)   # hat's lowest edge sits on the brow line, eyes stay clear
            base.alpha_composite(crop, (ox, oy)) if base.mode == 'RGBA' else base.paste(crop, (ox, oy), crop)
        return
    if kind in ('h_shako', 'h_cap', 'h_felt', 'h_helmet', 'h_bell', 'h_round'):   # bridge scene hat options v2: shaded like real material (no badge)
        col = c.get('hat_col', (30, 30, 32)); acc = c.get('ball', (236, 232, 222)); lw2 = max(2, ol // 2)
        def shade(poly_x0, poly_x1, y0, y1, base):                                    # soft light stripe left, dark stripe right
            w_ = poly_x1 - poly_x0
            d.rectangle([poly_x0 + w_ * 0.14, y0, poly_x0 + w_ * 0.26, y1], fill=dk(base, 1.0) if sum(base) > 600 else tuple(min(255, int(v * 1.5 + 18)) for v in base))
            d.rectangle([poly_x1 - w_ * 0.16, y0, poly_x1 - w_ * 0.02, y1], fill=dk(base, 0.7))
        if kind == 'h_shako':                                                                   # short neat shako, white ball, white band
            b0, t0 = top + D * 0.2, top - D * 0.12
            d.polygon([(X - D * 0.28, b0), (X + D * 0.28, b0), (X + D * 0.31, t0), (X - D * 0.31, t0)], fill=col)
            shade(X - D * 0.3, X + D * 0.3, t0 + D * 0.02, b0 - D * 0.02, col)
            d.line([(X - D * 0.28, b0), (X - D * 0.31, t0), (X + D * 0.31, t0), (X + D * 0.28, b0)], fill=K, width=ol, joint='curve')
            d.ellipse([X - D * 0.31, t0 - D * 0.05, X + D * 0.31, t0 + D * 0.05], fill=dk(col, 1.6) if sum(col) < 300 else col, outline=K, width=ol)
            d.rectangle([X - D * 0.3, t0 + D * 0.07, X + D * 0.3, t0 + D * 0.11], fill=acc)
            d.chord([X - D * 0.31, b0 - D * 0.08, X + D * 0.31, b0 + D * 0.13], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
            d.arc([X - D * 0.22, b0 - D * 0.02, X + D * 0.22, b0 + D * 0.09], 30, 150, fill=(90, 90, 100), width=lw2)
            d.ellipse([X - D * 0.085, t0 - D * 0.2, X + D * 0.085, t0 - D * 0.03], fill=acc, outline=K, width=lw2)
            d.ellipse([X - D * 0.05, t0 - D * 0.17, X - D * 0.01, t0 - D * 0.13], fill=(255, 255, 255))
        if kind == 'h_cap':                                                                     # soft round cap, coloured band, glossy peak
            d.ellipse([X - D * 0.44, top - D * 0.1, X + D * 0.44, top + D * 0.15], fill=col, outline=K, width=ol)
            d.ellipse([X - D * 0.3, top - D * 0.08, X + D * 0.05, top + D * 0.02], fill=tuple(min(255, int(v * 1.3 + 14)) for v in col))
            d.rectangle([X - D * 0.31, top + D * 0.05, X + D * 0.31, top + D * 0.17], fill=acc, outline=K, width=lw2)
            d.chord([X - D * 0.33, top + D * 0.09, X + D * 0.33, top + D * 0.3], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
            d.arc([X - D * 0.22, top + D * 0.14, X + D * 0.22, top + D * 0.26], 30, 150, fill=(90, 90, 100), width=lw2)
        if kind == 'h_felt':                                                                    # round felt hat with a wide soft brim and a band
            d.ellipse([X - D * 0.58, top + D * 0.06, X + D * 0.58, top + D * 0.26], fill=dk(col, 0.85), outline=K, width=ol)
            d.chord([X - D * 0.34, top - D * 0.26, X + D * 0.34, top + D * 0.36], 180, 360, fill=col, outline=K, width=ol)
            d.rectangle([X - D * 0.33, top + D * 0.0, X + D * 0.33, top + D * 0.06], fill=acc)
            d.arc([X - D * 0.26, top - D * 0.2, X + D * 0.1, top + D * 0.2], 200, 260, fill=tuple(min(255, int(v * 1.6 + 20)) for v in col), width=max(3, ol))
        if kind == 'h_helmet':                                                                  # plain steel cap with rim (no crest)
            m = (150, 156, 164)
            d.ellipse([X - D * 0.5, top + D * 0.08, X + D * 0.5, top + D * 0.24], fill=dk(m, 0.8), outline=K, width=ol)
            d.chord([X - D * 0.36, top - D * 0.26, X + D * 0.36, top + D * 0.4], 180, 360, fill=m, outline=K, width=ol)
            d.arc([X - D * 0.28, top - D * 0.2, X + D * 0.1, top + D * 0.3], 200, 260, fill=(225, 230, 236), width=max(3, ol))
            for k in range(-3, 4): d.ellipse([X + k * D * 0.1 - D * 0.015, top + D * 0.14, X + k * D * 0.1 + D * 0.015, top + D * 0.17], fill=dk(m, 0.55))
        if kind == 'h_bell':                                                                    # bell-top shako, fluffy white pompom, cord swag at the side
            b0, t0 = top + D * 0.2, top - D * 0.2
            d.polygon([(X - D * 0.27, b0), (X + D * 0.27, b0), (X + D * 0.37, t0), (X - D * 0.37, t0)], fill=col)
            shade(X - D * 0.33, X + D * 0.33, t0 + D * 0.03, b0 - D * 0.02, col)
            d.line([(X - D * 0.27, b0), (X - D * 0.37, t0), (X + D * 0.37, t0), (X + D * 0.27, b0)], fill=K, width=ol, joint='curve')
            d.ellipse([X - D * 0.37, t0 - D * 0.05, X + D * 0.37, t0 + D * 0.05], fill=dk(col, 1.6) if sum(col) < 300 else col, outline=K, width=ol)
            d.arc([X - D * 0.3, t0 + D * 0.1, X + D * 0.3, b0 - D * 0.05], 10, 170, fill=acc, width=max(3, int(D * 0.02)))
            d.chord([X - D * 0.3, b0 - D * 0.08, X + D * 0.3, b0 + D * 0.13], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
            for k in range(7):                                                                  # fluffy pompom = ring of small balls
                a_ = k / 7 * 2 * math.pi; px, py = X + math.cos(a_) * D * 0.06, t0 - D * 0.12 + math.sin(a_) * D * 0.06
                d.ellipse([px - D * 0.05, py - D * 0.05, px + D * 0.05, py + D * 0.05], fill=acc, outline=K, width=lw2)
            d.ellipse([X - D * 0.06, t0 - D * 0.18, X + D * 0.06, t0 - D * 0.06], fill=acc)
        if kind == 'h_round':                                                                   # low round leather cap with peak + white chin strap, no plume
            d.chord([X - D * 0.4, top - D * 0.16, X + D * 0.4, top + D * 0.42], 180, 360, fill=col, outline=K, width=ol)
            d.rectangle([X - D * 0.4, top + D * 0.08, X + D * 0.4, top + D * 0.14], fill=acc, outline=K, width=lw2)
            d.arc([X - D * 0.3, top - D * 0.1, X + D * 0.05, top + D * 0.3], 200, 250, fill=tuple(min(255, int(v * 1.6 + 30)) for v in col), width=max(3, ol))
            d.chord([X - D * 0.34, top + D * 0.06, X + D * 0.34, top + D * 0.3], 0, 180, fill=(14, 14, 16), outline=K, width=ol)
    if kind == 'spiky': spiky_hair(d, X, top, D, c)
    if kind == 'chef':                       # Ricks-style chef toque (library 2026-12-25): band + tall puffy top of 3 lobes
        d.rounded_rectangle([X - D * 0.36, top + D * 0.02, X + D * 0.36, top + D * 0.22], 6, fill=col, outline=K, width=ol)
        for dx in (-0.2, 0.2, 0.0):
            d.ellipse([X + (dx - 0.2) * D, top - D * 0.5 - (0.06 if dx == 0 else 0) * D, X + (dx + 0.2) * D, top - D * 0.08], fill=col, outline=K, width=ol)
        d.rectangle([X - D * 0.33, top - D * 0.12, X + D * 0.33, top + D * 0.04], fill=col)
        for dx in (-0.16, 0.0, 0.16): d.line([(X + dx * D, top - D * 0.1), (X + dx * D, top + D * 0.02)], fill=dk(col, 0.82), width=max(2, ol // 2))
    if kind == 'beanie':
        d.chord([X - D * 0.42, top - D * 0.04, X + D * 0.42, top + D * 0.5], 180, 360, fill=col, outline=K, width=ol)
        d.rounded_rectangle([X - D * 0.43, top + D * 0.14, X + D * 0.43, top + D * 0.25], 8, fill=dk(col, 0.82), outline=K, width=ol)
        d.ellipse([X - D * 0.09, top - D * 0.16, X + D * 0.09, top + D * 0.02], fill=(250, 246, 236), outline=K, width=ol)


RIO_HAIR = ('sidepart', 'quiff', 'curly', 'messy')


def rio_hair(d, X, top, D, c, style):
    """Rio hair options (2026-12-25, user: "Rio hair style need to change"): smooth side part, tall quiff, curly, messy tufts."""
    import math
    ol = max(3, int(D * ck.OUTLINE)); col = c.get('hair_col', (96, 168, 92)); cy = top + DOME[2] * D
    pts = hs.outline(X, cy, D, DOME)
    lim = lambda x: cy - 0.3 * D + 0.2 * D * min(1.0, abs(x - X) / (0.44 * D)) ** 2
    up = [(x, y) for x, y in pts if y < lim(x)]
    up.sort(key=lambda p: -math.atan2(-(p[1] - (cy - 0.1 * D)), p[0] - X))
    n = 40; arc = [up[int(i * (len(up) - 1) / (n - 1))] for i in range(n)]
    C = (X, cy - 0.1 * D); xl, xr = arc[0][0], arc[-1][0]
    def out(i, push):
        x, y = arc[i]; vx, vy = x - C[0], y - C[1]; L = math.hypot(vx, vy) + 1e-6; return (x + vx / L * push, y + vy / L * push)
    dark = dk(col, 0.78)
    if style == 'curly':                                                       # ring of round curls over a filled crown
        crown = [out(i, 0.05 * D) for i in range(n)] + [(x, lim(x) + 0.03 * D) for x in [xr + (xl - xr) * k / 10 for k in range(11)]]
        d.polygon(crown, fill=col)
        r = 0.085 * D
        for i in range(0, n, 3):
            px, py = out(i, 0.05 * D); d.ellipse([px - r, py - r, px + r, py + r], fill=col, outline=K, width=ol)
        for k in range(7):
            x = xr + (xl - xr) * k / 6; y = lim(x) + 0.04 * D; d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=K, width=ol)
        for k in range(5):
            x = X + (-0.24 + 0.12 * k) * D; y = cy - 0.42 * D + 0.04 * D * (k % 2); d.arc([x - r * 0.8, y - r * 0.8, x + r * 0.8, y + r * 0.8], 200, 340, fill=dark, width=max(2, ol // 2))
        return
    if style == 'sidepart':                                                    # smooth crown, fringe swept from a left part down to the right
        crown = [out(i, 0.035 * D) for i in range(n)]
        fr = [(xr + 0.01 * D, lim(xr) + 0.02 * D)]
        for k in range(1, 12):
            t = k / 11; x = xr + (xl - xr) * t; fr.append((x, lim(x) + 0.11 * D * (1 - t) ** 1.4 - 0.02 * D * t))
        poly = crown + fr
    elif style == 'quiff':                                                     # tall swept-up front, short sides
        crown = []
        for i in range(n):
            t = i / (n - 1); bump = 0.2 * D * math.exp(-((t - 0.42) / 0.2) ** 2)
            crown.append(out(i, 0.03 * D + bump))
        fr = [(x, lim(x) + 0.02 * D) for x in [xr + (xl - xr) * k / 10 for k in range(11)]]
        poly = crown + fr
    else:                                                                      # messy: a few big soft tufts, uneven fringe
        crown = []
        for i in range(n):
            t = i / (n - 1); w = math.sin(t * math.pi * 6.5) ** 2
            crown.append(out(i, 0.02 * D + 0.075 * D * w * (0.6 + 0.4 * ((i * 5) % 3) / 2)))
        fr = []
        for k in range(13):
            x = xr + (xl - xr) * k / 12; fr.append((x, lim(x) + (0.07 * D if k % 3 == 1 else 0.01 * D)))
        poly = crown + fr
    d.polygon(poly, fill=col); d.line(poly + [poly[0]], fill=K, width=ol, joint='curve')
    if style == 'sidepart': d.line([(X - 0.2 * D, cy - 0.5 * D), (X - 0.16 * D, cy - 0.34 * D)], fill=dark, width=max(2, ol // 2))
    if style == 'quiff':
        for k in range(3): d.arc([X - 0.32 * D + k * 0.08 * D, cy - 0.7 * D, X + 0.14 * D + k * 0.08 * D, cy - 0.3 * D], 200, 280, fill=dark, width=max(2, ol // 2))
    if style == 'messy':
        for k in range(4): x0 = X + (-0.25 + 0.16 * k) * D; d.line([(x0, cy - 0.5 * D), (x0 + 0.06 * D, cy - 0.38 * D)], fill=dark, width=max(2, ol // 2))


def spiky_hair(d, X, top, D, c, spikes=True):
    """Pass 37: original short spiky hair (cream), sitting on the dome: jagged crown, sideburns, zig-zag fringe."""
    import math
    ol = max(3, int(D * ck.OUTLINE)); col = c.get('hair_col', (238, 222, 182)); cy = top + DOME[2] * D
    pts = hs.outline(X, cy, D, DOME)
    lim = lambda x: cy - 0.33 * D + 0.2 * D * min(1.0, abs(x - X) / (0.44 * D)) ** 2
    up = [(x, y) for x, y in pts if y < lim(x)]
    up.sort(key=lambda p: -math.atan2(-(p[1] - (cy - 0.1 * D)), p[0] - X))
    n = 22; arc = [up[int(i * (len(up) - 1) / (n - 1))] for i in range(n)]
    C = (X, cy - 0.1 * D); poly = []
    for i, (x, y) in enumerate(arc):
        vx, vy = x - C[0], y - C[1]; L = math.hypot(vx, vy) + 1e-6
        push = (0.05 + 0.06 * ((i * 7) % 5) / 4) * D if i % 2 else -0.01 * D       # spikes on every other point
        if not spikes: push = 0.015 * D
        if i in (0, n - 1): push = 0
        poly.append((x + vx / L * push, y + vy / L * push))
    xl, xr = arc[0][0], arc[-1][0]; fr = []                                         # arc runs left -> right, fringe returns right -> left
    for k in range(9):                                                                 # zig-zag fringe, right -> left
        x = xr + (xl - xr) * k / 8; y = lim(x) + (0.07 * D if k % 2 else 0)
        fr.append((x, y))
    poly = poly + fr
    d.polygon(poly, fill=col); d.line(poly + [poly[0]], fill=K, width=ol, joint='curve')
    for k in range(5 if spikes else 0):                                                # a few darker strand lines
        x0 = X + (-0.28 + 0.14 * k) * D
        d.line([(x0, cy - 0.52 * D), (x0 + 0.05 * D, cy - 0.36 * D)], fill=dk(col, 0.8), width=max(2, ol // 2))


def redraw_arms(d, X, D, head_bot, arm_l=(-115, 0.75), arm_r=(-65, 0.75)):
    """Long coats cover the arm roots: draw the stick arms again on top (same maths as character_kit)."""
    st = max(3, int(D * ck.LIMB)); tor_w = D * ck.TOR_W
    for s, arm in ((-1, arm_l), (1, arm_r)):
        ang, ln = arm[0], arm[1]; bend = arm[2] if len(arm) > 2 else ck.ARM_BEND
        x0, y0 = X + s * tor_w * 0.44, head_bot + D * 0.2
        x1, y1 = x0 + math.cos(math.radians(ang)) * ln * D, y0 - math.sin(math.radians(ang)) * ln * D
        nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) + 1e-6; nx, ny = nx / L, ny / L
        if nx * s < 0: nx, ny = -nx, -ny
        ex, ey = (x0 + x1) / 2 + nx * bend * ln * D, (y0 + y1) / 2 + ny * bend * ln * D
        pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * ex + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ey + t * t * y1) for t in [i / 12 for i in range(13)]]
        d.line(pts, fill=K, width=st, joint='curve')
        for q in pts[1:-1]: d.ellipse([q[0] - st / 2, q[1] - st / 2, q[0] + st / 2, q[1] + st / 2], fill=K)
        hr = D * ck.HAND; d.ellipse([x1 - hr, y1 - hr, x1 + hr, y1 + hr], fill=K)


def fabric(lay, D, seed=3):
    """Woven cloth look (hits' clothes carry a fine fabric grain + soft folds, never flat fills)."""
    a = np.asarray(lay).astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    p = max(4.0, D * 0.035)
    weave = 0.05 * np.sin(xx * 2 * np.pi / p) * np.sin(yy * 2 * np.pi / p)
    r = np.random.default_rng(seed); n = cv2.resize(r.random((h // 6 + 2, w // 6 + 2)).astype(np.float32), (w, h)) - 0.5
    fold = cv2.resize(r.random((1, max(2, int(w / (D * 0.12))))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - 0.5
    a *= (1 + weave + 0.08 * n + 0.14 * fold)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def milo(im, X, Fy, D, c, expr='deadpan', **pose):
    d = ImageDraw.Draw(im)
    global LAST
    LAST = ck.character(d, X, Fy, D, spec=dict(ck.LEAD, top=c['main'], top_dark=dk(c['main']), head_shape=DOME), expr=expr, **pose)
    pts, ty0, hip, head_bot = torso_pts(X, Fy, D, pose.get('legs') if isinstance(pose.get('legs'), str) else None)
    W, H = im.size
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    cl = c.get('coat_len')
    if cl:                                                                                  # long coat to the knee, a little flared (hits' period costumes)
        wt = D * ck.TOR_W / 2 * 0.98; wb = wt * c.get('flare', 1.14); ya = ty0 + D * 0.5; yb = hip + cl * D
        sk = [(X - wt, ya), (X + wt, ya)] + [(X + wb * math.cos(math.pi * k / 10), yb + D * 0.04 * math.sin(math.pi * k / 10)) for k in range(11)]
        ImageDraw.Draw(mask).polygon(sk, fill=255); c = dict(c, _yb=yb)
    lay = Image.new('RGB', (W, H), c['main']); detail(ImageDraw.Draw(lay), X, ty0, hip, D, c)
    if c.get('fabric', bool(cl)): lay = fabric(lay, D)
    g = np.linspace(1.06, 0.76, H)[:, None, None] * np.ones((1, W, 1))   # pass 42: a little more contrast on the clothes
    if cl: g = np.ones((H, 1, 1)) * np.clip(1.08 - 0.3 * (np.arange(H)[:, None, None] - ty0) / max(1, yb - ty0), 0.74, 1.08)
    lay = Image.fromarray(np.clip(np.asarray(lay).astype(np.float32) * g, 0, 255).astype(np.uint8))
    im.paste(lay, (0, 0), mask)
    ol = max(3, int(D * ck.OUTLINE))
    if cl:
        cs, _ = cv2.findContours((np.asarray(mask) > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for cc in cs: q = [tuple(map(float, p[0])) for p in cc]; d.line(q + [q[0]], fill=K, width=ol, joint='curve')
        redraw_arms(d, X, D, head_bot, pose.get('arm_l', (-115, 0.75)), pose.get('arm_r', (-65, 0.75)))
    else: d.line(pts + [pts[0]], fill=K, width=ol, joint='curve')
    cy = head_bot - DOME[3] * D; hs.draw_head(d, X, cy, D, DOME, expr=expr)
    hat(d, X, cy - DOME[2] * D, D, c['hat'], c)


FACE_SKIN = (252, 252, 250)
COSTUMES = [  # story role, main, secondary, detail, hat
    dict(name='Builder', main=(240, 120, 30), sec=(120, 130, 140), detail='hivis', hat='hardhat', hat_col=(244, 200, 40), story='construction, bridges, buildings'),
    dict(name='Inventor', main=(70, 150, 80), sec=(236, 190, 70), detail='overalls', hat='goggles', story='inventions, machines, experiments'),
    dict(name='Office worker', main=(150, 110, 200), sec=(240, 200, 60), detail='tie', hat=None, story='jobs, money, companies'),
    dict(name='Detective', main=(196, 160, 104), sec=(110, 74, 50), detail='trench', hat='fedora', hat_col=(120, 84, 60), story='crime, mysteries, heists'),
    dict(name='Farmer', main=(200, 52, 52), sec=(130, 30, 34), detail='plaid', hat='straw', hat_col=(236, 206, 120), story='land, animals, old-days tricks'),
    dict(name='Sailor', main=(40, 70, 140), sec=(245, 245, 240), detail='stripes', hat='sailor', story='sea, ships, travel'),
    dict(name='Explorer', main=(225, 190, 40), sec=(110, 70, 40), detail='explorer', hat='pith', hat_col=(232, 216, 170), story='history, ancient places, deserts'),
    dict(name='Everyday Milo', main=(46, 160, 150), sec=(250, 250, 246), detail='hoodie', hat='beanie', hat_col=(236, 120, 60), story='daily-life facts, brain, body'),
    # pass 29: muted, real-clothes looks (hits' torso colours: median sat 47 %, val 76 %; navy, maroon, khaki, olive)
    dict(name='Traveller', main=(150, 106, 62), sec=(230, 224, 208), tie=(150, 46, 52), trousers=(86, 70, 62), detail='jacket', hat='flatcap', hat_col=(128, 92, 64), hair_col=(96, 168, 92), story='trains, travel, journeys'),
    dict(name='Wanderer', main=(50, 74, 96), sec=(240, 232, 212), sash=(130, 42, 50), trousers=(46, 44, 54), detail='wanderer', hat='spiky', hair_col=(96, 168, 92), story='main look: adventure, any story'),
    dict(name='Captain', main=(14, 44, 82), sec=(244, 244, 240), tie=(24, 24, 32), trousers=(30, 36, 62), detail='pilot', stripes=4, hat='pilotcap', hat_col=(14, 44, 82), hair_col=(96, 168, 92), story='planes, pilots, airports'),
    dict(name='Co-pilot', main=(14, 44, 82), sec=(244, 244, 240), tie=(24, 24, 32), trousers=(30, 36, 62), detail='pilot', stripes=3, hat='pilotcap', hat_col=(14, 44, 82), story='second pilot (extra)'),
    dict(name='Attendant', main=(14, 44, 82), sec=(244, 244, 240), trousers=(30, 36, 62), scarf=(190, 40, 48), detail='attendant', hat='crew', hat_col=(14, 44, 82), hair=(58, 38, 30), story='cabin crew (extra)'),
    dict(name='Rifleman', main=(150, 54, 50), sec=(24, 24, 24), collar=(232, 226, 210), strap=(232, 226, 210), strap2=(232, 226, 210), waist=(232, 226, 210), btn_col=(220, 190, 110), detail='longcoat', coat_len=0.42, hat='h_shako', hat_col=(30, 30, 32), ball=(196, 48, 44), hat_sx=1.75, hat_sy=1.75, hair_col=(96, 168, 92), story='soldiers, marching, old wars (user pick: coat 4 + hat 7)'),
    dict(name='Soldier', main=(150, 54, 50), sec=(24, 24, 24), collar=(232, 226, 210), strap=(232, 226, 210), strap2=(232, 226, 210), waist=(232, 226, 210), btn_col=(220, 190, 110), detail='longcoat', coat_len=0.42, hat='h_shako', hat_col=(30, 30, 32), ball=(196, 48, 44), hat_sx=1.75, hat_sy=1.75, story='marching soldier (extra)'),
    dict(name='Rio', main=(190, 52, 48), sec=(236, 230, 214), trousers=(40, 38, 46), detail='pullover', hat='messy', hair_col=(96, 168, 92), story='MAIN Rio look: messy hair (E) + Ricks-style pullover (red until the user picks a colour)'),
    dict(name='Rio cowboy', main=(200, 58, 52), sec=(236, 230, 214), yoke=(244, 236, 214), trousers=(52, 48, 58), detail='cowboy', hat='cowboyhat', hat_col=(40, 36, 48), band=(214, 172, 70), hair_col=(96, 168, 92), story='Rio western (own design, Ricks techniques only)'),
    dict(name='Everyday', main=(70, 104, 148), sec=(232, 228, 218), trousers=(72, 68, 80), detail='casual', hat=None, hair_col=(96, 168, 92), story='daily-life facts'),
]


def render(out):
    import pandas as pd
    shots = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'per_shot_from_frames.csv')).main_colours.dropna().tolist()
    W, H = 2400, 1520; im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((40, 24), "Milo's wardrobe: same dome head, a new costume for every story", font=f(48), fill=K)
    d.text((40, 86), 'Like the hits: 14/14 leads wear a unique costume; head and body never change', font=f(26), fill=K)
    labs = [oc.lab(c['main']) for c in COSTUMES]
    min_de = min(np.linalg.norm(a - b) for a, b in itertools.combinations(labs, 2))
    for i, c in enumerate(COSTUMES):
        x = 160 + (i % 4) * 580; Fy = 680 + (i // 4) * 680
        d.rounded_rectangle([x - 140, Fy - 540, x + 400, Fy + 50], 24, fill=(226, 232, 238))
        milo(im, x + 20, Fy, 165, c, arm_l=(-120, 0.72), arm_r=(-60, 0.72))
        sc = oc.standout(c['main'], shots)
        d.text((x + 170, Fy - 470), c['name'], font=f(34), fill=(200, 40, 60))
        d.text((x + 170, Fy - 425), f'stand-out {sc:.0f}%', font=f(24), fill=K)
        words, line, y = ('for: ' + c['story']).split(), '', Fy - 380
        for w_ in words:
            if d.textlength(line + w_, font=f(22)) > 215: d.text((x + 170, y), line, font=f(22), fill=K); line, y = '', y + 28
            line += w_ + ' '
        d.text((x + 170, y), line, font=f(22), fill=K)
        d.rounded_rectangle([x + 170, Fy - 200, x + 260, Fy - 140], 10, fill=c['main'], outline=K, width=3)
        d.rounded_rectangle([x + 270, Fy - 200, x + 360, Fy - 140], 10, fill=c['sec'], outline=K, width=3)
    d.text((40, H - 50), f'Smallest colour difference between any two costumes: dE {min_de:.0f} (over 25 = clearly different)', font=f(26), fill=K)
    im.save(os.path.join(out, 'wardrobe.png')); print('min dE', round(min_de, 1))


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else '.')

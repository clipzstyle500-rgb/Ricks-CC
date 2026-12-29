#!/usr/bin/env python3
"""Character kit built from the measured Ricks Clips base body (pass 17).
All sizes are in head widths (D). Draws flat 2D art with a dark purple-brown outline (#231421).

Measured on 8 full-body front views (head-normalised grid, by eye, about ±0.05 D):
  head: circle, white, outline 0.05 D;  eyes 0.29 D apart, ~0.50 down (under hat/hair), 0.16 x 0.12 D
  brows 0.15 D above the eyes, thick (0.04 D);  mouth ~0.72 down, small;  no nose, no ears
  torso: bean, 0.85 D wide (0.6-1.1), 0.95 D tall below the head (0.75-1.1), no neck (head drawn over it)
  limbs: single dark strokes 0.045 D thick; arms ~0.75 D from the torso sides ~0.2 D below the head;
         legs ~0.9 D (0.5-1.0) from the torso bottom, 0.3 D apart; hands = dots 0.11 D; feet = small ovals
  total height ~2.7 heads

    python character_kit.py OUTDIR   -> character_sheet.png
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

K = (35, 20, 33)                    # outline colour measured on the hits (#231421)
HEAD = (247, 247, 244)
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'

# Original lead character for the user's channel: warm/light colours, plain face (lead rule)
LEAD = dict(name='Milo', top=(226, 112, 58), top_dark=(186, 84, 44), hat=(236, 186, 64), hat_dark=(196, 148, 40),
            hair=(92, 58, 40))


def _dk(c, k=0.78): return tuple(int(v * k) for v in c)


def face(d, X, hy, D, expr='deadpan'):
    ol = max(3, int(D * OUTLINE)); r = D / 2
    ey = hy + D * 0.0                                       # eyes on the head's middle line
    ew, eh, sp = D * 0.17, D * 0.14, D * 0.145
    blink = expr.endswith('+blink'); expr = expr.replace('+blink', '')   # 'deadpan+blink' = same face, eyes shut
    for s in (-1, 1):
        ex = X + s * sp
        if blink:                                           # closed lid: one slightly curved line
            d.arc([ex - ew * 0.6, ey - eh * 0.5, ex + ew * 0.6, ey + eh * 0.5], 20, 160, fill=K, width=max(3, int(ol * 0.9)))
        elif expr in ('deadpan', 'smug', 'angry'):            # half-lid oval: lower half dark + flat lid
            d.chord([ex - ew / 2, ey - eh / 2, ex + ew / 2, ey + eh / 2], 0, 180, fill=(30, 26, 30))
            d.line([(ex - ew * 0.6, ey), (ex + ew * 0.6, ey)], fill=K, width=max(3, int(ol * 0.8)))
        elif expr == 'shocked':                             # round white eye, small pupil
            d.ellipse([ex - ew * 0.62, ey - ew * 0.62, ex + ew * 0.62, ey + ew * 0.62], fill=(255, 255, 255), outline=K, width=max(3, ol // 2 + 1))
            d.ellipse([ex - ew * 0.18, ey - ew * 0.18, ex + ew * 0.18, ey + ew * 0.18], fill=K)
        elif expr == 'happy':                               # closed arcs
            d.arc([ex - ew * 0.6, ey - eh * 0.4, ex + ew * 0.6, ey + eh * 1.0], 200, 340, fill=K, width=max(3, int(ol * 0.9)))
        by = ey - D * 0.15; bw = D * 0.15; bt = max(3, int(D * 0.04))
        if expr == 'angry':                                 # V brows
            d.line([(ex - s * bw * 0.55, by - D * 0.03), (ex + s * bw * 0.55, by + D * 0.05)], fill=K, width=bt)
        elif expr == 'smug' and s < 0:                      # one brow up
            d.arc([ex - bw / 2, by - D * 0.09, ex + bw / 2, by + D * 0.03], 200, 340, fill=K, width=bt)
        elif expr == 'shocked':
            d.arc([ex - bw / 2, by - D * 0.1, ex + bw / 2, by + D * 0.02], 200, 340, fill=K, width=bt)
        else:
            d.line([(ex - bw / 2, by + D * 0.01), (ex + bw / 2, by)], fill=K, width=bt)
    my = hy + D * 0.22
    if expr == 'deadpan':
        d.line([(X - D * 0.035, my), (X + D * 0.035, my - D * 0.005)], fill=K, width=max(3, ol // 2 + 1))
    elif expr == 'smug':
        d.arc([X - D * 0.02, my - D * 0.06, X + D * 0.1, my + D * 0.02], 20, 140, fill=K, width=max(3, ol // 2 + 1))
    elif expr == 'shocked':
        d.ellipse([X - D * 0.05, my - D * 0.04, X + D * 0.05, my + D * 0.08], fill=(60, 20, 30), outline=K, width=max(2, ol // 2))
    elif expr == 'happy':
        d.chord([X - D * 0.12, my - D * 0.07, X + D * 0.12, my + D * 0.1], 0, 180, fill=(70, 25, 35), outline=K, width=max(2, ol // 2))
        for s in (-1, 1):
            d.ellipse([X + s * D * 0.27 - D * 0.06, ey + D * 0.06, X + s * D * 0.27 + D * 0.06, ey + D * 0.12], fill=(244, 176, 170))
    elif expr == 'angry':
        d.rounded_rectangle([X - D * 0.09, my - D * 0.03, X + D * 0.09, my + D * 0.04], D * 0.015, fill=(255, 255, 255), outline=K, width=max(2, ol // 2))
        for k in (-1, 0, 1): d.line([(X + k * D * 0.045, my - D * 0.03), (X + k * D * 0.045, my + D * 0.04)], fill=K, width=2)


OUTLINE = 0.05                             # outline width in head widths (pass 33: Ricks ~0.03, set per sprite)
LIMB, HAND, FOOT = 0.045, 0.055, 0.07     # limb width / hand radius / foot half-width in head widths (Milo 3D clip sets thinner)


# pass 38: hits' bodies are slim capsules (torso 0.58-0.97 head wide, median ~0.8), straight sides, no pot belly
TOR_W, TOR_TOP = 0.8, 0.86
LEG = 0.9        # legs in head widths (hits 0.54-1.0); main character sets 0.78
LEG_SCALE = {'sit': 0.5, 'crouch': 0.4}   # hip height vs standing
KNEE_BEND = 0.0  # main character sets ~0.03 (soft relaxed knees)
ARM_BEND = 0.0   # main character sets ~0.14 (hits' arms curve at the elbow, never ruler-straight)


def character(d, X, Fy, D, spec=LEAD, expr='deadpan', arm_l=(-115, 0.75), arm_r=(-65, 0.75), legs=(0.0, 0.0), view='front'):
    """Draw at feet (X, Fy) with head width D (pixels). arm = (angle in degrees, 0 = right, +90 = up; length in D).
    Returns hand positions and head box."""
    ol = max(3, int(D * OUTLINE)); st = max(3, int(D * LIMB)); r = D / 2
    mode = legs if isinstance(legs, str) else None                  # pass 41: 'sit' / 'crouch' (the hits' waiting + working poses)
    if mode: legs = (0.0, 0.0)
    leg_len, tor_h, tor_w = D * LEG * LEG_SCALE.get(mode, 1.0), D * 0.95, D * TOR_W
    hip = Fy - leg_len; head_bot = hip - tor_h; hy = head_bot - r; ty0 = head_bot - D * 0.08
    if mode:                                               # bent legs: hip -> knee -> foot, thick knee joint
        for s in (-1, 1):
            x0, y0 = X + s * D * 0.15, hip - D * 0.2
            if mode == 'sit': kx, ky, fx = X + s * D * 0.3, hip + D * 0.2, X + s * D * 0.27          # front view: thighs foreshortened, shins straight down
            else: kx, ky, fx = X + s * D * 0.46, hip - D * 0.05, X + s * D * 0.3                      # crouch: knees out wide and up
            fy = Fy - D * 0.03
            d.line([(x0, y0), (kx, ky), (fx, fy)], fill=K, width=st, joint='curve')
            d.ellipse([kx - st / 2, ky - st / 2, kx + st / 2, ky + st / 2], fill=K)
            d.ellipse([fx - D * FOOT + s * D * 0.03, Fy - D * FOOT, fx + D * FOOT + s * D * 0.03, Fy + D * 0.01], fill=K)
    for s, sw in (() if mode else ((-1, legs[0]), (1, legs[1]))):            # legs + feet
        lift = 0.0
        if isinstance(sw, (tuple, list)): sw, lift = sw                # (swing, lift): lifted foot = walking step seen from the front
        x0 = X + s * D * 0.15; fx = x0 + sw * D; y0 = hip - D * 0.2; y1 = Fy - D * 0.03 - lift * D
        kb = s * KNEE_BEND + 0.6 * sw + s * lift * 0.9                       # pass 40: hits' legs bend at the knee (relaxed bow; in a stride the knee leads)
        if abs(kb) > 1e-3:
            kx, ky = (x0 + fx) / 2 + kb * D, (y0 + y1) / 2
            pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * kx + t * t * fx, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ky + t * t * y1) for t in [i / 12 for i in range(13)]]
            d.line(pts, fill=K, width=st, joint='curve')
            for q in pts[1:-1]: d.ellipse([q[0] - st / 2, q[1] - st / 2, q[0] + st / 2, q[1] + st / 2], fill=K)
        else:
            d.line([(x0, y0), (fx, y1)], fill=K, width=st)
        d.ellipse([fx - D * FOOT + s * D * 0.03, y1 + D * 0.03 - D * FOOT, fx + D * FOOT + s * D * 0.03, y1 + D * 0.04], fill=K)
    hands = []
    for s, arm in ((-1, arm_l), (1, arm_r)):               # stick arms with dot hands; pass 39: soft elbow bend like the hits
        ang, ln = arm[0], arm[1]; bend = arm[2] if len(arm) > 2 else ARM_BEND
        x0, y0 = X + s * tor_w * 0.44, head_bot + D * 0.2
        x1, y1 = x0 + math.cos(math.radians(ang)) * ln * D, y0 - math.sin(math.radians(ang)) * ln * D
        if bend:
            nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) + 1e-6; nx, ny = nx / L, ny / L
            if nx * s < 0: nx, ny = -nx, -ny                 # elbow points away from the body
            ex, ey = (x0 + x1) / 2 + nx * bend * ln * D, (y0 + y1) / 2 + ny * bend * ln * D
            pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * ex + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ey + t * t * y1) for t in [i / 12 for i in range(13)]]
            d.line(pts, fill=K, width=st, joint='curve')
            for q in pts[1:-1]: d.ellipse([q[0] - st / 2, q[1] - st / 2, q[0] + st / 2, q[1] + st / 2], fill=K)
        else:
            d.line([(x0, y0), (x1, y1)], fill=K, width=st)
        hr = D * HAND; d.ellipse([x1 - hr, y1 - hr, x1 + hr, y1 + hr], fill=K); hands.append((x1, y1))
    # bean torso: smooth outline, narrower at the shoulders, widest low down, round bottom
    w0, w1 = tor_w * TOR_TOP, tor_w
    pts = []
    for i in range(41):                                    # right side, top -> bottom
        t = i / 40; y = ty0 + t * tor_h
        hw = (w0 + (w1 - w0) * math.sin(min(t / 0.62, 1) * math.pi / 2)) / 2
        if t > 0.72: hw *= math.sqrt(max(0, 1 - ((t - 0.72) / 0.28) ** 2)) * 0.55 + 0.45 * math.cos((t - 0.72) / 0.28 * math.pi / 2) ** 0.5
        pts.append((X + hw, y))
    pts += [(2 * X - x, y) for x, y in reversed(pts)]
    d.polygon(pts, fill=spec['top']); d.line(pts + [pts[0]], fill=K, width=ol, joint='curve')
    d.line([(X - w0 / 2, ty0), (X + w0 / 2, ty0)], fill=K, width=ol)
    if view == 'front':                                     # hoodie details: pocket + strings
        d.rounded_rectangle([X - tor_w * 0.3, hip - D * 0.36, X + tor_w * 0.3, hip - D * 0.12], D * 0.04, fill=spec['top_dark'], outline=K, width=max(2, ol // 2))
        for s in (-1, 1): d.line([(X + s * D * 0.07, head_bot + D * 0.02), (X + s * D * 0.08, head_bot + D * 0.22)], fill=(250, 240, 230), width=max(2, ol // 2))
    if view == 'back':                                      # hood on the back
        d.chord([X - D * 0.3, head_bot - D * 0.05, X + D * 0.3, head_bot + D * 0.3], 0, 180, fill=spec['top_dark'], outline=K, width=max(2, ol // 2))
    # head (drawn over the torso: no neck)
    if spec.get('head_shape'):                              # custom head outline (head_shapes.py); its bottom sits on the torso
        import head_shapes
        p = spec['head_shape']; cy = head_bot - p[3] * D
        if view == 'front': head_shapes.draw_head(d, X, cy, D, p, expr=expr)
        else: head_shapes.draw_head(d, X, cy, D, p, face=False)
        return dict(hands=hands, head=(X, cy, D))
    if spec.get('head_style') and view == 'front':
        import head_styles
        head_styles.head(d, X, hy, D, spec, expr)
        return dict(hands=hands, head=(X, hy, D))
    if spec.get('hair') and view != 'back':
        for s in (-1, 1):                                   # side tufts under the hat
            d.ellipse([X + s * r * 0.82 - D * 0.1, hy - D * 0.12, X + s * r * 0.82 + D * 0.1, hy + D * 0.08], fill=spec['hair'], outline=K, width=ol)
    d.ellipse([X - r, hy - r, X + r, hy + r], fill=HEAD, outline=K, width=ol)
    if view == 'back' and spec.get('hair'):
        d.chord([X - r, hy - r, X + r, hy + r * 0.7], 180, 360, fill=spec['hair'], outline=K, width=ol)
    if view == 'front': face(d, X, hy, D, expr)
    # bucket hat: crown + wide soft brim (the silhouette mark)
    d.chord([X - r * 0.9, hy - r * 1.22, X + r * 0.9, hy - r * 0.05], 180, 360, fill=spec['hat'], outline=K, width=ol)
    d.polygon([(X - r * 1.2, hy - r * 0.42), (X + r * 1.2, hy - r * 0.42), (X + r * 0.92, hy - r * 0.62), (X - r * 0.92, hy - r * 0.62)], fill=spec['hat_dark'], outline=K)
    d.line([(X - r * 1.2, hy - r * 0.42), (X + r * 1.2, hy - r * 0.42)], fill=K, width=ol)
    d.line([(X - r * 0.88, hy - r * 0.66), (X + r * 0.88, hy - r * 0.66)], fill=_dk(spec['hat'], 0.6), width=max(2, ol // 2))
    return dict(hands=hands, head=(X, hy, D))


def sheet(out):
    S = 2; Wd, Ht = 2400 * S // 2, 1500 * S // 2
    im = Image.new('RGB', (Wd, Ht), (236, 233, 226)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((40, 24), 'Milo - lead character sheet (Ricks Clips base body, measured)', font=f(46), fill=K)
    D = 210
    # 1. front with measurements
    X, Fy = 300, 1180; c = character(d, X, Fy, D)
    hy = c['head'][1]; hip = Fy - D * 0.9; hb = hip - D * 0.95
    for y, lab in ((hy - D / 2, 'head top'), (hb, '1.0 D head'), (hip, '+0.95 D torso'), (Fy, '+0.9 D legs')):
        d.line([(X + 190, y), (X + 230, y)], fill=(200, 40, 60), width=3); d.text((X + 238, y - 14), lab, font=f(24), fill=(200, 40, 60))
    d.line([(X - D * 0.425, hb - 30 + D * 0.95 * 0.62), (X + D * 0.425, hb - 30 + D * 0.95 * 0.62)], fill=(200, 40, 60), width=3)
    d.text((40, hb + D * 0.4), 'torso\n0.85 D', font=f(22), fill=(200, 40, 60))
    d.text((X + 238, Fy + 22), 'total ~2.85 heads', font=f(24), fill=(200, 40, 60)); d.text((60, 1230), 'FRONT + PROPORTIONS', font=f(30), fill=K)
    # 2. back view
    character(d, 960, 1180, D, view='back'); d.text((900, 1230), 'BACK', font=f(30), fill=K)
    # 3. poses
    character(d, 1290, 1180, D, expr='smug', arm_l=(-120, 0.7), arm_r=(35, 0.8)); d.text((1230, 1230), 'POINT', font=f(30), fill=K)
    character(d, 1700, 1180, D, expr='shocked', arm_l=(120, 0.8), arm_r=(60, 0.8), legs=(-0.08, 0.08)); d.text((1620, 1230), 'ARMS UP', font=f(30), fill=K)
    character(d, 2100, 1180, D, expr='happy', arm_l=(-160, 0.6), arm_r=(-20, 0.6)); d.text((2030, 1230), 'SHRUG', font=f(30), fill=K)
    # 4. expressions (heads only)
    for i, e in enumerate(('deadpan', 'smug', 'shocked', 'happy', 'angry')):
        x = 1300 + i * 210; y = 220
        d.ellipse([x - 90, y - 90, x + 90, y + 90], fill=HEAD, outline=K, width=9); face(d, x, y, 180, e)
        d.text((x - 60, y + 100), e, font=f(26), fill=K)
    d.text((1210, 90), 'EXPRESSIONS (eyes/brows/mouth only; deadpan 47% of shots)', font=f(24), fill=K)
    # 5. palette + rules
    for i, (n, c_) in enumerate((('hoodie', LEAD['top']), ('pocket', LEAD['top_dark']), ('hat', LEAD['hat']), ('hair', LEAD['hair']), ('head', HEAD), ('outline', K))):
        d.rounded_rectangle([60 + i * 150, 110, 180 + i * 150, 190], 12, fill=c_, outline=K, width=3); d.text((60 + i * 150, 196), n, font=f(22), fill=K)
    rules = ['Head: white circle, outline 5% of head width, colour #231421 (not black)',
             'Eyes 0.29 head apart on the middle line; brows 0.15 above; no nose',
             'Bean torso 0.85 x 0.95 head; head sits on it (no neck)',
             'Stick limbs 0.045 head thick, dot hands; legs 0.9 head, 0.3 apart',
             'Identity = hat + one colour: mustard bucket hat + orange hoodie',
             'Lead rule: warm, light colours, no facial hair']
    for i, t in enumerate(rules): d.text((60, 260 + i * 36), '- ' + t, font=f(24), fill=K)
    im.save(out)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True); sheet(os.path.join(out, 'character_sheet.png')); print('ok')

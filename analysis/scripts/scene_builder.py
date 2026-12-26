#!/usr/bin/env python3
"""Build example scenes in the Ricks Clips render style with code only (numpy + PIL, free).

Recipe from pass 16:
  A. a lit "3D" set: every surface gets smooth light gradients, light pools and cast shadows, with ink-line texture
  B. a flat 2D character on top: flat fills, a thick outline (~5% of head width), head brighter than the background
  C. a finish: bloom, vignette, warm highlights / cool shadows, slightly lifted blacks, a tiny bit of grain
  + a caption in the 67-74% band, white text with a black outline

    python scene_builder.py OUTDIR
"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
rng = np.random.default_rng(7)


def C(*c): return np.array(c, np.float32)


def poly_mask(pts):
    m = Image.new('L', (W * 2, H * 2), 0)
    ImageDraw.Draw(m).polygon([(2 * x, 2 * y) for x, y in pts], fill=255)
    return np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255


def ellipse_mask(cx, cy, rx, ry):
    return np.clip(1 - (np.sqrt(((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2) - 1) * min(rx, ry), 0, 1)


def paint(img, m, col):
    """col: rgb or HxWx3 array. Blends col into img through mask m."""
    img[:] = img * (1 - m[..., None]) + col * m[..., None]


def shade(base, *fields):
    b = np.ones((H, W), np.float32)
    for f in fields: b = b + f
    return base[None, None, :] * b[..., None]


def vgrad(y0, y1, a, b):           # brightness change from a (at y0) to b (at y1)
    t = np.clip((YY - y0) / (y1 - y0), 0, 1); return a + (b - a) * t


def hgrad(x0, x1, a, b):
    t = np.clip((XX - x0) / (x1 - x0), 0, 1); return a + (b - a) * t


def pool(cx, cy, rx, ry, k):       # soft light pool
    return k * np.exp(-(((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2))


def ink_lines(img, m, n, length, angle_deg, jitter, dark=0.55, width=3, seed=0):
    """Hand-drawn ink strokes baked into a surface's texture."""
    r = np.random.default_rng(seed)
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L)
    ys, xs = np.nonzero(m > 0.5)
    if len(xs) == 0: return
    for i in r.integers(0, len(xs), n):
        x, y = xs[i], ys[i]; a = math.radians(angle_deg + r.uniform(-jitter, jitter)); l = length * r.uniform(0.5, 1.2)
        pts = [(x, y)]
        for s in range(3):
            x += math.cos(a) * l / 3 + r.uniform(-3, 3); y += math.sin(a) * l / 3 + r.uniform(-3, 3); pts.append((x, y))
        d.line(pts, fill=255, width=width)
    lm = cv2.GaussianBlur(np.asarray(L, np.float32) / 255, (3, 3), 0) * m
    img *= (1 - (1 - dark) * lm)[..., None]


def cast_shadow(img, pts, strength=0.45, blur=31):
    m = cv2.GaussianBlur(poly_mask(pts), (blur, blur), 0)
    img *= (1 - strength * m)[..., None]


def box(img, x0, y0, x1, y1, dx, dy, col, light='left', top=True, lines=0, line_angle=0, seed=0, haze=None):
    """A lit 3D box: front face, side face (offset dx,dy) and top face, each with its own shading."""
    sgn = 1 if dx > 0 else -1
    front = poly_mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    sx = x1 if dx > 0 else x0
    side = poly_mask([(sx, y0), (sx + dx, y0 - dy), (sx + dx, y1 - dy), (sx, y1)])
    topm = poly_mask([(x0, y0), (x1, y0), (x1 + dx, y0 - dy), (x0 + dx, y0 - dy)])
    lit_front = 0.08 if light == 'left' else -0.05
    f = shade(col, vgrad(y0, y1, 0.12, -0.22), hgrad(x0, x1, lit_front, -lit_front))
    s = shade(col, vgrad(y0, y1, -0.25, -0.45) if (light == 'left') == (dx > 0) else vgrad(y0, y1, 0.0, -0.2))
    t = shade(col, vgrad(y0 - dy, y0, 0.3, 0.15))
    for m, c in ((side, s), (front, f)) + (((topm, t),) if top else ()):
        if haze is not None: c = c * (1 - haze) + haze_col[None, None] * haze
        paint(img, m, c)
    if lines:
        ink_lines(img, front, lines, 45, line_angle, 8, seed=seed)
        ink_lines(img, side, lines // 3, 35, line_angle, 8, seed=seed + 1)
    return front


def cylinder(img, x0, x1, y0, y1, col, light_from=-1, lines=0, seed=0):
    m = poly_mask([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    u = np.clip((XX - x0) / (x1 - x0) * 2 - 1, -1, 1)            # -1..1 across the width
    lam = np.clip(np.sqrt(1 - u ** 2) * 0.7 + light_from * -u * 0.45, 0, None)
    paint(img, m, shade(col, lam - 0.75, vgrad(y0, y1, 0.05, -0.15)))
    if lines: ink_lines(img, m, lines, 60, 90, 6, seed=seed)
    return m


def sphere(img, cx, cy, r, col, lx=-0.5, ly=-0.6, k=0.55):
    m = ellipse_mask(cx, cy, r, r)
    nx, ny = (XX - cx) / r, (YY - cy) / r
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    lam = np.clip(nx * lx + ny * ly + nz * 0.6, 0, None)
    paint(img, m, shade(col, k * lam - 0.35))
    return m


def sky(img, top, bottom, horizon):
    t = np.clip(YY / horizon, 0, 1)[..., None]
    img[:] = top * (1 - t) + bottom * t


# ---------------- B. flat 2D character (drawn at 2x, outlined) ----------------
def character(img, cx, feet, head_d, outfit, cap, skin=(250, 220, 190), arms=(200, 160), hold=None, hair=None, dress=False):
    S = 2; ol = max(4, int(head_d * 0.055 * S))         # outline ~5.5% of head width
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hd = head_d * S; X = cx * S; Fy = feet * S
    body_h = hd * 1.25; body_w = hd * 0.95
    by1 = Fy - hd * 0.45; by0 = by1 - body_h
    hy = by0 - hd * 0.42                                # head centre
    K = (25, 20, 20)

    def limb(x0, y0, ang, ln, col, w):
        x1, y1 = x0 + math.cos(math.radians(ang)) * ln, y0 - math.sin(math.radians(ang)) * ln
        d.line([(x0, y0), (x1, y1)], fill=K, width=int(w + 2 * ol)); d.line([(x0, y0), (x1, y1)], fill=col, width=int(w))
        for (px, py, rr, cc) in ((x1, y1, w * 0.62, skin),):
            d.ellipse([px - rr - ol, py - rr - ol, px + rr + ol, py + rr + ol], fill=K); d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=cc)
        return x1, y1
    for lx in (-0.22, 0.22):                              # legs
        d.rounded_rectangle([X + lx * hd - hd * 0.14 - ol, by1 - hd * 0.1, X + lx * hd + hd * 0.14 + ol, Fy + ol], hd * 0.08, fill=K)
        d.rounded_rectangle([X + lx * hd - hd * 0.14, by1 - hd * 0.1, X + lx * hd + hd * 0.14, Fy - hd * 0.1], hd * 0.06, fill=outfit)
        d.ellipse([X + lx * hd - hd * 0.2, Fy - hd * 0.16, X + lx * hd + hd * 0.2, Fy + hd * 0.04], fill=(60, 40, 35), outline=K, width=ol)
    hands = [limb(X + s * body_w * 0.42, by0 + hd * 0.25, a, hd * 0.85, outfit, hd * 0.2) for s, a in ((-1, arms[0]), (1, arms[1]))]
    if dress:
        d.polygon([(X - body_w * 0.4, by0), (X + body_w * 0.4, by0), (X + body_w * 0.75, by1 + hd * 0.1), (X - body_w * 0.75, by1 + hd * 0.1)], fill=outfit, outline=K, width=ol)
    else:
        d.rounded_rectangle([X - body_w / 2, by0, X + body_w / 2, by1], hd * 0.25, fill=outfit, outline=K, width=ol)
        d.rectangle([X - body_w * 0.3, by0 + hd * 0.25, X + body_w * 0.3, by0 + hd * 0.6], fill=tuple(int(c * 0.85) for c in outfit), outline=K, width=max(2, ol // 2))
    r = hd / 2
    if hair: d.ellipse([X - r * 1.12, hy - r * 1.08, X + r * 1.12, hy + r * 0.9], fill=hair, outline=K, width=ol)
    d.ellipse([X - r, hy - r, X + r, hy + r], fill=skin, outline=K, width=ol)
    for ex in (-0.33, 0.33):                              # deadpan eyes: white + small pupil
        d.ellipse([X + ex * hd - hd * 0.1, hy - hd * 0.12, X + ex * hd + hd * 0.1, hy + hd * 0.08], fill=(255, 255, 255), outline=K, width=max(2, ol // 2))
        d.ellipse([X + ex * hd - hd * 0.04, hy - hd * 0.05, X + ex * hd + hd * 0.04, hy + hd * 0.03], fill=K)
    d.line([(X - hd * 0.12, hy + hd * 0.24), (X + hd * 0.12, hy + hd * 0.24)], fill=K, width=max(3, ol // 2))
    if cap:
        d.chord([X - r * 1.02, hy - r * 1.05, X + r * 1.02, hy + r * 0.6], 180, 360, fill=cap, outline=K, width=ol)
        d.rounded_rectangle([X - r * 0.2, hy - r * 0.35, X + r * 1.35, hy - r * 0.15], 8, fill=cap, outline=K, width=ol)
    if hold == 'lantern':
        hx, hy2 = hands[1]
        d.line([(hx, hy2), (hx, hy2 + hd * 0.25)], fill=K, width=ol)
        d.rounded_rectangle([hx - hd * 0.16, hy2 + hd * 0.25, hx + hd * 0.16, hy2 + hd * 0.65], 10, fill=(255, 225, 120), outline=K, width=ol)
    small = lay.resize((W, H), Image.LANCZOS)
    a = np.asarray(small, np.float32) / 255
    paint(img, a[..., 3], a[..., :3])
    return dict(head=(cx, hy / S, head_d), hands=[(x / S, y / S) for x, y in hands])


# ---------------- B2. the measured base body of the hits (pass 7 face geometry, character_deep_dive) ----------------
def roundhead(img, cx, feet, head_d, jacket, hat, arm_l=(150, 1.0), arm_r=(-60, 0.8), leg_spread=0.18, mouth='flat'):
    """Big round white head, half-lid oval eyes (0.315 apart, 42% down), short brows, no nose,
    small torso (~0.45 head wide), thin black stick limbs, outline ~5% of head width.
    arm = (angle in degrees, length in head widths). Returns head box and hand positions."""
    S = 2; hd = head_d * S; ol = max(4, int(hd * 0.05)); K = (22, 20, 22)
    lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    X, Fy = cx * S, feet * S
    leg_len, tor_h, tor_w = hd * 0.78, hd * 0.8, hd * 0.46
    hip = Fy - leg_len; ty0 = hip - tor_h
    r = hd / 2; hy = ty0 - r * 0.72                           # head overlaps the top of the torso (no neck)
    stick = max(3, int(hd * 0.045))
    for sx in (-1, 1):                                        # stick legs + small dark shoes
        fx = X + sx * hd * leg_spread
        d.line([(X + sx * tor_w * 0.22, hip - 4), (fx, Fy - hd * 0.04)], fill=K, width=stick)
        d.ellipse([fx - hd * 0.09 + (sx > 0) * hd * 0.03, Fy - hd * 0.08, fx + hd * 0.09 + (sx > 0) * hd * 0.03, Fy + hd * 0.02], fill=K)
    hands = []
    for sx, (ang, ln) in ((-1, arm_l), (1, arm_r)):           # stick arms with a small round hand
        x0, y0 = X + sx * tor_w * 0.42, ty0 + tor_h * 0.2
        x1, y1 = x0 + math.cos(math.radians(ang)) * ln * hd * 0.75, y0 - math.sin(math.radians(ang)) * ln * hd * 0.75
        d.line([(x0, y0), (x1, y1)], fill=K, width=stick)
        rr = hd * 0.045; d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=K); hands.append((x1 / S, y1 / S))
    d.rounded_rectangle([X - tor_w / 2, ty0, X + tor_w / 2, hip + hd * 0.04], hd * 0.12, fill=jacket, outline=K, width=ol)
    d.line([(X, ty0 + hd * 0.1), (X, hip)], fill=tuple(int(c * 0.7) for c in jacket), width=max(2, ol // 2))   # zip
    d.polygon([(X - tor_w * 0.32, ty0 + 2), (X, ty0 + hd * 0.16), (X + tor_w * 0.32, ty0 + 2)], fill=tuple(int(c * 0.82) for c in jacket), outline=K)
    d.ellipse([X - r, hy - r, X + r, hy + r], fill=(246, 246, 242), outline=K, width=ol)
    ey = hy - r + 0.42 * hd; ew, eh = 0.17 * hd, 0.17 * hd
    for sx in (-1, 1):
        ex = X + sx * 0.1575 * hd
        d.chord([ex - ew / 2, ey - eh / 2, ex + ew / 2, ey + eh / 2], 0, 180, fill=(38, 34, 36))      # lower half = half-lid eye
        d.line([(ex - ew * 0.62, ey), (ex + ew * 0.62, ey)], fill=K, width=max(3, int(ol * 0.8)))    # flat lid line
        by = ey - 0.115 * hd
        d.arc([ex - ew * 0.65, by - hd * 0.04, ex + ew * 0.65, by + hd * 0.06], 200, 340, fill=K, width=max(3, int(ol * 1.1)))  # brow
    if mouth == 'flat':
        d.line([(X - hd * 0.05, hy + r * 0.45), (X + hd * 0.06, hy + r * 0.42)], fill=K, width=max(3, ol // 2))
    if hat:                                                   # knit beanie with a folded band
        d.chord([X - r * 0.98, hy - r * 1.12, X + r * 0.98, hy - r * 0.05], 180, 360, fill=hat, outline=K, width=ol)
        d.rounded_rectangle([X - r * 0.97, hy - r * 0.78, X + r * 0.97, hy - r * 0.56], hd * 0.05, fill=tuple(int(c * 0.8) for c in hat), outline=K, width=ol)
        for k in range(-4, 5):
            d.line([(X + k * r * 0.2, hy - r * 0.76), (X + k * r * 0.2, hy - r * 0.58)], fill=tuple(int(c * 0.6) for c in hat), width=max(2, ol // 3))
    a = np.asarray(lay.resize((W, H), Image.LANCZOS), np.float32) / 255
    paint(img, a[..., 3], a[..., :3])
    return dict(head=(cx, hy / S, head_d), hands=hands)


def scene_clock_roundhead():
    """Same clock-tower scene, with the measured base body of the hits."""
    global haze_col
    img = np.zeros((H, W, 3), np.float32); haze_col = C(1.0, 0.78, 0.5)
    sky(img, C(0.85, 0.45, 0.28), C(1.0, 0.84, 0.64), 1200)
    paint(img, ellipse_mask(190, 1080, 95, 95), C(1.6, 1.4, 1.0))
    for x0, w, h in [(0, 200, 330), (170, 160, 260), (820, 260, 380), (960, 140, 250)]:
        box(img, x0, 1350 - h, x0 + w, 1400, 30, 15, C(0.55, 0.3, 0.25), haze=0.55, top=False)
    ground = poly_mask([(0, 1400), (W, 1400), (W, H), (0, H)])
    paint(img, ground, shade(C(0.62, 0.38, 0.28), vgrad(1400, H, 0.2, -0.35), pool(330, 1450, 500, 120, 0.25)))
    ink_lines(img, ground, 260, 50, 0, 15, dark=0.6, seed=3)
    cast_shadow(img, [(400, 1400), (790, 1400), (1080, 1700), (1080, 1900), (700, 1900)], 0.4)
    box(img, 330, 330, 760, 1430, 110, 45, C(0.72, 0.4, 0.3), light='left', lines=140, seed=5)
    paint(img, poly_mask([(320, 335), (545, 120), (770, 335)]), shade(C(0.35, 0.22, 0.3), hgrad(320, 770, 0.25, -0.3)))
    paint(img, poly_mask([(545, 120), (870, 290), (770, 335)]), shade(C(0.35, 0.22, 0.3), -0.45 * np.ones((H, W), np.float32)))
    sphere(img, 545, 560, 175, C(0.4, 0.26, 0.22), k=0.3)
    sphere(img, 545, 560, 150, C(1.0, 0.93, 0.78), lx=-0.6, ly=-0.4, k=0.45)
    for a in range(0, 360, 30):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv2.line(img, (int(545 + ca * 120), int(560 + sa * 120)), (int(545 + ca * 140), int(560 + sa * 140)), (0.15, 0.1, 0.1), 7, cv2.LINE_AA)
    pose = dict(jacket=(214, 160, 52), hat=(52, 70, 120), arm_l=(158, 1.05), arm_r=(-70, 0.75))
    hx, hy = roundhead(np.zeros_like(img), 720, 1000, 230, **pose)['hands'][0]
    a = math.atan2(hy - 560, hx - 545); tip = (int(545 + math.cos(a) * 140), int(560 + math.sin(a) * 140))
    cv2.line(img, (545, 560), (480, 470), (0.12, 0.08, 0.08), 16, cv2.LINE_AA)
    cv2.line(img, (545, 560), tip, (0.12, 0.08, 0.08), 11, cv2.LINE_AA)
    paint(img, ellipse_mask(545, 560, 16, 16), C(0.12, 0.08, 0.08))
    box(img, 300, 1000, 820, 1045, 110, 45, C(0.62, 0.45, 0.38), lines=10, seed=9)
    roundhead(img, 720, 1000, 230, **pose)
    return caption(finish(img, warm=0.015), "He moved it back"), 'clock_roundhead'


# ---------------- C. finish ----------------
def finish(img, bloom=0.55, vig=0.32, warm=0.05, cool=0.05, grain=0.9):
    x = np.clip(img, 0, 1.6)
    hi = np.clip(x.max(axis=2, keepdims=True) - 0.82, 0, None) * x
    x = x + bloom * cv2.GaussianBlur(hi, (0, 0), 28) + 0.5 * bloom * cv2.GaussianBlur(hi, (0, 0), 7)
    Y = (0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2])[..., None]
    x = x + warm * np.clip((Y - 0.55) / 0.45, 0, 1) * C(1, 0.45, -0.6) + cool * np.clip((0.35 - Y) / 0.35, 0, 1) * C(-0.5, 0.05, 1)
    r = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2)
    x = x * (1 - vig * np.clip((r - 0.45) / 0.95, 0, 1) ** 1.4)[..., None]
    x = 0.025 + 0.96 * x                                  # lifted blacks
    x = np.clip(x * 255 + rng.normal(0, grain, x.shape), 0, 255)
    return x.astype(np.uint8)


CAPTIONS = '--captions' in sys.argv          # off by default: add captions only when asked


def caption(rgb, text, size=96):
    im = Image.fromarray(rgb)
    if not CAPTIONS: return im
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, H * 0.705 - size / 2), text, font=f, fill=(255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0))
    return im


# ---------------- scenes (original premises) ----------------
def scene_clock():
    """Dusk. A man pushes the minute hand of the town clock to stop the hour from arriving."""
    global haze_col
    img = np.zeros((H, W, 3), np.float32); haze_col = C(1.0, 0.78, 0.5)
    sky(img, C(0.85, 0.45, 0.28), C(1.0, 0.84, 0.64), 1200)
    paint(img, ellipse_mask(190, 1080, 95, 95), C(1.6, 1.4, 1.0))                 # low sun (bloom source)
    for i, (x0, w, h) in enumerate([(0, 200, 330), (170, 160, 260), (820, 260, 380), (960, 140, 250)]):
        box(img, x0, 1350 - h, x0 + w, 1400, 30, 15, C(0.55, 0.3, 0.25), haze=0.55, top=False)
    ground = poly_mask([(0, 1400), (W, 1400), (W, H), (0, H)])
    paint(img, ground, shade(C(0.62, 0.38, 0.28), vgrad(1400, H, 0.2, -0.35), pool(330, 1450, 500, 120, 0.25)))
    ink_lines(img, ground, 260, 50, 0, 15, dark=0.6, seed=3)
    cast_shadow(img, [(400, 1400), (790, 1400), (1080, 1700), (1080, 1900), (700, 1900)], 0.4)
    tower = box(img, 330, 330, 760, 1430, 110, 45, C(0.72, 0.4, 0.3), light='left', lines=140, line_angle=0, seed=5)
    paint(img, poly_mask([(320, 335), (545, 120), (770, 335)]), shade(C(0.35, 0.22, 0.3), hgrad(320, 770, 0.25, -0.3)))
    paint(img, poly_mask([(545, 120), (870, 290), (770, 335)]), shade(C(0.35, 0.22, 0.3), C(-0.45)[0] * np.ones((H, W), np.float32)))
    sphere(img, 545, 600, 175, C(0.4, 0.26, 0.22), k=0.3)                            # clock rim
    face = sphere(img, 545, 600, 150, C(1.0, 0.93, 0.78), lx=-0.6, ly=-0.4, k=0.45)
    for a in range(0, 360, 30):
        r0, r1 = 120, 140; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cv2.line(img, (int(545 + ca * r0), int(600 + sa * r0)), (int(545 + ca * r1), int(600 + sa * r1)), (0.15, 0.1, 0.1), 7, cv2.LINE_AA)
    cv2.line(img, (545, 600), (470, 520), (0.12, 0.08, 0.08), 16, cv2.LINE_AA)        # hour hand
    pose = dict(outfit=(60, 95, 190), cap=(200, 40, 40), arms=(150, 128))
    hx, hy = character(np.zeros_like(img), 700, 1000, 180, **pose)['hands'][0]      # where his hand will be
    a = math.atan2(hy - 600, hx - 545); tip = (int(545 + math.cos(a) * 140), int(600 + math.sin(a) * 140))
    cv2.line(img, (545, 600), tip, (0.12, 0.08, 0.08), 11, cv2.LINE_AA)               # minute hand, pushed by his hand
    paint(img, ellipse_mask(545, 600, 16, 16), C(0.12, 0.08, 0.08))
    box(img, 300, 1000, 790, 1045, 110, 45, C(0.62, 0.45, 0.38), lines=10, seed=9)   # ledge
    character(img, 700, 1000, 180, **pose)
    return caption(finish(img, warm=0.015), "He moved it back"), 'clock'


def scene_lantern():
    """Night. A girl waits in a field with a lantern for a boat that left 40 years ago."""
    global haze_col
    img = np.zeros((H, W, 3), np.float32); haze_col = C(0.2, 0.3, 0.5)
    sky(img, C(0.06, 0.1, 0.26), C(0.28, 0.4, 0.64), 1150)
    for i in range(90):
        x, y = rng.integers(0, W), rng.integers(0, 900); paint(img, ellipse_mask(x, y, 2.5, 2.5), C(0.9, 0.95, 1.2))
    paint(img, ellipse_mask(800, 330, 105, 105), C(1.35, 1.38, 1.45))
    hills = poly_mask([(0, 1120), (250, 1020), (520, 1090), (800, 990), (W, 1060), (W, 1250), (0, 1250)])
    paint(img, hills, shade(C(0.12, 0.2, 0.32), vgrad(990, 1250, 0.15, -0.2)))
    ground = poly_mask([(0, 1180), (W, 1150), (W, H), (0, H)])
    paint(img, ground, shade(C(0.17, 0.3, 0.32), vgrad(1150, H, 0.3, -0.35), pool(700, 1250, 420, 110, 0.55)))
    ink_lines(img, ground, 500, 34, -90, 25, dark=0.6, width=3, seed=11)
    box(img, 860, 980, 1010, 1130, -45, 20, C(0.3, 0.32, 0.45), light='right', lines=12, line_angle=0, seed=2, haze=0.25)
    paint(img, poly_mask([(905, 1020), (950, 1020), (950, 1070), (905, 1070)]), C(1.5, 1.2, 0.6))   # lit window
    cylinder(img, 140, 250, 620, 1330, C(0.3, 0.2, 0.22), light_from=1, lines=14, seed=4)
    for (x, y, r) in [(120, 600, 170), (290, 540, 160), (200, 430, 170), (60, 470, 130), (330, 680, 120)]:
        sphere(img, x, y, r, C(0.18, 0.36, 0.38), lx=0.6, ly=-0.6, k=0.7)
    cast_shadow(img, [(560, 1300), (680, 1300), (980, 1420), (860, 1450)], 0.45)
    c = character(img, 600, 1310, 175, outfit=(200, 45, 60), cap=None, hair=(70, 40, 30), arms=(215, 330), hold='lantern', dress=True)
    hx, hy = c['hands'][1]
    img += pool(hx, hy + 80, 260, 260, 0.35)[..., None] * C(1.0, 0.7, 0.3)[None, None]   # warm lantern light
    return caption(finish(img, bloom=0.7, vig=0.32, cool=0.07), "She kept waiting"), 'lantern'


def scene_well():
    """Day. A man builds a well where everyone said there was no water."""
    global haze_col
    img = np.zeros((H, W, 3), np.float32); haze_col = C(0.75, 0.85, 0.95)
    sky(img, C(0.28, 0.55, 0.9), C(0.8, 0.9, 0.98), 950)
    paint(img, ellipse_mask(820, 220, 80, 80), C(1.6, 1.55, 1.3))
    mesa = poly_mask([(330, 960), (400, 800), (460, 770), (640, 770), (690, 810), (760, 960)])   # far mesa, hazed
    paint(img, mesa, shade(C(0.85, 0.6, 0.5), hgrad(330, 760, 0.08, -0.12)) * 0.6 + haze_col * 0.4)
    ink_lines(img, mesa, 14, 50, 90, 10, dark=0.8, width=2, seed=20)
    left = poly_mask([(0, 300), (230, 360), (330, 980), (0, 1100)])
    paint(img, left, shade(C(0.86, 0.48, 0.3), hgrad(0, 330, -0.3, 0.12), vgrad(300, 1100, 0.1, -0.15)))
    ink_lines(img, left, 70, 110, 80, 20, dark=0.5, width=4, seed=21)
    right = poly_mask([(W, 250), (860, 330), (760, 990), (W, 1120)])
    paint(img, right, shade(C(0.8, 0.44, 0.28), hgrad(760, W, 0.05, -0.4), vgrad(250, 1120, 0.05, -0.2)))
    ink_lines(img, right, 70, 110, 100, 20, dark=0.5, width=4, seed=22)
    ground = poly_mask([(0, 960), (W, 960), (W, H), (0, H)]) * (1 - left) * (1 - right)
    paint(img, ground, shade(C(0.95, 0.76, 0.52), vgrad(960, H, 0.12, -0.25), pool(540, 1250, 450, 160, 0.12)))
    ink_lines(img, ground, 120, 40, 5, 20, dark=0.7, seed=23)
    cast_shadow(img, [(330, 1290), (680, 1290), (560, 1420), (210, 1420)], 0.45)
    paint(img, poly_mask([(340, 820), (380, 820), (380, 1100), (340, 1100)]), shade(C(0.5, 0.33, 0.22), hgrad(340, 380, 0.1, -0.3)))
    paint(img, poly_mask([(660, 820), (700, 820), (700, 1100), (660, 1100)]), shade(C(0.5, 0.33, 0.22), hgrad(660, 700, 0.1, -0.3)))
    paint(img, poly_mask([(300, 840), (520, 700), (740, 840)]), shade(C(0.6, 0.25, 0.2), hgrad(300, 740, 0.2, -0.3)))
    cylinder(img, 320, 720, 1060, 1300, C(0.62, 0.6, 0.6), light_from=-1, lines=40, seed=24)
    paint(img, ellipse_mask(520, 1060, 200, 42), shade(C(0.7, 0.68, 0.66), np.zeros((H, W), np.float32)))
    paint(img, ellipse_mask(520, 1062, 170, 32), C(0.08, 0.07, 0.09))
    cv2.line(img, (520, 820), (520, 1050), (0.35, 0.25, 0.15), 5, cv2.LINE_AA)
    cast_shadow(img, [(780, 1360), (960, 1360), (1080, 1440), (900, 1440)], 0.45)
    character(img, 860, 1365, 185, outfit=(50, 120, 90), cap=(230, 180, 40), arms=(170, 120))
    return caption(finish(img, bloom=0.45, vig=0.28, warm=0.04), "Nobody believed him"), 'well'


# ---------------- Milo (the user's own lead, built with character_kit.py) in a scene ----------------
def milo(img, X, feet, D, **kw):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import character_kit as ck
    lay = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    info = ck.character(ImageDraw.Draw(lay), X * 2, feet * 2, D * 2, **kw)
    a = np.asarray(lay.resize((W, H), Image.LANCZOS), np.float32) / 255
    paint(img, a[..., 3], a[..., :3])
    return dict(hands=[(x / 2, y / 2) for x, y in info['hands']])


def scene_well_milo():
    """Day. Milo digs a well where everyone said there was no water (deadpan, pointing down the well)."""
    global haze_col
    img = np.zeros((H, W, 3), np.float32); haze_col = C(0.75, 0.85, 0.95)
    sky(img, C(0.28, 0.55, 0.9), C(0.8, 0.9, 0.98), 950)
    paint(img, ellipse_mask(840, 200, 75, 75), C(1.6, 1.55, 1.3))
    mesa = poly_mask([(330, 960), (400, 800), (460, 770), (640, 770), (690, 810), (760, 960)])
    paint(img, mesa, shade(C(0.85, 0.6, 0.5), hgrad(330, 760, 0.08, -0.12)) * 0.6 + haze_col * 0.4)
    left = poly_mask([(0, 300), (230, 360), (330, 980), (0, 1100)])
    paint(img, left, shade(C(0.86, 0.48, 0.3), hgrad(0, 330, -0.3, 0.12), vgrad(300, 1100, 0.1, -0.15)))
    ink_lines(img, left, 70, 110, 80, 20, dark=0.5, width=4, seed=21)
    right = poly_mask([(W, 250), (860, 330), (760, 990), (W, 1120)])
    paint(img, right, shade(C(0.8, 0.44, 0.28), hgrad(760, W, 0.05, -0.4), vgrad(250, 1120, 0.05, -0.2)))
    ink_lines(img, right, 70, 110, 100, 20, dark=0.5, width=4, seed=22)
    ground = poly_mask([(0, 960), (W, 960), (W, H), (0, H)]) * (1 - left) * (1 - right)
    paint(img, ground, shade(C(0.95, 0.76, 0.52), vgrad(960, H, 0.12, -0.25), pool(540, 1250, 450, 160, 0.12)))
    ink_lines(img, ground, 120, 40, 5, 20, dark=0.7, seed=23)
    for (x, y, r) in [(150, 1500, 40), (930, 1560, 30), (90, 1180, 25)]:            # rocks (props add detail)
        sphere(img, x, y, r, C(0.7, 0.55, 0.45), lx=0.5, ly=-0.6, k=0.6)
    cast_shadow(img, [(230, 1300), (600, 1300), (470, 1430), (110, 1430)], 0.45)
    for x in (240, 560):
        paint(img, poly_mask([(x, 830), (x + 40, 830), (x + 40, 1100), (x, 1100)]), shade(C(0.5, 0.33, 0.22), hgrad(x, x + 40, 0.1, -0.3)))
    paint(img, poly_mask([(200, 850), (420, 710), (640, 850)]), shade(C(0.6, 0.25, 0.2), hgrad(200, 640, 0.2, -0.3)))
    ink_lines(img, poly_mask([(200, 850), (420, 710), (640, 850)]), 25, 40, 30, 10, dark=0.6, seed=26)
    cylinder(img, 220, 620, 1060, 1300, C(0.62, 0.6, 0.6), light_from=-1, lines=40, seed=24)
    paint(img, ellipse_mask(420, 1060, 200, 42), C(0.7, 0.68, 0.66))
    paint(img, ellipse_mask(420, 1062, 170, 32), C(0.08, 0.07, 0.09))
    cv2.line(img, (420, 830), (420, 1050), (0.35, 0.25, 0.15), 5, cv2.LINE_AA)
    paint(img, poly_mask([(850, 1250), (870, 1250), (900, 1450), (880, 1450)]), C(0.45, 0.3, 0.2))    # shovel handle
    paint(img, poly_mask([(870, 1440), (920, 1440), (925, 1500), (868, 1500)]), C(0.55, 0.57, 0.6))
    cast_shadow(img, [(700, 1470), (900, 1470), (1050, 1540), (850, 1540)], 0.45)
    milo(img, 780, 1470, 200, expr='deadpan', arm_l=(-150, 0.8), arm_r=(-60, 0.75))
    return caption(finish(img, bloom=0.45, vig=0.28, warm=0.04), "Nobody believed him"), 'well_milo'


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    for fn in ([globals()[a] for a in sys.argv[2:] if not a.startswith('--')] or (scene_clock, scene_lantern, scene_well, scene_clock_roundhead)):
        im, name = fn(); p = os.path.join(out, f'scene_{name}.png'); im.save(p); print(p)

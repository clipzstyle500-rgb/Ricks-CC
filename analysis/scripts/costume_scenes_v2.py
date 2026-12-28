#!/usr/bin/env python3
"""Costume scenes v2: fixes found by comparing v1 with real hit frames (scene_compare.py + by eye).

Fixes:
  1. shadow     v1 had a big box-shaped cast shadow. Hits: characters cast almost no shadow, at most a faint
                soft smudge under the feet; props get soft darkening at the base. -> contact smudge only.
  2. size       v1 head width = 0.26 of frame width. Hits (87 verified shots): head radius median 0.20 W
                -> head width ~0.40 W. -> Milo 1.5x bigger, cropped lower, like a real medium shot.
  3. camera     v1 was flat and front-on with a centred horizon. Hits use a 3D camera: low / high angles,
                floors in perspective, a small roll. -> perspective floors, varied angle, 2-4 deg roll.
  4. ink lines  hits draw a thin dark outline on 3D set objects too. -> outline every set shape.
  5. colour     v1 had 200-380 distinct colours vs 470 median in the hits. -> more coloured props/patterns.
  6. corners    v1 vignette 19-41 L vs 13 median. -> lighter vignette.
  7. depth      medium shots in the hits have a softly blurred background. -> background blur.
  8. pose       v1 arms were straight sticks. Hits bend arms at the elbow to hold things. -> 2-part arms.
    python costume_scenes_v2.py OUTDIR
"""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_builder as sb, character_kit as ck, wardrobe as wd, costume_scenes as cs
from scene_builder import W, H, XX, YY, C, poly_mask, ellipse_mask, shade, vgrad, hgrad, pool, ink_lines, box, cylinder, sphere, sky, finish
from costume_scenes import text, rain, glow, beam, motes, PRESETS, COST

K = np.array(ck.K, np.float32) / 255
_paint = sb.paint
OUTLINE = {'on': False, 'w': 3}


def paint(img, m, col):
    """sb.paint + a thin ink outline on set shapes (hits outline 3D objects too)."""
    _paint(img, m, col)
    if OUTLINE['on'] and m.max() > 0.9:
        b = (m > 0.5).astype(np.uint8)
        if b.sum() < 300: return
        k = np.ones((OUTLINE['w'], OUTLINE['w']), np.uint8)
        e = (cv2.dilate(b, k) - cv2.erode(b, k)).astype(np.float32)
        e = cv2.GaussianBlur(e, (3, 3), 0) * 0.85
        img[:] = img * (1 - e[..., None]) + K * e[..., None]


sb.paint = paint; cs.paint = paint                   # box/cylinder/sphere use sb.paint -> they get outlines


def contact(img, x, y, w, k=0.35):
    """Soft smudge under feet / props (no projected shadow shape)."""
    m = cv2.GaussianBlur(ellipse_mask(x, y, w, w * 0.12), (0, 0), w * 0.08)
    img *= (1 - k * m)[..., None]


def floor(img, y0, vp, col, step=70, rows=14, kind='planks', line=(0.2, 0.12, 0.1), seed=0, y1=H, lines=True):
    """Ground plane in perspective: lines run to the vanishing point vp=(x,y); cross lines get closer near the horizon."""
    m = poly_mask([(-400, y0), (W + 400, y0), (W + 400, y1), (-400, y1)])
    paint(img, m, shade(col, vgrad(y0, y1, -0.15, 0.12)))
    vx, vy = vp
    for k in (range(-30, 31) if lines else []):
        xb = vx + k * step * 3.2
        a = (y0 - vy) / (y1 - vy); xa = vx + (xb - vx) * a
        cv2.line(img, (int(xa), int(y0)), (int(xb), int(y1)), line, 3, cv2.LINE_AA)
    if kind == 'tiles':
        for i in range(1, rows):
            t = (i / rows) ** 2.2; y = y0 + (y1 - y0) * t
            cv2.line(img, (0, int(y)), (W, int(y)), line, 3, cv2.LINE_AA)
    ink_lines(img, m, 160, 30, 0, 20, dark=0.75, seed=seed)
    return m


def roll(rgb, deg):
    """Small camera roll (Dutch angle) + 6% zoom so no empty corners."""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), deg, 1.07)
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def dof(img, sigma=3.0):
    img[:] = cv2.GaussianBlur(img, (0, 0), sigma)


def milo(img, X, Fy, D, costume, light, expr='deadpan', arms=((-120, .45, -80, .4), (-60, .45, -100, .4))):
    """Dome-head Milo, bigger, with 2-part arms (shoulder angle, upper length, forearm angle, forearm length)."""
    OUTLINE['on'] = False
    lay = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = COST[costume]; D2 = D * 2; X2 = X * 2
    ck.character(d, X2, Fy * 2, D2, spec=dict(ck.LEAD, top=c['main'], top_dark=wd.dk(c['main']), head_shape=wd.DOME),
                 expr=expr, arm_l=(-90, 0.001), arm_r=(-90, 0.001))
    pts, ty0, hip, head_bot = wd.torso_pts(X2, Fy * 2, D2)
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    cl = Image.new('RGBA', lay.size, c['main'] + (255,)); wd.detail(ImageDraw.Draw(cl), X2, ty0, hip, D2, c)
    lay.paste(cl, (0, 0), mask)
    ol = max(3, int(D2 * 0.05)); st = max(3, int(D2 * 0.045)); d.line(pts + [pts[0]], fill=ck.K, width=ol, joint='curve')
    hands = []
    for s, (a1, l1, a2, l2) in zip((-1, 1), arms):
        x0, y0 = X2 + s * D2 * 0.85 * 0.42, head_bot + D2 * 0.22
        x1, y1 = x0 + math.cos(math.radians(a1)) * l1 * D2, y0 - math.sin(math.radians(a1)) * l1 * D2
        x2, y2 = x1 + math.cos(math.radians(a2)) * l2 * D2, y1 - math.sin(math.radians(a2)) * l2 * D2
        d.line([(x0, y0), (x1, y1), (x2, y2)], fill=ck.K, width=st, joint='curve')
        hr = D2 * 0.055; d.ellipse([x2 - hr, y2 - hr, x2 + hr, y2 + hr], fill=ck.K); hands.append((x2 / 2, y2 / 2))
    cy = head_bot - wd.DOME[3] * D2; wd.hs.draw_head(d, X2, cy, D2, wd.DOME, expr=expr)
    if c['hat']: wd.hat(d, X2, cy - wd.DOME[2] * D2, D2, c['hat'], c)
    a = np.asarray(lay.resize((W, H), Image.LANCZOS), np.float32) / 255
    _paint(img, a[..., 3], a[..., :3] * (np.array(PRESETS[light]['face_rgb'], np.float32) / 247.0))
    return dict(hands=hands, head=(X, cy / 2, D))


def stripes(img, pts, c1, c2, n, vertical=True):
    m = poly_mask(pts); x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts); y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
    u = ((XX - x0) / (x1 - x0)) if vertical else ((YY - y0) / (y1 - y0))
    band = (np.floor(u * n) % 2)[..., None]
    paint(img, m, C(*c1) * (1 - band) + C(*c2) * band)


# ---------------- 1. Sailor: LOW angle on a stormy deck ----------------
def scene_sailor():
    sb.haze_col = C(0.3, 0.25, 0.45); img = np.zeros((H, W, 3), np.float32)
    sky(img, C(0.16, 0.12, 0.34), C(0.42, 0.34, 0.62), 1300)
    glow(img, 820, 260, 340, (0.6, 0.55, 1.0), 0.3)
    OUTLINE['on'] = True
    cylinder(img, 760, 830, 0, 1400, C(0.62, 0.42, 0.3), light_from=-1, lines=25, seed=1)            # mast (low angle: goes up out of frame)
    stripes(img, [(830, 80), (1080, 40), (1080, 700), (830, 640)], (0.92, 0.9, 0.85), (0.85, 0.2, 0.2), 6)   # red-white sail
    box(img, 830, 300, 1080, 320, 0, 6, C(0.55, 0.38, 0.28))                                        # boom
    for y in (180, 420): cv2.line(img, (800, y), (0, y + 360), tuple(float(v) * 1.3 for v in K), 4, cv2.LINE_AA)       # ropes
    for i, (x, amp) in enumerate([(0, 90)]):
        pts = [(xx, 1180 - amp * abs(math.sin(xx / 160))) for xx in range(0, W + 41, 40)] + [(W, 1320), (0, 1320)]
        paint(img, poly_mask(pts), shade(C(0.18, 0.2, 0.42), vgrad(1080, 1320, 0.3, -0.2)))
    dof(img, 2.5)
    box(img, -20, 1250, W + 20, 1290, 0, 10, C(0.7, 0.48, 0.32), lines=20, seed=2)                  # rail
    for x in range(-10, W, 140): box(img, x, 1290, x + 30, 1400, 0, 0, C(0.6, 0.4, 0.28), top=False)
    floor(img, 1400, (420, 900), C(0.6, 0.42, 0.34), step=60, seed=3)
    for x, col in ((120, (0.55, 0.3, 0.15)), (230, (0.5, 0.28, 0.14))):                              # barrels
        contact(img, x, 1660, 80)
        cylinder(img, x - 70, x + 70, 1480, 1660, C(*col), light_from=-1, lines=10, seed=x)
        for yy in (1520, 1620): cv2.line(img, (x - 70, yy), (x + 70, yy), (0.2, 0.2, 0.22), 8)
    box(img, 860, 1500, 1060, 1660, -50, 25, C(0.75, 0.6, 0.38), lines=15, seed=4); text(img, 'SALT', 960, 1585, 56, (0.25, 0.12, 0.1))
    contact(img, 950, 1665, 130)
    paint(img, ellipse_mask(250, 560, 34, 46), C(1.6, 1.2, 0.6)); glow(img, 250, 560, 220, (1.0, 0.7, 0.3), 0.5)   # hanging lantern (warm colour)
    cv2.line(img, (250, 420), (250, 515), tuple(float(v) for v in K), 4, cv2.LINE_AA)
    contact(img, 520, 1860, 260, 0.35)
    m = milo(img, 520, 1860, 440, 'Sailor', 'violet night', expr='deadpan',
             arms=((-150, .35, -110, .3), (-20, .35, 40, .3)))
    hx, hy = m['hands'][1]; OUTLINE['on'] = True                                                   # oil pot held at chest
    cylinder(img, hx - 20, hx + 90, hy - 20, hy + 80, C(0.75, 0.72, 0.7), lines=0)
    paint(img, ellipse_mask(hx + 35, hy - 20, 55, 14), C(0.85, 0.7, 0.25))
    OUTLINE['on'] = False
    beam(img, [(hx + 85, hy - 10), (hx + 95, hy - 5), (hx + 140, hy + 400), (hx + 126, hy + 400)], (0.9, 0.75, 0.25), 0.8, blur=7)
    rain(img, 450, 80, 105, (0.75, 0.75, 1.0), 0.2, seed=5)
    rgb = finish(img, bloom=0.6, vig=0.18, cool=0.06)
    return roll(rgb, -4), 'sailor_storm'


# ---------------- 2. Detective: HIGH angle over a wet street ----------------
def scene_detective():
    sb.haze_col = C(0.35, 0.25, 0.3); img = np.zeros((H, W, 3), np.float32); OUTLINE['on'] = True
    img[:] = C(0.3, 0.2, 0.24)
    box(img, -50, -50, W + 50, 700, 0, 0, C(0.55, 0.3, 0.26), top=False)                           # shop front wall (top of frame)
    for r_ in range(0, 18):
        y = r_ * 40; cv2.line(img, (0, y), (W, y), (0.3, 0.15, 0.13), 2, cv2.LINE_AA)
        for x in range((r_ % 2) * 40, W, 80): cv2.line(img, (x, y), (x, y + 40), (0.3, 0.15, 0.13), 2, cv2.LINE_AA)
    paint(img, poly_mask([(560, 80), (1040, 80), (1040, 600), (560, 600)]), shade(C(0.98, 0.78, 0.45), vgrad(80, 600, 0.1, -0.15)))   # window
    for i, (x, col) in enumerate([(600, (0.8, 0.2, 0.2)), (700, (0.2, 0.5, 0.8)), (800, (0.9, 0.75, 0.2)), (900, (0.3, 0.6, 0.3)), (980, (0.6, 0.3, 0.7))]):
        box(img, x, 420 - i % 2 * 60, x + 70, 560, 15, 8, C(*col))                                  # goods in the window
    sphere(img, 680, 300, 45, C(0.95, 0.8, 0.3), k=0.5); box(img, 860, 250, 960, 360, 15, 8, C(0.3, 0.3, 0.35))
    stripes(img, [(520, -10), (1080, -10), (1080, 70), (520, 70)], (0.85, 0.2, 0.25), (0.95, 0.92, 0.85), 10)   # awning
    box(img, 60, 160, 440, 260, 0, 0, C(0.15, 0.35, 0.33), top=False); text(img, 'PAWN SHOP', 250, 212, 54, (1.2, 0.95, 0.45))
    box(img, 140, 330, 400, 690, 0, 0, C(0.25, 0.3, 0.45), top=False)                               # door
    paint(img, ellipse_mask(370, 520, 12, 12), C(0.95, 0.8, 0.3))
    box(img, -50, 690, W + 50, 760, 0, 0, C(0.62, 0.6, 0.58), top=False, lines=20, seed=11)         # kerb
    floor(img, 760, (540, -900), C(0.32, 0.3, 0.38), step=55, rows=16, kind='tiles', line=(0.18, 0.16, 0.22), seed=12)   # cobbles seen from above
    for x, y, rx in ((800, 1500, 170), (250, 1150, 120)):                                           # puddles reflect the window light
        _paint(img, cv2.GaussianBlur(ellipse_mask(x, y, rx, rx * 0.3), (0, 0), 6) * 0.35, C(0.75, 0.55, 0.4)); glow(img, x, y, rx * 0.5, (1.0, 0.8, 0.5), 0.12)
    OUTLINE['on'] = False
    for i, (x, y) in enumerate([(640, 1830), (720, 1720), (660, 1610), (740, 1500), (690, 1390)]):
        _paint(img, ellipse_mask(x, y, 26, 44), C(0.12, 0.1, 0.12))
    glow(img, 800, 350, 500, (1.0, 0.7, 0.35), 0.22)
    contact(img, 420, 1690, 230)
    m = milo(img, 420, 1690, 420, 'Detective', 'warm lamp', expr='smug',
             arms=((-150, .35, -100, .3), (-30, .35, -70, .35)))
    hx, hy = m['hands'][1]; OUTLINE['on'] = True
    cv2.line(img, (int(hx), int(hy)), (int(hx + 50), int(hy + 50)), (0.3, 0.2, 0.12), 16, cv2.LINE_AA)
    sphere(img, hx + 100, hy + 100, 70, C(0.7, 0.85, 1.0), k=0.4); OUTLINE['on'] = False
    cv2.circle(img, (int(hx + 100), int(hy + 100)), 70, (0.25, 0.18, 0.1), 11, cv2.LINE_AA)
    glow(img, hx + 80, hy + 80, 25, (1.0, 1.0, 1.0), 0.5)
    rain(img, 350, 70, 95, (0.95, 0.85, 0.7), 0.18, seed=13)
    rgb = finish(img, bloom=0.55, vig=0.16, warm=0.03, cool=0.04)
    return roll(rgb, 3), 'detective_street'


# ---------------- 3. Builder: eye level, 3/4 set, lots of colour ----------------
def scene_builder():
    sb.haze_col = C(0.75, 0.85, 0.95); img = np.zeros((H, W, 3), np.float32)
    sky(img, C(0.25, 0.55, 0.95), C(0.8, 0.92, 1.0), 1000)
    for x, y, r in ((200, 300, 70), (280, 280, 90), (360, 310, 60), (820, 200, 60), (890, 180, 80)):
        _paint(img, ellipse_mask(x, y, r, r * 0.7), C(1.0, 1.0, 1.0))                                # clouds
    OUTLINE['on'] = True
    for x in range(520, 1100, 140): box(img, x, 380, x + 24, 1020, 14, 7, C(0.85, 0.3, 0.2), haze=0.2)   # steel frame
    for y in range(380, 1020, 160): box(img, 520, y, 1100, y + 22, 14, 7, C(0.85, 0.3, 0.2), haze=0.2)
    box(img, 140, 140, 180, 1020, 18, 8, C(0.98, 0.78, 0.15), lines=15, seed=21); box(img, 0, 140, W, 175, 0, 10, C(0.98, 0.78, 0.15), lines=15, seed=22)
    cv2.line(img, (760, 175), (760, 520), tuple(float(v) for v in K), 4, cv2.LINE_AA); box(img, 640, 520, 900, 560, 18, 8, C(0.45, 0.48, 0.55))
    box(img, 300, 820, 420, 1040, 30, 15, C(0.2, 0.45, 0.85), lines=6, seed=23)                     # blue site toilet
    paint(img, poly_mask([(300, 800), (450, 805), (420, 820), (300, 820)]), C(0.15, 0.35, 0.7))
    dof(img, 2.5)
    floor(img, 1020, (300, 700), C(0.82, 0.68, 0.5), step=90, seed=24, lines=False)
    for k in range(-6, 7): cv2.line(img, (300 + k * 60, 1020), (300 + k * 420, H), (0.62, 0.5, 0.38), 6, cv2.LINE_AA)   # tyre tracks in the dirt
    ink_lines(img, poly_mask([(0, 1020), (W, 1020), (W, H), (0, H)]), 200, 30, 0, 40, dark=0.7, seed=26)
    paint(img, poly_mask([(560, 1060), (1100, 1040), (1100, 1180), (620, 1200)]), shade(C(0.95, 0.75, 0.2), hgrad(560, 1100, 0.1, -0.2)))   # yellow digger body
    box(img, 820, 900, 980, 1060, 30, 15, C(0.95, 0.75, 0.2)); paint(img, poly_mask([(840, 920), (960, 920), (960, 1000), (840, 1000)]), C(0.6, 0.85, 1.0))
    for x in (660, 1000): sphere(img, x, 1200, 60, C(0.15, 0.15, 0.17), k=0.4)
    box(img, 20, 1120, 300, 1320, 0, 0, C(0.97, 0.97, 0.94), top=False)                           # sign
    text(img, 'SITE 7', 160, 1180, 56, (0.85, 0.15, 0.12)); text(img, 'KEEP OUT', 160, 1260, 44, (0.12, 0.1, 0.1))
    for x in (60, 250): box(img, x, 1320, x + 14, 1440, 0, 0, C(0.45, 0.35, 0.3), top=False)
    for x, y in ((880, 1600), (990, 1540)):                                                        # cones
        contact(img, x, y, 55); paint(img, poly_mask([(x - 45, y), (x + 45, y), (x + 15, y - 130), (x - 15, y - 130)]), shade(C(1.0, 0.45, 0.1), hgrad(x - 45, x + 45, 0.2, -0.3)))
        _paint(img, poly_mask([(x - 30, y - 60), (x + 30, y - 60), (x + 24, y - 82), (x - 24, y - 82)]), C(0.97, 0.97, 0.94))
    paint(img, poly_mask([(140, 1700), (340, 1690), (360, 1760), (120, 1770)]), shade(C(0.55, 0.55, 0.58), hgrad(120, 360, 0.1, -0.2)))   # bricks pile
    for x in range(150, 340, 50): box(img, x, 1650, x + 45, 1695, 10, 6, C(0.75, 0.32, 0.22))
    OUTLINE['on'] = False
    contact(img, 540, 1880, 240)
    m = milo(img, 540, 1880, 430, 'Builder', 'neutral day', expr='deadpan',
             arms=((-140, .35, -100, .3), (-10, .35, 70, .35)))
    hx, hy = m['hands'][1]; OUTLINE['on'] = True                                                   # rolled blueprint held up
    paint(img, poly_mask([(hx - 20, hy - 220), (hx + 230, hy - 250), (hx + 240, hy - 10), (hx - 10, hy + 20)]), C(0.22, 0.45, 0.9)); OUTLINE['on'] = False
    for k in range(6): cv2.line(img, (int(hx + 10), int(hy - 190 + k * 35)), (int(hx + 220), int(hy - 215 + k * 35)), (0.85, 0.92, 1.0), 3, cv2.LINE_AA)
    r_ = np.random.default_rng(25)
    for cx, cy in ((820, 1700),):
        for _ in range(12):
            x, y, rr = cx + r_.normal(0, 70), cy + r_.normal(0, 20), r_.uniform(18, 40)
            _paint(img, ellipse_mask(x, y, rr, rr * 0.8) * 0.35, C(0.92, 0.82, 0.66))
    rgb = finish(img, bloom=0.4, vig=0.14, warm=0.04)
    return roll(rgb, 2), 'builder_site'


# ---------------- 4. Farmer: barn corner in perspective ----------------
def scene_farmer():
    sb.haze_col = C(0.6, 0.45, 0.35); img = np.zeros((H, W, 3), np.float32); OUTLINE['on'] = True
    vx, vy = 380, 820
    img[:] = C(0.3, 0.17, 0.1)                                                                   # roof boards behind the walls
    for k in range(0, W, 120): cv2.line(img, (k, 0), (380, 300), (0.18, 0.1, 0.06), 10, cv2.LINE_AA)
    paint(img, poly_mask([(-50, -50), (380, 300), (380, 1150), (-50, 1500)]), shade(C(0.62, 0.36, 0.22), hgrad(-50, 380, -0.15, 0.1)))   # left wall
    paint(img, poly_mask([(380, 300), (W + 50, -50), (W + 50, 1500), (380, 1150)]), shade(C(0.7, 0.42, 0.26), hgrad(380, W, 0.1, -0.1)))  # right wall
    OUTLINE['on'] = False
    for k in range(1, 9):
        x = 380 + k * 90; cv2.line(img, (x, int(300 - k * 40)), (x, int(1150 + k * 40)), (0.32, 0.18, 0.1), 4, cv2.LINE_AA)
        x2 = 380 - k * 55; cv2.line(img, (x2, int(300 - k * 40)), (x2, int(1150 + k * 40)), (0.3, 0.16, 0.1), 4, cv2.LINE_AA)
    ink_lines(img, poly_mask([(380, 300), (W, -50), (W, 1500), (380, 1150)]), 160, 70, 90, 8, dark=0.65, seed=31)
    OUTLINE['on'] = True
    paint(img, poly_mask([(720, 220), (960, 160), (960, 470), (720, 500)]), C(1.5, 1.35, 1.0))                 # window in perspective
    OUTLINE['on'] = False
    cv2.line(img, (840, 190), (840, 485), (0.3, 0.16, 0.1), 12); cv2.line(img, (720, 360), (960, 315), (0.3, 0.16, 0.1), 12)
    beam(img, [(720, 260), (960, 200), (600, 1600), (60, 1600)], (1.0, 0.8, 0.5), 0.3, blur=91)
    OUTLINE['on'] = True
    paint(img, poly_mask([(560, 560), (700, 545), (700, 720), (560, 735)]), C(0.97, 0.95, 0.9))             # calendar
    _paint(img, poly_mask([(560, 560), (700, 545), (700, 590), (560, 605)]), C(0.85, 0.2, 0.2))
    text(img, 'MAY', 630, 660, 40, (0.2, 0.12, 0.1))
    paint(img, poly_mask([(130, 560), (330, 600), (330, 690), (130, 660)]), C(0.88, 0.82, 0.7))              # sign on the left wall
    text(img, 'EGGS 5c', 232, 625, 40, (0.3, 0.12, 0.08), angle=-9)
    dof(img, 2.0)
    floor(img, 1150, (vx, vy), C(0.82, 0.62, 0.36), step=80, seed=32, line=(0.6, 0.42, 0.22))
    ink_lines(img, poly_mask([(0, 1150), (W, 1150), (W, H), (0, H)]), 260, 40, 0, 60, dark=0.6, seed=33)
    for x0, y0 in ((700, 1080), (880, 1080), (790, 960)): box(img, x0, y0, x0 + 180, y0 + 130, 40, 20, C(0.95, 0.76, 0.35), lines=35, seed=int(x0))
    contact(img, 220, 1330, 120)
    box(img, 110, 1200, 320, 1330, 35, 18, C(0.75, 0.2, 0.18), lines=4, seed=34); _paint(img, ellipse_mask(170, 1265, 36, 36), C(0.2, 0.12, 0.1))   # red radio
    for k in range(3): cv2.ellipse(img, (350, 1180), (30 + k * 26, 30 + k * 26), 0, -60, 30, (1.3, 1.1, 0.6), 5, cv2.LINE_AA)
    contact(img, 900, 1420, 70); cylinder(img, 850, 950, 1310, 1420, C(0.2, 0.45, 0.75), lines=0)              # blue bucket
    for x, y in ((820, 1660), (960, 1720)):                                                                  # hens
        contact(img, x, y + 55, 60)
        sphere(img, x, y, 60, C(0.97, 0.94, 0.86), k=0.5); sphere(img, x + 55, y - 55, 30, C(0.97, 0.94, 0.86), k=0.5)
        _paint(img, poly_mask([(x + 80, y - 60), (x + 108, y - 52), (x + 80, y - 44)]), C(1.0, 0.6, 0.1)); _paint(img, ellipse_mask(x + 52, y - 88, 11, 13), C(0.9, 0.15, 0.1))
    OUTLINE['on'] = False
    motes(img, 60, (150, 400, 900, 1500), (1.0, 0.9, 0.6), seed=35)
    contact(img, 450, 1890, 240)
    m = milo(img, 450, 1890, 430, 'Farmer', 'soft warm', expr='happy',
             arms=((-150, .35, -100, .3), (-25, .35, 30, .3)))
    hx, hy = m['hands'][1]; OUTLINE['on'] = True
    paint(img, poly_mask([(hx - 80, hy + 10), (hx + 80, hy + 10), (hx + 62, hy + 100), (hx - 62, hy + 100)]), shade(C(0.75, 0.48, 0.22), hgrad(hx - 80, hx + 80, 0.15, -0.25)))
    for dx in (-45, 0, 45): sphere(img, hx + dx, hy + 2, 25, C(1.0, 0.95, 0.85), k=0.5)
    OUTLINE['on'] = False
    cv2.ellipse(img, (int(hx), int(hy + 10)), (80, 80), 0, 180, 360, (0.4, 0.25, 0.12), 8, cv2.LINE_AA)
    rgb = finish(img, bloom=0.5, vig=0.16, warm=0.05)
    return roll(rgb, -2), 'farmer_barn'


SCENES = [scene_sailor, scene_detective, scene_builder, scene_farmer]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True)
    for fn in SCENES:
        rgb, name = fn(); p = os.path.join(out, f'scene_{name}_v2.png'); Image.fromarray(rgb).save(p); print(p)

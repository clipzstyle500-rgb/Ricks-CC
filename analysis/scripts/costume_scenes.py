#!/usr/bin/env python3
"""Sample scenes: Milo (dome head) in a story costume that matches the place, in the Ricks Clips render style.

Every scene follows the measured rules:
  pass 16 render recipe (lit "3D" set + flat 2D character + bloom/vignette/grain finish)
  pass 18 one unique costume per story (wardrobe.py), colour picked to stand out from the set
  pass 21 face light preset (the white head takes the shot's light colour); face at x~0.50, y~0.44
  pass 22 checklist: hero prop, 2+ set details, in-world text, an effect, a foreground layer
  captions OFF (add only when asked)

    python costume_scenes.py OUTDIR   -> scene_<name>.png + costume_scenes_sheet.jpg
"""
import os, sys, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_builder as sb
import character_kit as ck, wardrobe as wd
from scene_builder import W, H, XX, YY, C, poly_mask, ellipse_mask, paint, shade, vgrad, hgrad, pool, ink_lines, cast_shadow, box, cylinder, sphere, sky, finish

FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
PRESETS = {p['name']: p for p in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'my_character', 'face_light_presets.json')))}
COST = {c['name']: c for c in wd.COSTUMES}
rng = np.random.default_rng(3)


# ---------------- helpers ----------------
def milo(img, X, Fy, D, costume, light, expr='deadpan', **pose):
    """Draw dome-head Milo in a costume at 2x, then tint him with the shot's light (pass 21)."""
    lay = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = COST[costume]
    info = ck.character(d, X * 2, Fy * 2, D * 2, spec=dict(ck.LEAD, top=c['main'], top_dark=wd.dk(c['main']), head_shape=wd.DOME), expr=expr, **pose)
    pts, ty0, hip, head_bot = wd.torso_pts(X * 2, Fy * 2, D * 2)
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    cl = Image.new('RGBA', lay.size, c['main'] + (255,)); wd.detail(ImageDraw.Draw(cl), X * 2, ty0, hip, D * 2, c)
    lay.paste(cl, (0, 0), mask)
    ol = max(3, int(D * 2 * 0.05)); d.line(pts + [pts[0]], fill=ck.K, width=ol, joint='curve')
    cy = head_bot - wd.DOME[3] * D * 2; wd.hs.draw_head(d, X * 2, cy, D * 2, wd.DOME, expr=expr)
    if c['hat']: wd.hat(d, X * 2, cy - wd.DOME[2] * D * 2, D * 2, c['hat'], c)
    a = np.asarray(lay.resize((W, H), Image.LANCZOS), np.float32) / 255
    tint = np.array(PRESETS[light]['face_rgb'], np.float32) / 247.0
    paint(img, a[..., 3], a[..., :3] * tint)
    return dict(hands=[(x / 2, y / 2) for x, y in info['hands']], head=(X, cy / 2, D))


def text(img, s, x, y, size, col, angle=0, anchor='mm'):
    """In-world text painted into the set (before the finish, so it gets the same light)."""
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L)
    d.text((x, y), s, font=ImageFont.truetype(FONT, size), fill=255, anchor=anchor)
    if angle: L = L.rotate(angle, center=(x, y), resample=Image.BICUBIC)
    paint(img, np.asarray(L, np.float32) / 255, C(*col))


def rain(img, n, length, angle, col=(0.8, 0.85, 1.0), k=0.35, seed=0):
    r = np.random.default_rng(seed); L = np.zeros((H, W), np.float32)
    a = math.radians(angle)
    for _ in range(n):
        x, y = r.uniform(-200, W + 200), r.uniform(-100, H); l = length * r.uniform(0.6, 1.3)
        cv2.line(L, (int(x), int(y)), (int(x + math.cos(a) * l), int(y + math.sin(a) * l)), 1.0, 2, cv2.LINE_AA)
    img += k * L[..., None] * C(*col)


def glow(img, cx, cy, r, col, k):
    img += pool(cx, cy, r, r, k)[..., None] * C(*col)


def beam(img, pts, col, k, blur=41):
    m = cv2.GaussianBlur(poly_mask(pts), (blur, blur), 0)
    img += k * m[..., None] * C(*col)


def foreground(img, pts, col, blur=61):
    """Out-of-focus object close to the lens (44% of hit shots have one)."""
    m = cv2.GaussianBlur(poly_mask(pts), (blur, blur), 0)
    paint(img, m, C(*col))


def motes(img, n, region, col, seed=0):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = region
    for _ in range(n):
        x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.5, 4)
        img += pool(x, y, s, s, 0.8)[..., None] * C(*col)


# ---------------- 1. Sailor on deck, storm night ----------------
def scene_sailor():
    """Story: the ship's cook who calmed a storm. Costume: Sailor (navy stripes). Light: violet night."""
    sb.haze_col = C(0.3, 0.25, 0.45)
    img = np.zeros((H, W, 3), np.float32)
    sky(img, C(0.1, 0.07, 0.2), C(0.35, 0.27, 0.5), 1000)
    beam(img, [(700, 0), (760, 0), (640, 260), (720, 420), (600, 700), (650, 700), (770, 430), (690, 270), (800, 0)], (1.2, 1.1, 1.6), 0.9, blur=9)  # lightning
    glow(img, 700, 300, 260, (0.6, 0.5, 1.0), 0.35)
    for i, (y, amp, col) in enumerate([(880, 120, (0.16, 0.14, 0.3)), (1010, 90, (0.12, 0.12, 0.26))]):   # waves behind the rail
        pts = [(x, y - amp * abs(math.sin(x / 170 + i))) for x in range(0, W + 41, 40)] + [(W, 1250), (0, 1250)]
        m = poly_mask(pts); paint(img, m, shade(C(*col), vgrad(y - amp, 1250, 0.35, -0.3)))
        ink_lines(img, m, 60, 40, 0, 25, dark=0.65, seed=30 + i)
    deck = poly_mask([(0, 1150), (W, 1150), (W, H), (0, H)])
    paint(img, deck, shade(C(0.42, 0.3, 0.32), vgrad(1150, H, 0.15, -0.35), pool(560, 1520, 420, 160, 0.35)))
    for k in range(-10, 11):                                                    # planks in perspective
        cv2.line(img, (540 + k * 40, 1150), (540 + k * 190, H), (0.16, 0.1, 0.14), 4, cv2.LINE_AA)
    ink_lines(img, deck, 160, 40, 80, 10, dark=0.7, seed=33)
    for x in range(-20, W + 60, 150):                                          # railing posts + rail
        cylinder(img, x, x + 26, 1040, 1160, C(0.5, 0.33, 0.3), lines=0)
    box(img, -10, 1020, W + 10, 1050, 0, 8, C(0.58, 0.4, 0.34), lines=20, seed=34)
    cylinder(img, 90, 170, 0, 1160, C(0.45, 0.3, 0.3), light_from=1, lines=30, seed=35)    # mast
    for y in (240, 520): cv2.line(img, (130, y), (W, y + 300), (0.15, 0.1, 0.12), 4, cv2.LINE_AA)   # rigging ropes
    box(img, 690, 1300, 940, 1500, 60, 30, C(0.62, 0.45, 0.3), lines=25, seed=36)            # crate + in-world text
    text(img, 'SALT', 815, 1400, 64, (0.2, 0.12, 0.1))
    cast_shadow(img, [(330, 1560), (620, 1560), (760, 1640), (430, 1640)], 0.45)
    m = milo(img, 470, 1560, 300, 'Sailor', 'violet night', expr='deadpan', arm_l=(-130, 0.75), arm_r=(-20, 0.8))
    hx, hy = m['hands'][1]                                                     # hero prop: the oil can in his hand
    box(img, hx - 10, hy + 10, hx + 90, hy + 130, 25, 14, C(0.75, 0.62, 0.25), lines=8, seed=37)
    cv2.line(img, (int(hx + 90), int(hy + 40)), (int(hx + 160), int(hy - 10)), (0.6, 0.5, 0.2), 10, cv2.LINE_AA)
    beam(img, [(hx + 158, hy - 8), (hx + 166, hy - 4), (hx + 190, hy + 250), (hx + 176, hy + 250)], (0.9, 0.8, 0.3), 0.8, blur=7)   # oil pouring
    glow(img, 470, 860, 300, (0.4, 0.35, 0.8), 0.12)                          # moonlight rim on the lead
    rain(img, 700, 90, 105, (0.75, 0.75, 1.0), 0.32, seed=38)
    foreground(img, [(0, 1700), (380, 1760), (420, H), (0, H)], (0.07, 0.05, 0.1))           # coiled rope near the lens
    foreground(img, [(W - 120, 0), (W, 0), (W, H), (W - 60, H)], (0.08, 0.06, 0.12), blur=81)
    return finish(img, bloom=0.7, vig=0.36, cool=0.08), 'sailor_storm'


# ---------------- 2. Detective, rainy street, warm lamp ----------------
def scene_detective():
    """Story: the burglar who left only footprints. Costume: Detective (tan trench + fedora). Light: warm lamp."""
    sb.haze_col = C(0.35, 0.25, 0.3)
    img = np.zeros((H, W, 3), np.float32)
    sky(img, C(0.08, 0.07, 0.14), C(0.2, 0.15, 0.22), 700)
    wall = box(img, -40, 120, 1120, 1200, 0, 0, C(0.42, 0.24, 0.22), top=False)
    for r_ in range(0, 26):                                                    # bricks
        y = 120 + r_ * 42; cv2.line(img, (0, y), (W, y), (0.2, 0.1, 0.1), 3, cv2.LINE_AA)
        for x in range((r_ % 2) * 45, W, 90): cv2.line(img, (x, y), (x, y + 42), (0.2, 0.1, 0.1), 3, cv2.LINE_AA)
    ink_lines(img, wall, 120, 50, 0, 15, dark=0.7, seed=40)
    win = poly_mask([(560, 420), (1000, 420), (1000, 880), (560, 880)])       # lit shop window
    paint(img, win, shade(C(0.95, 0.68, 0.38), vgrad(420, 880, 0.15, -0.2)))
    for x in (707, 853): cv2.line(img, (x, 420), (x, 880), (0.2, 0.1, 0.08), 10)
    cv2.line(img, (560, 650), (1000, 650), (0.2, 0.1, 0.08), 10)
    box(img, 540, 300, 1020, 400, 0, 0, C(0.18, 0.28, 0.3), top=False)        # shop sign = in-world text
    text(img, 'PAWN SHOP', 780, 352, 62, (1.2, 0.9, 0.4))
    glow(img, 780, 650, 380, (1.0, 0.65, 0.3), 0.2)
    ground = poly_mask([(0, 1200), (W, 1200), (W, H), (0, H)])
    paint(img, ground, shade(C(0.22, 0.18, 0.22), vgrad(1200, H, 0.1, -0.2)))
    refl = np.flipud(img[1200 - (H - 1200):1200].copy())                     # wet street reflection
    refl = cv2.GaussianBlur(refl, (0, 0), 9)
    img[1200:] = img[1200:] * 0.8 + refl * 0.2 * ground[1200:, :, None]
    ink_lines(img, ground, 100, 60, 0, 6, dark=0.75, seed=41)
    for i, (x, y) in enumerate([(700, 1700), (760, 1600), (690, 1510), (750, 1430), (700, 1360)]):   # footprints (story clue)
        paint(img, ellipse_mask(x, y, 22 - i * 2, 40 - i * 4), C(0.1, 0.08, 0.1))
    cylinder(img, 120, 160, 260, 1230, C(0.25, 0.22, 0.25), light_from=1, lines=10, seed=42)   # street lamp
    box(img, 80, 200, 200, 270, 0, 0, C(0.25, 0.22, 0.25), top=False)
    paint(img, ellipse_mask(140, 290, 50, 40), C(1.8, 1.4, 0.8))
    glow(img, 140, 300, 240, (1.0, 0.7, 0.35), 0.55)
    beam(img, [(100, 300), (180, 300), (420, 1250), (-140, 1250)], (1.0, 0.75, 0.4), 0.18, blur=81)
    glow(img, 140, 1260, 260, (1.0, 0.7, 0.35), 0.25)
    cast_shadow(img, [(400, 1500), (640, 1500), (900, 1700), (620, 1700)], 0.5)
    m = milo(img, 520, 1500, 300, 'Detective', 'warm lamp', expr='smug', arm_l=(-115, 0.75), arm_r=(-50, 0.7))
    hx, hy = m['hands'][1]                                                     # hero prop: magnifying glass
    cv2.line(img, (int(hx), int(hy)), (int(hx + 40), int(hy + 60)), (0.3, 0.2, 0.12), 14, cv2.LINE_AA)
    sphere(img, hx + 75, hy + 115, 62, C(0.7, 0.85, 1.0), k=0.4)
    glow(img, hx + 55, hy + 95, 25, (1.0, 1.0, 1.0), 0.5)
    cv2.circle(img, (int(hx + 75), int(hy + 115)), 62, (0.15, 0.1, 0.08), 9, cv2.LINE_AA)
    rain(img, 650, 80, 100, (0.95, 0.85, 0.7), 0.28, seed=43)
    foreground(img, [(0, 0), (70, 0), (80, H), (0, H)], (0.06, 0.05, 0.07), blur=71)   # post near the lens
    foreground(img, [(0, 1780), (W, 1820), (W, H), (0, H)], (0.16, 0.12, 0.15), blur=51)                  # kerb edge
    img = img * 0.9 + 0.06  # softer contrast, lifted shadows
    return finish(img, bloom=0.6, vig=0.2, warm=0.02, cool=0.05), 'detective_street'


# ---------------- 3. Builder, construction site, day ----------------
def scene_builder():
    """Story: the bridge built upside down on purpose. Costume: Builder (hi-vis + hard hat). Light: neutral day."""
    sb.haze_col = C(0.75, 0.85, 0.95)
    img = np.zeros((H, W, 3), np.float32)
    sky(img, C(0.3, 0.55, 0.9), C(0.82, 0.9, 0.98), 1100)
    paint(img, ellipse_mask(180, 230, 75, 75), C(1.6, 1.55, 1.3))
    for x in range(560, 1080, 130):                                             # steel frame of the building
        box(img, x, 300, x + 26, 1150, 12, 6, C(0.75, 0.3, 0.22), lines=0, haze=0.25)
    for y in range(300, 1150, 170):
        box(img, 560, y, 1080, y + 24, 12, 6, C(0.75, 0.3, 0.22), lines=0, haze=0.25)
    box(img, 300, 120, 340, 1150, 18, 8, C(0.95, 0.75, 0.2), lines=20, seed=50)    # crane tower
    box(img, 0, 120, W, 160, 0, 10, C(0.95, 0.75, 0.2), lines=20, seed=51)         # crane arm
    cv2.line(img, (820, 160), (820, 520), (0.15, 0.12, 0.12), 4, cv2.LINE_AA)
    box(img, 680, 520, 960, 560, 18, 8, C(0.4, 0.42, 0.48), lines=8, seed=52)       # hanging beam
    ground = poly_mask([(0, 1150), (W, 1150), (W, H), (0, H)])
    paint(img, ground, shade(C(0.8, 0.66, 0.5), vgrad(1150, H, 0.12, -0.25), pool(540, 1450, 450, 160, 0.12)))
    ink_lines(img, ground, 140, 40, 5, 20, dark=0.7, seed=53)
    box(img, 20, 1000, 270, 1180, 0, 0, C(0.95, 0.95, 0.92), top=False)            # site sign = in-world text
    cv2.rectangle(img, (20, 1000), (270, 1180), (0.15, 0.1, 0.1), 6)
    text(img, 'SITE 7', 145, 1050, 52, (0.85, 0.15, 0.12))
    text(img, 'KEEP OUT', 145, 1125, 42, (0.12, 0.1, 0.1))
    for x in (60, 220): box(img, x, 1180, x + 14, 1340, 0, 0, C(0.45, 0.35, 0.3), top=False)
    for x, y in ((860, 1500), (960, 1440)):                                     # traffic cones
        paint(img, poly_mask([(x - 40, y), (x + 40, y), (x + 14, y - 120), (x - 14, y - 120)]), shade(C(1.0, 0.45, 0.1), hgrad(x - 40, x + 40, 0.2, -0.3)))
        paint(img, poly_mask([(x - 28, y - 55), (x + 28, y - 55), (x + 22, y - 75), (x - 22, y - 75)]), C(0.95, 0.95, 0.92))
    cast_shadow(img, [(330, 1560), (620, 1560), (760, 1640), (430, 1640)], 0.4)
    m = milo(img, 490, 1560, 300, 'Builder', 'neutral day', expr='deadpan', arm_l=(-120, 0.6), arm_r=(10, 0.7))
    hx, hy = m['hands'][1]                                                     # hero prop: blueprint held up
    paint(img, poly_mask([(hx - 10, hy - 140), (hx + 230, hy - 170), (hx + 240, hy + 40), (hx, hy + 60)]), C(0.25, 0.45, 0.85))
    for k in range(5):
        cv2.line(img, (int(hx + 20), int(hy - 110 + k * 35)), (int(hx + 215), int(hy - 135 + k * 35)), (0.85, 0.92, 1.0), 3, cv2.LINE_AA)
    cv2.line(img, (int(hx + 40), int(hy + 20)), (int(hx + 120), int(hy - 140)), (0.85, 0.92, 1.0), 3, cv2.LINE_AA)
    r_ = np.random.default_rng(54)                                             # dust kicked up at ground level (effect)
    for cx, cy in ((760, 1560), (250, 1500)):
        for _ in range(14):
            x, y, rr = cx + r_.normal(0, 70), cy + r_.normal(0, 25), r_.uniform(18, 40)
            paint(img, ellipse_mask(x, y, rr, rr * 0.8) * 0.35, C(0.92, 0.82, 0.66))
    foreground(img, [(-40, 1720), (90, 1720), (170, H), (-60, H)], (0.9, 0.4, 0.1), blur=71)   # cone right at the lens
    return finish(img, bloom=0.45, vig=0.28, warm=0.04), 'builder_site'


# ---------------- 4. Farmer, barn, soft warm ----------------
def scene_farmer():
    """Story: the farmer whose hens laid more eggs with the radio on. Costume: Farmer (red plaid + straw hat). Light: soft warm."""
    sb.haze_col = C(0.6, 0.45, 0.35)
    img = np.zeros((H, W, 3), np.float32)
    back = box(img, -20, 0, 1100, 1250, 0, 0, C(0.5, 0.3, 0.2), top=False)
    for x in range(0, W, 95): cv2.line(img, (x, 0), (x, 1250), (0.22, 0.12, 0.08), 5, cv2.LINE_AA)   # barn planks
    ink_lines(img, back, 220, 80, 90, 8, dark=0.6, seed=60)
    win = poly_mask([(700, 220), (960, 220), (960, 520), (700, 520)])         # window + light beams
    paint(img, win, C(1.5, 1.35, 1.0))
    cv2.line(img, (830, 220), (830, 520), (0.25, 0.14, 0.1), 12); cv2.line(img, (700, 370), (960, 370), (0.25, 0.14, 0.1), 12)
    beam(img, [(700, 260), (960, 230), (560, 1500), (40, 1500)], (1.0, 0.8, 0.5), 0.35, blur=91)
    motes(img, 70, (150, 400, 900, 1400), (1.0, 0.9, 0.6), seed=61)
    box(img, 640, 640, 1000, 720, 0, 0, C(0.85, 0.8, 0.7), top=False)         # chalk sign = in-world text
    cv2.rectangle(img, (640, 640), (1000, 720), (0.2, 0.12, 0.08), 5)
    text(img, 'EGGS 5c', 820, 682, 52, (0.25, 0.12, 0.08))
    cylinder(img, 0, 70, 0, 1250, C(0.45, 0.28, 0.18), lines=12, seed=62)      # post
    ground = poly_mask([(0, 1250), (W, 1250), (W, H), (0, H)])
    paint(img, ground, shade(C(0.7, 0.52, 0.32), vgrad(1250, H, 0.1, -0.3), pool(380, 1500, 400, 140, 0.25)))
    ink_lines(img, ground, 300, 40, 0, 60, dark=0.6, seed=63)               # straw on the floor
    for x0, y0 in ((660, 1120), (840, 1120), (750, 1000)):                   # hay bales
        box(img, x0, y0, x0 + 180, y0 + 130, 40, 20, C(0.92, 0.74, 0.35), lines=40, line_angle=0, seed=int(x0))
    radio = box(img, 120, 1180, 300, 1290, 30, 15, C(0.55, 0.2, 0.18), lines=6, seed=64)    # story prop: radio
    paint(img, ellipse_mask(170, 1235, 32, 32), C(0.2, 0.12, 0.1))
    for k in range(3): cv2.ellipse(img, (330, 1170), (30 + k * 26, 30 + k * 26), 0, -60, 30, (1.2, 1.0, 0.6), 4, cv2.LINE_AA)   # sound waves
    for x, y in ((820, 1520), (940, 1560)):                                    # hens
        sphere(img, x, y, 55, C(0.95, 0.92, 0.85), k=0.5); sphere(img, x + 50, y - 50, 28, C(0.95, 0.92, 0.85), k=0.5)
        paint(img, poly_mask([(x + 75, y - 55), (x + 100, y - 48), (x + 75, y - 40)]), C(1.0, 0.6, 0.1))
        paint(img, ellipse_mask(x + 48, y - 80, 10, 12), C(0.9, 0.15, 0.1))
    cast_shadow(img, [(330, 1570), (620, 1570), (760, 1650), (430, 1650)], 0.42)
    m = milo(img, 470, 1570, 300, 'Farmer', 'soft warm', expr='happy', arm_l=(-140, 0.7), arm_r=(-35, 0.75))
    hx, hy = m['hands'][1]                                                     # hero prop: basket of eggs
    paint(img, poly_mask([(hx - 70, hy + 10), (hx + 70, hy + 10), (hx + 55, hy + 90), (hx - 55, hy + 90)]), shade(C(0.7, 0.45, 0.2), hgrad(hx - 70, hx + 70, 0.15, -0.25)))
    ink_lines(img, poly_mask([(hx - 70, hy + 10), (hx + 70, hy + 10), (hx + 55, hy + 90), (hx - 55, hy + 90)]), 30, 30, 0, 10, dark=0.6, seed=65)
    for dx in (-40, 0, 40): sphere(img, hx + dx, hy + 5, 22, C(1.0, 0.95, 0.85), k=0.5)
    cv2.ellipse(img, (int(hx), int(hy + 10)), (70, 70), 0, 180, 360, (0.4, 0.25, 0.12), 7, cv2.LINE_AA)
    foreground(img, [(0, 1700), (300, 1650), (520, 1760), (W, 1690), (W, H), (0, H)], (0.55, 0.4, 0.15), blur=61)   # hay right at the lens
    return finish(img, bloom=0.55, vig=0.32, warm=0.06), 'farmer_barn'


SCENES = [scene_sailor, scene_detective, scene_builder, scene_farmer]
CHECK = {  # what each scene carries (pass 22 checklist)
    'sailor_storm': ('Sailor', 'violet night', 'oil can', 'mast, rail, ropes, waves', 'SALT crate', 'lightning, rain, glow', 'rope'),
    'detective_street': ('Detective', 'warm lamp', 'magnifying glass', 'bricks, shop window, lamp, footprints', 'PAWN SHOP', 'rain, lamp glow, wet reflection', 'lamp post'),
    'builder_site': ('Builder', 'neutral day', 'blueprint', 'steel frame, crane, beam, cones', 'SITE 7 KEEP OUT', 'dust, sun bloom', 'cone'),
    'farmer_barn': ('Farmer', 'soft warm', 'egg basket', 'planks, hay bales, radio, hens', 'EGGS 5c', 'light beam, dust motes', 'hay'),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True)
    ims = []
    for fn in SCENES:
        rgb, name = fn(); im = Image.fromarray(rgb); p = os.path.join(out, f'scene_{name}.png'); im.save(p); print(p); ims.append((name, im))
    tw, th = 540, 960; sheet = Image.new('RGB', (tw * 4 + 50, th + 330), (238, 235, 228)); d = ImageDraw.Draw(sheet)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((20, 14), 'Milo: costume matches the scene (Ricks Clips style, no captions)', font=f(40), fill=ck.K)
    for i, (name, im) in enumerate(ims):
        x = 10 + i * (tw + 10); sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, 70))
        cos, light, hero, sets, txt, fx, fg = CHECK[name]
        lines = [cos + ' costume', 'light: ' + light, 'hero prop: ' + hero, 'set: ' + sets, 'text: ' + txt, 'effect: ' + fx, 'foreground: ' + fg]
        for k, s in enumerate(lines): d.text((x + 6, 70 + th + 10 + k * 34), s, font=f(26 if k else 30), fill=(200, 40, 60) if k == 0 else ck.K)
    sheet.save(os.path.join(out, 'costume_scenes_sheet.jpg'), quality=90)

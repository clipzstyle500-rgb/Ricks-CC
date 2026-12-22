#!/usr/bin/env python3
"""Bridge Short set (1831 chain suspension bridge over a river, England). No words / logos / badges anywhere.

World: river runs along z (water y=0), banks top y=3.2 for |x| > 15.5. Deck spans x -15..15, z -2..2 at y=3.2.
Stone towers on each bank (x = +/-16), chains sag between their tops, hangers drop to the deck edges.
`drop` 0..1 = collapse: the far (+x) end breaks loose and falls into the river (hinge at x=-15), as in 1831.
Run: python rio_3d_bridge.py OUTDIR [shot ...]
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, scene_builder as sb, ricks_tone, ricks_light as RL
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise

YD, X0, X1, ZW = 3.2, -15.0, 15.0, 2.0          # deck height, ends, half width
TX, TT, TH, TZ = 16.0, 1.0, 11.5, 3.2            # tower centre x, half thickness, top y, half width
CH_LOW = 4.7                                     # chain lowest point
T_ = {}
SUN_L = np.array([0.62, -0.46, 0.56])                                 # v3: lower, warmer sun -> longer shadows; SUN_L /= np.linalg.norm(SUN_L)   # direction sunlight travels (from high left-behind): shadows fall to +x / +z
SHADOW_DIR = (SUN_L[0], SUN_L[2])
WARM = np.asarray((1.06, 1.0, 0.9), np.float32)


def spr(im):
    t, arr = crop_sprite(im); return t, (arr.shape[1] / 2, arr.shape[0])


def _t(im, k=0.04, seed=3):
    a = np.asarray(im).astype(np.float32); a[..., :3] = grit(a[..., :3] / 255, k, seed) * 255; return Tex(a.clip(0, 255).astype(np.uint8))


# ------------------------------------------------------------------ textures
def water_tex(s=0.1, Wd=31.0, L=260.0):
    w, h = int(Wd / s), int(L / s); img = np.zeros((h, w, 3), np.float32); img[:] = (0.2, 0.46, 0.74)      # v3: deeper blue (teal read grey after grading)
    img *= (0.85 + 0.25 * noise(h, w, 60, 2) + 0.1 * noise(h, w, 8, 3))[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); r = np.random.default_rng(5)
    for _ in range(700):                                                           # soft ripple glints along the flow (v1: hard dashes read as road lines)
        x, y = r.uniform(0, w), r.uniform(0, h); L_ = r.uniform(6, 22)
        d.line([(x, y), (x + r.uniform(-1, 1), y + L_)], fill=(140, 190, 236, 255), width=1)
    for x in (2, w - 3): d.line([(x, 0), (x, h)], fill=(210, 230, 230, 255), width=4)  # foam line at the banks
    a = np.asarray(im).astype(np.float32); a[..., :3] = cv2.GaussianBlur(a[..., :3], (0, 0), 1.2)    # no grit: it made dark dots on the water
    return Tex(a.clip(0, 255).astype(np.uint8)), s


def grass_tex(s=0.1, Wd=105.0, L=260.0):
    """v3 meadow: richer green with soft light/dark patches, mown stripes, grass tufts and a few tiny flowers."""
    w, h = int(Wd / s), int(L / s); r = np.random.default_rng(6)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.42, 0.62, 0.28)
    img *= (0.84 + 0.24 * noise(h, w, 50, 6) + 0.08 * noise(h, w, 6, 7))[..., None]
    img *= (1 + 0.035 * np.sign(np.sin(np.arange(w) / (2.5 / s) * np.pi)))[None, :, None]       # soft mown stripes
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for _ in range(int(w * h / 400)):
        x, y = r.uniform(0, w), r.uniform(0, h); k = r.uniform(0.82, 0.95)
        d.line([(x, y), (x + r.uniform(-2, 2), y - r.uniform(3, 6))], fill=(int(96 * k), int(150 * k), int(66 * k), 255), width=2)
    for _ in range(int(w * h / 2500)):
        x, y = r.uniform(0, w), r.uniform(0, h); c = [(250, 250, 240), (250, 220, 90), (240, 180, 200)][int(r.integers(0, 3))]
        d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=c + (255,))
    d.rectangle([0, 0, int(1.2 / s), h], fill=(156, 132, 96, 255))                    # dirt path along the river edge
    for _ in range(400):
        y = r.uniform(0, h); x = r.uniform(0, 1.1 / s); d.ellipse([x, y, x + 3, y + 3], fill=(120, 100, 74, 255))
    a_ = np.asarray(im).astype(np.float32); a_[..., :3] = cv2.GaussianBlur(a_[..., :3], (0, 0), 0.8); im = Image.fromarray(a_.astype(np.uint8))
    return _t(im, 0.02, 8), s


def stone_tex(s=0.04, Wd=8.0, Hh=10.0, col=(206, 196, 172), arch=None):
    """Sandstone blocks; arch=(x0, x1, y_top_of_opening) in metres from the left/bottom makes a see-through arch."""
    w, h = int(Wd / s), int(Hh / s); im = rgba(w, h, col + (255,)); d = ImageDraw.Draw(im); r = np.random.default_rng(int(Wd * 10 + Hh))
    bh = int(0.4 / s)
    for row, y in enumerate(range(0, h, bh)):
        off = (row % 2) * int(0.6 / s)
        for x in range(-off, w, int(1.2 / s)):
            k = r.uniform(0.86, 1.08); c = tuple(int(v * k) for v in col)
            d.rectangle([x + 2, y + 2, x + int(1.2 / s) - 2, y + bh - 2], fill=c + (255,))
        d.line([(0, y), (w, y)], fill=(160, 150, 130, 255), width=2)
    if arch:
        ax0, ax1, ay = (int(v / s) for v in arch); rr = (ax1 - ax0) // 2
        m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
        dm.rectangle([ax0, h - ay + rr, ax1, h], fill=255); dm.ellipse([ax0, h - ay, ax1, h - ay + 2 * rr], fill=255)
        a = np.asarray(im).copy(); mm = np.asarray(m) > 0; a[mm, 3] = 0
        ring = cv2.dilate(mm.astype(np.uint8), np.ones((int(0.5 / s), int(0.5 / s)), np.uint8)).astype(bool) & ~mm   # dressed stone round the arch
        a[ring, :3] = (np.array(col) * 1.08).clip(0, 255); a[cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~mm, :3] = (40, 34, 30)
        im = Image.fromarray(a)
    ImageDraw.Draw(im).rectangle([0, 0, w - 1, h - 1], outline=(40, 34, 30, 255), width=6)
    return _t(im, 0.05, 9), s


def plank_tex(s=0.01, L=30.0, Wd=4.0):
    """v2 deck: planks across the deck with grain, knots, gaps, nail heads, a worn walking path and iron edge strips."""
    w, h = int(L / s), int(Wd / s); r = np.random.default_rng(2)
    img = np.zeros((h, w, 3), np.float32); pw = int(0.3 / s)
    for x in range(0, w, pw):
        k = r.uniform(0.8, 1.12); base = np.array([152, 104, 62]) * k * np.array([1, r.uniform(0.95, 1.05), r.uniform(0.9, 1.08)])
        img[:, x:x + pw] = base
        for g in range(7):                                                                  # grain along the plank
            gx = x + r.uniform(6, pw - 6); amp = r.uniform(2, 6); ph = r.uniform(0, 6.28)
            ys = np.arange(h); xs = (gx + amp * np.sin(ys / r.uniform(30, 80) + ph)).astype(int).clip(x, x + pw - 1)
            img[ys, xs] *= 0.82; img[ys, (xs + 1).clip(0, w - 1)] *= 0.9
        if r.random() < 0.35:                                                               # knot
            ky, kx = int(r.uniform(40, h - 40)), int(x + r.uniform(8, pw - 8))
            cv2.ellipse(img, (kx, ky), (6, 11), 0, 0, 360, tuple(float(v) for v in base * 0.55), -1); cv2.ellipse(img, (kx, ky), (10, 17), 0, 0, 360, tuple(float(v) for v in base * 0.75), 2)
        img[:, x:x + 3] = (62, 40, 24); img[:, x + 3:x + 6] *= 1.12                          # gap + lit edge
        if r.random() < 0.25: img[int(r.uniform(0, h - 40)):, x + pw - 3:x + pw] = (62, 40, 24)   # plank end butt joint
    yy = np.arange(h)[:, None]; wear = np.exp(-((yy - h / 2) / (h * 0.22)) ** 2); img *= 1 + 0.12 * wear[..., None]     # worn walking path
    img *= (0.92 + 0.1 * noise(h, w, 30, 4))[..., None]
    for z in (0.16, 0.84):                                                                  # nail lines over the stringers
        y = int(h * z)
        for x in range(0, w, pw): 
            for xx in (x + pw // 3, x + 2 * pw // 3): cv2.circle(img, (xx, y), 4, (60, 58, 60), -1); cv2.circle(img, (xx - 1, y - 1), 1, (170, 170, 175), -1)
    eb = int(0.12 / s)                                                                      # iron edge strips with rivets
    for y0 in (0, h - eb):
        img[y0:y0 + eb] = (66, 70, 80); img[y0:y0 + 3] = (110, 116, 128); img[y0 + eb - 3:y0 + eb] = (30, 30, 36)
        for x in range(20, w, int(0.25 / s)): cv2.circle(img, (x, y0 + eb // 2), 4, (40, 42, 48), -1); cv2.circle(img, (x - 1, y0 + eb // 2 - 1), 2, (140, 146, 156), -1)
    im = np.dstack([img.clip(0, 255), np.full((h, w), 255.0)]).astype(np.uint8)
    return _t(Image.fromarray(im), 0.04, 3), s


def rail_tex(s=0.01, L=30.0, Hh=1.15):
    """v2 Victorian iron railing: thick top rail with a shine, uprights, an X-brace band, posts with knobs; see-through."""
    w, h = int(L / s), int(Hh / s); im = rgba(w, h); d = ImageDraw.Draw(im); C = (48, 52, 58, 255); Hi = (112, 118, 130, 255)
    d.rectangle([0, 0, w, int(0.08 / s)], fill=C); d.line([(0, 3), (w, 3)], fill=Hi, width=3)
    d.rectangle([0, h - int(0.06 / s), w, h], fill=C)
    b0, b1 = int(0.72 / s), int(0.76 / s); d.rectangle([0, b0, w, b1], fill=C); d.rectangle([0, int(0.18 / s), w, int(0.21 / s)], fill=C)
    for x in range(0, w, int(0.15 / s)): d.rectangle([x, 0, x + int(0.025 / s), int(0.2 / s)], fill=C)      # short balusters under the top rail
    for x in range(0, w, int(0.3 / s)): d.rectangle([x, int(0.2 / s), x + int(0.03 / s), h], fill=C)
    step = int(0.3 / s)
    for x in range(0, w, step):                                                                          # X braces in the lower band
        d.line([(x, b1), (x + step, h - int(0.06 / s))], fill=C, width=5); d.line([(x + step, b1), (x, h - int(0.06 / s))], fill=C, width=5)
        d.ellipse([x + step // 2 - 9, (b1 + h) // 2 - 9, x + step // 2 + 9, (b1 + h) // 2 + 9], outline=C, width=5)
    for x in range(0, w, int(0.3 / s)): d.ellipse([x - 7, int(0.4 / s) - 7, x + 7 + 3, int(0.4 / s) + 7], fill=C)   # little knobs mid-height
    for x in range(0, w, int(3.0 / s)):
        d.rectangle([x - int(0.06 / s), 0, x + int(0.08 / s), h], fill=C); d.line([(x - int(0.04 / s), 0), (x - int(0.04 / s), h)], fill=Hi, width=3)
    return Tex(np.asarray(im)), s


def fascia_tex(s=0.01, L=30.0, Hh=0.5):
    """v2 edge girder: riveted iron plate with flanges, stiffeners every 1.5 m and plate seams."""
    w, h = int(L / s), int(Hh / s); img = np.zeros((h, w, 3), np.float32); img[:] = (74, 78, 90)
    img *= (0.92 + 0.12 * noise(h, w, 25, 9))[..., None]
    fl = int(0.07 / s)
    img[:fl] = (98, 104, 118); img[:3] = (150, 156, 168); img[fl - 3:fl] = (34, 34, 40)
    img[h - fl:] = (60, 63, 74); img[h - 3:] = (26, 26, 30)
    def rivet(x, y): cv2.circle(img, (x, y), 5, (40, 42, 50), -1); cv2.circle(img, (x - 1, y - 1), 3, (150, 156, 168), -1)
    for x in range(10, w, int(0.12 / s)): rivet(x, fl // 2); rivet(x, h - fl // 2)
    for x in range(0, w, int(1.5 / s)):
        cv2.rectangle(img, (x - 10, fl), (x + 10, h - fl), (90, 96, 110), -1); cv2.line(img, (x + 10, fl), (x + 10, h - fl), (36, 36, 44), 3)
        for y in range(fl + 14, h - fl, 22): rivet(x, y)
    for x in range(int(0.75 / s), w, int(3.0 / s)): cv2.line(img, (x, fl), (x, h - fl), (36, 36, 44), 3)       # plate seams
    img[:, :] = img; im = np.dstack([img.clip(0, 255), np.full((h, w), 255.0)]).astype(np.uint8); im = Image.fromarray(im)
    ImageDraw.Draw(im).rectangle([0, 0, w - 1, h - 1], outline=(24, 22, 26, 255), width=4)
    return _t(im, 0.03, 6), s


def chain_tex(n_links=6):
    """One metre of chain: big flat iron links (the Broughton bridge had bar links)."""
    w, h = 600, 120; im = rgba(w, h); d = ImageDraw.Draw(im); C = (58, 60, 66, 255); L_ = w / n_links
    for k in range(n_links):
        x = k * L_; d.rounded_rectangle([x + 4, 18, x + L_ + 6, h - 18], 40, fill=C, outline=(20, 20, 24, 255), width=8)
        d.ellipse([x + L_ - 14, h / 2 - 18, x + L_ + 22, h / 2 + 18], fill=(150, 154, 160, 255), outline=(20, 20, 24, 255), width=5)   # pin
        d.line([(x + 20, 30), (x + L_ - 20, 30)], fill=(120, 124, 134, 255), width=6)                                              # shine
    return Tex(np.asarray(im))


def rod_tex():
    im = rgba(200, 24); d = ImageDraw.Draw(im); d.rectangle([0, 0, 200, 24], fill=(30, 30, 34, 255)); d.rectangle([0, 6, 200, 12], fill=(110, 114, 122, 255))
    return Tex(np.asarray(im))


def far_tex(s=0.08, Wd=420.0, Hh=50.0, seed=11):
    """v3 Ricks-style countryside backdrop: hazy far hills, patchwork fields with hedgerows on the mid hills, a small town
    (cottages, church spire, mills with soft smoke), a dense shaded tree line in front. No signs or writing."""
    w, h = int(Wd / s), int(Hh / s); r = np.random.default_rng(seed); py = lambda y: int(h - y / s)
    HAZE = np.array((178, 204, 232), np.float32)
    can = np.zeros((h, w, 4), np.float32)
    def put(mask, col, a=1.0):
        m = (mask.astype(np.float32) / 255 * a)[..., None]; can[..., :3] = can[..., :3] * (1 - m) + np.asarray(col, np.float32) * m; can[..., 3:] = np.maximum(can[..., 3:], m * 255)
    def ridge(base, amps, freqs, ph):
        xs = np.arange(w); y = base + sum(a * np.sin(xs / w * f * 2 * np.pi + p) for a, f, p in zip(amps, freqs, ph)); return y
    def hill(yline, top, bot, haze):
        m = np.zeros((h, w), np.uint8); pts = np.array([[0, h]] + [[x, py(yline[x])] for x in range(0, w, 8)] + [[w - 1, py(yline[-1])], [w - 1, h]], np.int32)
        cv2.fillPoly(m, [pts], 255); yy = np.arange(h, dtype=np.float32)[:, None]; ytop = np.array([py(v) for v in yline], np.float32)[None, :]
        t = np.clip((yy - ytop) / (0.35 * h), 0, 1)[..., None]; col = np.asarray(top, np.float32) * (1 - t) + np.asarray(bot, np.float32) * t
        col = col * (1 - haze) + HAZE * haze
        mm = (m > 0)[..., None]; can[..., :3] = np.where(mm, col, can[..., :3]); can[..., 3:] = np.where(mm, 255, can[..., 3:]); return m
    # 1. far hills (blue haze)
    hill(ridge(30, (5, 3, 1.5), (2, 5, 11), r.uniform(0, 6, 3)), (150, 186, 170), (124, 162, 150), 0.55)
    # 2. mid hills with patchwork fields and hedgerows
    y2 = ridge(21, (5, 2.5, 1.2), (3, 7, 17), r.uniform(0, 6, 3)); m2 = hill(y2, (132, 186, 96), (96, 150, 80), 0.25)
    FIELD = [(150, 196, 96), (120, 176, 84), (196, 196, 110), (110, 160, 90), (170, 190, 100)]
    for x0 in np.arange(0, w, 22 / s):
        for yb in np.arange(2, 24, 6):
            col = np.asarray(FIELD[int(r.integers(0, len(FIELD)))], np.float32) * 0.8 + HAZE * 0.2
            fm = np.zeros((h, w), np.uint8); sk = r.uniform(-3, 3) / s
            q = np.array([[x0, py(yb)], [x0 + 22 / s, py(yb + r.uniform(-1, 1))], [x0 + 22 / s + sk, py(yb + 6)], [x0 + sk, py(yb + 6)]], np.int32)
            cv2.fillPoly(fm, [q], 255); fm = fm & m2; put(fm, col, 0.85)
            hm = np.zeros((h, w), np.uint8); cv2.polylines(hm, [q], True, 255, 5); put(hm & m2, (80, 124, 70), 1.0)   # hedgerows (inside the hill only)
    can[..., 3] = np.where(m2 > 0, 255, can[..., 3])
    # 3. small town on the mid hills: cottages, church with spire, mills with chimneys + smoke
    def bldg(x, yb, bw, bh, wall, roof):
        cv2.rectangle(can, (int(x), py(yb + bh)), (int(x + bw), py(yb)), wall + (255,), -1); cv2.rectangle(can, (int(x), py(yb + bh)), (int(x + bw), py(yb)), (60, 50, 50, 255), 3)
        rf = np.array([[x - 0.3 / s, py(yb + bh)], [x + bw / 2, py(yb + bh + bw * s * 0.45)], [x + bw + 0.3 / s, py(yb + bh)]], np.int32)
        cv2.fillPoly(can, [rf], roof + (255,)); cv2.polylines(can, [rf], True, (50, 44, 48, 255), 3)
        for wx in np.arange(x + 0.8 / s, x + bw - 0.8 / s, 1.6 / s): cv2.rectangle(can, (int(wx), py(yb + bh * 0.7)), (int(wx + 0.6 / s), py(yb + bh * 0.4)), (90, 84, 96, 255), -1)
    for cx in (0.18, 0.52, 0.81):
        X = cx * w; base = y2[int(X)] - 4
        for k in range(int(r.integers(5, 9))):
            bw = r.uniform(3, 5) / s; x = X + r.uniform(-14, 14) / s; yb = base - r.uniform(0, 3)
            bldg(x, yb, bw, r.uniform(2.2, 3.2), tuple(int(v) for v in r.choice([(232, 222, 200), (214, 168, 132), (236, 232, 220)])), tuple(int(v) for v in r.choice([(150, 70, 60), (90, 96, 116), (130, 80, 64)])))
        if cx == 0.52:                                                                    # church: tower + spire, no clock face writing
            x = X + 4 / s; cv2.rectangle(can, (int(x), py(base + 9)), (int(x + 2.2 / s), py(base)), (206, 196, 176, 255), -1); cv2.rectangle(can, (int(x), py(base + 9)), (int(x + 2.2 / s), py(base)), (70, 60, 56, 255), 3)
            sp = np.array([[x - 0.2 / s, py(base + 9)], [x + 1.1 / s, py(base + 15)], [x + 2.4 / s, py(base + 9)]], np.int32); cv2.fillPoly(can, [sp], (90, 96, 116, 255)); cv2.polylines(can, [sp], True, (50, 44, 48, 255), 3)
        else:                                                                             # mill + chimney + smoke
            x = X - 8 / s; bldg(x, base - 1, 7 / s, 3.5, (176, 110, 88), (110, 70, 60))
            cx_ = x + 5 / s; cv2.rectangle(can, (int(cx_), py(base + 10)), (int(cx_ + 0.9 / s), py(base)), (160, 96, 78, 255), -1); cv2.rectangle(can, (int(cx_), py(base + 10)), (int(cx_ + 0.9 / s), py(base)), (90, 60, 52, 255), 3)
            sm = np.zeros((h, w), np.float32)
            for k in range(7): cv2.circle(sm, (int(cx_ + 0.45 / s + k * 1.4 / s), py(base + 11 + k * 0.9)), int((0.8 + 0.35 * k) / s), 1.0, -1)
            sm = cv2.GaussianBlur(sm, (0, 0), 6); put((sm * 255).astype(np.uint8), (226, 228, 232), 0.7)
    # 4. dense tree line in front, two-tone shaded canopies with thin outlines
    for x in np.arange(-2 / s, w, 2.3 / s):
        rr = r.uniform(2.0, 3.6) / s; y = py(r.uniform(1.5, 3.5)); g = np.array((70 + r.integers(0, 26), 132 + r.integers(0, 28), 64), np.float32)
        cv2.ellipse(can, (int(x), y), (int(rr), int(rr * 1.25)), 0, 0, 360, (44, 80, 44, 255), -1)
        cv2.ellipse(can, (int(x), y), (int(rr - 4), int(rr * 1.25 - 4)), 0, 0, 360, tuple(int(v) for v in g) + (255,), -1)
        cv2.ellipse(can, (int(x - rr * 0.25), int(y - rr * 0.35)), (int(rr * 0.55), int(rr * 0.6)), 0, 0, 360, tuple(int(min(255, v * 1.2)) for v in g) + (255,), -1)
    can[py(1.6):, :, :3] = (70, 120, 62); can[py(1.6):, :, 3] = 255                        # base strip under the trees
    return _t(Image.fromarray(can.clip(0, 255).astype(np.uint8)), 0.02, 12), s


def tree_sprite(seed=0):
    """v3: shaded cartoon tree: trunk with two branches, canopy of round clumps, light top-left, shade bottom-right."""
    r = np.random.default_rng(seed); im = rgba(900, 1300); d = ImageDraw.Draw(im)
    d.polygon([(405, 1300), (495, 1300), (482, 640), (418, 640)], fill=(112, 78, 50), outline=K)
    d.line([(450, 820), (330, 640)], fill=(112, 78, 50), width=34); d.line([(455, 780), (590, 620)], fill=(112, 78, 50), width=30)
    d.polygon([(470, 1300), (495, 1300), (482, 640), (470, 640)], fill=(84, 58, 38))
    g = np.array((64 + int(r.integers(0, 30)), 140 + int(r.integers(0, 30)), 66), np.float32)
    blobs = [(450 + r.uniform(-240, 240), 470 + r.uniform(-260, 190), r.uniform(170, 250)) for _ in range(10)]
    for x, y, rr in blobs: d.ellipse([x - rr - 7, y - rr - 7, x + rr + 7, y + rr + 7], fill=K)
    for x, y, rr in blobs: d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(int(v * 0.78) for v in g))
    for x, y, rr in blobs: d.ellipse([x - rr * 0.92 - rr * 0.12, y - rr * 0.92 - rr * 0.14, x + rr * 0.92 - rr * 0.12, y + rr * 0.92 - rr * 0.14], fill=tuple(int(v) for v in g))
    for x, y, rr in blobs[:6]: d.ellipse([x - rr * 0.5 - rr * 0.3, y - rr * 0.5 - rr * 0.35, x + rr * 0.5 - rr * 0.3, y + rr * 0.5 - rr * 0.35], fill=tuple(min(255, int(v * 1.18)) for v in g))
    return spr(im)


def _ol(d, shape, *a, **k): getattr(d, shape)(*a, **k)


def lamp_sprite():
    im = rgba(300, 1600); d = ImageDraw.Draw(im)
    d.rectangle([128, 380, 172, 1560], fill=(44, 48, 56), outline=K, width=8); d.rectangle([95, 1500, 205, 1600], fill=(44, 48, 56), outline=K, width=8)
    d.polygon([(70, 140), (230, 140), (200, 380), (100, 380)], fill=(250, 226, 150), outline=K); d.line([(150, 140), (150, 380)], fill=K, width=8)
    d.polygon([(50, 150), (150, 40), (250, 150)], fill=(44, 48, 56), outline=K); d.ellipse([130, 10, 170, 50], fill=(44, 48, 56), outline=K, width=6)
    return spr(im)


def barrel_sprite():
    im = rgba(500, 640); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 480, 620], 120, fill=(150, 98, 56), outline=K, width=12)
    for x in (140, 250, 360): d.line([(x, 40), (x, 600)], fill=(112, 70, 38), width=8)
    for y in (130, 510): d.rectangle([24, y - 18, 476, y + 18], fill=(70, 74, 82), outline=K, width=6)
    d.ellipse([60, 30, 200, 90], fill=(186, 132, 84))
    return spr(im)


def bush_sprite(seed=0):
    r = np.random.default_rng(seed + 20); im = rgba(900, 560); d = ImageDraw.Draw(im); g = (70 + int(r.integers(0, 25)), 138 + int(r.integers(0, 25)), 64)
    for k in range(7):
        x, y, rr = 450 + r.uniform(-300, 300), 330 + r.uniform(-90, 60), r.uniform(150, 220)
        d.ellipse([x - rr, y - rr, x + rr, min(y + rr, 556)], fill=g, outline=K, width=12)
    for k in range(4):
        x, y, rr = 450 + r.uniform(-260, 260), 280 + r.uniform(-60, 40), r.uniform(80, 130)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(min(255, int(v * 1.14)) for v in g))
    return spr(im)


def cottage_sprite():
    """Small whitewashed cottage, dark slate roof, timber beams, two windows, a door. No writing."""
    im = rgba(1600, 1300); d = ImageDraw.Draw(im)
    d.rectangle([1080, 120, 1200, 420], fill=(150, 110, 90), outline=K, width=12)                       # chimney
    d.rectangle([140, 560, 1460, 1290], fill=(238, 232, 214), outline=K, width=14)
    for x in (140, 560, 1040, 1460): d.rectangle([x - 18, 560, x + 18, 1290], fill=(98, 66, 44))
    d.polygon([(60, 600), (800, 180), (1540, 600)], fill=(70, 76, 96), outline=K)
    for y in range(260, 600, 70): d.line([(800 - (y - 180) * 1.76, y), (800 + (y - 180) * 1.76, y)], fill=(54, 58, 76), width=6)
    for x0 in (260, 1110):
        d.rectangle([x0, 720, x0 + 230, 930], fill=(250, 220, 140), outline=K, width=12); d.line([(x0 + 115, 720), (x0 + 115, 930)], fill=K, width=10); d.line([(x0, 825), (x0 + 230, 825)], fill=K, width=10)
    d.rectangle([700, 860, 900, 1290], fill=(120, 60, 46), outline=K, width=12); d.ellipse([855, 1070, 880, 1095], fill=(220, 180, 80))
    return spr(im)


def fence_tex(L=4.0, Hh=1.2, s=0.01):
    w, h = int(L / s), int(Hh / s); im = rgba(w, h); d = ImageDraw.Draw(im); C = (138, 96, 58, 255)
    for y in (int(0.25 / s), int(0.65 / s)): d.rectangle([0, y, w, y + int(0.12 / s)], fill=C, outline=K, width=5)
    for x in range(10, w, int(1.0 / s)): d.rectangle([x, 0, x + int(0.12 / s), h], fill=(124, 86, 52, 255), outline=K, width=5)
    return Tex(np.asarray(im))


PROPS = [('lamp', [-18.3, YD, -2.6], 3.2), ('lamp', [18.3, YD, -2.6], 3.2), ('barrel', [-22.5, YD, -5.5], 1.0), ('barrel', [-23.5, YD, -5.0], 1.0),
         ('barrel', [24.5, YD, -4.5], 1.0), ('bush', [-20.5, YD, -7.5], 1.4), ('bush', [-26.5, YD, -3.0], 1.6), ('bush', [21.5, YD, -6.5], 1.5),
         ('bush', [27.5, YD, -3.5], 1.4), ('bush', [-31.0, YD, 5.5], 1.6), ('bush', [30.0, YD, 9.0], 1.5),
         ('cottage', [-34.0, YD, -15.0], 7.0), ('cottage', [32.0, YD, -17.0], 7.0)]


def draw_props(F, add, dist):
    for i, (nm, P, h) in enumerate(PROPS):
        sp = T_[nm] if nm != 'bush' else T_['bush%d' % (i % 2)]; fac = nm != 'cottage'
        def fn(F, sp=sp, P=P, h=h, fac=fac):
            F.cast_shadow(*sp, list(P), h, sun=SHADOW_DIR, stretch=1.0, strength=0.72); F.billboard(*sp, list(P), h, facing=fac)
        add(dist(P), fn)
    ft = T_['fence']
    for sx in (-1, 1):                                                               # fences along the river edge, away from the bridge
        for z0 in np.arange(-38, -6, 4.0):                                             # behind the bridge only (cameras live in front)
            O = np.array([sx * 15.9, YD + 1.2, z0]); U = np.array([0, 0, 4.0 / ft.w]); V = np.array([0, -1.2 / ft.h, 0])
            add(dist(O + [0, -0.6, 2.0]), lambda F, O=O, U=U, V=V: F.plane(ft, O, U, V))


def splash_sprite():
    """Crown of water with shading + outline (v1 was a flat white fan): blue-green at the root, white at the tips."""
    w, h = 1400, 1100; lay = np.zeros((h, w), np.float32); r = np.random.default_rng(3)
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    for k in range(13):                                                                  # fingers of the crown
        a = math.pi * (0.12 + 0.76 * k / 12) + r.uniform(-0.05, 0.05); L_ = r.uniform(520, 950)
        x1, y1 = 700 + math.cos(a) * L_ * 0.75, 1060 - math.sin(a) * L_
        wd = r.uniform(70, 120); d.polygon([(700 - wd, 1060), (700 + wd, 1060), (x1 + wd * 0.25, y1), (x1 - wd * 0.25, y1)], fill=255)
        rr = wd * 0.45; d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
        for j in range(3):                                                               # drops breaking off the tips
            t_ = 1 + 0.12 * (j + 1); xd, yd = 700 + (x1 - 700) * t_, 1060 + (y1 - 1060) * t_; rd = rr * (0.5 - 0.12 * j)
            d.ellipse([xd - rd, yd - rd, xd + rd, yd + rd], fill=255)
    d.ellipse([260, 930, 1140, 1180], fill=255)                                          # foam skirt at the waterline
    mk = np.asarray(m) > 0
    yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); t = np.clip((yy - 0.15) / 0.8, 0, 1)
    top, root = np.asarray((255, 255, 255), np.float32), np.asarray((96, 186, 204), np.float32)
    col = top * (1 - t[..., None] ** 1.5) + root * t[..., None] ** 1.5
    sh = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), 28)                             # soft inner shade = volume
    col *= (0.82 + 0.18 * sh)[..., None]
    col += 30 * np.clip(noise(h, w, 30, 5) - 0.5, 0, 1)[..., None]
    a = np.zeros((h, w, 4), np.uint8); a[..., :3] = col.clip(0, 255); a[..., 3] = mk * 255
    edge = cv2.dilate(mk.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & ~mk
    a[edge, :3] = (40, 96, 112); a[edge, 3] = 255                                        # Ricks-style outline
    im = Image.fromarray(a); return spr(im)


def foam_ring():
    n = 512; yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    al = np.clip(1 - np.abs(rr - 0.82) / 0.16, 0, 1) * (0.7 + 0.3 * noise(n, n, 10, 4)) + 0.25 * (rr < 0.78) * noise(n, n, 18, 9)
    a = np.zeros((n, n, 4), np.uint8); a[..., :3] = (232, 246, 248); a[..., 3] = (np.clip(al, 0, 1) * (rr < 1) * 230).astype(np.uint8)
    return Tex(a)


def droplet():
    im = rgba(60, 90); d = ImageDraw.Draw(im); d.polygon([(30, 4), (52, 56), (8, 56)], fill=(150, 210, 240, 255)); d.ellipse([8, 36, 52, 86], fill=(150, 210, 240, 255))
    d.ellipse([18, 50, 28, 62], fill=(240, 250, 255, 255)); return spr(im)


def horse_cart(k=0):
    """v2 side view (facing +x): cartoon horse with real legs (knees, hooves), curved neck, big eye, blaze, mane, collar,
    pulling a farm cart loaded with hay. Thick outlines, flat colour + one shade. No writing. k = walk frame."""
    Wd, Ht = 2600, 1300; can = np.zeros((Ht, Wd, 4), np.uint8); OLW = 13
    def part(draw, col, outline=True):
        m = np.zeros((Ht, Wd), np.uint8); draw(m)
        if outline:
            ring = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * OLW + 1, 2 * OLW + 1))) > 0
            can[ring] = (30, 22, 20, 255)
        can[m > 0] = tuple(col) + (255,)
    def leg(hip, knee, hoof, wdt, col):
        def dr(m):
            cv2.line(m, hip, knee, 255, wdt); cv2.line(m, knee, hoof, 255, int(wdt * 0.8)); cv2.circle(m, knee, int(wdt * 0.5), 255, -1)
        part(dr, col)
        part(lambda m: cv2.rectangle(m, (hoof[0] - 38, hoof[1] - 10), (hoof[0] + 42, hoof[1] + 48), 255, -1), (54, 40, 34))
    BR, BRd, BRl, MANE = (150, 92, 52), (112, 66, 36), (186, 128, 80), (64, 38, 24)
    G = 1235                                                                           # ground line (hoof bottoms)
    # walk frames: (hip, knee, hoof) for far-front, far-back, near-front, near-back
    if k == 0: L_ = [((1960, 760), (2010, 980), (1990, G - 48)), ((1560, 760), (1500, 990), (1540, G - 48)),
                     ((2040, 760), (2110, 960), (2160, G - 48)), ((1640, 760), (1660, 1000), (1600, G - 48))]
    else:      L_ = [((1960, 760), (2060, 960), (2120, G - 48)), ((1560, 760), (1560, 1000), (1480, G - 48)),
                     ((2040, 760), (2030, 990), (2020, G - 48)), ((1640, 760), (1590, 990), (1660, G - 48))]
    # ---- cart (behind the horse)
    part(lambda m: cv2.line(m, (1080, 760), (1720, 700), 255, 30), (110, 74, 44))                        # shaft
    hay = lambda m: [cv2.circle(m, (x, 470 + int(30 * math.sin(x / 70))), 120, 255, -1) for x in range(220, 1020, 90)]
    part(hay, (226, 190, 96))
    for q in range(40):                                                                                   # straw strokes
        r_ = np.random.default_rng(q); x0 = int(r_.uniform(180, 1040)); y0 = int(r_.uniform(380, 540))
        cv2.line(can, (x0, y0), (x0 + int(r_.uniform(-50, 50)), y0 - int(r_.uniform(20, 60))), (176, 140, 60, 255), 6)
    part(lambda m: cv2.rectangle(m, (80, 520), (1100, 850), 255, -1), (172, 120, 70))
    for y in (600, 690, 770): cv2.line(can, (95, y), (1085, y), (128, 86, 48, 255), 8)                  # side planks
    for x in (90, 590, 1090): cv2.rectangle(can, (x - 14, 520), (x + 14, 850), (120, 80, 44, 255), -1)
    for x in range(110, 1090, 110): cv2.circle(can, (x, 560), 7, (70, 70, 76, 255), -1)
    part(lambda m: cv2.rectangle(m, (60, 480), (1120, 530), 255, -1), (136, 92, 54))
    for cx in (360, 840):                                                                                # wheels
        cy = 900; part(lambda m: cv2.circle(m, (cx, cy), 250, 255, 44), (64, 66, 72))
        cv2.circle(can, (cx, cy), 222, (124, 82, 46, 255), 26)
        for q in range(10):
            a = q * math.pi / 5 + k * 0.3; cv2.line(can, (cx, cy), (int(cx + 205 * math.cos(a)), int(cy + 205 * math.sin(a))), (112, 72, 40, 255), 20)
        part(lambda m: cv2.circle(m, (cx, cy), 46, 255, -1), (80, 80, 88)); cv2.circle(can, (cx - 10, cy - 12), 12, (170, 170, 178, 255), -1)
    # ---- horse
    leg(*L_[0], 70, BRd); leg(*L_[1], 74, BRd)
    tail = np.array([[1430, 560], [1360, 640], [1330, 780], [1350, 900], [1300, 860], [1290, 720], [1330, 590]], np.int32)
    part(lambda m: cv2.fillPoly(m, [tail], 255), MANE)
    def body(m):
        cv2.ellipse(m, (1790, 640), (370, 175), 0, 0, 360, 255, -1); cv2.circle(m, (2060, 610), 160, 255, -1); cv2.circle(m, (1520, 620), 165, 255, -1)
    part(body, BR)
    cv2.ellipse(can, (1800, 740), (300, 55), 0, 0, 360, BRl + (255,), -1)                                  # belly light
    cv2.ellipse(can, (1760, 520), (320, 40), 0, 0, 360, (172, 112, 66, 255), -1)                           # back shine
    leg(*L_[2], 74, BR); leg(*L_[3], 78, BR)
    neck = np.array([[1990, 520], [2110, 300], [2210, 200], [2300, 240], [2250, 420], [2170, 640], [2040, 680]], np.int32)
    part(lambda m: cv2.fillPoly(m, [neck], 255), BR)
    def head(m):
        cv2.ellipse(m, (2280, 250), (110, 95), -20, 0, 360, 255, -1)
        hp = np.array([[2220, 190], [2420, 290], [2470, 360], [2440, 420], [2340, 400], [2210, 320]], np.int32); cv2.fillPoly(m, [hp], 255)
    part(head, BR)
    part(lambda m: cv2.ellipse(m, (2425, 375), (62, 52), 20, 0, 360, 255, -1), (214, 168, 128))           # muzzle
    blaze = np.array([[2270, 175], [2310, 185], [2420, 330], [2395, 345]], np.int32); cv2.fillPoly(can, [blaze], (246, 240, 230, 255))
    cv2.circle(can, (2440, 360), 10, (40, 26, 20, 255), -1); cv2.line(can, (2400, 405), (2452, 400), (40, 26, 20, 255), 6)
    part(lambda m: cv2.circle(m, (2290, 245), 38, 255, -1), (255, 255, 255)); cv2.circle(can, (2302, 250), 19, (20, 16, 16, 255), -1)
    cv2.circle(can, (2296, 242), 6, (255, 255, 255, 255), -1)
    for ex_, col in ((2220, BRd), (2250, BR)):                                                             # ears
        ear = np.array([[ex_ - 30, 175], [ex_ - 5, 70], [ex_ + 30, 170]], np.int32); part(lambda m, ear=ear: cv2.fillPoly(m, [ear], 255), col)
    for q in range(7):                                                                                     # mane tufts along the neck
        cx, cy = 2210 - q * 38, 205 + q * 62
        part(lambda m, cx=cx, cy=cy: cv2.ellipse(m, (cx, cy), (55, 34), -50, 0, 360, 255, -1), MANE)
    part(lambda m: cv2.ellipse(m, (2265, 150), (40, 26), 30, 0, 360, 255, -1), MANE)                      # forelock
    part(lambda m: cv2.ellipse(m, (2080, 545), (52, 140), -28, 0, 360, 255, -1), (96, 60, 38))           # leather collar
    cv2.ellipse(can, (2070, 540), (16, 110), -28, 0, 360, (150, 104, 66, 255), -1)
    cv2.circle(can, (2120, 600), 16, (220, 180, 80, 255), -1)
    cv2.line(can, (2050, 640), (1720, 700), (70, 46, 30, 255), 18); cv2.line(can, (1840, 520), (1840, 800), (70, 46, 30, 255), 22)   # traces + girth strap
    return spr(Image.fromarray(can))


def swing_seat():
    im = rgba(500, 90); d = ImageDraw.Draw(im); d.rectangle([4, 10, 496, 80], fill=(150, 104, 62, 255), outline=K, width=8); return spr(im)


def blank_sign():
    """Old iron warning plate on a post: plain cream board, red edge, NO words (user rule)."""
    im = rgba(700, 1500); d = ImageDraw.Draw(im)
    d.rectangle([310, 380, 390, 1500], fill=(46, 48, 54, 255), outline=K, width=8)
    d.rounded_rectangle([40, 40, 660, 460], 30, fill=(236, 226, 196, 255), outline=K, width=12)
    d.rounded_rectangle([80, 80, 620, 420], 20, outline=(176, 50, 44, 255), width=22)
    for x, y in ((70, 70), (630, 70), (70, 430), (630, 430)): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(90, 90, 96, 255))
    return spr(im)


_SWIM = {}


def swimmer(F, costume, pose, P, bob=0.0):
    """Soldier in the river: only head + shoulders above the water, a foam ring round him."""
    sp, anc = S.milo_sprite(S.COST[costume], **pose); key = S.LAST_KEY[0]
    if key not in _SWIM:
        pm = sp.pyr[0].astype(np.float32); al = pm[..., 3:4] / 255; rgb = np.where(al > 0, pm[..., :3] / np.maximum(al, 1e-3), 0)
        cut = int(sp.h * 0.5); arr = np.concatenate([rgb, pm[..., 3:4]], 2)[:cut].clip(0, 255).astype(np.uint8)
        _SWIM[key] = (Tex(arr), (anc[0], cut))
    t, a = _SWIM[key]; ref, _ = S.milo_sprite(S.COST[costume], hold='rifle', arm_r=(-75, 0.55, 0.25)); h = STAND * t.h / ref.h
    r = 0.55; F.plane(T_['foam'], [P[0] - r, 0.02, P[2] - r], [2 * r / T_['foam'].w, 0, 0], [0, 0, 2 * r / T_['foam'].h])
    F.billboard(t, a, [P[0], P[1] - 0.1 + bob, P[2]], h)


def splash_fx(F, add, dist, t, P0):
    """t = 0..1 through the splash: crown rises fast and sinks, foam ring spreads on the water."""
    P0 = np.asarray(P0, float); r = 2.0 + 7.0 * t; ft = T_['foam']; g = max(0.0, 1.0 - 0.6 * t)
    add(dist(P0) + 6, lambda F: F.plane(ft, P0 + [-r, 0.03, -r], [2 * r / ft.w, 0, 0], [0, 0, 2 * r / ft.h], gain=g))
    hgt = 6.5 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7
    if hgt > 0.3:
        sp_, an_ = T_['splash']; add(dist(P0) - 3, lambda F: F.billboard(sp_, an_, list(P0), hgt))


def spray_dots(F, t, P0, n=500):
    """Spray: droplets thrown up and falling back (ballistic), drawn after everything (they catch the light)."""
    rr = np.random.default_rng(17); v = np.stack([rr.normal(0, 2.6, n), rr.uniform(3, 11, n), rr.normal(0, 2.0, n)], 1)
    tau = t * 1.7 * rr.uniform(0.7, 1.1, n)[:, None]
    P = np.asarray(P0, float) + v * tau + np.array([0, -4.9, 0]) * tau ** 2
    ok = P[:, 1] > 0.05
    if ok.any(): F.dots(P[ok], (0.95, 0.98, 1.0), 6.0, size=0.045)


def pano_bridge(pw=2048, ph=1024):
    """Plain bright day sky: blue gradient + a few soft round clouds (no flat white slabs)."""
    el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180; t = np.clip(el / 60, 0, 1)[:, None, None]
    sky = (np.asarray((0.56, 0.78, 0.98)) * (1 - t) + np.asarray((0.16, 0.42, 0.9)) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    r = np.random.default_rng(21); cl = np.zeros((ph, pw), np.float32)                # v3: puffy cartoon clouds, white tops, soft blue-grey bellies
    for _ in range(11):
        cx, cy = r.uniform(0, pw), r.uniform(ph * 0.28, ph * 0.43); sc = r.uniform(0.8, 1.6)
        for k in range(8):
            rr = sc * r.uniform(9, 20); cv2.circle(cl, (int(cx + sc * r.uniform(-55, 55)), int(cy + sc * r.uniform(-12, 4))), int(rr), 1.0, -1)
        cv2.rectangle(cl, (int(cx - 50 * sc), int(cy)), (int(cx + 50 * sc), int(cy + 10 * sc)), 1.0, -1)
    cl = np.clip(cv2.GaussianBlur(cl, (0, 0), 1.5), 0, 1)
    belly = np.clip(cl - np.roll(cv2.GaussianBlur(cl, (0, 0), 4), 6, axis=0), 0, 1)       # lower edge of each cloud
    shade = np.clip(1 - 2.0 * (cl - np.roll(cl, -8, axis=0)).clip(0, 1), 0, 1) * 0 + belly
    cc = np.asarray((1.0, 0.99, 0.97), np.float32)[None, None] * (1 - 0.0 * cl[..., None]) - shade[..., None] * np.asarray((0.2, 0.15, 0.06), np.float32)
    sky = sky * (1 - cl[..., None]) + cl[..., None] * cc
    sky[el < 0] = (0.62, 0.7, 0.66)
    return sky


# ------------------------------------------------------------------ geometry helpers
BNC = [0.0, 0.0]                                  # current deck bounce: mode-1 and mode-2 amplitude in metres (set by render)
XB = 3.0                                          # where the deck snaps: the far part swings down on this line


def ang(drop): return math.asin(min(1.0, (YD + 0.5) * drop / (X1 - XB)))


def deck_pt(x, y, z, drop):
    """Point in deck space (x along span, y height above deck, z across) -> world. Near part sags a little,
    the far part (x > XB) swings down into the river as `drop` goes 0 -> 1."""
    y = y + BNC[0] * math.sin(math.pi * min(max((x - X0) / (X1 - X0), 0), 1)) + BNC[1] * math.sin(2 * math.pi * min(max((x - X0) / (X1 - X0), 0), 1))   # deck bounce (mode 1 + 2)
    a0 = math.atan(0.5 * drop / (XB - X0))                                          # near part dips 0.5 m at the break
    def rot(px, py, ox, oy, a): dx, dy = px - ox, py - oy; return ox + dx * math.cos(a) + dy * math.sin(a), oy - dx * math.sin(a) + dy * math.cos(a)
    if x <= XB: X_, Y_ = rot(x, YD + y, X0, YD, a0)
    else:
        bx, by = rot(XB, YD, X0, YD, a0); X_, Y_ = rot(x - XB + bx, by + y, bx, by, a0 + ang(drop))
    return np.array([X_, Y_, z])


def chain_pts(z, drop, n=40):
    """Main chain from tower top to tower top; once the far end breaks loose it hangs from the near tower to the deck end."""
    A = np.array([-TX, TH, z]); B0 = np.array([TX, TH, z]); Bd = deck_pt(X1, 0.6, z, drop)
    B = B0 * (1 - min(1, drop * 1.6)) + Bd * min(1, drop * 1.6)
    pts = []
    for i in range(n + 1):
        t = i / n; P = A * (1 - t) + B * t
        sag = (TH - CH_LOW) * 4 * t * (1 - t) * (1 - 0.7 * min(1, drop * 1.6))
        P = P - np.array([0, sag, 0]); P[1] = max(P[1], 0.15); pts.append(P)
    return pts


def ribbon(F, tex, A, B, width):
    """Flat strip from A to B, `width` metres wide, turned to face the camera."""
    A, B = np.asarray(A, float), np.asarray(B, float); u = B - A; view = (A + B) / 2 - F.cam.C
    side = np.cross(u, view); n = np.linalg.norm(side)
    if n < 1e-9: return
    side = side / n * width / 2
    F.plane(tex, A - side, u / tex.w, 2 * side / tex.h)


def box(F, items, c, half, tex_x, tex_z, cam):
    """Stone box (tower): faces that point to the camera, as painter items."""
    c = np.asarray(c, float); hx, hy, hz = half
    faces = [(np.array([1, 0, 0]), tex_x), (np.array([-1, 0, 0]), tex_x), (np.array([0, 0, 1]), tex_z), (np.array([0, 0, -1]), tex_z)]
    for nrm, (t, s) in faces:
        ctr = c + nrm * np.array([hx, hy, hz])
        if np.dot(cam.C - ctr, nrm) <= 0: continue
        if nrm[0]:                                                   # yz face: u along -z*nx so the texture is not mirrored
            O = ctr + np.array([0, hy, hz * nrm[0]]); U = np.array([0, 0, -nrm[0]]) * s; V = np.array([0, -1, 0]) * s
        else:
            O = ctr + np.array([-hx * nrm[2], hy, 0]); U = np.array([nrm[2], 0, 0]) * s; V = np.array([0, -1, 0]) * s
        g = 1.08 if np.dot(nrm, -SUN_L) > 0 else 0.7                                   # sun side bright, far side in shade
        items.append((np.linalg.norm(ctr - cam.C) + 0.5, lambda F, t=t, O=O, U=U, V=V, g=g: F.plane(t, O, U, V, gain=g)))
    top = c + np.array([0, hy, 0])
    if cam.C[1] > top[1]:
        t, s = T_['cap']; items.append((np.linalg.norm(top - cam.C) + 0.4, lambda F: F.plane(t, top + [-hx - 0.2, 0.01, -hz - 0.2], [s, 0, 0], [0, 0, s])))


# ------------------------------------------------------------------ people
STAND = 1.5


_FXC = {}


def person(F, costume, pose, P, cam, angle=0.0):
    pose = dict(pose); fx = tuple(pose.pop('fx', ()))
    if fx:                                                                           # wink etc. drawn on the sprite (cockpit fx module)
        import rio_3d_cockpit_fx as FX
        S.milo_sprite(S.COST[costume], **pose); ck = (S.LAST_KEY[0], fx)
        if ck not in _FXC: _FXC[ck] = FX.fx_sprite(S.COST[costume], pose, (1, 1, 1), fx)[:2]
        sp, anc = _FXC[ck]
    else: sp, anc = S.milo_sprite(S.COST[costume], **pose)
    ref, _ = S.milo_sprite(S.COST[costume], hold='rifle', arm_r=(-75, 0.55, 0.25))
    h = STAND * sp.h / ref.h
    if P[1] > 0.3 and abs(angle) < 8: F.cast_shadow(sp, anc, list(P), h, sun=SHADOW_DIR, stretch=1.0, strength=0.8)   # long soft shadow on the deck
    F.billboard(sp, anc, list(P), h, angle=angle)


MARCH = [dict(hold='rifle', arm_r=(-75, 0.55, 0.25), legs=(-0.12, 0.12)), dict(hold='rifle', arm_r=(-75, 0.55, 0.25), legs=(0.12, -0.12))]
SCARED = [dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2), legs=(-0.15, 0.15)),
          dict(eyes='wide', mouth='O', arm_l=(150, 0.8, 0.2), arm_r=(35, 0.8, 0.2), legs=(0.15, -0.15))]


def troop(front=9.0, rows=18, gap=0.85, cols=(-1.35, -0.45, 0.45, 1.35), rio=(0, 2)):
    out = []
    for i in range(rows):
        for j, z in enumerate(cols):
            out.append(dict(x=front - i * gap, z=z, row=i, rio=(i, j) == rio))
    return out


# ------------------------------------------------------------------ render
def render(cam, drop=0.0, step=0, rio_pose=None, troops=None, splash=None, focus=10.0, ap=0.6, bounce=(0.0, 0.0), glow=None,
           extras=(), pose_fn=None, hide_chain=None, grade=True, props=True):
    """bounce = (mode-1, mode-2) deck lift in metres; glow = wave position 0..1 along the deck (resonance glow) or None;
    extras = [(world point, fn(F))] props sorted with everything else; pose_fn(sd) -> (pose, costume) overrides people."""
    BNC[0], BNC[1] = bounce
    RL.CHARS.clear(); F = Frame(cam); F.sky(T_['day'], gain=0.98)
    t, s = T_['far']; F.plane(t, [-210, 50, -170], [s, 0, 0], [0, -s, 0])
    t, s = T_['far2']; F.plane(t, [-170, 50, 210], [0, 0, -s], [0, -s, 0]); F.plane(t, [170, 50, -210], [0, 0, s], [0, -s, 0])
    t, s = T_['water']; F.plane(t, [-15.5, 0, -200], [s, 0, 0], [0, 0, s])
    t, s = T_['grass']; F.plane(t, [-120.5, YD, -200], [s, 0, 0], [0, 0, s]); F.plane(t, [120.5, YD, -200], [-s, 0, 0], [0, 0, s])
    t, s = T_['bank']
    for sx in (-1, 1):
        if (cam.C[0] - sx * 15.5) * -sx > 0: F.plane(t, [sx * 15.5, YD, -200], [0, 0, s], [0, -s, 0])
    items = []
    add = lambda d_, fn: items.append((d_, fn))
    dist = lambda P: float(np.linalg.norm(np.asarray(P, float) - cam.C))
    for sx in (-1, 1): box(F, items, [sx * TX, (TH + YD) / 2, 0], [TT, (TH - YD) / 2, TZ], T_['tower_x'], T_['tower_z'], cam)
    k_ = (TH - YD) / -SUN_L[1]; off = np.array([SUN_L[0], 0, SUN_L[2]]) * k_            # towers' long shadows on the bank
    for sx in (1,):                                                                    # near-bank tower's shadow would float over the river: far bank only
        base = np.array([sx * TX - TT, YD + 0.02, -TZ])
        F.plane(T_['tower_sh'], base, np.array([2 * TT, 0, 0]) / T_['tower_sh'].w, (off + np.array([0, 0, 2 * TZ])) / T_['tower_sh'].h)
    for k, (tx, tz) in enumerate(((-24, -9), (-34, -4), (-22, -16), (23, -8), (30, -12), (36, -2), (-40, -2), (26, -20))):
        P = [tx, YD, tz]; add(dist(P), lambda F, P=P, k=k: (F.cast_shadow(*T_['tree%d' % (k % 3)], P, 6.5 + (k % 3), sun=SHADOW_DIR, stretch=0.9, strength=0.7),
                                                            F.billboard(*T_['tree%d' % (k % 3)], P, 6.5 + (k % 3))))
    if props: draw_props(F, add, dist)
    deck = lambda x, y, z: deck_pt(x, y, z, drop)
    cuts = [X0, XB, X1] if not any(bounce) else sorted(set([X0, XB, X1] + list(np.linspace(X0, X1, 13))))
    segs = list(zip(cuts[:-1], cuts[1:]))
    far_z, near_z = (-ZW, ZW) if cam.C[2] > 0 else (ZW, -ZW)
    # deck = floor: drawn right after the far railing / chain, before anyone standing on it
    pre = []
    for z in (far_z,):
        P = chain_pts(z * 1.2, drop); pre += [lambda F, A=A, B=B: ribbon(F, T_['chain'], A, B, 0.32) for A, B in zip(P[:-1], P[1:])]
        for xh in np.arange(X0 + 1.5, X1 - 1.0, 1.5):
            i = int(round((xh + TX) / (2 * TX) * 40)); top = P[min(40, max(0, i))]; bot = deck(xh, 0.0, z)
            pre.append(lambda F, A=top, B=bot: ribbon(F, T_['rod'], A, B, 0.06))
        for a_, b_ in segs:
            rt = T_['rail'][0]; k = (b_ - a_) / (X1 - X0)
            pre.append(lambda F, z=z, a_=a_, b_=b_, k=k: F.plane(T_['rail'][0], deck(a_, 1.15, z), (deck(b_, 1.15, z) - deck(a_, 1.15, z)) / (rt.w * k),
                                                         (deck(a_, 0, z) - deck(a_, 1.15, z)) / rt.h))
    for a_, b_ in segs:                                                             # deck in pieces (snaps at XB; bends when it bounces)
        t, s = T_['plank']; k = (b_ - a_) / (X1 - X0); Od = deck(a_, 0, -ZW); Ux = (deck(b_, 0, -ZW) - Od) / (t.w * k); Vz = np.array([0, 0, 2 * ZW]) / t.h
        pre.append(lambda F, t=t, Od=Od, Ux=Ux, Vz=Vz: F.plane(t, Od, Ux, Vz))
        for zr in (-ZW, ZW):                                                            # railing shadows lying on the planks
            k_ = 1.15 / -SUN_L[1]; off = np.array([SUN_L[0], 0, SUN_L[2]]) * k_
            A0 = deck(a_, 0.01, zr); A1 = deck(b_, 0.01, zr); tip = off.copy(); tip[2] = np.clip(tip[2], -2 * ZW - zr, 2 * ZW - zr) if zr < 0 else min(tip[2], 0)
            if zr > 0 and SUN_L[2] > 0: continue                                         # near rail's shadow falls off the deck
            st_ = T_['rail_sh']; k2 = (b_ - a_) / (X1 - X0)
            pre.append(lambda F, st_=st_, A0=A0, A1=A1, tip=tip, k2=k2: F.plane(st_, A0 + tip, (A1 - A0) / (st_.w * k2), -tip / st_.h))
        ft, fs = T_['fascia']; Of = deck(a_, 0.0, near_z); Uf = (deck(b_, 0.0, near_z) - Of) / (ft.w * k); Vf = (deck(a_, -0.5, near_z) - Of) / ft.h
        pre.append(lambda F, ft=ft, Of=Of, Uf=Uf, Vf=Vf: F.plane(ft, Of, Uf, Vf))
    if glow is not None:                                                            # resonance: a warm glow running along the deck
        for a_, b_ in segs:
            xm = (a_ + b_) / 2; g_ = math.exp(-((xm - (X0 + glow * (X1 - X0))) / 4.0) ** 2) * 0.85 + 0.15
            gt = T_['glow']; Og = deck(a_, 0.02, -ZW); Ug = (deck(b_, 0.02, -ZW) - Og) / gt.w; Vg = np.array([0, 0, 2 * ZW]) / gt.h
            pre.append(lambda F, gt=gt, Og=Og, Ug=Ug, Vg=Vg, g_=g_: F.plane(gt, Og, Ug, Vg, gain=g_))
    deck_d = dist(deck(0, 0, 0)) + 40
    items.append((deck_d, lambda F: [fn(F) for fn in pre]))
    # near side: chain, hangers, railing, sorted with the soldiers
    P = chain_pts(near_z * 1.2, drop)
    for A, B in ([] if hide_chain else zip(P[:-1], P[1:])): add(dist((A + B) / 2) - 0.2, lambda F, A=A, B=B: ribbon(F, T_['chain'], A, B, 0.32))
    for xh in np.arange(X0 + 1.5, X1 - 1.0, 1.5):
        i = int(round((xh + TX) / (2 * TX) * 40)); top = P[min(40, max(0, i))]; bot = deck(xh, 0.0, near_z)
        add(dist(bot) - 0.3, lambda F, A=top, B=bot: ribbon(F, T_['rod'], A, B, 0.06))
    for x in np.arange(X0, X1, 3.0):                                                     # near railing in 3 m panels so people sort against it
        rt, _ = T_['rail']; seg = int(3.0 / 30.0 * rt.w)
        sub = T_['rail_seg']; A0 = deck(x, 1.15, near_z); A1 = deck(x + 3.0, 1.15, near_z); A2 = deck(x, 0, near_z)
        add(dist(deck(x + 1.5, 0.5, near_z)) - 0.15, lambda F, A0=A0, A1=A1, A2=A2: F.plane(sub, A0, (A1 - A0) / sub.w, (A2 - A0) / sub.h))
    a_deg = math.degrees(ang(drop)); rr = np.random.default_rng(7)
    for sd in (troops if troops is not None else troop()):
        P = deck(sd['x'], 0.0, sd['z']); tumble = 0.0
        if drop > 0.05:
            tumble = -rr.uniform(0, 22) * min(1, drop * 2) * (0.3 + 0.7 * (sd['x'] > XB))
        if sd['rio']: pose, cost = (rio_pose or MARCH[step % 2]), 'Rifleman'
        else: pose, cost = (SCARED[(sd['row'] + step) % 2] if drop > 0.05 else MARCH[(sd['row'] + step) % 2]), 'Soldier'
        if pose_fn: pose, cost = pose_fn(sd, pose, cost)
        bob = 0.04 * ((sd['row'] + sd.get('ph', 0) + step) % 2) if drop == 0 else 0.0
        P = P + np.array([0, bob, 0])
        add(dist(P), lambda F, P=P, pose=pose, cost=cost, an=-(math.degrees(ang(drop)) if sd['x'] > XB else 0.5 * drop) + tumble: person(F, cost, pose, P, cam, an))
    if splash:
        splash_fx(F, add, dist, splash, [X1 - 1.5, 0.0, 0.0])
    for P_, fn in extras: add(dist(P_), fn)
    for _, fn in sorted(items, key=lambda it: -it[0]): fn(F)
    if splash: spray_dots(F, splash, [X1 - 1.5, 0.0, 0.0])
    x = F.post(focus, ap, fog_col=(0.7, 0.8, 0.92), fog_d=220, fog_max=0.3)
    if not grade: return x
    sky_m = ~np.isfinite(F.z)
    x = np.where(sky_m[..., None], x, x * WARM)                                         # warm sunlight on everything lit
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sx, sy = -0.1 * W, -0.06 * H      # soft sun glow from the top-left corner (no beams)
    g = np.exp(-np.hypot(xx - sx, yy - sy) / (0.55 * H))[..., None] * np.asarray((1.0, 0.9, 0.7), np.float32)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - 0.32 * g)
    x = ricks_tone.grade(np.clip(x, 0, 1), 'day', k=0.35)                          # light grade: the full 'day' grade turned the blue sky grey-purple
    return ricks_tone.match_final(sb.finish(x, bloom=0.08, vig=0.12, warm=0.02, cool=0.0, grain=0.6), 'day', k=0.3)


def build():
    T_['day'] = pano_bridge()
    T_['water'] = water_tex(); T_['grass'] = grass_tex(); T_['far'] = far_tex(); T_['far2'] = far_tex(seed=29)
    T_['bank'] = stone_tex(s=0.05, Wd=260.0, Hh=YD, col=(150, 136, 112))
    T_['tower_x'] = stone_tex(Wd=2 * TZ, Hh=TH - YD, arch=(TZ - ZW - 0.1, TZ + ZW + 0.1, 4.6))
    T_['tower_z'] = stone_tex(Wd=2 * TT, Hh=TH - YD)
    T_['cap'] = stone_tex(Wd=2 * TT + 0.4, Hh=2 * TZ + 0.4, col=(176, 156, 120))
    T_['plank'] = plank_tex(); T_['rail'] = rail_tex(); T_['fascia'] = fascia_tex()
    rt = T_['rail'][0]; seg = np.asarray(Image.fromarray(rt.pyr[0]).crop((0, 0, int(rt.w * 3 / 30), rt.h))); T_['rail_seg'] = Tex(seg)
    rs = np.asarray(T_['rail'][0].pyr[0]).copy(); rs[..., :3] = (20, 14, 40); rs[..., 3] = (rs[..., 3] * 0.5).astype(np.uint8); T_['rail_sh'] = Tex(rs)
    ts = np.zeros((64, 64, 4), np.uint8); ts[..., :3] = (20, 14, 40); ts[..., 3] = 120; T_['tower_sh'] = Tex(ts)
    ds = np.zeros((64, 256, 4), np.uint8); ds[..., :3] = (10, 20, 50); al = np.ones((64, 256), np.float32); al[:6] = al[-6:] = 0.4
    ds[..., 3] = (cv2.GaussianBlur(al, (0, 0), 2) * 165).astype(np.uint8); T_['deck_sh'] = Tex(ds)
    T_['chain'] = chain_tex(); T_['rod'] = rod_tex(); T_['splash'] = splash_sprite()
    gl = np.zeros((32, 256, 4), np.uint8); gl[..., :3] = (255, 200, 80); gl[..., 3] = (225 * np.sin(np.linspace(0, np.pi, 32)) ** 0.6)[:, None].astype(np.uint8); T_['glow'] = Tex(gl)
    T_['foam'] = foam_ring(); T_['horse'] = [horse_cart(k) for k in range(2)]; T_['seat'] = swing_seat(); T_['sign'] = blank_sign()
    T_['dropl'] = droplet()
    for k in range(3): T_['tree%d' % k] = tree_sprite(k)
    T_['lamp'] = lamp_sprite(); T_['barrel'] = barrel_sprite(); T_['cottage'] = cottage_sprite(); T_['fence'] = fence_tex()
    for k in range(2): T_['bush%d' % k] = bush_sprite(k)


RIO_SCARED = dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2), legs=(-0.15, 0.15))
SHOTS = {
    'B1_wide_marching': lambda: render(Cam([-27.0, 7.5, 13.0], [2.0, 4.6, -1.0], 0, 50), drop=0.0, focus=28, ap=0.3),
    'B2_hook_bridge_falls': lambda: render(Cam([12.0, 1.6, 12.5], [8.0, 3.0, 0.0], -8, 60), drop=0.6, rio_pose=RIO_SCARED, focus=12, ap=0.5),
    'B3_rio_front_row': lambda: render(Cam([12.4, 4.5, 1.3], [9.0, 4.0, 0.9], 0, 50), drop=0.0, focus=3.5, ap=1.2, troops=troop(rio=(0, 3))),
    'B4_splash': lambda: render(Cam([10.0, 1.4, 12.0], [12.5, 1.2, 0.0], 4, 58), drop=1.0, rio_pose=RIO_SCARED, splash=1.0, focus=13, ap=0.5),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build(); ims = []
    for name in sys.argv[2:] or list(SHOTS):
        img = __import__('ricks_match').apply(SHOTS[name]())                         # colour match only: own sun light above (no ricks_light beams)
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        cv2.imwrite(os.path.join(out, 'bridge_sheet.jpg'), cv2.cvtColor(np.hstack([cv2.resize(i, (540, 960)) for i in ims]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

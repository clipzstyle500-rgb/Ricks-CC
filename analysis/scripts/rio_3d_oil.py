#!/usr/bin/env python3
"""Oil bag lifeboat Short (Rio Clips): stills for the key shots of shot_list_v3.
Night storm sea, wooden lifeboat with rowers, wreck on rocks, show-off steam yacht, oil bags + silver oil trail,
then a bright park pond for the explanation. No words, names, flags or logos anywhere (user rule). Face stays white.
    python rio_3d_oil.py OUTDIR [shot ...]  -> stills + oil_sheet.jpg
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None
from cam3d import Cam, Frame, Tex, W, H
import cam3d, milo_3d_sets as S, milo_3d_day as DY, wardrobe as wd, scene_builder as sb, ricks_tone
import rio_3d_tsunami as TS
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise

# Rio's outfit for this story: yellow oilskin coat + yellow sou'wester (wide soft brim), green hair, white face
wd.COSTUMES.append(dict(name='Lifeboat', main=(252, 214, 52), sec=(226, 178, 40), trousers=(52, 60, 84), detail='plain', hat='h_felt',
                        hat_col=(236, 192, 44), ball=(196, 150, 36), hat_sx=1.45, hat_sy=1.2, hat_bot=0.46, hair_col=(96, 168, 92), story='sea rescue, storms, lifeboats'))
S.COST['Lifeboat'] = wd.COSTUMES[-1]
S.EXTRAS['yacht'] = dict(top=(240, 240, 236), hat=(240, 240, 236), hair=(200, 200, 200))   # white blazer + white cap (no badge)
S.EXTRAS['rower'] = dict(top=(236, 192, 44), hat=(236, 192, 44), hair=None)
S.EXTRAS['skipper'] = dict(top=(236, 192, 44), hat=(236, 192, 44), hair=(220, 220, 220))   # grey-bearded lifeboat captain
T_ = {}
NIGHT_TINT = (0.9, 0.93, 1.04)


def spr(im): t, arr = crop_sprite(im); return t, (arr.shape[1] / 2, arr.shape[0])


# ------------------------------------------------------------------ textures
def storm_sea(s=0.08, Wd=400.0, L=400.0, smooth=None):
    """Dark choppy toon sea; smooth=(x0, x1) metres across makes a glassy oil lane (z along the lane)."""
    w, h = int(Wd / s), int(L / s); r = np.random.default_rng(8); img = np.zeros((h, w, 3), np.float32); img[:] = (0.08, 0.24, 0.42)
    img *= (0.8 + 0.3 * noise(h, w, 40, 2) + 0.12 * noise(h, w, 6, 3))[..., None]
    for _ in range(int(w * h / 900)):                                                            # white caps
        x, y = r.uniform(0, w), r.uniform(0, h); Ln = r.uniform(8, 40); a = r.uniform(-0.4, 0.4)
        cv2.line(img, (int(x), int(y)), (int(x + Ln * math.cos(a)), int(y + Ln * math.sin(a))), (0.62, 0.72, 0.86), int(r.uniform(1, 4)), cv2.LINE_AA)
    if smooth:
        x0, x1 = (int((v + Wd / 2) / s) for v in smooth); xs = np.arange(w)
        wob = (np.sin(np.arange(h) / 90.0) * 0.08 * (x1 - x0)).astype(int)
        m = np.zeros((h, w), np.float32)
        for y in range(h): m[y, max(0, x0 + wob[y]):min(w, x1 + wob[y])] = 1
        m = cv2.GaussianBlur(m, (0, 0), (x1 - x0) * 0.12)
        glass = np.full_like(img, (0.2, 0.36, 0.56)); glass *= (0.95 + 0.08 * noise(h, w, 80, 5))[..., None]
        sheen = np.clip(noise(h, w, 25, 9), 0, 1)[..., None] * np.asarray((0.5, 0.5, 0.62), np.float32) * 0.55     # moonlit oil sheen
        img = img * (1 - m[..., None]) + (glass + sheen) * m[..., None]
    return Tex(to_rgba(np.clip(img, 0, 1.2))), s


def pond_tex(s=0.03, R=14.0, slick=0.0):
    """Park pond seen from above: grass round a round pond; slick 0..1 = smooth oil patch spreading from the near edge."""
    n = int(2 * R / s); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); c = n / 2; d = np.hypot(xx - c, yy - c) / c
    img = np.zeros((n, n, 3), np.float32); img[:] = (0.42, 0.62, 0.3); img *= (0.88 + 0.2 * noise(n, n, 20, 4))[..., None]
    water = d < 0.78; rip = (0.2, 0.5, 0.68)
    img[water] = rip; img[water] *= (0.9 + 0.12 * noise(n, n, 10, 6))[water][..., None]
    r = np.random.default_rng(3)
    for _ in range(900):                                                                         # wind ripples
        x, y = r.uniform(0, n), r.uniform(0, n)
        if math.hypot(x - c, y - c) / c > 0.76: continue
        cv2.ellipse(img, (int(x), int(y)), (int(r.uniform(6, 16)), 2), r.uniform(-15, 15), 0, 180, (0.55, 0.78, 0.9), 2, cv2.LINE_AA)
    if slick > 0:
        sp = np.hypot(xx - c, yy - n * 0.86) / n < 0.9 * slick
        m = cv2.GaussianBlur((sp & water).astype(np.float32), (0, 0), 6)[..., None]
        flat = np.full_like(img, (0.3, 0.6, 0.78)); flat += np.clip(noise(n, n, 60, 2), 0, 1)[..., None] * np.asarray((0.12, 0.08, 0.16))   # faint rainbow sheen
        img = img * (1 - m) + flat * m
    edge = (d > 0.77) & (d < 0.81); img[edge] = (0.62, 0.56, 0.44)
    return Tex(to_rgba(np.clip(grit(img, 0.04, 6), 0, 1.2))), s


# ------------------------------------------------------------------ sprites (side views, thick outlines, no words)
def lifeboat_hull():
    """Front side of the wooden lifeboat (characters stand behind it): white top strake, blue planks, cork fender line."""
    im = rgba(2400, 560); d = ImageDraw.Draw(im)
    top = [(40, 120), (600, 200), (1800, 200), (2360, 100)]; bot = [(2360, 100), (2050, 470), (350, 490), (40, 120)]
    hull = top + bot[1:-1]
    d.polygon(hull, fill=(40, 92, 160))
    for k, y in enumerate(range(240, 480, 46)): d.line([(160 + k * 24, y), (2240 - k * 30, y - 10)], fill=(26, 66, 124), width=6)   # plank seams
    d.polygon([(40, 120), (600, 200), (1800, 200), (2360, 100), (2340, 160), (1800, 262), (600, 262), (60, 180)], fill=(236, 232, 220))
    for x in range(180, 2240, 120): d.ellipse([x - 22, 290, x + 22, 334], fill=(176, 128, 72), outline=K, width=5)        # cork fenders (no letters)
    d.line(hull + [hull[0]], fill=K, width=16, joint='curve')
    return spr(im)


def oil_bag(drip=True):
    im = rgba(420, 620); d = ImageDraw.Draw(im)
    d.line([(210, 0), (210, 120)], fill=(170, 140, 96), width=14); d.line([(210, 0), (210, 120)], fill=K, width=3)
    d.ellipse([60, 110, 360, 520], fill=(206, 184, 136), outline=K, width=12)
    d.polygon([(150, 120), (270, 120), (240, 170), (180, 170)], fill=(180, 156, 108), outline=K)
    for x, y in ((140, 300), (250, 360), (190, 440)): d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(60, 44, 24))        # stab holes
    d.ellipse([110, 220, 200, 330], fill=(226, 208, 164))                                                                 # lit side
    if drip:
        for x, y in ((140, 330), (250, 390), (190, 470)):
            d.polygon([(x - 7, y), (x + 7, y), (x, y + 60)], fill=(232, 200, 96)); d.ellipse([x - 9, y + 50, x + 9, y + 70], fill=(240, 214, 110))
    return spr(im)


def knife():
    im = rgba(520, 120); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 30, 200, 90], 20, fill=(110, 70, 40), outline=K, width=10)
    d.polygon([(200, 36), (500, 56), (200, 84)], fill=(214, 220, 230), outline=K); d.line([(200, 36), (500, 56), (200, 84)], fill=K, width=8)
    d.line([(220, 50), (470, 58)], fill=(255, 255, 255), width=6)
    return spr(im)


def yacht():
    """Show-off steam yacht: white hull, gold stripe, varnished deck house, tall buff funnel. No name, no flag."""
    im = rgba(3200, 1500); d = ImageDraw.Draw(im)
    hull = [(60, 900), (3140, 820), (2900, 1300), (380, 1340)]
    d.polygon(hull, fill=(244, 242, 236)); d.polygon([(90, 960), (3100, 880), (3080, 930), (110, 1010)], fill=(214, 172, 60))
    d.polygon([(380, 1240), (2950, 1200), (2900, 1300), (380, 1340)], fill=(40, 44, 60))
    d.line(hull + [hull[0]], fill=K, width=18, joint='curve')
    d.rectangle([900, 640, 2300, 860], fill=(156, 98, 52), outline=K, width=14)                                            # deck house
    for x in range(980, 2250, 170): d.ellipse([x, 700, x + 90, 790], fill=(255, 214, 120), outline=K, width=8)            # lit portholes
    d.polygon([(1500, 640), (1560, 200), (1760, 200), (1720, 640)], fill=(222, 190, 120)); d.line([(1500, 640), (1560, 200), (1760, 200), (1720, 640)], fill=K, width=14)
    d.rectangle([1550, 200, 1770, 250], fill=(30, 30, 36), outline=K, width=8)
    for x0, x1 in ((500, 520), (2700, 2720)): d.line([(x0, 860), (x1, 60)], fill=(120, 84, 56), width=22); d.line([(x0, 860), (x1, 60)], fill=K, width=4)
    d.line([(520, 60), (2720, 60)], fill=(60, 50, 40), width=6)
    return spr(im)


def smoke():
    im = rgba(1400, 900); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
    for k in range(14):
        x, y = 1300 - k * 90, 820 - k * 50; rr = 60 + k * 14
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(46, 44, 56, 235), outline=(20, 18, 26, 255), width=8)
    return spr(im)


def wreck():
    """Broken fishing boat jammed on rocks, mast leaning, torn sail. Rocks drawn as part of it."""
    im = rgba(2600, 1700); d = ImageDraw.Draw(im)
    hull = [(300, 900), (1700, 700), (1900, 1100), (520, 1360)]
    d.polygon(hull, fill=(150, 64, 52)); d.line(hull + [hull[0]], fill=K, width=16, joint='curve')
    d.polygon([(900, 780), (1100, 760), (1060, 1000), (930, 1030)], fill=(30, 22, 26))                                    # hole
    d.line([(1000, 820), (1350, 100)], fill=(120, 84, 56), width=40); d.line([(1000, 820), (1350, 100)], fill=K, width=6)
    d.polygon([(1340, 140), (1700, 380), (1260, 520)], fill=(226, 218, 196), outline=K); d.line([(1340, 140), (1700, 380), (1260, 520), (1340, 140)], fill=K, width=10)
    for cx, cy, rx, ry in ((260, 1400, 420, 300), (1300, 1460, 700, 260), (2200, 1420, 420, 320), (1900, 1260, 260, 200), (700, 1520, 500, 200)):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(46, 44, 54), outline=K, width=14)
        d.arc([cx - rx * 0.8, cy - ry * 0.8, cx + rx * 0.4, cy + ry * 0.2], 190, 280, fill=(110, 112, 130), width=14)
    return spr(im)


def breaker(h_=900):
    """Big white breaking wave crest (curl + foam), drawn like the hits' toon water."""
    im = rgba(2400, h_); d = ImageDraw.Draw(im)
    pts = [(0, h_)] + [(x, h_ * (0.55 - 0.4 * math.sin(math.pi * x / 2400) ** 2) + 30 * math.sin(x / 70)) for x in range(0, 2401, 40)] + [(2400, h_)]
    d.polygon(pts, fill=(38, 96, 156)); d.line(pts[1:-1], fill=(236, 240, 250), width=60)
    for k in range(40):
        x = 200 + k * 52; y = h_ * (0.55 - 0.4 * math.sin(math.pi * x / 2400) ** 2) - 30
        d.ellipse([x - 50, y - 60, x + 50, y + 30], fill=(240, 244, 252))
    a = np.asarray(im).astype(np.float32); a[..., :3] *= (0.9 + 0.15 * noise(h_, 2400, 60, 3))[..., None]
    return spr(Image.fromarray(a.clip(0, 255).astype(np.uint8)))


def spoon(full=True):
    im = rgba(700, 200); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 80, 460, 120], 20, fill=(200, 204, 214), outline=K, width=8)
    d.ellipse([420, 30, 690, 170], fill=(214, 218, 228), outline=K, width=10)
    if full: d.ellipse([450, 55, 660, 140], fill=(236, 204, 96))
    return spr(im)


def locker():
    """Open wooden lifeboat locker: oil cans + canvas bags inside (plain, no labels)."""
    im = rgba(1400, 1500); d = ImageDraw.Draw(im)
    d.rectangle([40, 200, 1360, 1480], fill=(140, 92, 52), outline=K, width=16); d.rectangle([110, 270, 1290, 1400], fill=(60, 38, 24))
    d.polygon([(40, 200), (1360, 200), (1240, 20), (160, 20)], fill=(170, 116, 66), outline=K); d.line([(40, 200), (1360, 200), (1240, 20), (160, 20), (40, 200)], fill=K, width=14)
    for x in (180, 520, 860): d.rounded_rectangle([x, 820, x + 280, 1380], 30, fill=(70, 120, 90), outline=K, width=12); d.ellipse([x + 100, 770, x + 180, 840], fill=(40, 40, 46), outline=K, width=8)
    for x in (260, 700, 1060):
        d.ellipse([x - 140, 380, x + 140, 780], fill=(206, 184, 136), outline=K, width=12); d.line([(x, 300), (x, 400)], fill=(170, 140, 96), width=12)
    d.rectangle([110, 790, 1290, 812], fill=(120, 78, 44))
    return spr(im)


# ------------------------------------------------------------------ people
def rio(F, P, h=1.65, light=(1, 1, 1), angle=0.0, **pose):
    sp, anc = S.milo_sprite(S.COST['Lifeboat'], light=light, **pose); F.billboard(sp, anc, list(P), h, angle=angle)


def extra(F, kind, P, h=1.55, angle=0.0, tint=(1, 1, 1), **pose):
    sp, anc = S.extra_sprite(kind, **pose); F.billboard(sp, anc, list(P), h, angle=angle, tint=tint)


# ------------------------------------------------------------------ scenes
def storm_frame(cam, flash=0.0, lane=False):
    F = Frame(cam); pano = T_['storm_flash'] if flash > 0.5 else T_['storm']
    F.sky(pano, gain=1.0 + 0.4 * flash)
    t, s = T_['sea_lane' if lane else 'sea']; F.plane(t, [-200, 0, -200], [s, 0, 0], [0, 0, s], gain=1 + 0.6 * flash)
    for k, (wt, ws, wwid, whei) in enumerate(T_['ridges']):
        F.plane(wt, [-wwid / 2 + 9 * k, whei * 0.55, 150 - 30 * k], [ws, 0, 0], [0, -ws * 0.55, 0], gain=0.5 + 0.3 * flash)
    return F


def rain(F, n=2600, flash=0.0):
    r = np.random.default_rng(11); C = F.cam.C
    Q = np.c_[r.uniform(C[0] - 9, C[0] + 9, n), r.uniform(C[1] - 3, C[1] + 7, n), r.uniform(C[2] + 1.5, C[2] + 26, n)]
    F.streaks(Q, np.array([0.12, -0.75, 0.04]), (0.85, 0.9, 1.0), 0.4 + 0.3 * flash, 1.0)


def finish_storm(F, focus, ap, flash=0.0):
    x = F.post(focus, ap, fog_col=(0.12, 0.16, 0.28), fog_d=70, fog_max=0.55)
    x = x * np.asarray(NIGHT_TINT, np.float32) * (1 + 0.5 * flash)
    x = ricks_tone.grade(np.clip(x, 0, 1), 'storm', k=0.5)
    return ricks_tone.match_final(sb.finish(x, bloom=0.22, vig=0.2, warm=0.0, cool=0.03, grain=0.7), 'storm', k=0.45)


def finish_day(F, focus, ap, sun=(0.92, 0.05)):
    x = F.post(focus, ap, fog_col=(0.75, 0.84, 0.92), fog_d=120, fog_max=0.3)
    x = TS.sun_glow(x, sun, k=0.3)
    x = ricks_tone.grade(np.clip(x, 0, 1), 'day', k=0.6)
    return ricks_tone.match_final(sb.finish(x, bloom=0.12, vig=0.12, warm=0.03, cool=0.0, grain=0.6), 'day', k=0.5)


def lifeboat(items, F, cam, C, rowers=True, rio_pose=None, skipper=None, bags=1, rio_at=(0.6, 0.0), scared=False, oars=True):
    """Lifeboat centred at C, long axis along x. Hull front plane at z = C.z - 1.0 (camera side), people behind it."""
    C = np.asarray(C, float); add = lambda P, fn: items.append((np.asarray(P, float), fn))
    ht, ha = T_['hull']
    add(C + [0, 0, -1.3], lambda F: F.billboard(ht, ha, list(C + [0, -0.35, -1.0]), 1.35, facing=False))
    if rowers:
        for k, dx in enumerate((-2.6, -1.5, 1.7, 2.8)):
            pose = dict(arm_l=(-30, 0.8), arm_r=(-10, 0.8), expr='shocked' if scared and k < 2 else 'deadpan') if not (scared and k < 2) else dict(arm_l=(160, 0.8), arm_r=(20, 0.8), expr='shocked')
            add(C + [dx, 0, 0.1 + 0.15 * k], lambda F, dx=dx, pose=pose, k=k: extra(F, 'rower', C + [dx, -0.15, 0.1 + 0.15 * k], 1.45, angle=6 * math.sin(k), **pose))
    if skipper is not None:
        add(C + [-3.6, 0, 0.3], lambda F: extra(F, 'skipper', C + [-3.6, -0.1, 0.3], 1.6, **skipper))
    rp = rio_pose or dict(eyes='half', mouth='line')
    add(C + [rio_at[0], 0, rio_at[1]], lambda F: rio(F, C + [rio_at[0], -0.15, rio_at[1]], 1.6, **rp))
    for b in range(bags):
        P = C + [3.4 - b * 7.0, 0.35, -1.15]
        add(P + [0, 0, -0.2], lambda F, P=P: F.billboard(*T_['bag'], list(P), 0.62, facing=False))


def wreck_set(items, P=(6.0, 0.0, 38.0), h=9.0, fishers=True):
    P = np.asarray(P, float); items.append((P, lambda F: F.billboard(*T_['wreck'], list(P), h)))
    if fishers:
        for k, (dx, dy) in enumerate(((-1.2, 1.8), (-0.4, 2.1), (0.4, 2.4), (1.1, 2.7), (1.7, 3.1), (-1.8, 1.6))):
            kind = ('grey', 'navy', 'green', 'orange', 'red', 'teal')[k]
            items.append((P + [dx, 0, -0.3], lambda F, dx=dx, dy=dy, kind=kind: extra(F, kind, P + [dx, dy, -0.3], 1.2, arm_l=(150, 0.8), arm_r=(30, 0.8), expr='shocked')))


def draw(F, items):
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - F.cam.C)): fn(F)


# ------------------------------------------------------------------ shots (numbers = shot_list_v3)
def s01_hook():         # lightning flash on Rio's face, knife + oil bag; deadpan to camera
    cam = Cam([0.35, 1.35, -1.7], [0.1, 1.25, 2.0], -6, 46); F = storm_frame(cam, flash=1.0); items = []
    lifeboat(items, F, cam, [0, 0, 1.0], rowers=True, rio_pose=dict(eyes='half', mouth='line', look=0.0, arm_r=(20, 0.85), arm_l=(-20, 0.85)), bags=0, rio_at=(0.0, -0.2))
    items.append((np.array([0.5, 1.0, 0.6]), lambda F: F.billboard(*T_['bag_dry'], [0.48, 0.78, 0.7], 0.36, facing=False)))
    items.append((np.array([0.4, 1.1, 0.5]), lambda F: F.billboard(*T_['knife'], [0.36, 1.0, 0.66], 0.035, angle=-35, facing=False)))
    draw(F, items); rain(F, flash=1.0); return finish_storm(F, 1.6, 1.4, flash=1.0)


def s03_tie_bag():      # waist-up: Rio ties the bag over the side, rowers behind
    cam = Cam([0.9, 1.75, -2.6], [2.4, 1.1, 1.0], 3, 50); F = storm_frame(cam); items = []
    lifeboat(items, F, cam, [0, 0, 1.0], rio_pose=dict(eyes='half', mouth='line', look=0.3, arm_l=(-60, 0.8), arm_r=(-40, 0.85)), bags=1, rio_at=(2.6, -0.3))
    draw(F, items); rain(F); return finish_storm(F, 5.2, 0.9)


def s04_wreck():        # six fishermen on the wreck, breaker crashing behind
    cam = Cam([1.0, 2.2, 14.0], [6.0, 3.6, 38.0], -4, 50); F = storm_frame(cam); items = []
    items.append((np.array([6.0, 0, 44.0]), lambda F: F.billboard(*T_['breaker'], [6.0, -0.5, 44.0], 9.0)))
    wreck_set(items); draw(F, items); rain(F); return finish_storm(F, 25, 0.4)


def s06_captain():      # lifeboat captain screaming, finger at the wreck
    cam = Cam([-3.7, 1.75, -1.4], [-3.6, 1.55, 3.0], 5, 44); F = storm_frame(cam); items = []
    lifeboat(items, F, cam, [0, 0, 1.0], skipper=dict(arm_r=(10, 0.85), arm_l=(-120, 0.7), expr='angry'), bags=0, rio_at=(0.8, 0.0))
    draw(F, items); rain(F); return finish_storm(F, 2.4, 1.6)


def s09_yacht():        # steam yacht roars past, huge in frame, lifeboat rocking in its wake
    cam = Cam([-6.0, 1.2, -6.5], [3.0, 2.2, 10.0], -5, 58); F = storm_frame(cam); items = []
    items.append((np.array([4.0, 0, 12.0]), lambda F: F.billboard(*T_['smoke'], [7.5, 7.6, 12.0], 7.0)))
    items.append((np.array([3.0, 0, 11.5]), lambda F: F.billboard(*T_['yacht'], [3.0, -0.6, 11.5], 8.0, facing=False)))
    items.append((np.array([1.9, 0, 11.2]), lambda F: extra(F, 'yacht', [1.4, 2.0, 11.0], 1.5, arm_r=(40, 0.8), expr='smug')))
    lifeboat(items, F, cam, [-2.5, 0, 2.0], bags=1, rio_at=(0.6, 0.0))
    draw(F, items); rain(F); return finish_storm(F, 12, 0.5)


def s19_trail():        # high wide: glassy silver oil lane behind the lifeboat, rough sea around it
    cam = Cam([-2.0, 14.0, -10.0], [0.0, 0.0, 10.0], 0, 55); F = storm_frame(cam, lane=True); items = []
    lifeboat(items, F, cam, [0, 0, 14.0], bags=2, rio_at=(2.0, 0.0))
    wreck_set(items, P=(4.0, 0, 52.0), h=10.0)
    draw(F, items); rain(F, 1800); return finish_storm(F, 24, 0.3)


def s23_locker():       # bright day, lifeboat shed: Rio opens the locker, turns to camera
    cam = Cam([0.4, 1.5, -3.2], [0.2, 1.3, 2.0], 0, 48); F = Frame(cam); F.sky(DY.PANO); items = []
    gt, gs = T_['pond0']; F.plane(gt, [-14, 0, -14], [gs, 0, 0], [0, 0, gs])
    items.append((np.array([1.2, 0, 1.2]), lambda F: F.billboard(*T_['locker'], [1.25, 0, 1.3], 1.5, facing=False)))
    items.append((np.array([-0.6, 0, 0.9]), lambda F: rio(F, [-0.55, 0, 0.9], 1.65, eyes='open', mouth='line', look=-0.3, arm_r=(60, 0.85))))
    draw(F, items); return finish_day(F, 3.6, 1.2)


def s24_pond_spoon():   # sunny park pond, Rio tips one spoon of oil
    cam = Cam([0.0, 1.6, -5.2], [0.2, 0.6, 3.0], 2, 50); F = Frame(cam); F.sky(DY.PANO); items = []
    gt, gs = T_['pond1']; F.plane(gt, [-14, 0, -7.0], [gs, 0, 0], [0, 0, gs])
    for px, pz in ((-6, 9), (7, 12), (-9, 3)): items.append((np.array([px, 0, pz]), lambda F, px=px, pz=pz: F.billboard(*T_['tree'], [px, 0, pz], 6.0)))
    items.append((np.array([0.0, 0, -2.2]), lambda F: rio(F, [-0.3, 0, -2.2], 1.65, eyes='half', mouth='line', look=0.4, arm_r=(-10, 0.9))))
    items.append((np.array([0.6, 1.1, -2.3]), lambda F: F.billboard(*T_['spoon'], [0.62, 1.12, -2.3], 0.1, angle=20, facing=False)))
    draw(F, items); return finish_day(F, 3.2, 0.9)


def s33_end():          # dawn: soaked yacht captain on the half-sunk yacht, holding out his hands
    cam = Cam([-1.0, 2.0, -2.0], [1.2, 2.4, 8.0], 2, 50); F = Frame(cam); F.sky(T_['dawn']); items = []
    t, s = T_['sea']; F.plane(t, [-200, 0, -200], [s, 0, 0], [0, 0, s], gain=1.3)
    items.append((np.array([2.0, 0, 9.0]), lambda F: F.billboard(*T_['yacht'], [2.0, -2.4, 9.0], 8.0, angle=-14, facing=False)))
    items.append((np.array([1.2, 2.2, 8.6]), lambda F: extra(F, 'yacht', [1.0, 1.9, 8.4], 1.5, arm_l=(-150, 0.7), arm_r=(-30, 0.7), expr='shocked')))
    draw(F, items)
    r = np.random.default_rng(2); D = np.c_[r.uniform(0.6, 1.4, 60), r.uniform(1.6, 3.3, 60), np.full(60, 8.3)]
    F.streaks(D, np.array([0, -0.12, 0]), (0.8, 0.9, 1.0), 0.3)                                    # dripping water
    x = F.post(8.0, 0.6, fog_col=(0.7, 0.62, 0.66), fog_d=90, fog_max=0.35)
    x = TS.sun_glow(x, (0.1, 0.42), k=0.26, col=(1.0, 0.72, 0.5))
    x = ricks_tone.grade(np.clip(x, 0, 1), 'sunset', k=0.6)
    return ricks_tone.match_final(sb.finish(x, bloom=0.16, vig=0.14, warm=0.05, grain=0.6), 'sunset', k=0.5)


SHOTS = {'O01_hook_flash_face': s01_hook, 'O03_tie_bag': s03_tie_bag, 'O04_wreck_breaker': s04_wreck, 'O06_captain_screams': s06_captain,
         'O09_yacht_passes': s09_yacht, 'O19_silver_trail': s19_trail, 'O23_locker_day': s23_locker, 'O24_pond_spoon': s24_pond_spoon,
         'O33_end_yacht_captain': s33_end}


def dawn_pano(pw=2048, ph=1024):
    el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180; t = np.clip(el / 50, 0, 1)[:, None, None]
    sky = (np.asarray((1.0, 0.7, 0.5)) * (1 - t) + np.asarray((0.34, 0.42, 0.72)) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    sky[el < 0] = (0.4, 0.4, 0.5); return sky


def build():
    DY.build()
    T_['storm'] = S.pano_night(storm=True); T_['storm_flash'] = S.bolt(T_['storm'] * 1.25, az=8, el=34)
    T_['dawn'] = dawn_pano()
    T_['sea'] = storm_sea(); T_['sea_lane'] = storm_sea(smooth=(-3.0, 3.0))
    T_['ridges'] = [TS.wave_tex(320.0, 30.0, 0.06, 3, light=0.55, haze=0.2), TS.wave_tex(300.0, 16.0, 0.05, 6, light=0.6, haze=0.1)]
    T_['hull'] = lifeboat_hull(); T_['bag'] = oil_bag(); T_['bag_dry'] = oil_bag(False); T_['knife'] = knife()
    T_['yacht'] = yacht(); T_['smoke'] = smoke(); T_['wreck'] = wreck(); T_['breaker'] = breaker()
    T_['spoon'] = spoon(); T_['locker'] = locker(); T_['pond0'] = pond_tex(); T_['pond1'] = pond_tex(slick=0.0)
    T_['tree'] = DY.PALM if not hasattr(DY, 'TREE') else DY.TREE


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build(); ims = []
    for name in sys.argv[2:] or list(SHOTS):
        img = SHOTS[name]()
        if img.dtype != np.uint8: img = (np.clip(img, 0, 1) * 255).astype(np.uint8)
        cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        cv2.imwrite(os.path.join(out, 'oil_sheet.jpg'), cv2.cvtColor(np.hstack([cv2.resize(i, (360, 640), interpolation=cv2.INTER_AREA) for i in ims]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])

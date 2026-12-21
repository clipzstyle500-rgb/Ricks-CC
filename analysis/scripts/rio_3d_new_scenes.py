#!/usr/bin/env python3
"""Pilots' Short, new Ricks-style wide scenes (stills only, no words / logos anywhere).

N1 'airport stand': the airliner parked on the stand, a catering truck lifts the meal box up to the front door,
   orange cones, a yellow tug, terminal behind; Rio (captain) small in the foreground walking to the plane.
   -> fits shot 6 'same kitchen' (all food comes from one kitchen) or a new opener.
N2 'cabin aisle': looking down the aisle, rows of seats with passengers, sun through the windows, the attendant
   pushing a meal cart with a chicken tray and a pasta tray on top.
   -> fits shot 15 'most airlines keep the pilots' meals different'.
Run: python rio_3d_new_scenes.py OUTDIR [N1 N2 ...]
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, scene_builder as sb, ricks_tone, food
import rio_3d_cockpit as CP, rio_3d_galley as G
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise, pool

NAVY = (14, 44, 82); GOLD = (232, 190, 84)


def spr(im):
    t, arr = crop_sprite(im); return t, (arr.shape[1] / 2, arr.shape[0])          # anchor = bottom-centre of the cropped sprite
T_ = {}


# ---------------------------------------------------------------- N1 airport stand
def tarmac_tex(s=0.04, L=80.0, Wd=60.0):
    w, h = int(Wd / s), int(L / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.4, 0.42, 0.47)
    img *= (0.9 + 0.12 * noise(h, w, 40, 3) + 0.05 * noise(h, w, 6, 4))[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    px = lambda x: int((x + Wd / 2) / s); pz = lambda z: int((z + L / 2) / s)
    Y = (250, 204, 40)
    d.line([(px(-30), pz(-6.5)), (px(30), pz(-6.5))], fill=Y, width=int(0.25 / s))                   # stand lead-in line under the plane
    for zz in np.arange(-38, 40, 4): d.line([(px(-1.5), pz(zz)), (px(-1.5), pz(zz + 2))], fill=Y, width=int(0.2 / s))   # dashed line toward camera
    d.rectangle([px(-14), pz(-4.5), px(-1.5), pz(-4.2)], fill=(214, 60, 50))                        # red safety line
    for k in range(6): d.rectangle([px(4 + k * 1.2), pz(2), px(4.6 + k * 1.2), pz(6)], fill=(236, 236, 230))   # zebra crossing
    a = np.asarray(im).astype(np.float32); a[..., :3] = grit(a[..., :3] / 255, 0.05, 11) * 255
    return Tex(a.clip(0, 255).astype(np.uint8)), s


def terminal_tex(s=0.06, Wd=120.0, Hh=16.0):
    w, h = int(Wd / s), int(Hh / s); im = rgba(w, h, (226, 222, 210, 255)); d = ImageDraw.Draw(im)
    py = lambda y: int((Hh - y) / s)
    d.rectangle([0, py(14), w, py(4)], fill=(70, 140, 190), outline=K, width=6)                      # long glass front
    for x in range(0, w, int(3 / s)): d.line([(x, py(14)), (x, py(4))], fill=(40, 90, 130), width=5)
    d.rectangle([0, py(16), w, py(14)], fill=(240, 240, 236), outline=K, width=6)
    for x0 in (int(20 / s), int(70 / s)):                                                              # jet bridges (plain)
        d.rectangle([x0, py(7), x0 + int(9 / s), py(4.5)], fill=(200, 200, 196), outline=K, width=6)
    sky = np.asarray(im).astype(np.float32); sky[..., :3] = grit(sky[..., :3] / 255, 0.03, 12) * 255
    return Tex(sky.clip(0, 255).astype(np.uint8)), s


def grass_tex(s=0.08, Wd=140.0, L=8.0):
    w, h = int(Wd / s), int(L / s); img = np.zeros((h, w, 3), np.float32); img[:] = (0.38, 0.66, 0.3)
    img *= (0.88 + 0.2 * noise(h, w, 8, 5))[..., None]; return Tex(to_rgba(img)), s


def gear_sprite(h_m):
    """Landing gear leg + two wheels, h_m metres tall (anchor bottom-centre)."""
    im = rgba(500, 1000); d = ImageDraw.Draw(im)
    d.rectangle([215, 0, 285, 760], fill=(170, 176, 188), outline=K, width=12)
    for x in (130, 370): d.ellipse([x - 120, 760, x + 120, 1000], fill=(34, 34, 40), outline=K, width=12); d.ellipse([x - 45, 835, x + 45, 925], fill=(150, 154, 164))
    return spr(im)


def truck_sprite():
    """Catering truck seen from the side: blue cab, scissor lift, white box raised to door height, no text."""
    im = rgba(2400, 2200); d = ImageDraw.Draw(im); ol = 14
    d.rectangle([150, 1820, 2250, 1960], fill=(60, 64, 76), outline=K, width=ol)                      # chassis
    d.rounded_rectangle([1750, 1380, 2280, 1900], 60, fill=(40, 96, 176), outline=K, width=ol)         # cab (blue)
    d.polygon([(1900, 1430), (2200, 1430), (2240, 1640), (1900, 1640)], fill=(150, 210, 240), outline=K)   # cab window
    for x in (450, 1100, 1950): d.ellipse([x - 140, 1860, x + 140, 2140], fill=(30, 30, 36), outline=K, width=ol); d.ellipse([x - 55, 1945, x + 55, 2055], fill=(170, 174, 184))
    for k in range(3):                                                                                # scissor lift (black X's)
        y0, y1 = 1820 - k * 300, 1520 - k * 300
        d.line([(300, y0), (1500, y1)], fill=(30, 30, 34), width=34); d.line([(300, y1), (1500, y0)], fill=(30, 30, 34), width=34)
    d.rectangle([180, 160, 1650, 920], fill=(246, 246, 244), outline=K, width=ol)                     # meal box (white)
    d.rectangle([180, 760, 1650, 840], fill=(214, 60, 50))                                            # red stripe
    d.rectangle([180, 840, 1650, 880], fill=(40, 96, 176))
    d.rectangle([100, 900, 1730, 960], fill=(140, 146, 158), outline=K, width=10)                     # platform
    for x in (120, 1700): d.line([(x, 900), (x, 720)], fill=(250, 200, 40), width=18)                   # yellow rails
    d.line([(120, 720), (1700, 720)], fill=(250, 200, 40), width=18)
    return spr(im)


def tug_sprite():
    im = rgba(1200, 800); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 260, 1140, 640], 50, fill=(250, 196, 30), outline=K, width=14)
    d.rectangle([600, 60, 960, 300], fill=(150, 210, 240), outline=K, width=12); d.line([(600, 60), (960, 60)], fill=K, width=20)
    for x in (260, 940): d.ellipse([x - 130, 520, x + 130, 780], fill=(30, 30, 36), outline=K, width=12)
    d.rectangle([60, 400, 1140, 430], fill=K)
    return spr(im)


def cone_sprite():
    im = rgba(300, 420); d = ImageDraw.Draw(im)
    d.polygon([(150, 10), (250, 380), (50, 380)], fill=(250, 110, 30), outline=K); d.line([(150, 10), (250, 380), (50, 380), (150, 10)], fill=K, width=10)
    d.polygon([(118, 140), (182, 140), (204, 220), (96, 220)], fill=(250, 250, 250))
    d.rectangle([20, 370, 280, 410], fill=(250, 110, 30), outline=K, width=8)
    return spr(im)


def suitcase_sprite():
    im = rgba(400, 520); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 120, 360, 470], 40, fill=(40, 40, 46), outline=K, width=12)
    d.line([(200, 120), (200, 20)], fill=(120, 124, 134), width=18); d.line([(140, 20), (260, 20)], fill=(120, 124, 134), width=20)
    for x in (90, 310): d.ellipse([x - 30, 460, x + 30, 520], fill=K)
    return spr(im)


def render_n1(cam):
    CP.PROPS.clear(); F = Frame(cam); F.sky(CP.T_['pano'], gain=0.95)
    t, s = T_['terminal']; F.plane(t, [-60, 16, -46], [s, 0, 0], [0, -s, 0], gain=0.95)
    t, s = T_['grass']; F.plane(t, [-70, 0.0, -46], [s, 0, 0], [0, 0, s])
    t, s = T_['tarmac']; F.plane(t, [-30, 0.0, -40], [s, 0, 0], [0, 0, s])
    items = []
    add = lambda P, fn: items.append((np.asarray(P, float), fn))
    pt, anc = T_['plane']; hp = 9.0; sc = hp / pt.h; PP = np.array([5.0, 3.2, -8.0])                  # parked airliner (sprite centre anchor)
    add(PP + [0, 0, -0.5], lambda F: F.billboard(pt, anc, list(PP), hp, facing=False))
    for gx_px in (420, 1650):                                                                          # nose + main gear down to the ground
        gx = PP[0] + (gx_px - pt.w / 2) * sc; belly = PP[1] - (760 - pt.h / 2) * sc
        add([gx, 0, PP[2] + 0.1], lambda F, gx=gx, belly=belly: F.billboard(T_['gear'][0], T_['gear'][1], [gx, 0, PP[2] + 0.1], belly, facing=False))
    door_x = PP[0] + (730 - pt.w / 2) * sc
    add([door_x + 0.6, 0, -5.6], lambda F: F.billboard(T_['truck'][0], T_['truck'][1], [door_x + 0.6, 0, -5.6], 3.3, facing=False))
    add([-1.0, 0, -2.5], lambda F: F.billboard(T_['tug'][0], T_['tug'][1], [-1.0, 0, -2.5], 1.25))
    for cx, cz in ((-6.5, -3.2), (-4.2, -1.6), (2.8, -3.0), (6.0, -4.0)):
        add([cx, 0, cz], lambda F, cx=cx, cz=cz: F.billboard(T_['cone'][0], T_['cone'][1], [cx, 0, cz], 0.55))
    rio = dict(eyes='open', mouth='grin', look=-0.4, arm_l=(-100, 0.75, 0.2), arm_r=(-60, 0.7, 0.35))
    add([-2.3, 0, 2.2], lambda F: CP.person(F, 'Captain', rio, np.array([-2.3, 0, 2.2]), cam))
    add([-1.85, 0, 2.25], lambda F: F.billboard(T_['case'][0], T_['case'][1], [-1.85, 0, 2.25], 0.6))
    cop = dict(eyes='happy', mouth='smile', arm_l=(-110, 0.75), arm_r=(-70, 0.75))
    add([-0.9, 0, 0.4], lambda F: CP.person(F, 'Co-pilot', cop, np.array([-0.9, 0, 0.4]), cam))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    x = F.post(14.0, 0.25, fog_col=(0.78, 0.86, 0.98), fog_d=140, fog_max=0.35); pre = np.clip(x, 0, 1).copy()
    x = ricks_tone.grade(np.clip(x, 0, 1), 'day')
    y = ricks_tone.match_final(sb.finish(x, bloom=0.3, vig=0.16, warm=0.05, cool=0.0, grain=0.7), 'day')
    return CP.keep_props(cam, pre, CP.keep_navy(pre, y))


# ---------------------------------------------------------------- N2 cabin aisle
CX0, CX1, CYC, CZ0, CZ1 = -1.9, 1.9, 2.25, -16.0, 1.0
CREAM = (232, 230, 222); BIN = (240, 240, 236); FABRIC = (36, 92, 170); FABRIC_D = (26, 70, 136)


def cabin_side_tex(s=0.01):
    w, h = int((CZ1 - CZ0) / s), int(CYC / s); im = rgba(w, h, CREAM + (255,)); d = ImageDraw.Draw(im)
    pz = lambda z: int((z - CZ0) / s); py = lambda y: int((CYC - y) / s)
    d.rectangle([0, py(2.25), w, py(1.55)], fill=BIN, outline=K, width=6)                             # overhead bins
    for z in np.arange(CZ0, CZ1, 1.6): d.line([(pz(z), py(2.25)), (pz(z), py(1.55))], fill=(160, 154, 140), width=5); d.rounded_rectangle([pz(z + 0.65), py(1.66), pz(z + 0.95), py(1.6)], 6, fill=(150, 146, 136))
    d.rectangle([0, py(1.55), w, py(1.48)], fill=(70, 74, 86))                                        # passenger service units
    sunm = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sunm)
    for z in np.arange(CZ0 + 0.4, CZ1, 0.8):                                                          # oval windows with blue sky
        d.rounded_rectangle([pz(z), py(1.35), pz(z + 0.3), py(0.95)], 60, fill=(120, 190, 250), outline=K, width=7)
        d.rounded_rectangle([pz(z) + 8, py(1.35) + 8, pz(z + 0.3) - 8, py(1.15)], 50, fill=(170, 214, 252))
        ds.polygon([(pz(z - 0.1), py(0.95)), (pz(z + 0.4), py(0.95)), (pz(z + 0.8), py(0.2)), (pz(z + 0.2), py(0.2))], fill=120)   # sun patches below
    d.rectangle([0, py(0.25), w, py(0.0)], fill=(170, 160, 140))
    a = np.asarray(im).astype(np.float32); sp = np.asarray(sunm, np.float32)[..., None] / 255
    sp = cv2.GaussianBlur(sp[..., 0], (0, 0), 12)[..., None]; a[..., :3] *= 1 + 0.35 * sp * np.array((1.0, 0.9, 0.7))
    a[..., :3] = grit(a[..., :3] / 255, 0.03, 13) * 255
    return Tex(a.clip(0, 255).astype(np.uint8)), s


def cabin_ceiling_tex(s=0.01):
    w, h = int((CX1 - CX0) / s), int((CZ1 - CZ0) / s); im = rgba(w, h, (246, 246, 244, 255)); d = ImageDraw.Draw(im)
    px = lambda x: int((x - CX0) / s)
    d.rectangle([px(-0.25), 0, px(0.25), h], fill=(250, 246, 236))
    for x in (-0.3, 0.3): d.line([(px(x), 0), (px(x), h)], fill=(255, 248, 226), width=6)               # soft strip lights
    for z in range(0, h, int(1.6 / s)): d.line([(px(-0.9), z), (px(0.9), z)], fill=(214, 214, 214), width=4)   # panel joints
    return Tex(np.asarray(im).copy(), skin=True), s


def cabin_floor_tex(s=0.01):
    w, h = int((CX1 - CX0) / s), int((CZ1 - CZ0) / s); img = np.zeros((h, w, 3), np.float32); img[:] = (0.2, 0.26, 0.46)
    img *= (0.9 + 0.15 * noise(h, w, 20, 15))[..., None]
    xs = CX0 + (np.arange(w) + 0.5) * s; aisle = (np.abs(xs) < 0.32)[None, :, None]
    img = np.where(aisle, img * 0.7 + np.array((0.5, 0.16, 0.14)) * 0.3, img)                          # red aisle runner
    return Tex(to_rgba(img)), s


def cabin_back_tex(s=0.01):
    w, h = int((CX1 - CX0) / s), int(CYC / s); im = rgba(w, h, CREAM + (255,)); d = ImageDraw.Draw(im)
    px = lambda x: int((x - CX0) / s); py = lambda y: int((CYC - y) / s)
    d.rectangle([px(-0.5), py(2.0), px(0.5), py(0)], fill=(196, 72, 60), outline=K, width=8)           # red curtain to the galley
    for x in np.arange(-0.45, 0.5, 0.1): d.line([(px(x), py(2.0)), (px(x), py(0))], fill=(160, 50, 44), width=6)
    return _t(im), s


def _t(im): a = np.asarray(im).astype(np.float32); a[..., :3] = grit(a[..., :3] / 255, 0.03, 16) * 255; return Tex(a.clip(0, 255).astype(np.uint8))


def pax_seat_sprite():
    im = rgba(1000, 1400); d = ImageDraw.Draw(im)
    d.rounded_rectangle([120, 0, 880, 1000], 90, fill=FABRIC, outline=K, width=16)
    d.rounded_rectangle([200, 30, 800, 240], 50, fill=(236, 236, 240), outline=K, width=10)            # white head-rest cover
    d.rounded_rectangle([60, 880, 940, 1100], 60, fill=FABRIC_D, outline=K, width=14)
    for x in (30, 870): d.rounded_rectangle([x, 640, x + 100, 960], 30, fill=(70, 74, 86), outline=K, width=10)
    d.rectangle([200, 1090, 280, 1400], fill=(60, 62, 70)); d.rectangle([720, 1090, 800, 1400], fill=(60, 62, 70))
    return spr(im)


def cart_sprite():
    im = rgba(900, 1300); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 300, 840, 1200], 30, fill=(200, 206, 216), outline=K, width=16)
    for y in (420, 700, 980): d.rectangle([110, y, 790, y + 200], outline=(150, 156, 168), width=8)
    d.rectangle([60, 300, 840, 360], fill=(214, 60, 50))
    for x in (150, 750): d.ellipse([x - 50, 1180, x + 50, 1280], fill=K)
    return im


def render_n2(cam):
    CP.PROPS.clear(); F = Frame(cam); F.sky(CP.T_['pano'], gain=0.9)
    t, s = T_['cfloor']; F.plane(t, [CX0, 0, CZ0], [s, 0, 0], [0, 0, s], gain=0.95)
    t, s = T_['cceil']; F.plane(t, [CX0, CYC, CZ0], [s, 0, 0], [0, 0, s], gain=0.92)
    t, s = T_['cback']; F.plane(t, [CX0, CYC, CZ0], [s, 0, 0], [0, -s, 0], gain=0.85)
    t, s = T_['cside']; F.plane(t, [CX0, CYC, CZ0], [0, 0, s], [0, -s, 0]); F.plane(t, [CX1, CYC, CZ1], [0, 0, -s], [0, -s, 0])
    items = []; add = lambda P, fn: items.append((np.asarray(P, float), fn))
    r = np.random.default_rng(5); pax = ['Builder', 'Inventor', 'Office worker', 'Detective', 'Farmer', 'Sailor', 'Explorer', 'Traveller', 'Everyday']
    faces = [dict(eyes='open', mouth='smile'), dict(eyes='half', mouth='line'), dict(eyes='happy', mouth='grin'), dict(eyes='open', mouth='O'), dict(eyes='closed', mouth='line')]
    for z in np.arange(-2.4, -14.5, -1.05):
        for x in (-1.45, -0.95, 0.95, 1.45):
            P = np.array([x, 0.0, z]); add(P - [0, 0, 0.25], lambda F, P=P: F.billboard(T_['pseat'][0], T_['pseat'][1], list(P - [0, 0, 0.25]), 1.2))
            if r.random() < 0.62:
                c = pax[r.integers(0, len(pax))]; f = faces[r.integers(0, len(faces))]
                pose = dict(legs='sit', look=float(-np.sign(x) * 0.3), arm_l=(-112, 0.72, 0.22), arm_r=(-68, 0.72, 0.22), **f)
                add(P + [0, 0, 0.02], lambda F, c=c, pose=pose, P=P: CP.person(F, c, pose, P + [0, 0.32, 0.02], cam))
    # attendant behind the cart in the aisle, cart carries one chicken tray and one pasta tray
    cart = cart_sprite(); cw = cart.size[0]
    for k, kind in enumerate(('chicken', 'pasta')):
        pim = food.plate_img(kind, 400, 300); cart.alpha_composite(pim.resize((400, 300)), (40 + k * 420, 20))
    ct = spr(cart)
    att = dict(eyes='open', mouth='grin', look=0.0, arm_l=(-40, 0.6, 0.4), arm_r=(-140, 0.6, 0.4))
    add([0.0, 0, -3.3], lambda F: CP.person(F, 'Attendant', att, np.array([0.0, 0, -3.3]), cam))
    add([0.0, 0, -2.85], lambda F: F.billboard(ct[0], ct[1], [0.0, 0, -2.85], 1.05))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    x = F.post(3.2, 0.9, fog_col=(0.96, 0.92, 0.84), fog_d=40, fog_max=0.25); pre = np.clip(x, 0, 1).copy()
    x = ricks_tone.grade(np.clip(x, 0, 1), 'indoor warm')
    y = ricks_tone.match_final(sb.finish(x, bloom=0.35, vig=0.18, warm=0.05, cool=0.0, grain=0.7), 'indoor warm')
    return CP.keep_props(cam, pre, CP.keep_navy(pre, y))


def build():
    CP.build(); G.build(); T_['plane'] = G.T_['plane']
    import milo_3d_day as MD; T_['day'] = np.roll(MD.pano_day(), 2048, axis=1)   # seam turned away from the camera
    T_['tarmac'] = tarmac_tex(); T_['terminal'] = terminal_tex(); T_['grass'] = grass_tex()
    T_['gear'] = gear_sprite(2.4); T_['truck'] = truck_sprite(); T_['tug'] = tug_sprite(); T_['cone'] = cone_sprite(); T_['case'] = suitcase_sprite()
    T_['cside'] = cabin_side_tex(); T_['cceil'] = cabin_ceiling_tex(); T_['cfloor'] = cabin_floor_tex(); T_['cback'] = cabin_back_tex(); T_['pseat'] = pax_seat_sprite()


SHOTS = {
    'N1_airport_catering_truck': lambda: render_n1(Cam([-3.0, 1.5, 9.0], [-2.2, 2.6, -8.0], 0, 58)),
    'N2_cabin_aisle_cart': lambda: render_n2(Cam([0.0, 1.55, 0.6], [0.0, 1.05, -6.0], 0, 62)),
}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build(); ims = []
    for name in sys.argv[2:] or list(SHOTS):
        img = SHOTS[name](); img = (np.clip(img, 0, 1) * 255).astype(np.uint8) if img.max() <= 1.5 else np.clip(img, 0, 255).astype(np.uint8)
        img = __import__('ricks_match').u8(img); cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        cv2.imwrite(os.path.join(out, 'new_scenes_sheet.jpg'), cv2.cvtColor(np.hstack([cv2.resize(i, (540, 960)) for i in ims]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

#!/usr/bin/env python3
"""Pilots' meal story, set F/G: the airliner in the sky, the galley (plane kitchen), the two trays, the flight attendant.
Stills only. Re-uses the cockpit set (rio_3d_cockpit.py) for the attendant-in-cockpit shot. No words / logos anywhere.
    python rio_3d_galley.py OUTDIR [SHOT ...] -> stills + galley_sheet.jpg
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S, scene_builder as sb, ricks_tone, food
import rio_3d_cockpit as CP
from milo_3d_sets import K, rgba, crop_sprite, to_rgba, grit, noise
NAVY = (14, 44, 82); GOLD = (232, 190, 84); STEEL = (196, 202, 212); STEEL_D = (150, 156, 168)
GWALL = (64, 128, 150); WOOD = (182, 116, 62); MUSTARD = (226, 172, 56); OVEN = (206, 84, 52); COUNTER = (52, 150, 150)   # pass 2: Ricks-level colour


# ---------------------------------------------------------------- the airliner (side view, no logo, no name)
def plane_side():
    w, h = 3600, 1300; im = rgba(w, h); d = ImageDraw.Draw(im); ol = 14
    fy0, fy1 = 420, 760                                                                   # fuselage top / bottom
    d.polygon([(3000, fy0 + 20), (3420, 40), (3560, 40), (3480, fy0 + 60)], fill=NAVY, outline=K)   # tail fin (plain navy)
    d.line([(3000, fy0 + 20), (3420, 40), (3560, 40), (3480, fy0 + 60)], fill=K, width=ol)
    d.polygon([(3100, fy0 + 150), (3500, fy0 + 90), (3560, fy0 + 120), (3260, fy0 + 210)], fill=(170, 176, 188), outline=K)   # tail plane
    body = [(260, fy0 + 40)]                                                              # rounded nose -> straight -> tapered tail
    for i in range(21):
        a = math.pi / 2 + i * math.pi / 20; body.append((260 + 230 * math.cos(a) * 1.0, (fy0 + fy1) / 2 - (fy1 - fy0) / 2 * math.sin(a) * -1))
    body = [(260 + 240 * math.cos(math.pi / 2 + i * math.pi / 20), (fy0 + fy1) / 2 - (fy1 - fy0) / 2 * math.sin(math.pi / 2 + i * math.pi / 20)) for i in range(21)]
    body += [(3000, fy1 - 20), (3520, fy0 + 140), (3540, fy0 + 70), (3000, fy0)]
    d.polygon(body, fill=(246, 247, 250)); d.line(body + [body[0]], fill=K, width=ol, joint='curve')
    d.polygon([(30, 650), (3000, 650), (3000, fy1 - 20), (260, fy1)] if False else [(60, 640), (3100, 640), (3060, 700), (120, 700)], fill=NAVY)   # belly stripe
    d.line([(90, 628), (3130, 628)], fill=GOLD, width=12)
    for x in range(560, 2900, 70): d.rounded_rectangle([x, 520, x + 34, 566], 12, fill=(60, 80, 110), outline=K, width=5)   # cabin windows
    for x in (700, 2500): d.rounded_rectangle([x, 500, x + 60, 700], 10, outline=(120, 126, 140), width=6)              # doors
    d.polygon([(70, 520), (170, 480), (250, 480), (250, 540), (90, 545)], fill=(50, 70, 100), outline=K)                 # cockpit windows
    d.line([(170, 480), (180, 540)], fill=K, width=8)
    d.polygon([(1250, 690), (1750, 690), (2150, 1080), (2030, 1100)], fill=(180, 186, 198), outline=K)                   # wing (swept, seen from the side)
    d.line([(1250, 690), (1750, 690), (2150, 1080), (2030, 1100), (1250, 690)], fill=K, width=ol)
    d.rounded_rectangle([1380, 760, 1800, 930], 80, fill=(214, 218, 226), outline=K, width=ol)                        # engine
    d.ellipse([1360, 760, 1460, 930], fill=(60, 64, 76), outline=K, width=ol)
    d.rectangle([1520, 700, 1600, 770], fill=(180, 186, 198), outline=K, width=8)                                     # pylon
    a = np.asarray(im).astype(np.float32); al = a[..., 3].copy(); rgb = a[..., :3] / 255
    yy = np.linspace(0, 1, h)[:, None, None]; rgb *= np.clip(1.08 - 0.3 * np.clip((yy - 0.42) / 0.2, 0, 1), 0.78, 1.08)   # round belly shade
    return Tex(to_rgba(np.clip(rgb, 0, 1.2), al), skin=True), (w / 2, h / 2)          # white/grey/black parts kept out of the grade


def contrail(x, P0, P1, cam, width=26):
    p0, z0 = cam.proj(np.asarray(P0, float)); p1, z1 = cam.proj(np.asarray(P1, float))
    if z0 <= 0 or z1 <= 0: return x
    ov = np.zeros((H, W), np.float32)
    for k in range(10):
        t = k / 9; q = p0 * (1 - t) + p1 * t
        cv2.circle(ov, (int(q[0]), int(q[1])), int(width * (0.6 + 0.8 * t)), 1.0 - 0.8 * t, -1, cv2.LINE_AA)
    ov = cv2.GaussianBlur(ov, (0, 0), 14)
    return x * (1 - 0.7 * ov[..., None]) + 0.7 * ov[..., None] * np.asarray((1, 1, 1), np.float32)


def speed_lines(x, n=30, seed=2, amt=0.35, angle=0.0):
    r = np.random.default_rng(seed); ov = np.zeros((H, W), np.float32); ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for _ in range(n):
        cx, cy = r.uniform(-200, W + 200), r.uniform(0.1, 0.9) * H; L = r.uniform(250, 700)
        cv2.line(ov, (int(cx), int(cy)), (int(cx + ca * L), int(cy + sa * L)), 1.0, int(r.uniform(2, 5)), cv2.LINE_AA)
    return x * (1 - amt * ov[..., None]) + amt * ov[..., None]


def render_sky(cam, angle=0.0, alarm=False, speed=0.0):
    F = Frame(cam); F.sky(T_['sky'], gain=0.84)                                                       # clean blue sky, sun out of frame (pass 2: deeper, never white)
    t, anc = T_['plane']; F.billboard(t, anc, [0, 0, 0], 4.6, angle=angle, gain=0.9, facing=True)
    x = F.post(40.0, 0.2, fog_col=(0.85, 0.9, 1.0), fog_d=900, fog_max=0.0)
    if not alarm: x = contrail(x, [-6.4, 0.6, 0.1], [-22.0, 1.4, 0.1], cam, width=18)
    if speed: x = speed_lines(x, amt=speed, angle=-angle)
    if alarm:                                                                                          # red alarm wash + shake blur
        x = x * np.asarray((1.06, 0.92, 0.9), np.float32)
        k = np.zeros((1, 9), np.float32); k[0, :] = 1 / 9; x = cv2.filter2D(x, -1, k)
        x = np.clip((x - 0.5) * 1.2 + 0.45, 0, 1)                                                    # punchier: danger shot
    # open sky: the scene grade pulls a frame that is all sky to grey-purple, so only the finish (bloom, vignette, grain) here
    x = np.clip(x, 0, 1); sat = x.mean(2, keepdims=True); x = np.clip(sat + (x - sat) * 1.35, 0, 1)   # richer blue
    return sb.finish(np.clip(x * 0.95, 0, 1), bloom=0.2, vig=0.12, warm=0.03, cool=0.0, grain=0.6)


# ---------------------------------------------------------------- galley (plane kitchen)
GX0, GX1, GZ0, GZ1, GYC = -1.6, 1.6, -2.8, 0.0, 2.1       # back wall at z=0 (camera looks +z)


def galley_wall_tex(s=0.003):
    """Back wall: steel trolley carts in bays at the bottom, ovens + coffee makers above the counter, latched lockers on top."""
    w, h = int((GX1 - GX0) / s), int(GYC / s)
    im = rgba(w, h, GWALL + (255,)); d = ImageDraw.Draw(im); px = lambda x: int((x - GX0) / s); py = lambda y: int((GYC - y) / s)
    for k, x in enumerate(np.arange(-1.5, 1.5, 0.5)):                                                 # trolley carts
        x0, x1 = px(x + 0.03), px(x + 0.47); d.rectangle([x0, py(0.95), x1, py(0.0)], fill=STEEL, outline=K, width=7)
        d.rectangle([x0 + 10, py(0.9), x1 - 10, py(0.82)], fill=STEEL_D)
        d.rounded_rectangle([(x0 + x1) // 2 - 40, py(0.62), (x0 + x1) // 2 + 40, py(0.56)], 8, fill=(100, 106, 118), outline=K, width=4)   # latch
        d.rectangle([x0 + 10, py(0.08), x1 - 10, py(0.04)], fill=(200, 60, 60) if k % 2 else (60, 64, 76))   # brake pedal strip
    d.rectangle([0, py(1.04), w, py(0.95)], fill=WOOD, outline=K, width=7)                             # counter (warm wood)
    for k, x in enumerate(np.arange(-1.5, 1.5, 0.6)):                                                 # ovens / coffee makers
        x0, x1 = px(x + 0.04), px(x + 0.56)
        d.rectangle([x0, py(1.55), x1, py(1.06)], fill=OVEN if k % 2 == 0 else (230, 230, 226), outline=K, width=7)
        if k % 2 == 0:
            d.rounded_rectangle([x0 + 20, py(1.48), x1 - 20, py(1.16)], 14, fill=(40, 36, 40), outline=K, width=6)   # oven window, warm glow
            d.rounded_rectangle([x0 + 34, py(1.44), x1 - 34, py(1.2)], 10, fill=(255, 170, 70))
            d.line([(x0 + 30, py(1.13)), (x1 - 30, py(1.13))], fill=K, width=10)
        else:
            cx = (x0 + x1) // 2; d.polygon([(cx - 70, py(1.32)), (cx + 70, py(1.32)), (cx + 55, py(1.1)), (cx - 55, py(1.1))], fill=(240, 240, 244), outline=K)   # coffee pot
            d.rectangle([cx - 60, py(1.36), cx + 60, py(1.32)], fill=(60, 60, 66)); d.rectangle([cx - 45, py(1.28), cx + 45, py(1.14)], fill=(110, 66, 40))
            for j in (-1, 1): d.ellipse([cx + j * 150 - 14, py(1.5) - 14, cx + j * 150 + 14, py(1.5) + 14], fill=(120, 230, 120) if j < 0 else (250, 190, 70))
    for x in np.arange(-1.5, 1.5, 0.375):                                                             # top lockers
        x0, x1 = px(x + 0.02), px(x + 0.355); d.rectangle([x0, py(2.0), x1, py(1.6)], fill=MUSTARD, outline=K, width=6)
        d.rounded_rectangle([(x0 + x1) // 2 - 24, py(1.68), (x0 + x1) // 2 + 24, py(1.63)], 6, fill=(200, 60, 60), outline=K, width=3)
    shade = (0.86 + 0.14 * np.linspace(1, 0, h))[:, None, None]
    return CP._tex(im, 0.008, 11, shade), s


def galley_floor_tex(s=0.004):
    w, h = int((GX1 - GX0) / s), int((GZ1 - GZ0) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = (0.88, 0.84, 0.74); q = int(0.3 / s)                 # red / cream checker lino
    for y in range(0, h, q):
        for x in range(0, w, q):
            if ((x // q) + (y // q)) % 2: img[y:y + q, x:x + q] = (0.72, 0.24, 0.2)
    return Tex(to_rgba(img * (0.94 + 0.1 * noise(h, w, 20, 3)[..., None]))), s


def galley_ceil_tex(s=0.004):
    w, h = int((GX1 - GX0) / s), int((GZ1 - GZ0) / s); im = rgba(w, h, (238, 234, 222, 255)); d = ImageDraw.Draw(im)
    for x in range(0, w, int(0.8 / s)): d.line([(x, 0), (x, h)], fill=(200, 196, 184), width=4)
    d.rectangle([int(1.2 / s), int(0.6 / s), int(2.0 / s), int(2.2 / s)], fill=(255, 250, 230), outline=(200, 196, 184), width=4)   # light panel
    return CP._tex(im, 0.006, 13), s


def galley_side_tex(s=0.004):
    w, h = int((GZ1 - GZ0) / s), int(GYC / s)
    im = rgba(w, h, GWALL + (255,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([int(0.3 / s), int(0.5 / s), int(0.62 / s), int(0.85 / s)], 40, fill=(150, 190, 230), outline=K, width=6)   # small round window
    return CP._tex(im, 0.008, 12), s


def render_galley(cam, att_pose, att_P=(0.3, 0, -0.55), trays_on_counter=True, focus=1.5, ap=1.2):
    CP.PROPS.clear(); F = Frame(cam); F.sky(T_['pano'])
    t, s = T_['gwall']; F.plane(t, [GX0, GYC, GZ1], [s, 0, 0], [0, -s, 0])
    t, s = T_['gfloor']; F.plane(t, [GX0, 0, GZ0], [s, 0, 0], [0, 0, s])
    t, s = T_['gceil']; F.plane(t, [GX0, GYC, GZ0], [s, 0, 0], [0, 0, s])                          # ceiling (light cream panels)
    t, s = T_['gside']; F.plane(t, [GX0, GYC, GZ0], [0, 0, s], [0, -s, 0], gain=0.9); F.plane(t, [GX1, GYC, GZ1], [0, 0, -s], [0, -s, 0], gain=0.9)
    if trays_on_counter:                                                                               # trays waiting on the counter
        for x, kind in ((-0.85, 'chicken'), (-0.2, 'pasta')):
            img = food.plate_img(kind, 600); tx = Tex(np.asarray(img)); CP.PROPS.append((Tex(np.dstack([np.full(np.asarray(img).shape[:2] + (3,), 255, np.uint8), np.asarray(img)[..., 3]])), (300, img.size[1]), [x, 1.03, -0.12], 0.33))
            F.billboard(tx, (300, img.size[1]), [x, 1.03, -0.12], 0.33)
    CP.person(F, 'Attendant', att_pose, np.asarray(att_P, float), cam)
    x = F.post(focus, ap, fog_col=(0.85, 0.9, 1.0), fog_d=400, fog_max=0.0); pre = np.clip(x, 0, 1).copy()
    x = ricks_tone.grade(np.clip(x, 0, 1), 'indoor cool')
    y = ricks_tone.match_final(sb.finish(x, bloom=0.35, vig=0.16, warm=0.03, cool=0.0, grain=0.7), 'indoor cool')
    return CP.keep_props(cam, pre, CP.keep_navy(pre, y))


def counter_bg():
    """Top view of the galley counter: teal laminate with a warm wood edge, soft light from the top-left."""
    BG = np.zeros((H, W, 3), np.float32); BG[:] = np.asarray(COUNTER, np.float32) / 255
    BG *= (0.95 + 0.07 * noise(H, W, 60, 5) + 0.03 * noise(H, W, 6, 6))[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); BG *= (1.12 - 0.22 * np.hypot(xx / W, yy / H) / 1.4)[..., None]
    BG[:, :70] = np.asarray(WOOD, np.float32) / 255; BG[:, 70:78] = 0.06                         # wood edge strip on the left
    for y in range(0, H, 480): cv2.line(BG, (78, y), (W, y), (0.16, 0.42, 0.44), 3)
    return BG


def render_trays_top():
    """Shot 7 'same trays': two identical trays side by side, seen from straight above on the steel counter."""
    BG = counter_bg()
    out = (BG * 255).astype(np.uint8); im = Image.fromarray(out).convert('RGBA')
    for k in range(2):                                                                               # identical trays, top-down
        p = food.plate_img('chicken', 900, 640); p = p.rotate(0, expand=True)
        im.alpha_composite(p, (90, 220 + k * 820))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    x = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    return (sb.finish(x, bloom=0.25, vig=0.2, warm=0.04, cool=0.0, grain=0.6) * (255 if False else 1))


# ---------------------------------------------------------------- shots
T_ = {}


def build():
    CP.build(); T_['pano'] = CP.T_['pano']; T_['pano_r'] = CP.T_['pano_r']
    import milo_3d_day as MD; sky = MD.pano_day(); hz = sky.shape[0] // 2; ph, pw = sky.shape[:2]
    sea = np.zeros((ph - hz, pw, 3), np.float32); sea[:] = (0.84, 0.89, 0.97)                     # soft cloud sea: no hard blobs
    sea += (0.12 * noise(ph - hz, pw, 90, 21) + 0.05 * noise(ph - hz, pw, 25, 22))[..., None] * np.asarray((1, 1, 0.6), np.float32)
    sea[:30] = sea[:30] * 0.4 + np.asarray((0.78, 0.86, 0.97), np.float32) * 0.6; sky[hz:] = np.clip(sea, 0, 1.05); T_['sky'] = sky
    T_['plane'] = plane_side()
    T_['gceil'] = galley_ceil_tex(); T_['gwall'] = galley_wall_tex(); T_['gfloor'] = galley_floor_tex(); T_['gside'] = galley_side_tex()


TRAY_ARMS = dict(arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3))
SHOTS = {
    'F1_plane_past_sun': lambda: render_sky(Cam([-2.0, -4.0, -34.0], [-0.5, 1.6, 0.0], -5, 40), angle=4.0),                 # shot 5 'same plane'
    'F2_plane_nose_down': lambda: render_sky(Cam([1.5, 3.0, -32.0], [0.0, -0.3, 0.0], 8, 42), angle=22.0, alarm=True, speed=0.3),   # shots 2 / 14
    'G1_galley_attendant': lambda: render_galley(Cam([0.2, 1.3, -2.6], [0.0, 1.0, 0.0], 0, 56),
                                                 dict(mouth='smile', eyes='open', arm_l=(-120, 0.72), arm_r=(10, 0.8, 0.1))),     # shot 6 'same kitchen'
    'G2_same_trays_top': lambda: render_trays_top(),                                                                             # shot 7 'same trays'
    'E5_attendant_brings_tray': lambda: CP.render(Cam([-0.12, 1.32, 1.45], [-0.22, 1.08, 0.0], 0, 62), view='reverse', focus=1.2, ap=1.2,
                                                  rio=dict(legs='sit', eyes='wide', mouth='grin', **CP.SIT_ARMS), cop=None,
                                                  extra=('Attendant', dict(mouth='smile', hold='tray_chicken', **TRAY_ARMS), (-0.02, 0.0, -0.5))),   # shot 15
}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); build(); ims = []
    for name in (sys.argv[2:] or list(SHOTS)):
        img = SHOTS[name](); img = np.clip(img * (255 if img.max() <= 1.5 else 1), 0, 255).astype(np.uint8)
        img = __import__('ricks_match').u8(img); cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        cv2.imwrite(os.path.join(out, 'galley_sheet.jpg'), cv2.cvtColor(np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims]), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

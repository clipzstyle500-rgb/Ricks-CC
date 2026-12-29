#!/usr/bin/env python3
"""Pilots' Short, last cockpit stills: smelly chicken, sick Rio, co-pilot thumbs up, alarm, wink ending.
Effects (sweat drops, stink lines, fly, wink) are drawn on the character sprite itself, so they sit in 3D with him.
Run: python rio_3d_cockpit_fx.py OUT [SHOT ...]   (stills only)"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cam3d import Cam, Tex, W, H
import milo_3d_sets as S
import rio_3d_cockpit as CP

K = (16, 16, 20)
SWEAT = (120, 190, 245)
STINK = (120, 176, 60)


def face_box(a):
    """Bounding box of the white face in a straight-alpha sprite (top half only)."""
    top = a[: a.shape[0] // 2]; c = top[..., :3].astype(np.int16)
    m = (c.min(2) > 236) & ((c.max(2) - c.min(2)) < 12) & (top[..., 3] > 200)
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min(), xs.max(), ys.max()


def unpremul(t):
    p = t.pyr[0].astype(np.float32); a = p[..., 3:4] / 255
    rgb = np.where(a > 0, p[..., :3] / np.maximum(a, 1e-3), 0)
    return np.concatenate([rgb, p[..., 3:4]], 2).clip(0, 255).astype(np.uint8)


def drop(d, x, y, r, col=SWEAT):
    d.polygon([(x, y - r * 2.1), (x - r * 0.9, y - r * 0.2), (x + r * 0.9, y - r * 0.2)], fill=col)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=K, width=max(2, int(r * 0.18)))
    d.line([(x, y - r * 2.1), (x - r * 0.95, y - r * 0.1)], fill=K, width=max(2, int(r * 0.18)))
    d.line([(x, y - r * 2.1), (x + r * 0.95, y - r * 0.1)], fill=K, width=max(2, int(r * 0.18)))
    d.ellipse([x - r * 0.45, y - r * 0.5, x - r * 0.05, y - r * 0.05], fill=(240, 250, 255))


def wavy(d, x, y0, y1, amp, w, col, ph=0.0):
    pts = [(x + amp * math.sin(ph + (y0 - y) / (y0 - y1) * 2.4 * math.pi), y) for y in np.linspace(y0, y1, 40)]
    d.line(pts, fill=K, width=w + 6, joint='curve'); d.line(pts, fill=col, width=w, joint='curve')


def fly(d, x, y, s):
    for k in (-1, 1): d.ellipse([x + k * s * 0.2 - s * 0.55, y - s * 0.95, x + k * s * 0.2 + s * 0.15 if k < 0 else x + k * s * 0.2 + s * 0.55, y - s * 0.1], fill=(225, 238, 250), outline=K, width=3)
    d.ellipse([x - s * 0.42, y - s * 0.3, x + s * 0.42, y + s * 0.3], fill=(40, 44, 40), outline=K, width=3)
    d.ellipse([x + s * 0.25, y - s * 0.25, x + s * 0.6, y + s * 0.1], fill=(150, 30, 30), outline=K, width=2)
    for i in range(3): d.arc([x - s * 1.6 - i * s * 0.4, y - s * 0.7, x - s * 0.7 - i * s * 0.4, y + s * 0.7], 120, 240, fill=K, width=3)   # buzz path


def fx_sprite(costume, pose, light, fx, ph=0.0):
    """Character sprite with drawn effects. Returns (Tex, anchor, mask Tex or None)."""
    spr, anc = S.milo_sprite(costume, light=light, **pose); key = S.LAST_KEY[0]
    mask = S.PROP_MASK.get(key)
    a = unpremul(spr); D = S.MILO_D
    ma = np.zeros(a.shape[:2], np.uint8) if mask is None else mask.pyr[0][..., 3].copy()
    if 'wink' in fx:                                           # one eye shut: erase the left eye blob, draw a bold closed-eye curve there
        x0, y0, x1, y1 = face_box(a); a = a.copy()
        dark = ((a[..., :3].max(2) < 70) & (a[..., 3] > 200)).astype(np.uint8)
        dark[:y0 + (y1 - y0) // 5] = 0; dark[y0 + 3 * (y1 - y0) // 4:] = 0; fw0 = x1 - x0; dark[:, :max(0, x0 - fw0 // 4)] = 0; dark[:, x1 + fw0 // 4:] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(dark)
        blobs = [st[k] for k in range(1, n) if st[k][4] > 200 and 0.8 < st[k][3] / max(st[k][2], 1) < 3.0]   # tall ovals = eyes
        blobs = sorted(blobs, key=lambda b: -b[4])[:2]
        if len(blobs) == 2:
            bx, by, bw, bh, _ = min(blobs, key=lambda b: b[0]); pad = int(bw * 0.25)
            a[by - pad:by + bh + pad, bx - pad:bx + bw + pad, :3] = np.where(dark[by - pad:by + bh + pad, bx - pad:bx + bw + pad, None] > 0, 250, a[by - pad:by + bh + pad, bx - pad:bx + bw + pad, :3])
            im0 = Image.fromarray(a); dd = ImageDraw.Draw(im0); cx, cy = bx + bw / 2, by + bh * 0.55; rw = bw * 1.0
            dd.arc([cx - rw, cy - rw * 0.55, cx + rw, cy + rw * 0.9], 200, 340, fill=K, width=max(6, int(bw * 0.38)))
            a = np.asarray(im0).copy()
    im = Image.fromarray(a)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)   # effects layer: its alpha is also the keep-colour mask
    class _N:                                                              # mask follows the drawn shapes only
        def __getattr__(self, n): return lambda *a, **k: None
    dm = _N()
    if 'sweat' in fx:
        x0, y0, x1, y1 = face_box(a); fw, fh = x1 - x0, y1 - y0
        for (u, v, r) in ((1.04, 0.28, 0.07), (1.12, 0.55, 0.055), (-0.1, 0.4, 0.06), (0.86, 0.12, 0.045)):
            drop(d, x0 + u * fw, y0 + v * fh, r * D); dm.ellipse([x0 + u * fw - r * D * 1.2, y0 + v * fh - r * D * 2.3, x0 + u * fw + r * D * 1.2, y0 + v * fh + r * D * 1.2], fill=255)
        # queasy green under the eyes, small and soft (face stays white)
        g = Image.new('L', im.size, 0); dg = ImageDraw.Draw(g)
        for u in (0.3, 0.7): dg.ellipse([x0 + u * fw - fw * 0.13, y0 + fh * 0.62, x0 + u * fw + fw * 0.13, y0 + fh * 0.74], fill=70)
        ga = np.asarray(g, np.float32)[..., None] / 255; ga = cv2.GaussianBlur(ga, (0, 0), D * 0.02)[..., None]
        arr = np.asarray(im).astype(np.float32); arr[..., :3] = arr[..., :3] * (1 - ga) + np.array((170, 214, 150)) * ga; im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    if 'stink' in fx and mask is not None:                    # bad chicken: olive tint on the meat, green stink lines, a fly
        arr = np.asarray(im).astype(np.float32); m = ma > 128; c = arr[..., :3]
        meat = m & (c[..., 0] > c[..., 1] + 25) & (c[..., 1] > c[..., 2])
        arr[..., :3][meat] = arr[..., :3][meat] * 0.5 + np.array((112, 130, 50)) * 0.5
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        ys, xs = np.nonzero(m); bx0, by0, bx1 = xs.min(), ys.min(), xs.max()
        my, mx = np.nonzero(meat); top = my.min() if len(my) else by0; cxm = mx.mean() if len(mx) else (bx0 + bx1) / 2
        for i, dx in enumerate((-0.2, 0.0, 0.2)):
            x = cxm + dx * D * 0.9; y0s = top - D * 0.02; y1s = top - D * (0.5 if i == 1 else 0.38)
            wavy(d, x, y0s, y1s, D * 0.05, int(D * 0.028), STINK, ph=i + ph); dm.rectangle([x - D * 0.1, y1s - 8, x + D * 0.1, y0s + 8], fill=255)
        fx_, fy_ = cxm + D * (0.38 * math.cos(ph * 0.7) - 0.05), top - D * (0.3 + 0.12 * math.sin(ph * 1.1)); fly(d, fx_, fy_, D * 0.09); dm.ellipse([fx_ - D * 0.3, fy_ - D * 0.15, fx_ + D * 0.1, fy_ + D * 0.1], fill=255)
    im.alpha_composite(L); a = np.asarray(im)
    ma = np.maximum(ma, np.asarray(L)[..., 3])
    t = Tex(a, levels=5, skin=True, keep_col=costume.get('hair_col'))
    mt = Tex(np.dstack([np.full(a.shape[:2] + (3,), 255, np.uint8), ma])) if ma.max() > 0 else None
    return t, anc, mt


def person(F, costume, pose, P, cam, light=(1, 1, 1)):
    pose = dict(pose); fx = pose.pop('fx', ()); ph = pose.pop('ph', 0.0); dy = pose.pop('dy', 0.0)
    ref, _ = S.milo_sprite(S.COST[costume], light=light)
    if fx:
        S.milo_sprite(S.COST[costume], light=light, **pose); ck = (S.LAST_KEY[0], tuple(fx), round(ph, 1))
        if ck not in _FXC:
            _FXC[ck] = fx_sprite(S.COST[costume], pose, light, fx, ph)
            if len(_FXC) > 40: _FXC.pop(next(iter(_FXC)))
        t, anc, mt = _FXC[ck]
    else:
        t, anc = S.milo_sprite(S.COST[costume], light=light, **pose); key = S.LAST_KEY[0]; mt = S.PROP_MASK.get(key)
    P = np.asarray(P, float) + [0, dy, 0]
    h = CP.STAND_H * t.h / ref.h
    F.billboard(t, anc, list(P), h); __import__('ricks_light').add_char(t, anc, P, h, cam)
    if mt is not None: CP.PROPS.append((mt, anc, list(P), h))


_FXC = {}
CP.person = person


def alarm_light(img, strength=1.0):
    """Red warning light: whole cockpit washed red, brightest from the top, a glowing lamp, dark corners."""
    x = img.astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = np.exp(-yy / (H * 0.55))[..., None]
    lum = x.mean(2, keepdims=True)
    red = np.concatenate([lum * 1.25 + 0.08, lum * 0.42, lum * 0.42], 2)
    x = x * (1 - 0.62 * strength) + red * 0.62 * strength + top * np.array((0.32, 0.02, 0.02)) * strength
    lamp = np.zeros((H, W), np.float32); cv2.circle(lamp, (W // 2, int(H * 0.06)), 70, 1.0, -1); lamp = cv2.GaussianBlur(lamp, (0, 0), 90)
    x = x + lamp[..., None] * np.array((1.0, 0.25, 0.2)) * 0.9
    r = np.hypot((xx - W / 2) / (W * 0.62), (yy - H / 2) / (H * 0.62)); x *= (1 - 0.45 * np.clip(r - 0.45, 0, 1))[..., None]
    src = img.astype(np.float32) / 255                          # Rio's green hair stays green under the red light
    hm = ((src[..., 1] > src[..., 0] + 0.08) & (src[..., 1] > src[..., 2] + 0.06)).astype(np.float32)
    hm = cv2.GaussianBlur(hm, (0, 0), 1.5)[..., None]
    hair = np.clip(src * np.array((1.05, 1.25, 0.95)) * 0.95 + np.array((0.06, 0.0, 0.0)), 0, 1)
    x = x * (1 - hm) + hair * hm
    out = (x.clip(0, 1) * 255).astype(np.uint8)
    o = Image.fromarray(out); d = ImageDraw.Draw(o)          # the lamp itself + light rays (no text)
    cx, cy = W // 2, int(H * 0.06)
    d.rounded_rectangle([cx - 60, cy - 26, cx + 60, cy + 26], radius=16, fill=(255, 70, 60), outline=K, width=6)
    d.ellipse([cx - 30, cy - 16, cx - 6, cy - 4], fill=(255, 200, 190))
    for k in (-1, 1):
        for j in range(3): d.line([(cx + k * (80 + j * 10), cy - 30 + j * 30), (cx + k * (130 + j * 14), cy - 50 + j * 48)], fill=(255, 120, 100), width=8)
    return np.asarray(o)



def trays_apart():
    """Shot 4 'never allowed to eat the same meal': top view, a hand slides the chicken tray and the pasta tray apart."""
    import rio_3d_galley as G, food, scene_builder as sb
    BG = G.counter_bg()
    im = Image.fromarray((BG * 255).astype(np.uint8)).convert('RGBA')
    spots = [('chicken', (-70, 150), -6), ('pasta', (250, 1130), 5)]
    for kind, (x, y), ang in spots:
        pimg = food.plate_img(kind, 900, 640).rotate(ang, expand=True, resample=Image.BICUBIC)
        sh = np.zeros((H, W), np.float32); pa = np.asarray(pimg)[..., 3].astype(np.float32) / 255     # drop shadow = the tray's own shape, offset
        y0, x0 = y + 35, x + 25; ys, xs = slice(max(y0, 0), min(y0 + pa.shape[0], H)), slice(max(x0, 0), min(x0 + pa.shape[1], W))
        sh[ys, xs] = pa[ys.start - y0: ys.stop - y0, xs.start - x0: xs.stop - x0]
        sh = cv2.GaussianBlur(sh, (0, 0), 18) * 0.35; base = np.asarray(im).astype(np.float32); base[..., :3] *= (1 - sh[..., None])
        im = Image.fromarray(base.astype(np.uint8)); im.alpha_composite(pimg, (x, y))
    d = ImageDraw.Draw(im)
    for k in range(4):                                                 # motion lines: trays pushed away from each other
        yy = 330 + k * 90; d.line([(880 + k * 18, yy), (1060, yy - 30)], fill=(255, 255, 255), width=10)
        yy = 1290 + k * 90; d.line([(40, yy + 30), (230 - k * 18, yy)], fill=(255, 255, 255), width=10)
    # the attendant's arm from the top-right edge, black stick arm + navy cuff, hand on the pasta tray
    hx, hy = 1000, 1450
    d.line([(1100, 1120), (hx, hy)], fill=K, width=46)
    cx, cy = 1075, 1180; d.polygon([(cx - 70, cy - 30), (cx + 40, cy - 120), (cx + 110, cy - 30), (cx, cy + 60)], fill=(14, 44, 82), outline=K)
    d.line([(cx - 55, cy - 20), (cx + 10, cy + 45)], fill=(212, 170, 60), width=12)
    d.ellipse([hx - 52, hy - 52, hx + 52, hy + 52], fill=K)
    x = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    y = sb.finish(x, bloom=0.25, vig=0.2, warm=0.04, cool=0.0, grain=0.6)
    return (np.clip(y, 0, 1) * 255).astype(np.uint8) if y.max() <= 1.5 else np.clip(y, 0, 255).astype(np.uint8)


SIT = CP.SIT_ARMS
SHOTS = {
    # shot 11 'Imagine the chicken was bad': Rio holds the tray, chicken turned olive, stink lines, a fly
    'E6_bad_chicken': dict(cam=Cam([-0.44, 1.22, 1.3], [-0.48, 1.0, 0.0], 0, 54), view='reverse', focus=1.3, ap=2.2,
                           rio=dict(legs='sit', eyes='wide', mouth='wide', brows='worried' if False else 'flat', brow=-0.15, look=0.2, hold='tray_chicken',
                                    arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3), fx=('stink',)),
                           cop=dict(legs='sit', eyes='open', mouth='line', look=-0.6, **SIT)),
    # shot 12 'One pilot gets food poisoning': sweat drops, hands on the belly, face stays white
    'E7_rio_sick': dict(cam=Cam([-0.44, 1.26, 1.3], [-0.48, 1.1, 0.0], 0, 54), view='reverse', focus=1.3, ap=2.0,
                        rio=dict(legs='sit', eyes='squint', mouth='teeth', tilt=-6.0, arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1), fx=('sweat',)),
                        cop=dict(legs='sit', eyes='wide', mouth='O', look=-0.7, **SIT)),
    # shot 13 'someone healthy to fly it': co-pilot, one hand on the stick, thumbs up to camera
    'E8_copilot_thumbs_up': dict(cam=Cam([0.26, 1.38, 1.85], [0.38, 1.05, 0.0], 0, 58), view='reverse', focus=1.85, ap=2.0,
                                 rio=dict(legs='sit', eyes='squint', mouth='teeth', tilt=-6.0, arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1), fx=('sweat',)),
                                 cop=dict(legs='sit', eyes='open', mouth='grin', brow=0.1, hold='thumb', arm_l=(-112, 0.72, 0.22), arm_r=(40, 0.55, 0.3))),
    # shot 14 'If they both ate it? Nobody's landing that plane': both slumped, red alarm, cabin tipping
    'E9_both_sick_alarm': dict(cam=Cam([0.0, 1.45, 2.4], [0.0, 1.0, 0.0], 0, 62), view='reverse', focus=2.2, ap=0.3, glow=0.0, post_tilt=9.0, alarm=True,
                               rio=dict(legs='sit', eyes='closed', mouth='wide', arm_l=(-100, 0.75, 0.1), arm_r=(-80, 0.75, 0.1), fx=('sweat',)),
                               cop=dict(legs='sit', eyes='closed', mouth='teeth', arm_l=(-100, 0.75, 0.1), arm_r=(-80, 0.75, 0.1), fx=('sweat',))),
    # shot 9 'and the co-pilot gets the pasta': co-pilot holds the pasta tray, happy
    'E11_copilot_pasta_tray': dict(cam=Cam([0.28, 1.42, 1.85], [0.42, 1.05, 0.0], 0, 56), view='reverse', focus=1.85, ap=1.2,
                                   rio=dict(legs='sit', eyes='open', mouth='line', look=0.6, **SIT),
                                   cop=dict(legs='sit', eyes='happy', mouth='grin', brow=0.1, hold='tray_pasta', arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3))),
    # shot 16a 'Some even make them eat at different times': co-pilot eats pasta with a fork while Rio flies
    'E12_copilot_eats_pasta': dict(cam=Cam([0.3, 1.36, 1.7], [0.44, 1.08, 0.0], 0, 56), view='reverse', focus=1.7, ap=1.8,
                                   rio=dict(legs='sit', eyes='open', mouth='line', look=0.3, **SIT),
                                   cop=dict(legs='sit', eyes='happy', mouth='O', hold='fork_eat', arm_l=(-112, 0.72, 0.22), arm_r=(35, 0.42, 0.6))),
    # shot 16 'Just in case': co-pilot eats his pasta while Rio flies and winks at the camera
    'E10_wink_ending': dict(cam=Cam([-0.44, 1.28, 1.25], [-0.48, 1.14, 0.0], 0, 50), view='reverse', focus=1.25, ap=2.0,
                            rio=dict(legs='sit', eyes='open', mouth='smirk', brows='one_up', fx=('wink',), **SIT),
                            cop=dict(legs='sit', eyes='happy', mouth='grin', look=-0.3, hold='tray_pasta', arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3))),
}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True)
    CP.build(); ims = []
    for name in sys.argv[2:] or list(SHOTS) + ['E13_trays_apart']:
        if name == 'E13_trays_apart':
            img = trays_apart(); img = __import__('ricks_match').u8(img); cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name); continue
        sh = SHOTS[name]
        img = CP.render(sh['cam'], sh['rio'], sh['cop'], sh['view'], sh['focus'], sh['ap'], sh.get('glow', 1.0), sh.get('tilt', 0.0))
        if img.dtype != np.uint8: img = (np.clip(img, 0, 1) * 255).astype(np.uint8) if img.max() <= 1.5 else np.clip(img, 0, 255).astype(np.uint8)
        if sh.get('post_tilt'):                                  # tilt the finished frame (in-render tilt left ghost hair/hats from the colour keeps)
            M = cv2.getRotationMatrix2D((W / 2, H / 2), sh['post_tilt'], 1.14); img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        if sh.get('alarm'): img = alarm_light(img, 0.8); __import__('ricks_light').OFF[0] = True
        img = __import__('ricks_match').u8(img); cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        sheet = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims])
        cv2.imwrite(os.path.join(out, 'fx_sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

"""3D puppet rig on top of ricks_draw (2026-12-25, user: full turn incl. back, Ricks style, breathing, walk, run, jump, swim...).
Every joint is a 3D point in body space, in head widths D:
  u = sideways (+ = viewer's right when facing front), y = down, f = forward (out of the face).
Turning the body by `ang` degrees (0 front, 90 facing right, 180 back, 270 facing left) projects
  screen x = u*cos(a) + f*sin(a), depth = -u*sin(a) + f*cos(a)   (depth > 0 = nearer the viewer).
Limbs behind the body are drawn before it, near limbs after it. 180-360 degrees = mirror of 360-ang.
draw_rig(spec, ang, pose_dict, expr) -> RGBA image of fixed size, ground at 0.93 of the height (stable for animation).
"""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
import ricks_draw as RD
from ricks_draw import K, SS

GROUND = 0.93


def _proj(X, D, ca, sa, u, f): return X + (u * ca + f * sa) * D, -u * sa + f * ca


def body_mask(cv, X, y0, w, h, sp):
    """Torso outline by sp['shape']: None = the Ricks bean, 'egg' = low and fat, 'tube' = narrow with round ends, 'bell' = flares to a flat hem."""
    k = sp.get('shape')
    if not k: return RD.bean(cv, X, y0, w, h, wt=sp.get('top_w', 0.72))
    pts = []
    for i in range(61):
        t = i / 60
        if k == 'egg':  hw = (0.40 + 0.60 * math.sin(min(1, t / 0.66) * math.pi / 2) ** 1.3) * (1 if t < 0.66 else math.sqrt(max(0, 1 - ((t - 0.66) / 0.34) ** 2.4))) * (min(1, t / 0.07) ** 0.5)
        elif k == 'tube':
            c = 0.5 * w / h; hw = 1.0 if c < t < 1 - c else math.sqrt(max(0, 1 - ((c - min(t, 1 - t)) / c) ** 2.6))
        else:           hw = (0.50 + 0.50 * t ** 1.5) * (min(1, t / 0.08) ** 0.5) * (1 if t < 0.93 else math.sqrt(max(0, 1 - ((t - 0.93) / 0.07) ** 2)) * 0.12 + 0.88)
        pts.append((X + w / 2 * hw, y0 + t * h))
    m = cv.mask(); ImageDraw.Draw(m).polygon(pts + [(2 * X - a, b) for a, b in reversed(pts)], fill=255); return m


def bendy(pts, n=14):   # rubber limb: one smooth curve through the joint instead of a sharp corner
    (x0, y0), (x1, y1), (x2, y2) = pts; cx, cy = 2 * x1 - (x0 + x2) / 2, 2 * y1 - (y0 + y2) / 2; k = 0.8; cx, cy = x1 + (cx - x1) * k, y1 + (cy - y1) * k
    return [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x2, (1 - t) ** 2 * y0 + 2 * t * (1 - t) * cy + t * t * y2) for t in [i / n for i in range(n + 1)]]


def default_arm(s):  return [(s * 0.21, 0.38, 0.0), (s * 0.24, 0.78, 0.0)]          # elbow, hand (from shoulder)
PHONE_ARM = [(0.42, -0.02, 0.06), (0.36, -0.5, 0.12)]                                 # hand at the ear (right side)
THUMB_ARM = [(0.32, 0.12, 0.1), (0.36, -0.28, 0.14)]                                # fist raised by the shoulder
def default_leg(s):  return [(s * 0.01, 0.5, 0.0), (s * 0.02, 1.0, 0.0)]             # knee, foot (from hip)


HK = [1.7]
def _halo(dr, pts, w, col):                          # light edge round a black limb: reads on a dark (night) background
    w2 = w * HK[0]; dr.line(pts, fill=tuple(col) + (255,), width=int(w2), joint='curve')
    for p in (pts[0], pts[-1]): dr.ellipse([p[0] - w2 / 2, p[1] - w2 / 2, p[0] + w2 / 2, p[1] + w2 / 2], fill=tuple(col) + (255,))


def draw_rig(sp, ang=0.0, P=None, expr='deadpan', size=(600, 1000), vol=True):
    P = P or {}
    ang = ang % 360; flip = ang > 180; a = 360 - ang if flip else ang
    ar = math.radians(a); ca, sa = math.cos(ar), math.sin(ar)
    W, H = size; cv = RD.Canvas(W, H); D = 0.42 * W * SS * 0.62 * sp.get('head_k', 1.0); cv.D = D; cv.ol = max(3, int(0.034 * D)); cv.round = bool(sp.get('shape'))
    X = cv.W / 2 + P.get('dx', 0) * D; G = cv.H * GROUND
    tw = 0.8 * D * sp.get('build', 1.0); th = 0.95 * D * sp.get('tall', 1.0) * (1 + 0.025 * P.get('breathe', 0))
    legL = 1.0 * sp.get('legs_k', 1.0)
    air = P.get('air', 0) * D
    hipY = G - legL * D + P.get('hip_dy', 0) * D - air          # hip line
    by = hipY + 0.1 * D; ty0 = by - th; Y = ty0 - 0.34 * D + P.get('head_dy', 0) * D
    sh_y = ty0 + 0.22 * D - 0.012 * D * P.get('breathe', 0)
    lw = 0.05 * D; shine = []
    hv = min(1.0, sa / 0.34)                                    # old 'view' amount for hair/hat near the front
    spr = dict(sp, _ang=a)
    # floor shadow, shrinks when in the air
    if vol and P.get('shadow', True):
        k = max(0.35, 1 - P.get('air', 0) * 0.6); sh = Image.new('L', (cv.W, cv.H), 0)
        ImageDraw.Draw(sh).ellipse([X - 0.5 * D * k, G + 0.02 * D, X + 0.55 * D * k, G + 0.14 * D], fill=int(110 * k))
        sh = sh.filter(ImageFilter.GaussianBlur(0.04 * D)); lay = Image.new('RGBA', (cv.W, cv.H), (40, 30, 50, 0)); lay.putalpha(sh); cv.im.alpha_composite(lay)
    legs = P.get('legs', {}); arms = P.get('arms', {})
    # ---- legs (on the main canvas, far one first)
    order = sorted((-1, 1), key=lambda s: _proj(X, D, ca, sa, s * 0.16, 0)[1])
    dr = cv.d()
    for s in order:
        kn, ft = legs.get(s, default_leg(s)); hu = s * 0.16
        hx, _ = _proj(X, D, ca, sa, hu, 0)
        kx, _ = _proj(X, D, ca, sa, hu + kn[0], kn[2]); fx_, _ = _proj(X, D, ca, sa, hu + ft[0], ft[2])
        pts = [(hx, hipY), (kx, hipY + kn[1] * D * legL), (fx_, hipY + ft[1] * D * legL)]
        if P.get('halo') and not P.get('halo_arms'): _halo(dr, pts, lw, P['halo'])
        RD.limb(dr, bendy(pts) if sp.get('bendy') else pts, lw)
        tx, _ = _proj(X, D, ca, sa, hu + ft[0] + s * 0.04 * abs(ca), ft[2] + 0.05)      # shoe points forward (and a little out)
        rx = (0.09 + 0.04 * abs(sa)) * D; fy = pts[-1][1]
        dr.ellipse([tx - rx, fy - 0.03 * D, tx + rx, fy + 0.06 * D], fill=K + (255,))
        if sp.get('shoe_col'): o_ = 0.017 * D; dr.ellipse([tx - rx + o_, fy - 0.03 * D + o_, tx + rx - o_, fy + 0.06 * D - o_], fill=tuple(sp['shoe_col']) + (255,))
        shine.append(('limb', [(hx, hipY + 0.13 * D), pts[1], (pts[2][0], pts[2][1] - 0.04 * D)])); shine.append(('shoe', (tx, fy + 0.01 * D)))
    # ---- upper body on its own layer (so it can lean)
    up = RD.Canvas(W, H); up.D = D; up.ol = cv.ol; up.round = cv.round; ud = up.d()

    def arm(s):
        el, hd = arms.get(s, default_arm(s)); su = s * tw / D * sp.get('sho_k', 0.36)
        x0, _ = _proj(X, D, ca, sa, su, 0); ex, _ = _proj(X, D, ca, sa, su + el[0], el[2]); hx, _ = _proj(X, D, ca, sa, su + hd[0], hd[2])
        pts = [(x0, sh_y), (ex, sh_y + el[1] * D), (hx, sh_y + hd[1] * D)]
        if P.get('halo'): _halo(up.d(), pts, lw * 0.9, P['halo'])
        RD.limb(up.d(), bendy(pts) if sp.get('bendy') else pts, lw * 0.9); r = 0.065 * D
        if P.get('halo'): up.d().ellipse([hx - r * 1.3, pts[2][1] - r * 1.3, hx + r * 1.3, pts[2][1] + r * 1.3], fill=tuple(P['halo']) + (255,))
        up.d().ellipse([hx - r, pts[2][1] - r, hx + r, pts[2][1] + r], fill=K + (255,))
        if P.get('hold') == 'phone' and s == P.get('hold_side', 1):        # marker phone over the hand (Blender reads it, puts the REAL prop there)
            pw, ph_ = 0.075 * D, 0.16 * D; cx_, cy_ = hx, pts[2][1] - 0.11 * D   # detector grip = centre + 0.35 x height/0.8 = the hand
            up.d().rounded_rectangle([cx_ - pw, cy_ - ph_, cx_ + pw, cy_ + ph_], int(0.025 * D), fill=(24, 24, 28, 255), outline=K + (255,), width=max(2, int(up.ol // 2)))
            up.d().rectangle([cx_ - pw * 0.72, cy_ - ph_ * 0.82, cx_ + pw * 0.72, cy_ + ph_ * 0.82], fill=(70, 150, 230, 255))
        return pts

    def arm_depth(s):
        el, hd = arms.get(s, default_arm(s)); su = s * tw / D * sp.get('sho_k', 0.36)
        return _proj(X, D, ca, sa, su + hd[0] * 0.5, hd[2] * 0.7 + el[2] * 0.3)[1]
    back_arms = [s for s in (-1, 1) if arm_depth(s) < -0.06]; front_arms = [s for s in (-1, 1) if s not in back_arms]
    for s in sorted(back_arms, key=arm_depth): arm(s)
    tws = tw * math.sqrt(ca * ca + (0.78 * sa) ** 2)
    m = body_mask(up, X, ty0, tws, th, sp)
    up.fill(m, sp['main'], shade=0.28, light=-1)
    keep = up.im.copy() if sp.get('shape') else None
    if ca > 0.45 or sp.get('shape'): RD.clothes(up, m, dict(sp, _sx=0.3 * tw * sa), X, ty0, tws, th, 'front')
    if keep is not None: keep.paste(up.im, (0, 0), m); up.im = keep                      # shaped bodies: no strap, collar or rib line may stick out of the body
    if ca > 0.45: pass
    elif sp.get('top') == 'qipao': RD.flower_print(up, m, D)
    elif sp.get('top') == 'stripes':                                       # a striped shirt is striped all round (side / back views too)
        sl = Image.new('RGBA', (up.W, up.H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl); sec = sp.get('sec', (30, 30, 34))
        for i in range(12):
            if i % 2: yy = ty0 + i * th / 11; sd.rectangle([0, yy, up.W, yy + th / 22], fill=tuple(sec) + (255,))
        sl.putalpha(Image.fromarray(np.minimum(np.array(sl.getchannel('A')), np.array(m)))); up.im.alpha_composite(sl)
    if vol:
        RD.volume(up, m, X, ty0 + th * 0.55, tws * 0.55, th * 0.62, core=0.42, hi=0.24, rim=0.38)
        cs = Image.new('L', (up.W, up.H), 0); ImageDraw.Draw(cs).ellipse([X - 0.42 * D, ty0 - 0.12 * D, X + 0.42 * D, ty0 + 0.14 * D], fill=120)
        cs = cs.filter(ImageFilter.GaussianBlur(0.035 * D)); cs = Image.fromarray((np.array(cs, np.float32) * np.array(m, np.float32) / 255).astype(np.uint8))
        lay = Image.new('RGBA', (up.W, up.H), (30, 20, 50, 0)); lay.putalpha(cs); up.im.alpha_composite(lay)
    up.edge(m)
    # ---- long dress skirt over the legs and the torso bottom (one-piece qipao) (A-line, sways with the steps), side slit, flower print
    if sp.get('skirt'):
        tws0 = tw * math.sqrt(ca * ca + (0.78 * sa) ** 2); hem = hipY + sp['skirt'] * legL * D
        fwd = sum(legs.get(s_, default_leg(s_))[1][2] for s_ in (-1, 1)) / 2; sway, _ = _proj(X, D, ca, sa, 0, fwd * 0.5); sway -= X
        sm_ = up.mask(); ImageDraw.Draw(sm_).polygon([(X - tws0 * 0.42, by - 0.15 * D), (X + tws0 * 0.42, by - 0.15 * D), (X + tws0 * 0.6 + sway, hem), (X - tws0 * 0.6 + sway, hem)], fill=255)
        up.fill(sm_, sp['main'], shade=0.28, light=-1, outline=False); RD.flower_print(up, sm_, D, seed=5)
        if vol: RD.volume(up, sm_, X, (by + hem) / 2, tws0 * 0.55, (hem - by) * 0.6, core=0.4, hi=0.18, rim=0.35)
        up.edge(sm_)
        mi = cv2.erode(np.array(m), np.ones((2 * up.ol + 1, 2 * up.ol + 1), np.uint8))       # hide the waist seam inside the torso: one-piece dress
        sd_ = cv2.dilate(np.array(sm_), np.ones((2 * up.ol + 5, 2 * up.ol + 5), np.uint8)); jm = Image.fromarray(np.minimum(sd_, mi).astype(np.uint8))
        if jm.getbbox(): up.fill(jm, sp['main'], shade=0.28, light=-1, outline=False, x0=m.getbbox()[0], x1=m.getbbox()[2]); RD.flower_print(up, jm, D, seed=5)
        sx_ = X + tws0 * 0.38 + sway * 0.8
        up.d().line([(sx_, hem), (sx_ - 0.02 * D, hem - (hem - by) * 0.45)], fill=K + (255,), width=max(2, int(up.ol * 0.6)))
    for s in sorted(front_arms, key=arm_depth):
        pts = arm(s); shine.append(('limb', pts)); shine.append(('hand', pts[2]))
    # head
    hm = up.mask(); ImageDraw.Draw(hm).ellipse([X - D / 2 * 1.03, Y - D / 2, X + D / 2 * 1.03, Y + D / 2], fill=255)
    skin = sp.get('skin', RD.SKIN); up.fill(hm, skin, shade=0.0, outline=False)
    hb = hm.getbbox(); al = np.array(hm.crop(hb), np.float32) / 255; yy, xx = np.mgrid[hb[1]:hb[3], hb[0]:hb[2]].astype(np.float32)
    dshift = np.sqrt(((xx - (X - 0.12 * D)) / (D * 0.52)) ** 2 + ((yy - (Y - 0.1 * D)) / (D * 0.55)) ** 2)
    t = np.clip((dshift - 0.72) / 0.45, 0, 1) * al * 0.85; lil = np.array(RD.LILAC, np.float32)
    base = np.array(up.im.crop(hb), np.float32); base[..., :3] = base[..., :3] * (1 - t[..., None]) + lil * t[..., None]; up.im.paste(Image.fromarray(base.astype(np.uint8), 'RGBA'), hb)
    if vol: RD.volume(up, hm, X, Y, D * 0.52, D * 0.5, core=0.1, hi=0.0, rim=0.45, keep_light=True)
    up.edge(hm)
    if sp.get('brow_under'): RD.face(up, dict(spr, _parts=('brows',)), X, Y, D, 'front', expr); spr = dict(spr, _parts=('eyes', 'mouth'))     # the curls lie over the eyebrow
    RD.hair(up, spr, X, Y, D, hv)
    RD.face(up, spr, X, Y, D, 'front', expr)
    RD.hat(up, dict(sp, hat_tilt=sp.get('hat_tilt', 0) + P.get('hat_tilt', 0)), X, Y - P.get('hat_up', 0) * D, D, hv)
    for s in P.get('over', ()): arm(s)                          # this hand goes IN FRONT of the face (wipe the brow, push the glasses)
    # lean the upper body around the hips (forward = toward the facing side)
    lean = P.get('lean', 0) * sa + P.get('lean_side', 0)
    if abs(lean) > 0.1: up.im = up.im.rotate(-lean, resample=Image.BICUBIC, center=(X, hipY))
    cv.im.alpha_composite(up.im)
    if vol:
        d_ = cv.d(); g = (112, 100, 116, 255); o = -0.011 * D
        for k_, v_ in shine:
            if k_ == 'limb' and abs(lean) <= 0.1 and not sp.get('skirt') and not sp.get('bendy'): d_.line([(x + o, y + o * 0.3) for x, y in v_], fill=g, width=max(2, int(lw * 0.22)), joint='curve')
            elif k_ == 'hand' and abs(lean) <= 0.1: r = 0.022 * D; d_.ellipse([v_[0] - 0.03 * D - r, v_[1] - 0.03 * D - r, v_[0] - 0.03 * D + r, v_[1] - 0.03 * D + r], fill=(150, 140, 156, 255))
            elif k_ == 'shoe': d_.ellipse([v_[0] - 0.06 * D, v_[1] - 0.025 * D, v_[0], v_[1]], fill=(110, 100, 116, 255))
    im = cv.im
    sq = P.get('squash', 1.0)
    if abs(sq - 1) > 0.005:                                        # squash/stretch about the feet
        nw, nh = int(cv.W / math.sqrt(sq)), int(cv.H * sq); sc = im.resize((nw, nh), Image.LANCZOS)
        im = Image.new('RGBA', (cv.W, cv.H), (0, 0, 0, 0)); im.alpha_composite(sc, (int(cv.W / 2 - nw / 2), int(G + 0.06 * D - (G + 0.06 * D) * sq)))
    im = im.resize((W, H), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


# ------------------------------------------------------------------ actions: pose(phase 0..1) -> P dict
S2 = lambda x: math.sin(2 * math.pi * x)
C2 = lambda x: math.cos(2 * math.pi * x)
ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, x)))


def idle(p):            # breathing: chest rises, shoulders lift, arms settle, tiny head bob
    b = S2(p)
    return dict(breathe=b, head_dy=-0.012 * b, arms={s: [(s * 0.21, 0.38 - 0.01 * b, 0.0), (s * 0.24, 0.78 - 0.015 * b, 0.0)] for s in (-1, 1)})


def walk(p):
    P = dict(legs={}, arms={}, hip_dy=-0.025 * abs(S2(p)) + 0.02, lean=3)
    for s in (-1, 1):
        ph = p + (0 if s > 0 else 0.5); sw = S2(ph); lift = max(0.0, C2(ph)) * 0.12
        P['legs'][s] = [(s * 0.01, 0.5 - lift * 0.5, 0.06 + sw * 0.16), (s * 0.02, 1.0 - lift - 0.02, sw * 0.28)]
        P['arms'][s] = [(s * 0.18, 0.38, -sw * 0.17), (s * 0.2, 0.74, -sw * 0.36)]
    return P


def run(p):
    P = dict(legs={}, arms={}, hip_dy=0.06 - 0.07 * abs(C2(p)), lean=12, hat_tilt=-3 * S2(p))
    for s in (-1, 1):
        ph = p + (0 if s > 0 else 0.5); sw = S2(ph); fwd = max(0.0, sw); back = max(0.0, -sw)
        knee = (s * 0.01, 0.42 - 0.12 * fwd, 0.12 + 0.3 * fwd - 0.05 * back)
        foot = (s * 0.02, 0.96 - 0.3 * back - 0.18 * fwd + 0.0, -0.1 + 0.38 * sw - 0.15 * back)
        P['legs'][s] = [knee, foot]
        P['arms'][s] = [(s * 0.1, 0.3, -sw * 0.28), (s * 0.08, 0.3, -sw * 0.28 + 0.26)]       # bent 90 degrees, pumping
    return P


def jump(p):            # anticipation crouch -> stretch launch -> tuck at the top -> land squash -> recover
    if p < 0.2:   k = ease(p / 0.2); return dict(hip_dy=0.22 * k, squash=1 - 0.08 * k, lean=10 * k, legs=_bent(0.22 * k), arms=_arms_back(k))
    if p < 0.3:   k = ease((p - 0.2) / 0.1); return dict(hip_dy=0.22 * (1 - k), air=0.25 * k, squash=0.92 + 0.18 * k, legs=_bent(0.22 * (1 - k)), arms=_arms_up(k))
    if p < 0.75:  q = (p - 0.3) / 0.45; h = 4 * q * (1 - q); return dict(air=0.25 + 0.85 * h, squash=1.0 + 0.06 * (1 - h), legs=_tuck(h), arms=_arms_up(1 - 0.5 * h), hat_tilt=-6 * h)
    if p < 0.85:  k = ease((p - 0.75) / 0.1); return dict(air=0.25 * (1 - k), hip_dy=0.2 * k, squash=1 - 0.12 * k, legs=_bent(0.2 * k), arms=_arms_out(k))
    k = ease((p - 0.85) / 0.15); return dict(hip_dy=0.2 * (1 - k), squash=0.88 + 0.12 * k, legs=_bent(0.2 * (1 - k)), arms=_arms_out(1 - k))


def _bent(c):           # crouch: hips drop by c, knees go forward
    return {s: [(s * 0.05, 0.5 - c * 0.9, 0.05 + c * 1.1), (s * 0.03, 1.0 - c, 0.0)] for s in (-1, 1)}


def _tuck(h):
    return {s: [(s * 0.06, 0.45 - 0.15 * h, 0.1 + 0.3 * h), (s * 0.04, 0.95 - 0.35 * h, -0.05 + 0.05 * h)] for s in (-1, 1)}


def _arms_back(k): return {s: [(s * 0.22, 0.34, -0.18 * k), (s * 0.26, 0.7, -0.4 * k)] for s in (-1, 1)}
def _arms_up(k):   return {s: [(s * (0.21 + 0.1 * k), 0.38 - 0.6 * k, 0.0), (s * (0.24 + 0.2 * k), 0.78 - 1.3 * k, 0.0)] for s in (-1, 1)}
def _arms_out(k):  return {s: [(s * (0.21 + 0.15 * k), 0.38 - 0.1 * k, 0.0), (s * (0.24 + 0.35 * k), 0.78 - 0.4 * k, 0.0)] for s in (-1, 1)}


def swim(p):            # treading water / paddle: arms circle in front, body bobs, legs kick under water
    P = dict(legs={}, arms={}, air=0.04 * S2(p * 2), shadow=False, lean=8)
    for s in (-1, 1):
        ph = p + (0 if s > 0 else 0.5); c, si = C2(ph), S2(ph)
        P['arms'][s] = [(s * 0.22, 0.12 + 0.06 * si, 0.18 + 0.08 * c), (s * 0.18, 0.12 + 0.18 * si, 0.42 + 0.2 * c)]
        P['legs'][s] = [(s * 0.04, 0.5, 0.1 + 0.1 * S2(ph * 2)), (s * 0.03, 0.95, -0.05 + 0.18 * S2(ph * 2))]
    return P


def wave(p):
    w = S2(p * 2)
    return dict(breathe=S2(p), arms={1: [(0.26, -0.12, 0.05), (0.32 + 0.1 * w, -0.5, 0.05)], -1: default_arm(-1)}, lean_side=-2 * w)


def point(p):           # arm shoots out toward the facing side and holds
    k = ease(min(1, p / 0.25))
    return dict(breathe=S2(p), arms={1: [(0.21 + 0.1 * k, 0.38 - 0.4 * k, 0.25 * k), (0.24 + 0.08 * k, 0.78 - 0.82 * k, 0.6 * k)], -1: default_arm(-1)}, lean=4 * k)


def sneak(p):           # tiptoe: crouched, big slow steps, hands up near the chest
    P = dict(legs={}, arms={}, hip_dy=0.14 - 0.03 * abs(S2(p)), lean=10)
    for s in (-1, 1):
        ph = p + (0 if s > 0 else 0.5); sw = S2(ph); lift = max(0.0, C2(ph)) * 0.18
        P['legs'][s] = [(s * 0.02, 0.4 - lift * 0.4, 0.2 + sw * 0.15), (s * 0.02, 0.86 - lift, sw * 0.3)]
        P['arms'][s] = [(s * 0.14, 0.24, 0.2), (s * 0.06, 0.08, 0.32 + 0.04 * sw)]
    return P


def celebrate(p):       # little hops with both fists pumping up
    h = abs(S2(p))
    return dict(air=0.18 * h, squash=1 + 0.05 * (h - 0.5), arms={s: [(s * 0.3, -0.05 - 0.1 * h, 0.0), (s * 0.36, -0.42 - 0.2 * h, 0.0)] for s in (-1, 1)},
                legs=_tuck(0.3 * h), hat_tilt=-5 * S2(p))


def scared(p):          # knees together, hands up by the face, fast shiver
    j = S2(p * 6)
    return dict(dx=0.012 * j, hip_dy=0.06, legs={s: [(-s * 0.08, 0.5, 0.04), (s * 0.04, 1.0 - 0.06, 0.0)] for s in (-1, 1)},
                arms={s: [(s * 0.3, 0.02, 0.1), (s * 0.12, -0.32, 0.16)] for s in (-1, 1)})


ACTIONS = dict(idle=idle, walk=walk, run=run, jump=jump, swim=swim, wave=wave, point=point, sneak=sneak, celebrate=celebrate, scared=scared)


# ------------------------------------------------------------------ anticipation / action / overshoot / settle (DIRECTION_actions.md)
def aoxs(i, a, x, o, s, amt_a=-0.15, amt_o=0.10):
    """Frame i -> value 0..1 with anticipation (goes to amt_a), eased action to 1+amt_o (overshoot), settle back to 1."""
    if i < a: return amt_a * ease((i + 1) / a)
    i -= a
    if i < x: return amt_a + (1 + amt_o - amt_a) * ease((i + 1) / x)
    i -= x
    if i < o: return 1 + amt_o
    i -= o
    return 1 + amt_o * (1 - ease(min(1, (i + 1) / s)))


def wave_f(i):          # 4 A, 5 X, 3 O, 4 S, then 3 waves of 8 frames
    k = aoxs(i, 4, 5, 3, 4, -0.25, 0.12); w = S2((i - 16) / 8) if i >= 16 else 0.0
    up = {1: [(0.21 + 0.05 * k, 0.38 - 0.5 * k, 0.05), (0.24 + 0.08 * k + 0.1 * w, 0.78 - 1.28 * k, 0.05)], -1: default_arm(-1)}
    return dict(breathe=S2(i / 48), arms=up, lean_side=-2 * w - 3 * min(1, max(0, (i - 6) / 4)))


def point_f(i):         # 5 A (arm to chest, lean back), 3 X (shoot), 3 O (10% past, lean fwd), 6 S
    k = aoxs(i, 5, 3, 3, 6, -0.35, 0.10)
    lean = -3 * ease((i + 1) / 5) if i < 5 else (5 if i < 11 else 5 - 1 * ease((i - 10) / 6))
    arm = {1: [(0.21 + 0.1 * k, 0.38 - 0.4 * k, 0.25 * k), (0.24 + 0.08 * k, 0.78 - 0.82 * k, 0.6 * k)], -1: default_arm(-1)}
    return dict(breathe=S2(i / 48), arms=arm, lean=lean, hat_tilt=-4 * max(0, min(1, (i - 9) / 3)) * (1 - max(0, min(1, (i - 13) / 4))))


def scared_f(i):        # 3 A (squash), 4 X (shock lift, head back), 2 O, 6 S, then shiver
    if i < 3: k = ease((i + 1) / 3); return dict(squash=1 - 0.06 * k, hip_dy=0.04 * k)
    lift = aoxs(i - 3, 0, 4, 2, 6, 0, 0.3)
    hands = min(1, max(0, (i - 5) / 2))                      # hands +2 frames after the head
    P = scared((i % 12) / 12) if i >= 15 else dict(legs={s: [(-s * 0.08, 0.5, 0.04), (s * 0.04, 0.94, 0.0)] for s in (-1, 1)})
    P['air'] = 0.06 * lift; P['head_dy'] = -0.03 * lift; P['squash'] = 1 + 0.05 * (lift - 1) if lift > 1 else 1.0
    if i < 15: P['arms'] = {s: [(s * (0.21 + 0.09 * hands), 0.38 - 0.36 * hands, 0.1 * hands), (s * (0.24 - 0.12 * hands), 0.78 - 1.1 * hands, 0.16 * hands)] for s in (-1, 1)}
    if i >= 15: P.pop('dx', None) if False else None
    return P


def start_f(i, P, kind='lean'):   # 4-frame anticipation before a travel: weight back (walk/run) or sink (sneak)
    k = ease((i + 1) / 4)
    if kind == 'sink': return dict(idle(0), hip_dy=0.14 * k, lean=10 * k)
    return dict(idle(0), lean=-3 * k if kind == 'lean' else -4 * k, hip_dy=(0.0 if kind == 'lean' else 0.05 * k))

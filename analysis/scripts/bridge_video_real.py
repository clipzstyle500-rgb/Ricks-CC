#!/usr/bin/env python3
"""Bridge Short v4, real 3D: semi-real Blender backgrounds (blender/bridge_plates.py) + the flat cartoon cast animated
on top. Each cast member stands at a real 3D spot: the plate's camera projects him, the plate's depth image hides the
parts behind grass, rails, posts and towers, and the deck bounce / drop are real 3D plates blended by level.
Same timeline, voice, music bed and sound effects as v3. Captions OFF. No words anywhere.
    python bridge_video_real.py [--still] [--only N ...]      -> rio_clips/bridge_scene/video/bridge_rio_v4_real3d.mp4
"""
import math, os, sys, json, subprocess, time
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = '/tmp/claude-0/s/543218172822/scratchpad/plates'
SCR = '/tmp/claude-0/s/543218172822/scratchpad/real_v4'
OUT = os.path.join(A, 'rio_clips/bridge_scene/video')
W, H, FPS = 1080, 1920, 30
YD, TX, XA, XB = 3.2, 16.0, -14.9, 14.9
BOUNCE = [-0.45, -0.3, -0.15, 0.0, 0.15, 0.3, 0.45]
DROPS = [0, 3, 7, 12, 18, 25, 33, 42, 55]
G = {}


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u


# ------------------------------------------------------------------ plates
class Plate:
    def __init__(self, name, depth=True):
        self.img = cv2.cvtColor(cv2.imread(os.path.join(PL, name + '.png'), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
        self.d = np.load(os.path.join(PL, name + '_d.npy')).astype(np.float32) if depth else None
        J = json.load(open(os.path.join(PL, name + '.json'))); Mw = np.array(J['mw'], float)
        self.Mi = np.linalg.inv(Mw); self.C = Mw[:3, 3]; rx, ry = J['res']
        self.f = J['lens'] / J['sensor'] * max(rx, ry); self.cx, self.cy = rx / 2, ry / 2; self.w, self.h = rx, ry

    def proj(self, P):
        P = np.atleast_2d(np.asarray(P, float)); pc = (self.Mi[:3, :3] @ P.T).T + self.Mi[:3, 3]
        zc = np.maximum(-pc[:, 2], 1e-3)
        return np.stack([self.cx + self.f * pc[:, 0] / zc, self.cy - self.f * pc[:, 1] / zc], 1), zc, np.linalg.norm(pc, axis=1)


def plate(name, depth=True):
    if name not in G: G[name] = Plate(name, depth)
    return G[name]


def level_plates(prefix, levels, val):
    """Blend the two nearest levels: returns (img float32, nearest Plate)."""
    v = min(max(val, levels[0]), levels[-1]); i = int(np.searchsorted(levels, v, side='right') - 1); i = min(i, len(levels) - 2)
    a = (v - levels[i]) / (levels[i + 1] - levels[i]); p0, p1 = plate(f'{prefix}{i}'), plate(f'{prefix}{i + 1}')
    img = p0.img.astype(np.float32) * (1 - a) + p1.img.astype(np.float32) * a
    return img, (p0 if a < 0.5 else p1)


# ------------------------------------------------------------------ sprites
def _sprites():
    import milo_3d_sets as S, rio_3d_cockpit_fx as FX, rio_3d_bridge as RB
    G.update(S=S, FX=FX, RB=RB, spr={})
    off = dict(S.COST['Soldier'], name='Officer', main=(46, 56, 98))
    G['cost'] = dict(sol=S.COST['Soldier'], rio=S.COST['Rifleman'], off=off)


def sprite(kind, pose):
    """-> (premultiplied pyramid list, anchor (x, y) at the feet in level-0 px, full height in metres)."""
    key = (kind, tuple(sorted((k, str(v)) for k, v in pose.items())))
    if key in G['spr']: return G['spr'][key]
    S = G['S']; Hm = 1.6 if kind == 'rio' else 1.55
    if kind == 'horse':
        t, anc = G['RB'].horse_cart(pose.get('k', 0)); pyr, anc, Hm = t.pyr, anc, 2.4
    else:
        p = dict(pose); fx = tuple(p.pop('fx', ())); head = p.pop('head', False)
        c = G['cost']['rio' if kind == 'rio' else 'off' if kind == 'off' else 'sol']
        if fx: t, anc = G['FX'].fx_sprite(c, p, (1, 1, 1), fx)[:2]
        else: t, anc = S.milo_sprite(c, **p)
        pyr = t.pyr
        if head:                                                       # swimmer: head + hat only
            a = pyr[0]; hh = int(a.shape[0] * 0.42); a = a[:hh].copy(); fade = np.linspace(1, 0, 14)[:, None, None]
            a[-14:] = (a[-14:].astype(np.float32) * fade).astype(np.uint8); pyr = [a]
            while min(pyr[-1].shape[:2]) > 16: pyr.append(cv2.pyrDown(pyr[-1]))
            anc = (a.shape[1] / 2, hh - 4); Hm = Hm * 0.42
    G['spr'][key] = (pyr, anc, Hm)
    if len(G['spr']) > 400: G['spr'].pop(next(iter(G['spr'])))
    return G['spr'][key]


# ------------------------------------------------------------------ frame composer
class Frame:
    def __init__(self, img, pl, s=1.0, c=None, roll=0.0, shake=0.0, t=0.0, ride=0.0):
        """img: plate image (float32 plate px); view = crop zoom s around plate point c (px), roll deg, shake amount."""
        self.pl = pl; k = W / pl.w * s; c = np.array(c if c is not None else (pl.w / 2, pl.h / 2), float)
        hw, hh = pl.w / (2 * s), pl.h / (2 * s)
        c[0] = min(max(c[0], hw), pl.w - hw); c[1] = min(max(c[1], hh), pl.h - hh)
        if shake:
            c = c + shake * np.array([4 * math.sin(t * 37), 5 * math.sin(t * 29 + 1)]) / s; roll += shake * 1.6 * math.sin(t * 23)
            k *= 1 + 0.03 * shake
        c = c + np.array([0, ride])
        if roll: k *= 1 + abs(math.sin(math.radians(roll))) * 1.2
        r = math.radians(roll); R2 = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        self.A = np.hstack([k * R2, (np.array([W / 2, H / 2]) - k * R2 @ c)[:, None]]); self.k, self.roll = k, roll
        self.img = cv2.warpAffine(img, self.A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        self.D = None if pl.d is None else cv2.warpAffine(pl.d, self.A, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE, borderValue=1e4)

    def to_out(self, uv): uv = np.atleast_2d(uv); return uv @ self.A[:, :2].T + self.A[:, 2]

    def where(self, P):
        uv, zc, dist = self.pl.proj(P); return self.to_out(uv), zc, dist

    # -------------------------------------------------------- one cast member
    def actor(self, kind, P, pose, tint=(1, 1, 1), lie=False, shadow=True, rot=0.0, scale=1.0):
        pyr, anc, Hm = sprite(kind, pose); Hm *= scale
        o, zc, dist = self.where(P); o = o[0]; zc, dist = zc[0], dist[0]
        if zc < 0.3: return
        hpx = self.pl.f * Hm / zc * self.k                                      # full sprite height in output px
        if hpx < 4: return
        h0 = pyr[0].shape[0]; kk = hpx / h0; L = 0
        while kk * 2 ** L < 0.5 and L < len(pyr) - 1: L += 1
        src = pyr[L]; ks = kk * 2 ** L; ax, ay = anc[0] / 2 ** L, anc[1] / 2 ** L
        ang = self.roll + rot + (90 if lie else 0); r = math.radians(ang)
        R2 = ks * np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        if lie: o = o + np.array([0, -0.06 * hpx])
        M = np.hstack([R2, (o - R2 @ np.array([ax, ay]))[:, None]])
        sh, sw = src.shape[:2]; cn = np.array([[0, 0], [sw, 0], [0, sh], [sw, sh]], float) @ R2.T + M[:, 2]
        x0, y0 = np.floor(cn.min(0)).astype(int); x1, y1 = np.ceil(cn.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 - x0 < 2 or y1 - y0 < 2: return
        if shadow and not lie: self.blob(o, hpx, dist, P)
        Mb = M.copy(); Mb[:, 2] -= (x0, y0)
        pm = cv2.warpAffine(src, Mb, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float32) / 255
        a = pm[..., 3:4]
        if self.D is not None:                                                 # hidden behind nearer things (rails, grass, towers)
            ys = np.arange(y0, y1, dtype=np.float32); hrow = np.clip((o[1] - ys) / hpx * Hm, 0, Hm)
            if lie: hrow[:] = 0.15
            C = self.pl.C; dz = P[2] + hrow - C[2]; dxy = math.hypot(P[0] - C[0], P[1] - C[1]); drow = np.sqrt(dxy ** 2 + dz ** 2)
            vis = np.clip((self.D[y0:y1, x0:x1] - (drow[:, None] - 0.35)) / 0.25, 0, 1)[..., None]
            a = a * vis; pm = pm * vis
        reg = self.img[y0:y1, x0:x1]; t = np.asarray(tint, np.float32)
        self.img[y0:y1, x0:x1] = reg * (1 - a) + pm[..., :3] * 255 * t

    def blob(self, o, hpx, dist, P):
        C = self.pl.C; el = max(0.18, min(0.9, (C[2] - P[2]) / max(dist, 1e-3)))
        rw = max(2, int(hpx * 0.24)); rh = max(1, int(rw * el))
        x0, y0 = int(o[0] - rw * 1.6), int(o[1] - rh * 2.2); x1, y1 = int(o[0] + rw * 1.6), int(o[1] + rh * 2.2)
        x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1c - x0c < 2 or y1c - y0c < 2: return
        m = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.ellipse(m, (int(o[0] - x0), int(o[1] - y0)), (rw, rh), 0, 0, 360, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), max(1, rw * 0.25))[y0c - y0:y1c - y0, x0c - x0:x1c - x0]
        self.img[y0c:y1c, x0c:x1c] *= (1 - 0.42 * m)[..., None]

    # -------------------------------------------------------- effects
    def dots(self, P, r, col=(240, 246, 255), alpha=0.95):
        """World-space droplets (N,3) with radius r (m)."""
        if len(P) == 0: return
        o, zc, _ = self.where(P); rp = self.pl.f * r / zc * self.k
        L = np.zeros((H, W), np.float32)
        for (x, y), rr in zip(o, rp):
            if -20 < x < W + 20 and -20 < y < H + 20: cv2.circle(L, (int(x), int(y)), max(1, int(rr)), 1.0, -1, lineType=cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (0, 0), 1.2)[..., None] * alpha
        self.img = self.img * (1 - L) + np.asarray(col, np.float32) * L

    def foam(self, c, rx, ry, a=0.8):
        o, zc, _ = self.where([c]); o = o[0]; px = self.pl.f / zc[0] * self.k
        L = np.zeros((H, W), np.float32); cv2.ellipse(L, (int(o[0]), int(o[1])), (max(2, int(rx * px)), max(1, int(ry * px * 0.35))), 0, 0, 360, 1.0, -1)
        L = cv2.GaussianBlur(L, (0, 0), max(2, rx * px * 0.15))[..., None] * a
        self.img = self.img * (1 - L) + np.float32(238) * L

    def glow_line(self, P, I, col=(1.0, 0.62, 0.28), rad=0.5, gain=1.0):
        """Additive warm glow at world points P with intensities I."""
        o, zc, _ = self.where(P); L = np.zeros((H, W), np.float32)
        for (x, y), z, i in zip(o, zc, I):
            if i > 0.02 and -50 < x < W + 50 and -50 < y < H + 50: cv2.circle(L, (int(x), int(y)), max(2, int(self.pl.f * rad / z * self.k)), float(i), -1)
        L = cv2.GaussianBlur(L, (0, 0), 18)
        self.img = self.img + L[..., None] * np.asarray(col, np.float32) * 255 * gain

    def tint(self, rgb, a):
        self.img = self.img * (1 - a) + np.asarray(rgb, np.float32) * a

    def out(self): return np.clip(self.img, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ talk / poses
def talk(f, rest='smile'):
    import pilots_video_3d as PV
    PV.RMS = G['rms']; return PV.talk(f, rest)


def blink(k, at, eyes='open'): return {0: 'half', 1: 'closed', 2: 'half'}.get(k - at, eyes)


RIF = dict(hold='rifle', arm_r=(-75, 0.55, 0.25))
def march(step, **kw): d = dict(RIF, legs=(-0.13, 0.13) if step % 2 else (0.13, -0.13)); d.update(kw); return d
SCARED = dict(eyes='wide', mouth='O', arm_l=(120, 0.7, 0.2), arm_r=(60, 0.7, 0.2))
def scared(step): return dict(SCARED, legs=(-0.15, 0.15) if step % 2 else (0.15, -0.15))
COLS = (-1.35, -0.45, 0.45, 1.35)
RIO_AT = (1, 2)


def deck_z(x, d):
    """Deck top height at x for mid-span bounce d."""
    return YD + d * math.sin(math.pi * min(max((x - XA) / (XB - XA), 0), 1)) if XA <= x <= XB else YD


def column(F, front, t, rows=18, d=0.0, pose='march', rio_pose=None, per=0.41, rot_drop=None, keep=None, tint=(1, 1, 1), loose=False, seed=3, z0=0.0):
    """The marching column, rows behind the front (x), 4 wide. Drawn far to near (by distance)."""
    rng = np.random.default_rng(seed); jit = rng.normal(0, 0.12, (rows, 4, 2)); ph = rng.uniform(0, 1, (rows, 4))
    items = []
    for i in range(rows):
        for j, y in enumerate(COLS):
            x = front - i * 0.95; yy = y; st = int(t / per)
            if loose: x += jit[i, j, 0] * 2.5; yy += jit[i, j, 1]; st = int(t / per + ph[i, j] * 2)
            z = deck_z(x, d) + z0
            if rot_drop is not None and x > 0:
                a, fall = rot_drop; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                x, z = x * ca, YD - x * sa + 0.0; z -= fall * (0.5 + 0.5 * math.sin(i * 1.7 + j))
            if keep and not keep(x, yy): continue
            is_rio = (i, j) == RIO_AT
            if is_rio and rio_pose is not None: p = rio_pose
            elif pose == 'march': p = march(st)
            elif pose == 'scared': p = scared(st)
            elif pose == 'grin': p = march(st, eyes='half', mouth='smile')
            else: p = pose
            items.append(('rio' if is_rio else 'sol', (x, yy, z), p))
    C = F.pl.C; items.sort(key=lambda it: -((it[1][0] - C[0]) ** 2 + (it[1][1] - C[1]) ** 2 + (it[1][2] - C[2]) ** 2))
    for kind, P, p in items: F.actor(kind, P, p, tint=tint)


def bounce(t, a, per=0.82): return a * math.sin(2 * math.pi * t / per)


# ------------------------------------------------------------------ splash / water
def spray(F, t, P0, n=260, seed=17, power=1.0):
    if t <= 0: return
    rr = np.random.default_rng(seed); v = np.stack([rr.normal(0, 2.2, n), rr.normal(0, 1.8, n), rr.uniform(3, 10, n) * power], 1)
    tau = t * rr.uniform(0.7, 1.1, n)[:, None]; P = np.asarray(P0, float) + v * tau + np.array([0, 0, -4.9]) * tau ** 2
    ok = P[:, 2] > 0.02; F.dots(P[ok], rr.uniform(0.05, 0.16, n)[ok])


def crown(F, t, P0, R0=1.4, n=90, seed=9):
    """Crown splash: a ring of droplets thrown up and out, falling back; foam ring on the water."""
    if not 0 < t < 2.2: return
    rr = np.random.default_rng(seed); a = rr.uniform(0, 2 * math.pi, n); vz = rr.uniform(2.5, 7.5, n); vr = rr.uniform(1.0, 2.6, n)
    tau = t * rr.uniform(0.85, 1.1, n); z = vz * tau - 4.9 * tau ** 2; rad = R0 + vr * tau
    ok = z > 0.02; P = np.stack([P0[0] + rad * np.cos(a), P0[1] + rad * np.sin(a), z], 1)[ok]
    F.foam((P0[0], P0[1], 0.02), R0 + 1.2 * min(t, 1.5), R0 + 1.2 * min(t, 1.5), a=0.75 * max(0, 1 - t / 2.2))
    F.dots(P, rr.uniform(0.06, 0.14, n)[ok], alpha=0.9)


def swimmers(F, t, t_in, spots, rio=None, k=0):
    for i, (x, y) in enumerate(spots):
        up = ease((t - t_in - 0.12 * i) / 0.5)
        if up <= 0: continue
        z = -0.55 + 0.6 * up + 0.05 * math.sin(t * 3 + i)
        F.foam((x, y, 0.02), 0.45, 0.45, a=0.55 * up)
        is_rio = rio is not None and i == rio[0]
        pose = rio[1] if is_rio else dict(eyes=blink(k, 7 + i * 9, 'open'), mouth=('O', 'flat', 'smile')[i % 3])
        F.actor('rio' if is_rio else 'sol', (x, y, z), dict(pose, head=True), shadow=False)


# ------------------------------------------------------------------ shots (u 0..1 in shot, k frame in shot, f global frame)
def view(pl, P, s): return dict(s=s, c=pl.proj([P])[0][0])


def s1(u, k, f, t):         # hook: close on the far deck, it snaps and swings down, fast pull-out
    a = 55 * ease((t - 0.6) / 1.0) if t > 0.6 else 0.0; img, pl = level_plates('p01_hook_d', DROPS, a)
    s = lerp(1.35, 1.0, ease((t - 0.45) / 1.1)); c = pl.proj([(lerp(7, 1, ease((t - 0.45) / 1.1)), 0, 3.6)])[0][0]
    F = Frame(img, pl, s, c, shake=1.2 if 0.6 < t < 1.1 else 0, t=t)
    fall = max(0.0, t - 1.0) * 3.0
    column(F, 9.0 + 0.9 * t, t, rows=12, pose='march' if t < 0.7 else 'scared', rio_pose=scared(int(t / 0.41)) if t >= 0.7 else march(int(t / 0.41)),
           rot_drop=(a, fall), keep=lambda x, y: True)
    spray(F, t - 1.45, (6, 0, 0)); crown(F, t - 1.45, (6, 0, 0))
    return F


def s2(u, k, f, t):         # splash, heads pop up
    pl = plate('p02_water'); F = Frame(pl.img.astype(np.float32), pl, **view(pl, (lerp(2, 5, u), 0, 1.0), lerp(1.0, 1.22, ease(u))))
    tt = t - 1.72 + 0.27; spray(F, tt, (6, 0, 0), power=1.2); crown(F, tt, (6, 0, 0))
    F.foam((6, 0, 0.02), 3.5 * min(1, tt), 3.0 * min(1, tt), a=0.7)
    swimmers(F, t, 2.6, [(3.0, 3.5), (5.5, 1.0), (1.2, 5.8), (4.0, 5.0), (6.8, 2.6)], rio=(2, dict(eyes='wide', mouth='O')), k=k)
    return F


def s3(u, k, f, t):         # 1831: high wide, the column marches in on the left bank
    pl = plate('p03_wide'); F = Frame(pl.img.astype(np.float32), pl, **view(pl, (-20, 0, lerp(9, 4, ease(u))), lerp(1.2, 1.4, ease(u))))
    column(F, -21.0 + 0.9 * (t - 4.0), t); return F


def s4(u, k, f, t):         # Broughton: by the tower, tilt up the chain to the tower top
    pl = plate('p04_tower'); F = Frame(pl.img.astype(np.float32), pl, s=1.25, c=(pl.w * 0.5, lerp(pl.h * 0.62, pl.h * 0.38, ease(u))))
    column(F, -18.2 + 0.9 * (t - 5.28), t, rows=8); return F


def s5(u, k, f, t):         # carts and horses: the cart crosses, camera trucks along
    pl = plate('p05_side'); x = lerp(-2.0, -9.5, u)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (x - 0.8, 0, 4.4), 1.55))
    F.actor('horse', (x, -0.4, YD), dict(k=int(t / 0.22) % 2), shadow=True); return F


def s6(u, k, f, t):         # perfect step: the column marches onto the deck, side view
    pl = plate('p06_col_b3'); fr = -6.0 + 0.9 * (t - 11.24)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (fr - 2, 0, 4.0), lerp(1.12, 1.05, u)))
    column(F, fr, t, rio_pose=march(int(t / 0.41), eyes=blink(k, 30), mouth='smirk')); return F


BEATS = (13.32, 13.72, 14.10, 14.56)
def s7(u, k, f, t):         # left, right, left, right: low on the planks, a kick on every word
    pl = plate('p07_boots'); kick = max([math.exp(-(t - b) * 14) for b in BEATS if t >= b] + [0])
    F = Frame(pl.img.astype(np.float32), pl, s=1.06, ride=-10 * kick)
    st = sum(t >= b for b in BEATS)
    column(F, -5.6 + 0.6 * (t - 13.32), t, rows=8, pose=march(st), rio_pose=march(st, mouth='smirk')); return F


def s8(u, k, f, t):         # four men wide, from above
    pl = plate('p08_above'); F = Frame(pl.img.astype(np.float32), pl, **view(pl, (-4, 0, 3.2), lerp(1.25, 1.05, ease(u))))
    column(F, -3.8 + 0.9 * (t - 15.08), t); return F


def s9(u, k, f, t):         # the bridge starts to bounce: wide side view
    d = bounce(t, lerp(0.12, 0.32, u)) * 1.3; img, pl = level_plates('p09_span_b', [b * 1.3 for b in BOUNCE], d)
    F = Frame(img, pl, **view(pl, (0, 0, 5.2), 1.3)); column(F, 4.0 + 0.9 * (t - 17.96), t, d=d); return F


def s10(u, k, f, t):        # thought it was fun: front rows grin (camera rides the bounce)
    pl = plate('p10_front'); b = bounce(t, 0.2)
    F = Frame(pl.img.astype(np.float32), pl, s=1.06, ride=-b * 40)
    column(F, -1.2, t, pose='grin', rio_pose=march(int(t / 0.41), eyes='half', mouth='smile')); return F


def s11(u, k, f, t):        # whistling: push in on Rio
    pl = plate('p10_front'); b = bounce(t, 0.22); rp = (-1.2 - 0.95, COLS[2], YD + 1.25)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, rp, lerp(1.05, 1.5, ease(u))), ride=-b * 40)
    column(F, -1.2, t, pose='grin', rio_pose=march(int(t / 0.41), eyes=blink(k, 20, 'half'), mouth='O')); return F


def s12(u, k, f, t):        # stamped even harder: big bounce, shake
    d = bounce(t, lerp(0.3, 0.45, u)); img, pl = level_plates('p06_col_b', BOUNCE, d)
    F = Frame(img, pl, **view(pl, (-4, 0, 4.0), 1.1), shake=0.6, t=t)
    column(F, -2.5 + 0.5 * (t - 22.44), t, d=d, pose='grin', per=0.36); return F


def s13(u, k, f, t):        # a bolt snapped: crack glows, snap, nut flies, sparks, red flash
    snap = 25.72; s = lerp(1.0, 1.22, ease(u))
    if t < snap:
        pl = plate('p13_bolt', depth=False); F = Frame(pl.img.astype(np.float32), pl, s=s, shake=0.25 * ease((t - 25.3) / 0.4), t=t)
        g = ease((t - 24.95) / 0.75); F.glow_line([(1.5 + 0.06 * math.sin(i * 2.1), 2.66 + 0.012 * i, 2.95 + 0.07 * (i / 6 - 0.5)) for i in range(7)], [g] * 7, rad=0.02, gain=2.2)
        return F
    pl = plate('p13_nonut', depth=False); img = pl.img.astype(np.float32); q = t - snap
    nut = G.get('nut')
    if nut is None:
        b_ = plate('p13_bolt', depth=False).img.astype(np.float32); m_ = (np.abs(b_ - img).max(2) > 18).astype(np.uint8)
        n_, lab, st, _ = cv2.connectedComponentsWithStats(m_); big = 1 + int(np.argmax(st[1:, 4])) if n_ > 1 else 0
        m_ = cv2.GaussianBlur(((lab == big) * 255).astype(np.uint8), (0, 0), 1.2).astype(np.float32)
        n = np.dstack([b_, m_]); ys, xs = np.nonzero(m_ > 128); G['nut'] = nut = (n, (xs.mean(), ys.mean()))
    n, (cx, cy) = nut; sc = 1 + 2.5 * q; ang = 900 * q; dx, dy = 260 * q * pl.w / 720, (-380 * q + 900 * q * q) * pl.w / 720
    M = cv2.getRotationMatrix2D((cx, cy), ang, sc); M[:, 2] += (dx, dy)
    nw = cv2.warpAffine(n, M, (pl.w, pl.h)); a = nw[..., 3:4] / 255; img = img * (1 - a) + nw[..., :3] * a
    F = Frame(img, pl, s=s, shake=1.4 * math.exp(-q * 3), t=t)
    rr = np.random.default_rng(5); m = 60; v = np.stack([rr.normal(0, 1.2, m), rr.normal(0.4, 0.8, m), rr.uniform(0.5, 2.5, m)], 1)
    P = np.array([1.5, 2.7, 2.95]) + v * q + np.array([0, 0, -4.9]) * q * q
    F.glow_line(P, np.full(m, max(0, 1 - q * 2)), rad=0.006, gain=3.0, col=(1, 0.75, 0.35))
    F.tint((200, 20, 10), 0.35 * math.exp(-q * 5)); return F


def s14(u, k, f, t):        # one whole end dropped: wide, pull back
    a = 55 * ease((t - 26.3) / 1.5); img, pl = level_plates('p14_drop_d', DROPS, a)
    F = Frame(img, pl, **view(pl, (lerp(4, 0, ease(u)), 0, 3), lerp(1.2, 1.0, ease(u))), shake=0.8 if 26.3 < t < 26.9 else 0, t=t)
    fall = max(0.0, t - 26.9) * 3.0
    column(F, 9.0, t, rows=16, pose='scared' if t > 26.25 else 'march', rio_pose=scared(int(t / 0.41)), rot_drop=(a, fall),
           keep=lambda x, y: x > -14.5)
    spray(F, t - 27.7, (6, 0, 0), power=1.3); crown(F, t - 27.7, (6, 0, 0)); return F


def s15(u, k, f, t):        # dozens went down, nobody died: push in to water level, Rio pops up and smiles
    pl = plate('p02_water')
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (lerp(4.0, -1.5, ease(u)), lerp(2.0, 7.5, ease(u)), lerp(1.0, 0.45, ease(u))), lerp(1.0, 1.6, ease(u))))
    F.foam((6, 0, 0.02), 4.0, 3.4, a=0.55 * (1 - 0.5 * u))
    rio = dict(eyes=blink(k, 70, 'open'), mouth='smile' if t > 30.6 else 'O')
    spots = [(1.0, 5.0), (3.5, 3.2), (-2.6, 6.2), (2.2, 8.4), (5.6, 1.8), (-1.5, 7.5), (0.2, 9.6), (4.4, 5.6)]
    swimmers(F, t, 28.5, spots[:5] + spots[6:], k=k)
    swimmers(F, t, 30.05, [spots[5]], rio=(0, rio), k=k); return F


def s16(u, k, f, t):        # 20 men hurt + how can boots break a bridge? wet soldiers, push in to Rio, he shrugs
    pl = plate('p16_bank'); rp = (-21.4, 6.9, YD + 1.1)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (lerp(-20.5, -21.4, u), lerp(5, 6.9, u), YD + 1.0), lerp(1.0, 1.4, ease(u))))
    for (x, y) in ((-21.0, 4.3), (-19.0, 6.6)): F.actor('sol', (x, y, YD), dict(eyes='closed', mouth='flat'), lie=True, tint=(0.92, 0.95, 1.0))
    for i, (x, y) in enumerate(((-22.8, 5.0), (-19.6, 4.6), (-23.6, 7.6))):
        F.actor('sol', (x, y, YD), dict(eyes=blink(k, 20 + i * 31, 'half'), mouth='flat', arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2)), tint=(0.92, 0.95, 1.0))
    if t < 34.3: rio = dict(eyes=blink(k, 40, 'half'), mouth=talk(f, 'flat'), arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2))
    else: rio = dict(eyes='half', mouth=talk(f, 'smirk'), arm_l=(160, 0.6, 0.5), arm_r=(20, 0.6, 0.5))
    F.actor('rio', (-21.4, 6.9, YD), rio, tint=(0.94, 0.97, 1.0))
    drops = []
    for i, (x, y) in enumerate(((-22.8, 5.0), (-19.6, 4.6), (-21.4, 6.9))):
        for j in range(3):
            ph = (t * 1.4 + j / 3 + i * 0.37) % 1; drops.append((x + 0.15 * (j - 1), y, YD + 1.0 - 1.0 * ph * ph))
    F.dots(np.array(drops), np.full(len(drops), 0.025), col=(170, 210, 255), alpha=0.9); return F


def deck_pts(n=60): return [(x, 0.0, YD + 0.2) for x in np.linspace(XA, XB, n)]


def s17(u, k, f, t):        # DUSK: every bridge has its own rhythm; the empty bridge sways, a glow wave starts
    d = bounce(t, 0.2, per=1.6); img, pl = level_plates('p17_dusk_b', [-0.25, 0.0, 0.25], d)
    F = Frame(img, pl, **view(pl, (0, 0, 4), lerp(1.12, 1.0, ease(u))))
    g = ease((t - 37.4) / 0.8); P = deck_pts(); xs = np.array([p[0] for p in P]); xw = XA + ((t * 9) % 40)
    F.glow_line([(x, 0, deck_z(x, d) + 0.2) for x in xs], g * np.exp(-((xs - xw) / 2.5) ** 2), rad=0.6, gain=1.4); return F


def s18(u, k, f, t):        # push a swing at the right moment: Rio on a tree swing goes higher every time
    pl = plate('p18_swing'); piv = np.array([31.6, 6.0, 6.48])
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (31.1, 6.0, 5.0), 1.4)); Lr = 2.5; T = 2.2; A_ = math.radians(lerp(12, 30, ease((t - 39.98) / 3.1)))
    th = A_ * math.sin(2 * math.pi * (t - 39.98) / T); seat = piv + Lr * np.array([math.sin(th), 0, -math.cos(th)])
    ends = [seat + np.array([dx * math.cos(th), 0, dx * math.sin(th)]) for dx in (-0.28, 0.28)]
    o, _, _ = F.where([piv + np.array([-0.28, 0, 0]), piv + np.array([0.28, 0, 0])] + ends)
    for i in range(2): cv2.line(F.img, tuple(int(v) for v in o[i]), tuple(int(v) for v in o[2 + i]), (60, 44, 30), max(2, int(F.k * 5)), cv2.LINE_AA)
    cv2.line(F.img, tuple(int(v) for v in o[2]), tuple(int(v) for v in o[3]), (120, 80, 46), max(3, int(F.k * 12)), cv2.LINE_AA)
    back = math.sin(2 * math.pi * (t - 39.98) / T) < -0.8
    push = dict(RIF, hold=None, eyes='open', mouth='smile', arm_l=(-20, 0.75, 0.2), arm_r=(-10, 0.75, 0.2)) if back else dict(eyes='open', mouth='smile', arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2))
    F.actor('sol', (piv[0] - Lr * math.sin(A_) - 0.55, 6.25, YD), push)
    F.actor('rio', (seat[0], seat[1] - 0.05, seat[2] - 0.42), dict(legs='sit', eyes='open', mouth=talk(f, 'smile'), arm_l=(150, 0.6, 0.2), arm_r=(30, 0.6, 0.2)),
            shadow=False, rot=-math.degrees(th) * 0.5)
    return F


def s19(u, k, f, t):        # 74 men stepping together: the column marches at the camera, dolly back
    pl = plate('p19_low'); F = Frame(pl.img.astype(np.float32), pl, s=lerp(1.3, 1.02, ease(u)))
    column(F, -3.6 + 0.7 * (t - 43.12), t); return F


def s20(u, k, f, t):        # pushing at exactly the right moment: glow on each step, bounce grows
    d = bounce(t, lerp(0.18, 0.4, u)) * 1.3; img, pl = level_plates('p09_span_b', [b * 1.3 for b in BOUNCE], d)
    F = Frame(img, pl, **view(pl, (0, 0, 5.2), lerp(1.45, 1.25, ease(u)))); column(F, 5.5 + 0.9 * (t - 44.82), t, d=d)
    xs = np.linspace(XA, XB, 60); pulse = math.exp(-((t % 0.41) / 0.12))
    F.glow_line([(x, 0, deck_z(x, d) + 0.1) for x in xs], 0.9 * pulse * np.sin(np.pi * (xs - XA) / (XB - XA)), rad=0.9, gain=1.0); return F


def s21(u, k, f, t):        # again and again until something had to give: huge bounce, scared
    d = bounce(t, 0.45); img, pl = level_plates('p06_col_b', BOUNCE, d)
    F = Frame(img, pl, **view(pl, (-3.5, 0, 4.0), 1.15), shake=0.9, t=t, roll=3 * math.sin(t * 4.0))
    column(F, -2.0, t, d=d, pose='scared' if t > 47.8 else 'grin', rio_pose=scared(int(t / 0.41)) if t > 47.8 else None); return F


def s22(u, k, f, t):        # that's called resonance: Rio to camera, glow behind
    pl = plate('p10_front'); rp = (-1.2 - 0.95, COLS[2], YD + 1.2)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, rp, lerp(1.5, 1.62, u)))
    F.glow_line([(-7, 0.3, YD + 1.5)], [0.9], rad=2.5, gain=1.2)
    column(F, -1.2, t, pose=dict(RIF, eyes='half', mouth='flat'), rio_pose=dict(RIF, eyes=blink(k, 14), mouth=talk(f))); return F


def loose_col(F, front, t, rows=10, seed=3):
    column(F, front, t, rows=rows, loose=True, seed=seed, per=0.5)


def s23(u, k, f, t):        # new rule, break step: the officer raises a hand, the soldiers walk past out of step
    pl = plate('p23_entrance'); op = (-17.0, -1.3, YD)
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, (lerp(-17.0, -15.5, ease(u)), lerp(-1.3, 0, ease(u)), YD + 1.0), lerp(1.35, 1.0, ease(u * 1.4))))
    hand = t > 51.0
    loose_col(F, -19.0 + 1.2 * max(0.0, t - 51.8), t)
    F.actor('off', op, dict(eyes=blink(k, 50, 'open'), mouth=talk(f, 'flat') if hand else 'flat',
                            arm_l=(-110, 0.7, 0.2), arm_r=(150, 0.7, 0.2) if hand else (-70, 0.7, 0.2))); return F


def s24(u, k, f, t):        # London: old stone arch bridge, the blank warning plate, troops stroll past out of step
    pl = plate('p24_london'); F = Frame(pl.img.astype(np.float32), pl, **view(pl, (lerp(-12, -17, ease(u)), -3, YD + 1.6), lerp(1.05, 1.35, ease(u))))
    column(F, -16.5 + 1.0 * (t - 55.4), t, rows=8, loose=True, seed=5, per=0.5, z0=0.41); return F


def rio_x(t): return -6.0 + 1.1 * (min(t, 62.55) - 59.98)


def s25(u, k, f, t):        # if you march across a bridge: Rio alone, side view
    d = bounce(t, lerp(0.05, 0.14, u), per=0.8); img, pl = level_plates('p06_col_b', BOUNCE, d); x = rio_x(t)
    F = Frame(img, pl, **view(pl, (x, 0.45, 4.2), 1.3))
    F.actor('rio', (x, 0.45, deck_z(x, d)), march(int(t / 0.4), eyes=blink(k, 25), mouth=talk(f, 'smirk'))); return F


def s26(u, k, f, t):        # the bridge might start marching with you: it bounces, he freezes, winks
    pl = plate('p10_front'); x = -1.0 - 1.1 * (1 - ease(u)) * 0; a = min(0.6, 0.12 + 0.5 * (t - 61.58)); b = bounce(t, a, per=0.8)
    rp = (-1.6, 0.0, YD + 1.1)
    if t < 62.55: pose = march(int(t / 0.4), eyes=blink(k, 10), mouth=talk(f, 'smirk'))
    elif t < 62.95: pose = dict(RIF, eyes='wide', mouth='O')
    else: pose = dict(RIF, eyes='open', mouth='smirk', brows='one_up', fx=('wink',))
    F = Frame(pl.img.astype(np.float32), pl, **view(pl, rp, lerp(1.25, 1.55, ease(u))), ride=-b * 40 if t < 62.55 else 0,
              shake=0.5 if 62.55 < t < 62.95 else 0, t=t)
    F.actor('rio', (-1.6, 0.0, YD + (b * 0.3 if t < 62.55 else 0)), pose); return F


SHOT_FN = {'1': s1, '2': s2, '3': s3, '4': s4, '6': s5, '7': s6, '8': s7, '9': s8, '10': s9, '11': s10, '12': s11, '13': s12, '14': s13,
           '15': s14, '16': s15, '18': s16, '20': s17, '22': s18, '23': s19, '24': s20, '25': s21, '26': s22, '27': s23, '29': s24,
           '31': s25, '32': s26}
DUSK = {'20'}


def shots():
    import pandas as pd
    O = pd.read_csv(os.path.join(A, 'rio_clips/bridge_scene/shot_list_v3.csv'), dtype={'fn': str})
    return [(r.fn, int(round(r.start_s * FPS)), int(round(r.end_s * FPS)), r.transition_out) for r in O.itertuples()]


def shot_frame(sh, i, f):
    name, f0, f1, _ = sh[i]; n = f1 - f0; k = f - f0; u = min(max(k / max(n - 1, 1), 0), 1)
    F = SHOT_FN[name](u, k, f, f / FPS)
    if name in DUSK: pass
    return F.out()


TR = 4                                                              # half-length of a cut blend (frames)


def mblur(img, a):
    L = int(4 + 120 * a)
    if L < 5: return img
    kk = np.zeros((L, L), np.float32); kk[L // 2, :] = 1; return cv2.filter2D(img, -1, kk / kk.sum(), borderType=cv2.BORDER_REFLECT)


def zoom(img, z):
    if abs(z - 1) < 1e-3: return img
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def frame(sh, f):
    """Global frame f with the transitions: move = zoom-through, whip = smear, dissolve = cross-fade."""
    for i in range(len(sh) - 1):
        n0 = sh[i + 1][1]; j = f - n0; tr = sh[i][3]
        if -TR <= j < TR and tr in ('move', 'whip', 'dissolve'):
            q = (j + TR + 0.5) / (2 * TR); A_ = shot_frame(sh, i, f); B_ = shot_frame(sh, i + 1, f)
            if tr == 'move': A_ = zoom(A_, 1 + 0.12 * q); B_ = zoom(B_, 1 + 0.12 * (1 - q))
            if tr == 'whip': A_ = mblur(A_, q); B_ = mblur(B_, 1 - q)
            a = ease(q); return (A_ * (1 - a) + B_ * a).astype(np.uint8)
    i = max(j for j, s in enumerate(sh) if s[1] <= f); return shot_frame(sh, i, f)


def setup():
    import bridge_video_3d as BV
    _sprites(); G['rms'] = BV._rms()


def render_chunk(args):
    f0, f1, path = args
    if os.path.exists(path): return path, 0, 0
    setup(); sh = shots(); t0 = time.time()
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', path + '.tmp.mp4'], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        fr = frame(sh, f)
        if f < 4: a_ = (0.4, 0.25, 0.12, 0.04)[f]; fr = (fr * (1 - a_) + 255 * a_).astype(np.uint8)
        pr.stdin.write(np.ascontiguousarray(fr).tobytes())
    pr.stdin.close(); pr.wait(); os.replace(path + '.tmp.mp4', path); return path, f1 - f0, time.time() - t0


def audio(total):
    import bridge_video_3d as BV, pilots_video as PVa
    from scipy.io import wavfile
    SR = BV.SR; n = int(total * SR); _, v = wavfile.read(os.path.join(BV.SCR, '_voice.wav')); v = v.astype(np.float64) / 32767
    v = np.pad(v, (0, max(0, n - len(v))))[:n]; bed = PVa.music(total) * 0.08; fx = np.zeros(n)
    for at, nm, g, ln in BV.SFX:
        x = BV.load_sfx(nm, int(ln * SR)) * g * 0.35; s0 = int(at * SR); e = min(n, s0 + len(x)); fx[s0:e] += x[:e - s0]
    mix = v + bed + fx; mix /= np.abs(mix).max() * 1.05
    wav = os.path.join(SCR, '_audio.wav'); wavfile.write(wav, SR, (np.stack([mix, np.roll(mix, int(0.008 * SR))], 1) * 32767).astype(np.int16))
    return wav


def stills(names):
    setup(); sh = shots(); idx = {s[0]: i for i, s in enumerate(sh)}; os.makedirs(SCR, exist_ok=True); outs = []
    for nm in names:
        i = idx[nm]; _, f0, f1, _ = sh[i]
        for q, f in zip('abc', (f0, (f0 + f1) // 2, f1 - 1)):
            p = os.path.join(SCR, f'still_{nm}_{q}.jpg'); cv2.imwrite(p, cv2.cvtColor(shot_frame(sh, i, f), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88]); outs.append(p)
    return outs


def main():
    os.makedirs(SCR, exist_ok=True); a = sys.argv[1:]
    if '--still' in a:
        names = a[a.index('--still') + 1:] or [s[0] for s in shots()]; print('\n'.join(stills(names))); return
    sh = shots(); N = sh[-1][2]; nch = 8; b = np.linspace(0, N, nch + 1).astype(int)
    jobs = [(int(b[i]), int(b[i + 1]), os.path.join(SCR, f'chunk_{i}.mp4')) for i in range(nch)]
    from multiprocessing import Pool
    t0 = time.time()
    with Pool(4) as pool:
        for p, n, dt in pool.imap_unordered(render_chunk, jobs): print(f'{os.path.basename(p)} {n} frames {dt:.0f}s  total {time.time() - t0:.0f}s', flush=True)
    lst = os.path.join(SCR, 'chunks.txt'); open(lst, 'w').write(''.join(f"file '{j[2]}'\n" for j in jobs))
    vid = os.path.join(SCR, '_silent.mp4'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    setup(); wav = audio(N / FPS); os.makedirs(OUT, exist_ok=True); mp4 = os.path.join(OUT, 'bridge_rio_v4_real3d.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4], check=True)
    print(mp4)


if __name__ == '__main__':
    main()

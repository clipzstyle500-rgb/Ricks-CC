#!/usr/bin/env python3
"""Bridge Short v1: 'The Bridge That Fell to Marching Feet', every frame rendered in the 3D bridge set (rio_3d_bridge).
Same method as the pilots v6 video: real 3D camera paths (Ricks speed curve), 'move' transitions = one continuous
camera move between shots, whips with a 4-frame dissolve, 4-frame dissolves for time jumps, Rio lip-sync from the
voice loudness, 3-frame blinks, one-smear-frame head turns. SFX on actions only. Captions OFF. No words anywhere.
    python bridge_video_3d.py [--only SHOT ...] [--still]   -> rio_clips/bridge_scene/video/bridge_rio_v1.mp4
"""
import math, os, sys, subprocess, time
import numpy as np, cv2, pandas as pd
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cam3d import Cam, Tex, W, H
import pilots_video_3d as PV
from pilots_video_3d import prof, ease, lerp

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, SR, PAD = 30, 44100, 3
VOICE = os.path.join(A, 'rio_clips/voice/bridge_rio_fast.mp3')
SCR = '/tmp/claude-0/s/543218172822/scratchpad/bridge_v3_frames'
OUT = os.path.join(A, 'rio_clips/bridge_scene/video')
SFX_DIR = os.path.join(A, 'rio_clips/sfx')
M = {}

# ------------------------------------------------------------------ camera (with probe for 'move' transitions)
class _Probe(Exception): pass
PROBE, CAMCTL = [False], [None]
MOVE_GAIN = 1.4


def cam(u, p0, t0, p1, t1, roll=(0, 0), fov=(55, 55), arc=0.0, shake=0.0, t=0.0, rb=0.0):
    p0 = np.asarray(p1, float) + MOVE_GAIN * (np.asarray(p0, float) - np.asarray(p1, float))   # v3: bigger moves in every shot
    t0 = np.asarray(t1, float) + MOVE_GAIN * (np.asarray(t0, float) - np.asarray(t1, float))
    e = prof(u); P = lerp(p0, p1, e); T = lerp(t0, t1, e)
    if rb: P, T = ride(P, rb), ride(T, rb)                       # camera on the deck rides the bounce
    if arc: P = P + np.array([arc * math.sin(math.pi * e), 0, 0])
    r = roll[0] + (roll[1] - roll[0]) * e; fv = fov[0] + (fov[1] - fov[0]) * e
    if shake:                                                     # hand-held shake on impacts (smooth, not random jitter)
        P = P + shake * np.array([0.05 * math.sin(t * 37), 0.07 * math.sin(t * 29 + 1), 0]); r += shake * 2.5 * math.sin(t * 23)
    if PROBE[0]: raise _Probe((P, T, r, fv))
    if CAMCTL[0]: P, T, r, fv = CAMCTL[0](P, T, r, fv)
    return Cam(P, T, r, fv)


def probe(name, k, f, n):
    PROBE[0] = True
    try: SHOT_FN[name](k / max(n - 1, 1), k, f, n)
    except _Probe as e: return e.args[0]
    finally: PROBE[0] = False


def ride(P, b1):
    """Camera standing on the deck rides the bounce."""
    B = M['B']; x = min(max((P[0] - B.X0) / (B.X1 - B.X0), 0), 1)
    return np.asarray(P, float) + np.array([0, b1 * math.sin(math.pi * x) * 0.8, 0])


# ------------------------------------------------------------------ talk / blink
def _rms():
    wv = os.path.join(SCR, '_voice.wav'); os.makedirs(SCR, exist_ok=True)
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), wv], check=True)
    from scipy.io import wavfile
    _, v = wavfile.read(wv); v = v.astype(np.float64) / 32767; hop = SR // FPS
    r = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(len(v) // hop + 1)])
    return r / (np.percentile(r, 95) + 1e-9)


def talk(f, rest='smile'):
    PV.RMS = M['rms']; return PV.talk(f, rest)


blink = PV.blink


def build():
    import rio_3d_bridge as B, ricks_match as RM, milo_3d_sets as S
    import rich_grade as G
    B.build(); M.update(B=B, RM=RM, S=S, G=G, rms=_rms(), nut=nut_sprite(), bolt=bolt_sprites())
    bl = np.zeros((80, 200, 4), np.uint8); yy, xx = np.mgrid[0:80, 0:200]; e = ((xx - 100) / 96.0) ** 2 + ((yy - 40) / 36.0) ** 2
    bl[..., :3] = (24, 18, 34); bl[..., 3] = (np.clip(1 - e, 0, 1) ** 0.7 * 150).astype(np.uint8); M['blob'] = Tex(bl)
    st, ss = B.stone_tex(s=0.04, Wd=16.0, Hh=5.5, col=(186, 176, 160), arch=(5.0, 11.0, 4.4)); M['arch'] = (st, ss)
    br = np.zeros((24, 200, 4), np.uint8); br[..., :3] = (110, 76, 48); br[:4, :, :3] = 34; br[-4:, :, :3] = 34; br[..., 3] = 255; M['branch'] = Tex(br)


def trim():
    S = M['S']
    while len(S._cache) > 60: S._cache.pop(next(iter(S._cache)))


def bolt_sprites():
    """Big readable hanger bolt for the snap close-up (1 px = 1/600 m): bottom = bracket plate + rod stub (+crack variant),
    top = the rod above the break. The nut is drawn separately so it can fly off."""
    def bot(crack):
        im = Image.new('RGBA', (360, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([155, 110, 205, 215], fill=(92, 96, 104), outline=(18, 18, 22), width=5); d.line([(165, 115), (165, 210)], fill=(150, 156, 166), width=6)
        d.rectangle([10, 205, 350, 296], fill=(70, 74, 82), outline=(18, 18, 22), width=6)
        for x in (45, 315): d.ellipse([x - 16, 234, x + 16, 266], fill=(120, 124, 132), outline=(18, 18, 22), width=4)
        if crack:
            pts = [(150, 128), (168, 138), (180, 124), (192, 140), (210, 130)]
            d.line(pts, fill=(255, 150, 40), width=14); d.line(pts, fill=(255, 245, 200), width=5)
        a = np.asarray(im); t = Tex(a); return t, (180, 300)
    im = Image.new('RGBA', (80, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([15, 0, 65, 615], fill=(92, 96, 104), outline=(18, 18, 22), width=5); d.line([(25, 4), (25, 610)], fill=(150, 156, 166), width=6)
    top = Tex(np.asarray(im)), (40, 615)
    return dict(bot=bot(False), crack=bot(True), top=top)


def nut_sprite():
    im = Image.new('RGBA', (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.regular_polygon((100, 100, 90), 6, fill=(96, 100, 108), outline=(20, 20, 24)); d.ellipse([62, 62, 138, 138], fill=(40, 40, 44))
    return Tex(np.asarray(im)), (100, 100)


# ------------------------------------------------------------------ world state shared by shots (continuous across cuts)
def t_of(f): return f / FPS
def step_of(t, per=0.41): return int(t / per)
MARCH_T0, MARCH_V = 11.24, 0.9


def front(t): return 1.0 + MARCH_V * (min(t, 24.9) - MARCH_T0)


def troops(fr, rio=(0, 3), rows=18):
    return M['B'].troop(front=fr, rows=rows, rio=rio)


def bounce_res(t, a, per=0.82, a2=0.0):
    """Deck bounce: mode-1 amplitude a (metres), one cycle per two steps (left + right)."""
    s = math.sin(2 * math.pi * t / per); return (a * s, a2 * math.sin(4 * math.pi * t / per))


def RIO(**kw):
    d = dict(hold='rifle', arm_r=(-75, 0.55, 0.25), legs=(0.0, 0.0)); d.update(kw); return d


SCARED = dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2), legs=(-0.15, 0.15))
HAPPY = lambda st: dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='happy', mouth='grin', legs=(-0.12, 0.12) if st % 2 else (0.12, -0.12))


GRADE = ['rich', {}]


def R(c, dark=0.0, glow2d=None, flash=0.0, mood=None, **kw):
    """render + colour match -> uint8. v2: red coats protected from the purple shadow pull; dark = night/dramatic grade
    (0..1); glow2d = deck position 0..1 of a warm additive glow drawn after the dark grade; flash = red rim flash 0..1."""
    B = M['B']
    if GRADE[0] == 'rich':                                                           # v3: no haze stack; one clean rich grade
        x = B.render(c, grade=False, **kw); x8 = (np.clip(x, 0, 1) * 255).astype(np.uint8) if x.dtype != np.uint8 else x
        from cam3d import sun_screen
        (sx_, sy_), front_ = sun_screen(c, -B.SUN_L)
        y = M['G'].grade(x8, sun=0.22 if front_ else 0.15, sun_xy=(sx_, sy_), **GRADE[1]).astype(np.float32) / 255
        return _finish(c, y, dark, glow2d, flash, mood)
    x = B.render(c, **kw); x8 = (np.clip(x, 0, 1) * 255).astype(np.uint8) if x.dtype != np.uint8 else x
    r, g, b = [x8[..., i].astype(np.float32) for i in range(3)]
    red = np.clip((r - 1.35 * np.maximum(g, b)) / 30, 0, 1); red = cv2.GaussianBlur(red, (0, 0), 1.5)
    y = M['RM'].apply(x8, protect=red).astype(np.float32) / 255
    return _finish(c, y, dark, glow2d, flash, mood)


def _finish(c, y, dark, glow2d, flash, mood):
    if mood == 'gold':                                                               # warm the land, keep the sky blue
        land = np.clip((y[..., 0] + y[..., 1] - 1.6 * y[..., 2] + 0.2) / 0.4, 0, 1)[..., None]
        y = y * (1 + land * np.asarray((0.07, 0.02, -0.08), np.float32))
    if mood == 'cold': y = y * np.asarray((0.88, 0.96, 1.1), np.float32)
    if dark:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vg = 1 - 0.55 * (np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 1.6) ** 2
        y = y * (1 - dark * np.asarray((0.62, 0.58, 0.42), np.float32)) * (1 - dark * (1 - np.clip(vg, 0, 1)))[..., None]
    if glow2d is not None:
        B = M['B']; yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32); gl = np.zeros_like(xx)
        for xs in np.linspace(B.X0, B.X1, 31):
            wgt = math.exp(-((xs - (B.X0 + glow2d * (B.X1 - B.X0))) / 3.5) ** 2) * 0.9 + 0.1
            (px, py), z = c.proj(B.deck_pt(xs, 0.3, 0.0, 0.0))
            if z <= 0.1: continue
            rad = max(18.0, 1400.0 / z); gl += wgt * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (2 * rad ** 2))
        gl = cv2.resize(np.clip(gl, 0, 1.2), (W, H))[..., None]
        y = 1 - (1 - np.clip(y, 0, 1)) * (1 - 1.0 * np.clip(gl, 0, 1) * np.asarray((1.0, 0.72, 0.3), np.float32))
    if flash:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rim = np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - 0.3) / 0.35, 0, 1)
        y = y + flash * rim[..., None] * np.asarray((0.75, 0.05, 0.02), np.float32)
    return (np.clip(y, 0, 1) * 255).astype(np.uint8)


def swimmers(t, t_in, rio=None, n=14, seed=4):
    """Heads in the river near the fallen end; bob, pop up after t_in."""
    B = M['B']; rr = np.random.default_rng(seed); out = []
    for i in range(n):
        x, z, d0 = rr.uniform(5.5, 14.0), rr.uniform(-3.0, 3.2), rr.uniform(0, 0.6)
        if t < t_in + d0: continue
        bob = 0.06 * math.sin(t * 5 + i); pose = dict(eyes='wide' if i % 3 else 'squint', mouth='O' if i % 2 else 'teeth', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2))
        P = [x, 0.0, z]; out.append((P, lambda F, P=P, pose=pose, bob=bob: B.swimmer(F, 'Soldier', pose, P, bob)))
    if rio is not None:
        P, pose = rio; out.append((P, lambda F, P=P, pose=pose: B.swimmer(F, 'Rifleman', pose, P, 0.05 * math.sin(t * 4))))
    return out


def drips(t, P, n=6, seed=0, h=1.6):
    """Water dripping off a wet soldier: small drops falling from body height, looping."""
    B = M['B']; rr = np.random.default_rng(seed); out = []
    for i in range(n):
        ph = rr.uniform(0, 1); dx, dz = rr.uniform(-0.35, 0.35), rr.uniform(-0.05, 0.15); q = (t * 1.6 + ph) % 1
        Q = [P[0] + dx, P[1] + h * (0.9 - q * 0.9), P[2] + dz]
        out.append((np.array(Q) + [0, 0, 0.3], lambda F, Q=Q: F.billboard(*B.T_['dropl'], Q, 0.09)))
    return out


# ------------------------------------------------------------------ shots
def s1(u, k, f, n):   # hook: close on the boots at the far end, the deck snaps and swings down, fast pull-out
    B = M['B']; t = t_of(f); fr = front(24.9); dr = 0.8 * ease((u - 0.22) / 0.78)
    u = max(0.0, (u - 0.35) / 0.65); dr = 0.8 * ease((u - 0.05) / 0.6)                  # v3: hold on the boots 0.6 s, then snap + pull-out
    c = cam(u, [15.2, 3.8, 3.6], [12.6, 3.75, 1.0], [14.2, 2.0, 13.5], [8.5, 2.6, 0.0], roll=(0, -9), fov=(52, 60), shake=0.6 if u > 0.2 else 0, t=t)
    return R(c, drop=dr, step=step_of(t, 0.3), rio_pose=SCARED if dr > 0.03 else RIO(legs=(-0.12, 0.12) if step_of(t, 0.3) % 2 else (0.12, -0.12)),
             troops=troops(fr), focus=9, ap=0.4)


def s2(u, k, f, n):   # splash
    B = M['B']; t = t_of(f); st = (t - 1.6) / 1.6
    c = cam(u, [7.5, 2.6, 13.5], [13.0, 1.6, 0.0], [8.8, 2.0, 11.0], [13.0, 1.4, 0.0], roll=(4, 1), fov=(58, 54), shake=max(0, 0.8 - u), t=t)
    near = [sd for sd in troops(front(24.9)) if sd['x'] < B.XB]
    ex = swimmers(t, 2.4, rio=([11.8, 0.0, 2.6], dict(eyes='wide', mouth='O', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2))) if t > 2.7 else None)
    return R(c, drop=1.0, troops=near, splash=min(1.0, max(0.02, st)), extras=ex, focus=11, ap=0.4)


def approach(t):      # the column on the left bank walking in (shots 3-5)
    return -24.0 + 1.0 * (t - 4.0)


def s3(u, k, f, n):   # 1831: high crane down onto the intact bridge
    t = t_of(f)
    c = cam(u, [-30, 21, 34], [-4, 4, 0], [-24, 13, 26], [-4, 4, 0], fov=(52, 50))
    return R(c, mood='gold', troops=troops(approach(t), rows=18), step=step_of(t), focus=30, ap=0.2)


def s4(u, k, f, n):   # Broughton + only 5 years old: arc round the left tower, then tilt up the fresh chain to the tower top
    t = t_of(f)
    c = cam(u, [-26, 6.5, 11], [-16, 8.0, 0], [-10, 5.6, 13], [-13.5, 9.6, 0.5], fov=(55, 54), arc=-2.0)
    return R(c, mood='gold', troops=troops(approach(t)), step=step_of(t), focus=14, ap=0.3)


def s5(u, k, f, n):   # only 5 years old: push in on the fresh chain + tower top
    t = t_of(f)
    c = cam(u, [-5.5, 4.4, 1.2], [-16, 8.0, 1.6], [-7.5, 4.6, 1.0], [-16, 9.0, 1.8], fov=(64, 60))
    return R(c, troops=troops(approach(t)), step=step_of(t), focus=6, ap=0.6)


def s6(u, k, f, n):   # carts and horses: truck along with the cart
    B = M['B']; t = t_of(f); x = -11 + 2.6 * (t - 8.46); kf = (f // 5) % 2
    def cart(F, x=x, kf=kf): F.billboard(*B.T_['horse'][kf], [x, B.YD, 0.4], 2.4)
    c = cam(u, [x - 4.5, 6.2, 10.5], [x - 0.5, 4.3, 0], [x - 1.0, 6.0, 9.0], [x + 0.5, 4.2, 0], fov=(52, 50))
    return R(c, mood='gold', troops=[], extras=[([x, B.YD + 1, 0.4], cart)], focus=8.5, ap=0.5)


def s7(u, k, f, n):   # marching in perfect step: side truck with the column
    t = t_of(f); fr = front(t)
    c = cam(u, [fr - 3.5, 3.95, 7.6], [fr - 1.6, 4.25, 0.8], [fr + 0.4, 3.9, 6.6], [fr - 0.4, 4.3, 0.8], fov=(42, 40))   # low + further out: chain stays above
    return R(c, troops=troops(fr), step=step_of(t), hide_chain=True, focus=6.5, ap=0.5)


WORDS_LR = (13.32, 13.72, 14.10, 14.56)


def s8(u, k, f, n):   # left, right, left, right: boots on the beat
    t = t_of(f); fr = front(t); st = sum(t >= w for w in WORDS_LR)
    kick = max([math.exp(-(t - w) * 10) for w in WORDS_LR if t >= w] + [0]) * 0.06
    c = cam(u, [fr + 1.7, 3.45, 1.85], [fr - 0.8, 3.6, 0.9], [fr + 1.3, 3.42, 1.8], [fr - 0.6, 3.65, 0.9], fov=(48, 46), shake=kick * 8, t=t)
    return R(c, troops=troops(fr), step=st, bounce=(-kick, 0), focus=2.6, ap=1.0)


def s9(u, k, f, n):   # four men wide: crane UP over the column (v2: pull-out, not another push-in)
    t = t_of(f); fr = front(t)
    c = cam(u, [fr + 2.5, 8.5, 4.2], [fr - 4, 3.2, 0], [fr + 6.5, 13.5, 7.5], [fr - 4, 3.2, 0], fov=(52, 55))
    return R(c, troops=troops(fr), step=step_of(t), bounce=bounce_res(t, 0.04 * (u)), focus=10, ap=0.3)


def s10(u, k, f, n):  # bridge started to bounce: wide side view, PAN along the deck (v2)
    t = t_of(f); fr = front(t)
    c = cam(u, [-1, 5.4, 23], [-7, 4, 0], [1, 5.2, 22.5], [6, 3.8, 0], fov=(52, 50))
    return R(c, troops=troops(fr), step=step_of(t), bounce=bounce_res(t, 0.15 + 0.25 * u), focus=22, ap=0.2)


def s11(u, k, f, n):  # thought it was fun: grins (camera rides the bounce)
    t = t_of(f); fr = front(t); b = bounce_res(t, 0.4); st = step_of(t)
    c = cam(u, [fr + 3.8, 4.7, 3.8], [fr - 1, 4.3, 0.6], [fr + 3.2, 4.6, 3.3], [fr - 1, 4.3, 0.6], fov=(50, 48), rb=b[0])
    pf = lambda sd, pose, cost: (HAPPY(sd['row'] + st), cost)
    return R(c, troops=troops(fr), step=st, bounce=b, rio_pose=HAPPY(st), pose_fn=pf, focus=4, ap=0.8)


def s12(u, k, f, n):  # whistling: push in on Rio
    B = M['B']; t = t_of(f); fr = front(t); b = bounce_res(t, 0.4); st = step_of(t); rx = fr
    c = cam(u, [rx + 2.8, 4.75, 3.2], [rx, 4.35, 1.35], [rx + 1.9, 4.65, 2.6], [rx, 4.4, 1.35], fov=(46, 44), rb=b[0])
    rio = RIO(eyes=blink(k, 20, 'happy'), mouth='O', legs=(-0.12, 0.12) if st % 2 else (0.12, -0.12), **PV.turn(k, 6, 0.35, 0.0))
    pf = lambda sd, pose, cost: (HAPPY(sd['row'] + st), cost)
    return R(c, troops=troops(fr), step=st, bounce=b, rio_pose=rio, pose_fn=pf, focus=2.8, ap=1.0)


def s13(u, k, f, n):  # stamped even harder: big bounce, shake
    t = t_of(f); fr = front(t); st = step_of(t, 0.3); b = bounce_res(t, 0.45 + 0.35 * u, per=0.6, a2=0.12)
    c = cam(u, [fr + 4.5, 4.0, 8.5], [fr - 3, 4.0, 0], [fr + 3.5, 3.8, 7.0], [fr - 3, 4.1, 0], roll=(0, 5), fov=(54, 52), shake=0.6, t=t)
    pf = lambda sd, pose, cost: (HAPPY(sd['row'] + st), cost)
    return R(c, troops=troops(fr), step=st, bounce=b, rio_pose=HAPPY(st), pose_fn=pf, focus=8, ap=0.4)


SNAP_T = 25.72


def s14(u, k, f, n):  # a bolt snapped: DARK close-up on one big hanger bolt; crack, snap, nut flies, sparks, red flash
    B = M['B']; t = t_of(f); fr = front(t); dt = t - SNAP_T
    b = bounce_res(t, 0.5, per=0.6) if dt < 0 else (0.0, 0.0); dr = 0.0 if dt < 0 else min(0.06, dt * 0.2)
    P = np.array(B.deck_pt(3.0, 0.0, 2.15, dr)) + [0, 0.02, 0]; brk = P + [0, 0.30, 0]; Bt = M['bolt']; nt, na = M['nut']
    jig = 0.012 * math.sin(t * 60) if -0.45 < dt < 0 else 0.0
    def bolt(F, dt=dt, jig=jig):
        F.billboard(*(Bt['crack'] if dt > -0.4 else Bt['bot']), list(P), 0.5)
        if dt < 0: F.billboard(*Bt['top'], list(brk + [jig, 0, 0]), 1.03); F.billboard(nt, na, list(P + [0, 0.12, 0.02]), 0.2)
        else:
            F.billboard(*Bt['top'], list(brk + np.array([0.25, 2.2, 0]) * dt + [0, 0.05, 0]), 1.03, angle=-25 * min(1, dt * 3))
            Pn = P + [0, 0.12, 0.02] + np.array([1.2, 2.6, 0.9]) * dt + np.array([0, -4.9, 0]) * dt ** 2
            F.billboard(nt, na, list(Pn), 0.2, angle=dt * 900)
    ex = [(P + [0, 0, 1.2], bolt)]                                                  # sorted in front of the near rail
    if dt >= 0:
        rr = np.random.default_rng(9); v = np.stack([rr.normal(0, 2.0, 120), rr.uniform(0.5, 4, 120), rr.uniform(0.3, 2.5, 120)], 1); tau = min(dt, 0.6)
        sp = brk + v * tau + np.array([0, -4.9, 0]) * tau ** 2
        ex.append((brk + [0, 0, 0.3], lambda F, sp=sp, a=max(0, 1 - dt * 2.2): F.dots(sp, (1.0, 0.72, 0.3), 3.5 * a, size=0.014) if a > 0 else None))
    c = cam(u, [3.75, 4.15, 3.95], [3.0, 3.75, 2.15], [3.45, 4.0, 3.45], [3.0, 3.75, 2.15], fov=(44, 40), shake=1.4 if 0 <= dt < 0.5 else 0.3, t=t)
    fl = math.exp(-dt * 7) if dt >= 0 else 0.0
    return R(c, dark=0.85, flash=fl, drop=dr, troops=[sd for sd in troops(fr) if abs(sd['x'] - 3.0) > 3], step=step_of(t, 0.3), bounce=b, extras=ex, focus=1.9, ap=1.6)


def drop_of(t): return 0.06 + 0.94 * ease((t - 26.3) / 1.5)


def s15(u, k, f, n):  # one whole end dropped into the river: wide
    t = t_of(f); dr = drop_of(t); st = (t - 27.75) / 1.6
    c = cam(u, [5, 6.5, 24], [6, 3, 0], [8.5, 4.0, 18], [7, 2.4, 0], roll=(0, -4), fov=(52, 56), shake=0.5 if t > 27.6 else 0, t=t)
    return R(c, mood='cold', drop=dr, troops=troops(front(t)), rio_pose=SCARED, splash=st if st > 0 else None, focus=18, ap=0.2)


def s16(u, k, f, n):  # soldiers went down + nobody died: splash, push in to water level, Rio pops up and smiles (v2: merged)
    B = M['B']; t = t_of(f); st = min(1.0, (t - 27.75) / 1.6); up = ease((t - 30.6) / 0.3)
    rio = dict(eyes='half' if t < 31.2 else blink(k, 30, 'happy'), mouth='small' if t < 31.2 else 'smile', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2))
    c = cam(u, [9.0, 1.5, 11.0], [12.5, 1.6, 0], [8.6, 0.85, 6.6], [10.6, 0.8, 3.4], roll=(-3, 0), fov=(56, 46))
    near = [sd for sd in troops(front(24.9)) if sd['x'] < B.XB]
    ex = swimmers(t, 29.0, seed=5)
    if t > 30.5: ex.append(([10.5, 0, 3.6], lambda F, up=up: B.swimmer(F, 'Rifleman', rio, [10.5, -0.6 * (1 - up), 3.6], 0.04 * math.sin(t * 4))))
    return R(c, mood='cold', drop=1.0, troops=near, splash=st if st < 1 else None, extras=ex, rio_pose=SCARED, focus=lerp(9, 3.6, ease(u)), ap=lerp(0.4, 0.9, ease(u)))


def s17(u, k, f, n):  # nobody died: heads bob, Rio pops up and smiles
    B = M['B']; t = t_of(f); up = ease((t - 30.6) / 0.3)
    rio = dict(eyes='half' if t < 31.2 else blink(k, 30, 'happy'), mouth='small' if t < 31.2 else 'smile', arm_l=(165, 0.8, 0.2), arm_r=(15, 0.8, 0.2))
    c = cam(u, [8.0, 0.8, 7.6], [10.8, 0.75, 3.0], [8.6, 0.85, 6.6], [10.6, 0.8, 3.4], fov=(50, 46))
    near = [sd for sd in troops(front(24.9)) if sd['x'] < B.XB]
    ex = swimmers(t, 20.0, seed=5) + [([10.5, 0, 3.6], lambda F, up=up: B.swimmer(F, 'Rifleman', rio, [10.5, -0.6 * (1 - up), 3.6], 0.04 * math.sin(t * 4)))]
    return R(c, drop=1.0, troops=near, extras=ex, rio_pose=SCARED, focus=3.6, ap=0.9)


BANK = [(18.0, -1.0), (19.4, 1.2), (20.6, -0.4), (21.8, 1.6), (22.6, -1.6), (17.6, 2.4), (23.6, 0.6)]


def s18(u, k, f, n):  # 20 men hurt + how can boots break a bridge? wet soldiers, push in to Rio, he turns and shrugs (v2: merged)
    B = M['B']; t = t_of(f); ex = []
    for i, (x, z) in enumerate(BANK):
        P = [x, B.YD, z]; lying = i in (2, 4)
        pose = dict(eyes='closed' if lying else 'half', mouth='flat' if i % 2 else 'small', arm_l=(-120, 0.7, 0.2), arm_r=(-60, 0.7, 0.2))
        if lying: ex.append(([x - 0.7, B.YD, z - 0.4], lambda F, P=P: F.decal(M['blob'], [P[0] - 0.75, P[1] + 0.01, P[2]], 1.9)))
        ex.append((P, lambda F, P=P, pose=pose, lying=lying: B.person(F, 'Soldier', pose, [P[0] - (0.7 if lying else 0), P[1] + (0.1 if lying else 0), P[2]], F.cam, 90 if lying else 0)))
        if not lying: ex += drips(t, P, 4, seed=i)
    Pr = [20.5, B.YD, 5.0]; ts = int((33.4 - 31.86) * FPS)
    if t < 33.28: pose = dict(eyes=blink(k, 14, 'half'), mouth='flat', arm_l=(-120, 0.7, 0.2), arm_r=(-60, 0.7, 0.2), **PV.turn(k, ts, 0.0, -0.35))
    else:
        shrug = ease((t - 35.0) / 0.3)
        arms = dict(arm_l=PV.arm((-120, 0.7, 0.2), (165, 0.8, 0.2), shrug), arm_r=PV.arm((-60, 0.7, 0.2), (15, 0.8, 0.2), shrug))
        pose = dict(eyes=blink(k, 40, 'open'), mouth=talk(f), brows='up' if shrug > 0.5 else 'flat', **PV.turn(k, ts, -0.35, 0.0), **arms)
    ex.append((Pr, lambda F: B.person(F, 'Rifleman', pose, Pr, F.cam))); ex += drips(t, Pr, 6, seed=11)
    c = cam(u, [14.6, 5.0, 10], [20, 4.0, 0], [22.2, 4.6, 8.2], [19.8, 4.25, 4.2], fov=(54, 46), arc=-1.5)
    return R(c, drop=1.0, troops=[], extras=ex + swimmers(t, 0, n=5, seed=8), focus=lerp(10, 3.0, ease(u)), ap=lerp(0.3, 0.9, ease(u)))


def s19(u, k, f, n):  # how can boots break a bridge that carries horses? Rio talks to camera
    B = M['B']; t = t_of(f); Pr = [20.5, B.YD, 5.0]
    lk = PV.turn(k, 5, -0.35, 0.0)
    shrug = ease((t - 35.0) / 0.3)
    arms = dict(arm_l=PV.arm((-120, 0.7, 0.2), (165, 0.8, 0.2), shrug), arm_r=PV.arm((-60, 0.7, 0.2), (15, 0.8, 0.2), shrug))
    pose = dict(eyes=blink(k, 40, 'open'), mouth=talk(f), brows='up' if shrug > 0.5 else 'flat', **lk, **arms)
    ex = [(Pr, lambda F: B.person(F, 'Rifleman', pose, Pr, F.cam))] + drips(t, Pr, 5, seed=3)
    c = cam(u, [23.6, 4.7, 9.6], [18.5, 4.0, 3.0], [22.4, 4.6, 8.0], [19.6, 4.25, 4.0], fov=(50, 46))
    return R(c, drop=1.0, troops=[], extras=ex + swimmers(t, 0, n=5, seed=8), focus=2.8, ap=0.9)


def s20(u, k, f, n):  # rhythm + likes to sway: DUSK, empty bridge sways, a warm glow wave starts running along it (v2: merged, dark)
    t = t_of(f); g = ((t - 38.16) / 1.3) % 1.0 if t > 37.9 else None
    c = cam(u, [-9, 8, 19], [0, 4, 0], [4, 6.0, 13.5], [2, 3.4, 0], fov=(54, 50))
    return R(c, dark=0.72, glow2d=g, troops=[], bounce=bounce_res(t, 0.32, per=1.3), glow=g, focus=20, ap=0.2)


def s21(u, k, f, n):  # a speed it likes to sway at: glow wave runs along the deck
    t = t_of(f)
    c = cam(u, [3, 7.0, 16], [1, 3.5, 0], [4, 6.0, 13], [2, 3.4, 0], fov=(52, 50))
    return R(c, troops=[], bounce=bounce_res(t, 0.35, per=1.3), glow=((t - 38.16) / 1.3) % 1.0, focus=13, ap=0.3)


SW = np.array([-24.0, 3.2 + 4.4, 8.0]); SW_L = 3.3


def s22(u, k, f, n):  # push a swing at just the right moment: Rio on a tree swing, goes higher every time
    B = M['B']; t = t_of(f); tt = t - 39.98; amp = math.radians(min(30, 10 + 7 * tt)); th = amp * math.sin(2 * math.pi * tt / 1.45)
    seat = SW + SW_L * np.array([math.sin(th), -math.cos(th), 0]); deg = math.degrees(th)
    px = SW[0] - SW_L * math.sin(amp) - 0.45; pusher = [px, B.YD, 8.0]            # v2: stands where the seat comes back to, hands meet it
    push = float(np.clip(1 - (seat[0] - px - 0.55) / 0.45, 0, 1))
    def draw_swing(F):
        for dz in (-0.35, 0.35): B.ribbon(F, B.T_['rod'], SW + [0, 0, dz], seat + [0, 0.05, dz], 0.05)
        F.billboard(*B.T_['seat'], list(seat), 0.14, angle=-deg)
        F.billboard(*M['S'].milo_sprite(M['S'].COST['Rifleman'], eyes='happy', mouth='grin' if push < 0.5 else 'big', arm_l=(110, 0.75, 0.2), arm_r=(70, 0.75, 0.2), legs=(0.25, -0.25)),
                    list(seat + [0, 0.02, 0.05]), 1.5, angle=-deg)
    def tree(F):
        F.billboard(*B.T_['tree1'], [-27.6, B.YD, 7.4], 9.0); B.ribbon(F, M['branch'], [-27.4, 7.3, 7.8], SW + [0.6, 0.15, 0], 0.32)
    # arms reach screen-left (+x world) toward the seat: 180 deg in sprite space
    pp = dict(hold=None, eyes='open', mouth='grin' if push > 0.5 else 'smile', arm_l=PV.arm((-150, 0.6, 0.2), (-212, 0.92, 0.05), push), arm_r=PV.arm((-30, 0.6, 0.2), (-196, 0.92, 0.05), push),
              legs=(-0.18, 0.18) if push > 0.3 else (0.0, 0.0))
    ex = [([-27.6, 6, 7.0], tree), (seat + [0, 0, 0.4], draw_swing), ([px, B.YD, 8.3], lambda F: B.person(F, 'Soldier', pp, pusher, F.cam))]
    c = cam(u, [-23.4, 5.4, 15.5], [-24.4, 5.0, 8], [-24.0, 5.2, 14.2], [-24.8, 5.0, 8], fov=(50, 48))
    return R(c, troops=[], extras=ex, focus=7.5, ap=0.4)


def res_front(t): return -3.0 + 1.0 * (t - 43.12)


def s23(u, k, f, n):  # 74 men stepping together: column marching at camera, dolly back
    t = t_of(f); fr = res_front(t); b = bounce_res(t, 0.25 + 0.1 * u); st = step_of(t)
    c = cam(u, [fr + 4.5, 4.0, 0.6], [fr, 4.1, 0.3], [fr + 4.8, 4.1, 0.4], [fr, 4.2, 0.2], fov=(50, 50), rb=b[0])
    return R(c, troops=troops(fr, rio=(0, 2)), step=st, bounce=b, hide_chain=True, focus=4.5, ap=0.6)


def s24(u, k, f, n):  # pushing at exactly the right moment: glow on every step, bounce grows (v2: pull-out)
    t = t_of(f); fr = res_front(t); b = bounce_res(t, 0.4 + 0.35 * u)
    c = cam(u, [-1, 6, 17], [0, 3.5, 0], [-6, 7.5, 22], [0, 3.6, 0], fov=(50, 53))
    return R(c, troops=troops(fr, rio=(0, 2)), step=step_of(t), bounce=b, glow=((t - 44.82) / 0.82) % 1.0, focus=18, ap=0.2)


def s25(u, k, f, n):  # again and again, until something had to give
    t = t_of(f); fr = res_front(t); b = bounce_res(t, 0.75 + 0.4 * u, a2=0.25); st = step_of(t)
    scared = t > 48.3
    pf = (lambda sd, pose, cost: (SCARED, cost)) if scared else None
    c = cam(u, [fr + 3.5, 5.2, 9.5], [fr - 3, 3.8, 0], [fr + 2.6, 4.8, 8.0], [fr - 3, 3.8, 0], roll=(-3, 6), fov=(54, 52), shake=0.5 + 0.6 * u, t=t)
    return R(c, troops=troops(fr, rio=(0, 3)), step=st, bounce=b, pose_fn=pf, rio_pose=SCARED if scared else None, glow=((t - 44.82) / 0.82) % 1.0, focus=8, ap=0.4)


def s26(u, k, f, n):  # that's called resonance: Rio to camera, glow behind
    B = M['B']; t = t_of(f); fr = res_front(49.3); b = bounce_res(t, 0.25)
    rx = fr; pose = RIO(eyes=blink(k, 22, 'open'), mouth=talk(f), hold=None, arm_r=PV.arm((-75, 0.55, 0.25), (35, 0.85, 0.15), ease(k / 6)), arm_l=(-120, 0.7, 0.2), brows='up',
                        **PV.turn(k, 4, -0.35, 0.0))
    c = cam(u, [rx + 2.6, 4.7, 3.6], [rx, 4.35, 1.35], [rx + 2.0, 4.6, 3.0], [rx, 4.4, 1.35], fov=(46, 44))
    pf = lambda sd, pose_, cost: (dict(eyes='wide', mouth='small', hold='rifle', arm_r=(-75, 0.55, 0.25)), cost)
    return R(c, troops=troops(fr, rio=(0, 3)), bounce=b, rio_pose=pose, pose_fn=pf, glow=((t - 49.32) / 0.9) % 1.0, focus=3.0, ap=1.0)


def s27(u, k, f, n):  # new rule + break step (v3: one long shot): officer raises a hand, then the soldiers walk past him out of step
    B = M['B']; t = t_of(f); Po = [-19.5, B.YD, 2.7]; up = ease((t - 51.0) / 0.3)
    pose = dict(eyes=blink(k, 30, 'open'), mouth='open' if (f // 4) % 2 and 51.0 < t < 52.4 else ('smile' if t > 52.6 else 'flat'), brows='down' if t < 52.4 else 'flat',
                arm_l=PV.arm((-120, 0.7, 0.2), (150, 0.95, 0.08), up), arm_r=(-60, 0.7, 0.2), **PV.turn(k, int((52.7 - 50.62) * FPS), 0.0, 0.3))
    if t < 52.4:
        tr = [dict(x=-21.6 - i * 0.85, z=z, row=i, rio=(i, j) == (1, 3)) for i in range(10) for j, z in enumerate((-1.35, -0.45, 0.45, 1.35))]
        pf = lambda sd, pose_, cost: (dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='open'), cost)
        rp = dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='open', mouth='small')
    else:
        tr = loose(-20.4 + 0.95 * (t - 52.4), t); pf = loose_pose(t); rp = dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='happy', mouth='smile')
    c = cam(u, [-16.4, 4.8, 7.6], [-19.6, 4.3, 2.4], [-13.5, 5.4, 12.0], [-19.0, 3.9, 0.0], fov=(48, 52))
    return R(c, troops=tr, pose_fn=pf, rio_pose=rp, extras=[(Po, lambda F: B.person(F, 'Soldier', pose, Po, F.cam))],
             focus=lerp(5.5, 9.0, ease(u)), ap=lerp(0.6, 0.3, ease(u)))


def loose(fr, t, n_rows=10, seed=3):
    """Break step: everyone on their own pace (own phase, own spacing)."""
    rr = np.random.default_rng(seed); out = []
    for i in range(n_rows):
        for j, z in enumerate((-1.35, -0.45, 0.45, 1.35)):
            sp = rr.uniform(0.75, 1.1); out.append(dict(x=fr - i * 1.1 + rr.uniform(-0.4, 0.4) + (sp - 0.9) * (t % 7), z=z + rr.uniform(-0.2, 0.2), row=i,
                                                         rio=(i, j) == (0, 3), ph=int(rr.integers(0, 2)), per=rr.uniform(0.33, 0.55)))
    return out


def loose_pose(t):
    def pf(sd, pose, cost):
        st = int(t / sd.get('per', 0.41)) + sd.get('ph', 0)
        return (dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='open', mouth='smile', legs=(-0.1, 0.1) if st % 2 else (0.1, -0.1)), cost)
    return pf


def s28(u, k, f, n):  # break step: out of step, deck calm (v2: side PAN with them)
    t = t_of(f); fr = -6 + 0.9 * (t - 52.4)
    c = cam(u, [fr - 4.5, 5.4, 10.0], [fr - 7, 3.9, 0], [fr - 3.5, 5.2, 9.5], [fr - 0.5, 3.9, 0], fov=(54, 52))
    return R(c, troops=loose(fr, t), pose_fn=loose_pose(t), rio_pose=dict(hold='rifle', arm_r=(-75, 0.55, 0.25), eyes='happy', mouth='smile'), focus=9, ap=0.3)


SIGN = [-19.2, 3.2, 3.6]


def sign_ex():
    B = M['B']; return [(SIGN, lambda F: (F.cast_shadow(*B.T_['sign'], SIGN, 2.3, sun=B.SHADOW_DIR, strength=0.4), F.billboard(*B.T_['sign'], SIGN, 2.3)))]


def s29(u, k, f, n):  # London: stone ARCH bridge + the old blank warning sign; troops stroll past out of step (v2: merged)
    t = t_of(f); fr = -20.5 + 0.9 * (t - 57.6); at, s_ = M['arch']
    d = np.array([-0.57, 0, -0.82]); uu = np.array([0.82, 0, -0.57]); C0 = np.array(SIGN) + 13 * d
    O = C0 - 8.0 * uu + np.array([0, 5.5, 0]); O[1] = 3.2 + 5.5
    arch = (C0, lambda F: F.plane(at, O, uu * s_, np.array([0, -s_, 0])))
    c = cam(u, [-12, 6.5, 14], [-19.2, 4.6, 3.6], [-16.4, 4.8, 7.8], [-19.2, 4.7, 3.3], fov=(52, 44))
    return R(c, troops=loose(fr, t, 6, seed=5), pose_fn=loose_pose(t), extras=sign_ex() + [arch], focus=lerp(7, 4.6, ease(u)), ap=lerp(0.4, 0.6, ease(u)))


def s30(u, k, f, n):  # telling troops to break step: they stroll past the sign
    t = t_of(f); fr = -20.5 + 0.9 * (t - 57.6)
    c = cam(u, [-15.6, 4.9, 8.8], [-19.2, 4.7, 3.5], [-16.4, 4.8, 7.8], [-19.2, 4.7, 3.3], fov=(46, 44))
    return R(c, troops=loose(fr, t, 6, seed=5), pose_fn=loose_pose(t), extras=sign_ex(), focus=4.6, ap=0.6)


def rio_x(t): return -4.0 + 1.1 * (min(t, 62.55) - 59.98)


def s31(u, k, f, n):  # if you march across a bridge: Rio alone, side truck
    t = t_of(f); x = rio_x(t); st = step_of(t, 0.4); b = bounce_res(t, 0.05 + 0.08 * u, per=0.8)
    pose = RIO(eyes=blink(k, 25, 'open'), mouth=talk(f), legs=(-0.14, 0.14) if st % 2 else (0.14, -0.14))
    c = cam(u, [x - 3.2, 4.7, 1.55], [x - 0.3, 4.3, -0.5], [x - 1.4, 4.6, 1.5], [x + 0.4, 4.3, -0.5], fov=(54, 50), rb=b[0] * 0.5)
    return R(c, troops=[dict(x=x, z=-0.5, row=0, rio=True)], rio_pose=pose, bounce=b, focus=7, ap=0.5)


def s32(u, k, f, n):  # the bridge might start marching with you: it bounces, he freezes, winks
    t = t_of(f); x = rio_x(t); st = step_of(t, 0.4); a = min(0.7, 0.15 + 0.5 * (t - 61.58))
    b = bounce_res(t, a, per=0.8)
    if t < 62.55: pose = RIO(eyes=blink(k, 10, 'open'), mouth=talk(f), legs=(-0.14, 0.14) if st % 2 else (0.14, -0.14))
    elif t < 62.95: pose = RIO(eyes='wide', mouth='O', **PV.turn(k, int((62.62 - 61.58) * FPS), -0.3, 0.0))
    else: pose = RIO(eyes='open', mouth='smirk', brows='one_up', fx=('wink',))
    c = cam(u, [x + 3.4, 4.8, 1.6], [x, 4.3, -0.5], [x + 1.9, 4.55, 1.3], [x, 4.4, -0.5], fov=(48, 44), shake=0.4 if 62.55 < t < 62.95 else 0, t=t, rb=b[0] * 0.5)
    return R(c, troops=[dict(x=x, z=-0.5, row=0, rio=True)], rio_pose=pose, bounce=b, focus=3.5, ap=0.8)


SHOT_FN = {str(i + 1): fn for i, fn in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20,
                                                   s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32))}


def shots():
    O = pd.read_csv(os.path.join(A, 'rio_clips/bridge_scene/shot_list_v3.csv'), dtype={'fn': str})
    return [(r.fn, int(round(r.start_s * FPS)), int(round(r.end_s * FPS)), r.transition_out) for r in O.itertuples()]


TF = 11                                                 # half-length of a move / whip (18 frames, Ricks median)
CONTENT_DIR = {'up': (0, 1), 'down': (0, -1), 'right': (-1, 0), 'left': (1, 0)}
WHIP_DIR = {'13': 'right', '22': 'right'}


def whip_ctl(direction, mag):
    def ctl(P, T, r, fv):
        P, T = np.asarray(P, float), np.asarray(T, float); d = T - P; dist = np.linalg.norm(d); fw = d / dist
        if direction in ('up', 'down'): v = np.array([0, 1.0, 0]) * (1 if direction == 'up' else -1)
        else:
            rt = np.cross(np.array([0, 1.0, 0]), fw); rt /= np.linalg.norm(rt) + 1e-9; v = rt * (1 if direction == 'right' else -1)
        return P, T + v * dist * 0.55 * mag, r, fv          # v2: smaller turn + motion blur (v1 swung into empty sky)
    return ctl


def in_trans(sh, f):
    """(i, kind, j) if global frame f is inside a move / whip window round cut i."""
    for i in range(len(sh) - 1):
        tr = sh[i][3]; j = f - sh[i + 1][1]
        if tr in ('move', 'whip') and -TF <= j < TF: return i, tr, j
    return None


def mblur(img, direction, a):
    """Directional motion blur for whips: the smear keeps the colours of the shot itself."""
    L = int(4 + 150 * a)
    if L < 5: return img
    kk = np.zeros((L, L), np.float32)
    if direction in ('up', 'down'): kk[:, L // 2] = 1
    else: kk[L // 2, :] = 1
    return cv2.filter2D(img, -1, kk / kk.sum(), borderType=cv2.BORDER_REFLECT)


def save(p, img): cv2.imwrite(p, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])


def render_job(job):
    """job = list of (path, kind, args)."""
    if not M: build()
    sh = shots(); info = {s[0]: s for s in sh}; t0 = time.time(); done = 0
    for p, kind, a in job:
        if os.path.exists(p): continue
        if kind == 'S':
            name, k = a; _, f0, f1, _ = info[name]; n = f1 - f0
            img = SHOT_FN[name](min(max(k, 0), n - 1) / max(n - 1, 1), k, f0 + k, n)
        else:
            i, part, f = a; name, f0, f1, tr = sh[i]; nn, n0, n1, _ = sh[i + 1]; j = f - n0
            if tr == 'move':
                cA = probe(name, n0 - TF - f0, n0 - TF, f1 - f0); cB = probe(nn, TF - 1, n0 + TF - 1, n1 - n0)
                q = ease((j + TF + 0.5) / (2 * TF)); lift = math.sin(math.pi * q)
                P = lerp(cA[0], cB[0], q) + np.array([0, 0.25, 0.4]) * lift; T = lerp(cA[1], cB[1], q)
                r = cA[2] + (cB[2] - cA[2]) * q; fv = cA[3] + (cB[3] - cA[3]) * q + 4 * lift
                CAMCTL[0] = lambda *_a, P=P, T=T, r=r, fv=fv: (P, T, r, fv); who, s0, s1 = (name, f0, f1) if j < 0 else (nn, n0, n1)
            else:
                d_ = WHIP_DIR.get(name, 'right')
                if part == 'A': q = (j + TF + 1) / (TF + 2); CAMCTL[0] = whip_ctl(d_, q * q); who, s0, s1 = name, f0, f1
                else: q = (j + 2) / (TF + 2); CAMCTL[0] = whip_ctl(d_, -(1 - q) ** 2); who, s0, s1 = nn, n0, n1
            k = f - s0; n = s1 - s0
            try: img = SHOT_FN[who](min(max(k, 0), n - 1) / max(n - 1, 1), k, f, n)
            finally: CAMCTL[0] = None
            if tr == 'whip': img = mblur(img, WHIP_DIR.get(name, 'right'), q * q if part == 'A' else (1 - q) ** 2)
        trim(); save(p, img); done += 1
    return job[0][0], done, time.time() - t0


def plan(sh, only=None, still=False):
    """Every frame the edit needs -> render items."""
    items = []; N = sh[-1][2]
    for idx, (name, f0, f1, tr) in enumerate(sh):
        if only and name not in only: continue
        d = os.path.join(SCR, name); os.makedirs(d, exist_ok=True)
        ks = [0, (f1 - f0) // 2, f1 - f0 - 1] if still else range(-PAD, f1 - f0 + PAD)
        for k in ks:
            f = f0 + k
            if not still and (f < 0 or f >= N + 3): continue
            if not still and in_trans(sh, f) and not (-2 <= f - f0 < 2 or -2 <= f - f1 < 2): continue   # covered by a move/whip render
            items.append((os.path.join(d, f'{k + PAD:04d}.jpg'), 'S', (name, k)))
    if still or only: return items
    for i in range(len(sh) - 1):
        tr = sh[i][3]; n0 = sh[i + 1][1]; d = os.path.join(SCR, f'T{i:02d}'); os.makedirs(d, exist_ok=True)
        if tr == 'move': items += [(os.path.join(d, f'M_{n0 + j:04d}.jpg'), 'T', (i, 'M', n0 + j)) for j in range(-TF, TF)]
        if tr == 'whip':
            items += [(os.path.join(d, f'A_{n0 + j:04d}.jpg'), 'T', (i, 'A', n0 + j)) for j in range(-TF, 2)]
            items += [(os.path.join(d, f'B_{n0 + j:04d}.jpg'), 'T', (i, 'B', n0 + j)) for j in range(-2, TF)]
    return items


# ------------------------------------------------------------------ edit + sound
def rd(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
def get(name, k): return rd(os.path.join(SCR, name, f'{k + PAD:04d}.jpg'))


def frame_at(sh, f):
    hit = in_trans(sh, f)
    if hit:
        i, tr, j = hit; n0 = sh[i + 1][1]; d = os.path.join(SCR, f'T{i:02d}')
        if tr == 'move': return rd(os.path.join(d, f'M_{f:04d}.jpg'))
        if j < -2: return rd(os.path.join(d, f'A_{f:04d}.jpg'))
        if j > 1: return rd(os.path.join(d, f'B_{f:04d}.jpg'))
        a = (j + 2.5) / 4; return (rd(os.path.join(d, f'A_{f:04d}.jpg')) * (1 - a) + rd(os.path.join(d, f'B_{f:04d}.jpg')) * a).astype(np.uint8)
    for i in range(len(sh) - 1):
        name, f0, f1, tr = sh[i]; nn, n0, _, _ = sh[i + 1]; j = f - n0
        if tr == 'dissolve' and -2 <= j < 2:
            a = (j + 2.5) / 4; return (get(name, f - f0) * (1 - a) + get(nn, f - n0) * a).astype(np.uint8)
    i = max(j for j, s in enumerate(sh) if s[1] <= f); name, f0, f1, _ = sh[i]
    return get(name, min(f - f0, f1 - f0 + PAD - 1))


# sound effects on the actions on screen only (no transition whooshes); seconds, file, gain, max length
SFX = [(0.5, 'creak', 0.5, 1.5), (0.65, 'bolt_snap', 0.45, 1.0), (1.75, 'splash', 0.75, 2.6), (4.0, 'boots', 0.22, 2.0),
       (8.5, 'horse_cart', 0.55, 2.8), (11.3, 'boots', 0.4, 2.0), (13.32, 'boots', 0.5, 0.35), (13.72, 'boots', 0.5, 0.35),
       (14.10, 'boots', 0.5, 0.35), (14.56, 'boots', 0.5, 0.35), (15.1, 'boots', 0.45, 2.9), (18.1, 'creak', 0.5, 1.6),
       (20.9, 'whistle', 0.55, 1.6), (22.45, 'boots', 0.6, 2.4), (23.2, 'creak', 0.55, 1.6), (25.72, 'bolt_snap', 0.8, 1.3),
       (26.4, 'creak', 0.6, 1.4), (27.75, 'splash', 0.9, 3.0), (36.2, 'creak', 0.25, 1.8), (40.0, 'swing', 0.5, 3.0), (25.62, 'creak', 0.5, 0.5),
       (43.12, 'boots', 0.45, 3.8), (46.0, 'creak', 0.55, 1.6), (47.6, 'creak', 0.65, 1.6), (52.45, 'boots', 0.18, 2.8),
       (59.98, 'boots', 0.3, 1.5), (61.7, 'creak', 0.55, 1.4), (62.95, 'wink', 0.55, 0.5)]


def load_sfx(name, n_max):
    from scipy.io import wavfile
    src = os.path.join(SFX_DIR, name + '.mp3'); wv = os.path.join(SCR, f'_sfx_{name}.wav')
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(SR), wv], check=True)
    _, x = wavfile.read(wv); x = x.astype(np.float64) / 32767; x = x[:n_max].copy()
    fade = min(len(x), int(0.08 * SR)); x[-fade:] *= np.linspace(1, 0, fade)
    return x / (np.abs(x).max() + 1e-9)


def edit(sh, tag):
    import pilots_video as PVa
    from scipy.io import wavfile
    os.makedirs(OUT, exist_ok=True); N = sh[-1][2]; vid = os.path.join(SCR, '_silent.mp4')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', vid], stdin=subprocess.PIPE)
    thumbs = []
    for f in range(N):
        fr = frame_at(sh, f)
        if f < 4: a_ = (0.4, 0.25, 0.12, 0.04)[f]; fr = (fr * (1 - a_) + 255 * a_).astype(np.uint8)      # v3: bright first frame (impact)
        pr.stdin.write(np.ascontiguousarray(fr).tobytes())
        if f % 15 == 0: thumbs.append(cv2.resize(fr, (135, 240), interpolation=cv2.INTER_AREA))
    pr.stdin.close(); pr.wait()
    total = N / FPS; n = int(total * SR); _, v = wavfile.read(os.path.join(SCR, '_voice.wav')); v = v.astype(np.float64) / 32767
    v = np.pad(v, (0, max(0, n - len(v))))[:n]; bed = PVa.music(total) * 0.08; fx = np.zeros(n)
    for at, nm, g, ln in SFX:
        x = load_sfx(nm, int(ln * SR)) * g * 0.35; s0 = int(at * SR); e = min(n, s0 + len(x)); fx[s0:e] += x[:e - s0]
    mix = v + bed + fx; mix /= np.abs(mix).max() * 1.05
    wav = os.path.join(SCR, '_audio.wav'); wavfile.write(wav, SR, (np.stack([mix, np.roll(mix, int(0.008 * SR))], 1) * 32767).astype(np.int16))
    mp4 = os.path.join(OUT, f'bridge_rio_{tag}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4], check=True)
    rows = [np.hstack(thumbs[i:i + 12]) for i in range(0, len(thumbs) - 11, 12)]
    cv2.imwrite(os.path.join(OUT, f'strip_{tag}.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return mp4


def main():
    sh = shots(); only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
    still = '--still' in sys.argv; only = [o for o in (only or []) if not o.startswith('--')] or None
    items = plan(sh, only, still); items = [it for it in items if not os.path.exists(it[0])]
    jobs = [items[c:c + 10] for c in range(0, len(items), 10)]
    print(f'{len(items)} frames to render in {len(jobs)} jobs', flush=True)
    from multiprocessing import Pool
    t0 = time.time(); done = 0
    with Pool(4, maxtasksperchild=8) as pool:
        for p, nk, dt in pool.imap_unordered(render_job, jobs):
            done += nk; print(f'{done}/{len(items)}  {os.path.basename(os.path.dirname(p))}  {dt:.0f}s  total {time.time() - t0:.0f}s', flush=True)
    if still or only: return
    print(edit(sh, 'v3'))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Pilots' Short v4: every frame rendered in 3D, with animated characters (user: v3 'very bad, no camera tracking,
no character turning').

v3 zoomed finished stills, so nothing moved against anything else. Same tool as pass 26 (camera_measure.py):
  parallax 0.07 (Ricks 0.25) | p90 camera speed 0.25 (Ricks 1.6) | frames moving 7 % (Ricks 50 %) | no character motion.
v4 fixes it the way pass 26 found Ricks does it: a 3D set + flat 2D characters standing in it + a moving camera.
  - every shot is re-rendered per frame with a real camera path (dolly, crane, arc/orbit, truck, pull-out reveals),
    speed peaking ~25 % into the shot and settling at the cut (Ricks speed curve), small rolls
  - Rio's mouth follows the voice every frame (6 shapes, audio-driven), 3-frame blinks, head turns with one tilted
    in-between frame, eased arm gestures (thumb up, shrug, point, fork to mouth), chewing, sway, attendant walks in
  - top-view inserts are two layers (counter + trays) moving at different speeds; trays slide apart
  - sky shots have cloud puffs at different depths so the plane moves against them
Captions stay OFF (user rule).
    python pilots_video_3d.py [--only SHOT ...] [--still]     -> rio_clips/pilots_scene/video/pilots_meal_rio_v4.mp4
"""
import math, os, sys, subprocess, json, time
import numpy as np, cv2, pandas as pd
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cam3d import Cam, Frame, Tex, W, H

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, SR, PAD = 30, 44100, 12
VOICE = os.path.join(A, 'rio_clips/voice/pilots_hook_rio_fast.mp3')
SCR = '/tmp/claude-0/s/543218172822/scratchpad/pilots_v4_frames'
OUT = os.path.join(A, 'rio_clips/pilots_scene/video')

# ------------------------------------------------------------------ motion helpers
_u = np.linspace(0, 1, 401); _s = _u ** 0.6 * (1 - _u) ** 1.6; _c = np.concatenate([[0], np.cumsum((_s[1:] + _s[:-1]) / 2)]); _c /= _c[-1]


def prof(u):
    """Ricks camera speed curve: speed peaks ~25 % into the shot, near zero at the cut."""
    return float(np.interp(min(max(u, 0.0), 1.0), _u, _c))


def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t


def cam(u, p0, t0, p1, t1, roll=(0, 0), fov=(56, 56), arc=0.0, amt=1.0):
    """Camera move from (p0 -> t0) to (p1 -> t1); arc bends the path sideways (orbit feel).
    amt < 1 shrinks the move round its middle (calm shots: Ricks has ~30 % near-holds)."""
    if amt != 1.0:
        mp, mt = lerp(p0, p1, 0.5), lerp(t0, t1, 0.5)
        p0, p1 = lerp(mp, p0, amt), lerp(mp, p1, amt); t0, t1 = lerp(mt, t0, amt), lerp(mt, t1, amt)
        roll = (roll[0] * amt, roll[1] * amt); arc *= amt
    e = prof(u); P = lerp(p0, p1, e); T = lerp(t0, t1, e)
    if arc: P = P + np.array([arc * math.sin(math.pi * e), 0, 0])
    r, fv = roll[0] + (roll[1] - roll[0]) * e, fov[0] + (fov[1] - fov[0]) * e
    if PROBE[0]: raise _Probe((P, T, r, fv))
    if CAMCTL[0]: P, T, r, fv = CAMCTL[0](P, T, r, fv)
    return Cam(P, T, r, fv)


class _Probe(Exception): pass
PROBE, CAMCTL, TOPW = [False], [None], [(0.0, 0.0)]


def probe(name, k, f, n):
    """Camera a shot uses at frame k, without rendering it (None for the flat top views)."""
    PROBE[0] = True
    try: SHOT_FN[name](k / max(n - 1, 1), k, f, n)
    except _Probe as e: return e.args[0]
    finally: PROBE[0] = False
    return None


def arm(a, b, t):
    """Eased arm pose between two (angle, length[, bend]) keys, rounded so sprites are reused."""
    e = ease(t); b = list(b); d = (b[0] - a[0] + 180) % 360 - 180; b[0] = a[0] + d
    v = [x + (y - x) * e for x, y in zip(a, b)]; v[0] = (v[0] + 180) % 360 - 180
    return tuple([int(round(v[0] / 3) * 3), round(v[1], 2)] + ([round(v[2], 1)] if len(v) > 2 else []))


# voice loudness per frame -> mouth shapes (Ricks: mouth swaps almost every frame while talking, 6 shapes)
def _rms():
    wv = os.path.join(SCR, '_voice.wav'); os.makedirs(SCR, exist_ok=True)
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), wv], check=True)
    from scipy.io import wavfile
    _, v = wavfile.read(wv); v = v.astype(np.float64) / 32767; hop = SR // FPS
    r = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(len(v) // hop + 1)])
    return r / (np.percentile(r, 95) + 1e-9)


RMS = None
SHAPES = (('small', 'flat', 'line'), ('teeth', 'open', 'small'), ('big', 'open', 'teeth'))


def talk(f, rest='line'):
    r = RMS[f] if 0 <= f < len(RMS) else 0
    if r < 0.12: return rest
    b = 0 if r < 0.4 else 1 if r < 0.75 else 2
    return SHAPES[b][(f * 7 + b) % 3]


def blink(k, at, eyes='open'):
    d = k - at
    return {0: 'half', 1: 'closed', 2: 'half'}.get(d, eyes)


def turn(k, kt, a, b):
    """Head turn the Ricks way: hold, ONE tilted smear frame, hold the new pose (pupils + face slid)."""
    if k < kt: return dict(look=a, slide=round(0.05 * a, 2))
    if k == kt: return dict(look=round((a + b) / 2, 2), slide=0.0, tilt=12.0 * (1 if b > a else -1))
    return dict(look=b, slide=round(0.05 * b, 2))


# ------------------------------------------------------------------ scene modules (built once per worker)
M = {}


def build():
    global RMS
    import rio_3d_cockpit_fx as FX, rio_3d_cockpit as CP, rio_3d_galley as G, rio_3d_new_scenes as NS, ricks_match as RM, ricks_light as RL
    import milo_3d_sets as S, scene_builder as sb
    CP.build(); G.build(); NS.build()
    M.update(FX=FX, CP=CP, G=G, NS=NS, RM=RM, RL=RL, S=S, sb=sb, base_person=CP.person, cloud=cloud_tex())
    RMS = _rms()
    def person_ovr(F, costume, pose, P, cam, light=(1, 1, 1)):     # lets N1 / N2 (fixed poses in their modules) animate
        if costume in OVR: pose = OVR[costume]
        if costume in OFFS: P = np.asarray(P, float) + OFFS[costume]
        M['base_person'](F, costume, pose, P, cam, light)
    CP.person = person_ovr


OVR, OFFS = {}, {}


def trim():
    S = M['S']
    for d, n in ((S._cache, 40), (S.PROP_MASK, 40), (M['RL']._mask_cache, 0)):
        while len(d) > n: d.pop(next(iter(d)))


def to8(img):
    img = np.asarray(img)
    if img.dtype == np.uint8: return img
    return (np.clip(img, 0, 1) * 255).astype(np.uint8) if img.max() <= 1.5 else np.clip(img, 0, 255).astype(np.uint8)


def cockpit(c, rio, cop, focus, ap, extra=None, tilt=0.0, alarm=0.0):
    CP, FX, RL, RM = M['CP'], M['FX'], M['RL'], M['RM']
    img = to8(CP.render(c, rio, cop, 'reverse', focus, ap, 0.0 if alarm else 1.0, 0.0, extra))
    if tilt: img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, H / 2), tilt, 1.16), (W, H), borderMode=cv2.BORDER_REFLECT)
    if alarm: img = FX.alarm_light(img, alarm); RL.OFF[0] = True
    return RM.u8(img)


def cloud_tex():
    w, h = 900, 420; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (x, y, r) in ((200, 270, 130), (360, 210, 170), (540, 230, 150), (690, 280, 120), (430, 300, 140)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 252, 255, 255))
    a = np.asarray(im).astype(np.float32); a[..., 3] = cv2.GaussianBlur(a[..., 3], (0, 0), 6)
    yy = np.linspace(0, 1, h)[:, None]; a[..., :3] *= np.clip(1.04 - 0.22 * np.clip((yy - 0.45) / 0.5, 0, 1), 0, 1)[..., None]
    a[..., :3] = a[..., :3] * np.array((1.0, 1.0, 1.0)) * 0.97 + np.array((0, 4, 10)) * (yy[..., None] > 0.5)
    return Tex(a.clip(0, 255).astype(np.uint8), skin=True), (w / 2, h)


CLOUDS = [(-14, -3, 6, 5), (9, -6, -12, 7), (-6, 4, -30, 9), (16, 2, -40, 11), (-20, -9, -55, 14), (5, -12, 8, 4),
          (-3, 9, 14, 3), (22, 6, -20, 8), (-28, 1, -10, 9), (12, -15, -60, 16)]


def sky(c, angle, alarm, speed, plane_P=(0, 0, 0), clouds_dy=0.0):
    G, sb = M['G'], M['sb']
    F = Frame(c); F.sky(G.T_['sky'], gain=0.84)
    items = [(np.array([x, y + clouds_dy, z], float), s) for x, y, z, s in CLOUDS]
    t, anc = G.T_['plane']; ct, ca = M['cloud']
    draw = [(np.linalg.norm(P - c.C), lambda P=P, s=s: F.billboard(ct, ca, list(P), s * 1.1, gain=0.95)) for P, s in items]
    draw.append((np.linalg.norm(np.asarray(plane_P) - c.C), lambda: F.billboard(t, anc, list(plane_P), 4.6, angle=angle, gain=0.9, facing=True)))
    for _, fn in sorted(draw, key=lambda d: -d[0]): fn()
    x = F.post(40.0, 0.2, fog_col=(0.85, 0.9, 1.0), fog_d=900, fog_max=0.0)
    pp = np.asarray(plane_P, float)
    if not alarm: x = G.contrail(x, pp + [-6.4, 0.6, 0.1], pp + [-22.0, 1.4, 0.1], c, width=18)
    if speed: x = G.speed_lines(x, amt=speed, angle=-angle, seed=int(time.time() * 1000) % 1000)
    if alarm:
        x = x * np.asarray((1.06, 0.92, 0.9), np.float32); x = np.clip((x - 0.5) * 1.2 + 0.45, 0, 1)
    x = np.clip(x, 0, 1); s = x.mean(2, keepdims=True); x = np.clip(s + (x - s) * 1.35, 0, 1)
    return M['RM'].u8(sb.finish(np.clip(x * 0.95, 0, 1), bloom=0.2, vig=0.12, warm=0.03, cool=0.0, grain=0.6))


def layered_top(bg, layer, s_bg, s_fg, rot=0.0, dx=0.0, dy=0.0):
    """Top-view insert with depth: the counter moves slower than the trays above it (parallax)."""
    if PROBE[0]: return None
    dx += TOPW[0][0]; dy += TOPW[0][1]
    Mb = cv2.getRotationMatrix2D((W / 2, H / 2), rot * 0.6, s_bg); Mb[0, 2] += dx * 0.6 * W; Mb[1, 2] += dy * 0.6 * H
    Mf = cv2.getRotationMatrix2D((W / 2, H / 2), rot, s_fg); Mf[0, 2] += dx * W; Mf[1, 2] += dy * H
    b = cv2.warpAffine(bg, Mb, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    L = cv2.warpAffine(layer, Mf, (W, H)).astype(np.float32)
    sh = cv2.GaussianBlur(L[..., 3], (0, 0), 20) / 255 * 0.35                                       # soft drop shadow follows the trays
    sh = np.roll(sh, (40, 30), (0, 1)); b *= (1 - sh[..., None])
    a = L[..., 3:4] / 255; out = b * (1 - a) + L[..., :3] * a
    sb = M['sb']; return M['RM'].u8(sb.finish(np.clip(out / 255, 0, 1), bloom=0.25, vig=0.2, warm=0.04, cool=0.0, grain=0.6))


def trays_layer(spots, hand=None, lines=0.0):
    import food
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for kind, (x, y), ang in spots:
        p = food.plate_img(kind, 900, 640).rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (int(x), int(y)))
    d = ImageDraw.Draw(im); K = (16, 16, 20)
    if lines > 0.05:
        col = (255, 255, 255, int(255 * min(1, lines)))
        for k in range(4):
            yy = 330 + k * 90; d.line([(880 + k * 18, yy), (1060, yy - 30)], fill=col, width=10)
            yy = 1290 + k * 90; d.line([(40, yy + 30), (230 - k * 18, yy)], fill=col, width=10)
    if hand is not None:                                           # attendant's arm from the right edge, navy cuff, hand on the pasta tray
        hx, hy = hand; d.line([(W + 80, hy - 380), (hx, hy)], fill=K, width=46)
        cx, cy = hx + 95, hy - 290
        d.polygon([(cx - 70, cy - 30), (cx + 40, cy - 120), (cx + 110, cy - 30), (cx, cy + 60)], fill=(14, 44, 82), outline=K)
        d.line([(cx - 55, cy - 20), (cx + 10, cy + 45)], fill=(212, 170, 60), width=12)
        d.ellipse([hx - 52, hy - 52, hx + 52, hy + 52], fill=K)
    return np.asarray(im)


# ------------------------------------------------------------------ the 18 shots
SIT = dict(arm_l=(-112, 0.72, 0.22), arm_r=(-68, 0.72, 0.22))
TRAY = dict(arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3))


def s1(u, k, f, n):        # hook: crane-down dolly-in, both pilots bite the chicken together
    c = cam(u, [0.55, 1.85, 2.7], [0.05, 1.2, 0.0], [0.0, 1.38, 2.0], [0.0, 1.06, 0.0], roll=(-4, 0), fov=(62, 58), arc=0.15)
    bite = (k // 5) % 3; m = ('O', 'big', 'line')[bite]; ang = (40, 50, 34)[bite]
    rio = dict(legs='sit', eyes=blink(k, 30, 'half'), mouth=m, hold='drumstick', arm_l=SIT['arm_l'], arm_r=(ang, 0.5, 0.2), dy=0.008 * (bite == 1))
    b2 = ((k + 2) // 5) % 3
    cop = dict(legs='sit', eyes=blink(k, 41, 'half'), mouth=('O', 'big', 'line')[b2], hold='drumstick', arm_l=SIT['arm_l'], arm_r=((40, 50, 34)[b2], 0.5, 0.2))
    return cockpit(c, rio, cop, 2.0, 0.8)


def s2(u, k, f, n):        # nobody lands this plane: camera dives with the plane through clouds
    e = prof(u); ang = 12 + 16 * e
    c = cam(u, [3.5, 4.5, -30.0], [0.0, 0.5, 0.0], [1.0, 0.5, -24.0], [0.0, -0.6, 0.0], roll=(4, 14), fov=(46, 44))
    return sky(c, ang, True, 0.3, plane_P=(0, -1.2 * e, 0), clouds_dy=10 * e)


def s3(u, k, f, n):        # airport: pull-out reveal from the two pilots to the plane + catering truck
    c = cam(u, [-2.1, 1.35, 5.4], [-1.7, 1.2, 0.5], [-2.9, 1.7, 8.4], [-2.0, 2.3, -8.0], roll=(0, 0), fov=(50, 58))
    OVR['Captain'] = dict(eyes=blink(k, 25), mouth=talk(f), **turn(k, 14, -0.5, 0.0), arm_l=(-100, 0.75, 0.2),
                          arm_r=arm((-60, 0.7, 0.35), (-20, 0.7, 0.35), k / 20), dy=0.006 * math.sin(k * 0.9))
    OVR['Co-pilot'] = dict(eyes='happy' if k > 18 else 'open', mouth='smile', **turn(k, 20, 0.6, 0.0), arm_l=(-110, 0.75), arm_r=(-70, 0.75))
    img = M['NS'].render_n1(c); OVR.clear(); return M['RM'].u8(to8(img))


def s4(u, k, f, n):        # never the same meal: hand slides the trays apart, two-layer top view
    e = ease(u * 1.25); d = np.array([-110, -180]) * e; d2 = np.array([70, 180]) * e
    spots = [('chicken', (40 + d[0], 330 + d[1]), -6 * e), ('pasta', (180 + d2[0], 950 + d2[1]), 5 * e)]
    hand = (930 + d2[0], 1270 + d2[1]); vel = abs(ease(u * 1.25 + 0.03) - e) * 25
    L = trays_layer(spots, hand, lines=vel)
    p = prof(u); return layered_top(M['bg'], L, 1.04 + 0.05 * p, 1.08 + 0.16 * p, rot=-3 + 4 * p)


def s5(u, k, f, n):        # same plane: camera pans with the plane flying past, clouds slide by
    e = prof(u); px = -10 + 14 * e
    c = cam(u, [-6.0, -3.0, -30.0], [-4.0, 1.2, 0.0], [2.0, -3.5, -31.0], [3.5, 1.4, 0.0], roll=(-6, -3), fov=(42, 40))
    return sky(c, 4.0, False, 0.0, plane_P=(px, 0.4 * e, 0))


def s6(u, k, f, n):        # same kitchen: truck + arc round the attendant, she waves
    c = cam(u, [-0.9, 1.45, -2.45], [-0.1, 1.05, 0.0], [0.55, 1.25, -2.2], [0.15, 1.0, 0.0], roll=(0, 0), fov=(60, 54), amt=0.55)
    pose = dict(mouth='smile' if k < 10 else 'grin', eyes=blink(k, 16), arm_l=(-120, 0.72), arm_r=arm((-20, 0.8, 0.1), (30, 0.8, 0.1), (k % 12) / 6 if (k % 12) < 6 else (12 - k % 12) / 6), **turn(k, 8, -0.4, 0.2))
    return M['RM'].u8(to8(M['G'].render_galley(c, pose)))


def s7(u, k, f, n):        # same trays: two identical trays, top view, layered push + turn
    L = trays_layer([('chicken', (90, 220), 0), ('chicken', (90, 1040), 0)])
    p = prof(u); return layered_top(M['bg'], L, 1.06 + 0.04 * p, 1.2 - 0.12 * p, rot=4 - 6 * p, dy=0.02 - 0.03 * p)


def s8(u, k, f, n):        # captain gets the chicken: arc round Rio, he talks and lifts the tray
    c = cam(u, [-0.12, 1.5, 1.95], [-0.36, 1.1, 0.0], [-0.42, 1.34, 1.6], [-0.44, 1.05, 0.0], roll=(0, 0), fov=(60, 54), amt=0.6)
    lift = ease(k / 10); rio = dict(legs='sit', eyes=blink(k, 22), mouth=talk(f, 'grin'), brow=0.1, hold='tray_chicken',
                                    arm_l=arm((-40, 0.55, 0.3), (-22, 0.55, 0.3), lift), arm_r=arm((-140, 0.55, 0.3), (-158, 0.55, 0.3), lift), dy=0.03 * lift)
    cop = dict(legs='sit', eyes='open', mouth='line', **turn(k, 16, 0.2, -0.6), **SIT)
    return cockpit(c, rio, cop, 1.8, 1.2)


def s9(u, k, f, n):        # co-pilot gets the pasta: arc the other way, he looks down at it then grins at camera
    c = cam(u, [0.14, 1.5, 1.95], [0.36, 1.1, 0.0], [0.42, 1.38, 1.6], [0.44, 1.05, 0.0], roll=(0, 0), fov=(60, 55), amt=0.6)
    tr = turn(k, 22, -0.4, 0.1)
    cop = dict(legs='sit', eyes='happy' if k > 22 else blink(k, 10), mouth='grin' if k > 22 else 'smile', brow=0.1, hold='tray_pasta', **TRAY, **tr,
               dy=0.012 * math.sin(k * 0.5))
    rio = dict(legs='sit', eyes='open', mouth=talk(f), look=0.6, **SIT)
    return cockpit(c, rio, cop, 1.8, 1.2)


def s10(u, k, f, n):       # weird rule, right? Here's the trick: push-in + orbit, shrug then point up
    c = cam(u, [-0.1, 1.32, 1.75], [-0.4, 1.12, 0.0], [-0.5, 1.24, 1.2], [-0.48, 1.12, 0.0], roll=(0, 3), fov=(58, 54))
    t = (f / FPS); sh = (t - 11.85) / 0.25; pt = (t - 12.9) / 0.22
    al = arm((-112, 0.72, 0.22), (150, 0.6, 0.45), sh); ar = arm((-68, 0.72, 0.22), (30, 0.6, 0.45), sh)
    if pt > 0: al = arm((150, 0.6, 0.45), (-112, 0.72, 0.22), pt); ar = arm((30, 0.6, 0.45), (62, 0.8, 0.2), pt)
    sh = ease(sh) * (1 - ease(pt))
    rio = dict(legs='sit', eyes=blink(k, 33, 'half' if t < 12.9 else 'open'), mouth=talk(f, 'flat'), brows='one_up', arm_l=al, arm_r=ar,
               **turn(k, 30, 0.0, -0.3), dy=0.01 * sh)
    cop = dict(legs='sit', eyes='open', mouth='line', look=-0.6, **SIT)
    return cockpit(c, rio, cop, 1.3, 2.0)


def s11(u, k, f, n):       # imagine the chicken was bad: crane down onto the tray, stink lines move, fly buzzes
    c = cam(u, [-0.3, 1.45, 1.55], [-0.45, 1.1, 0.0], [-0.46, 1.16, 1.2], [-0.48, 0.98, 0.0], roll=(0, 0), fov=(58, 52), amt=0.7)
    rio = dict(legs='sit', eyes=blink(k, 20, 'wide'), mouth=talk(f, 'wide'), brow=-0.15, hold='tray_chicken', look=0.2,
               arm_l=TRAY['arm_l'], arm_r=TRAY['arm_r'], fx=('stink',), ph=k * 0.5)
    cop = dict(legs='sit', eyes='open', mouth='line', look=-0.6, **SIT)
    return cockpit(c, rio, cop, 1.3, 2.2)


def s12(u, k, f, n):       # food poisoning: slow push, dutch drift, Rio sways and groans, co-pilot turns to him
    c = cam(u, [-0.3, 1.3, 1.6], [-0.45, 1.1, 0.0], [-0.46, 1.24, 1.25], [-0.48, 1.08, 0.0], roll=(0, -5), fov=(56, 52))
    sway = -6 + 3 * math.sin(k * 0.35)
    rio = dict(legs='sit', eyes='squint', mouth=talk(f, 'teeth') if talk(f) != 'line' else 'teeth', tilt=round(sway), arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1), fx=('sweat',))
    cop = dict(legs='sit', eyes='wide' if k > 12 else 'open', mouth='O' if k > 12 else 'line', **turn(k, 12, 0.0, -0.7), **SIT)
    return cockpit(c, rio, cop, 1.3, 2.0)


def s13(u, k, f, n):       # someone healthy to fly it: fast pull-out reveal, co-pilot turns to camera, thumb up
    c = cam(u, [0.36, 1.25, 1.32], [0.42, 1.1, 0.0], [0.1, 1.42, 2.0], [0.3, 1.05, 0.0], roll=(0, 0), fov=(52, 60))
    th = ease((k - 22) / 6)
    cop = dict(legs='sit', eyes=blink(k, 46, 'open'), mouth='grin' if k > 22 else 'line', brow=0.1, hold='thumb' if th > 0.3 else None,
               arm_l=(-112, 0.72, 0.22), arm_r=arm((-68, 0.72, 0.22), (40, 0.55, 0.3), th), **turn(k, 16, -0.7, 0.0))
    rio = dict(legs='sit', eyes='squint', mouth='teeth', tilt=round(-6 + 2 * math.sin(k * 0.3)), arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1), fx=('sweat',))
    return cockpit(c, rio, cop, 1.85, 2.0)


def s14(u, k, f, n):       # nobody's landing that plane: cabin rocks (roll), alarm pulses, push-in
    c = cam(u, [0.25, 1.55, 2.6], [0.0, 1.0, 0.0], [0.0, 1.4, 2.05], [0.0, 1.02, 0.0], fov=(64, 58))
    t = f / FPS; tilt = 4 + 6 * prof(u) + 2.5 * math.sin(t * 3.0)
    al = 0.62 + 0.25 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6))
    slump = dict(legs='sit', arm_l=(-100, 0.75, 0.1), arm_r=(-80, 0.75, 0.1), fx=('sweat',))
    rio = dict(eyes='closed', mouth=talk(f, 'wide') if talk(f) != 'line' else 'wide', tilt=round(-8 + 4 * math.sin(t * 3)), **slump)
    cop = dict(eyes='closed', mouth='teeth', tilt=round(8 + 4 * math.sin(t * 3 + 1)), **slump)
    return cockpit(c, rio, cop, 2.2, 0.3, tilt=tilt, alarm=al)


def s15a(u, k, f, n):      # most airlines: dolly fast down the aisle, the attendant pushes the cart towards us
    c = cam(u, [0.0, 1.6, 1.6], [0.0, 1.1, -6.0], [0.05, 1.45, -0.6], [0.0, 1.05, -6.0], roll=(0, 0), fov=(64, 60))
    OVR['Attendant'] = dict(eyes=blink(k, 18), mouth='grin', look=0.0, arm_l=(-40, 0.6, 0.4), arm_r=(-140, 0.6, 0.4), dy=0.012 * abs(math.sin(k * 0.6)))
    img = M['NS'].render_n2(c); OVR.clear(); return M['RM'].u8(to8(img))


def s15b(u, k, f, n):      # keep the meals different: the attendant walks in with the tray, Rio turns to her
    c = cam(u, [-0.05, 1.28, 1.15], [-0.25, 1.08, 0.0], [-0.12, 1.36, 1.6], [-0.22, 1.08, 0.0], roll=(0, 0), fov=(56, 62), amt=0.55)
    w = ease(k / 18); ex = -0.75 + 0.73 * w
    att = dict(mouth='smile', eyes=blink(k, 26), hold='tray_chicken', **TRAY, dy=0.015 * abs(math.sin(k * 0.7)) * (1 - w))
    rio = dict(legs='sit', eyes=blink(k, 30, 'wide'), mouth=talk(f, 'grin'), **turn(k, 12, 0.0, 0.5), **SIT)
    return cockpit(c, rio, None, 1.2, 1.2, extra=('Attendant', att, (ex, 0.0, -0.5)))


def s16a(u, k, f, n):      # eat at different times: co-pilot forks pasta into his mouth while Rio flies and talks
    c = cam(u, [0.0, 1.45, 2.0], [0.2, 1.08, 0.0], [0.34, 1.34, 1.6], [0.44, 1.08, 0.0], roll=(0, 0), fov=(60, 55), amt=0.55)
    cyc = (k % 16) / 16; up = ease(cyc * 3) * (1 - ease((cyc - 0.6) * 3))
    cop = dict(legs='sit', eyes='happy', mouth='O' if up > 0.7 else ('big', 'line')[(k // 3) % 2], hold='fork_eat',
               arm_l=(-112, 0.72, 0.22), arm_r=arm((-10, 0.42, 0.6), (35, 0.42, 0.6), up))
    rio = dict(legs='sit', eyes=blink(k, 28), mouth=talk(f), **turn(k, 20, 0.3, 0.0), **SIT)
    return cockpit(c, rio, cop, 1.7, 1.8)


def s16b(u, k, f, n):      # just in case: push in on Rio, he finishes the line, then winks + smirk
    c = cam(u, [-0.36, 1.3, 1.55], [-0.47, 1.14, 0.0], [-0.45, 1.27, 1.12], [-0.48, 1.15, 0.0], roll=(0, 0), fov=(54, 50))
    t = f / FPS
    if t < 25.78: rio = dict(legs='sit', eyes='open', mouth=talk(f, 'smile'), **SIT)
    else: rio = dict(legs='sit', eyes='open', mouth='smirk', brows='one_up', fx=('wink',), **SIT)
    cop = dict(legs='sit', eyes='happy', mouth='grin', look=-0.3, hold='tray_pasta', **TRAY)
    return cockpit(c, rio, cop, 1.25, 2.0)


SHOT_FN = {'1': s1, '2': s2, '3': s3, '4': s4, '5': s5, '6': s6, '7': s7, '8': s8, '9': s9, '10': s10, '11': s11, '12': s12,
           '13': s13, '14': s14, '15a': s15a, '15b': s15b, '16a': s16a, '16b': s16b}
COST = {'15a': 6, '3': 3, '6': 2}

# transitions into the next shot, the Ricks way (v6; v5 slid flat panels, which Ricks never does):
#  'move'  same set: ONE continuous 3D camera move from shot A's framing to shot B's (eased, switch at peak speed)
#  'whip'  new place: the camera whips (pan/tilt) out of A, a 4-frame dissolve at peak speed, B's camera settles
#  'dissolve'  4 frames (Ricks dissolves are 3-5 frames), both shots keep moving
TRANS = {'1': ('whip', 'up'), '2': ('whip', 'down'), '3': ('dissolve',), '4': ('whip', 'up'), '5': ('whip', 'right'),
         '6': ('dissolve',), '7': ('whip', 'down'), '8': ('move',), '9': ('move',), '10': ('dissolve',), '11': ('move',),
         '12': ('dissolve',), '13': ('move',), '14': ('whip', 'right'), '15a': ('whip', 'left'), '15b': ('move',),
         '16a': ('move',), '16b': None}
TRAVEL_F, DISS_F = 12, 4
TF = 9                                       # half-length of a move / whip: 18 frames in all (Ricks median ~18)
CONTENT_DIR = {'up': (0, 1), 'down': (0, -1), 'right': (-1, 0), 'left': (1, 0)}


def whip_ctl(direction, mag):
    """Camera control for a whip: turns the look direction by 'mag' (x the target distance) toward 'direction'."""
    def ctl(P, T, r, fv):
        P, T = np.asarray(P, float), np.asarray(T, float); d = T - P; dist = np.linalg.norm(d); fw = d / dist
        if direction in ('up', 'down'): v = np.array([0, 1.0, 0]) * (1 if direction == 'up' else -1)
        else:
            rt = np.cross(np.array([0, 1.0, 0]), fw); rt /= np.linalg.norm(rt) + 1e-9; v = rt * (1 if direction == 'right' else -1)
        return P, T + v * dist * 1.3 * mag, r, fv
    return ctl


def trans_frames(sh, i):
    """(kind, frames list) for the transition out of shot i: each frame = (global f, part, content shot, mag/p)."""
    name, f0, f1 = sh[i]; nn, n0, n1 = sh[i + 1]; tr = TRANS[name]; fc = n0
    if tr[0] == 'move': return [(fc + j, 'M', name if j < 0 else nn) for j in range(-TF, TF)]
    if tr[0] == 'whip': return [(fc + j, 'A', name) for j in range(-TF, 2)] + [(fc + j, 'B', nn) for j in range(-2, TF)]
    return []


def render_trans(job):
    i, items = job
    if not M: build()
    if 'bg' not in M: M['bg'] = (M['G'].counter_bg() * 255).astype(np.uint8)
    sh = shots(); name, f0, f1 = sh[i]; nn, n0, n1 = sh[i + 1]; tr = TRANS[name]; fc = n0; t0 = time.time()
    d = os.path.join(SCR, f'T{i:02d}'); os.makedirs(d, exist_ok=True)
    info = {name: (f0, f1), nn: (n0, n1)}
    if tr[0] == 'move':
        cA = probe(name, fc - TF - f0, fc - TF, f1 - f0); cB = probe(nn, fc + TF - 1 - n0, fc + TF - 1, n1 - n0)
    for f, part, who in items:
        p = os.path.join(d, f'{part}_{f:04d}.jpg')
        if os.path.exists(p): continue
        s0, s1 = info[who]; k = f - s0; n = s1 - s0; j = f - fc
        if tr[0] == 'move':
            q = ease((j + TF + 0.5) / (2 * TF)); lift = math.sin(math.pi * q)
            P = lerp(cA[0], cB[0], q) + np.array([0, 0.08, 0.22]) * lift          # crane up + back a little mid-move
            T = lerp(cA[1], cB[1], q); r = cA[2] + (cB[2] - cA[2]) * q; fv = cA[3] + (cB[3] - cA[3]) * q + 4 * lift
            CAMCTL[0] = lambda *_a, P=P, T=T, r=r, fv=fv: (P, T, r, fv)
        else:
            if part == 'A': q = (j + TF + 1) / (TF + 2); mag = q * q; cd = np.array(CONTENT_DIR[tr[1]]) * mag
            else: q = (j + 2) / (TF + 2); mag = -(1 - q) ** 2; cd = np.array(CONTENT_DIR[tr[1]]) * mag
            CAMCTL[0] = whip_ctl(tr[1], mag); TOPW[0] = (float(cd[0]) * 1.1, float(cd[1]) * 1.1)
        try: img = SHOT_FN[who](min(max(k, 0), n - 1) / max(n - 1, 1) if tr[0] == 'move' else k / max(n - 1, 1), k, f, n)
        finally: CAMCTL[0] = None; TOPW[0] = (0.0, 0.0)
        trim(); cv2.imwrite(p, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
    return f'T{i:02d}', len(items), time.time() - t0


def shots():
    O = pd.read_csv(os.path.join(A, 'rio_clips/pilots_scene/shot_list_v2.csv'), dtype={'shot': str})
    return [(r.shot, int(round(r.start_s * FPS)), int(round(r.end_s * FPS))) for r in O.itertuples()]


def render_shot(job):
    name, f0, f1, ks = job
    if not M: build()
    if 'bg' not in M: M['bg'] = (M['G'].counter_bg() * 255).astype(np.uint8)
    d = os.path.join(SCR, name); os.makedirs(d, exist_ok=True); n = f1 - f0; t0 = time.time()
    for k in ks:
        p = os.path.join(d, f'{k + PAD:04d}.jpg')
        if os.path.exists(p): continue
        u = k / max(n - 1, 1)
        img = SHOT_FN[name](u, k, f0 + k, n); trim()
        cv2.imwrite(p, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
    return name, len(ks), time.time() - t0


# ------------------------------------------------------------------ edit + sound
def get(name, k):
    return cv2.cvtColor(cv2.imread(os.path.join(SCR, name, f'{k + PAD:04d}.jpg')), cv2.COLOR_BGR2RGB)


def getT(i, part, f):
    return cv2.cvtColor(cv2.imread(os.path.join(SCR, f'T{i:02d}', f'{part}_{f:04d}.jpg')), cv2.COLOR_BGR2RGB)


def frame_at(sh, f):
    for i in range(len(sh) - 1):
        name, f0, f1 = sh[i]; nn, n0, n1 = sh[i + 1]; tr = TRANS[name]; j = f - n0
        if tr[0] == 'move' and -TF <= j < TF: return getT(i, 'M', f)
        if tr[0] == 'whip' and -TF <= j < TF:
            if j < -2: return getT(i, 'A', f)
            if j > 1: return getT(i, 'B', f)
            a = (j + 2.5) / 4; return (getT(i, 'A', f) * (1 - a) + getT(i, 'B', f) * a).astype(np.uint8)
        if tr[0] == 'dissolve' and -2 <= j < 2:
            a = (j + 2.5) / 4; return (get(name, f - f0) * (1 - a) + get(nn, f - n0) * a).astype(np.uint8)
    i = max(j for j, s in enumerate(sh) if s[1] <= f) if f < sh[-1][2] else len(sh) - 1
    name, f0, f1 = sh[i]; return get(name, min(f - f0, f1 - f0 + PAD - 1))


SFX_DIR = os.path.join(A, 'rio_clips/sfx')
# sound effects on the THINGS on screen (user: "sound effect add not transition other things"); seconds, file, gain
SFX = [(0.22, 'bite', 0.5), (1.0, 'bite', 0.4), (1.84, 'dive', 0.45), (3.0, 'airport', 0.3), (4.45, 'tray_slide', 0.5),
       (6.25, 'flyby', 0.45), (7.15, 'ding', 0.35), (7.95, 'tray_clack', 0.45), (8.95, 'tray_clack', 0.4),
       (10.3, 'sparkle', 0.25), (13.3, 'sparkle', 0.25), (13.9, 'fly', 0.4), (15.15, 'gurgle', 0.55), (17.0, 'sparkle', 0.4),
       (18.55, 'alarm', 0.3), (20.9, 'cart', 0.45), (22.35, 'tray_clack', 0.4), (23.4, 'slurp', 0.45), (24.4, 'slurp', 0.35),
       (25.82, 'wink', 0.5)]


def load_sfx(name, n_max):
    from scipy.io import wavfile
    src = os.path.join(SFX_DIR, name + '.mp3'); wv = os.path.join(SCR, f'_sfx_{name}.wav')
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(SR), wv], check=True)
    _, x = wavfile.read(wv); x = x.astype(np.float64) / 32767; x = x[:n_max]
    fade = min(len(x), int(0.08 * SR)); x[-fade:] *= np.linspace(1, 0, fade)
    return x / (np.abs(x).max() + 1e-9)


def edit(sh, tag):
    import pilots_video as PV
    N = sh[-1][2] + 3; vid = os.path.join(SCR, '_silent.mp4')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', vid], stdin=subprocess.PIPE)
    thumbs = []
    for f in range(N):
        frame = frame_at(sh, f); pr.stdin.write(np.ascontiguousarray(frame).tobytes())
        if f % 15 == 0: thumbs.append(cv2.resize(frame, (135, 240), interpolation=cv2.INTER_AREA))
    pr.stdin.close(); pr.wait()
    from scipy.io import wavfile
    total = N / FPS; n = int(total * SR); _, v = wavfile.read(os.path.join(SCR, '_voice.wav')); v = v.astype(np.float64) / 32767
    v = np.pad(v, (0, max(0, n - len(v))))[:n]; bed = PV.music(total) * 0.08; fx = np.zeros(n)
    for at, nm, g in SFX:
        x = load_sfx(nm, int((2.4 if nm == 'alarm' else 1.4) * SR)) * g * 0.35; s0 = int(at * SR); e = min(n, s0 + len(x)); fx[s0:e] += x[:e - s0]
    mix = v + bed + fx; mix /= np.abs(mix).max() * 1.05
    wav = os.path.join(SCR, '_audio.wav'); wavfile.write(wav, SR, (np.stack([mix, np.roll(mix, int(0.008 * SR))], 1) * 32767).astype(np.int16))
    mp4 = os.path.join(OUT, f'pilots_meal_rio_{tag}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4], check=True)
    rows = [np.hstack(thumbs[i:i + 12]) for i in range(0, len(thumbs) - 11, 12)]
    cv2.imwrite(os.path.join(OUT, f'strip_{tag}.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return mp4


def main():
    sh = shots(); only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
    jobs = []
    for j, (name, f0, f1) in enumerate(sh):
        if only and name not in only: continue
        lo = -TRAVEL_F if j > 0 else 0; hi = (f1 - f0) + (TRAVEL_F if j + 1 < len(sh) else 4)
        ks = list(range(lo, hi))
        if '--still' in sys.argv: ks = [0, (f1 - f0) // 2, f1 - f0 - 1]
        # split long shots into chunks so 4 workers stay busy
        step = 14
        for c in range(0, len(ks), step): jobs.append((name, f0, f1, ks[c:c + step]))
    jobs.sort(key=lambda j: -COST.get(j[0], 1))
    tjobs = []
    for i in range(len(sh) - 1):
        it = trans_frames(sh, i)
        if '--tonly' in sys.argv and str(i) not in sys.argv: continue
        for c in range(0, len(it), 6): tjobs.append((i, it[c:c + 6]))
    from multiprocessing import Pool
    t0 = time.time()
    with Pool(4, maxtasksperchild=6) as pool:
        if '--tonly' not in sys.argv:
            for name, nk, dt in pool.imap_unordered(render_shot, jobs):
                print(f'{name}: {nk} frames {dt:.0f}s  (total {time.time() - t0:.0f}s)', flush=True)
        if '--still' not in sys.argv and not only:
            for name, nk, dt in pool.imap_unordered(render_trans, tjobs):
                print(f'{name}: {nk} frames {dt:.0f}s  (total {time.time() - t0:.0f}s)', flush=True)
    if '--still' in sys.argv or only or '--tonly' in sys.argv: return
    print(edit(sh, 'v6'))


if __name__ == '__main__':
    main()

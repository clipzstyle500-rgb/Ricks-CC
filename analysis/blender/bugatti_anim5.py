"""Bugatti test v5 (0-9.1 s): the approved v4/v5 sets, car, props and cameras (bugatti_anim3), with the NEW Ricks-style rig cast.
Direction: rio_clips/bugatti_scene/DIRECTION_test_v5.md. Rules: USER_RULES 00 + 01.
- Characters are ricks_rig drawings on camera-facing cards. Each frame the rig turn angle comes from the real 3D camera
  (the character's world facing vs the direction to the camera), so faces turn as the camera orbits.
- Actions follow the direction: anticipation, action, overshoot, settle; expressions change only on blinks (a shock snaps).
- No paper wobble: the old card tilt/bob ('life') is off for rig actors (the rig breathes instead).
Usage: python bugatti_anim5.py SET [--range A B] [--step N]      SET = night | day     frames -> scratchpad/bug5
"""
import os, sys, math, json, hashlib
os.environ.setdefault('B3FR', '/tmp/claude-0/s/543218172822/scratchpad/bug5')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'library'))
import bugatti_anim3 as B3
import bugatti_anim as BA
import bugatti_set as BS
import ricks_rig as RR, ricks_specs as RS, ricks_draw as RD
from bugatti_anim import ease, lerp

RD.EXPR.setdefault('blink_half', dict(RD.EXPR['deadpan'], eyes='sleepy')); RD.EXPR.setdefault('blink_shut', dict(RD.EXPR['deadpan'], eyes='closed'))
SPEC = dict(thief='bug_thief', girl='bug_girl', cop='bug_cop', guard='bug_guard')
RW, RH = 900, 1140                                   # rig card canvas (px)
D_OUT = 0.42 * RW * 0.62; G_OUT = RH * RR.GROUND; CROP = int(G_OUT + 0.07 * D_OUT); CHAR_PX = 2.69 * D_OUT   # head top -> ground = 2.69 head widths
CARDS = os.path.join(os.environ['B3FR'], '..', 'rig_cards'); os.makedirs(CARDS, exist_ok=True)

# ------------------------------------------------------------------ rig cards in place of the old sprites
_old_png = BS.sprite_png
def sprite_png(kind, **pose):
    r = pose.get('rig')
    if r is None: return _old_png(kind, **pose)
    key = hashlib.md5(json.dumps([kind, r], sort_keys=True, default=str).encode()).hexdigest()[:14]; path = os.path.join(CARDS, f'{kind}_{key}.png')
    if not os.path.exists(path):
        im = RR.draw_rig(RS.S[SPEC[kind]], r['ang'], dict(r['P'], shadow=False), r['expr'], (RW, RH)); im.crop((0, 0, RW, CROP)).save(path)
        open(path + '.box', 'w').write(f'0 0 {RW} {CROP}')
    return path
BS.sprite_png = sprite_png


def rig_ang(P, yaw, cam):
    """Turn angle for the rig: 0 = facing the camera, 90 = facing screen right."""
    cx, cy = cam[0] - P[0], cam[1] - P[1]; n = math.hypot(cx, cy) or 1; cx, cy = cx / n, cy / n
    fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return math.degrees(math.atan2(fx * -cy + fy * cx, fx * cx + fy * cy)) % 360


_old_place = BA.place_actors
def place_actors(actors, cam):
    for a in actors:
        r = a['pose'].get('rig')
        if not r or r.get('_done'): continue
        r['ang'] = round(rig_ang(a['P'], r['yaw'], cam) / 2) * 2 % 360; del r['yaw']; r['_done'] = True
        h = a['h']; a['h'] = h * CROP / CHAR_PX; a['P'] = (a['P'][0], a['P'][1], a['P'][2] - 0.07 * D_OUT / CHAR_PX * h); a['rot'] = 0.0
    for a in actors:
        if a['pose'].get('rig'): a['pose']['rig'].pop('_done', None)
    _old_place(actors, cam)
BA.place_actors = place_actors

_old_life = BA.life
def life(s, nm, t):
    keep = [(a['P'], a.get('rot', 0.0)) for a in s['actors']]
    _old_life(s, nm, t)
    for a, (P, rot) in zip(s['actors'], keep):
        if a['pose'].get('rig'): a['P'], a['rot'] = P, rot
B3.BA.life = life


def bearing(P, cam): return math.degrees(math.atan2(cam[1] - P[1], cam[0] - P[0]))
def blink(f, f0, before, after):
    return 'blink_half' if f in (f0, f0 + 2) else 'blink_shut' if f == f0 + 1 else (before if f < f0 else after)
def arm_mix(k, a0, a1):                               # k can overshoot past 1 (extrapolates)
    return [tuple(p + (q - p) * k for p, q in zip(u, v)) for u, v in zip(a0, a1)]
def R(kind, P, yaw, Pr, expr, h=1.7, hold=None):
    pose = dict(rig=dict(yaw=yaw, P=Pr, expr=expr))
    if hold: pose['hold'] = hold; Pr['hold'] = hold
    return dict(kind=kind, P=(P[0], P[1], P[2] if len(P) > 2 else 0.0), h=h, pose=pose)


# ------------------------------------------------------------------ shots (cameras, car, props from bugatti_anim3; cast = rig)
def mid_cam(fn, t0, t1):
    return fn(0.5, (t0 + t1) / 2, B3.f_((t0 + t1) / 2))['cam']


def s_driver(u, t, f):
    s = B3.s_driver(u, t, f); P = s['actors'][0]['P']; cm = mid_cam(B3.s_driver, 1.25, 2.9); yc = bearing(P, cm)
    if f < 57:                                         # 38-41 wind-up, 42-56 walk in from +x (16-frame steps)
        x = P[0] + (1 - ease(min(1, max(0, (f - 42) / 15)))) * 1.0
        Pr = RR.start_f(f - 38, None, 'lean') if f < 42 else RR.walk(((f - 42) % 16) / 16); yaw = 180.0
    else:                                              # 57-59 overshoot lean, 60-65 settle; turn to the camera on the stop
        x = P[0]; k = RR.aoxs(f - 57, 1, 4, 2, 4, -0.05, 0.08); yaw = 180 + (((yc - 180 + 180) % 360) - 180) * min(1.0, k)
        Pr = RR.wave_f(f - 72) if f >= 72 else dict(RR.idle(((f - 57) % 48) / 48), lean=4 * max(0, 1 - abs(f - 58) / 3))
    return dict(s, actors=[R('thief', (x, P[1], 0), yaw, Pr, blink(f, 69, 'smug', 'happy'))])


def s_counter(u, t, f):
    s = B3.s_counter(u, t, f); P = s['actors'][0]['P']; yc = bearing(P, mid_cam(B3.s_counter, 2.9, 4.1)); on = ((f - 87) // 6) % 2 == 0
    Pr = RR.celebrate(((f - 87) % 16) / 16) if on else RR.scared_f(min((f - 87) % 6 + 3, 14))
    return dict(s, actors=[R('thief', P, yc, Pr, 'happy' if on else 'shocked')])


def s_back(u, t, f):
    s = B3.s_back(u, t, f); P = s['actors'][0]['P']; yc = bearing(P, mid_cam(B3.s_back, 4.1, 5.6))
    turn = RR.aoxs(f - 150, 1, 5, 2, 4, -0.05, 0.1) if f >= 150 else 0.0
    yaw = yc + 55 * (1 - min(1.0, turn))                          # eyes and head follow the car, then turn to the camera
    Pr = RR.idle((f % 48) / 48)
    if f >= 153: k = RR.aoxs(f - 153, 4, 3, 3, 5, -0.25, 0.15); Pr['arms'] = {1: arm_mix(k, RR.default_arm(1), RR.THUMB_ARM), -1: RR.default_arm(-1)}
    return dict(s, actors=[R('thief', P, yaw, Pr, blink(f, 150, 'eye_side_glance', 'happy'))])


def s_fuel(u, t, f):
    s = B3.s_fuel(u, t, f); P = s['actors'][0]['P']; yc = bearing(P, mid_cam(B3.s_fuel, 5.6, 6.9))
    n = B3.to_world(B3.CAR, B3.ARRIVE_ROT, *B3.FILL[:2]); P = (P[0] + (n[0] - P[0]) * 0.22, P[1] + (n[1] - P[1]) * 0.22, 0.0)   # rig is wider than the old sprite: step toward the frame centre
    Pr = RR.idle((f % 48) / 48); Pr['arms'] = {1: RR.THUMB_ARM, -1: RR.default_arm(-1)}
    return dict(s, actors=[R('thief', P, yc - 10, Pr, 'happy')])


def s_police(u, t, f):
    s = B3.s_police(u, t, f); a0 = s['actors'][0]; P = a0['P']; yc = bearing(P, mid_cam(B3.s_police, 6.9, 9.1))
    Pr = RR.idle((f % 48) / 48); Pr['arms'] = {1: RR.PHONE_ARM, -1: RR.default_arm(-1)}
    if 246 <= f < 249: Pr['squash'] = 1 - 0.05 * ease((f - 245) / 3)
    if f >= 249: lift = RR.aoxs(f - 249, 0, 4, 2, 6, 0, 0.3); Pr['air'] = 0.06 * lift; Pr['head_dy'] = -0.03 * lift
    return dict(s, actors=[R('girl', P, yc + 20, Pr, 'angry' if f < 249 else 'shocked', h=a0['h'], hold='phone')])


B3.SHOTS = [
    ('hook', B3.s_hook, 'night', 0.0, 1.25, None),
    ('driver', s_driver, 'night', 1.25, 2.9, 'travel'),
    ('counter', s_counter, 'night', 2.9, 4.1, 'travel'),
    ('back', s_back, 'night', 4.1, 5.6, 'travel'),
    ('fuel', s_fuel, 'night', 5.6, 6.9, 'dissolve'),
    ('police', s_police, 'day', 6.9, 9.1, 'dissolve'),
]

if __name__ == '__main__':
    B3.main()

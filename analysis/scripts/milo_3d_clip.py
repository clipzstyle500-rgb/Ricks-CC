#!/usr/bin/env python3
"""Milo test clip v2 - a real 3D camera (pass 26).

v1 got 1/100 from the user: "no camera movement". Pass 26 (camera_measure.py) showed why: v1 zoomed a flat
picture, so nothing in the frame moved against anything else. Ricks numbers, same tool, 14 videos (median):
  flow 0.64 px/frame @180w (v1 0.19) | parallax residual 0.25 (v1 0.05) | p90 speed 1.6 (v1 0.32)
  frames moving 50 % (v1 14 %) | 52 % of shots have a ~0.3 s fast burst | 19 % of frames roll (v1 0 %)
v2 builds two real 3D sets (cam3d) and moves a real camera through them, like the hits:
  1 STREET WIDE   crane-down dolly-in, fast start then settle (foreground bins + lamps rush past)
  2 MEDIUM        orbit arc round Milo while he talks (shop fronts slide behind him)
  3 INSERT        Milo pushes the ticket into the lens, focus on the ticket, camera backs off
     -> whip pan with motion blur into
  4 DECK WIDE     low truck along the rail, the ship rocks (roll), lightning, rain in 3D
  5 CLOSE-UP      push in on Milo with handheld shake, blink, smirk
    python milo_3d_clip.py OUTDIR [--still N]   (--still renders one frame for checking)
"""
import math, os, sys, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cam3d
from cam3d import Cam, Frame, W, H
import milo_3d_sets as S
import scene_builder as sb
import pandas as pd

FPS = 30; N = 300
CUTS = [0, 66, 126, 174, 246, 300]          # shot starts (frames); the whip runs 166-186 across the 3rd cut
WHIP = (168, 186); WHIP_CUT = 177

# ----------------------------------------------------------------- assets
print('building sets...', flush=True)
PANO_A = S.pano_night()
PANO_B = S.pano_night(top=(0.04, 0.06, 0.1), hor=(0.16, 0.2, 0.3), storm=True, seed=5)
PANO_B_FLASH = S.bolt(PANO_B * 1.8)
FLOOR_A = S.floor_street(); ST = S.STREET
FAC_L = S.facade(ST['z1'] - ST['z0'], seed=1, lamps=[z for x, z in S.LAMPS_A if x < 0], z_from=ST['z0'])
FAC_R = S.facade(ST['z1'] - ST['z0'], seed=4, lamps=[z for x, z in S.LAMPS_A if x > 0], z_from=ST['z0'], flip=True)
BACK = S.back_building()
LAMP, LAMP_A = S.lamp_sprite(); BINS, BINS_A = S.bins_sprite(); TICKET, TICKET_A = S.ticket_sprite()
SIGN1 = S.hanging_sign('PAWN', (150, 40, 60)); SIGN2 = S.hanging_sign('HOTEL', (40, 90, 140))
CONTACT = S.contact_tex()
FLOOR_B = S.floor_deck(); DK = S.DECK
RAIL = S.rail_tex(DK['z1'] - DK['z0']); SEA = S.sea_tex()
MAST, MAST_A = S.mast_sprite(); LANT, LANT_A = S.lantern_sprite(); POST, POST_A = S.post_sprite()
BARR, BARR_A = S.barrels_sprite(); CABIN = S.cabin_tex()
PROPS_A = S.props_street(); PROPS_B = S.props_deck()
WHEEL, WHEEL_A = S.wheel_sprite(); RING, RING_A = S.ring_sprite(); LIGHTH, LIGHTH_A = S.lighthouse_sprite(); BEAM = S.beam_tex()
DET = S.COST['Detective']; SAIL = S.COST['Sailor']
TALK = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reverse_check_labels.csv'))
TALK = TALK[(TALK.shot == 4) & TALK.frame.between(4, 51)].mouth.tolist()
LIGHT_A = (1.0, 0.91, 0.82)     # pass 27: hit faces stay bright cream (L ~90) even at night; only a warm tint
LIGHT_B = (1.04, 0.92, 0.8)       # hits 'night rain': face L 87, warm b +29 - warm cream, NOT blue

rng = np.random.default_rng(11)
RAIN = rng.uniform([-7, -1, -6], [7, 9, 16], (2200, 3))
MOTES = rng.uniform([-4, 0.2, -12], [4, 4.5, 26], (700, 3))


def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def ease_out(t, p=3): t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** p
def lerp(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t
def shake(t, amp, seed=0):
    return np.array([amp * (math.sin(t * 7.3 + seed) * 0.6 + math.sin(t * 13.1 + 2 * seed) * 0.4),
                     amp * (math.sin(t * 6.1 + 1 + seed) * 0.6 + math.sin(t * 11.7 + seed) * 0.4), 0])


def arm_track(f, keys, n=5):
    """Arm pose with in-between frames (pass 27: v2 arms jumped between poses in 1 frame).
    keys = [(frame, (angle, length)), ...]; each change eases over n frames."""
    cur = keys[0][1]
    for k, (fk, pose) in enumerate(keys[1:]):
        if f >= fk + n: cur = pose
        elif f >= fk:
            u = ease((f - fk) / n); prev = cur
            return (int(round(prev[0] + (pose[0] - prev[0]) * u)), round(prev[1] + (pose[1] - prev[1]) * u, 2))
    return cur


def talk(f, f0):
    i = f - f0
    return TALK[i % len(TALK)] if i >= 0 else 'line'


def blink(f, at):
    return {at: 'squint', at + 1: 'closed', at + 2: 'squint'}.get(f)


# ----------------------------------------------------------------- shot plans: camera + actors at time t (frames, float)
MILO_A = np.array([0.3, 0.0, 2.0]); MILO_B = np.array([0.0, 0.0, 3.0]); MH = 1.75


def plan(t):
    f = int(round(t))
    if t < CUTS[1]:                                                   # 1: crane-down dolly in, fast start
        u = ease_out(t / (CUTS[1] - 1), 3)
        pos = lerp([2.2, 5.6, -12.5], [0.9, 1.55, -2.6], u); tgt = lerp([0.2, 0.6, 4.0], [0.3, 1.25, 2.0], u)
        roll = lerp(-4, -1.2, u); fov = float(lerp(54, 46, u))
        e = blink(f, 40) or 'open'
        m = dict(eyes=e, mouth='line', look=-0.6 if f < 34 else 0.4, slide=-0.08 if f < 34 else 0.06, arm_r=(-65, 0.75))
        if f == 34: m.update(slide=0.0, tilt=8)
        return dict(set='A', cam=(pos, tgt, roll, fov), milo=m, focus=float(np.linalg.norm(MILO_A + [0, 1.0, 0] - pos)), ap=0.5)
    if t < CUTS[2]:                                                   # 2: orbit arc round Milo, he talks
        u = (t - CUTS[1]) / (CUTS[2] - CUTS[1] - 1); a = math.radians(lerp(-24, 4, ease(u)))
        r = float(lerp(2.6, 2.2, u)); head = MILO_A + [0, 1.32, 0]
        pos = head + np.array([r * math.sin(a), 0.05, -r * math.cos(a)]) + shake(t / FPS, 0.01)
        m = dict(eyes=blink(f, 100) or 'open', mouth=talk(f, CUTS[1] + 4), look=0.2, slide=0.03,
                 arm_r=arm_track(f, [(0, (-65, 0.75)), (84, (30, 0.8)), (116, (-65, 0.75))]), brows='one_up' if f >= 86 else 'flat')
        return dict(set='A', cam=(pos, head + [0, -0.12, 0], float(lerp(-1, 0.5, u)), 36.0), milo=m, focus=r, ap=2.2, bg=1.35)
    if t < WHIP_CUT:                                                  # 3: ticket pushed into the lens
        u = (t - CUTS[2]) / (WHIP_CUT - CUTS[2]); uu = ease_out(min(u * 1.25, 1), 2)
        pos = lerp([0.35, 1.4, 0.25], [0.3, 1.45, -0.15], uu) + shake(t / FPS, 0.008, 3)
        tgt = lerp([0.32, 1.25, 2.0], [0.3, 1.35, 2.0], uu)
        if t > WHIP[0]:                                               # whip pan starts: yaw away fast
            w = ease((t - WHIP[0]) / (WHIP_CUT - WHIP[0])) ** 1.6
            ang = math.radians(75 * w); d = tgt - pos
            tgt = pos + np.array([d[0] * math.cos(ang) + d[2] * math.sin(ang), d[1], -d[0] * math.sin(ang) + d[2] * math.cos(ang)])
        tk = lerp([0.5, 1.12, 1.75], [0.3, 1.24, 1.0], uu)
        m = dict(eyes='open', mouth='smirk', look=0.0, slide=0.0, arm_r=arm_track(f, [(0, (-65, 0.75)), (126, (10, 0.9))], 6))
        return dict(set='A', cam=(pos, tgt, float(lerp(1, -3, u)), 44.0), milo=m, ticket=(tk, float(lerp(-14, 4, uu))),
                    focus=float(np.linalg.norm(tk - pos)), ap=3.5)
    if t < CUTS[4]:                                                   # 4: deck, low truck, ship rocks, lightning
        u = (t - WHIP_CUT) / (CUTS[4] - WHIP_CUT)
        rock = 3.0 * math.sin(t / FPS * 2.1)
        pos = lerp([-2.6, 0.75, -3.2], [-0.5, 0.7, -2.2], ease_out(u, 2)) + [0, 0.12 * math.sin(t / FPS * 2.1 + 1), 0]
        tgt = MILO_B + [0.0, 1.35, 0]
        if t < WHIP[1]:                                               # whip lands: rotating in from the left
            w = 1 - ease((t - WHIP_CUT) / (WHIP[1] - WHIP_CUT)) ** 0.6
            ang = math.radians(-32 * w); d = tgt - pos
            tgt = pos + np.array([d[0] * math.cos(ang) + d[2] * math.sin(ang), d[1], -d[0] * math.sin(ang) + d[2] * math.cos(ang)])
        up = f >= 200
        m = dict(eyes='open', mouth=talk(f, 192) if f >= 192 else 'O', look=0.0, slide=0.0,
                 arm_l=arm_track(f, [(0, (-115, 0.75)), (197, (140, 0.8))], 6), arm_r=arm_track(f, [(0, (-65, 0.75)), (198, (40, 0.8))], 6), brow=0.04)
        return dict(set='B', cam=(pos, tgt, rock, 52.0), rock=rock, milo=m, focus=float(np.linalg.norm(tgt - pos)), ap=0.9)
    u = (t - CUTS[4]) / (N - 1 - CUTS[4])                             # 5: close-up push with handheld
    rock = 3.0 * math.sin(t / FPS * 2.1)
    head = MILO_B + [0, 1.32, 0]
    pos = lerp(head + [0.3, 0.05, -3.4], head + [0.12, 0.02, -2.55], ease_out(u * 1.6, 3)) + shake(t / FPS, 0.014, 7)
    e = blink(f, 268) or ('open' if f < 271 else 'half')
    m = dict(eyes=e, mouth='smirk' if f >= 271 else talk(f, 246), look=0.3 if f >= 271 else 0.0,
             slide=0.08 if f >= 271 else 0.0, brows='one_up' if f >= 271 else 'flat')
    return dict(set='B', cam=(pos, head + [0, -0.08, 0], rock * 0.5, 36.0), rock=rock, milo=m, focus=float(np.linalg.norm(head - pos)), ap=2.2, bg=1.15)


def mk_cam(p):
    pos, tgt, roll, fov = p['cam']; return Cam(pos, tgt, roll, fov)


# ----------------------------------------------------------------- renderers
def render_A(p, t):
    c = mk_cam(p); F = Frame(c); F.sky(PANO_A)
    s, x, z0, z1 = ST['s'], ST['x'], ST['z0'], ST['z1']
    F.plane(BACK, [-7, 13, z1], [0.012, 0, 0], [0, -0.012, 0], gain=1.15)
    F.plane(FLOOR_A, [-x, 0, z0], [s, 0, 0], [0, 0, s])
    F.plane(FAC_L, [-x, 11, z0], [0, 0, S.FAC_S], [0, -S.FAC_S, 0], gain=1.2)
    F.plane(FAC_R, [x, 11, z1], [0, 0, -S.FAC_S], [0, -S.FAC_S, 0], gain=1.2)
    items = []
    for lx, lz in S.LAMPS_A: items.append((np.array([lx, 0, lz]), lambda F, P=(lx, lz): F.billboard(LAMP, LAMP_A, [P[0], 0, P[1]], 4.6)))
    items.append((np.array([-4.4, 3.6, 7.0]), lambda F: F.billboard(SIGN1[0], SIGN1[1], [-4.4, 3.6, 7.0], 1.1, facing=False)))
    items.append((np.array([3.0, 3.8, 15.0]), lambda F: F.billboard(SIGN2[0], SIGN2[1], [3.0, 3.8, 15.0], 1.1, facing=False)))
    items.append((np.array([-2.5, 0, -5.5]), lambda F: F.billboard(BINS, BINS_A, [-2.5, 0, -5.5], 1.2)))
    items.append((np.array([2.7, 0, 6.5]), lambda F: F.billboard(BINS, BINS_A, [2.7, 0, 6.5], 1.1)))
    T = t / FPS
    def person(kind, P, pose=None, h=1.55, bob=0.0, tint=(1.0, 0.93, 0.86)):
        spr_, anc_ = S.extra_sprite(kind, **(pose or {}))
        items.append((np.array(P, float), lambda F: F.billboard(spr_, anc_, [P[0], P[1] + bob, P[2]], h, tint=tint)))
    def walker(kind, x0, x1, z0, z1, dur, rate=1.8, h=1.55):
        u = (t % dur) / dur; pz, b = S.walk_pose(T + x0, rate)
        person(kind, [x0 + (x1 - x0) * u, 0, z0 + (z1 - z0) * u], pz, h, 0.02 * b)
    walker('purple', -3.0, 3.0, 9.5, 9.5, 177); walker('yellow', 2.6, -2.6, 14.0, 14.0, 160)
    walker('grey', -2.7, -2.4, 21.0, 13.0, 240, 1.6); walker('orange', 1.0, 2.0, 25.0, 23.0, 300, 1.5, 1.4)
    person('green', [3.0, 0, 7.0], S.talk_pose(T, 1)); person('red', [3.75, 0, 7.4], S.talk_pose(T + 0.7, 2), 1.45)
    person('teal', [-3.75, 0, 4.6], dict(arm_l=(-100, 0.6), arm_r=(-80, 0.6)))
    person('navy', [-3.3, 0, 12.6], S.talk_pose(T, 3), 1.5)
    for name, P, h in (('bench', (-3.7, 0, 12.0), 0.85), ('mailbox', (2.9, 0, 3.8), 1.15), ('booth', (-3.75, 0, 9.0), 2.5),
                       ('stand', (3.4, 0, 16.0), 1.9), ('bike', (-3.4, 0, 1.2), 0.95), ('plant', (-3.95, 0, 6.6), 0.85),
                       ('plant', (3.95, 0, 12.4), 0.85), ('cat', (1.9, 0, 5.6), 0.32), ('car', (3.0, 0, 20.5), 1.45)):
        spr_, anc_ = PROPS_A[name]
        items.append((np.array(P), lambda F, s_=spr_, a_=anc_, P=P, h=h: F.billboard(s_, a_, list(P), h)))
    m = p['milo']; spr, anc = S.milo_sprite(DET, light=LIGHT_A, **m)
    bob = 0.012 * math.sin(t / FPS * 9) if m.get('mouth') not in ('line', 'smirk') else 0
    items.append((MILO_A, lambda F: (F.decal(CONTACT, MILO_A + [0, 0, 0.05], 0.95), F.billboard(spr, anc, MILO_A + [0, bob, 0], MH))))
    if 'ticket' in p:
        tk, ang = p['ticket']
        items.append((tk, lambda F: F.billboard(TICKET, TICKET_A, tk, 0.24, angle=ang)))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - c.C)): fn(F)
    mo = MOTES + np.array([0.15 * math.sin(t / 40), -0.002 * t, 0.003 * t]); mo[:, 1] = 0.2 + (mo[:, 1] - 0.2) % 4.3
    F.dots(mo, (1.0, 0.8, 0.5), 0.10)
    return F.post(p['focus'] or 8.0, p['ap'], fog_col=(0.24, 0.18, 0.34), fog_d=45, fog_max=0.45, bg_gain=p.get('bg', 1.0))


def render_B(p, t, flash):
    c = mk_cam(p); F = Frame(c); rock = math.radians(p['rock'])
    F.sky(PANO_B * (1 - min(flash, 1)) + PANO_B_FLASH * min(flash, 1) * 0.75, gain=1 + 0.3 * flash)
    # sea in the ship's frame: tilt the sea plane by the rock angle around z
    cr, sr = math.cos(-rock), math.sin(-rock); Rr = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    sc = 0.04; off = t / FPS * 0.6
    O = Rr @ np.array([-200.0 + off, -2.2, -200.0 + off * 0.5]); U = Rr @ np.array([sc, 0, 0]); V = Rr @ np.array([0, 0, sc])
    F.plane(SEA, O, U, V, wrap=True, gain=1 + 0.8 * flash)
    O2 = Rr @ np.array([-200.0 - off * 1.3, -2.15, -200.0 + off]); F.plane(SEA, O2, U * 1.7, V * 1.7, wrap=True, gain=0.35 * (1 + flash))
    s, x, z0, z1 = DK['s'], DK['x'], DK['z0'], DK['z1']
    F.plane(FLOOR_B, [-x, 0, z0], [s, 0, 0], [0, 0, s], gain=1 + 0.5 * flash)
    F.plane(CABIN, [-4, 3.6, 12], [0.01, 0, 0], [0, -0.01, 0], gain=1 + 0.4 * flash)
    F.plane(RAIL, [-x, 1.15, z0], [0, 0, 0.006], [0, -0.006, 0], gain=1 + 0.5 * flash)
    F.plane(RAIL, [x, 1.15, z1], [0, 0, -0.006], [0, -0.006, 0], gain=1 + 0.5 * flash)
    items = []
    items.append((np.array([1.6, 0, 8.0]), lambda F: F.billboard(MAST, MAST_A, [1.6, 0, 8.0], 10.0, gain=1 + 0.4 * flash)))
    items.append((np.array([-2.0, 0, 3.0]), lambda F: F.billboard(POST, POST_A, [-2.0, 0, 3.0], 2.6)))
    sw = 14 * math.sin(t / FPS * 3.2)
    items.append((np.array([-1.8, 2.5, 3.0]), lambda F: F.billboard(LANT, LANT_A, [-1.8, 2.55, 3.0], 0.8, angle=sw)))
    items.append((np.array([-0.9, 0, 6.0]), lambda F: F.billboard(WHEEL, WHEEL_A, [-0.9, 0, 6.0], 1.7, gain=1 + 0.4 * flash)))
    items.append((np.array([2.6, 1.9, 11.9]), lambda F: F.billboard(RING, RING_A, [2.6, 1.6, 11.9], 0.75, facing=False)))
    items.append((np.array([-60, 0, 160]), lambda F: F.billboard(LIGHTH, LIGHTH_A, [-60, -2.2, 160], 22.0)))
    ba = (t / FPS) * 70 % 360
    items.append((np.array([-60, 18, 159]), lambda F: F.plane(BEAM, np.array([-60, 18.6, 159]), np.array([math.cos(math.radians(ba)), 0, math.sin(math.radians(ba))]) * 0.06, [0, -0.06, 0], gain=1.0)))
    items.append((np.array([2.2, 0, -1.2]), lambda F: F.billboard(BARR, BARR_A, [2.2, 0, -1.2], 1.0)))
    items.append((np.array([-2.6, 0, 7.5]), lambda F: F.billboard(BARR, BARR_A, [-2.6, 0, 7.5], 1.0)))
    T = t / FPS; tn = (1.0 + 0.5 * flash, 0.95 + 0.5 * flash, 0.88 + 0.5 * flash)
    def person(kind, P, pose=None, h=1.55, ang=0.0):
        spr_, anc_ = S.extra_sprite(kind, **(pose or {}))
        items.append((np.array(P, float), lambda F: F.billboard(spr_, anc_, list(P), h, angle=ang, tint=tn)))
    q = int(round(math.sin(T * 4.0) * 3)) * 12
    person('captain', [-0.25, 0, 6.6], dict(arm_l=(-20 + q, 0.7), arm_r=(-160 + q, 0.7), expr='angry'), 1.6, 0.5 * p['rock'])
    person('oilskin', [2.45, 0, 6.0], dict(arm_l=(60 + q, 0.8), arm_r=(80 + q, 0.8)), 1.5, 0.5 * p['rock'])
    person('navy', [-2.45, 0, 9.0], dict(arm_l=(-60 + q // 2, 0.8), arm_r=(-40 + q // 2, 0.8)), 1.5, 0.5 * p['rock'])
    person('grey', [2.2, 3.6, 12.3], dict(arm_r=(70, 0.8)), 1.3)
    for name, P, h, ang in (('rope', (1.5, 0, 1.4), 0.35, 0), ('bucket', (-1.25, 0, 1.0), 0.45, 0), ('net', (2.7, 0, 9.6), 0.6, 0),
                            ('crates', (-2.75, 0, 5.0), 1.1, 0), ('flag', (1.62, 8.6, 8.0), 1.7, 6 * math.sin(T * 5))):
        spr_, anc_ = PROPS_B[name]
        items.append((np.array(P), lambda F, s_=spr_, a_=anc_, P=P, h=h, ang=ang: F.billboard(s_, a_, list(P), h, angle=ang, gain=1 + 0.5 * flash)))
    for k_ in range(3):
        gx = -9 + ((T * 2.2 + k_ * 5) % 18); gy = 7 + k_ + 0.4 * math.sin(T * 3 + k_)
        spr_, anc_ = PROPS_B['gull']
        items.append((np.array([gx, gy, 18 + k_ * 4]), lambda F, s_=spr_, a_=anc_, P=(gx, gy, 18 + k_ * 4), ang=12 * math.sin(T * 6 + k_): F.billboard(s_, a_, list(P), 0.5, angle=ang)))
    m = p['milo']; li = tuple(round(min(1.15, v + (1.12 - v) * flash), 2) for v in LIGHT_B)          # flash: face goes white
    spr, anc = S.milo_sprite(SAIL, light=li, side=1, **m)          # lantern is on his right in screen
    lean = 0.6 * p['rock']
    items.append((MILO_B, lambda F: (F.decal(CONTACT, MILO_B + [0, 0, 0.05], 0.95), F.billboard(spr, anc, MILO_B, MH, angle=lean))))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - c.C)): fn(F)
    rn = RAIN.copy(); rn[:, 1] = (rn[:, 1] - 11.0 * t / FPS) % 10 - 1; rn[:, 0] += 2.5 * t / FPS; rn[:, 0] = (rn[:, 0] + 7) % 14 - 7
    rn += c.C * [1, 0, 1] * 0 + [0, 0, 0]
    F.streaks(rn, np.array([-0.06, 0.38, 0]), (0.8, 0.86, 1.0), 0.4)
    return F.post(p['focus'], p['ap'], fog_col=(0.16, 0.2, 0.3), fog_d=60, fog_max=0.55, sky_fog=0.0, bg_gain=p.get('bg', 1.0))


def flash_at(t):
    v = 0.0
    for at in (212, 219):
        d = t - at
        if 0 <= d < 7: v = max(v, ([0.8, 0.55, 0.7, 0.45, 0.28, 0.15, 0.06] if at == 212 else [0.5, 0.35, 0.22, 0.12, 0.06, 0.03, 0.01])[int(d)])
    return v


def render_lin(t):
    p = plan(t)
    return render_A(p, t) if p['set'] == 'A' else render_B(p, t, flash_at(t))


def screen_speed(t):
    """px moved by the frame centre ray's hit point between t-0.5 and t+0.5 (decides motion-blur samples)."""
    if int(t) in (WHIP_CUT - 1, WHIP_CUT): return 0
    a, b = plan(t - 0.5), plan(t + 0.5)
    if a['set'] != b['set']: return 0
    ca, cb = mk_cam(a), mk_cam(b); P = np.asarray(a['cam'][1])
    pts = [P, P + [1.5, 0, 0], P + [-1.5, 0, 0], P + [0, 0, 6], ca.C + (P - ca.C) * 0.25]
    return max(np.linalg.norm(ca.proj(q)[0] - cb.proj(q)[0]) for q in pts)


def render_frame(f):
    sp = screen_speed(f); n = int(np.clip(math.ceil(sp / 18), 1, 7))
    if n == 1: x = render_lin(f)
    else: x = sum(render_lin(f + (k + 0.5) / n * 0.6 - 0.3) for k in range(n)) / n
    Y = x.mean(2, keepdims=True); x = Y + (x - Y) * 1.18                       # pass 27: saturation was at the hits' low end
    return sb.finish(x, bloom=0.5, vig=0.12, warm=0.05, cool=0.06, grain=0.7), n


# ----------------------------------------------------------------- sound
SR = 44100


def sfx_track(dur):
    import milo_test_clip as v1
    n = int(dur * SR); t = np.arange(n) / SR; r = np.random.default_rng(2)
    out = np.zeros(n)
    def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    tb = WHIP_CUT / FPS                                                   # set B starts: rain + sea
    rain = r.normal(0, 1, n); rain = rain - lp(rain, 6); out += 0.10 * rain * np.clip((t - tb + 0.15) / 0.15, 0, 1)
    sea = lp(r.normal(0, 1, n), 400) * 6 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.33 * t)); out += 0.35 * sea * (t > tb)
    street = lp(r.normal(0, 1, n), 60) * 1.5; out += 0.08 * street * (t < tb)
    w0, w1 = WHIP[0] / FPS, WHIP[1] / FPS                                 # whoosh across the whip
    env = np.exp(-((t - (w0 + w1) / 2) / ((w1 - w0) / 3)) ** 2); wn = r.normal(0, 1, n)
    out += 0.9 * env * (wn - lp(wn, 3 + 0 * int(2)))
    for at in (212 / FPS, 219 / FPS):                                     # thunder crack + rumble
        s = int(at * SR); k = np.arange(n - s) / SR
        cr = r.normal(0, 1, n - s) * np.exp(-k / 0.08) * 0.8; rum = lp(r.normal(0, 1, n - s), 900) * 25 * np.exp(-k / 1.2) * np.minimum(k / 0.15, 1)
        out[s:] += cr + rum * 0.5
    s = int(CUTS[2] / FPS * SR); out[s:s + 6000] += 0.6 * np.sin(2 * np.pi * 900 * t[:6000]) * np.exp(-t[:6000] / 0.03)   # paper flick
    return out


def audio(path, dur):
    import milo_test_clip as v1
    tmp = path + '.bed.wav'; v1.audio(tmp, dur, [])
    from scipy.io import wavfile
    sr, bed = wavfile.read(tmp); bed = bed.astype(np.float64) / 32767 * 0.55
    fx = sfx_track(dur)[:len(bed)]; mix = bed + np.stack([fx, np.roll(fx, 200)], 1) * 0.5
    mix /= np.abs(mix).max() * 1.05; wavfile.write(path, sr, (mix * 32767).astype(np.int16)); os.remove(tmp)


# ----------------------------------------------------------------- main
def main(out):
    os.makedirs(out, exist_ok=True)
    if '--still' in sys.argv:
        for f in [int(v) for v in sys.argv[sys.argv.index('--still') + 1].split(',')]:
            img, n = render_frame(f); cv2.imwrite(os.path.join(out, f'still_{f:03d}.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR)); print(f, 'samples', n, flush=True)
        return
    vid = os.path.join(out, '_silent.mp4')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', vid], stdin=subprocess.PIPE)
    thumbs = []
    for f in range(N):
        img, n = render_frame(f); pr.stdin.write(img.tobytes())
        if f % 10 == 0: thumbs.append(cv2.resize(img, (180, 320), interpolation=cv2.INTER_AREA)); print(f, 'samples', n, flush=True)
    pr.stdin.close(); pr.wait()
    wav = os.path.join(out, '_audio.wav'); audio(wav, N / FPS)
    mp4 = os.path.join(out, 'milo_test_clip_v3.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4], check=True)
    os.remove(vid); os.remove(wav)
    strip = np.vstack([np.hstack(thumbs[i:i + 10]) for i in range(0, 30, 10)])
    cv2.imwrite(os.path.join(out, 'milo_test_clip_v3_strip.jpg'), cv2.cvtColor(strip, cv2.COLOR_RGB2BGR)); print(mp4)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '.')

"""Bugatti test v5: six shots, 0-13.95 s (frames 0-418). Direction: rio_clips/bugatti_scene/DIRECTION_test_v5.md.
Built on bugatti_anim4 (approved v4/v5 sets, real props, held props) with the Ricks-style rig cast on camera-facing cards.
- The rig turn angle comes from the real 3D camera every frame (faces turn as the camera orbits).
- Both car doors are cut out of the real car mesh and open upward (hypercar doors); the thief sits inside (seated card).
- The thief holds the REAL fuel nozzle (pinned to his drawn hand) and spins it; the girl's cup drops; the cop holds the clipboard.
- Every action has anticipation / action / overshoot / settle; expressions change on a 3-frame blink (old mouth kept), shocks snap.
- Camera: eased travels between shots (mid-sentence), one dissolve (night -> day, camera still), no shake, no motion blur.
Usage: python bugatti_anim5.py SET [--range A B] [--pre]    SET = night | day ;  --pre renders the day pre-roll for the dissolve
Frames -> scratchpad/bug5 (pre-roll: bug5/pre)."""
import os, sys, math, json, hashlib
os.environ.setdefault('B3FR', '/tmp/claude-0/s/543218172822/scratchpad/bug5')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'library'))
import bpy, bmesh
from mathutils import Vector
import bugatti_anim4 as B4
B3 = B4.B3; BA = B3.BA; BS = B4.BS; G = BA.G
import ricks_rig as RR, ricks_specs as RS, ricks_draw as RD
from bugatti_anim import ease, lerp, lerpv

FPS = 30; CAR = BA.CAR; CROT = BA.CROT; AROT = B3.ARRIVE_ROT
to_world = B3.to_world; car_axes = B3.car_axes; car_in = B3.car_in; car_leave = BA.car_leave; orbit = B4.orbit
CUTS = [0.0, 2.94, 4.96, 7.5, 9.72, 11.72, 13.95]
FC = [int(round(c * FPS)) for c in CUTS]                     # 0 88 149 225 292 352 418
DISS = 8                                                     # dissolve length (frames) at the night -> day cut

# ------------------------------------------------------------------ expressions (Ricks: eyes lead, blink hides the swap)
E = RD.EXPR
E.setdefault('confident', dict(eyes='half', brow=0.0, tilt=0.0, mouth='smirk', one_up=True, look=0.0))   # small closed smile, brow up
E.setdefault('sly', dict(eyes='half', brow=-0.01, tilt=0.3, mouth='grin', one_up=True, look=0.2))
E.setdefault('sus_l', dict(E['suspicious'], look=-0.6)); E.setdefault('sus_r', dict(E['suspicious'], look=0.6))
E.setdefault('winky', dict(eyes='wink', brow=0.0, tilt=0.0, mouth='grin', one_up=False))
E.setdefault('proud', dict(eyes='happy', brow=0.0, tilt=0.0, mouth='grin'))
E.setdefault('blow', dict(eyes='half', brow=0.0, tilt=0.0, mouth='o', one_up=True))
E.setdefault('sniff', dict(eyes='closed', brow=0.0, tilt=0.0, mouth='line'))
E.setdefault('squint', dict(eyes='squint', brow=-0.02, tilt=0.4, mouth='frown'))
E.setdefault('side_l', dict(E['suspicious'], look=-0.7))
def ex(name, b=0):
    """Expression key; b=1/2/3 = blink frame (squint, shut, squint) keeping the OLD mouth."""
    if not b: return name
    k = f'{name}__b{b}'
    if k not in E: E[k] = dict(E[name], eyes='closed' if b == 2 else 'half', look=0.0)
    return k
def blink(f, f0, old, new):
    return ex(old, 1 + (f - f0)) if f0 <= f < f0 + 3 else (old if f < f0 else new)

# ------------------------------------------------------------------ rig cards
SPEC = dict(thief='bug_thief', girl='bug_girl', cop='bug_cop', guard='bug_guard')
RW, RH = 900, 1140
D_OUT = 0.42 * RW * 0.62; CROP = int(RH * RR.GROUND + 0.07 * D_OUT); CHAR_PX = 2.69 * D_OUT
CARDS = os.path.join(os.environ['B3FR'], '..', 'rig_cards'); os.makedirs(CARDS, exist_ok=True)
_old_png = BS.sprite_png
def sprite_png(kind, **pose):
    r = pose.get('rig')
    if r is None: return _old_png(kind, **pose)
    Pr = dict(r['P'], shadow=False, hold=pose.get('hold'))                     # the 2D phone only on the marker sprite
    key = hashlib.md5(json.dumps([kind, r['ang'], Pr, r['expr'], E.get(r['expr'])] + (['moustache over cheeks'] if (E.get(r['expr']) or {}).get('cheeks') else []) + ([RS.S[SPEC[kind]].get('must_col')] if kind == 'pg_g3' else []), sort_keys=True, default=str).encode()).hexdigest()[:16]
    path = os.path.join(CARDS, f'{kind}_{key}.png')
    if not os.path.exists(path):
        RR.draw_rig(RS.S[SPEC[kind]], r['ang'], Pr, r['expr'], (RW, RH)).crop((0, 0, RW, CROP)).save(path)
        open(path + '.box', 'w').write(f'0 0 {RW} {CROP}')
    return path
BS.sprite_png = sprite_png


def rig_ang(P, yaw, cam):
    cx, cy = cam[0] - P[0], cam[1] - P[1]; n = math.hypot(cx, cy) or 1; cx, cy = cx / n, cy / n
    fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return math.degrees(math.atan2(fx * -cy + fy * cx, fx * cx + fy * cy)) % 360


_old_place = BA.place_actors
def place_actors(actors, cam):
    for a in actors:
        r = a['pose'].get('rig')
        if not r or 'yaw' not in r: continue
        r['ang'] = round(rig_ang(a['P'], r.pop('yaw'), cam) / 2) * 2 % 360
        h = a['h']; a['h'] = h * CROP / CHAR_PX; a['P'] = (a['P'][0], a['P'][1], a['P'][2] - 0.07 * D_OUT / CHAR_PX * h); a['rot'] = 0.0
    _old_place(actors, cam)
BA.place_actors = place_actors

_old_life = BA.life
def life(s, nm, t):                                         # no paper wobble on rig cards (the rig breathes itself)
    keep = [(a['P'], a.get('rot', 0.0), dict(a['pose'])) for a in s['actors']]
    _old_life(s, nm, t)
    for a, (P, rot, pose) in zip(s['actors'], keep):
        if pose.get('rig'): a['P'], a['rot'], a['pose'] = P, rot, pose
BA.life = life


def R(kind, P, yaw, Pr, expr, h=1.7, hold=None, prop=None, pin=None):
    if G.get('which') == 'night' or os.environ.get('B5_NIGHT'): Pr = dict(Pr, halo=(150, 158, 180))   # night: limbs get a light edge so arms never vanish on the black car
    pose = dict(rig=dict(yaw=yaw, P=Pr, expr=expr))
    if hold or prop or pin: pose['hold'] = 'phone'
    if prop: pose['prop'] = prop
    elif pin: pose['prop'] = 'pin'
    a = dict(kind=kind, P=(P[0], P[1], P[2] if len(P) > 2 else 0.0), h=h, pose=pose)
    if pin is not None: a['_pin'] = pin
    return a


def rotz(v, c, a):                                                   # rotate point v about the vertical through c by a degrees
    r = math.radians(a); d = v - c; return c + V((d.x * math.cos(r) - d.y * math.sin(r), d.x * math.sin(r) + d.y * math.cos(r), d.z))


def head(P, h=1.7): return (P[0], P[1], P[2] + 0.814 * h)
def arms(r=None, l=None, base=None):
    b = dict(base or {1: RR.default_arm(1), -1: RR.default_arm(-1)})
    if r is not None: b[1] = r
    if l is not None: b[-1] = l
    return b
def mix(k, a0, a1): return [tuple(p + (q - p) * k for p, q in zip(u, v)) for u, v in zip(a0, a1)]
def deg(v): return math.degrees(math.atan2(v[1], v[0]))
def V(p): return Vector(p)
def look(cam, tgt, lens=22, roll=0.0, **kw): return dict(dict(gate=1.0), cam=tuple(cam), tgt=tuple(tgt), lens=lens, roll=roll, **kw)   # gate open: the car drives through it
def seg(f, a, b): return min(1.0, max(0.0, (f - a) / float(b - a)))
def E_(f, a, b): return ease(seg(f, a, b))

# arm poses (x side, y down from shoulder in head widths, z forward)
REACH = [(0.26, 0.2, 0.3), (0.3, 0.32, 0.62)]
OUT_ARMS = {s: [(s * 0.36, 0.34, 0.06), (s * 0.46, 0.68, 0.1)] for s in (1, -1)}          # relaxed, but outside the torso
SNEAK_ARMS = {s: [(s * 0.38, 0.2, 0.18), (s * 0.5, -0.02, 0.3)] for s in (1, -1)}        # tiptoe: hands up and out, fingers curled
WHEEL = {s: [(s * 0.32, 0.28, 0.28), (s * 0.3, 0.3, 0.58)] for s in (1, -1)}
SALUTE = [(0.46, -0.04, 0.12), (0.18, -0.52, 0.16)]
FGUN = [(0.34, 0.12, 0.3), (0.3, 0.02, 0.66)]
HOLD_LOW = [(0.3, 0.3, 0.3), (0.34, 0.42, 0.62)]
CUP_UP = [(0.36, 0.2, 0.32), (0.36, -0.14, 0.4)]      # beside the chin, never behind the head
FINGER = [(0.3, 0.36, 0.28), (0.36, 0.5, 0.6)]
FINGER_SIDE = [(0.38, 0.3, 0.02), (0.62, 0.4, 0.06)]     # straight out sideways: fingertip on the paint beside her
FINGER_UP = [(0.3, 0.16, 0.3), (0.16, -0.22, 0.42)]
SEAT_LEGS = {s: [(s * 0.03, 0.06, 0.5), (s * 0.05, 0.6, 0.56)] for s in (1, -1)}   # thigh forward, shin down to the footwell floor
SEAT_H = 1.1; SEAT_Z = 0.27 - 0.372 * SEAT_H - 0.1                 # seated thief: head centre at 0.6 m, inside the door hole (not through the roof)


def car_at(st, lx, ly, lz=0.0): return to_world(st['P'], st['rot'], lx, ly, lz)
def nose_of(rot): return car_axes(rot)[1]
def outx(rot): return Vector((math.cos(rot), math.sin(rot), 0))   # car local +x in world


# ------------------------------------------------------------------ SHOT 1: tiptoe -> door -> slide in -> confident -> launch
def s1(u, t, f):
    st = dict(P=CAR, rot=CROT); ox = outx(CROT); nz = nose_of(CROT)
    door = 0.0; pitch = 0.0
    p_start, p_door = V(car_at(st, 2.4, 3.2)), V(car_at(st, 1.3, 0.62)); seat = V(car_at(st, 0.4, -0.15))   # stands behind the door's back edge: the rising door never covers him
    k = E_(f, 0, 14); P = p_start.lerp(p_door, k); P.z = 0
    yaw = deg(p_door - p_start) if f < 14 else deg(ox) + 45      # at the door: 3/4 to us (Ricks cheats the reach)
    expr = 'sus_l' if 2 <= f < 7 else 'sus_r' if 7 <= f < 12 else 'suspicious'
    Pr = RR.sneak((f % 16) / 16) if f < 14 else RR.idle((f % 48) / 48)
    Pr['arms'] = SNEAK_ARMS if f < 14 else OUT_ARMS                      # arms clear of the torso at every angle
    if 2 <= f < 12: yaw += 30 if f < 7 else -30
    if 13 <= f < 25:                                               # stop (overshoot lean), reach, yank (A 3 / X 3), hold
        Pr = dict(RR.idle(0), lean=6 * max(0, 1 - abs(f - 14) / 2))
        kk = RR.aoxs(f - 13, 3, 3, 2, 4, -0.25, 0.08); Pr['arms'] = dict(OUT_ARMS); Pr['arms'][1] = mix(max(0, kk), OUT_ARMS[1], REACH)
        expr = blink(f, 13, 'suspicious', 'sly')
    if f >= 18: door = RR.aoxs(f - 18, 0, 6, 2, 4, 0, 0.1)          # door +2 after the yank, overshoots, settles
    hh = 1.7
    if f >= 25:                                                    # slide in: A crouch 3, X 6, O 2, S 4 -> seated
        kk = RR.aoxs(f - 25, 3, 6, 2, 4, -0.08, 0.06); m = max(0.0, min(1.0, kk))
        P = p_door.lerp(seat, m); P.z = (SEAT_Z + 0.1) * m + 0.12 * math.sin(math.pi * m)
        yaw = (deg(ox) + 45) * (1 - m) + (deg(nz) + 60) * m; hh = 1.7 + (SEAT_H - 1.7) * m
        Pr = dict(RR.idle((f % 48) / 48), squash=1 - 0.24 * max(0, -kk), legs=SEAT_LEGS if m > 0.5 else {}); Pr['arms'] = OUT_ARMS
        expr = 'sly' if f < 40 else blink(f, 40, 'sly', 'confident')
        if f >= 36: Pr['arms'] = WHEEL
        if 46 <= f < 57: Pr['lean'] = 4 * math.sin((f - 46) / 10 * 2 * math.pi)        # shoulder shimmy on "Bugatti"
    if f >= 51: door = 1.0 - RR.aoxs(f - 51, 2, 3, 1, 2, -0.08, 0.05)                 # door swings down: A lift, X close, bounce
    if 56 <= f < 58: pitch = -1.8 * math.sin(math.pi * seg(f, 55, 58))               # car rocks after the slam (+2)
    car = st
    if f >= 58:                                                                        # squat 58-60 then a hard launch
        car = leave_gate((f - 58) / 30.0, 0.75); pitch = 3.0 * (1 - E_(f, 60, 72)) if f > 60 else -2.5 * E_(f, 58, 60)
        P = V(car_at(car, 0.4, -0.15)); P.z = SEAT_Z + 0.1
    actors = [R('thief', tuple(P), yaw, Pr, expr, h=hh)] if f < 55 else []          # door shut: he is inside (opaque canopy)
    hd = V(head(P, hh)); sh = V(head((seat.x, seat.y, SEAT_Z), SEAT_H))
    if f < 25:
        c = hd + ox * lerp(2.5, 2.0, E_(f, 14, 24)) + nz * 0.7; c.z = 0.8
        cam, tgt, roll = c, hd + V((0, 0, -0.15)), lerp(-3, 0, seg(f, 0, 24))
    elif f < 58:
        c0 = V(head(p_door)) + ox * 2.0 + nz * 0.7; c0.z = 0.8
        c1 = sh + ox * 2.2 - nz * 0.9 + V((0, 0, -0.25)); c2 = sh + ox * 1.8 - nz * 0.7 + V((0, 0, -0.22))      # rear quarter: the door rises away from us
        kk = E_(f, 25, 40); cam = c0.lerp(c1, kk).lerp(c2, E_(f, 40, 57)); tgt = (V(head(p_door)) + V((0, 0, -0.15))).lerp(sh, kk); roll = 0
        cam = rotz(cam, sh, -12 * seg(f, 25, 58)) + (sh - cam) * 0.12 * seg(f, 40, 58)   # never stuck: arc + push while he settles in
    else:
        c2 = sh + ox * 1.8 - nz * 0.7 + V((0, 0, -0.22)); c2 = rotz(c2, sh, -12); c2 = c2 + (sh - c2) * 0.12; c3 = V((1.6, -6.4, 2.4))                       # rises behind it, villa side: the car shoots out the open gate
        cam = c2.lerp(c3, E_(f, 58, 76)); cp = V((car['P'][0], car['P'][1], 0.6)); tgt = sh.lerp(cp, E_(f, 58, 66)); roll = 3 * math.sin(math.pi * seg(f, 58, 87))
    return look(cam, tgt, 22, roll, car=car, actors=actors, doors=dict(r=door), pitch=pitch)


# ------------------------------------------------------------------ SHOT 2: the car pops in/out ("times"), then 3 window gags
GATE_C = V((2.6, -24.0, 0))
def leave_gate(t, t1):
    """Pulls away nose-first and steers out through the middle of the open gate (not into the wall), fast."""
    u = max(0.0, t / t1); d = 14 * u * u; P0 = V((CAR[0], CAR[1], 0)); new = (GATE_C - P0).normalized(); fr = V((BA.FRONT[0], BA.FRONT[1], 0))
    k = min(1.0, d / 3.0); dirv = fr.lerp(new, ease(k)).normalized()
    P = P0 + new * d + (fr - new) * (1.5 * min(d, 3.0) / 3.0) * (1 - 0.5 * ease(k))
    rot = CROT + (math.atan2(dirv.y, dirv.x) - math.atan2(fr.y, fr.x))
    return dict(P=(P.x, P.y), rot=rot)


def s2(u, t, f):
    st = dict(P=CAR, rot=CROT); ox = outx(CROT); seat = V(car_at(st, 0.34, -0.15))     # inside the cabin: the sill hides his lower body
    on = ((f - 88) // 6) % 2 == 0 if f < 115 else True
    door = RR.aoxs(f - 115, 0, 5, 2, 3, 0, 0.1) if f >= 115 else 0.0
    actors = []
    if f >= 115:
        P = (seat.x, seat.y, SEAT_Z + 0.1); Pr = dict(RR.idle((f % 48) / 48), legs=SEAT_LEGS)
        g = 0 if f < 127 else 1 if f < 138 else 2
        i = f - (117, 127, 138)[g]; kk = max(0.0, RR.aoxs(i, 2, 4, 2, 3, -0.2, 0.12))
        Pr['arms'] = arms(r=mix(kk, RR.default_arm(1), (FGUN, SALUTE, RR.THUMB_ARM)[g]))
        if f < 127: e = 'winky'
        elif f < 138: e = blink(f, 126, 'winky', 'confident')
        else: e = blink(f, 137, 'confident', 'happy')
        actors = [R('thief', P, deg(ox) + 25, Pr, e, h=SEAT_H)] if door > 0.35 else []
    fc = f
    c = (CAR[0], CAR[1]); a = lerp(150, 92, E_(fc, 88, 120)) - 8 * seg(f, 112, 149); Rr = lerp(6.2, 2.4, E_(fc, 100, 124)) - 0.5 * seg(f, 118, 149); z = lerp(4.6, 1.1, E_(fc, 100, 124)) + 0.35 * seg(f, 120, 149)   # high, then down to eye level at the door (gestures read big)   # small drift only: more swings the raised door into frame
    cam = orbit(c, Rr, a, z); tgt = V((c[0], c[1], 0.5)).lerp(V(head((seat.x, seat.y, SEAT_Z), SEAT_H)), E_(fc, 117, 135) * 0.8)
    carv = st if on else None
    return look(cam, tgt, lerp(22, 30, E_(f, 113, 124)), lerp(4, -2, seg(f, 88, 148)), car=carv, actors=actors, doors=dict(r=door))


# ------------------------------------------------------------------ SHOT 3: drives in, steps out, the gas gun, spin, blow, sneak off
NOZ_SC = 0.085
def noz_handle():
    n = V(to_world(CAR, AROT, *B3.FILL)); out, nose = car_axes(AROT)
    return n + out * (4.65 * NOZ_SC) + V((0, 0, 0.02 - 1.6 * NOZ_SC))


def s3(u, t, f):
    out, nose = car_axes(AROT); arr = dict(P=CAR, rot=AROT)
    car = car_in(t, 4.8, 5.45) if f < 164 else arr
    pitch = -1.6 * math.sin(math.pi * seg(f, 165, 171)) if f >= 165 else 0.0                    # nose dips on the stop (+2)
    door = RR.aoxs(f - 163, 1, 5, 2, 3, -0.05, 0.1) if f >= 163 else 0.0
    if f >= 203: door = max(0.0, 1 - RR.aoxs(f - 203, 1, 4, 1, 3, -0.05, 0.05))             # shut again behind him
    seat = V(car_at(arr, -0.42, -0.15)); outp = V(car_at(arr, -1.45, 0.6)); fillp = V(car_at(arr, -1.62, 0.9))
    actors = []; noz = 'rest'; spin = 0.0; hh = 1.7
    if f >= 166:
        if f < 172:                                                    # hops out: arc, lands with a squash
            m = E_(f, 166, 171); P = seat.lerp(outp, m); P.z = (SEAT_Z + 0.1) * (1 - m) + 0.25 * math.sin(math.pi * m); hh = SEAT_H + (1.7 - SEAT_H) * m
            Pr = dict(RR.idle(0), legs=SEAT_LEGS if m < 0.4 else {}); e = 'confident'; yaw = deg(out)
        elif f < 178:                                                  # stretch: A sink 2, X arms up 3, S
            P = outp; kk = RR.aoxs(f - 172, 2, 3, 1, 2, -0.2, 0.08); Pr = dict(RR.idle(0), arms=RR._arms_up(max(0, min(1.1, kk))), squash=1 - 0.05 * (f < 174))
            e = 'proud'; yaw = deg(out) - 20
        elif f < 183:                                                  # two quick steps back to the filler
            m = E_(f, 178, 183); P = outp.lerp(fillp, m); Pr = RR.walk(((f - 178) % 10) / 10); e = 'confident'; yaw = deg(-nose)
        else:
            P = fillp; Pr = RR.idle((f % 48) / 48); yaw = deg(-nose) + 35        # faces the tail / the camera, 3/4
            e = 'smug' if f < 192 else 'winky' if f < 196 else 'confident'
            if f < 184:                                                # bends to the can, grabs the nozzle
                Pr['arms'] = arms(r=HOLD_LOW); Pr['squash'] = 0.94
            elif f < 186:                                              # lifts it 184-185
                noz = 'hand'; Pr['arms'] = arms(r=HOLD_LOW)
            elif f < 193:                                              # in the filler, squeezes on "tank"
                noz = 'filler'; Pr['arms'] = arms(r=HOLD_LOW); Pr['squash'] = 1 - 0.02 * (f in (186, 187, 190, 191))
            elif f < 208:                                              # pull out 193-195, spin 196-203 on twos, blow 204-207
                noz = 'hand'; Pr['arms'] = arms(r=HOLD_LOW if f < 204 else CUP_UP)
                spin = 360 * 2 * ((min(f, 203) - 196) // 2 * 2) / 8.0 if f >= 196 else 0.0
                e = 'confident' if f < 204 else 'blow'
            else:                                                      # hangs it back on the can 208-209
                Pr['arms'] = arms(r=HOLD_LOW); Pr['squash'] = 0.95
        if f >= 210:                                                   # sneaks off into the dark, glancing back
            m = E_(f, 210, 224); P = fillp.lerp(fillp + out * 1.6 - nose * 1.2, m); P.z = 0
            Pr = RR.sneak(((f - 210) % 16) / 16); yaw = deg(out - nose * 0.7); e = 'sly'
            yaw = deg(V(head(tuple(fillp))) + out * 3.2 - nose * 1.1 - P) - 40 if f >= 216 else yaw                   # glances back: 3/4 to camera
        actors = [R('thief', tuple(P), yaw, Pr, e, h=hh, prop='nozzle' if noz == 'hand' else None, pin=tuple(noz_handle()) if 186 <= f < 193 else None)]
    cp = V((car['P'][0], car['P'][1], 0.6)); fp = V(head(tuple(fillp)))
    c0 = V(lerpv((4.3, -13.4, 1.0), (3.4, -12.1, 0.8), E_(f, 149, 163))); g0 = cp + V((0, 0, 0.35)) * (1 - seg(f, 149, 163))   # level start: no ground-only frames in the travel
    c1 = outp + out * 2.4 - nose * 1.3 + V((0, 0, 1.0)); g1 = V(head(tuple(outp))) + V((0, 0, -0.3))
    # c0 starts east of the drive: clear of the pillar at (-0.85, -16.5)
    hz = noz_handle(); c2 = hz + out * 1.75 - nose * 1.2 + V((0, 0, 0.3)); g2 = hz.lerp(fp, 0.5) + V((0, 0, -0.15))        # tail side: gun, hand and his face
    c3 = fp + out * 2.0 - nose * 1.1 + V((0, 0, -0.35)); g3 = fp.lerp(hz, 0.35)
    c4 = c3 + out * 1.2 + V((0, 0, 0.9)); g4 = V(head(tuple(fillp + out * 1.0 - nose * 0.7)))
    if f < 165: cam, tgt = c0, g0
    elif f < 183: k = E_(f, 165, 172); cam, tgt = c0.lerp(c1, k), g0.lerp(g1, k)
    elif f < 196: k = E_(f, 183, 194); cam, tgt = c1.lerp(c2, k), g1.lerp(g2, k)              # eased 10-frame push (no pops)
    elif f < 210: k = E_(f, 196, 208); cam, tgt = c2.lerp(c3, k), g2.lerp(g3, k)
    else: k = E_(f, 210, 217); cam, tgt = c3.lerp(c4, k), g3.lerp(g4, k)      # still from 217 (dissolve)
    lens = 22
    return look(cam, tgt, lens, 0.0, car=car, actors=actors, doors=dict(l=door), pitch=pitch, nozzle=noz, spin=spin)


# ------------------------------------------------------------------ SHOT 4 (day): tea walk -> double take -> cup drops -> phone -> freeze
P4a, P4b = V((2.9, -6.6, 0)), V((2.4, -8.5, 0)); SPOT = V((CAR[0], CAR[1], 0))
def s4(u, t, f):
    m = E_(f, 225, 238); P = P4a.lerp(P4b, m); toward = deg(SPOT - P); fwd = deg(P4b - P4a)
    yaw = fwd; Pr = RR.walk(((f - 225) % 14) / 14) if f < 238 else RR.idle((f % 48) / 48)
    e = 'happy'; prop = 'cup'; hold = None; props = {}
    if f < 238:
        k = math.sin(math.pi * seg(f, 226, 234)); Pr['arms'] = arms(r=mix(k, HOLD_LOW, CUP_UP)); e = 'sniff' if 229 <= f < 232 else 'happy'
    else:
        Pr['arms'] = arms(r=HOLD_LOW)
        if f < 242: yaw = fwd + (toward - fwd) * E_(f, 238, 240) * (1 - E_(f, 240, 242))   # glance at the spot and back (double take)
        else: yaw = fwd + (toward - fwd) * E_(f, 242, 246)                                 # whips round to it
        e = 'happy' if f < 242 else 'shocked'
        if f >= 242: Pr.update(squash=1 - 0.05 * (f < 244), head_dy=-0.03 * (244 <= f < 247))
    if f >= 243:                                                       # the cup drops (+1 after the shock), bounces, tips
        prop = None; hp = V(head(tuple(P), 1.75)) + V((0, 0, -0.75))
        k = seg(f, 243, 250); z = hp.z * (1 - k * k); b = 0.06 * math.sin(math.pi * seg(f, 250, 254))
        props['cup'] = ((hp.x + 0.15, hp.y - 0.2, max(0.0, z) + b), 20, 80 * seg(f, 249, 254))
    if f >= 244:                                                       # phone up: A 2, X 3, O 1, S 2
        kk = RR.aoxs(f - 244, 2, 3, 1, 2, -0.15, 0.06); Pr['arms'] = arms(r=mix(max(0, min(1, kk)), HOLD_LOW, RR.PHONE_ARM)); hold = 'phone' if kk > 0.6 else None
        e = 'shocked' if f < 247 else blink(f, 247, 'shocked', 'angry')
        if f > 248: P = P + V((0.12 * math.sin((f - 248) / 14 * math.pi), 0, 0))
        k4 = E_(f, 244, 262); yaw = yaw + ((lerp(-4, 18, k4) - 90 + 30) - yaw) * E_(f, 246, 250)      # turns 3/4 to us: phone hand on the near side
        if f >= 252: Pr['arms'][-1] = mix(max(0, RR.aoxs(f - 252, 3, 3, 2, 4, -0.2, 0.1)), RR.default_arm(-1), [(-0.3, 0.18, 0.3), (-0.36, 0.1, 0.7)])
    if f >= 263:                                                       # engine sound: freeze. A squash 3, X up 4, O 2, S
        kk = RR.aoxs(f - 263, 3, 4, 2, 6, -0.3, 0.12); Pr['squash'] = 1 + 0.06 * kk; Pr['air'] = 0.03 * max(0, kk)
        e = 'side_l'
    a = [R('girl', tuple(P), yaw, Pr, e, h=1.75, hold=hold, prop=prop)]
    hd = V(head(tuple(P), 1.75))
    if f < 244:
        cam = hd + V((-0.2, -2.6, -0.35)); tgt = hd + V((0, 0, -0.25)); roll = lerp(2, 0, seg(f, 225, 244))
    else:
        k = E_(f, 244, 262); az = math.radians(lerp(-4, 18, k)); d = lerp(2.6, 1.6, k)
        cam = hd + V((d * math.sin(az), -d * math.cos(az), -0.25)); tgt = hd + V((0, 0, -0.12)); roll = 0
        if f >= 267: q = E_(f, 267, 280); roll = -2 * q       # pan toward the sound (+3 after her eyes)
    return look(cam, tgt, 22, roll, car=None, actors=a, props=props)


# ------------------------------------------------------------------ SHOT 5 (day): report -> they turn (cop +7) -> the car is back, shining
PG5, PC5 = V((2.6, -8.1, 0)), V((3.0, -9.9, 0))
SPARKS = [(0.98, 1.6, 0.85), (1.02, 0.6, 0.75), (1.0, -0.5, 0.8), (0.92, -1.6, 0.7), (0.5, -2.1, 0.75)]   # car +x flank (faces the end camera)
def s5(u, t, f):
    """The car drives in BEHIND them (they don't see it, we do); she turns first, the cop 7 frames later, the clipboard drops;
    the camera cranes up and over the car to their shocked faces; sparkles run along the washed flank."""
    car = car_in(t, 9.75, 10.38) if f < 311 else dict(P=CAR, rot=AROT)
    pitch = -1.4 * math.sin(math.pi * seg(f, 313, 319)) if f >= 313 else 0.0
    carp = V((CAR[0], CAR[1], 0)); face_g = deg(PC5 - PG5); face_c = deg(PG5 - PC5)
    yg = face_g + (deg(carp - PG5) + 35 - face_g) * E_(f, 311, 316)
    yc = face_c + (deg(carp - PC5) - 35 - face_c) * E_(f, 318, 323)
    Pg = RR.idle((f % 48) / 48); Pc = RR.idle(((f + 20) % 48) / 48)
    Pg['arms'] = arms(l=[(-0.3, 0.2, 0.3), (-0.4, 0.15, 0.68)]) if f < 311 else arms()          # points: "it was right there"
    Pc['arms'] = arms(r=HOLD_LOW, l=[(-0.26, 0.3, 0.3), (-0.12, 0.4 + 0.03 * ((f // 2) % 2), 0.6)])  # writes, pen on twos
    eg = 'angry' if f < 311 else 'shocked' if f < 333 else blink(f, 333, 'shocked', 'suspicious')
    ec = 'deadpan' if f < 318 else 'shocked'
    if f >= 311: Pg['squash'] = 1 - 0.04 * RR.aoxs(f - 311, 2, 3, 2, 4, -0.2, 0.1)
    if f >= 318: Pc['squash'] = 1 - 0.04 * RR.aoxs(f - 318, 2, 3, 2, 4, -0.2, 0.1)
    props = {}; cprop = 'clipboard'
    if f >= 324:                                                       # the clipboard drops (+3 after his turn)
        cprop = None; k = seg(f, 324, 331); hp = V(head(tuple(PC5), 1.75)) + V((0, 0, -0.8))
        props['clipboard'] = ((hp.x + 0.2, hp.y + 0.1, max(0.01, hp.z * (1 - k * k))), 40, 85 * k)
    actors = [R('girl', tuple(PG5), yg, Pg, eg, h=1.75), R('cop', tuple(PC5), yc, Pc, ec, h=1.75, prop=cprop)]
    c = ((PG5.x + PC5.x) / 2, (PG5.y + PC5.y) / 2)
    k = E_(f, 311, 338); a = lerp(100, 268, k); Rr = lerp(5.6, 6.2, k) - 1.3 * math.sin(math.pi * k); z = lerp(1.45, 2.2, k) + 2.3 * math.sqrt(math.sin(math.pi * k))   # lifts early: clears the patio chairs + statue
    cam = V(orbit(c, Rr, a, z)); tgt = V((c[0], c[1], 1.2))
    if f >= 316:                                                       # as the camera cranes over, she stays 3/4 to it (face reads, never the back of the head)
        ycam = deg(V((cam.x, cam.y, 0)) - PG5) + 30; yg2 = yg + (ycam - yg) * E_(f, 316, 322)
        actors[0] = R('girl', tuple(PG5), yg2, Pg, eg, h=1.75)
    sp = []
    if f >= 330:                                                       # "washed": push in over the car; sparkles run along the flank
        cam = cam.lerp(V((c[0], c[1], 1.2)), 0.38 * E_(f, 337, 351))
        for i, q0 in enumerate(SPARKS):
            q = (f - 337 - 2 * i) / 10.0
            if 0 <= q <= 1: sp.append((to_world(CAR, AROT, *q0), 0.42 * math.sin(math.pi * q)))
    kw5 = dict(hide=CRANE_HIDE if 314 <= f <= 324 else ('outdoor_table_chair_set_01',))   # crane passes right over the patio set (hidden all shot) + statue (hidden only while out of frame at both ends)
    return look(cam, tgt, lerp(27, 22, E_(f, 306, 320)), lerp(-2, 2, seg(f, 292, 350)), car=car, actors=actors, props=props, sparks=sp, pitch=pitch, **kw5)


# ------------------------------------------------------------------ SHOT 6 (day): white-glove finger -> freshener macro, sniffs -> flick -> annoyed
def s6(u, t, f):
    out, nose = car_axes(AROT); m = B4.fresh_pos(); arr = dict(P=CAR, rot=AROT)
    pa, pb = V(car_at(arr, -1.5, 1.3)), V(car_at(arr, -1.48, -0.15))
    yaw = deg(-out); Pr = RR.idle((f % 48) / 48); e = 'suspicious'
    if f < 366:                                                        # walks along the flank, finger on the paint
        P = pa.lerp(pb, E_(f, 351, 366)); Pr = RR.walk(((f - 351) % 14) / 14); Pr['arms'] = arms(l=[(-x, y, z) for x, y, z in FINGER_SIDE]); yaw = deg(out * 1.6 + nose * 1.5) - 35   # car-side hand on the paint
    else:
        P = pb
    if 366 <= f < 373:                                                 # inspects the finger: clean
        Pr['arms'] = arms(r=FINGER_UP); e = 'squint'; yaw = deg(out * 1.6 + nose * 1.5) - 15
    if f >= 373:
        P = V(m) - nose * 0.62 + out * 0.42; P.z = 0; yaw = deg(V(m) - P) + 15
        Pr = dict(RR.idle((f % 48) / 48), lean=14, hip_dy=0.06)
        e = 'sniff' if (379 <= f < 383 or 391 <= f < 395) else 'deadpan'
        if 379 <= f < 383 or 391 <= f < 395: Pr['squash'] = 0.96
    swing = 10 * math.sin((f - 351) / 30 * 7.5) * math.exp(-0.8 * (f - 351) / 30)
    if f >= 402:
        kk = RR.aoxs(f - 402, 2, 2, 1, 3, -0.2, 0.15); Pr['arms'] = arms(r=mix(max(0, min(1.15, kk)), RR.default_arm(1), REACH))
        g = (f - 404) / 30.0
        if f >= 404: swing = 55 * math.sin(g * 9.0) * math.exp(-2.2 * g)                 # +2 after the flick: big swings, settling
        e = 'deadpan' if f < 408 else blink(f, 408, 'deadpan', 'angry')
    a = [R('girl', tuple(P), yaw, Pr, e, h=1.75)]
    hd = V(head(tuple(P), 1.75))
    if f < 373:
        cam = P + out * 1.6 + nose * 1.5 + V((0, 0, 0.85)); tgt = P + V((0, 0, 0.95)) + nose * 0.2; dof = None; lens = 22
        if f >= 366: tgt = tgt.lerp(hd, E_(f, 366, 370) * 0.6)
        cam = rotz(cam, P, -14 * seg(f, 352, 373)) + (hd - cam) * 0.2 * seg(f, 360, 373)   # leads her, pushes in
    else:
        mm = V(m); cam = mm + nose * lerp(0.8, 0.7, seg(f, 373, 418)) + out * 0.3 + V((0, 0, -0.12)); lens = 24
        tgt = (mm + V((0, 0, -0.22))).lerp(hd, 0.42); dof = tuple(mm + V((0, 0, -0.28))) if f < 388 else tuple(hd)
        if f >= 405: cam = cam.lerp(hd + nose * 0.95 + out * 0.1, 0.15 * E_(f, 405, 418))
        cam = rotz(cam, mm, lerp(10, -10, seg(f, 373, 418))); cam.z += 0.12 * seg(f, 373, 418)   # slow arc round the mirror: never stuck
    return look(cam, tgt, lens, lerp(2, -1, seg(f, 352, 418)), car=arr, actors=a, dof=dof,
                props={'fresh': (tuple(m), math.degrees(math.atan2(out.y, out.x)) + 90, swing)})


B3.SHOTS = B4.SHOTS = [
    ('s1_steal', s1, 'night', CUTS[0], CUTS[1], None),
    ('s2_times', s2, 'night', CUTS[1], CUTS[2], 'travel'),
    ('s3_gas', s3, 'night', CUTS[2], CUTS[3], 'dissolve'),
    ('s4_police', s4, 'day', CUTS[3], CUTS[4], 'dissolve'),
    ('s5_back', s5, 'day', CUTS[4], CUTS[5], 'travel'),
    ('s6_fresh', s6, 'day', CUTS[5], CUTS[6], 'cut'),
]
B3.TW = 0.4
def raw(i, t):                                             # shot functions get the frame number (exact A/X/O/S timing)
    nm, fn, st, t0, t1, tr = B3.SHOTS[i]
    return fn(min(max((t - t0) / (t1 - t0), 0), 1), t, int(round(t * FPS)))
B3.raw = raw


def state_at(f):
    """B3.state_at, but a travel blends the LOOK DIRECTION (not the target point), so the camera never tips onto the ground
    when its path crosses the target; eased ~12 frames in / out, switch at peak speed, small arc up and roll."""
    t = f / FPS; i = max(j for j, sh in enumerate(B3.SHOTS) if int(round(sh[3] * FPS)) <= f)
    s = B3.raw(i, t); b = None; TW = B3.TW
    if B3.SHOTS[i][5] == 'travel' and t < B3.SHOTS[i][3] + TW: b = i
    elif i + 1 < len(B3.SHOTS) and B3.SHOTS[i + 1][5] == 'travel' and t >= B3.SHOTS[i + 1][3] - TW: b = i + 1
    if b is not None:
        tb = B3.SHOTS[b][3]; A_ = B3.raw(b - 1, min(t, tb)); Z_ = B3.raw(b, max(t, tb)); k = ease((t - (tb - TW)) / (2 * TW))
        cam = Vector(lerpv(A_['cam'], Z_['cam'], k)); cam.z += math.sin(math.pi * k) * 0.5
        da = (Vector(A_['tgt']) - Vector(A_['cam'])).normalized(); dz = (Vector(Z_['tgt']) - Vector(Z_['cam'])).normalized()
        d = da.slerp(dz, k) if da.dot(dz) > -0.99 else da.lerp(dz, k).normalized()
        dist = lerp((Vector(A_['tgt']) - Vector(A_['cam'])).length, (Vector(Z_['tgt']) - Vector(Z_['cam'])).length, k)
        s['cam'] = tuple(cam); s['tgt'] = tuple(cam + d * dist); s['lens'] = lerp(A_['lens'], Z_['lens'], k)
        s['roll'] = lerp(A_.get('roll', 0), Z_.get('roll', 0), k) + 4 * math.sin(math.pi * k)
    BA.life(s, B3.SHOTS[i][0], t)
    for a in s['actors']: B3.move(a, t)
    return s, B3.SHOTS[i][0]
B3.state_at = state_at


# ------------------------------------------------------------------ build: doors, sparkles, all cores
BOX = dict(y=(-0.95, 0.35), z=(0.2, 0.98))
def split_doors(car):
    o = [c for c in car.children_recursive if c.type == 'MESH' and c.name.startswith('Object')][0]
    M = car.matrix_world.inverted() @ o.matrix_world
    def side(c):
        if BOX['y'][0] < c.y < BOX['y'][1] and BOX['z'][0] < c.z < BOX['z'][1]: return 'r' if c.x > 0.5 else 'l' if c.x < -0.5 else None
        return None
    bpy.context.view_layer.update()
    Mi = M.inverted(); Nm = M.to_3x3().transposed()                      # car -> mesh-local points / normals
    bm = bmesh.new(); bm.from_mesh(o.data)                              # slice along the door box first: clean straight door edges, no torn spikes
    for co, no in [((0, BOX['y'][0], 0), (0, 1, 0)), ((0, BOX['y'][1], 0), (0, 1, 0)), ((0, 0, BOX['z'][0]), (0, 0, 1)),
                   ((0, 0, BOX['z'][1]), (0, 0, 1)), ((0.5, 0, 0), (1, 0, 0)), ((-0.5, 0, 0), (1, 0, 0))]:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Mi @ Vector(co), plane_no=(Nm @ Vector(no)).normalized(), dist=1e-5)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    for sd in ('r', 'l'):
        d = o.copy(); d.data = o.data.copy(); d.name = f'door_{sd}'; bpy.context.collection.objects.link(d)
        bm = bmesh.new(); bm.from_mesh(d.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if side(M @ f.calc_center_median()) != sd], context='FACES'); bm.to_mesh(d.data); bm.free()
        h = bpy.data.objects.new(f'hinge_{sd}', None); bpy.context.collection.objects.link(h); h.parent = car
        h.location = (0.85 if sd == 'r' else -0.85, BOX['y'][0], BOX['z'][1]); bpy.context.view_layer.update()
        W = d.matrix_world.copy(); d.parent = h; d.matrix_parent_inverse.identity(); d.matrix_world = W; G[f'hinge_{sd}'] = h
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if side(M @ f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()


def make_sparkles(n=5):
    from PIL import Image, ImageDraw, ImageFilter
    p = os.path.join(CARDS, 'spark.png')
    if not os.path.exists(p):
        S = 256; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = S / 2
        d.polygon([(c, 4), (c + 18, c - 18), (S - 4, c), (c + 18, c + 18), (c, S - 4), (c - 18, c + 18), (4, c), (c - 18, c - 18)], fill=(255, 255, 255, 255))
        g = im.filter(ImageFilter.GaussianBlur(10)); im = Image.alpha_composite(g, im); im.save(p)
    img = bpy.data.images.load(p); mat = bpy.data.materials.new('spark'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 6
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(tx.outputs['Color'], em.inputs['Color']); nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    G['sparks'] = []
    for i in range(n):
        bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.data.materials.append(mat); o.hide_render = True
        cn = o.constraints.new('TRACK_TO'); cn.target = G['cam']; cn.track_axis = 'TRACK_Z'; cn.up_axis = 'UP_Y'; G['sparks'].append(o)


def build(which):
    sc = B4.build(which); G['which'] = which
    if G.get('car') is not None: split_doors(G['car']); snap_filler(G['car']); make_cabin(G['car'])
    make_sparkles(); make_jerrycan()
    sc.render.threads_mode = 'FIXED'; sc.render.threads = os.cpu_count()             # every core
    sc.render.use_persistent_data = True; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
    return sc


def make_cabin(car):
    """Two leather bucket seats + a dark tub inside the cabin, so an open door shows a real interior, not a black hole."""
    lea = bpy.data.materials.new('cab_leather'); lea.use_nodes = True; b = lea.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.32, 0.07, 0.05, 1); b.inputs['Roughness'].default_value = 0.45
    tub = bpy.data.materials.new('cab_tub'); tub.use_nodes = True; b = tub.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.05, 0.05, 0.06, 1); b.inputs['Roughness'].default_value = 0.6
    def piece(loc, sz, m, rx=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); c = bpy.context.object; c.data.materials.append(m)
        md = c.modifiers.new('b', 'BEVEL'); md.width = min(sz) * 0.3; md.segments = 4
        c.parent = car; c.location = loc; c.scale = sz; c.rotation_euler.x = math.radians(rx); return c
    for sx in (-1, 1):
        piece((sx * 0.36, 0.32, 0.62), (0.46, 0.14, 0.7), lea, -12)      # seat back (behind the driver card at y -0.15)
        if sx < 0: piece((-0.36, 0.14, 0.28), (0.46, 0.26, 0.12), lea)   # passenger cushion
    # no driver cushion: any block under him hides his legs from some camera angle; the seat back says 'seat'
    L = bpy.data.lights.new('cab_lamp', 'POINT'); L.energy = 7; L.color = (1.0, 0.85, 0.65); L.shadow_soft_size = 0.7
    lo = bpy.data.objects.new('cab_lamp', L); bpy.context.collection.objects.link(lo); lo.parent = car; lo.location = (0, -0.5, 0.85)   # warm dome light: the cabin + the seated thief read at night
    piece((0, -0.1, 0.01), (1.3, 1.3, 0.1), tub);   # footwell floor low: his legs + feet show
    piece((0, 0.52, 0.55), (1.3, 0.06, 0.6), tub)   # floor tub + rear bulkhead


def snap_filler(car):
    """Raycast the real body so the filler (and the nozzle in it) sits ON the paint, not floating beside it."""
    o = [c for c in car.children_recursive if c.type == 'MESH' and c.name.startswith('Object')][0]
    M = (car.matrix_world.inverted() @ o.matrix_world).inverted()       # car-local -> mesh-local
    fx, fy, fz = B3.FILL; org = M @ Vector((-2.5, fy, fz)); dr = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    ok, loc, nrm, idx = o.ray_cast(org, dr)
    if ok:
        hx = (M.inverted() @ loc).x; B3.FILL = (hx - 0.01, fy, fz); print('filler snapped: x', round(fx, 3), '->', round(hx, 3))


JERRY_L = (-2.0, 1.45)        # car-local spot of the red jerry can the thief brought (hose runs into it)
def make_jerrycan():
    """Red steel jerry can (rounded box, X-pressings, handle bar, cap): the hose end plugs into its cap."""
    mat = bpy.data.materials.new('jerry'); mat.use_nodes = True; b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.62, 0.05, 0.03, 1); b.inputs['Roughness'].default_value = 0.35; b.inputs['Metallic'].default_value = 0.4
    blk = bpy.data.materials.new('jerry_k'); blk.use_nodes = True; blk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1)
    root = bpy.data.objects.new('jerry', None); bpy.context.collection.objects.link(root)
    def cube(loc, sz, m, bev=0.0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); c = bpy.context.object; c.scale = sz; c.data.materials.append(m); c.parent = root
        if bev: md = c.modifiers.new('b', 'BEVEL'); md.width = bev; md.segments = 3
        return c
    cube((0, 0, 0.22), (0.17, 0.34, 0.44), mat, 0.03)                       # body
    for sx in (-1, 1):
        x = cube((sx * 0.087, 0, 0.22), (0.01, 0.26, 0.04), mat, 0.004); x.rotation_euler.x = math.radians(38)   # X pressing
        x = cube((sx * 0.087, 0, 0.22), (0.01, 0.26, 0.04), mat, 0.004); x.rotation_euler.x = math.radians(-38)
    cube((0, -0.02, 0.47), (0.05, 0.22, 0.035), mat, 0.01)                   # handle bar
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.05, location=(0, 0.13, 0.465)); c = bpy.context.object; c.data.materials.append(blk); c.parent = root
    G['jerry'] = root; root.hide_render = True
    for c in root.children: c.hide_render = True


def hose_to_can(hp):
    """Hose from the nozzle grip hp: drops in a slack loop that stays ABOVE the floor and plugs into the can's cap."""
    out, nose = car_axes(AROT); cap = Vector(to_world(CAR, AROT, *JERRY_L)) + Vector((0, 0, 0.49))
    sp = G['hose'].data.splines[0]
    if len(sp.bezier_points) < 4: sp.bezier_points.add(4 - len(sp.bezier_points))
    low = hp.lerp(cap, 0.5); low.z = max(0.06, min(hp.z, cap.z) - 0.6 * (hp - cap).length)
    pts = [hp, hp + out * 0.12 + Vector((0, 0, -0.32)), low, cap]
    for p, v in zip(sp.bezier_points, pts): p.co = v; p.handle_left_type = p.handle_right_type = 'AUTO'


_place_nozzle0 = B3.place_nozzle
def jerry_pos(): return Vector(to_world(CAR, AROT, *JERRY_L))
def place_nozzle(on):
    """night: the thief's red jerry can always stands by the spot, the nozzle resting on it ('rest'); s3 moves it into the
    filler ('filler', his hand pinned on it) or into his hand ('hand', placed in apply)."""
    mode = G.get('noz_mode') or ('rest' if G.get('which') == 'night' else None)
    if mode is True: mode = 'filler'
    j = G.get('jerry')
    if j is not None:
        for c in [j] + list(j.children): c.hide_render = not mode
        j.location = jerry_pos(); j.rotation_euler.z = AROT
    if not mode or G.get('nozzle') is None: _place_nozzle0(False); return
    _place_nozzle0(True)
    if G.get('fuel_lamp') is not None: G['fuel_lamp'].hide_render = G.get('noz_mode') is None
    out, nose = car_axes(AROT); sc_ = NOZ_SC; r = G['nozzle']
    if mode == 'rest':                                             # lying on the can's top, spout toward the cap
        r.location = jerry_pos() + Vector((0, 0, 0.5 + 1.6 * sc_)) - out * (1.2 * sc_); r.rotation_euler = (0, 0, math.atan2(out.y, out.x))
        bpy.context.view_layer.update()
    hp = r.location + out * (2.45 * sc_) + Vector((0, 0, -1.6 * sc_)); hose_to_can(hp)
B3.place_nozzle = place_nozzle


def hand_world(i, a):
    hu = B4.hand_uv(a)
    if hu is None: return None
    card = G['cards'][i]; bpy.context.view_layer.update(); u, vh = hu
    return card, card.matrix_world @ Vector((0.5 - u, 0.0, vh))


CRANE_HIDE = ('outdoor_table_chair_set_01', 'horse_statue_01.001', 'Cube.676', 'Cube.677', 'Cube.678')


def apply(sc, s):
    for a in s['actors']:
        if a['pose'].get('prop') == 'nozzle': a['_noz'] = True
    G['noz_mode'] = s.get('nozzle')
    B4.apply(sc, s)
    for c in G.get('cards', []): c.visible_glossy = False      # no mirror ghosts of the cast in the paint
    hide = set(s.get('hide', ()))                              # set pieces the crane passes right over (never seen whole)
    for o in sc.objects:
        if o.name.startswith(CRANE_HIDE): o.hide_render = o.name.startswith(tuple(hide))
    car = G.get('car')
    if car is not None:
        car.rotation_euler.x = math.radians(s.get('pitch', 0.0))
        for sd in ('r', 'l'):
            h = G.get(f'hinge_{sd}'); k = s.get('doors', {}).get(sd, 0.0); ang = 55 * k
            if h is not None: h.rotation_euler = (math.radians(ang * 0.7), 0, math.radians(-ang * 0.8 if sd == 'r' else ang * 0.8))
    for i, a in enumerate(s['actors']):                         # pin a drawn hand onto a world point (shift the card sideways)
        if '_pin' in a and '_ph' in a:
            hw = hand_world(i, a)
            if hw:
                card, loc = hw; dlt = Vector(a['_pin']) - loc; card.location.x += dlt.x; card.location.y += dlt.y
        if a.get('_noz') and '_ph' in a and G.get('nozzle') is not None:          # the REAL nozzle in his hand, spinning about the grip
            hw = hand_world(i, a)
            if hw:
                card, loc = hw; out, nose = car_axes(AROT); yaw = math.atan2(out.y, out.x) + math.radians(s.get('spin', 0.0))
                r = G['nozzle']; off = Vector((math.cos(yaw), math.sin(yaw), 0)) * (2.45 * NOZ_SC) + Vector((0, 0, -1.6 * NOZ_SC))
                r.location = loc - off; r.rotation_euler = (0, 0, yaw); bpy.context.view_layer.update()
                n = Vector(to_world(CAR, AROT, *B3.FILL)); hp0 = n + out * (4.65 * NOZ_SC) + Vector((0, 0, 0.02 - 1.6 * NOZ_SC))
                hose_to_can(loc)
    sp = s.get('sparks', [])
    for j, o in enumerate(G.get('sparks', [])):
        if j < len(sp): o.location = sp[j][0]; o.scale = (sp[j][1],) * 3; o.hide_render = False
        else: o.hide_render = True
    c = G['cam'].data
    if s.get('dof'): c.dof.use_dof = True; c.dof.focus_distance = (Vector(s['dof']) - Vector(s['cam'])).length; c.dof.aperture_fstop = 2.0
    else: c.dof.use_dof = False


def main():
    import time
    a = sys.argv[1:]; rng = None; pre = '--pre' in a; pre2 = '--pre2' in a
    a = [x for x in a if x not in ('--pre', '--pre2')]
    if '--range' in a: i = a.index('--range'); rng = (int(a[i + 1]), int(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--frames' in a: i = a.index('--frames'); only = [int(x) for x in a[i + 1].split(',')]; a = a[:i] + a[i + 2:]
    else: only = None
    which = a[0]; out_dir = os.path.join(B3.FR, 'pre') if pre else os.path.join(B3.FR, 'pre2') if pre2 else B3.FR; os.makedirs(out_dir, exist_ok=True)
    if pre: frames = list(range(FC[3] - DISS, FC[3]))
    elif pre2: frames = list(range(FC[2] - DISS, FC[2]))
    else: frames = [f for (nm, fn, st, t0, t1, tr) in B3.SHOTS if st == which for f in range(int(round(t0 * FPS)), int(round(t1 * FPS)))]
    if rng: frames = [f for f in frames if rng[0] <= f < rng[1]]
    if only: frames = [f for f in frames if f in only]
    frames = [f for f in frames if not os.path.exists(os.path.join(out_dir, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build(which); t0 = time.time()
    for n, f in enumerate(frames):
        if pre:                                                 # shot 4 held on its first frame (camera still in the dissolve)
            s = s4(0, CUTS[3], FC[3]); nm = 'pre'; BA.life(s, 's4_police', CUTS[3])
        elif pre2:                                              # shot 3 held on its first frame
            s = s3(0, CUTS[2], FC[2]); nm = 'pre2'; BA.life(s, 's3_gas', CUTS[2])
        else:
            s, nm = B3.state_at(f)
        s['_t'] = f / 30.0; apply(sc, s)
        sc.render.filepath = os.path.join(out_dir, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        if n % 10 == 0: print(f'frame {f} shot {nm} {n + 1}/{len(frames)} {(time.time() - t0) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

"""Bugatti full v5: shots 7-28 (13.95-63.03 s). Direction: rio_clips/bugatti_scene/DIRECTION_full_v5.md.
Same approved style as the six-shot test (bugatti_anim5): Ricks-style rig cast on camera-facing cards, approved v4/v5 sets.
Part 1 = shots 7-11 (frames 418-741).
Usage: python bugatti_full5.py SET [--range A B] [--frames a,b] [--pre SHOT]
  SET = night | day | morning ; --pre SHOT renders the 8 dissolve pre-roll frames of that shot (its first frame, held) into FR/preNN.
Frames -> scratchpad/bug5 (same folder as the test)."""
import os, sys, math
os.environ.setdefault('B3FR', '/tmp/claude-0/s/543218172822/scratchpad/bug5')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bugatti_anim5 as B5
from bugatti_anim5 import (bpy, Vector, B3, B4, BA, G, RR, E, R, V, arms, mix, deg, look, seg, E_, blink, head, rotz, orbit, car_at, outx,
                           nose_of, to_world, car_axes, car_in, CAR, CROT, AROT, OUT_ARMS, HOLD_LOW, CUP_UP, SALUTE, SEAT_LEGS, SEAT_H,
                           SEAT_Z, FPS, ease, lerp)

E.setdefault('sleepy', dict(eyes='half', brow=0.02, tilt=0.0, mouth='line', look=0.0))
E.setdefault('yawn', dict(eyes='closed', brow=0.03, tilt=0.0, mouth='o', look=0.0))

def F(t): return int(round(t * FPS))
CUTS2 = [13.95, 16.30, 18.25, 21.07, 22.70, 24.70]
FC2 = [F(c) for c in CUTS2]                                   # 418 489 548 632 681 741
GATE_Y = B4.GATE_Y
CLOCK = V((0.0, -1.99, 3.62)); CLOCK_R = 0.5                 # on the pavilion wall, between the door arch and the balcony
TIP = [(0.42, -0.1, 0.12), (0.14, -0.7, 0.14)]               # hand on the beanie (tip it)
ARMS_UP = {s: [(s * 0.3, -0.36, 0.06), (s * 0.34, -0.78, 0.08)] for s in (1, -1)}     # stretch: both arms straight up
FOLD = {1: [(0.3, 0.3, 0.3), (-0.08, 0.36, 0.42)], -1: [(-0.3, 0.32, 0.32), (0.06, 0.4, 0.44)]}   # arms crossed
PRESENT = [(0.42, 0.18, 0.12), (0.78, 0.2, 0.2)]             # "ta-da" arm out to the gate
REMOTE_UP = [(0.34, 0.1, 0.3), (0.32, -0.16, 0.5)]           # remote held up beside the face
REMOTE_PRESS = [(0.38, 0.14, 0.3), (0.42, -0.04, 0.6)]       # arm out toward the gate, thumb press


def clock_at(f, h0, h1, f0, f1, tick=None):
    """Clock time (hours): spins h0 -> h1 over f0..f1, the minute hand snaps onto the hour with a small overshoot."""
    k = E_(f, f0, f1); h = h0 + (h1 - h0) * k
    if tick is not None and f >= tick: h = h1 + 0.012 * RR.aoxs(f - tick, 0, 1, 1, 2, 0, 1.0)
    return h


def dust(c, f0, f, n=16, r=1.7):
    """Dust puff (Ricks 'poof'): n small tan puffs burst out along the car footprint, swell, drift up and shrink away (16 frames)."""
    out = []; q = (f - f0) / 16.0
    if not (0 <= q <= 1): return out
    cx, cy = c; ax, ay = math.cos(AROT + math.pi / 2), math.sin(AROT + math.pi / 2)             # along the car
    for i in range(n):
        along = (i / (n - 1) - 0.5) * 4.2; side = (0.9 if i % 2 else -0.9) * (0.6 + 0.4 * ease(min(1, q * 1.5)))
        sx, sy = -ay, ax
        p = (cx + ax * along + sx * side, cy + ay * along + sy * side, 0.2 + 0.25 * (i % 3) + 0.6 * q)
        out.append((p, (0.32 + 0.1 * ((i * 7) % 3)) * math.sin(math.pi * min(1, q * 1.15)) + 0.01))
    return out


def aim(cam, tA, tB, k):
    """Target that turns the LOOK DIRECTION from tA to tB (slerp), so a pan never dips onto the ground halfway."""
    da = (tA - cam); db = (tB - cam); la, lb = da.length, db.length; da.normalize(); db.normalize()
    d = da.slerp(db, k) if da.dot(db) > -0.99 else da.lerp(db, k).normalized()
    return cam + d * lerp(la, lb, k)


def to_cam(P, cam, off=35.0): return deg(V((cam[0] - P[0], cam[1] - P[1], 0))) + off     # yaw: faces the camera, turned `off` degrees (3/4)


# ------------------------------------------------------------------ SHOT 7 (morning): yawn, stretch, sip; the clock clicks 7; the car pops away
P7a, P7b = V((0.7, -2.9, 0)), V((1.9, -6.2, 0))
S7CAM = V((6.3, -11.0, 1.25))                                   # side-on: her on the right, the parking spot on the left
def s7(u, t, f):
    m = E_(f, 418, 446); P = P7a.lerp(P7b, m); fwd = deg(P7b - P7a); spot = V((CAR[0], CAR[1], 0))
    hd = V(head(tuple(P), 1.75)); hd7 = V(head(tuple(P7b), 1.75))
    # camera: low in front as she walks out -> tilts up + zooms onto the clock (clicks 7) -> swings side-on (her + the car) -> push as it vanishes
    c0 = V((2.9, -8.6, 1.05)).lerp(V((2.7, -8.9, 1.0)), seg(f, 418, 448)); c0 = rotz(c0, hd7, -14 * seg(f, 418, 462))
    t0 = V((0.5, -2.4, 2.6)).lerp(hd + V((0, 0, 0.3)), E_(f, 418, 440))
    tc = CLOCK.lerp(hd7 + V((0, 0, 0.1)), 0.42)                                        # clock AND her whole face in frame (never half a head)
    k1 = E_(f, 446, 456) * (1 - E_(f, 460, 468)); tgt = aim(c0, t0, tc, k1); lens = lerp(22, 28, k1)
    cam = c0; mid = hd7 * 0.58 + spot * 0.42 + V((0, 0, 0.05))
    if f >= 460:
        k2 = E_(f, 460, 472); cs = S7CAM + (mid - S7CAM) * 0.2 * seg(f, 460, 472) + (hd7 - S7CAM) * 0.3 * E_(f, 474, 488); cs = rotz(cs, mid, 8 * seg(f, 460, 488))
        mid2 = mid.lerp(hd7 + V((0, 0, -0.25)), 0.55 * E_(f, 474, 488))                 # the push ends on her shocked face, the empty spot behind
        cam = c0.lerp(cs, k2); tgt = aim(cam, tgt, mid2, k2)
    # the girl
    Pr = RR.walk(((f - 418) % 14) / 14) if f < 446 else RR.idle((f % 48) / 48)
    yaw = fwd; e = 'sleepy'; Pr['arms'] = arms(r=HOLD_LOW)
    if 420 <= f < 432: e = 'yawn'
    if 432 <= f < 446:                                                                   # stretch: A dip 2, X up 5, O 2, S 4
        kk = RR.aoxs(f - 432, 2, 5, 2, 4, -0.2, 0.1); k = max(0.0, min(1.0, kk))
        Pr['arms'] = arms(r=mix(k, HOLD_LOW, ARMS_UP[1]), l=mix(k, RR.default_arm(-1), ARMS_UP[-1])); Pr['squash'] = 1 + 0.05 * kk; e = 'closed'
    if 446 <= f < 472:                                                                   # sips while the clock clicks
        k = math.sin(math.pi * seg(f, 448, 462)); Pr['arms'] = arms(r=mix(k, HOLD_LOW, CUP_UP)); e = 'sniff' if 452 <= f < 458 else 'happy'
        yaw = fwd + (to_cam(P, cam, 30) - fwd) * E_(f, 446, 452)
    if f >= 472:                                                                         # +2 after the pop: jolt, eyes huge, 3/4 between us and the spot
        kk = RR.aoxs(f - 474, 2, 3, 2, 5, -0.25, 0.1) if f >= 474 else 0.0
        Pr['squash'] = 1 + 0.06 * kk; Pr['air'] = 0.03 * max(0.0, kk); e = 'happy' if f < 474 else 'shocked'
        yaw = to_cam(P, cam, 30) + (to_cam(P, cam, 55) - to_cam(P, cam, 30)) * E_(f, 474, 479)
        k = E_(f, 474, 478); Pr['arms'] = arms(r=mix(k, HOLD_LOW, [(0.36, 0.1, 0.2), (0.5, -0.1, 0.3)]), l=mix(k, RR.default_arm(-1), [(-0.36, 0.1, 0.2), (-0.5, -0.1, 0.3)]))
    car = dict(P=CAR, rot=AROT) if f < 472 else None                                    # "vanished": dust puff, the car is gone
    a = [R('girl', tuple(P), yaw, Pr, e, h=1.75, prop='cup')]
    return look(cam, tgt, lens, lerp(-2, 2, seg(f, 418, 488)), car=car, actors=a, clock=clock_at(f, 6.93, 7.0, 440, 454, tick=455),
                dust=dust((CAR[0], CAR[1]), 470, f), hide=('outdoor_table_chair_set_01',))


# ------------------------------------------------------------------ SHOT 8 (night): the clock spins to 8, the car rolls in, door up, he tips his beanie
def s8(u, t, f):
    car = car_in(t, 16.95, 17.62) if f < F(17.62) else dict(P=CAR, rot=AROT)
    pitch = -1.6 * math.sin(math.pi * seg(f, 528, 534)) if 528 <= f < 534 else 0.0      # nose dips as it stops, rocks back
    ox = outx(AROT); nz = nose_of(AROT); seat = V(car_at(dict(P=CAR, rot=AROT), 0.34, -0.15))
    door = RR.aoxs(f - 531, 0, 5, 2, 3, 0, 0.1) if f >= 531 else 0.0
    actors = []
    if f >= 531:
        P = (seat.x, seat.y, SEAT_Z + 0.1); Pr = dict(RR.idle((f % 48) / 48), legs=SEAT_LEGS)
        kk = max(0.0, RR.aoxs(f - 535, 2, 4, 2, 4, -0.2, 0.12)) if f >= 535 else 0.0      # tips the beanie on "back"
        Pr['arms'] = arms(r=mix(kk, RR.default_arm(1), TIP), l=[(-0.32, 0.28, 0.28), (-0.3, 0.3, 0.58)])
        if f >= 537: Pr['head_dy'] = -0.02 * math.sin(math.pi * seg(f, 537, 543))
        e = 'confident' if f < 539 else blink(f, 539, 'confident', 'winky')
        actors = [R('thief', P, deg(ox) + 25, Pr, e, h=SEAT_H)] if door > 0.35 else []
    # camera: in front of the door, up on the clock (spins 7 -> 8); pans down onto the headlights coming in; cranes down to the driver door
    sh = V(head((seat.x, seat.y, SEAT_Z), SEAT_H))
    c0 = V((-1.6, -6.2, 1.6)).lerp(V((-2.2, -6.6, 1.5)), seg(f, 489, 512))
    c2 = sh + ox * 2.0 - nz * 0.8 + V((0, 0, -0.2)); c2 = rotz(c2, sh, -10 * seg(f, 528, 547))   # rear quarter: the door rises away from us
    cp = V((car['P'][0], car['P'][1], 0.7))
    k1 = E_(f, 505, 516); k2 = E_(f, 524, 540)
    tgt = aim(c0, CLOCK + V((0, 0, -0.1)), cp, k1)
    cam = c0.lerp(c2, k2); tgt = aim(cam, tgt, sh + V((0, 0, -0.08)), k2)
    return look(cam, tgt, lerp(lerp(34, 22, k1), 26, k2), lerp(3, -1, seg(f, 489, 547)), car=car, actors=actors, doors=dict(r=door), pitch=pitch,
                clock=clock_at(f, 7.0, 8.0, 490, 504, tick=505), hide=('outdoor_table_chair_set_01',), jerry=False)


# ------------------------------------------------------------------ SHOT 9 (day): she walks along inside the gate, ta-da, it slides shut behind her (clang), arms folded
P9a, P9b = V((-1.6, -14.0, 0)), V((1.4, -14.0, 0))
def gate9(f):
    if f < 600: return 1.0
    if f < 620: return 1 - ease(seg(f, 600, 620))
    return -0.025 * math.sin(math.pi * seg(f, 620, 626))                          # clang: overshoots into the stop, settles
def s9(u, t, f):
    m = E_(f, 548, 574); P = P9a.lerp(P9b, m); fwd = deg(P9b - P9a)
    hd = V(head(tuple(P), 1.75))
    # camera: tracks beside her (gate behind her), then pulls back + rises to frame the gate sliding shut, ends pushing on her 3/4
    cam = V((P.x + 1.9, -12.0, 1.2)); cam = cam.lerp(V((P9b.x + 3.3, -10.4, 1.6)), E_(f, 590, 612)).lerp(V((P9b.x + 1.7, -12.1, 1.3)), E_(f, 616, 632))   # close: she reads big
    cam = rotz(cam, hd, 14 * seg(f, 548, 632)) + (hd - V((0, 0, 0.3)) - cam) * 0.15 * E_(f, 572, 596)   # keeps arcing + pushes while she presents
    gx = 2.2 + 4.9 * max(0.0, gate9(f))
    tgt = hd.lerp(V((lerp(gx, 2.2, 0.5), GATE_Y, 1.4)), 0.22 * E_(f, 592, 606) * (1 - E_(f, 618, 630))) + V((0, 0, -0.3))
    Pr = RR.walk(((f - 548) % 14) / 14) if f < 574 else RR.idle((f % 48) / 48)
    yaw = fwd; e = 'happy'
    if f >= 574: yaw = fwd + (to_cam(P, cam, 25) - fwd) * E_(f, 574, 580)
    if 580 <= f < 606:                                                              # "$50,000": presents the gate (A 3, X 4, O 2, S)
        kk = RR.aoxs(f - 580, 3, 4, 2, 6, -0.2, 0.1); Pr['arms'] = arms(l=mix(max(0, min(1, kk)), RR.default_arm(-1), [(-x, y, z) for x, y, z in PRESENT])); e = 'proud'
    if 606 <= f < 622: Pr['arms'] = arms(l=mix(1 - E_(f, 606, 612), RR.default_arm(-1), [(-x, y, z) for x, y, z in PRESENT])); e = 'proud'
    if f >= 622:                                                                    # clang +2: folds her arms, smug
        k = E_(f, 622, 628); Pr['arms'] = arms(r=mix(k, RR.default_arm(1), FOLD[1]), l=mix(k, RR.default_arm(-1), FOLD[-1])); e = blink(f, 623, 'proud', 'smug')
        Pr['squash'] = 1 - 0.03 * math.sin(math.pi * seg(f, 622, 626))
    a = [R('girl', tuple(P), yaw, Pr, e, h=1.75)]
    return look(cam, tgt, 22, lerp(-2, 1.5, seg(f, 548, 632)), car=dict(P=CAR, rot=AROT), actors=a, gate=gate9(f))



# ------------------------------------------------------------------ SHOT 10 (day, "by morning"): outside the gate he shows the remote, clicks, it opens behind him
P10 = V((6.4, GATE_Y - 1.5, 0))
def s10(u, t, f):
    Pr = RR.idle((f % 48) / 48); e = 'confident'; Pr['arms'] = arms(r=RR.default_arm(1))
    fob = None
    if f >= 640:
        kk = RR.aoxs(f - 640, 3, 5, 2, 4, -0.2, 0.1); Pr['arms'] = arms(r=mix(max(0, min(1, kk)), RR.default_arm(1), REMOTE_UP)); fob = 'keyfob'
    if f >= 660:                                                                    # press without looking: A pull 2, X 2 toward the gate
        kk = RR.aoxs(f - 660, 2, 2, 1, 3, -0.3, 0.1); Pr['arms'] = arms(r=mix(max(0, min(1, kk)), REMOTE_UP, REMOTE_PRESS))
        e = blink(f, 662, 'confident', 'smug')
    gate = 0.0 if f < 664 else ease(seg(f, 664, 690))
    yaw = deg(V((2.2, GATE_Y, 0)) - P10) + 55                                       # 3/4 to the road camera, gate on his right
    a = [R('thief', tuple(P10), yaw, Pr, e, h=1.7, prop=fob)]
    hd = V(head(tuple(P10)))
    c0 = hd + V((1.6, -3.4, -0.25)); c1 = hd + V((0.7, -2.7, -0.3))
    cam = rotz(c0.lerp(c1, E_(f, 633, 681)), hd, -14 * seg(f, 633, 681)); tgt = hd.lerp(V((3.6, GATE_Y, 1.2)), 0.1 + 0.1 * E_(f, 664, 681)) + V((0, 0, -0.25))   # he stays whole in frame
    return look(cam, tgt, 22, lerp(2, -2, seg(f, 633, 681)), car=dict(P=CAR, rot=AROT), actors=a, gate=gate)


# ------------------------------------------------------------------ SHOT 11 (day): she checks round, hides the tracker under the sill, LED blinks, sly grin
def s11(u, t, f):
    ox = outx(AROT); nz = nose_of(AROT)
    trk = V(to_world(CAR, AROT, 1.12, 0.35, 0.16))
    Pg = V(car_at(dict(P=CAR, rot=AROT), 1.9, 2.0)); hd = V(head(tuple(Pg), 1.75))
    # camera (outside her, the car behind her): medium on her looking round -> macro on the tracker (LED blinks) -> back up to her sly grin
    cA = hd + ox * 2.2 + nz * -0.9 + V((0, 0, -0.35)); gA = hd + V((0, 0, -0.35))
    cB = trk + ox * 0.6 + nz * 0.4 + V((0, 0, 0.12)); gB = trk
    cC = hd + ox * 1.6 + nz * -0.5 + V((0, 0, -0.3)); gC = hd + V((0, 0, -0.15))
    kb = 1.0 if f >= 703 else 0.0; kc = 1.0 if f >= 725 else 0.0                # hard insert cuts (just before "GPS" and "in the car"): never fly through her or the car
    cA = rotz(cA, hd, 16 * seg(f, 682, 703)) + (hd - cA) * 0.15 * seg(f, 682, 703); cC = rotz(cC, hd, -12 * seg(f, 725, 741)) + (hd - cC) * 0.15 * seg(f, 725, 741)
    cam = cA.lerp(cB, kb).lerp(cC, kc); tgt = aim(cam, aim(cam, gA, gB, kb), gC, kc)
    if 703 <= f < 725: cam = cam + (trk - cam) * 0.3 * seg(f, 703, 725)          # slow push on the blinking LED
    lens = lerp(lerp(22, 40, kb), 22, kc)
    Pr = RR.idle((f % 48) / 48)
    if f < 690: e = 'sus_l' if f < 686 else 'sus_r'; yaw = to_cam(Pg, cam, 45 if f < 686 else -40)    # looks left, right: nobody
    else: e = blink(f, 728, 'suspicious', 'sly') if f >= 728 else 'suspicious'; yaw = to_cam(Pg, cam, 35)
    if 690 <= f < 706:                                                              # bends, tucks it under the sill: A 2, X 4, O 2, S
        kk = RR.aoxs(f - 690, 2, 4, 2, 4, -0.2, 0.1); Pr['arms'] = arms(l=mix(max(0, min(1, kk)), RR.default_arm(-1), [(-0.3, 0.36, 0.3), (-0.3, 0.74, 0.5)]))
        Pr['lean'] = 10 * max(0, min(1, kk))
    if f >= 728: Pr['arms'] = arms(r=FOLD[1], l=FOLD[-1])
    a = [R('girl', tuple(Pg), yaw, Pr, e, h=1.75)]
    return look(cam, tgt, lens, lerp(-3, 3, seg(f, 682, 741)), car=dict(P=CAR, rot=AROT), actors=a, gate=ease(seg(f, 664, 690)),   # he just opened it: stays open
                props={'tracker': (tuple(trk), math.degrees(AROT))} if f >= 703 else {}, led=1.0 if (f // 8) % 2 == 0 else 0.1,
                dof=tuple(trk) if 703 <= f < 725 else None)



SHOTS2 = [
    ('s7_vanish', s7, 'morning', CUTS2[0], CUTS2[1], 'dissolve'),
    ('s8_back8', s8, 'night', CUTS2[1], CUTS2[2], 'dissolve'),
    ('s9_gate', s9, 'day', CUTS2[2], CUTS2[3], 'dissolve'),
    ('s10_remote', s10, 'day', CUTS2[3], CUTS2[4], 'dissolve'),
    ('s11_gps', s11, 'day', CUTS2[4], CUTS2[5], 'dissolve'),
]
B3.SHOTS = B4.SHOTS = B5.B3.SHOTS + SHOTS2
CRANE = {}                                                       # travels that cross the gate wall: crane up and OVER it (never through a pillar)
_state5 = B3.state_at
def state_at(f):
    s, nm = _state5(f); t = f / FPS
    for j, sh in enumerate(B3.SHOTS):
        h = CRANE.get(sh[0])
        if h and sh[5] == 'travel' and abs(t - sh[3]) < B3.TW:
            k = ease((t - (sh[3] - B3.TW)) / (2 * B3.TW)); b = h * math.sin(math.pi * k)
            c = V(s['cam']); g = V(s['tgt']); s['cam'] = (c.x, c.y, c.z + b); s['tgt'] = (g.x, g.y, g.z + 0.45 * b)
    return s, nm
B3.state_at = state_at


# ------------------------------------------------------------------ build: the wall clock (hands only, no numbers) + dust puff balls
def make_clock():
    m_face = B4.flat('clock_face', (0.95, 0.93, 0.86), 0.5); m_rim = B4.flat('clock_rim', (0.75, 0.56, 0.2), 0.3, metal=1.0)
    m_hand = B4.flat('clock_hand', (0.05, 0.05, 0.06), 0.4)
    bpy.ops.mesh.primitive_cylinder_add(radius=CLOCK_R, depth=0.05, location=CLOCK, rotation=(math.radians(90), 0, 0)); fc = bpy.context.object; fc.data.materials.append(m_face)
    bpy.ops.mesh.primitive_torus_add(major_radius=CLOCK_R, minor_radius=0.04, location=CLOCK - V((0, 0.03, 0)), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(m_rim)
    for i in range(12):                                                         # tick marks only (no numbers)
        a = math.radians(30 * i); L = 0.1 if i % 3 == 0 else 0.055
        p = CLOCK + V((math.sin(a) * (CLOCK_R - 0.06), -0.03, math.cos(a) * (CLOCK_R - 0.06)))
        bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=(0, a, 0)); o = bpy.context.object; o.scale = (0.018, 0.01, L); o.data.materials.append(m_hand)
    for nm, L, w in (('clock_h', 0.27, 0.04), ('clock_m', 0.41, 0.028)):
        piv = bpy.data.objects.new(nm, None); bpy.context.collection.objects.link(piv); piv.location = CLOCK - V((0, 0.045, 0))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.parent = piv; o.location = (0, 0, L / 2 - 0.03); o.scale = (w, 0.012, L)
        o.data.materials.append(m_hand); G[nm] = piv
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=CLOCK - V((0, 0.06, 0))); bpy.context.object.data.materials.append(m_rim)
    if G.get('which') == 'night':                                             # night: a small warm lamp so the clock reads
        bpy.ops.object.light_add(type='POINT', location=CLOCK - V((0, 1.2, -0.6))); L = bpy.context.object.data; L.energy = 40; L.color = (1, 0.8, 0.55); L.shadow_soft_size = 0.5


def make_dust(n=16):
    m = B4.flat('dust', (0.78, 0.7, 0.58), 0.95); G['dust'] = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -50)); o = bpy.context.object
        o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.hide_render = True; G['dust'].append(o)


def build(which):
    sc = B5.build(which)
    if which in ('night', 'morning', 'day'): make_clock()
    make_dust()
    return sc


def apply(sc, s):
    B5.apply(sc, s)
    if s.get('jerry') is False and G.get('jerry') is not None:          # the thief took his can home: no can / nozzle / hose
        for c in [G['jerry']] + list(G['jerry'].children_recursive): c.hide_render = True
        B5._place_nozzle0(False)
    h = s.get('clock')
    if h is not None and G.get('clock_h') is not None:
        G['clock_h'].rotation_euler = (0, math.radians((h % 12) / 12 * 360), 0)
        G['clock_m'].rotation_euler = (0, math.radians((h % 1) * 360), 0)
    d = s.get('dust', [])
    for j, o in enumerate(G.get('dust', [])):
        if j < len(d): o.location = d[j][0]; o.scale = (d[j][1],) * 3; o.hide_render = False
        else: o.hide_render = True


def main():
    import time
    a = sys.argv[1:]; rng = None; only = None; pre = None
    if '--pre' in a: i = a.index('--pre'); pre = int(a[i + 1]); a = a[:i] + a[i + 2:]
    if '--range' in a: i = a.index('--range'); rng = (int(a[i + 1]), int(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--frames' in a: i = a.index('--frames'); only = [int(x) for x in a[i + 1].split(',')]; a = a[:i] + a[i + 2:]
    which = a[0]
    shots = {int(nm.split('_')[0][1:]): (nm, fn, st, t0, t1, tr) for (nm, fn, st, t0, t1, tr) in B3.SHOTS}
    if pre:
        nm, fn, st, t0, t1, tr = shots[pre]; f0 = F(t0); out_dir = os.path.join(B3.FR, f'pre{pre:02d}'); frames = list(range(f0 - B5.DISS, f0))
    else:
        out_dir = B3.FR
        frames = [f for (nm, fn, st, t0, t1, tr) in SHOTS2 if st == which for f in range(F(t0), F(t1))]
    os.makedirs(out_dir, exist_ok=True)
    if rng: frames = [f for f in frames if rng[0] <= f < rng[1]]
    if only: frames = [f for f in frames if f in only]
    frames = [f for f in frames if not os.path.exists(os.path.join(out_dir, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build(which); t0_ = time.time()
    for n, f in enumerate(frames):
        if pre:
            s = fn(0, t0, F(t0)); BA.life(s, nm, t0); nmx = nm
            for x in s['actors']: B3.move(x, t0)
        else:
            s, nmx = B3.state_at(f)
        s['_t'] = f / 30.0; apply(sc, s)
        sc.render.filepath = os.path.join(out_dir, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        if n % 10 == 0: print(f'frame {f} shot {nmx} {n + 1}/{len(frames)} {(time.time() - t0_) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

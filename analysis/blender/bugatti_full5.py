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
                           SEAT_Z, FPS, ease, lerp, FINGER_UP)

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



# ================================================================== PART 2: shots 12-14 (24.70-34.10 s, frames 741-1023)
WARE, HOTEL, CAFE, AIR, DENT = B4.WARE, B4.HOTEL, B4.CAFE, B4.AIR, B4.DENT
CUTS3 = [24.70, 25.70, 26.73, 27.33, 27.85, 31.10, 34.10]
FC3 = [F(c) for c in CUTS3]                                   # 741 771 802 820 836 933 1023
WATCH = [(-0.3, 0.22, 0.3), (0.02, 0.3, 0.5)]
WING_R = [(0.5, 0.02, 0.05), (0.98, 0.04, 0.06)]                              # arm straight out to the side (plane wing)
CUP_RAISE = [(0.4, 0.0, 0.2), (0.38, -0.36, 0.3)]                            # cup raised: a toast to the camera
WHEEL_Z = 0.81                                                                # hub height: wheel 0.36 + lift platform 0.45
SHRUG_R = [(0.42, 0.06, 0.12), (0.5, -0.14, 0.14)]                           # palm up beside the shoulder: 'nothing there'
CUP_OUT0 = [(0.38, 0.3, 0.08), (0.5, 0.5, 0.12)]; CUP_OUT1 = [(0.42, 0.14, 0.12), (0.4, -0.16, 0.2)]   # cup low at the side -> up beside the chin                 # left wrist up in front of the chest (checks his watch)


def walker(f, f0, f1, A, B, per=14):
    m = E_(f, f0, f1); P = A.lerp(B, m)
    return P, (RR.walk(((f - f0) % per) / per) if f0 <= f < f1 else RR.idle((f % 48) / 48))


# ------------------------------------------------------------------ SHOT 12: "No secret warehouse, fancy hotels, restaurants, the airport." (whip montage)
ST = 700.0                                                       # compact street: warehouse, hotel, cafe, airport side by side (neighbours, no empty land)


def s12(u, t, f):            # ONE slow 3.1 s shot on the hotel/cafe street: car parked in plain sight, he struts out waving -> croissant at the
    q = (f - 741) / 95.0                                                               # terrace -> points at a plane flying over the roofs
    car = dict(P=(HOTEL[0] - 1.6, HOTEL[1] - 3.4), rot=math.radians(90))
    P, Pr = walker(f, 741, 800, V((HOTEL[0] + 0.6, HOTEL[1] - 3.8, 0)), V((HOTEL[0] + 6.6, HOTEL[1] - 4.4, 0)))   # 6 m strut, 2 s, stays in front of the planters
    if f < 800: Pr['air'] = 0.03 * abs(math.sin(math.pi * (f - 741) / 8))                   # bouncy strut
    e = 'confident'
    if 748 <= f < 770: Pr['arms'] = RR.wave_f(f - 748)['arms']; e = blink(f, 756, 'confident', 'happy')              # waves at us
    if 788 <= f < 812: Pr['arms'] = arms(r=mix(math.sin(math.pi * seg(f, 790, 810)), CUP_OUT0, CUP_OUT1), l=OUT_ARMS[-1]); e = 'blow' if 799 <= f < 803 else 'happy'
    if f >= 812:                                                                    # "the airport": arms out like plane wings, sways (A-O-S)
        w = E_(f, 812, 818); Pr['arms'] = arms(r=mix(w, OUT_ARMS[1], WING_R), l=mix(w, OUT_ARMS[-1], [(-a_, b_, c_) for a_, b_, c_ in WING_R])); e = 'happy'
        Pr['air'] = 0.02 * abs(math.sin((f - 812) * 0.35))
    hd = V(head(tuple(P)))
    # camera: slow eased travel along the facade with him (~9 m in 95 frames), low 3/4 front, a little push
    cam = V((P.x - lerp(1.6, 0.9, q), P.y - lerp(3.0, 2.5, q), lerp(1.0, 1.1, q)))   # rides with him, close: head ~0.4 of the frame (rule), slow eased glide
    tgt = hd.lerp(V((hd.x + 0.6, hd.y + 3.0, 1.5)), 0.3); tgt = tgt.lerp(hd + V((0, 0, -0.25)), 0.3 * E_(f, 810, 828))                    # small push onto his plane pose   # tilt up to the plane
    yaw = to_cam(P, cam, 30); pf = 'croissant' if 788 <= f < 812 else None
    px = lerp(HOTEL[0] + 70, HOTEL[0] + 18, seg(f, 804, 836))                               # flies right -> left, clear of the cafe tree                              # plane crosses the sky above the roofs
    return look(cam, tgt, 20, lerp(-2, 2, q), car=car, actors=[R('thief', tuple(P), yaw, Pr, e, prop=pf)], hide_inst=('fire_hydrant',))


# ------------------------------------------------------------------ SHOT 13: "One Tuesday, he spent 45 minutes outside a dentist." car waits, shadows sweep (time), he walks OUT with a mega-grin
def s13(u, t, f):
    car = dict(P=(DENT[0] - 0.6, DENT[1] - 4.3), rot=math.radians(-80))
    P0 = V((DENT[0] + 4.2, DENT[1] - 1.2, 0)); P1 = V((DENT[0] + 3.6, DENT[1] - 4.1, 0))                    # from the door up to us
    actors = []
    if f >= 884:
        P, Pr = walker(f, 884, 906, P0, P1); hd = V(head(tuple(P))); e = 'proud'
        if f >= 906:
            kk = RR.aoxs(f - 906, 2, 3, 2, 4, -0.2, 0.1); Pr['squash'] = 1 + 0.05 * kk; Pr['air'] = 0.03 * max(0, kk)
            if f >= 912: Pr['arms'] = arms(r=RR.THUMB_ARM)
    else:
        P = P0; hd = V(head(tuple(P1)))
    # camera: slow arc round the waiting car while the shadows sweep, then onto the door, then back with him to the grin
    c = V((DENT[0] + 1.2, DENT[1] - 2.6, 0)); a = math.radians(lerp(-40, -5, seg(f, 836, 884))); R0 = lerp(9.0, 7.5, seg(f, 836, 884))   # wide: car + house + sweeping shadows
    cam = c + V((R0 * math.sin(a), -R0 * math.cos(a), lerp(1.6, 1.35, seg(f, 836, 884)))); tgt = c + V((0.4, 1.0, 1.1))
    if f >= 878:
        k = E_(f, 878, 900); hd2 = V(head(tuple(P))) if f >= 884 else V(head(tuple(P0)))
        c2 = hd2 + V((0.8, -2.6, -0.25))                                                # from his right: the car never covers him
        cam = cam.lerp(c2, k); tgt = tgt.lerp(hd2 + V((0, 0, -0.2)), k)
        if f >= 900:                                                                # smooth (no jump) into the grin close-up, then a slow push
            c3 = hd + V((0.3, -2.0, -0.2)); c3 = c3 + (hd - c3) * 0.15 * seg(f, 912, 933); q = E_(f, 900, 912)
            cam = cam.lerp(c3, q); tgt = tgt.lerp(hd + V((0, 0, -0.15)), q)
    if f >= 884: actors = [R('thief', tuple(P), to_cam(P, cam, 15), Pr, e)]
    sp = []
    if 910 <= f < 924:                                                              # ding: a star pops on his teeth
        q = seg(f, 910, 924); sp = [(tuple(hd + V((0.0, -0.28, -0.12)) + (cam - hd).normalized() * 0.15), 0.22 * math.sin(math.pi * q))]
    return look(cam, tgt, 22, lerp(2, -2, seg(f, 836, 933)), car=car, actors=actors, sparks=sp, sweep=seg(f, 840, 884))


# ------------------------------------------------------------------ SHOT 14 (day): two guards march in, fold their arms; she points at her eyes then them; day -> night
def s14(u, t, f):
    st = dict(P=CAR, rot=AROT)
    G1a, G1b = V(car_at(st, 5.8, -1.0)), V(car_at(st, 1.9, -1.0)); G2a, G2b = V(car_at(st, 5.8, 1.1)), V(car_at(st, 1.9, 1.1))
    Pg = V(car_at(st, 3.4, 3.2))
    c = (G1b + G2b + Pg) / 3; a = math.radians(lerp(-62, -84, seg(f, 933, 1023))); R0 = lerp(6.4, 5.2, seg(f, 933, 1023))
    cam = c + V((R0 * math.sin(a), -R0 * math.cos(a), lerp(1.55, 1.3, seg(f, 933, 1023)))); tgt = c.lerp(V((Pg.x, Pg.y, 0)), seg(f, 990, 1023) * 0.3) + V((0, 0, 1.0))   # drift toward her at the end: never cut at the edge
    actors = []
    for j, (A_, B_) in enumerate(((G1a, G1b), (G2a, G2b))):                          # second guard +4 frames (overlap)
        d = 4 * j; P, Pr = walker(f, 948 + d, 970 + d, A_, B_, per=12)
        yaw = deg(B_ - A_) if f < 970 + d else to_cam(P, cam, 20 if j else -20)
        if f >= 972 + d:                                                            # plants, folds arms: A 2, X 3, O 1, S 3
            k = max(0.0, min(1.0, RR.aoxs(f - 972 - d, 2, 3, 1, 3, -0.2, 0.1))); Pr['arms'] = arms(r=mix(k, RR.default_arm(1), FOLD[1]), l=mix(k, RR.default_arm(-1), FOLD[-1]))
        actors.append(R('guard', tuple(P), yaw, Pr, 'deadpan', h=1.8))
    Pr = RR.idle((f % 48) / 48); e = 'happy'; yaw = to_cam(Pg, cam, -30)
    if 976 <= f < 986: Pr['arms'] = arms(r=mix(E_(f, 976, 979), RR.default_arm(1), FINGER_UP)); e = 'suspicious'          # two fingers to her eyes ...
    if 986 <= f < 1000: Pr = dict(Pr, **RR.point_f(f - 986)); e = 'suspicious'; yaw = to_cam(Pg, cam, -55)               # ... then at them
    if f >= 1000: e = blink(f, 1000, 'suspicious', 'smug'); Pr['arms'] = arms(r=FOLD[1], l=FOLD[-1])
    actors.append(R('girl', tuple(Pg), yaw, Pr, e, h=1.75))
    return look(cam, tgt, 22, lerp(-3, 2, seg(f, 933, 1023)), car=st, actors=actors, gate=0.0, dusk=E_(f, 998, 1018), hide=('outdoor_table_chair_set_01',))



# =================================================================== PART 3 (shots 15-19 merged into 3 smooth shots, >= 2 s each)
CUTS4 = [34.10, 35.55, 38.55, 41.70, 44.77]
B4.HELD['croissant'] = (0.44, 80); B4.HELD.update(env5=(0.3, 0), envelope=(0.34, 0), choc=(0.48, 0), cheque=(0.4, 70))                           # bigger croissant: readable in the guard's hand                       # 1023 | 1157 flashback | 1251 garage ("Meanwhile" starts 41.84) | 1343
import ricks_specs as RS_
RS_.S['bug_thief_drv'] = dict(main=(28, 28, 34), sec=(235, 235, 238), top='suit', hat='peaked', hat_col=(24, 24, 28), hat_star=False,
                              hair='tufts', hair_col=(52, 36, 30), eye_mask=True)                  # chauffeur suit + cap, mask still on
RS_.S['bug_thief_mech'] = dict(main=(52, 92, 160), sec=(240, 240, 236), top='overalls', hat='beanie', hat_col=(30, 30, 34),
                               hair='tufts', hair_col=(52, 36, 30), eye_mask=True)                 # blue overalls
B5.SPEC.update(thiefdrv='bug_thief_drv', thiefmech='bug_thief_mech')
TABLE = V((5.6, GATE_Y - 1.5, 0))                          # (outer stone wall at y -22.2: cameras stay north of -21.6)                          # little cafe table outside the gate
G1S = TABLE + V((-0.75, -0.25, 0)); G2S = TABLE + V((0.75, -0.25, 0))   # the guards' chairs
CHAIR_Z = (0.47 - 0.372 * 1.7 - 0.1) + 0.1                  # seated card: hips on a 0.47 m chair


def seated(Pr):
    return dict(Pr, legs=SEAT_LEGS)


G2CUP = [(-0.34, 0.2, 0.3), (-0.42, 0.18, 0.62)]                                # guard 2's cup at the chest (its marker is always found)


def guards_at_table(f, cam, toast=None, flash=True):
    """Flashback: the two guards greet the 'driver': guard 1 takes the coffee (cup from 1173), guard 2 shakes his hand (1180-1202) then gets a croissant;
    both nod, laugh and bounce the whole time (user: characters stuck)."""
    b1 = abs(math.sin((f - 1150) * 0.3)); b2 = abs(math.sin((f - 1144) * 0.28))
    a1 = dict(RR.idle((f % 40) / 40)); a2 = dict(RR.idle(((f + 13) % 44) / 44))
    a1.update(lean=6 * math.sin((f - 1156) * 0.2), hip_dy=-0.035 * b1); a2.update(lean=6 * math.sin((f - 1156) * 0.2 + 1.4), hip_dy=-0.03 * b2)
    e1 = 'laughing' if (f // 10) % 2 else 'happy'; e2 = 'laughing' if ((f + 5) // 10) % 2 else 'happy'
    # guard 2 (next to the thief) takes the coffee from his hand at 1173 (same spot, no jump), toasts at the handshake, then sips
    a2['hold_side'] = -1; pr2 = 'cup' if f >= 1173 else None
    k2 = E_(f, 1160, 1170)
    if f < 1180: a2['arms'] = arms(r=OUT_ARMS[1], l=mix(k2, OUT_ARMS[-1], [(-0.34, 0.2, 0.3), (-0.42, 0.18, 0.62)]))
    elif f < 1204:                                                                       # toast: a happy hop, cup held out (mirrored raised poses lose the prop)
        a2['arms'] = arms(r=mix(math.sin(math.pi * seg(f, 1180, 1204)), OUT_ARMS[1], [(0.42, -0.02, 0.14), (0.5, -0.3, 0.2)]), l=G2CUP)
        a2['hip_dy'] = -0.06 * abs(math.sin((f - 1180) * 0.4))
    else:                                                                                # sips: leans back, eyes shut
        k = math.sin(math.pi * seg(f, 1206, 1226)); a2['arms'] = arms(r=OUT_ARMS[1], l=G2CUP); a2['lean'] = -9 * k
        if k > 0.6: e2 = 'closed'
    # guard 1 picks the croissant off the table and waves it, laughing
    pr1 = 'croissant' if f >= 1186 else None
    k1 = E_(f, 1178, 1186)
    a1['arms'] = arms(r=mix(k1, OUT_ARMS[1], CUP_OUT0) if f < 1196 else mix(E_(f, 1196, 1204), CUP_OUT0, CUP_RAISE), l=OUT_ARMS[-1])
    if f >= 1210:                                                                        # guard 1 strolls off left, munching (the push would slice him at the edge)
        w = dict(RR.walk(((f - 1210) % 16) / 16)); w['arms'] = a1['arms']; w['hold_side'] = a1.get('hold_side', 1); a1 = w
    P1 = (G1S.x - 1.6 * E_(f, 1210, 1236), G1S.y - 0.15 * E_(f, 1210, 1236), CHAIR_Z); P2 = (G2S.x - 0.3, G2S.y + 0.15, CHAIR_Z)   # guard 2 side-steps to peek at the keys (never hidden behind him)
    out = [R('guard', P1, to_cam(G1S, cam, 25) if f < 1210 else to_cam(G1S, cam, 60), a1, e1, prop=pr1)] if f < 1238 else []
    return out + [
            R('guard', P2, to_cam(G2S, cam, -25), a2, e2, prop=pr2)]


def s15(u, t, f):            # "Next morning, the Bugatti was gone, and both guards were outside sipping free coffee and eating croissants."
    Pg0, Pg1 = V((-2.6, -5.6, 0)), V((-0.9, -8.3, 0)); actors = []
    if f < 1040: Pg = Pg0.lerp(Pg1, ease(seg(f, 1023, 1040)) * 0.92); Pr = RR.run(((f - 1023) % 10) / 10); e = 'shocked'
    else:
        Pg = Pg0.lerp(Pg1, 0.92 + 0.08 * E_(f, 1040, 1046)); kk = RR.aoxs(f - 1040, 2, 3, 2, 5, -0.2, 0.12)   # skid: A lean, X slide, O wobble, S
        Pr = dict(RR.idle(0.2), squash=1 - 0.06 * kk, arms=arms(r=mix(E_(f, 1042, 1048), RR.default_arm(1), OUT_ARMS[1]), l=mix(E_(f, 1042, 1048), RR.default_arm(-1), OUT_ARMS[-1])))
        e = 'shocked'
        if f >= 1048:                                                                    # "where is it?!": looks left-right, arms flung up, little angry hops (never frozen before the dissolve)
            k = E_(f, 1048, 1054); sw = math.sin((f - 1048) * 0.42)
            Pr = dict(RR.idle(0.3), lean_side=9 * sw * k, hip_dy=-0.05 * abs(math.sin((f - 1048) * 0.42)) * k,
                      arms=arms(r=mix(k, OUT_ARMS[1], [(0.42, 0.04, 0.2), (0.64, -0.2, 0.3)]), l=mix(k, OUT_ARMS[-1], [(-0.42, 0.04, 0.2), (-0.64, -0.2, 0.3)])))   # open palms 'where?!'
            e = 'shocked' if f < 1056 else 'angry'
    hg = V(head(tuple(Pg), 1.75))
    camA = hg + V((2.1, -2.3, -0.2)); camA = camA + (hg - camA) * 0.12 * seg(f, 1023, 1048); tgA = hg.lerp(V((0.0, -10.0, 0.6)), 0.25) + V((0, 0, -0.15))
    camA = camA + (hg - camA) * 0.08 * seg(f, 1048, 1066)
    return look(camA, tgA, 22, lerp(-2, 1, seg(f, 1023, 1066)), car=None, actors=[R('girl', tuple(Pg), to_cam(Pg, camA, 30), Pr, e, h=1.75)], gate=0.0)


MIR = lambda arm: [(-x, y, z) for x, y, z in arm]


def guards_coffee(f, cam):
    """Coffee shot: both guards ACT all the time (user: guards stuck). Words: sipping 1101-1110, free coffee 1110-1128, eating croissants 1134-1152.
    (no lean_side: it hides held props; guard 2 holds the croissant in the hand AWAY from the table so it reads as held)"""
    b1 = abs(math.sin((f - 1066) * 0.32)); b2 = abs(math.sin((f - 1060) * 0.3))
    a1 = dict(RR.idle((f % 40) / 40)); a2 = dict(RR.idle(((f + 13) % 44) / 44)); e1 = e2 = 'happy'
    WAVE_L = [(-0.42, -0.02, 0.14), (-0.5, -0.32, 0.2)]
    # guard 1 (cup): chats + laughs, bouncing, free arm gesturing -> big sip leaning back, eyes shut -> "free coffee!": cup up + other arm up -> laughs at the chewing
    if f < 1096:
        g = 0.5 + 0.5 * math.sin((f - 1066) * 0.35)
        a1.update(lean=5 * math.sin((f - 1066) * 0.15), hip_dy=-0.04 * b1); e1 = 'laughing' if (f // 9) % 2 else 'happy'
        a1['arms'] = arms(r=CUP_OUT0, l=mix(g, OUT_ARMS[-1], WAVE_L))
    elif f < 1116:
        k = E_(f, 1096, 1103); a1.update(lean=-10 * k, squash=1 + 0.03 * k); e1 = 'closed' if f >= 1101 else 'happy'
        a1['arms'] = arms(r=mix(k, CUP_OUT0, CUP_UP), l=OUT_ARMS[-1])
    elif f < 1132:
        k = E_(f, 1116, 1124); a1.update(lean=-10 * (1 - k), hip_dy=-0.05 * math.sin(math.pi * seg(f, 1116, 1126))); e1 = 'happy'
        a1['arms'] = arms(r=mix(k, CUP_UP, CUP_RAISE), l=mix(k, OUT_ARMS[-1], WAVE_L))
    else:
        a1.update(hip_dy=-0.045 * b1, lean=4 * math.sin((f - 1132) * 0.5)); e1 = 'laughing'
        a1['arms'] = arms(r=CUP_RAISE, l=mix(E_(f, 1132, 1138), WAVE_L, [(-0.4, 0.1, 0.25), (-0.3, 0.05, 0.5)]))
    # guard 2 (croissant, LEFT hand): nods + laughs -> shows off the croissant -> BIG bite leaning in -> chews, eyes shut, bouncing
    a2['hold_side'] = -1
    if f < 1100:
        a2.update(lean=5 * math.sin((f - 1066) * 0.15 + 1.2), hip_dy=-0.035 * b2); e2 = 'laughing' if ((f + 4) // 9) % 2 else 'happy'
        a2['arms'] = arms(r=mix(0.5 + 0.5 * math.sin((f - 1066) * 0.3), OUT_ARMS[1], [(0.42, -0.02, 0.14), (0.5, -0.3, 0.2)]), l=MIR(CUP_OUT1))
    elif f < 1130:
        a2.update(lean=3 * math.sin((f - 1100) * 0.25), hip_dy=-0.02 * b2); e2 = 'happy'
        a2['arms'] = arms(r=OUT_ARMS[1], l=MIR(CUP_OUT1))
    elif f < 1140:
        k = E_(f, 1130, 1136); a2.update(lean=12 * k, squash=1 - 0.04 * k); e2 = 'blow' if f >= 1134 else 'happy'
        a2['arms'] = arms(r=OUT_ARMS[1], l=MIR(CUP_OUT1))
    else:
        k = E_(f, 1140, 1146); a2.update(lean=12 * (1 - k), squash=1 + 0.04 * math.sin((f - 1140) * 0.65), hip_dy=-0.03 * b2); e2 = 'closed'
        a2['arms'] = arms(r=mix(k, OUT_ARMS[1], [(0.4, 0.1, 0.25), (0.3, 0.05, 0.5)]), l=MIR(CUP_OUT1))
    P1 = (G1S.x, G1S.y, CHAIR_Z); P2 = (G2S.x, G2S.y, CHAIR_Z)
    return [R('guard', P1, to_cam(G1S, cam, 25), a1, e1, prop='cup'), R('guard', P2, to_cam(G2S, cam, -25), a2, e2, prop='croissant')]


def s16(u, t, f):            # dissolve: "...and both guards were outside sipping free coffee and eating croissants."
    q = seg(f, 1058, 1156); k = ease(q); a = math.radians(lerp(-32, 6, k))            # BIG visible arc (40 deg) + push, moving from the dissolve pre-roll on (never frozen)
    c = TABLE + V((0.12, -0.25, 0)); Rr = lerp(3.0, 2.65, k)
    cam = c + V((Rr * math.sin(a), -Rr * math.cos(a), lerp(0.8, 0.92, q))); tgt = c + V((lerp(-0.35, -0.08, k), 0, lerp(1.45, 1.3, q)))   # both guards whole in frame every frame (checked by projection)
    return look(cam, tgt, 19, lerp(-3, 3, q), car=None, actors=guards_coffee(f, cam), gate=0.0, table=1)


def s17(u, t, f):            # flashback (warm): "The thief had told them he was the driver. He wore a suit, he had the keys."
    Pt = TABLE + V((1.0, -1.3, 0)); hd = V(head(tuple(Pt)))                   # right of guard 2: nobody hidden behind him
    Pr = RR.idle((f % 48) / 48); e = 'confident'; prop = None
    if f < 1176:                                                                         # hands guard 1 the coffee
        k = math.sin(math.pi * seg(f, 1158, 1178)); Pr['hold_side'] = -1; Pr['lean'] = 8 * k             # the arm on the guards' side, leaning in
        Pr['arms'] = arms(r=OUT_ARMS[1], l=mix(k, OUT_ARMS[-1], [(-0.34, 0.2, 0.32), (-0.42, 0.22, 0.66)])); prop = 'cup' if f < 1173 else None
    elif f < 1204:                                                                       # shakes guard 2's hand
        k = math.sin(math.pi * seg(f, 1180, 1202)); Pr['lean'] = 6 * k; Pr['hip_dy'] = -0.03 * abs(math.sin((f - 1180) * 0.55))
        Pr['arms'] = arms(r=OUT_ARMS[1], l=mix(k, OUT_ARMS[-1], [(-0.34, 0.22, 0.32), (-0.44, 0.26 + 0.05 * math.sin((f - 1186) * 1.1), 0.64)]))
    elif f < 1232:                                                                       # "suit": tips the chauffeur cap (A, X, S), smug
        kk = max(0.0, RR.aoxs(f - 1210, 2, 4, 2, 5, -0.2, 0.12)); Pr['arms'] = arms(r=mix(min(1, kk), RR.default_arm(1), TIP), l=OUT_ARMS[-1]); e = 'smug'
    else:                                                                                # "keys": holds the keys up and jingles them, then winks
        j = 0.03 * math.sin((f - 1232) * 2.2); Pr['arms'] = arms(r=[(0.42, 0.12, 0.14), (0.4, -0.2 + j, 0.24)], l=OUT_ARMS[-1]); prop = 'keyfob'
        e = blink(f, 1244, 'smug', 'winky')
    # camera: arc round the three, then a push to a medium close-up on him (keys), small tilt up to the wink
    c = TABLE + V((0.38, -0.7, 0)); a = math.radians(lerp(-14, -32, seg(f, 1156, 1251) if f >= 1156 else (f - 1156) / 95.0)); R0 = 2.85
    cam = c + V((R0 * math.sin(a), -R0 * math.cos(a), 0.85)); tgt = c + V((0, 0, 1.5))      # low, level: less floor
    k = 0.68 * E_(f, 1212, 1242); c2 = hd + V((0.35, -1.5, -0.2)); c2 = c2 + (hd - c2) * 0.12 * seg(f, 1236, 1251); cam = cam.lerp(c2, k); tgt = tgt.lerp(hd + V((0.14, 0, -0.35 + 0.12 * E_(f, 1238, 1250))), k)
    actors = [R('thiefdrv', tuple(Pt), to_cam(Pt, cam, 15), Pr, e, prop=prop)] + guards_at_table(f, cam, flash=True)
    return look(cam, tgt, lerp(18, 20, k), lerp(2, -1, seg(f, 1157, 1251)), car=None, actors=actors, gate=0.0, table=1, flash=1.0)


GWHEEL = V((1.35, -0.98, 0.0))                              # garage: front-left wheel of the car on the lift (local x -0.95, y +1.35)


def s19(u, t, f):            # garage: "Meanwhile, the car got new tires, new brakes and fresh oil."  REAL tyre change (user: tyre change looked cheap)
    car = dict(P=(0.0, 0.0), rot=math.radians(90)); hub = GWHEEL + V((0, -0.08, WHEEL_Z)); mount = hub + V((0, -0.14, 0))
    PA = V((GWHEEL.x - 2.0, GWHEEL.y - 0.75, 0)); PB = V((GWHEEL.x - 0.85, GWHEEL.y - 0.75, 0))
    Pr = dict(RR.idle((f % 44) / 44)); e = 'happy'; prop = None; sp = []; TR = 0.37
    if f < 1270:                                                                         # 1) walks in ROLLING the new tyre along the floor beside him
        w = E_(f, 1251, 1268); P = PA.lerp(PB, w); Pr = RR.walk(((f - 1251) % 16) / 16) if f < 1266 else dict(RR.idle(0.1)); e = 'happy'
        tp = P + V((0.62, -0.1, TR)); ang = -((P - PA).length) / TR
        Pr['arms'] = arms(r=[(0.36, 0.3, 0.3), (0.46, 0.5, 0.5)], l=OUT_ARMS[-1])          # hand on top of the rolling tyre
    else:
        P = PB; tp0 = PB + V((0.62, -0.1, TR)); ang0 = -((PB - PA).length) / TR
        if f < 1283:                                                                     # 2) crouch (anticipation), heave it up onto the hub, puffed cheeks
            c = math.sin(math.pi * seg(f, 1270, 1276)); k = E_(f, 1274, 1283)
            Pr.update(hip_dy=0.12 * c, squash=1 - 0.05 * c + 0.04 * k); e = 'blow'
            tp = tp0.lerp(mount, k) + V((0, 0, 0.12 * math.sin(math.pi * k))); ang = ang0
            Pr['arms'] = arms(r=[(0.3, 0.3, 0.3), (0.3 + 0.15 * k, 0.4 - 0.25 * k, 0.6)], l=[(-0.3, 0.3, 0.3), (-0.2, 0.4 - 0.25 * k, 0.6)])
        else:
            tp = mount; ang = ang0 - (min(f, 1297) - 1283) * 0.9                         # 3) air wrench: the tyre spins on, his whole body shakes
            if f < 1298:
                prop = 'wrench'; Pr.update(squash=1 + 0.035 * math.sin(f * 2.6), hip_dy=-0.012 * abs(math.sin(f * 3.1))); e = 'laughing' if f > 1288 else 'shocked'
                Pr['arms'] = arms(r=[(0.4, 0.06, 0.2), (0.5, 0.1, 0.5)], l=OUT_ARMS[-1])
            elif f < 1316:                                                               # 4) "new brakes": sparks fly off the disc, he jumps back, then thumbs up
                kk = RR.aoxs(f - 1298, 2, 3, 2, 4, -0.2, 0.1)
                Pr['arms'] = arms(r=mix(E_(f, 1298, 1303), OUT_ARMS[1], [(0.36, 0.0, 0.2), (0.3, -0.36, 0.3)]), l=OUT_ARMS[-1]); e = 'shocked' if f < 1306 else 'happy'
                Pr['squash'] = 1 - 0.04 * max(0, kk)
                for i in range(6):
                    qq = seg(f, 1298 + 2 * i, 1306 + 2 * i)
                    if 0 < qq < 1: sp.append((tuple(hub + V((-0.15 - 0.5 * qq * (i % 3 - 1), -0.3 - 0.2 * qq, 0.15 + 0.45 * qq * (1 + i % 2)))), 0.32 * math.sin(math.pi * qq)))
            else:                                                                        # 5) "fresh oil": pours the oil can, then wipes his brow, proud
                prop = 'oilcan' if f < 1334 else None
                k = math.sin(math.pi * seg(f, 1318, 1334)); Pr['arms'] = arms(r=mix(k, HOLD_LOW, [(0.38, 0.16, 0.34), (0.4, 0.02, 0.62)]), l=OUT_ARMS[-1])
                if f >= 1334: Pr['arms'] = arms(r=mix(E_(f, 1334, 1339), OUT_ARMS[1], SALUTE), l=OUT_ARMS[-1]); e = 'closed'
    hd = V(head(tuple(P))); q = seg(f, 1251, 1343)
    cam = hd + V((lerp(1.45, 0.85, q), lerp(-1.85, -1.45, q) - 0.4 * (1 - E_(f, 1258, 1278)), lerp(-0.3, -0.42, q)))     # tracks him as he walks in, then a slow push
    tgt = hd.lerp(hub, lerp(0.5, 0.22, E_(f, 1286, 1320))) + V((0, 0, 0.1))
    if f < 1276: tgt = tgt.lerp(hd + V((0.35, 0, -0.35)), 1 - E_(f, 1262, 1276))       # walk-in: him + the tyre he rolls
    return look(cam, tgt, 22, lerp(-2, 2, q), car=car, actors=[R('thiefmech', tuple(P), to_cam(P, cam, 25), Pr, e, prop=prop)], sparks=sp, lift=0.0, tyre=(tuple(tp), ang))



# ================================================================== PART 4: shots 20-24 (44.77-55.52 s, frames 1343-1665)
FC5 = [1343, 1439, 1500, 1604, 1666]; CUTS5 = [c / 30.0 for c in FC5]
SNEAK_ARMS = B5.SNEAK_ARMS
def car5(lx, ly, lz=0.0): return V(to_world(CAR, AROT, lx, ly, lz))
GS = car5(-1.2, -1.1)                                          # her spot: beside the driver side, by the windshield
ENV = car5(0.15, -1.05, 0.95)                                  # envelope under the wiper
NOSE = V((math.sin(AROT), -math.cos(AROT), 0))
P20a = V((2.25, -7.5, 0))
GIFT_SPOTS = dict(cardflat=car5(-0.55, -1.75, 0.9), choc=car5(-0.2, -2.0, 0.9), envelope=car5(-0.75, -1.45, 0.9))
REACH_IN = [(0.36, 0.12, 0.3), (0.44, 0.02, 0.7)]                # arm stretched toward the car (pluck / poke)
POKE = [(0.42, 0.08, 0.12), (0.8, -0.02, 0.18)]                  # finger out SIDEWAYS to the car beside her (visible, not behind the body)


def s20(u, t, f):            # "Then, on day 365, the Bugatti didn't disappear."  she sneaks out braced, peeks: the car is STILL there; pokes it
    GS20 = GS + (V((GS.x, GS.y, 0)) - V((ENV.x, ENV.y, 0))).normalized() * 0.45            # stops a step clear of the car (no arm lost behind the door)
    m = E_(f, 1335, 1392); P = P20a.lerp(GS20, m); fwd = deg(GS20 - P20a)
    hd = V(head(tuple(P), 1.75)); spot = V((CAR[0], CAR[1], 0.9))
    q = seg(f, 1335, 1439)
    cam = hd + V((1.62, -2.22, -0.42)); cam = rotz(cam, hd, lerp(0, -34, ease(q))); cam = cam + (hd - cam) * 0.2 * E_(f, 1400, 1439)
    tgt = hd.lerp(spot, lerp(0.1, 0.25, E_(f, 1335, 1395))) + V((0, 0, lerp(-0.42, -0.28, E_(f, 1400, 1439))))   # whole body (feet in) and the car
    Pr = dict(RR.walk(((f - 1335) % 16) / 16)); e = 'suspicious'; yaw = fwd + (to_cam(P, cam, 15) - fwd) * 0.7
    if f < 1392:                                                                         # tiptoe: hands up and out, darting looks
        Pr['arms'] = arms(r=SNEAK_ARMS[1], l=SNEAK_ARMS[-1]); e = 'sus_l' if math.sin((f - 1335) * 0.2) > 0 else 'sus_r'
    elif f < 1404:                                                                       # braces, eyes squeezed shut
        k = E_(f, 1392, 1398); Pr = dict(RR.idle(0.2), squash=1 - 0.05 * k, arms=arms(r=mix(k, SNEAK_ARMS[1], [(0.3, 0.2, 0.3), (0.12, -0.1, 0.42)]), l=mix(k, SNEAK_ARMS[-1], [(-0.3, 0.2, 0.3), (-0.12, -0.1, 0.42)]))); e = 'closed'
        yaw = to_cam(P, cam, 15)
    elif f < 1416:                                                                       # eyes open: the car is THERE. jolt
        kk = RR.aoxs(f - 1404, 2, 3, 2, 5, -0.25, 0.1); k = E_(f, 1404, 1408)
        Pr = dict(RR.idle(0.3), squash=1 + 0.06 * kk, air=0.03 * max(0.0, kk), arms=arms(r=mix(k, OUT_ARMS[1], [(0.38, 0.06, 0.2), (0.56, -0.18, 0.3)]), l=mix(k, OUT_ARMS[-1], [(-0.38, 0.06, 0.2), (-0.56, -0.18, 0.3)])))
        e = 'shocked'; yaw = to_cam(P, cam, 18)
    else:                                                                                # pokes the car twice (it stays), squints
        p1 = math.sin(math.pi * seg(f, 1418, 1426)); p2 = math.sin(math.pi * seg(f, 1428, 1436)); k = max(p1, p2)
        rb = 1 - E_(f, 1428, 1436); w = 0.03 * math.sin((f - 1416) * 0.9)          # hands to her cheeks (can't be real!), eyes shut, then leans in squinting (poke arm would hide behind the car)
        Pr = dict(RR.idle(((f - 1416) % 40) / 40), lean=8 * E_(f, 1430, 1436), hip_dy=-0.04 * rb * abs(math.sin((f - 1416) * 0.45)), arms=arms(r=mix(rb, OUT_ARMS[1], [(0.38, -0.02, 0.22), (0.5 + w, -0.4, 0.32)]), l=mix(rb, OUT_ARMS[-1], [(-0.38, -0.02, 0.22), (-0.5 - w, -0.4, 0.32)])))   # hands HIGH, above the black car (black arm on black car vanished)   # palms up 'what?!', head shaking
        k = rb; e = 'closed' if f < 1430 else 'squint'
        yaw = to_cam(P, cam, 15)
    return look(cam, tgt, 22, lerp(-2, 2, q), car=dict(P=CAR, rot=AROT), actors=[R('girl', tuple(P), yaw, Pr, e, h=1.75)], hide=('outdoor_table_chair_set_01',))


def cam21_end():
    hd = V(head(tuple(GS), 1.75)); d = (V((GS.x, GS.y, 0)) - V((ENV.x, ENV.y, 0))).normalized()
    return ENV - d * 1.05 + V((0, 0, 0.78)), hd.lerp(ENV, 0.4) + V((0, 0, -0.25))


def s21(u, t, f):            # "Instead, there was an envelope on the windshield,"  close on the envelope fluttering under the wiper, she leans in across and plucks it
    q = seg(f, 1431, 1500); hd = V(head(tuple(GS), 1.75)); d = (V((GS.x, GS.y, 0)) - V((ENV.x, ENV.y, 0))).normalized()
    c0 = ENV - d * 1.0 + V((0, 0, 0.7)); c0 = rotz(c0, ENV, lerp(-16, -4, seg(f, 1431, 1470)))
    c1, t1 = cam21_end(); k = E_(f, 1462, 1496)
    cam = c0.lerp(c1, k); tgt = (ENV.lerp(hd, 0.42) + V((0, 0, -0.12))).lerp(t1, k); lens = lerp(24, 22, k)   # envelope low in frame, her WHOLE head on top
    env = (tuple(ENV), -14 + 6 * math.sin(f * 0.55)) if f < 1480 else None                 # paper flutters in the breeze
    r = math.sin(math.pi * seg(f, 1466, 1486)); sp_ = E_(f, 1440, 1450) * (1 - E_(f, 1462, 1468))           # spots it: leans in, darting looks, then reaches
    Pr = dict(RR.idle((f % 44) / 44), lean=12 * r + 7 * sp_, hip_dy=-0.03 * sp_ * abs(math.sin((f - 1440) * 0.3)))   # (no lean_side: it hides an arm)
    sh = 0.05 * math.sin((f - 1486) * 1.1) * E_(f, 1486, 1490)                           # then shakes it by her ear, curious
    Pr['arms'] = arms(r=mix(r, OUT_ARMS[1], REACH_IN) if f < 1486 else [(0.36, 0.2, 0.3), (0.4 + sh * (1 - E_(f, 1494, 1499)), -0.06 - 0.12 * E_(f, 1486, 1492) * (1 - E_(f, 1493, 1499)), 0.48)], l=OUT_ARMS[-1])
    if f >= 1486: Pr['hip_dy'] = -0.02 * abs(math.sin((f - 1486) * 0.55))
    e = ('sus_l' if (f // 8) % 2 else 'sus_r') if f < 1466 else 'suspicious' if f < 1486 else 'sus_r'
    actors = [R('girl', tuple(GS), to_cam(GS, cam, 0), Pr, e, h=1.75, prop='env5' if f >= 1480 else None)]
    return look(cam, tgt, lens, lerp(3, -1, q), car=dict(P=CAR, rot=AROT), actors=actors, env5=env, hide=('outdoor_table_chair_set_01',))


def s22(u, t, f):            # "a thank you card, a box of chocolates, and a cheque for $10,000."  she unpacks each: card, chocolates (sniff), cheque (eyes huge, sparkles)
    hd = V(head(tuple(GS), 1.75)); c1, tgt0 = cam21_end(); q = seg(f, 1500, 1604)
    cam = rotz(c1, hd, 14 * ease(q)); cam = cam + (hd - cam) * (0.12 * E_(f, 1500, 1550) + 0.1 * E_(f, 1556, 1574))   # slow push, then a FAST push on the cheque
    tgt = tgt0.lerp(hd + V((0, 0, -0.42)), E_(f, 1500, 1520)).lerp(hd + V((0, 0, -0.3)), E_(f, 1540, 1556))   # she fills the frame, not the bonnet (no half-frame car)
    lens22 = lerp(22, 28, E_(f, 1500, 1522)) - 4 * E_(f, 1540, 1556) + 2 * E_(f, 1556, 1574)   # the push-in on the cheque must keep her whole head
    props = {}; prop = None; sp = []
    Pr = dict(RR.idle((f % 40) / 40)); e = 'happy'
    if f < 1522:                                                                         # the card pops out of the envelope
        prop = 'card'; k = E_(f, 1500, 1506); Pr['arms'] = arms(r=mix(k, [(0.36, 0.2, 0.3), (0.4, -0.06, 0.48)], CUP_OUT1), l=OUT_ARMS[-1])
        Pr['hip_dy'] = -0.04 * math.sin(math.pi * seg(f, 1502, 1512)); e = 'sus_r' if f < 1506 else 'happy'
    elif f < 1550:                                                                       # the chocolate box: lifts it, BIG sniff, eyes shut
        prop = 'choc'; props['cardflat'] = (tuple(GIFT_SPOTS['cardflat']), deg(NOSE) + 80, 0)
        k = math.sin(math.pi * seg(f, 1528, 1548)); Pr['arms'] = arms(r=mix(k, CUP_OUT1, CUP_UP), l=OUT_ARMS[-1]); Pr['lean'] = -6 * k
        e = 'sniff' if k > 0.5 else 'happy'
    else:                                                                                # the cheque unfolds: freeze, eyes huge, jump, sparkles
        prop = 'cheque'; props['cardflat'] = (tuple(GIFT_SPOTS['cardflat']), deg(NOSE) + 80, 0); props['choc'] = (tuple(GIFT_SPOTS['choc']), deg(NOSE) + 70, 0)
        k = E_(f, 1550, 1556); kk = RR.aoxs(f - 1558, 2, 4, 2, 6, -0.3, 0.12) if f >= 1558 else 0.0
        Pr['arms'] = arms(r=mix(k, CUP_OUT1, CUP_RAISE), l=mix(E_(f, 1558, 1564), OUT_ARMS[-1], [(-0.4, 0.04, 0.22), (-0.62, -0.22, 0.3)]))
        Pr['squash'] = 1 + 0.07 * kk; Pr['air'] = 0.05 * max(0.0, kk); e = 'happy' if f < 1558 else 'shocked'
        if f >= 1580:                                                                    # double take: squints at the cheque (no still hold), then a 2nd jolt
            k2 = math.sin(math.pi * seg(f, 1580, 1594)); kk2 = RR.aoxs(f - 1594, 2, 4, 2, 6, -0.3, 0.12) if f >= 1594 else 0.0
            j2 = math.sin(math.pi * seg(f, 1594, 1602)); Pr['lean'] = 7 * k2; Pr['squash'] = 1.07 + 0.05 * j2; Pr['air'] = 0.05 + 0.06 * j2   # continues from the 1st jump's settled pose (aoxs settles at 1.0)
            e = 'squint' if 1582 <= f < 1593 else 'shocked'
        for i in range(8):                                                               # coin sparkles round the cheque
            qq = seg(f, 1560 + 3 * i, 1574 + 3 * i)
            if 0 < qq < 1:
                a_ = i * 0.8 + f * 0.05; sp.append((tuple(hd + V((0.55 * math.cos(a_), 0.2, -0.25 + 0.45 * math.sin(a_)))), 0.16 * math.sin(math.pi * qq)))
    return look(cam, tgt, lens22, lerp(-1, 3, q), car=dict(P=CAR, rot=AROT), actors=[R('girl', tuple(GS), to_cam(GS, cam, 0), Pr, e, h=1.75, prop=prop)],
                props=props, sparks=sp, hide=('outdoor_table_chair_set_01',))


def s24(u, t, f):            # "It said, thank you for an incredible first year."  close on the heart card, tilt up to her melting face, hand on heart
    P = GS; hd = V(head(tuple(P), 1.75)); q = seg(f, 1596, 1666); k = E_(f, 1604, 1640)
    d = (V((GS.x, GS.y, 0)) - V((ENV.x, ENV.y, 0))).normalized(); sd = V((-d.y, d.x, 0))          # her open side (the car BEHIND her, never in front)
    cam0 = hd + d * 1.8 + sd * 0.25 + V((0, 0, -0.42)); cam1 = hd + d * 1.6 + V((0, 0, -0.18)); cam = rotz(cam0.lerp(cam1, k), hd, lerp(-12, 12, ease(q)))
    tgt = (hd - sd * 0.14 + V((0, 0, -0.38))).lerp(hd - sd * 0.06 + V((0, 0, -0.22)), k)   # the card (screen-left) fully in
    Pr = dict(RR.idle((f % 48) / 48)); e = 'squint' if f < 1626 else 'happy'
    h = E_(f, 1634, 1644)
    Pr['arms'] = arms(r=CUP_OUT1, l=mix(h, OUT_ARMS[-1], [(-0.24, 0.24, 0.36), (0.02, 0.32, 0.44)]))      # left hand to her heart on "incredible"
    Pr['hip_dy'] = -0.02 * math.sin((f - 1604) * 0.2); Pr['lean'] = 4 * math.sin((f - 1604) * 0.12) - 4 * h
    if f >= 1634: e = 'closed' if 1640 <= f < 1650 else 'happy'
    return look(cam, tgt, lerp(28, 24, k), lerp(-2, 2, q), car=dict(P=CAR, rot=AROT), actors=[R('girl', tuple(P), to_cam(P, cam, -15), Pr, e, h=1.75, prop='card')],
                hide=('outdoor_table_chair_set_01',))



# ------------------------------------------------------------------ part 5 (shots 25-28): living room, laptop on her lap, stars, the one photo
FC6 = [1666, 1716, 1748, 1794, 1822, 1856, 1892]; CUTS6 = [c / 30.0 for c in FC6]
LV_N = V((math.cos(math.radians(-115)), math.sin(math.radians(-115)), 0))   # screen faces her side (and the two-shot cameras)
LV_DK = V((3.3, -0.3, 0.0)); LV_DH = 0.8               # a wooden desk on the open floor (she STANDS at it: whole body visible)
LV_LP = LV_DK + V((0.0, 0.0, LV_DH + 0.01))             # laptop on the desk
LV_GL = V((LV_LP.x + 0.55 * math.cos(math.radians(-140)), LV_LP.y + 0.55 * math.sin(math.radians(-140)), 0.0))   # standing at the desk corner, desk BEHIND/beside her (user: sofa cut her body = mistake)
PG_W, PG_H, PG_TALL = 1280, 800, 2400                   # screen pages (no letters, no numbers): real rendered pictures + faces + gold stars


def _star(d, cx, cy, r, col=(240, 180, 30)):
    d.polygon([(cx + (r if j % 2 == 0 else r * 0.45) * math.sin(math.pi * j / 5), cy - (r if j % 2 == 0 else r * 0.45) * math.cos(math.pi * j / 5)) for j in range(10)], fill=col)


def _header(d):
    d.rectangle([0, 0, PG_W, 90], fill=(22, 24, 40))
    d.polygon([(40, 66), (40, 28), (58, 46), (72, 22), (86, 46), (104, 28), (104, 66)], fill=(224, 176, 60))   # gold crown (the company's mark)
    for k in range(3): d.ellipse([1150 + k * 34, 36, 1168 + k * 34, 54], fill=(224, 176, 60))


def make_pages5():
    """Screen pages: (1) the chauffeur company, hero = a real render (the thief as chauffeur by a car at the hotel), gold stars,
    then review rows, every reviewer the thief's face (the gag); (2) fleet loading tiles; (3) fleet with ONE photo: her car in her courtyard."""
    from PIL import Image, ImageDraw
    d0 = B4.BS.SPR; out = {k: os.path.join(d0, f'page5_{k}.png') for k in ('tall', 'load', 'photo')}
    if all(os.path.exists(p) for p in out.values()): return out
    faces = []
    for e, a in (('happy', 0), ('laughing', 20), ('winky', 340), ('proud', 0), ('closed', 30), ('smug', 330), ('confident', 10)):
        im = B5.RR.draw_rig(B5.RS.S['bug_thief'], a, dict(B5.RR.idle(0.3)), e, (900, 1140)).crop((290, 360, 620, 650)); faces.append(im)
    im = Image.new('RGB', (PG_W, PG_TALL), (247, 247, 250)); d = ImageDraw.Draw(im); _header(d)
    hero = Image.open(os.path.join(d0, 'chauffeur_hero5.png')).convert('RGB').resize((PG_W, 640)).crop((0, 40, PG_W, 600)); im.paste(hero, (0, 90))
    d.rectangle([0, 650, PG_W, 800], fill=(255, 255, 255))
    for j in range(5): _star(d, 440 + j * 100, 712, 46)
    pal = [(255, 214, 165), (190, 225, 255), (205, 240, 200), (255, 200, 215), (230, 210, 255)]
    for row in range(10):
        y = 880 + row * 150; d.rounded_rectangle([190, y - 62, 1090, y + 62], 22, fill=(255, 255, 255), outline=(222, 222, 230), width=3)
        r = 62; av = Image.new('RGB', (2 * r, 2 * r), pal[row % 5]); fc = faces[row % len(faces)].resize((2 * r, int(2 * r * 290 / 330)))
        fc = fc.resize((int(fc.size[0] * 0.86), int(fc.size[1] * 0.86))); av.paste(fc, ((2 * r - fc.size[0]) // 2, (2 * r - fc.size[1]) // 2 + 2), fc); mk = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(mk).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
        im.paste(av, (220, y - r), mk); d.ellipse([220, y - r, 220 + 2 * r, y + r], outline=(224, 176, 60), width=4)
        for j in range(5): _star(d, 400 + j * 76, y - 14, 32)
        d.rounded_rectangle([370, y + 28, 980 - (row % 3) * 90, y + 44], 8, fill=(222, 224, 232))
    im.save(out['tall'])
    def fleet(photo):
        im = Image.new('RGB', (PG_W, PG_H), (247, 247, 250)); d = ImageDraw.Draw(im); _header(d)
        for cx, cy in ((80, 420), (640, 420), (1200, 420), (360, 780), (920, 780)):     # tiles: centre one is THE photo
            x0, y0 = cx - 260, cy - 165
            if photo and (cx, cy) == (640, 420):
                car = Image.open(os.path.join(d0, 'fleet_car5.png')).convert('RGB').resize((520, 330)); im.paste(car, (x0, y0)); d.rectangle([x0 - 6, y0 - 6, x0 + 526, y0 + 336], outline=(224, 176, 60), width=8)
            else:
                d.rounded_rectangle([x0, y0, x0 + 520, y0 + 330], 18, fill=(205, 208, 218), outline=(180, 184, 196), width=4)
                if not photo: d.arc([cx - 40, cy - 40, cx + 40, cy + 40], 30, 300, fill=(110, 116, 134), width=14)   # loading spinner
        return im
    fleet(False).save(out['load']); fleet(True).save(out['photo']); return out


def dress_shelf5():
    """The bookshelf behind her was bare (user: scene mistake): books, a lying stack and small vases on every shelf."""
    import random; rnd = random.Random(5)
    cols = [(0.62, 0.12, 0.14), (0.12, 0.3, 0.55), (0.85, 0.62, 0.2), (0.2, 0.45, 0.3), (0.9, 0.85, 0.75), (0.45, 0.2, 0.45), (0.95, 0.45, 0.25)]
    mats = [B4.flat(f'book{i}', c, 0.6) for i, c in enumerate(cols)]; vm = B4.flat('vase5', (0.2, 0.55, 0.6), 0.25); gm = B4.flat('leaf5', (0.2, 0.5, 0.2), 0.8)
    tops = [0.11, 0.39, 0.67, 0.96, 1.28, 1.66]; nxt = [0.35, 0.63, 0.92, 1.23, 1.62, 2.02]
    for k, z0 in enumerate(tops):
        gap = nxt[k] - z0; x = 2.24
        while x < 3.36:
            r = rnd.random()
            if r < 0.12 and x < 3.2:                                                         # small vase + plant
                bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=gap * 0.45, location=(x + 0.07, 2.3, z0 + gap * 0.225)); bpy.context.object.data.materials.append(vm)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(x + 0.07, 2.3, z0 + gap * 0.5)); bpy.context.object.data.materials.append(gm); x += 0.2
            elif r < 0.22 and x < 3.15:                                                      # lying stack
                for j in range(3): B4.box((x + 0.11, 2.3, z0 + 0.02 + j * 0.04), (0.22 - j * 0.02, 0.17, 0.035), mats[rnd.randrange(7)])
                x += 0.27
            else:
                t = rnd.uniform(0.03, 0.055); h = gap * rnd.uniform(0.62, 0.9)
                B4.box((x + t / 2, 2.3, z0 + h / 2), (t, rnd.uniform(0.15, 0.19), h), mats[rnd.randrange(7)]); x += t + 0.004


def make_screen5():
    pages = make_pages5(); d0 = B4.BS.SPR
    wd = bpy.data.materials.get('lv_panel') or B4.flat('lv_desk', (0.45, 0.27, 0.15), 0.5)
    B4.box((3.6, 0.0, 3.0), (5.0, 5.4, 0.1), bpy.data.materials['lv_floor'])        # the model's roof is open over this corner (blue sky showed at the top): close it
    for xy in ((2.9, -1.0), (3.9, 0.6), (2.4, 1.2)):                                  # the room's lights are over the other end: light the desk corner
        bpy.ops.object.light_add(type='AREA', location=(xy[0], xy[1], 2.8)); o = bpy.context.object; o.data.energy = 150; o.data.size = 2.0; o.data.color = (1, 0.86, 0.7)
    B4.box(tuple(LV_DK + V((0, 0, LV_DH - 0.025))), (0.9, 0.55, 0.05), wd)           # desk top
    for sx in (-1, 1):
        for sy in (-1, 1): B4.box(tuple(LV_DK + V((sx * 0.4, sy * 0.23, (LV_DH - 0.05) / 2))), (0.05, 0.05, LV_DH - 0.05), wd)
    dress_shelf5()
    lp = G['laptop']; lp.location = LV_LP; lp.rotation_euler.z = math.atan2(LV_N.y, LV_N.x) - math.radians(90) + math.radians(90 + 90)   # screen side towards LV_N
    bpy.context.scene.view_settings.exposure = -0.4; G['card_gain'] = 2 ** 0.4   # character cards are emission: lift them by the same stops so faces stay WHITE
    lp.scale = tuple(v * 1.45 for v in lp.scale)                         # cartoon-readable laptop
    hp = os.path.join(d0, 'heartcard.png'); G.setdefault('props', {})
    if 'card' not in G['props']:                                         # the heart card in her hand (same card as shot 24)
        root = bpy.data.objects.new('card', None); bpy.context.collection.objects.link(root); o = B4.img_plane('heartcard_p', hp, 0.40, 0.30, emit=0.0)
        o.parent = root; o.rotation_euler.x = math.radians(90); o.location = (0, 0, 0.15); G['props']['card'] = root
    for o in bpy.data.objects:
        if o.name.startswith('throw_pillows_01_i'): o.location = (-1.9, 0.95, o.location.z)
    bpy.context.view_layer.update()
    G['scr_photo'].hide_render = True; G['scr_photo'].hide_viewport = True
    st = G['scr_stars']; m = st.data.materials[0]; nt = m.node_tree
    tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); tx.extension = 'EXTEND'; tx.interpolation = 'Cubic'
    G['scr5_img'] = {k: bpy.data.images.load(p) for k, p in pages.items()}; G['scr5_tx'] = tx; tx.image = G['scr5_img']['tall']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
    G['scr5_map'] = mp; G['scr5_bsdf'] = [next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')]
    G['scr5_wm'] = st.matrix_world.copy()
    cf = B4.img_plane('heartcard_flat5', hp, 0.40, 0.30, emit=0.0)                     # the card she slapped down stays on the desk (no vanish)
    cf.location = tuple(LV_DK + V((-0.3, -0.12, LV_DH + 0.004))); cf.rotation_euler = (0, 0, math.radians(-30)); cf.hide_render = True; G['cardflat5'] = cf


LV_SCR = LV_LP + V((0.073, 0.156, 0.204))               # screen centre (measured offset: laptop scaled 1.45, facing -115 deg)
LV_HD = V(head(tuple(LV_GL), 1.75))
def dir_(a): return V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
Z_ = lambda z: V((0, 0, z))
HANDS_HEAD = {s: [(s * 0.55, -0.12, 0.12), (s * 0.36, -0.52, 0.06)] for s in (1, -1)}   # both hands on her head
FINGER_UP = [(0.42, -0.28, 0.1), (0.42, -0.74, 0.12)]                                     # finger raised high (wind-up)
FINGER_DN = [(0.4, 0.22, 0.2), (0.36, 0.56, 0.3)]                                         # struck down to the trackpad (below the frame)
TYPE_DN = {s: [(s * 0.34, 0.3, 0.2), (s * 0.24, 0.6, 0.32)] for s in (1, -1)}              # typing: hands low in front (below the frame in close shots)
POINT_L = [(-0.3, 0.12, 0.2), (0.08, -0.1, 0.3)]                                           # left finger taps the card in the right hand


def typing5(f, s):
    b = 0.05 * math.sin(2 * math.pi * (f / 9.0 + (0 if s > 0 else 0.5)))                 # 9-frame tap cycle (no jitter)
    return [TYPE_DN[s][0], (TYPE_DN[s][1][0], TYPE_DN[s][1][1] - b, TYPE_DN[s][1][2])]


def lv_actor(f, cam, Pr, e, prop=None):
    return R('girl', tuple(LV_GL), to_cam(LV_GL, cam, 15), Pr, e, h=1.75, prop=prop)


def scr5(page, scroll=0.0, flash=0.0, pop=1.0):
    return dict(screen='stars', page5=page, scroll5=scroll, scr_flash=flash)


def eye_glints(f, f0, cam):                 # gold stars in her eyes ("five-star"): two glints on the eyes, toward the camera
    q = seg(f, f0, f0 + 26)
    if q <= 0 or q >= 1: return []
    c = V(cam) - LV_HD; c.z = 0; c.normalize(); sd = V((-c.y, c.x, 0)); k = math.sin(math.pi * q)
    return [(tuple(LV_HD + c * 0.32 + sd * s * 0.09 + Z_(0.0)), 0.06 * k * (1 + 0.25 * math.sin(f * 0.9))) for s in (1, -1)]


CAMS6 = {   # per shot (frame, cam, tgt, lens): every shot moves; her shots keep her WHOLE head in frame; screen inserts push slowly into the page
    's25_card':  [(1650, LV_HD + dir_(-62) * 1.6 + Z_(-0.15), LV_HD + Z_(-0.4), 24),
                  (1690, LV_HD + dir_(-52) * 1.3 + Z_(-0.08), LV_HD + Z_(-0.25) + dir_(38) * 0.13, 24),
                  (1716, LV_HD + dir_(-36) * 1.4 + Z_(0.02), LV_HD.lerp(LV_SCR, 0.28), 24)],
    's26_page':  [(1716, LV_SCR + dir_(-94) * 0.78 + Z_(0.06), LV_SCR + Z_(0.01), 26),
                  (1748, LV_SCR + dir_(-104) * 0.5 + dir_(168) * 0.05, LV_SCR + Z_(-0.01) + dir_(168) * 0.05, 28)],
    's27_shock': [(1748, LV_HD + dir_(-28) * 1.2 + Z_(-0.04), LV_HD + Z_(-0.17), 24),
                  (1770, LV_HD + dir_(-44) * 1.22 + Z_(-0.06), LV_HD + Z_(-0.16), 24),
                  (1794, LV_HD + dir_(-58) * 1.1 + Z_(-0.15), LV_HD + Z_(-0.26), 24)],
    's28_click': [(1794, LV_HD + dir_(-72) * 1.3 + Z_(-0.38), LV_HD + Z_(-0.3), 23),
                  (1822, LV_HD + dir_(-52) * 1.15 + Z_(-0.25), LV_HD.lerp(LV_SCR, 0.25) + Z_(-0.15), 24)],
    's29_fleet': [(1822, LV_SCR + dir_(-94) * 0.72 + Z_(0.05), LV_SCR, 26),
                  (1856, LV_SCR + dir_(-104) * 0.36, LV_SCR, 28)],
    's30_jaw':   [(1856, LV_HD + dir_(-36) * 1.0 + Z_(-0.05), LV_HD + Z_(-0.18), 24),
                  (1892, LV_HD + dir_(-56) * 1.45 + Z_(0.03), LV_HD + Z_(-0.36), 23)],
}


def camk(f, ks):             # Catmull-Rom through the keys, eased in and out (slow, never stuck)
    n = len(ks); f = min(max(f, ks[0][0]), ks[-1][0])
    i = max(0, min(n - 2, next((j for j in range(n - 1) if f < ks[j + 1][0]), n - 2)))
    t = seg(f, ks[i][0], ks[i + 1][0])
    if n == 2: t = 0.25 * t + 0.75 * ease(t)
    elif i == 0: t = 0.5 * t * t + 0.5 * t
    elif i == n - 2: t = 1.5 * t - 0.5 * t * t
    def cr(k):
        p0, p1, p2, p3 = (ks[max(0, i - 1)][k], ks[i][k], ks[i + 1][k], ks[min(n - 1, i + 2)][k])
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)
    return cr(1), cr(2), cr(3)


def act5(f, cam):            # her action + face for every frame of part 5 (big readable action about every second)
    Pr = dict(RR.idle((f % 46) / 46)); prop = None; e = 'suspicious'; sp = []
    if f < 1692:                                                                      # card up by her face, taps it, sly idea
        prop = 'card'; tap = E_(f, 1678, 1683) * (1 - E_(f, 1686, 1690))
        Pr['arms'] = arms(r=CUP_OUT1, l=mix(tap, OUT_ARMS[-1], POINT_L)); Pr['lean'] = -4 * E_(f, 1660, 1672)
        e = ('sus_r' if (f // 10) % 2 else 'suspicious') if f < 1680 else 'sly'
        Pr['hip_dy'] = -0.02 * math.sin(math.pi * seg(f, 1680, 1690))
    elif f < 1700:                                                                    # SLAPS the card down, body squash
        k = E_(f, 1692, 1696); Pr['arms'] = arms(r=mix(k, CUP_OUT1, FINGER_DN), l=mix(k, OUT_ARMS[-1], TYPE_DN[-1]))
        Pr['squash'] = 1 - 0.07 * math.sin(math.pi * seg(f, 1695, 1703)); Pr['lean'] = 6 * k; e = 'confident'
        if f < 1695: prop = 'card'
    elif f < 1764:                                                                    # types fast, shoulders bounce, leans into the screen
        k = E_(f, 1700, 1705); Pr['arms'] = arms(r=mix(k, FINGER_DN, typing5(f, 1)), l=mix(k, TYPE_DN[-1], typing5(f, -1))); Pr['hip_dy'] = -0.012 * abs(math.sin(math.pi * f / 9.0)) * k
        Pr['squash'] = 1 - 0.07 * math.sin(math.pi * seg(f, 1695, 1703))                # finish the slap squash (no jump)
        Pr['lean'] = 6 + 6 * E_(f, 1748, 1760); e = 'confident' if f < 1712 else ('smug' if f < 1752 else 'squint')
    elif f < 1794:                                                                    # "five-star": jolts back, arms fly up, stars in her eyes
        j = RR.aoxs(f - 1764, 2, 4, 2, 6, -0.3, 0.12); up = E_(f, 1764, 1770) * (1 - E_(f, 1784, 1792))
        Pr['arms'] = arms(r=mix(up, typing5(f, 1), [(0.45, 0.02, 0.2), (0.66, -0.3, 0.3)]), l=mix(up, typing5(f, -1), [(-0.45, 0.02, 0.2), (-0.66, -0.3, 0.3)]))
        Pr['lean'] = 12 * (1 - E_(f, 1764, 1769)) - 8 * up + 4 * E_(f, 1786, 1793); Pr['squash'] = 1 + 0.07 * j; Pr['air'] = 0.04 * max(0.0, j)
        e = 'shocked' if f < 1780 else 'crazy'; sp = eye_glints(f, 1765, cam)
    elif f < 1830:                                                                    # finger wound up HIGH, strikes down: click
        a_ = E_(f, 1797, 1806); d_ = E_(f, 1810, 1813)
        Pr['arms'] = arms(r=mix(d_, mix(a_, OUT_ARMS[1], FINGER_UP), FINGER_DN), l=OUT_ARMS[-1])
        Pr['lean'] = -6 * a_ * (1 - d_) + 9 * d_; Pr['squash'] = 1 - 0.06 * math.sin(math.pi * seg(f, 1812, 1820))
        e = 'sly' if f < 1810 else 'squint'
    else:                                                                             # leans in ... jaw drop, hands on her head, eye twitch
        j = RR.aoxs(f - 1866, 2, 4, 2, 6, -0.3, 0.12) if f >= 1866 else 0.0; hh = E_(f, 1876, 1882)
        Pr['arms'] = arms(r=mix(hh, OUT_ARMS[1], HANDS_HEAD[1]), l=mix(hh, OUT_ARMS[-1], HANDS_HEAD[-1]))
        Pr['lean'] = 10 * E_(f, 1856, 1862) * (1 - E_(f, 1864, 1869)) - 6 * E_(f, 1866, 1872); Pr['squash'] = 1 + 0.08 * j; Pr['air'] = 0.05 * max(0.0, j)
        e = 'squint' if f < 1866 else ('shocked' if f < 1878 else 'scared')
        if 1882 <= f < 1884 or 1886 <= f < 1888: e = 'squint'                       # eye twitch
    return Pr, e, prop, sp


def page5(f):                # what the screen shows
    if f < 1813: return scr5('tall', 1.6 * ease(seg(f, 1728, 1752)) + 0.3 * seg(f, 1752, 1812))   # company -> reviews scroll up (every face is his)
    if f < 1841: return scr5('load', 0.0, max(0.0, math.sin(math.pi * seg(f, 1813, 1821))))     # click flash, fleet loading
    return scr5('photo', 0.0, 0.6 * max(0.0, math.sin(math.pi * seg(f, 1841, 1847))))           # ONE photo pops in


def mk5(name):
    ks = CAMS6[name]; f0 = ks[0][0]; f1 = ks[-1][0]
    def shot(u, t, f):
        cam, tgt, lens = camk(f, ks); Pr, e, prop, sp = act5(f, cam)
        return look(cam, tgt, lens, lerp(-1.5, 1.5, seg(f, f0, f1)), car=None, sparks=sp, cardflat5=f >= 1695, actors=[lv_actor(f, cam, Pr, e, prop)], **page5(f))
    return shot


SHOTS2 = [
    ('s7_vanish', s7, 'morning', CUTS2[0], CUTS2[1], 'dissolve'),
    ('s8_back8', s8, 'night', CUTS2[1], CUTS2[2], 'dissolve'),
    ('s9_gate', s9, 'day', CUTS2[2], CUTS2[3], 'dissolve'),
    ('s10_remote', s10, 'day', CUTS2[3], CUTS2[4], 'dissolve'),
    ('s11_gps', s11, 'day', CUTS2[4], CUTS2[5], 'dissolve'),
    ('s12_street', s12, 'places', CUTS3[0], CUTS3[4], 'dissolve'),
    ('s13_dentist', s13, 'places', CUTS3[4], CUTS3[5], 'dissolve'),   # new sentence 'One Tuesday': dissolve (no fast travel)
    ('s14_guards', s14, 'day', CUTS3[5], CUTS3[6], 'dissolve'),
    ('s15_gone', s15, 'morning', CUTS4[0], CUTS4[1], 'dissolve'),
    ('s16_coffee', s16, 'morning', CUTS4[1], CUTS4[2], 'dissolve'),
    ('s17_driver', s17, 'morning', CUTS4[2], CUTS4[3], 'dissolve'),   # flashback: dissolve + warm light
    ('s19_garage', s19, 'garage', CUTS4[3], CUTS4[4], 'dissolve'),
    ('s20_day365', s20, 'morning', CUTS5[0], CUTS5[1], 'dissolve'),
    ('s21_envelope', s21, 'morning', CUTS5[1], CUTS5[2], 'dissolve'),
    ('s22_gifts', s22, 'morning', CUTS5[2], CUTS5[3], 'cut'),        # continuous with s21's last camera = one travel
    ('s24_card', s24, 'morning', CUTS5[3], CUTS5[4], 'dissolve'),
    ('s25_card', mk5('s25_card'), 'living', CUTS6[0], CUTS6[1], 'dissolve'),
    ('s26_page', mk5('s26_page'), 'living', CUTS6[1], CUTS6[2], 'cut'),      # insert: the company page (real render) -> reviews
    ('s27_shock', mk5('s27_shock'), 'living', CUTS6[2], CUTS6[3], 'cut'),
    ('s28_click', mk5('s28_click'), 'living', CUTS6[3], CUTS6[4], 'cut'),
    ('s29_fleet', mk5('s29_fleet'), 'living', CUTS6[4], CUTS6[5], 'cut'),    # insert: fleet loads, ONE photo
    ('s30_jaw', mk5('s30_jaw'), 'living', CUTS6[5], CUTS6[6], 'cut'),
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

# montage camera TRAVEL between places (user: "Camara travel where?"): short eased fly, crane up over the roofs, roll, switch at peak speed
FLY_TW = 0.15                                                    # 6 frames speeding up + 6 slowing down: the short montage beats keep a hold
FLY_H = {'s12_hotel': 7.0, 's12_cafe': 0.6, 's12_air': 7.0, 's13_dentist': 7.0}   # cafe: stay low, under the tree canopy
_state_c = B3.state_at
def state_at(f):
    s, nm = _state_c(f); t = f / FPS
    for j, sh in enumerate(B3.SHOTS):
        if sh[5] == 'fly' and abs(t - sh[3]) < FLY_TW:
            tb = sh[3]; a = B3.raw(j - 1, min(t, tb)); z = B3.raw(j, max(t, tb)); k = ease((t - (tb - FLY_TW)) / (2 * FLY_TW))
            b = FLY_H[sh[0]] * math.sin(math.pi * k)
            cam = V(a['cam']).lerp(V(z['cam']), k) + V((0, 0, b)); tg = V(a['tgt']).lerp(V(z['tgt']), k) + V((0, 0, 0.35 * b))
            fwd = V(z['cam']) - V(a['cam']); fwd.z = 0; fwd.normalize(); w = math.sin(math.pi * k) ** 0.6     # NO sideways slide (rule): look where we fly
            ahead = cam + fwd * 8 + V((0, 0, 3.5 if FLY_H[sh[0]] > 2 else 0.2)); tg = tg.lerp(ahead, w)   # fly forward, tilted a little up: roofs + trees stream past          # tilt UP into the sky over the gap (never the empty land), swoop down onto the next place
            s['cam'] = tuple(cam); s['tgt'] = tuple(tg); s['lens'] = lerp(a['lens'], z['lens'], k)
            s['roll'] = lerp(a.get('roll', 0), z.get('roll', 0), k) + 6 * math.sin(math.pi * k)
    return s, nm
B3.state_at = state_at


# ------------------------------------------------------------------ build: the wall clock (hands only, no numbers) + dust puff balls
PLANE_NOSE, PLANE_AXIS, PLANE_PITCH = 0.0, 'Y', -12.0
PLANE_HEAD = 180.0                                                         # heading for the sky crossing (+x), checked on a test frame                    # take-off direction / pitch (checked on a test frame)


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


def make_street():
    """Compact street at x=ST: warehouse | hotel + cafe terrace | airport apron with a plane, fronts at y~0, road at y=-6.6."""
    M_ = bpy.data.materials; pav, asph, wht = M_['pl_pav'], M_['pl_asph'], M_['road_line']
    a = B4.ground(1, pav); a.scale = (80, 12, 1); a.location = (ST, -0.5, 0.014)
    r = B4.ground(1, asph); r.scale = (100, 6.5, 1); r.location = (ST, -6.8, 0.015)
    for k in range(-12, 13): B4.box((ST + k * 4.0, -6.8, 0.022), (2.0, 0.15, 0.01), wht)
    w = B4.glb('warehouse', 11.0, static=True); w.location = (ST - 11, 6.5, 0)
    B4.set_mat(w, lambda m: B4.BR.pbr(bpy.data.materials.new('st_ware'), 'beige_wall_001', 3.0, tint=(0.3, 0.5, 0.9), bump=0.4))
    B4.inst('wooden_crate_01', [(ST - 15, -0.5, 10, 2.2), (ST - 14, -0.2, 40, 2.2)]); B4.inst('barrel_03', [(ST - 7.5, -0.8, 0, 1.6), (ST - 7.0, -0.2, 50, 1.6)])
    h = B4.glb('hotel', 18.4, axis=0, static=True); h.location = (ST + 4.5, 4.5, 0)
    for dx in (-1.4, 1.4): B4.BR.load_gltf('outdoor_table_chair_set_01', (ST + 11 + dx, -1.5, 0), 1.1, rot=math.radians(20 * dx))
    for dx in (8.0, 14.0): B4.BR.load_gltf('potted_plant_02', (ST + dx, -0.3, 0), 1.6)
    B4.inst('planter_box_02', [(ST + x, -0.6, 0, 1.6) for x in (-6, -2)]); B4.inst('street_lamp_02', [(ST + x, -4.6, 0) for x in (-22, -8, 6, 20)])
    ap = B4.ground(1, asph); ap.scale = (26, 22, 1); ap.location = (ST + 27, 8, 0.016)
    pl = B4.glb('plane', 11.0, axis=0, static=True); pl.location = (ST + 24, 8.0, 0); pl.rotation_euler.z = math.radians(-30)
    G['plane_fly'] = (pl, pl.location.copy(), pl.rotation_euler.copy())
    wall = bpy.data.materials.get('term_wall') or B4.flat('st_term', (0.92, 0.92, 0.95), 0.5)
    B4.cyl((ST + 36, 14, 8), 1.4, 16, wall, v=24); B4.cyl((ST + 36, 14, 17), 2.8, 2.6, B4.flat('st_glass', (0.4, 0.6, 0.75), 0.1), v=24)
    B4.inst('island_tree_02', [(ST + x, 14 + 4 * (i % 2), 37 * i, 1.6) for i, x in enumerate(range(-30, 20, 6))])
    B4.inst('shrub_02', [(ST + x, -1.0, 20 * i, 0.6) for i, x in enumerate((-12, -11, 13, 14, 15))])


def make_table():
    """The guards' little cafe table + two chairs outside the gate (shown with table=1)."""
    before = set(bpy.data.objects); B4.BR.load_gltf('outdoor_table_chair_set_01', (TABLE.x, TABLE.y, 0), 1.1, rot=0.0)
    G['gtable'] = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in G['gtable'] if '_chair_0' in o.name]:
        G['gtable'].remove(o); bpy.data.objects.remove(o, do_unlink=True)   # chairs hid the guards' legs/croissant (user: coffee scene mistake); deleted, a hide gets undone by the shared hide/unhide
    for o in G['gtable']: o.hide_render = True


def make_tyre():
    """A new tyre: black rubber torus + silver rim (held, then pushed onto the hub)."""
    rub = B4.flat('tyre_rub', (0.03, 0.03, 0.035), 0.7); rim = B4.flat('tyre_rim', (0.32, 0.33, 0.36), 0.25, metal=1.0); cap = B4.flat('tyre_cap', (0.85, 0.86, 0.9), 0.15, metal=1.0)
    root = bpy.data.objects.new('tyre', None); bpy.context.collection.objects.link(root)
    inner = bpy.data.objects.new('tyre_in', None); bpy.context.collection.objects.link(inner); inner.parent = root; inner.rotation_euler = (math.radians(90), 0, 0)
    def add(o, m): o.data.materials.append(m); o.parent = inner; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.105, major_segments=48, minor_segments=16); add(bpy.context.object, rub)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.19, depth=0.1, vertices=40); add(bpy.context.object, rim)
    for i in range(5):                                                                   # 5 bright spokes + lug nuts: the spin READS
        a_ = i * 2 * math.pi / 5
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.1 * math.cos(a_), 0.1 * math.sin(a_), 0.055), rotation=(0, 0, a_)); o = bpy.context.object; o.scale = (0.17, 0.045, 0.02); add(o, cap)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.014, depth=0.03, location=(0.045 * math.cos(a_ + 0.63), 0.045 * math.sin(a_ + 0.63), 0.07)); add(bpy.context.object, rub)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.04, location=(0, 0, 0.065)); add(bpy.context.object, cap)
    G['tyre'] = root
    # air wrench (held prop): grey body + black grip + socket
    w = bpy.data.objects.new('wrench', None); bpy.context.collection.objects.link(w)
    gm = B4.flat('wr_body', (0.55, 0.57, 0.6), 0.3, metal=1.0); bk = B4.flat('wr_grip', (0.05, 0.05, 0.06), 0.6); yl = B4.flat('wr_band', (0.95, 0.7, 0.05), 0.4)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.22, location=(0, 0, 0.2), rotation=(0, math.radians(90), 0)); o = bpy.context.object; o.data.materials.append(gm); o.parent = w
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.16, location=(-0.06, 0, 0.1)); o = bpy.context.object; o.data.materials.append(bk); o.parent = w
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.08, location=(0.14, 0, 0.2), rotation=(0, math.radians(90), 0)); o = bpy.context.object; o.data.materials.append(yl); o.parent = w
    w['ext'] = (0.3, 0.1, 0.25); G.setdefault('props', {})['wrench'] = w; B4.HELD['wrench'] = (0.42, 0)
    for c in [w] + list(w.children_recursive): c.hide_render = True
    for c in [root] + list(root.children_recursive): c.hide_render = True


def make_env5():
    """Envelope: flat cream paper, V flap, red wax seal (the glb read as a box)."""
    root = bpy.data.objects.new('env5', None); bpy.context.collection.objects.link(root)
    pap = B4.flat('env5_pap', (0.93, 0.88, 0.76), 0.65); flp = B4.flat('env5_flap', (0.85, 0.78, 0.64), 0.65); wax = B4.flat('env5_wax', (0.7, 0.04, 0.05), 0.35)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.004)); o = bpy.context.object; o.scale = (0.34, 0.22, 0.008); o.data.materials.append(pap); o.parent = root
    bm = bpy.data.meshes.new('env5_flap'); bm.from_pydata([(-0.17, 0.11, 0.0095), (0.17, 0.11, 0.0095), (0, -0.02, 0.0095)], [], [(0, 1, 2)]); o = bpy.data.objects.new('env5_flap', bm)
    bpy.context.collection.objects.link(o); o.data.materials.append(flp); o.parent = root
    bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.008, location=(0, -0.015, 0.012)); o = bpy.context.object; o.data.materials.append(wax); o.parent = root
    root['ext'] = (0.34, 0.22, 0.02); G.setdefault('props', {})['env5'] = root
    for c in [root] + list(root.children_recursive): c.hide_render = True


def make_dust(n=16):
    m = B4.flat('dust', (0.78, 0.7, 0.58), 0.95); G['dust'] = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -50)); o = bpy.context.object
        o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.hide_render = True; G['dust'].append(o)


def build(which):
    sc = B5.build(which)
    if which in ('night', 'morning', 'day'): make_clock()
    if which == 'morning': make_table(); make_env5()
    if which == 'garage': make_tyre()
    if which == 'living': make_screen5()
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
    if 'plane_fly' not in G:                                                   # the parked airport plane (AIR+(2,4)) is the one that takes off
        pls = [o for o in sc.objects if o.parent is None and (o.location - V((B4.AIR[0] + 2.0, B4.AIR[1] + 4.0, 0))).length < 0.3]
        G['plane_fly'] = (pls[0], pls[0].location.copy(), pls[0].rotation_euler.copy()) if pls else None
    for o in G.get('gtable', []): o.hide_render = not s.get('table')
    ev = s.get('env5')
    if ev is not None and G.get('props', {}).get('env5') is not None:
        r = G['props']['env5']; x0, y0, z0 = ev[0]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        if 'env5_pose' not in G or (G['env5_pose'][0] - V((x0, y0, 0))).length > 1e-4:   # ray cast ONCE, hitting only the CAR (a leaning girl must never lift it)
            carset = set([G['car']] + list(G['car'].children_recursive)) if G.get('car') is not None else set()
            o0 = V((x0, y0, z0 + 1.2)); hit = False
            for _ in range(8):
                h_, loc, nrm, _i, ob, _m = bpy.context.scene.ray_cast(dg, o0, V((0, 0, -1)))
                if not h_: break
                if ob in carset: hit = True; break
                o0 = loc + V((0, 0, -0.002))
            G['env5_pose'] = (V((x0, y0, 0)), hit, loc.copy() if hit else None, nrm.copy() if hit else None)
        _, hit, loc, nrm = G['env5_pose']
        if hit:
            r.location = loc + nrm * 0.006; r.rotation_euler = V((0, 0, 1)).rotation_difference(nrm).to_euler()
            r.rotation_euler.rotate_axis('Z', math.radians(deg(NOSE) + 90)); r.rotation_euler.rotate_axis('X', math.radians(ev[1] + 14))   # flutter about its top edge
        for c in [r] + list(r.children_recursive): c.hide_render = False
    if G.get('card_gain'):
        for c in G.get('cards', []):
            for n in c.data.materials[0].node_tree.nodes:
                if n.type == 'EMISSION': n.inputs['Strength'].default_value = G['card_gain']
    if G.get('cardflat5') is not None: G['cardflat5'].hide_render = not s.get('cardflat5', False)
    if G.get('scr5_map') is not None and s.get('page5'):                       # screen page: tall company/review page scrolls; fleet pages; flash on the click
        pg = s['page5']; G['scr5_tx'].image = G['scr5_img'][pg]; mp = G['scr5_map']
        if pg == 'tall':
            k = PG_H / PG_TALL; v0 = 1 - k - s.get('scroll5', 0.0) * k
            mp.inputs['Scale'].default_value = (1, k, 1); mp.inputs['Location'].default_value = (0, max(0.0, v0), 0)
        else:
            mp.inputs['Scale'].default_value = (1, 1, 1); mp.inputs['Location'].default_value = (0, 0, 0)
        for b in G['scr5_bsdf']: b.inputs['Emission Strength'].default_value = 0.45 + 3.0 * s.get('scr_flash', 0.0)
    if G.get('tyre') is not None:
        ty = s.get('tyre')
        for c in [G['tyre']] + list(G['tyre'].children_recursive): c.hide_render = ty is None
        if ty: G['tyre'].location = V(ty[0]); G['tyre'].rotation_euler = (0, ty[1], 0)   # spin about the wheel axis (y)
    hi = tuple(n + '_i' for n in s.get('hide_inst', ()))                       # hide instanced props (e.g. the hydrant in front of his legs)
    if '_inst_roots' not in G: G['_inst_roots'] = [o for o in sc.objects if o.type == 'EMPTY' and o.name.startswith('fire_hydrant_i')]
    for r in G['_inst_roots']:
        for c in r.children_recursive: c.hide_render = bool(hi) and r.name.startswith(hi)
    if G['plane_fly'] and s.get('plane_xyz'):                                    # plane flying across the sky (shot 12)
        o = G['plane_fly'][0]; o.location = V(s['plane_xyz']); o.rotation_euler = G['plane_fly'][2].copy(); o.rotation_euler.z = math.radians(PLANE_HEAD); o.scale = (2.6, 2.6, 2.6)
    elif G['plane_fly']:
        o, L0, R0_ = G['plane_fly']; q = s.get('plane', 0.0); fw = V((math.cos(R0_.z + math.radians(PLANE_NOSE)), math.sin(R0_.z + math.radians(PLANE_NOSE)), 0))
        o.location = L0 + fw * (26 * q * q) + V((0, 0, 16 * max(0, q - 0.25) ** 1.4)); o.rotation_euler = R0_.copy()
        o.rotation_euler.rotate_axis('X' if PLANE_AXIS == 'X' else 'Y', math.radians(PLANE_PITCH * min(1, max(0, q - 0.2) * 3)))
    if '_sunr' not in G: G['_sunr'] = [(o, o.rotation_euler.z) for o in sc.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    for o, z0 in G['_sunr']: o.rotation_euler.z = z0 + math.radians(150) * s.get('sweep', 0.0)    # shadows sweep: time passes
    k = s.get('dusk', 0.0)                                                    # day -> night time-lapse: sun fades + goes blue, sky darkens
    if '_sun0' not in G:
        G['_sun0'] = [(o, o.data.energy, tuple(o.data.color)) for o in sc.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
        w = sc.world; G['_bg0'] = [(n, n.inputs['Strength'].default_value) for n in (w.node_tree.nodes if w and w.use_nodes else []) if n.type == 'BACKGROUND']
    for o, e0, c0 in G['_sun0']:
        o.data.energy = e0 * (1 - 0.88 * k); o.data.color = tuple(a_ + (b_ - a_) * k for a_, b_ in zip(c0, (0.55, 0.65, 1.0)))
    for n, b0 in G['_bg0']: n.inputs['Strength'].default_value = b0 * (1 - 0.8 * k)
    fl = s.get('flash', 0.0)                                                    # flashback: warm golden sun (memory look)
    if fl:
        for o, e0, c0 in G['_sun0']: o.data.energy = e0 * 1.15; o.data.color = tuple(a_ + (b_ - a_) * 0.85 * fl for a_, b_ in zip(c0, (1.0, 0.74, 0.5)))
    d = s.get('dust', [])
    for j, o in enumerate(G.get('dust', [])):
        if j < len(d): o.location = d[j][0]; o.scale = (d[j][1],) * 3; o.hide_render = False
        else: o.hide_render = True


def main():
    import time
    a = sys.argv[1:]; rng = None; only = None; pre = None
    if '--pre' in a: i = a.index('--pre'); pre = a[i + 1]; a = a[:i] + a[i + 2:]          # shot number (12) or sub-shot name (s12_hotel)
    if '--range' in a: i = a.index('--range'); rng = (int(a[i + 1]), int(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--frames' in a: i = a.index('--frames'); only = [int(x) for x in a[i + 1].split(',')]; a = a[:i] + a[i + 2:]
    which = a[0]
    shots = {}
    for sh in B3.SHOTS: shots.setdefault(int(sh[0].split('_')[0][1:]), sh)          # first sub-shot of each shot number
    if pre:
        if pre.isdigit(): nm, fn, st, t0, t1, tr = shots[int(pre)]; out_dir = os.path.join(B3.FR, f'pre{int(pre):02d}')
        else: nm, fn, st, t0, t1, tr = next(sh for sh in B3.SHOTS if sh[0] == pre); out_dir = os.path.join(B3.FR, f'pre_{pre}')
        f0 = F(t0); frames = list(range(f0 - B5.DISS, f0))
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
        if pre and pre in LIVE_PRE:                                         # LIVE pre-roll: the incoming shot already moving under the dissolve (no frozen frame)
            s = fn(0, f / 30.0, f); BA.life(s, nm, f / 30.0); nmx = nm
            for x in s['actors']: B3.move(x, f / 30.0)
        elif pre:
            s = fn(0, t0, F(t0)); BA.life(s, nm, t0); nmx = nm
            for x in s['actors']: B3.move(x, t0)
        else:
            s, nmx = B3.state_at(f)
        s['_t'] = f / 30.0; apply(sc, s)
        if pre and n > 0 and pre not in LIVE_PRE:                                                   # held frame: copy the first render
            import shutil; shutil.copy(os.path.join(out_dir, f'{frames[0]:04d}.png'), os.path.join(out_dir, f'{f:04d}.png')); continue
        sc.render.filepath = os.path.join(out_dir, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        if n % 10 == 0: print(f'frame {f} shot {nmx} {n + 1}/{len(frames)} {(time.time() - t0_) / (n + 1):.1f}s/frame', flush=True)


LIVE_PRE = ('16', '17', '20', '21', '24', '25')   # user: coffee transitions froze (held first frame) -> render the incoming shot moving


if __name__ == '__main__':
    main()

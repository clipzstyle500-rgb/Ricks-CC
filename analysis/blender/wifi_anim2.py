#!/usr/bin/env python3
"""Wi-Fi road shots 7-11 (15.09-23.36 s, frames 453-700). Same street, words and people as wifi_anim.py.
C  443-598  shots 7-9 one camera travel: the blue car races in and brakes > the driver pops out of his window and speaks > up over the car: the school bus rolls in
D  588-710  shots 10-11 one camera travel: faces and phones in the bus > back past the second bus > high over the queue > down to the angry rich man in his Porsche
python wifi_anim2.py --frames C500,D640 | --range C 443 599  [--scale 66.67] [--samples 6]"""
import wifi_anim as A, wifi_bus as BUS
from wifi_anim import *
import numpy as np
X = TW.X; BA = TW.BA
# ------------------------------------------------------------------ people in the cars and buses
SP2 = {'dr_blue': dict(bendy=True, main=(250, 120, 60), collar=(255, 246, 220), top='sweater', shape='egg', build=1.05, tall=1.0, legs_k=.8, shoe_col=(60, 60, 90), hair='quiff', hair_col=(74, 44, 34)),
       'dr_bus': dict(TW.SP['pt_post'], main=(52, 150, 110), hat_col=(30, 96, 76), mustache='curly', must_col=(90, 56, 36)), 'dr_bus2': dict(TW.SP['pt_post'], main=(150, 90, 190), hat_col=(96, 50, 130), hair_col=(60, 40, 40))}
for n_, b_, ch in (('ps0', 'pt_kid', dict(main=(70, 170, 230), hair_col=(60, 40, 34))), ('ps1', 'pt_granny', dict(main=(120, 90, 190))), ('ps2', 'pt_teen', dict(main=(240, 90, 90), hat_col=(50, 120, 190))), ('ps3', 'pt_lady', dict(main=(236, 110, 150), hair_col=(70, 44, 36))), ('ps4', 'pt_stroll', dict(main=(60, 140, 100), hat_col=(120, 80, 60))), ('ps5', 'pt_girl', dict(main=(90, 190, 170))), ('ps6', 'pt_baker', {}), ('ps7', 'pt_kid', dict(main=(150, 210, 90), hair_col=(226, 120, 50))), ('ps8', 'pt_seller', dict(sec=(70, 110, 200), hat_col=(200, 70, 60)))): SP2[n_] = dict(TW.SP[b_], **ch)
HT = dict(dr_blue=1.55, dr_bus=1.55, dr_bus2=1.55, ps0=1.36, ps1=1.44, ps2=1.48, ps3=1.46, ps4=1.52, ps5=1.42, ps6=1.50, ps7=1.36, ps8=1.52, jeer0=1.66, jeer1=1.2, jeer2=1.72)
for n_, b_ in (('jeer0', 'ps3'), ('jeer1', 'ps7'), ('jeer2', 'ps8')): SP2[n_] = dict(SP2[b_])
for n_, s_ in SP2.items(): RS.S[n_] = s_; B5.SPEC[n_] = n_; T.DM[n_] = HT[n_] / 2.69; T.H[n_] = HT[n_]
CROP = {}                                                                              # kind -> world height below which the card is cut (inside a car)
_place = B5._old_place
def place(RA, cam):
    _place(RA, cam)
    for i, a in enumerate(RA):
        c = max(0., min(.9, (CROP.get(a['kind'], -9) - a['P'][2]) / a['h'])); me = BA.card(i).data
        for k in (0, 1): me.vertices[k].co.z = c; me.uv_layers[0].data[k].uv[1] = c
        me.update()
B5._old_place = place

# ------------------------------------------------------------------ the lane: distance s along the road -> place and direction
OFF = .86; _y = np.linspace(-14, 90, 4200); _x = np.array([W.bend(float(v)) for v in _y]); _t = np.gradient(_x, _y); _l = np.sqrt(1 + _t ** 2); LX, LY = _x + OFF / _l, _y - OFF * _t / _l; _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(LX), np.diff(LY)))]); _s -= np.interp(0, LY, _s)
def lane(s): return V((float(np.interp(s, _s, LX)), float(np.interp(s, _s, LY)), 0))
def onlane(o, s, axle, sc_=1.0, rock=0, pitch=0):
    a, b = lane(s - axle), lane(s + axle); d = b - a; o.location = (a + b) / 2; o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(pitch), math.radians(rock), -math.atan2(d.x, d.y)); o.scale = (sc_,) * 3
    bpy.context.view_layer.update() if 0 else None; return Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ Matrix.Scale(sc_, 4)
def drive(f, end, v, n, stop, creep=.012):
    """Rolls in with v m per frame, brakes evenly during n frames, stands at `end` on frame `stop`, then creeps."""
    u = stop - f
    return end + (0 if u <= 0 else v * u * u / (2 * n) if u < n else v * n / 2 + v * (u - n)) - creep * max(0, f - stop)
def nod(f, stop, a=1.0): t = f - stop; return a * (math.exp(-t / 7) * math.cos(t * .55) if t >= 0 else seg(f, stop - 14, stop))    # nose dips while braking, then springs back
SB = .92
def s_car(f): return drive(f, 4.9, .62, 34, 504)
def s_bus1(f): return drive(f, 11.0, .36, 44, 588)
def s_bus2(f): return drive(f, 19.0, .36, 44, 614)
def s_por(f): return drive(f, 25.6, .46, 28, 652)

def build():
    sc = A.build(); G['bus1'] = BUS.school_bus(); G['bus2'] = BUS.copy_bus(G['bus1']); r = G['car']; loc = Matrix.Translation((-3.40, 5.60, 0)) @ Matrix.Rotation(math.radians(float(A.opt('--crot', -48)) + 90), 4, 'Z'); G['porM'] = loc.inverted() @ r.matrix_world.copy()
    X['phone2'] = []; li = bpy.data.lights.new('fill', 'SUN'); li.energy = 1.5; li.color = (1, .92, .80); li.use_shadow = False; G['fill'] = bpy.data.objects.new('fill', li); bpy.context.collection.objects.link(G['fill']); G['fill'].rotation_euler = V((-.80, .35, -.45)).to_track_quat('-Z', 'Y').to_euler()
    for i in range(9): e = bpy.data.objects.new('ph2', None); bpy.context.collection.objects.link(e); [setattr(c, 'parent', e) for c in [bpy.context.collection.objects.link(q) or q for q in [o.copy() for o in X['phone'][0].children]]]; X['phone2'].append(e)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('tk', 'Sphere')) and 7.6 < o.matrix_world.translation.x < 15.4 and 20.2 < o.matrix_world.translation.y < 27.8]: o.hide_render = True   # this tree stood in the camera path
    a = set(bpy.data.objects); W.sunf_(); p1 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
    for k in range(64): y = 19.5 + .24 * k; t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = 3.65 + .40 * (k % 3); pl.append((W.bend(y) - o_ / l, y + o_ * t / l, -.02, R.uniform(-14, 14), R.uniform(.95, 1.3)))
    W.dup_now(p1, pl); a = set(bpy.data.objects); W.berry_(); p2 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
    for k in range(40): y = 18.4 + .34 * k; t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = 3.6 + .42 * (k % 2); pl.append((W.bend(y) + o_ / l, y - o_ * t / l, -.02, 50 * k, R.uniform(1., 1.35)))
    W.dup_now(p2, pl); q = random.Random(12)                                              # small meadow flowers in the grass beside the berries
    for c in ((.95, .93, .90), (.98, .62, .03), (.92, .16, .38), (.42, .20, .75)):
        a = set(bpy.data.objects); m = flat('mf', c, .5); g = flat('mfg', (.09, .36, .03), .6); sweep('mfs', [(0, 0, 0), (.01, 0, .26)], .010, g, 6); [ball((.055 * math.cos(k * 1.257), .055 * math.sin(k * 1.257), .27), .040, m, (1, 1, .5), 10) for k in range(5)]; ball((0, 0, .285), .030, flat('mfc', (.95, .55, .02) if c[1] != .62 else (.40, .16, .03), .6), seg=10); p3 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
        for _ in range(75): y = q.uniform(12, 33); t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = q.uniform(4.5, 9.0) * (1 if q.random() < .75 else -1); x_, y_ = W.bend(y) + o_ / l, y - o_ * t / l; (y_ > 17.8 or o_ < 0) and pl.append((x_, y_, -.03, q.uniform(0, 360), q.uniform(.9, 1.5)))
        W.dup_now(p3, pl)
    bpy.context.view_layer.update(); return sc


def headz(n): return (RS.S[n]['legs_k'] - T.heady(n)) * HT.get(n, T.H[n]) / 2.69                          # height of the head's middle above the feet
# ------------------------------------------------------------------ acting: cars
def dmouth(f, rest):                                                                   # the driver's mouth: only while HIS voice sounds (499-537)
    x = float(max(rms()[f:f + 2])) if 498 <= f < 538 else 0
    return rest if x < .13 else (('o', 'grin_open', 'teeth'), ('grin_open', 'o', 'laugh'))[x > .5][(f // 2 * 7) % 3]
for m_ in ('o', 'grin_open', 'laugh', 'teeth'): E['wow_' + m_] = dict(E['shocked'], mouth=m_)
E['grump'] = dict(E['angry'])
def driver(f, M):
    k = 'dr_blue'; up = E_(f, 492, 501); ov = .14 * math.sin(math.pi * seg(f, 498, 509)); b = math.sin(f * .42); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = -(7 * up + 22 * ov + 3.0 * b); Pr['hip_dy'] = -.02 * b
    P_ = M @ V((lerp(-.55, -.78, up), -.62, 0)); P_.z = lerp(.72, 1.36, up) + .25 * ov - headz(k); ang = 14
    Pr['arms'] = {-1: [(-.50, .12 - .05 * b, .06), (-.86, -.16 - .14 * b, .10)], 1: [(.46, .16, .10), (.78, .06 + .05 * b, .16)]}; e = 'deadpan' if f < 494 else 'wow_' + dmouth(f, 'o') if f < 538 else blink(f, 538, 'eye_wide', 'happy')
    CROP[k] = .70; return k, P_, ang, Pr, e
PASS = {1: ('ps0', 'ps1', 'ps2', 'ps3', 'ps4', 'ps5'), 2: ('ps6', 'ps7', 'ps8', 'ps1', 'ps2', 'ps0')}
def rider(n, i, f, M, side, act, t0):
    """Somebody at bus window i: body stands on the bus floor, head and arms in the window. Looks bored, sees the road (t0), jumps to the window."""
    L = (24, 28, 32, 20, 28, 24)[i]; g = 2 * ((f + 7 * i) // 2); p = (g % L) / L; s_, c_ = math.sin(2 * math.pi * p), math.cos(2 * math.pi * p); u = round(E_(2 * (f // 2), t0, t0 + 8), 2); Pr = dict(RR.idle(0), breathe=0); h = HT[n]; q = round; Pr['lean_side'] = q(5 * s_ * u, 1); Pr['hip_dy'] = q(.03 * c_ * u, 3)
    P_ = M @ V((side * lerp(.42, .70, u), BUS.SEAT[i] + .05 * s_ * u, 0)); P_.z = 1.75 - headz(n) + .03 * math.sin(math.pi * seg(f, t0, t0 + 10)) + .02 * s_ * u; ang = 14
    if act == 'phone': Pr['arms'] = {1: T.reach(n, Pr, ang, 1, .60, headz(n) * 2.69 / h - .28 + .05 * s_, .10, .05), -1: [(-.34, .22, 0), (-.40, .10 - .06 * s_, .08)]}
    elif act == 'wave': Pr['arms'] = {1: [(.34, -.02, .04), (.46 + .12 * s_, -.44, .05)], -1: [(-.34, .20, .04), (-.42, .02, .08)]}
    else: Pr['arms'] = {s: [(s * .34, .04 - .06 * s_ * s, .04), (s * .44, -.30 - .10 * s_ * s, .06)] for s in S1}
    if u < .5: Pr['arms'] = {s: RR.default_arm(s) for s in S1}
    return n, P_, ang, Pr, ('deadpan' if f < t0 + 2 else 'jumpy' if f < t0 + 14 else ('glad', 'glad2', 'glad')[i % 3])
def busman(n, f, M, t0):
    p = ((2 * (f // 2)) % 24) / 24; s_ = math.sin(2 * math.pi * p); Pr = dict(RR.idle(0), breathe=0, lean_side=round(4 * s_, 1), hip_dy=0); Pr['arms'] = {s: [(s * .30, .16, .10), (s * .22, .06 + .04 * s_ * s, .22)] for s in S1}; P_ = M @ V((-.46, -1.45, 0)); P_.z = 1.80 - headz(n); return n, P_, 8, Pr, 'deadpan' if f < t0 else 'jumpy' if f < t0 + 16 else 'glad'
def richcar(f, M):
    """Stuck: hits the horn, comes out of the window, shakes his fist, both arms up, sinks down."""
    k = KR; u = E_(f, 654, 663); ov = math.sin(math.pi * seg(f, 660, 671)); pm = math.sin((f - 660) * 2 * math.pi / 11); up = E_(f, 684, 690); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = -5 * u - 6 * ov + 5 * pm * u; Pr['hip_dy'] = -.03 * pm * u
    P_ = M @ V((lerp(.70, 1.06, u), .02, 0)); P_.z = lerp(.85, 1.52, u) + .10 * ov - headz(k); ang = 340; a1 = [(.56, .08 - .06 * pm, .12), (.84, -.34 - .18 * pm, .16)]; a2 = [(-.52, .20, .12), (-.80, .16, .18)]
    Pr['arms'] = {1: a1, -1: mixP(up, a2, [(-.56, .06 + .06 * pm, .12), (-.84, -.36 + .16 * pm, .16)])}; e = 'shocked' if f < 668 else blink(f, 668, 'shocked', 'grump') if f < 672 else 'grump'; CROP[k] = .93; return k, P_, ang, Pr, e
def queue(f, S):
    dip = nod(f, 504, 1.5); jig = lambda st: .25 * math.sin(f * .9) if f > st else 0
    G['M'] = dict(car=onlane(G['cars'][0], s_car(f), 1.2, 1, 0, dip), bus1=onlane(G['bus1'], s_bus1(f), 2.6, SB, .4 * math.sin(f * .21), nod(f, 588, .9)), bus2=onlane(G['bus2'], s_bus2(f), 2.6, SB, .4 * math.sin(f * .23 + 1), nod(f, 614, .9)))
    e = bpy.data.objects.get('porE') or bpy.data.objects.new('porE', None); G['M']['por'] = M = onlane(e, s_por(f), 1.25, 1, .5 * math.sin(f * 1.1) * (f > 652), nod(f, 652, 1.6)); G['car'].matrix_world = M @ G['porM']


# ------------------------------------------------------------------ hooks into the first animation
_painter, _people, _apply = A.painter, TW.people, TW.apply
def rich2(f, cam, S): return KR, V((0, 0, -60)), 30, dict(RR.idle(0), breathe=0), 'smug', (0, 0)
def painter2(f, cam):
    q = list(_painter(f, cam)); Pr = q[3]; b = math.sin(2 * math.pi * f / 26); Pr['lean_side'] = 3.5 * b; Pr['hip_dy'] = .03 + .03 * abs(b)
    j = math.sin(math.pi * seg(f, 503, 513)); Pr['air'] = .10 * j; q[4] = 'lookL' if f < 500 else 'happy' if f < 566 else 'smug'
    if f > 540: Pr['arms'][-1] = mixP(E_(f, 542, 550), Pr['arms'][-1], [(-.44, .06, .04), (-.60, -.26 + .10 * b, .10)])                 # come in, come in
    Pr['arms'][1] = T.reach(KQ, Pr, q[2] % 360, 1, .78, 1.22, .12, .06); return tuple(q)
def people2(f, cam, S):
    if S in 'AB': return _people(f, cam, S)
    out = _people(f, cam, 'B'); out = [(n, V((P_.x - W.bend(P_.y) + W.bend(P_.y + 9.5), P_.y + 9.5, 0)) if n == 'pt_stroll' else P_, a, Pr, e) for n, P_, a, Pr, e in out]; queue(f, S); M = G['M']; X['ph2at'] = []
    if S == 'D': out = [q for q in out if q[0] not in ('pt_post', 'pt_stroll')]                     # their heads would stick out over the bus roof
    act = ('phone', 'wave', 'phone', 'cheer', 'phone', 'wave'); side = -1 if S == 'C' else 1
    if S == 'C' and f > 488: out.append(driver(f, M['car']))
    for b, t0, st in ((1, 574 if S == 'C' else 560, 'bus1'), (2, 616, 'bus2')):
        if S == 'C' and (b == 2 or f < 500): continue
        out.append(busman(('dr_bus', 'dr_bus2')[b - 1], f, M[st], t0))
        for i, n in enumerate(PASS[b]):
            if S == 'D' and b == 2 and n in ('ps0', 'ps1', 'ps2'): n = {'ps0': 'ps5', 'ps1': 'ps3', 'ps2': 'ps4'}[n]
            q = rider(n, i, f, M[st], side, act[i], t0 + 3 * i); out.append(q); f > t0 + 3 * i + 5 and act[i] == 'phone' and X['ph2at'].append((q, 2 * ((f + 7 * i) // 2) % (24, 28, 32, 20, 28, 24)[i] / (24, 28, 32, 20, 28, 24)[i]))
    if S == 'D':
        out.append(richcar(f, M['por']))
        for n, s0, o_, a_, act_, L in (('jeer0', 27.6, -2.75, 12, 'cheer', 24), ('jeer1', 24.6, -2.65, 16, 'hop', 26), ('jeer2', 26.2, -2.8, 20, 'wave', 28)):
            p, r = lane(s0), lane(s0 + .1) - lane(s0); r.normalize(); w = p + V((r.y, -r.x, 0)) * (o_ - OFF); P_, Pr = TW.pose(n, HT[n], (w.x, w.y), a_, act_, L, 9, f, 'D'); out.append((n, P_, a_, Pr, 'laughing' if f > 650 else 'glad'))
    return out
def apply2(f, cam, S):
    _apply(f, cam, S)
    if S in 'AB': return
    for i, e in enumerate(X['phone2']):
        if i >= len(X['ph2at']): e.location = (0, 0, -60); continue
        (n, P_, ang, Pr, _), p = X['ph2at'][i]; D = HT[n] / 2.69; e.location = TW.off_(P_, D, cam, .60, headz(n) / D - .12 + .05 * math.sin(2 * math.pi * p), .10); e.rotation_euler = (0, math.radians(8), math.atan2(cam[1] - P_.y, cam[0] - P_.x) + math.pi / 2); e.scale = (1.45,) * 3
    for e, _w in X['fly']: e.location = (0, 0, -60)
    G['fill'].hide_render = S != 'D'
A.rich = rich2; A.painter = painter2; TW.people = people2; TW.apply = apply2
A.CAMS.update({
    'C': [(443, (-.95, -3.9, .50), (.75, 8, 1.15), 27.5, 2.0), (474, (-1.10, -2.3, .62), (.85, 7, 1.0), 27.5, 1.2), (502, (-1.62, .10, 1.10), (.02, 4.7, 1.12), 27.5, -.6), (536, (-1.95, 1.05, 1.60), (-.05, 5.0, 1.20), 27.5, -1.4), (566, (-1.95, .10, 3.0), (.25, 6.6, 1.45), 27.5, -.4), (599, (-1.55, -1.0, 4.15), (.45, 7.6, 1.30), 27.5, .8)],
    'D': [(588, (4.30, 12.9, 1.95), (1.70, 11.6, 1.75), 27.5, -1.6), (618, (5.1, 12.9, 2.8), (2.10, 13.8, 1.70), 27.5, -.8), (654, (5.9, 13.4, 4.7), (4.0, 17.2, 1.45), 27.5, .4), (682, (7.1, 15.4, 3.8), (5.7, 20.9, 1.35), 27.5, .8), (711, (8.3, 17.7, 2.2), (6.65, 22.6, 1.42), 27.5, -.6)]})


def apply(sc, S, f):
    A.apply(sc, S, f)
    if S in 'AB': return
    queue(f, S)                                                                         # A.apply hides the cars
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build(); print('built %.0fs' % (time.time() - t0), flush=True)
    print('PLACES', [(n, [round(c, 2) for c in lane(s)]) for n, s in (('car', 4.9), ('bus1', 11), ('bus2', 19), ('por', 25.6))])
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

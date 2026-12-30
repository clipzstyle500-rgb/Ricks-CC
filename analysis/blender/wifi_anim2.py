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
HT = dict(dr_blue=1.55, dr_bus=1.24, dr_bus2=1.24, ps0=1.06, ps1=1.10, ps2=1.10, ps3=1.10, ps4=1.14, ps5=1.08, ps6=1.12, ps7=1.06, ps8=1.14, jeer0=1.66, jeer1=1.2, jeer2=1.72)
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
SB = .92; SC_ = 8.8                                                                   # the car stops BEHIND the painted words, the queue behind it
BK = {'v': 0}                                                                         # take C: everything half a metre further back, so the nose leaves the letters free
def s_car(f): return drive(f, SC_ + BK['v'], .62, 34, 504, .003 if BK['v'] else .012)
def s_bus1(f): return drive(f, SC_ + 6.2 + 2 * BK['v'], .36, 44, 588)
def s_bus2(f): return drive(f, SC_ + 14.2 + 2 * BK['v'], .36, 44, 614)
def s_por(f): return drive(f, SC_ + 21.0, .46, 28, 652)

def open_top(car):
    """Cuts roof and side glass off the blue car above the door line and puts seats, floor and wheel in: people can really stand in it."""
    import bmesh; Z = .735
    for o in car.children:
        nm = o.data.materials[0].name if o.data.materials else ''
        if not nm.startswith(('Body', 'Glass')): continue
        inv = car.matrix_world.inverted() @ o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(inv); gl = nm.startswith('Glass')
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Z), plane_no=(0, 0, 1))
        kill = [q for q in bm.faces if (lambda c: (c.y > -.30 if gl else -1.02 < c.y < 1.12) and c.z > Z + .001)(q.calc_center_median())]; bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.transform(inv.inverted()); o.data = o.data.copy(); bm.to_mesh(o.data); bm.free()
    a = set(bpy.data.objects); dk, st, sm, tr = flat('ct_f', (.035, .035, .045), .8), flat('ct_s', (.80, .36, .10), .6), flat('ct_w', (.03, .03, .035), .4), flat('ct_t', (.02, .02, .025), .5)
    box((0, .12, .30), (1.24, 1.9, .05), dk); [box((s * .62, .12, .52), (.05, 1.9, .40), dk) for s in S1]; box((0, 1.06, .52), (1.24, .05, .42), dk); box((0, -.72, .55), (1.24, .22, .30), dk)
    for s in S1:
        BUS.bev(box((s * .31, .28, .42), (.46, .50, .16), st), .05); BUS.bev(box((s * .31, .62, .66), (.46, .16, .52), st), .06); BUS.bev(box((s * .31, .64, .96), (.26, .11, .15), st), .04); BUS.bev(box((s * .665, .10, Z), (.07, 1.75, .035), tr), .012)
    BUS.bev(box((0, 1.10, Z), (1.34, .07, .035), tr), .012); sweep('stw', [(-.31 + .15 * math.cos(k * math.pi / 10), -.46 + .05 * math.sin(k * math.pi / 10), .74 + .13 * math.sin(k * math.pi / 10)) for k in range(21)], .014, sm, 6)
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in a]: mw = o.matrix_world.copy(); o.parent = car; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
def cover(e, i):
    """A phone seen from behind: coloured case, camera bump with two lenses, bright screen on the other side."""
    c = ((.02, .55, .60), (.93, .16, .40), (.98, .62, .05), (.35, .25, .85))[i % 4]; a = set(bpy.data.objects); BUS.bev(box((0, 0, 0), (.105, .016, .20), flat('pc%d' % (i % 4), c, .45)), .008); BUS.bev(box((.022, .010, .062), (.050, .010, .052), flat('pcb', (.03, .03, .04), .4)), .004); [ball((.022, .016, .062 + s * .012), .009, flat('pcl', (.25, .35, .55), .1), (1, .5, 1), 10) for s in S1]; box((0, -.0095, 0), (.092, .003, .186), flat('pcs', (.75, .90, 1.0), .3, emit=.8)); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in a]: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
def build():
    sc = A.build(); G['bus1'] = BUS.school_bus(); G['bus2'] = BUS.copy_bus(G['bus1']); r = G['car']; loc = Matrix.Translation((-3.40, 5.60, 0)) @ Matrix.Rotation(math.radians(float(A.opt('--crot', -48)) + 90), 4, 'Z'); G['porM'] = loc.inverted() @ r.matrix_world.copy()
    X['phone2'] = []; open_top(G['cars'][0]); li = bpy.data.lights.new('fill', 'SUN'); li.energy = 1.5; li.color = (1, .92, .80); li.use_shadow = False; G['fill'] = bpy.data.objects.new('fill', li); bpy.context.collection.objects.link(G['fill']); G['fill'].rotation_euler = V((-.80, .35, -.45)).to_track_quat('-Z', 'Y').to_euler()
    for i in range(9): e = bpy.data.objects.new('ph2', None); bpy.context.collection.objects.link(e); cover(e, i); X['phone2'].append(e)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('tk', 'Sphere')) and 6.5 < o.matrix_world.translation.x < 19 and 17.5 < o.matrix_world.translation.y < 34]: o.hide_render = True   # this tree stood in the camera path
    a = set(bpy.data.objects); W.sunf_(); p1 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
    for k in range(64): y = 19.5 + .24 * k; t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = 3.65 + .40 * (k % 3); pl.append((W.bend(y) - o_ / l, y + o_ * t / l, -.02, R.uniform(-14, 14), R.uniform(.95, 1.3)))
    W.dup_now(p1, pl); a = set(bpy.data.objects); W.berry_(); p2 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
    for k in range(46): y = 16.8 + .34 * k; t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = 3.6 + .42 * (k % 2); pl.append((W.bend(y) + o_ / l, y - o_ * t / l, -.02, 50 * k, R.uniform(1., 1.35)))
    W.dup_now(p2, pl); q = random.Random(12)                                              # small meadow flowers in the grass beside the berries
    for c in ((.95, .93, .90), (.98, .62, .03), (.92, .16, .38), (.42, .20, .75)):
        a = set(bpy.data.objects); m = flat('mf', c, .5); g = flat('mfg', (.09, .36, .03), .6); sweep('mfs', [(0, 0, 0), (.01, 0, .26)], .010, g, 6); [ball((.055 * math.cos(k * 1.257), .055 * math.sin(k * 1.257), .27), .040, m, (1, 1, .5), 10) for k in range(5)]; ball((0, 0, .285), .030, flat('mfc', (.95, .55, .02) if c[1] != .62 else (.40, .16, .03), .6), seg=10); p3 = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); pl = []
        for _ in range(75): y = q.uniform(12, 33); t = (W.bend(y + .1) - W.bend(y - .1)) / .2; l = math.sqrt(1 + t * t); o_ = q.uniform(4.5, 9.0) * (1 if q.random() < .75 else -1); x_, y_ = W.bend(y) + o_ / l, y - o_ * t / l; (y_ > 17.8 or o_ < 0) and pl.append((x_, y_, -.03, q.uniform(0, 360), q.uniform(.9, 1.5)))
        W.dup_now(p3, pl)
    bpy.context.view_layer.update()
    for o in bpy.data.objects:                                                          # the parasol stood in front of the balloon seller: 1 m further from the road
        if o.type == 'MESH' and o.name.split('.')[0] in ('pp', 'pr', 'tbl') and o.data.vertices:
            c = sum((o.matrix_world @ v.co for v in o.data.vertices), V((0, 0, 0))) / len(o.data.vertices)
            if abs(c.x - 4.05) < 1.3 and abs(c.y - 8.6) < 1.3: o.location.x += 1.0; G['para'] = G.get('para', 0) + 1
    for o in [q for q in bpy.data.objects if q.type == 'MESH']:                          # Porsche: calm dark glass, no glowing scribbles behind it
        for sl in o.material_slots:
            nm = sl.material.name.lower() if sl.material else ''
            if nm.startswith('interioremissive'): o.hide_render = True
            if nm.startswith('dashpadscreen'): b = next(n for n in sl.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [sl.material.node_tree.links.remove(l) for l in list(b.inputs['Alpha'].links)]; b.inputs['Alpha'].default_value = .72; b.inputs['Base Color'].default_value = (.035, .10, .19, 1); G['glass'] = 1
    print('GLASS', G.get('glass'))
    print('PARASOL parts', G.get('para')); bpy.context.view_layer.update(); return sc


def headz(n): return (RS.S[n]['legs_k'] - T.heady(n)) * HT.get(n, T.H[n]) / 2.69                          # height of the head's middle above the feet
# ------------------------------------------------------------------ acting: cars
def dmouth(f, rest):                                                                   # the driver's mouth: only while HIS voice sounds (499-537)
    x = float(max(rms()[f:f + 2])) if 498 <= f < 538 else 0
    return rest if x < .13 else (('o', 'grin_open', 'teeth'), ('grin_open', 'o', 'laugh'))[x > .5][(f // 2 * 7) % 3]
for m_ in ('o', 'grin_open', 'laugh', 'teeth'): E['wow_' + m_] = dict(E['shocked'], mouth=m_)
E['grump'] = dict(E['angry'])
def driver(f, M):
    k = 'dr_blue'; up = E_(f, 492, 501); ov = .14 * math.sin(math.pi * seg(f, 498, 509)); b = math.sin(f * .42); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = -(4 * up + 9 * ov + 3.0 * b); Pr['hip_dy'] = -.02 * b
    P_ = M @ V((-.30, .16, 0)); P_.z = lerp(.98, 1.46, up) + .16 * ov - headz(k); ang = 14
    Pr['arms'] = {-1: [(-.50, .12 - .05 * b, .06), (-.86, -.16 - .14 * b, .10)], 1: [(.46, .16, .10), (.78, .06 + .05 * b, .16)]}; e = 'deadpan' if f < 494 else 'wow_' + dmouth(f, 'o') if f < 538 else blink(f, 538, 'eye_wide', 'happy')
    CROP[k] = .42; return k, P_, ang, Pr, e
PASS = {1: ('ps0', 'ps1', 'ps2', 'ps3', 'ps4', 'ps5'), 2: ('ps6', 'ps7', 'ps8', 'ps1', 'ps2', 'ps0')}
def rider(n, i, f, M, side, act, t0):
    """Somebody at bus window i: body stands on the bus floor, head and arms in the window. Looks bored, sees the road (t0), jumps to the window."""
    L = (24, 28, 32, 20, 28, 24)[i]; g = 2 * ((f + 7 * i) // 2); p = (g % L) / L; s_, c_ = math.sin(2 * math.pi * p), math.cos(2 * math.pi * p); u = round(E_(2 * (f // 2), t0, t0 + 8), 2); Pr = dict(RR.idle(0), breathe=0); h = HT[n]; q = round; Pr['lean_side'] = q(5 * s_ * u, 1); Pr['hip_dy'] = q(.03 * c_ * u, 3)
    P_ = M @ V((side * (lerp(.55, .90, u) if side > 0 else .66), BUS.SEAT[i] + .05 * s_ * u, 0)); P_.z = 1.735 - headz(n) + .03 * math.sin(math.pi * seg(f, t0, t0 + 10)) + .02 * s_ * u; ang = 14
    if act == 'phone': Pr['arms'] = {1: T.reach(n, Pr, ang, 1, .60, headz(n) * 2.69 / h - .28 + .05 * s_, .10, .05), -1: [(-.34, .22, 0), (-.40, .10 - .06 * s_, .08)]}
    elif act == 'wave': Pr['arms'] = {1: [(.34, -.02, .04), (.46 + .12 * s_, -.44, .05)], -1: [(-.34, .20, .04), (-.42, .02, .08)]}
    else: Pr['arms'] = {s: [(s * .34, .04 - .06 * s_ * s, .04), (s * .44, -.30 - .10 * s_ * s, .06)] for s in S1}
    if u < .5: Pr['arms'] = {s: RR.default_arm(s) for s in S1}
    return n, P_, ang, Pr, ('deadpan' if f < t0 + 2 else 'jumpy' if f < t0 + 14 else ('glad', 'glad2', 'glad')[i % 3])
def busman(n, f, M, t0):
    p = ((2 * (f // 2)) % 24) / 24; s_ = math.sin(2 * math.pi * p); Pr = dict(RR.idle(0), breathe=0, lean_side=round(4 * s_, 1), hip_dy=0); Pr['arms'] = {s: [(s * .30, .16, .10), (s * .22, .06 + .04 * s_ * s, .22)] for s in S1}; P_ = M @ V((-.46, -1.70, 0)); P_.z = 1.70 - headz(n); return n, P_, 8, Pr, 'deadpan' if f < t0 else 'jumpy' if f < t0 + 16 else 'glad'
def richcar(f, M):
    """Stuck: he has jumped out and storms along his car to the front, stops, shakes his fist, throws both arms up. Whole body, legs in view."""
    k = KR; T0, T1 = 652, 682; w = seg(f, T0, T1); w = w * w * (3 - 2 * w); on = 1 - seg(f, T1 - 4, T1 + 2); ph = (f - T0) * 2 * math.pi / 15; pm = math.sin((f - T1) * 2 * math.pi / 11); u = E_(f, T1 - 2, T1 + 6); up = E_(f, 692, 698)
    P_ = M @ V((lerp(1.42, 1.50, w), lerp(.55, -2.05, w), 0)); P_.z = .0; Pr = TW.pose(k, T.H[k], (P_.x, P_.y), 0, 'stroll', 15, 0, f, 'D')[1] if False else dict(RR.idle(0), breathe=0); s_ = math.sin(ph) * on
    Pr['lean_side'] = -7 * on - 3 * u + 5 * pm * u; Pr['hip_dy'] = -.05 * abs(s_) + .03 * abs(pm) * u; Pr['legs'] = {s: [(s * .14 + .20 * s_ * s, .42, 0), (s * .16 + .34 * s_ * s, .84 - .10 * max(0, s_ * s), 0)] for s in S1}
    A1 = {s: [(s * .36, .18, .06), (s * .34 - .22 * s_ * s, .40, .10)] for s in S1}; B1 = {1: [(.46, .06 - .06 * pm, .12), (.62, -.40 - .16 * pm, .16)], -1: mixP(up, [(-.44, .24, .10), (-.26, .46, .18)], [(-.46, .04 + .06 * pm, .12), (-.62, -.42 + .16 * pm, .16)])}
    Pr['arms'] = {s: mixP(u, A1[s], B1[s]) for s in S1}; CROP[k] = -9; return k, P_, 340, Pr, blink(f, 672, 'grump', 'grump')
def queue(f, S):
    dip = nod(f, 504, 1.5); jig = lambda st: .25 * math.sin(f * .9) if f > st else 0
    BK['v'] = .45 if S == 'C' else 0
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
    if S == 'C' and 'pt_seller' in X['at']: at = X['at']['pt_seller']; X['at']['pt_seller'] = (V((3.75, 10.5, at[0].z)),) + tuple(at[1:])   # his balloons go with him
    if S == 'D': out = [q for q in out if q[0] not in ('pt_post', 'pt_stroll', 'pt_baker')]                     # their heads would stick out over the bus roof
    act = ('phone', 'wave', 'phone', 'cheer', 'phone', 'wave'); side = -1 if S == 'C' else 1
    if S == 'C': out = [q for q in out if q[0] not in ('pt_granny', 'pt_stroll') + (('pt_teen', 'pt_post', 'pt_lady') if f > 526 else ())]; out = [(n, V((3.75, 10.5, P_.z)) if n == 'pt_seller' else P_, a, Pr, e) for n, P_, a, Pr, e in out]   # nobody half behind the car or cut at the edge
    if S == 'C': out.append(driver(f, M['car']))
    for b, t0, st in ((1, 574 if S == 'C' else 560, 'bus1'), (2, 616, 'bus2')):
        if S == 'C' and (b == 2 or f < 500): continue
        out.append(busman(('dr_bus', 'dr_bus2')[b - 1], f, M[st], t0))
        for i, n in enumerate(PASS[b]):
            if S == 'D' and b == 2 and n in ('ps0', 'ps1', 'ps2'): n = {'ps0': 'ps5', 'ps1': 'ps3', 'ps2': 'ps4'}[n]
            q = rider(n, i, f, M[st], side, act[i], t0 + 3 * i); out.append(q); f > t0 + 3 * i + 5 and act[i] == 'phone' and S == 'D' and X['ph2at'].append((q, 2 * ((f + 7 * i) // 2) % (24, 28, 32, 20, 28, 24)[i] / (24, 28, 32, 20, 28, 24)[i]))
    if S == 'D':
        out.append(richcar(f, M['por']))
        for n, s0, o_, a_, act_, L in (('jeer0', SC_ + 21.0, -2.75, 12, 'cheer', 24), ('jeer1', SC_ + 22.35, -2.65, 16, 'hop', 26),):
            p, r = lane(s0), lane(s0 + .1) - lane(s0); r.normalize(); w = p + V((r.y, -r.x, 0)) * (o_ - OFF); P_, Pr = TW.pose(n, HT[n], (w.x, w.y), a_, act_, L, 9, f, 'D'); out.append((n, P_, a_, Pr, 'laughing' if f > 650 else 'glad'))
    return out
def apply2(f, cam, S):
    _apply(f, cam, S)
    if S in 'AB': return
    for i, e in enumerate(X['phone2']):
        if i >= len(X['ph2at']): e.location = (0, 0, -60); continue
        (n, P_, ang, Pr, _), p = X['ph2at'][i]; D = HT[n] / 2.69; e.location = TW.off_(P_, D, cam, .60, headz(n) / D - .12 + .05 * math.sin(2 * math.pi * p), .10); e.rotation_euler = (0, math.radians(8), math.atan2(cam[1] - P_.y, cam[0] - P_.x) - math.pi / 2); e.scale = (1.15,) * 3
    for e, _w in X['fly']: e.location = (0, 0, -60)
    G['fill'].hide_render = S != 'D'
A.rich = rich2; A.painter = painter2; TW.people = people2; TW.apply = apply2
def rc(s, o, z): p, d = lane(s), lane(s + .1) - lane(s - .1); d.normalize(); return (p.x + d.y * o, p.y - d.x * o, z)              # s along the lane, o metres to its right
A.CAMS.update({
    'C': [(443, (-.95, -3.9, .50), (.75, 8, 1.15), 27.5, 2.0), (474, (-.95, -1.7, .75), (.85, 8, 1.0), 27.5, 1.2), (504, (-1.00, 1.4, 1.40), (.85, 8.3, 1.00), 27.5, -.6), (536, (-1.40, 2.5, 2.00), (.98, 8.8, 1.00), 27.5, -1.4), (566, (-1.60, 1.9, 3.2), (1.15, 10.2, 1.15), 27.5, -.4), (599, (-1.40, .8, 4.4), (1.25, 11.2, 1.20), 27.5, .8)],
    'D': [(588, rc(16.2, 3.0, 1.95), rc(15.2, 0, 1.80), 27.5, -1.6), (618, rc(17.0, 3.5, 2.6), rc(18.4, 0, 1.70), 27.5, -.8), (654, rc(19.0, 4.4, 3.9), rc(23.0, 0, 1.40), 27.5, .4), (682, rc(22.0, 4.6, 3.3), rc(27.0, .3, 1.25), 27.5, .8), (711, rc(24.9, 4.9, 1.9), rc(28.6, .6, 1.25), 27.5, -.6)]})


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

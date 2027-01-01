#!/usr/bin/env python3
"""Ice road video (UK), take P = shots 15-17, 37.95-45.9 s, frames 1131-1378 (8 frames to melt out of O). The far shore at dusk: houses, lamps, same car, one camera path.
"So on the other side, a man stops you with just one question." "Do you know how fast you were going?" (policeman) "You smile. Twenty? He doesn't give you a ticket. He just runs."
car falls out of the sky and lands > the seal lands on the bonnet > policeman stops it with a flat hand > leans in, asks > false smile > throws the ticket pages away > crack > runs, his hat stays in the air and lands on the seal > the ice sinks a bit, the smile breaks
python ice_shore.py --take P --frames 1140,1200 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/P1140.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'P']
import ice_drive as D
import ice_slow as IS
from ice_slow import *
F0, F1 = 1131, 1380
LAND, SL, STOP, ASK, SMI, TW_, TOSS, CR_, RUN, HATL, SINK = 1143, 1156, 1160, 1218, 1275, 1296, 1314, 1322, 1339, 1361, 1364
def along(f): return 0.
def spot(f, a=0., b=0., z=0.): return HD * a + NB * b + V((0, 0, z))
ROWS = [(1131, -.22, 1.30, 4.90, 0, .05, 2.10, .2), (1143, .08, 1.00, 4.50, 0, .12, 2.05, -.3), (1160, .34, 1.05, 3.72, 0, .25, 2.05, .2), (1184, .36, 1.28, 3.05, 0, .38, 2.05, 0), (1204, .27, 1.42, 2.55, .1, .10, 2.00, -.1), (1222, .35, 1.38, 2.98, .1, .0, 2.08, .1), (1246, .24, 1.48, 2.42, .1, .25, 1.92, -.1), (1264, .26, 1.45, 2.66, .1, .35, 1.95, .1), (1284, .17, 1.45, 2.16, .1, -.05, 1.86, -.1), (1300, .25, 1.43, 2.52, .1, -.10, 1.92, .1), (1318, .37, 1.34, 2.86, .1, .15, 2.00, .2), (1334, .46, 1.18, 3.25, 0, .30, 2.10, 0), (1350, .52, 1.14, 3.70, 0, .35, 2.15, -.2), (1364, .46, 1.14, 3.10, 0, .30, 2.05, 0), (1380, .40, 1.20, 2.55, 0, .20, 1.95, .1)]
PT = path(cam_keys(ROWS, F0, F1))
def carM(f):
    t = (f - LAND) / 30; z = -4.9 * t * t - 2.2 * t * 1. if t < 0 else 0; z = max(z, 0) if t >= 0 else 4.9 * (t * t) * .0 - 7.0 * t + 0 * t; u = -.75 * (1 - ease(seg(f, LAND - 12, STOP))); bo = .10 * bump(f, LAND + 6, 5) - .05 * bump(f, LAND + 1, 3) - .045 * bump(f, SL + 2, 5); snk = .085 * E_(f, SINK, SINK + 3)
    pit = -7 * (1 - E_(f, LAND - 3, LAND + 2)) + 3.5 * bump(f, LAND + 4, 6) + 3.2 * bump(f, SL + 2, 6) - 1.5 * bump(f, SL + 9, 6) + 2.0 * bump(f, STOP + 4, 7) + 2.2 * E_(f, SINK, SINK + 4) + .25 * sin(f * .5) * (f < STOP); return Matrix.Translation(spot(f, 1.25 + u, 0, z + bo - snk)) @ Matrix.Rotation(D2R(RZ), 4, 'Z') @ Matrix.Rotation(D2R(pit), 4, 'X') @ Matrix.Rotation(D2R(2.5 * E_(f, SINK, SINK + 4) + 2 * bump(f, LAND + 3, 6)), 4, 'Y')
def inc(f, p): return carM(f) @ (V(p) + V((0, 1.25, 0)))
def patch():
    """the helpers of takes M and N read these names in their own files"""
    for m in (D, IS): m.along = along; m.spot = spot; m.carM = carM; m.inc = inc
    D.CRK = CR_; D.LEAP = 99999; D.IH.carM = carM


# ---------------------------------------------------------------- set
def shore(x, y): u = PQ.ss(5.2, 15., y + .6 * sin(x * .45) + .25 * sin(x * 1.3 + 1)); return -.25 + 1.7 * u + 2.6 * PQ.ss(20, 34, y + 2.5 * sin(x * .22 + 1)) + .07 * u * sin(x * 1.1 + y * .7) + .05 * u * sin(x * 2.7 - y)
def cap():
    """his big peaked cap as a real thing (only while it flies and on the seal)"""
    nv, bd, pk = BS.tex_mat('cpn', 'noise', (.022, .042, .15), (.032, .058, .19), scale=60, bump=.2), flat('cpb', (.008, .010, .022), .5), flat('cpp', (.006, .007, .014), .18); n = 48; rs = [(.255, 0), (.258, .09), (.27, .10), (.36, .20), (.385, .235), (.36, .262), (.20, .285), (0., .29)]
    v = [(r * cos(a), r * .92 * sin(a), z + (.05 * -sin(a) if z > .15 else 0)) for r, z in rs for a in np.linspace(0, 6.2832, n, endpoint=False)]; o = mesh('cap', v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rs) - 1) for j in range(n)], nv, True); o.data.materials.append(bd)
    for p in o.data.polygons: p.material_index = int(p.index // n < 1)
    A_ = np.linspace(-pi + .45, -.45, 24); v = [(r * cos(a) * (1 if k == 0 else 1.02), r * .92 * sin(a) * (1 if k == 0 else 1.28), -.0 - .075 * k + .02 * k * abs(cos(a))) for k, r in ((0, .256), (1, .33)) for a in A_]; q = mesh('cpv', v, [(j, j + 1, 24 + j + 1, 24 + j) for j in range(23)], pk, True); q.modifiers.new('s', 'SOLIDIFY').thickness = .012
def pad():
    w, c = flat('pdw', (.93, .91, .84), .7), flat('pdc', (.05, .10, .24), .5); box((0, 0, 0), (.20, .035, .27), w); box((0, .022, 0), (.212, .010, .285), c); box((0, 0, .137), (.212, .05, .022), c)
    g = flat('pdl', (.35, .38, .45), .8)
    for i in range(5): box((0, -.0185, .07 - .04 * i), (.14 - .05 * (i == 4), .002, .007), g)
def lamp(x, y, s=1.):
    z = shore(x, y) - .05 if y > 5 else 0; dk = bpy.data.materials.get('lmd') or flat('lmd', (.03, .035, .045), .4, metal=.5); gl = bpy.data.materials.get('lmg') or flat('lmg', (1, .70, .30), .4, emit=4.5); sweep('lmp', [(x, y, z), (x, y, z + 2.5 * s)], .038 * s, dk, 12); sweep('lmp', [(x, y, z), (x, y, z + .35 * s)], .07 * s, dk, 12); ball((x, y, z + 2.66 * s), .15 * s, gl, (1, 1, 1.15), 20); sweep('lmp', [(x, y, z + 2.80 * s), (x, y, z + 2.86 * s)], .15 * s, dk, 16); ball((x, y, z + 2.90 * s), .045 * s, dk, seg=10)
    l = bpy.data.lights.new('lmpl', 'POINT'); l.energy = 190 * s; l.color = (1, .62, .28); l.shadow_soft_size = .2; o = bpy.data.objects.new('lmpl', l); bpy.context.collection.objects.link(o); o.location = (x, y - .25, z + 2.5 * s)
def house(x, y, z, s, rz, col, snow):
    """wooden house: upright boards, white corners and window frames, warm windows with crossbars, snow on everything"""
    M4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(D2R(rz), 4, 'Z') @ Matrix.Scale(s, 4); g = lambda n: bpy.data.materials.get(n); c0 = tuple(next(q for q in col.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value)[:3]; nm = 'hb' + col.name; w1 = g(nm) or BS.tex_mat(nm, 'noise', tuple(.40 * q for q in c0), tuple(.72 * q for q in c0), scale=3.5, bump=.35)
    wh = g('hwh') or BS.tex_mat('hwh', 'noise', (.62, .60, .56), (.82, .80, .76), scale=6, bump=.2); dr = g('hdr') or BS.tex_mat('hdr', 'noise', (.10, .045, .02), (.20, .09, .045), scale=7, bump=.3); gl = g('hgl') or flat('hgl', (1, .60, .20), .3, emit=1.5); br = g('hbr') or BS.tex_mat('hbr', 'noise', (.20, .07, .05), (.34, .13, .09), scale=14, bump=.4)
    def q():
        hut_top = lambda u: 1.8 + (1.2 - abs(u)) / 1.2; box((0, 0, .9), (2.4, 2.0, 1.8), w1); mesh('hg', [(-1.2, -1, 1.8), (1.2, -1, 1.8), (0, -1, 2.8), (-1.2, 1, 1.8), (1.2, 1, 1.8), (0, 1, 2.8)], [(0, 1, 2), (4, 3, 5)], w1)
        for i in range(17): u = -1.12 + .14 * i; box((u, -1.012, hut_top(u) / 2), (.035, .03, hut_top(u) - .02), w1)
        for sx in S1:
            box((sx * 1.18, -1.01, .9), (.10, .07, 1.8), wh); mesh('hr', [(0, -1.25, 2.95), (sx * 1.6, -1.25, 1.62), (sx * 1.6, 1.25, 1.62), (0, 1.25, 2.95), (0, -1.25, 3.17), (sx * 1.66, -1.25, 1.80), (sx * 1.66, 1.25, 1.80), (0, 1.25, 3.17)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5)], snow); mesh('hbd', [(0, -1.262, 2.96), (sx * 1.6, -1.262, 1.63), (sx * 1.6, -1.262, 1.50), (0, -1.262, 2.83)], [(0, 1, 2, 3)], wh)
            wx = .66 * sx; box((wx, -1.03, 1.10), (.50, .04, .62), gl)
            for dx, dz, a_, b_ in ((-.27, 0, .06, .72), (.27, 0, .06, .72), (0, .33, .60, .07), (0, -.34, .66, .08), (0, 0, .03, .62), (0, .04, .5, .03)): box((wx + dx, -1.06, 1.10 + dz), (a_, .05, b_), wh)
            box((wx, -1.10, .79), (.62, .12, .05), snow)
        box((0, -1.03, .62), (.50, .06, 1.2), dr); [box((.28 * sx, -1.05, .64), (.06, .06, 1.28), wh) for sx in S1]; box((0, -1.05, 1.29), (.66, .08, .08), wh); box((0, -1.18, .05), (.8, .36, .14), snow); box((.7, .3, 2.9), (.34, .34, .9), br); box((.7, .3, 3.4), (.42, .42, .14), snow)
        for sx in S1:
            for i in range(9): t = .12 + .1 * i; L = .05 + .13 * ((i * 7 + 3) % 5) / 5; p = (sx * 1.6 * t, -1.24, 2.84 - 1.33 * t); mesh('hi', [(p[0] - .022, p[1], p[2]), (p[0] + .022, p[1], p[2]), (p[0], p[1], p[2] - L)], [(0, 1, 2)], wh)
    for o in made(q): o.matrix_world = M4 @ o.matrix_world
def build_p():
    patch(); D.clear = lambda m: m; D.FLG = [-9., -5.3, 6.2, 11.5]; sc = D.build_m(); rr = random.Random(21); snow = bpy.data.materials['snw']
    Z.grid('shr', -40, 44, 4.2, 40, 210, 90, shore, snow); lit, wood = bpy.data.materials['lit'], bpy.data.materials['hwd']; cl = [bpy.data.materials['hc%d' % i] for i in range(4)]
    HS = ((-8.4, 20.5, 1.5, 14, 0), (-3.3, 22.5, 1.45, 6, 1), (8.2, 21.5, 1.5, -10, 3), (13.6, 20.5, 1.55, -18, 2), (-14, 21, 1.55, 20, 3), (-.1, 27.5, 1.35, 0, 2))
    for x, y, s, a, c in HS: house(x, y, shore(x, y) - .12, s, a, cl[c], snow)
    n = 0
    while n < 74:
        x, y = rr.uniform(-24, 26), rr.uniform(19, 38)
        if any(abs(x - h[0]) < 2.5 and y < h[1] + 3 for h in HS) or abs(x - 2.7) < 2.2: continue
        AH.place('fir', rr.uniform(3.0, 6.4), x, y, shore(x, y) - .15, rr.uniform(0, 360)); n += 1
    for x, y, h in ((-6., 15.5, 2.4), (-11.2, 15., 3.0), (10.8, 15.5, 2.8), (14, 15., 3.4)): AH.place('fir', h, x, y, shore(x, y) - .1, rr.uniform(0, 360))
    dz = shore(2.7, 41) - .3 - (D.hill(51.5, 55.) - .2); [setattr(o, 'location', o.location + V((2.7 - 51.5, 41 - 55., dz))) for o in list(bpy.data.objects) if o.name.startswith('lhs') or (o.type == 'MESH' and (o.location.xy - V((51.5, 55.))).length < .1)]
    lamp(-5.0, 9.5); lamp(6.4, 9.8); lamp(-10.5, 11.5)
    for _ in range(26): p = V((rr.uniform(-7, 9), rr.uniform(3.9, 5.6), 0)); D.chunk(p, rr.uniform(.10, .30), rr, bpy.data.materials['icesd'] if rr.random() < .6 else snow)
    G['ring'] = grp('ring', made(ring)); G['cap'] = grp('cap', made(cap)); G['pad'] = grp('pad', made(pad)); sm_ = BS.tex_mat('snd2', 'noise', (.80, .85, .93), (.97, .97, .99), scale=9, bump=.3); G['dr2'] = [ball(HID[:], .03, sm_, seg=10) for _ in range(700)]
    pg = flat('pge', (.95, .93, .87), .8, emit=.10); G['pg'] = []
    for i in range(13): o = mesh('pg', [(x * .10, .035 * math.cos(x * 1.5) * (1 if i % 2 else -1), z * .135) for z in (-1, 1) for x in np.linspace(-1, 1, 7)], [(j, j + 1, 8 + j, 7 + j) for j in range(6)], pg, True); G['pg'].append(o)
    from ice_sea import one_fish
    G['fish'] = grp('fish', made(one_fish)); ic = bpy.data.materials['icesd']; G['pl'] = []
    for i in range(16): D.chunk(V((0, 0, 0)), rr.uniform(.06, .17), rr, ic if i % 3 else snow); G['pl'].append(bpy.context.collection.objects[-1].name)
    return sc


# ---------------------------------------------------------------- things
def bon(sc):
    """height of the bonnet, in car coordinates"""
    G['car'].matrix_world = Matrix(); bpy.context.view_layer.update(); z = {}
    for y in (-.9, -1.25, -1.6):
        h_ = []
        for o in G['car'].children:
            if o.type != 'MESH': continue
            M_ = o.matrix_world.inverted(); h = o.ray_cast(M_ @ V((.0, y + 1.25, 2.)), (M_.to_3x3() @ V((0, 0, -1))).normalized())
            if h[0]: h_.append((o.matrix_world @ h[1]).z)
        z[y] = max(h_) if h_ else .7
    h_ = [0]
    for o in G['car'].children:
        if o.type == 'MESH': M_ = o.matrix_world.inverted(); h = o.ray_cast(M_ @ V((-.10, 2.30, 2.)), (M_.to_3x3() @ V((0, 0, -1))).normalized()); h_.append((o.matrix_world @ h[1]).z if h[0] else 0)
    z['deck'] = max(h_); G['bon'] = z; print('bonnet', z)
SS = 1.12
def sealP(f):
    """falls from the sky flat on the bonnet, stays there like a mascot"""
    b = G['bon'][-1.25]; rest = (.02, -1.86, G['bon'][-1.6] + .165 * SS); t = (f - SL) / 30; fall = 9.5 * -t if t < 0 else .13 * bump(f, SL + 5, 5); lk = E_(f, 1226, 1236) * (1 - E_(f, 1272, 1282)); up = bump(f, SL + 9, 8) * 5 + 1.5 * lk + 2 * sin(f * .17) * (f > SL); dn = E_(f, CR_ + 3, CR_ + 10) * (1 - E_(f, HATL - 6, HATL)) * 7
    M4 = carM(max(f, SL)) @ Matrix.Translation(V(rest) + V((0, 1.25, 0))) @ Matrix.Rotation(D2R(-90), 4, 'Z') @ Matrix.Rotation(D2R(-10), 4, 'Z')          # car points to -y, the seal's head is +x
    if f < SL: M4 = Matrix.Translation((-.9 * -t, 0, fall)) @ M4 @ Matrix.Rotation(-t * 2.2, 4, 'Y')
    else: M4 = Matrix.Translation((0, 0, fall)) @ M4
    return M4 @ Matrix.Rotation(D2R(up - dn - 4 * bump(f, HATL + 1, 5) + 1), 4, 'Y') @ Matrix.Diagonal((-SS, SS, SS, 1))
HEADS = V((.61, -.11, .365))                                                                # top of the seal's head, in its own size
def capM(f, h0):
    """leaves his head when he starts to run, hangs, then falls on the seal"""
    e = sealP(f) @ HEADS; t = f - RUN
    if f < HATL: a = V(h0); up = a + V((0, 0, .55)); k = ease(seg(f, RUN, RUN + 7)); m = seg(f, RUN + 10, HATL); p = a.lerp(up, k); q = m * m; p = V((p.x + (e.x - p.x) * ease(m), p.y + (e.y - p.y) * ease(m), p.z + (e.z - p.z) * q)); return Matrix.Translation(p) @ Matrix.Rotation(D2R(14 * sin(t * .55) * (1 - m)), 4, 'Y') @ Matrix.Rotation(D2R(20 - 30 * m), 4, 'Z') @ Matrix.Scale(tri(ease(m), 1.25, .60), 4)
    return Matrix.Translation(e + V((0, 0, .045 * bump(f, HATL + 3, 4)))) @ Matrix.Rotation(D2R(8 + 5 * math.exp(-(f - HATL) / 4) * sin((f - HATL) * 1.2)), 4, 'Y') @ Matrix.Rotation(D2R(-10), 4, 'Z') @ Matrix.Rotation(D2R(8), 4, 'X') @ Matrix.Scale(.60, 4)
def drops(f):
    D_ = G['dr2']; n = 0; r = random.Random(9)
    def burst(t0, c, num, up, side, sz=1., w=.5, spread=3):
        nonlocal n
        for _ in range(num):
            a, v, vz, q, s0, ra = r.uniform(0, 6.283), r.uniform(.3, 1) * side, r.uniform(.4, 1) * up, r.uniform(.25, 1) ** 2 * 1.6 + .25, r.uniform(0, spread), r.random() ** .5; s = (f - t0 - s0) / 30; z = c[2] + vz * s - 4.9 * s * s
            if s > 0 and z > -.02 and n < len(D_): o = D_[n]; n += 1; o.location = (c[0] + cos(a) * (w * ra + v * s), c[1] + sin(a) * (w * .6 * ra + v * s), z); o.scale = (.018 * q * sz,) * 3
    for u, v in ((-.45, -.6), (-.45, .6), (1.7, -.6), (1.7, .6)): p = spot(f, u - .5, v, .04); burst(LAND, p, 95, 3.0, 2.0, 1.2, .25)
    p = inc(SL, (0, -1.25, G['bon'][-1.25])); p = inc(SL, (0, -1.5, G['bon'][-1.25])); burst(SL, p, 60, 2.0, 1.4, .8, .5); p = spot(f, 1.2, 0, .03); burst(SINK, p, 90, 2.2, 1.4, 1., 1.3); [setattr(o, 'location', HID) for o in D_[n:]]
    r = random.Random(4)
    for i, nm in enumerate(G['pl']):                                                        # ice pieces come down around the car and slide
        o = bpy.data.objects[nm]; u, v = r.uniform(-1.7, 2.9), r.choice((r.uniform(-2.0, -1.15), r.uniform(1.1, 2.2))); t0 = LAND + r.uniform(-4, 13); s = (f - t0) / 30; dx, dy = r.uniform(-.5, .5), r.uniform(-.3, .3); k = 1 - math.exp(-max(0, s) * 4); p = spot(f, u + dx * k, v + dy * k, 0); o.location = (p.x, p.y, .05 + (-9 * s if s < 0 else .22 * abs(sin(min(s * 9, pi))))); w = r.uniform(4, 9); o.rotation_euler = (w * min(s, 0) + r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(0, 6) + 1.2 * k)
def fishP(f):
    FL = LAND + 24; e = inc(f, (-.10, 1.05, .0)); e.z = G['deck'] + carM(f).translation.z; t = (f - FL) / 30
    if t < 0: return Matrix.Translation((e.x + .8 * t, e.y, e.z - 8.5 * t)) @ Matrix.Rotation(t * 9, 4, 'Y') @ Matrix.Scale(.55, 4)
    w = math.exp(-t * 1.6) * sin(f * 1.5); return Matrix.Translation(e + V((0, 0, .03 + .05 * abs(w)))) @ Matrix.Rotation(D2R(-20 + 16 * w), 4, 'Z') @ Matrix.Rotation(D2R(70), 4, 'X') @ Matrix.Scale(.55, 4)
def pages(f, h):
    r = random.Random(12)
    for i, o in enumerate(G['pg']):
        s = (f - TOSS - r.uniform(0, 1.5)) / 30; vx, vy, vz, p1, p2, w = r.uniform(-4.6, -.9), r.uniform(-.3, 1.2), r.uniform(2.8, 5.6), r.uniform(0, 6), r.uniform(0, 6), r.uniform(4, 8)
        if s <= 0: o.location = HID; continue
        tp = vz / 9.8; z = vz * s - 4.9 * s * s if s < tp else vz * tp / 2 - .95 * (s - tp); k = (1 - math.exp(-2.2 * s)) / 2.2; p = V(h) + V((vx * k + .14 * sin(w * s + p1) * min(1, s * 2), vy * k, z)); g = .012
        if p.z < g: o.location = (p.x, p.y, g + .004 * i); o.rotation_euler = (pi / 2, 0, p1); continue
        o.location = p; o.rotation_euler = (.9 * sin(w * s + p1) + p2 * .3, .8 * cos(w * .8 * s + p2), p1 + 1.2 * s)


# ---------------------------------------------------------------- people
KP0 = spec('ip_polb', 1.98, **B_, main=(34, 58, 122), sec=(244, 200, 60), accent=(244, 200, 60), top='jacket_zip', shape='tube', build=.82, tall=1.2, legs_k=1.12, shoe_col=(24, 22, 30), hair='tufts', hair_col=(226, 186, 96), mustache=True, must_col=(226, 186, 96), brow_col=(168, 128, 52))      # the same man without his cap
ex('p_scr', 'shocked', mouth='shout', brow=.14, tilt=-1.3, pupil=(0, 0)); ex('p_tee', 'shocked', mouth='teeth', brow=.12, tilt=-1.2, pupil=(.2, .1)); ex('p_phw', 'shocked', mouth='o', brow=.08, tilt=-.8, pupil=(.5, .3)); ex('p_inn', 'shocked', mouth='smile', brow=.07, tilt=-.5, pupil=(.7, -.25)); ex('p_gul', 'shocked', mouth='wavy', brow=.09, tilt=-1.0, pupil=(.85, -.2)); ex('p_li', 'shocked', mouth='line', brow=.08, tilt=-.8, pupil=(.85, -.2)); ex('p_sid', 'shocked', mouth='line', brow=.07, tilt=-.8, pupil=(-.8, .1)); ex('p_b', 'shocked', eyes='closed', mouth='line', brow=.06); ex('p_big', 'happy', eyes='closed', mouth='grin_open', brow=.07, tilt=-.2); ex('p_grn', 'shocked', mouth='grin_open', brow=.09, tilt=-.6, pupil=(.75, -.2)); ex('p_sm', 'shocked', mouth='smile', brow=.07, tilt=-.3, pupil=(.8, .1)); ex('p_cam', 'shocked', mouth='smile', brow=.10, tilt=-.9, pupil=(0, 0)); ex('p_brk', 'shocked', mouth='wavy', brow=.12, tilt=-1.2, pupil=(0, 0))
ex('r_str', 'angry', mouth='line', brow=.0, tilt=.5, pupil=(-.7, .2)); ex('r_b', 'angry', eyes='closed', mouth='line', brow=.0, tilt=.4); ex('r_t', 'angry', mouth='teeth', brow=.02, tilt=.5, pupil=(-.75, .25)); ex('r_o', 'angry', mouth='o', brow=.03, tilt=.4, pupil=(-.75, .25)); ex('r_a', 'angry', mouth='shout', brow=.04, tilt=.4, pupil=(-.75, .25)); ex('r_wt', 'deadpan', mouth='line', brow=.03, tilt=.3, pupil=(-.8, .25)); ex('r_hu', 'shocked', mouth='line', brow=.10, tilt=-.9, pupil=(-.7, .2)); ex('r_dr', 'shocked', mouth='wavy', brow=.13, tilt=-1.3, pupil=(-.3, .0)); ex('r_dn', 'shocked', mouth='teeth', brow=.13, tilt=-1.3, pupil=(-.4, .95)); ex('r_go', 'shocked', mouth='shout', brow=.13, tilt=-1.3, pupil=(.6, 0))
SAYP = ['r_t', 'r_o', 'r_a', 'r_t', 'r_o', 'r_str', 'r_a', 'r_o']
def driverP(f, cam):
    b = sin(f * .28); D_ = HT[KD] / 2.69; j1, j2 = bump(f, LAND + 5, 7), bump(f, SL + 3, 6); air = 1 - E_(f, LAND - 2, LAND + 3); q = E_(f, SMI, SMI + 6) * (1 - E_(f, 1316, 1324)); shr = E_(f, TW_ - 5, TW_ + 1) * (1 - E_(f, TOSS, TOSS + 8)); gl = bump(f, 1262, 5); brk = E_(f, SINK + 2, SINK + 8); P_ = inc(f, DS) + V((0, 0, .10 * j1 + .07 * j2 + .10 * air)); hd = .05 + .010 * b + .05 * j1 + .03 * gl + .02 * brk
    Pr = base(KD, hd, lean_side=1.5 * b + 5 * j1 - 5 * E_(f, 1216, 1228) * (1 - E_(f, 1270, 1278)) + 4 * shr, head_dy=-.03 * j1 - .01 * shr); tx, ty = .98 + .02 * b - .05 * shr, 1.84 + .03 * b + .16 * air + .12 * j1 + .05 * j2 - .06 * gl
    lx, ly = tri(shr, -.72, -.98), tri(shr, 1.68 + .02 * b, 1.72 + .04 * sin(f * .5)); ly = tri(air, ly, 2.10); wv = E_(f, RUN + 8, RUN + 14) * (1 - E_(f, SINK, SINK + 5)); ly = tri(wv, ly, 2.06 + .10 * sin(f * .9)); lx = tri(wv, lx, -.84 + .08 * sin(f * .9))
    Pr['arms'] = {-1: rch(KD, Pr, 30, -1, lx, ly, .24, .10), 1: rch(KD, Pr, 30, 1, tx, ty, .10, .08)}; Pr['hat_up'] = round(.46 * air * E_(f, 1120, 1134) * .6 + .20 * j1 + .12 * j2 + .05 * bump(f, SMI + 4, 5) + .12 * bump(f, SINK + 4, 5), 3); Pr['hat_tilt'] = round(2 * b + 7 * j1 + 4 * shr, 1)
    e = 'p_scr' if f < LAND + 3 else 'p_tee' if f < LAND + 13 else 'p_b' if f < LAND + 15 else 'p_phw' if f < 1172 else 'p_li' if f < 1184 else 'p_inn' if f < 1222 else 'p_gul' if f < 1240 else 'p_sid' if f < 1250 else 'p_li' if f < 1260 else 'p_b' if f < 1263 else 'p_gul' if f < SMI else 'p_big' if f < 1287 else 'p_grn' if f < 1312 else 'p_sm' if f < CR_ + 2 else 'p_gul' if f < RUN + 4 else 'p_sm' if f < SINK - 7 else 'p_sid' if f < SINK + 1 else 'p_tee' if f < SINK + 5 else 'p_cam' if f < SINK + 9 else 'p_brk'
    return (KD, P_, 30, Pr, e, 0.), off_card(P_, D_, cam, tx, ty, .13)
IN = (1152, 1176)
def runP(f):
    """place on the ground: walks in behind the bonnet, stands, runs away up the shore"""
    a = tri(E_(f, *IN), 3.7, .36) ; p = spot(f, a, 1.42)
    if f > RUN: s = f - RUN; d = .03 * s * s if s < 5 else .75 + .33 * (s - 5); u = min(1, d / 13.5); w = V((p.x, p.y, 0)); q1, q2 = w + V((2.6, 1.2, 0)), V((4.3, 12.5, 0)); p = w * (1 - u) ** 2 + q1 * 2 * u * (1 - u) + q2 * u * u
    return p
def gz(p): u, v = V((p.x, p.y)).dot(V((HD.x, HD.y))), V((p.x, p.y)).dot(V((NB.x, NB.y))); return max(0., -.10 + .52 * math.exp(-((v - 3.35 - .22 * sin(u * .9) - .12 * sin(u * 2.3 + 1)) / (.42 + .12 * sin(u * 1.7))) ** 2) * (.72 + .26 * sin(u * 1.3)), shore(p.x, p.y))
DIST = None
def dist(f):
    global DIST
    if DIST is None: P_ = [runP(g) for g in range(1100, 1420)]; DIST = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(P_, P_[1:])])])
    return float(np.interp(f, range(1100, 1420), DIST))
def cop(f, cam):
    b = sin(f * .27 + 1); D_ = HT[KP] / 2.69; wk = E_(f, IN[0] - 2, IN[0]) * (1 - E_(f, IN[1] - 3, IN[1] + 1)); ru = E_(f, RUN, RUN + 4); hop = .16 * bump(f, RUN - 1, 5); g = runP(f); P_ = V((g.x, g.y, gz(g) + .07 * E_(f, 1208, 1220) * (1 - E_(f, 1286, 1298)) + hop + .05 * abs(sin(f * .8)) * ru)); stp = E_(f, 1170, 1178) * (1 - E_(f, 1200, 1210)); ask = E_(f, 1208, 1220) * (1 - E_(f, 1286, 1298)); nod = sum(bump(f, t, 4) for t in (1224, 1236, 1248, 1260)); sh = E_(f, TW_ + 3, TW_ + 7); cr = bump(f, RUN - 7, 5); hit = bump(f, TW_ + 5, 5); hd = .05 + .012 * b + .05 * cr + .02 * nod + .03 * wk
    S_ = KP if f < RUN else KP0; Pr = base(KP, hd, lean_side=-7 * ask - 1.5 * nod * ask + 3 * wk + 7 * hit + 1.0 * b * (1 - ru) + 12 * ru, head_dy=-.02 * hit)
    an = 334 if f < RUN - 2 else (334 + 76 * ease(seg(f, RUN - 2, RUN + 3))) % 360
    if wk > .02 or f >= RUN: PA.walk(Pr, KP, hd, dist, f)
    ts = E_(f, TOSS - 7, TOSS - 2) * (1 - E_(f, TOSS - 1, TOSS + 3)); th = E_(f, TOSS - 1, TOSS + 3) * (1 - E_(f, TOSS + 12, TOSS + 20)); pd = E_(f, 1204, 1214)
    L_ = V((-.62, 1.16 + .03 * b)); L_ = L_.lerp(V((-.92, 2.02 + .03 * b)), stp); L_ = L_.lerp(V((-.84, 1.92 + .03 * b)), pd); L_ = L_.lerp(V((-.70, 1.50)), ts); L_ = L_.lerp(V((-.86, 2.10)), th); R_ = V((.62, 1.16 - .03 * b)); R_ = R_.lerp(V((.60, 1.10)), stp); R_ = R_.lerp(V((.60, 1.10 + .10 * nod)), ask); R_ = R_.lerp(V((.88, 2.06)), th)
    L_ = L_.lerp(V((-.90, 1.98 + .14 * sin(f * .8))), ru); R_ = R_.lerp(V((.92, 1.98 + .14 * sin(f * .8 + 2))), ru); Pr['arms'] = {-1: rch(KP, Pr, an, -1, L_.x, L_.y, .12, .10), 1: rch(KP, Pr, an, 1, R_.x, R_.y, .12, .10)}; Pr['over'] = ()
    Pr['hat_up'] = round(.05 * wk * abs(sin(f * .42)) + .22 * hit + .05 * nod * .4, 3) if f < RUN else 0; Pr['hat_tilt'] = round(4 * hit + 2 * b, 1) if f < RUN else 0
    e = 'r_str' if f < 1196 else 'r_b' if f < 1198 else 'r_str' if f < ASK else SAYP[(f - ASK) // 3 % 8] if f < 1267 else 'r_wt' if f < 1288 else 'r_hu' if f < TW_ + 4 else 'r_dr' if f < CR_ + 3 else 'r_dn' if f < RUN - 2 else 'r_go'
    return (S_, P_, an, Pr, e, 0.), off_card(P_, D_, cam, L_.x - .02, L_.y, .07), pd * (f < TOSS)
def apply_p(sc, f):
    patch(); cam = set_cam(PT, f); G['fill'].location = (cam.x - 1.4, cam.y - 2, 4.4); G['fill'].rotation_euler = (V((0, 0, .9)) - G['fill'].location).to_track_quat('-Z', 'Y').to_euler()
    if 'bon' not in G: D.find_dash(sc); bon(sc); G['deck'] = G['bon']['deck']
    IS.sky(sc, 800); IS.ringsN(740); G['car'].matrix_world = carM(f); D.crack(f); drops(f); D.drops(f, {}); p, h = driverP(f, cam); G['cup'].matrix_world = Matrix.Translation(h) @ Matrix.Rotation(D2R(14 * bump(f, LAND + 4, 6) + 8 * bump(f, SL + 3, 6) + 6 * bump(f, SINK + 3, 6)), 4, 'Y') @ Matrix.Rotation(D2R(200), 4, 'Z') @ Matrix.Scale(1.9, 4)
    s = sealP(f); G['seal'].matrix_world = s; G['ring'].matrix_world = s @ Matrix.Translation((-.02, 0, .03)) @ Matrix.Diagonal((1, .92, .80, 1)); G['fish'].matrix_world = fishP(f); L_ = [p]; hd = None
    if f >= IN[0]:
        c, h2, on = cop(f, cam); G['pad'].matrix_world = Matrix.Translation(h2 + V((0, 0, .03))) @ Matrix.Rotation(D2R(-14), 4, 'Y') @ Matrix.Rotation(D2R(-18), 4, 'X') @ Matrix.Scale(max(.001, on), 4) if on > .02 else Matrix.Translation(HID); L_ = [c, p]
    else: G['pad'].matrix_world = Matrix.Translation(HID)
    if 'tos' not in G: G['tos'] = tuple(cop(TOSS, V(cam_at(PT, TOSS)[0]))[1])
    pages(f, G['tos'])
    if f >= RUN:
        if 'hat0' not in G: q = runP(RUN); G['hat0'] = (q.x - .03, q.y - .02, gz(q) + 1.98 * .965 + .17)
        G['cap'].matrix_world = capM(f, G['hat0'])
    else: G['cap'].matrix_world = Matrix.Translation(HID)
    people(L_, cam)
if __name__ == '__main__': run('P', 'ip_set', build_p, apply_p, PT, F0, F1)

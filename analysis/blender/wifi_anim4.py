#!/usr/bin/env python3
"""Wi-Fi road shots 16-19 (31.84-38.96 s, frames 955-1171). Same street as wifi_anim3.py.
H  955-1074   shots 16-17: high over the queue > down to the painter on his crate, he tosses a lettuce > close on his watch
I  1064-1182  shots 18-19: the rich man behind the wheel > low at the spinning wheels and smoke > backwards in front of the racing truck, up to his face
python wifi_anim4.py --frames H990,I1100 | --range I 1064 1183  [--scale 66.67] [--samples 6]"""
import wifi_anim3 as Y3
from wifi_anim3 import *
A = Y3.A; Z = Y3.Z


# ------------------------------------------------------------------ models
def soft(m):                                                                             # smoke: thick in the middle, no edge at all, so puffs melt into one cloud
    t = m.node_tree; N_ = t.nodes; ob = N_.new('ShaderNodeObjectInfo'); lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5; mk = lambda op, v=None: (lambda n: (setattr(n, 'operation', op), v is not None and setattr(n.inputs[1], 'default_value', v), n)[-1])(N_.new('ShaderNodeMath'))
    a, b, c = mk('SUBTRACT'), mk('POWER', 2.2), mk('MULTIPLY'); a.inputs[0].default_value = 1; a.use_clamp = True; t.links.new(lw.outputs['Facing'], a.inputs[1]); t.links.new(a.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], c.inputs[0]); t.links.new(ob.outputs['Alpha'], c.inputs[1]); t.links.new(c.outputs[0], N_['Principled BSDF'].inputs['Alpha'])
def leaf(r, az, top, m, seed, wide=.95):
    """One wavy leaf that wraps around a round lettuce head: from the root up to `top` degrees over it."""
    q = random.Random(seed); n, k = 9, 15; v = []; ph = q.uniform(0, 6); ca, sa = math.cos(az), math.sin(az)
    for i in range(n):
        t = i / (n - 1); a = math.radians(top) * t; fl = r * (1 + .20 * t ** 4)
        for j in range(k):
            u = -1 + 2 * j / (k - 1); w = wide * math.sin(math.pi * min(.72, .10 + .62 * t)) * u; ed = max(abs(u) ** 3, t ** 5); rr = fl * (1 + .13 * ed * math.sin(8 * u + 5 * t + ph)); x, y, z = rr * math.sin(a) * math.cos(w), rr * math.sin(a) * math.sin(w), r - rr * math.cos(a); v.append((x * ca - y * sa, x * sa + y * ca, z))
    o = mesh('lf', v, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(n - 1) for j in range(k - 1)], m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def lettuce():
    g = [flat('lt%d' % i, c, .55) for i, c in enumerate(((.07, .36, .02), (.16, .54, .04), (.36, .72, .10)))]
    def mk():
        ball((0, 0, .125), .100, g[2], (1, 1, 1), 18)
        for ring_, (n, r, t, m, w) in enumerate(((6, .165, 100, 0, .85), (5, .142, 128, 1, .95), (4, .118, 158, 2, 1.0))): [leaf(r, 2 * math.pi * i / n + ring_ * .6, t, g[m], 7 * ring_ + i, w) for i in range(n)]
    return mk
def basket():
    a, b = flat('bsk', (.52, .27, .09), .7), flat('bsk2', (.70, .42, .17), .7)
    for i in range(6): r = .21 + .012 * i; sweep('bw', [(r * math.cos(t), r * math.sin(t), .035 + .042 * i + .006 * math.sin(12 * t + i * math.pi)) for t in [k * math.pi / 36 for k in range(73)]], .024, (a, b)[i % 2], 8, cap=False)
    lathe('bb', [(0, .012), (.21, .012), (.21, .03), (0, .03)], a); sweep('bh', [(.27 * math.cos(t), 0, .26 + .25 * math.sin(t)) for t in [k * math.pi / 16 for k in range(17)]], .018, b, 8)
def crate():
    w = [flat('cr%d' % i, c, .75) for i, c in enumerate(((.62, .36, .15), (.70, .43, .20), (.55, .31, .13)))]
    for s in S1:
        for i in range(3): box((0, s * .20, .075 + .135 * i), (.66, .025, .115), w[i]); box((s * .32, 0, .075 + .135 * i), (.025, .40, .115), w[(i + 1) % 3])
        for x in S1: box((x * .30, s * .185, .205), (.05, .05, .41), w[2])
    for i in range(4): box((-.2475 + .165 * i, 0, .415), (.155, .43, .025), w[i % 3])
def watch():
    gd, wh, bk, st = flat('wg', (.95, .58, .08), .22, metal=.5), flat('ww', (.94, .92, .86), .4), flat('wk', (.02, .02, .03), .4), flat('wst', (.40, .13, .04), .6)
    def body():
        o = lathe('wb', [(0, -.012), (.072, -.012), (.086, 0), (.086, .012), (.074, .018), (.070, .010), (0, .010)], gd, 32); f = lathe('wf', [(0, .0115), (.071, .0115), (.071, .006), (0, .006)], wh, 32); [box((.055 * math.cos(a), .055 * math.sin(a), .0125), (.007, .007, .002), bk) for a in [k * math.pi / 2 for k in range(4)]]; ball((0, 0, .015), .008, gd, seg=8)
        [box((s * .098, 0, -.012), (.055, .062, .014), st) for s in S1]; ball((0, .092, 0), .013, gd, seg=8)
    def hand(L, w): return lambda: box((0, L / 2 - .008, .014), (w, L, .003), bk)
    return group('watch', made(body)), group('wh1', made(hand(.056, .008))), group('wh2', made(hand(.038, .011)))
def cab_open():
    """The truck gets an open cab for the morning drive: roof and windows cut off above the doors, so he is whole behind the wheel."""
    import bmesh; Zs = 2.47; tb = G['truck'][0]; bd = next(o for o in tb.children if 'Body' in o.data.materials[0].name); o = bd.copy(); o.data = bd.data.copy(); bpy.context.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Zs), plane_no=(0, 0, 1)); bmesh.ops.delete(bm, geom=[q for q in bm.faces if (lambda c: c.z > Zs + .001 and -1.25 < c.y < .10)(q.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()
    tr = flat('cabt', (.02, .02, .025), .5); a = set(bpy.data.objects); sweep('stw4', [(.20 + .17 * math.cos(k * math.pi / 12), -.83 + .05 * math.sin(k * math.pi / 12), 2.60 + .16 * math.sin(k * math.pi / 12)) for k in range(25)], .020, tr, 8, cap=False)
    [box((s * .60, -.48, Zs + .012), (.07, .72, .035), tr) for s in S1]; box((0, -.12, Zs + .012), (1.22, .06, .035), tr); bpy.context.view_layer.update()
    ex = [q for q in bpy.data.objects if q not in a]
    for q in ex: mw = q.matrix_world.copy(); q.parent = tb; q.matrix_parent_inverse = Matrix(); q.matrix_basis = mw
    return bd, o, ex
def build4():
    sc = Y3.build3(); t0 = time.time(); mk = lettuce(); G['bsk'] = group('bskg', made(basket) + [o for i, (x, y, z, a) in enumerate(((-.09, .06, .17, 0), (.10, .05, .18, 1.), (0, -.09, .19, 2.), (.02, .03, .27, 4.))) for o in place_(made(mk), x, y, z, a, .82)]); G['let'] = group('letg', made(mk)); G['crate'] = group('crg', made(crate)); G['watch'] = watch(); G['cab'] = cab_open()
    en = [o for o in G['truck'][0].children if 'Engine' in o.data.materials[0].name][0]; pts = [v.co for v in en.data.vertices if v.co.z > 2.66]; cl = []
    for p in pts:
        c = next((c for c in cl if math.hypot(c[0].x - p.x, c[0].y - p.y) < .07), None)
        if c: c[0] = (c[0] * c[1] + p) / (c[1] + 1); c[1] += 1
        else: cl.append([p.copy(), 1])
    G['pipes'] = [c[0] for c in cl if abs(c[0].x) > .25]; print('PIPES', [[round(x, 2) for x in p] for p in G['pipes']]); G['pfl'] = []
    for _ in G['pipes']:
        o = [sweep('pf%d' % j, [(0, 0, L_ * k_ / 10) for k_ in range(11)], lambda t, r=r: r * (.55 + 2.6 * t) * (1 - t) ** 1.15 + .002, flat('pf%d' % j, c, .5, emit=e_), 10) for j, (c, r, L_, e_) in enumerate((((1., .28, .02), .052, .30, 3.), ((1., .76, .20), .030, .19, 5.)))]; [setattr(x, 'visible_shadow', False) for x in o]; G['pfl'].append(group('pfg', o))
    q = random.Random(17); sm = [flat('smk%d' % i, c, 1.) for i, c in enumerate(((.86, .85, .84), (.70, .69, .70)))]; [soft(m) for m in sm]; pr = [ball((0, 0, -60), 1, m, (1, 1, .88), 16) for m in sm]
    def cp(o): c = o.copy(); bpy.context.collection.objects.link(c); return c                # copies: bpy.ops is very slow in this big scene
    G['smoke'] = [(cp(pr[i % 2]), q.uniform(-1, 1), q.uniform(.6, 1.3), q.uniform(.26, .55), q.uniform(-1, 1)) for i in range(300)]; [setattr(o, 'visible_shadow', False) for o, *_ in G['smoke']]
    def sp(n, lo, hi, a=29.5, b=45): return [(*rc(q.uniform(a, b), q.uniform(lo, hi), -.03), q.uniform(0, 360), q.uniform(.9, 1.5)) for _ in range(n)]
    for i, c in enumerate(((.95, .93, .90), (.92, .16, .38), (.42, .20, .75))):
        def fl_(): g = flat('mfg4', (.09, .36, .03), .6); m = flat('mf4%d' % i, c, .5); sweep('mfs', [(0, 0, 0), (.01, 0, .24)], .010, g, 6); [ball((.055 * math.cos(k * 1.257), .055 * math.sin(k * 1.257), .25), .040, m, (1, 1, .5), 10) for k in range(5)]; ball((0, 0, .265), .030, flat('mfd4', (.95, .55, .02), .6), seg=10)
        W.dup_now(made(fl_), sp(26, 2.65, 4.2, 33) + sp(34, 4.0, 8.5))
    W.dup_now(made(W.tuft_), [(x, y, z, r_, k * 1.3) for x, y, z, r_, k in sp(110, 2.5, 4., 33) + sp(200, 3.5, 8.5)]); W.dup_now(made(W.berry_), [(*rc(29.5 + .36 * i, 2.85 + .42 * (i % 3), -.02), 50 * i, 1.0 + .2 * (i % 3)) for i in range(44)] + sp(14, 4.8, 8.2))
    G['sun'] = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'); G['sun0'] = (G['sun'].rotation_euler.copy(), tuple(G['sun'].data.color), G['sun'].data.energy); print('EXTRA %.0fs' % (time.time() - t0)); return sc
def place_(ob, x, y, z, a, s):
    for o in ob: o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(s, 4) @ o.matrix_world
    return ob


# ------------------------------------------------------------------ acting
PP = V((2.92, 2.75, 0)); BSK = V((2.45, 3.20, 0)); GO = 1118; S0 = 41.0; VT = .45; FL = 1103                      # crate, basket; the truck leaves on GO
def toss(f):
    """Lettuce: two throws with the right hand (screen left), then it rests in the hand. -> height above the hand, squash of the arm"""
    for a in (984, 1006):
        if a <= f < a + 17: t = (f - a) / 17; return 4 * t * (1 - t) * .62, 0, t
        if a - 6 <= f < a: return 0, math.sin(math.pi * (f - a + 6) / 6), None
        if a + 17 <= f < a + 24: return 0, .9 * math.sin(math.pi * (f - a - 17) / 7), None
    return 0, 0, None
def painter4(f, cam):
    k = KQ; D = DQ; b = math.sin(f * .17); P_ = PP.copy(); Pr = dict(RR.idle(0), breathe=0); ang = 330; h, dip, t = toss(f); w = E_(f, 1035, 1044); nd = sum(math.sin(math.pi * seg(f, a, a + 7)) for a in (1053, 1061)); Pr['hip_dy'] = .50 + .012 * b; Pr['lean_side'] = 2.2 * b + 3 * dip - 4 * w; Pr['head_dy'] = -.018 * b + .045 * nd
    tp = max(0, math.sin(f * .45)); Pr['legs'] = {1: [(.25, .16, .10), (.27, .54, .10)], -1: [(-.22, .15 - .03 * tp, .10), (-.27, .54 - .05 * tp, .10)]}
    hd = off_card(P_, D, cam, -.84, .98 - .10 * dip + .06 * (h > 0), .09); out_ = (off_card(P_, D, cam, -1, 0) - off_card(P_, D, cam, 0, 0)).normalized(); X['let'] = hd + out_ * (.02 + .30 * h) + V((0, 0, .02 + h))                # flies a little outwards, never over his cheek
    X['spin'] = (t or 0) * 2 * math.pi
    up = off_card(P_, D, cam, .66, 1.16 + .01 * b, .09); X['wat'] = off_card(P_, D, cam, .655, .985 + .01 * b, .13); X['won'] = E_(f, 1037, 1043)
    Pr['arms'] = {-1: T.reach(k, Pr, ang, -1, *on_card(P_, D, cam, hd), .14, .06), 1: mixP(w, [(.36, .22, .04), (.30, .46, .10)], T.reach(k, Pr, ang, 1, *on_card(P_, D, cam, up), .10, .06))}
    e = 'happy' if f < 984 else ('lookL' if h or dip else 'smug') if f < 1031 else blink(f, 1034, 'smug', 'lookR') if f < 1052 else blink(f, 1052, 'lookR', 'smug'); CROP[k] = -9; return k, P_, ang, Pr, e, None
def s_trk(f):
    u = f - GO; return S0 - VT * (0 if u <= 0 else u * u / 28 if u < 14 else u - 7)
def lift(f):                                                                           # front wheels go up when he floors it, come down with a bounce
    return 9.5 * smooth(seg(f, GO - 2, GO + 10)) * (1 - smooth(seg(f, GO + 15, GO + 27))) - 1.6 * math.exp(-max(0, f - GO - 27) / 5) * math.sin(max(0, f - GO - 27) * .7) * (f > GO + 27)
def truckM(f):
    sh = E_(f, FL, FL + 6) * (1 - .55 * E_(f, GO + 6, GO + 20)); e = bpy.data.objects.get('trE') or bpy.data.objects.new('trE', None); M = onlane(e, s_trk(f), 1.1, 1, .5 * math.sin(f * 1.7) * sh); hop = .035 * abs(math.sin((f - GO) * .55)) * E_(f, GO + 26, GO + 32); c = V((0, 1.215, 0)); M = Matrix.Translation((0, 0, hop)) @ M @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(-lift(f)), 4, 'X') @ Matrix.Translation(-c); return M, .018 * math.sin(f * 2.3) * sh - .05 * E_(f, FL, FL + 4) * (1 - E_(f, GO, GO + 8))
def i_rich(f, cam, M):
    k = KR; b = math.sin(f * .23); st = E_(f, FL - 7, FL - 1) * (1 - E_(f, FL - 1, FL + 3)); hit = E_(f, FL - 1, FL + 3); bk = E_(f, GO - 1, GO + 7); j = math.sin(f * 2.1) * hit; P_ = M @ V((.10, -.42, 0)); sill = (M @ V((.62, -.42, 2.50))).z; P_.z = sill + .74 - headz(k) + .10 * st - .06 * hit * (1 - bk); X['cz'] = sill; CROP[k] = sill
    Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = 0; Pr['lean_side'] = 2.5 * b * (1 - hit) + 1.3 * j - 6 * bk + 3 * bk * math.sin(f * .31); Pr['head_dy'] = -.03 * st + .03 * hit * (1 - bk) + .008 * j; wl = [M @ V((.20 + s * .17, -.83, 2.64)) for s in (-1, 1)]
    g = {s: T.reach(k, Pr, 350, s, *on_card(P_, DR, cam, wl[0 if s < 0 else 1]), .12, .05) for s in S1}; pu = E_(f, 1150, 1158); fist = [(.44, -.02, .10), (.62, -.46 - .08 * math.sin(f * .6), .14)]
    Pr['arms'] = {-1: g[-1], 1: mixP(pu, g[1], fist)}; e = 'smug' if f < 1078 else blink(f, 1078, 'smug', 'proud') if f < FL - 6 else 'grump' if f < FL + 2 else 'busy' if f < GO else 'jumpy' if f < GO + 13 else 'laughing' if f < 1150 else 'crazy'; return k, P_, 350, Pr, e
E['crazy'] = dict(E['angry'], mouth='teeth')
def props4(f, S):
    hide = V((0, 0, -60)); H_ = S == 'H'
    for n, p in (('bsk', BSK), ('crate', PP + V((.13, .245, 0)))): G[n].location = p if H_ else hide; G[n].rotation_euler = (0, 0, -.45)
    G['let'].location = X['let'] if H_ else hide; G['let'].rotation_euler = (.35, X.get('spin', 0), .4); wb, h1, h2 = G['watch']; cam = G['cam'].location
    if H_ and X['won'] > .01:
        R_ = (cam - X['wat']).to_track_quat('Z', 'Y').to_matrix().to_4x4(); s = max(.01, X['won']) * 1.75; M = Matrix.Translation(X['wat']) @ R_ @ Matrix.Rotation(.10, 4, 'Z') @ Matrix.Scale(s, 4); tk = f // 8; wb.matrix_world = M; h1.matrix_world = M @ Matrix.Rotation(-tk * math.pi / 15 - .4, 4, 'Z'); h2.matrix_world = M @ Matrix.Rotation(1.1, 4, 'Z')
    else: wb.location = h1.location = h2.location = hide
    for o in G['horn'] + (G['wrench'], G['ladder'], G['jet'][0], G['turtle']): o.location = hide
    for o in G['rings'] + X['phone'] + X['phone2'] + [e for e, _ in X['fly']]: o.location = hide
    for o, *_ in G['dust']: o.location = hide
    for e, _ in G['jet'][1]: e.location = hide
    bd, op, ex = G['cab']; bd.hide_render = True; op.hide_render = False; b, w = G['truck']; M = G['MT']; sh = G['shk']; b.matrix_world = Matrix.Translation((0, 0, sh)) @ M; w.matrix_world = M
    u = f - FL; sp = 0 if S == 'H' or u < 0 else .42 * min(u, GO - FL) + (0 if f < GO else (S0 - s_trk(f)) / 1.055 + .10 * min(12, f - GO))
    for o in w.children: c = V((0, -1.33 if 'Tire1' in o.data.materials[0].name else 1.215, 1.055)); o.matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(sp, 4, 'X') @ Matrix.Translation(-c)
    fl = 0 if S == 'H' else E_(f, FL, FL + 3) * (1 - E_(f, GO - 4, GO + 1))                               # only while he revs: later they would cover his face
    for i, (e, p) in enumerate(zip(G['pfl'], G['pipes'])): q = fl * (.75 + .45 * math.sin(f * 2.4 + i * 2.1)); e.matrix_world = b.matrix_world @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(-40), 4, 'Y') @ Matrix.Diagonal((max(.01, q), max(.01, q), max(.01, .72 * q), 1)) if q > .02 else Matrix.Translation(hide)
    for i, (o, sx, v, r_, a) in enumerate(G['smoke']):                                    # tyre smoke: rolls out behind and beside the wheels, stays where it was born
        o.location = hide; t0 = FL + i * .225; t = (f - t0) / (17 + 6 * v)
        if S != 'I' or not 0 < t < 1: continue
        ax = (1.215, 1.215, -1.33)[i % 3]; sd = (-1) ** i; p = truckM(t0)[0] @ V((sd * 1.25, ax + .5, .0)); p.z = 0; q = M.to_3x3() @ V((sd * (.35 + .55 * abs(a)), .9 + .5 * v, 0)); o.location = p + q * t * 1.7 + V((0, 0, .30 + 1.15 * t * v)); s = r_ * (1.35 + 1.5 * t); o.scale = (s, s, s * .88); o.color = (1, 1, 1, .36 * min(1, t * 6) * (1 - t) ** 1.2)
    r0, c0, e0 = G['sun0']; G['sun'].data.color = (1, .80, .56) if S == 'I' else c0; G['sun'].rotation_euler = (math.radians(58), 0, r0.z) if S == 'I' else r0


# ------------------------------------------------------------------ hooks
_pp, _app, _apl, _cam, _ptr = TW.people, TW.apply, Y3.apply, A.camera, A.painter
def people4(f, cam, S):
    if S not in 'HI': return _pp(f, cam, S)
    q = 560 + (f - 955) % 400; out = [p for p in Z._people(q, cam, 'B') if p[0] in ('pt_seller',)]; out = [(n, V((4.10, 10.5, P_.z)) if n == 'pt_seller' else P_, a, Pr, e) for n, P_, a, Pr, e in out]; X['ph2at'] = []
    if 'pt_seller' in X['at']: at = X['at']['pt_seller']; X['at']['pt_seller'] = (V((4.10, 10.5, at[0].z)),) + tuple(at[1:])
    queue(600 + (f - 955) * .4, 'C'); M = G['M']; G['shk'] = 0
    if S == 'H':
        e = bpy.data.objects.get('trE') or bpy.data.objects.new('trE', None); G['MT'] = onlane(e, ST + 1.4, 1.1); out.append(driver(700, M['car'])); out.append(busman('dr_bus', 700 + f - 955, M['bus1'], 574)); out.append(h_rich(f, cam, G['MT']))
    else:
        for n in ('bus1', 'bus2'): G[n].location = V((0, 0, -60))
        G['MT'], G['shk'] = truckM(f); out.append(i_rich(f, cam, Matrix.Translation((0, 0, G['shk'])) @ G['MT']))
        for i, (n, s0, o_, a_) in enumerate((('jeer0', 28.0, -3.9, 12), ('jeer1', 24.6, -3.8, 16))):
            p, r = lane(s0), lane(s0 + .1) - lane(s0); r.normalize(); w = p + V((r.y, -r.x, 0)) * (o_ - OFF); P_, Pr = TW.pose(n, HT[n], (w.x, w.y), a_, ('wave', 'hop')[i], (24, 26)[i], 9, f, 'D'); e = 'glad'
            if s_trk(f) < s0 + 7: Pr = ears(n, i, f, GO + 7 + round((S0 - s0 - 7) / VT)); P_ = V((w.x, w.y, 0)); e = 'jumpy'
            out.append((n, P_, a_, Pr, e))
    return out
def h_rich(f, cam, M):
    k, P_, a, Pr, e = i_rich(1070 + (f - 955) % 20, cam, M); s = .5 * math.sin(f * .5); Pr['arms'][1] = [(.44, -.02, .10), (.60, -.44 - .10 * s, .14)]; return k, P_, a, Pr, 'angry'
def apply4p(f, cam, S): _app(600 + (f - 955) if S in 'HI' else f, cam, 'B' if S in 'HI' else S)
def painter_d(f, cam): return painter4(f, cam) if G.get('S') == 'H' else (KQ, V((0, 0, -60)), 330, dict(RR.idle(0), breathe=0), 'happy', None) if G.get('S') == 'I' else _ptr(f, cam)
def camera4(S, f):
    if S != 'I': return _cam(S, f)
    b = sum(s_trk(f + d) for d in range(-8, 9)) / 17; p, t, l, r = _cam(S, f); return V(rc(b + p.x, p.y, p.z)), V(rc(b + t.x, t.y, t.z)), l, r                        # keys of take I are written relative to the truck
TW.people = people4; TW.apply = apply4p; A.painter = painter_d; A.camera = camera4
A.CAMS.update({
    'H': [(955, (-2.5, -4.4, 5.7), (1.9, 8.0, .9), 27.5, 1.6), (984, (-.7, -2.3, 3.2), (2.4, 4.8, .95), 27.5, .4), (1012, (.70, -.85, 1.75), (2.70, 3.0, .88), 27.5, -.6), (1040, (1.45, .20, 1.40), (2.88, 2.75, .92), 27.5, -.2), (1075, (2.05, 1.10, 1.28), (2.90, 2.75, 1.00), 27.5, .8)],
    'I': [(1064, (-3.0, 3.0, 3.75), (-.35, .15, 3.15), 27.5, 1.4), (1090, (-3.7, 4.0, 2.9), (-.40, .30, 2.85), 27.5, .4), (1114, (-4.7, 5.0, 1.75), (-.10, .40, 2.10), 27.5, -1.2), (1138, (-6.0, 4.0, 2.45), (0, .10, 2.35), 27.5, -.4), (1160, (-5.6, 2.2, 3.2), (-.2, .10, 2.75), 27.5, .8), (1183, (-4.2, 1.3, 3.85), (-.40, .10, 3.15), 27.5, 1.4)]})
def apply(sc, S, f):
    G['S'] = S
    if S not in 'HI': return _apl(sc, S, f)
    A.apply(sc, S, f); queue(600 + (f - 955) * .4, 'C'); G['car'].location = V((0, 0, -60)); hide = V((0, 0, -60)); [setattr(G[n], 'location', hide) for n in (('pole', 'roll', 'bucket', 'cone'))]
    if S == 'I': [setattr(G[n], 'location', hide) for n in ('bus1', 'bus2')]; G['cars'][0].location = hide
    props4(f, S)
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build4(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

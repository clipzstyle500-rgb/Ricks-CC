#!/usr/bin/env python3
"""Penguin general, look picture (shot 25): on the castle square the penguin general bows with the soldier's fish, the soldier is shocked, the Commander cries, the whole line holds its breath.
python penguin_square.py OUT.png [--scale 50] [--samples 24]
Models (Sketchfab, CC Attribution): "King Penguin" by kenchoo, "Medieval Pentagon Castle" by Sereib. Uniforms, hat, cape, medals, fish: own."""
import airport_home as AH
from airport_home import *
import penguin_cast, penguin_kit as PK
q = random.Random(8); S_.update(castle='aa352f61de1646209a36f634e6b6dc27')
CAM = V((.05, -5.45, 1.14)); TGT = V((.08, 1.5, 1.70)); SOL, BOS = (1.05, -.98), (-1.00, -.62); PEN = (-.14, -1.50, .02, 44)
def ss(a, b, v): t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def hz(x, y): return 3.4 * ss(13, 34, y) * (1 + .08 * math.sin(x * .2)) + 2.4 * ss(6.8, 15, abs(x)) * ss(2, 9, y) + 5 * ss(50, 110, y)


def fish(M4, L=.58):
    """Own fresh herring: silver belly, blue-green back, eye, gill, fins, forked tail. Nose at +x, back at +z."""
    n, k = 40, 20; w = lambda t: .5 * L * (.40 * math.sin(math.pi * t ** .62) ** .85 * (1 - .22 * t) + .05); v, f, uv = [], [], []
    for i in range(n + 1):
        t = i / n * .90; r = w(t) * (min(1, t / .02) ** .5 if t < .02 else 1); x = L * (.5 - t); bend = -.10 * L * (2 * t - .9) ** 2
        for j in range(k): a = 6.2832 * j / k; v.append((x, r * .42 * math.sin(a), r * .80 * math.cos(a) + bend))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)] + [tuple(range(k)), tuple(range(n * k, n * k + k))[::-1]]
    m = bpy.data.materials.new('fsh'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .24; b.inputs['Metallic'].default_value = .2; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'hgt'; ns = nt.nodes.new('ShaderNodeTexVoronoi'); ns.inputs['Scale'].default_value = 90; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], ns.inputs['Vector']); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .22; nt.links.new(ns.outputs['Distance'], mx.inputs[0]); nt.links.new(at.outputs['Fac'], mx.inputs[2])
    rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .38; e[0].color = (.93, .94, .95, 1); e[1].position = .92; e[1].color = (.02, .10, .20, 1); x_ = e.new(.70); x_.color = (.60, .74, .82, 1); x_ = e.new(.82); x_.color = (.05, .30, .44, 1); nt.links.new(mx.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    o = mesh('fish', v, f, m, True); a = o.data.attributes.new('hgt', 'FLOAT', 'POINT'); a.data.foreach_set('value', [.5 + .5 * math.cos(6.2832 * (i % k) / k) for i in range(len(v))]); fin = flat('fin', (.07, .24, .34), .4, metal=.2); wh, bk = flat('few', (.95, .92, .80), .2), flat('feb', (.01, .01, .01), .1); O = [o]
    zt = -.10 * L * .81; O += [mesh('tl', [(-.38 * L, .004, zt + .035 * L), (-.60 * L, .010, zt + .22 * L), (-.50 * L, 0, zt), (-.60 * L, .010, zt - .22 * L), (-.38 * L, .004, zt - .035 * L)], [(0, 1, 2), (0, 2, 4), (4, 2, 3)], fin), mesh('df', [(.08 * L, 0, .15 * L), (-.02 * L, 0, .28 * L), (-.12 * L, 0, .15 * L)], [(0, 1, 2)], fin), mesh('bf', [(-.06 * L, 0, -.13 * L), (-.14 * L, 0, -.24 * L), (-.17 * L, 0, -.12 * L)], [(0, 1, 2)], fin)]
    for s in S1:
        O.append(mesh('pf', [(.20 * L, s * .075 * L, -.05 * L), (.06 * L, s * .13 * L, -.13 * L), (.11 * L, s * .085 * L, -.02 * L)], [(0, 1, 2)], fin)); O.append(ball((.385 * L, s * .060 * L, .004 * L), .036 * L, wh, (1, .5, 1), 16)); O.append(ball((.388 * L, s * .074 * L, .004 * L), .024 * L, bk, (1, .5, 1), 12)); O.append(sweep('gl', [(.25 * L + .035 * L * math.cos(a_), s * (.083 * L - .012 * L * abs(math.sin(a_))), .085 * L * math.sin(a_) - .01 * L) for a_ in np.linspace(-1.2, 1.2, 10)], .0035 * L, fin, 6))
    bpy.context.view_layer.update()
    for o in O: o.matrix_world = M4 @ o.matrix_world
    return O


def scene(sc):
    g = PK.General(); BW = dict(PK.BOW, Sp1=(17, 0, 0), Sp2=(13, 0, 0), Sp3=(6, 0, 0), Chest=(4, 0, 0), N1=(2, 0, 0), N3=(-6, 0, 0), Head=(-14, 0, 0), LSh=(0, 14, 0), LArm=(-18, 6, 0), LEl=(-10, 0, 0), RSh=(0, -14, 0), RArm=(-18, -6, 0), REl=(-10, 0, 0)); g.pose(BW); g.bake(1.32, *PEN)
    hb = g.hd['Head']; mouth = g.follow('Head', (0, hb.y - 15.5, hb.z - 3.2)); tipb = g.follow('Head', (0, hb.y - 22, hb.z - 4.5)); print('beak', mouth, tipb)
    others = [(-4.05, 7.6, 0, 20), (-3.32, 7.9, 0, 25), (-2.62, 7.5, 0, 45)]; bare = PK.General(cape=False, hat=False, medals=0); TOP = 3.0
    for i, (x, y, z, a) in enumerate(others): bare.pose(dict(PK.PROUD, N3=(-6, 0, 14 * (i - 1)), LArm=(0, 16 - 22 * (i == 1), 0))); bare.bake(1.05, x, y, TOP - .02 - .12 * (i == 1), a)
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats']()
    W.grid('gr', -80, 80, -9, 130, 150, 150, lambda x, y: hz(x, y) - .06, BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1))
    cob = P('cob', 'cobblestone_floor_08', 1.25, (1.0, .86, .70), 1.0); pav = P('pvb', 'stone_tiles_02', 1.3, (1.0, .84, .64), 1.0); W.grid('sq', -7.4, 7.4, -9, 13.2, 60, 80, lambda x, y: 0., cob)
    for s in S1:
        for y in (-2.9, 1.62): box((s * 4.3, y, .008), (6.4, .30, .03), pav)
    crp, crg = BS.tex_mat('crp', 'noise', (.010, .045, .20), (.016, .070, .27), scale=60, bump=.35), flat('crg', (.80, .46, .08), .5)
    grid('crp', -.98, .98, -8, 6.0, 40, 200, lambda x, y: .014 + .004 * math.sin(y * 5 + x * 2), crp)
    for s_ in S1:
        for x0, w_ in ((.86, .055), (.77, .018)): grid('crg', s_ * x0 - w_, s_ * x0 + w_, -8, 6.0, 4, 200, lambda x, y: .019 + .004 * math.sin(y * 5 + x * 2), crg)
    ptm = [flat('ptl%d' % i, c, .6) for i, c in enumerate(((.88, .84, .76), (.92, .50, .04), (.90, .36, .42)))]
    for i in range(150):                                                              # flower petals thrown by the visitors
        y_ = q.uniform(-4.3, 2.0); x_ = q.uniform(-.38, .38) * (y_ + 6.4); a_, l_ = q.uniform(0, 6.28), q.uniform(.026, .044); z_ = .024 if abs(x_) < 1 else .03; ca, sa = math.cos(a_), math.sin(a_)
        mesh('ptl', [(x_ + ca * u * l_ - sa * v_ * l_, y_ + sa * u * l_ + ca * v_ * l_, z_ + h_ * l_) for u, v_, h_ in ((-1, 0, .5), (-.3, .55, .1), (.6, .5, .3), (1, 0, .7), (.6, -.5, .3), (-.3, -.55, .1))], [(0, 1, 2, 3, 4, 5)], ptm[i % 3])
    # ---- castle on its hill behind the square, warmer stone
    seen = set(); LIB['castle'] = load(S_['castle'])
    for _, m in LIB['castle']:
        for t in m.materials:
            if not t or t.name in seen: continue
            seen.add(t.name); bs = next((n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); l = bs.inputs['Base Color'].links if bs else None
            if l: mu = t.node_tree.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (.86, .62, .40, 1); s_ = l[0].from_socket; t.node_tree.links.new(s_, mu.inputs[6]); t.node_tree.links.new(mu.outputs[2], bs.inputs['Base Color'])
    place('castle', 19.5, CX, CY, hz(CX, CY - 10) - .5, CR); pn = [flat('pn%d' % i, c, .7) for i, c in enumerate(((.03, .34, .38), (.86, .52, .06), (.62, .03, .04)))]
    # ---- low square wall with flower boxes, visitors behind it
    wl = P('wal', 'stone_tiles_02', .8, (1.0, .80, .58), 1.0)
    for s in S1: box((s * 5.6, 6.3, .42), (5.6, .42, .84), wl); box((s * 5.6, 6.3, .88), (5.7, .56, .10), pav)
    for s in S1: box((s * 2.75, 6.3, .62), (.60, .60, 1.24), wl); box((s * 2.75, 6.3, 1.27), (.74, .74, .10), pav); ball((s * 2.75, 6.3, 1.52), .24, pav, seg=24)
    # ---- zoo rock with three plain penguins, water runs down into a blue pool
    rk = P('rok', 'rock_face_03', 1.6, (.94, .78, .62), 1.0); rr = random.Random(3)
    for x, y, r, h_ in ((-4.05, 7.9, .75, TOP - .02), (-3.3, 8.2, .85, TOP - .14), (-2.62, 7.8, .66, TOP - .02), (-2.0, 8.2, .7, 1.9), (-5.1, 8.6, 1.1, 2.3)):
        n, v = 22, []; hs = [0, .3 * h_, .62 * h_, .9 * h_, h_]; rs = [1.18, 1.10, 1.02, .97, .82]; of = [rr.uniform(-.10, .10) for _ in range(n)]
        for z, k_ in zip(hs, rs): v += [(x + r * (k_ + of[i] + rr.uniform(-.04, .04)) * math.cos(6.2832 * i / n), y + r * (k_ + of[i] + rr.uniform(-.04, .04)) * math.sin(6.2832 * i / n), z) for i in range(n)]
        v.append((x, y, h_ + .01)); mesh('rock', v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], rk)
    # ---- trees, hills, flowers
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(-6.4, 11.5, hz(-6.4, 11.5) - .1, 10, 1.7), (6.9, 12.2, hz(6.9, 12.2) - .1, 80, 1.75), (-9.6, 15.5, hz(-9.6, 15.5), 60, 1.9), (10.4, 17, hz(10, 17), 130, 1.9), (-3.0, 17.5, hz(-3, 17), 200, 1.0), (4.6, 17.5, hz(4.6, 17), 250, 1.05)] + [(q.uniform(-60, 60), q.uniform(62, 90), hz(0, 70) - .2, 50 * i, q.uniform(1.0, 1.7)) for i in range(30)])
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.17, .35, .03), (.36, .42, .06)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 460, .42, .42, .05, .17, s, gm[s])) for s in range(2)]; PL = [[], []]
    for y in np.arange(7.0, 26, .55):
        for x in np.arange(-.5 * (y + 6) - .5, .5 * (y + 6) + .5, .6):
            x_, y_ = x + q.uniform(-.25, .25), y + q.uniform(-.25, .25)
            if abs(x_) < 7.4 and y_ < 13.2 and abs(x_ - .2) < 2.6: continue
            PL[q.random() < .25].append((x_, y_, hz(x_, y_) - .05, q.uniform(0, 360), q.uniform(.9, 1.4)))
    for p, l in zip(pr, PL): dup(p, l)
    fc = [flat('flw%d' % i, c, .6) for i, c in enumerate(((.93, .90, .84), (.95, .62, .05), (.80, .05, .10), (.45, .10, .55)))]; tub = P('tub', 'wood_planks', .4, (.72, .42, .22), .8); lf = [Q.leafmat('lf%d' % i, c, .4, .45) for i, c in enumerate(((.10, .28, .03), (.17, .38, .04)))]
    def flowers(x, y, z, w, d, n, c):
        for _ in range(n): a, b, h_ = x + q.uniform(-w, w), y + q.uniform(-d, d), z + q.uniform(.06, .26); [ball((a + .030 * math.cos(t), b + .030 * math.sin(t), h_), .024, fc[c], (1, 1, .55), 7) for t in np.arange(0, 6.2, 1.257)]; ball((a, b, h_ + .010), .017, fc[1 if c != 1 else 0], seg=7)
        for _ in range(n * 3): a, b, h_ = x + q.uniform(-w, w), y + q.uniform(-d, d), z + q.uniform(-.02, .18); t = q.uniform(0, 6.28); ln = .075; mesh('lfq', [(a, b, h_), (a + ln * math.cos(t + .4), b + ln * math.sin(t + .4), h_ + .04), (a + 1.9 * ln * math.cos(t), b + 1.9 * ln * math.sin(t), h_ + .03), (a + ln * math.cos(t - .4), b + ln * math.sin(t - .4), h_ + .04)], [(0, 1, 2, 3)], lf[_ % 2])
    for i, x in enumerate((-4.6, -3.7, 4.0, 5.0)): box((x, 6.05, 1.02), (.74, .30, .20), tub); flowers(x, 6.05, 1.12, .32, .12, 12, (2, 1, 3, 2)[i])
    cx_, cy_ = .57, -2.50; cu = flat('cus', (.42, .006, .012), .7); n_ = 24; vs = []                                         # the medal cushion, now empty: only a pressed ring is left
    for sd in S1: vs += [(cx_ + .25 * a, cy_ + .19 * b, .10 + sd * .085 * ((1 - a ** 4) * (1 - b ** 4)) ** .5 - (.028 * math.exp(-((a * a + b * b) * 9)) if sd > 0 else 0)) for a in np.linspace(-1, 1, n_) for b in np.linspace(-1, 1, n_)]
    mesh('cus', vs, [tuple(o_ * n_ * n_ + k_ for k_ in (i * n_ + j, i * n_ + j + 1, i * n_ + n_ + j + 1, i * n_ + n_ + j)) for o_ in (0, 1) for i in range(n_ - 1) for j in range(n_ - 1)], cu, True); sweep('cug', [(cx_ + .255 * a, cy_ + .195 * b, .10) for a, b in [(-1, -1), (0, -1.0), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]], .011, crg, 10)
    for a in S1:
        for b in S1: ball((cx_ + .265 * a, cy_ + .205 * b, .095), .026, crg, seg=14); sweep('tas', [(cx_ + .27 * a, cy_ + .21 * b, .09), (cx_ + .30 * a, cy_ + .235 * b, .03)], lambda t: .010 + .018 * t, crg, 12)
    for s, x, y, c in ((1, 1.86, .85, 1),): o = lathe('pot', [(0, 0), (.20, 0), (.27, .30), (.31, .32), (.31, .39), (.26, .39), (.25, .34), (0, .34)], P('pt', 'planter_pot_clay', 1, (1, 1, 1), 1) if False else flat('ptc', (.55, .20, .08), .7), 32); o.location = (x, y, 0); flowers(x, y, .40, .22, .20, 16, c)
    # ---- people
    k = 'pg_soldier'; h = 1.86; D = h / 2.69; x, y = SOL; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 7; Pr['hip_dy'] = .03; Pr['arms'] = {1: [(.42, .36, .10), (.10, .52, .32)], -1: [(-.40, .10, .10), (-.62, -.16, .16)]}; Pr['legs'] = {s: [(s * .11, .47, .06), (s * .15, .97, 0)] for s in S1}; add(k, h, x, y, .02, 336, Pr, 'pg_stun')
    k = 'pg_boss'; h = 1.80; x, y = BOS; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 5; Pr['hip_dy'] = .03; Pr['arms'] = {1: [(.42, .30, .10), (.16, .30, .26)], -1: [(-.40, .34, .10), (-.30, .74, .16)]}; Pr['legs'] = {s: [(s * .13, .47, .06), (s * .17, .97, 0)] for s in S1}; add(k, h, x, y, .02, 20, Pr, 'pg_moved')
    XS = (-.66, .10); HS = (1.92, 1.78)
    for i, (x, h) in enumerate(zip(XS, HS)): Pr = dict(RR.idle(.1 * i)); Pr['legs'] = {s: [(s * .10, .48, .03), (s * .12, .98, 0)] for s in S1}; add('pg_g%d' % (1, 4, 7)[i], h, x, 2.25, .02, 14 if x < -.6 else 346 if x > .6 else 0, Pr, 'pg_puff')
    # ---- the fish, across his beak
    X_ = (tipb - mouth).normalized(); side = V((0, 0, 1)).cross(X_).normalized(); side = (side + V((0, 0, .10))).normalized(); up = (V((0, 0, 1)) - side * side.z).normalized(); X_ = up.cross(side); c = mouth.lerp(tipb, .80) - V((0, 0, .075)); M4 = Matrix(((side.x, X_.x, up.x, c.x), (side.y, X_.y, up.y, c.y), (side.z, X_.z, up.z, c.z), (0, 0, 0, 1))); fish(M4 @ Matrix.Translation((.02, 0, .03)))
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 60; ar.size = 5; ar.color = (1, .88, .70); o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.4); o.rotation_euler = (V((0, 1.2, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); shoot(sc, CAM, TGT, 29, -1.2, 4.1, 9.0)


CX, CY, CR = -1.0, 44, 200
if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

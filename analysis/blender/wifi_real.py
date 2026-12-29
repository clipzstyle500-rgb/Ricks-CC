#!/usr/bin/env python3
"""More real background for the Wi-Fi street (user 2026-12-29: "Why my look cartoon like background").
Leafy trees and plants (real leaf shapes, dark inside), painted photo sky, rough ground, worn house paint, lower stronger sun, fewer balloons and flags.
install(W, TW) before build(); finish(sc) after it."""
import bpy, math, random, os, numpy as np
from mathutils import Vector as V
SKY = os.environ.get('WSKY', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wifi_sky.png'))
R = random.Random(12)


def leafmat(name, col, var=.35, glow=.35):
    """Leaf: every leaf has its own shade (random per island), light shines through a little."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    g = N('ShaderNodeNewGeometry'); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*[c * (1 - var) for c in col], 1); e[1].color = (min(1, col[0] * (1 + var * 1.5)), min(1, col[1] * (1 + var * .7)), col[2], 1); L(g.outputs['Random Per Island'], r.inputs[0])
    d = N('ShaderNodeBsdfPrincipled'); d.inputs['Roughness'].default_value = .5; d.inputs['Specular IOR Level'].default_value = .25; t = N('ShaderNodeBsdfTranslucent'); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = glow; o = N('ShaderNodeOutputMaterial')
    L(r.outputs[0], d.inputs['Base Color']); L(r.outputs[0], t.inputs['Color']); L(d.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m


def leaf(v, f, p, d, up, l, w):
    """One folded, pointed leaf: 6 corners, 4 triangles."""
    d = d.normalized(); s = d.cross(up); s = s.normalized() if s.length > 1e-4 else V((1, 0, 0)); n = s.cross(d); k = len(v)
    v += [p, p + d * l * .42 + s * w * .5 + n * w * .16, p + d * l * .50, p + d * l * .42 - s * w * .5 + n * w * .16, p + d * l]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 1, k + 4, k + 2), (k + 2, k + 4, k + 3)]


def rdir(q): z = q.uniform(-1, 1); a = q.uniform(0, 6.283); r = math.sqrt(1 - z * z); return V((r * math.cos(a), r * math.sin(a), z))


def crown(mesh, heaps, n, l, mats, dark, seed):
    """Heaps of leaves; leaves sit near the surface and hang outward, sparse holes at the edge, dark core inside."""
    q = random.Random(seed); vs = [[] for _ in mats]; fs = [[] for _ in mats]
    for c, r in heaps:
        c = V(c); tw = [(rdir(q), q.uniform(.72, 1.12)) for _ in range(int(26 * r * r) + 9)]            # twigs: leaves come in bunches = lumpy outline with gaps
        for _ in range(int(n * r * r)):
            if q.random() < .8: t, k = q.choice(tw); d = (t + rdir(q) * .30).normalized(); p = c + d * r * k * q.uniform(.86, 1.04)
            else: d = rdir(q); p = c + d * r * q.uniform(.70, .95)
            if d.z < -.55 and q.random() < .6: continue
            o = (d + rdir(q) * .75 + V((0, 0, -.25))); i = min(len(mats) - 1, int((.5 - .5 * d.z) * len(mats) * .9 + q.uniform(-.35, .35))) if d.z < 1 else 0; i = max(0, i)
            leaf(vs[i], fs[i], p, o, d + rdir(q) * .5, l * q.uniform(.7, 1.25), l * q.uniform(.45, .62))
    for v, f, m in zip(vs, fs, mats):
        if v: mesh('lv', v, f, m)


def install(W, TW, A):
    mesh, sweep, ball, flat, BS, box = W.mesh, W.sweep, W.ball, W.flat, W.BS, W.box
    C = {}
    def mats():
        if not C: C['g'] = [leafmat('lf0', (.23, .42, .035)), leafmat('lf1', (.11, .29, .025)), leafmat('lf2', (.045, .15, .02))]; C['dk'] = flat('ldk', (.012, .045, .010), .95); C['s'] = [leafmat('ls0', (.16, .40, .04)), leafmat('ls1', (.07, .24, .025))]
        return C
    def bark(): return W.P('bark7', 'wood_planks', .7, (.42, .30, .20), 1.0)
    def tree_():
        """Broad leafy tree, about 5.2 m high at scale 1."""
        q = random.Random(7); b = bark(); M = mats(); H_ = []
        sweep('tk', [(0, 0, -.1), (.04, .02, .5), (-.05, 0, 1.2), (.05, .02, 1.9), (0, 0, 2.7)], lambda t: .27 - .13 * t + .12 * max(0, .14 - t) / .14, b, 14, 7, .10)
        for k in range(9):
            a = k * 2.4 + .3; z0 = 1.35 + .13 * k; rr = 1.25 + .35 * math.sin(k * 1.7); z1 = 2.75 + 1.75 * (k / 8) ** .8; e = V((rr * math.cos(a) * (1.1 - .55 * k / 8), rr * math.sin(a) * (1.1 - .55 * k / 8), z1)); s = V((0, 0, z0)); sweep('bh', [s, s.lerp(e, .45) + V((0, 0, .10)), s.lerp(e, .8) + V((0, 0, .02)), e], lambda t: .105 * (1 - .72 * t), b, 8)
            H_ += [(e, .82 + .16 * math.sin(k * 2.3))]
        H_ += [((0, 0, 4.35), .85), ((.45, -.55, 3.5), .8), ((-.6, -.45, 3.3), .75)]
        for c, r in H_: ball(c, r * .24, M['dk'], (1, 1, .85), 14)
        crown(mesh, H_ + [(c, r * .6) for c, r in H_], 620, .235, M['g'], None, 5)
    def berry_():
        """Strawberry plant: stalks with three round-pointed leaves, berries hanging at the edge, white flowers."""
        q = random.Random(4); M = mats(); st = flat('bst', (.12, .30, .05), .7); rd = flat('bry', (.62, .012, .016), .28); v = [[], []]; f = [[], []]
        for i in range(26):
            a = i * 2.4; r = .05 + .0085 * i; h = q.uniform(.11, .25) * (1.15 - r * 1.6); p = V((r * math.cos(a), r * math.sin(a), h)); o = V((math.cos(a), math.sin(a), q.uniform(-.25, .25)))
            for k in (-1, 0, 1): ca, sa = math.cos(k * 1.25), math.sin(k * 1.25); d = V((o.x * ca - o.y * sa, o.x * sa + o.y * ca, o.z + .08)); leaf(v[i % 2], f[i % 2], p, d, V((0, 0, 1)) + rdir(q) * .3, q.uniform(.085, .115), .085)
        for j in (0, 1): mesh('bl', v[j], f[j], M['s'][j])
        ball((0, 0, .05), .17, M['dk'], (1, 1, .5), 10)
        for i in range(7): a = i * .9 + .3; d = .20 + .05 * (i % 2); ball((d * math.cos(a), d * math.sin(a), .045 + .05 * (i % 3)), .034 + .008 * (i % 2), rd, (1, 1, 1.25), 12)
    def blades(name, n, x, y, h0, h1, seed, mat, lean=.45):
        q = random.Random(seed); v, f = [], []
        for _ in range(n):
            px, py, a, h = q.uniform(-x, x), q.uniform(-y, y), q.uniform(0, 6.283), q.uniform(h0, h1); w = q.uniform(.005, .010) * (1 + h * 2); c, s = math.cos(a), math.sin(a); l = h * q.uniform(.1, lean); k = len(v)
            v += [V((px - s * w, py + c * w, 0)), V((px + s * w, py - c * w, 0)), V((px + c * l * .35 + s * w * .75, py + s * l * .35 - c * w * .75, h * .6)), V((px + c * l * .35 - s * w * .75, py + s * l * .35 + c * w * .75, h * .6)), V((px + c * l, py + s * l, h))]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        mesh(name, v, f, mat)
    def tuft_(): blades('tf', 34, .09, .09, .07, .24, 2, leafmat('tfm', (.17, .40, .03)), .8)
    def petals(v, f, c, n_, r, k, w, q, back=.15):
        n_ = n_.normalized(); a = n_.cross(V((0, 0, 1))); a = a.normalized() if a.length > .05 else V((1, 0, 0)); b = n_.cross(a)
        for i in range(k): t = 6.283 * (i + q.uniform(-.2, .2)) / k; d = a * math.cos(t) + b * math.sin(t) - n_ * back * q.uniform(.2, 1.6); leaf(v, f, c, d, n_, r * q.uniform(.88, 1.1), w)
    def sunf_():
        q = random.Random(6); g = flat('sfg', (.10, .27, .03), .7); sweep('ss', [(0, 0, 0), (.02, 0, .5), (0, .01, .85), (0, -.04, .96)], lambda t: .017 - .006 * t, g, 8); M = mats(); v, f = [], []
        for i in range(7): a = i * 2.3; z = .16 + .10 * i; d = V((math.cos(a), math.sin(a), .25)); sweep('sq', [(0, 0, z), V((0, 0, z)) + d * .09], .005, g, 5); leaf(v, f, V((0, 0, z)) + d * .08, V((d.x, d.y, -.25)), V((0, 0, 1)), .24 - .012 * i, .17 - .008 * i)
        mesh('sl_', v, f, M['s'][0]); c = V((0, -.075, .985)); n_ = V((0, -1, .12)); v, f = [], []; petals(v, f, c, n_, .205, 17, .075, q, .10); petals(v, f, c + V((0, .006, 0)), n_, .225, 15, .08, q, .25); mesh('sp', v, f, leafmat('sfp', (.88, .46, .012), .28, .3)); ball(c, .092, BS.tex_mat('sfb', 'noise', (.045, .016, .006), (.20, .085, .02), scale=60, bump=1.0), (1, .32, 1), 20)
    def tub(cols, seed):
        q = random.Random(seed); o = W.lathe('tubp', [(0, .02), (.155, 0), (.205, .27), (.235, .275), (.235, .325), (.20, .325), (.19, .27), (0, .27)], W.P('clay7%d' % seed, 'beige_wall_001', .5, (.62, .30, .17), 1.0), 24); M = mats(); vs, fs = [[], []], [[], []]; ball((0, 0, .31), .15, M['dk'], (1, 1, .6), 12)
        for i in range(120): d = rdir(q); d.z = abs(d.z) * .8 + .1; leaf(vs[i % 2], fs[i % 2], V((d.x * .17, d.y * .17, .30 + d.z * .16)), d + rdir(q) * .5, V((0, 0, 1)) + rdir(q) * .4, q.uniform(.07, .11), .05)
        for j in (0, 1): mesh('tbl_', vs[j], fs[j], M['s'][j])
        for j, c_ in enumerate(cols):
            v, f = [], []; pc = [];
            for i in range(9): d = rdir(q); d.z = abs(d.z) + .25; d.y -= .25; d.normalize(); c = V((d.x * .20, d.y * .20, .31 + d.z * .19)); petals(v, f, c, d, .058, 6, .05, q, .05); petals(v, f, c + d * .006, d, .036, 5, .035, q, -.5); pc.append(c + d * .010)
            col = c_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]; mesh('fl_', v, f, leafmat('fp%d%d' % (seed, j), tuple(x * .85 for x in col), .25, .3)); [ball(c, .013, flat('flc', (.85, .50, .03), .6), seg=8) for c in pc]
    TW.tub = tub; W.sunf_ = sunf_
    W.tree_, W.berry_, W.tuft_ = tree_, berry_, tuft_; W.puff = lambda *a, **k: None

    _paint = W.paint
    def paint(name, col, size=1.5, bump=.9):
        """Old paint: calmer colour, dark rain marks, dirt near the ground, bare wood where it peels."""
        g = sum(col) / 3; col = tuple((g + (c - g) * .80) * .80 for c in col); m = _paint(name, col, size, bump); nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = bs.inputs['Base Color'].links[0].from_socket; geo = N('ShaderNodeNewGeometry')
        def noise(sc_, det, x=(1, 1, 1)): mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = x; t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc_; t.inputs['Detail'].default_value = det; L(geo.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
        def rng(s, a, b, c, d): r = N('ShaderNodeMapRange'); [setattr(r.inputs[i], 'default_value', x) for i, x in ((1, a), (2, b), (3, c), (4, d))]; L(s, r.inputs[0]); return r.outputs[0]
        def mix(kind, fac, a, b):
            x = N('ShaderNodeMixRGB'); x.blend_type = kind
            for i, s in ((0, fac), (1, a), (2, b)):
                if hasattr(s, 'links') : L(s, x.inputs[i])
                else: x.inputs[i].default_value = s
            return x.outputs[0]
        c = mix('MULTIPLY', rng(noise(2.2, 6, (1, 1, .16)), .42, .72, 0, .62), src, (.42, .38, .36, 1)); c = mix('MIX', rng(noise(3.4, 8, (1, 1, .55)), .635, .665, 0, .9), c, (.36, .27, .19, 1)); z = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], z.inputs[0]); c = mix('MULTIPLY', rng(z.outputs[2], .2, 1.5, .62, 0), c, (.40, .33, .24, 1)); L(c, bs.inputs['Base Color']); return m
    W.paint = paint

    _sun = W.sun
    W.sun = lambda el, az, e, col, ang=1.0: _sun(34, -48, 5.6, (1, .88, .68), .6)
    def sky(sc, stops, strength=1.0):
        wd = bpy.data.worlds.new('sky8'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes['Background']; e = N('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(SKY); L(e.outputs[0], bg.inputs[0]); lp = N('ShaderNodeLightPath'); mr = N('ShaderNodeMapRange'); mr.inputs[3].default_value = .78; mr.inputs[4].default_value = 1.0; L(lp.outputs['Is Camera Ray'], mr.inputs[0]); L(mr.outputs[0], bg.inputs[1]); wd.cycles.sampling_method = 'NONE'
    _street = W.street
    def street(sc):
        o_ = BS.sky; BS.sky = sky
        try: _street(sc)
        finally: BS.sky = o_
        ground()
    W.street = street; A.street = street

    def ground():
        N_ = lambda: None
        # grass patches (0.8 x 0.8 m of standing blades) in all the green near the road; they also cover the straight road edge
        gm = [leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.16, .36, .025), (.27, .42, .05)))]
        pr = [W.made(lambda s=s: blades('gp%d' % s, 520, .42, .42, .05, .19, s, gm[s % 2])) for s in range(3)]; q = random.Random(3); P_ = [[], [], []]
        def ok(x, y):
            s = x - W.bend(y)
            if x > 0 and 11.0 < y < 17.0 and x > 2.4: return False
            if x < 0 and 3.6 < y < 9.6 and x > -8: return False
            if 5.1 < x < 9.5 and 5.8 < y < 10.0: return False
            if -9.8 < x < -4.0 and 8.0 < y < 12.8: return False
            return abs(s) > 3.12
        for y in np.arange(-6, 30, .62):
            for sd in (-1, 1):
                for k in range(9 if y < 16 else 5):
                    x = W.bend(y) + sd * (3.22 + .62 * k) + q.uniform(-.24, .24); yy = y + q.uniform(-.25, .25)
                    if ok(x, yy) and q.random() < (.62 if k == 0 else .93): P_[q.randrange(3)].append((x, yy, -.03, q.uniform(0, 360), q.uniform(.75, 1.35)))
        for p, pl in zip(pr, P_): W.dup(p, pl)
        # stones and gravel on the sandy edge
        sm = [BS.tex_mat('st%d' % i, 'noise', a, b, scale=14, bump=.5) for i, (a, b) in enumerate((((.20, .15, .11), (.42, .34, .27)), ((.12, .11, .12), (.27, .25, .26)), ((.34, .22, .13), (.52, .38, .24))))]
        def stones(seed):
            q = random.Random(seed)
            for m in sm:
                v, f = [], []
                for _ in range(46):
                    r = q.choice((.012, .016, .02, .03, .045)) * q.uniform(.8, 1.25); c = V((q.uniform(-.40, .40) * q.uniform(.4, 1), q.uniform(-.5, .5), r * .25)); k = len(v); sx, sy, sz = q.uniform(.8, 1.3), q.uniform(.8, 1.3), q.uniform(.5, .8); n = 7
                    v += [c + V((0, 0, r * sz))] + [c + V((r * sx * math.cos(a) * w, r * sy * math.sin(a) * w, r * h * sz)) for h, w in ((.62, .72), (-.1, 1.05)) for a in (6.283 * j / n + q.uniform(-.2, .2) for j in range(n))]; f += [(k, k + 1 + j, k + 1 + (j + 1) % n) for j in range(n)] + [(k + 1 + j, k + 1 + n + j, k + 1 + n + (j + 1) % n, k + 1 + (j + 1) % n) for j in range(n)]
                o = mesh('stn', v, f, m, True)
        sp = [W.made(lambda s=s: stones(s)) for s in (1, 2)]; Q = [[], []]
        for y in np.arange(-6, 30, .55):
            for sd in (-1, 1):
                if not (sd > 0 and 11.2 < y < 16.6): Q[q.randrange(2)].append((W.bend(y) + sd * (2.82 + q.uniform(-.12, .14)), y, -.008, q.choice((0, 180)) + q.uniform(-14, 14), q.uniform(.62, .9)))
        for p, pl in zip(sp, Q): W.dup(p, pl)
        # two old big trees by the road: their leaf shadow falls over the street
        W.dup(W.made(tree_), [(-8.4, -10.5, 0, 40, 1.45), (10.2, 3.0, 0, 160, 1.35), (6.6, 19.6, 0, 250, 1.2), (-5.6, 24, 0, 300, 1.25)])
        # low bushes at the houses
        def bush(): H_ = [((0, 0, .30), .40), ((.40, .05, .24), .32), ((-.38, -.05, .26), .33), ((.1, -.22, .20), .28)]; [ball(c, r * .45, mats()['dk'], (1, 1, .9), 10) for c, r in H_]; crown(mesh, H_, 1900, .105, mats()['g'], None, 9)
        W.dup(W.made(bush), [(-5.2, 7.9, 0, 20, .9), (-8.6, 7.8, 0, 100, 1.1), (5.3, 5.6, 0, 60, .9), (9.2, 5.6, 0, 10, 1.2), (4.95, 11.9, 0, 200, .8), (-4.9, 4.2, 0, 140, .8)])

    # calmer sky: two balloons far away, no bunting
    _hot = TW.hotair; k = [0]
    def hot(*a):
        k[0] += 1; n = set(bpy.data.objects); r = _hot(-15, 150, 52, *a[3:]) if k[0] == 3 else _hot(*a)
        if k[0] not in (3,):
            for o in set(bpy.data.objects) - n: o.hide_render = True
        return r
    TW.hotair = hot; TW.flag = lambda *a, **k: None; TW.X.setdefault('flags', [])

    globals()['K'] = dict(mats=mats, blades=blades, petals=petals, bark=bark, tub=tub, sky=sky, tree_=tree_, sunf_=sunf_, berry_=berry_, paint=paint)          # for other scenes


def finish(sc):
    """After build(): new road, sand and meadow surface (same material names)."""
    def rebuild(name, fn):
        for m in bpy.data.materials:
            if m.name.split('.')[0] == name:
                nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); fn(nt, bs)
    def tools(nt):
        N, L = nt.nodes.new, nt.links.new; geo = N('ShaderNodeNewGeometry')
        def noise(s, d=6, x=(1, 1, 1), kind='ShaderNodeTexNoise'):
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = x; t = N(kind); t.inputs['Scale'].default_value = s; L(geo.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], t.inputs['Vector'])
            if kind == 'ShaderNodeTexNoise': t.inputs['Detail'].default_value = d
            return t
        def ramp(s, *st):
            r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = st[0][0], (*st[0][1], 1); e[1].position, e[1].color = st[1][0], (*st[1][1], 1)
            for p, c in st[2:]: x = e.new(p); x.color = (*c, 1)
            L(s, r.inputs[0]); return r.outputs[0]
        def mul(a, b, f=1.0): x = N('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = f; L(a, x.inputs[1]); L(b, x.inputs[2]); return x.outputs[0]
        def bump(bs, s, k, d=.02): b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = k; b.inputs['Distance'].default_value = d; L(s, b.inputs['Height']); L(b.outputs[0], bs.inputs['Normal'])
        return noise, ramp, mul, bump, L
    g3 = lambda v: (v, v, v)
    def road(nt, bs):
        noise, ramp, mul, bump, L = tools(nt); fine = noise(95, 3).outputs[0]; big = noise(.55, 5, (1, .35, 1)).outputs[0]; cr = noise(.55, 0, (1, 1, 1), 'ShaderNodeTexVoronoi'); cr.feature = 'DISTANCE_TO_EDGE'; cr.inputs['Randomness'].default_value = 1
        c = ramp(fine, (.30, (.060, .056, .068)), (.70, (.150, .138, .150))); c = mul(c, ramp(big, (.32, g3(.62)), (.68, g3(1.12)))); c = mul(c, ramp(cr.outputs[0], (.0, g3(.30)), (.010, g3(1.0))), .22); L(c, bs.inputs['Base Color']); bump(bs, fine, .55, .012); bs.inputs['Roughness'].default_value = .82
    def sand(nt, bs):
        noise, ramp, mul, bump, L = tools(nt); a = noise(26, 8).outputs[0]; b = noise(1.6, 5).outputs[0]
        c = ramp(a, (.28, (.13, .075, .035)), (.5, (.33, .21, .105)), (.74, (.50, .36, .20))); c = mul(c, ramp(b, (.3, (.50, .52, .42)), (.65, (1, 1, 1)))); L(c, bs.inputs['Base Color']); bump(bs, a, .9, .03)
    def meadow(nt, bs):
        noise, ramp, mul, bump, L = tools(nt); a = noise(7, 9).outputs[0]; b = noise(.16, 5).outputs[0]
        c = ramp(a, (.30, (.030, .115, .008)), (.52, (.085, .255, .018)), (.75, (.22, .40, .045))); c = mul(c, ramp(b, (.30, (.62, .72, .55)), (.52, (1, 1, 1)), (.75, (1.25, 1.02, .8)))); L(c, bs.inputs['Base Color']); bump(bs, a, .8, .06)
    def far(nt, bs):                                                                  # far town and fields: calmer, a little dirt, bluish air
        noise, ramp, mul, bump, L = tools(nt); i = bs.inputs['Base Color']; x = nt.nodes.new('ShaderNodeMixRGB'); x.inputs[0].default_value = .30; x.inputs[2].default_value = (.42, .46, .50, 1)
        if i.links: L(i.links[0].from_socket, x.inputs[1])
        else: c = i.default_value[:]; g = sum(c[:3]) / 3; x.inputs[1].default_value = (*[(g + (k - g) * .78) * .92 for k in c[:3]], 1)
        L(mul(x.outputs[0], ramp(noise(.55, 6, (1, 1, .4)).outputs[0], (.35, g3(.66)), (.62, g3(1.08)))), i)
    for n in ['tw%d' % i for i in range(6)] + ['tr0', 'tr1', 'tr2', 'chs', 'hill', 'mw', 'mr']: rebuild(n, far)
    def glass(nt, bs):                                                                # windows: dark glass with sky light, warm lamp glow low in the room
        noise, ramp, mul, bump, L = tools(nt); L(ramp(noise(1.3, 3, (1, 1, .7)).outputs[0], (.35, (.030, .045, .070)), (.62, (.10, .16, .22)), (.80, (.50, .33, .14))), bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .08; bs.inputs['Emission Strength'].default_value = 0
        bs.inputs['Specular IOR Level'].default_value = .9
    rebuild('winw', glass)
    rebuild('asp', road); rebuild('verge', sand); rebuild('grs', meadow)

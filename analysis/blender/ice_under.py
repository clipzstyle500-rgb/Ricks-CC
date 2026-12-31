#!/usr/bin/env python3
"""Ice road video (UK), shot 11 (take O): cut through the frozen sea. The happy driver on top with his tea, the big wave under the ice pushes the road up, the fat seal surfs on it.
python ice_under.py --take O --frames 0 [--scale] [--samples] [--new]   -> $GTFR/O0000.png
Models (Sketchfab, CC Attribution): car as in ice_hook.py; "Seal/Baikal" by fedalina; "Cup and Saucer" by stealth86; "Snowy Pine Tree" by keatura. Ice, water, wave, weed, fish: own."""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'O']
import ice_hook as IH
from ice_hook import *
import bmesh
AH.S_.update(seal='fb79ae1e6021481f819f34ebc2dcaecd', cup='c87d04d6099340f1851360a5ba22b3dd')
F0, F1 = 0, 60; YC = -2.35; TH = .30; ICX = -.15
ROWS = [(0, .12, -.42, 4.0, -1.4, -.30, .60, 0), (60, .30, -.42, 3.95, -1.4, .0, .60, 0)]; PT = path(cam_keys(ROWS, F0, F1))
hump = lambda x, y=0: .52 * math.exp(-abs((x - ICX) / 1.85) ** 3.0) * (1 - .9 * PQ.ss(4, 14, y))
def emis(n, col, st, alpha=1.):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st
    if alpha < 1: t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha; L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    else: L(e.outputs[0], o.inputs[0])
    return m
def deepmat():
    """water behind everything: bright turquoise under the ice, dark blue in the deep, soft moving light"""
    m = bpy.data.materials.new('deep'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -6.5; mr.inputs['From Max'].default_value = .2; L(s.outputs['Z'], mr.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .5; n.inputs['Detail'].default_value = 5; L(g.outputs['Position'], n.inputs['Vector']); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .30; a.inputs[2].default_value = -.15; L(n.outputs[0], a.inputs[0]); b = N('ShaderNodeMath'); L(mr.outputs[0], b.inputs[0]); L(a.outputs[0], b.inputs[1]); r = N('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position = 0; q[0].color = (.006, .075, .18, 1); q[1].position = 1; q[1].color = (.24, .80, .78, 1); x = q.new(.45); x.color = (.012, .20, .33, 1); x = q.new(.78); x.color = (.05, .46, .54, 1); L(b.outputs[0], r.inputs[0]); L(r.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0]); return m
def wavemat():
    """bands of light and dark blue that follow the edge of the wave ('wd' = x: distance to the edge, y: how solid), like a drawn wave"""
    m = bpy.data.materials.new('wave'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; a = N('ShaderNodeAttribute'); a.attribute_name = 'wd'; s = N('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], s.inputs[0]); g = N('ShaderNodeNewGeometry'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 3; L(g.outputs['Position'], n.inputs['Vector'])
    def mth(op, x, y, z=None):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    d = mth('MULTIPLY_ADD', n.outputs[0], .34, s.outputs['X']); w = mth('SINE', mth('MULTIPLY', d, 30.), 0); w = mth('MULTIPLY_ADD', w, .5, .5); w = mth('POWER', w, 3.); r = N('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position = .15; q[0].color = (.10, .62, .80, 1); q[1].position = 1.; q[1].color = (.004, .07, .30, 1); x = q.new(.42); x.color = (.015, .30, .62, 1); L(d, r.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.36, .84, .94, 1); L(mth('MULTIPLY', w, .42), k.inputs[0]); L(r.outputs[0], k.inputs[6]); b.inputs['Base Color'].default_value = (.01, .05, .08, 1); L(k.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9; b.inputs['Roughness'].default_value = .3; L(s.outputs['Y'], b.inputs['Alpha']); return m
# wave outline seen from the side (x, z): long back on the left, crest under the car, curl and foam on the right
WV = [(-2.75, -3.0), (-2.30, -2.2), (-1.75, -1.35), (-1.15, -.62), (-.45, -.10), (.25, .08), (.85, -.08), (1.28, -.46), (1.38, -.86), (1.20, -1.06), (1.02, -.88), (.72, -.74), (.36, -.92), (.14, -1.34), (.26, -1.82), (.72, -2.20), (1.45, -2.40), (2.7, -2.52)]
def smooth(P_, n=140): t = np.linspace(0, 1, len(P_)); s = CubicSpline(t, np.array(P_)); return s(np.linspace(0, 1, n))
def soft(D, ins):
    """rounds the sharp middle line, keeps the edge"""
    from scipy.ndimage import gaussian_filter as G_
    w = np.clip(D / .30, 0, 1); a, b = G_(D * ins, 15), G_(ins.astype(float), 15); return D * (1 - w) + w * a / np.maximum(b, 1e-3)
def wave(mat, foam):
    c = smooth(WV, 220); yf = YC + .12; ys = np.linspace(yf, 1.9, 12); vs, fs, n = [], [], len(c)
    for j, y in enumerate(ys): vs += [(float(x) - .03 * j, float(y), float(z) - .02 * j) for x, z in c]
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(11) for i in range(n - 1)]; o = mesh('wav', vs, fs, mat); at_ = o.data.attributes.new('wd', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', [q for j in range(12) for i in range(n) for q in (.10 + .05 * j, min(1, max(0, (float(c[i][1]) + 3.0) / .5)), 0)])
    from matplotlib.path import Path as MP
    poly = MP(np.vstack([c, [(2.7, -3.3), (-2.75, -3.3)]])); st = .022; X, Z_ = np.arange(-2.75, 2.7, st), np.arange(-3.3, .3, st); gx, gz = np.meshgrid(X, Z_, indexing='ij'); pt = np.stack([gx.ravel(), gz.ravel()], 1); ins = poly.contains_points(pt).reshape(gx.shape); D = np.sqrt(((pt[:, None] - c[None, ::2]) ** 2).sum(-1)).min(1); D = soft(D.reshape(gx.shape), ins).ravel(); al = np.clip((pt[:, 1] + 3.05) / .75, 0, 1); al = al * al * (3 - 2 * al)
    nz = len(Z_); fc = [(i * nz + k, (i + 1) * nz + k, (i + 1) * nz + k + 1, i * nz + k + 1) for i in range(len(X) - 1) for k in range(nz - 1) if ins[i, k] and ins[i + 1, k] and ins[i, k + 1] and ins[i + 1, k + 1]]; o = mesh('wvf', [(float(x), yf, float(z)) for x, z in pt], fc, mat); at_ = o.data.attributes.new('wd', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.stack([D, al, 0 * D], 1).astype(np.float32).ravel())
    rim = [(float(x), yf - .01, float(z)) for x, z in c[:176] if z > -2.5]; sweep('rim', rim, .030, foam, 8); sweep('rm2', [(float(x), yf - .012, float(z)) for x, z in c[172:]], .022, flat('rm2', (.16, .62, .82), .5, emit=.35), 8); rr = random.Random(4)
    for i in range(70, 160):                                                                 # foam on the crest and the curl
        x, z = c[i]; e = max(0, 1 - abs(i - 116) / 44)
        for _ in range(int(3 + 17 * e)): r = rr.uniform(.012, .034) * (.5 + 1.0 * e) * (1.9 if rr.random() < .12 else 1); ball((x + rr.gauss(0, .015 + .045 * e), yf + rr.uniform(-.08, .4), z + rr.gauss(0, .015 + .045 * e)), r, foam, seg=9)
    for _ in range(130): ball((1.45 + rr.gauss(.1, .22), yf + rr.uniform(-.1, .6), -.95 + rr.gauss(-.05, .32)), rr.uniform(.008, .028), foam, seg=8)
def seal():
    """fat grey seal: Baikal seal scan made rounder, head up, light belly with spots, big simple eyes"""
    HD = 1.42; ss_ = np.linspace(0, 3.2, 161); th_ = D2R(50) * np.array([PQ.ss(0, 1.0, q) * (1 - .92 * PQ.ss(1.35, 2.05, q)) for q in ss_]); cy_, cz_ = np.concatenate([[0], np.cumsum(np.cos(th_[1:]) * .02)]), np.concatenate([[0], np.cumsum(np.sin(th_[1:]) * .02)])
    def df(p):
        """rounder body, bigger head, neck bent up and the face level"""
        x, y, z = p.x * 1.28, p.y, p.z * 1.28; t = min(1, max(0, (-1.35 - y) / .5)); t = t * t * (3 - 2 * t); k = 1 + (HD - 1) * t; x = x * k; z = .10 + (z - .10) * k; q = .25 - y
        if q <= 0: tl = max(0, y - .9); return V((x, y, z + .10 * tl * tl))
        a = float(np.interp(q, ss_, th_)); h = z + .10; return V((x, .25 - float(np.interp(q, ss_, cy_)) + h * sin(a), -.10 + float(np.interp(q, ss_, cz_)) + h * cos(a)))
    mt = bpy.data.materials.new('sealm'); mt.use_nodes = True; nt = mt.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; a = N('ShaderNodeAttribute'); a.attribute_name = 'wp'; s = N('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], s.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5.5; n.inputs['Detail'].default_value = 2; L(a.outputs['Vector'], n.inputs['Vector']); ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; L(n.outputs[0], ad.inputs[0]); L(s.outputs['Z'], ad.inputs[2]); r = N('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position = .10; q[0].color = (.58, .62, .64, 1); q[1].position = .62; q[1].color = (.13, .18, .24, 1); x = q.new(.34); x.color = (.34, .41, .46, 1); L(ad.outputs[0], r.inputs[0])
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 4.6; L(a.outputs['Vector'], v.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .20; mr.inputs['From Max'].default_value = .30; mr.inputs['To Min'].default_value = .55; mr.inputs['To Max'].default_value = 0; L(v.outputs['Distance'], mr.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.06, .09, .13, 1); L(mr.outputs[0], k.inputs[0]); L(r.outputs[0], k.inputs[6]); L(k.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32
    P0 = []
    for nme, m in AH.load(AH.S_['seal']):
        if nme.startswith('Icosphere'): continue
        m.transform(Matrix.Translation((-.26, .64, .25))); o = AH.put(m); m.materials.clear(); m.materials.append(mt); at_ = m.attributes.new('wp', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', [c for v_ in m.vertices for c in v_.co]); P0 += [v_.co.copy() for v_ in m.vertices][::7]
        for v_ in m.vertices: v_.co = df(v_.co)
        m.update()
    wh, bk, sh, nk = flat('eyw', (.95, .95, .95), .25, emit=.12), flat('eyk', (.006, .006, .01), .3), flat('eys', (1, 1, 1), .3, emit=1.), flat('nos', (.012, .012, .018), .25); wk = flat('whk', (.85, .87, .88), .5)
    head = [p for p in P0 if p.y < -1.75]; print('seal head x %.2f z %.2f..%.2f y %.2f' % (max(p.x for p in head), min(p.z for p in head), max(p.z for p in head), min(p.y for p in head)))
    srf = lambda x, z: df(min((p for p in P0 if abs(p.x - x) < .05 and abs(p.z - z) < .05 and p.y < -1.2), key=lambda p: p.y))
    for sx in S1:
        e = srf(sx * .155, .22) + V((0, .05, .02)); f = V((sx * .22, -.95, .02)).normalized(); r = .175; ball(e, r, wh); ball(e + f * r * .50, r * .62, bk); ball(e + f * r * 1.06 + V((-.05, 0, .06)), r * .15, sh)
        m_ = srf(sx * .08, .02)
        for j in range(3): d = V((sx * .34, -.10, .07 - .09 * j)); sweep('wsk', [m_ + V((sx * .03, .02, -.02 * j)), m_ + d * .6 + V((0, 0, .01)), m_ + d], .006, wk, 5)
    ball(srf(0, .14) + V((0, -.01, .02)), .07, nk, (1.35, .8, .85), 20); sweep('smi', [srf(x, -.05 + 1.6 * x * x) + V((0, -.026, 0)) for x in np.linspace(-.18, .18, 13)], .020, nk, 6)
def fishes(n, rr):
    fm = [flat('fsh%d' % i, c, .35, metal=.2) for i, c in enumerate(((.90, .34, .06), (.62, .72, .78), (.92, .70, .10)))]
    for i in range(n):
        cx, cy, cz, s = rr.uniform(-2.6, 2.6), rr.uniform(-1.4, 3), rr.uniform(-4.3, -3.0), rr.uniform(.7, 1.2); m = fm[i % 3]; ball((cx, cy, cz), .12 * s, m, (1.7, .5, .85), 18); mesh('ftl', [(cx - .17 * s, cy, cz), (cx - .33 * s, cy, cz + .10 * s), (cx - .33 * s, cy, cz - .10 * s)], [(0, 1, 2)], m); ball((cx + .12 * s, cy - .045 * s, cz + .03 * s), .026 * s, flat('few', (1, 1, 1), .4, emit=.3), seg=10); ball((cx + .128 * s, cy - .062 * s, cz + .03 * s), .013 * s, flat('fek', (0, 0, 0), .4), seg=8)
def rock(x, y, z, r, m):
    import mathutils.noise as MN
    o = ball((0, 0, 0), r, m, (1, 1, 1), 40)
    for v in o.data.vertices: p = v.co / max(1e-6, v.co.length); q = p + V((x * 3, y * 3, 0)); k = 1 + .55 * MN.noise(q * 1.3) + .22 * MN.noise(q * 3.1) + .08 * MN.noise(q * 7); v.co = V((p.x * 1.25, p.y, p.z * .85)) * k * v.co.length
    o.location = (x, y, z)
def bigfish(x, y, z, s, m):
    """one fish close to us that cannot believe it"""
    wh, bk = flat('bfw', (.95, .95, .95), .3, emit=.15), flat('bfk', (.006, .006, .01), .3); fn = flat('bff', (.95, .55, .08), .5, emit=.05); ball((x, y, z), .26 * s, m, (1.45, .62, 1), 30); mesh('bft', [(x - .32 * s, y, z), (x - .66 * s, y, z + .24 * s), (x - .56 * s, y, z), (x - .66 * s, y, z - .24 * s)], [(0, 1, 2), (0, 2, 3)], fn); mesh('bfd', [(x - .20 * s, y, z + .22 * s), (x - .16 * s, y, z + .40 * s), (x + .08 * s, y, z + .36 * s), (x + .16 * s, y, z + .22 * s)], [(0, 1, 2, 3)], fn); mesh('bfp', [(x - .02 * s, y - .17 * s, z - .04 * s), (x - .20 * s, y - .24 * s, z + .03 * s), (x - .18 * s, y - .24 * s, z - .14 * s)], [(0, 1, 2)], fn)
    e = V((x + .15 * s, y - .13 * s, z + .09 * s)); f = V((.25, -.85, .45)).normalized(); ball(e, .095 * s, wh, seg=24); ball(e + f * .050 * s, .058 * s, bk, seg=20); ball(e + f * .1 * s + V((-.02 * s, 0, .03 * s)), .014 * s, wh, seg=8); ball((x + .245 * s, y - .105 * s, z - .095 * s), .042 * s, bk, (.9, .6, 1.15), 20)
def build_o():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(11); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; skyworld(sc)
    ice, sd, snow = icemat('ice'), icemat('icesd', True), BS.tex_mat('snw', 'noise', (.70, .74, .86), (.92, .92, .96), scale=5, bump=.3)
    wp(Z.grid('icb', -14, 14, YC, 44, 260, 60, hump, ice)); [wp(Z.grid('icb', *q, 0 + 44 * 0 + YC, 120, 10, 40, lambda x, y: 0., ice)) for q in ((-90, -14), (14, 90))]; wp(Z.grid('icb', -14, 14, 44, 120, 10, 10, lambda x, y: 0., ice)); Z.grid('icu', -14, 14, YC, 40, 260, 30, lambda x, y: hump(x, y) - TH, sd)
    # cut face of the ice: light blue, layers, bubbles, cracks where it bends
    xs = np.linspace(-14, 14, 900); wob = lambda x: .03 * sin(x * 7) + .02 * sin(x * 17 + 1); cf = BS.tex_mat('cut', 'noise', (.14, .48, .60), (.48, .76, .82), scale=7, bump=.5); mesh('cutf', [c for x in xs for c in ((x, YC, hump(x)), (x, YC - .02, hump(x) - TH + wob(x)))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(899)], cf); wl = flat('wln', (.80, .88, .92), .5); sweep('top', [(float(x), YC - .015, hump(x) + .012) for x in np.linspace(-6, 6, 160)], .024, wl, 6)
    dkc = flat('crk', (.004, .05, .09), .4)
    for x0, l in ((-.95, 1), (-.45, .8), (.05, 1.0), (.55, .85), (.98, .6)):
        r2 = random.Random(int(x0 * 100)); pt = [(x0 + r2.uniform(-.05, .05) * (i > 0) + (x0 - ICX) * .12 * i / 6, YC - .03, hump(x0) + .01 - TH * l * i / 6) for i in range(7)]; mesh('ck', [c for i, (a, y, z) in enumerate(pt) for c in ((a - .026 * (1 - i / 6.5), y, z), (a + .026 * (1 - i / 6.5), y, z))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], dkc)
    for _ in range(160): x = rr.uniform(-3.2, 3.2); ball((x, YC - .012, hump(x) - rr.uniform(.05, TH - .04)), rr.uniform(.006, .020), wl, (1, .4, 1), 8)
    for s in (0,): Z.grid('bnk', -14, 14, 1.9, 3.3, 300, 14, lambda x, y: hump(x, y) + max(-.02, .34 * math.sin(pi * (y - 1.9) / 1.4) * (.75 + .3 * sin(x * 1.3) + .22 * sin(x * 3.1 + 2 * y) + .1 * sin(x * 7))), snow)
    pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.12)
    for x in (-5.6, -2.05, 1.75, 5.4): z = hump(x, 2.4); box((x, 2.4, z + .95), (.055, .055, 1.9), pw); mesh('flg', [(x + .03, 2.39, z + 1.88), (x + .62, 2.34, z + 1.80), (x + .60, 2.43, z + 1.42), (x + .03, 2.39, z + 1.48)], [(0, 1, 2, 3)], of)
    IH.coast(rr, snow)
    # ---- under water
    Z.grid('dp', -30, 30, 0, 1, 2, 2, lambda x, y: 0., deepmat()); o = bpy.data.objects[-1] if False else [q for q in bpy.data.objects if q.name.startswith('dp')][-1]; o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 0, 9), (0, -14, 0, .0), (0, 0, 0, 1)))) ; o.visible_shadow = False
    sand = BS.tex_mat('snd', 'noise', (.02, .13, .19), (.09, .30, .33), scale=2.5, bump=.5); Z.grid('snd', -16, 16, -7, 9.2, 120, 70, lambda x, y: -5.0 + .16 * sin(x * 1.1 + y * .5) + .10 * sin(x * 2.7 - y) - .05 * max(0, y), sand)
    rk = BS.tex_mat('rck', 'noise', (.03, .12, .19), (.13, .31, .38), scale=3, bump=.8)
    for x, y, r in ((-2.1, -1.2, .52), (-1.5, .4, .40), (2.2, .1, .62), (1.7, -1.6, .30), (.3, 1.6, .45), (-3.2, 1.8, .9), (3.4, 2.4, 1.0)): rock(x, y, -4.8 + r * .3, r, rk)
    kg = [flat('klp%d' % i, c, .5) for i, c in enumerate(((.05, .30, .12), (.12, .42, .10), (.30, .30, .05), (.42, .06, .16)))]
    for i in range(84):
        x, y, h = rr.choice(S1) * rr.uniform(.9, 3.6), rr.uniform(-1.5, 3.5), rr.uniform(.8, 1.75); ph = rr.uniform(0, 6); m = kg[i % 4]
        if -1.75 < x < -.75 and y < 3.6: continue                                          # no weed that seems to grow out of the fish
        pt = [(x + .10 * sin(ph + j * .9) * j / 4, y, -4.9 + h * j / 9) for j in range(10)]; w = .055
        mesh('klp', [c for j, (a, b_, z) in enumerate(pt) for c in ((a - w * (1.15 - j / 9), b_, z), (a + w * (1.15 - j / 9), b_ + .02, z))], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(9)], m)
    foam = flat('foam', (.74, .86, .92), .5, emit=.05); wave(wavemat(), foam); fishes(13, rr); bigfish(-.98, -2.6, -2.72, .82, flat('bfm', (.95, .27, .03), .4, emit=.06)); sh = emis('shf', (.55, 1., .95), .55, .10)
    for x, w, d in ((-2.6, .35, .5), (-1.5, .22, .4), (1.9, .40, .6), (2.7, .25, .5)): mesh('shf', [(x - w / 2, 3, -.3), (x + w / 2, 3, -.3), (x + w * 1.4 + d, 3, -4.4), (x - w * .9 + d, 3, -4.4)], [(0, 1, 2, 3)], sh)
    bb = bpy.data.materials.new('bub'); bb.use_nodes = True; b = bb.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.75, .95, 1, 1); b.inputs['Alpha'].default_value = .45; b.inputs['Roughness'].default_value = .05; b.inputs['Emission Color'].default_value = (.6, .95, 1, 1); b.inputs['Emission Strength'].default_value = .2; [ball((rr.uniform(-2.4, 2.4), rr.uniform(-1.8, 1), rr.uniform(-4.2, -2.4)), rr.uniform(.012, .05), bb, seg=12) for _ in range(70)]
    # ---- actors
    IH.car(); G['cup'] = grp('cup', made(lambda: [AH.put(m) for n, m in AH.load(AH.S_['cup'])])); ball((0, 0, .098), .058, flat('tea', (.42, .15, .03), .15), (1, 1, .06), 24).parent = G['cup']; G['seal'] = grp('seal', made(seal))
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.4; s.angle = .03; s.color = (1, .62, .34); o = bpy.data.objects.new('sun', s); o.visible_glossy = False; bpy.context.collection.objects.link(o); o.rotation_euler = V((.42, -1, -.40)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.data.lights.new('key', 'SUN'); s.energy = 2.2; s.angle = .4; s.color = (1, .90, .82); o = bpy.data.objects.new('key', s); bpy.context.collection.objects.link(o); o.rotation_euler = V((.45, 1, -.55)).to_track_quat('-Z', 'Y').to_euler()
    for n, e, sz, c, l, t in (('fill', 90, 5, (1, .86, .72), (-1.5, -8, 4.4), (0, 0, .8)), ('aq', 190, 4, (.55, .95, 1), (1.5, -7.5, -1.2), (.3, 0, -2.4))): ar = bpy.data.lights.new(n, 'AREA'); ar.energy = e; ar.size = sz; ar.color = c; o = bpy.data.objects.new(n, ar); bpy.context.collection.objects.link(o); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler(); G[n] = o
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 11
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc
ex('u_happy', 'shocked', mouth='smile', brow=.07, tilt=-.3, pupil=(.75, .25))
RZ = 30                                                                                    # the car's nose points to the right and to us
def carW(f): return Matrix.Translation((ICX + .05, -.62, hump(ICX) - .035 + .008 * sin(f * 1.3))) @ Matrix.Rotation(D2R(RZ), 4, 'Z') @ Matrix.Translation((0, -.05, 0))
def apply_o(sc, f):
    cam = set_cam(PT, f); M4 = carW(f); G['car'].matrix_world = M4 @ Matrix.Translation((0, -1.25, 0)); b = sin(f * .3); P_ = M4 @ V((-.36, .16, .30)); Pr = base(KD, .04 + .01 * b, lean_side=-2 + b); Pr['arms'] = {-1: rch(KD, Pr, 18, -1, -.30, .95, .12, .10), 1: rch(KD, Pr, 18, 1, .80, 1.78, .10, .08)}; Pr['hat_up'] = 0; Pr['hat_tilt'] = 0
    people([(KD, P_, 18, Pr, 'u_happy', 0.)], cam); h = off_card(P_, HT[KD] / 2.69, cam, .87, 1.78, .13); g = G['cup']; g.location = h + V((.03, 0, -.02)); g.scale = (1.9,) * 3; g.rotation_euler = (0, 0, D2R(180))
    s = G['seal']; s.location = (.30, -2.50, -2.02 + .03 * b); s.scale = (.60,) * 3; s.rotation_euler = (D2R(-15), D2R(5), D2R(13))
if __name__ == '__main__': run('O', 'io_set', build_o, apply_o, PT, F0, F1)

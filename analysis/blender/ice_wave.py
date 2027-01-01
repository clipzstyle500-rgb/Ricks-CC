#!/usr/bin/env python3
"""Ice road video (UK), take O = shots 11-14, 27.15-37.95 s, frames 815-1139 (8 frames to melt out of N, 8 after for P). Cut through the frozen sea, seen from the side; the ice runs past, the camera travels with car and wave.
"Because under the ice, your car is pushing a wave. Crawl along, and the wave stays tiny. Drive fast, and you leave it behind. But at twenty, the wave keeps up with you. It gets bigger and bigger, right under your wheels, until the road snaps."
down through the ice: seal rides the wave under the car > crawl: a granny overtakes him > fast: wave and seal stay behind > twenty: the wave comes back, seal and driver look at each other > the ice bends to a hill > SNAP
python ice_wave.py --take O --frames 850,900 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/O0850.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'O']
import ice_under as IU
from ice_under import *
import ice_slow as IS
F0, F1 = 807, 1148; SNP = 1113; NF = 1200
ROWS = [(807, .28, .55, 3.35, -1.0, .05, 2.05, 0), (820, .28, .25, 3.55, -1.1, .05, 1.70, 0), (838, .20, -.35, 4.05, -1.3, .0, .80, .1), (856, .10, -.55, 4.15, -1.4, -.15, .45, 0), (872, .22, -.72, 3.85, -1.4, .0, .30, -.1), (893, .15, .0, 3.60, -1.4, .15, .80, .1), (922, .22, .26, 3.15, -1.4, .20, 1.00, 0), (940, .05, .10, 4.10, -1.4, .0, .80, -.1), (962, -.22, .22, 4.95, -1.4, -.25, .60, 0), (984, -.10, .04, 4.60, -1.4, -.1, .50, .1), (1006, .05, -.16, 3.95, -1.4, .1, .45, 0), (1026, .18, -.16, 3.35, -1.4, .15, .50, -.1), (1050, .10, -.30, 4.50, -1.4, .0, .55, .1), (1076, .26, .02, 3.40, -1.4, -.10, .60, 0), (1094, .18, -.05, 4.10, -1.4, -.08, .60, .05), (1110, .24, .16, 3.55, -1.4, -.05, .60, -.1), (1126, .0, .48, 5.05, -1.4, .0, .70, .1), (1148, .0, .62, 5.60, -1.4, .05, .80, 0)]
PT = path(cam_keys(ROWS, F0, F1))
ip = lambda k: (lambda f: float(PchipInterpolator([a for a, _ in k], [b for _, b in k])(f)))
KV = ip([(780, .110), (884, .110), (893, .030), (934, .030), (944, .34), (972, .34), (986, .13), (1113, .13), (1122, .03), (1200, .02)])      # ice running past, metres a frame
KK = ip([(780, .80), (830, .86), (862, 1.0), (882, 1.0), (897, .22), (934, .22), (946, .46), (976, .46), (1004, .70), (1036, .72), (1046, .88), (1054, .88), (1064, 1.05), (1074, 1.05), (1106, 1.28), (1112, 1.30), (1119, 1.5), (1134, 1.0), (1200, .9)])                                # size of the wave
KD_ = ip([(780, 0), (938, 0), (948, -1.1), (970, -5.2), (978, -5.4), (1003, -.35), (1010, 0), (1200, 0)])                                # the wave falls behind and comes back
KA = ip([(780, .36), (830, .40), (862, .50), (882, .50), (897, .03), (934, .03), (946, .24), (976, .24), (1004, .26), (1036, .28), (1046, .42), (1054, .42), (1064, .58), (1074, .58), (1106, .88), (1112, .92), (1116, 0), (1200, 0)])          # height of the hill in the ice
_S = np.cumsum([KV(f) for f in range(NF)]); _S -= _S[815]
def SC(f): return float(np.interp(f, range(NF), _S))
def hshape(x, y=0., w=1.85): return np.exp(-np.abs(x / w) ** 3.0) * (1 - .9 * np.clip((np.asarray(y) - 4) / 10, 0, 1) ** 2)
def hz_(f, x, y=0.): return KA(f) * hshape(np.asarray(x, float) - ICX - KD_(f), y)
def basez(f): k = min(KK(f), 1.34); return max(KA(f), .05 if f < SNP else .6) - TH - .19 - 2.08 * k if f < SNP else -2.34
def wkx(k): return .50 + .50 * min(1., k)
def waveM(f): k = KK(f); return Matrix.Translation((ICX + KD_(f), 0, basez(f))) @ Matrix.Diagonal((wkx(k), 1, k, 1)) @ Matrix.Translation((-ICX, 0, -TZ))
def wrap(x, a, b): return (np.asarray(x) - a) % (b - a) + a


# ---------------------------------------------------------------- set
def scroll(m):
    """texture runs with the ice: everything that reads the position in the world gets an offset we can move"""
    nt = m.node_tree
    for g in [n for n in nt.nodes if n.type == 'NEW_GEOMETRY']:
        L_ = [(l.to_socket) for l in g.outputs['Position'].links]
        if not L_: continue
        a = nt.nodes.new('ShaderNodeVectorMath'); a.name = 'SCR'; nt.links.new(g.outputs['Position'], a.inputs[0]); [nt.links.new(a.outputs[0], s) for s in L_]
    G.setdefault('scr', []).append(m.name); return m
def co(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def setco(o, a): o.data.vertices.foreach_set('co', np.asarray(a, float).ravel()); o.data.update()
def build_w():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(11); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; skyworld(sc)
    ice, sd, snow = icemat('ice'), icemat('icesd', True), BS.tex_mat('snw', 'noise', (.70, .74, .86), (.92, .92, .96), scale=5, bump=.3); z0 = lambda x, y: 0.; RX = 3.6; G['mid'] = []; G['out'] = []
    for a, b, n in ((-14, -RX, 90), (-RX, RX, 130), (RX, 14, 90)):
        o = wp(Z.grid('icb', a, b, YC, 3.3, n, 24, z0, ice)); u = Z.grid('icu', a, b, YC, 3.3, n, 12, lambda x, y: -TH, sd); G['mid' if a == -RX else 'out'] += [o, u]
    G['far'] = [wp(Z.grid('icb', -14, 14, 3.3, 44, 200, 40, z0, ice))] + [wp(Z.grid('icb', *q, YC, 120, 10, 40, z0, ice)) for q in ((-90, -14), (14, 90))] + [wp(Z.grid('icb', -14, 14, 44, 120, 10, 10, z0, ice))]
    r_ = np.random.default_rng(5).normal(size=4001); wn_ = np.convolve(r_, np.hanning(26) / 5, 'same'); G['wn'] = wn_; cf = scroll(icewall()); wl = flat('wln', (.80, .88, .92), .5)
    for a, b in ((-14, -RX), (-RX, RX), (RX, 14)):
        n = int((b - a) * 36); xs = np.linspace(a, b, n); c = mesh('cutf', [p for x in xs for p in ((x, YC, 0), (x, YC - .02, -TH))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], cf); t = sweep('top', [(float(x), YC - .015, .012) for x in np.linspace(a, b, int((b - a) * 14))], .024, wl, 6); G['mid' if a == -RX else 'out'] += [c, t]
    G['bub'] = WR_.cloud('bub', np.array([(rr.uniform(-7, 7), YC - .012, -rr.uniform(.05, TH - .04)) for _ in range(700)]), np.array([rr.uniform(.003, .009) for _ in range(700)]), wl)
    dkc = flat('crk', (.004, .05, .09), .4); G['ck'] = []
    for j in range(22):
        r2 = random.Random(j * 7); pt = [(r2.uniform(-.05, .05) * (i > 0), -TH * (.6 + .4 * r2.random()) * i / 6) for i in range(7)]; G['ck'].append((mesh('ck', [(0, YC - .03, 0)] * 14, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], dkc), pt, -6 + j * .55 + r2.uniform(-.1, .1)))
    G['bnk'] = Z.grid('bnk', -14, 14, 1.9, 3.3, 300, 14, z0, snow)
    pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.12); G['fl'] = []
    for i in range(6):
        def q(): box((0, 2.4, .95), (.055, .055, 1.9), pw); mesh('flg', [(.03, 2.39, 1.88), (.62, 2.34, 1.80), (.60, 2.43, 1.42), (.03, 2.39, 1.48)], [(0, 1, 2, 3)], of)
        G['fl'].append(grp('fl%d' % i, made(q)))
    G['cst'] = made(lambda: IH.coast(rr, snow))
    # ---- under water
    o = Z.grid('dp', -30, 30, 0, 1, 2, 2, z0, deepmat()); o = [q for q in bpy.data.objects if q.name.startswith('dp')][-1]; o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 0, 9), (0, -14, 0, .0), (0, 0, 0, 1)))); o.visible_shadow = False
    G['dp2'] = mesh('dp2', [(float(x), 6.5, z) for x in np.linspace(-5, 5, 120) for z in (-3, 0)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(119)], bpy.data.materials[o.data.materials[0].name]); G['dp2'].visible_shadow = False
    sand = P('snd', 'coast_sand_rocks_02', 1.6, (1.0, 1.25, 1.15), 1.0); G['snd'] = Z.grid('snd', -9, 9, YC, 8, 180, 90, z0, sand); rk = P('rck', 'seaside_rock', 1.1, (1.25, 1.35, 1.25), 1.0); caust(sand, .055); caust(rk, .05); scroll(sand); scroll(rk); G['rk'] = []
    for i, (x, y, r) in enumerate(((-1.35, -1.75, .40), (-1.9, -.9, .70), (.05, -.9, .42), (1.25, -1.8, .34), (1.75, -.9, .62), (.7, .3, .6), (-.35, -1.95, .20), (.62, -2.0, .17), (-.75, -2.05, .11), (3.1, -1.1, .60), (4.2, -1.8, .36), (5.0, -.7, .66), (3.7, .2, .5), (2.6, -1.9, .22), (5.7, -1.85, .28), (6.4, -.9, .55), (-3.0, -1.0, .6), (-3.9, -1.8, .3))): b_ = made(lambda: rock(x, y, -4.32 + r * .25, r, rk)); G['rk'].append((b_[0], x, tuple(b_[0].location)))
    hs = made(lambda: herring(rr)); gr = {}
    for o in hs: gr.setdefault(tuple(round(v, 3) for v in o.matrix_world.translation), []).append(o)
    G['fs'] = []; cn = lambda os_: sum((o.matrix_world @ (sum((V(b) for b in o.bound_box), V()) / 8) for o in os_), V()) / len(os_); i = 0
    for os_ in gr.values():
        c = cn(os_)
        for dx, dz in ((0, 0), (4.6, -.22)):
            e = []
            for o in os_: n = o if dx == 0 else o.copy(); (bpy.context.collection.objects.link(n) if dx else None); e.append((n, [tuple(w) for w in Matrix.Translation(-c) @ o.matrix_world]))
            G['fs'].append((e, (c.x + dx, c.y + .05 * (dx > 0), c.z + dz), i * 1.7)); i += 1
    M_ = Matrix.Translation((.10, .30, TZ)) @ Matrix.Rotation(D2R(-40), 4, 'Z'); ob = WR_.wave_real(H=2.08, L_=11, curl=(-.7, 2.5), peak=.2, M=M_, cut=YC, drops=9000); wo = ob[0]
    tp = lambda x: np.clip((x + 4.6) / 2.2, 0, 1) ** 2 * (3 - 2 * np.clip((x + 4.6) / 2.2, 0, 1)) * (1 - np.clip((x - 2.3) / 2.2, 0, 1) ** 2 * (3 - 2 * np.clip((x - 2.3) / 2.2, 0, 1)))                       # the wave ends softly on both sides
    a = co(wo); a[:, 2] = TZ + (a[:, 2] - TZ) * tp(a[:, 0]); setco(wo, a); near = a[np.abs(a[:, 1] - YC) < .035]; G['xs'] = xs = np.linspace(-5, 5, 400); z_ = np.array([near[np.abs(near[:, 0] - x) < .05][:, 2].max() if (np.abs(near[:, 0] - x) < .05).any() else TZ for x in xs]); G['zs'] = np.convolve(np.pad(z_, 3, 'edge'), np.ones(7) / 7, 'valid'); G['wave'] = wo
    m = wo.data.materials[0]; nt = m.node_tree
    for g in [n for n in nt.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'wuv']:
        ts = [l.to_socket for l in g.outputs['Vector'].links]; v = nt.nodes.new('ShaderNodeVectorMath'); v.name = 'FLOW'; nt.links.new(g.outputs['Vector'], v.inputs[0]); [nt.links.new(v.outputs[0], s) for s in ts]
    fl_ = Z.grid('fwt', -14, 14, YC, 8.9, 220, 90, lambda x, y: .03 * sin(x * 2.1 + y) + .02 * sin(x * 4.7 - y * 2.2) + .012 * sin(x * 9 + y * 5), m); n = len(fl_.data.vertices)
    for nm, val in (('wq', lambda c: (.34, .04, 0)), ('wuv', lambda c: (c.y, c.x, 0))): at = fl_.data.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [q for v in fl_.data.vertices for q in val(v.co)])
    G['fwt'] = fl_; GX = G['gx'] = np.linspace(-8, 8, 480); o = mesh('glw', [(float(x), YC, 0) for x in GX for _ in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(479)], under()); o.visible_shadow = False; G['glw'] = o; G['men'] = mesh('men', [(0, 0, 0)] * 960, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(479)], flat('men', (.45, .80, .80), .15, emit=.12))
    for n in [q for q in bpy.data.materials['glw'].node_tree.nodes if q.type == 'MAP_RANGE']: n.name = 'DEP'
    # ---- actors
    IH.car(); G['cup'] = grp('cup', made(lambda: [AH.put(m) for n, m in AH.load(AH.S_['cup'])])); ball((0, 0, .098), .058, flat('tea', (.42, .15, .03), .15), (1, 1, .06), 24).parent = G['cup']; G['seal'] = grp('seal', made(seal)); G['ring'] = grp('ring', made(IS.ring)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    def zf(x, y): h_ = wo.ray_cast(V((x, y, TZ + .9)), V((0, 0, -1)), depsgraph=dg); return h_[1].z if h_[0] else TZ
    sx, sy, ss = SEAL; zl, zr = zf(sx - .75, sy + .05), zf(sx + .75, sy - .05); G['seal']['z'] = (zl + zr) / 2; G['seal']['a'] = math.atan2(zr - zl, 1.5); WR_.body_foam(wo, sx - .02, sy, .90 * ss, .27 * ss, -.08); spl = WR_.splash(sx + .5 * ss, sy - .02, zf, .42 * ss, .26 * ss, -.10, 900, bpy.data.materials['spray'])
    G['clo'] = []
    for o, up, sd_ in ((ob[1], .55, 3), (spl, .9, 4)):
        a = co(o).reshape(-1, 42, 3); c = a.mean(1); c[:, 2] = TZ + (c[:, 2] - TZ) * (tp(c[:, 0]) if o is ob[1] else 1); r = np.random.default_rng(sd_); G['clo'].append((o, a - a.mean(1)[:, None], c, r.random(len(c)), r.normal(size=(len(c), 3)) * (.35, .25, .25) + (0, 0, up)))
    wd = BS.tex_mat('stk', 'noise', (.26, .13, .05), (.42, .22, .09), scale=12, bump=.3); G['stk'] = grp('stk', made(lambda: (sweep('stk', [(0, 0, -.72), (0, 0, .18)], .020, wd, 12), sweep('stk', [(0, 0, .18), (.02, 0, .25), (.08, 0, .28), (.14, 0, .25), (.155, 0, .19)], .020, wd, 12))))
    # ---- the snap: plates, drops
    G['pc'] = []; Pt = [(-RX - 1 + i * .95 + rr.uniform(-.3, .3) + (j % 2) * .45, YC - 1 + j * .85 + rr.uniform(-.25, .25)) for j in range(9) for i in range(10)]; vo = Voronoi(np.array(Pt))
    for r_ in vo.point_region:
        rg = vo.regions[r_]
        if -1 in rg or not rg: continue
        pl = [tuple(vo.vertices[j]) for j in rg]; pl = IH.clip(IH.clip(IH.clip(IH.clip(pl, 0, RX, True), 0, -RX, False), 1, 3.3, True), 1, YC, False)
        if len(pl) < 3: continue
        A = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pl, pl[1:] + pl[:1])); pl = pl if A > 0 else pl[::-1]
        if abs(A) < .05: continue
        q = []
        for p, w in zip(pl, pl[1:] + pl[:1]): n_ = max(2, int(math.dist(p, w) / .16)); q += [(p[0] + (w[0] - p[0]) * i / n_ + rr.uniform(-.025, .025), p[1] + (w[1] - p[1]) * i / n_ + rr.uniform(-.025, .025)) for i in range(n_)]
        c = np.mean(pl, 0); n = len(q); vs = [(p[0] - c[0], p[1] - c[1], 0) for p in q] + [((p[0] - c[0]) * .94, (p[1] - c[1]) * .94, -TH) for p in q]; o = mesh('pc', vs, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(j, (j + 1) % n, n + (j + 1) % n, n + j)[::-1] for j in range(n)], ice, False); o.data.materials.append(cf); [setattr(p, 'material_index', 1) for p in list(o.data.polygons)[1:]]; wp(o, (c[0], c[1], 0)); G['pc'].append((o, float(c[0]), float(c[1]), [rr.uniform(-1, 1) for _ in range(6)]))
    dm = bpy.data.materials['spray']; r = np.random.default_rng(8); n = 3600; G['bst'] = (WR_.cloud('bst', np.zeros((n, 3)), np.ones(n), dm), r.random((n, 8)), WR_.ico()[0])
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.4; s.angle = .03; s.color = (1, .62, .34); o = bpy.data.objects.new('sun', s); o.visible_glossy = False; bpy.context.collection.objects.link(o); o.rotation_euler = V((.42, -1, -.40)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.data.lights.new('key', 'SUN'); s.energy = 2.2; s.angle = .4; s.color = (1, .90, .82); o = bpy.data.objects.new('key', s); bpy.context.collection.objects.link(o); o.rotation_euler = V((.45, 1, -.55)).to_track_quat('-Z', 'Y').to_euler()
    for n, e, sz, c, l, t in (('fill', 90, 5, (1, .86, .72), (-1.5, -8, 4.4), (0, 0, .8)), ('aq', 130, 4, (.55, .95, 1), (1.5, -7.5, -1.2), (.3, 0, -2.4)), ('sea', 230, 3., (.55, .95, 1), (-.4, -4.8, -3.0), (0, -1, -4.0))): ar = bpy.data.lights.new(n, 'AREA'); ar.energy = e; ar.size = sz; ar.color = c; o = bpy.data.objects.new(n, ar); bpy.context.collection.objects.link(o); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler(); G[n] = o
    for o in bpy.data.objects:
        if o.type == 'MESH': o['n0'] = o.name
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 11
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc


# ---------------------------------------------------------------- ice, water, things that run past
C0 = {}
def rest(o):
    if o.name not in C0:
        C0[o.name] = co(o)
        if 'wp' in o.data.attributes: C0[o.name + 'wp'] = C0[o.name] + (np.array(o.location) if o.name.startswith('pc') else 0)
    return C0[o.name]
def setwp(o, s): a = C0[o.name + 'wp'] + np.array((s, 0, 0)); o.data.attributes['wp'].data.foreach_set('vector', a.astype(np.float32).ravel())
def snapped(f): return f >= SNP
def icy(f):
    s = SC(f); br = snapped(f)
    for o in G['mid'] + G['out'] + G['far']:
        mid = o in G['mid']; o.hide_render = mid and br; a = rest(o).copy(); h = hz_(f, a[:, 0], a[:, 1])
        if o.name.startswith('cutf'): a[1::2, 2] += .055 * np.interp(a[1::2, 0] + s, np.linspace(-30, 120, 4001), G['wn'])
        a[:, 2] += h; setco(o, a)
        if o.name + 'wp' in C0: setwp(o, s)
    a = rest(G['dp2']).copy(); a[1::2, 2] = hz_(f, a[1::2, 0], 6.5) - .05; setco(G['dp2'], a)
    for n in G['scr']: [setattr(q.inputs[1], 'default_value', (s, 0, 0)) for q in bpy.data.materials[n].node_tree.nodes if q.name.startswith('SCR')]
    b = G['bub']; a = rest(b).reshape(-1, 42, 3); c = a.mean(1); x = wrap(c[:, 0] - s, -7, 7); d = np.stack([x - c[:, 0], 0 * x, hz_(f, x, YC) - 9 * (br & (np.abs(x) < 3.6))], 1); setco(b, a + d[:, None])
    for o, pt, x0 in G['ck']:
        x = float(wrap(x0 - s, -6, 6.1)); h = float(hz_(f, x, YC)); wd = .013 * min(1.6, h / .45); v = []; o.hide_render = br or wd < .002
        for i, (a_, z) in enumerate(pt): w = wd * (1 - i / 6.5); v += [(x + a_ - w, YC - .03, h + z + .01), (x + a_ + w, YC - .03, h + z + .01)]
        setco(o, v)
    a = rest(G['bnk']).copy(); x, y = a[:, 0], a[:, 1]; X = x + s; a[:, 2] = hz_(f, x, y) + np.maximum(-.02, .34 * np.sin(pi * (y - 1.9) / 1.4) * (.75 + .3 * np.sin(X * 1.3) + .22 * np.sin(X * 3.1 + 2 * y) + .1 * np.sin(X * 7))) - 3 * (br * (np.abs(x) < 3.6)); setco(G['bnk'], a)
    for i, g in enumerate(G['fl']):
        x = float(wrap(-5.6 + 3.65 * i - s, -10.9, 11)); t = max(0, f - SNP) / 30; k = (abs(x) < 3.6) * min(1, t * 2.4); g.location = (x, 0, float(hz_(f, x, 2.4)) - 1.0 * k * t * 2); g.rotation_euler = (0, .9 * k * (1 if x > 0 else -1), 0)
def cst(f):
    s = SC(f)
    if 'cs0' not in G: G['cs0'] = [o.location.copy() for o in G['cst']]
    for o, l in zip(G['cst'], G['cs0']):
        if o.name.startswith('cst'): o.location.x = l.x - .55 * s; continue
        lh = (l.xy - V((5.5, 62.))).length < .1 or o.name.startswith('lhs'); o.location.x = float(wrap(l.x - s, -24, 24)) if 5 < l.y < 32 else l.x - .55 * s + lh * 18 * (E_(f, 846, 940) - E_(f, 1060, 1110))
def sea_(f):
    s = SC(f); k, b, dx = KK(f), basez(f), KD_(f); M_ = waveM(f); G['wave'].matrix_world = M_; G['fwt'].location = (0, 0, b - .03); [setattr(q.inputs[1], 'default_value', (-.022 * f, .0, 0)) for q in G['wave'].data.materials[0].node_tree.nodes if q.name.startswith('FLOW')]
    for o, u, c, ph, vel in G['clo']:
        t = (ph + f / 15.) % 1.; L_ = c + vel * (t[:, None] - .3) * .5; L_[:, 2] -= 1.2 * (t - .3) ** 2 * .5; r = np.minimum(1, np.minimum(t * 6, (1 - t) * 5)); q = np.c_[L_, np.ones(len(L_))] @ np.array(M_).T; setco(o, q[:, None, :3] + u * (r * min(1, .35 + k * .65))[:, None, None])
    gx = G['gx']; w = np.interp((gx - ICX - dx) / wkx(k) + ICX, G['xs'], G['zs']); z = b + (w - TZ) * k + .012 * np.sin(gx * 5 + f * .21) + .008 * np.sin(gx * 11 - f * .3); setco(G['glw'], np.stack([np.stack([gx, 0 * gx + YC, z], 1), np.stack([gx, 0 * gx + YC, 0 * gx - 5.6], 1)], 1).reshape(-1, 3)); setco(G['men'], np.stack([np.stack([gx, 0 * gx + YC - .006, z + .004], 1), np.stack([gx, 0 * gx + YC - .006, z - .010], 1)], 1).reshape(-1, 3))
    d = bpy.data.materials['glw'].node_tree.nodes['DEP']; d.inputs['From Min'].default_value = b - .1; d.inputs['From Max'].default_value = b - 1.5
    a = rest(G['snd']).copy(); X = a[:, 0] + s; a[:, 2] = -4.32 + .10 * np.sin(X * 1.1 + a[:, 1] * .5) + .06 * np.sin(X * 2.7 - a[:, 1]) + .05 * a[:, 1]; setco(G['snd'], a)
    for o, x, l in G['rk']: o.location = (float(wrap(x - s, -4.8, 7.6)) - 1.0, l[1], l[2])
    for e, (x, y, z), ph in G['fs']:
        x = float(wrap(x - s * .8 + .010 * (f - 815), -4.6, 4.6)); q = Matrix.Translation((x, y, z + .06 * sin(f * .07 + ph))) @ Matrix.Rotation(D2R(9 * sin(f * .55 + ph)), 4, 'Z') @ Matrix.Rotation(D2R(4 * sin(f * .09 + ph)), 4, 'Y')
        for o, m in e: o.matrix_world = q @ Matrix(m)
def snap(f):
    t = (f - SNP) / 30.; hk = KA(SNP - 1)
    for o, x, y, u in G['pc']:
        rest(o)
        if t < 0: o.hide_render = True; continue
        if o.name + 's' not in C0: C0[o.name + 's'] = 1; C0[o.name + 'wp'] = C0[o.name] + np.array((x, y, 0))
        setwp(o, SC(SNP)); o.hide_render = False; near = y < .15; hd_ = abs(x + .45) < 1.2; c = math.exp(-((x - ICX) / 1.7) ** 2); vz = (1.0 + .5 * u[0]) if near else (1.6 + (.8 if hd_ else 3.0) * c + 1.2 * u[0]); vx = (x - ICX) * (.9 if near else .8) + .5 * u[1]; vy = (.25 if near else .7) * (1 + u[2]); tt = t + .02; h = hk * float(hshape(x - ICX, y)); z = h + vz * tt - 4.9 * tt * tt
        if z < -.18: z = -.18 - .20 * (1 - math.exp(-(-.18 - z) * 1.2)) + .04 * sin(f * .3 + x)
        o.location = (x + vx * tt, y + vy * tt, z); o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = ((1.5 + 1.6 * abs(u[3])) * (1 - math.exp(-tt * 2.2)) * (1 if u[3] > 0 else -1) * (.6 if near else 1), u[4], .6 + .4 * u[5], .1)
    b, R_, ic = G['bst']; b.hide_render = t <= 0
    if t > 0:
        x = ICX + (R_[:, 0] - .5) * 4.2; y = -1.0 + R_[:, 1] * 3.2; c = np.exp(-((x - ICX) / 1.7) ** 2); vz = (1.4 + 6.2 * R_[:, 2] ** 1.5) * (.35 + .75 * c); tt = np.maximum(0, t - .10 * R_[:, 3]); z = -.45 + vz * tt - 4.9 * tt ** 2; p = np.stack([x + ((x - ICX) * .7 + (R_[:, 4] - .5) * 1.4) * tt, y + (R_[:, 5] - .2) * .8 * tt, z], 1); r = (.009 + .050 * R_[:, 6] ** 4) * (z > -.5) * (tt > 0); setco(b, p[:, None] + ic[None] * r[:, None, None])


# ---------------------------------------------------------------- people
GR = spec('iw_gran2', .96, **dict(RS.S['gt_granny'], main=(46, 120, 122), sec=(250, 236, 210), accent=(232, 96, 70), shoe_col=(120, 50, 44)))
ex('o_bor', 'deadpan', eyes='half', mouth='line', brow=.0, tilt=-.2); ex('o_gr', 'shocked', mouth='line', brow=.07, tilt=-.3, pupil=(-.4, .9)); ex('o_gr2', 'shocked', mouth='o', brow=.10, tilt=-.8, pupil=(.7, .7)); ex('o_eh', 'shocked', mouth='wavy', brow=.07, tilt=-.6, pupil=(.8, .0)); ex('o_go', 'angry', mouth='teeth', brow=.0, tilt=.6, pupil=(.6, 0)); ex('o_yes', 'shocked', mouth='shout', brow=.08, tilt=.2, pupil=(.5, 0)); ex('o_cal', 'happy', eyes='closed', mouth='smile', brow=.05, tilt=.2); ex('o_l', 'shocked', mouth='line', brow=.07, tilt=-.6, pupil=(-.9, .1)); ex('o_r', 'shocked', mouth='line', brow=.07, tilt=-.6, pupil=(.9, .1)); ex('o_d', 'shocked', mouth='wavy', brow=.10, tilt=-1.1, pupil=(.35, .95)); ex('o_d2', 'shocked', mouth='o', brow=.12, tilt=-1.2, pupil=(.35, .95)); ex('o_t', 'shocked', mouth='teeth', brow=.12, tilt=-1.2, pupil=(.1, .6)); ex('o_scr', 'shocked', mouth='shout', brow=.14, tilt=-1.3, pupil=(0, 0)); ex('o_bl', 'shocked', eyes='closed', mouth='line', brow=.05); ex('o_bs', 'happy', eyes='closed', mouth='smile', brow=.05)
ex('g_wk', 'happy', mouth='smile', brow=.04, pupil=(.5, .0)); ex('g_lk', 'shocked', mouth='smile', brow=.07, tilt=.3, pupil=(-.8, .5))
def rz(f): return 58 + 16 * E_(f, 815, 846)
def carO(f):
    t = max(0, f - SNP) / 30; up = 4.7 * t - 4.9 * t * t if t > 0 else 0; z = (KA(min(f, SNP - 1)) * float(hshape(-KD_(f) * 1.))) * (1 if t == 0 else max(0, 1 - 3 * t)); ac = 1.0 * E_(f, 938, 952) * (1 - E_(f, 976, 998)); br = bump(f, 888, 9); x = ICX - .22 + .35 * ac
    wob_ = (.3 + .9 * E_(f, 1040, 1110)) * sin(f * .9) * (f < SNP); return Matrix.Translation((x, -.66, z - .035 * KA(min(f, 1112)) / .5 + .006 * sin(f * 1.3) + up)) @ Matrix.Rotation(D2R(1.6 * br - 3.2 * bump(f, 944, 9) + wob_ - 13 * E_(f, SNP, SNP + 12) + 10 * E_(f, SNP + 14, SNP + 32)), 4, 'Y') @ Matrix.Rotation(D2R(rz(f)), 4, 'Z') @ Matrix.Rotation(D2R(7 * E_(f, SNP, SNP + 14)), 4, 'Y') @ Matrix.Translation((0, -.05, 0))
def driverO(f, cam):
    b = sin(f * .28); D_ = HT[KD] / 2.69; M4 = carO(f); fa = E_(f, 939, 947) * (1 - E_(f, 976, 990)); fe = E_(f, 1040, 1105); t = max(0, f - SNP); fl = E_(f, SNP, SNP + 6); jl = bump(f, 1046, 6) + bump(f, 1065, 6) * 1.1; br = bump(f, 888, 8); P_ = M4 @ V((-.36, .16, .22)) + V((0, 0, .05 * jl + .24 * bump(f, SNP + 11, 13))); hd = .05 + .010 * b + .02 * br
    Pr = base(KD, hd, lean_side=1.5 * b + 5 * br - 9 * fa - 5 * bump(f, 941, 6) + 2.2 * sin(f * .8) * fe * (t == 0) + 8 * fl, head_dy=-.02 * jl); tx, ty = 1.0 + .02 * b - .06 * fa, 1.86 + .03 * b + .09 * jl + .10 * fl + .05 * fe * sin(f * .6)
    l = V((-.72, 1.68)).lerp(V((-.74, 1.98)), max(fe * .6, fl)); Pr['arms'] = {-1: rch(KD, Pr, 30, -1, l.x, l.y + .03 * b, .22, .10), 1: rch(KD, Pr, 30, 1, tx, ty, .10, .08)}; Pr['hat_up'] = round(.05 * fa * abs(sin(f * .9)) + .11 * jl + .40 * bump(f, SNP + 12, 13), 3); Pr['hat_tilt'] = round(2 * b + 5 * br - 11 * fa + 3 * sin(f * 1.3) * fa + 9 * bump(f, SNP + 12, 13), 1)
    e = 'u_happy' if f < 847 else 'o_bs' if f < 850 else 'u_happy' if f < 885 else 'o_eh' if f < 894 else 'o_bor' if f < 903 else 'o_gr' if f < 908 else 'o_gr2' if f < 926 else 'o_eh' if f < 935 else 'o_go' if f < 947 else 'o_yes' if f < 974 else 'o_cal' if f < 991 else 'o_l' if f < 1002 else 'o_r' if f < 1012 else 'o_bl' if f < 1014 else 'o_d' if f < 1043 else 'o_d2' if f < 1060 else 'o_t' if f < 1080 else 'o_d2' if f < 1096 else 'o_t' if f < SNP - 1 else 'o_scr'
    return (KD, P_, 30, Pr, e, 0.), off_card(P_, D_, cam, tx, ty, .13)
def granX(f): return -2.7 + .105 * (f - 880)
def granny(f, cam):
    x = granX(f); y = -1.90 - .24 * E_(f, 904, 914); b = sin(f * .45); D_ = HT[GR] / 2.69; wv = E_(f, 908, 915); P_ = V((x, y, float(hz_(f, x, y)) + .025 * abs(b))); hd = .04 + .015 * abs(b); Pr = base(GR, hd, lean_side=5 + 1.5 * b); PA.walk(Pr, GR, hd, lambda q: granX(q) + SC(q) - SC(f), f); tx, ty = .62 + .05 * b * (1 - wv) + .42 * wv, 1.02 + (.50 + .10 * sin(f * .9)) * wv; Pr['arms'] = {1: rch(GR, Pr, 40, 1, tx, ty, .10, .08), -1: rch(GR, Pr, 40, -1, -.52, .98 + .05 * b, .10, .12)}; Pr['hat_up'] = 0; Pr['hat_tilt'] = 0
    h = off_card(P_, D_, cam, tx, ty, -.035); G['stk'].matrix_world = Matrix.Translation(h) @ Matrix.Rotation(D2R(8 + 12 * b * (1 - wv) + (6 + 15 * sin(f * .9)) * wv), 4, 'Y') @ Matrix.Translation((0, 0, .22 * wv)); return GR, P_, 40, Pr, 'g_wk' if f < 901 or f > 922 else 'g_lk', 0.
def sealO(f):
    s = G['seal']; k, b, dx = KK(f), basez(f), KD_(f); sz = SEAL[2]; fall_ = bump(f, 956, 18); x = ICX + dx + (SEAL[0] - ICX) * wkx(k) + .05 * sin(f * .09); z = b + (s['z'] - TZ) * k + .13 * sz * (.4 + .6 * min(1, k)) - 1.30 * (PQ.ss(881, 902, f) - PQ.ss(974, 989, f)) + .5 * (1 - min(1, k / .8)) * PQ.ss(974, 989, f) + .025 * sin(f * .21) - .10 * fall_ + max(0, f - SNP) * .0; lk = E_(f, 1010, 1018) * (1 - E_(f, 1036, 1046)); t = max(0, f - SNP) / 30; z += .12 * bump(f, SNP + 13, 14); M4 = Matrix.Translation((x, SEAL[1], z)) @ Matrix.Rotation(-s['a'] * .15 * k + D2R(1 + 2.5 * sin(f * .17) - 11 * lk - 7 * E_(f, 1040, 1100) + 38 * fall_ - 30 * min(1, t * 2)), 4, 'Y') @ Matrix.Rotation(D2R(-6), 4, 'Z') @ Matrix.Rotation(D2R(8 + 3 * sin(f * .13)), 4, 'X') @ Matrix.Scale(sz, 4)
    s.matrix_world = M4; G['ring'].matrix_world = M4 @ Matrix.Translation((.16, 0, 0)) @ Matrix.Rotation(D2R(-34), 4, 'Z')
def apply_w(sc, f):
    cam = set_cam(PT, f); icy(f); cst(f); sea_(f); snap(f); sealO(f); G['car'].matrix_world = carO(f) @ Matrix.Translation((0, -1.25, 0)); p, h = driverO(f, cam); g = G['cup']; g.location = h + V((.03, 0, -.02)); g.scale = (1.9,) * 3; g.rotation_euler = (0, D2R(10 * bump(f, 1046, 7) - 12 * bump(f, 1065, 8) + 5 * sin(f * .9) * E_(f, 1040, 1105) * (f < SNP) + 18 * bump(f, SNP + 10, 12)), D2R(180)); L_ = [p]
    if 874 <= f <= 940: L_ = [granny(f, cam), p]
    else: G['stk'].matrix_world = Matrix.Translation(HID)
    people(L_, cam)
if __name__ == '__main__': run('O', 'iw_set', build_w, apply_w, PT, F0, F1)

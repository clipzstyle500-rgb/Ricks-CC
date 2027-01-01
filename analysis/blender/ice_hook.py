#!/usr/bin/env python3
"""Ice road video (UK), hook: 0-4.7 s, frames 0-140, one camera path. "On this road, wearing a seat belt is illegal. And the most dangerous speed is twenty miles an hour."
giant scissors cut the driver's belt > back: tiny red car on the frozen sea, a crack runs under it > the road behind falls into the sea > the policeman jumps in, the car shoots at us
python ice_hook.py --take K --frames 0,60 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/K0000.png
Models (Sketchfab, CC Attribution): "Triumph Spitfire MKIII" by Yakpower, "tailors_scissors" by ap-school, "Snowy Pine Tree" by keatura. Ice, sea, sign, houses, belt, people: own."""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'K']
import penguin_anim as PA
from penguin_anim import *
import airport_home as AH
from scipy.spatial import Voronoi
F0, F1 = 0, 141; HX, HY0, HY1 = 2.75, -9.0, 26.0; WL = -.34
AH.S_.update(spit='9c5c1a73f65046459051f9d0bf1132a0', scis='fad39c2fb10d4bac96fc394ca1240afc', fir='363fe3444a5c42dbac9c8fe62a682002')
B_ = dict(bendy=True)
KD = spec('ik_drv', 1.62, **B_, main=(250, 190, 44), sec=(255, 232, 170), accent=(236, 96, 50), top='sweater', shape='egg', build=1.25, tall=.95, legs_k=.75, shoe_col=(60, 40, 36), hat='beanie', hat_col=(28, 142, 138), hair='tufts', hair_col=(196, 92, 34), brow_col=(130, 60, 24), blush=True)
KP = spec('ik_pol', 1.98, **B_, main=(34, 58, 122), sec=(244, 200, 60), accent=(244, 200, 60), top='jacket_zip', shape='tube', build=.82, tall=1.2, legs_k=1.12, shoe_col=(24, 22, 30), hat='peaked', hat_col=(30, 50, 108), band=(20, 22, 34), hat_star=False, hair='tufts', hair_col=(226, 186, 96), mustache=True, must_col=(226, 186, 96), brow_col=(168, 128, 52))
SN = 9                                                                                    # the snip
GO = 92                                                                                   # the car starts
def carY(f): t = max(0., (f - GO) / 30); return -1.75 * t ** 2.0 if t < 1.2 else -1.75 * 1.44 - 4.2 * (t - 1.2)
def pitch(f): return -9.5 * E_(f, 80, 91) * (1 - E_(f, 96, 107)) - 2.2 * bump(f, 52, 7) + 1.2 * sin(f * 1.9) * E_(f, 93, 100)
def heave(f): return .035 * bump(f, 53, 6) * 1.2 - .02 * bump(f, 60, 5) + .012 * sin(f * 2.3) * E_(f, 93, 100)
ROWS = [(0, .21, 1.55, 1.98, .1, .16, 1.42, .6), (12, .155, 1.55, 1.94, .1, .06, 1.44, .2), (24, .23, 1.53, 2.12, .1, -.10, 1.56, -.3), (42, .40, 1.40, 2.74, .1, -.62, 2.00, -.5), (62, .24, 1.26, 3.35, .1, -1.45, 2.55, -.4), (78, .12, 1.28, 4.00, .0, -1.75, 2.72, .1), (90, .05, 1.36, 3.90, -.1, -1.55, 2.60, .4), (106, .02, 1.42, 3.20, -.45, -.95, 2.20, .4), (122, .04, 1.52, 2.22, -1.9, -.30, 1.80, .1), (141, .06, 1.60, 1.62, -4.3, .10, 1.50, -.2)]
PT = path(cam_keys(ROWS, F0, F1))


# ---------------------------------------------------------------- set
def icemat(n, side=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']
    if side: b.inputs['Base Color'].default_value = (.30, .66, .72, 1); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Color'].default_value = (.2, .6, .7, 1); b.inputs['Emission Strength'].default_value = .12; return m
    a = N('ShaderNodeAttribute'); a.attribute_name = 'wp'; w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .9; w.inputs['Detail'].default_value = 5; L(a.outputs['Vector'], w.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs[0].default_value = .16; L(a.outputs['Vector'], mx.inputs[4]); L(w.outputs['Color'], mx.inputs[5])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .34; e[0].color = (.006, .075, .115, 1); e[1].position = .70; e[1].color = (.06, .34, .40, 1); L(w.outputs[0], r.inputs[0]); c = r.outputs[0]
    for sc_, wd, st in ((.55, .020, .85), (1.7, .016, .45)):                                    # white crack lines frozen in the ice
        v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc_; L(mx.outputs[1], v.inputs['Vector']); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = 0; q.inputs['From Max'].default_value = wd; q.inputs['To Min'].default_value = st; q.inputs['To Max'].default_value = 0; L(v.outputs['Distance'], q.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.62, .86, .90, 1); L(q.outputs[0], k.inputs[0]); L(c, k.inputs[6]); c = k.outputs[2]
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 7; L(a.outputs['Vector'], v.inputs['Vector']); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .10; q.inputs['From Max'].default_value = .16; q.inputs['To Min'].default_value = .40; q.inputs['To Max'].default_value = 0; L(v.outputs['Distance'], q.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.5, .82, .88, 1); L(q.outputs[0], k.inputs[0]); L(c, k.inputs[6]); c = k.outputs[2]       # bubbles
    s = N('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = .55; s.inputs['Detail'].default_value = 9; s.inputs['Roughness'].default_value = .62; L(a.outputs['Vector'], s.inputs['Vector']); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .53; q.inputs['From Max'].default_value = .60; L(s.outputs[0], q.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.80, .82, .90, 1); L(q.outputs[0], k.inputs[0]); L(c, k.inputs[6]); L(k.outputs[2], b.inputs['Base Color'])          # wind snow
    rr = N('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .13; rr.inputs['To Max'].default_value = .8; L(q.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs['Roughness']); bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .25; bu.inputs['Distance'].default_value = .03; L(s.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def wp(o, off=(0, 0, 0)):
    a = o.data.attributes.new('wp', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for v in o.data.vertices for c in (v.co.x + off[0], v.co.y + off[1], v.co.z + off[2])]); return o
def skyworld(sc):
    wd = bpy.data.worlds.new('dusk'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; N, L = nt.nodes.new, nt.links.new; bg = nt.nodes['Background']; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements
    st = [(.0, (.30, .22, .30)), (.02, (1.0, .50, .16)), (.10, (.98, .36, .20)), (.22, (.70, .24, .34)), (.42, (.26, .17, .42)), (.80, (.07, .10, .32))]; e[0].position, e[0].color = 0, (*st[0][1], 1); e[1].position, e[1].color = .8, (*st[-1][1], 1)
    for p, c in st[1:-1]: x = e.new(p); x.color = (*c, 1)
    L(sp.outputs['Z'], r.inputs[0]); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 9); L(tc.outputs['Generated'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 7; L(mp.outputs[0], n.inputs['Vector']); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .50; q.inputs['From Max'].default_value = .68; q.inputs['To Max'].default_value = .8; L(n.outputs[0], q.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (1.0, .52, .36, 1); L(q.outputs[0], k.inputs[0]); L(r.outputs[0], k.inputs[6])
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = tuple(V((-.75, 1, .13)).normalized()); L(tc.outputs['Generated'], d.inputs[0]); c = k.outputs[2]
    for a0, a1, st_, col in ((.62, 1.0, .62, (1, .62, .22, 1)), (.9972, .9980, 1, (1, .93, .66, 1))): g = N('ShaderNodeMapRange'); g.interpolation_type = 'SMOOTHERSTEP'; g.inputs['From Min'].default_value = a0; g.inputs['From Max'].default_value = a1; g.inputs['To Max'].default_value = st_; L(d.outputs['Value'], g.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = col; lp = N('ShaderNodeLightPath'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(g.outputs[0], mu.inputs[0]); L(lp.outputs['Is Camera Ray'], mu.inputs[1]); L(mu.outputs[0], k.inputs[0]); L(c, k.inputs[6]); c = k.outputs[2]
    L(c, bg.inputs['Color']); bg.inputs['Strength'].default_value = .85
def clip(poly_, axis, val, keep_less):
    out = []
    for a, b in zip(poly_, poly_[1:] + poly_[:1]):
        ia, ib = (a[axis] <= val) == keep_less, (b[axis] <= val) == keep_less
        if ia: out.append(a)
        if ia != ib: t = (val - a[axis]) / (b[axis] - a[axis]); out.append(tuple(a[i] + (b[i] - a[i]) * t for i in (0, 1)))
    return out
def hut(x, y, z, s, rz, col, snow, lit, wood):
    M4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(D2R(rz), 4, 'Z') @ Matrix.Scale(s, 4)
    def q():
        box((0, 0, .9), (2.4, 2.0, 1.8), col); mesh('hg', [(-1.2, -1, 1.8), (1.2, -1, 1.8), (0, -1, 2.8), (-1.2, 1, 1.8), (1.2, 1, 1.8), (0, 1, 2.8)], [(0, 1, 2), (4, 3, 5)], col); [mesh('hr', [(0, -1.25, 2.95), (sx * 1.6, -1.25, 1.62), (sx * 1.6, 1.25, 1.62), (0, 1.25, 2.95), (0, -1.25, 3.17), (sx * 1.66, -1.25, 1.80), (sx * 1.66, 1.25, 1.80), (0, 1.25, 3.17)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5)], snow) for sx in S1]
        [box((wx, -1.02, 1.05), (.50, .06, .62), lit) for wx in (-.62, .62)]; box((0, -1.02, .62), (.50, .06, 1.2), wood); box((.7, .3, 2.9), (.34, .34, .9), wood); box((.7, .3, 3.4), (.42, .42, .14), snow)
    for o in made(q): o.matrix_world = M4 @ o.matrix_world
def unlogo(b):
    """No writing in the picture: take the sewn letters off the seats."""
    import bmesh; seen, kill = set(), []
    for v in list(b.verts):
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            q = st.pop(); c.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        if max(max(q.co[i] for q in c) - min(q.co[i] for q in c) for i in range(3)) < .15: kill += c
    bmesh.ops.delete(b, geom=kill, context='VERTS')
def tri(p, a, b): return a + (b - a) * p
def coast(rr, snow, lhx=5.5):
    # ---- the coast: snow hills, firs, small warm houses, lighthouse
    hill = lambda x, y: -.3 + (2.0 + 1.0 * sin(x * .11 + 1) + .8 * sin(x * .27)) * PQ.ss(50, 66, y + .10 * abs(x)) + 9 * PQ.ss(70, 110, y) * (.6 + .4 * sin(x * .05 + 2)); Z.grid('cst', -100, 100, 44, 125, 160, 60, hill, snow)
    AH.LIB['fir'] = AH.load(AH.S_['fir'])
    for i in range(150): x, y = rr.uniform(-62, 62), rr.uniform(54, 82); AH.place('fir', rr.uniform(3.4, 7.2), x, y, hill(x, y) - .2, rr.uniform(0, 360))
    for x, y, h_ in ((-7.6, 13, 3.4), (-9.4, 17, 4.2), (-6.7, 20, 3.0), (8.0, 14, 3.6), (9.8, 18, 4.4), (7.0, 23, 3.2), (-11.5, 25, 4.6), (12.5, 27, 4.6)): AH.place('fir', h_, x, y, -.05, rr.uniform(0, 360)); ball((x, y, -.1), 1.2, snow, (1.3, 1.1, .35), 20)
    lit, wood = flat('lit', (1, .72, .28), .5, emit=2.2), flat('hwd', (.20, .09, .05), .8); cl = [flat('hc%d' % i, c, .75) for i, c in enumerate(((.62, .05, .04), (.88, .50, .06), (.06, .22, .42), (.55, .10, .12)))]
    for i, (x, y, s, a) in enumerate(((-15, 54, 1.7, 14), (-9.5, 57, 1.5, -8), (-3.0, 55, 1.6, 10), (13, 58, 1.8, -14), (20, 55, 1.6, -20), (-24, 57, 1.8, 20))): hut(x, y, hill(x, y) - .15, s, a, cl[i % 4], snow, lit, wood)
    lx, ly = lhx, 62.; lz = hill(lx, ly); wh, rd = flat('lhw', (.86, .84, .82), .6), flat('lhr', (.72, .04, .03), .6)
    for i in range(6): sweep('lhs', [(lx, ly, lz + 1.9 * i), (lx, ly, lz + 1.9 * (i + 1))], 1.25 - .09 * i, (rd, wh)[i % 2], 24)
    sweep('lhs', [(lx, ly, lz + 11.4), (lx, ly, lz + 11.7)], 1.15, wood, 24); sweep('lhs', [(lx, ly, lz + 11.7), (lx, ly, lz + 13.0)], .62, lit, 20); ball((lx, ly, lz + 13.1), .85, rd, (1, 1, .8), 20)
def car():
    # ---- the car: mirrored (steering wheel on the right, like in the UK), red, no plates, no windscreen
    root = bpy.data.objects.new('car', None); bpy.context.collection.objects.link(root); G['car'] = root; mats = set(); PV = V((0, -1.25, 0)); G['tyr'] = []
    for n, m in AH.load(AH.S_['spit']):
        mt = m.materials[0]; nm = mt.name if mt else ''; hi = max(v.co.z for v in m.vertices)
        if nm.startswith('number_plate') or n.startswith(('Object_12', 'Object_25')): continue
        import bmesh; b = bmesh.new(); b.from_mesh(m); kill = [v for v in b.verts if (v.co.z > .985 and v.co.y < .02) or (v.co.z > 1.06)] if n.split('.')[0] in ('Object_4', 'Object_6', 'Object_19') else []; bmesh.ops.delete(b, geom=kill, context='VERTS'); unlogo(b) if nm.startswith('leather') else None; b.transform(Matrix.Translation(-PV) @ Matrix.Scale(-1, 4, (1, 0, 0))); bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(m); b.free(); o = AH.put(m); o.parent = root; mats.add(mt)
        if nm.startswith('leather'): m.materials.clear(); m.materials.append(BS.tex_mat('lth', 'noise', (.30, .15, .07), (.42, .23, .11), scale=40, bump=.25))
        if nm.startswith('carbody'):
            bs = next(q for q in mt.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); [mt.node_tree.links.remove(l) for l in list(bs.inputs['Base Color'].links)]; bs.inputs['Base Color'].default_value = (.70, .012, .012, 1); bs.inputs['Roughness'].default_value = .30; bs.inputs['Metallic'].default_value = 0; bs.inputs['Coat Weight'].default_value = .25
def sign():
    # ---- sign: no seat belts (picture only)
    _sb = set(bpy.data.objects); sx, sy, sz_ = 0., 0., 3.55; dsc = lambda n, r, y, m: mesh(n, [(sx + r * cos(a), sy + y, sz_ + r * sin(a)) for a in np.linspace(0, 6.2832, 56, endpoint=False)], [tuple(range(56))], m); sr, sw, sk = flat('sgr', (.80, .02, .02), .45, emit=.10), flat('sgw', (.92, .92, .90), .5, emit=.10), flat('sgk', (.02, .02, .03), .5)
    box((sx, sy + .06, 1.75), (.08, .08, 3.6), flat('sgp', (.42, .44, .48), .4, metal=.6)); dsc('sg', .52, .0, sr); dsc('sg', .405, -.012, sw); ball((sx, sy - .02, sz_ + .17), .10, sk, (1, .12, 1), 24)
    mesh('sgb', [(sx + a, sy - .022, sz_ + b) for a, b in ((-.12, .055), (.12, .055), (.19, -.02), (.17, -.27), (-.17, -.27), (-.19, -.02))], [(0, 1, 2, 3, 4, 5)], sk); st_ = lambda a, b, w, m, y: (lambda d: mesh('sgl', [(sx + p[0] + k_ * d[1] * w, sy + y, sz_ + p[1] - k_ * d[0] * w) for p, k_ in ((a, 1), (b, 1), (b, -1), (a, -1))], [(0, 1, 2, 3)], m))(((b[0] - a[0]) / math.hypot(b[0] - a[0], b[1] - a[1]), (b[1] - a[1]) / math.hypot(b[0] - a[0], b[1] - a[1]))); st_((-.11, .05), (.15, -.24), .026, sw, -.03); st_((-.30, .30), (.30, -.30), .040, sr, -.04)
    bpy.context.view_layer.update(); G['sgn'] = grp('sgn', [o for o in bpy.data.objects if o not in _sb])
def lights(sc):
    # ---- light: low orange sun behind, soft warm light from the camera side
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.6; s.angle = .03; s.color = (1, .60, .30); o = bpy.data.objects.new('sun', s); o.visible_glossy = False; bpy.context.collection.objects.link(o); o.rotation_euler = V((.42, -1, -.34)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.data.lights.new('key', 'SUN'); s.energy = 1.5; s.angle = .4; s.color = (1, .84, .74); o = bpy.data.objects.new('key', s); bpy.context.collection.objects.link(o); o.rotation_euler = V((.5, 1, -.9)).to_track_quat('-Z', 'Y').to_euler()
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 90; ar.size = 5; ar.color = (1, .86, .72); G['fill'] = o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.4); o.rotation_euler = (V((0, 1.2, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 9
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc
def build_k():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(5); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; skyworld(sc)
    ice = icemat('ice'); sd = icemat('icesd', True); snow = BS.tex_mat('snw', 'noise', (.70, .74, .86), (.92, .92, .96), scale=5, bump=.3)
    zc = lambda x, y: 0.
    for x0, x1, y0, y1, nx, ny in ((-90, -HX, -12, 120, 40, 60), (HX, 90, -12, 120, 40, 60), (-HX, HX, HY1, 120, 6, 40), (-HX, HX, -12, HY0, 6, 4)): wp(Z.grid('icb', x0, x1, y0, y1, nx, ny, zc, ice))
    sea = water(); sea.name = 'sea'; e = next(n for n in sea.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; e[0].color = (.002, .014, .030, 1); e[1].color = (.010, .070, .11, 1); Z.grid('sea', -HX - .3, HX + .3, HY0 - .3, HY1 + .3, 20, 80, lambda x, y: WL, sea)
    for s in S1: mesh('edg', [(s * HX, HY0, 0), (s * HX, HY1, 0), (s * HX, HY1, -.5), (s * HX, HY0, -.5)], [(0, 1, 2, 3)], sd)
    # ---- slabs: the road between the snow banks is a puzzle of ice plates
    P_ = []; y = HY0 - 3
    while y < HY1 + 3:
        for i in range(-3, 4): P_.append((i * 1.35 + (.6 if int(round(y / 1.25)) % 2 else 0) + rr.uniform(-.42, .42), y + rr.uniform(-.40, .40)))
        y += 1.25
    vo = Voronoi(np.array(P_)); SL = []
    for i, r_ in enumerate(vo.point_region):
        rg = vo.regions[r_]
        if -1 in rg or not rg: continue
        pl = [tuple(vo.vertices[j]) for j in rg]; pl = clip(clip(clip(clip(pl, 0, HX, True), 0, -HX, False), 1, HY1, True), 1, HY0, False) if len(pl) > 2 else []
        if len(pl) < 3: continue
        A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pl, pl[1:] + pl[:1]))
        if A < 0: pl = pl[::-1]
        if abs(A) < .02: continue
        c = np.mean(pl, 0); n = len(pl); vs = [(p[0] - c[0], p[1] - c[1], 0) for p in pl] + [((p[0] - c[0]) * .95, (p[1] - c[1]) * .95, -.24) for p in pl]; o = mesh('slab', vs, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(j, (j + 1) % n, n + (j + 1) % n, n + j)[::-1] for j in range(n)], ice, False); o.data.materials.append(sd); [setattr(p, 'material_index', 1) for p in list(o.data.polygons)[1:]]; wp(o, (c[0], c[1], 0)); o.location = (c[0], c[1], 0); SL.append((o, float(c[0]), float(c[1]), rr.uniform(0, 6.28), rr.random()))
    G['slab'] = [s[0] for s in SL]; G['sdat'] = [s[1:] for s in SL]
    # ---- snow banks, ice blocks, poles with orange flags, fir branches along the road
    for s in S1: Z.grid('bnk', min(s * 2.72, s * 4.3), max(s * 2.72, s * 4.3), -11, 60, 16, 240, lambda x, y, s=s: max(-.02, .34 * math.sin(pi * min(1, max(0, (abs(x) - 2.72) / 1.58))) * (.75 + .30 * sin(y * 1.3 + s) + .22 * sin(y * 3.1 + 2 * x) + .10 * sin(y * 7 + 5 * x))), snow)
    blk = [mesh_ for mesh_ in ()]; pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.12)
    for s in S1:
        for i, y in enumerate(np.arange(-7, 44, 4.2)):
            if s > 0 and i == 3: continue                                                      # this flag sat on top of the policeman's hat
            x = s * (3.15 + .1 * sin(i * 2.)); box((x, y, .85), (.055, .055, 1.9), pw); mesh('flg', [(x + s * .03, y, 1.78), (x + s * .62, y - .05, 1.70 + .05 * sin(i)), (x + s * .60, y + .04, 1.32), (x + s * .03, y, 1.38)], [(0, 1, 2, 3)], of)
    for _ in range(60): x, y, r = rr.choice(S1) * rr.uniform(3.4, 9), rr.uniform(-4, 40), rr.uniform(.10, .38); o = box((x, y, r * .35), (r * 2, r * 1.5, r * 1.2), sd if rr.random() < .5 else snow); o.rotation_euler = (rr.uniform(-.4, .4), rr.uniform(-.4, .4), rr.uniform(0, 3))
    coast(rr, snow)
    sign()
    car()
    # ---- scissors: two blades turning round the screw, golden handles
    SC, SX = .285, V((.28, 0, .24)); G['sci'] = bpy.data.objects.new('sci', None); bpy.context.collection.objects.link(G['sci']); G['bl'] = []; L_ = AH.load(AH.S_['scis']); stl = bpy.data.materials.new('stl'); stl.use_nodes = True; b = stl.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.80, .84, .90, 1); b.inputs['Metallic'].default_value = .85; b.inputs['Roughness'].default_value = .22; hnd = flat('hnd', (.95, .42, .03), .35)
    for n, m in L_:
        m.transform(Matrix.Translation(-SX)); m.materials.clear(); m.materials.append(stl); m.materials.append(hnd); tip = min((v.co for v in m.vertices), key=lambda c: c.x); an = 0. if n.startswith('Object_15') else math.atan2(tip.z, -tip.x)
        m.transform(Matrix.Rotation(an, 4, 'Y') if False else Matrix.Rotation(an, 4, 'Y')); 
        for p in m.polygons: p.material_index = 1 if p.center.x > .75 and not n.startswith('Object_15') else 0
        o = AH.put(m); o.parent = G['sci']; o['blade'] = 0 if n.startswith('Object_15') else 1 if n.startswith('Object_9') else -1; G['bl'].append(o); print('blade', n, round(math.degrees(an), 1), [round(v, 2) for v in tip], 'handle', [round(sum(v.co[i] for v in m.vertices if v.co.x > 1.6) / max(1, sum(v.co.x > 1.6 for v in m.vertices)), 2) for i in range(3)])
    G['sci'].scale = (SC,) * 3; G['hc'] = {o['blade']: tuple(float(np.mean([v.co[i] for v in o.data.vertices if v.co.x > 1.25])) for i in range(3)) for o in G['bl'] if o['blade']}; print(G['hc'])
    # ---- belt (two strips), cracks, drops, ice crumbs
    bm = BS.tex_mat('blt', 'noise', (.018, .018, .026), (.05, .05, .07), scale=70, bump=.4); G['blt'] = [mesh('blt', [(0, 0, 0)] * 34, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], bm) for _ in range(2)]
    dk_, pl_ = flat('crk', (.001, .010, .020), .3), flat('crl', (.70, .92, .95), .5, emit=.15); G['crk'] = []; G['cdat'] = []
    for c0, seed in (((-1.0, 13., 1.0, -4.8, 0, 1), 3), ((.25, 9.5, 1.9, 4.0, 4, 11), 5), ((-.35, 6.5, -2.1, 1.6, 8, 14), 7), ((.0, .4, 1.5, -2.6, 20, 26), 9), ((-.05, -.6, -1.7, -3.4, 22, 28), 11)):
        x0, y0, x1, y1 = c0[:4]; r2 = random.Random(seed); n = 70 if seed == 3 else 46; pt = [((float(np.interp(y0 + (y1 - y0) * i / (n - 1), [y1, -.6, y0], [x1, -1.32, x0])) if seed == 3 else x0 + (x1 - x0) * i / (n - 1)) + (r2.uniform(-.13, .13) if 0 < i < n - 1 else 0), y0 + (y1 - y0) * i / (n - 1), .034 * (1 - .75 * i / n) * r2.uniform(.6, 1.5) * (1.9 if seed == 3 else .8)) for i in range(n)]
        for mat_, k_, z_ in ((pl_, 2.1, .006), (dk_, 1., .010)): G['crk'].append(mesh('crk', [(0, 0, 0)] * (2 * n), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], mat_)); G['cdat'].append((pt, k_, z_, c0[4:]))
    dm = bpy.data.materials.new('drpw'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.46, .78, .88, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Emission Color'].default_value = (.7, .88, .95, 1); b.inputs['Emission Strength'].default_value = .30
    G['dr'] = [ball(HID[:], .03, dm, seg=10) for _ in range(900)]; G['bit'] = [box(HID[:], (.1, .1, .1), sd) for _ in range(70)]
    return lights(sc)


# ---------------------------------------------------------------- slabs: when each one breaks
def front(f):
    """the road is gone behind this y"""
    return float(np.interp(f, [-30, 24, 62, 88, 94, 100, 141], [9.5, 9.5, 8.2, 2.9, 2.3, 1.9, carY(141) + 3.0]))
_FT = {}
def fall(i):
    if i not in _FT:
        x, y, a, u = G['sdat'][i]
        if y > 9.5: _FT[i] = -14 + (y - 9.5) * 5.5 + 9 * u if y < 17 else 26 + (y - 17) * 4 + 10 * u
        else: _FT[i] = next((f for f in range(24, 200) if y > front(f)), 999) + 5 * u - 2
    return _FT[i]
def slabs(f):
    ev = []
    for i, o in enumerate(G['slab']):
        x, y, a, u = G['sdat'][i]; t = f - fall(i)
        if t <= 0:
            sg = 0.; wv = .05 * bump(f, 50 + (6 - y) * -1.2, 9) if -3 < y < 9 else 0.; o.location = (x, y, wv + sg); o.rotation_euler = (.03 * wv / .05 * sin(a), 0, 0); continue
        s = t / 30; k = 1 - math.exp(-s * 5); big = y < 9.5; ang = (.35 + (1.15 if big else .75) * u) * k * (1 + .5 * math.exp(-s * 2) * sin(s * 7)); up = (.75 if big else .16) * bump(t, 7, 9) * (.3 + u); z = up - (.22 + .30 * u) * E_(t, 2, 16) - .10 * max(0, s - .4) * u + .03 * sin(f * .12 + a) * min(1, s); dx, dy = cos(a), sin(a)
        o.location = (x + .10 * k * dx, y + .16 * k * abs(dy), z); o.rotation_mode = 'AXIS_ANGLE'; o.rotation_axis_angle = (ang, dy, -dx, 0)
        if t < 34: ev.append((x, y, t, i))
    return ev
def signs(f):
    t = f - 46; g = G['sgn']; k = E_(t, 0, 20); g.location = (-1.25, 5.4, -.05 - 1.2 * E_(t, 6, 24) - 9 * (t > 30)); g.rotation_euler = (.05 * sin(f * .2) * k, -.62 * k, 0)
def splash(f, ev):
    D_ = G['dr']; Bt = G['bit']; n = m = 0; ev = sorted(ev, key=lambda e: e[1])[:26]
    for x, y, t, i in ev:
        r = random.Random(i); t = t - 3
        for _ in range(30):
            vx, vy, vz, sz = r.uniform(-1.1, 1.1), r.uniform(-.7, .7), r.uniform(2.2, 7.4) * (1 if y < 9.5 else .7), r.uniform(.3, 1.0) ** 2 * 1.9 + .12; s = t / 30; z = WL + vz * s - 4.9 * s * s
            if s > 0 and z > WL and n < len(D_): o = D_[n]; n += 1; o.location = (x + vx * s + r.uniform(-.4, .4), y + vy * s + r.uniform(-.4, .4), z); o.scale = (.03 * sz * 1.0,) * 2 + (.03 * sz * (1 + .42 * abs(vz - 9.8 * s)),)
        for _ in range(3):
            vx, vy, vz = r.uniform(-1, 1), r.uniform(-.6, .6), r.uniform(1.6, 3.8); s = t / 30; z = vz * s - 4.9 * s * s; q = r.uniform(.05, .15)
            if s > 0 and z > WL and m < len(Bt): o = Bt[m]; m += 1; o.location = (x + vx * s, y + vy * s, z); o.scale = (q, q * .8, q * .6); o.rotation_euler = (t * .2 * vx, t * .24, t * .1)
    if GO - 1 < f < F1 + 9:                                                                    # wheels throw ice
        for j in range(60):
            r = random.Random(900 + j); b = GO + (j * 7) % 12 + 12 * ((f - GO - (j * 7) % 12) // 12); s = (f - b) / 30
            if b < GO or s <= 0 or n >= len(D_): continue
            sd_ = r.choice(S1); z = .1 + r.uniform(1, 2.6) * s - 4.9 * s * s
            if z > 0: o = D_[n]; n += 1; o.location = (sd_ * (.68 + r.uniform(0, 1.5) * s), carY(b) + 1.35 + r.uniform(1, 4) * s, z); o.scale = (.022 * r.uniform(.6, 1.6),) * 3
    [setattr(o, 'location', HID) for o in D_[n:] + Bt[m:]]
def cracks(f):
    fr = front(f) - .3
    for o, (pt, k_, z_, (a, b)) in zip(G['crk'], G['cdat']):
        t0, t1 = (24, 62) if a == 0 else (30 + a, 40 + a + 8); n = len(pt); hd = n * min(1, max(0, (f - t0) / (t1 - t0))) ** .8; v = []
        i0 = next((i for i, p in enumerate(pt) if p[1] < fr), n - 1)
        for i, (x, y, w) in enumerate(pt):
            j = min(max(i, i0), max(i0, int(hd))); x, y, w = pt[min(n - 1, j)]; w *= k_ * min(1, max(0, (hd - i) / 6)) if j == i else 0; v += [x - w, y, z_, x + w, y, z_]
        o.data.vertices.foreach_set('co', v); o.data.update(); o.hide_render = hd < 1


# ---------------------------------------------------------------- car, people, belt, scissors
def carM(f): return Matrix.Translation((.02 * sin(f * 2.1) * E_(f, 93, 100), carY(f) - 1.25, heave(f))) @ Matrix.Rotation(D2R(pitch(f)), 4, 'X')
def incar(f, p): return carM(f) @ (V(p) - V((0, -1.25, 0)))
def ex(n, base_, **k): E[n] = dict(E[base_], **k)
ex('d_look', 'shocked', mouth='shout', brow=.10, tilt=-1.1, pupil=(.7, -.5)); ex('d_snip', 'shocked', mouth='teeth', brow=.10, tilt=-1.1, pupil=(-.5, .3)); ex('d_huh', 'shocked', mouth='o', brow=.09, tilt=-.9, pupil=(.2, -.8)); ex('d_scr', 'shocked', mouth='shout', brow=.09, tilt=-1.0, pupil=(0, 0)); ex('d_scr2', 'shocked', mouth='shout', brow=.10, tilt=-1.1, pupil=(.0, .5)); ex('d_side', 'shocked', mouth='wavy', brow=.09, tilt=-1.0, pupil=(-.8, .0)); ex('d_teeth', 'shocked', mouth='teeth', brow=.05, tilt=-.9, pupil=(0, -.2))
ex('p_cut', 'angry', mouth='teeth', brow=.0, tilt=.7, pupil=(-.8, -.5)); ex('p_proud', 'shocked', mouth='smile', brow=.07, tilt=.35, pupil=(-.8, -.2)); ex('p_hear', 'shocked', mouth='line', brow=.07, tilt=-.7, pupil=(-.7, .2)); ex('p_dwn', 'shocked', mouth='o', brow=.09, tilt=-1.0, pupil=(-.3, -.8)); ex('p_scr', 'shocked', mouth='shout', brow=.10, tilt=-1.1, pupil=(0, 0)); ex('p_teeth', 'shocked', mouth='o', brow=.07, tilt=-1.0, pupil=(-.2, .2))
DS, PS_ = V((-.36, .16, .20)), V((1.12, .10, 0.)); PSEAT = V((.40, .20, .02)); JM = (61, 77)
def driver(f, cam):
    b = sin(f * .35); hd = .04 + .010 * b; jl = bump(f, 53, 6); sh = sin(f * 1.7); P_ = incar(f, DS) + V((0, 0, .05 * jl)); wh = E_(f, 84, 93); sl = bump(f, SN + 6, 6)
    Pr = base(KD, hd, lean_side=-2 - 5 * sl + 1.0 * b + 1.2 * sh * wh + 4 * E_(f, 26, 40) * (1 - wh), head_dy=-.02 * jl); up_ = E_(f, SN + 1, SN + 7) * (1 - wh)
    t = {-1: (tri(up_, -.50, -.74), tri(up_, 1.18, 1.62 + .03 * b)), 1: (tri(up_, .44, .70), tri(up_, 1.10, 1.52 - .03 * b))}; ww = {-1: (-.40, 1.36), 1: (.40, 1.36)}
    Pr['arms'] = {s: rch(KD, Pr, 14, s, tri(wh, t[s][0], ww[s][0]), tri(wh, t[s][1], ww[s][1] + .02 * sh), .10, .10) for s in S1}; Pr['hat_up'] = round(.10 * jl + .06 * bump(f, 97, 6), 3); Pr['hat_tilt'] = round(4 * sl + 3 * sh * wh, 1)
    e = 'd_look' if f < SN else 'd_snip' if f < SN + 9 else 'd_huh' if f < 34 else 'd_side' if f < 50 else 'd_scr' if f < 66 else 'd_side' if f < 80 else 'd_scr2' if f < 96 else 'd_teeth' if f < 118 else 'd_scr'; return KD, P_, 14, Pr, e, 0.
def police(f, cam):
    b = sin(f * .30 + 1); j = seg(f, *JM); jp = ease(j); arc = 4 * j * (1 - j); se = incar(f, PSEAT); P_ = PS_.lerp(se, jp) + V((0, -.02, .42 * arc)); an = E_(f, 53, 60) * (1 - E_(f, 61, 64)); fr = bump(f, 52, 6); cut = bump(f, SN, 6); lean = 25 * (1 - E_(f, 20, 36)) + 3 * cut - 6 * an + 10 * arc + 1.0 * b + 1.2 * sin(f * 1.6) * E_(f, 90, 96)
    hd = .05 + .012 * b + .16 * an - .03 * fr; Pr = base(KP, hd, lean_side=lean, head_dy=-.03 * fr)
    if 0 < j < 1: Pr['legs'] = {s: [(s * .16, .34, .20), (s * (.20 + .10 * arc), .72, .05)] for s in S1}
    k = SCI(f, P_, HT[KP] / 2.69, cam); up_ = E_(f, 58, 70); Pr['over'] = ()
    a0 = {s: rch(KP, Pr, 344, s, *k[-s], .10, .08) for s in S1}; a1 = {s: [(s * .30, -.10, .06), (s * (.40 + .04 * sin(f * .8 + s)), -.62, .14)] for s in S1}; a2 = {s: rch(KP, Pr, 344, s, -s * .44, 1.30, .10, .10) for s in S1}; bk = E_(f, 84, 92); Pr['arms'] = {s: B5.mix(bk, B5.mix(up_, a0[s], a1[s]), a2[s]) for s in S1}
    Pr['hat_up'] = round(.26 * E_(f, 52, 60) * (1 - E_(f, 74, 80)) + .05 * bump(f, 97, 6), 3); Pr['hat_tilt'] = round(10 * E_(f, 52, 62) * (1 - E_(f, 74, 80)) + 2 * b, 1)
    e = 'p_cut' if f < SN + 4 else 'p_proud' if f < 27 else 'p_hear' if f < 46 else 'p_dwn' if f < 57 else 'p_scr' if f < 88 else 'p_teeth' if f < 116 else 'p_scr'; return KP, P_, 344, Pr, e, 0.
TS = 58
def POSE(f): q = E_(f, 20, 36); return V((tri(q, .50, .60) + .22 * bump(f, 24, 6), -.02, tri(q, 1.05, 1.72) - .19 * bump(f, 25, 8) + .01 * sin(f * .3))), tri(q, 11, -84)
def SCI(f, P_, D, cam):
    p, tl = POSE(min(f, TS)); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); r = {}
    for b in S1: w = p + Matrix.Rotation(D2R(-tl), 3, 'Y') @ Matrix.Rotation(D2R(opn(f) * b), 3, 'Y') @ (V(G['hc'][b]) * .285); r[b] = ((w - P_).dot(rt) / D, (w.z - P_.z) / D)
    return r
def opn(f): return 10 * (1 - ease(seg(f, 1, SN))) if f <= SN else 9 * E_(f, SN + 6, SN + 18) + 1.5
def belt(f, cam, dr):
    k, P_, ang, Pr, _, _ = dr; D = HT[k] / 2.69; oc = lambda x, y, fr=.10: off_card(P_, D, cam, x, y, fr); A, B = oc(-.36, 1.40), oc(.36, .86); M_ = oc(.10, 1.12, .16); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized()
    def strip(o, pts, w=.040):
        v = []
        for i, p in enumerate(pts): d = pts[min(16, i + 1)] - pts[max(0, i - 1)]; q = d.cross(n); q = q.normalized() * w if q.length > 1e-6 else V((0, 0, w)); v += [*(p - q), *(p + q)]
        o.data.vertices.foreach_set('co', v); o.data.update()
    bez = lambda a, c, b: [a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t for t in np.linspace(0, 1, 17)]
    if f < SN: pull = .05 * seg(f, 0, SN); M2 = M_ + V((.06 * seg(f, 0, SN), 0, .0)); strip(G['blt'][0], bez(A, (A + M2) / 2, M2)); strip(G['blt'][1], bez(M2, (M2 + B) / 2, B)); return
    t = f - SN; w = E_(t, 0, 6); dn = E_(t, 9, 20); ck = oc(-.36, 1.98, .14); hg = oc(-.44 + .05 * sin(f * .4) * math.exp(-t / 40), 1.02, .12); e1 = M_.lerp(ck, w).lerp(hg, dn); c1 = ((A + e1) / 2).lerp(oc(-.72, 1.80, .16), bump(t, 6, 8)); strip(G['blt'][0], bez(A, c1, e1))
    e2 = M_.lerp(oc(.40 + .08 * sin(t * .5) * math.exp(-t / 12), .74, .14), E_(t, 0, 10)); strip(G['blt'][1], bez(e2, (e2 + B) / 2 + V((.08 * bump(t, 5, 7), 0, .05)), B))
def scissors(f, cam, po):
    s = G['sci']; p, tl = POSE(min(f, TS))
    if f < TS: s.location = p; s.rotation_euler = (0, D2R(-tl), 0)
    else: u = min(1, (f - TS) / 24); s.location = (tri(u, p.x, 3.5), tri(min(1, u * 7), p.y, .45) + .45 * u, tri(u, p.z, .40) + 4.8 * u * (1 - u)); s.rotation_euler = (.5 * u, D2R(-tl) + 5.6 * u, .3 * u)
    for b in G['bl']: b.rotation_euler = (0, D2R(opn(f) * b['blade']), 0)
def apply_k(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['sea'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); G['fill'].location = (cam.x - 1.4, cam.y - 2, 4.4); G['car'].matrix_world = carM(f); bpy.context.view_layer.update()
    splash(f, slabs(f)); cracks(f); signs(f); d, p = driver(f, cam), police(f, cam); belt(f, cam, d); scissors(f, cam, p); people([p, d], cam)


if __name__ == '__main__': run('K', 'ik_set', build_k, apply_k, PT, F0, F1)

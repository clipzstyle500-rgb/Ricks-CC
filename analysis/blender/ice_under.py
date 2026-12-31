#!/usr/bin/env python3
"""Ice road video (UK), shot 11 (take O): cut through the frozen sea. The happy driver on top with his tea, the big wave under the ice pushes the road up, the fat seal surfs on it.
python ice_under.py --take O --frames 0 [--scale] [--samples] [--new]   -> $GTFR/O0000.png
Models (Sketchfab, CC Attribution): car as in ice_hook.py; "Spotted Harbor Seal" by c4rn4g3; "School of Herring" by radiator; "Cup and Saucer" by stealth86; "Snowy Pine Tree" by keatura. Ice, water, wave: own."""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'O']
import ice_hook as IH
from ice_hook import *
import bmesh, water_real as WR_
AH.S_.update(seal='eff1b6181eca4a8aaca2cb0a19a1df38', herr='9805dabc1d3f4cc1a09367fb5afad980', cup='c87d04d6099340f1851360a5ba22b3dd')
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
SEAL = (.36, -1.66, 1.48)                                                               # x, y, size
TZ = -2.05                                                                                 # height of the water in front of the wave
def seal():
    """real harbour seal scan lying on its side as if in a bath, wet"""
    for n, m in AH.load(AH.S_['seal']):
        if n.startswith('Ico'): continue
        o = AH.put(m); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
        for q in m.materials:
            for nd in q.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    for i, v in (('Roughness', .34), ('Metallic', 0), ('Coat Weight', .35), ('Coat Roughness', .12)):
                        for l in list(nd.inputs[i].links): q.node_tree.links.remove(l)
                        nd.inputs[i].default_value = v
def herring(rr):
    """a school of real herring: the fish of the model (parts that sit together), set out again by us"""
    L_ = [(n, m) for n, m in AH.load(AH.S_['herr']) if not n.startswith('Ico')]; B_ = [(n, m) for n, m in L_ if 'body' in m.materials[0].name]; fish = []
    cen = lambda m: sum((v.co for v in m.vertices), V()) / len(m.vertices)
    for n, m in B_[:5]:
        c = cen(m); P_ = np.array([v.co for v in m.vertices]); d = V(np.linalg.svd(P_ - P_.mean(0), full_matrices=False)[2][0]); own = [q for k, q in L_ if q is m or ('body' not in q.materials[0].name and min(B_, key=lambda t: (cen(t[1]) - cen(q)).length)[1] is m and (cen(q) - c).length < .13)]; ey = [cen(q) for q in own if 'cornea' in q.materials[0].name]
        if ey and (ey[0] - c).dot(d) < 0: d = -d
        fish.append((own, c, d, max(P_ @ np.array(d)) - min(P_ @ np.array(d))))
    print('herring', len(B_), len(fish)); k = 0
    for x, y, z, l in ((-1.25, -2.0, -2.86, .74), (-.45, -2.0, -3.12, .66), (.30, -2.0, -2.78, .60), (.80, -2.0, -3.16, .68), (1.42, -2.0, -2.76, .58), (-1.30, -2.0, -3.42, .56), (.15, -2.0, -3.50, .50), (1.55, -2.0, -3.45, .54)):
        own, c, d, L0 = fish[k % len(fish)]; k += 1; e = Matrix.Rotation(D2R(rr.uniform(-14, 14)), 4, 'Z') @ Matrix.Rotation(D2R(rr.uniform(-8, 8)), 4, 'Y') @ Matrix.Rotation(-math.atan2(d.y, d.x), 4, 'Z')
        for q in own: AH.put(q.copy(), Matrix.Translation((x, y, z)) @ Matrix.Scale(l / L0, 4) @ e @ Matrix.Translation(-c))
def icewall():
    """cut face of the ice: clear and cloudy layers, thin white cracks inside"""
    m = bpy.data.materials.new('cut'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.2); L(g.outputs['Position'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .68; n.inputs['Distortion'].default_value = .8; L(mp.outputs[0], n.inputs['Vector']); r = N('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position = .34; q[0].color = (.012, .15, .22, 1); q[1].position = .72; q[1].color = (.62, .82, .86, 1); x = q.new(.52); x.color = (.09, .40, .47, 1); L(n.outputs[0], r.inputs[0])
    ad = N('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.35, .35, .35); L(n.outputs['Color'], ad.inputs[0]); L(g.outputs['Position'], ad.inputs[2]); v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 2.7; L(ad.outputs[0], v.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .0; mr.inputs['From Max'].default_value = .035; mr.inputs['To Min'].default_value = .85; mr.inputs['To Max'].default_value = 0; L(v.outputs[0], mr.inputs[0]); k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.80, .92, .94, 1); L(mr.outputs[0], k.inputs[0]); L(r.outputs[0], k.inputs[6]); L(k.outputs[2], b.inputs['Base Color']); L(k.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .22; b.inputs['Roughness'].default_value = .16; bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .7; bu.inputs['Distance'].default_value = .05; L(n.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def caust(m, k):
    """moving light net from the water above, seen on the sea bed"""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); g = N('ShaderNodeNewGeometry'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.; L(g.outputs['Position'], n.inputs['Vector']); a = N('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.9, .9, .9); L(n.outputs['Color'], a.inputs[0]); L(g.outputs['Position'], a.inputs[2]); v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 3.2; L(a.outputs[0], v.inputs['Vector']); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = 0; r.inputs['From Max'].default_value = .22; r.inputs['To Min'].default_value = k; r.inputs['To Max'].default_value = 0; L(v.outputs[0], r.inputs[0]); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], s.inputs[0]); q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.use_clamp = True; L(r.outputs[0], q.inputs[0]); L(s.outputs['Z'], q.inputs[1]); b.inputs['Emission Color'].default_value = (.45, 1., .92, 1); L(q.outputs[0], b.inputs['Emission Strength'])
def under():
    """the water below the line: see-through, darker and bluer with depth; a thin bright line where water meets the glass"""
    m = bpy.data.materials.new('glw'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (.008, .24, .36, 1); e.inputs[1].default_value = 1.; t = N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.74, .97, .98, 1); x = N('ShaderNodeMixShader'); g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = TZ - .1; r.inputs['From Max'].default_value = TZ - 1.1; r.inputs['To Min'].default_value = .05; r.inputs['To Max'].default_value = .22; L(s.outputs['Z'], r.inputs[0]); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
def rock(x, y, z, r, m):
    import mathutils.noise as MN
    o = ball((0, 0, 0), r, m, (1, 1, 1), 40)
    for v in o.data.vertices: p = v.co / max(1e-6, v.co.length); q = p + V((x * 3, y * 3, 0)); k = 1 + .55 * MN.noise(q * 1.3) + .22 * MN.noise(q * 3.1) + .08 * MN.noise(q * 7); v.co = V((p.x * 1.25, p.y, p.z * .85)) * k * v.co.length
    o.location = (x, y, z)
def build_o():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(11); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; skyworld(sc)
    ice, sd, snow = icemat('ice'), icemat('icesd', True), BS.tex_mat('snw', 'noise', (.70, .74, .86), (.92, .92, .96), scale=5, bump=.3)
    wp(Z.grid('icb', -14, 14, YC, 44, 260, 60, hump, ice)); [wp(Z.grid('icb', *q, 0 + 44 * 0 + YC, 120, 10, 40, lambda x, y: 0., ice)) for q in ((-90, -14), (14, 90))]; wp(Z.grid('icb', -14, 14, 44, 120, 10, 10, lambda x, y: 0., ice)); Z.grid('icu', -14, 14, YC, 40, 260, 30, lambda x, y: hump(x, y) - TH, sd)
    # cut face of the ice: light blue, layers, bubbles, cracks where it bends
    xs = np.linspace(-14, 14, 900); wn_ = np.convolve(np.random.default_rng(5).normal(size=961), np.hanning(26) / 5, 'same'); wob = lambda x: float(.055 * np.interp(x, np.linspace(-15, 15, 961), wn_)); cf = icewall(); mesh('cutf', [c for x in xs for c in ((x, YC, hump(x)), (x, YC - .02, hump(x) - TH + wob(x)))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(899)], cf); wl = flat('wln', (.80, .88, .92), .5); sweep('top', [(float(x), YC - .015, hump(x) + .012) for x in np.linspace(-6, 6, 160)], .024, wl, 6)
    dkc = flat('crk', (.004, .05, .09), .4)
    for x0, l in ((-.95, 1), (-.45, .8), (.05, 1.0), (.55, .85), (.98, .6)):
        r2 = random.Random(int(x0 * 100)); pt = [(x0 + r2.uniform(-.05, .05) * (i > 0) + (x0 - ICX) * .12 * i / 6, YC - .03, hump(x0) + .01 - TH * l * i / 6) for i in range(7)]; mesh('ck', [c for i, (a, y, z) in enumerate(pt) for c in ((a - .011 * (1 - i / 6.5), y, z), (a + .011 * (1 - i / 6.5), y, z))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], dkc)
    for _ in range(220): x = rr.uniform(-3.2, 3.2); ball((x, YC - .012, hump(x) - rr.uniform(.05, TH - .04)), rr.uniform(.003, .009), wl, (1, .4, 1), 8)
    for s in (0,): Z.grid('bnk', -14, 14, 1.9, 3.3, 300, 14, lambda x, y: hump(x, y) + max(-.02, .34 * math.sin(pi * (y - 1.9) / 1.4) * (.75 + .3 * sin(x * 1.3) + .22 * sin(x * 3.1 + 2 * y) + .1 * sin(x * 7))), snow)
    pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.12)
    for x in (-5.6, -2.05, 1.75, 5.4): z = hump(x, 2.4); box((x, 2.4, z + .95), (.055, .055, 1.9), pw); mesh('flg', [(x + .03, 2.39, z + 1.88), (x + .62, 2.34, z + 1.80), (x + .60, 2.43, z + 1.42), (x + .03, 2.39, z + 1.48)], [(0, 1, 2, 3)], of)
    IH.coast(rr, snow)
    # ---- under water
    Z.grid('dp', -30, 30, 0, 1, 2, 2, lambda x, y: 0., deepmat()); o = bpy.data.objects[-1] if False else [q for q in bpy.data.objects if q.name.startswith('dp')][-1]; o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 0, 9), (0, -14, 0, .0), (0, 0, 0, 1)))) ; o.visible_shadow = False
    sand = P('snd', 'coast_sand_rocks_02', 1.6, (1.0, 1.25, 1.15), 1.0); Z.grid('snd', -8, 8, YC, 8, 160, 90, lambda x, y: -4.32 + .10 * sin(x * 1.1 + y * .5) + .06 * sin(x * 2.7 - y) + .05 * y, sand); rk = P('rck', 'seaside_rock', 1.1, (1.25, 1.35, 1.25), 1.0); caust(sand, .055); caust(rk, .05)
    for x, y, r in ((-1.35, -1.75, .40), (-1.9, -.9, .70), (.05, -.9, .42), (1.25, -1.8, .34), (1.75, -.9, .62), (.7, .3, .6), (-.35, -1.95, .20), (.62, -2.0, .17), (-.75, -2.05, .11), (1.75, -2.1, .15), (.30, -2.1, .09), (-1.75, -2.15, .14)): rock(x, y, -4.32 + r * .25, r, rk)
    herring(rr); M_ = Matrix.Translation((.10, .30, TZ)) @ Matrix.Rotation(D2R(-40), 4, 'Z'); ob = WR_.wave_real(H=2.08, L_=11, curl=(-.7, 2.5), peak=.2, M=M_, cut=YC)
    W_ = np.array([v.co for v in ob[0].data.vertices]); near = W_[np.abs(W_[:, 1] - YC) < .035]; xs_ = np.linspace(-3.4, 3.4, 260); zs_ = np.array([near[np.abs(near[:, 0] - x) < .05][:, 2].max() if (np.abs(near[:, 0] - x) < .05).any() else TZ for x in xs_]); zs_ = np.convolve(np.pad(zs_, 3, 'edge'), np.ones(7) / 7, 'valid'); o = mesh('glw', [c for x, z in zip(xs_, zs_) for c in ((float(x), YC, float(z)), (float(x), YC, -5.))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(259)], under()); o.visible_shadow = False
    sweep('men', [(float(x), YC - .004, float(z) - .004) for x, z in zip(xs_, zs_)], .005, flat('men', (.45, .80, .80), .15, emit=.12), 6)
    # ---- actors
    IH.car(); G['cup'] = grp('cup', made(lambda: [AH.put(m) for n, m in AH.load(AH.S_['cup'])])); ball((0, 0, .098), .058, flat('tea', (.42, .15, .03), .15), (1, 1, .06), 24).parent = G['cup']; G['seal'] = grp('seal', made(seal)); bpy.context.view_layer.update(); wo = ob[0]; dg = bpy.context.evaluated_depsgraph_get()
    def zf(x, y): h_ = wo.ray_cast(V((x, y, TZ + .9)), V((0, 0, -1)), depsgraph=dg); return h_[1].z if h_[0] else TZ
    sx, sy, ss = SEAL; zl, zr = zf(sx - .75, sy + .05), zf(sx + .75, sy - .05); G['seal']['z'] = (zl + zr) / 2; G['seal']['a'] = math.atan2(zr - zl, 1.5); print('sea at the seal', round(zl, 2), round(zr, 2)); WR_.body_foam(wo, sx - .02, sy, .90 * ss, .27 * ss, -.08); WR_.splash(sx + .5 * ss, sy - .02, zf, .42 * ss, .26 * ss, -.10, 900, bpy.data.materials['spray'])
    s = bpy.data.lights.new('sun', 'SUN'); s.energy = 3.4; s.angle = .03; s.color = (1, .62, .34); o = bpy.data.objects.new('sun', s); o.visible_glossy = False; bpy.context.collection.objects.link(o); o.rotation_euler = V((.42, -1, -.40)).to_track_quat('-Z', 'Y').to_euler(); s = bpy.data.lights.new('key', 'SUN'); s.energy = 2.2; s.angle = .4; s.color = (1, .90, .82); o = bpy.data.objects.new('key', s); bpy.context.collection.objects.link(o); o.rotation_euler = V((.45, 1, -.55)).to_track_quat('-Z', 'Y').to_euler()
    for n, e, sz, c, l, t in (('fill', 90, 5, (1, .86, .72), (-1.5, -8, 4.4), (0, 0, .8)), ('aq', 130, 4, (.55, .95, 1), (1.5, -7.5, -1.2), (.3, 0, -2.4)), ('sea', 230, 3., (.55, .95, 1), (-.4, -4.8, -3.0), (0, -1, -4.0))): ar = bpy.data.lights.new(n, 'AREA'); ar.energy = e; ar.size = sz; ar.color = c; o = bpy.data.objects.new(n, ar); bpy.context.collection.objects.link(o); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler(); G[n] = o
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 11
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc
ex('u_happy', 'shocked', mouth='smile', brow=.07, tilt=-.3, pupil=(.75, .25))
RZ = 30                                                                                    # the car's nose points to the right and to us
def carW(f): return Matrix.Translation((ICX + .05, -.62, hump(ICX) - .035 + .008 * sin(f * 1.3))) @ Matrix.Rotation(D2R(RZ), 4, 'Z') @ Matrix.Translation((0, -.05, 0))
def apply_o(sc, f):
    cam = set_cam(PT, f); M4 = carW(f); G['car'].matrix_world = M4 @ Matrix.Translation((0, -1.25, 0)); b = sin(f * .3); P_ = M4 @ V((-.36, .16, .30)); Pr = base(KD, .04 + .01 * b, lean_side=-2 + b); Pr['arms'] = {-1: rch(KD, Pr, 18, -1, -.30, .95, .12, .10), 1: rch(KD, Pr, 18, 1, .80, 1.78, .10, .08)}; Pr['hat_up'] = 0; Pr['hat_tilt'] = 0
    people([(KD, P_, 18, Pr, 'u_happy', 0.)], cam); h = off_card(P_, HT[KD] / 2.69, cam, .87, 1.78, .13); g = G['cup']; g.location = h + V((.03, 0, -.02)); g.scale = (1.9,) * 3; g.rotation_euler = (0, 0, D2R(180))
    s = G['seal']; s.location = (SEAL[0], SEAL[1], s['z'] + .13 * SEAL[2]); s.scale = (SEAL[2],) * 3; s.rotation_euler = (D2R(8), -s['a'] * .15 + D2R(1), D2R(-6))
if __name__ == '__main__': run('O', 'io_set', build_o, apply_o, PT, F0, F1)

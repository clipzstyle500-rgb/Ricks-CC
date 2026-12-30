#!/usr/bin/env python3
"""Penguin general video, takes A + B: shots 1-6 (0-11.14 s). Look = penguin_square.py. One set: parade square, pool with a wet rock slide behind it, castle.
A, frames 0-250: medal > our soldier > down to the penguin > the Commander shouts > round the wet penguin to its eye
B, frames 236-346: belly slide into the pool > out on the steps > between two rows of saluting guards
python penguin_anim.py [--take B] --frames 0,60 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/A0000.png"""
import zebra_kit as ZK
from zebra_kit import *
import penguin_square as PQ, penguin_kit as PK, penguin_cast
VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rio_clips/voice/penguin_general_dialogue.mp3'); TAKE = opt('--take', 'A'); RR.HK[0] = 1.42 if RR.HK[0] < 1.42 else RR.HK[0]
KS, KB = 'pg_soldier', 'pg_boss'; HT.update({KS: 1.86, KB: 1.80, 'pg_g0': 1.72, 'pg_g1': 1.94, 'pg_g2': 1.62, 'pg_g3': 1.80, 'pg_g4': 1.84, 'pg_g5': 1.78, 'pg_g6': 1.88, 'pg_g7': 1.64})
for k_, h_ in HT.items(): B5.SPEC[k_] = k_; T.DM[k_] = h_ / 2.69; T.H[k_] = h_
from PIL import Image as _I
import cv2 as _cv; _rot = _I.Image.rotate; _cv.setNumThreads(2)
def fast_rotate(im, angle, resample=0, expand=0, center=None, **k):
    """Same turn as PIL, about ten times faster (cv2)."""
    if im.mode != 'RGBA' or expand or k or im.width < 500: return _rot(im, angle, resample=resample, expand=expand, center=center, **k)
    c = center or (im.width / 2, im.height / 2); a = np.asarray(im.convert('RGBa')); m = _cv.getRotationMatrix2D((c[0] - .5, c[1] - .5), angle, 1); o = _cv.warpAffine(a, m, (im.width, im.height), flags=_cv.INTER_CUBIC, borderMode=_cv.BORDER_CONSTANT); o[..., :3] = np.minimum(o[..., :3], o[..., 3:]); return _I.frombuffer('RGBa', im.size, o.tobytes(), 'raw', 'RGBa', 0, 1).convert('RGBA')
_I.Image.rotate = fast_rotate
WZ, YE, YF_ = -.14, 2.72, 6.05                                                            # water level, front and back edge of the pool
def hz(x, y): return PQ.hz(x, y) - 1.9 * PQ.ss(6.4, 5.2, abs(x)) * PQ.ss(1.9, 2.9, y) * PQ.ss(10.8, 9.6, y)
def sz(y): return -.42 + 1.86 * ease(seg(y, 5.3, 8.5))                                     # the wet slide
PX, PY, PH = .06, -1.15, 1.05


def tint(n, m, rough):
    m = m.copy(); m.name = n; bs = next(b for b in m.node_tree.nodes if b.type == 'BSDF_PRINCIPLED')
    for l in list(bs.inputs['Roughness'].links): m.node_tree.links.remove(l)
    bs.inputs['Roughness'].default_value = rough; return m
def water():
    m = bpy.data.materials.new('wat'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .05; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.name = 'WMAP'; mp.inputs['Scale'].default_value = (1, 1.6, 1); L(g.outputs['Position'], mp.inputs[0]); t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.6; t.inputs['Detail'].default_value = 3; L(mp.outputs[0], t.inputs['Vector'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .10; L(t.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); v = N('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = 2.4; L(mp.outputs[0], v.inputs['Vector']); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .25; e[0].color = (.008, .10, .22, 1); e[1].position = .75; e[1].color = (.045, .33, .44, 1); L(v.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); return m
def build():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(3); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats']()
    W.grid('gr', -80, 80, -9, 130, 190, 230, lambda x, y: hz(x, y) - .06, BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1))
    cob = P('cob', 'cobblestone_floor_08', 1.25, (1.0, .86, .70), 1.0); pav = P('pvb', 'stone_tiles_02', 1.3, (1.0, .84, .64), 1.0); wl = P('wal', 'stone_tiles_02', .8, (1.0, .80, .58), 1.0); W.grid('sq', -9, 9, -9, YE, 60, 60, lambda x, y: 0., cob)
    crp, crg = BS.tex_mat('crp', 'noise', (.010, .045, .20), (.016, .070, .27), scale=60, bump=.35), flat('crg', (.80, .46, .08), .5); cz_ = lambda x, y: .014 + .004 * sin(y * 5 + x * 2); Z.grid('crp', -.98, .98, -8, 2.25, 40, 160, cz_, crp)
    for s_ in S1:
        for x0, w_ in ((.86, .055), (.77, .018)): Z.grid('crg', s_ * x0 - w_, s_ * x0 + w_, -8, 2.25, 4, 160, lambda x, y: cz_(x, y) + .005, crg)
    Z.grid('crg', -.98, .98, 2.17, 2.25, 40, 3, lambda x, y: cz_(x, y) + .006, crg)
    for s in S1:
        for y in (-2.9,): box((s * 4.3, y, .008), (6.4, .30, .03), pav)
    ptm = [flat('ptl%d' % i, c, .6) for i, c in enumerate(((.88, .84, .76), (.92, .50, .04), (.90, .36, .42)))]
    for i in range(170):
        y_ = rr.uniform(-4.3, 2.0); x_ = rr.uniform(-2.6, 2.6); a_, l_ = rr.uniform(0, 6.28), rr.uniform(.026, .044); z_ = .024 if abs(x_) < 1 else .03; ca, sa = cos(a_), sin(a_); mesh('ptl', [(x_ + ca * u * l_ - sa * v_ * l_, y_ + sa * u * l_ + ca * v_ * l_, z_ + h_ * l_) for u, v_, h_ in ((-1, 0, .5), (-.3, .55, .1), (.6, .5, .3), (1, 0, .7), (.6, -.5, .3), (-.3, -.55, .1))], [(0, 1, 2, 3, 4, 5)], ptm[i % 3])
    # ---- castle
    seen = set(); AH.LIB['castle'] = AH.load(S_['castle'])
    for _, m in AH.LIB['castle']:
        for t in m.materials:
            if not t or t.name in seen: continue
            seen.add(t.name); bs = next((n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); l = bs.inputs['Base Color'].links if bs else None
            if l: mu = t.node_tree.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (.86, .62, .40, 1); s_ = l[0].from_socket; t.node_tree.links.new(s_, mu.inputs[6]); t.node_tree.links.new(mu.outputs[2], bs.inputs['Base Color'])
    AH.place('castle', 19.5, -1.0, 44, PQ.hz(-1, 34) - .5, 200)
    # ---- pool: rim, steps, water, slide, rocks
    wt = water(); Z.grid('wat', -5.6, 5.6, YE - .02, 7.0, 50, 40, lambda x, y: WZ, wt); box((0, YE + .10, -.10), (3.0, .34, .12), pav); box((0, YE + .34, -.30), (2.7, .34, .30), pav); box((0, YE - .06, -.03), (3.4, .30, .09), pav)
    for s in S1: box((s * 4.7, YE + .05, .30), (6.0, .42, .84), wl); box((s * 4.7, YE + .05, .75), (6.1, .56, .10), pav); box((s * 1.80, YE + .05, .45), (.50, .50, 1.14), wl); box((s * 1.80, YE + .05, 1.06), (.62, .62, .10), pav); ball((s * 1.80, YE + .05, 1.29), .21, pav, seg=24)
    rk = P('rok', 'rock_face_03', 1.6, (.94, .78, .62), 1.0); wr = tint('wrk', P('wrk0', 'rock_face_03', 1.1, (.66, .56, .50), .7), .12); nz = lambda x, y: .05 * sin(x * 5.1 + y * 2) * sin(y * 3.7 + x) + .03 * sin(x * 11 + 2)
    Z.grid('sli', -1.15, 1.15, 5.2, 10.2, 60, 110, lambda x, y: sz(y) + nz(x, y) * (.25 + .75 * PQ.ss(.7, 1.1, abs(x))) + .06 * PQ.ss(.7, 1.0, abs(x)), wr); wsh = water(); wsh.name = 'wsh'; wsh.node_tree.nodes['WMAP'].inputs['Scale'].default_value = (3.2, .8, 1); _e = next(n for n in wsh.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; _e[0].color = (.04, .26, .36, 1); _e[1].position = .60; _e[1].color = (.14, .46, .56, 1); _x = _e.new(.80); _x.color = (.78, .90, .93, 1); Z.grid('wsh', -.62, .62, 5.2, 9.0, 40, 120, lambda x, y: sz(y) + nz(x, y) * (.25 + .75 * PQ.ss(.7, 1.1, abs(x))) + .022 + .010 * sin(y * 9 + 3 * sin(x * 7)) - .10 * PQ.ss(.40 + .10 * sin(y * 2.3) + .05 * sin(y * 6.1), .60 + .10 * sin(y * 2.3), abs(x)) - .10 * PQ.ss(8.3, 9.0, y), wsh)
    def rock(x, y, r, h_):
        n, v = 22, []; hs = [-.9, .3 * h_, .62 * h_, .9 * h_, h_]; rs = [1.18, 1.10, 1.02, .97, .80]; of = [rr.uniform(-.12, .12) for _ in range(n)]
        for z, k_ in zip(hs, rs): v += [(x + r * (k_ + of[i] + rr.uniform(-.04, .04)) * cos(6.2832 * i / n), y + r * (k_ + of[i] + rr.uniform(-.04, .04)) * sin(6.2832 * i / n), z) for i in range(n)]
        v.append((x, y, h_ + .01)); mesh('rock', v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], rk)
    for x, y, r, h_ in ((-1.32, 5.75, .42, .10), (1.34, 5.7, .44, .16), (-1.36, 6.55, .48, .62), (1.38, 6.5, .48, .50), (-1.44, 7.35, .52, 1.18), (1.42, 7.3, .50, 1.05), (-1.42, 8.2, .52, 1.56), (1.46, 8.15, .54, 1.62), (-1.40, 9.1, .50, 1.62), (1.42, 9.0, .52, 1.56), (-2.2, 6.6, .62, .55), (2.2, 6.5, .60, .42), (-2.35, 7.9, .85, 1.45), (2.35, 7.8, .80, 1.25), (-3.1, 7.0, .85, .9), (3.0, 7.2, .9, 1.0), (-3.2, 8.6, 1.0, 1.9), (3.3, 8.8, 1.1, 1.7), (-4.6, 7.4, 1.1, .8), (4.6, 7.6, 1.1, .9), (-5.4, 5.6, .9, .6), (5.4, 5.4, .9, .7), (-5.5, 3.9, .8, .4), (5.5, 3.8, .8, .5), (-1.2, 9.9, .8, 1.35), (1.2, 10.0, .8, 1.35), (0, 10.5, .9, 1.38), (-2.4, 10.1, .9, 1.5), (2.5, 10.2, .9, 1.4)): rock(x, y, r, h_)
    # ---- trees, grass, flowers
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(-6.6, 11.8, hz(-6.6, 11.8) - .1, 10, 1.7), (6.9, 12.2, hz(6.9, 12.2) - .1, 80, 1.75), (-9.6, 15.5, hz(-9.6, 15.5), 60, 1.9), (10.4, 17, hz(10, 17), 130, 1.9), (-3.6, 17.5, hz(-3.6, 17), 200, 1.0), (4.9, 17.5, hz(4.9, 17), 250, 1.05)] + [(rr.uniform(-60, 60), rr.uniform(62, 90), hz(0, 70) - .2, 50 * i, rr.uniform(1.0, 1.7)) for i in range(30)])
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.17, .35, .03), (.36, .42, .06)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 460, .42, .42, .05, .17, s, gm[s])) for s in range(2)]; PL = [[], []]
    for y in np.arange(9.6, 27, .55):
        for x in np.arange(-.5 * (y + 6) - .5, .5 * (y + 6) + .5, .6):
            x_, y_ = x + rr.uniform(-.25, .25), y + rr.uniform(-.25, .25)
            if hz(x_, y_) < PQ.hz(x_, y_) - .02: continue
            PL[rr.random() < .25].append((x_, y_, hz(x_, y_) - .05, rr.uniform(0, 360), rr.uniform(.9, 1.4)))
    for p, l in zip(pr, PL): dup(p, l)
    fc = [flat('flw%d' % i, c, .6) for i, c in enumerate(((.93, .90, .84), (.95, .62, .05), (.80, .05, .10), (.45, .10, .55)))]; tub = P('tub', 'wood_planks', .4, (.72, .42, .22), .8); lf = [Q.leafmat('lf%d' % i, c, .4, .45) for i, c in enumerate(((.10, .28, .03), (.17, .38, .04)))]
    def flowers_(x, y, z, w, d, n, c):
        for _ in range(n): a, b, h_ = x + rr.uniform(-w, w), y + rr.uniform(-d, d), z + rr.uniform(.06, .26); [ball((a + .030 * cos(t), b + .030 * sin(t), h_), .024, fc[c], (1, 1, .55), 7) for t in np.arange(0, 6.2, 1.257)]; ball((a, b, h_ + .010), .017, fc[1 if c != 1 else 0], seg=7)
        for _ in range(n * 3): a, b, h_ = x + rr.uniform(-w, w), y + rr.uniform(-d, d), z + rr.uniform(-.02, .18); t = rr.uniform(0, 6.28); ln = .075; mesh('lfq', [(a, b, h_), (a + ln * cos(t + .4), b + ln * sin(t + .4), h_ + .04), (a + 1.9 * ln * cos(t), b + 1.9 * ln * sin(t), h_ + .03), (a + ln * cos(t - .4), b + ln * sin(t - .4), h_ + .04)], [(0, 1, 2, 3)], lf[_ % 2])
    for i, x in enumerate((-3.35, -2.5, 2.55, 3.4)): box((x, YE + .02, .90), (.74, .30, .20), tub); flowers_(x, YE + .02, 1.00, .32, .12, 12, (2, 1, 3, 2)[i])
    # ---- penguins: the hero, three friends; one medal
    g = PK.General(cape=False, hat=False, medals=0); s_ = g.skin(80, 0, .6); G['mp'] = tuple(s_); G['pg'] = g.live(PH); G['fr'] = [PK.General(cape=False, hat=False, medals=0).live(h_) for h_ in (.96, 1.0, .92)]
    gold, blu, cre = PK.mat('cp_gold', (.90, .52, .10), .28, .9), flat('rbb', (.03, .12, .46), .7), flat('rbc', (.92, .88, .80), .7)
    def medal():
        for x0, x1, m in ((-.028, -.010, blu), (-.010, .010, cre), (.010, .028, blu)): mesh('rbn', [(x0, 0, .02), (x1, 0, .02), (x1 * .8, -.004, -.10), (x0 * .8, -.004, -.10)], [(0, 1, 2, 3)], m)
        r_ = .078; n = 64; prf = [(r_, .006), (r_, -.006), (r_ * .94, -.012), (r_ * .86, -.012), (r_ * .82, -.007), (0, -.007)]; vs = []; c = V((0, 0, -.175))
        for a, y in prf[:-1]: vs += [c + V((a * cos(6.2832 * i / n), y, a * sin(6.2832 * i / n))) for i in range(n)]
        vs.append(c + V((0, -.007, 0))); k = len(prf) - 1; mesh('mdl', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n) for i in range(n)], gold)
        st = [c + V((r_ * (.70 if i % 2 == 0 else .30) * sin(pi * i / 5), -.008, r_ * (.70 if i % 2 == 0 else .30) * cos(pi * i / 5))) for i in range(10)] + [c + V((0, -.024, 0))]; mesh('mst', st, [(i, (i + 1) % 10, 10) for i in range(10)], gold); sweep('mrg', [c + V((.016 * cos(a), 0, .088 + .016 * sin(a))) for a in np.linspace(0, 6.28, 16)], .0045, gold, 8); box((0, 0, .018), (.066, .012, .012), gold)
    G['med'] = grp('med', made(medal))
    # ---- water drops, rings, foot marks, cobweb, spider
    dm = bpy.data.materials.new('drpw'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .86, .96, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Emission Color'].default_value = (.5, .8, .95, 1); b.inputs['Emission Strength'].default_value = .18
    G['dr'] = [ball(HID[:], .02, dm, seg=10) for _ in range(420)]; fo = flat('fom', (.90, .96, .98), .4); G['rg'] = []
    for i in range(14):
        n = 60; R0 = [1 + .05 * sin(3 * 6.2832 * j / n + i) + .03 * sin(7 * 6.2832 * j / n + 2 * i) for j in range(n)]; W0 = [.07 + .05 * sin(4 * 6.2832 * j / n + i) + .03 * sin(11 * 6.2832 * j / n + i) for j in range(n)]; o = mesh('rng', [(r_ * cos(6.2832 * j / n), r_ * sin(6.2832 * j / n), 0) for k_ in (0, 1) for j, r_ in ((j, R0[j] - k_ * W0[j]) for j in range(n))], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], fo); G['rg'].append(grp('rng', [o]))
    wm = flat('wmk', (.004, .012, .045), .10); G['mk'] = [grp('wmk', [ball((0, 0, 0), 1, wm, (.055, .075, .002), 14)] + [ball((x, -.075, 0), 1, wm, (.018, .040, .002), 10) for x in (-.035, 0, .035)]) for _ in range(26)]
    def crv(n, k, r, m): c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 1; [c.splines.new('POLY').points.add(8) for _ in range(k)]; c.materials.append(m); o = bpy.data.objects.new(n, c); bpy.context.collection.objects.link(o); return o
    G['web'] = crv('web', 11, .0036, flat('webm', (.95, .95, .97), .5, emit=.35)); bk = flat('spb', (.02, .015, .02), .3); wh = flat('spw', (.95, .95, .92), .3); G['spd'] = grp('spd', made(lambda: ([ball((0, 0, 0), .026, bk, (1, 1, 1.1), 16)] + [ball((x, -.022, .008), .009, wh, seg=10) for x in (-.010, .010)] + [ball((x, -.030, .007), .004, bk, seg=8) for x in (-.010, .010)] + [sweep('spl', [(s * .02, 0, .0), (s * .05, 0, .02 + .012 * i), (s * .062, 0, -.02 + .012 * i)], .003, bk, 5) for s in S1 for i in (-1, 0, 1)])))
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 60; ar.size = 5; ar.color = (1, .88, .70); G['fill'] = o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.4); o.rotation_euler = (V((0, 1.2, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 9
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc


# ------------------------------------------------------------------ camera
def cam_keys(rows, F0, F1):
    """rows = (frame, centre x, centre z, WIDTH of the picture at the person in metres, y of the person, camera x, camera z, roll). Zoom = change of WIDTH, half by moving, half by the lens."""
    a = np.array(rows, float); S_ = CubicSpline(a[:, 0], np.column_stack([a[:, 1], a[:, 2], np.log(a[:, 3]), a[:, 4:]]), bc_type='natural'); out = []
    for f in range(F0 - 9, F1 + 9):
        cx, cz, lw, y, kx, kz, ro = [float(v) for v in S_(f)]; late = min(1., max(0., (f - 205) / 40)); late = late * late * (3 - 2 * late) if F0 == 0 else 0.; w = math.exp(lw) * (1 + .16 * late); cz += .05 * late; L = float(np.clip((1.75 / w) ** .55, .70, 1.75)); d = w * L / .723; cy = y - math.sqrt(max(.04, d * d - (kx - cx) ** 2)); out.append((f, (kx, cy, kz), (cx, y, cz), ro, d * .97, L))
    return out
if TAKE == 'A':
    F0, F1 = 0, 251
    ROWS = [(0, -.80, 1.26, 1.72, -1.0, -.14, 1.20, .9), (18, -.79, 1.34, 1.46, -1.0, -.14, 1.28, .7), (38, -.77, 1.49, 1.22, -1.0, -.12, 1.44, .3), (50, -.74, 1.51, 1.20, -1.0, -.10, 1.44, .0), (72, -.34, 1.24, 1.84, -1.1, -.06, 1.22, -.4), (92, .03, 1.12, 2.46, -1.15, .02, 1.04, -.5), (108, .10, 1.10, 2.30, -1.2, .08, .98, -.3), (126, .45, 1.14, 1.90, -1.3, .30, 1.02, .0), (146, .64, 1.24, 1.66, -1.35, .46, 1.14, .4), (156, .54, 1.22, 1.80, -1.3, .44, 1.14, .3), (172, .10, 1.12, 2.46, -1.15, .28, 1.04, .1), (180, .10, 1.09, 2.46, -1.15, .24, 1.00, 0), (206, .04, .86, 1.45, -1.15, -.12, .92, -.2), (228, .05, .92, .84, -1.18, -.36, 1.00, -.4), (244, .06, .98, .62, -1.22, -.38, 1.04, -.5), (258, .06, 1.00, .54, -1.24, -.36, 1.05, -.5)]
    KEYS = cam_keys(ROWS, F0, F1)
else:
    F0, F1 = 236, 347
    KEYS = [(228, (-.60, 6.55, 1.45), (-.10, 9.2, 1.85), 1.0, 2.7, 1.62), (246, (-.48, 5.10, 1.16), (-.05, 8.3, 1.50), .8, 3.4, 1.50), (264, (-.28, 3.05, .92), (0, 6.6, .92), .4, 3.7, 1.22), (280, (-.10, .95, .92), (0, 4.6, .84), .1, 3.7, 1.02), (296, (.06, -1.05, .98), (.02, 2.7, 1.22), -.2, 3.6, .90), (312, (.13, -2.45, .99), (.02, 1.6, 1.12), -.4, 3.8, .80), (322, (.13, -2.50, .99), (.02, 1.3, 1.12), -.5, 3.6, .80), (334, (.10, -2.30, .97), (.01, .9, 1.08), -.4, 3.2, .81), (352, (.06, -1.80, .96), (.0, .5, 1.0), -.3, 2.8, 1.0)]
PT = path(KEYS)


# ------------------------------------------------------------------ people
E['w_proud'] = dict(E['smug'], eyes='closed', mouth='smile', brow=.05, one_up=False); E['w_see'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, pupil=(.8, .5)); E['w_hm'] = dict(E['shocked'], mouth='line', brow=.05, tilt=-.3, pupil=(.85, .6)); E['w_jaw'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-1.0, pupil=(.8, .9)); E['w_wob'] = dict(E['shocked'], mouth='wavy', brow=.08, tilt=-.9, pupil=(.8, .8)); E['w_sq'] = dict(E['shocked'], eyes='pain', mouth='wavy', brow=.0, tilt=.4)
E['b_cal'] = dict(E['happy'], mouth='smile', brow=.02); E['b_see'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.03, pupil=(.8, .4)); E['b_in'] = dict(E['happy'], eyes='closed', mouth='o', brow=.08)
for m_, n_ in (('t', 'teeth'), ('o', 'o'), ('g', 'grin_open'), ('l', 'laugh'), ('c', 'smile'), ('s', 'shout')): E['b_' + m_] = dict(E['happy'], eyes='closed', mouth=n_, brow=.04, tilt=.6)
E['b_wet'] = dict(E['happy'], eyes='pain', mouth='wavy', brow=.0, tilt=.4); E['g_cal'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.0, tilt=.2); E['g_bit'] = dict(E['shocked'], eyes='wide', mouth='none', cheeks=True, brow=.07, tilt=-.5); E['g_bit2'] = dict(E['g_bit'], eyes='closed', brow=.05, tilt=.2); E['g_ser'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.0, tilt=.12); E['s_ser'] = dict(E['deadpan'], eyes='half', mouth='wavy', brow=.0, tilt=-.2)
HOLD = PchipInterpolator([-10, 0, 14, 30, 44, 54, 64, 74, 84, 92, 101, 109, 112, 130], np.array([(-.25, -2.72, 1.09), (-.25, -2.66, 1.10), (-.28, -2.36, 1.14), (-.40, -1.74, 1.20), (-.44, -1.52, 1.17), (-.43, -1.52, 1.16), (-.34, -1.54, 1.20), (-.25, -1.60, 1.12), (-.17, -1.64, .94), (-.09, -1.63, .80), (.045, -1.56, .765), (.06, -1.44, .735), (.06, -1.42, .72), (.06, -1.42, .72)]))
PIN = 112
def rmsb():
    if 'rmb' not in G: import librosa; y, sr = librosa.load(VO, sr=24000, offset=138 / 30, duration=1.1); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rmb'] = v / max(1e-6, np.percentile(v, 92))
    return G['rmb']
def legs(k, hd, w=.12, sp=.0): lk = RS.S[k].get('legs_k', 1); return {s: [(s * (w - .02), .47 - .5 * hd, .07), (s * (w + .03), 1 - hd / lk - sp, 0)] for s in S1}
def base(k, hd, **a): Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = hd; Pr['legs'] = legs(k, hd); Pr.update(a); return Pr
def walk(Pr, k, hd, xf, f, step=.42):
    """legs step when the person moves sideways: xf(frame) = place in x"""
    v = abs(xf(f + 1) - xf(f - 1)) / 2; mv = min(1, v / .012)
    if mv < .02: return
    lk = RS.S[k].get('legs_k', 1); ph = 2 * pi * xf(f) / step; L = Pr['legs']
    Pr['legs'] = {s: B5.mix(mv, L[s], [(s * .06 + .12 * sin(ph + (s > 0) * pi), .45, .08), (s * .07 + .20 * sin(ph + (s > 0) * pi), 1 - hd / lk - .13 * max(0, cos(ph + (s > 0) * pi)), 0)]) for s in S1}
def soldier(f, cam):
    k = KS; b = sin(f * .17); pf = E_(f, 6, 22) * (1 - E_(f, 78, 92)); jw = E_(f, 94, 102); wind = E_(f, 165, 170) * (1 - E_(f, 180, 190)); back = E_(f, 187, 210); hu = .42 * max(0, sin(pi * seg(f, 167, 186))) + .10 * bump(f, 190, 4); hd = .05 + .012 * b - .045 * pf + .03 * jw + .03 * bump(f, 188, 6)
    Pr = base(k, hd, lean_side=-7 * pf + 5 * jw * (1 - back) - 9 * wind - 5 * back * bump(f, 200, 26) + 1.2 * b, head_dy=-.03 * pf + .02 * jw - .012 * b + .015 * sin(f * 1.3) * wind)
    if hu > .003: Pr['hat_up'] = round(hu, 3); Pr['hat_tilt'] = round(16 * sin(seg(f, 167, 186) * pi * 2) * (1 - seg(f, 178, 192)), 1)
    a0 = {1: [(.40, .30, .02), (.20, .56, .0)], -1: [(-.44, .26, .02), (-.22, .58, .0)]}; a1 = {1: [(.42, .30, .10), (.52, .62 - .04 * b, .14)], -1: a0[-1]}; a2 = {1: [(.40, .08, .10), (.34, -.20, .22)], -1: [(-.42, .16, .06), (-.30, -.12, .16)]}; dr = E_(f, 84, 98); sh = E_(f, 194, 200) * (1 - E_(f, 214, 224)); Pr['arms'] = {s: B5.mix(sh, B5.mix(dr, a0[s], a1[s]), a2[s] if s < 0 else a1[s]) for s in S1}   # only the outer hand goes up: the inner one crossed the guard's face
    e = 'w_proud' if f < 44 else blink(f, 44, 'w_proud', 'w_see') if f < 62 else blink(f, 62, 'w_see', 'w_hm') if f < 94 else 'w_jaw' if f < 165 else 'w_sq' if f < 182 else 'w_wob' if f < 196 else 'w_sq' if f < 216 else 'w_wob'
    xf = lambda q: -.80 - .85 * E_(q, 187, 210) - .45 * E_(q, 112, 130) * (1 - E_(q, 154, 170)); x = xf(f); walk(Pr, k, hd, xf, f); return k, V((x, -1.0 + .15 * back, .022)), 24, Pr, e, 0.
def boss(f, cam):
    k = KB; D = HT[k] / 2.69; b = sin(f * .16 + 1); ap = E_(f, 6, 40) * (1 - E_(f, 64, 84)); bend = E_(f, 88, 106) * (1 - E_(f, 114, 124)); inh = E_(f, 126, 135) * (1 - E_(f, 138, 141)); sho = E_(f, 138, 142) * (1 - E_(f, 166, 176)); back = E_(f, 189, 212); st = bump(f, 134, 6); x = .72 - .10 * ap + .10 * E_(f, 114, 126) + 1.25 * back; P_ = V((x, -1.42 + .30 * back, .022)); ang = 334
    hd = .05 + .012 * b + .16 * bend - .02 * inh - .02 * sho + .05 * bump(f, 141, 4); i = f - 138; tk = rmsb()[i] if 0 <= i < len(rmsb()) else 0; Pr = base(k, hd, lean_side=6 * ap + 9 * bend - 8 * inh + 5 * sho + 1.2 * b, head_dy=-.03 * inh + .03 * sho * tk - .01 * b)
    if st > 0: L_ = Pr['legs']; Pr['legs'] = {**L_, 1: [(.16, .30, .16), (.18, L_[1][1][1] - .30 * st, .10)]}
    walk(Pr, k, hd, lambda q: .72 - .10 * E_(q, 6, 40) * (1 - E_(q, 64, 84)) + .10 * E_(q, 114, 126) + 1.25 * E_(q, 189, 212), f)
    h = V(HOLD(min(f, PIN))) + V((0, 0, .02)); a = {}
    r0 = [(.40, .26, .06), (.30, .56, .10)]
    if f < 126: a[1] = [(-.10, .20, -.30), (-.22, .30, -.34)]                               # the drawn arm waits behind his back: arm3 (a real 3D arm, in front of the penguin) does this action
    up = [(.52, -.06, .06), (.54, -.62, .12)]
    if f >= PIN + 2: a.setdefault(1, r0)
    if f >= 126: a[1] = B5.mix(E_(f, 126, 134) * (1 - E_(f, 170, 180)), r0, [(.48, .26, .04), (.24, .52, .14)])
    a[-1] = B5.mix(E_(f, 134, 141) * (1 - E_(f, 168, 180)), [(-.44, .24, .04), (-.30, .54, .08)], [(-.56, -.06, .06), (-.50 - .03 * tk, -.50 - .06 * tk, .12)])
    sh = E_(f, 194, 200) * (1 - E_(f, 214, 224)); a[1] = B5.mix(sh, a[1], [(.40, .06, .10), (.22, -.16, .24)]); Pr['arms'] = a; Pr['over'] = (1,) if sh > .5 else ()
    if f < 126: e = 'b_cal' if f < 30 else blink(f, 30, 'b_cal', 'b_see') if f < 70 else 'b_see'
    elif f < 138: e = 'b_in'
    elif f < 166: e = 'b_' + ('c' if tk < .10 else ('s', 's', 'o')[(f // 2 * 7) % 3] if tk > .25 else 'o')
    else: e = blink(f, 168, 'b_c', 'b_cal') if f < 194 else 'b_wet' if f < 218 else 'b_cal'
    return k, P_, ang, Pr, e, 0.
AG = (('pg_g2', -2.75, 1.42, 14), ('pg_g4', -.64, 1.50, 8), ('pg_g1', .02, 1.42, 352), ('pg_g3', 1.45, 1.50, 346))
def guardA(i, f, cam):
    k, x, y, ang = AG[i]; b = sin(f * .15 + i * 1.7); w = E_(f, 166 + 2 * i, 170 + 2 * i) * (1 - E_(f, 180, 190)); bt = E_(f, 204 + 4 * i, 210 + 4 * i); q_ = sin(f * 1.7 + i) * bt; hd = .04 + .012 * b + .012 * q_; Pr = base(k, hd, lean_side=-7 * w * (1 if ang < 180 else -1) + b + 1.2 * q_, head_dy=-.01 * b + .012 * q_); hu = (.30 + .06 * i) * max(0, sin(pi * seg(f, 168 + 2 * i, 184 + 2 * i)))
    if hu > .003: Pr['hat_up'] = round(hu, 3); Pr['hat_tilt'] = round(12 * sin(seg(f, 168, 188) * 6.28 + i) * (hu > .05), 1)
    Pr['arms'] = {s: B5.mix(bt * (s < 0), [(s * .38, .30, .03), (s * .32, .64, .04)], [(s * .42, .20, .06), (s * .10, .30, .22)]) for s in S1}; e = 'g_cal' if f < 167 else 'w_sq' if f < 182 else 'g_cal' if f < 204 + 4 * i else ('g_bit', 'g_bit2')[int(((f + 9 * i) // 11) % 3 == 2)]; 
    if i == 2 and f > 203:                      # the tall guard steps in, so the close shot shows his whole head and hat
        xf = lambda q: x + .30 * E_(q, 205, 229); walk(Pr, k, hd, xf, f, .30); return k, V((xf(f), y + .40 * E_(f, 205, 229), .012)), ang, Pr, e, 0.
    return k, V((x, y, .012)), ang, Pr, e, 0.
BG = (('pg_soldier', -.98, .75, 26, 316), ('pg_g2', .95, .75, 334, 317), ('pg_g4', -.44, 1.88, 22, 299), ('pg_g1', .56, 1.88, 338, 300))
def guardB(i, f, cam):
    """walks in from the side, heels together, salutes"""
    k, x, y, ang, t1 = BG[i]; sd = 1 if x > 0 else -1; go = 1 - seg(f, t1 - 24, t1); x = x + sd * 1.9 * go; mv = min(1, go * 6) * (go < 1); t0 = t1 + 2; u = E_(f, t0, t0 + 6); ov = bump(f, t0 + 7, 4); b = sin(f * .15 + i); cl = bump(f, t1 + 1, 4); ph = 2 * pi * go * 2.1 + i; hd = .04 + .010 * b - .02 * u + .04 * cl + .03 * mv * abs(sin(ph)); Pr = base(k, hd, lean_side=.8 * b - 2 * u + 5 * mv, head_dy=-.008 * b - .02 * u); lk = RS.S[k].get('legs_k', 1)
    if mv > 0: ang = 316 if sd > 0 else 44; Pr['legs'] = {s: [(s * .06 + .17 * sin(ph + (s > 0) * pi) * 1., .45, .08), (s * .07 + .30 * sin(ph + (s > 0) * pi), 1 - hd / lk - .13 * max(0, cos(ph + (s > 0) * pi)), 0)] for s in S1}
    sw = .16 * mv * sin(ph); Pr['arms'] = {1: B5.mix(u, [(.36, .32, .03), (.28 + sw, .66, .04)], [(.52 + .03 * ov, -.14 - .05 * ov, .04), (.37, -.58 - .04 * ov, .14)]), -1: [(-.36, .32, .03), (-.28 + sw, .66, .04)]}; Pr['over'] = (1,) if u > .5 else ()
    return k, V((x, y, .022)), ang, Pr, 's_ser' if k == KS else 'g_ser', 0.


# ------------------------------------------------------------------ penguins
FL = lambda l, r=None: dict(LArm=(0, -l, 0), RArm=(0, l if r is None else r, 0), LSh=(0, 14, 0), RSh=(0, -14, 0))       # 0 = hanging, + = up
def heroA(f):
    p = G['pg']; b = sin(f * .21); up = E_(f, 60, 74) * (1 - E_(f, 96, 106)); dn = E_(f, 112, 118) * (1 - E_(f, 126, 132)); flp = bump(f, 122, 7) * abs(sin(f * 1.1)); sk = E_(f, 188, 191) * (1 - E_(f, 204, 209)); w = sin(f * 2.05) * sk; puff = E_(f, 180, 187) * (1 - E_(f, 188, 191)); lk = E_(f, 142, 150) * (1 - E_(f, 168, 176)); cm = E_(f, 210, 222)
    yaw = 10 * sin(f * .045) * (1 - cm) * (1 - sk) - 30 * up * (f < 90) + 34 * lk + 27 * cm + 30 * sin(f * 2.05 - .9) * sk; nod = 3 * b - 14 * up + 26 * dn + 6 * lk * -1 + 16 * puff - 6 * cm; tl = 9 * sin(f * .06) * (1 - cm) - 8 * cm * bump(f, 224, 10)
    A = dict(FL(7 + 3 * b + 46 * flp + 40 * abs(w) + 14 * puff * -1), Chest=(3 * puff + 1.2 * b, 0, 10 * w), Sp2=(0, 0, 8 * w), N1=(nod * .25, 0, yaw * .2), N2=(nod * .25, 0, yaw * .25), N3=(nod * .25, tl * .5, yaw * .25), Head=(nod * .25, tl * .5, yaw * .3)); PK.lput(p, PX + .60 * (1 - E_(f, 36, 50)), PY, .018, 0, 0, 3 * sin(f * 2.05) * sk + .8 * sin(f * .1), 1 + .010 * b - .05 * puff + .03 * bump(f, 113, 4) * -1); PK.lpose(p, A); PK.lwink(p, any(a <= f < a + 4 for a in (20, 58, 108, 143, 182, 212, 230)) or 189 <= f < 205)
def slide(p, f, x, d=0, last=False):
    """run, hop on the belly, slide, splash; the hero also comes out on the steps"""
    f = f - d; b = sin(f * .9); t = f; pit = 0; z = 0; rl = 0; sq = 1.; pv = .30; A = FL(12); vis = True
    if t < 246: y = lerp(9.75, 8.75, seg(t, 226, 246)); z = sz(y) + .02 + .035 * abs(sin(t * .55)); rl = 9 * sin(t * .55); pit = 8; A = FL(38 + 12 * b)
    elif t < 254: u = seg(t, 246, 254); y = lerp(8.75, 8.05, u); z = sz(y) + .16 * sin(pi * u) + lerp(.02, -.10, u); pit = lerp(8, 100, ease(u)); A = FL(70)
    elif t < 270:
        u = seg(t, 254, 270); y = lerp(8.05, 5.75, u ** 1.25); sl = math.degrees(math.atan2(sz(y + .15) - sz(y - .15), .3)); pit = 90 + sl * .95; z = sz(y) - .30 + .19 + .012 * sin(t * 2.3); A = dict(FL(24 + 6 * b), Head=(-34, 0, 8 * b), N3=(-22, 0, 0), N2=(-12, 0, 0)); rl = 4 * sin(t * .6)
    elif t < 277: u = seg(t, 270, 277); y = lerp(5.75, 4.75, u); z = lerp(sz(5.75) - .11, -.85, u ** 1.3); pit = lerp(94, 128, u); A = dict(FL(10), Head=(-20, 0, 0))
    elif not last or t < 290: vis = False; y = 5; z = -3
    elif t < 299:
        u = seg(t, 290, 299); y = lerp(3.55, 2.28, u); z = lerp(-1.0, .02, u) + .95 * sin(pi * u) * (1 - .15 * u); pit = lerp(38, 0, ease(u)); A = dict(FL(62 * (1 - u) + 16)); sq = 1.05
    else:
        u = t - 299; y = 2.28 - .046 * min(u, 60) - .03 * min(u, 60) * 0; ph = u * .42; rl = 8 * sin(ph) * min(1, u / 6); z = .02 + .022 * abs(cos(ph)) * min(1, u / 6); sq = 1 - .10 * bump(t, 301, 4); A = dict(FL(17 + 8 * sin(ph)), Head=(-4 + 3 * sin(2 * ph), -.7 * rl, 0), N3=(-4, -.3 * rl, 6 * sin(ph))); sw = 24 * sin(ph) * min(1, u / 6); A.update(LUp=(-max(0, sw), 0, 0), RUp=(-max(0, -sw), 0, 0))
    PK.lshow(p, vis)
    if vis: PK.lput(p, x, y, z, 0, pit, rl, sq, pv if pit else 0); PK.lpose(p, A); PK.lwink(p, 308 <= t < 312 or 332 <= t < 336)
    return x, y, z, vis
FRD = ((-.27, 11), (.25, 19), (-.06, 29))
def bursts():
    if 'bst' in G: return G['bst']
    rr = random.Random(9); L = []
    if TAKE == 'A':
        for i in range(150): f0 = rr.uniform(189, 204); a = rr.uniform(0, 6.28); v = rr.uniform(.030, .075); L.append((f0, V((PX + .16 * cos(a), PY + .13 * sin(a), rr.uniform(.35, 1.0))), V((v * cos(a), v * .8 * sin(a), rr.uniform(.012, .055))), rr.uniform(.004, .010), .02))
        for i in range(26): L.append((rr.uniform(120, 188), V((PX + rr.uniform(-.2, .2), PY - rr.uniform(.06, .16), rr.uniform(.12, .5))), V((0, 0, 0)), rr.uniform(.004, .007), .02))
    else:
        for x, d, n in [(0, 0, 175)] + [(x, d, 48) for x, d in FRD]:
            for i in range(n): a = rr.uniform(0, 6.28); v = rr.uniform(.012, .060); L.append((266 + d + rr.uniform(0, 4), V((x + .12 * cos(a), 5.35 + .2 * sin(a), WZ)), V((v * cos(a), v * sin(a) - .015, rr.uniform(.05, .185))), rr.uniform(.012, .034) * (1.5 if i % 4 == 0 else 1), WZ))
        for i in range(60): a = rr.uniform(0, 6.28); v = rr.uniform(.008, .040); L.append((290 + rr.uniform(0, 4), V((.12 * cos(a), 3.3 + .15 * sin(a), WZ)), V((v * cos(a), v * sin(a) - .03, rr.uniform(.05, .13))), rr.uniform(.010, .026), WZ if i % 2 else .02))
        for i in range(30): f0 = rr.uniform(298, 344); L.append((f0, V((rr.uniform(-.2, .2), 2.28 - .046 * (f0 - 299) - rr.uniform(-.05, .15), rr.uniform(.15, .6))), V((0, -.03, 0)), rr.uniform(.007, .012), .025))
    G['bst'] = L; return L
def drops(f):
    L = bursts()
    for i, o in enumerate(G['dr']):
        o.location = HID
        if i >= len(L): continue
        f0, p, v, r_, gz = L[i]; t = f - f0
        if t < 0: continue
        z = p.z + v.z * t - .0055 * t * t
        if z < gz: continue
        o.location = (p.x + v.x * t, p.y + v.y * t, z); s = r_ * min(1, .4 + t * .3); vz = abs(v.z - .011 * t); o.scale = (s * .62, s * .62, s * (.75 + 9 * vz))
def rings(f):
    L = [] if TAKE == 'A' else [(266 + 5 * i, 0, 5.3, 1.25) for i in range(3)] + [(266 + d + 5 * i, x, 5.3, .8) for x, d in FRD for i in range(2)] + [(288 + 4 * i, 0, 3.35, .8) for i in range(3)]
    for i, o in enumerate(G['rg']):
        o.location = HID
        if i < len(L) and 0 < f - L[i][0] < 30: t = (f - L[i][0]) / 30; o.location = (L[i][1], L[i][2], WZ + .012 + .001 * i); s = .12 + L[i][3] * t ** .7; o.scale = (s, s, 1)
def web(f, cam, P_, D):
    t = seg(f, 170, 192); fly = V((-1.5 * t ** 1.2, .35 * t, .75 * t - .2 * t * t)); w0 = sin(f * .13) * .015; A_1, A_2, A_3 = [off_card(P_, D, cam, tx, ty, .09) for tx, ty in ((-.50, 2.24), (-.46, .98), (-.80 - .0 * w0, .92))]; c = G['web'].data; hide = t >= 1
    def pt(u, v): p = A_1 + (A_2 + (A_3 - A_2) * v - A_1) * u; p = p + V((-.05 * sin(pi * u) * (1 - v), 0, 0)); p = p + V((w0 * u * v, 0, 0)); m = A_1.lerp(A_3, .5); d = p - m; a = 3.2 * t; return m + V((d.x * cos(a) - d.z * sin(a), d.y, d.x * sin(a) + d.z * cos(a))) * (1 - .35 * t) + fly
    G['web'].hide_render = hide
    for i, sp in enumerate(c.splines):
        for j, q_ in enumerate(sp.points):
            j /= 8; p = pt(j, i / 4) if i < 5 else pt((i - 4) / 6.3 * (1 - .10 * sin(pi * ((j * 4) % 1))), j); q_.co = (*p, 1)
    a = pt(.62, .55); G['spd'].location = HID if hide else a + V((0, -.02, -.0)); G['spd'].rotation_euler = (0, .3 * sin(f * .16) + 5 * t, 0)


def apply(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0); drops(f); rings(f); M_ = G['med']; [setattr(o, 'location', HID) for o in G['mk']]
    if TAKE == 'A':
        if 'hb' not in G:
            G['hb'] = ball(HID[:], .040, flat('hbk', (.006, .004, .008), 1.0), seg=16); [setattr(i_, 'default_value', 0.) for i_ in bpy.data.materials['hbk'].node_tree.nodes['Principled BSDF'].inputs if i_.name in ('Specular IOR Level', 'Specular')]; g_ = bpy.data.materials['cp_gold'].node_tree.nodes['Principled BSDF']; g_.inputs['Base Color'].default_value = (1.0, .64, .13, 1); g_.inputs['Metallic'].default_value = .55; g_.inputs['Emission Color'].default_value = (1.0, .55, .06, 1); g_.inputs['Emission Strength'].default_value = .16
        G['hb'].location = V(HOLD(min(f, PIN))) + V((0, -.016, .03)) if f < 126 else HID
        if 'arm3' not in G: c_ = bpy.data.curves.new('arm3', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = .015; c_.bevel_resolution = 3; c_.splines.new('POLY').points.add(20); c_.materials.append(bpy.data.materials['hbk']); G['arm3'] = o_ = bpy.data.objects.new('arm3', c_); bpy.context.collection.objects.link(o_)
        G['arm3'].hide_render = f >= 126
        if f < 126:
            k_, P_, a_, Pr_, *_ = boss(f, cam); D_ = HT[KB] / 2.69; ln = D2R(Pr_['lean_side']); hy = 1.347 - Pr_['hip_dy']; q0 = off_card(P_, D_, cam, -.42 - .72 * sin(ln), hy, .05); h_ = G['hb'].location.copy(); t_ = E_(f, PIN + 2, 125); h_ = h_.lerp(off_card(P_, D_, cam, -.64, hy - .50, .10), t_); G['hb'].location = h_
            m_ = (h_ + q0) / 2 + V((0, -.03, -.10 - .06 * t_)); [setattr(q_, 'co', (*((1 - t) ** 2 * h_ + 2 * t * (1 - t) * m_ + t * t * q0), 1)) for q_, t in ((q_, i_ / 20) for i_, q_ in enumerate(G['arm3'].data.splines[0].points))]
        heroA(f); L = [guardA(i, f, cam) for i in range(4)] + [soldier(f, cam), boss(f, cam)]; people(L, cam)
        for i, p in enumerate(G['fr']): PK.lput(p, (-.62, .0, .60)[i], 9.0 + .1 * i, -6, (15, -5, -25)[i] + 14 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(FL(8 + 26 * bump((f + 60 * i) % 170, 70, 18) * abs(sin(f * .7))), N3=(6 * sin(f * .07 + i), 0, 18 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
        G['web'].hide_render = True; G['spd'].location = HID; bpy.context.view_layer.update(); M_.rotation_mode = 'XYZ'
        if f < PIN: vx = HOLD(f)[0] - HOLD(max(-9, f - 3))[0]; M_.location = V(HOLD(f)); M_.rotation_euler = (0, .07 * sin(f * .42) + 2.2 * vx + .10 * bump(f, 47, 7), .10 * sin(f * .23)); M_.scale = (1, 1, 1)
        else: s = (1 - .24 * E_(f, PIN, PIN + 4)); M_.matrix_world = PK.lbone(G['pg'], 'Chest', V(G['mp']) + V((0, -1.6, 0))) @ Matrix.Scale(s / G['pg']['k'], 4) @ Matrix.Rotation(D2R(-13), 4, 'X') @ Matrix.Rotation(.10 * sin(f * 2.05) * (187 < f < 208) + .05 * sin(f * .3) * (1 - seg(f, 112, 150)), 4, 'Y')
    else:
        G['web'].hide_render = True; G['spd'].location = HID; x, y, z, vis = slide(G['pg'], f, 0., 0, True)
        for p, (x_, d) in zip(G['fr'], FRD): slide(p, f, x_, d)
        people([guardB(i, f, cam) for i in range(4) if f > BG[i][4] - 24], cam); bpy.context.view_layer.update(); M_.rotation_mode = 'XYZ'
        if vis: M_.matrix_world = PK.lbone(G['pg'], 'Chest', V(G['mp']) + V((0, -1.6, 0))) @ Matrix.Scale(.76 / G['pg']['k'], 4) @ Matrix.Rotation(D2R(-13), 4, 'X') @ Matrix.Rotation(.12 * sin(f * .42), 4, 'Y')
        else: M_.location = HID
        for i, o in enumerate(G['mk'][:12]):
            t0 = 303 + 7.5 * i / 1.0 * .5 * 2
            if f > t0: o.location = ((-1) ** i * .11, 2.28 - .046 * (t0 - 299) + .02, .0235); o.scale = (1, 1, 1)


if __name__ == '__main__': run(TAKE, 'pg_set', build, apply, PT, F0, F1)

#!/usr/bin/env python3
"""Wi-Fi road, first test: shots 1-6 (0-15.1 s, 453 frames, 30 fps). Street = wifi_road.py. Voice = wifi_road_dialogue.mp3.
A  0-254   shots 1-3 one camera travel: painter finishes the last letter -> up along the words -> cars, hat
B  245-452 shots 4-6 one camera travel: rich man laughs, points with his cone, the ice cream flies on his car, he wipes it off and speaks
(A and B overlap 10 frames = one live dissolve)
python wifi_anim.py --frames A0,B300 | --range A 0 255  [--scale 66.67] [--samples 6]  -> $GTFR/<A0000>.png"""
import os, sys, math, random, time, json
A_ = sys.argv[1:]; OUT = os.environ.setdefault('GTFR', '/tmp/claude-0/s/543218172822/scratchpad/wifi'); os.makedirs(OUT, exist_ok=True); sys.argv = ['x', 'anim', os.path.join(OUT, 'x.png')]
import wifi_road as W
from wifi_road import *
import wifi_town as TW
opt = lambda n, d: A_[A_.index(n) + 1] if n in A_ else d
seg, ease, lerp, E_, blink = B5.seg, B5.ease, B5.lerp, B5.E_, B5.blink
VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rio_clips/voice/wifi_road_dialogue.mp3')
RS.S['wr_quiet0'] = {k: v for k, v in RS.S['wr_quiet'].items() if k not in ('hat', 'hat_col')}
KQ, KR = 'wr_quiet', 'wr_rich'; DQ, DR = 1.86 / 2.69, 1.80 / 2.69; H = {KQ: 1.86, 'wr_quiet0': 1.86, KR: 1.80}
for k_ in H: B5.SPEC[k_] = k_; T.DM[k_] = H[k_] / 2.69; T.H[k_] = H[k_]
E['busy'] = dict(E['deadpan'], mouth='tongue', brow=E['angry'].get('brow', 0)); E['lookL'] = dict(E['deadpan'], look=-0.7); E['lookR'] = dict(E['deadpan'], look=0.7); E['lick'] = dict(E['closed'], mouth='tongue'); E['wideO'] = dict(E['shocked']); E['freeze'] = dict(E['shocked'], mouth='wavy')
for m_ in ('o', 'grin_open', 'laugh', 'teeth', 'line', 'smirk', 'sneer'): E['say_' + m_] = dict(E['smug'], mouth=m_); E['cry_' + m_] = dict(E['angry'], mouth=m_)
def rms():
    if 'rms' not in G:
        import librosa; y, sr = librosa.load(VO, sr=24000); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rms'] = v / np.percentile(v, 95)
    return G['rms']
def talk(f, rest):                                                                    # a new mouth shape every 2 frames while HIS voice sounds (382-450)
    x = float(max(rms()[f:f + 2])) if 381 <= f < 452 else 0
    if x < 0.13: return rest
    return (('o', 'line', 'teeth'), ('grin_open', 'teeth', 'o'), ('laugh', 'grin_open', 'laugh'))[0 if x < .4 else 1 if x < .8 else 2][(f // 2 * 7) % 3]


# ------------------------------------------------------------------ where a world point lies on a character's card (heads right, heads up)
def on_card(P_, D, cam, w):
    P_, w, cam = V(P_), V(w), V(cam); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); d = w - cam; t = (P_ - cam).dot(n) / d.dot(n); h = cam + d * t; rt = V((-n.y, n.x, 0)); q = h - P_; return q.dot(rt) / D, q.z / D
def off_card(P_, D, cam, tx, ty, front=0.07):
    P_ = V(P_); n = V((cam[0] - P_.x, cam[1] - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); return P_ + rt * tx * D + V((0, 0, ty * D)) + n * front
def rot_to(o, d): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized())
def group(name, objs):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in objs: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    return e


# ------------------------------------------------------------------ moving things
BKT = (2.30, 0.05)
def streetcars():
    """Three generic cars (Sketchfab 20f9af9b..., Comrade1280, CC-BY), nose to -y, wheels on z = 0."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, '20f9af9b8a404d5cb022ac6fe87f21f5', 'model.glb')); new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update(); ms = [o for o in new if o.type == 'MESH']
    cen = lambda o: sum((o.matrix_world @ V(c) for c in o.bound_box), V()) / 8; out = []
    for nm in ('Sport body', 'Sedan Body', 'Wagon Body'):
        body = [o for o in ms if o.name.startswith(nm)]; c = cen(next(o for o in body if '_Body' in o.name or 'Body_' in o.name[len(nm):])); wh = [o for o in ms if o.name.startswith('Wheel') and (cen(o) - c).length < 2.4]; a = math.atan2(c.y, c.x)
        M_ = Matrix.Rotation(math.pi / 2 - a, 4, 'Z') @ Matrix.Translation((-c.x, -c.y, 0)); cp = []
        for o in body + wh: q = bpy.data.objects.new('sc', o.data); bpy.context.collection.objects.link(q); q.matrix_world = M_ @ o.matrix_world; cp.append(q)
        bpy.context.view_layer.update(); print('CAR', nm, len(body), len(wh)); out.append(group(nm, cp))
    HUE = {}
    for g, hu in zip(out, (.12, .5, .04)):                                             # blue sport car, yellow, orange wagon: no red car on the red words
        for o in g.children:
            for sl in o.material_slots:
                if sl.material and sl.material.name.startswith('Body'): HUE[sl.material.name] = hu
    print('HUE', HUE)
    for m in {s.material for g in out for o in g.children for s in o.material_slots if s.material and s.material.name.startswith('Body')}:
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF') or next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; b.inputs['Roughness'].default_value = .32; [nt.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value = 0
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = 2.0 if HUE.get(m.name) == .04 else 1.25; h.inputs['Value'].default_value = 1.9; h.inputs['Hue'].default_value = HUE.get(m.name, .5)
        if i.links: nt.links.new(i.links[0].from_socket, h.inputs['Color'])
        else: h.inputs['Color'].default_value = i.default_value
        nt.links.new(h.outputs['Color'], i)
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
    return out


def hat_():
    keep = RS.S['gt_farmer']; RS.S['gt_farmer'] = RS.S['wr_quiet']; T.OUT = OUT; o = T.hat_card(); RS.S['gt_farmer'] = keep; return o


def build():
    sc, M = BS.new_scene(); BM.mats_med(M); late = W.LATE; street(sc); TW.build(); G['cars'] = streetcars(); yl = flat('ypaint', (0.74, 0.012, 0.014), 0.2); wdp = flat('pole', (0.60, 0.38, 0.18), 0.5); met = flat('met', (0.6, 0.6, 0.62), 0.25, metal=1)
    # last letter: its own strip that grows with the roller
    PW_, PL_, Y_ = W.PW, W.PL, W.Y0; G['yx'] = (1.375, 1.78); G['yy'] = (-2.80, -0.60); x0, x1 = G['yx']; y0, y1 = G['yy']; me = G['wp'].data; me.clear_geometry() if hasattr(me, 'clear_geometry') else None
    xs, ys = [-PW_ / 2, x0, x1, PW_ / 2], [Y_, y0, y1, Y_ + PL_]; v = [(x, y, 0.006) for y in ys for x in xs]; f = [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(3) for i in range(3) if (i, j) != (1, 1)]
    def quad(vs, fs, nm):
        m = bpy.data.meshes.new(nm); m.from_pydata(vs, [], fs); u = m.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((vs[l.vertex_index][0] + PW_ / 2) / PW_, (vs[l.vertex_index][1] - Y_) / PL_)) for l in m.loops]; m.materials.append(G['wpm']); o = bpy.data.objects.new(nm, m); bpy.context.collection.objects.link(o); return o
    quad(v, f, 'words'); G['wp'].hide_render = True; G['lastY'] = quad([(x0, y0, .006), (x1, y0, .006), (x1, y1, .006), (x0, y1, .006)], [(0, 1, 2, 3)], 'lastY')
    G['pole'] = sweep('pl', [(0, 0, 0), (0, 0, 1)], 0.021, wdp, 12); G['roll'] = group('rollg', [sweep('rol', [(-.17, .05, 0), (.17, -.05, 0)], 0.085, yl, 24), sweep('hd', [(-.02, 0, .13), (-.21, .06, .12), (-.19, .055, 0)], 0.012, met, 8)])
    def bk():
        o = lathe('bkt', [(0, 0.01), (0.15, 0.0), (0.19, 0.34), (0.205, 0.345), (0.205, 0.37), (0.18, 0.37), (0.175, 0.30), (0, 0.30)], flat('bk', (0.72, 0.74, 0.76), 0.3, metal=0.8)); o = lathe('bp', [(0.178, 0), (0.0, 0.003)], yl); o.location.z = .315
        for q, l in ((3.9, 0.20), (4.6, 0.28), (5.2, 0.15)): x, y = 0.198 * math.cos(q), 0.198 * math.sin(q); sweep('dp', [(x, y, 0.36), (x * 1.002, y - 0.004, 0.36 - l)], 0.017, yl, 10)
    G['drops'] = [ball((0, 0, -5), R.uniform(.012, .030), yl, seg=10) for _ in range(22)]
    G['bucket'] = group('bkg', made(bk)); G['bucket'].location = (*BKT, 0)
    def tt():
        sk = flat('tsk', (0.36, 0.50, 0.20), 0.6); sh = BS.tex_mat('shell', 'noise', (0.16, 0.13, 0.05), (0.42, 0.29, 0.10), scale=16, bump=0.5); ball((0, 0, 0.10), 0.20, sh, (1.15, 1.0, 0.75)); sweep('tr', [(0.235 * math.cos(q), 0.205 * math.sin(q), 0.085) for q in [i * 2 * math.pi / 40 for i in range(41)]], 0.022, sk, 10, cap=False); [ball((sx * 0.15, -0.13, 0.045), 0.055, sk, (1.2, 0.8, 0.9), 16) for sx in S1]
        sweep('tn', [(0.18, 0, 0.09), (0.27, -0.01, 0.15), (0.32, -0.02, 0.22)], 0.042, sk, 14); ball((0.345, -0.02, 0.25), 0.070, sk, (1.15, 0.9, 0.95)); ball((0.375, -0.082, 0.27), 0.020, flat('blk', (0.01, 0.01, 0.012), 0.2), seg=12)
    G['turtle'] = group('ttg', made(tt)); cn = BS.tex_mat('cone', 'noise', (0.55, 0.28, 0.09), (0.72, 0.42, 0.16), scale=30, bump=0.5); pk = flat('ice', (0.95, 0.42, 0.52), 0.45); mt = flat('ice2', (0.45, 0.82, 0.66), 0.45)
    G['cone'] = sweep('cn', [(0, 0, -.17), (0, 0, .17)], lambda t: 0.008 + 0.082 * t, cn, 20); G['sc'] = [ball((0, 0, 0), .115, pk), ball((0, 0, 0), .10, mt)]; G['bits'] = [ball((0, 0, -5), R.uniform(.014, .034), pk if i % 2 else mt, seg=10) for i in range(26)]; G['bv'] = [(R.uniform(-1.3, 1.3), R.uniform(-1.4, .4), R.uniform(1.0, 2.8)) for _ in range(26)]
    q = random.Random(3); G['splat'] = group('spg', made(lambda: [ball((.20 * math.cos(a) * r_, .20 * math.sin(a) * r_, .01), q.uniform(.07, .14), pk if i % 3 else mt, (1, 1, .32), 20) for i, (a, r_) in enumerate([(i * 2.4, .25 + .08 * i) for i in range(13)])]))
    G['cloth'] = ball((0, 0, -5), .11, flat('clo', (0.93, 0.92, 0.90), 0.8), (1.2, .5, .8), 20); G['hatc'] = hat_(); G['hatc'].hide_render = True
    G['blades'] = []
    for x, y, s, ob in G['mills']:
        hub = V((x, y - 1.9 * s, 7.0 * s)); bl = [o for o in ob if o.name.startswith(('bl', 'sl'))]; e = bpy.data.objects.new('hub', None); bpy.context.collection.objects.link(e); e.location = hub
        for o in bl: o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-hub)
        G['blades'].append(e)
    bpy.context.view_layer.update(); hit = None
    for zz in (3.0,):
        hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), V((SPX, SPY, zz)), V((0, 0, -1)))
    print('BONNET', hit[0], [round(v_, 2) for v_ in hit[1]], hit[4] and hit[4].name); G['bon'] = hit[1].copy() + V((0, 0, .012)); G['bn'] = hit[2].copy(); [dup_now(*q_) for q_ in late]
    cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 900
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 6)); y.use_denoising = True; y.denoising_quality = 'FAST'; y.max_bounces = 2; y.diffuse_bounces = 1; y.glossy_bounces = 1; y.transparent_max_bounces = 10; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .08
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc
SPX, SPY = -2.22, 4.32


# ------------------------------------------------------------------ acting: painter
def pry(f):                                                                           # roller along the last stroke: three pushes, each longer
    k = seg(f, 0, 50); return lerp(-1.30, -2.52, ease(k) * .45 + k * .55) + .17 * math.sin(2 * math.pi * f / 17) * (1 - seg(f, 40, 50))
QP0, QP1 = V((1.62, -.55, .02)), V((2.72, 3.30, .02)); W0, W1 = 70, 142
def painter(f, cam):
    k = KQ; Pr = dict(RR.idle(f / 46)); P_ = QP0.copy(); ang = 318; e = 'busy'; D = DQ; pr = None
    if f < 70:
        y = pry(min(f, 50)); up = E_(f, 53, 64); v = math.cos(2 * math.pi * f / 17) * (f < 46); Pr['lean_side'] = (-9 - 4.5 * math.sin(2 * math.pi * f / 17) * (f < 46)) * (1 - up) + 4 * math.sin(math.pi * seg(f, 53, 68)); Pr['hip_dy'] = (.10 + .05 * v) * (1 - up) + .04 * math.sin(math.pi * seg(f, 55, 66)); Pr['breathe'] = 0
        tip = V((lerp(1.60, 1.70, up), y - .05 * up, .09 + .55 * up)); top = V((1.32 - .05 * v + .10 * up, P_.y - .09, .98 + .03 * v + .55 * up)); pr = (tip, top)
        for s, q in ((1, .97), (-1, .84 if up < .5 else .80)): Pr.setdefault('arms', {}); Pr['arms'][s] = T.reach(k, Pr, ang, s, *on_card(P_, D, cam, tip.lerp(top, q)), 0.14, 0.03)
        Pr['legs'] = {1: [(0.04, 0.46, 0.22 * (1 - up)), (0.05, 1.0 - Pr['hip_dy'] / 1.1, 0.24 * (1 - up) + .05)], -1: [(-0.02, 0.44, 0.04), (-0.04, 1.0 - Pr['hip_dy'] / 1.1, -0.30 * (1 - up) - .05)]}; e = 'busy' if f < 52 else blink(f, 52, 'busy', 'happy'); return k, P_, ang, Pr, e, pr
    # carries the roller up along the words, proud steps
    t = seg(f, W0, W1); t = t * t * (3 - 2 * t) * .35 + t * .65; P_ = QP0.lerp(QP1, t); P_.x += .55 * math.sin(math.pi * min(1, t * 1.5)) * (t < .667); ang = lerp(318, 405, E_(f, 66, 80)); ang = lerp(ang, 322, E_(f, 138, 150)) if f > 137 else ang; e = 'happy' if f < 100 else 'smug'
    if f < W1:
        p = ((f - W0) % 18) / 18; w = E_(f, W0 - 2, W0 + 6) * (1 - E_(f, W1 - 6, W1)); wk = RR.walk(p); Pr = dict(Pr, legs=wk['legs']) if w > .3 else Pr; Pr['hip_dy'] = -.05 * abs(math.sin(2 * math.pi * p)) * w + .03; Pr['lean_side'] = 3 * math.sin(2 * math.pi * p) * w; sw = math.sin(2 * math.pi * p)
        Pr['arms'] = {1: T.reach(k, Pr, 45, 1, .62, 1.28, .12, .05), -1: [(-.28, .32, .16 * sw), (-.30, .62, .30 * sw)]}
    # stands proud with the roller like a flag pole; the cars come
    st = E_(f, W1 - 4, W1 + 8); jolt = lambda f0: RR.aoxs(f - f0, 0, 3, 2, 8, 0, .3) if f >= f0 else 0
    if f >= W1 - 2:
        Pr['arms'] = {1: T.reach(k, Pr, ang % 360, 1, .78, 1.22, .12, .06), -1: mixP(st, RR.default_arm(-1), [(-.42, .22, -.02), (-.20, .48, .06)])}; Pr['hip_dy'] = .02 + .03 * math.sin(math.pi * seg(f, W1 - 2, W1 + 9)); Pr['lean_side'] = 1.5 * math.sin(f * .16)
        e = blink(f, W1 + 4, 'smug', 'lookL') if f < 172 else 'shocked'
    if f >= CT[0] - 2:                                                                # each car: wind pushes him back, knees bend
        j = sum(jolt(c) for c in CT); Pr['lean_side'] = 11 * min(1.2, j) + 2 * math.sin(f * 1.1); Pr['hip_dy'] = .06 * min(1, j) + .03; Pr['head_dy'] = -.03 * min(1, j); e = 'shocked'; Pr['arms'][-1] = mixP(E_(f, CT[0], CT[0] + 5), Pr['arms'][-1], [(-.40, -.05, .10), (-.62, -.38 - .06 * math.sin(f * .8), .18)])
        if f >= HT0:                                                                  # hat is gone: runs under it, arm up, jumps, it lands on his head
            k = 'wr_quiet0' if f < HT1 else KQ; P_ = P_ + V((HX * E_(f, HT0 + 8, HT1 - 4), 0, 0)); u = E_(f, HT0 + 3, HT0 + 10) * (1 - E_(f, HT1 + 6, HT1 + 14)); ang = lerp(ang, 346, E_(f, HT0 + 6, HT0 + 14)); ph = 2 * math.pi * (f - HT0 - 8) / 12; mv = E_(f, HT0 + 8, HT0 + 11) * (1 - E_(f, HT1 - 7, HT1 - 4))
            Pr['arms'][-1] = mixP(u, Pr['arms'][-1], [(-.44, -.40, .08), (-.34, -.98 - .06 * math.sin(f), .14)]); Pr['lean_side'] = Pr['lean_side'] * (1 - u) - 5 * u; hop = math.sin(math.pi * seg(f, HT1 - 5, HT1 + 5)); Pr['air'] = .22 * hop; sq = math.sin(math.pi * seg(f, HT1 + 4, HT1 + 13)); Pr['hip_dy'] = .03 + .12 * sq
            Pr['legs'] = {s: [(s * .05, .5 - .10 * max(0, math.cos(ph + (s > 0) * math.pi)) * mv - .05 * sq, .14 * mv), (s * .06, 1. - .15 * max(0, math.sin(ph + (s > 0) * math.pi)) * mv - .12 * hop - Pr['hip_dy'] / 1.1, .22 * math.cos(ph + (s > 0) * math.pi) * mv)] for s in S1}
            e = 'shocked' if f < HT0 + 12 else 'wideO' if f < HT1 else blink(f, HT1, 'eye_wide', 'deadpan') if f < HT1 + 12 else blink(f, HT1 + 12, 'deadpan', 'lookL'); Pr['arms'][1] = T.reach(KQ, Pr, ang % 360, 1, .78, 1.22, .12, .06)
    Pr['breathe'] = 0; return k, P_, ang % 360, Pr, e, None
CT = (178, 198, 219); HT0, HT1, HX = 180, 236, -.30                                  # cars pass him; hat leaves, hat lands


# ------------------------------------------------------------------ acting: rich man
RP0, RP1, RP2 = V((-2.04, 1.10, .035)), V((-2.78, 2.62, .035)), V((-2.80, 3.02, .035)); TH = 326; TL = TH + 3; HIT = 350; DROP = 361
def cone_hand(k, Pr, ang, tx, ty): return T.reach(k, Pr, ang, 1, tx, ty, .10, .10)
def rich(f, cam, S):
    k = KR; Pr = dict(RR.idle(f / 40)); P_ = RP0.copy(); ang = 30; e = 'smug'; cone = None; D = DR; Pr['breathe'] = 0
    if S == 'A':                                                                      # enjoys his ice cream and watches: lick every 40 frames
        q = (f % 40); l = E_(q, 6, 14) * (1 - E_(q, 22, 30)); b = math.sin(f * .13); Pr['lean_side'] = 2.5 * b - 3 * l; Pr['hip_dy'] = .02 + .02 * b; h = (lerp(.80, .36, l), lerp(1.55, 1.52, l)); Pr['arms'] = {1: cone_hand(k, Pr, ang, *h), -1: [(-.36, .24, -.02), (-.22, .50, .06)]}; Pr['over'] = (1,); e = 'lick' if 12 < q < 24 and f < 80 else 'lookR'
        if f >= 80:                                                                   # strolls out of the picture, so the frame edge never cuts him in half
            w = E_(f, 82, 88); ang = lerp(30, -60, E_(f, 80, 87)); p = ((f - 82) % 14) / 14; Pr['legs'] = RR.walk(p)['legs'] if w > .3 else Pr.get('legs', {}); Pr['lean_side'] = -4 * w + 2 * math.sin(2 * math.pi * p) * w; Pr['hip_dy'] = .03 - .04 * abs(math.sin(2 * math.pi * p)) * w; P_.x -= .062 * max(0, f - 84); e = 'smug'
            Pr['arms'] = {1: cone_hand(k, Pr, ang, lerp(.80, .62, w), 1.5), -1: [(-.34, .30, .02), (-.36, .62, .10)]}; h = (lerp(.80, .62, w), 1.5)
        return k, P_, ang, Pr, e, h
    if S == 'B':
        amp = .55 + .45 * E_(f, 262, 285); r = math.sin((f - 245) * 2 * math.pi / 13); r2 = abs(r); wind = E_(f, TH - 11, TH - 3) * (1 - E_(f, TH - 2, TH + 2)); fl = E_(f, TH - 2, TH + 2); sh = E_(f, HIT + 3, HIT + 7)
        Pr['lean_side'] = amp * (-5 + 11 * r) * (1 - fl) + 9 * wind; Pr['hip_dy'] = .03 + amp * .085 * r2 * (1 - fl) + .06 * wind; Pr['head_dy'] = -.055 * r2 * amp * (1 - fl); e = 'laughing'
        pt = 0; bel = E_(f, 250, 258)
        pp = E_(f, 256, 264) * (1 - E_(f, 292, 302)); jab = max(0, math.sin((f - 256) * 2 * math.pi / 13)); h0 = (lerp(.78, 1.02 + .10 * jab, pp), lerp(1.62 + .07 * r, 1.50 + .05 * jab, pp)); h = (lerp(h0[0], .70, wind), lerp(h0[1], 1.12, wind)); h = (lerp(h[0], .86, fl), lerp(h[1], 2.35, fl))
        Pr['legs'] = {s: [(s * .08, .48 - .05 * r2 * amp, .05), (s * .07, 1. - Pr['hip_dy'] / .76, 0)] for s in S1}
        Pr['arms'] = {-1: mixP(bel, mixP(pt, [(-.34, .30, .28), (-.02, .50, .46)], [(-.50, .05, .24), (-.86, -.02 - .05 * r, .34)]), [(-.34, .34, .28), (.0, .54 - .04 * r, .46)])}
        if f >= TH + 2:                                                               # sees it fly, runs after it, both arms out, then freezes
            t = seg(f, TH + 4, HIT); P_ = RP0.lerp(RP1, t * t * (3 - 2 * t) * .5 + t * .5); ph = 2 * math.pi * (f - TH) / 11; mv = 1 - E_(f, HIT - 4, HIT); a = E_(f, TH + 2, TH + 8); ang = lerp(30, 44, a); e = 'shocked'
            hop = math.sin(math.pi * seg(f, HIT + 2, HIT + 11)); Pr['air'] = .15 * hop; Pr['lean_side'] = -8 * a * mv + 7 * hop + 2.2 * math.sin(f * 1.7) * sh * (1 - E_(f, HIT + 16, HIT + 24)); Pr['hip_dy'] = .04 + .07 * math.sin(math.pi * seg(f, HIT + 10, HIT + 18))
            Pr['legs'] = {s: [(s * .06, .48 - .12 * max(0, math.cos(ph + (s > 0) * math.pi)) * mv, .16 * mv), (s * .07, 1. - .18 * max(0, math.sin(ph + (s > 0) * math.pi)) * mv - .1 * hop - Pr['hip_dy'] / .76, .26 * math.cos(ph + (s > 0) * math.pi) * mv)] for s in S1}
            h = (lerp(.86, .95, a), lerp(2.35, 1.75 + .06 * math.sin(f * .6), a)); h = (lerp(h[0], .82, sh), lerp(h[1], 1.30, sh)); Pr['arms'][-1] = mixP(a, Pr['arms'][-1], [(-.42, .02, .20), (-.72, -.14 + .07 * math.sin(f * .7), .34)]); Pr['arms'][-1] = mixP(sh, Pr['arms'][-1], [(-.52, -.28, .04), (-.36, -.70, .14)]); e = 'shocked' if f < HIT + 16 else blink(f, HIT + 16, 'shocked', 'freeze')
        if f >= DROP: h = None                                                        # his hand opens: the cone falls
        hh = h or (.82, 1.30 - .05 * E_(f, DROP, DROP + 3)); Pr['arms'][1] = cone_hand(k, Pr, ang, *hh)
        if f >= 366:                                                                  # one step to the bonnet, wipes, chest out, fist
            st = seg(f, 368, 378); P_ = RP1.lerp(RP2, st * st * (3 - 2 * st)); w = E_(f, 370, 377) * (1 - E_(f, 398, 405)); u = math.sin((f - 378) * 2 * math.pi / 9) * (f >= 376); ang = lerp(44, 36, E_(f, 368, 376)); ang = lerp(ang, 14, E_(f, 398, 408)); s0 = G['bon'] + V((.10 * u, -.05, .10)); tx, ty = on_card(P_, D, cam, s0); lk = P_.x
            bt = [E_(f, a, a + 4) * (1 - E_(f, a + 6, a + 13)) for a in (408, 421, 432)]; pump = max(bt); ch = E_(f, 403, 412); ss = math.sin(math.pi * seg(f, 368, 378)); Pr['lean_side'] = 6 * w + 2 * u * w - 4 * ch + 6 * pump + 1.2 * math.sin(f * .15); Pr['hip_dy'] = .03 + .04 * w + .05 * pump + .015 * math.sin(f * .2); Pr['head_dy'] = .02 * pump; Pr['air'] = 0
            Pr['legs'] = {s: [(s * .08, .48 - .10 * ss * (s > 0) - .04 * pump, .05 + .12 * ss * (s > 0)), (s * .07, 1. - .10 * ss * (s > 0) - Pr['hip_dy'] / .76, .10 * ss * (s > 0))] for s in S1}
            a0 = Pr['arms'][1]; wa = T.reach(k, Pr, ang, 1, tx, ty, .08, .05); pat = T.reach(k, Pr, ang, 1, .88, .98, .08, .06); Pr['arms'][1] = mixP(E_(f, 398, 406), mixP(E_(f, 369, 376), a0, wa), pat)
            Pr['arms'][-1] = mixP(E_(f, 400, 408), mixP(E_(f, 368, 376), Pr['arms'][-1], [(-.38, .22, -.02), (-.22, .50, .06)]), [(-.48, .04, .14), (-.56, -.44 - .20 * pump, .24)])
            m_ = talk(f, 'sneer' if f < 402 else 'smirk'); e = 'freeze' if f < 370 else blink(f, 370, 'freeze', 'cry_' + m_) if f < 374 else ('cry_' if f < 402 else 'say_') + m_
        return k, P_, ang, Pr, e, h
# ------------------------------------------------------------------ camera: (frame, position, look at, lens, roll)
CAMS = {'A': [(0, (1.02, -4.25, .52), (1.42, -1.2, .78), 27.5, -3.0), (24, (.86, -4.70, .95), (1.30, -1.0, .80), 27.5, -2.2), (62, (-.35, -6.75, 4.35), (.22, .2, 1.80), 27.5, -.6), (84, (-.55, -6.45, 5.05), (.30, 1.6, 1.75), 27.5, .4), (116, (-.35, -4.55, 4.60), (.72, 4.0, 1.10), 27.5, 1.2), (146, (-.75, -2.10, 3.00), (1.58, 4.6, 1.05), 27.5, 1.2), (174, (-1.15, -.70, 1.95), (2.02, 4.6, 1.16), 27.5, .4), (214, (-1.50, -.40, 1.66), (1.95, 4.2, 1.45), 27.5, -.8), (255, (-.95, .35, 1.50), (2.05, 4.0, 1.28), 27.5, -1.6)],
        'B': [(245, (.95, -2.55, 1.80), (-1.52, 1.4, 1.16), 27.5, 1.8), (285, (.25, -1.95, 1.28), (-1.72, 1.3, 1.16), 27.5, .6), (318, (-.24, -1.50, 1.24), (-1.88, 1.6, 1.28), 27.5, -.5), (350, (-.02, -.95, 2.15), (-2.30, 3.2, 1.02), 27.5, -1.4), (378, (-.60, -.30, 1.80), (-2.40, 3.3, 1.05), 27.5, -.6), (408, (-1.22, .22, 1.35), (-2.62, 3.2, 1.18), 27.5, .6), (453, (-1.90, .66, 1.06), (-2.78, 3.2, 1.30), 27.5, 1.6)]}
def camera(S, f):
    K = CAMS[S]; i = max(0, min(len(K) - 2, next((j for j in range(len(K) - 1) if f < K[j + 1][0]), len(K) - 2))); a, b = K[i], K[i + 1]; pa, nb = K[max(0, i - 1)], K[min(len(K) - 1, i + 2)]; dt = b[0] - a[0]; t = (f - a[0]) / dt
    def he(p0, p1, p2, p3): m1 = (p2 - p0) / max(1, b[0] - pa[0]) * dt * .8; m2 = (p3 - p1) / max(1, nb[0] - a[0]) * dt * .8; return (2 * t ** 3 - 3 * t * t + 1) * p1 + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * p2 + (t ** 3 - t * t) * m2
    v = lambda n: V([he(*[q[n][c] for q in (pa, a, b, nb)]) for c in range(3)]); return v(1), v(2), he(*[q[3] for q in (pa, a, b, nb)]), he(*[q[4] for q in (pa, a, b, nb)])


def apply(sc, S, f):
    cam, tgt, lens, roll = camera(S, f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(roll)); c.data.lens = lens; hide = V((0, 0, -50)); act = []
    q = painter(f, cam); act.append(q[:5]); r_ = rich(f, cam, S); act.append(r_[:5]); RA = []; act += TW.people(f, cam, S)
    for k, P_, ang, Pr, e in act:
        o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=T.H[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = T.H[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * T.H[k]); o['rot'] = 0.0; RA.append(o)
    B5._old_place(RA, tuple(cam)); TW.apply(f, cam, S)
    # roller: on the ground, on the way up, then like a flag pole beside him
    P_, ang = q[1], q[2]
    if q[5]: tip, top = q[5]
    if not q[5] or f > 62:
        w = E_(f, 62, 72); hx = lerp(.62, .78, E_(f, W1 - 4, W1 + 8)); hy = lerp(1.28, 1.22, E_(f, W1 - 4, W1 + 8)); hp = off_card(P_, DQ, cam, hx, hy + q[3].get('air', 0) - q[3].get('hip_dy', 0) * .5, .09); sway = .03 * math.sin(f * .35); a = hp + V((.22 + sway, 0, .95)); b = hp + V((-.05, 0, -.72))
        tip, top = (tip.lerp(a, w), top.lerp(b, w)) if q[5] else (a, b)
    d = top - tip; pl = G['pole']; rot_to(pl, d); st = .12 / d.length; pl.location = tip + d * st; pl.scale = (1, 1, d.length * (1 - st) + (.05 if f < 60 else 0)); G['roll'].location = tip; up = E_(f, 56, 72); G['roll'].rotation_euler = (math.pi * up, 0, 0)
    for i, o in enumerate(G['drops']):                                                 # wet paint flicks off the roller
        q = random.Random(i); t0 = q.uniform(-4, 46); t = ((f - t0) % 100) / 30; b = V((1.60 + q.uniform(-.2, .2), pry(max(0, min(50, t0))), .10)); pz = b + V((q.uniform(-.9, .9), q.uniform(-1.5, .1), q.uniform(1.6, 3.0))) * t - V((0, 0, 4.9 * t * t)); o.location = pz if S == 'A' and f < 80 and pz.z > .02 else hide
    yb = min(pry(i) for i in range(0, min(f, 50) + 1)); y0, y1 = G['yy']; lo = y0 if f >= 50 else min(yb, y1 - .01); m = G['lastY'].data; u = m.uv_layers[0]
    for i in (0, 1): m.vertices[i].co.y = lo; u.data[i].uv[1] = (lo - W.Y0) / W.PL
    m.update()
    G['turtle'].location = (-1.95 + .0011 * f, -.36 + .0004 * f, .006 * abs(math.sin(f * .2))); G['turtle'].rotation_euler = (0, math.radians(1.6 * math.sin(f * .2)), 0)
    for e_, w in zip(G['blades'], (.9, -.8, 1.0)): e_.rotation_euler = (0, math.radians(w * f), 0)
    for o, t0 in zip(G['cars'], CT):                                                  # 16 m/s, nose follows the road
        y = QP1.y - (f - t0) * .53; o.location = (W.bend(y) + .82, y, .015 * math.sin(f * 1.3 + t0)) if S == 'A' and -9 < y < 62 else hide; o.rotation_euler = (0, 0, -math.atan2(W.bend(y + .5) - W.bend(y - .5), 1.0))
    # hat
    hc = G['hatc']; hc.hide_render = not (S == 'A' and HT0 <= f < HT1)
    if not hc.hide_render:
        t = seg(f, HT0, HT1); hz = lambda P: P[2] + (RS.S[KQ]['legs_k'] - T.heady(KQ) - G['hat']['cy']) * DQ; a = QP1 + V((-.05, -.06, hz(QP1))); b = QP1 + V((HX - .02, -.06, hz(QP1) + .10)); p = a.lerp(b, t); p.z += 4 * t * (1 - t) * .95; p.x += .55 * math.sin(math.pi * t) * math.cos(3 * t); ro = 360 * 2 * ease(t) + 14 * math.sin(f * .5) * (1 - t); dd = cam - p; hc.location = p; hc.scale = (G['hat']['w'] * DQ, 1, G['hat']['h'] * DQ); hc.rotation_euler = (0, math.radians(ro), math.atan2(dd.y, dd.x) + math.pi / 2)
    # ice cream
    cn = G['cone']; h = r_[5]; fly = S == 'B' and f >= TL; cone_top = None
    if h:
        L = math.radians(r_[3].get('lean_side', 0)); hp = off_card(r_[1], DR, cam, h[0], h[1], .09); tl = .10 if S == 'A' else .28; dv = V((tl + math.sin(L) * .5, 0, 1)).normalized(); cn.location = hp + dv * .05; rot_to(cn, dv); cone_top = hp + dv * .22
    elif S == 'B':
        c0 = off_card(rich(DROP - 1, camera('B', DROP - 1)[0], 'B')[1], DR, camera('B', DROP - 1)[0], .82, 1.30, .09) + V((.02, 0, .05)); tt = (f - DROP) / 30; z = c0.z - 4.9 * tt * tt; ld = .10; b2 = max(0, .16 * math.sin(math.pi * seg(f, DROP + 14, DROP + 22))); cn.location = (c0.x + .25 * min(tt, .75), c0.y - .10 * min(tt, .75), max(z, ld + b2)); q = E_(f, DROP, DROP + 15); rot_to(cn, V((math.sin(1.55 * q), .2 * q, math.cos(1.55 * q))))
    else: cn.location = hide
    if fly and 'p0t' not in G:                                                        # the scoops leave from the cone at the top of the swing, never from below it
        cm = camera('B', TL - 1)[0]; rr = rich(TL - 1, cm, 'B'); dv = V((.28 + math.sin(math.radians(rr[3].get('lean_side', 0))) * .5, 0, 1)).normalized(); G['p0t'] = off_card(rr[1], DR, cm, rr[5][0], rr[5][1], .09) + dv * .22 + V((.015, 0, .105))
    sA, sB = G['sc']; sp = G['splat']; t = seg(f, TL - 1, HIT)
    if not fly: sA.location = cone_top + V((0, 0, .04)); sB.location = cone_top + V((.03, -.01, .17)); sA.scale = sB.scale = (1, 1, 1)
    elif S == 'B' and f < HIT:
        p = G['p0t'].lerp(G['bon'], t); p.z += 4 * t * (1 - t) * 1.15; wa = 9 * t - math.pi / 2; w = V((math.cos(wa), 0, math.sin(wa))) * lerp(.065, .11, min(1, t * 6)); sA.location = p + w; sB.location = p - w; sA.scale = sB.scale = (1, 1, 1 + .12 * math.sin(18 * t))
    else: sA.location = sB.location = hide
    wipe = E_(f, 379, 398) if S == 'B' else 0; on = S == 'B' and f >= HIT and wipe < .97; s = E_(f, HIT - 1, HIT + 3) + .18 * math.exp(-(f - HIT) / 4) * math.cos((f - HIT) * .9) if on else 0
    sp.location = G['bon'] + V((0, 0, 0)) if on else hide; rot_to(sp, G['bn']); sp.scale = (max(.01, s * (1 - .75 * wipe)), max(.01, s * (1 - .65 * wipe)), max(.01, s * (1 - .8 * wipe)))
    for i, (o, v) in enumerate(zip(G['bits'], G['bv'])):
        w2 = f >= 380; src, tt = G['bon'], (f - 381 - (i % 14)) / 30 if w2 else (f - HIT) / 30; p = src + V((v[0], v[1], v[2])) * max(tt, 0) * (.8 if w2 else 1) - V((0, 0, 4.9 * max(tt, 0) ** 2)); o.location = p if 0 < tt < .8 and p.z > .03 and S != 'A' else hide
    cl = G['cloth']; vis = S == 'B' and 372 <= f < 404
    if vis: u_ = math.sin((f - 380) * 2 * math.pi / 9); dirc = (cam - G['bon']).normalized(); cl.location = (G['bon'] + V((.10 * u_ * (f >= 376), 0, .07)) + dirc * .10); cl.scale = [x * min(E_(f, 371, 376), 1 - E_(f, 397, 404)) + .001 for x in (1.2, .6, .7 + .15 * u_)]
    else: cl.location = hide


if __name__ == '__main__':
    fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

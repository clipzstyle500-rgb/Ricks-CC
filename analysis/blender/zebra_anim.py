#!/usr/bin/env python3
"""Zebra cows video, takes A + B: shots 1-6 (0-12.4 s, frames 0-371) in ONE unbroken camera path. Look = zebra_farm.py.
wet brush on the cow > the village laughs behind the fence > the lady with her best cow > she falls into her milk > "Nice zebras!" > the zoo truck and the real zebra
python zebra_anim.py --frames 0,60,120 | --range 0 382  [--scale 66.67] [--samples 6]  -> $GTFR/A0000.png ;  --cam = only measure the camera"""
import os, sys, math, random, time
A_ = sys.argv[1:]; OUT = os.environ.setdefault('GTFR', '/tmp/claude-0/s/543218172822/scratchpad/zebra'); os.makedirs(OUT, exist_ok=True); sys.argv = ['x', os.path.join(OUT, 'x.png')]
import zebra_farm as Z
from zebra_farm import *
import wifi_town as TW2, bugatti_anim as BA
from scipy.interpolate import CubicSpline, PchipInterpolator
opt = lambda n, d: A_[A_.index(n) + 1] if n in A_ else d
seg, ease, lerp, E_, blink = B5.seg, B5.ease, B5.lerp, B5.E_, B5.blink; G = {}; q = random.Random(5); pi = math.pi; sin, cos = math.sin, math.cos
VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../rio_clips/voice/zebra_cows_dialogue.mp3')
RS.S['zf_ladym'] = dict(RS.S['zf_lady2'], milk=True)
KF, KL, KM = 'zf_farmer2', 'zf_lady2', 'zf_ladym'; HT = {KF: 1.74, KL: 1.72, KM: 1.72, 'zf_driver': .86, 'pt_teen': 1.80, 'pt_granny': 1.62, 'pt_baker': 1.86, 'pt_lady': 1.68}
for k_, h_ in HT.items(): B5.SPEC[k_] = k_; T.DM[k_] = h_ / 2.69; T.H[k_] = h_
FA = V((-1.10, .22, 0)); LY = 9.6; LP = V((6.62, -.25, 0)); TUB = V((7.98, -.12, 0)); TS = 1.34; MILK = .315 * TS
CAST = (('pt_teen', (1.95, 3.15), 330, 'point', 0), ('pt_granny', (2.66, 2.74), 334, 'belly', 9), ('pt_baker', (3.40, 3.12), 330, 'slap', 4), ('pt_lady', (4.08, 2.72), 326, 'hop', 14))
COWS = [('zebra', 150, -.02, .98, 34, 0, 1.56, .30), ('zebra', 95, -5.6, 6.6, 60, 3, 1.40, .42), ('zebra', 200, -2.75, 7.0, -68, 1, 1.40, .4), ('zebra', 95, .30, 6.6, 60, 2, 1.36, .4), ('brown', 95, 5.62, 1.10, 24, 5, 1.50, .22)]


def hz(x, y): return 2.3 * ss(2.4, 9.0, y) * (1 + .05 * sin(x * .35 + 1)) + 3.2 * ss(12.5, 55, y) * (.75 + .25 * sin(x * .07 + 2)) + .02 * sin(x * 1.1) * sin(y * .9) * ss(1, 3, y)
Z.hz = hz


# ------------------------------------------------------------------ milk on her hat and shoulders (drawn on the card)
_draw = RR.draw_rig
def draw_rig(sp, ang, P_, expr, size, *a, **k):
    from PIL import Image, ImageFilter
    im = _draw(sp, ang, P_, expr, size, *a, **k)
    if not sp.get('milk'): return im
    A = np.array(im).astype(np.float32); H_, W_ = A.shape[:2]; D = .42 * W_ * .62; r, g, b, al = [A[..., i] for i in range(4)]; red = (r > 120) & (g < 95) & (b < 105) & (al > 200); cut = int(np.where(red.any(1))[0].min() + .62 * D); mk = np.zeros((H_, W_), bool); rs = np.random.RandomState(3); xs = np.arange(W_)
    lab = lambda n, a0: sum(a_ * np.sin(xs / D * w + p) for a_, w, p in zip((.5, .3, .35), (7 * n, 13 * n, 23 * n), (rs.rand(3) * 6))) * a0
    for y0, y1, base, amp in ((0, cut, .16, .12), (cut, H_, .20, .15)):
        s = red[y0:y1]; has = s.sum(0) > 6; top = np.where(has, s.argmax(0), 10 ** 6) + y0
        if y0: hh = top < np.percentile(top[has], 45) if has.any() else has; has = has & hh
        L = (base + lab(1.0, amp)).clip(.03, .34) * D; yy = np.arange(H_)[:, None]; mk |= has[None] & (yy >= top[None] - .03 * D) & (yy <= top[None] + L[None]) & (al > 200) & ((yy < y1) if y1 < H_ else True)
    m = np.array(Image.fromarray((mk * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255; ins = np.clip((m - .5) * 7 + .5, 0, 1) * (al / 255); big = np.array(Image.fromarray((ins * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))).astype(np.float32) / 255 * (al > 200)
    dark = (r + g + b < 130) & (al > 200); ins = ins * ~dark; sh = np.array(Image.fromarray((ins * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255
    for i, (c, o) in enumerate(((250, 38), (247, 30), (238, 44))): A[..., i] = A[..., i] * (1 - big) + o * big; A[..., i] = A[..., i] * (1 - ins) + c * (.86 + .14 * sh) * ins
    return Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA')
RR.draw_rig = draw_rig


# ------------------------------------------------------------------ helpers
def on_card(P_, D, cam, w): P_, w, cam = V(P_), V(w), V(cam); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); d = w - cam; t = (P_ - cam).dot(n) / d.dot(n); h = cam + d * t; rt = V((-n.y, n.x, 0)); p = h - P_; return p.dot(rt) / D, p.z / D
def off_card(P_, D, cam, tx, ty, front=.07): P_ = V(P_); n = V((cam[0] - P_.x, cam[1] - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); return P_ + rt * tx * D + V((0, 0, ty * D)) + n * front
def rch(k, Pr, ang, s, tx, ty, droop=.12, out=0.):
    b = RS.S[k].get('build', 1); sk = RS.S[k].get('sho_k', .36); a = math.radians(360 - ang if ang > 180 else ang); el, hd = reach(k, Pr, ang, s, tx, ty, droop, out); dx = s * .8 * b * (.36 - sk) * cos(a)
    hd = (hd[0], hd[1], hd[2] + dx / sin(a)) if sin(a) > .3 else (hd[0] + dx, *hd[1:]); return [(hd[0] * .5 + out * s, hd[1] * .5 + droop, hd[2] * .5), hd]
def grp(n, objs):
    e = bpy.data.objects.new(n, None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update()
    for o in objs: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    return e
def rot_to(o, d): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized())
def rms():
    if 'rms' not in G: import librosa; y, sr = librosa.load(VO, sr=24000, duration=14); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rms'] = v / np.percentile(v[248:320], 95)
    return G['rms']
HID = V((0, 0, -60))


# ------------------------------------------------------------------ set
YS = -.02                                                                                 # where on the cow the wet stripe goes (rest coordinates)
def wet_stripe(m):
    """A clean white place on the cow; a wet black stripe grows down in it (value node 'zb' = how far the brush is)."""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; bs = nt.nodes['Principled BSDF']; col = bs.inputs['Base Color'].links[0].from_socket; at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE'); sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0]); zb = N('ShaderNodeValue'); zb.name = 'zb'
    def M_(op, a, b=0.):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)): (L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v))
        return n.outputs[0]
    def st(v, e, w): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = e - w; r.inputs[2].default_value = e + w; L(v, r.inputs[0]); return r.outputs[0]
    def noise(s, sc_=(1, 1, 1)): mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc_; L(at.outputs['Vector'], mp.inputs[0]); t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = s; L(mp.outputs[0], t.inputs['Vector']); return M_('SUBTRACT', t.outputs[0], .5)
    def mix(f, a, b): n = N('ShaderNodeMixRGB'); L(f, n.inputs[0]); L(a, n.inputs[1]) if hasattr(a, 'links') else setattr(n.inputs[1], 'default_value', (*a, 1)); n.inputs[2].default_value = (*b, 1); return n.outputs[0]
    dy = M_('ABSOLUTE', M_('ADD', M_('SUBTRACT', sp.outputs[1], YS), M_('MULTIPLY', noise(5), .05))); side = M_('LESS_THAN', sp.outputs[0], 0.); hi = st(sp.outputs[2], .55, .03)
    pl = M_('MULTIPLY', M_('MULTIPLY', M_('SUBTRACT', 1., st(dy, .165, .012)), side), hi); c = mix(pl, col, (.84, .82, .77))
    bris = M_('ADD', dy, M_('MULTIPLY', noise(1, (1, 60, 3)), .030)); end = M_('ADD', M_('SUBTRACT', sp.outputs[2], zb.outputs[0]), M_('MULTIPLY', noise(1, (30, 45, 1.5)), .16)); blk = M_('MULTIPLY', M_('MULTIPLY', M_('SUBTRACT', 1., st(bris, .066, .006)), side), st(end, 0., .008)); c = mix(blk, c, (.010, .010, .012)); L(c, bs.inputs['Base Color'])
    r0 = bs.inputs['Roughness'].links; mr = N('ShaderNodeMixRGB'); L(blk, mr.inputs[0]); L(r0[0].from_socket, mr.inputs[1]) if r0 else setattr(mr.inputs[1], 'default_value', (.4, .4, .4, 1)); mr.inputs[2].default_value = (.10, .10, .10, 1); L(mr.outputs[0], bs.inputs['Roughness']); return zb
def bakecow(i, kind, f, x, y, rz, seed, h, lid):
    o = FC.cow(kind, f, x, y, hz(x, y) - .02 * (y > 3), rz, h, seed, lid=lid); me = o.data; n = len(me.vertices); a = np.empty(n * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); R = np.zeros((n, 3)); R[:len(FC.C['rest'])] = np.array(FC.C['rest']); R[len(FC.C['rest']):] = (0, -1.05, 1.0)
    s_ = lambda e0, e1, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - e0) / (e1 - e0), 0, 1)); hw = s_(.62, .98, -R[:, 1]) * s_(.55, .75, R[:, 2]); tl = s_(R[:, 1].max() - .20, R[:, 1].max() - .06, R[:, 1]); tl = tl * s_(0, .9, 1.25 - R[:, 2]); by = s_(.62, .85, R[:, 2]) * (1 - hw); pv = np.array([0, *a[(hw > .2) & (hw < .7)].mean(0)[1:]]); return dict(o=o, a=a, R=R, hw=hw, tl=tl, by=by, pv=pv)
def movecow(c, yaw, pitch, tail, br):
    a = c['a'].copy(); a[:, 0] *= 1 + br * c['by']; a[:, 0] += tail * c['tl'] ** 1.5 * .45; w = c['hw']; d = a - c['pv']; ya, pa = yaw * w, pitch * w; y1 = d[:, 1] * np.cos(pa) - d[:, 2] * np.sin(pa); z1 = d[:, 1] * np.sin(pa) + d[:, 2] * np.cos(pa); x1 = d[:, 0] * np.cos(ya) - y1 * np.sin(ya); y2 = d[:, 0] * np.sin(ya) + y1 * np.cos(ya); b = c['pv'] + np.stack([x1, y2, z1], 1); c['b'] = b; me = c['o'].data; me.vertices.foreach_set('co', b.ravel()); me.update()
def stroke_path():
    """Points on the hero cow's side under the wet stripe, for z from high to low (world), in the moved pose."""
    c = G['cows'][0]; bv = FC.C['bvh']; zs = np.linspace(1.22, .62, 16); pl = FC.C['o'].data.polygons; r = []
    for z in zs: h, n, i, _ = bv.ray_cast(V((-1.5, YS, z)), V((1, 0, 0))); vs = list(pl[i].vertices); w = np.array([1 / ((V(c['R'][v]) - h).length + .002) for v in vs]); r.append((c['a'][vs] * w[:, None]).sum(0) / w.sum())
    r = np.array(r); r = np.stack([np.polyval(np.polyfit(zs, r[:, k], 4), zs) for k in range(3)], 1); M4 = c['o'].matrix_world; w = np.array([M4 @ V(p) for p in r]); return zs[::-1], w[::-1]
def pick1(ms):
    """The model holds several cups side by side: keep the loose parts of one."""
    import bmesh
    lo, hi = bbox(ms); ax = 0 if hi.x - lo.x > hi.y - lo.y else 1; xs = np.concatenate([[v.co[ax] for v in m.vertices] for m in ms]); h, e = np.histogram(xs, 160); gaps = [i for i in range(1, 159) if h[i] == 0]; cuts = [lo[ax] - 1] + [e[g] + (e[1] - e[0]) / 2 for i, g in enumerate(gaps) if i == 0 or gaps[i - 1] != g - 1] + [hi[ax] + 1]; print('CUPS', len(cuts) - 1); a, b = max(zip(cuts, cuts[1:]), key=lambda c: sum((xs > c[0]) & (xs < c[1]))); out = []
    for m in ms:
        bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not a < v.co[ax] < b], context='VERTS'); bm.to_mesh(m); bm.free()
        if len(m.vertices): out.append(m)
    return out
def trophy():
    ms = pick1([m for _, m in load('07b46238d3d34842af48ad817f38f341')]); gd = flat('gold', (.95, .60, .08), .18, metal=.75); lo, hi = bbox(ms); k = .40 / (hi.z - lo.z); c = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for m in ms: m.materials.clear(); m.materials.append(gd); put(m, Matrix.Scale(k, 4) @ Matrix.Translation(-c))
def rosette():
    r_, w_ = flat('rosr', (.80, .02, .03), .5), flat('rosg', (.95, .60, .08), .3, metal=.5)
    for i in range(14): a = i * pi / 7; ball((.075 * cos(a), .0, .075 * sin(a)), .030, r_, (1, .5, 1), 14)
    ball((0, -.012, 0), .055, w_, (1, .4, 1), 24); [mesh('rib', [(s * .015, .004, -.05), (s * .06, .004, -.05), (s * .10, .004, -.24), (s * .07, .004, -.215), (s * .045, .004, -.25)], [(0, 1, 2, 3, 4)], r_) for s in S1]


def build():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); G['cows'] = [bakecow(i, k, f, x, y, rz, sd, h, l) for i, (k, f, x, y, rz, sd, h, l) in enumerate(COWS)]; G['zb'] = wet_stripe(FC.MT[('zebra', 0)]); bpy.context.view_layer.update(); G['sp'] = stroke_path()
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats'](); W.grid('gr', -75, 85, -12, 130, 190, 200, hz, BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1))
    pw = W.paint('pwf', (.90, .86, .76)); zn = flat('znc', (.50, .53, .56), .34, metal=.85); blk = flat('bpt', (.010, .010, .012), .12); wht = flat('wpt', (.90, .88, .83), .22); mil = flat('milk', (.95, .93, .87), .10)
    pst = flat('pstw', (.80, .75, .64), .7)
    def fence(pts, hs=(.36, .72), ph=.95, done=set()):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for x, y in ((x0, y0), (x1, y1)):
                if (round(x, 2), round(y, 2)) in done: continue                                              # two posts in one place turn black
                done.add((round(x, 2), round(y, 2))); o = box((x, y, hz(x, y) + ph / 2 - .03), (.11, .11, ph + .05), pst); mesh('cap', [(x + a * .07, y + b * .07, hz(x, y) + ph) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, hz(x, y) + ph + .10)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], pst)
            for h in hs: a, b = V((x0, y0 - .06, hz(x0, y0) + h + q.uniform(-.02, .02))), V((x1, y1 - .06, hz(x1, y1) + h + q.uniform(-.02, .02))); o = box((a + b) / 2, ((b - a).length - .004, .035, .12), pw); o.rotation_euler = ((b - a).to_track_quat('X', 'Z')).to_euler()
    fence([(-9.6 + 1.58 * i, 3.9) for i in range(8)]); fence([(1.46, 3.9), (1.46, 2.95), (1.46, 2.05)], (.28, .56), .74); fence([(1.46, 2.05), (2.98, 2.05), (4.5, 2.05)], (.24, .50), .68); fence([(4.5, 2.05), (4.5, 2.95), (4.5, 3.9)], (.28, .56), .74); fence([(4.5 + 1.58 * i, 3.9) for i in range(8)])
    path_m = BS.tex_mat('verge', 'noise', (.3, .2, .1), (.5, .36, .2), scale=10); W.grid('lane', -32, 45, LY - 1.4, LY + 1.5, 140, 8, lambda x, y: hz(x, y) + .03, path_m)
    # zoo truck: everything on one empty (origin = middle of the truck on the ground, nose to -x)
    ms = load(S_['truck']); teal, cream = (.02, .235, .24), (.80, .64, .36); print('TRUCK', [n for n, _ in ms])
    for n, m in ms:
        for t in m.materials:
            nm = t.name.split('.')[0]
            if nm == 'van_paint_2': recol(t, teal, .22)
            elif nm in ('paint2', 'v8wheel', 'textureford'): recol(t, cream, .3)
            elif nm == 'Glass': g_ = next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [t.node_tree.links.remove(l) for l in list(g_.inputs['Alpha'].links)]; g_.inputs['Alpha'].default_value = .10
    lo, hi = bbox([m for _, m in ms]); lo.z = min(v.co.z for n, m in ms if 'tyre' in n for v in m.vertices) + .10; T4 = Matrix.Rotation(math.radians(-90 + 7), 4, 'Z') @ Matrix.Scale(.98, 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))); tr = []; G['wh'] = []
    for n, m in ms:
        if n.startswith('Cylinder'):
            a_, b_ = bbox([m]); c_ = (a_ + b_) / 2; m.transform(Matrix.Translation(-c_)); o = put(m, T4 @ Matrix.Translation(c_)); G['wh'].append((o, .98 * (b_.z - a_.z) / 2 if 'tyre' in n else None))
        else: o = put(m, T4)
        tr.append(o)
    pl = next(m for n, m in ms if 'planks' in n); a, b = bbox([pl]); bed = T4 @ V(((a.x + b.x) / 2, (a.y + b.y) / 2, b.z)); G['zeb'] = zebra(bed.x - .05, bed.y - .10, bed.z, 1.80, 140); gs = [bbox([m]) for n, m in ms if n.startswith(('Cube.072_Glass', 'Cube.001_Glass'))]; G['drv'] = T4 @ (sum(((a + b) / 2 for a, b in gs), V((0, 0, 0))) / len(gs)); G['truck'] = grp('truck', tr + [G['zeb']]); G['bed'] = bed
    me = G['zeb'].data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); G['zv'] = v; ln = np.ptp(v[:, 1]); fr_ = 1 if v[v[:, 2] > np.percentile(v[:, 2], 97), 1].mean() > v[:, 1].mean() else -1; y_ = v[:, 1] * fr_; t = np.clip((y_ - (y_.max() - .42 * ln)) / (.20 * ln), 0, 1) * np.clip((v[:, 2] - v[:, 2].min() - .42 * np.ptp(v[:, 2])) / (.25 * np.ptp(v[:, 2])), 0, 1); G['zw'] = t * t * (3 - 2 * t); G['zp'] = v[(G['zw'] > .15) & (G['zw'] < .6)].mean(0)
    # his old barn on the left, her red barn on the right, trees
    def barn(key, hue, sat, val):
        for n, m in load(S_['barn']):
            for t in m.materials:
                bs = next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links
                if l: h_ = t.node_tree.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Hue'].default_value = hue; h_.inputs['Saturation'].default_value = sat; h_.inputs['Value'].default_value = val; s_ = l[0].from_socket; t.node_tree.links.new(s_, h_.inputs['Color']); t.node_tree.links.new(h_.outputs[0], bs.inputs['Base Color'])
            LIB.setdefault(key, []).append((n, m))
    barn('barn', .555, 1.15, 1.7); barn('barn2', .505, 1.35, 1.9); place('barn', 6.2, -6.6, 20.5, hz(-6, 18) - .3, 28); place('barn2', 5.6, 10.2, 21.5, hz(10, 20) - .3, -24); place('barn2', 3.6, 1.6, 33, hz(1.6, 33) - .2, 20)
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(5.4, 17, hz(5.4, 17), 10, 1.55), (15.8, 17, hz(15, 17), 80, 1.9), (-1.6, 25, hz(-1, 25), 150, 1.25), (-14.5, 19, hz(-15, 20), 60, 1.9), (4.4, 27, hz(5, 27), 200, 1.2), (21, 20, hz(21, 20), 240, 1.9)] + [(q.uniform(-46, 60), q.uniform(48, 66), hz(0, 56) - .2, 50 * i, q.uniform(1.0, 1.7)) for i in range(30)])
    hl = BS.tex_mat('hill', 'noise', (.16, .32, .05), (.30, .42, .08), scale=.05); [ball((x, y, -4), r, hl, (1, 1, .26), 48) for x, y, r in ((-80, 190, 80), (30, 225, 95), (120, 200, 80))]
    bucket(-.62, -.30, 0, 1.02, zn, blk, None); bucket(-1.62, -.12, 0, .98, zn, wht, None)
    # her milk tub, churns, cup, rosette, brush, splash
    def tub_():
        o = lathe('tub', [(0, 0), (.40, 0), (.41, .02), (.47, .34), (.485, .36), (.47, .37), (.445, .35), (.44, .30)], zn, 56); [lathe('trb', [(.405 + z * .19, z - .012), (.418 + z * .19, z), (.405 + z * .19, z + .012)], zn, 56) for z in (.09, .25)]; [sweep('thd', [(s * (.462 + b), -.02, z) for b, z in ((-.01, .30), (.055, .30), (.065, .24), (.0, .22))], .012, zn, 8) for s in S1]
    G['tub'] = grp('tub', made(tub_)); G['tub'].location = TUB; G['tub'].scale = (TS,) * 3; n, m_ = 26, 72; v = [(0, 0, 0)] + [(.44 * i / n * cos(j * 2 * pi / m_), .44 * i / n * sin(j * 2 * pi / m_), 0) for i in range(1, n + 1) for j in range(m_)]; f = [(0, 1 + j, 1 + (j + 1) % m_) for j in range(m_)] + [(1 + i * m_ + j, 1 + (i + 1) * m_ + j, 1 + (i + 1) * m_ + (j + 1) % m_, 1 + i * m_ + (j + 1) % m_) for i in range(n - 1) for j in range(m_)]; G['mlk'] = mesh('mlk', v, f, mil, True); G['mlk'].location = TUB + V((0, 0, MILK)); G['mlk'].scale = (TS, TS, 1); G['mv'] = np.array(v)
    [recol(t, (.46, .49, .50), .42) for _, m in LIB.setdefault('churn', load(S_['churn'])) for t in m.materials]; place('churn', .74, 8.98, .95, 0, 20); place('churn', .66, 9.50, .55, 0, 110)
    G['cup'] = grp('cup', made(trophy)); G['ros'] = grp('ros', made(rosette)); G['drops'] = [ball(HID[:], q.uniform(.014, .046), mil, seg=12) for i in range(90)]; G['dv'] = [(q.uniform(0, 6.28), q.uniform(.25, 1.9), q.uniform(1.3, 3.9), q.uniform(0, 5)) for _ in G['drops']]; G['drip'] = [ball(HID[:], q.uniform(.010, .018), mil, (1, 1, 1.5), 10) for _ in range(26)]; G['pdr'] = [ball(HID[:], q.uniform(.007, .013), blk, (1, 1, 1.4), 10) for _ in range(8)]
    def crown():
        N_ = 72; prof = ((.0, 0), (.06, .30), (.16, .62), (.30, .86), (.33, .88), (.30, .80), (.10, .28), (.05, 0)); vv = []
        for r, z in prof:
            for j in range(N_): a = j * 2 * pi / N_; w = 1 + (.34 * sin(9 * a + .5) + .22 * sin(14 * a) + .12 * sin(23 * a + 1)) * z; vv.append(((1 + r * w) * cos(a), (1 + r * w) * sin(a), z * w))
        mesh('crw', vv, [(i * N_ + j, i * N_ + (j + 1) % N_, (i + 1) * N_ + (j + 1) % N_, (i + 1) * N_ + j) for i in range(len(prof) - 1) for j in range(N_)], mil, True)
    G['crown'] = grp('crown', made(crown)); hd = P('brw', 'wood_planks', .4, (1.0, .66, .34), .5)
    G['bhd'] = sweep('brh', [(0, 0, 0), (0, 0, 1)], lambda t: .022 + .010 * sin(t * 3.1), hd, 14); G['bfe'] = grp('bfe', [sweep('brf', [(0, 0, -.10), (0, 0, 0)], .056, zn, 18), sweep('brb', [(0, 0, 0), (0, 0, .10), (0, 0, .16)], lambda t: .064 - .012 * t ** 3, blk, 20)])
    # grass and flowers: green in front, golden on the hill
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.17, .35, .03), (.36, .42, .06), (.50, .46, .08)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 460, .42, .42, .05, .17, s, gm[s])) for s in range(3)]; PL = [[], [], []]; clear = [(FA.x, FA.y - .15, .42), (LP.x, LP.y - .2, .55), (-.62, -.3, .26), (-1.62, -.12, .26), (TUB.x, TUB.y, .66), (TUB.x, TUB.y - .6, .4), (.45, .15, .4), (-.4, 1.6, .3), (5.9, .2, .4)] + [(x, y - .15, .36) for _, (x, y), *_ in CAST]
    for y in np.concatenate([np.arange(-3.6, 3, .52), np.arange(3, 15, .42)]):
        for x in np.arange(-3.4 - .42 * max(0, y + 2), 10.6 + .42 * max(0, y + 1), .52 if y < 3 else .47):
            j = .2 if y < 3 else .42; x_, y_ = x + q.uniform(-j, j), y + q.uniform(-j, j)
            if abs(y_ - LY) < 1.15 or ((x_ - TUB.x) ** 2 + (y_ - TUB.y) ** 2 < .5 ** 2): continue
            low = any((x_ - a) ** 2 + ((y_ + .1 - b) * .8) ** 2 < r * r for a, b, r in clear); g = ss(1, 8, y_) + q.uniform(-.4, .4); PL[0 if g < .22 else 1 if g < .8 else 2].append((x_, y_, hz(x_, y_) - .02, q.uniform(0, 360), q.uniform(.26, .36) if low else q.uniform(.55, 1.05) * (1 if y_ < 3 else 1.3)))
    hill = [a for l in PL for a in l if a[1] > 2.6]; PL = [[a for a in l if a[1] <= 2.6] for l in PL]; PL[0] += [(a + q.uniform(-r, r), b + q.uniform(-r, r), hz(a, b) - .02, q.uniform(0, 360), q.uniform(.26, .36)) for a, b, r in clear for _ in range(22) if b != TUB.y]
    for p, l in zip(pr, PL): dup(p, l)
    SL = (0., .1, .2, .3, .4, .5); HP = {}
    for x, y, z, _, s in hill: sl = (hz(x, y + .3) - hz(x, y - .3)) / .6; i = min(range(6), key=lambda i: abs(SL[i] - sl)); c = 2 if ss(1, 8, y) + q.uniform(-.4, .4) > .6 else 1; HP.setdefault((i, c), []).append((x, y, z, q.choice((0, 0, -4, 4)), s))
    for (i, c), l in HP.items():
        o = made(lambda: K['blades']('gh', 460, .42, .42, .05, .17, 10 * i + c, gm[c]))
        for ob in o:
            for v in ob.data.vertices: v.co.z += SL[i] * v.co.y
        dup(o, l)
    dup(made(K['sunf_']), [(x + q.uniform(-.1, .1), 3.66 + q.uniform(-.08, .08), hz(x, 3.66), q.uniform(-14, 14), q.uniform(1.0, 1.35)) for x in (-5.2, -4.8, -4.4, 5.0, 5.4, 5.75, 9.6, 10.0, 10.45)])
    fc = [flat('flw%d' % i, c, .6) for i, c in enumerate(((.93, .90, .84), (.95, .62, .05), (.80, .06, .05)))]; prf = [made(lambda i=i: [ball((.035 * cos(a), .035 * sin(a), .19), .024, fc[i], (1, 1, .5), 12) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .195), .018, fc[1 if i != 1 else 2], seg=12), sweep('st', [(0, 0, 0), (.01, 0, .19)], .005, gm[0], 5)]) for i in range(2)]; FL = [[], []]
    for _ in range(330):
        x, y = q.uniform(-4, 11.5), q.uniform(-2.2, 3.6)
        if any((x - a) ** 2 + (y - b) ** 2 < (r + .16) ** 2 for a, b, r in clear): continue
        FL[q.randrange(2)].append((x, y, hz(x, y), q.uniform(0, 360), q.uniform(.8, 1.25)))
    for i in range(330): x, y = q.uniform(5.5, 14), q.uniform(4.3, 8.3); FL[i % 2].append((x, y, hz(x, y) + .10, q.uniform(0, 360), q.uniform(1.2, 1.8)))
    for p, l in zip(prf, FL): dup(p, l)
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 60; ar.size = 5; ar.color = (1, .88, .70); G['fill'] = o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.4); o.rotation_euler = (V((0, 1.2, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .05; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 9
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc


# ------------------------------------------------------------------ camera: ONE smooth path (frame, place, looks at, roll, focus)
CAM_ = [(0, (-.18, -.42, 1.24), (-.46, .80, 1.06), 1.5, 1.2), (10, (-.22, -1.10, 1.29), (-.80, .80, 1.10), 1.3, 1.9), (26, (-.02, -2.25, 1.36), (-.66, .80, 1.10), 1.0, 3.0), (42, (.32, -2.60, 1.40), (-.35, 1.1, 1.12), .6, 3.9), (56, (1.12, -2.72, 1.46), (.62, 2.2, 1.18), .0, 4.8), (71, (2.15, -2.40, 1.42), (2.35, 3.0, 1.12), -.5, 5.2), (90, (2.85, -1.45, 1.34), (2.95, 3.0, 1.14), -.8, 4.4), (108, (3.85, -2.45, 1.30), (4.50, 1.8, 1.02), -.8, 4.3), (125, (5.10, -3.25, 1.24), (6.02, .4, 1.00), -.5, 3.7), (145, (6.04, -2.62, 1.20), (6.40, 0, 1.06), -.1, 2.7), (158, (6.30, -2.52, 1.18), (6.60, 0, 1.06), .1, 2.5), (181, (6.60, -3.35, 1.12), (6.84, 0, .96), .4, 3.4), (203, (7.00, -3.62, 1.04), (7.14, 0, .90), .8, 3.5), (222, (7.50, -3.42, 1.02), (8.00, 0, .90), .8, 3.4), (236, (7.80, -3.10, 1.07), (8.02, 0, .96), .6, 3.1), (257, (7.90, -2.20, 1.34), (7.84, 0, 1.34), .1, 2.2), (284, (7.96, -2.02, 1.48), (7.80, 0, 1.44), -.4, 2.1), (308, (8.25, -1.98, 1.68), (8.02, .9, 1.68), -.8, 2.6), (338, (9.50, .90, 2.55), (9.35, 7.4, 3.20), -.6, 8.0), (358, (9.95, 3.55, 3.00), (9.84, 9.4, 3.66), .1, 6.0), (371, (10.00, 4.50, 3.12), (9.84, 9.6, 3.78), .4, 5.0), (384, (10.02, 5.00, 3.18), (9.82, 9.6, 3.84), .6, 4.6)]
_t = np.array([k[0] for k in CAM_]); SPL = [CubicSpline(_t, np.array([np.atleast_1d(k[i]) for k in CAM_]), bc_type='natural') for i in (1, 2, 3, 4)]
LENS = PchipInterpolator([0, 40, 66, 90, 116, 128, 147, 157, 178, 234, 257, 300, 332, 371, 384], [1, 1, .93, 1.07, .89, .89, 1.07, 1.08, .90, .90, 1.03, 1.05, .97, 1.0, 1.0])            # small lens zoom on top of the travel (Ricks speed: in ~.8, out ~1.4 % a frame)
def camera(f): return V(SPL[0](f)), V(SPL[1](f)), float(SPL[2](f)[0]), float(SPL[3](f)[0])
def measure():
    P_, D_, S_p, S_t = None, None, [], []
    for f in range(384):
        p, t, *_ = camera(f); d = (t - p).normalized()
        if P_: S_p.append((p - P_).length * 30); S_t.append(math.degrees(d.angle(D_)) * 30)
        P_, D_ = p, d
    a = np.array(S_p); b = np.array(S_t); print('CAMERA m/s min %.2f max %.2f | turn deg/s max %.1f | biggest change per frame %.3f m/s, %.2f deg/s' % (a.min(), a.max(), b.max(), abs(np.diff(a)).max(), abs(np.diff(b)).max())); print('m/s  ', [round(float(v), 1) for v in a[::12]]); print('deg/s', [round(float(v)) for v in b[::12]])


# ------------------------------------------------------------------ acting
for m_ in ('o', 'grin_open', 'laugh', 'teeth', 'line', 'smile', 'smirk', 'grin'): E['mean_' + m_] = dict(E['smug'], eyes='half', mouth=m_, brow=.0, one_up=True, look=-.5, tilt=.0)
E['busy'] = dict(E['happy'], eyes='wide', mouth='tongue', brow=.02, pupil=(.75, .25)); E['busy2'] = dict(E['busy'], pupil=(.75, -.45)); E['haa'] = dict(E['laughing'], brow=-.02, mouth='laugh'); E['hab'] = dict(E['laughing'], brow=.03, mouth='grin_open'); E['hac'] = dict(E['laughing'], brow=.05, mouth='grin'); E['kiss'] = dict(E['happy'], eyes='closed', mouth='o'); E['prou'] = dict(E['smug'], eyes='closed', mouth='smile', brow=.05); E['proud2'] = dict(E['happy'], mouth='smile', brow=.05)
E['slip'] = dict(E['shocked'], mouth='o', brow=.10, tilt=-.7); E['dip'] = dict(E['shocked'], mouth='wavy', brow=.08, tilt=-.8); E['wowd'] = dict(E['shocked'], mouth='o', brow=.05, tilt=-.8, pupil=(-.7, .5)); E['drvn'] = dict(E['deadpan'], mouth='line'); E['calm'] = dict(E['happy'], mouth='smile')
def ha(f, o=0): return ('haa', 'hab', 'haa', 'hac')[((f + o) // 3) % 4]
def zbrush(f): return float(np.interp(f, [0, 6, 36], [1.10, 1.045, .66])) if f < 6 else 1.045 + (.66 - 1.045) * (lambda t: .5 * t + .5 * ease(t))(seg(f, 6, 38))
def farmer(f, cam):
    k = KF; D = HT[k] / 2.69; ang = 24; b = sin(f * .2); u = seg(f, 6, 38); up = E_(f, 40, 52); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = 5 + 5 * u * (1 - up) + 1.2 * b - 5 * up; Pr['hip_dy'] = .03 + .13 * u * (1 - up) + .012 * b; Pr['head_dy'] = -.015 * b; Pr['legs'] = {s: [(s * .13, .46 - .5 * Pr['hip_dy'], .10), (s * .15, 1 - Pr['hip_dy'] / .82, 0)] for s in S1}
    zs, W_ = G['sp']; zb = zbrush(min(f, 39)); tip = V([float(np.interp(zb, zs, W_[:, i])) for i in range(3)]); off = V((-.30, -.34, .10)) * up + V((0, 0, .10)) * sin(pi * up); tip2 = tip + off; tx, ty = on_card(FA, D, cam, tip2); hx = min(1.02, tx - .52); hy = ty - .10 - .05 * u
    dd = V((hx - .55, hy - 1.05)) if False else None; Pr['arms'] = {1: rch(k, Pr, ang, 1, hx, hy, .16, .08), -1: [(-.46, .18, .06), (-.30, .50 + .02 * b, .12)]}; hd = off_card(FA, D, cam, hx, hy, .08); G['br'] = (hd, tip2, tip)
    e = 'busy' if f < 20 else 'busy2' if f < 40 else blink(f, 40, 'busy2', 'calm'); return k, FA, ang, Pr, e
def villager(i, f, cam):
    n, (x, y), ang, act, o = CAST[i]; t = f + o; P_ = V((x, y, hz(x, y) + .01)); on = E_(f, 48 + 3 * i, 58 + 3 * i); w = 2 * pi * t / 15; s_, c_ = sin(w), cos(w); Pr = dict(RR.idle(0), breathe=0); lk = RS.S[n].get('legs_k', 1); sh = .5 * abs(s_) * on
    Pr['lean_side'] = 2 * sin(t * .15) - 5 * on + 3 * on * s_; Pr['hip_dy'] = .03 + .07 * sh; Pr['head_dy'] = -.05 * sh; L_ = {1: [(.44, -.02, .06), (.80, -.12 + .05 * s_, .10)], -1: [(-.42, .20, .06), (-.14, .44 + .03 * s_, .16)]}       # s=1 = left in the picture: at the cows
    if act == 'belly': L_ = {1: [(.40, .22, .06), (.10, .46 + .04 * s_, .18)], -1: [(-.40, .20, .06), (-.10, .40 + .04 * s_, .18)]}
    elif act == 'slap': k_ = max(0, s_); L_ = {1: [(.42, .0, .06), (.76, -.10, .10)], -1: [(-.40, .20 - .10 * k_, .08), (-.34, .62 - .40 * k_, .16)]}; Pr['hip_dy'] = .06 + .05 * sh; Pr['lean_side'] -= 3 * on
    elif act == 'hop': u = max(0, s_) * on; Pr['air'] = .16 * u; L_ = {1: [(.34, -.06, .06), (.52, -.38 - .1 * u, .10)], -1: [(-.36, .16, .06), (-.14, .42, .14)]}
    base = {s: [(s * .34, .28, .04), (s * .30, .58 + .02 * s_ * 0, .08)] for s in S1}; Pr['arms'] = {s: B5.mix(on, base[s], L_[s]) for s in S1}; Pr['legs'] = {s: [(s * .10, .47 - .4 * Pr['hip_dy'] - .1 * Pr.get('air', 0), .10), (s * .12, 1 - Pr['hip_dy'] / lk, 0)] for s in S1}
    e = 'calm' if f < 50 + 3 * i else blink(f, 50 + 3 * i, 'calm', 'haa') if f < 53 + 3 * i else ha(t) if f < 118 else blink(f, 118, 'hab', 'calm'); return n, P_, ang, Pr, e
SLIP, HIT_, UP = 203, 221, 239
def lady(f, cam):
    """Holds up the cup, kisses her cow, laughs at the neighbour, slips, falls into the milk, stands up and speaks."""
    k = KL if f < HIT_ else KM; D = HT[k] / 2.69; lk = .84; b = sin(f * .19); P_ = LP.copy(); ang = 330; rot = 0.; Pr = dict(RR.idle(0), breathe=0); lg = lambda hd, a=.11, z=.08: {s: [(s * a, .47 - .5 * hd, z), (s * (a + .03), 1 - hd / lk, 0)] for s in S1}
    if f < SLIP:
        ks = E_(f, 128, 138) * (1 - E_(f, 147, 156)); P_.x -= .17 * ks; la = E_(f, 168, 180); w = 2 * pi * (f - 172) / 14; s_ = sin(w) * la; hp = .03 + .012 * b + .03 * ks + .05 * abs(s_) + .03 * la
        Pr['lean_side'] = 1.5 * b + 15 * ks + la * (4 + 5 * s_) - 5 * la * (1 - E_(f, 184, 192)); Pr['hip_dy'] = hp; Pr['head_dy'] = -.02 * b - .04 * abs(s_); Pr['legs'] = lg(hp); cu = (.84 + .12 * ks, 1.62 + .03 * b + .10 * E_(f, 112, 122) - .06 * ks); cu = (lerp(cu[0], .92, la), lerp(cu[1], 1.42 + .06 * s_, la)); G['cp'] = cu
        near = rch(k, Pr, ang, 1, -.58, .98, .10, .06); pt = rch(k, Pr, ang, 1, -1.0, 1.42 + .05 * s_, .10, .05); hp_ = rch(k, Pr, ang, 1, -.30, .80 + .05 * s_, .12, .22); mid = B5.mix(la, near, pt); Pr['arms'] = {1: B5.mix(E_(f, 188, 195), mid, hp_), -1: rch(k, Pr, ang, -1, *cu, .12, .06)}
        e = 'prou' if f < 124 else blink(f, 124, 'prou', 'proud2') if f < 134 else 'kiss' if f < 146 else blink(f, 146, 'kiss', 'proud2') if f < 177 else ha(f, 1)
    elif f < HIT_:                                                                          # heel slips forward, arms wheel, she tips over backwards (to the right) into the tub
        t = seg(f, SLIP, HIT_); a = E_(f, SLIP, SLIP + 7); u = seg(f, SLIP + 4, HIT_); rot = 34 * u ** 1.4; ra = math.radians(34); P_ = LP.lerp(V((TUB.x + .02 - lk * D * sin(ra), TUB.y, 0)), ease(t)); P_.z = .60 * sin(pi * u ** .8) + (.08 - lk * D * cos(ra)) * u ** 5; wh = f * .75; Pr['hip_dy'] = .04; Pr['lean_side'] = 4 - 14 * a
        Pr['legs'] = {1: [(.18 * a + .10, .40 - .10 * a, .16), (.44 * a + .12, .92 - .34 * a, .14)], -1: [(-.06 + .10 * a * u, .44, .08), (-.10 + .36 * u, .96 - .16 * u, .05)]}; Pr['arms'] = {s: [(s * .40, -.06 + .10 * sin(wh + s), .06), (s * .66, -.32 + .22 * sin(wh + s), .08)] for s in S1}; e = blink(f, SLIP, 'hab', 'slip') if f < SLIP + 3 else 'slip'
    else:
        st = E_(f, UP, UP + 13); d_ = f - HIT_; bob = math.exp(-d_ / 9) * cos(d_ * .55); rot = lerp(34, 16, E_(f, HIT_, HIT_ + 9)) * (1 - st); sit = 1 - st; hipz = lerp(.24, .90, st) - .16 * max(0, bob) * sit; Pr['hip_dy'] = .04 * st; ra = math.radians(rot); P_ = V((TUB.x + .02 - lk * D * sin(ra), TUB.y, 0)); P_.z = hipz - (lk - .04 * st) * D * cos(ra) + .10 * sin(pi * seg(f, UP + 7, UP + 17)) * .4
        kc = sin(f * .9) * math.exp(-max(0, d_ - 4) / 16); stand = {s: [(s * .10, .47, .06), (s * .12, .98, 0)] for s in S1}; up_ = {1: [(.52, .02 - .05 * kc, .10), (1.02, .02 - .16 * kc, .10)], -1: [(.38, -.12 + .05 * kc, .10), (.84, -.32 + .14 * kc, .10)]}; Pr['legs'] = {s: B5.mix(st, up_[s], stand[s]) for s in S1}
        tk = rms()[f] if f < len(rms()) else 0; nod = sin(pi * seg(f, 248, 258)) + sin(pi * seg(f, 262, 276)) * .8 + sin(pi * seg(f, 288, 302)); la = E_(f, 296, 302) * (1 - E_(f, 318, 326)); s_ = sin(2 * pi * (f - 296) / 11); Pr['lean_side'] = lerp(-10, 3 + 1.5 * b + 3 * nod + 3 * la * s_, st); Pr['head_dy'] = .03 * nod - .04 * la * abs(s_)
        rim = {s: [(s * .42, .24, .06), (s * .74, .40 + .04 * kc, .06)] for s in S1}; pt = rch(k, Pr, ang, 1, -1.06, 1.64 + .05 * nod + .02 * b, .08, .05); hip = [(-.46, .24, .06), (-.22, .46, .14)]; pp = E_(f, 246, 256); Pr['arms'] = {1: B5.mix(pp, B5.mix(st, rim[1], [(.40, .22, .06), (.30, .52, .10)]), pt), -1: B5.mix(E_(f, 250, 262), B5.mix(st, rim[-1], [(-.42, .24, .06), (-.34, .54, .10)]), hip)}
        r_ = ('o', 'teeth', 'line') if tk < .4 else ('grin_open', 'teeth', 'o') if tk < .8 else ('laugh', 'grin_open', 'laugh'); sp_ = 248 <= f < 321 and tk > .13; e = 'slip' if f < HIT_ + 9 else 'dip' if f < UP + 2 else blink(f, UP + 2, 'dip', 'mean_grin') if f < 248 else 'mean_' + (r_[(f // 2 * 7) % 3] if sp_ else 'grin'); ang = lerp(330, 334, st)
    return k, P_, ang, Pr, e, rot
def truckx(f): t = min(f, 384); return 9.05 + 9 * (1 - seg(t, 268, 372)) ** 1.9 - .006 * max(0, t - 340)
def driver(f, cam):
    k = 'zf_driver'; h = HT[k]; M4 = G['truck'].matrix_world; p = M4 @ G['drv']; ln = E_(f, 326, 342); b = sin(f * .3); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = -9 * ln + 1.5 * b; Pr['arms'] = {s: [(s * .2, .2, .06), (s * .24, .3, .12)] for s in S1}; e = 'drvn' if f < 330 else blink(f, 330, 'drvn', 'wowd'); return k, V((p.x + .15 + .05 * ln, p.y - .25, p.z - .62 * h + .010 * b)), 330, Pr, e


def apply(sc, f):
    cam, tgt, roll, foc = camera(f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(LENS(f)); G['fill'].location = (cam.x - 1.4, -5.5, 4.4)
    # cows: breathe, swing the tail, turn the head
    look0 = -.34 * E_(f, 24, 44) * 1.0 + .05 * sin(f * .09); H_ = [(look0, .05 * sin(f * .21), sin(f * .16)), (.25 * sin(f * .05 + 1), .06 * sin(f * .23), sin(f * .14 + 1)), (.2 * sin(f * .045), .05 * sin(f * .2 + 2), sin(f * .15 + 2)), (.18 * sin(f * .05 + 3), .05 * sin(f * .22 + 1), sin(f * .17 + 4)), (.10 * sin(f * .06) - .10 * E_(f, 150, 170) + .40 * E_(f, HIT_ + 2, HIT_ + 12), .05 * sin(f * .24) + .05 * math.exp(-max(0, f - 141) / 5) * (f >= 141), sin(f * .15 + 3)), (.2 * sin(f * .07), .06 * sin(f * .25), sin(f * .2))]
    for i, (cw, (ya, pi_, tl)) in enumerate(zip(G['cows'], H_)):
        if (cw['o'].location.x - cam.x) ** 2 < 90: movecow(cw, ya, pi_, tl, .008 * sin(f * .13 + i))
    G['zb'].outputs[0].default_value = zbrush(min(f, 39)) - .035
    tx = truckx(f); G['truck'].location = (tx, LY - .1, hz(tx, LY) + .03 + .010 * sin(f * .8) * min(1, (truckx(f - 1) - tx) * 12)); bpy.context.view_layer.update()
    if 'wm' not in G: G['wm'] = [o.matrix_basis.copy() for o, _ in G['wh']]; G['wr'] = max(r_ for _, r_ in G['wh'] if r_)
    for (o, _), m0 in zip(G['wh'], G['wm']): o.matrix_basis = m0 @ Matrix.Rotation(WS_ * (tx - 9.) / G['wr'], 4, 'X')
    zy = .16 * sin(f * .11) + .35 * E_(f, 338, 356); v = G['zv']; w = G['zw']; d = v - G['zp']; a = zy * w; pch = (.05 * sin(f * .3)) * w; y1 = d[:, 1] * np.cos(pch) - d[:, 2] * np.sin(pch); z1 = d[:, 1] * np.sin(pch) + d[:, 2] * np.cos(pch); G['zeb'].data.vertices.foreach_set('co', (G['zp'] + np.stack([d[:, 0] * np.cos(a) - y1 * np.sin(a), d[:, 0] * np.sin(a) + y1 * np.cos(a), z1], 1)).ravel()); G['zeb'].data.update()
    act = [(*farmer(f, cam), 0.)] if f < 110 else []; act += [(*villager(i, f, cam), 0.) for i in range(4)] if f < 190 else []; L_ = lady(f, cam); act += [L_]; act += [(*driver(f, cam), 0.)] if f > 250 else []; RA = []
    for k, P_, ang, Pr, e, rot in act:
        o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * HT[k]); o['rot'] = rot * RS_; RA.append(o)
    B5._old_place(RA, tuple(cam))
    # brush: handle from his hand, head on the cow
    if f < 110:
        hd, tip, on = G['br']; d = (tip - hd).normalized(); G['bfe'].location = tip - d * .15; rot_to(G['bfe'], d); s0 = hd - d * .12; G['bhd'].location = s0; rot_to(G['bhd'], d); G['bhd'].scale = (1, 1, (tip - d * .22 - s0).length)
        for i, o in enumerate(G['pdr']): t0 = 3 + 5 * i; t = (f - t0) / 30; p0 = V([float(np.interp(zbrush(t0), G['sp'][0], G['sp'][1][:, j])) for j in range(3)]) + V((.02 * (i % 3 - 1), -.05, -.04)); p = p0 - V((0, .10 * t, 4.9 * t * t)); o.location = p if 0 < t and p.z > .02 else HID
    else: G['bfe'].location = HID; G['bhd'].location = HID; [setattr(o, 'location', HID) for o in G['pdr']]
    # rosette on her cow, cup in her hand, then it flies
    cw = G['cows'][4]; M4 = cw['o'].matrix_world
    if 'ri' not in G: R = cw['R']; G['ri'] = int(np.argmin(((R - np.array([-.26, -.66, .86])) ** 2).sum(1)))
    p = M4 @ V(cw['b'][G['ri']]); G['ros'].location = p + V((-.01, -.05, 0)); G['ros'].rotation_euler = (.06 * sin(f * .2), .06 * sin(f * .17), .1)
    k, P_, ang, Pr, e, rot = L_; D = HT[KL] / 2.69; cu = G['cup']
    if f < SLIP + 3:
        if f < SLIP: G['c0'] = off_card(P_, D, cam, *G['cp'], .08)
        elif 'c0' not in G: cm = camera(SLIP - 1)[0]; lady(SLIP - 1, cm); G['c0'] = off_card(LP, D, cm, *G['cp'], .08)
        cu.location = G['c0'] + V((0, 0, -.10)); cu.rotation_euler = (0, .10 * sin(f * .2), .3 * sin(f * .1))
    else:
        if 'c0' not in G: cm = camera(SLIP - 1)[0]; lady(SLIP - 1, cm); G['c0'] = off_card(LP, D, cm, *G['cp'], .08)
        t = (f - SLIP - 3) / 30; p0 = G['c0'] + V((0, 0, -.10)); T1 = .92; e_ = V((9.30, .28, .10)); u = min(1, t / T1); p = p0.lerp(e_, u); p.z += 1.25 * 4 * u * (1 - u); p.y += .50 * ease(min(1, u * 5)) * (1 - u); bz = .16 * abs(sin(pi * min(1, max(0, t - T1) / .3))); cu.location = p + V((0, 0, bz)); cu.rotation_euler = (.0, 1.45 * min(1, u * 1.0) + 2 * pi * u, .5 * u)
    # milk: waves, crown, drops, drips from her hat
    d_ = f - HIT_; mv = G['mv'].copy(); r = np.hypot(mv[:, 0], mv[:, 1]) / .44; am = .05 * math.exp(-max(0, d_) / 14) * (d_ >= 0) + .012 * math.exp(-max(0, f - UP) / 14) * (f >= UP) + .002; mv[:, 2] = am * np.cos(11 * r - .75 * f) * (1 - .7 * r) - .03 * (1 - math.exp(-max(0, d_) / 4)) * (d_ > 0); G['mlk'].data.vertices.foreach_set('co', mv.ravel()); G['mlk'].data.update()
    t = d_ / 30; cr = G['crown']; g = max(0, sin(pi * min(1, (d_ + 1) / 12)))
    if 0 <= d_ < 11: cr.location = TUB + V((0, 0, MILK - .02)); s_ = .30 + .012 * d_; cr.scale = (s_, s_, .02 + .52 * g)
    else: cr.location = HID
    for o, (a, vr, vz, dl) in zip(G['drops'], G['dv']):
        t = (d_ - dl * .5) / 30; p = TUB + V((.30 * cos(a), .30 * sin(a), MILK)) + V((vr * cos(a), vr * sin(a) * .8 - .1, vz)) * t - V((0, 0, 4.9 * t * t)); ok = 0 < t < 1.2 and p.z > .03 and (p - cam).length > 2.1 and not (p.y < TUB.y + .1 and abs(p.x - P_.x - .35) < .50 and p.z > .85); o.location = p if ok else HID
        if ok: vv = V((vr * cos(a), vr * sin(a), vz - 9.8 * t)); rot_to(o, vv); s_ = 1 + .10 * vv.length; o.scale = (1 / s_ ** .5, 1 / s_ ** .5, s_)
    for i, o in enumerate(G['drip']):
        T_ = 13 + i % 7; t = ((f + i * i * 3.7) % T_) / 30; hz0 = P_.z + (2.02 if i % 3 else .98 + .1 * ((i * .37) % 1)) * D; x = ((i * .618) % 1 - .5) * (1.45 if i % 3 else .9) * D; ok = f > UP + 4 and (i % 4 or f < 300); p = V((TUB.x + x, TUB.y - .12, hz0 - 4.9 * t * t)); o.location = p if ok and p.z > MILK + .01 and abs(x) > (.40 * D if i % 3 else 0) else HID
RS_ = -1.; WS_ = 1.


if __name__ == '__main__':
    if '--cam' in A_: measure(); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = build(); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, 'A%04d.png' % f)
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

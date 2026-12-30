#!/usr/bin/env python3
"""Zebra cows video, takes I + L: shots 21-24, morning light, the whole valley striped.
I, frames 1318-1511: dripping brush > her crazy happy face > striped cow > striped dog shakes itself > she shows her zebra pyjamas > up and back: the whole valley is striped
L, frames 1497-1551: four villagers pull one striped cow, it does not move
Dog: "cartoon dog" by berti_buchsbaum (Sketchfab 31af844f2b794926bda6336487e81951, CC Attribution), own stripes and movement.
python zebra_valley.py [--take L] --frames 1330 | --range a b [--scale] [--samples] [--new] | --cam"""
import zebra_kit as ZK
from zebra_kit import *
import zebra_anim3 as Z3, wifi_road as WR
TAKE = opt('--take', 'I'); LX, LY2 = 2.3, .15
ZA.COWS = [('zebra', 150, -30, 6., 34, 0, 1.4, .34), ('zebra', 95, -30, 7., 60, 3, 1.40, .42), ('zebra', 20, 8.05, .75, 78, 2, 1.52, .30), ('zebra', 95, LX, LY2 + .75, 0, 4, 1.58, .46), ('zebra', 200, 13.6, 8.6, 200, 1, 1.40, .4), ('zebra', 95, -2.2, 8.2, 120, 5, 1.36, .4)]
_z = dict(bendy=True, zcloth=True, main=STRIPE, sec=STRIPE, accent=(250, 220, 120), top='pyjama', shape='bell', build=1.12, tall=1.06, legs_k=.84, shoe_col=(240, 150, 170), hair='curly', hair_col=(246, 200, 96), brow_col=(150, 100, 40), brow_under=True, blush=True)
KZ = spec('zf_lady_dawn_b', 1.66, zpaint=True, **_z); L1, L2 = V((5.55, -.25, 0)), V((10.45, -.30, 0)); DG = V((9.0, -.72, 0)); DRZ = float(opt('--drz', 28))
PULL = [('pt_teen', V((LX - 1.06, -.55, 0)), 140, 0), ('pt_baker', V((LX + 1.06, -.55, 0)), 220, 3)]
VIL = [('pt_granny', V((6.9, 6.6, 0)), 40, 0), ('pt_baker', V((12.6, 7.4, 0)), 320, 5), ('pt_teen', V((3.0, 8.6, 0)), 330, 9), ('pt_lady', V((9.6, 9.6, 0)), 35, 13), ('pt_teen', V((15.6, 10.4, 0)), 30, 2), ('pt_granny', V((.2, 5.6, 0)), 35, 6)]


# ------------------------------------------------------------------ paint on the lady's nose and cheek (into the drawing)
_dz = RR.draw_rig
def draw_rig(sp, ang, P_, expr, size, *a, **k):
    from PIL import Image
    im = _dz(sp, ang, P_, expr, size, *a, **k)
    if not sp.get('zpaint'): return im
    A = np.array(im).astype(np.float32); H_, W_ = A.shape[:2]; mn = A[..., :3].min(-1); sk = (A[..., 3] > 200) & (mn > 178) & (A[..., :3].max(-1) - mn < 60); ay = np.where((A[..., 3] > 200).any(1))[0]; t_, b_ = ay[0], ay[-1]; sk[int(t_ + .40 * (b_ - t_)):] = 0; ys, xs = np.where(sk)
    if len(xs) < 50: return im
    x0, x1, y0, y1 = np.percentile(xs, 1), np.percentile(xs, 99), np.percentile(ys, 1), np.percentile(ys, 99); cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; q_ = math.sin(D2R(ang if ang < 180 else ang - 360)); yy, xx = np.mgrid[:H_, :W_].astype(np.float32); m = np.zeros((H_, W_), np.float32)
    for dx, dy, r, wob in ((q_ * .33, -.005, .052, .12), (-q_ * .62, .10, .062, .3), (-q_ * .30, -.26, .040, .25), (-q_ * .44, .26, .026, .1)):
        u, v = xx - (cx + dx * w), yy - (cy + dy * h); t = np.arctan2(v, u); m = np.maximum(m, np.clip((r * w * (1 + wob * np.sin(3 * t + dx * 9) * .6 + wob * .5 * np.sin(5 * t + 1)) - np.hypot(u, v)) / 1.5 + .5, 0, 1))
    m *= sk
    for i, c in enumerate((22, 19, 24)): A[..., i] = A[..., i] * (1 - m) + c * m
    return Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA')
RR.draw_rig = draw_rig


# ------------------------------------------------------------------ stripes on everything
def stripe(m, k=1.0, ax=(1, 1, 0), wob=.5, coord='Object', keep=None):
    """Zebra paint over a material (its bumps stay)."""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if coord == 'World': P0 = N('ShaderNodeNewGeometry').outputs['Position']
    else: P0 = N('ShaderNodeTexCoord').outputs[coord]
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(P0, d.inputs[0]); d.inputs[1].default_value = ax; ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .9 * k; ns.inputs['Detail'].default_value = 3; L(P0, ns.inputs['Vector']); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L(ns.outputs[0], a.inputs[0]); a.inputs[1].default_value = wob * 2.6; b = N('ShaderNodeMath'); b.operation = 'MULTIPLY'; L(d.outputs['Value'], b.inputs[0]); b.inputs[1].default_value = k; L(b.outputs[0], a.inputs[2]); s = N('ShaderNodeMath'); s.operation = 'SINE'; ms = N('ShaderNodeMath'); ms.operation = 'MULTIPLY'; L(a.outputs[0], ms.inputs[0]); ms.inputs[1].default_value = 6.283; L(ms.outputs[0], s.inputs[0]); r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = -.08; r.inputs[2].default_value = .10; L(s.outputs[0], r.inputs[0])
    mx = N('ShaderNodeMixRGB'); mx.inputs[1].default_value = (.86, .84, .79, 1); mx.inputs[2].default_value = (.014, .013, .016, 1); L(r.outputs[0], mx.inputs[0]); out = mx.outputs[0]
    if keep: g = N('ShaderNodeMixRGB'); L(keep(N, L), g.inputs[0]); src = bs.inputs['Base Color'].links; L(out, g.inputs[1]); (L(src[0].from_socket, g.inputs[2]) if src else setattr(g.inputs[2], 'default_value', bs.inputs['Base Color'].default_value)); out = g.outputs[0]
    [nt.links.remove(l) for l in list(bs.inputs['Base Color'].links)]; L(out, bs.inputs['Base Color']); return m
def zm(n, k, ax=(1, 1, 0), wob=.4, coord='Object'):
    m = bpy.data.materials.get(n)
    if not m: m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .55; stripe(m, k, ax, wob, coord)
    return m
def cottage(x, y, w, h, rz, door):
    """Small striped house: wall stripes stand, roof stripes run down, coloured door, yellow windows."""
    def mk():
        wl, rf = zm('zwall', .95, (1, 1, 0), .30), zm('zroof', 1.0, (1, 0, 0), .35); wt, yl, dr = flat('ctw', (.92, .88, .80), .6), flat('cty', (1.0, .72, .22), .4), flat('ctd%d' % door, ((.80, .10, .08), (.06, .42, .62), (.95, .55, .05))[door], .5); d = w * .8
        box((0, 0, h / 2), (w, d, h), wl); mesh('gb', [(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + w * .46), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + w * .46)], [(0, 1, 2), (4, 3, 5)], wl)
        for s in S1: a, b = V((s * (w / 2 + .28), 0, h - .22)), V((0, 0, h + w * .46 + .06)); o = box((a + b) / 2, ((b - a).length + .05, d + .6, .14), rf); o.rotation_euler = (0, -math.atan2(b.z - a.z, b.x - a.x) if s < 0 else math.atan2(b.z - a.z, a.x - b.x), 0)
        box((0, -d / 2 - .03, .95), (.95, .10, 1.9), wt); box((0, -d / 2 - .07, .92), (.76, .10, 1.72), dr); ball((.25, -d / 2 - .13, .92), .04, yl, seg=10)
        for s in S1: X_ = s * w * .32; box((X_, -d / 2 - .03, h * .55), (.92, .10, 1.0), wt); box((X_, -d / 2 - .06, h * .55), (.74, .08, .82), yl); box((X_, -d / 2 - .10, h * .55), (.05, .04, .84), wt); box((X_, -d / 2 - .10, h * .55), (.76, .04, .05), wt)
        box((w * .27, .2, h + w * .40), (.45, .45, 1.1), wt)
    g = grp('cott', made(mk)); g.location = (x, y, hz(x, y) - .12); g.rotation_euler = (0, 0, D2R(rz)); return g
def dog_model():
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, '31af844f2b794926bda6336487e81951', 'model.glb')); new = [o for o in bpy.data.objects if o not in old]; bpy.context.scene.frame_set(1); d = bpy.context.evaluated_depsgraph_get(); vs, fs, uv, bd, mt = [], [], [], [], None
    for o in new:
        if o.type != 'MESH' or 'Ico' in o.name: continue
        e = o.evaluated_get(d); m = e.to_mesh(); W_ = e.matrix_world; b0 = len(vs); vs += [W_ @ v.co for v in m.vertices]; mt = o.data.materials[0]; ul = m.uv_layers.active; body = len(m.vertices) > 5000
        for p in m.polygons: fs.append([b0 + v for v in p.vertices]); bd.append(body); uv += [tuple(ul.data[i].uv) for i in p.loop_indices]
        e.to_mesh_clear()
    m = bpy.data.meshes.new('dog'); m.from_pydata(vs, [], fs); m2 = mt.copy(); m.materials.append(mt); m.materials.append(m2); m.polygons.foreach_set('material_index', [int(b) for b in bd]); m.polygons.foreach_set('use_smooth', [True] * len(fs)); ul = m.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.array(uv).ravel()); a = np.array([v[:] for v in vs]); at_ = m.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', a.ravel()); m.update()
    def keep(N, L):                                                                        # nose, mouth and paws keep their own colour
        t = N('ShaderNodeAttribute'); t.attribute_name = 'rest'; s = N('ShaderNodeSeparateXYZ'); L(t.outputs['Vector'], s.inputs[0]); r = N('ShaderNodeMapRange'); L(s.outputs[1], r.inputs[0]); r.inputs[1].default_value = -1.10; r.inputs[2].default_value = -1.20; return r.outputs[0]
    stripe(m2, 1.0, (.12, .72, .95), .34, 'Generated', keep); n = next(n for n in m2.node_tree.nodes if n.type == 'TEX_COORD'); t = m2.node_tree.nodes.new('ShaderNodeAttribute'); t.attribute_name = 'rest'; [m2.node_tree.links.new(t.outputs['Vector'], l.to_socket) for l in list(n.outputs['Generated'].links)]
    for mm in (mt, m2):
        for n in mm.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Roughness'].default_value = .5
    [bpy.data.objects.remove(o) for o in new]; o = put(m); G['dogv'] = a; o.scale = (.135,) * 3; return o
def dog_pose(f):
    a = G['dogv'].copy(); sh = E_(f, 1399, 1404) * (1 - E_(f, 1420, 1428)); b = sin(f * .32); y = a[:, 1]; w = f * 1.15; up = np.clip(a[:, 2] / 1.3, 0, 1); up = up * up * (3 - 2 * up)                      # a wet shake: a twist wave that runs from the head to the tail
    th = up * (sh * .62 * np.sin(w - (y + 1.2) * .75) + .05 * b); hd = np.clip((-.35 - y) / .6, 0, 1) * np.clip((a[:, 2] - 1.6) / .5, 0, 1); th = th + hd * sh * .25 * math.sin(w + .5); zc = 1.75
    x, z = a[:, 0].copy(), a[:, 2] - zc; a[:, 0] = x * np.cos(th) - z * np.sin(th) * up; a[:, 2] = zc + x * np.sin(th) + z * np.cos(th)
    tl = np.clip((y - 1.6) / 1.6, 0, 1) ** 1.3; a[:, 0] += tl * (1 - sh) * .75 * math.sin(f * .75); nod = hd * (1 - sh) * .10 * math.sin(f * .23); a[:, 1] += nod * (a[:, 2] - 2.2); a[:, 2] -= .06 * (1 - sh) * hd * (1 + b); G['dog'].data.vertices.foreach_set('co', a.ravel()); G['dog'].data.update()


def sky_dawn(sc):
    nt = sc.world.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket; N, L = nt.nodes.new, nt.links.new
    bw = N('ShaderNodeSeparateColor'); L(src, bw.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .10; mr.inputs[2].default_value = .85; L(bw.outputs[0], mr.inputs[0])
    g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeSeparateXYZ'); L(g.outputs['Incoming'], z.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .0, (1.0, .50, .20, 1), .85, (.07, .20, .62, 1)
    for p, c in ((.10, (1.0, .56, .32, 1)), (.24, (.86, .50, .52, 1)), (.45, (.30, .42, .82, 1))): x = e.new(p); x.color = c
    ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(z.outputs[2], ab.inputs[0]); L(ab.outputs[0], r.inputs[0]); mx = N('ShaderNodeMixRGB'); mx.inputs[2].default_value = (1.0, .80, .66, 1); fc = N('ShaderNodeMath'); fc.operation = 'MULTIPLY'; fc.inputs[1].default_value = .85; L(mr.outputs[0], fc.inputs[0]); L(fc.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[1]); L(mx.outputs[0], bg.inputs[0])
def hay(x, y, s, rz, z=0.):
    def mk():
        o = lathe('hay', [(0, -.6), (.60, -.6), (.66, -.56), (.66, .56), (.60, .6), (0, .6)], zm('zhay', 1.7, (0, 0, 1), .25), 28); o.rotation_euler = (0, pi / 2, 0); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    g = grp('hay', made(mk)); g.location = (x, y, hz(x, y) + .62 * s + z); g.rotation_euler = (0, 0, D2R(rz)); g.scale = (s,) * 3; return g
MX, MY = 14.6, 17.5
def mill():
    s = 1.05; o = lathe('mb_', [(2.2, 0), (1.45, 6.5), (1.45, 6.6)], zm('zmill', .42, (0, 0, 1), .30), 32); c = lathe('mc_', [(1.65, 0), (1.5, .5), (0, 2.1)], flat('mr', (.62, .10, .06), .6), 24); c.location.z = 6.6; dr = box((0, -2.08, .95), (.95, .3, 1.9), flat('ctd0', (.80, .10, .08), .5)); return [o, c, dr]
def sails():
    br = flat('mb', (.36, .17, .09), .7); sl = zm('zsail', 1.1, (1, 1, 1), .25)
    for k in range(4): a = k * pi / 2; d = V((cos(a), 0, sin(a))); n_ = V((-d.z, 0, d.x)); sweep('bl', [V((0, 0, 0)), d * 5.1], .10, br, 6); mesh('sl', [d * 1.1, d * 5.0, d * 5.0 + n_ * 1.15, d * 1.1 + n_ * 1.15], [(0, 1, 2, 3)], sl)
    ball((0, -.1, 0), .28, br, seg=16)


def build():
    sc = ZA.build(); hide_props(('bfe', 'bhd')); no_old_buckets(); blk, zn, wht = [bpy.data.materials[n] for n in ('bpt', 'znc', 'wpt')]
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('pwf', 'pstw'):
            c = o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8)
            if 1.2 < c.x < 4.8 and 1.8 < c.y < 3.6: o.hide_render = True
    place('barn2', 5.2, 21.5, 18.5, hz(21.5, 18.5) - .3, -40); dn = set()
    for k in ('barn', 'barn2'):
        for _, m in LIB[k]:
            for t in m.materials:
                if t and t.name not in dn: dn.add(t.name); stripe(t, .62, (1, 1, 0), .30, 'World')
    for a in ((3.6, 11.2, 3.6, 2.5, 6, 0), (14.4, 11.8, 3.8, 2.6, -8, 1), (-1.8, 13.6, 3.6, 2.5, 14, 2), (8.0, 14.2, 3.4, 2.4, 0, 1), (18.8, 14.2, 3.8, 2.6, -14, 2), (4.6, 17.0, 3.8, 2.7, 4, 2), (-6.0, 11.6, 3.4, 2.4, 20, 1), (22.5, 11.4, 3.4, 2.4, -20, 0)): cottage(*a)
    m_ = grp('mill', made(mill)); m_.location = (MX, MY, hz(MX, MY) - .1); m_.scale = (1.05,) * 3; G['sails'] = grp('sails', made(sails)); G['sails'].location = (MX, MY - 2.0, hz(MX, MY) + 7.2); G['sails'].scale = (1.05,) * 3; G['sails'].rotation_mode = 'XYZ'
    for a in ((5.4, 5.6, 1.0, 20), (11.2, 5.2, 1.05, -30), (6.4, 9.4, 1.0, 60), (12.0, 9.8, 1.0, 10), (1.4, 7.2, 1.0, -20), (17.2, 7.6, 1.1, 35), (-1.0, 9.6, 1.0, 0)): hay(*a)
    # striped chickens
    G['hb'] = Z3.hen_bakes(); fe = next(m for m in G['hb']['idle'].materials if 'aterial_4' in m.name); hm = zm('zhen', 13., (0, 1, .55), .25, 'Object'); meshes = [G['hb']['idle'], *G['hb']['peck'], *G['hb']['flap']]
    for m in meshes:
        m.use_fake_user = True
        for i, t in enumerate(m.materials):
            if t.name == fe.name: m.materials[i] = hm
    rr = random.Random(5); G['hens'] = []
    for x, y in ((13.2, 3.2), (7.0, 2.6), (12.2, 1.9), (10.8, 3.0), (4.9, 3.1), (13.9, 4.9), (8.7, 5.4), (3.9, 6.4), (11.6, 7.6), (6.0, 7.6), (.4, 1.9), (4.4, 1.7)): o = put(G['hb']['idle']); G['hens'].append((o, x, y, rr.uniform(0, 360), rr.uniform(0, 9)))
    G['dog'] = dog_model(); G['dog'].location = DG + V((0, 0, hz(DG.x, DG.y) + .015)); G['dog'].rotation_euler = (0, 0, D2R(DRZ)); G['dd'] = [(ball(HID[:], .014, (blk, wht)[i % 2], (1, 1, 1), 8), rr.uniform(1400, 1420), rr.uniform(0, 6.28), rr.uniform(.030, .062), rr.uniform(.02, .060), rr.uniform(-.35, .25), rr.uniform(.7, 1.6)) for i in range(70)]
    G['lbr'] = [(lambda b: (setattr(b, 'location', HID), b)[1])(grp('vbr', dup_br())) for _ in VIL + [0]]; G['ldr'] = [ball(HID[:], .017, blk, (1, 1, 1.5), 10) for _ in range(4)]
    feet = [(p.x, p.y) for p in (L1, L2)] + [(DG.x, DG.y), (DG.x + .1, DG.y - .25)] + [(p.x, p.y) for _, p, *_ in PULL + VIL] + [(p.x + s * .4, p.y) for _, p, *_ in PULL for s in S1] + [(8.05 + a, .75) for a in (-.5, -.3, .3, .5)] + [(LX, .3), (LX, .9), (LX, 1.4)]
    low_grass(feet); low_grass([(x, y) for _, x, y, *_ in G['hens']], .25, .2, .3, False); flowers(330, -1.2, 13.4, -5.2, -1.0, feet); flowers(60, -1.0, 13.0, .9, 3.2, feet, 5); bucket(10.0, .15, hz(10, .15), 1.0, zn, blk, None); bucket(6.95, .25, hz(6.95, .25), 1.0, zn, wht, None)
    G['ropes'] = [rope_curve(rop()) for _ in PULL]; G['neck'] = neck_curve(G['cows'][3], rop()); sky_dawn(sc); sd = V(eval(opt('--sd', '(-.62, -.58, .50)'))).normalized()
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        if l.data.type == 'SUN': l.data.energy = 4.6; l.data.color = (1.0, .70, .42); l.data.angle = D2R(1.5); l.rotation_euler = sd.to_track_quat('Z', 'Y').to_euler()
        else: l.data.color = (1.0, .80, .66)
    return sc
def rop(): return bpy.data.materials.get('rope_') or BS.tex_mat('rope_', 'noise', (.62, .42, .20), (.40, .25, .11), scale=60)
def dup_br():
    r = []
    for s in [*G['bfe'].children]: c = s.copy(); bpy.context.collection.objects.link(c); c.parent = None; c.matrix_world = Matrix.Translation((0, 0, .42)); r.append(c)
    c = G['bhd'].copy(); bpy.context.collection.objects.link(c); c.location = (0, 0, 0); c.rotation_mode = 'XYZ'; c.rotation_euler = (0, 0, 0); c.scale = (1, 1, .34); r.append(c); return r


if TAKE == 'I':
    F0, F1 = 1318, 1512
    KEYS = [(1312, (5.86, -2.30, 1.06), (5.78, -.2, 1.08), 1.0, 2.05, 1.0), (1332, (5.80, -2.18, 1.15), (5.72, -.2, 1.15), .8, 1.95, 1.02), (1350, (5.74, -2.06, 1.24), (5.69, -.2, 1.20), .3, 1.65, 1.04), (1366, (6.10, -2.30, 1.24), (6.20, -.1, 1.20), -.2, 2.2, 1.0), (1388, (7.70, -2.80, 1.10), (7.88, .1, 1.05), -.5, 3.0, 1.0), (1408, (9.05, -2.62, 1.00), (9.16, .0, .92), -.3, 1.9, 1.0), (1428, (10.05, -2.75, 1.14), (10.12, .1, 1.04), .3, 2.4, 1.0), (1442, (10.22, -3.55, 1.72), (10.05, .7, 1.28), .6, 3.4, .98), (1458, (9.70, -5.55, 3.40), (9.15, 3.0, 1.95), .5, 6.5, .95), (1476, (9.00, -7.60, 5.70), (8.35, 6.0, 2.75), .2, 13., .94), (1494, (8.45, -8.75, 7.10), (7.90, 7.4, 3.05), 0, 17., .95), (1516, (8.10, -9.35, 7.95), (7.65, 8.2, 3.15), 0, 19., .97)]
else:
    F0, F1 = 1496, 1552
    KEYS = [(1488, (LX - .62, -5.85, 1.24), (LX - .10, .1, 1.36), 1.0, 5.3, .98), (1506, (LX - .44, -5.58, 1.18), (LX - .08, .1, 1.36), .6, 5.0, .98), (1530, (LX - .10, -5.26, 1.10), (LX - .12, .1, 1.35), .0, 4.8, .985), (1558, (LX + .20, -5.00, 1.04), (LX - .15, .1, 1.34), -.4, 4.5, .985)]
PT = path(KEYS)
E['czy'] = dict(E['shocked'], mouth='grin_open', brow=.0, tilt=.0, pupil=(-.35, .1)); E['czy2'] = dict(E['shocked'], mouth='laugh', brow=.0, tilt=.0, pupil=(.35, -.1)); E['czy3'] = dict(E['happy'], mouth='laugh'); E['prd'] = dict(E['happy'], mouth='laugh'); E['prd2'] = dict(E['shocked'], mouth='grin_open', brow=.0, tilt=0., pupil=(.0, .5)); E['pnt'] = dict(E['happy'], mouth='smile', pupil=(.6, -.2)); E['stv'] = dict(E['happy'], mouth='teeth', eyes='closed', brow=-.02, tilt=.3) if False else dict(E['happy'], mouth='teeth', brow=-.03, tilt=.35); E['stv2'] = dict(E['shocked'], mouth='wavy', brow=.05, tilt=-.6)


def lady(f, cam):
    k = KZ; b = sin(f * .33); D = HT[k] / 2.69; Pr = dict(RR.idle(0), breathe=0); first = f < 1396; P_ = L1 if first else L2; P_ = P_ + V((0, 0, hz(P_.x, P_.y) + .035)); hd = .05 + .02 * b; Pr['head_dy'] = -.02 * b
    if first:
        sh = bump(f, 1356, 14); ang = 338; Pr['lean_side'] = 2.5 * sin(f * .5) * (1 + sh); Pr['head_dy'] += .015 * sin(f * 1.4) * sh; h = (.74 + .02 * sin(f * .3), 1.30 + .05 * E_(f, 1334, 1346) + .02 * sin(f * .41)); G['lh'] = h; Pr['arms'] = {-1: rch(k, Pr, ang, -1, *h, .14, .08), 1: [(.46, .24, .06), (.26, .50, .14)]}; e = 'czy' if f < 1352 else blink(f, 1352, 'czy', 'czy2') if f < 1364 else blink(f, 1366, 'czy2', 'czy')
    else:
        tw = E_(f, 1418, 1426) * (1 - E_(f, 1430, 1438)); ang = 326 if f < 1423 else 30 if f < 1434 else 334; sw = sin(f * .42); hd += .05 * abs(sin(f * .21)); Pr['lean_side'] = 5 * sw; mr = -1 if ang > 180 else 1; Pr['arms'] = {s: rch(k, Pr, ang, s, mr * s * (.78 + .05 * sw * s), .98 + .10 * sin(f * .42 + s), .10, .08) for s in S1}; e = 'prd2' if f < 1424 else blink(f, 1424, 'prd2', 'prd')
    Pr['hip_dy'] = hd; Pr['legs'] = {s: [(s * .12, .47 - .5 * hd, .10), (s * .16, 1 - hd / .84 - (0 if first else .07 * max(0, sin(f * .42 + s * pi / 2))), 0)] for s in S1}; Pr['halo'] = (250, 246, 230); Pr['halo_arms'] = 1; return k, P_, ang, Pr, e, 0.
def villager(i, f, cam):
    k, P0, ang, ph = VIL[i]; b = sin(f * .30 + ph); D = HT[k] / 2.69; Pr = dict(RR.idle(0), breathe=0); hd = .05 + .03 * abs(b); Pr['hip_dy'] = hd; Pr['lean_side'] = 5 * b; Pr['legs'] = {s: [(s * .12, .47 - .5 * hd, .10), (s * .15, 1 - hd / .84, 0)] for s in S1}; h = (.72 + .14 * b, 1.60 + .30 * sin(f * .42 + ph)); Pr['arms'] = {1: rch(k, Pr, ang, 1, *h, .12, .08) if ang < 180 else rch(k, Pr, ang, 1, -h[0], h[1], .12, .08), -1: [(-.46, .24, .06), (-.26, .50, .14)]}; return (k, P0 + V((0, 0, hz(P0.x, P0.y) + .05)), ang, Pr, 'pnt', 0.), (h if ang < 180 else (-h[0], h[1]))
def puller(i, f, cam):
    k, P0, _, ph = PULL[i]; sd = -1 if P0.x < LX else 1; D = HT[k] / 2.69; tug = sin(f * .36 + ph * .2); t2 = sin(f * .72 + ph); ang = 38 if sd < 0 else 322; Pr = dict(RR.idle(0), breathe=0); hd = .12 + .03 * tug; Pr['hip_dy'] = hd; Pr['lean_side'] = sd * (17 + 5 * tug); Pr['head_dy'] = -.02 * tug; P_ = P0 + V((sd * .06 * tug, 0, hz(P0.x, P0.y) + .035))
    sl = .10 * ((f * .045 + ph * .13) % 1.); Pr['legs'] = {s: [(-sd * .16 + s * .10, .46 - .5 * hd, .10), (-sd * (.26 + sl) + s * .17, 1 - hd / .82 - .03 * max(0, t2 * s), 0)] for s in S1}; h = (-sd * (.60 - .10 * tug), 1.18 + .04 * t2); Pr['arms'] = {s: rch(k, Pr, ang, s, h[0] + (.11 * -sd if s * -sd * (1 if sd < 0 else -1) > 0 else 0), h[1] + .02 * s, .10, .07) for s in S1}
    e = ('stv', 'stv2')[((f + ph * 5) // 26) % 2]; return (k, P_, ang, Pr, e, 0.), h


def apply(sc, f):
    cam = set_cam(PT, f); I_ = TAKE == 'I'; L = []; G['zb'].outputs[0].default_value = .6
    for i, cw in enumerate(G['cows']):
        if i < 2: continue
        if i == 2: mo = bump(f, 1391, 14); movecow(cw, .10 * sin(f * .06) - .45 * E_(f, 1378, 1390), .05 * sin(f * .2) - .22 * mo, sin(f * .16), .008 * sin(f * .14))
        elif i == 3: movecow(cw, .09 * sin(f * .05) + .30 * sin(f * .09) * (not I_), .04 * sin(f * .24), 1.1 * sin(f * .13), .008 * sin(f * .14))
        elif I_ and f > 1445: movecow(cw, .15 * sin(f * .05 + i), .2 + .05 * sin(f * .2 + i), sin(f * .15 + i), 0)
    if I_: L.append(lady(f, cam)); hs = []
    if I_ and f > 1442:
        for i in range(len(VIL)): l, h = villager(i, f, cam); L.append(l); hs.append(h)
    if not I_: PU = [puller(i, f, cam) for i in range(2)]; L = [p[0] for p in PU]
    people(L, cam); br = G['lbr']; [setattr(b, 'location', HID) for b in br]; [setattr(o, 'location', HID) for o in G['ldr']]
    G['bfe'].location = HID; G['bhd'].location = HID
    if I_ and f < 1396:
        k, P_, *_ = L[0]; h = off_card(P_, HT[k] / 2.69, cam, *G['lh'], .10); b = br[0]; b.location = h + V((0, 0, -.13)); d = V((.16, -.10, 1)); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized()); tip = h + V((.09, -.09, .26))
        for i, o in enumerate(G['ldr']):
            t = (f + 9 * i) % 36; z0 = tip.z - .02
            if t < 14: o.location = tip + V((.03 * (i % 2), -.02, -.02 - .02 * t / 14)); s = .017 * (.3 + .8 * t / 14); o.scale = (s, s, s * (1 + t / 14))
            else: u = t - 14; z = z0 - .02 - .0055 * u * u; o.location = tip + V((.03 * (i % 2), -.02, 0)) if False else V((tip.x + .03 * (i % 2), tip.y - .02, z)); o.scale = (.017, .017, .028)
    if I_ and f > 1442:
        for (k, P_, ang, *_), h, b in zip(L[1:], hs, br[1:]): w = off_card(P_, HT[k] / 2.69, cam, *h, .10); b.location = w; b.rotation_mode = 'XYZ'; b.rotation_euler = (-.5, .7 if ang < 180 else -.7, 0)
    if I_ and 1370 < f < 1480: dog_pose(f)
    if I_:
        for o, t0, a, v, vz, dy, s in G['dd']:
            t = f - t0
            if t < 0: o.location = HID; continue
            r = D2R(DRZ); p = DG + V((-sin(r) * dy, cos(r) * dy, .34)) + V((cos(a) * v * t, sin(a) * v * .6 * t, vz * t - .0050 * t * t)); o.location = p if p.z > .03 else HID; o.scale = (.013 * s,) * 3
        G['sails'].rotation_euler = (0, f * .045, 0)
    for o, x, y, rz, ph in G['hens']:
        t = (f * .9 + 13 * ph) % 40; pk = 0 if t < 16 else sin(pi * (t - 16) / 24); m = G['hb']['idle'] if pk < .15 else G['hb']['peck'][min(3, int(pk * 4))]; o.data = m; s = Z3.HK * (1.1 if y > 4 else 1.); o.matrix_world = Matrix.Translation((x + .05 * sin(f * .05 + ph), y, hz(x, y) + .01)) @ Matrix.Rotation(D2R(rz + 10 * sin(f * .08 + ph)), 4, 'Z') @ Matrix.Scale(s, 4)
    if not I_:
        NK = neck_set(G['neck'], G['cows'][3])
        for (l, h), o in zip(PU, G['ropes']): k, P_, *_ = l; w = off_card(P_, HT[k] / 2.69, cam, *h, .10); nk = min(NK, key=lambda p: (p - w).length); e = w + (w - nk).normalized() * .06; set_rope(o, e, nk, .015 + .01 * sin(f * .72))
    else: G['neck'].location = HID; [setattr(o, 'location', HID) for o in G['ropes']]


if __name__ == '__main__': run(TAKE, 'valley_set', build, apply, PT, F0, F1)

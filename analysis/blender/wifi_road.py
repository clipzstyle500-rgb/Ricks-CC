#!/usr/bin/env python3
"""Hook picture of "Why He Painted a Wi-Fi Password on the Road": python wifi_road.py hook OUT.png [--scale 40] [--samples 12]"""
import ideas3 as I
from ideas3 import *
import cv2
if '--box' in ARG: pass
BKX, BKY = -1.18, -2.25; PW, PL = 3.7, 15.0; Y0 = -4.2                                              # painted area on the road: width, length, near edge


def paint_png():
    """The password: Wi-Fi sign, fish, sun, banana, star, snail - hand painted, no letters, no numbers."""
    k = 140; W, H = int(PW * k), int(PL * k); a = np.zeros((H, W), np.uint8); X = lambda u: int((u / PW + 0.5) * W); Y = lambda v: int(H - (v - Y0) * k); th = int(0.21 * k); rs = np.random.RandomState(4)
    def line(p, t=th, cl=False): cv2.polylines(a, [np.array([(X(x), Y(y)) for x, y in p], np.int32)], cl, 255, t, cv2.LINE_AA)
    def fill(p): cv2.fillPoly(a, [np.array([(X(x), Y(y)) for x, y in p], np.int32)], 255, cv2.LINE_AA)
    def hole(x, y, r): cv2.circle(a, (X(x), Y(y)), int(r * k), 0, -1, cv2.LINE_AA)
    arc = lambda cx, cy, r, d0, d1, n=40, q=1.0: [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * i / n)), cy + q * r * math.sin(math.radians(d0 + (d1 - d0) * i / n))) for i in range(n + 1)]
    cy = -2.55; cv2.circle(a, (X(0), Y(cy + 0.05)), int(0.23 * k), 255, -1, cv2.LINE_AA)                                                       # Wi-Fi sign
    for r in (0.72, 1.24): line(arc(0, cy, r, 42, 138), int(0.25 * k))
    line(arc(0, cy, 1.78, 74, 138), int(0.25 * k))                                                                                          # last arc: he is painting it right now
    y = 0.75; fill([(-0.25 + 0.85 * math.cos(t), y + 0.42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)]); fill([(0.45, y), (1.15, y + 0.5), (1.0, y), (1.15, y - 0.5)]); hole(-0.68, y + 0.10, 0.09)      # fish
    y = 2.6; cv2.circle(a, (X(0), Y(y)), int(0.46 * k), 255, -1, cv2.LINE_AA); [line([(0.62 * math.cos(t), y + 0.62 * math.sin(t)), (0.92 * math.cos(t), y + 0.92 * math.sin(t))], int(0.15 * k)) for t in np.arange(8) * math.pi / 4]      # sun
    y = 5.0; fill(arc(0, y + 0.75, 1.25, 205, 335) + [(x, v + 0.0) for x, v in arc(0, y + 1.25, 1.33, 326, 214)])                             # banana
    y = 6.9; fill([((0.85 if i % 2 == 0 else 0.36) * math.sin(math.pi * i / 5), y + (0.85 if i % 2 == 0 else 0.36) * math.cos(math.pi * i / 5)) for i in range(10)])      # star
    y = 8.9; line([(0.15 + (0.08 + 0.055 * t) * math.cos(t), y + 0.2 + (0.08 + 0.055 * t) * math.sin(t)) for t in np.linspace(0, 11.5, 120)], int(0.13 * k)); fill([(-1.05, y - 0.62), (1.15, y - 0.62), (0.9, y - 0.42), (-0.9, y - 0.40)]); line([(-0.95, y - 0.5), (-0.92, y + 0.25)], int(0.2 * k))      # snail
    n = cv2.resize(rs.rand(H // 9, W // 9).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(rs.rand(H // 40, W // 3).astype(np.float32), (W, H)); e = cv2.GaussianBlur(a, (0, 0), 3).astype(np.float32) / 255; al = np.clip((e + (n - 0.5) * 0.42 - 0.42) * 7, 0, 1) * np.clip(0.80 + 0.45 * n2, 0, 1)
    for _ in range(60): x_, y_ = rs.randint(0, W), rs.randint(0, H); cv2.circle(al, (int(x_), int(y_)), int(rs.randint(2, 7)), 1.0, -1, cv2.LINE_AA)                        # drips
    p = os.path.join(T.OUT, 'wifipaint.png'); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (40, 196, 250); im[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8); cv2.imwrite(p, im); return p


def hook(sc):
    BS.sky(sc, [(0.5, (0.98, 0.84, 0.66)), (0.57, (0.62, 0.78, 0.88)), (0.80, (0.16, 0.44, 0.74))], 0.85); sun(36, -52, 3.9, (1, 0.86, 0.66), 1.2)
    g = B4.ground(1, P('grass', 'leafy_grass', 1.6, (0.60, 0.95, 0.34), 0.7)); g.scale = (300, 300, 1); g.location.z = -0.03
    asp = P('asph', 'clean_asphalt', 2.4, (0.66, 0.65, 0.72), 0.6); box((0, 40, -0.05), (4.7, 110, 0.1), asp); pav = P('pav', 'patterned_paving', 1.4, (0.95, 0.86, 0.76), 0.6); cur = P('curb', 'stone_tiles_02', 0.9, (0.92, 0.88, 0.82), 0.5)
    for s in S1: box((s * 3.35, 40, 0.0), (1.9, 110, 0.16), pav); box((s * 2.42, 40, 0.01), (0.16, 110, 0.20), cur)
    p = paint_png(); m = bpy.data.materials.new('wp'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.22; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    me = bpy.data.meshes.new('wp'); me.from_pydata([(-PW / 2, Y0, 0.006), (PW / 2, Y0, 0.006), (PW / 2, Y0 + PL, 0.006), (-PW / 2, Y0 + PL, 0.006)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new('wp', me); bpy.context.collection.objects.link(o)
    # ---- the quiet man's small green house, the neighbour's big house, more street behind
    lit = flat('winw', (0.95, 0.70, 0.36), 0.2, emit=0.25); tr = flat('trw', (0.66, 0.62, 0.53), 0.6); rs, rr = P('rs', 'clay_roof_tiles_02', 1.3, (0.40, 0.46, 0.58), 0.9), P('rr', 'clay_roof_tiles_02', 1.3, (1.0, 0.56, 0.42), 0.9)
    cottage(-6.1, 9.6, 4.2, 4.0, 2.7, paint('w1', (0.22, 0.46, 0.30)), rr, tr, flat('s1', (0.55, 0.20, 0.07), 0.5), flat('d1', (0.72, 0.30, 0.06), 0.45), lit); cottage(6.9, 10.4, 5.6, 4.6, 4.4, paint('w2', (0.66, 0.24, 0.30)), rs, tr, flat('s2', (0.10, 0.12, 0.28), 0.5), flat('d2', (0.10, 0.12, 0.28), 0.45), lit)
    for x, y, c, h, r_ in ((-6.6, 19, (0.72, 0.46, 0.12), 3.2, rs), (6.4, 20.5, (0.16, 0.38, 0.55), 3.0, rr), (-6.8, 29, (0.60, 0.26, 0.20), 3.0, rr), (6.8, 31, (0.68, 0.56, 0.30), 3.2, rs)): cottage(x, y, 4.6, 4.2, h, paint('w%.0f%.0f' % (x, y), c), r_, tr, flat('s%.0f' % y, (0.3, 0.12, 0.08), 0.5), flat('d%.0f' % y, (0.2, 0.2, 0.3), 0.5), lit)
    gs = flat('lfv', (0.12, 0.36, 0.06), 0.6)
    for x, y, z, rz in T.FL: ball((x, y, z + 0.09), 0.08, flat('bf%d' % (rz % 3), [(0.8, 0.08, 0.12), (0.95, 0.55, 0.1), (0.85, 0.35, 0.55)][rz % 3], 0.6), seg=12); ball((x + 0.04, y + 0.05, z), 0.10, gs, seg=12)
    B4.inst('shrub_02', [(-4.7, 1.2, 10, 0.55), (-4.9, 2.6, 80, 0.62), (-4.8, 4.2, 150, 0.55), (4.9, 7.0, 20, 0.6), (-4.9, 6.2, 200, 0.6)]); B4.inst('flower_gazania', [(-4.45 + 0.1 * math.sin(k * 2), 0.6 + 0.42 * k, 50 * k, 1.9) for k in range(13)] + [(4.5, 5.6 + 0.45 * k, 50 * k, 1.9) for k in range(7)])
    B4.inst('street_lamp_01', [(-4.15, 7.6, 0, 1.0), (4.15, 14, 180, 1.0), (-4.15, 20, 0, 1.0)]); B4.inst('island_tree_02', [(-9.5, 14.5, 40, 1.7), (10.5, 16, 100, 1.9), (-10, 25, 10, 1.8), (10, 26, 70, 1.8), (-5, 40, 0, 2.0), (5, 42, 90, 2.0), (0, 62, 30, 2.6), (-12, 52, 60, 2.4), (12, 55, 10, 2.4)])
    hill = P('hill', 'leafy_grass', 6, (0.62, 0.92, 0.55), 0.2); [ball((x, y, -4), r, hill, (1, 1, 0.34), 48) for x, y, r in ((-50, 130, 60), (28, 150, 75), (95, 135, 55))]; cl = flat('cl', (0.96, 0.92, 0.88), 1.0, emit=0.10)
    for x, y, z, s in ((-30, 130, 58, 6), (24, 140, 74, 7.5), (48, 130, 52, 6)): cloud(x, y, z, s, cl)
    # ---- race car on the pavement in front of the big house, painted red
    old = set(bpy.data.materials); before = set(bpy.data.objects); BS.car(2.62, 4.7, I_M, rot=math.radians(float(opt('--crot', -18))))
    for mt in {s_.material for o in bpy.data.objects if o not in before for s_ in o.material_slots if s_.material}:
        b = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if mt.use_nodes else None
        if b: c = tuple(b.inputs['Base Color'].default_value)[:3]; print('CAR', mt.name, [round(v, 2) for v in c], bool(b.inputs['Base Color'].links))
        for l in list(mt.node_tree.links) if b else []:                                     # blue car photo paint -> red
            if l.to_node == b and l.to_socket.name == 'Base Color': h = mt.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = 0.87; h.inputs['Saturation'].default_value = 1.05; h.inputs['Value'].default_value = 1.35; mt.node_tree.links.new(l.from_socket, h.inputs['Color']); mt.node_tree.links.new(h.outputs[0], b.inputs['Base Color'])
        if b and any(k in mt.name.lower() for k in ('grey', 'gray', 'body', 'paint', 'matte')): b.inputs['Base Color'].default_value = (0.62, 0.03, 0.035, 1); b.inputs['Metallic'].default_value = 0.2; b.inputs['Roughness'].default_value = 0.22
    # ---- the quiet man with a long paint roller, bucket; the rich neighbour laughs, his ice cream lands on the car
    k = 'wr_quiet'; hh = 1.86; mx, my, D = -1.22, -0.92, 1.86 / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 11; Pr['hip_dy'] = 0.10
    h1, h2 = (0.42, 1.20), (0.95, 0.94); Pr['arms'] = {-1: reach(k, Pr, 44, -1, h1[0], h1[1], 0.14, 0.0), 1: reach(k, Pr, 44, 1, h2[0], h2[1], 0.16, 0.06)}; Pr['legs'] = {1: [(0.04, 0.46, 0.22), (0.05, 0.90, 0.24)], -1: [(-0.02, 0.44, 0.04), (-0.04, 0.90, -0.30)]}; add(k, hh, mx, my, 0.0, 44, Pr, 'smug')
    a, b_ = [V((mx + q[0] * D, my - 0.07, q[1] * D)) for q in (h1, h2)]; tip = V((0.52, -0.88, 0.09)); d = (a - b_).normalized(); wdp = flat('pole', (0.60, 0.38, 0.18), 0.5); sweep('pl', [a + d * 0.20, a, b_, b_.lerp(tip, 0.55) + V((0, 0, 0.02)), tip + V((-0.10, 0.0, 0.10))], 0.021, wdp, 12)
    yl = flat('ypaint', (0.96, 0.55, 0.03), 0.2); sweep('rol', [tip + V((-0.17, 0.05, 0)), tip + V((0.17, -0.05, 0))], 0.085, yl, 24); sweep('hd', [tip + V((-0.10, 0, 0.10)), tip + V((-0.21, 0.06, 0.06)), tip + V((-0.19, 0.055, 0))], 0.012, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    o = lathe('bkt', [(0, 0.01), (0.15, 0.0), (0.19, 0.34), (0.205, 0.345), (0.205, 0.37), (0.18, 0.37), (0.175, 0.30), (0, 0.30)], flat('bk', (0.72, 0.74, 0.76), 0.3, metal=0.8)); o.location = (BKX, BKY, 0); o = lathe('bp', [(0.178, 0), (0.0, 0.003)], yl); o.location = (BKX, BKY, 0.315); sweep('bh', [(BKX + 0.2 * math.cos(q), BKY - 0.10 * math.sin(q), 0.36 - 0.17 * math.sin(q)) for q in [i * math.pi / 14 for i in range(15)]], 0.008, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    for q, l in ((3.9, 0.20), (4.6, 0.28), (5.2, 0.15)): x, y = BKX + 0.198 * math.cos(q), BKY + 0.198 * math.sin(q); sweep('dp', [(x, y, 0.36), (x * 1.002, y - 0.004, 0.36 - l)], 0.017, yl, 10)
    k = 'wr_rich'; hh = 1.80; rx, ry = 1.34, 1.35; D = hh / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 9; Pr['hip_dy'] = 0.04; Pr['arms'] = {-1: [(-0.32, 0.34, 0.26), (-0.02, 0.50, 0.44)], 1: reach(k, Pr, 330, 1, 0.98, 1.92, 0.10, 0.10)}; Pr['legs'] = {s: [(s * 0.08, 0.47, 0.06), (s * 0.06, 0.95, 0)] for s in S1}; add(k, hh, rx, ry, 0.0, 330, Pr, 'laughing')
    hx, hz = rx + 0.98 * D, 1.92 * D; cn = BS.tex_mat('cone', 'noise', (0.55, 0.28, 0.09), (0.72, 0.42, 0.16), scale=30, bump=0.5); d = V((0.42, 0, 0.90)).normalized(); sweep('cn', [V((hx, ry - 0.07, hz)) - d * 0.17, V((hx, ry - 0.07, hz)) + d * 0.17], lambda t: 0.008 + 0.082 * t, cn, 20)
    pk = flat('ice', (0.95, 0.42, 0.52), 0.45); mt = flat('ice2', (0.45, 0.82, 0.66), 0.45); ball((hx + 0.40, ry - 0.05, hz + 0.33), 0.125, pk); ball((hx + 0.55, ry - 0.03, hz + 0.18), 0.115, mt); [ball((hx + 0.40 + R.uniform(-.25, .1), ry - 0.05, hz + 0.36 + R.uniform(-.05, .2)), R.uniform(.012, .026), pk, seg=8) for _ in range(9)]
    # ---- the clue: a tiny old turtle waits at the kerb with the lettuce basket
    tx, ty, tz = 1.42, -1.25, 0.0; sk = flat('tsk', (0.36, 0.50, 0.20), 0.6); sh = BS.tex_mat('shell', 'noise', (0.16, 0.13, 0.05), (0.42, 0.29, 0.10), scale=16, bump=0.5); ball((tx, ty, tz + 0.10), 0.20, sh, (1.15, 1.0, 0.75)); sweep('tr', [(tx + 0.235 * math.cos(q), ty + 0.205 * math.sin(q), tz + 0.085) for q in [i * 2 * math.pi / 40 for i in range(41)]], 0.022, sk, 10, cap=False)
    for sx in S1: ball((tx + sx * 0.15, ty - 0.13, tz + 0.045), 0.055, sk, (1.2, 0.8, 0.9), 16)
    sweep('tn', [(tx + 0.18, ty, tz + 0.09), (tx + 0.27, ty - 0.01, tz + 0.15), (tx + 0.32, ty - 0.02, tz + 0.22)], 0.042, sk, 14); ball((tx + 0.345, ty - 0.02, tz + 0.25), 0.070, sk, (1.15, 0.9, 0.95)); ball((tx + 0.375, ty - 0.082, tz + 0.27), 0.020, flat('blk', (0.01, 0.01, 0.012), 0.2), seg=12)
    shoot(sc, V((0.10, -5.6, 2.55)), V((0.02, 0, 1.30)), 26, -1.0, 5.2, 4.0)


sc, I_M = BS.new_scene(); BM.mats_med(I_M); hook(sc)

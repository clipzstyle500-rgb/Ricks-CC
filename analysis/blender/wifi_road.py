#!/usr/bin/env python3
"""Hook picture of "Why He Painted a Wi-Fi Password on the Road": python wifi_road.py hook OUT.png [--scale 40] [--samples 12]"""
import ideas3 as I
from ideas3 import *
import cv2
if '--box' in ARG: pass
BKX, BKY = 0.95, -0.36; PW, PL = 3.7, 15.0; Y0 = -4.2                                              # painted area on the road: width, length, near edge


def paint_png():
    """The password: Wi-Fi sign, fish, sun, banana, star, snail - hand painted, no letters, no numbers."""
    k = 140; W, H = int(PW * k), int(PL * k); a = np.zeros((H, W), np.uint8); X = lambda u: int((u / PW + 0.5) * W); Y = lambda v: int(H - (v - Y0) * k); th = int(0.21 * k); rs = np.random.RandomState(4)
    def line(p, t=th, cl=False): cv2.polylines(a, [np.array([(X(x), Y(y)) for x, y in p], np.int32)], cl, 255, t, cv2.LINE_AA)
    def fill(p): cv2.fillPoly(a, [np.array([(X(x), Y(y)) for x, y in p], np.int32)], 255, cv2.LINE_AA)
    def hole(x, y, r): cv2.circle(a, (X(x), Y(y)), int(r * k), 0, -1, cv2.LINE_AA)
    from PIL import Image, ImageDraw, ImageFont                                # WIFI / PASSWORD / STRAWBERRY, hand painted capitals stretched along the road
    F = next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(f)); ft = ImageFont.truetype(F, 300)
    for word, hw, y0, y1 in (('WIFI', 1.18, 3.15, 6.6), ('PASSWORD', 1.66, 0.05, 2.45), ('STRAWBERRY', 1.76, -2.65, -0.75)):
        wt = [1.42 if c == 'W' else 0.62 if c == 'I' else 0.96 for c in word]; u = 2 * hw / sum(wt); pos = np.cumsum([0] + wt) * u
        for q, ch in enumerate(word):
            bb = ft.getbbox(ch); im = Image.new('L', (bb[2] - bb[0], bb[3] - bb[1]), 0); ImageDraw.Draw(im).text((-bb[0], -bb[1]), ch, font=ft, fill=255); w_ = wt[q] * u * k * (0.88 if ch != 'I' else 0.52) * rs.uniform(.96, 1.04); h_ = (y1 - y0) * k * rs.uniform(.96, 1.02)
            g = im.resize((int(w_), int(h_)), Image.LANCZOS).rotate(rs.uniform(-2.2, 2.2), expand=True, resample=Image.BICUBIC); cx = X(-hw + (pos[q] + pos[q + 1]) / 2); g = np.array(g); yy = Y((y0 + y1) / 2 + rs.uniform(-.05, .05)) - g.shape[0] // 2; xx = cx - g.shape[1] // 2; xx = max(0, min(W - g.shape[1], xx)); a[yy:yy + g.shape[0], xx:xx + g.shape[1]] = np.maximum(a[yy:yy + g.shape[0], xx:xx + g.shape[1]], g)
    n = cv2.resize(rs.rand(H // 9, W // 9).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); n2 = cv2.resize(rs.rand(H // 40, W // 3).astype(np.float32), (W, H)); e = cv2.GaussianBlur(a, (0, 0), 3).astype(np.float32) / 255; al = np.clip((e + (n - 0.5) * 0.34 - 0.40) * 7, 0, 1) * np.clip(0.80 + 0.45 * n2, 0, 1)
    for _ in range(26): x_, y_ = rs.randint(0, W), rs.randint(0, H); cv2.circle(al, (int(x_), int(y_)), int(rs.randint(2, 7)), 1.0, -1, cv2.LINE_AA)                        # drips
    p = os.path.join(T.OUT, 'wifipaint.png'); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (40, 196, 250); im[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8); cv2.imwrite(p, im); return p


def bend(y):
    """Centre line of the road: straight in front, then a long S into the distance."""
    t = max(0.0, y - 12.0); return min(1, t / 16) ** 2 * (3 - 2 * min(1, t / 16)) * (8.5 + 0.06 * t) * math.sin(t / 13.5)
def ribbon(a, b, z, mat, y0=-12.0, y1=112.0, n=260):
    """Strip that follows the road between the offsets a and b (measured square to the road)."""
    v = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; d = V((bend(y + .1) - bend(y - .1), 0.2, 0)).normalized(); q = V((d.y, -d.x, 0)); c = V((bend(y), y, z)); v += [c + q * a, c + q * b]
    return mesh('rb', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat)
def path(pts, w0, w1, z, mat):
    P_ = [V((*p, z)) for p in pts]; v = []
    for i, p in enumerate(P_): d = (P_[min(len(P_) - 1, i + 1)] - P_[max(0, i - 1)]).normalized(); q = V((d.y, -d.x, 0)); v += [p + q * w0, p + q * w1]
    return mesh('pt', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P_) - 1)], mat)
def field(name, kind, pts, z, ang, row=1.1):
    """Farm field: crop rows drawn on soil (strawberry = leaves with red berries, flower = purple rows)."""
    k = 64; n = 8; im = np.zeros((n * k, k * 2, 3), np.uint8); im[:] = (40, 66, 104); rs = np.random.RandomState(len(name)); g = ((40, 140, 66), (58, 176, 96)) if kind == 'berry' else ((190, 80, 150), (226, 128, 190))
    for _ in range(1500): c = (int(rs.uniform(6, 112)), int(rs.uniform(0, n * k))); cv2.circle(im, c, int(rs.randint(4, 11)), g[rs.randint(0, 2)], -1, cv2.LINE_AA)
    if kind == 'berry':
        for _ in range(230): cv2.circle(im, (int(rs.uniform(8, 108)), int(rs.uniform(0, n * k))), int(rs.randint(5, 10)), (44, 36, 214), -1, cv2.LINE_AA)
    p = os.path.join(T.OUT, f'field_{name}.png'); cv2.imwrite(p, im); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9; ge = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(ang)); mp.inputs['Scale'].default_value = (1 / row, 1 / (row * 4), 1); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(ge.outputs['Position'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    mesh(name, [(x, y, z) for x, y in pts], [tuple(range(len(pts)))], m)
def windmill(x, y, s, a):
    wl = flat('mw', (0.80, 0.74, 0.64), 0.7); br = flat('mb', (0.36, 0.17, 0.09), 0.7); o = lathe('wm', [(2.2, 0), (1.45, 6.5), (1.45, 6.6)], wl, 16); o.location = (x, y, 0); o.scale = (s,) * 3; o = lathe('wc', [(1.65, 0), (1.5, 0.5), (0, 2.1)], flat('mr', (0.55, 0.12, 0.08), 0.6), 16); o.location = (x, y, 6.6 * s); o.scale = (s,) * 3; box((x, y - 2.1 * s, 0.9 * s), (0.9 * s, 0.3 * s, 1.8 * s), br)
    for k in range(4): q = math.radians(a + 90 * k); d = V((math.cos(q), 0, math.sin(q))); n_ = V((-d.z, 0, d.x)); c = V((x, y - 1.9 * s, 7.0 * s)); sweep('bl', [c, c + d * 5.0 * s], 0.10 * s, br, 6); mesh('sl', [c + d * 1.1 * s, c + d * 4.9 * s, c + d * 4.9 * s + n_ * 1.05 * s, c + d * 1.1 * s + n_ * 1.05 * s], [(0, 1, 2, 3)], flat('sail', (0.90, 0.86, 0.76), 0.8))
def town(cx, cy, n, w):
    """Far old town: many small gabled houses in warm colours round a church tower."""
    cols = [(0.78, 0.42, 0.20), (0.82, 0.62, 0.30), (0.62, 0.26, 0.20), (0.36, 0.50, 0.52), (0.84, 0.76, 0.62), (0.52, 0.56, 0.34)]; rf = [flat('tr%d' % i, c, 0.7) for i, c in enumerate(((0.56, 0.14, 0.07), (0.42, 0.11, 0.07), (0.22, 0.25, 0.33)))]; wn = flat('twn', (0.10, 0.13, 0.19), 0.3); rs = random.Random(8)
    for i in range(n):
        q = (i + .5) / n * 2 - 1; x = cx + w * q + rs.uniform(-1, 1); y = cy + rs.uniform(-6, 9) - 5 * (1 - q * q); a = rs.uniform(1.7, 2.7); h = rs.uniform(4.5, 8.5) * (1.15 - .45 * abs(q)); m = flat('tw%d' % (i % 6), cols[i % 6], 0.75); box((x, y, h / 2), (2 * a, 4, h), m); y0 = y - 2.02; mesh('tg', [(x - a - .25, y0 - .2, h), (x + a + .25, y0 - .2, h), (x, y0 - .2, h + a * 1.1), (x - a - .25, y + 2.2, h), (x + a + .25, y + 2.2, h), (x, y + 2.2, h + a * 1.1)], [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2)], rf[i % 3])
        for fz in range(int(h // 2.1)):
            for sx in (-.5, .5): box((x + sx * a, y0, 1.3 + 2.1 * fz), (0.7, 0.1, 1.0), wn)
    st_ = flat('chs', (0.80, 0.72, 0.60), 0.7); box((cx + 2, cy - 7, 8), (4.4, 4.4, 16), st_); mesh('spire', [(cx - .5, cy - 9.5, 16), (cx + 4.5, cy - 9.5, 16), (cx + 4.5, cy - 4.5, 16), (cx - .5, cy - 4.5, 16), (cx + 2, cy - 7, 27)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rf[2]); [box((cx + 2, cy - 9.25, z), (1.3, 0.12, 2.4), wn) for z in (5, 12)]


def porsche(x, y, head):
    """White Porsche 911 GT3 RS, red wheels (Sketchfab 99c74d8f..., Mona x Supercars, CC-BY). head = direction of the nose in degrees."""
    from mathutils import Matrix
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, '99c74d8fa7df42d984903868f6e593f6', 'model.glb')); new = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    root = bpy.data.objects.new('porsche', None); bpy.context.collection.objects.link(root); M_ = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(head - 119.9), 4, 'Z') @ Matrix.Scale(0.2554, 4) @ Matrix.Translation((15.30, -1.70, -0.03))
    for o in new:
        if o.parent is None: mw = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            b = next((n for n in sl.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); nm = sl.material.name.lower()
            if nm.startswith(('badge', 'w1mtl')) or (b and not b.inputs['Alpha'].links and b.inputs['Alpha'].default_value < 0.02): o.hide_render = True
            if b and nm.startswith('paint11'): b.inputs['Base Color'].default_value = (0.72, 0.72, 0.70, 1); b.inputs['Roughness'].default_value = 0.18; b.inputs['Metallic'].default_value = 0.0
    root.matrix_world = M_; return root


def hook(sc):
    BS.sky(sc, [(0.5, (0.98, 0.84, 0.66)), (0.57, (0.62, 0.78, 0.88)), (0.80, (0.16, 0.44, 0.74))], 0.85); sun(36, -52, 3.9, (1, 0.86, 0.66), 1.2)
    g = B4.ground(1, P('grass', 'leafy_grass', 1.6, (0.60, 0.95, 0.34), 0.7)); g.scale = (300, 300, 1); g.location.z = -0.03
    asp = P('asph', 'clean_asphalt', 2.4, (0.66, 0.65, 0.72), 0.6); pav = P('pav', 'patterned_paving', 1.4, (0.95, 0.86, 0.76), 0.6); cur = P('curb', 'stone_tiles_02', 0.9, (0.92, 0.88, 0.82), 0.5); snd_ = BS.tex_mat('verge', 'noise', (0.40, 0.26, 0.13), (0.56, 0.39, 0.21), scale=4, bump=0.4); wh = flat('rline', (0.80, 0.80, 0.77), 0.6)
    ribbon(-2.35, 2.35, 0.0, asp); ribbon(-3.3, 3.3, -0.012, snd_, 14.0); side = [(1.5 + 0.9 * i, 13.6 + 0.011 * (0.9 * i) ** 2) for i in range(60)]
    path(side, -2.5, 2.5, -0.008, snd_); path(side, -1.75, 1.75, 0.003, asp); [path(side[2:], a, a + 0.12, 0.007, wh) for a in (-1.58, 1.46)]                 # side road to the right
    ribbon(-2.18, -2.05, 0.005, wh); ribbon(2.05, 2.18, 0.005, wh, -12.0, 11.7); ribbon(2.05, 2.18, 0.005, wh, 15.5); [ribbon(-0.07, 0.07, 0.005, wh, y, y + 1.5, 6) for y in [8.2 + 3.4 * k for k in range(30)]]
    for sd, a, b in ((-1, -12.0, 17.0), (1, -12.0, 11.2)):
        box((sd * 3.35, (a + b) / 2, 0.0), (1.9, b - a, 0.16), pav); box((sd * 2.42, (a + b) / 2, 0.01), (0.16, b - a, 0.20), cur)
    field('berryL', 'berry', [(-46, 34), (-9, 30), (-2.0, 44), (-7, 62), (-50, 66)], 0.0, 14, 1.5); field('flowR', 'flower', [(12, 33), (44, 34), (52, 60), (14, 62), (17.5, 46)], 0.0, -20, 1.6); field('berryR', 'berry', [(4, 70), (60, 66), (66, 96), (6, 98)], 0.0, 30, 2.0); field('flowL', 'flower', [(-60, 72), (-12, 70), (-14, 97), (-66, 98)], 0.0, -35, 2.0)
    town(2, 128, 34, 46); windmill(-19, 74, 1.15, 25); windmill(27, 84, 1.25, 55); windmill(-40, 90, 1.2, 8)
    p = paint_png(); m = bpy.data.materials.new('wp'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.22; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    me = bpy.data.meshes.new('wp'); me.from_pydata([(-PW / 2, Y0, 0.006), (PW / 2, Y0, 0.006), (PW / 2, Y0 + PL, 0.006), (-PW / 2, Y0 + PL, 0.006)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new('wp', me); bpy.context.collection.objects.link(o)
    # ---- the quiet man's small green house, the neighbour's big house, more street behind
    lit = flat('winw', (0.95, 0.70, 0.36), 0.2, emit=0.25); tr = flat('trw', (0.66, 0.62, 0.53), 0.6); rs, rr = P('rs', 'clay_roof_tiles_02', 1.3, (0.40, 0.46, 0.58), 0.9), P('rr', 'clay_roof_tiles_02', 1.3, (1.0, 0.56, 0.42), 0.9)
    cottage(7.3, 7.9, 4.2, 4.0, 2.5, paint('w1', (0.22, 0.46, 0.30)), rr, tr, flat('s1', (0.55, 0.20, 0.07), 0.5), flat('d1', (0.72, 0.30, 0.06), 0.45), lit); cottage(-6.9, 10.4, 5.6, 4.6, 4.4, paint('w2', (0.66, 0.24, 0.30)), rs, tr, flat('s2', (0.10, 0.12, 0.28), 0.5), flat('d2', (0.10, 0.12, 0.28), 0.45), lit)
    for x, y, c, h, r_ in ((-6.6, 19.5, (0.72, 0.46, 0.12), 3.2, rs), (15.5, 21.5, (0.16, 0.38, 0.55), 3.0, rr)): cottage(x, y, 4.6, 4.2, h, paint('w%.0f%.0f' % (x, y), c), r_, tr, flat('s%.0f' % y, (0.3, 0.12, 0.08), 0.5), flat('d%.0f' % y, (0.2, 0.2, 0.3), 0.5), lit)
    gs = flat('lfv', (0.12, 0.36, 0.06), 0.6)
    for x, y, z, rz in T.FL: ball((x, y, z + 0.09), 0.08, flat('bf%d' % (rz % 3), [(0.8, 0.08, 0.12), (0.95, 0.55, 0.1), (0.85, 0.35, 0.55)][rz % 3], 0.6), seg=12); ball((x + 0.04, y + 0.05, z), 0.10, gs, seg=12)
    B4.inst('shrub_02', [(-4.7, 1.2, 10, 0.55), (-4.9, 2.6, 80, 0.62), (-4.8, 4.2, 150, 0.55), (4.9, 7.0, 20, 0.6), (-4.9, 6.2, 200, 0.6)]); B4.inst('flower_gazania', [(-4.45 + 0.1 * math.sin(k * 2), 0.6 + 0.42 * k, 50 * k, 1.9) for k in range(13)] + [(4.5, 5.6 + 0.45 * k, 50 * k, 1.9) for k in range(7)])
    B4.inst('street_lamp_01', [(-4.15, 7.4, 0, 1.0), (4.15, 10.9, 180, 1.0), (-4.15, 15.6, 0, 1.0)]); B4.inst('island_tree_02', [(-10.5, 15, 40, 1.7), (11.5, 24, 100, 1.7), (-11, 26, 10, 1.6), (20, 27, 70, 1.6), (-5.2, 27.5, 0, 1.3), (-8, 68, 90, 1.9), (22, 66, 30, 1.9), (-26, 69, 60, 1.9), (40, 64, 10, 1.9), (-46, 70, 20, 2.0), (11, 101, 50, 2.0), (-16, 100, 80, 2.0), (-34, 102, 0, 2.0), (36, 102, 33, 2.0)])
    hill = P('hill', 'leafy_grass', 6, (0.62, 0.92, 0.55), 0.2); [ball((x, y, -6), r, hill, (1, 1, 0.26), 48) for x, y, r in ((-90, 215, 80), (20, 250, 95), (120, 220, 80))]; cl = flat('cl', (0.96, 0.92, 0.88), 1.0, emit=0.10)
    for x, y, z, s in ((-46, 190, 62, 8), (40, 200, 74, 9.5), (6, 230, 92, 8), (74, 190, 50, 7)): cloud(x, y, z, s, cl)
    porsche(-3.25, 4.75, float(opt('--crot', -48)))                                # the rich man's white 911 GT3 RS, front to us
    # ---- the quiet man with a long paint roller, bucket; the rich neighbour laughs, his ice cream lands on the car
    k = 'wr_quiet'; hh = 1.86; mx, my, D = 1.62, -0.55, 1.86 / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -9; Pr['hip_dy'] = 0.10
    tip = V((1.56, -2.55, 0.09)); top = V((1.30, my - 0.07, 0.98)); C_ = V((0.0, -6.9, 4.7)); h1, h2 = [((q.x - mx) / D, q.z / D) for q in [C_ + (P_ - C_) * ((my - C_.y) / (P_.y - C_.y)) for P_ in (tip.lerp(top, 0.97), tip.lerp(top, 0.84))]]
    Pr['arms'] = {1: reach(k, Pr, 318, 1, h1[0], h1[1], 0.14, 0.0), -1: reach(k, Pr, 318, -1, h2[0], h2[1], 0.16, 0.06)}; Pr['legs'] = {1: [(0.04, 0.46, 0.22), (0.05, 0.90, 0.24)], -1: [(-0.02, 0.44, 0.04), (-0.04, 0.90, -0.30)]}; add(k, hh, mx, my, 0.0, 318, Pr, 'smug')
    wdp = flat('pole', (0.60, 0.38, 0.18), 0.5); sweep('pl', [tip + V((-0.02, 0.0, 0.12)), top], 0.021, wdp, 12)
    yl = flat('ypaint', (0.96, 0.55, 0.03), 0.2); sweep('rol', [tip + V((-0.17, 0.05, 0)), tip + V((0.17, -0.05, 0))], 0.085, yl, 24); sweep('hd', [tip + V((-0.02, 0, 0.13)), tip + V((-0.21, 0.06, 0.12)), tip + V((-0.19, 0.055, 0))], 0.012, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    o = lathe('bkt', [(0, 0.01), (0.15, 0.0), (0.19, 0.34), (0.205, 0.345), (0.205, 0.37), (0.18, 0.37), (0.175, 0.30), (0, 0.30)], flat('bk', (0.72, 0.74, 0.76), 0.3, metal=0.8)); o.location = (BKX, BKY, 0); o = lathe('bp', [(0.178, 0), (0.0, 0.003)], yl); o.location = (BKX, BKY, 0.315); sweep('bh', [(BKX + 0.2 * math.cos(q), BKY - 0.10 * math.sin(q), 0.36 - 0.17 * math.sin(q)) for q in [i * math.pi / 14 for i in range(15)]], 0.008, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    for q, l in ((3.9, 0.20), (4.6, 0.28), (5.2, 0.15)): x, y = BKX + 0.198 * math.cos(q), BKY + 0.198 * math.sin(q); sweep('dp', [(x, y, 0.36), (x * 1.002, y - 0.004, 0.36 - l)], 0.017, yl, 10)
    k = 'wr_rich'; hh = 1.80; rx, ry = -2.04, 1.10; D = hh / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -9; Pr['hip_dy'] = 0.04; Pr['arms'] = {-1: [(-0.32, 0.34, 0.26), (-0.02, 0.50, 0.44)], 1: reach(k, Pr, 30, 1, 0.74, 2.02, 0.10, 0.10)}; Pr['legs'] = {s: [(s * 0.08, 0.47, 0.06), (s * 0.06, 0.95, 0)] for s in S1}; add(k, hh, rx, ry, 0.035, 30, Pr, 'laughing')
    hx, hz = rx + 0.74 * D, 2.02 * D + 0.035; cn = BS.tex_mat('cone', 'noise', (0.55, 0.28, 0.09), (0.72, 0.42, 0.16), scale=30, bump=0.5); d = V((0.42, 0, 0.90)).normalized(); sweep('cn', [V((hx, ry - 0.07, hz)) - d * 0.17, V((hx, ry - 0.07, hz)) + d * 0.17], lambda t: 0.008 + 0.082 * t, cn, 20)
    pk = flat('ice', (0.95, 0.42, 0.52), 0.45); mt = flat('ice2', (0.45, 0.82, 0.66), 0.45); bx, by, bz = -1.88, 2.05, 1.80; ball((bx, by, bz), 0.15, pk); ball((bx + 0.17, by, bz - 0.10), 0.135, mt); [ball((bx + R.uniform(-.25, .25), by, bz + R.uniform(.12, .42)), R.uniform(.014, .032), pk if _ % 2 else mt, seg=8) for _ in range(12)]
    # ---- the clue: a tiny old turtle waits at the kerb with the lettuce basket
    tx, ty, tz = -1.90, -0.36, 0.0; sk = flat('tsk', (0.36, 0.50, 0.20), 0.6); sh = BS.tex_mat('shell', 'noise', (0.16, 0.13, 0.05), (0.42, 0.29, 0.10), scale=16, bump=0.5); ball((tx, ty, tz + 0.10), 0.20, sh, (1.15, 1.0, 0.75)); sweep('tr', [(tx + 0.235 * math.cos(q), ty + 0.205 * math.sin(q), tz + 0.085) for q in [i * 2 * math.pi / 40 for i in range(41)]], 0.022, sk, 10, cap=False)
    for sx in S1: ball((tx + sx * 0.15, ty - 0.13, tz + 0.045), 0.055, sk, (1.2, 0.8, 0.9), 16)
    sweep('tn', [(tx + 0.18, ty, tz + 0.09), (tx + 0.27, ty - 0.01, tz + 0.15), (tx + 0.32, ty - 0.02, tz + 0.22)], 0.042, sk, 14); ball((tx + 0.345, ty - 0.02, tz + 0.25), 0.070, sk, (1.15, 0.9, 0.95)); ball((tx + 0.375, ty - 0.082, tz + 0.27), 0.020, flat('blk', (0.01, 0.01, 0.012), 0.2), seg=12)
    shoot(sc, V((0.0, -6.9, 4.7)), V((0.0, 0, 2.55)), 27.5, -0.6, 7.2, 8.0)


sc, I_M = BS.new_scene(); BM.mats_med(I_M); hook(sc)

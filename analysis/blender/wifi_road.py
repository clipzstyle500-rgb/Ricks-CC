#!/usr/bin/env python3
"""Hook picture of "Why He Painted a Wi-Fi Password on the Road": python wifi_road.py hook OUT.png [--scale 40] [--samples 12]"""
import ideas3 as I
from ideas3 import *
import cv2
from mathutils import Matrix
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
    p = os.path.join(T.OUT, 'wifipaint.png'); im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (22, 12, 216); im[..., 3] = (np.clip(al, 0, 1) * 255).astype(np.uint8); q = p[:-4] + '_%d.png' % os.getpid(); cv2.imwrite(q, im); os.replace(q, p); return p  # atomic: two renders can start together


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
    k = 64; n = 8; im = np.zeros((n * k, k * 2, 3), np.uint8); im[:] = (52, 104, 160); rs = np.random.RandomState(len(name)); g = ((24, 160, 74), (40, 190, 104)) if kind == 'berry' else ((10, 176, 250), (40, 206, 255))
    for _ in range(1500): c = (int(rs.uniform(6, 112)), int(rs.uniform(0, n * k))); cv2.circle(im, c, int(rs.randint(4, 11)), g[rs.randint(0, 2)], -1, cv2.LINE_AA)
    if kind == 'berry':
        for _ in range(230): cv2.circle(im, (int(rs.uniform(8, 108)), int(rs.uniform(0, n * k))), int(rs.randint(5, 10)), (30, 24, 232), -1, cv2.LINE_AA)
    p = os.path.join(T.OUT, f'field_{name}.png'); cv2.imwrite(p, im); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9; ge = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(ang)); mp.inputs['Scale'].default_value = (1 / row, 1 / (row * 4), 1); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(ge.outputs['Position'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    mesh(name, [(x, y, z) for x, y in pts], [tuple(range(len(pts)))], m)
def windmill(x, y, s, a):
    wl = flat('mw', (0.80, 0.74, 0.64), 0.7); br = flat('mb', (0.36, 0.17, 0.09), 0.7); o = lathe('wm', [(2.2, 0), (1.45, 6.5), (1.45, 6.6)], wl, 16); o.location = (x, y, 0); o.scale = (s,) * 3; o = lathe('wc', [(1.65, 0), (1.5, 0.5), (0, 2.1)], flat('mr', (0.55, 0.12, 0.08), 0.6), 16); o.location = (x, y, 6.6 * s); o.scale = (s,) * 3; box((x, y - 2.1 * s, 0.9 * s), (0.9 * s, 0.3 * s, 1.8 * s), br)
    for k in range(4): q = math.radians(a + 90 * k); d = V((math.cos(q), 0, math.sin(q))); n_ = V((-d.z, 0, d.x)); c = V((x, y - 1.9 * s, 7.0 * s)); sweep('bl', [c, c + d * 5.0 * s], 0.10 * s, br, 6); mesh('sl', [c + d * 1.1 * s, c + d * 4.9 * s, c + d * 4.9 * s + n_ * 1.05 * s, c + d * 1.1 * s + n_ * 1.05 * s], [(0, 1, 2, 3)], flat('sail', (0.90, 0.86, 0.76), 0.8))
def town(cx, cy, n, w):
    """Far old town: many small gabled houses in warm colours round a church tower."""
    cols = [(0.90, 0.38, 0.12), (0.92, 0.60, 0.16), (0.80, 0.22, 0.20), (0.22, 0.52, 0.62), (0.90, 0.80, 0.62), (0.88, 0.42, 0.42)]; rf = [flat('tr%d' % i, c, 0.7) for i, c in enumerate(((0.72, 0.13, 0.05), (0.55, 0.09, 0.06), (0.10, 0.30, 0.42)))]; wn = flat('twn', (0.10, 0.13, 0.19), 0.3); rs = random.Random(8)
    for i in range(n):
        q = (i + .5) / n * 2 - 1; x = cx + w * q + rs.uniform(-1, 1); y = cy + rs.uniform(-6, 9) - 5 * (1 - q * q); a = rs.uniform(1.7, 2.7); h = rs.uniform(4.5, 8.5) * (1.15 - .45 * abs(q)); m = flat('tw%d' % (i % 6), cols[i % 6], 0.75); box((x, y, h / 2), (2 * a, 4, h), m); y0 = y - 2.02; mesh('tg', [(x - a - .25, y0 - .2, h), (x + a + .25, y0 - .2, h), (x, y0 - .2, h + a * 1.1), (x - a - .25, y + 2.2, h), (x + a + .25, y + 2.2, h), (x, y + 2.2, h + a * 1.1)], [(0, 1, 2), (4, 3, 5), (0, 2, 5, 3), (1, 4, 5, 2)], rf[i % 3])
        for fz in range(int(h // 2.1)):
            for sx in (-.5, .5): box((x + sx * a, y0, 1.3 + 2.1 * fz), (0.7, 0.1, 1.0), wn)
    st_ = flat('chs', (0.80, 0.72, 0.60), 0.7); box((cx + 2, cy - 7, 8), (4.4, 4.4, 16), st_); mesh('spire', [(cx - .5, cy - 9.5, 16), (cx + 4.5, cy - 9.5, 16), (cx + 4.5, cy - 4.5, 16), (cx - .5, cy - 4.5, 16), (cx + 2, cy - 7, 27)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rf[2]); [box((cx + 2, cy - 9.25, z), (1.3, 0.12, 2.4), wn) for z in (5, 12)]


LATE = []
def dup(proto, places): LATE.append((proto, places))              # copies are made last: thousands of objects slow every bpy.ops call
def dup_now(proto, places):
    """Cheap copies: every copy shares the meshes of the first one."""
    for x, y, z, rz, sc_ in places:
        for o in proto: c = o.copy(); bpy.context.collection.objects.link(c); c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(sc_, 4) @ o.matrix_world
    for o in proto: o.location.z -= 500
def made(fn): a = set(bpy.data.objects); fn(); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in a]
def puff(x, y, z, s, mat, seed, n=11):
    """Big cloud: many round heaps with one flat bottom."""
    q = random.Random(seed)
    for k in range(n):
        t = (k - (n - 1) / 2) / ((n - 1) / 2); rr_ = s * (0.50 + 0.62 * (1 - t * t)) * q.uniform(.85, 1.2); bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=22, radius=1); o = bpy.context.object; o.location = (x + t * 2.4 * s, y + q.uniform(-.3, .3) * s, z + q.uniform(.1, .45) * s * (1 - t * t))
        for v in o.data.vertices: v.co = v.co * rr_; v.co.z = max(v.co.z * 0.95, z - o.location.z)
        bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
def tree_():
    lf = [BS.tex_mat('tl%d' % i, 'noise', a, b, scale=5, bump=0.9) for i, (a, b) in enumerate((((0.03, 0.17, 0.02), (0.10, 0.36, 0.03)), ((0.06, 0.25, 0.02), (0.17, 0.47, 0.05))))]; sweep('tk', [(0, 0, 0), (0.05, 0, 1.0), (0, 0, 2.0)], lambda t: 0.20 - 0.07 * t, flat('trk', (0.25, 0.12, 0.05), 0.8), 12)
    for i, (a, b, c, q) in enumerate(((0, 0, 3.0, 1.15), (-.85, -.1, 2.55, .85), (.9, 0, 2.6, .9), (.35, -.45, 3.65, .85), (-.45, -.3, 3.55, .8), (.1, -.7, 2.5, .8), (.75, -.4, 3.2, .7), (-.8, .2, 3.1, .75))): ball((a, b, c), q, lf[i % 2], (1, 1, .92), 24)
def berry_():
    g = [flat('bl%d' % i, c, 0.6) for i, c in enumerate(((0.05, 0.26, 0.02), (0.12, 0.42, 0.04)))]; rd = flat('bry', (0.72, 0.015, 0.02), 0.25); q = random.Random(4)
    for i in range(16): a = i * 2.4; d = 0.05 + 0.012 * i; ball((d * math.cos(a), d * math.sin(a), 0.10 + 0.12 * q.random()), 0.085, g[i % 2], (1, 1, .55), 12)
    for i in range(8): a = i * .8 + .3; ball((0.21 * math.cos(a), 0.21 * math.sin(a), 0.07 + 0.12 * (i % 3) / 2), 0.045, rd, (1, 1, 1.25), 12)
def sunf_():
    g = flat('sfg', (0.09, 0.36, 0.03), 0.6); y_ = flat('sfy', (0.95, 0.52, 0.01), 0.5); sweep('ss', [(0, 0, 0), (0.02, 0, .5), (0, -.03, .95)], 0.022, g, 10); [ball((sx * .12, -.01, z), .10, g, (1.2, .5, .25), 12) for sx, z in ((-1, .4), (1, .58))]
    for i in range(12): a = i * math.pi / 6; ball((.145 * math.cos(a), -.05, .97 + .145 * math.sin(a)), .055, y_, (1, .45, 1), 10)
    ball((0, -.065, .97), .105, flat('sfb', (0.16, 0.06, 0.015), 0.8), (1, .45, 1), 16)
def tuft_():
    q = random.Random(2); v = []; f = []
    for i in range(11): a = q.uniform(0, 6.28); d = q.uniform(0, .07); h = q.uniform(.08, .19); x, y = d * math.cos(a), d * math.sin(a); k = len(v); v += [(x - .012, y, 0), (x + .012, y, 0), (x + math.cos(a) * h * .4, y + math.sin(a) * h * .4, h)]; f.append((k, k + 1, k + 2))
    mesh('tuft', v, f, flat('tft', (0.14, 0.50, 0.04), 0.6))
def fence(x, y0, y1):
    w = flat('fnc', (0.86, 0.84, 0.80), 0.5); [box((x, (y0 + y1) / 2, z), (0.035, y1 - y0, 0.06), w) for z in (.22, .48)]; n = int((y1 - y0) / .24)
    for i in range(n + 1): y = y0 + (y1 - y0) * i / n; box((x - .03, y, .33), (0.035, .11, .62), w)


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
            if b and nm.startswith(('paint11', 'secondary1', 'patterncolor1')): b.inputs['Base Color'].default_value = (0.72, 0.72, 0.70, 1); b.inputs['Roughness'].default_value = 0.18; b.inputs['Metallic'].default_value = 0.0
    p11 = next(o.data.materials[0] for o in new if o.type == 'MESH' and o.data.materials[0].name.startswith('Paint11'))    # the model name on the doors is a cut-out layer in the second paint: same paint = no letters
    for o in new:
        if o.type == 'MESH' and o.data.materials[0].name.startswith('Secondary1'): o.data.materials[0] = p11
    root.matrix_world = M_; return root


def street(sc):
    BS.sky(sc, [(0.5, (0.46, 0.76, 0.93)), (0.55, (0.16, 0.56, 0.88)), (0.72, (0.022, 0.31, 0.76))], 1.0); sun(42, -40, 4.3, (1, 0.93, 0.80), 0.7)
    mesh('grass', [(-400, -30, -.03), (400, -30, -.03), (400, 500, -.03), (-400, 500, -.03)], [(0, 1, 2, 3)], BS.tex_mat('grs', 'noise', (0.075, 0.30, 0.008), (0.145, 0.43, 0.016), scale=0.5, bump=0.1))
    asp = BS.tex_mat('asp', 'noise', (0.108, 0.090, 0.098), (0.155, 0.130, 0.140), scale=38, bump=0.35); snd_ = BS.tex_mat('verge', 'noise', (0.36, 0.22, 0.09), (0.55, 0.36, 0.17), scale=14, bump=0.4); wh = flat('rline', (0.80, 0.74, 0.66), 0.6)
    ribbon(-2.35, 2.35, 0.0, asp); ribbon(-3.3, 3.3, -0.012, snd_); side = [(1.5 + 0.9 * i, 13.6 + 0.011 * (0.9 * i) ** 2) for i in range(60)]
    path(side, -2.5, 2.5, -0.008, snd_); path(side, -1.75, 1.75, 0.003, asp); [path(side[2:], a, a + 0.12, 0.007, wh) for a in (-1.58, 1.46)]                 # side road to the right
    ribbon(-2.18, -2.05, 0.005, wh); ribbon(2.05, 2.18, 0.005, wh, -12.0, 11.7); ribbon(2.05, 2.18, 0.005, wh, 15.5); [ribbon(-0.07, 0.07, 0.005, wh, y, y + 1.5, 6) for y in [8.2 + 3.4 * k for k in range(30)]]
    path([(-2.3, 5.2), (-4.5, 6.6), (-7, 8.0)], -1.6, 1.6, -0.006, snd_)                       # sandy drive of the rich man's house
    dup(made(berry_), [(-3.55 - .42 * (k % 2) + R.uniform(-.05, .05), -3.4 + .30 * k, -.02, 50 * k, R.uniform(.95, 1.3)) for k in range(22)]); dup(made(sunf_), [(3.62 + .36 * (k % 3) + R.uniform(-.06, .06), 0.2 + .27 * k, -.02, R.uniform(-14, 14), R.uniform(.9, 1.25)) for k in range(24)])
    dup(made(tuft_), [(sd * R.uniform(3.35, 6.5) + bend(y), y, -.03, R.uniform(0, 360), R.uniform(.9, 1.7)) for sd, y in [(R.choice((-1, 1)), R.uniform(-4, 26)) for _ in range(620)] if not (sd > 0 and 10.6 < y < 17.5) and not (sd < 0 and 3.6 < y < 10)]); fence(4.75, 1.5, 11.0); fence(-4.75, -3.5, 3.6)
    field('berryL', 'berry', [(-46, 34), (-9, 30), (-2.0, 44), (-7, 62), (-50, 66)], 0.0, 14, 1.5); field('flowR', 'flower', [(12, 33), (44, 34), (52, 60), (14, 62), (17.5, 46)], 0.0, -20, 1.6); field('berryR', 'berry', [(4, 70), (60, 66), (66, 96), (6, 98)], 0.0, 30, 2.0); field('flowL', 'flower', [(-60, 72), (-12, 70), (-14, 97), (-66, 98)], 0.0, -35, 2.0)
    field('flowM', 'flower', [(-40, 25), (-9.5, 22.5), (-4.5, 27), (-10, 29.5), (-42, 32)], 0.0, 8, 1.3); field('flowF', 'flower', [(-20, 47), (-1, 47.5), (3, 58), (-22, 60)], 0.004, 12, 1.6)
    town(2, 128, 34, 46); G['mills'] = [(x_, y_, s_, made(lambda: windmill(x_, y_, s_, a_))) for x_, y_, s_, a_ in ((-19, 74, 1.15, 25), (27, 84, 1.25, 55), (-40, 90, 1.2, 8))]
    p = paint_png(); m = bpy.data.materials.new('wp'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.55; b.inputs['Specular IOR Level'].default_value = 0.25; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    G['wpm'] = m; me = bpy.data.meshes.new('wp'); me.from_pydata([(-PW / 2, Y0, 0.006), (PW / 2, Y0, 0.006), (PW / 2, Y0 + PL, 0.006), (-PW / 2, Y0 + PL, 0.006)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new('wp', me); bpy.context.collection.objects.link(o); G['wp'] = o
    # ---- the quiet man's small green house, the neighbour's big house, more street behind
    lit = flat('winw', (0.95, 0.70, 0.36), 0.2, emit=0.25); tr = flat('trw', (0.66, 0.62, 0.53), 0.6); rs, rr = P('rs', 'clay_roof_tiles_02', 1.3, (0.40, 0.46, 0.58), 0.9), P('rr', 'clay_roof_tiles_02', 1.3, (1.0, 0.56, 0.42), 0.9)
    cottage(7.3, 7.9, 4.2, 4.0, 2.5, paint('w1', (0.20, 0.58, 0.36)), rr, tr, flat('s1', (0.55, 0.20, 0.07), 0.5), flat('d1', (0.72, 0.30, 0.06), 0.45), lit); cottage(-6.9, 10.4, 5.6, 4.6, 4.4, paint('w2', (0.86, 0.26, 0.30)), rs, tr, flat('s2', (0.10, 0.12, 0.28), 0.5), flat('d2', (0.10, 0.12, 0.28), 0.45), lit)
    for x, y, c, h, r_ in ((-6.6, 19.5, (0.72, 0.46, 0.12), 3.2, rs), (15.5, 21.5, (0.16, 0.38, 0.55), 3.0, rr)): cottage(x, y, 4.6, 4.2, h, paint('w%.0f%.0f' % (x, y), c), r_, tr, flat('s%.0f' % y, (0.3, 0.12, 0.08), 0.5), flat('d%.0f' % y, (0.2, 0.2, 0.3), 0.5), lit)
    B4.inst('street_lamp_01', [(-3.75, 9.6, 0, 1.0), (3.75, 11.3, 180, 1.0)])
    dup(made(tree_), [(-10.8, 15.5, 0, 0, 1.25), (11.5, 24, 0, 80, 1.35), (-8.6, 26, 0, 200, 1.15), (21, 28, 0, 30, 1.3), (-12, 29, 0, 100, 1.3), (-9, 67, 0, 9, 1.6), (13, 65, 0, 120, 1.5), (16.5, 66.5, 0, 220, 1.7), (-27, 69, 0, 60, 1.7), (44, 64, 0, 0, 1.8), (-46, 68, 0, 70, 1.8)] + [(-70 + 7.4 * k + R.uniform(-2.5, 2.5), 106 + R.uniform(-3, 3), 0, 40 * k, R.uniform(1.3, 1.9)) for k in range(20) if abs(-70 + 7.4 * k) > 5])
    hill = BS.tex_mat('hill', 'noise', (0.12, 0.38, 0.07), (0.18, 0.48, 0.10), scale=0.05); [ball((x, y, -6), r, hill, (1, 1, 0.26), 48) for x, y, r in ((-90, 215, 80), (20, 250, 95), (120, 220, 80))]; cl = flat('cl', (0.60, 0.55, 0.47), 1.0); cb = cl.node_tree.nodes['Principled BSDF']; cb.inputs['Emission Color'].default_value = (0.36, 0.41, 0.60, 1); cb.inputs['Emission Strength'].default_value = 1.0
    for i, (x, y, z, s) in enumerate(((-52, 230, 62, 17), (50, 240, 70, 20), (4, 300, 128, 17), (-14, 330, 40, 12), (92, 300, 34, 16), (-105, 300, 34, 17))): puff(x, y, z, s, cl, i + 3)
    G['car'] = porsche(-3.40, 5.60, float(opt('--crot', -48)))                                # the rich man's white 911 GT3 RS, front to us


def hook(sc):
    street(sc)
    # ---- the quiet man with a long paint roller, bucket; the rich neighbour laughs, his ice cream lands on the car
    k = 'wr_quiet'; hh = 1.86; mx, my, D = 1.62, -0.55, 1.86 / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -9; Pr['hip_dy'] = 0.10
    tip = V((1.56, -2.55, 0.09)); top = V((1.30, my - 0.07, 0.98)); C_ = V((0.0, -6.9, 4.7)); h1, h2 = [((q.x - mx) / D, q.z / D) for q in [C_ + (P_ - C_) * ((my - C_.y) / (P_.y - C_.y)) for P_ in (tip.lerp(top, 0.97), tip.lerp(top, 0.84))]]
    Pr['arms'] = {1: reach(k, Pr, 318, 1, h1[0], h1[1], 0.14, 0.0), -1: reach(k, Pr, 318, -1, h2[0], h2[1], 0.16, 0.06)}; Pr['legs'] = {1: [(0.04, 0.46, 0.22), (0.05, 0.90, 0.24)], -1: [(-0.02, 0.44, 0.04), (-0.04, 0.90, -0.30)]}; add(k, hh, mx, my, 0.0, 318, Pr, 'smug')
    wdp = flat('pole', (0.60, 0.38, 0.18), 0.5); sweep('pl', [tip + V((-0.02, 0.0, 0.12)), top], 0.021, wdp, 12)
    yl = flat('ypaint', (0.74, 0.012, 0.014), 0.2); sweep('rol', [tip + V((-0.17, 0.05, 0)), tip + V((0.17, -0.05, 0))], 0.085, yl, 24); sweep('hd', [tip + V((-0.02, 0, 0.13)), tip + V((-0.21, 0.06, 0.12)), tip + V((-0.19, 0.055, 0))], 0.012, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    o = lathe('bkt', [(0, 0.01), (0.15, 0.0), (0.19, 0.34), (0.205, 0.345), (0.205, 0.37), (0.18, 0.37), (0.175, 0.30), (0, 0.30)], flat('bk', (0.72, 0.74, 0.76), 0.3, metal=0.8)); o.location = (BKX, BKY, 0); o = lathe('bp', [(0.178, 0), (0.0, 0.003)], yl); o.location = (BKX, BKY, 0.315); sweep('bh', [(BKX + 0.2 * math.cos(q), BKY - 0.10 * math.sin(q), 0.36 - 0.17 * math.sin(q)) for q in [i * math.pi / 14 for i in range(15)]], 0.008, flat('met', (0.6, 0.6, 0.62), 0.25, metal=1), 8)
    for q, l in ((3.9, 0.20), (4.6, 0.28), (5.2, 0.15)): x, y = BKX + 0.198 * math.cos(q), BKY + 0.198 * math.sin(q); sweep('dp', [(x, y, 0.36), (x * 1.002, y - 0.004, 0.36 - l)], 0.017, yl, 10)
    k = 'wr_rich'; hh = 1.80; rx, ry = -2.04, 1.10; D = hh / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -9; Pr['hip_dy'] = 0.04; Pr['arms'] = {-1: [(-0.32, 0.34, 0.26), (-0.02, 0.50, 0.44)], 1: reach(k, Pr, 30, 1, 0.74, 2.02, 0.10, 0.10)}; Pr['legs'] = {s: [(s * 0.08, 0.47, 0.06), (s * 0.06, 0.95, 0)] for s in S1}; add(k, hh, rx, ry, 0.035, 30, Pr, 'laughing')
    hx, hz = rx + 0.74 * D, 2.02 * D + 0.035; cn = BS.tex_mat('cone', 'noise', (0.55, 0.28, 0.09), (0.72, 0.42, 0.16), scale=30, bump=0.5); d = V((0.42, 0, 0.90)).normalized(); sweep('cn', [V((hx, ry - 0.07, hz)) - d * 0.17, V((hx, ry - 0.07, hz)) + d * 0.17], lambda t: 0.008 + 0.082 * t, cn, 20)
    pk = flat('ice', (0.95, 0.42, 0.52), 0.45); mt = flat('ice2', (0.45, 0.82, 0.66), 0.45); bx, by, bz = -1.92, 2.05, 1.84; ball((bx, by, bz), 0.15, pk); ball((bx + 0.17, by, bz - 0.10), 0.135, mt); [ball((bx + R.uniform(-.25, .25), by, bz + R.uniform(.12, .42)), R.uniform(.014, .032), pk if _ % 2 else mt, seg=8) for _ in range(12)]
    # ---- the clue: a tiny old turtle waits at the kerb with the lettuce basket
    tx, ty, tz = -1.90, -0.36, 0.0; sk = flat('tsk', (0.36, 0.50, 0.20), 0.6); sh = BS.tex_mat('shell', 'noise', (0.16, 0.13, 0.05), (0.42, 0.29, 0.10), scale=16, bump=0.5); ball((tx, ty, tz + 0.10), 0.20, sh, (1.15, 1.0, 0.75)); sweep('tr', [(tx + 0.235 * math.cos(q), ty + 0.205 * math.sin(q), tz + 0.085) for q in [i * 2 * math.pi / 40 for i in range(41)]], 0.022, sk, 10, cap=False)
    for sx in S1: ball((tx + sx * 0.15, ty - 0.13, tz + 0.045), 0.055, sk, (1.2, 0.8, 0.9), 16)
    sweep('tn', [(tx + 0.18, ty, tz + 0.09), (tx + 0.27, ty - 0.01, tz + 0.15), (tx + 0.32, ty - 0.02, tz + 0.22)], 0.042, sk, 14); ball((tx + 0.345, ty - 0.02, tz + 0.25), 0.070, sk, (1.15, 0.9, 0.95)); ball((tx + 0.375, ty - 0.082, tz + 0.27), 0.020, flat('blk', (0.01, 0.01, 0.012), 0.2), seg=12)
    bpy.context.view_layer.update(); [dup_now(*q) for q in LATE]
    shoot(sc, V((0.0, -6.9, 4.7)), V((0.0, 0, 2.55)), 27.5, -0.6, 7.2, 8.0)


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); hook(sc)

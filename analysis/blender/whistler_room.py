#!/usr/bin/env python3
"""King of Monsters (long video, 16:9), look picture: dawn, the Whistler is folded under the bedroom ceiling and wakes his boss for the school bus.
python whistler_room.py OUT.png [--scale 50] [--samples 24] [--box x0,y0,x1,y1]        (first: scripts/fetch_textures.py ...)
All shapes are built here (no downloaded models). Textures: Poly Haven (CC0). The Whistler is our own friendly version of the folk legend El Silbon."""
from zebra_farm import *
from mathutils import noise
q = random.Random(11); D2 = math.radians
RS.S['wr_boy'] = dict(B_, main=(250, 200, 64), sec=(255, 246, 224), accent=(255, 246, 224), top='stripes', shape='tube', build=.86, tall=1.0, legs_k=.86, shoe_col=(255, 246, 224), hair='spiky', hair_col=(52, 38, 44), brow_col=(52, 38, 44), blush=True)
E['doze'] = dict(E['closed'], mouth='smile')
CAM = V((-.15, -6.3, 1.45)); TGT = V((.02, .8, 1.40)); X0, X1, Y1, HC = -3.05, 3.15, 2.35, 2.95
BX, BY, BZ = .72, .35, .56                                                          # middle of the bed, mattress top


def cr(pts, n=14):
    """Smooth curve through all points."""
    p = [V(a) for a in pts]; p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; r = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n): t = k / n; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [p[-2]]
def weave(name, c1, c2, sc=90, bump=.35, blot=3., rough=.9):
    """Woven cloth: fine crossed threads, soft worn blotches."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = rough; tc = N.new('ShaderNodeTexCoord'); wv = []
    for d in 'XZ': w = N.new('ShaderNodeTexWave'); w.bands_direction = d; w.inputs['Scale'].default_value = sc; w.inputs['Distortion'].default_value = 1.2; L.new(tc.outputs['Object'], w.inputs['Vector']); wv.append(w)
    a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(wv[0].outputs['Fac'], a.inputs[0]); L.new(wv[1].outputs['Fac'], a.inputs[1]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .010; L.new(a.outputs[0], b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = blot; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1); L.new(n.outputs['Fac'], r.inputs[0]); L.new(r.outputs[0], bs.inputs['Base Color']); return m
def grp(fn, M4):
    """Build with fn at the origin, then move everything by M4."""
    b = set(bpy.data.objects); fn(); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in b]: o.matrix_world = M4 @ o.matrix_world
def tube(pts, r0, r1, m, fold=.0, n=14, ends=.0):
    """Cloth sleeve or trouser leg: smooth path, soft creases."""
    sd = q.uniform(0, 99); return sweep('cl', cr(pts, n), lambda t: (r0 + (r1 - r0) * t) * (1 + fold * noise.noise(V((t * 13, sd, 0))) + fold * .6 * math.sin(t * 60 + sd)) + ends * max(0, t - .93) * 6, m, 28, 5, .05)


def scene(sc):
    BS.sky(sc, [(.45, (.98, .72, .48)), (.55, (.95, .78, .66)), (.8, (.42, .58, .80))], .55)
    wall = P('wl', 'beige_wall_001', 1.6, (.42, .86, .88), .5); wood = P('wd', 'wood_planks', .8, (.88, .58, .36), .8); dwd = P('dw', 'wood_planks', .6, (.50, .27, .16), .8); wht = P('wp', 'wood_planks', .9, (1.25, 1.15, 1.0), .3)
    flr = P('fl', 'wood_planks', 1.3, (.78, .48, .30), .8); cel = P('ce', 'beige_wall_001', 1.8, (.92, .80, .64), .4)
    # ---- room: back wall with a window right, left wall with a window that lets the low sun in
    box((0, -1.6, -.05), (9, 8.4, .1), flr); box((0, -1.6, HC + .05), (9, 8.4, .1), cel)
    wx, wz, ww, wh = 2.35, 1.62, .98, 1.16
    for c, s in (((( X0 - 1 + wx - ww / 2) / 2, HC / 2), (wx - ww / 2 - X0 + 1, HC)), (((wx + ww / 2 + X1 + 1) / 2, HC / 2), (X1 + 1 - wx - ww / 2, HC)), ((wx, (wz - wh / 2) / 2), (ww, wz - wh / 2)), ((wx, (wz + wh / 2 + HC) / 2), (ww, HC - wz - wh / 2))): box((c[0], Y1 + .06, c[1]), (s[0], .12, s[1]), wall)
    lw = (-1.35, .15, .95, 2.25)                                                        # y0 y1 z0 z1 of the left window
    for y0, y1, z0, z1 in ((-5.8, lw[0], 0, HC), (lw[1], Y1 + .1, 0, HC), (lw[0], lw[1], 0, lw[2]), (lw[0], lw[1], lw[3], HC)): box((X0 - .06, (y0 + y1) / 2, (z0 + z1) / 2), (.12, y1 - y0, z1 - z0), wall)
    box((X1 + .06, -1.6, HC / 2), (.12, 8.4, HC), wall)
    for z, h, d in ((.09, .18, .035), (HC - .05, .10, .05)): box((0, Y1 - d / 2, z), (X1 - X0, d, h), wht); box((X0 + d / 2, -1.6, z), (d, 8, h), wht); box((X1 - d / 2, -1.6, z), (d, 8, h), wht)
    for x in (-2.0, 0, 2.0): box((x, -1.6, HC - .07), (.17, 8, .14), dwd)
    def win(M4, w, h):
        def f():
            for x in (-w / 2, w / 2): box((x, 0, 0), (.08, .12, h + .08), wht)
            for z in (-h / 2, h / 2): box((0, 0, z), (w + .164, .128, .084), wht)
            box((0, .02, 0), (.045, .05, h), wht); box((0, .02, .08), (w, .056, .045), wht); box((0, -.07, -h / 2 - .05), (w + .30, .22, .045), wht)
        grp(f, M4)
    win(Matrix.Translation((wx, Y1, wz)), ww, wh); win(Matrix.Translation((X0, (lw[0] + lw[1]) / 2, (lw[2] + lw[3]) / 2)) @ Matrix.Rotation(D2(90), 4, 'Z'), lw[1] - lw[0], lw[3] - lw[2])
    # outside: garden, dark forest edge, first sun
    box((3, 30, -1.2), (90, 54, .1), BS.tex_mat('gd', 'noise', (.10, .20, .05), (.20, .30, .08), scale=1.5)); K['mats'](); tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(5.0, 11.5, -1.2, 10, 1.0), (7.6, 14, -1.2, 90, 1.25), (4.3, 17, -1.2, 200, 1.1), (10, 20, -1.2, 40, 1.5), (6.6, 22, -1.2, 140, 1.4)])
    box((14, 40, .8), (90, .5, 5.2), BS.tex_mat('far', 'noise', (.10, .20, .12), (.20, .32, .18), scale=1.2))
    # curtain (warm red accent repeats his scarf)
    cu = weave('cu', (.58, .10, .07), (.70, .16, .09), 70)
    for sx, w in ((-1, .24), (1, .22)):
        xs = np.linspace(0, 1, 60); zs = np.linspace(0, 1, 18); x0 = wx + sx * (ww / 2 + .05); vs = [(x0 + sx * (u - .35) * w * (1 - .35 * math.sin(math.pi * min(1, v * 1.25))), Y1 - .13 - .035 * math.sin(u * 26) * (.6 + .4 * v), wz + wh / 2 + .17 - v * (wh + .42)) for v in zs for u in xs]
        mesh('cur', vs, [(i * 60 + j, i * 60 + j + 1, i * 60 + 61 + j, i * 60 + 60 + j) for i in range(17) for j in range(59)], cu, True)
    sweep('rod', [(wx - .85, Y1 - .13, wz + wh / 2 + .18), (min(wx + .74, X1 - .05), Y1 - .13, wz + wh / 2 + .18)], .018, dwd, 12); ball((wx - .86, Y1 - .13, wz + wh / 2 + .18), .038, dwd, seg=16)
    # ---- bed, long side to us, head on the right
    L_, W_ = 2.10, 1.05; xa, xb = BX - L_ / 2, BX + L_ / 2; ya, yb = BY - W_ / 2, BY + W_ / 2
    for x, h in ((xa - .03, .78), (xb + .03, 1.12)):
        for y in (ya, yb): sweep('bp', [(x, y, 0), (x, y, h)], .045, dwd, 16); ball((x, y, h + .03), .065, dwd, seg=20)
        for k, z in enumerate((h - .10, h - .30)): box((x, BY, z), (.05, W_, .12), dwd)
    box((BX, ya, .33), (L_, .05, .16), dwd); box((BX, yb, .33), (L_, .05, .16), dwd); box((BX, BY, .28), (L_, W_, .04), dwd)
    sheet = weave('sh', (.86, .80, .68), (.94, .89, .78), 60, .2)
    def slab(name, x0, x1, y0, y1, z0, z1, m, r=.07, amp=.012, n=60):
        """Soft block: rounded box with small dents."""
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=n // 2); bpy.ops.object.mode_set(mode='OBJECT'); s = V((x1 - x0, y1 - y0, z1 - z0)) / 2; c = V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        for v in o.data.vertices: p = V([v.co[i] * 2 * s[i] for i in range(3)]); k = V([max(-s[i] + r, min(s[i] - r, p[i])) for i in range(3)]); d = p - k; p = k + (d.normalized() * r if d.length > 1e-6 else d); v.co = p + c + V((0, 0, amp * noise.noise((p + c) * 5)))
        o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
    slab('mat', xa + .02, xb - .02, ya + .03, yb - .03, .32, BZ, sheet, .07)
    # pillow
    pil = weave('pi', (.90, .84, .72), (.97, .92, .82), 60, .2); bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24); o = bpy.context.object
    for v in o.data.vertices: p = v.co.copy(); s = lambda a: math.copysign(abs(a) ** .55, a); v.co = V((s(p.x) * .30, s(p.y) * .42, p.z * .13 * (1 - .25 * (p.x ** 2) * (p.y ** 2)) + .012 * noise.noise(p * 3)))
    o.data.materials.append(pil); bpy.ops.object.shade_smooth(); o.location = (xb - .34, BY + .20, BZ + .13); o.rotation_euler.y = D2(-20)
    # quilt kicked to the foot end: squares in warm colours, hangs over the side
    qc = [weave('q%d' % i, c, tuple(v * 1.18 for v in c), 80, .3) for i, c in enumerate(((.62, .15, .09), (.86, .52, .13), (.80, .70, .50), (.09, .26, .32)))]; nx, ny = 36, 96; x0, x1 = xa + .06, xa + .50; v = []
    for j in range(ny + 1):
        s = j / ny * 1.62; over = max(0, s - (W_ - .10)); y = yb - .06 - min(s, W_ - .10) - .16 * math.sin(min(1.57, over * 9)); z = BZ + .055 - max(0, over - .03)
        for i in range(nx + 1): u = i / nx; w_ = noise.noise(V((u * 3.2, s * 2.6, 3))); v.append((x0 + (x1 - x0) * u + .03 * math.sin(s * 5) + .04 * w_ * (1 if over == 0 else .6), y - (.03 * w_ + .018 * math.sin(u * 17)) * (over > 0), z + (.05 * abs(w_) + .03 * math.sin(u * 9 + s * 3) ** 2) * (over == 0) + .015))
    qo = mesh('quilt', v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], qc[0], True); [qo.data.materials.append(m) for m in qc[1:]]
    for k, p in enumerate(qo.data.polygons): i, j = k % nx, k // nx; p.material_index = ((i // 9) * 3 + (j // 13) * 5 + (i // 9) * (j // 13)) % 4
    so = qo.modifiers.new('s', 'SOLIDIFY'); so.thickness = .035; so.offset = 1
    # eyes and a sock under the bed (Nibs)
    ew, ek = flat('ew', (.95, .93, .86), .3, emit=.25), flat('ek', (.01, .01, .012), .25); nb = weave('nb', (.10, .17, .13), (.16, .25, .18), 50); NX, NY = .62, ya + .18; ball((NX, NY + .12, .13), .13, nb, (1.05, 1, .95))
    for s in (-1, 1): ball((NX + s * .052, NY + .008, .16), .044, ew, seg=24); ball((NX + s * .052 + .012, NY - .030, .168), .018, ek, seg=16); sweep('er', cr([(NX + s * .08, NY + .10, .22), (NX + s * .12, NY + .10, .25), (NX + s * .10, NY + .10, .285)]), lambda t: .034 * (1 - t) + .006, nb, 12)
    sk = [flat('sk0', (.70, .12, .10), .8), flat('sk1', (.90, .84, .70), .8)]; sp = cr([(NX + .02, NY - .10, .045), (NX + .13, NY - .13, .045), (NX + .24, NY - .10, .045), (NX + .30, NY - .02, .045)], 10)
    for i in range(0, len(sp) - 3, 3): sweep('sok', sp[i:i + 4], .040, sk[i // 3 % 2], 18)
    # round rug, school shoes, ball
    for i, c in enumerate(((.62, .15, .09), (.86, .56, .16), (.80, .68, .48), (.08, .26, .32), (.80, .68, .48), (.86, .52, .13))): o = lathe('rug', [(1.18 - i * .2, .0), (1.17 - i * .2, .014 + .002 * i), (max(0, .96 - i * .2), .016 + .002 * i)], weave('rg%d' % i, c, tuple(a * 1.2 for a in c), 45, .8), 72); o.location = (-.55, -1.15, .002)
    # wall: drawing of the monsters (picture clue), one shelf on the left
    pa = flat('pap', (.93, .87, .72), .9); ink = flat('ink', (.10, .08, .10), .9); PX, PZ = -2.10, 1.42
    for dx, dz, w, h, a, nr in ((0, 0, .40, .52, 4, 0), (.44, -.10, .32, .38, -5, 1)):
        def f():
            box((0, 0, 0), (w, .008, h), pa); red = flat('cr1', (.75, .14, .08), .9); yl = flat('cr2', (.88, .58, .10), .9); bl = flat('cr3', (.10, .32, .42), .9); ln = lambda pts, m, r=.007: sweep('cr', [(a, -.008, b) for a, b in pts], r, m, 6)
            if nr == 0: ln([(-.08, -.22), (-.07, .02), (-.03, .10)], ink); ln([(.05, -.22), (.03, .02), (-.03, .10)], ink); ln([(-.03, .10), (-.02, .13)], ink); ln([(-.13, .165), (.10, .175)], yl, .011); ln([(-.06, .18), (-.05, .22), (.02, .225), (.04, .18)], yl, .011); ln([(-.02 + .04 * math.cos(t), .14 + .03 * math.sin(t)) for t in np.linspace(0, 6.3, 16)], ink, .005); ln([(-.03, .08), (.11, .0), (.14, -.12)], ink); ln([(.14 + .025 * math.cos(t), -.145 + .025 * math.sin(t)) for t in np.linspace(0, 6.3, 14)], red); ln([(.14, -.17), (.14, -.22)], red, .011)
            else: ln([(.09 * math.cos(t), .02 + .08 * math.sin(t)) for t in np.linspace(0, 6.3, 20)], bl, .009); [ln([(s * .035 + .012 * math.cos(t), .04 + .012 * math.sin(t)) for t in np.linspace(0, 6.3, 10)], ink, .005) for s in (-1, 1)]; ln([(-.07, .07), (-.09, .14), (-.03, .095)], bl, .008); ln([(.07, .07), (.09, .14), (.03, .095)], bl, .008); ln([(-.04, -.01), (0, -.03), (.04, -.01)], red, .006)
            ball((0, -.008, h / 2 - .03), .013, red, seg=12)
        grp(f, Matrix.Translation((PX + dx, Y1 - .012, PZ + dz)) @ Matrix.Rotation(D2(a), 4, 'Y'))
    whistler(); boy()
    # ---- light: low sun through the left window, blue room shade, soft warm help from the front
    sd = V((1, .66, -.20)); bpy.ops.object.light_add(type='SUN', rotation=sd.to_track_quat('-Z', 'Y').to_euler()); s = bpy.context.object.data; s.energy = 14; s.color = (1, .66, .34); s.angle = D2(.8)
    def area(loc, to, e, size, col): a = bpy.data.lights.new('a', 'AREA'); a.energy = e; a.size = size; a.color = col; o = bpy.data.objects.new('a', a); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-.6, -4.6, 2.5), (.4, .6, 1.1), 165, 2.6, (1, .84, .68)); area((2.6, -3.0, 2.3), (.6, .6, 1.4), 75, 1.8, (.62, .74, 1)); area((-2.6, -1.0, 1.7), (.2, .8, 1.7), 60, 1.0, (1, .70, .42))
    bpy.context.view_layer.update(); shoot()


HP = V((.93, .02, 1.775)); HT_, HS = -13, 1.28                                                   # the Whistler's face: place, tilt
def whistler():
    skin = BS.tex_mat('wsk', 'noise', (.40, .47, .46), (.52, .58, .54), scale=7, bump=.15); shirt = weave('ws', (.74, .66, .50), (.86, .79, .64), 75, .5, 2.5); trou = weave('wt', (.13, .10, .15), (.21, .16, .21), 75, .6, 3); red = weave('wr', (.66, .08, .05), (.80, .14, .08), 80, .4); straw = BS.tex_mat('stw', 'noise', (.70, .43, .13), (.90, .64, .26), scale=26, bump=.5); burl = weave('bu', (.40, .26, .13), (.55, .38, .20), 42, 1.0, 3); eye, pup = flat('we', (.97, .95, .90), .18), flat('wp_', (.008, .008, .01), .12); dark = flat('wd_', (.05, .03, .035), .6); rope = flat('rop', (.62, .45, .24), .9); lthr = flat('lth', (.20, .10, .06), .5)
    # legs: feet flat on the floor, knees high, hips under the ceiling
    hip = V((-1.72, .98, 1.98))
    for fx, fy, kx, ky, kz, dx in ((-2.42, .55, -2.50, .62, 1.18, -.07), (-1.18, .98, -1.02, .90, 1.10, .07)):
        a = V((fx, fy, .10)); tube([hip + V((dx, 0, 0)), V((kx, ky, kz)) * .5 + (hip + V((dx, 0, 0))) * .5 + V((dx * .9, -.03, 0)), (kx, ky, kz), (fx + .03, fy + .02, .62), a + V((0, .02, .24))], .112, .070, trou, .13)
        tube([a + V((0, .02, .30)), a + V((0, .01, .08))], .040, .046, skin); d = V((.42 if fx < -2 else .30, -.90, 0)).normalized()
        sweep('sho', cr([a - d * .13 + V((0, 0, -.03)), a + V((0, 0, -.025)), a + d * .16 + V((0, 0, -.035)), a + d * .33 + V((0, 0, -.045))]), lambda t: .072 * math.sqrt(max(.02, 1 - (2 * t - 1) ** 6)) * (1 - .12 * t), lthr, 24); tube([a + V((0, 0, .02)), a + V((0, .01, .10))], .066, .062, lthr)
        k = V((kx, ky, kz)); o = ball(k + V((.01, -.105, .02)), .085, weave('pt%d' % (fx < -2), (.80, .50, .14) if fx < -2 else (.10, .30, .34), (.9, .6, .2) if fx < -2 else (.14, .38, .42), 70), (1, .34, 1.1), 24)
    ball(hip + V((0, .01, -.02)), .128, trou, (1.15, 1, .9), 28)
    # long back that bends along the ceiling, then the neck comes down behind the hat
    bk = cr([hip + V((-.01, .02, .03)), (-1.62, 1.02, 2.28), (-1.22, 1.06, 2.52), (-.55, 1.08, 2.60), (.12, 1.02, 2.58), (.55, .86, 2.46)]); sweep('body', bk, lambda t: (.128 + .062 * math.sin(math.pi * min(1, t * 1.02)) ** .8) * (1 + .035 * math.sin(t * 55 + 2 * math.sin(t * 9)) + .09 * noise.noise(V((t * 9, 2, 1)))), shirt, 40, 6, .025)
    sweep('blt', [bk[2], bk[4]], .150, lthr, 40); tube([(.50, .88, 2.47), (.80, .66, 2.36), (.94, .42, 2.16), HP + V((-.02, .12, .22))], .078, .066, skin)
    sweep('scf', cr([(.60, .82, 2.45), (.74, .72, 2.40), (.84, .63, 2.33)]), lambda t: .115 + .02 * math.sin(t * 20), red, 28); sweep('sc2', cr([(.70, .56, 2.36), (.66, .50, 2.22), (.71, .50, 2.06)]), lambda t: .028 + .035 * t, red, 14)
    for (x, z), c in zip(((-1.16, 2.40), (-.30, 2.50)), ((.10, .30, .34), (.62, .16, .10))): ball((x, .885, z), .085, weave('bp%d' % (x < -1), c, tuple(a * 1.2 for a in c), 70), (1.1, .25, .85), 24)
    # sack on his back, hangs down behind; toys look out
    SX, SY, SZ = -.62, 1.42, 1.98; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); o = bpy.context.object; o.data.materials.append(burl)
    for v in o.data.vertices: p = v.co.copy(); n_ = 1 + .10 * noise.noise(p * 1.7) + .05 * noise.ridged_multi_fractal(p * 1.6, 1, 2, 4, 1, 2) * .5; tp = max(0, p.z); v.co = V((SX + p.x * .47 * n_ * (1 - .45 * tp), SY + p.y * .34 * n_ * (1 - .3 * tp), SZ + p.z * (.42 if p.z > 0 else .50) * n_))
    bpy.ops.object.shade_smooth(); ball((SX - .24, SY - .29, SZ - .10), .12, qp('pch', (.10, .30, .34)), (1, .22, 1), 24)
    fur = BS.tex_mat('ted', 'noise', (.42, .22, .09), (.60, .34, .15), scale=60, bump=1.); tx, ty, tz = SX + .36, SY - .22, SZ + .33; ball((tx, ty, tz), .115, fur); [ball((tx + s * .085, ty, tz + .085), .042, fur, seg=20) for s in (-1, 1)]; ball((tx, ty - .095, tz - .03), .045, flat('mz', (.80, .62, .40), .8), (1, .8, .8), 20); ball((tx, ty - .135, tz - .015), .014, pup, seg=12); [ball((tx + s * .042, ty - .104, tz + .025), .013, pup, seg=12) for s in (-1, 1)]
    ball((SX + .17, SY - .27, SZ + .335), .085, flat('bal', (.86, .56, .12), .3)); [sweep('rp', [(SX - .10 + dx, 1.075 + .222 * math.cos(a), 2.57 + .222 * math.sin(a)) for a in np.linspace(0, 6.283, 40)], .015, rope, 10) for dx in (0, .035)]; tube([(SX - .08, SY - .12, SZ + .36), (SX - .09, SY - .15, 2.40), (SX - .09, 1.26, 2.52)], .017, .017, rope)
    # head
    H4 = Matrix.Translation(HP) @ Matrix.Rotation(D2(HT_), 4, 'Y') @ Matrix.Rotation(D2(9), 4, 'X') @ Matrix.Scale(HS, 4)
    def face():
        pr = [(0, -.36), (.055, -.355), (.092, -.325), (.108, -.27), (.120, -.18), (.142, -.06), (.158, .06), (.160, .16), (.15, .24), (.12, .30), (0, .33)]; z = np.array([p[1] for p in pr]); r = np.array([p[0] for p in pr]); t = np.linspace(0, 1, len(pr)); tt = np.linspace(0, 1, 60); from numpy import interp
        k = np.convolve(np.pad(interp(tt, t, r), 3, 'edge'), np.ones(7) / 7, 'valid'); k[0] = k[-1] = 0; zz = interp(tt, t, z); o = lathe('hd', list(zip(k, zz)), skin, 48); o.scale = (1.06, .98, 1)
        for s in (-1, 1):
            ball((s * .074, -.128, .075), .060, eye, (1, .62, 1.12), 32); ball((s * .074 + .010, -.160, .044), .026, pup, (1, .5, 1.1), 24); ball((s * .074 + .018, -.172, .056), .007, eye, seg=10)
            sweep('ld', [(s * .074 + .066 * math.cos(a), -.128 - .036 * math.sin(a) ** 2 - .006, .075 + .060 * math.sin(a) + .004) for a in np.linspace(.18, 2.96, 16)], .012, skin, 10)
            sweep('bw', cr([(s * .025, -.150, .165), (s * .075, -.152, .186), (s * .135, -.122, .160)]), lambda t: .017 * math.sin(math.pi * (.12 + .8 * t)), dark, 10); ball((s * .165, .0, .03), .05, skin, (.45, .8, 1.25), 20)
            ball((s * .092, -.092, -.075), .036, flat('chk', (.74, .42, .36), .9), (1, .45, .7), 20)
            for i in range(5): x = s * (.150 - .012 * i); sweep('hr', cr([(x, -.01 + .025 * i, .20), (x + s * .035, .0 + .025 * i, .06), (x + s * (.02 + .01 * i), .0 + .025 * i, -.07 - .03 * (i % 3))]), lambda t: .013 * (1 - t) + .002, dark, 8)
        sweep('ns', cr([(0, -.140, .05), (0, -.185, -.02), (-.004, -.235, -.085), (0, -.205, -.115), (0, -.130, -.105)]), lambda t: .016 + .024 * math.sin(math.pi * min(1, t * 1.05)), skin, 18)
        lp = flat('lip', (.46, .24, .22), .5); mz = -.215; sweep('lp', [(.026 * math.cos(a), -.142, mz + .026 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 22)], .013, lp, 12); ball((0, -.133, mz), .024, dark, (1, .5, 1), 18)
        def hat():
            pf = [(.0, .235), (.10, .235), (.165, .215), (.185, .15), (.195, .06), (.205, .02), (.30, .0), (.42, -.008), (.52, .012), (.56, .035)]; lathe('hb', pf, straw, 64); s_, w_ = [], 0; P2 = []
            for i, (a, b) in enumerate(zip(pf, pf[1:])):
                n_ = max(2, int((V(a) - V(b)).length / .02)); P2 += [V((*V(a).lerp(V(b), k / n_), 0)) for k in range(n_)]
            tot = len(P2) - 1
            for k in range(tot * 40): t = k / 40; i = int(t); c = P2[i].lerp(P2[min(tot, i + 1)], t - i); a = 2 * math.pi * t; s_.append((c.x * math.cos(a), c.x * math.sin(a), c.y + .003 * math.sin(a * 23)))
            sweep('spi', s_, .0115, straw, 6); sweep('bnd', [(.206 * math.cos(a), .206 * math.sin(a), .045) for a in np.linspace(0, 2 * math.pi, 50)], .026, red, 10)
            for i in range(26): a = q.uniform(0, 6.28); r_ = .555; sweep('fr', [(r_ * math.cos(a), r_ * math.sin(a), .033), ((r_ + .05) * math.cos(a + .05), (r_ + .05) * math.sin(a + .05), .03 + q.uniform(-.02, .02))], .0035, straw, 5)
        grp(hat, Matrix.Translation((0, .01, .215)) @ Matrix.Rotation(D2(6), 4, 'Y') @ Matrix.Rotation(D2(-10), 4, 'X'))
    grp(face, H4)
    # arms: one long hand holds the school bag, the other one lies softly on the pillow side
    def hand(w, d, sprd, curl, s=1.):
        """w = wrist, d = direction of the fingers, sprd = side direction of the palm."""
        w, d, sprd = V(w), V(d).normalized(), V(sprd).normalized(); nrm = d.cross(sprd); ball(w + d * .055, .055 * s, skin, (1, .8, 1), 24)
        for i, k in enumerate((-1.2, -.4, .4, 1.2)): b = w + d * .085 + sprd * k * .030; l = (.21, .25, .24, .20)[i] * s; sweep('fg', cr([w + d * .04 + sprd * k * .02, b, b + d * l * .5 + sprd * k * .016 + V(curl) * .15, b + d * l * .85 + sprd * k * .02 + V(curl)]), lambda t: .017 - .006 * t, skin, 12)
        sweep('th', cr([w + d * .02 - sprd * .03, w + d * .07 - sprd * .085, w + d * .14 - sprd * .10 + V(curl) * .5]), lambda t: .018 - .006 * t, skin, 12)
    shl = V((.36, .98, 2.50)); wr1 = V((1.90, -.10, 1.33)); tube([shl, (.98, .92, 2.30), (1.72, .74, 2.02), (1.94, .30, 1.66), wr1 + V((.02, .06, .10))], .080, .056, shirt, .12); tube([wr1 + V((.02, .07, .12)), wr1], .034, .030, skin); hand(wr1, (-.42, -.10, -.9), (.9, -.15, -.42), (-.03, -.02, -.02))
    wr2 = V((-.74, -.10, 1.42)); tube([V((.10, 1.0, 2.52)), (-.22, .44, 2.20), (-.66, .10, 1.92), wr2 + V((.0, .02, .14))], .080, .056, shirt, .12); tube([wr2 + V((0, .02, .16)), wr2], .034, .030, skin); hand(wr2, (.05, -.05, -1), (1, 0, .05), (.0, -.05, .02), .8)
    # school bag in his left hand
    bx, by, bz = wr2.x + .01, wr2.y - .06, wr2.z - .445; bg, bg2 = weave('bg', (.06, .30, .34), (.09, .38, .42), 90, .4), weave('bg2', (.86, .54, .12), (.94, .64, .18), 90, .4); so = lambda n, c, s, m, e: rb(n, c, s, m, e)
    rb('bag', (bx, by, bz), (.36, .19, .42), bg, .08); rb('bgp', (bx, by - .10, bz - .08), (.27, .08, .20), bg2, .04); rb('bgf', (bx, by - .03, bz + .13), (.375, .20, .17), bg2, .07); sweep('bgh', cr([(bx - .07, by, bz + .20), (bx - .055, by, bz + .30), (bx + .055, by, bz + .30), (bx + .07, by, bz + .20)]), .015, bg2, 10)
    for s in (-1, 1): sweep('bgs', cr([(bx + s * .13, by + .09, bz + .17), (bx + s * .20, by + .13, bz - .02), (bx + s * .14, by + .09, bz - .19)]), .017, bg2, 8)
    ball((bx, by - .14, bz + .055), .018, flat('bk', (.85, .72, .40), .25, metal=1), seg=14)
def qp(n, c): return weave(n, c, tuple(a * 1.2 for a in c), 70)
def rb(name, c, s, m, r):
    box(c, s, m); o = bpy.context.object if bpy.context.object and tuple(round(a, 3) for a in bpy.context.object.location) == tuple(round(a, 3) for a in c) else [o for o in bpy.data.objects if o.type == 'MESH'][-1]
    b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 6; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o


ROT = float(opt('--rot', -76)); BP = [float(v) for v in opt('--bp', '.12,.755').split(',')]
def boy():
    k = 'wr_boy'; h = 1.50; T.DM[k] = h / 2.69; B5.SPEC[k] = k; Pr = dict(RR.idle(0), breathe=0); Pr['arms'] = {1: [(.30, .16, .10), (.12, .40, .22)], -1: [(-.34, .10, .10), (-.50, -.18, .16)]}; Pr['legs'] = {1: [(.20, .36, .06), (.02, .74, .03)], -1: [(-.10, .42, .10), (.06, .84, .04)]}; add(k, h, BP[0], BY - .30, BP[1], 30, Pr, 'doze')
def shoot():
    RA = []; sc = bpy.context.scene
    for k, h, Q_, ang, Pr, e in ACT: r = B5.R(k, Q_, 0, dict(Pr), e, h=h); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = h * B5.CROP / B5.CHAR_PX; r['P'] = (Q_[0], Q_[1], Q_[2] - .07 * B5.D_OUT / B5.CHAR_PX * h); r['rot'] = ROT; RA.append(r)
    B5._old_place(RA, tuple(CAM)); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 38; cd.clip_end = 900; c.location = CAM; c.rotation_euler = (TGT - CAM).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2(-2.)); cd.dof.use_dof = True; cd.dof.focus_distance = 6.4; cd.dof.aperture_fstop = 5.6
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1920 * k), int(1080 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 80)); y.use_denoising = True; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 2; y.transparent_max_bounces = 24; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', 0)); r.filepath = OUTP
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

#!/usr/bin/env python3
"""King of Monsters (long video, 16:9), look picture: dawn, the Whistler is folded under the bedroom ceiling and wakes his boss for the school bus.
python whistler_room.py OUT.png [--scale 50] [--samples 24] [--box x0,y0,x1,y1]        (first: scripts/fetch_textures.py ...)
All shapes are built here (no downloaded models). Textures: Poly Haven (CC0). The Whistler is our own version of the folk legend El Silbon.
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


def leather(name, c1, c2):
    """Old skin: dark in the wrinkles, light on the edges, fine pores."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; bs = N['Principled BSDF']; bs.inputs['Roughness'].default_value = .52; g = N.new('ShaderNodeNewGeometry'); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .40; r.color_ramp.elements[1].position = .56; r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1); L.new(g.outputs['Pointiness'], r.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], n.inputs['Vector']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .3; r2.color_ramp.elements[1].position = .7; r2.color_ramp.elements[0].color = (.55, .52, .55, 1); r2.color_ramp.elements[1].color = (1.2, 1.12, 1.05, 1); L.new(n.outputs['Fac'], r2.inputs[0]); L.new(r.outputs[0], mx.inputs[6]); L.new(r2.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bs.inputs['Base Color'])
    v = N.new('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = 60; v.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], v.inputs['Vector']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .006; L.new(v.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], bs.inputs['Normal']); return m
def torn(pts, r0, r1, m, fold=.1, a=0., b=.10, n=14):
    """Cloth tube with ragged ends: a = length of the rags at the start, b = at the end."""
    c = cr(pts, n); sd = q.uniform(0, 99); K_ = 40; o = sweep('tr', c, lambda t: (r0 + (r1 - r0) * t) * (1 + fold * noise.noise(V((t * 11, sd, 0))) + fold * .5 * math.sin(t * 50 + sd)), m, K_, 5, .06, cap=False); v = o.data.vertices; N_ = len(v)
    for l, d, i0 in ((a, (c[0] - c[1]).normalized(), 0), (b, (c[-1] - c[-2]).normalized(), N_ - K_)):
        for k in range(K_): v[i0 + k].co += d * l * (q.uniform(.55, 1) if k % 4 < 2 else q.uniform(0, .25))
    w = o.modifiers.new('s', 'SOLIDIFY'); w.thickness = .012; return o


def scene(sc):
    BS.sky(sc, [(.49, (.95, .42, .30)), (.506, (.55, .24, .46)), (.53, (.16, .17, .52)), (.62, (.05, .09, .32))], .9)
    wall = P('wl', 'beige_wall_001', 1.6, (.22, .40, .86), .5); wood = P('wd', 'wood_planks', .8, (.88, .58, .36), .8); dwd = P('dw', 'wood_planks', .6, (.50, .27, .16), .8); wht = P('wp', 'wood_planks', .9, (1.25, 1.15, 1.0), .3)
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
    box((3, 30, -1.2), (90, 54, .1), BS.tex_mat('gd', 'noise', (.04, .03, .07), (.08, .05, .11), scale=1.5))
    bark = flat('brk', (.030, .016, .035), .9)
    def tree(p, d, l, r, k, rr):
        e = p + d * l; sweep('br', cr([p, p + d * l * .5 + V((rr.uniform(-.06, .06), 0, rr.uniform(-.04, .06))) * l, e], 4), lambda t: r * (1 - .38 * t), bark, 7)
        if k: [tree(p + d * l * f, (d + V((a + rr.uniform(-.2, .2), rr.uniform(-.2, .2), rr.uniform(-.05, .35)))).normalized(), l * rr.uniform(.62, .80), r * .60, k - 1, rr) for f, a in ((1, -.55), (1, .50), (.68, rr.choice((-.8, .8))))]
    for x, y, h, r, sd in ((4.15, 8.5, 1.35, .15, 2), (5.6, 12, 1.7, .19, 5), (3.3, 15, 1.2, .13, 8)): tree(V((x, y, -1.2)), V((.04, 0, 1)), h, r, 3, random.Random(sd))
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
    pa = flat('pap', (.93, .87, .72), .9); ink = flat('ink', (.10, .08, .10), .9); PX, PZ = -2.07, 1.46
    for dx, dz, w, h, a, nr in ((0, 0, .40, .52, 4, 0), (.09, -.50, .30, .36, -5, 1)):
        def f():
            box((0, 0, 0), (w, .008, h), pa); red = flat('cr1', (.75, .14, .08), .9); yl = flat('cr2', (.88, .58, .10), .9); bl = flat('cr3', (.10, .32, .42), .9); ln = lambda pts, m, r=.007: sweep('cr', [(a, -.008, b) for a, b in pts], r, m, 6)
            if nr == 0: ln([(-.08, -.22), (-.07, .02), (-.03, .10)], ink); ln([(.05, -.22), (.03, .02), (-.03, .10)], ink); ln([(-.03, .10), (-.02, .13)], ink); ln([(-.13, .165), (.10, .175)], yl, .011); ln([(-.06, .18), (-.05, .22), (.02, .225), (.04, .18)], yl, .011); ln([(-.02 + .04 * math.cos(t), .14 + .03 * math.sin(t)) for t in np.linspace(0, 6.3, 16)], ink, .005); ln([(-.03, .08), (.11, .0), (.14, -.12)], ink); ln([(.14 + .025 * math.cos(t), -.145 + .025 * math.sin(t)) for t in np.linspace(0, 6.3, 14)], red); ln([(.14, -.17), (.14, -.22)], red, .011)
            else: ln([(.09 * math.cos(t), .02 + .08 * math.sin(t)) for t in np.linspace(0, 6.3, 20)], bl, .009); [ln([(s * .035 + .012 * math.cos(t), .04 + .012 * math.sin(t)) for t in np.linspace(0, 6.3, 10)], ink, .005) for s in (-1, 1)]; ln([(-.07, .07), (-.09, .14), (-.03, .095)], bl, .008); ln([(.07, .07), (.09, .14), (.03, .095)], bl, .008); ln([(-.04, -.01), (0, -.03), (.04, -.01)], red, .006)
            ball((0, -.008, h / 2 - .03), .013, red, seg=12)
        grp(f, Matrix.Translation((PX + dx, Y1 - .012, PZ + dz)) @ Matrix.Rotation(D2(a), 4, 'Y'))
    whistler(); boy()
    # ---- light: low sun through the left window, blue room shade, soft warm help from the front
    sd = V((1, .66, -.20)); bpy.ops.object.light_add(type='SUN', rotation=sd.to_track_quat('-Z', 'Y').to_euler()); s = bpy.context.object.data; s.energy = 5.5; s.color = (.50, .68, 1); s.angle = D2(.8)
    def area(loc, to, e, size, col): a = bpy.data.lights.new('a', 'AREA'); a.energy = e; a.size = size; a.color = col; o = bpy.data.objects.new('a', a); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-.6, -4.6, 2.5), (.4, .6, 1.1), 62, 2.6, (.62, .72, 1)); area((-2.6, -1.0, 1.7), (.2, .8, 1.7), 34, 1.0, (.42, .60, 1)); area((-2.75, 1.9, 1.5), (-1.8, .9, 1.5), 7, .5, (.40, .60, 1)); area((-.3, 2.1, 1.0), (-.3, 1.2, 2.5), 4, .5, (.45, .62, 1))
    lx, ly = 2.33, .34; o = lathe('stl', [(0, .60), (.23, .60), (.24, .58), (.23, .555), (0, .555)], dwd, 40); o.location = (lx, ly, 0); [sweep('sl', [(lx + .13 * math.cos(a), ly + .13 * math.sin(a), .57), (lx + .20 * math.cos(a), ly + .20 * math.sin(a), 0)], .022, dwd, 12) for a in (.5, 2.6, 4.7)]
    o = lathe('lb', [(0, 0), (.075, 0), (.080, .015), (.03, .03), (.022, .06), (.055, .11), (.050, .16), (.014, .19), (.012, .26)], flat('lbm', (.09, .30, .34), .25), 36); o.location = (lx, ly, .60); sh_ = bpy.data.materials.new('shd'); sh_.use_nodes = True; b_ = sh_.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (.9, .52, .20, 1); b_.inputs['Emission Color'].default_value = (1, .50, .16, 1); b_.inputs['Emission Strength'].default_value = 1.5; o = lathe('shd', [(.155, .21), (.090, .40)], sh_, 40); o.location = (lx, ly, .60); o.visible_shadow = False
    a = bpy.data.lights.new('lp', 'POINT'); a.energy = 34; a.color = (1, .55, .22); a.shadow_soft_size = .08; o = bpy.data.objects.new('lp', a); bpy.context.collection.objects.link(o); o.location = (lx, ly, .92); area((1.85, -1.5, 1.25), (.90, 0, 1.75), 42, .4, (1, .62, .32))
    mo = bpy.data.materials.new('moon'); mo.use_nodes = True; nt = mo.node_tree; em = nt.nodes.new('ShaderNodeEmission'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .38; r.color_ramp.elements[1].position = .58; r.color_ramp.elements[0].color = (.62, .70, .82, 1); r.color_ramp.elements[1].color = (1, .97, .88, 1); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], em.inputs['Color']); em.inputs['Strength'].default_value = 1.1; nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    dm = 60; mp = CAM + (V((2.50, Y1, 1.86)) - CAM) * (dm / (Y1 - CAM.y)); ball(mp, 1.45, mo, seg=48)
    bpy.context.view_layer.update(); shoot()


HP = V((.86, .02, 1.835)); HT_, HS = -13, 1.36                                                   # the Whistler's face: place, tilt
def whistler():
    skin = leather('wsk', (.10, .050, .036), (.34, .20, .145)); shirt = weave('ws', (.34, .28, .21), (.58, .50, .39), 75, .7, 3); vest = weave('wv', (.050, .045, .06), (.12, .10, .12), 75, .7, 3); trou = weave('wt', (.055, .035, .04), (.12, .08, .08), 75, .7, 3); red = weave('wr', (.34, .035, .03), (.50, .07, .05), 80, .6); straw, straw2 = BS.tex_mat('stw', 'noise', (.13, .080, .042), (.36, .235, .115), scale=22, bump=.5), flat('st2', (.42, .28, .13), .8); felt = BS.tex_mat('flt', 'noise', (.030, .020, .024), (.085, .055, .055), scale=5, bump=.35); thr = flat('thr', (.62, .54, .42), .9); burl = weave('bu', (.24, .16, .09), (.42, .29, .16), 42, 1.0, 3); eye, pup = flat('we', (.92, .90, .82), .18, emit=.12), flat('wp_', (.008, .008, .01), .12); hair, hair2 = flat('ha', (.030, .016, .014), .45), flat('ha2', (.17, .12, .10), .5); skf = leather('skf', (.052, .024, .018), (.36, .205, .145)); dark = flat('wd_', (.05, .03, .035), .6); rope = flat('rop', (.62, .45, .24), .9); lthr = flat('lth', (.05, .03, .025), .5); sock = flat('hol', (.045, .040, .055), .8)
    # legs: feet flat on the floor, knees high, hips under the ceiling
    hip = V((-1.72, .98, 1.98))
    for fx, fy, kx, ky, kz, dx in ((-2.42, .55, -2.50, .62, 1.18, -.07), (-1.44, .98, -1.32, .90, 1.10, .07)):
        a = V((fx, fy, .10)); tube([hip + V((dx, 0, 0)), V((kx, ky, kz)) * .5 + (hip + V((dx, 0, 0))) * .5 + V((dx * .9, -.03, 0)), (kx, ky, kz), (fx + .03, fy + .02, .68), a + V((0, .02, .44))], .100, .074, trou, .16) if 0 else torn([hip + V((dx, 0, 0)), V((kx, ky, kz)) * .5 + (hip + V((dx, 0, 0))) * .5 + V((dx * .9, -.03, 0)), (kx, ky, kz), (fx + .03, fy + .02, .72), a + V((0, .02, .46))], .098, .070, trou, .16, 0, .15)
        tube([a + V((0, .02, .60)), a + V((0, .01, .08))], .030, .034, skin); d = V((.42 if fx < -2 else .30, -.90, 0)).normalized()
        sweep('sho', cr([a - d * .13 + V((0, 0, -.03)), a + V((0, 0, -.025)), a + d * .16 + V((0, 0, -.035)), a + d * .33 + V((0, 0, -.045))]), lambda t: .072 * math.sqrt(max(.02, 1 - (2 * t - 1) ** 6)) * (1 - .12 * t), lthr, 24); tube([a + V((0, 0, .02)), a + V((0, .01, .10))], .066, .062, lthr)
        k = V((kx, ky, kz)); o = ball(k + V((.01, -.105, .02)), .085, trou, (1, .34, 1.1), 24)
    ball(hip + V((0, .01, -.02)), .128, trou, (1.15, 1, .9), 28)
    # long back that bends along the ceiling, then the neck comes down behind the hat
    bk = cr([hip + V((-.01, .02, .03)), (-1.62, 1.02, 2.28), (-1.22, 1.06, 2.52), (-.55, 1.08, 2.60), (.12, 1.02, 2.58), (.55, .86, 2.46)]); rib = lambda t: max(0, min(1, (t - .30) / .08)) * max(0, min(1, (.80 - t) / .06)); sweep('body', cr([V(x) for x in bk[::2]], 8), lambda t: float(np.interp(t, [0, .14, .27, .45, .62, .8, 1], [.115, .078, .066, .118, .140, .130, .105])) * (1 + .07 * rib(t) * (abs(math.sin(t * 78)) ** .6 - .55)), skin, 40)
    torn(bk[26::4], .128, .172, shirt, .16, .24, .0, 6); torn(bk[52::4], .205, .150, vest, .06, .16, .0, 6)
    torn(bk[0:9:4], .132, .108, trou, .04, 0, .03, 4); sweep('blt', cr([V(x) for x in bk[5:9]], 3), .116, rope, 40); tube([(.50, .88, 2.47), (.80, .66, 2.36), (.94, .42, 2.16), HP + V((-.02, .12, .22))], .054, .046, skin)
    sweep('scf', cr([(.60, .82, 2.45), (.74, .72, 2.40), (.84, .63, 2.33)]), lambda t: .092 + .018 * math.sin(t * 20), red, 28); sweep('sc2', cr([(.70, .56, 2.36), (.66, .50, 2.22), (.71, .50, 2.06)]), lambda t: .028 + .035 * t, red, 14)
    # sack on his back, hangs down behind; toys look out
    SX, SY, SZ = -.60, 1.48, 1.90; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); o = bpy.context.object; o.data.materials.append(burl)
    for v in o.data.vertices: p = v.co.copy(); n_ = 1 + .10 * noise.noise(p * 1.7) + .05 * noise.ridged_multi_fractal(p * 1.6, 1, 2, 4, 1, 2) * .5; tp = max(0, p.z); v.co = V((SX + p.x * .62 * n_ * (1 - .45 * tp), SY + p.y * .42 * n_ * (1 - .3 * tp), SZ + p.z * (.52 if p.z > 0 else .62) * n_))
    bpy.ops.object.shade_smooth(); so_ = o; bpy.context.view_layer.update()
    def srf(x, z, off=.012): h_, l_, *_ = so_.ray_cast((x, .2, z), (0, 1, 0)); return V((x, l_.y - off, z)) if h_ else V((x, SY, z))
    def patch(cx, cz, w, h, an, c):
        ca, sa = math.cos(an), math.sin(an); at = lambda u, v, off: srf(cx + u * w * ca - v * h * sa, cz + u * w * sa + v * h * ca, off); n = 12
        mesh('pch', [at(i / n - .5, j / n - .5, .012) for j in range(n + 1) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], qp('pc%.2f' % cx, c), True)
        for k in range(6):
            t = (k + .5) / 6 - .5
            for a_, b_ in (((t, -.62), (t, -.40)), ((t, .40), (t, .62)), ((-.62, t), (-.40, t)), ((.40, t), (.62, t))): sweep('stc', [at(*a_, .020), at(*b_, .022)], .0065, thr, 6)
    patch(SX + .17, SZ - .20, .24, .22, .12, (.20, .13, .16)); patch(SX - .22, SZ + .02, .17, .20, -.15, (.30, .20, .12)); ln = [srf(SX - .02 + .04 * math.sin(t * 5), SZ + .26 - .34 * t, .016) for t in np.linspace(0, 1, 14)]; sweep('sm', ln, .006, dark, 6); [sweep('stc', [p + V((-.035, -.006, .010)), p + V((.035, -.006, -.010))], .0065, thr, 6) for p in ln[1::2]]
    fur = BS.tex_mat('ted', 'noise', (.42, .22, .09), (.60, .34, .15), scale=60, bump=1.); tx, ty, tz = SX + .50, SY - .26, SZ + .27; ball((tx, ty, tz), .115, fur); [ball((tx + s * .085, ty, tz + .085), .042, fur, seg=20) for s in (-1, 1)]; ball((tx, ty - .095, tz - .03), .045, flat('mz', (.80, .62, .40), .8), (1, .8, .8), 20); ball((tx, ty - .135, tz - .015), .014, pup, seg=12); [ball((tx + s * .042, ty - .104, tz + .025), .013, pup, seg=12) for s in (-1, 1)]
    ball((SX - .25, SY - .24, SZ + .31), .085, flat('bal', (.86, .56, .12), .3)); [sweep('rp', [(SX - .10 + dx, 1.075 +   .176 * math.cos(a), 2.57 +   .176 * math.sin(a)) for a in np.linspace(0, 6.283, 40)], .015, rope, 10) for dx in (0, .035)]; tube([(SX - .08, SY - .12, SZ + .36), (SX - .09, SY - .15, 2.40), (SX - .09, 1.26, 2.52)], .017, .017, rope)
    bone = BS.tex_mat('bon', 'noise', (.50, .42, .30), (.80, .72, .56), scale=14, bump=.4)
    for (x0, z0), (x1, z1) in (((-.42, .20), (-.70, .40)), ((-.50, -.05), (-.80, -.10)), ((.52, -.16), (.80, -.05)), ((.40, -.36), (.62, -.55))):
        a, b = V((SX + x0, SY - .12, SZ + z0)), V((SX + x1, SY - .22, SZ + z1)); d = (b - a).normalized(); n_ = V((-d.z, 0, d.x)); sweep('bon', [a.lerp(b, t) for t in np.linspace(0, 1, 14)], lambda t: .022 + .010 * (2 * t - 1) ** 4, bone, 16); [ball(b + d * .012 + n_ * k * .026, .034, bone, seg=20) for k in (-1, 1)]
    # head
    H4 = Matrix.Translation(HP) @ Matrix.Rotation(D2(HT_), 4, 'Y') @ Matrix.Rotation(D2(5), 4, 'X') @ Matrix.Scale(HS, 4)
    def face():
        """Sculpted head: brow, sunk eyes, cheekbones, hollow cheeks, hooked nose, lips pushed out to whistle, wrinkles."""
        pr = [(0, -.350), (.040, -.346), (.070, -.325), (.084, -.28), (.092, -.20), (.112, -.10), (.142, .0), (.156, .09), (.158, .17), (.146, .25), (.10, .31), (0, .335)]; A, Z = 420, 420; t = np.linspace(0, 1, Z); tt = np.linspace(0, 1, len(pr)); k9 = np.ones(31) / 31; sm = lambda a: np.convolve(np.pad(np.interp(t, tt, a), 15, 'edge'), k9, 'valid'); rr = sm([a[0] for a in pr]); zz = sm([a[1] for a in pr]); rr[0] = rr[-1] = 0
        th = np.linspace(0, 2 * np.pi, A, endpoint=False); X = rr[:, None] * np.sin(th)[None] * 1.02; Y = -rr[:, None] * np.cos(th)[None]; Z_ = np.repeat(zz[:, None], A, 1); W_ = np.clip(np.cos(th)[None] * 1.6, 0, 1) ** .7; ax = np.abs(X); G_ = lambda cx, cz, sx, sz: np.exp(-((ax - cx) / sx) ** 2 - ((Z_ - cz) / sz) ** 2)
        f = .040 * G_(.070, .132 , .050, .020) + .018 * G_(0, .125, .030, .030) - .050 * G_(.070, .068, .042, .030) + .034 * G_(.104, .008, .034, .024) - .034 * G_(.088, -.115, .030, .060)
        f += .046 * G_(0, .035, .017, .055) + .080 * G_(0, -.040, .022, .030) + .030 * G_(.029, -.052, .013, .015) - .030 * G_(.015, -.074, .008, .008) + .034 * G_(0, -.290, .045, .030) - .014 * G_(0, -.243, .050, .010)
        mz = -.170; r_ = np.hypot(X, (Z_ - mz) * .95); a_ = np.arctan2(Z_ - mz, X); f += .058 * np.exp(-(r_ / .058) ** 2) + .030 * np.exp(-((r_ - .029) / .013) ** 2) - .100 * np.exp(-(r_ / .0165) ** 4) + .0055 * np.cos(17 * a_ + 1.5 * np.sin(3 * a_)) * np.exp(-((r_ - .048) / .022) ** 2)
        f += .0050 * np.sin(Z_ * 215 + 5 * np.abs(X) * 14 + 1.2 * np.sin(X * 40)) * G_(0, .205, .120, .045) - .010 * G_(.013, .128, .0045, .024); re = np.hypot(ax - .072, (Z_ - .066) * 1.25); f += .0042 * np.cos(re * 330) * np.exp(-((re - .062) / .020) ** 2) * (ax > .03)
        def seg_(ax0, az0, ax1, az1): dx, dz = ax1 - ax0, az1 - az0; u = np.clip(((ax - ax0) * dx + (Z_ - az0) * dz) / (dx * dx + dz * dz), 0, 1); return np.hypot(ax - ax0 - u * dx, Z_ - az0 - u * dz)
        for g_, d_, w_ in (((.036, -.052, .078, -.150), .015, .007), ((.078, -.150, .066, -.250), .012, .006), ((.098, -.040, .100, -.170), .008, .005), ((.112, -.05, .112, -.150), .006, .005)): f -= d_ * np.exp(-(seg_(*g_) / w_) ** 2)
        f = f * W_; X = X * (1 + .20 * G_(.10, .01, .06, .035) * 1.0); vs = []
        for a in range(Z):
            for b in range(A): p_ = V((X[a, b], Y[a, b], Z_[a, b])); n_ = .0075 * noise.noise(p_ * 26) + .0040 * abs(noise.noise(p_ * V((1, 1, 2.4)).length * 24)); vs.append((p_.x + n_ * .5 * math.sin(th[b]), p_.y - f[a, b] - n_, p_.z))
        hd = mesh('hd', vs, [(a * A + b, a * A + (b + 1) % A, (a + 1) * A + (b + 1) % A, (a + 1) * A + b) for a in range(Z - 1) for b in range(A)], skf, True)
        ball((0, -.105, mz), .020, flat('mth', (.012, .006, .008), .8), (1, .8, 1), 20); iris = flat('iri', (.13, .34, .56), .10, emit=.10); lidm = skf
        for s in (-1, 1):
            c = V((s * .070, -.078, .066)); R_ = .037; ball(c, R_, eye, (1, 1, 1), 32); d = V((.24, -1, -.30)).normalized(); ball(c + d * .0150, .0243, iris, seg=32); ball(c + d * .0335, .0082, pup, seg=16); ball(c + d * .0395 + V((-.008, 0, .010)), .0040, flat('gl', (1, 1, 1), .1, emit=1.5), seg=10)
            for e0, e1, tw in ((14, 88, -.16), (-88, -34, .05)):             # heavy lids
                vv = []; rl = R_ * 1.09
                for a in range(12):
                    e = D2(e0 + (e1 - e0) * a / 11)
                    for b in range(30): o_ = math.pi * (b / 29) + math.pi; e_ = e + tw * s * math.cos(o_) * (1 - a / 11); vv.append(c + V((math.cos(o_) * math.cos(e_), math.sin(o_) * math.cos(e_), math.sin(e_))) * rl)
                ld = mesh('ld', vv, [(a * 30 + b, a * 30 + b + 1, a * 30 + 31 + b, a * 30 + 30 + b) for a in range(11) for b in range(29)], lidm, True); w = ld.modifiers.new('s', 'SOLIDIFY'); w.thickness = .006; w.offset = 1
            sweep('ear', cr([(s * .150, .01, .085), (s * .182, .02, .070), (s * .186, .02, .010), (s * .160, .01, -.055), (s * .150, .0, -.045)]), lambda t: .016 - .004 * t, skf, 14); ball((s * .156, .015, .02), .030, skf, (.4, .7, 1.5), 16)
            for i in range(26): x = s * (.022 + .105 * i / 25); sweep('bw', cr([(x, -.158 + .45 * abs(x) ** 1.6 * 1.6, .128 + .010 * math.sin(i * .12 + 1)), (x + s * .012, -.170 + .45 * abs(x) ** 1.6 * 1.6, .140 - .006 * (i % 3)), (x + s * .024, -.168 + .45 * abs(x) ** 1.6 * 1.6, .134 - .012 * (i % 2))], 5), lambda t: .0026 * (1 - t) + .0006, hair, 5)
            for i in range(170):                                                 # long thin hair, falls out from under the hat
                a = q.uniform(-.15, 1.0) * math.pi / 2; x, y_ = s * .166 * math.cos(a), .166 * math.sin(a) + .005; l = q.uniform(.40, .62) if s < 0 else q.uniform(.34, .50); w = q.uniform(-.02, .02); sweep('hr', cr([(x * .96, y_, .235), (x * 1.10 + w * .4, y_ * 1.05 - .004, .10), (x * 1.16 + w, y_, -.06), (x * 1.08 + 1.6 * w, y_ + w, .235 - l)], 6), lambda t: .0036 * (1 - t) + .0009, hair if i % 4 else hair2, 5)
        for i in range(60): x = q.uniform(-.050, .050); y0 = -.112 + 9 * x * x; sweep('brd', cr([(x, y0, -.318 + 6 * x * x), (x * 1.15, y0 - .010, -.338 + 6 * x * x), (x * 1.1, y0 - .004, -.352 - q.uniform(0, .022))], 4), lambda t: .0017 * (1 - t) + .0005, hair2, 5)
        def hat():
            pf = [(.0, .262), (.06, .268), (.12, .268), (.165, .245), (.190, .19), (.200, .10), (.208, .03), (.235, .006), (.32, -.004), (.44, -.012), (.54, -.004), (.60, .014), (.603, .006), (.54, -.018), (.44, -.028), (.32, -.020), (.21, -.012)]; pf = [(a.x, a.y) for a in cr([(x, z, 0) for x, z in pf], 5)]; o = lathe('hb', pf, felt, 90)
            for v in o.data.vertices:
                r_ = math.hypot(v.co.x, v.co.y); an = math.atan2(v.co.y, v.co.x); k = max(0, (r_ - .22) / .38); v.co.z += k * (.045 * math.cos(2 * an) - .030 + .020 * noise.noise(V((math.cos(an) * 2, math.sin(an) * 2, 5)))); u = 1 - .07 * (k > .9) * max(0, noise.noise(V((an * 5, 1, 1)))); v.co.x *= u; v.co.y *= u; v.co.z -= .045 * math.exp(-((r_) / .10) ** 2) * (v.co.z > .2)
            sweep('bnd', [(.207 * math.cos(a), .207 * math.sin(a), .050) for a in np.linspace(0, 2 * math.pi, 50)], .022, red, 10)
            prf = [V((r_, z_, 0)) for r_, z_ in pf[:len(pf) * 11 // 16]]; P2 = []
            for a, b in zip(prf, prf[1:]): n_ = max(1, int((a - b).length / .013)); P2 += [a.lerp(b, k / n_) for k in range(n_)]
            tot = len(P2) - 1; lp_ = []
            def dz(r_, an): k = max(0, (r_ - .22) / .38); return k * (.045 * math.cos(2 * an) - .030 + .020 * noise.noise(V((math.cos(an) * 2, math.sin(an) * 2, 5)))) - .045 * math.exp(-((r_) / .10) ** 2)
            for k in range(tot * 90): t = k / 90; i = int(t); c = P2[i].lerp(P2[min(tot, i + 1)], t - i); a = 2 * math.pi * t; nb_ = max(8, int(c.x * 170)); lp_.append((c.x * math.cos(a), c.x * math.sin(a), c.y + dz(c.x, a) * (c.x > .2 or c.y > .2) + .003 + .0042 * math.sin(a * nb_ / 2 + math.pi * int(t))))
            sweep('spi', lp_, .0085, straw, 5)
            for i in range(420):
                a = q.uniform(0, 6.283); r_ = q.uniform(.565, .603); z_ = dz(r_, a) + .004; l = q.uniform(.03, .10) * (.55 if -2.3 < a - 6.283 * (a > 3.2) < -.8 else 1); w = q.uniform(-.25, .25); sweep('fr', cr([(r_ * .95 * math.cos(a), r_ * .95 * math.sin(a), z_), ((r_ + .012) * math.cos(a + .02 * w), (r_ + .012) * math.sin(a + .02 * w), z_ - .006), ((r_ + .02) * math.cos(a + .10 * w), (r_ + .02) * math.sin(a + .10 * w), z_ - l)], 4), .0021, straw if i % 3 else straw2, 5)
        grp(hat, Matrix.Translation((0, .01, .215)) @ Matrix.Rotation(D2(6), 4, 'Y') @ Matrix.Rotation(D2(-10), 4, 'X'))
    grp(face, H4)
    # arms: one long hand holds the school bag, the other one lies softly on the pillow side
    def hand(w, d, sprd, curl, s=1.):
        """w = wrist, d = direction of the fingers, sprd = side direction of the palm."""
        w, d, sprd = V(w), V(d).normalized(), V(sprd).normalized(); nrm = d.cross(sprd); ball(w + d * .055, .055 * s, skin, (1, .8, 1), 24)
        for i, k in enumerate((-1.2, -.4, .4, 1.2)): b = w + d * .085 + sprd * k * .030; l = (.21, .25, .24, .20)[i] * s; sweep('fg', cr([w + d * .04 + sprd * k * .02, b, b + d * l * .5 + sprd * k * .016 + V(curl) * .15, b + d * l * .85 + sprd * k * .02 + V(curl)]), lambda t: .017 - .006 * t, skin, 12)
        sweep('th', cr([w + d * .02 - sprd * .03, w + d * .07 - sprd * .085, w + d * .14 - sprd * .10 + V(curl) * .5]), lambda t: .018 - .006 * t, skin, 12)
    def rest(w, c):
        """Open hand that lies on a round bed post: palm on top, fingers hang over the front."""
        sweep('plm', cr([w, (w * .4 + c * .6) + V((0, 0, .055)), c + V((0, -.035, .088))]), lambda t: .030 + .018 * math.sin(math.pi * t * .8), skin, 20)
        for k in (-1.5, -.5, .5, 1.5): sweep('fg', cr([c + V((k * .020, -.020, .086)), c + V((k * .032, -.066, .062)), c + V((k * .038, -.086, -.004)), c + V((k * .040, -.080, -.085 + .012 * abs(k)))]), lambda t: .0170 - .005 * t, skin, 14); ball(c + V((k * .033, -.068, .060)), .0185, skin, seg=16)
        sweep('th', cr([w * .5 + c * .5 + V((-.01, 0, .06)), c + V((-.082, -.010, .040)), c + V((-.086, -.030, -.030))]), lambda t: .018 - .005 * t, skin, 12)
    def grip(w):
        """Closed hand round the bag handle: fingers go over the front, under the bar and up behind it."""
        y0, zb = w.y - .02, w.z - .12; sweep('plm', cr([w + V((0, 0, .01)), (w.x, y0 + .012, w.z - .04), (w.x, y0 + .004, zb + .045)]), lambda t: .032 + .012 * t, skin, 20)
        for i, k in enumerate((-1.5, -.5, .5, 1.5)): x = w.x + k * .027; sweep('fg', cr([(w.x + k * .018, y0, w.z - .055), (x, y0 - .040, zb + .040), (x, y0 - .046, zb - .008), (x, y0 - .016, zb - .040), (x, y0 + .032, zb - .018)]), lambda t: .0175 - .004 * t, skin, 14); ball((x, y0 - .042, zb + .038), .0195, skin, seg=16)
        sweep('th', cr([(w.x + .030, y0, w.z - .045), (w.x + .078, y0 - .020, zb + .040), (w.x + .066, y0 - .052, zb + .004), (w.x + .034, y0 - .064, zb - .006)]), lambda t: .018 - .005 * t, skin, 12)
    shl = V((.36, .98, 2.50)); wr1 = V((1.87, -.09, 1.31)); el = V((1.76, .66, 1.96)); torn([shl, (.98, .92, 2.36), (1.42, .82, 2.20)], .078, .066, shirt, .14, 0, .16); tube([(1.2, .88, 2.29), el], .036, .032, skin); ball(el, .054, skin); tube([el, (1.90, .28, 1.62), wr1], .034, .026, skin); ball(wr1, .038, skin, seg=20); rest(wr1, V((1.80, -.175, 1.15)))
    wr2 = V((-.66, -.10, 1.40)); el = V((-.58, .14, 2.02)); torn([V((.10, 1.0, 2.52)), (-.08, .62, 2.36), (-.30, .36, 2.20)], .078, .064, shirt, .14, 0, .15); tube([(-.14, .52, 2.30), el], .036, .032, skin); ball(el, .054, skin); tube([el, (-.70, -.02, 1.72), wr2], .034, .026, skin); ball(wr2, .038, skin, seg=20); grip(wr2)
    # school bag in his left hand
    bx, by, bz = wr2.x, wr2.y - .02, wr2.z - .42; bg, bg2 = weave('bg', (.06, .30, .34), (.09, .38, .42), 90, .4), weave('bg2', (.86, .54, .12), (.94, .64, .18), 90, .4); so = lambda n, c, s, m, e: rb(n, c, s, m, e)
    rb('bag', (bx, by, bz), (.36, .19, .42), bg, .08); rb('bgp', (bx, by - .10, bz - .08), (.27, .08, .20), bg2, .04); rb('bgf', (bx, by - .03, bz + .13), (.375, .20, .17), bg2, .07); sweep('bgh', cr([(bx - .092, by, bz + .19), (bx - .088, by, bz + .27), (bx - .06, by, bz + .30), (bx + .06, by, bz + .30), (bx + .088, by, bz + .27), (bx + .092, by, bz + .19)]), .015, bg2, 10)
    for s in (-1, 1): sweep('bgs', cr([(bx + s * .13, by + .09, bz + .17), (bx + s * .20, by + .13, bz - .02), (bx + s * .14, by + .09, bz - .19)]), .017, bg2, 8)
    ball((bx, by - .14, bz + .055), .018, flat('bk', (.85, .72, .40), .25, metal=1), seg=14)
def qp(n, c): return weave(n, c, tuple(a * 1.2 for a in c), 70)
def rb(name, c, s, m, r):
    box(c, s, m); o = bpy.context.object if bpy.context.object and tuple(round(a, 3) for a in bpy.context.object.location) == tuple(round(a, 3) for a in c) else [o for o in bpy.data.objects if o.type == 'MESH'][-1]
    b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 6; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o


ROT = float(opt('--rot', -76)); BP = [float(v) for v in opt('--bp', '.14,.735').split(',')]
def boy():
    k = 'wr_boy'; h = 1.50; T.DM[k] = h / 2.69; B5.SPEC[k] = k; Pr = dict(RR.idle(0), breathe=0); Pr['arms'] = {1: [(.30, .22, .10), (.16, .50, .22)], -1: [(-.34, .26, .10), (-.22, .58, .20)]}; Pr['legs'] = {1: [(.20, .36, .06), (.02, .74, .03)], -1: [(-.10, .42, .10), (.06, .84, .04)]}; add(k, h, BP[0], BY - .30, BP[1], 30, Pr, 'doze')
def shoot():
    RA = []; sc = bpy.context.scene
    for k, h, Q_, ang, Pr, e in ACT: r = B5.R(k, Q_, 0, dict(Pr), e, h=h); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = h * B5.CROP / B5.CHAR_PX; r['P'] = (Q_[0], Q_[1], Q_[2] - .07 * B5.D_OUT / B5.CHAR_PX * h); r['rot'] = ROT; RA.append(r)
    B5._old_place(RA, tuple(CAM)); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 38; cd.clip_end = 900; c.location = CAM; c.rotation_euler = (TGT - CAM).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2(-2.)); cd.dof.use_dof = True; cd.dof.focus_distance = 6.4; cd.dof.aperture_fstop = 5.6
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1920 * k), int(1080 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 80)); y.use_denoising = True; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 2; y.transparent_max_bounces = 24; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', .3)); r.filepath = OUTP
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

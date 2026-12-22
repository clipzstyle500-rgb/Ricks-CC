"""Five real-3D test frames built the way the hit Shorts build theirs (our own sets and characters, no words or signs):
  1 road   - drone view down a long straight road through striped fields, low sun, clouds
  2 rails  - low close shot on a railway beside the sea, two characters shaking hands
  3 night  - moonlit railway, tree silhouettes on a hill, character on a handcar
  4 desert - dusty frontier street, wooden fronts, red mesas, tiny figure far away
  5 room   - dark room, one hanging bulb, ring rug, stool, character in the light pool
    python scenes5.py SCENE OUT.png [--res 540x960] [--samples 16]
Axes: x right, y forward (away from camera), z up.
"""
import bpy, bmesh, math, os, sys, time, random
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ship3d import flat, ramp_mat, nodes_mat, person, rope, sag, postgrade

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(7)


# ---------- shared helpers ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    chars = bpy.data.collections.new('chars'); sc.collection.children.link(chars); return sc, chars


def tex_mat(name, kind, c1, c2, scale=5.0, rough=0.8, bump=0.0, mapscale=(1, 1, 1), lo=0.3, hi=0.7, extra=None):
    """Procedural texture material: noise / voronoi / wave between two colours."""
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = mapscale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    if kind == 'voronoi':
        t = nt.nodes.new('ShaderNodeTexVoronoi'); t.feature = 'F1'; out = t.outputs['Distance']
    elif kind == 'wave':
        t = nt.nodes.new('ShaderNodeTexWave'); t.wave_type = 'BANDS'; t.bands_direction = 'X'; t.inputs['Distortion'].default_value = 1.5; out = t.outputs['Fac']
    else:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Detail'].default_value = 6; out = t.outputs['Fac']
    t.inputs['Scale'].default_value = scale; nt.links.new(mp.outputs[0], t.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = lo, (*c1, 1); e[1].position, e[1].color = hi, (*c2, 1)
    for pos, col in (extra or []): x = e.new(pos); x.color = (*col, 1)
    nt.links.new(out, r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; nt.links.new(out, b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    return m


def box(c, size, m, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = size; o.rotation_euler.z = rot
    o.data.materials.append(m); return o


def plane(c, sx, sy, m, rot=(0, 0, 0), apply=False):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = (sx, sy, 1); o.data.materials.append(m)
    if apply: bpy.ops.object.transform_apply(scale=True)
    return o


def ball(c, r, m, sub=2, sq=(1, 1, 1), smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=c); o = bpy.context.object; o.scale = sq; o.data.materials.append(m)
    if smooth: bpy.ops.object.shade_smooth()
    return o


def cyl(c, r, h, m, rot=(0, 0, 0), v=12, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=c, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=c, rotation=rot)
    o = bpy.context.object; o.data.materials.append(m); return o


def tree(x, y, z, s, leaf, leaf2, trunk, n=6):
    cyl((x, y, z + 1.4 * s), 0.18 * s, 2.8 * s, trunk, v=8)
    for k in range(n):
        ball((x + R.uniform(-1.1, 1.1) * s, y + R.uniform(-1.1, 1.1) * s, z + (3.4 + R.uniform(-0.5, 1.0)) * s), R.uniform(1.0, 1.5) * s, leaf if k % 2 else leaf2, sub=2)


def leaf_mat(name='leafreal'):
    """Leaves: colour varies clump to clump, bumpy, light passes through (translucent) like real foliage."""
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = 0.7
    oi = nt.nodes.new('ShaderNodeObjectInfo'); tc = nt.nodes.new('ShaderNodeTexCoord')
    vr = nt.nodes.new('ShaderNodeTexVoronoi'); vr.inputs['Scale'].default_value = 14; nt.links.new(tc.outputs['Object'], vr.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.02, 0.07, 0.015, 1); e[1].position, e[1].color = 1.0, (0.22, 0.4, 0.08, 1); x = e.new(0.55); x.color = (0.07, 0.2, 0.035, 1)
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.45
    nt.links.new(oi.outputs['Random'], ad.inputs[0]); nt.links.new(vr.outputs['Distance'], ad.inputs[2])
    nt.links.new(ad.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.9; nt.links.new(vr.outputs['Distance'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    try:
        P.inputs['Subsurface Weight'].default_value = 0.25; P.inputs['Subsurface Radius'].default_value = (0.3, 0.6, 0.1)
    except Exception: pass
    return m


def real_tree(x, y, z, s, leafm, barkm, seed=1, chars=None):
    """Branching trunk (tapered curves) + ~120 small noisy leaf clumps clustered at branch ends: reads as a real 3D tree."""
    rr = random.Random(seed); ends = []
    def branch(p, d, L, r, depth):
        q = p + d * L; rope([tuple(p), tuple(p.lerp(q, 0.5) + Vector((rr.uniform(-.1, .1), rr.uniform(-.1, .1), 0)) * L), tuple(q)], r, barkm, 'br')
        if depth == 0: ends.append(q); return
        for k in range(rr.choice((2, 3))):
            nd = (d + Vector((rr.uniform(-.9, .9), rr.uniform(-.9, .9), rr.uniform(-.1, .5)))).normalized()
            branch(q, nd, L * rr.uniform(0.6, 0.78), r * 0.62, depth - 1)
    branch(Vector((x, y, z)), Vector((0, 0, 1)), 2.2 * s, 0.22 * s, 3)
    tex = bpy.data.textures.new('clump%d' % seed, 'CLOUDS'); tex.noise_scale = 0.35
    base = None
    for q in ends:
        for k in range(rr.randint(16, 22)):
            c = q + Vector((rr.gauss(0, .55), rr.gauss(0, .55), rr.gauss(.2, .4))) * s
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr.uniform(0.24, 0.4) * s, location=c); o = bpy.context.object
            if base is None:
                dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tex; dm.strength = 0.35 * s; o.data.materials.append(leafm); base = o
                bpy.ops.object.shade_smooth()
            else:
                o.data = base.data; dm = o.modifiers.new('d', 'DISPLACE'); dm.texture = tex; dm.strength = 0.35 * s
            o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6))
            if chars is not None: noink(o, chars)


def pine(x, y, z, s, m, trunk):
    cyl((x, y, z + 0.5 * s), 0.12 * s, 1.0 * s, trunk, v=6)
    for k in range(3): cyl((x, y, z + (1.4 + 0.9 * k) * s), (1.2 - 0.3 * k) * s, 1.5 * s, m, v=8, r2=0.0)


def sky(sc, stops, strength=1.0):
    """Vertical gradient sky. stops: [(height 0..1 where 0.5 = horizon, colour)]."""
    wd = bpy.data.worlds.new('sky'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[1][0], (*stops[1][1], 1)
    for p, c in stops[2:]: x = e.new(p); x.color = (*c, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.0; mr.inputs['From Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def sun(rot_x, rot_z, energy, col=(1, 0.93, 0.82), angle=3):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(rot_x), 0, math.radians(rot_z))); s = bpy.context.object.data
    s.energy = energy; s.color = col; s.angle = math.radians(angle); return s


def cloud(c, size, col=(1, 1, 1), strength=1.6, seed=0):
    """Soft puffy cloud: a billboard plane with a noise-shaped alpha, glowing slightly."""
    m, nt, P = nodes_mat('cloud%d' % seed); out = nt.nodes['Material Output']
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 4.0, 2.0); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], gr.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.6; nz.noise_dimensions = '4D'; nz.inputs['W'].default_value = seed
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; nt.links.new(gr.outputs['Fac'], ml.inputs[0]); nt.links.new(nz.outputs['Fac'], ml.inputs[1])
    rr = nt.nodes.new('ShaderNodeValToRGB'); e = rr.color_ramp.elements; e[0].position = 0.12; e[1].position = 0.22
    nt.links.new(ml.outputs[0], rr.inputs['Fac'])
    sh = nt.nodes.new('ShaderNodeValToRGB'); se = sh.color_ramp.elements; se[0].position, se[0].color = 0.2, (*[c * 0.72 for c in col], 1); se[1].position, se[1].color = 0.6, (*col, 1)
    nt.links.new(nz.outputs['Fac'], sh.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; nt.links.new(sh.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(rr.outputs['Color'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    o = plane(c, size, size * 0.55, m, rot=(math.pi / 2, 0, 0)); o.visible_shadow = False; noink(o, bpy.data.collections['chars']); return o


def camera(sc, loc, tgt, lens, roll=0.0, focus=None, fstop=5.6):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; d = Vector(tgt) - Vector(loc)
    c.rotation_euler = (d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))).to_euler(); c.data.lens = lens; sc.camera = c
    c.data.clip_end = 3000
    if focus is not None: c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.data.dof.aperture_fstop = fstop
    return c


def ink(sc, chars, thick=2.0):
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = thick
    fs = sc.view_layers[0].freestyle_settings; ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lines')
    ls.select_by_collection = True; ls.collection = chars; ls.collection_negation = 'EXCLUSIVE'
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; fs.crease_angle = math.radians(130)
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
    ls.linestyle.color = (0.05, 0.04, 0.05); ls.linestyle.thickness = thick


def noink(o, chars):
    for c in list(o.users_collection): c.objects.unlink(o)
    chars.objects.link(o)


def fig(name, P, h, cam, chars, glow=1.0):
    o = person(os.path.join(HERE, name), P, h, cam, chars)
    em = [n for n in o.data.materials[0].node_tree.nodes if n.type == 'EMISSION'][0]; em.inputs['Strength'].default_value = glow; return o


def track(chars, y0, y1, M, x=0.0, z=0.0, gauge=1.435, sleepers=True):
    L = y1 - y0
    for sx in (-1, 1):
        box((x + sx * gauge / 2, (y0 + y1) / 2, z + 0.26), (0.07, L, 0.12), M['rail'])
        box((x + sx * gauge / 2, (y0 + y1) / 2, z + 0.19), (0.14, L, 0.03), M['rail'])
    if sleepers:
        y = y0
        while y < y1:
            box((x, y, z + 0.1), (2.6, 0.24, 0.16), M['sleeper'], rot=R.uniform(-0.02, 0.02)); y += 0.62


# ---------- 1: road through fields, drone view ----------
def s_road():
    sc, chars = reset(); cam = (-1.5, -16, 17)
    M = dict(asphalt=tex_mat('asph', 'noise', (0.16, 0.17, 0.19), (0.3, 0.31, 0.33), scale=40, rough=0.9),
             line=flat('line', (0.95, 0.95, 0.92), 0.6), yellow=flat('yel', (0.95, 0.75, 0.1), 0.6),
             f1=tex_mat('f1', 'wave', (0.46, 0.38, 0.18), (0.62, 0.52, 0.28), scale=0.9, mapscale=(1, 0.002, 1), bump=0.3),
             f2=tex_mat('f2', 'wave', (0.26, 0.3, 0.11), (0.38, 0.4, 0.18), scale=0.9, mapscale=(1, 0.002, 1), bump=0.3),
             f3=tex_mat('f3', 'wave', (0.6, 0.48, 0.22), (0.76, 0.62, 0.32), scale=0.9, mapscale=(1, 0.002, 1), bump=0.3),
             verge=tex_mat('verge', 'noise', (0.06, 0.2, 0.03), (0.26, 0.46, 0.1), scale=3, bump=0.5, lo=0.35, hi=0.65),
             leaf=tex_mat('leaf', 'noise', (0.1, 0.3, 0.06), (0.25, 0.5, 0.1), scale=3), leaf2=tex_mat('leaf2', 'noise', (0.15, 0.38, 0.08), (0.32, 0.58, 0.14), scale=3),
             trunk=flat('trunk', (0.25, 0.15, 0.07)), post=flat('post', (0.45, 0.35, 0.25)))
    L = 1400
    plane((0, L / 2 - 40, 0.02), 7.2, L, M['asphalt'], apply=True)
    for sx in (-1, 1): plane((sx * 3.3, L / 2 - 40, 0.03), 0.15, L, M['line'])
    for sx in (-0.12, 0.12): plane((sx, L / 2 - 40, 0.03), 0.12, L, M['yellow'])
    for sx in (-1, 1):
        noink(plane((sx * 6.0, L / 2 - 40, 0.0), 5.4, L, M['verge'], apply=True), chars)
        for k, y in enumerate(range(-40, 1400, 160)):
            for j, xw in enumerate((40, 140, 340)):
                f = plane((sx * (8.7 + xw / 2 + (sum((40, 140, 340)[:j]))), y + 80, -0.01), xw, 159, M[('f1', 'f2', 'f3')[(k + j + (sx > 0)) % 3]]); bpy.context.view_layer.objects.active = f; f.select_set(True)
                bpy.ops.object.transform_apply(scale=True); f.select_set(False); noink(f, chars)
        for y in range(-40, 900, 6): cyl((sx * 8.6, y, 0.5), 0.05, 1.0, M['post'], v=5)
        rope([(sx * 8.6, -40, 0.85), (sx * 8.6, 900, 0.85)], 0.015, M['post'])
    LM = leaf_mat(); BK = tex_mat('bark', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
    real_tree(-5.2, 24, 0, 1.9, LM, BK, seed=3, chars=chars); real_tree(-7.4, 28, 0, 1.5, LM, BK, seed=8, chars=chars)
    for (x, y, s) in ((-60, 260, 2), (70, 420, 2), (-140, 600, 2.4), (200, 700, 2.4)): tree(x, y, 0, s, M['leaf'], M['leaf2'], M['trunk'])
    sky(sc, [(0.5, (0.85, 0.88, 0.85)), (0.56, (0.62, 0.78, 0.95)), (0.8, (0.3, 0.55, 0.92))], 1.0)
    sun(68, -105, 3.8, angle=2)
    for i, (x, y, z, s) in enumerate(((-260, 900, 330, 420), (260, 1000, 300, 380), (-40, 1100, 560, 360))):
        for k in range(4): cloud((x + R.uniform(-.4, .4) * s, y + k, z + R.uniform(-.15, .2) * s), s * R.uniform(0.55, 0.9), seed=i * 10 + k)
    camera(sc, cam, (0.5, 120, 0), 24, roll=0)
    ink(sc, chars, 1.4); return sc


# ---------- 2: railway beside the sea, low close ----------
def s_rails():
    sc, chars = reset(); cam = (-1.4, -5.0, 2.5)
    M = dict(rail=flat('rail', (0.35, 0.3, 0.27), 0.45, metal=0.6), sleeper=tex_mat('sl', 'wave', (0.32, 0.2, 0.12), (0.45, 0.3, 0.18), scale=8),
             gravel=tex_mat('grav', 'voronoi', (0.12, 0.08, 0.07), (0.42, 0.33, 0.3), scale=9, bump=0.6, extra=[(0.5, (0.28, 0.18, 0.15))]),
             bank=tex_mat('bank', 'noise', (0.78, 0.36, 0.14), (0.92, 0.5, 0.22), scale=4, bump=0.2),
             sea=tex_mat('sea', 'wave', (0.16, 0.12, 0.42), (0.38, 0.3, 0.7), scale=0.6, rough=0.55, mapscale=(0.2, 1, 1), bump=0.3))
    track(chars, -8, 120, M)
    plane((0, 50, 0.0), 6, 140, M['gravel'])
    plane((-3.6, 50, -0.05), 1.4, 140, M['bank'])
    o = plane((-304.2, 50, -0.25), 600, 1200, M['sea']); noink(o, chars)
    for k in range(18): box((R.uniform(-4.2, -3.0), R.uniform(-4, 30), 0.05), (0.25, 0.35, 0.15), M['bank'], rot=R.uniform(0, 3))
    sky(sc, [(0.5, (0.92, 0.88, 0.86)), (0.56, (0.7, 0.78, 0.92)), (0.85, (0.32, 0.5, 0.85))], 1.1)
    sun(48, 210, 3.6)
    for i, (x, y, z, s) in enumerate(((-80, 300, 140, 120), (40, 400, 180, 140))): cloud((x, y, z), s, seed=i + 5, strength=1.3)
    fig('rio_traveller.png', (-0.75, -2.1, 0.2), 1.6, cam, chars); fig('explorer.png', (0.15, -1.75, 0.2), 1.65, cam, chars)
    camera(sc, cam, (-2.4, 6, 1.9), 20, roll=4, focus=(0, -2.0, 1), fstop=11)
    ink(sc, chars, 2.0); return sc


# ---------- 3: moonlit railway ----------
def s_night():
    sc, chars = reset(); cam = (0.2, -6.5, 2.0)
    M = dict(rail=flat('rail', (0.3, 0.32, 0.4), 0.4, metal=0.6), sleeper=flat('sl', (0.12, 0.12, 0.18)),
             ground=tex_mat('gr', 'noise', (0.05, 0.08, 0.16), (0.14, 0.2, 0.32), scale=6),
             hill=tex_mat('hill', 'noise', (0.08, 0.13, 0.26), (0.16, 0.24, 0.4), scale=0.4),
             grass=tex_mat('grass', 'wave', (0.05, 0.08, 0.14), (0.2, 0.26, 0.38), scale=60, mapscale=(1, 1, 1)),
             leaf=flat('leaf', (0.04, 0.07, 0.15)), trunk=flat('trunk', (0.05, 0.05, 0.08)),
             plank=tex_mat('plank', 'wave', (0.22, 0.2, 0.26), (0.34, 0.3, 0.36), scale=6), red=flat('red', (0.7, 0.15, 0.1)),
             moon=flat('moon', (1, 0.98, 0.9), emit=6.0), wood=flat('wood', (0.6, 0.45, 0.28)))
    plane((0, 60, 0), 300, 300, M['ground'])
    track(chars, -10, 200, M)
    box((0, -3.6, 0.42), (1.9, 2.2, 0.12), M['plank'])                          # handcar deck
    for sx in (-1, 1):
        for sy in (-1, 1): cyl((sx * 0.72, -3.6 + sy * 0.75, 0.32), 0.26, 0.08, M['rail'], rot=(0, math.pi / 2, 0), v=16)
    box((0.55, -3.2, 0.62), (0.5, 0.35, 0.28), M['red'])
    cyl((-0.55, -3.4, 1.4), 0.03, 1.9, M['wood'], v=6)
    for x0 in (-1, 1):                                                            # tall grass between rails and road
        for k in range(40):
            o = box((x0 * R.uniform(1.6, 6), R.uniform(-2, 30), 0.3), (0.04, 0.04, R.uniform(0.4, 0.9)), M['grass'])
    ball((0, 70, -18), 40, M['hill'], sub=4, sq=(3, 1, 0.75)); ball((-90, 90, -14), 40, M['hill'], sub=4, sq=(1.8, 1, 0.8)); ball((80, 80, -14), 40, M['hill'], sub=4, sq=(1.6, 1, 0.75))
    for k in range(9): tree(R.uniform(-30, 30), R.uniform(38, 46), 6.5, R.uniform(1.0, 1.5), M['leaf'], M['leaf'], M['trunk'], n=5)
    for k in range(6): pine(R.uniform(-30, 30), R.uniform(34, 40), 5.0, R.uniform(1.4, 2.2), M['leaf'], M['trunk'])
    for y in (20, 55): cyl((6, y, 4), 0.1, 8, M['trunk'], v=6)
    ball((14, 160, 85), 7, M['moon'], sub=3)
    sky(sc, [(0.5, (0.12, 0.18, 0.36)), (0.56, (0.08, 0.13, 0.32)), (0.85, (0.02, 0.04, 0.14))], 0.8)
    sun(70, 200, 0.9, col=(0.6, 0.72, 1.0), angle=1)
    bpy.ops.object.light_add(type='POINT', location=(0.6, -3.2, 1.5)); l = bpy.context.object.data; l.energy = 30; l.color = (1, 0.7, 0.4)   # lantern glow
    fig('rio_farmer.png', (0.0, -3.5, 0.48), 1.65, cam, chars, glow=0.85)
    camera(sc, cam, (0, 6, 2.2), 22, roll=0, focus=(0, -3.5, 1), fstop=5)
    ink(sc, chars, 1.8); return sc


# ---------- 4: frontier street ----------
def s_desert():
    sc, chars = reset(); cam = (0.6, -12, 1.9)
    M = dict(sand=tex_mat('sand', 'noise', (0.7, 0.45, 0.24), (0.85, 0.6, 0.36), scale=0.8, bump=0.05),
             rut=flat('rut', (0.5, 0.36, 0.22)), wood1=tex_mat('w1', 'wave', (0.5, 0.18, 0.1), (0.62, 0.25, 0.14), scale=12, mapscale=(1, 1, 1)),
             wood2=tex_mat('w2', 'wave', (0.45, 0.32, 0.22), (0.58, 0.42, 0.28), scale=12), wood3=tex_mat('w3', 'wave', (0.55, 0.48, 0.42), (0.7, 0.62, 0.55), scale=12),
             dark=flat('dark', (0.08, 0.06, 0.06)), mesa=tex_mat('mesa', 'noise', (0.85, 0.42, 0.3), (0.95, 0.55, 0.4), scale=0.3),
             pole=flat('pole', (0.3, 0.22, 0.16)), cactus=flat('cac', (0.25, 0.55, 0.3)))
    plane((0, 200, 0), 600, 600, M['sand'])
    for sx in (-0.9, 0.9):
        for k in range(6): plane((sx + 0.25 * math.sin(k), 6 + k * 14, 0.01), 0.22, 14.2, M['rut'], rot=(0, 0, 0.03 * math.sin(k * 1.3)))
    y = -4
    for k in range(7):                                                            # wooden false-front shops on the left
        w = R.uniform(5, 7); h = R.uniform(5, 8); m = M[('wood1', 'wood2', 'wood3')[k % 3]]
        box((-7.5, y + w / 2, h / 2), (3, w - 0.2, h), m)
        box((-5.9, y + w / 2, 2.9), (0.6, w - 0.2, 0.12), M['pole'])               # porch roof
        for py in (y + 0.3, y + w - 0.5): cyl((-4.9, py, 1.45), 0.08, 2.9, M['pole'], v=6)
        for wy in (y + 1.2, y + w - 1.7): box((-5.98, wy, 4.2), (0.05, 0.9, 1.2), M['dark'])
        box((-5.98, y + w / 2, 1.2), (0.05, 1.1, 2.2), M['dark'])
        y += w
    for k, (x, yy, sx, sz) in enumerate(((-30, 220, 40, 26), (10, 260, 50, 30), (60, 230, 30, 22), (110, 280, 60, 34))):
        box((x, yy, sz / 2), (sx, 30, sz), M['mesa']); cyl((x, yy, sz + 2), sx * 0.45, 4, M['mesa'], v=7, r2=sx * 0.3)
    for k in range(4): cyl((R.uniform(-15, 25), R.uniform(80, 140), 1.5), 0.35, 3, M['cactus'], v=8)
    pts = []
    for yp in (8, 40, 72): cyl((5.5, yp, 4), 0.12, 8, M['pole'], v=6); box((5.5, yp, 7.6), (1.6, 0.12, 0.12), M['pole'])
    for xo in (-0.7, 0.7): rope(sag((5.5 + xo, 8, 7.7), (5.5 + xo, 40, 7.7), dz=0.8) + sag((5.5 + xo, 40, 7.7), (5.5 + xo, 72, 7.7), dz=0.8)[1:], 0.02, M['dark'])
    sky(sc, [(0.5, (0.98, 0.85, 0.7)), (0.53, (0.55, 0.75, 0.98)), (0.8, (0.18, 0.45, 0.92))], 1.0)
    sun(40, 150, 3.4, col=(1, 0.88, 0.72))
    cloud((-30, 400, 120), 130, seed=11, strength=1.6); cloud((60, 420, 150), 90, seed=12, strength=1.6)
    fig('rio_wanderer.png', (0.2, 14, 0), 1.7, cam, chars)
    camera(sc, cam, (0, 30, 2.6), 26, roll=0, focus=(0, 14, 1), fstop=2.2)
    ink(sc, chars, 1.6); return sc


# ---------- 5: dark room, one bulb ----------
def s_room():
    sc, chars = reset(); cam = (0.3, -3.0, 1.25)
    M = dict(floor=tex_mat('fl', 'wave', (0.12, 0.08, 0.05), (0.2, 0.13, 0.08), scale=5, mapscale=(1, 1, 1)),
             wall=tex_mat('wall', 'noise', (0.07, 0.08, 0.07), (0.13, 0.14, 0.12), scale=3),
             wood=tex_mat('wd', 'wave', (0.4, 0.22, 0.1), (0.6, 0.36, 0.18), scale=10), metal=flat('met', (0.6, 0.6, 0.62), 0.25, metal=0.9),
             bulb=flat('bulb', (1, 0.9, 0.6), emit=25.0), cord=flat('cord', (0.03, 0.03, 0.03)), plate=flat('plate', (0.5, 0.5, 0.52), 0.3))
    plane((0, 0, 0), 20, 20, M['floor'])
    plane((0, 4, 3), 20, 6, M['wall'], rot=(math.pi / 2, 0, 0)); plane((-4, 0, 3), 20, 6, M['wall'], rot=(math.pi / 2, 0, math.pi / 2)); plane((4, 0, 3), 20, 6, M['wall'], rot=(math.pi / 2, 0, -math.pi / 2))
    # ring rug: concentric bands
    m, nt, P = nodes_mat('rug'); tc = nt.nodes.new('ShaderNodeTexCoord'); g = nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], g.inputs['Vector']); mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(g.outputs['Fac'], mul.inputs[0]); nt.links.new(mul.outputs[0], fr.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.05, 0.03, 0.02, 1); e[1].position, e[1].color = 0.5, (0.3, 0.2, 0.11, 1)
    nt.links.new(fr.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.95
    cyl((0, 0.3, 0.01), 3.2, 0.02, m, v=64)
    # stool and side tables
    box((0, 0.6, 0.62), (0.75, 0.75, 0.08), M['wood'])
    for sx in (-1, 1):
        for sy in (-1, 1): box((sx * 0.3, 0.6 + sy * 0.3, 0.3), (0.06, 0.06, 0.6), M['wood'])
    for sx in (-1, 1):
        cyl((sx * 1.9, 0.9, 0.85), 0.35, 0.06, M['wood'], v=24); cyl((sx * 1.9, 0.9, 0.42), 0.05, 0.84, M['wood'], v=8)
        cyl((sx * 0.9, -0.6, 0.04), 0.32, 0.03, M['plate'], v=32)
    ball((-1.9, 0.9, 1.05), 0.17, M['metal'], sub=3); ball((1.9, 0.9, 0.98), 0.1, M['metal'], sub=3)
    # bulb on a cord + a soft spot cone for the light pool
    rope([(0, 0.3, 6), (0, 0.3, 3.35)], 0.01, M['cord']); ball((0, 0.3, 3.2), 0.13, M['bulb'], sub=3)
    bpy.ops.object.light_add(type='SPOT', location=(0, 0.3, 3.1), rotation=(0, 0, 0)); l = bpy.context.object.data
    l.energy = 500; l.spot_size = math.radians(70); l.spot_blend = 0.6; l.color = (1, 0.82, 0.55); l.shadow_soft_size = 0.15
    bpy.ops.object.light_add(type='POINT', location=(0, 0.3, 3.15)); l = bpy.context.object.data; l.energy = 30; l.color = (1, 0.8, 0.5)
    sky(sc, [(0, (0, 0, 0)), (1, (0, 0, 0))], 0)
    fig('rio_office.png', (0, 0.55, 0.66), 1.7, cam, chars, glow=0.9)
    camera(sc, cam, (0, 1, 1.45), 26, roll=0, focus=(0, 0.6, 1.2), fstop=2.8)
    ink(sc, chars, 1.8); return sc


EXPO = dict(road=-0.7, rails=-0.8, night=0.0, desert=-0.9, room=0.4); NAME = ''
SCENES = dict(road=s_road, rails=s_rails, night=s_night, desert=s_desert, room=s_room)


def render(sc, out, res, samples):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = EXPO.get(sys.argv[1], -0.6)
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; name, out = a[0], a[1]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 16
    NAME = name; sc = SCENES[name](); dt = render(sc, out, res, smp); postgrade(out); print('render', name, round(dt, 1), 's')

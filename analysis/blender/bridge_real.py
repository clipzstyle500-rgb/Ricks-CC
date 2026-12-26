"""Bridge Short in the hits' semi-real 3D look: real stone towers, iron chains, plank deck, river, grassy banks,
physical sky + sun + haze, real shadows; flat cartoon soldiers on top (bright white faces, no outlines on the set).
    python bridge_real.py SHOT OUT.png [--res 540x960] [--samples 24]
Axes: bridge along x (-16..16), river flows along y, z up. Deck top z = 3.2. Banks |x| > 15.6.
"""
import bpy, math, os, sys, time, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ship3d import nodes_mat, flat, person, rope, sag, postgrade
from scenes5 import (tex_mat, box, plane, ball, cyl, real_tree, leaf_mat, tree, physky, sky, stars, cloud, camera,
                     fog_box, bloom, scatter)

HERE = os.path.dirname(os.path.abspath(__file__)); BR = os.path.join(HERE, 'br')
YD, TX, TH, ZW = 3.2, 16.0, 11.5, 2.0
R = random.Random(5)
DECK = []


def brick_mat(name, c1, c2, mortar=(0.55, 0.52, 0.47), scale=1.6):
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = 0.9
    tc = nt.nodes.new('ShaderNodeTexCoord'); b = nt.nodes.new('ShaderNodeTexBrick')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])          # blocks wrap round the walls: u = x + y, v = z
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sp.outputs['X'], ad.inputs[0]); nt.links.new(sp.outputs['Y'], ad.inputs[1])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ad.outputs[0], cb.inputs['X']); nt.links.new(sp.outputs['Z'], cb.inputs['Y'])
    nt.links.new(cb.outputs[0], b.inputs['Vector'])
    b.inputs['Scale'].default_value = scale; b.inputs['Mortar Size'].default_value = 0.025; b.inputs['Brick Width'].default_value = 0.9; b.inputs['Row Height'].default_value = 0.4
    b.inputs['Color1'].default_value = (*c1, 1); b.inputs['Color2'].default_value = (*c2, 1); b.inputs['Mortar'].default_value = (*mortar, 1)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    nt.links.new(b.outputs['Color'], mx.inputs[6]); nt.links.new(nz.outputs['Color'], mx.inputs[7])
    # wear: big dark stains + green moss near the ground (world height)
    gm = nt.nodes.new('ShaderNodeNewGeometry'); sp2 = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(gm.outputs['Position'], sp2.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = YD + 1.6; mr.inputs['From Max'].default_value = YD - 0.2; nt.links.new(sp2.outputs['Z'], mr.inputs['Value'])
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.2; n2.inputs['Detail'].default_value = 6; nt.links.new(gm.outputs['Position'], n2.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeValToRGB'); st.color_ramp.elements[0].position = 0.45; st.color_ramp.elements[1].position = 0.75
    nt.links.new(n2.outputs['Fac'], st.inputs['Fac'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; nt.links.new(st.outputs['Color'], m1.inputs['Factor'])
    m1.inputs[7].default_value = (0.55, 0.52, 0.5, 1); nt.links.new(mx.outputs[2], m1.inputs[6])
    mo = nt.nodes.new('ShaderNodeMath'); mo.operation = 'MULTIPLY'; nt.links.new(mr.outputs[0], mo.inputs[0]); nt.links.new(n2.outputs['Fac'], mo.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; nt.links.new(mo.outputs[0], m2.inputs['Factor']); m2.inputs[7].default_value = (0.12, 0.22, 0.05, 1)
    nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(m2.outputs[2], P.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.08
    nt.links.new(b.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m


def water_mat(c1=(0.02, 0.12, 0.3), c2=(0.06, 0.28, 0.52)):
    m, nt, P = nodes_mat('river'); P.inputs['Roughness'].default_value = 0.06
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 0.25, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 10; nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0.35, (*c1, 1); e[1].position, e[1].color = 0.7, (*c2, 1)
    nt.links.new(nz.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.6; nt.links.new(nz.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    return m


def mats():
    return dict(
        stone=brick_mat('stone', (0.62, 0.56, 0.46), (0.46, 0.41, 0.34), mortar=(0.24, 0.22, 0.2), scale=2.2), cap=brick_mat('cap', (0.52, 0.47, 0.39), (0.42, 0.38, 0.32), mortar=(0.22, 0.2, 0.18), scale=1.0),
        wall=brick_mat('bankwall', (0.48, 0.43, 0.36), (0.4, 0.36, 0.3), scale=1.2),
        plank=tex_mat('plank', 'wave', (0.36, 0.22, 0.11), (0.58, 0.4, 0.22), scale=1.0, bump=0.3, mapscale=(1.6, 0.02, 1), extra=[(0.92, (0.15, 0.08, 0.04))]),
        iron=flat('iron', (0.05, 0.055, 0.065), 0.35, metal=0.8), rust=tex_mat('rust', 'noise', (0.07, 0.06, 0.06), (0.2, 0.11, 0.06), scale=8, rough=0.5),
        grass=tex_mat('grass', 'noise', (0.1, 0.26, 0.05), (0.26, 0.45, 0.1), scale=0.25, bump=0.4, lo=0.3, hi=0.7),
        path=tex_mat('path', 'noise', (0.42, 0.34, 0.24), (0.58, 0.48, 0.34), scale=0.5, bump=0.3),
        water=water_mat(), mud=tex_mat('mud', 'noise', (0.22, 0.17, 0.11), (0.36, 0.29, 0.2), scale=1.5, bump=0.4),
        leaf=tex_mat('leafs', 'noise', (0.05, 0.16, 0.03), (0.18, 0.36, 0.07), scale=3), trunk=flat('trunk', (0.2, 0.13, 0.07)),
        wallw=flat('white', (0.85, 0.82, 0.74), 0.8), roof=tex_mat('roof', 'wave', (0.2, 0.16, 0.14), (0.35, 0.28, 0.24), scale=8),
        hill=tex_mat('hill', 'noise', (0.12, 0.3, 0.08), (0.3, 0.45, 0.14), scale=0.02), foam=flat('foam', (0.95, 0.97, 1.0), 0.5),
        plaster=tex_mat('plaster', 'noise', (0.78, 0.74, 0.64), (0.92, 0.88, 0.78), scale=2, bump=0.15),
        brickw=brick_mat('brickw', (0.5, 0.2, 0.12), (0.4, 0.16, 0.1), mortar=(0.6, 0.56, 0.5), scale=4.0),
        tiles=brick_mat('tiles', (0.42, 0.18, 0.12), (0.32, 0.13, 0.09), mortar=(0.18, 0.08, 0.05), scale=3.0),
        timber=flat('timber', (0.16, 0.09, 0.05), 0.7), door=tex_mat('door', 'wave', (0.25, 0.12, 0.06), (0.38, 0.2, 0.1), scale=6),
        glass=flat('glass', (0.08, 0.12, 0.16), 0.05, metal=0.2), winlit=flat('winlit', (1.0, 0.72, 0.35), 0.3, emit=3.0),
        smoke=flat('smoke', (0.75, 0.75, 0.78), 1.0),
        cobble=brick_mat('cobble', (0.45, 0.42, 0.38), (0.36, 0.33, 0.3), mortar=(0.2, 0.18, 0.16), scale=5.0),
        crop1=tex_mat('crop1', 'wave', (0.45, 0.36, 0.15), (0.66, 0.55, 0.26), scale=0.9, mapscale=(1, 0.002, 1), bump=0.4),
        crop2=tex_mat('crop2', 'wave', (0.18, 0.3, 0.08), (0.32, 0.45, 0.14), scale=0.9, mapscale=(1, 0.002, 1), bump=0.4),
        crop3=tex_mat('crop3', 'wave', (0.36, 0.26, 0.14), (0.5, 0.38, 0.22), scale=0.9, mapscale=(1, 0.002, 1), bump=0.4))


def catenary(n=48, z_low=4.7):
    return [(-TX + 2 * TX * i / n, z_low + (TH - 0.4 - z_low) * ((-TX + 2 * TX * i / n) / TX) ** 2) for i in range(n + 1)]


def tower(x, M):
    t = box((x, 0, TH / 2), (2.2, 2 * ZW + 3.0, TH), M['stone']); bpy.ops.object.transform_apply(scale=True)
    cut = box((x, 0, YD + 2.3), (3.0, 2 * ZW + 0.3, 4.6), M['stone']); cc = cyl((x, 0, YD + 4.6), ZW + 0.15, 3.0, M['stone'], rot=(0, math.pi / 2, 0), v=40)
    for c_ in (cut, cc):
        bo = t.modifiers.new('arch', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = c_; c_.hide_render = True; c_.hide_viewport = True
    bv = t.modifiers.new('bev', 'BEVEL'); bv.width = 0.04
    box((x, 0, TH + 0.2), (2.7, 2 * ZW + 3.5, 0.4), M['cap']); bpy.ops.object.transform_apply(scale=True)
    box((x, 0, 0.9), (2.8, 2 * ZW + 3.6, 1.8), M['cap']); bpy.ops.object.transform_apply(scale=True)
    for sy in (-1, 1): ball((x, sy * (ZW + 1.2), TH + 0.75), 0.35, M['cap'], sub=3)


def build(drop=0.0, dusk=False, night=False, cart=False, near=True):
    """The whole set. drop: degrees the far (x>0) half of the deck has fallen (collapse shots)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = mats(); _HOUSES.clear()
    for st in range(3):
        for hc in (3.4, 5.2): house(0, 0, 0, M, 6, 4.5, hc, st, lit=dusk or night).hide_render = True
    ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)          # helper collection (no outlines are drawn here)
    # river, banks, bank walls, paths
    o = plane((0, 0, 0.0), 31.4, 700, M['water'], apply=True)
    for sx in (-1, 1):
        plane((sx * 115.6, 0, YD), 200, 700, M['grass'], apply=True)
        box((sx * 15.75, 0, YD / 2), (0.3, 700, YD), M['wall']); bpy.ops.object.transform_apply(scale=True)
        plane((sx * 15.2, 0, 0.02), 0.9, 700, M['mud'], apply=True)
        plane((sx * 30, 0, YD + 0.01), 28, 4.2, M['path'], apply=True)
    # towers and chains
    for x in (-TX, TX): tower(x, M)
    P = catenary()
    for y in (-ZW - 0.35, ZW + 0.35):
        pts = [(x, y, z) for x, z in P] if not drop else [(x, y, z if x < 0 else z - 0.0) for x, z in P]
        rope(pts, 0.14, M['iron'], 'chain')
        for xa in (-TX, TX): rope([(xa * 1.0, y, TH - 0.4), (xa * 1.45, y, YD)], 0.12, M['iron'])          # back-stays to the banks
    # deck: near half fixed, far half hinged at x=0 (drops on the collapse)
    hinge = bpy.data.objects.new('farhalf', None); bpy.context.collection.objects.link(hinge); hinge.location = (0, 0, YD)
    def deckpart(x0, x1, parent=None):
        objs = [box(((x0 + x1) / 2, 0, YD - 0.15), (x1 - x0, 2 * ZW, 0.3), M['plank']),
                box(((x0 + x1) / 2, ZW + 0.06, YD - 0.45), (x1 - x0, 0.12, 0.6), M['rust']), box(((x0 + x1) / 2, -ZW - 0.06, YD - 0.45), (x1 - x0, 0.12, 0.6), M['rust'])]
        for y in (-ZW, ZW):
            objs.append(box(((x0 + x1) / 2, y, YD + 1.1), (x1 - x0, 0.07, 0.07), M['iron'])); objs.append(box(((x0 + x1) / 2, y, YD + 0.55), (x1 - x0, 0.04, 0.04), M['iron']))
            x = x0 + 0.15
            while x < x1: objs.append(box((x, y, YD + 0.55), (0.04, 0.04, 1.1), M['iron'])); x += 0.32
            for i in range(int(x0 // 1.5) + 1, int(x1 // 1.5) + 1):
                xh = 1.5 * i
                if abs(xh) >= TX - 0.6: continue
                zt = min(P, key=lambda q: abs(q[0] - xh))[1]
                objs.append(rope([(xh, y * 1.17, YD), (xh, y * 1.17, zt)], 0.035, M['iron'], 'hanger'))
        if parent is not None:
            for o_ in objs: o_.parent = parent; o_.matrix_parent_inverse = parent.matrix_world.inverted()
        return objs
    global DECK; DECK = [deckpart(-TX + 1.1, 0.0), deckpart(0.0, TX - 1.1, hinge)]
    bpy.context.view_layer.update(); hinge.rotation_euler.y = math.radians(drop)
    # banks: trees, cottages, far hills
    LM = leaf_mat(); BK = tex_mat('bark', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
    for (x, y, s, sd) in ((-24, -9, 1.6, 1), (23, -12, 1.8, 2), (-30, 8, 1.4, 3), (34, 6, 1.5, 4)): real_tree(x, y, YD, s, LM, BK, seed=sd)
    for k in range(26):
        sx = R.choice((-1, 1)); tree(sx * R.uniform(38, 120), R.uniform(-90, -25), YD, R.uniform(1.4, 2.4), M['leaf'], M['leaf'], M['trunk'], n=5)
    for (x, y, rz) in ((-36, -22, 0.2), (40, -26, -0.3), (-50, -14, 0.5)):
        b = box((x, y, YD + 1.6), (6, 4.5, 3.2), M['wallw'], rot=rz)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.4, depth=2.6, location=(x, y, YD + 4.5), rotation=(0, 0, math.pi / 4 + rz)); r_ = bpy.context.object
        r_.scale = (1, 0.75, 1); r_.data.materials.append(M['roof'])
    for (x, y, r, sq) in ((-160, -330, 120, 0.3), (40, -380, 150, 0.25), (200, -330, 120, 0.3), (-320, -120, 130, 0.25), (320, -150, 130, 0.25)):
        ball((x, y, YD - 6), r, M['hill'], sub=4, sq=(1, 1, sq))
    dress(M, blade_mat(), near=near); village(M, dusk=dusk or night); fields(M)
    if cart:
        box((-6, -0.9, YD + 0.9), (2.4, 1.3, 0.9), M['plank']); [cyl((-6 + dx, -0.9 + dy, YD + 0.45), 0.45, 0.08, M['trunk'], rot=(math.pi / 2, 0, 0), v=20) for dx in (-0.8, 0.8) for dy in (-0.7, 0.7)]
    # light
    if night:
        sky(sc, [(0.5, (0.1, 0.15, 0.3)), (0.56, (0.05, 0.09, 0.22)), (0.85, (0.01, 0.02, 0.08))], 0.8); stars(sc)
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(200))); bpy.context.object.data.energy = 0.5; bpy.context.object.data.color = (0.55, 0.7, 1)
    elif dusk:
        physky(sc, 4, -40, strength=0.18, sun_energy=3.4, sun_col=(1, 0.55, 0.28), haze=0.0006)
    else:
        physky(sc, 24, -125, strength=0.08, sun_energy=4.2, sun_col=(1, 0.9, 0.76), haze=0.0004)
        for i, (x, y, z, s) in enumerate(((-140, -500, 160, 200), (120, -560, 220, 240), (300, -400, 140, 160))):
            for k in range(3): cloud((x + R.uniform(-.3, .3) * s, y + k, z + R.uniform(-.1, .2) * s), s * R.uniform(0.5, 0.85), seed=i * 10 + k, strength=0.9)
    return sc, M


def soldier(img, P, cam, h=1.55, glow=1.0, lie=False):
    o = person(os.path.join(BR, img + '.png'), P, h, cam, bpy.data.collections['chars'])
    em = [n for n in o.data.materials[0].node_tree.nodes if n.type == 'EMISSION'][0]; em.inputs['Strength'].default_value = glow
    if lie: o.rotation_euler.y = math.radians(88); o.location.z += 0.35
    return o


def column(cam, x_front, rows, y_cols=(-1.35, -0.45, 0.45, 1.35), img='sol_march', rio=None, z=YD, step=0.95, glow=1.0, jitter=0.0):
    for i in range(rows):
        for j, y in enumerate(y_cols):
            name = rio[2] if rio and (i, j) == (rio[0], rio[1]) else img
            soldier(name, (x_front - i * step + R.uniform(-jitter, jitter), y, z), cam, glow=glow)


def splash(c, s, M):
    for k in range(40):
        ball((c[0] + R.gauss(0, 1.2) * s, c[1] + R.gauss(0, 1.0) * s, c[2] + abs(R.gauss(0, 1.4)) * s), R.uniform(0.15, 0.5) * s, M['foam'], sub=2)


def blade_mat():
    """Grass blades: dark at the root, sunny yellow-green at the tip, a little shine (real 3D grass)."""
    m, nt, P = nodes_mat('blade'); P.inputs['Roughness'].default_value = 0.55
    hi = nt.nodes.new('ShaderNodeHairInfo'); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.03, 0.09, 0.015, 1); e[1].position, e[1].color = 1.0, (0.72, 0.78, 0.22, 1); x = e.new(0.55); x.color = (0.16, 0.36, 0.05, 1)
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.85
    nt.links.new(hi.outputs['Intercept'], ad.inputs[0]); nt.links.new(hi.outputs['Random'], ad.inputs[2])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.15; nt.links.new(hi.outputs['Random'], mul.inputs[0]); nt.links.new(mul.outputs[0], ad.inputs[2])
    nt.links.new(ad.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])
    return m


def grass_patch(c, sx, sy, count, length, M, blade, children=5, rnd=0.35):
    """Field of real grass blades (hair strands) on a patch of ground."""
    g = plane(c, sx, sy, M['grass'], apply=True); g.data.materials.append(blade)
    ps = g.modifiers.new('grass', 'PARTICLE_SYSTEM'); st = ps.particle_system.settings
    st.type = 'HAIR'; st.count = count; st.use_advanced_hair = False; st.hair_length = length; st.material = 2
    st.brownian_factor = 0.0
    st.child_type = 'INTERPOLATED'; st.child_percent = children; st.rendered_child_count = children; st.child_length_threshold = 0.4; st.child_length = 1.0
    st.clump_factor = 0.2; st.roughness_endpoint = 0.06; st.roughness_2 = 0.05
    st.root_radius = 1.0; st.tip_radius = 0.0; st.radius_scale = 0.009; st.display_step = 3; st.render_step = 3
    return g


def lamp_post(x, y, M):
    cyl((x, y, YD + 1.5), 0.06, 3.0, M['iron'], v=10); cyl((x, y, YD + 0.15), 0.14, 0.3, M['iron'], v=10)
    box((x, y, YD + 3.25), (0.36, 0.36, 0.45), flat('lampglass', (1, 0.85, 0.55), 0.2, emit=1.5))
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.33, depth=0.3, location=(x, y, YD + 3.62), rotation=(0, 0, math.pi / 4)); bpy.context.object.data.materials.append(M['iron'])


def barrel(x, y, M, z=YD):
    b = flat('barrelw', (0.38, 0.22, 0.1), 0.7)
    o = cyl((x, y, z + 0.45), 0.34, 0.9, b, v=20); bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.04
    for dz in (0.15, 0.75): cyl((x, y, z + dz), 0.35, 0.05, M['iron'], v=20)


def crate(x, y, M, s=0.7, z=YD, r=0.0):
    box((x, y, z + s / 2), (s, s, s), tex_mat('crate', 'wave', (0.4, 0.27, 0.13), (0.56, 0.4, 0.22), scale=6, bump=0.2), rot=r)


def banner(x, y, z, M, col=(0.55, 0.06, 0.05)):
    """Plain cloth banner (no emblem) hanging from an iron rod, gold trim."""
    cl = flat('cloth%d' % int(abs(y) * 10), col, 0.8); tr = flat('trim', (0.8, 0.6, 0.15), 0.4, metal=0.5)
    box((x, y, z), (0.05, 1.1, 2.4), cl); box((x, y, z - 1.25), (0.06, 1.1, 0.1), tr); box((x, y, z + 1.2), (0.12, 1.3, 0.06), M['iron'])
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.56, depth=0.06, location=(x, y, z - 1.5), rotation=(math.pi / 2, 0, math.pi / 2)); o = bpy.context.object
    o.rotation_euler = (0, math.pi / 2, 0); o.scale = (1, 1, 1); o.data.materials.append(cl)


def rock(x, y, z, s, M):
    o = ball((x, y, z), s, M['rockm'], sub=2, sq=(1, R.uniform(0.7, 1.2), R.uniform(0.5, 0.8)), smooth=False); o.rotation_euler.z = R.uniform(0, 3)


def boat(x, y, M):
    m = flat('boat', (0.45, 0.26, 0.12), 0.6)
    o = ball((x, y, 0.15), 1.0, m, sub=3, sq=(0.9, 2.4, 0.45)); bo = o.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'
    c = box((x, y, 0.75), (3, 6, 1.0), m); c.hide_render = True; bo.object = c
    box((x, y, 0.25), (1.5, 0.12, 0.06), m); cyl((x + 0.9, y + 0.6, 0.45), 0.03, 2.4, m, rot=(0, math.radians(65), 0.3), v=6)


def prism_roof(c, w, d, h, rot, m, over=0.35):
    """Gable roof: a triangular prism along the house length."""
    import bmesh
    bm = bmesh.new(); W, D = w / 2 + over, d / 2 + over
    v = [bm.verts.new(p) for p in ((-W, -D, 0), (W, -D, 0), (0, -D, h), (-W, D, 0), (W, D, 0), (0, D, h))]
    for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)): bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new('roof'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('roof', me); bpy.context.collection.objects.link(o)
    o.location = c; o.rotation_euler.z = rot; o.data.materials.append(m); return o


_HOUSES = {}


def house(x, y, rot, M, w=6.0, d=4.5, h=3.4, style=0, lit=False):
    """Copies one cached template per (style, height, lit): fast even with dozens of houses."""
    hc = 3.4 if h < 4.4 else 5.2; key = (style % 3, hc, lit)
    if key not in _HOUSES:
        before = set(bpy.data.objects)
        _house_parts(0, 0, 0, M, 6.0, 4.5, hc, style, lit)
        parts = [o for o in bpy.data.objects if o not in before]
        bpy.ops.object.select_all(action='DESELECT')
        for o in parts: o.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
        t = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for c in t.users_collection: c.objects.unlink(t)
        _HOUSES[key] = t
    o = _HOUSES[key].copy(); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler = (0, 0, rot); o.scale = (w / 6.0, d / 4.5, h / hc); return o


def _house_parts(x, y, rot, M, w=6.0, d=4.5, h=3.4, style=0, lit=False):
    """Cottage / town house: plaster or brick walls, dark timber beams, glass windows with frames, door, tiled gable roof, chimney."""
    z0 = YD; wall = M['plaster'] if style % 2 == 0 else M['brickw']
    from mathutils import Matrix
    T = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, 'Z')
    def put(o):
        o.matrix_basis = T @ o.matrix_basis; return o
    b = box((0, 0, z0 + h / 2), (w, d, h), wall); bpy.ops.object.transform_apply(scale=True); put(b)
    put(prism_roof((0, 0, z0 + h), w, d, h * 0.55, 0, M['tiles']))
    put(box((w * 0.3, 0, z0 + h + h * 0.45), (0.6, 0.6, 1.6), M['brickw']))
    win = M['winlit'] if lit else M['glass']
    for side in (-1, 1):                                              # front and back facades
        yy = side * (d / 2 + 0.03)
        for k, xx in enumerate((-w * 0.3, w * 0.3)):
            for zz in (z0 + 1.2, z0 + 2.6) if h > 4 else (z0 + 1.5,):
                put(box((xx, yy, zz), (0.85, 0.06, 0.95), win)); put(box((xx, yy + side * 0.02, zz), (1.0, 0.04, 0.08), M['timber']))
                put(box((xx, yy + side * 0.02, zz - 0.5), (1.05, 0.1, 0.08), M['timber']))
        if side == -1: put(box((0, yy, z0 + 1.0), (0.95, 0.07, 2.0), M['door'])); put(box((0, yy - 0.05, z0 + 0.05), (1.4, 0.5, 0.1), M['cap']))
        if style % 2 == 0:                                            # timber frame beams on plaster houses
            for xx in (-w / 2 + 0.1, -w * 0.12, w * 0.12, w / 2 - 0.1): put(box((xx, yy, z0 + h / 2), (0.16, 0.05, h), M['timber']))
            put(box((0, yy, z0 + h - 0.1), (w, 0.05, 0.16), M['timber'])); put(box((0, yy, z0 + 0.1), (w, 0.05, 0.16), M['timber']))
    put(box((-w / 2 - 0.3, -d / 2 - 0.6, z0 + 0.35), (0.8, 0.5, 0.7), M['timber']))      # bench / woodpile by the door


def church(x, y, M):
    t = box((x, y, YD + 7), (4, 4, 14), M['stone']); bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.6, depth=8, location=(x, y, YD + 18)); o = bpy.context.object; o.data.materials.append(M['tiles'])
    b = box((x + 7, y, YD + 3.5), (10, 6, 7), M['stone']); bpy.ops.object.transform_apply(scale=True)
    prism_roof((x + 7, y, YD + 7), 10, 6, 3.5, 0, M['tiles'])
    for k in range(3): box((x + 4 + 3 * k, y - 3.03, YD + 3.6), (1.0, 0.06, 2.6), M['glass'])


def mill_chimney(x, y, M):
    cyl((x, y, YD + 12), 1.4, 24, M['brickw'], v=16, r2=0.9); box((x + 6, y, YD + 4), (12, 8, 8), M['brickw'])
    prism_roof((x + 6, y, YD + 8), 12, 8, 2.5, 0, M['tiles'])
    for k in range(6): ball((x + k * 1.6 + R.uniform(-.5, .5), y + k * 0.6, YD + 25 + k * 1.8), 1.2 + k * 0.45, M['smoke'], sub=2)


def fields(M):
    """Patchwork of crop fields with plough rows beyond the village."""
    for sx in (-1, 1):
        for i in range(5):
            for j in range(4):
                plane((sx * (60 + i * 42), -40 + j * 55 - 60, YD + 0.01), 40, 53, M[('crop1', 'crop2', 'crop3')[(i + j) % 3]], apply=True).rotation_euler.z = 0.0
            for j in range(5): box((sx * (39 + i * 42), -100 + j * 55, YD + 0.5), (0.8, 54, 1.0), M['leaf'])           # hedgerows


def village(M, dusk=False):
    for (x, y, r, w, d, h, st) in ((-30, -14, 0.0, 6, 4.5, 3.4, 0), (-38, -16, 0.15, 7, 5, 5.2, 1), (-46, -12, -0.1, 6, 4.5, 3.4, 2),
                                   (-30, 14, math.pi, 6.5, 4.5, 3.6, 1), (-39, 15, math.pi + 0.1, 6, 4.5, 5.0, 0), (-25, -24, 0.4, 5.5, 4, 3.2, 2),
                                   (30, -15, 0.05, 6, 4.5, 3.4, 1), (38, -13, -0.1, 6.5, 5, 5.2, 0), (31, 14, math.pi, 6, 4.5, 3.4, 0),
                                   (40, 16, math.pi - 0.15, 7, 5, 3.8, 1), (24, -26, -0.3, 5.5, 4, 3.2, 2)):
        house(x, y, r, M, w, d, h, st, lit=dusk)
    church(-60, -30, M); mill_chimney(70, -70, M); mill_chimney(-95, -90, M)
    # riverside town: rows of houses facing the water on both banks, up and down stream
    k = 0
    for sx in (-1, 1):
        for y in list(range(-90, -26, 9)) + list(range(28, 100, 9)):
            k += 1; w = 5.5 + (k * 7 % 3) * 0.8; h = (3.4, 5.2, 4.2, 3.0)[k % 4]
            house(sx * (22.5 + (k % 3) * 0.8), y, (math.pi / 2 if sx < 0 else -math.pi / 2), M, w, 4.5, h, k % 3, lit=dusk)
    # quay steps + moored boats + market stalls on the near bank
    for sx in (-1, 1):
        for y in (-34, 40): boat(sx * 13.6, y, M)
    for (x, y) in ((-21, -8.5), (-26.5, 1.0), (21.5, -8.8)):
        box((x, y, YD + 1.0), (2.2, 1.4, 0.08), M['plank']); box((x, y, YD + 2.3), (2.6, 1.8, 0.06), M['banner_r'] if 'banner_r' in M else M['roof'])
        for dx in (-1, 1):
            for dy in (-1, 1): cyl((x + dx * 1.0, y + dy * 0.6, YD + 1.15), 0.05, 2.3, M['plank'])
        for j in range(4): ball((x - 0.7 + j * 0.45, y, YD + 1.18), 0.16, (M['crop1'], M['leaf'], M['crop3'], M['foam'])[j])
    # villagers watching from the banks
    for (img, x, y) in (('vil1', -18.4, -3.2), ('vil2', -19.2, -4.0), ('vil3', -18.0, 4.0), ('vil4', 18.4, 3.5), ('vil5', 19.0, -3.6), ('vil2', -23.5, -6.5), ('vil1', 22.6, 6.4)):
        o = person(os.path.join(BR, img + '.png'), (x, y, YD), 1.5, (0, 0, 4), bpy.data.collections['chars'])
        o.name = 'villager'
    # stone kerb + cobbled road from the bridge into the village
    for sx in (-1, 1): plane((sx * 33, 0, YD + 0.02), 34, 4.0, M['cobble'], apply=True)


def dress(M, blade, near=True):
    """Props like the hits fill their sets with: real grass, reeds, rocks, lamps, barrels, crates, fences, haystacks, banners, boat, birds."""
    M['rockm'] = tex_mat('rockm', 'noise', (0.3, 0.29, 0.27), (0.5, 0.48, 0.44), scale=3, bump=0.6)
    if near:
        for sx in (-1, 1):
            grass_patch((sx * 26, 0, YD + 0.005), 20, 36, 110000, 0.34, M, blade, children=10)                            # tall grass by the bridge
            grass_patch((sx * 15.25, 0, 0.03), 0.9, 120, 6000, 1.0, M, blade, children=3, rnd=0.6)          # reeds at the water's edge
    for sx in (-1, 1):
        for k in range(30): rock(sx * R.uniform(14.6, 15.5), R.uniform(-60, 60), 0.1, R.uniform(0.2, 0.5), M)
        for yy in (-3.0, 3.0): lamp_post(sx * 17.6, yy, M)
        banner(sx * 15.0 - sx * 0.05, -ZW - 1.6, 8.0, M); banner(sx * 15.0 - sx * 0.05, ZW + 1.6, 8.0, M, col=(0.08, 0.16, 0.45))
        f = flat('fence', (0.42, 0.3, 0.18), 0.8)
        for yy in range(-30, 31, 3):
            if abs(yy) < 4: continue
            box((sx * 19.5, yy, YD + 0.5), (0.12, 0.12, 1.0), f)
        for zz in (0.45, 0.85): box((sx * 19.5, -17, YD + zz), (0.06, 26, 0.08), f); box((sx * 19.5, 17, YD + zz), (0.06, 26, 0.08), f)
    for (x, y) in ((-17.8, -5.2), (-18.4, -5.9), (18.0, 5.4)): barrel(x, y, M)
    for (x, y, r) in ((-17.6, 5.3, 0.3), (-18.3, 5.9, 0.0), (18.2, -5.6, 0.5)): crate(x, y, M, r=r)
    crate(-17.9, 5.5, M, s=0.5, z=YD + 0.7)
    hay = tex_mat('hay', 'wave', (0.6, 0.45, 0.16), (0.8, 0.65, 0.28), scale=20, bump=0.4)
    for (x, y) in ((-34, -18), (-38, -15), (36, 16)): cyl((x, y, YD + 0.9), 1.2, 1.8, hay, v=24, r2=0.3)
    boat(-8, -24, M); boat(9, 30, M)
    bm = flat('bird', (0.1, 0.1, 0.12), 0.8)
    for k in range(7):
        bx, by, bz = R.uniform(-30, 30), R.uniform(-80, -40), R.uniform(22, 34)
        for sgn in (-1, 1): box((bx + sgn * 0.35, by, bz + 0.1), (0.7, 0.08, 0.05), bm, rot=0).rotation_euler.y = sgn * 0.35


# ---------------- shots ----------------
def shot1():                                   # hook: the far half drops, soldiers scared
    cam = (-11.5, 15.0, 6.6); sc, M = build(drop=34)
    column(cam, -1.2, 5, img='sol_scared', rio=(0, 1, 'rio_scared'))
    for k in range(8): soldier('sol_scared', (R.uniform(2, 9), R.uniform(-1.5, 1.5), R.uniform(-0.2, 1.6)), cam)
    splash((10, 0, 0.3), 1.5, M)
    camera(sc, cam, (3.0, 0, 2.6), 22, roll=-6); return sc


def shot3():                                   # 1831: sunny, whole bridge, column on the left bank
    cam = (-40, 34, 19); sc, M = build()
    for i in range(18):
        for j, y in enumerate((-1.35, -0.45, 0.45, 1.35)): soldier('sol_march', (-20 - i * 0.95, y, YD), cam)
    camera(sc, cam, (-4, 0, 3), 24); return sc


def shot4():                                   # low by the stone tower, looking up the chain
    cam = (-21.5, 7.5, 4.3); sc, M = build()
    camera(sc, cam, (-15.5, 0.5, 10.5), 18, roll=4); return sc


def shot6():                                   # side truck with the column on the deck, Rio front row
    cam = (-3.8, 7.4, 6.3); sc, M = build()
    column(cam, -1.5, 11, rio=(2, 3, 'rio_march'))
    camera(sc, cam, (-5.0, 0, 3.9), 30, focus=(-3.4, 1.35, 4), fstop=5); return sc


def shot10():                                  # front rows grin, camera on the deck
    cam = (1.6, 1.1, 4.1); sc, M = build()
    column(cam, -1.0, 8, img='sol_grin', rio=(0, 2, 'rio_grin'))
    camera(sc, cam, (-6.0, -0.4, 5.6), 24, focus=(-1.0, 0.45, 4.0), fstop=4); return sc


def shot13():                                  # dark close-up: the hanger's bolt + nut at the deck bracket, crack glowing
    cam = (1.5, 3.55, 3.05); sc, M = build(night=True)
    bm = flat('bolt', (0.32, 0.3, 0.28), 0.3, metal=1.0)
    box((1.5, 2.25, 2.95), (0.7, 0.08, 0.9), M['rust'])                                          # iron bracket plate
    for dz in (-0.25, 0.25): cyl((1.5, 2.25, 2.95 + dz), 0.05, 0.1, bm, rot=(math.pi / 2, 0, 0), v=12)   # rivets
    cyl((1.5, 2.5, 2.95), 0.07, 0.55, bm, rot=(math.pi / 2, 0, 0), v=16)                       # bolt shaft through the plate
    cyl((1.5, 2.36, 2.95), 0.17, 0.12, bm, rot=(math.pi / 2, 0, 0), v=6)                        # hex nut
    cyl((1.5, 2.72, 2.95), 0.04, 0.08, flat('crack', (1, 0.45, 0.15), emit=12), rot=(math.pi / 2, 0, 0.3), v=8)   # glowing crack
    rope([(1.5, 2.25, 3.4), (1.5, 2.25, 8)], 0.05, M['iron'])
    bpy.ops.object.light_add(type='SPOT', location=(0.6, 3.4, 4.0)); l = bpy.context.object; l.data.energy = 60; l.data.spot_size = math.radians(35); l.data.color = (1, 0.65, 0.4)
    l.rotation_euler = (Vector((1.5, 2.4, 2.95)) - l.location).to_track_quat('-Z', 'Y').to_euler()
    camera(sc, cam, (1.5, 2.4, 2.95), 45, roll=-8, focus=(1.5, 2.45, 2.95), fstop=2.8); return sc


def shot16():                                  # wet soldiers on the bank, Rio shrugs
    cam = (-24.0, 10.5, 4.9); sc, M = build(drop=55)
    soldier('rio_shrug', (-21.4, 6.9, YD), cam, h=1.6)
    for (x, y) in ((-22.8, 5.0), (-19.6, 4.6), (-23.6, 7.6)): soldier('sol_wet', (x, y, YD), cam)
    for (x, y) in ((-21.0, 4.3), (-19.0, 6.6)): soldier('sol_wet', (x, y, YD), cam, lie=True)
    camera(sc, cam, (-20.0, 4.0, 3.9), 30, focus=(-21.4, 6.9, 4), fstop=4); return sc


def shot17():                                  # dusk: the empty bridge, wide
    cam = (-26, 24, 9); sc, M = build(dusk=True)
    camera(sc, cam, (0, 0, 5), 22); return sc


SHOTS = {'1': shot1, '3': shot3, '4': shot4, '6': shot6, '10': shot10, '13': shot13, '16': shot16, '17': shot17}
EXPO = {'13': 0.3, '17': -0.2}


def render(sc, out, res, samples, expo):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = expo
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; shot, out = a[0], a[1]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 24
    sc = SHOTS[shot](); dt = render(sc, out, res, smp, EXPO.get(shot, -0.5)); postgrade(out); bloom(out); print('render shot', shot, round(dt, 1), 's')

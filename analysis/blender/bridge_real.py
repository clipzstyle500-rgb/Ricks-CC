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
    nt.links.new(b.outputs['Color'], mx.inputs[6]); nt.links.new(nz.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], P.inputs['Base Color'])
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
        hill=tex_mat('hill', 'noise', (0.12, 0.3, 0.08), (0.3, 0.45, 0.14), scale=0.02), foam=flat('foam', (0.95, 0.97, 1.0), 0.5))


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
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = mats()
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
    deckpart(-TX + 1.1, 0.0); deckpart(0.0, TX - 1.1, hinge)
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
    dress(M, blade_mat(), near=near)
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
    e[0].position, e[0].color = 0.0, (0.03, 0.09, 0.015, 1); e[1].position, e[1].color = 1.0, (0.42, 0.62, 0.12, 1); x = e.new(0.5); x.color = (0.12, 0.3, 0.04, 1)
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


def dress(M, blade, near=True):
    """Props like the hits fill their sets with: real grass, reeds, rocks, lamps, barrels, crates, fences, haystacks, banners, boat, birds."""
    M['rockm'] = tex_mat('rockm', 'noise', (0.3, 0.29, 0.27), (0.5, 0.48, 0.44), scale=3, bump=0.6)
    if near:
        for sx in (-1, 1):
            grass_patch((sx * 26, 0, YD + 0.005), 20, 36, 70000, 0.3, M, blade, children=8)                            # tall grass by the bridge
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
    cam = (2.6, 0.9, 4.5); sc, M = build()
    column(cam, -1.0, 8, img='sol_grin', rio=(0, 2, 'rio_grin'))
    camera(sc, cam, (-4.0, -0.2, 4.1), 24, focus=(-1.0, 0.45, 4.0), fstop=4); return sc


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

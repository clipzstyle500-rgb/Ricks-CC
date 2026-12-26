"""Bugatti v4 set, built to the user's Ferrari reference look (user: "No no scene bad", "I need exactly ricks clips"):
a realistic Mediterranean villa. The style copies the technique only, not their exact house:
- brown plaster walls; cream stone arches, keystones, pilasters, cornice and columns;
- black iron balconies; dark wood arched doors; a thin red tile roof edge;
- a projecting portico with steps; side wings angled forward;
- a dark irregular flagstone court with tan joints and a soft sheen;
- cypress trees, real potted plants and a warm low sun.
"""
import bpy, math, random, os
import bugatti_set as BS, bugatti_real as BR
from bugatti_set import box, cyl, rbox, arch_shape, flat, crazy_mat, cypress, plane
R = random.Random(11)


def mats_med(M):
    M['brown'] = BR.pbr(bpy.data.materials.new('brownwall'), 'beige_wall_001', 2.2, tint=(0.42, 0.25, 0.15), bump=0.6)
    M['cream'] = BR.pbr(bpy.data.materials.new('creamstone'), 'marble_01', 1.2, tint=(1.0, 0.96, 0.9), bump=0.3)
    M['redtile'] = BR.pbr(bpy.data.materials.new('redtile'), 'clay_roof_tiles_02', 0.8, tint=(0.9, 0.35, 0.25), bump=0.8)
    M['dwood'] = BR.pbr(bpy.data.materials.new('dwood'), 'wood_planks', 1.0, tint=(0.42, 0.26, 0.16), bump=0.6)
    M['wglass'] = flat('wglass', (0.03, 0.04, 0.06), 0.08, metal=0.3)
    M['court'] = BR.pbr(bpy.data.materials.new('courtflag'), 'monastery_stone_floor', 3.2, tint=(0.5, 0.47, 0.45), bump=1.0)
    M['_old'] = crazy_mat('courtdark', [(0.17, 0.15, 0.14), (0.22, 0.2, 0.18), (0.14, 0.13, 0.13), (0.26, 0.22, 0.19), (0.19, 0.17, 0.17), (0.12, 0.11, 0.11)],
                           joint=(0.36, 0.22, 0.13), scale=1.15, joint_w=0.014, bump=0.7)



def window(x, y, z0, w, h, M, lit, balcony=False, door=False):
    g = (M['glasslit'] if lit else (M['dwood'] if door else M['wglass']))
    arch_shape(x, y - 0.06, z0, w + 0.5, h, M['cream'])                               # cream stone surround
    arch_shape(x, y - 0.1, z0, w, h, g)                                               # glass in front of it (no coplanar overlap)
    box((x, y - 0.24, z0 + h + w / 2 + 0.1), (0.34, 0.14, 0.4), M['cream'])             # keystone
    box((x, y - 0.08, z0 - 0.1), (w + 0.7, 0.3, 0.16), M['cream'])                     # sill
    if not door:                                                                      # black glazing bars + fan bars
        box((x, y - 0.13, z0 + h / 2), (0.04, 0.02, h), M['iron']); box((x, y - 0.13, z0 + h * 0.55), (w, 0.02, 0.04), M['iron'])
        for k in range(5):
            a = math.pi * (k + 1) / 6; o = box((x + math.cos(a) * w * 0.25, y - 0.13, z0 + h + math.sin(a) * w * 0.25), (0.03, 0.02, w * 0.5), M['iron']); o.rotation_euler.y = -a + math.pi / 2
    else:
        box((x, y - 0.1, z0 + h / 2 + 0.3), (0.04, 0.03, h + w / 2), M['iron'])
        for s in (-1, 1): box((x + s * 0.18, y - 0.13, z0 + h * 0.48), (0.05, 0.05, 0.32), M['gold'])
    if balcony:                                                                       # black iron balconette
        box((x, y - 0.35, z0 - 0.05), (w + 0.8, 0.6, 0.12), M['cream'])
        for k in range(int((w + 0.7) / 0.14) + 1): box((x - (w + 0.7) / 2 + k * 0.14, y - 0.62, z0 + 0.4), (0.025, 0.025, 0.8), M['iron'])
        box((x, y - 0.62, z0 + 0.82), (w + 0.75, 0.05, 0.05), M['iron'])


def block(cx, cy, W, D, H, M, lit, bays, face_y=None):
    """Two-storey block facing -y: brown walls, cream pilasters, cornice, red tile edge, arched windows."""
    box((cx, cy, H / 2), (W, D, H), M['brown'])
    fy = cy - D / 2
    box((cx, fy - 0.08, 0.35), (W + 0.1, 0.18, 0.7), M['cream'])                     # plinth
    box((cx, fy - 0.08, H / 2 - 0.1), (W + 0.1, 0.2, 0.3), M['cream'])                # floor band
    box((cx, fy - 0.15, H - 0.2), (W + 0.4, 0.34, 0.4), M['cream'])                   # cornice
    box((cx, cy - 0.2, H + 0.12), (W + 0.8, D + 0.4, 0.24), M['redtile'])              # red tile roof edge
    box((cx, cy, H + 0.3), (W + 0.2, D - 0.2, 0.2), M['redtile'])
    for k in range(bays + 1):                                                         # rusticated cream quoins (ref): alternating long/short blocks
        x = cx - W / 2 + k * W / bays; wq = 0.75 if k in (0, bays) else 0.5
        for j in range(int(H / 0.5)):
            box((x, fy - 0.12, 0.27 + j * 0.5), (wq if j % 2 else wq * 0.7, 0.24, 0.44), M['cream'])
    for k in range(int(W / 0.35)):                                                    # dentils under the cornice
        box((cx - W / 2 + 0.17 + k * 0.35, fy - 0.12, H - 0.47), (0.16, 0.24, 0.14), M['cream'])
    for k in range(bays):
        x = cx - W / 2 + (k + 0.5) * W / bays
        window(x, fy, 0.8, 1.75, 1.9, M, lit)
        window(x, fy, H / 2 + 0.5, 1.6, 1.6, M, lit, balcony=True)


def villa_med(M, lit=False):
    mats_med(M)
    H = 8.4
    block(0, 4.0, 22, 8, H, M, lit, bays=6)
    for s in (-1, 1):                                                                 # side wings stepping forward
        block(s * 13.2, 1.0, 5.0, 8, H, M, lit, bays=1)
    # portico: cream columns, terrace on top with iron rail, big arched door, steps
    box((0, -1.6, H / 2 - 0.05), (7.6, 3.2, 0.45), M['cream'])
    for xx in (-3.4, -1.15, 1.15, 3.4):
        cyl((xx, -2.9, 2.05), 0.24, 3.7, M['cream'], v=24); box((xx, -2.9, 3.98), (0.62, 0.62, 0.2), M['cream']); box((xx, -2.9, 0.12), (0.62, 0.62, 0.24), M['cream'])
    for k in range(int(7.4 / 0.14) + 1): box((-3.7 + k * 0.14, -3.15, H / 2 + 0.6), (0.025, 0.025, 0.8), M['iron'])
    box((0, -3.15, H / 2 + 1.02), (7.5, 0.05, 0.05), M['iron'])
    window(0, -0.02, 0.5, 2.2, 2.4, M, lit, door=True)
    for xx in (-2.3, 2.3): window(xx, -0.02, 0.9, 1.1, 1.6, M, lit)
    for k in range(3): box((0, -3.4 - k * 0.45, 0.08 + (2 - k) * 0.15), (8.4, 0.45, 0.16 + (2 - k) * 0.3), M['cream'])
    for s in (-1, 1):                                                                 # wall lanterns
        box((s * 1.9, -0.25, 2.9), (0.26, 0.26, 0.42), M['lamp'] if lit else M['wglass']); box((s * 1.9, -0.25, 3.15), (0.34, 0.34, 0.07), M['iron'])
        if lit:
            bpy.ops.object.light_add(type='POINT', location=(s * 1.9, -0.7, 2.9)); o = bpy.context.object; o.data.energy = 50; o.data.color = (1, 0.7, 0.4)
    if lit:
        for xx in (-7.3, 0.0, 7.3):
            bpy.ops.object.light_add(type='AREA', location=(xx, -2.0, 2.6)); o = bpy.context.object
            o.data.energy = 13; o.data.size = 6; o.data.color = (1, 0.68, 0.38); o.rotation_euler = (math.radians(-80), 0, 0)
    # plants on the steps and along the front, bench
    for (x, y, sc, k) in ((-4.4, -3.6, 2.3, 'potted_plant_01'), (4.4, -3.6, 2.3, 'potted_plant_01'), (-8.0, -0.9, 2.0, 'potted_plant_04'),
                          (8.0, -0.9, 2.0, 'potted_plant_04'), (-5.6, -1.0, 1.8, 'potted_plant_02'), (5.6, -1.0, 1.8, 'potted_plant_02')):
        BR.load_gltf(k, (x, y, 0.0), sc, rot=x)


def courtyard_med(M, lit=False):
    plane((0, -10, 0), 200, 200, M['grass'], apply=True)
    plane((0, -11.0, 0.01), 40, 26, M['court'], apply=True)
    for s in (-1, 1):
        for k, (x, y, h) in enumerate(((11.6, -4.2, 8.5), (12.6, -6.0, 7.5), (14.8, -4.8, 9.5), (17.0, -8.0, 8.0))): cypress_real(s * x, y, h, M)
    furniture_med(M, lit)
    BS.gate(M)
    import bugatti_props as BP
    BP.hills()
    if lit:                                                                           # warm spill on the court, like the ref night
        for x, y in ((-5, -6), (5, -6), (0, -9)):
            bpy.ops.object.light_add(type='AREA', location=(x, y, 5.0)); o = bpy.context.object; o.data.energy = 260; o.data.size = 6; o.data.color = (1, 0.62, 0.34)


def lighting_med(sc, tod):
    """Warm low sun from the front-left with long soft shadows, real sky (HDRI) for day."""
    if tod == 'night':                                                                # ref night: rich blue sky with stars, moonlight, warm windows
        BS.sky(sc, [(0.5, (0.16, 0.22, 0.45)), (0.58, (0.07, 0.12, 0.34)), (0.85, (0.02, 0.04, 0.14))], 1.0); BS.stars(sc)
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(200))); o = bpy.context.object; o.data.energy = 1.1; o.data.color = (0.6, 0.72, 1)
        P = bpy.data.materials['glasslit'].node_tree.nodes.get('Principled BSDF')
        if P: P.inputs['Emission Strength'].default_value = 0.6
        return
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    import os
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(BR.PH, 'sky.hdr'))
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0 if tod == 'day' else 0.7
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.75; hs.inputs['Value'].default_value = 1.1   # ref sky: pale, hazy
    out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(env.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(62 if tod == 'day' else 72), 0, math.radians(-35)))
    s = bpy.context.object; s.data.energy = 3.6 if tod == 'day' else 3.0; s.data.angle = math.radians(3); s.data.color = (1, 0.86, 0.68) if tod == 'day' else (1, 0.72, 0.5)


def hero_med(tod='day', car_here=True, lights=False, envelope=False):
    sc, M = BS.new_scene(); lit = tod == 'night'
    villa_med(M, lit); courtyard_med(M, lit); lighting_med(sc, tod)
    if car_here: BS.car(BS.CAR[0], BS.CAR[1], M, rot=math.radians(-24), lights=lights, envelope=envelope)
    return sc, M


def fill_mats(M):
    """Older shots use keys of the v1 villa (stucco, trim...): point them at the v4 materials."""
    for old, new in (('stucco', 'brown'), ('stucco2', 'brown'), ('trim', 'cream'), ('tiles', 'redtile'), ('doorwood', 'dwood')):
        M[old] = M[new]


# Real cypress: Sketchfab "Cypress tree" by ElectroNick, CC Attribution (uid 249d8cb553a8469e9d645713f8e96ed1). Credit in description.
CYP_GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', '249d8cb553a8469e9d645713f8e96ed1', 'model.glb')
_CYP = []


def cypress_real(x, y, h, M):
    if not os.path.exists(CYP_GLB): return cypress(x, y, h, M)
    import random
    if not _CYP:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=CYP_GLB)
        new = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new('cyp_src', None); bpy.context.collection.objects.link(root)
        for o in new:
            if o.parent is None or o.parent not in new: o.parent = root
        _CYP.extend([root] + new)
        src = root
    else:
        root = _CYP[0]; src = bpy.data.objects.new('cyp', None); bpy.context.collection.objects.link(src)
        for o in _CYP[1:]:
            if o.type == 'MESH':
                rel = root.matrix_world.inverted() @ o.matrix_world; c = o.copy(); bpy.context.collection.objects.link(c); c.parent = src; c.matrix_parent_inverse.identity(); c.matrix_basis = rel
    k = h / 5.31; src.scale = (k * 0.95, k * 0.95, k); src.location = (x, y, 0); src.rotation_euler.z = random.Random(int(x * 7 + y * 13)).uniform(0, 6.28)


def furniture_med(M, lit=False):
    """More real props (Poly Haven CC0): garden table set, benches, horse statues on plinths, urns, clay pots, shrubs, lanterns."""
    L = BR.load_gltf
    L('outdoor_table_chair_set_01', (-3.9, -6.9, 0), 1.1, rot=math.radians(70))       # in the tall frame, left of the car
    L('painted_wooden_bench', (3.9, -4.9, 0), 1.15, rot=math.radians(-6))      # behind the guards (it hid their legs like a bare shelf)
    for s in (-1, 1):
        px, py = s * 5.4, -5.3                                                      # horse statues guard the steps
        box((px, py, 0.6), (1.0, 1.0, 1.2), M['cream']); box((px, py, 1.25), (1.2, 1.2, 0.1), M['cream']); box((px, py, 0.06), (1.25, 1.25, 0.12), M['cream'])
        L('horse_statue_01', (px, py, 1.3), 7.5, rot=math.radians(90 - s * 70))
        L('antique_ceramic_vase_01', (s * 3.4, -2.9, H_TER), 3.4)
        for k in range(3): L('planter_pot_clay', (s * (9.2 + k * 0.9), -1.0, 0), 3.0, rot=k)
        L('shrub_02', (s * 12.0, -1.6, 0), 0.55, rot=math.radians(90 + s * 90))
        L('Lantern_01', (s * 4.35, -4.75, 0.08), 2.4, rot=s)
        if lit:
            bpy.ops.object.light_add(type='POINT', location=(s * 4.35, -4.75, 0.42)); o = bpy.context.object; o.data.energy = 25; o.data.color = (1, 0.65, 0.35); o.data.shadow_soft_size = 0.05

H_TER = 8.4 / 2 + 0.17

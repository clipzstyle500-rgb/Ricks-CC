"""Oil-bag lifeboat Short: real 3D sets (Blender Cycles) + flat 2D character cards, as the main chat's ship/bridge tests.
Night storm sea (ocean waves, moon, lantern), wooden lifeboat with oars and oil bags, white steam yacht, wreck on rocks,
glassy oil lane; bright park pond + lifeboat-shed locker for the explanation; dawn ending. No words, names, flags or logos.
    python oil3d.py OUTDIR [shot ...] [--res 540x960] [--samples 12]
Blender axes: x right, y forward, z up. Sea level z = 0.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ship3d import flat, ramp_mat, nodes_mat, obj_from_bm, rope, sag, person, postgrade
import oil_ships, oil_sets
CARDS = os.path.join(HERE, 'oil')


# ------------------------------------------------------------------ helpers
def link(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o)


def add(prim, mat, coll=None, **kw):
    getattr(bpy.ops.mesh, 'primitive_%s_add' % prim)(**kw); o = bpy.context.object; o.data.materials.append(mat)
    if coll: link(o, coll)
    return o


def mats():
    return dict(
        white=flat('white', (0.92, 0.9, 0.84), 0.45), blue=flat('blue', (0.05, 0.2, 0.6), 0.45), red=flat('red', (0.7, 0.06, 0.04), 0.45),
        wood=ramp_mat('wood', 'Object', 'X', [(0.0, (0.6, 0.36, 0.15)), (0.9, (0.18, 0.09, 0.03)), (0.5, (0.7, 0.44, 0.2))], scale=3.0, noise=0.3),
        oar=flat('oar', (0.75, 0.55, 0.3), 0.5), canvas=flat('canvas', (0.5, 0.36, 0.16), 0.35, emit=0.08), rope=flat('rope', (0.32, 0.22, 0.12), 0.9),
        oil=flat('oil', (0.62, 0.34, 0.03), 0.02, emit=0.1), iron=flat('iron', (0.04, 0.04, 0.05), 0.4, metal=0.5),
        lamp=flat('lamp', (1.0, 0.8, 0.35), 0.3, emit=6.0), gold=flat('gold', (0.85, 0.6, 0.12), 0.25, metal=0.9),
        varnish=flat('varnish', (0.42, 0.2, 0.07), 0.25), buff=flat('buff', (0.85, 0.66, 0.35), 0.5), black=flat('black', (0.02, 0.02, 0.03), 0.5),
        port=flat('port', (1.0, 0.75, 0.35), 0.3, emit=1.6), smoke=flat('smoke', (0.08, 0.08, 0.1), 0.95),
        rock=flat('rock', (0.12, 0.12, 0.15), 0.9), foam=flat('foam', (0.9, 0.93, 1.0), 0.6, emit=0.15),
        wreck=flat('wreck', (0.5, 0.18, 0.12), 0.7), sail=flat('sail', (0.82, 0.78, 0.68), 0.9),
        slick=flat('slick', (0.3, 0.24, 0.1), 0.02, emit=0.1, metal=0.6), lane=flat('lane', (0.62, 0.5, 0.26), 0.02, emit=0.3, metal=0.85), moon=flat('moon', (1.0, 0.97, 0.88), 0.5, emit=12.0),
        grass=ramp_mat('grass', 'Object', 'X', [(0.0, (0.2, 0.42, 0.08)), (0.5, (0.28, 0.55, 0.1))], scale=0.6, noise=0.5, rough=0.9),
        pond=flat('pond', (0.1, 0.35, 0.5), 0.08), leaf=flat('leaf', (0.16, 0.5, 0.12), 0.8), bark=flat('bark', (0.3, 0.18, 0.08), 0.9),
        path=flat('path', (0.62, 0.52, 0.38), 0.9), can=flat('can', (0.2, 0.42, 0.3), 0.4, metal=0.4), shed=flat('shed', (0.55, 0.32, 0.18), 0.8),
        roof=flat('roof', (0.45, 0.12, 0.1), 0.8), stone=oil_sets.brick_mat('stone', (0.56, 0.55, 0.52), (0.4, 0.39, 0.37), (0.28, 0.27, 0.26), 0.8))


def boat_shape(L, B, n=30, fine=0.7):
    """Double-ended boat: half-breadth along y from -L/2 to L/2."""
    return [((-L / 2 + L * i / n), max(0.02, B * math.sin(math.pi * i / n) ** fine)) for i in range(n + 1)]


def hull(M, coll, L, B, depth, top, cols, name, deck=None):
    """Solid boat hull: side walls from keel to gunwale, coloured bands by height (cols = [(z_from, mat)])."""
    O = boat_shape(L, B); objs = []
    for z0, z1, m in cols:
        for sg in (-1, 1):
            bm = bmesh.new()
            k0 = lambda w, z: max(0.02, w * (0.55 + 0.45 * (z + depth) / (top + depth)))     # hull narrows toward the keel
            lo = [bm.verts.new((sg * k0(w, z0), y, z0)) for y, w in O]; hi = [bm.verts.new((sg * k0(w, z1), y, z1)) for y, w in O]
            for i in range(len(O) - 1):
                bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]) if sg > 0 else (lo[i], hi[i], hi[i + 1], lo[i + 1]))
            o = obj_from_bm(name, bm, m, smooth=True); link(o, coll); objs.append(o)
    bm = bmesh.new(); kw = lambda w: max(0.02, w * 0.97)                                    # gunwale cap (wood)
    a = [bm.verts.new((-kw(w), y, top)) for y, w in O]; b = [bm.verts.new((kw(w), y, top)) for y, w in O]
    a2 = [bm.verts.new((-kw(w) + 0.12, y, top)) for y, w in O]; b2 = [bm.verts.new((kw(w) - 0.12, y, top)) for y, w in O]
    for i in range(len(O) - 1): bm.faces.new((a[i], a2[i], a2[i + 1], a[i + 1])); bm.faces.new((b2[i], b[i], b[i + 1], b2[i + 1]))
    o = obj_from_bm(name + '_cap', bm, M['wood']); link(o, coll); objs.append(o)
    if deck is not None:
        bm = bmesh.new(); l = [bm.verts.new((-w * 0.9, y, deck)) for y, w in O]; r = [bm.verts.new((w * 0.9, y, deck)) for y, w in O]
        for i in range(len(O) - 1): bm.faces.new((l[i], r[i], r[i + 1], l[i + 1]))
        o = obj_from_bm(name + '_deck', bm, M['wood']); link(o, coll); objs.append(o)
    return objs


def parent_all(objs, name, loc, rot):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent = e
    e.location = loc; e.rotation_euler = rot; return e


# ------------------------------------------------------------------ set pieces
def lifeboat(M, coll, loc=(0, 0, 0), rot=(0, 0, 0), bags=(True, True), lantern=True, oars=True):
    """7 m wooden pulling lifeboat, long axis y. People stand on z = 0.25 inside (gunwale z = 0.9 hides their legs)."""
    objs = hull(M, coll, 7.0, 1.15, 0.6, 0.9, [(-0.6, 0.0, M['blue']), (0.0, 0.55, M['blue']), (0.55, 0.9, M['white'])], 'lifeboat', deck=0.25)
    for y in (-2.2, -1.0, 0.2, 1.4, 2.4):                                               # thwarts (rowing benches)
        w = 1.15 * math.sin(math.pi * (y + 3.5) / 7.0) ** 0.7 * 0.92
        objs.append(add('cube', M['wood'], coll, size=1, location=(0, y, 0.55))); objs[-1].scale = (2 * w, 0.28, 0.06)
    for k in range(-5, 6):                                                              # cork fender line
        y = k * 0.55; w = 1.15 * math.sin(math.pi * (y + 3.5) / 7.0) ** 0.7
        for sg in (-1, 1): objs.append(add('uv_sphere', M['buff'], coll, radius=0.09, location=(sg * (w + 0.02), y, 0.62), segments=10, ring_count=6))
    hb = lambda y: 1.15 * max(0.02, math.sin(math.pi * min(1, max(0, (y + 3.5) / 7.0)))) ** 0.7
    objs += oil_sets.lifeboat_detail(coll, hb)
    if oars:
        for sg in (-1, 1):
            for y in (-1.6, 0.0, 1.6):
                objs += oil_sets.oar(coll, (sg * (hb(y) + 0.05), y, 0.95), (sg * (hb(y) + 2.9), y + 0.5, -0.35))
    pos = [(1.05, 2.6), (-1.0, -2.7)]
    for on, (x, y) in zip(bags, pos):                                                    # oil bags hanging over the side on short ropes
        if not on: continue
        b = add('uv_sphere', M['canvas'], coll, radius=0.22, location=(x * 1.1, y, 0.45), segments=14, ring_count=10); b.scale = (1, 1, 1.35); objs.append(b)
        objs.append(rope([(x * 0.9, y, 0.9), (x * 1.1, y, 0.75)], 0.015, M['rope'])); link(objs[-1], coll)
        for k in range(3):
            objs.append(add('uv_sphere', M['oil'], coll, radius=0.025, location=(x * 1.1 + 0.05 * k - 0.05, y, 0.05 + 0.12 * k), segments=8, ring_count=5))
    if lantern:
        objs.append(add('cylinder', M['iron'], coll, vertices=8, radius=0.025, depth=1.4, location=(0, 3.0, 1.4)))
        objs.append(add('cylinder', M['lamp'], coll, vertices=10, radius=0.1, depth=0.2, location=(0, 3.0, 2.15)))
        bpy.ops.object.light_add(type='POINT', location=(0, 2.9, 2.2)); L = bpy.context.object; L.data.energy = 140; L.data.color = (1.0, 0.72, 0.38); L.data.shadow_soft_size = 0.3; objs.append(L)
    return parent_all(objs, 'lifeboat_rig', loc, rot)


def yacht(M, coll, loc, rot, sink=0.0, smoke=True, lit=True):
    """Detailed 1880s-style steam yacht (oil_ships.py), 34 m, waterline at the rig origin."""
    return parent_all(oil_ships.steam_yacht(coll, smoke=smoke, sink=sink, lit=lit), 'yacht_rig', loc, rot)


def ydeck(y, x=0.0, up=0.0):
    """A point on the yacht deck in rig coordinates (for standing a card there)."""
    return (x, y, oil_ships.deck_z(y) + up)


def wreck(M, coll, loc, breaker=0.0):
    objs = []
    for x, y, z, r in ((0, 0, -0.5, 3.2), (3.5, 1.0, -1.0, 2.6), (-3.2, 1.5, -1.2, 2.4), (1.2, 3.5, -1.5, 2.8), (-1.5, -2.5, -1.0, 1.8), (5.5, -1.0, -1.6, 2.0)):
        o = add('ico_sphere', M['rock'], coll, subdivisions=1, radius=r, location=(x, y, z)); o.scale = (1.2, 1.0, 0.8); objs.append(o)
    hl = hull(M, coll, 8.0, 1.5, 0.8, 1.0, [(-0.8, 0.4, M['wreck']), (0.4, 1.0, M['white'])], 'wreck', deck=0.4)
    h = parent_all(hl, 'wreck_hull', (0.5, 0.5, 2.1), (math.radians(14), math.radians(-24), math.radians(30))); objs.append(h)
    m = add('cylinder', M['varnish'], coll, vertices=8, radius=0.13, depth=6.5, location=(0.8, 0.9, 5.0), rotation=(math.radians(12), math.radians(25), 0)); objs.append(m)
    s = add('plane', M['sail'], coll, size=1, location=(1.7, 0.6, 5.6), rotation=(math.pi / 2, math.radians(20), math.radians(30))); s.scale = (1.6, 2.4, 1); objs.append(s)
    if breaker:
        for k in range(26):
            a = k / 26 * math.pi; R = 6.0 * breaker
            objs.append(add('ico_sphere', M['foam'], coll, subdivisions=2, radius=1.0 + 0.8 * math.sin(a * 3), location=(-7 + 14 * k / 26, 4.0 + 0.8 * math.sin(k), 1.0 + R * math.sin(a))))
    return parent_all(objs, 'wreck_rig', loc, (0, 0, 0))


def ocean(M, coll, choppy=1.2, scale=1.5, lane=None, z=-0.9, day=False):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z)); o = bpy.context.object
    oc = o.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.size = 1; oc.spatial_size = 60; oc.repeat_x = 4; oc.repeat_y = 4
    oc.resolution = 10; oc.wave_scale = scale; oc.choppiness = choppy; oc.wind_velocity = 14; oc.time = 5.0; oc.use_foam = True; oc.foam_layer_name = 'foam'
    o.location = (-120, -60, z); m = flat('sea', (0.02, 0.12, 0.35), 0.18); o.data.materials.append(m); bpy.ops.object.shade_smooth(); link(o, coll)
    nt = m.node_tree; P = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    if day: e[0].position, e[0].color = 0.4, (0.02, 0.2, 0.45, 1); e[1].position, e[1].color = 0.7, (0.1, 0.45, 0.8, 1)
    else: e[0].position, e[0].color = 0.35, (0.02, 0.09, 0.42, 1); e[1].position, e[1].color = 0.68, (0.08, 0.3, 0.9, 1)
    e2 = e.new(0.8); e2.color = (0.75, 0.82, 0.95, 1); nt.links.new(nz.outputs['Fac'], r.inputs['Fac'])
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'foam'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(at.outputs['Fac'], mx.inputs['Factor']); nt.links.new(r.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (0.85, 0.9, 1.0, 1)
    nt.links.new(mx.outputs[2], P.inputs['Base Color']); nt.links.new(mx.outputs[2], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 0.0 if day else 0.35
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, z - 0.4)); far = bpy.context.object; far.data.materials.append(m); link(far, coll)   # cheap flat sea out to the horizon
    if lane:                                                                             # oil lane painted INTO the sea: smooth silver strip that follows the waves
        x0, x1, y0, y1 = lane; xc = (x0 + x1) / 2; w0 = (x1 - x0) / 2
        g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0])
        def mth(op, a, b=None, v=None):
            n = nt.nodes.new('ShaderNodeMath'); n.operation = op
            nt.links.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs.__getitem__(0).__setattr__('default_value', a)
            if b is not None: nt.links.new(b, n.inputs[1])
            if v is not None: n.inputs[1].default_value = v
            return n.outputs[0]
        dx = mth('ABSOLUTE', mth('SUBTRACT', sp.outputs['X'], v=xc))
        wy = mth('ADD', mth('MULTIPLY', mth('ABSOLUTE', mth('SUBTRACT', sp.outputs['Y'], v=y1)), v=0.03), v=w0)   # widens away from the boat
        nzl = nt.nodes.new('ShaderNodeTexNoise'); nzl.inputs['Scale'].default_value = 0.3; nt.links.new(g.outputs['Position'], nzl.inputs['Vector'])
        edge = mth('SUBTRACT', wy, mth('ADD', dx, mth('MULTIPLY', nzl.outputs['Fac'], v=0.5)))
        mk = mth('MULTIPLY', mth('MINIMUM', mth('MAXIMUM', mth('MULTIPLY', edge, v=1.5), v=0.0), v=1.0),
                 mth('MINIMUM', mth('MAXIMUM', mth('MULTIPLY', mth('SUBTRACT', y1, sp.outputs['Y']), v=1.0), v=0.0), v=1.0))
        mk = mth('MULTIPLY', mk, mth('MINIMUM', mth('MAXIMUM', mth('MULTIPLY', mth('SUBTRACT', sp.outputs['Y'], v=y0), v=0.05), v=0.0), v=1.0))
        P2 = nt.nodes.new('ShaderNodeBsdfPrincipled'); P2.inputs['Base Color'].default_value = (0.55, 0.62, 0.8, 1); P2.inputs['Metallic'].default_value = 0.85
        P2.inputs['Roughness'].default_value = 0.04; P2.inputs['Emission Color'].default_value = (0.75, 0.82, 1.0, 1); P2.inputs['Emission Strength'].default_value = 0.45
        P2.inputs['Thin Film Thickness'].default_value = 500
        ms = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes['Material Output']
        nt.links.new(mk, ms.inputs['Fac']); nt.links.new(P.outputs[0], ms.inputs[1]); nt.links.new(P2.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return o


def world(sc, kind='storm', strength=1.0):
    wd = bpy.data.worlds.new(kind); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    if kind == 'storm':
        el[0].position, el[0].color = 0.0, (0.25, 0.35, 0.85, 1); el[1].position, el[1].color = 0.35, (0.03, 0.07, 0.35, 1)
        e = el.new(0.06); e.color = (0.12, 0.2, 0.65, 1)
    elif kind == 'day':
        el[0].position, el[0].color = 0.0, (0.75, 0.86, 0.98, 1); el[1].position, el[1].color = 0.35, (0.12, 0.38, 0.85, 1)
    else:                                                                                # dawn
        el[0].position, el[0].color = 0.0, (1.0, 0.62, 0.38, 1); el[1].position, el[1].color = 0.3, (0.22, 0.3, 0.6, 1)
        e = el.new(0.08); e.color = (0.95, 0.72, 0.6, 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs[0], r.inputs['Fac'])
    # big soft clouds from noise
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); c = cr.color_ramp.elements; c[0].position, c[0].color = 0.52, (0, 0, 0, 1); c[1].position, c[1].color = 0.62, (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(cr.outputs['Color'], mx.inputs['Factor']); nt.links.new(r.outputs['Color'], mx.inputs[6])
    mx.inputs[7].default_value = {'storm': (0.2, 0.28, 0.6, 1), 'day': (0.95, 0.96, 1.0, 1), 'dawn': (1.0, 0.8, 0.72, 1)}[kind]
    mx.inputs['Factor'].default_value = 0.0
    fac = nt.nodes.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.8 if kind != 'storm' else 0.6
    nt.links.new(cr.outputs['Color'], fac.inputs[0]); nt.links.new(fac.outputs[0], mx.inputs['Factor'])
    nt.links.new(mx.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def on(rig_loc, rig_rot, off):
    """World position of a point given in a rig's own coordinates."""
    from mathutils import Euler
    return tuple(Vector(rig_loc) + Euler(rig_rot).to_matrix() @ Vector(off))


def card(name, P, h, cam, coll, flip=False):
    o = person(os.path.join(CARDS, name + '.png'), P, h, cam, coll)
    if flip: o.scale.x = -1
    return o


def camera(sc, loc, tgt, lens, roll=0.0, focus=None, fstop=5.6):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; d = Vector(tgt) - Vector(loc)
    c.rotation_euler = (d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))).to_euler(); c.data.lens = lens; sc.camera = c
    c.data.clip_end = 3000
    if focus: c.data.dof.use_dof = True; c.data.dof.focus_distance = focus; c.data.dof.aperture_fstop = fstop
    return c


def lines(sc, nolines):
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 1.4
    vl = sc.view_layers[0]; fs = vl.freestyle_settings; ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lines')
    ls.select_by_collection = True; ls.collection = nolines; ls.collection_negation = 'EXCLUSIVE'
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; fs.crease_angle = math.radians(140)
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
    ls.linestyle.color = (0.03, 0.03, 0.05); ls.linestyle.thickness = 1.4


def base(kind='storm', world_strength=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = mats()
    nol = bpy.data.collections.new('nolines'); sc.collection.children.link(nol)
    set_ = bpy.data.collections.new('set'); sc.collection.children.link(set_)
    world(sc, kind, world_strength); lines(sc, nol)
    if kind == 'storm':
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(150))); s = bpy.context.object.data; s.energy = 3.6; s.color = (0.92, 0.94, 1.0); s.angle = math.radians(3)
        add('uv_sphere', M['moon'], nol, radius=14, location=(-120, 420, 150))
        oil_sets.lighthouse_coast(set_, (-60, 165, -1.0))
    elif kind == 'day':
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(-35))); s = bpy.context.object.data; s.energy = 4.5; s.color = (1.0, 0.94, 0.82); s.angle = math.radians(3)
    else:
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(80), 0, math.radians(-100))); s = bpy.context.object.data; s.energy = 3.0; s.color = (1.0, 0.7, 0.45)
    return sc, M, nol, set_


# ------------------------------------------------------------------ shots (numbers = shot_list_v3)
def S01(sc, M, nol, st):        # hook: lightning flash, Rio's face big, knife + oil bag
    lifeboat(M, st, (0, 0, -0.1), (math.radians(4), 0, 0), bags=(False, False))
    ocean(M, nol); cam = (0.6, -2.6, 1.95)
    card('rio_knife', (0.0, -0.2, 0.25), 1.75, cam, nol)
    for nm, P in (('rower_row', (-0.6, 1.4, 0.25)), ('rower_row2', (0.55, 2.4, 0.25))): card(nm, P, 1.65, cam, nol)
    b = add('uv_sphere', M['canvas'], st, radius=0.13, location=(0.45, -0.1, 1.25), segments=14, ring_count=10); b.scale = (1, 1, 1.3)
    k = add('cube', M['iron'], st, size=1, location=(0.4, -0.15, 1.42)); k.scale = (0.02, 0.02, 0.3); k.rotation_euler = (0, math.radians(-50), 0)
    camera(sc, cam, (0.1, 0.5, 1.75), 32, roll=-6, focus=2.4, fstop=2.8)
    return dict(flash=1.0, rain=1.0)


def S03(sc, M, nol, st):        # Rio ties the bag over the side: high angle down onto the boat (Ricks deck shots look down)
    lifeboat(M, st, (0, 0, -0.1), (math.radians(-3), math.radians(4), 0), bags=(True, False))
    ocean(M, nol); cam = (2.9, 0.2, 3.6)
    card('rio_tie', (0.55, 2.2, 0.25), 1.75, cam, nol)
    for nm, P in (('rower_row', (-0.5, 0.2, 0.25)), ('rower_row2', (0.45, -0.9, 0.25)), ('rower_row', (-0.4, -2.0, 0.25))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0.5, 1.9, 0.7), 24, roll=4, focus=3.2, fstop=4)
    return dict(rain=0.7)


def S04(sc, M, nol, st):        # wreck on the rocks, six fishermen, breaker crashing
    wreck(M, st, (0, 30, 0), breaker=1.0); ocean(M, nol); cam = (-4, 6, 3.0)
    for k, (nm, P) in enumerate((('fisher1', (-0.6, 29.6, 2.4)), ('fisher2', (0.3, 29.9, 2.7)), ('fisher3', (1.1, 30.2, 3.0)),
                                ('fisher2', (-1.4, 29.4, 2.2)), ('fisher1', (1.8, 30.4, 3.2)), ('fisher3', (-0.1, 30.6, 3.4)))):
        card(nm, P, 1.4, cam, nol)
    camera(sc, cam, (0.5, 30, 4.0), 40, roll=-3, focus=24, fstop=8)
    return dict(rain=1.0)


def S06(sc, M, nol, st):        # lifeboat captain screaming, pointing at the wreck
    lifeboat(M, st, (0, 0, -0.1), (math.radians(5), 0, 0)); wreck(M, st, (6, 40, 0), breaker=0.6)
    ocean(M, nol); cam = (-0.9, -3.9, 1.85)
    card('skipper_shout', (0.0, -2.4, 0.25), 1.8, cam, nol)
    card('rio_calm', (0.4, 0.4, 0.25), 1.75, cam, nol)
    camera(sc, cam, (0.0, -1.0, 1.6), 30, roll=5, focus=1.8, fstop=2.8)
    return dict(rain=1.0)


def S09(sc, M, nol, st):        # the shiny steam yacht bears down and roars past: huge 3/4 bow view, captain laughing on the bridge
    L, Rr = (1.5, 15, -0.6), (math.radians(2), math.radians(5), math.radians(205)); yacht(M, st, L, Rr)
    lifeboat(M, st, (-2.8, 1.0, -0.1), (math.radians(-6), math.radians(6), math.radians(-15)), oars=False)
    ocean(M, nol); cam = (0.2, -5.5, 1.4)
    card('yacht_laugh', on(L, Rr, ydeck(5.6, 0.0, 2.35)), 2.0, cam, nol)
    card('rio_calm', (-2.4, 1.6, 0.15), 1.75, cam, nol)
    camera(sc, cam, (1.5, 12.0, 6.5), 20, roll=4, focus=17, fstop=11)
    return dict(rain=0.6)

def S13(sc, M, nol, st):        # the first wave spins the yacht sideways and fills it; its captain clings to the bridge
    L, Rr = (0, 20, -1.0), (math.radians(-4), math.radians(24), math.radians(100)); yacht(M, st, L, Rr, sink=1.0, smoke=True)
    for k in range(26): add('ico_sphere', M['foam'], nol, subdivisions=2, radius=0.7 + 0.4 * (k % 3), location=on(L, Rr, (2.6 + 0.5 * math.sin(k), -14 + 1.1 * k, oil_ships.deck_z(-14 + 1.1 * k) + 0.3 + 0.5 * math.sin(k * 1.7))))
    ocean(M, nol, scale=2.0); cam = (-6, -6, 3.0); cp = on(L, Rr, ydeck(5.6, 0.0, 2.35))
    card('yacht_wave', cp, 1.9, cam, nol)
    camera(sc, cam, (cp[0] - 2, cp[1], cp[2] - 0.5), 22, roll=10, focus=(Vector(cp) - Vector(cam)).length, fstop=8)
    return dict(rain=0.7)


def S16(sc, M, nol, st):        # a giant wave wall towers over the lifeboat (Ricks: wall of blue with a white crest)
    for ob in [o for o in bpy.data.objects if (o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('s_')) or (o.type == 'LIGHT' and o.data.energy > 10000)]:
        bpy.data.objects.remove(ob)                                           # no far coast here: its ink lines show through the wave wall
    lifeboat(M, st, (0, 0, -0.1), (math.radians(-10), 0, 0))
    wall, nt, P = nodes_mat('wall'); P.inputs['Roughness'].default_value = 0.15
    g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.25; nz.inputs['Detail'].default_value = 6; nt.links.new(g.outputs['Position'], nz.inputs['Vector'])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.0, 1.0, 0.25); nt.links.new(g.outputs['Position'], mp.inputs['Vector'])
    st_ = nt.nodes.new('ShaderNodeTexNoise'); st_.inputs['Scale'].default_value = 1.2; nt.links.new(mp.outputs[0], st_.inputs['Vector'])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; nt.links.new(sp.outputs['Z'], ad.inputs[0]); ad.inputs[1].default_value = 0.055; nt.links.new(nz.outputs['Fac'], ad.inputs[2])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = 0.3, (0.01, 0.06, 0.3, 1); e[1].position, e[1].color = 1.05, (0.25, 0.7, 1.0, 1); x = e.new(0.75); x.color = (0.05, 0.3, 0.9, 1)
    nt.links.new(ad.outputs[0], r.inputs['Fac'])
    r2 = nt.nodes.new('ShaderNodeValToRGB'); f = r2.color_ramp.elements; f[0].position, f[0].color = 0.62, (0, 0, 0, 1); f[1].position, f[1].color = 0.7, (1, 1, 1, 1)
    nt.links.new(st_.outputs['Fac'], r2.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(r2.outputs['Color'], mx.inputs['Factor']); nt.links.new(r.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (0.85, 0.93, 1.0, 1)
    nt.links.new(mx.outputs[2], P.inputs['Base Color']); nt.links.new(mx.outputs[2], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 0.45
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=16, depth=80, location=(0, 22, 1.5), rotation=(0, math.pi / 2, 0)); w = bpy.context.object; w.data.materials.append(wall); link(w, nol)
    for k in range(60): add('ico_sphere', M['foam'], nol, subdivisions=2, radius=1.2 + 0.5 * (k % 3), location=(-30 + k, 17.5 + 0.8 * math.sin(k * 1.3), 16.8 + 0.7 * math.cos(k * 0.9)))
    ocean(M, nol); cam = (4.0, -11, 0.9)
    for nm, P in (('rower_scared', (-0.4, -1.4, 0.25)), ('rower_scared', (0.45, -0.2, 0.25)), ('rio_calm', (0.0, 1.0, 0.25))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0, 6, 7.5), 20, roll=-4, focus=11, fstop=8)
    return dict(rain=0.7)


def card_pt(name, P, h, cam, u, v):
    """World point of pixel (u, v) (0..1 from the top-left) on a standing card, e.g. Rio's hand."""
    from PIL import Image
    w_, h_ = Image.open(os.path.join(CARDS, name + '.png')).size; asp = w_ / h_
    d = Vector(cam) - Vector(P); rz = math.atan2(d.y, d.x) - math.pi / 2
    x, z = (0.5 - u) * h * asp, (1 - v) * h
    return Vector(P) + Vector((x * math.cos(rz), x * math.sin(rz), z))


def glass_mat(name, col, rough=0.03, film=0.0, rainbow=0.0, silver=0.0):
    m, nt, P = nodes_mat(name); P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = rough
    P.inputs['Metallic'].default_value = 0.0
    if film:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 250; mr.inputs['To Max'].default_value = 900
        nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs[0], P.inputs['Thin Film Thickness'])
        P.inputs['Thin Film IOR'].default_value = 1.5; P.inputs['IOR'].default_value = 1.9
    if rainbow or silver:                                                    # painted sheen: radial rainbow bands / moonlit silver
        tc = nt.nodes.new('ShaderNodeTexCoord'); vl = nt.nodes.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], vl.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 0.12; nt.links.new(vl.outputs['Value'], mu.inputs[0])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.45; nz.inputs['Detail'].default_value = 8; nz.inputs['Distortion'].default_value = 2.5; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(mu.outputs[0], ad.inputs[0]); nt.links.new(nz.outputs['Fac'], ad.inputs[1])
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(ad.outputs[0], fr.inputs[0])
        r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        if rainbow:
            cols = [(0.35, 0.2, 0.05), (0.85, 0.15, 0.5), (0.9, 0.65, 0.08), (0.15, 0.7, 0.3), (0.12, 0.3, 0.95), (0.55, 0.15, 0.8)]
            e[0].position, e[0].color = 0.0, (*cols[0], 1); e[1].position, e[1].color = 1.0, (*cols[0], 1)
            for k, c in enumerate(cols[1:]): x = e.new((k + 1) / len(cols)); x.color = (*c, 1)
        else:
            e[0].position, e[0].color = 0.0, (0.55, 0.62, 0.8, 1); e[1].position, e[1].color = 0.5, (0.92, 0.95, 1.0, 1); x = e.new(1.0); x.color = (0.55, 0.62, 0.8, 1)
        nt.links.new(fr.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Emission Color'])
        P.inputs['Emission Strength'].default_value = rainbow or silver
    return m


def ripple_mat(name, col, strength=0.35, scale=6.0):
    m, nt, P = nodes_mat(name); P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = 0.08
    tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale
    w.inputs['Distortion'].default_value = 6; w.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; nt.links.new(w.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    return m


def S19(sc, M, nol, st):        # the silver trail: low 3/4 from behind, the glassy oil lane leads the eye to the lit lifeboat and the moon beyond
    lifeboat(M, st, (0, 0, -0.1), (math.radians(-3), 0, math.radians(-4)))
    o = ocean(M, nol, lane=(-1.6, 1.6, -150, -3.2))
    for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'moon']: ob.location = (10, 300, 34); ob.scale = (0.8, 0.8, 0.8)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(80), 0, math.radians(185))); s = bpy.context.object.data; s.energy = 2.0; s.color = (0.85, 0.9, 1.0)
    cam = (6.5, -14.0, 6.5)
    for nm, P in (('rio_tie', (0.45, 2.2, 0.25)), ('rower_row', (-0.4, 0.3, 0.25)), ('rower_row2', (0.4, -1.0, 0.25))): card(nm, P, 1.75, cam, nol)
    camera(sc, cam, (-0.4, -3.0, 0.2), 24, roll=-3, focus=13, fstop=8)
    return dict(rain=0.35)


def S20(sc, M, nol, st):        # warm lifeboat house: Rio waist-up by the locker, an oil can close to the lens, lantern glow, window light
    oil_sets.boathouse(st)
    lifeboat(M, st, (-2.2, 9, 1.65), (0, 0, math.radians(8)), bags=(False, False), lantern=False, oars=False)
    win = flat('win_day', (1.0, 0.95, 0.8), 0.2, emit=3.0)
    for x in (-3.0, 3.0):                                                   # two bright windows on the back wall with cross bars
        w = add('cube', win, nol, size=1, location=(x, 14.85, 3.2)); w.scale = (2.0, 0.05, 2.2)
        for sx, sz, dx, dz in ((0.08, 2.3, 0, 0), (2.1, 0.08, 0, 0)): add('cube', M['wood'], st, size=1, location=(x + dx, 14.8, 3.2 + dz)).scale = (sx, 0.08, sz)
        for k in range(3):                                                  # soft light beams from the window
            b = add('cube', flat('beam%d' % k, (1.0, 0.9, 0.7), 0.5, emit=0.12), nol, size=1, location=(x + 0.3 * k, 10.5, 2.0 - 0.2 * k)); b.scale = (0.5, 9.0, 0.05)
            b.rotation_euler = (math.radians(-14), 0, 0); b.visible_shadow = False
    lk = add('cube', M['wood'], st, size=1, location=(1.2, 2.4, 0.55)); lk.scale = (1.8, 0.9, 1.1)
    lid = add('cube', M['wood'], st, size=1, location=(1.2, 2.88, 1.55)); lid.scale = (1.8, 0.08, 0.9); lid.rotation_euler = (math.radians(-20), 0, 0)
    for x in (0.6, 1.2, 1.8): add('cylinder', M['can'], st, vertices=20, radius=0.17, depth=0.45, location=(x, 2.3, 1.32))
    for x in (0.9, 1.5):
        b = add('uv_sphere', M['canvas'], st, radius=0.2, location=(x, 2.5, 1.45), segments=14, ring_count=10); b.scale = (1, 1, 1.3)
    c = add('cylinder', M['can'], st, vertices=24, radius=0.16, depth=0.45, location=(0.55, 0.1, 1.0))       # hero can close to the lens
    add('cylinder', M['iron'], st, vertices=12, radius=0.035, depth=0.22, location=(0.63, 0.1, 1.3), rotation=(0, math.radians(30), 0))
    add('torus', M['iron'], st, major_radius=0.13, minor_radius=0.018, location=(0.55, 0.1, 1.3), rotation=(math.radians(90), 0, 0))
    sh = add('cube', M['wood'], st, size=1, location=(0.55, 0.1, 0.39)); sh.scale = (0.6, 0.5, 0.78)
    bpy.ops.object.light_add(type='AREA', location=(2, -3, 3.2)); A = bpy.context.object; A.data.energy = 220; A.data.size = 4; A.rotation_euler = (math.radians(65), 0, math.radians(20)); A.data.color = (1, 0.9, 0.75)
    l = add('cylinder', M['lamp'], nol, vertices=12, radius=0.13, depth=0.28, location=(-1.4, 2.0, 2.6))
    add('cylinder', M['iron'], st, vertices=8, radius=0.012, depth=1.0, location=(-1.4, 2.0, 3.25))
    bpy.ops.object.light_add(type='POINT', location=(-1.4, 1.8, 2.5)); L = bpy.context.object; L.data.energy = 90; L.data.color = (1, 0.72, 0.4)
    # real set dressing behind Rio: plank wall with seams, shelf of oil cans and lanterns, barrel, life-ring, coiled rope, oilskin coat
    wall = add('cube', oil_sets.m('plank'), st, size=1, location=(0, 4.2, 2.0)); wall.scale = (6.0, 0.12, 4.0)
    for k in range(-14, 15): add('cube', M['varnish'], st, size=1, location=(0.2 * k, 4.13, 2.0)).scale = (0.025, 0.02, 4.0)
    sh2 = add('cube', M['varnish'], st, size=1, location=(-0.6, 4.0, 2.25)); sh2.scale = (2.4, 0.35, 0.06)
    for k, x in enumerate((-1.6, -1.2, -0.8, -0.35, 0.1)):
        if k == 2:
            add('cylinder', M['lamp'], nol, vertices=12, radius=0.09, depth=0.22, location=(x, 3.95, 2.4))
            add('cylinder', M['iron'], st, vertices=12, radius=0.1, depth=0.03, location=(x, 3.95, 2.52))
        else:
            add('cylinder', M['can'], st, vertices=16, radius=0.11 - 0.015 * (k % 2), depth=0.3 + 0.06 * (k % 2), location=(x, 3.95, 2.43 + 0.03 * (k % 2)))
    bpy.ops.object.light_add(type='POINT', location=(-0.8, 3.7, 2.45)); Lq = bpy.context.object; Lq.data.energy = 25; Lq.data.color = (1, 0.75, 0.4)
    add('cylinder', M['varnish'], st, vertices=20, radius=0.38, depth=0.9, location=(-2.0, 3.4, 0.45))
    for z in (0.15, 0.75): add('torus', M['iron'], st, major_radius=0.385, minor_radius=0.02, location=(-2.0, 3.4, z))
    for j in range(5): add('torus', M['rope'], st, major_radius=0.3 - 0.04 * j, minor_radius=0.045, location=(-2.0, 3.4, 0.95 + 0.07 * j))
    add('torus', M['white'], st, major_radius=0.34, minor_radius=0.09, location=(0.55, 4.05, 1.25), rotation=(math.radians(90), 0, 0))
    for k in range(4):
        a_ = k * math.pi / 2 + math.pi / 4; band = add('cube', M['red'], st, size=1, location=(0.55 + 0.34 * math.cos(a_), 4.04, 1.25 + 0.34 * math.sin(a_)))
        band.scale = (0.1, 0.2, 0.2); band.rotation_euler = (0, -a_, 0)
    coat = add('cube', flat('oilskin', (0.95, 0.75, 0.1), 0.25), st, size=1, location=(-0.9, 4.05, 1.25)); coat.scale = (0.55, 0.08, 0.95)
    add('cylinder', M['iron'], st, vertices=8, radius=0.02, depth=0.15, location=(-0.9, 4.0, 1.78), rotation=(math.radians(90), 0, 0))
    cam = (-0.75, -1.2, 1.45); card('rio_point', (-0.5, 1.4, 0.0), 1.75, cam, nol)
    camera(sc, cam, (-0.15, 2.0, 1.3), 30, roll=2, focus=2.6, fstop=2.8)
    return dict()


def grass_mat():
    """Real-looking lawn: big soft light/dark patches + fine speckle, no mowing stripes."""
    m, nt, P = nodes_mat('lawn'); P.inputs['Roughness'].default_value = 0.85
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.06; n1.inputs['Detail'].default_value = 4; nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[0].color = 0.35, (0.1, 0.27, 0.04, 1); e[1].position, e[1].color = 0.68, (0.34, 0.56, 0.1, 1)
    nt.links.new(n1.outputs['Fac'], r.inputs['Fac'])
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9.0; nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    nt.links.new(r.outputs['Color'], mx.inputs[6]); nt.links.new(n2.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], P.inputs['Base Color'])
    return m


def grass_tufts(nol, cx, cy, r0, r1, count, mat_lawn):
    """3D grass: thousands of instanced blade tufts on a ring round the pond (no ink lines), plus scattered daisies."""
    bm = bmesh.new(); n = 64
    for rr in (r0, r1):
        for k in range(n): a = k / n * 2 * math.pi; bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), 0.01))
    bm.verts.ensure_lookup_table(); V = bm.verts
    for k in range(n):
        f = bm.faces.new((V[k], V[(k + 1) % n], V[n + (k + 1) % n], V[n + k])); f.normal_update()
        if f.normal.z < 0: f.normal_flip()
    em = obj_from_bm('grass_em', bm, mat_lawn); link(em, nol)
    def scatter(name, obj, cnt, size, rnd):
        ps = em.modifiers.new(name, 'PARTICLE_SYSTEM').particle_system; st_ = ps.settings
        st_.type = 'HAIR'; st_.count = cnt; st_.hair_length = 1.0; st_.render_type = 'OBJECT'; st_.instance_object = obj
        st_.particle_size = size; st_.size_random = rnd; st_.use_rotations = True; st_.rotation_mode = 'NOR'; st_.phase_factor_random = 2.0
        st_.use_advanced_hair = True; st_.use_emit_random = True; ps.seed = len(name)
    # grass = hair strands: Cycles renders them as thin tapered blades and Freestyle ignores them (mesh tufts blew the memory)
    gm, nt, P = nodes_mat('grass_hair'); P.inputs['Roughness'].default_value = 0.6
    hi = nt.nodes.new('ShaderNodeHairInfo'); rr = nt.nodes.new('ShaderNodeValToRGB'); e = rr.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.05, 0.16, 0.02, 1); e[1].position, e[1].color = 1.0, (0.55, 0.68, 0.18, 1); x_ = e.new(0.55); x_.color = (0.2, 0.45, 0.07, 1)
    nt.links.new(hi.outputs['Intercept'], rr.inputs['Fac'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.15; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mxx = nt.nodes.new('ShaderNodeMix'); mxx.data_type = 'RGBA'; mxx.blend_type = 'MULTIPLY'; mxx.inputs['Factor'].default_value = 0.4
    nt.links.new(rr.outputs['Color'], mxx.inputs[6]); nt.links.new(nz.outputs['Color'], mxx.inputs[7]); rnd = nt.nodes.new('ShaderNodeValToRGB'); f_ = rnd.color_ramp.elements                     # per-strand shade: some dark, some sun-bleached
    f_[0].position, f_[0].color = 0.0, (0.55, 0.6, 0.5, 1); f_[1].position, f_[1].color = 1.0, (1.5, 1.35, 0.9, 1)
    nt.links.new(hi.outputs['Random'], rnd.inputs['Fac'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
    nt.links.new(mxx.outputs[2], m2.inputs[6]); nt.links.new(rnd.outputs['Color'], m2.inputs[7]); nt.links.new(m2.outputs[2], P.inputs['Base Color'])
    em.data.materials.append(gm)
    ps = em.modifiers.new('grass', 'PARTICLE_SYSTEM').particle_system; g_ = ps.settings
    g_.type = 'HAIR'; g_.count = count; g_.hair_length = 0.12; g_.render_type = 'PATH'; g_.material_slot = 'grass_hair'
    g_.use_advanced_hair = True; g_.factor_random = 0.12; g_.normal_factor = 1.0; g_.use_emit_random = True
    g_.child_type = 'INTERPOLATED'; g_.rendered_child_count = 10; g_.child_percent = 1; g_.child_radius = 0.12; g_.child_length = 1.0; g_.child_length_threshold = 0.4
    g_.roughness_1 = 0.01; g_.roughness_endpoint = 0.06; g_.roughness_2 = 0.015; g_.render_step = 2; g_.display_step = 1
    g_.radius_scale = 0.02; g_.root_radius = 1.0; g_.tip_radius = 0.0; g_.use_close_tip = True; ps.seed = 3
    g_.hair_length = 0.3                                                       # set last: other settings reset it to 4 m
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.05)
    for vv in bm.verts: vv.co.z += 0.12
    dz = obj_from_bm('daisy', bm, flat('daisy', (0.98, 0.97, 0.9), 0.6)); link(dz, nol); dz.location = (0, 0, -60)
    scatter('daisies', dz, count // 25, 1.0, 0.4)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.05)
    for vv in bm.verts: vv.co.z += 0.12
    bt = obj_from_bm('buttercup', bm, flat('buttercup', (1.0, 0.82, 0.12), 0.6)); link(bt, nol); bt.location = (0, 0, -60)
    scatter('buttercups', bt, count // 30, 1.0, 0.4)
    em.show_instancer_for_render = True


def pond_set(M, st, nol, slick=0.0):
    lawn = grass_mat()
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(lawn); link(g, st)
    grass_tufts(nol, 0, 12, 13.9, 30, 40000, lawn)
    add('cylinder', ripple_mat('pond_r', (0.05, 0.25, 0.4), strength=0.9, scale=3.0), nol, vertices=96, radius=10, depth=0.1, location=(0, 12, 0.02))
    add('torus', M['stone'], st, major_radius=10.1, minor_radius=0.3, location=(0, 12, 0.05))
    if slick:                                                                # glassy patch with a thin-film rainbow sheen
        bm = bmesh.new(); ring = []
        for k in range(72):
            a = k / 72 * 2 * math.pi; r = 9.2 * slick * (1 + 0.06 * math.sin(3 * a) + 0.04 * math.cos(5 * a))
            ring.append(bm.verts.new((r * math.cos(a), 12 - 2.5 + r * math.sin(a) * 0.98 + 2.5 * (1 - slick), 0.08)))
        bm.faces.new(ring); s = obj_from_bm('slick', bm, glass_mat('slick_film', (0.06, 0.05, 0.025), rough=0.0, film=1.0, rainbow=0.13)); link(s, nol)
    for x, y, s in ((-13, 22, 1.2), (12, 24, 1.0), (-8, 34, 1.4), (16, 8, 0.9), (-17, 8, 1.1), (4, 38, 1.3)):
        add('cylinder', M['bark'], st, vertices=8, radius=0.3 * s, depth=4 * s, location=(x, y, 2 * s))
        for k in range(7):
            a = k / 7 * 2 * math.pi
            add('ico_sphere', M['leaf'], st, subdivisions=2, radius=1.6 * s, location=(x + 1.3 * s * math.cos(a), y + 1.3 * s * math.sin(a), 5 * s + 0.6 * math.sin(3 * a)))
        add('ico_sphere', M['leaf'], st, subdivisions=2, radius=2.0 * s, location=(x, y, 6.2 * s))
    oil_sets.park(st, 0, 12, 10)


def S22(sc, M, nol, st):        # macro: Rio waist-up at the pond edge tips ONE spoon of oil; the golden drop falls toward the lens-side water
    pond_set(M, st, nol)
    cam = (0.55, 0.0, 1.0); P = (0.0, 2.2, 0.05)
    card('rio_spoon', P, 1.75, cam, nol)
    hand = card_pt('rio_spoon', P, 1.75, cam, 0.875, 0.545)
    sp = add('uv_sphere', M['gold'], st, radius=0.12, location=tuple(hand + Vector((0.1, -0.02, -0.02))), segments=16, ring_count=10); sp.scale = (1.25, 1, 0.42)
    add('cylinder', M['gold'], st, vertices=8, radius=0.025, depth=0.4, location=tuple(hand + Vector((0.0, -0.03, 0.0))), rotation=(0, math.radians(80), 0))
    for k, dz in enumerate((0.16, 0.38)):
        add('uv_sphere', M['oil'], nol, radius=0.055 - 0.01 * k, location=tuple(hand + Vector((0.16, -0.03, -dz - 0.05))), segments=12, ring_count=8).scale.z = 1.4
    for k in range(3):                                                       # ripple rings where the drop lands
        add('torus', flat('rip%d' % k, (0.9, 0.95, 1.0), 0.2, emit=0.4), nol, major_radius=0.12 + 0.14 * k, minor_radius=0.008, location=(hand.x + 0.16, hand.y, 0.09))
    for k in range(9):                                                       # reeds close to the lens (foreground layer)
        add('cone', M['leaf'], nol, vertices=5, radius1=0.02, depth=0.7 + 0.15 * (k % 3), location=(-0.55 + 0.05 * k, 0.9, 0.3), rotation=(math.radians(8 * (k - 4)), math.radians(6 * (k % 3)), 0))
    camera(sc, cam, (0.25, 2.2, 1.0), 30, roll=-2, focus=2.25, fstop=2.8)
    return dict()


def S23(sc, M, nol, st):        # the patch races across the whole pond: smooth rainbow film vs. wind-rippled water, ducks bob, Rio small at the edge
    pond_set(M, st, nol, slick=0.92); cam = (-13.0, -4.0, 8.5)
    card('rio_spoon', (-6.6, 3.6, 0.0), 1.9, cam, nol)
    camera(sc, cam, (-1.0, 10.0, 0.0), 28, roll=-3, focus=16, fstop=11)
    return dict()


def S28(sc, M, nol, st):        # they row up the shiny trail, waves roll underneath
    lifeboat(M, st, (0, 0, 0.55), (math.radians(-6), math.radians(3), 0))
    ocean(M, nol, lane=(-2.4, 2.4, -60, 60)); cam = (5.5, -3.5, 2.6)
    card('rio_calm', (0.3, 2.6, 0.8), 1.75, cam, nol)
    for nm, P in (('rower_row', (-0.4, 1.0, 0.8)), ('rower_row2', (0.4, -0.2, 0.8)), ('rower_row', (-0.3, -1.4, 0.8)), ('rower_row2', (0.3, -2.6, 0.8))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0, 1.0, 1.2), 24, roll=-3, focus=6, fstop=5.6)
    return dict(rain=0.5)


def S29(sc, M, nol, st):        # they pull the last fisherman in; crew cheers; storm easing
    lifeboat(M, st, (0, 0, -0.1), (math.radians(4), 0, 0)); wreck(M, st, (6, 14, 0))
    ocean(M, nol, scale=1.6); cam = (2.8, -3.6, 1.9)
    card('rio_pull', (0.5, 1.4, 0.25), 1.75, cam, nol); card('fisher2_swim', (1.35, 1.75, -0.05), 0.78, cam, nol)            # in the sea up to his chest, being hauled in
    for k in range(3): add('torus', M['foam'], nol, major_radius=0.32 + 0.18 * k, minor_radius=0.05 - 0.012 * k, location=(1.35, 1.75, 0.02 - 0.03 * k))
    for nm, P in (('rower_cheer', (-0.4, 0.0, 0.25)), ('fisher1', (0.3, -1.0, 0.25)), ('rower_cheer', (-0.3, -2.0, 0.25))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0.4, 0.6, 1.3), 26, roll=3, focus=4, fstop=4)
    return dict(rain=0.3)


def S33(sc, M, nol, st):        # dawn: the soaked yacht captain on the half-sunk yacht's raised bow asks for a spare bag; Rio deadpan in front
    from mathutils import Euler
    Rr = (math.radians(-9), math.radians(10), math.radians(150)); X = Vector((3.0, 11.0, 0.8))
    L = tuple(X - Euler(Rr).to_matrix() @ Vector(ydeck(13.0))); yacht(M, st, L, Rr, smoke=False, lit=False)
    lifeboat(M, st, (-0.3, -4.6, -0.1), (0, 0, math.radians(4)), lantern=False, oars=False, bags=(False, False))
    ocean(M, nol, scale=0.8, day=True); cam = (-0.4, -6.0, 1.75)
    card('yacht_ask', tuple(X), 2.7, cam, nol)
    card('rio_calm', (-0.35, -3.5, 0.25), 1.75, cam, nol)
    camera(sc, cam, (0.9, 6.0, 2.4), 28, focus=2.6, fstop=4)
    return dict()


SHOTS = {'01_hook': (S01, 'storm', 1.2), '03_tie_bag': (S03, 'storm', 1.0), '04_wreck': (S04, 'storm', 1.0), '06_captain': (S06, 'storm', 1.0),
         '09_yacht': (S09, 'storm', 1.0), '13_yacht_spins': (S13, 'storm', 1.0), '16_big_wave': (S16, 'storm', 0.8), '19_silver_trail': (S19, 'storm', 1.0),
         '20_locker_day': (S20, 'day', 1.0), '22_pond_spoon': (S22, 'day', 1.0), '23_pond_wide': (S23, 'day', 1.0), '28_row_trail': (S28, 'storm', 1.0),
         '29_rescue': (S29, 'storm', 1.1), '33_end': (S33, 'dawn', 1.0)}



# ------------------------------------------------------------------ post: rain, lightning, grade
def post(path, fx, kind):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path).convert('RGB'); w, h = im.size
    if fx.get('flash'):                                                                  # lightning bolt + white flash (bright first frame)
        ov = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ov); r = np.random.default_rng(4); x, y = w * 0.78, 0
        pts = [(x, y)]
        while y < h * 0.42: x += r.normal(0, w * 0.03); y += r.uniform(h * 0.02, h * 0.05); pts.append((x, y))
        d.line(pts, fill=255, width=max(3, w // 140)); glow = ov.filter(ImageFilter.GaussianBlur(w // 40))
        a = np.asarray(im).astype(np.float32) / 255; a = a * 1.12 + 0.03
        a = a + np.asarray(ov, np.float32)[..., None] / 255 + np.asarray(glow, np.float32)[..., None] / 255 * np.array([0.5, 0.6, 1.0]) * 1.5
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if fx.get('rain'):
        ov = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ov); r = np.random.default_rng(9)
        for _ in range(int(500 * fx['rain'])):
            x, y = r.uniform(0, w), r.uniform(0, h); L = r.uniform(h * 0.015, h * 0.05)
            d.line([(x, y), (x + L * 0.12, y + L)], fill=int(r.uniform(40, 110)), width=1)
        a = np.asarray(im).astype(np.float32); o = np.asarray(ov, np.float32)[..., None] / 255
        im = Image.fromarray(np.clip(a * (1 - o) + 225 * o, 0, 255).astype(np.uint8))
    if fx.get('dark'):
        im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - fx['dark'])).astype(np.uint8))
    a = np.asarray(im).astype(np.float32) / 255; lum = a.mean(2, keepdims=True)                       # bloom on light sources
    hi = Image.fromarray((np.clip((lum - 0.82) / 0.18, 0, 1) * a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.size[0] // 45))
    a = np.clip(a + np.asarray(hi, np.float32) / 255 * 0.55, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8))
    im.save(path); postgrade(path)


def render(sc, out, res, samples):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]; os.makedirs(out, exist_ok=True)
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 12
    names = [x for x in a[1:] if not x.startswith('--') and x not in (str(res[0]) + 'x' + str(res[1]), str(smp))] or list(SHOTS)
    for n in names:
        fn, kind, ws = SHOTS[n]; sc, M, nol, st = base(kind, ws); fx = fn(sc, M, nol, st)
        p = os.path.join(out, n + '.png'); t = render(sc, p, res, smp); post(p, fx, kind); print(n, round(t, 1), 's', flush=True)

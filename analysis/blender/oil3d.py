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
        oar=flat('oar', (0.75, 0.55, 0.3), 0.5), canvas=flat('canvas', (0.85, 0.72, 0.48), 0.85, emit=0.25), rope=flat('rope', (0.32, 0.22, 0.12), 0.9),
        oil=flat('oil', (0.95, 0.78, 0.3), 0.1, emit=0.6), iron=flat('iron', (0.04, 0.04, 0.05), 0.4, metal=0.5),
        lamp=flat('lamp', (1.0, 0.8, 0.35), 0.3, emit=6.0), gold=flat('gold', (0.85, 0.6, 0.12), 0.25, metal=0.9),
        varnish=flat('varnish', (0.42, 0.2, 0.07), 0.25), buff=flat('buff', (0.85, 0.66, 0.35), 0.5), black=flat('black', (0.02, 0.02, 0.03), 0.5),
        port=flat('port', (1.0, 0.75, 0.35), 0.3, emit=4.0), smoke=flat('smoke', (0.08, 0.08, 0.1), 0.95),
        rock=flat('rock', (0.12, 0.12, 0.15), 0.9), foam=flat('foam', (0.9, 0.93, 1.0), 0.6, emit=0.15),
        wreck=flat('wreck', (0.5, 0.18, 0.12), 0.7), sail=flat('sail', (0.82, 0.78, 0.68), 0.9),
        slick=flat('slick', (0.55, 0.78, 0.95), 0.02, emit=0.12, metal=0.5), lane=flat('lane', (0.72, 0.84, 1.0), 0.02, emit=0.45, metal=0.8), moon=flat('moon', (1.0, 0.97, 0.88), 0.5, emit=12.0),
        grass=ramp_mat('grass', 'Object', 'X', [(0.0, (0.2, 0.42, 0.08)), (0.5, (0.28, 0.55, 0.1))], scale=0.6, noise=0.5, rough=0.9),
        pond=flat('pond', (0.1, 0.35, 0.5), 0.08), leaf=flat('leaf', (0.16, 0.5, 0.12), 0.8), bark=flat('bark', (0.3, 0.18, 0.08), 0.9),
        path=flat('path', (0.62, 0.52, 0.38), 0.9), can=flat('can', (0.2, 0.42, 0.3), 0.4, metal=0.4), shed=flat('shed', (0.55, 0.32, 0.18), 0.8),
        roof=flat('roof', (0.45, 0.12, 0.1), 0.8), stone=flat('stone', (0.6, 0.58, 0.55), 0.9))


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
    if oars:
        for sg in (-1, 1):
            for y in (-1.6, 0.0, 1.6):
                w = 1.15 * math.sin(math.pi * (y + 3.5) / 7.0) ** 0.7
                o = add('cylinder', M['oar'], coll, vertices=8, radius=0.04, depth=3.6, location=(sg * (w + 0.9), y + 0.2, 0.55), rotation=(0, math.radians(sg * 72), math.radians(8 * sg)))
                objs.append(o)
                objs.append(add('cube', M['oar'], coll, size=1, location=(sg * (w + 2.45), y + 0.2, 0.05))); objs[-1].scale = (0.5, 0.05, 0.16); objs[-1].rotation_euler = (0, math.radians(sg * 18), 0)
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


def yacht(M, coll, loc, rot, sink=0.0, smoke=True):
    objs = hull(M, coll, 26.0, 2.6, 1.6, 2.0, [(-1.6, -0.6, M['black']), (-0.6, 1.25, M['white']), (1.25, 1.45, M['gold']), (1.45, 2.0, M['white'])], 'yacht', deck=1.7)
    d = add('cube', M['varnish'], coll, size=1, location=(0, -1.0, 2.6)); d.scale = (3.0, 9.0, 1.8); objs.append(d)
    for y in range(-5, 4, 1):
        for sg in (-1, 1): objs.append(add('cylinder', M['port'], coll, vertices=12, radius=0.22, depth=0.05, location=(sg * 1.51, y, 2.7), rotation=(0, math.pi / 2, 0)))
    f = add('cylinder', M['buff'], coll, vertices=20, radius=0.75, depth=5.0, location=(0, 0.5, 5.4), rotation=(math.radians(-8), 0, 0)); objs.append(f)
    objs.append(add('cylinder', M['black'], coll, vertices=20, radius=0.78, depth=0.6, location=(0, 0.85, 7.7), rotation=(math.radians(-8), 0, 0)))
    for y in (-9.0, 8.0): objs.append(add('cylinder', M['varnish'], coll, vertices=8, radius=0.12, depth=12, location=(0, y, 7.5)))
    objs.append(rope([(0, -9, 13.4), (0, 8, 13.4)], 0.03, M['rope'])); link(objs[-1], coll)
    for k in range(9 if smoke else 0):                                                  # smoke puffs streaming back
        objs.append(add('ico_sphere', M['smoke'], coll, subdivisions=2, radius=0.9 + 0.35 * k, location=(0.3 * k, 1.5 - 2.2 * k, 8.6 + 0.7 * k)))
    if sink:
        for k in range(10): objs.append(add('ico_sphere', M['foam'], coll, subdivisions=2, radius=0.5 + 0.2 * (k % 3), location=(1.8 * math.cos(k), -6 + 1.4 * k, 0.6)))
    return parent_all(objs, 'yacht_rig', loc, rot)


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
    oc = o.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.size = 1; oc.spatial_size = 60; oc.repeat_x = 8; oc.repeat_y = 8
    oc.resolution = 12; oc.wave_scale = scale; oc.choppiness = choppy; oc.wind_velocity = 14; oc.time = 5.0; oc.use_foam = True; oc.foam_layer_name = 'foam'
    o.location = (-240, -120, z); m = flat('sea', (0.02, 0.12, 0.35), 0.18); o.data.materials.append(m); bpy.ops.object.shade_smooth(); link(o, coll)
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
    if lane:                                                                             # glassy oil lane lying over the waves
        x0, x1, y0, y1 = lane
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z + scale * 0.45)); s = bpy.context.object
        s.scale = (x1 - x0, y1 - y0, 1); s.data.materials.append(M['lane']); link(s, coll)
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
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(150))); s = bpy.context.object.data; s.energy = 3.2; s.color = (0.7, 0.8, 1.0); s.angle = math.radians(3)
        add('uv_sphere', M['moon'], nol, radius=14, location=(-120, 420, 150))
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


def S09(sc, M, nol, st):        # the shiny steam yacht cuts right past: whole ship side-on, lifeboat small in front
    L, Rr = (6, 34, 0.0), (0, 0, math.radians(-78)); yacht(M, st, L, Rr)
    lifeboat(M, st, (-1.2, 4, -0.1), (math.radians(-6), math.radians(6), math.radians(20)))
    ocean(M, nol); cam = (-3.0, -5.0, 2.4)
    card('yacht_laugh', on(L, Rr, (1.2, 6.0, 1.7)), 1.8, cam, nol)
    card('rio_calm', (-1.0, 4.6, 0.15), 1.75, cam, nol); card('rower_scared', (-1.5, 3.2, 0.15), 1.65, cam, nol)
    camera(sc, cam, (3.0, 30.0, 4.5), 24, roll=-4, focus=9, fstop=8)
    return dict(rain=0.7)


def S13(sc, M, nol, st):        # first wave spins the yacht sideways and fills it; its captain waves for help
    L, Rr = (0, 30, -0.9), (math.radians(-8), math.radians(22), math.radians(125)); yacht(M, st, L, Rr, sink=1.0, smoke=False)
    for k in range(18): add('ico_sphere', M['foam'], nol, subdivisions=2, radius=0.6 + 0.3 * (k % 3), location=on(L, Rr, (1.8, -9 + k, 2.2 + 0.4 * math.sin(k))))
    ocean(M, nol, scale=2.0); cam = (-16, 4, 4.5); cp = on(L, Rr, (0.0, 10.5, 1.7))
    card('yacht_wave', cp, 1.9, cam, nol)
    camera(sc, cam, (cp[0] + 1.0, cp[1], cp[2] + 0.8), 36, roll=9, focus=(Vector(cp) - Vector(cam)).length, fstop=8)
    return dict(rain=0.7)

def S16(sc, M, nol, st):        # a giant wave wall towers over the lifeboat (Ricks: wall of blue with a white crest)
    lifeboat(M, st, (0, 0, -0.1), (math.radians(-10), 0, 0))
    wall = flat('wall', (0.05, 0.28, 0.95), 0.2, emit=0.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=14, depth=80, location=(0, 22, -3), rotation=(0, math.pi / 2, 0)); w = bpy.context.object; w.data.materials.append(wall); link(w, nol)
    for k in range(60): add('ico_sphere', M['foam'], nol, subdivisions=2, radius=1.2 + 0.5 * (k % 3), location=(-30 + k, 19.0 + 0.8 * math.sin(k * 1.3), 10.6 + 0.7 * math.cos(k * 0.9)))
    for k in range(25): add('cube', M['foam'], nol, size=1, location=(-12 + k, 9.6 + 0.4 * math.sin(k), 4 + 3 * math.sin(k * 0.7))).scale = (0.15, 0.1, 2.5)
    ocean(M, nol); cam = (5.5, -13, 2.0)
    for nm, P in (('rower_scared', (-0.4, -1.4, 0.25)), ('rower_scared', (0.45, -0.2, 0.25)), ('rio_calm', (0.0, 1.0, 0.25))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0, 6, 6.0), 22, roll=-4, focus=13, fstop=8)
    return dict(rain=0.7)


def S19(sc, M, nol, st):        # high wide: a glowing silver trail of oil behind the lifeboat across the dark sea
    lifeboat(M, st, (0, 0, -0.1), (0, 0, 0))
    ocean(M, nol, lane=(-1.6, 1.6, -120, -3.0)); cam = (-6, -26, 13)
    card('rio_tie', (1.0, 2.0, 0.25), 1.75, cam, nol); card('rower_row', (-0.4, 0.0, 0.25), 1.65, cam, nol); card('rower_row2', (0.4, -1.4, 0.25), 1.65, cam, nol)
    camera(sc, cam, (0, 0, 0), 30, focus=29, fstop=11)
    return dict(rain=0.5)


def S20(sc, M, nol, st):        # bright day: lifeboat shed, Rio opens the locker of oil cans and bags
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(M['stone']); link(g, st)
    sh = add('cube', M['shed'], st, size=1, location=(0, 8, 3)); sh.scale = (14, 0.4, 6)
    add('cube', M['roof'], st, size=1, location=(0, 6.5, 6.4)).scale = (15, 3.5, 0.3)
    lifeboat(M, st, (-5, 3, 0.8), (0, 0, math.radians(90)), bags=(False, False), lantern=False, oars=False)
    lk = add('cube', M['wood'], st, size=1, location=(1.4, 1.5, 0.6)); lk.scale = (1.6, 0.9, 1.2)
    lid = add('cube', M['wood'], st, size=1, location=(1.4, 1.95, 1.65)); lid.scale = (1.6, 0.08, 0.9); lid.rotation_euler = (math.radians(-20), 0, 0)
    for x in (0.9, 1.4, 1.9): add('cylinder', M['can'], st, vertices=16, radius=0.17, depth=0.45, location=(x, 1.4, 1.35))
    for x in (1.1, 1.7):
        b = add('uv_sphere', M['canvas'], st, radius=0.2, location=(x, 1.6, 1.5), segments=14, ring_count=10); b.scale = (1, 1, 1.3)
    cam = (-0.4, -3.2, 1.5); card('rio_point', (0.0, 0.9, 0.0), 1.75, cam, nol)
    camera(sc, cam, (0.6, 1.0, 1.1), 30, focus=4, fstop=4)
    return dict()


def pond_set(M, st, nol, slick=0.0):
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(M['grass']); link(g, st)
    p = add('cylinder', M['pond'], nol, vertices=64, radius=10, depth=0.1, location=(0, 12, 0.02))
    add('torus', M['stone'], st, major_radius=10.1, minor_radius=0.25, location=(0, 12, 0.05))
    if slick:
        add('cylinder', M['slick'], nol, vertices=64, radius=9.4 * slick, depth=0.1, location=(0, 12, 0.05))
        for k, c in enumerate(((1, 0.3, 0.6), (1, 0.85, 0.2), (0.3, 1, 0.5), (0.3, 0.6, 1), (0.8, 0.3, 1))):
            add('torus', flat('rb%d' % k, c, 0.1, emit=1.5), nol, major_radius=9.4 * slick * (0.35 + 0.15 * k), minor_radius=0.22, location=(0, 12, 0.11))
    for x, y, s in ((-13, 20, 1.2), (12, 24, 1.0), (-8, 34, 1.4), (16, 8, 0.9), (-17, 8, 1.1), (4, 38, 1.3)):
        add('cylinder', M['bark'], st, vertices=8, radius=0.3 * s, depth=4 * s, location=(x, y, 2 * s))
        for k in range(7):
            a = k / 7 * 2 * math.pi
            add('ico_sphere', M['leaf'], st, subdivisions=2, radius=1.6 * s, location=(x + 1.3 * s * math.cos(a), y + 1.3 * s * math.sin(a), 5 * s + 0.6 * math.sin(3 * a)))
        add('ico_sphere', M['leaf'], st, subdivisions=2, radius=2.0 * s, location=(x, y, 6.2 * s))
    for k in range(-8, 9): add('cube', M['path'], st, size=1, location=(k * 0.75, 0.2, 0.01)).scale = (0.7, 0.6, 0.02)


def S22(sc, M, nol, st):        # one spoonful on a sunny pond
    pond_set(M, st, nol); cam = (0.4, -2.8, 1.7)
    card('rio_spoon', (0.0, 1.4, 0.0), 1.75, cam, nol)
    sp = add('uv_sphere', M['gold'], st, radius=0.08, location=(0.62, 1.2, 1.15), segments=12, ring_count=8); sp.scale = (1, 1, 0.4)
    add('cylinder', M['gold'], st, vertices=8, radius=0.012, depth=0.35, location=(0.48, 1.2, 1.2), rotation=(0, math.radians(70), 0))
    camera(sc, cam, (0.3, 3.0, 1.0), 28, focus=4.3, fstop=4)
    return dict()


def S23(sc, M, nol, st):        # the smooth patch races over the whole pond (very wide, from above)
    pond_set(M, st, nol, slick=1.0); cam = (0.0, -6.0, 26.0)
    card('rio_spoon', (0.0, 1.0, 0.0), 1.75, cam, nol)
    camera(sc, cam, (0, 12, 0), 26, focus=28, fstop=11)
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
    card('rio_pull', (0.5, 1.4, 0.25), 1.75, cam, nol); card('fisher2', (1.3, 1.7, 0.0), 1.55, cam, nol)
    for nm, P in (('rower_cheer', (-0.4, 0.0, 0.25)), ('fisher1', (0.3, -1.0, 0.25)), ('rower_cheer', (-0.3, -2.0, 0.25))): card(nm, P, 1.65, cam, nol)
    camera(sc, cam, (0.4, 0.6, 1.3), 26, roll=3, focus=4, fstop=4)
    return dict(rain=0.3)


def S33(sc, M, nol, st):        # dawn: soaked yacht captain on the half-sunk yacht's raised bow asks for a spare bag; Rio deadpan in front
    from mathutils import Euler
    X = Vector((2.6, 10.0, 0.9)); Rr = (math.radians(-12), math.radians(8), math.radians(160))
    L = tuple(X - Euler(Rr).to_matrix() @ Vector((0.0, 10.0, 1.7))); yacht(M, st, L, Rr, smoke=False)
    lifeboat(M, st, (-1.0, -5.8, -0.1), (0, 0, math.radians(4)), lantern=False)
    ocean(M, nol, scale=0.8, day=True); cam = (-0.4, -6.0, 1.75)
    card('yacht_ask', tuple(X), 2.1, cam, nol)
    card('rio_calm', (-0.75, -3.5, 0.25), 1.75, cam, nol)
    camera(sc, cam, (0.5, 6.0, 1.5), 28, focus=2.6, fstop=4)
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

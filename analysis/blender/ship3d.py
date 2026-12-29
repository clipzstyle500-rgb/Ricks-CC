"""Real-3D ship-deck test shot in the hits' style (our own set + characters, no words):
3D geometry with black cartoon outlines (Freestyle), saturated toon-ish materials, stormy navy sky fading to a glowing horizon,
3D ocean waves, flat 2D characters standing in the 3D world.
    python ship3d.py OUT.png [--res 1080x1920] [--samples 24]
Blender axes: x right, y forward (bow direction), z up. Deck at z = 0.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes['Principled BSDF']


def flat(name, col, rough=0.55, emit=0.0, metal=0.0):
    m, nt, P = nodes_mat(name); P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = rough
    P.inputs['Metallic'].default_value = metal
    if emit: P.inputs['Emission Color'].default_value = (*col, 1); P.inputs['Emission Strength'].default_value = emit
    return m


def ramp_mat(name, coord, axis, stops, rough=0.5, scale=1.0, constant=True, bump=0.0, noise=0.0, offset=0.0, wrap=True):
    """Colour bands along an object axis (hull stripes, sail stripes, planks)."""
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs[coord], sep.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = scale; nt.links.new(sep.outputs[axis], mul.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.inputs[1].default_value = offset; nt.links.new(mul.outputs[0], ad.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT' if wrap else 'ADD'; nt.links.new(ad.outputs[0], fr.inputs[0])
    if not wrap: fr.inputs[1].default_value = 0.0
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT' if constant else 'LINEAR'
    els = r.color_ramp.elements; els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1); els[1].position, els[1].color = stops[1][0], (*stops[1][1], 1)
    for pos, col in stops[2:]: e = els.new(pos); e.color = (*col, 1)
    nt.links.new(fr.outputs[0], r.inputs['Fac'])
    out = r.outputs['Color']
    if noise:
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 30; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = noise
        nt.links.new(out, mx.inputs[6]); nt.links.new(nz.outputs['Color'], mx.inputs[7]); out = mx.outputs[2]
    nt.links.new(out, P.inputs['Base Color'])
    if bump:
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; nt.links.new(r.outputs['Color'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    return m


def obj_from_bm(name, bm, m, smooth=False, coll=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me)
    (coll or bpy.context.collection).objects.link(o); o.data.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def hull_outline(n=44, L=9.0, B=2.6):
    """Half-breadth of the deck at y (0 = midship, y = L at the bow tip): full width aft, curving to a point at the bow."""
    pts = []
    for i in range(n + 1):
        y = -24.0 + (L + 24.0) * i / n; t = max(0.0, y / L); w = B * math.cos(t * math.pi / 2) ** 0.7 if y > 0 else B
        pts.append((y, max(w, 0.02)))
    return pts


def ship(M):
    O = hull_outline()
    # deck (planks run along y)
    bm = bmesh.new(); left = [bm.verts.new((-w, y, 0)) for y, w in O]; right = [bm.verts.new((w, y, 0)) for y, w in O]
    for i in range(len(O) - 1): bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
    obj_from_bm('deck', bm, M['deck'])
    # bulwarks: inner wall (teal panels), cap rail (wood), outer hull (stripes), all along both sides and meeting at the bow
    def wall(sign, off, z0, z1, m, name):
        bm = bmesh.new(); lo = [bm.verts.new((sign * (w + off), y, z0)) for y, w in O]; hi = [bm.verts.new((sign * (w + off), y, z1)) for y, w in O]
        for i in range(len(O) - 1):
            f = bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i])) if sign > 0 else bm.faces.new((lo[i], hi[i], hi[i + 1], lo[i + 1]))
        return obj_from_bm(name, bm, m, smooth=True)
    for sgn in (-1, 1):
        wall(sgn, 0.0, 0.0, 1.05, M['inner'], 'inner')
        wall(sgn, 0.22, -2.6, 1.05, M['hull'], 'hull')
        bm = bmesh.new(); a = [bm.verts.new((sgn * (w - 0.05), y, 1.05)) for y, w in O]; b = [bm.verts.new((sgn * (w + 0.3), y, 1.05)) for y, w in O]
        a2 = [bm.verts.new((sgn * (w - 0.05), y, 1.25)) for y, w in O]; b2 = [bm.verts.new((sgn * (w + 0.3), y, 1.25)) for y, w in O]
        for i in range(len(O) - 1):
            bm.faces.new((a2[i], b2[i], b2[i + 1], a2[i + 1])); bm.faces.new((b[i], b2[i], b2[i + 1], b[i + 1])); bm.faces.new((a[i], a2[i], a2[i + 1], a[i + 1]))
        obj_from_bm('caprail', bm, M['cap'], smooth=True)
        for y, w in O[2:-3:3]:                                                          # posts dividing the teal panels
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sgn * (w - 0.06), y, 0.52)); p = bpy.context.object; p.scale = (0.1, 0.14, 1.04); p.data.materials.append(M['cap'])
            p.rotation_euler.z = 0
    # bow stem post rising above the bow tip
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.16, depth=2.2, location=(0, 9.05, 0.5), rotation=(math.radians(-25), 0, 0)); bpy.context.object.data.materials.append(M['cap'])
    # brass portholes on the outer hull (right side, facing camera)
    for y in (2.0, -1.5):
        w = [w for yy, w in O if yy >= y][0]
        bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.08, location=(w + 0.25, y, -0.9), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(M['brass'])
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.04, location=(w + 0.24, y, -0.9), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(M['glass'])
    # mast with dark iron bands, yard, striped sail, small lantern on a hook
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.2, depth=16, location=(0, 2.0, 8)); bpy.context.object.data.materials.append(M['mast'])
    for z in (1.6, 3.4, 5.2, 9.0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.225, depth=0.18, location=(0, 2.0, z)); bpy.context.object.data.materials.append(M['iron'])
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.12, depth=8.5, location=(0, 2.25, 12.5), rotation=(0, math.pi / 2, math.radians(20))); bpy.context.object.data.materials.append(M['mast'])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.6, 9.0)); s = bpy.context.object; s.scale = (7.6, 6.6, 1); s.rotation_euler = (math.pi / 2, 0, math.radians(20))
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
    for v in s.data.vertices: v.co.y += 0.6 * math.cos(v.co.x / 3.8 * math.pi / 2)              # belly of the sail
    s.data.materials.append(M['sail']); bpy.ops.object.shade_smooth()
    # our own prop: a wooden bucket on the cap rail
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.26, radius2=0.33, depth=0.5, location=(2.1, 4.6, 1.55)); bk = bpy.context.object; bk.data.materials.append(M['bucket'])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.025, location=(2.1, 4.6, 1.45)); bpy.context.object.data.materials.append(M['iron'])


def rope(pts, r, m, name='rope', bevel_res=2):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = bevel_res
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for q, c in zip(sp.points, pts): q.co = (*c, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o


def sag(a, b, n=14, dz=0.25):
    a, b = Vector(a), Vector(b); return [tuple(a.lerp(b, i / n) - Vector((0, 0, dz * math.sin(math.pi * i / n)))) for i in range(n + 1)]


def extras(M):
    O = hull_outline(); rail = lambda y, sg: (sg * ([w for yy, w in O if yy >= y][0] + 0.1), y, 1.25)
    # curved bow stem curling up and forward
    pts = [(0, 8.6 + 0.9 * math.sin(t * 1.4), 0.6 + 2.6 * t - 0.25 * t * t) for t in [i / 14 for i in range(15)]]
    rope(pts, 0.17, M['cap'], 'stem', 3)
    top = Vector(pts[-1])
    # lamp hanging on an iron hook arm from the stem
    rope([tuple(top), tuple(top + Vector((0.9, 0.3, 0.1))), tuple(top + Vector((1.15, 0.35, -0.2)))], 0.035, M['iron'], 'hook')
    lp = top + Vector((1.15, 0.35, -0.75))
    rope([tuple(top + Vector((1.15, 0.35, -0.2))), tuple(lp + Vector((0, 0, 0.3)))], 0.012, M['iron'], 'chainlamp')
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.17, depth=0.34, location=lp); bpy.context.object.data.materials.append(M['lamp'])
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.24, depth=0.22, location=lp + Vector((0, 0, 0.28))); bpy.context.object.data.materials.append(M['iron'])
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.24, radius2=0.12, depth=0.12, location=lp - Vector((0, 0, 0.22))); bpy.context.object.data.materials.append(M['iron'])
    bpy.ops.object.light_add(type='POINT', location=lp); bpy.context.object.data.energy = 25; bpy.context.object.data.color = (1, 0.75, 0.4)
    # shrouds: mast top down to both rails, plus a few ratlines
    mt = (0, 2.0, 13.5)
    for sg in (-1, 1):
        for y in (-1.0, 0.4, 1.8):
            rope(sag(mt, rail(y, sg), dz=0.15), 0.028, M['rope'])
        for k in range(1, 9):                                             # ratlines across the shrouds
            f = k / 10; a = Vector(mt).lerp(Vector(rail(-1.0, sg)), f); b = Vector(mt).lerp(Vector(rail(1.8, sg)), f)
            rope([tuple(a), tuple(b)], 0.015, M['rope'])
    # forestay mast top -> bow stem, backstay off frame
    rope(sag(mt, tuple(top), dz=0.4), 0.035, M['rope']); rope(sag(mt, (0, -22, 1.3), dz=0.3), 0.035, M['rope'])
    # jib: a tilted striped triangle on the forestay
    bm = bmesh.new(); A = Vector(mt).lerp(top, 0.18) + Vector((0.05, 0, 0)); B = Vector(mt).lerp(top, 0.92) + Vector((0.05, 0, 0)); C = Vector((0.9, 5.2, 2.2))
    n = 10; grid = [[bm.verts.new(tuple(A.lerp(B, j / n).lerp(C, i / n) + Vector((0.35 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n), 0, 0)))) for j in range(n + 1)] for i in range(n + 1)]
    uv_rows = []
    for i in range(n):
        for j in range(n): uv_rows.append((bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])), j / n, i / n))
    uvl = bm.loops.layers.uv.new()
    for f, u0, v0 in uv_rows:
        for l, (du, dv) in zip(f.loops, ((0, 0), (1 / n, 0), (1 / n, 1 / n), (0, 1 / n))): l[uvl].uv = (v0 + dv, u0 + du)
    o = obj_from_bm('jib', bm, M['sail'], smooth=True)
    # sheet ropes from the main yard ends down to the rails
    for sg in (-1, 1):
        rope(sag((sg * 3.9, 2.25 + sg * 1.4, 12.5), rail(-2.5, sg), dz=0.5), 0.02, M['rope'])
    # coil of rope and a crate on deck
    bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.08, location=(1.7, 3.6, 0.08)); bpy.context.object.data.materials.append(M['rope'])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.24, minor_radius=0.08, location=(1.7, 3.6, 0.22)); bpy.context.object.data.materials.append(M['rope'])
    bpy.ops.mesh.primitive_cube_add(size=0.7, location=(-1.4, 4.2, 0.35)); bpy.context.object.data.materials.append(M['crate'])


def postgrade(path):
    """Ricks-style punch: contrast S-curve, richer colour, slight vignette."""
    import numpy as np
    from PIL import Image
    x = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.14 + 0.5, 0, 1); x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.22, 0, 1)
    h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / w, (yy - h / 2) / h)
    x *= (1 - 0.35 * np.clip(r - 0.3, 0, 1))[..., None]
    Image.fromarray((x * 255).astype(np.uint8)).save(path)


def ocean(M):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -1.4)); o = bpy.context.object
    try:
        oc = o.modifiers.new('ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.size = 1; oc.spatial_size = 50; oc.repeat_x = 8; oc.repeat_y = 8
        oc.resolution = 10; oc.wave_scale = 1.6; oc.choppiness = 1.0; oc.wind_velocity = 9; oc.time = 3.0
    except Exception as e:
        print('ocean modifier failed', e); o.scale = (800, 800, 1)
    o.location = (-180, -180, -1.4); o.data.materials.append(M['sea']); bpy.ops.object.shade_smooth()
    nt = M['sea'].node_tree; P = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 6
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 3.5, 1); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.35; nt.links.new(nz.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0.45, (0.01, 0.13, 0.45, 1); e[1].position, e[1].color = 0.72, (0.12, 0.45, 0.85, 1)
    e2 = e.new(0.78); e2.color = (0.85, 0.92, 1.0, 1); nt.links.new(nz.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])


def island(M):
    bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=16, radius2=9, depth=9, location=(-55, 150, 2)); r = bpy.context.object; r.data.materials.append(M['rock'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-52, 150, 9)); h = bpy.context.object; h.scale = (7, 6, 5); h.data.materials.append(M['hut'])
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.5, depth=4, location=(-52, 150, 13.5), rotation=(0, 0, math.pi / 4)); bpy.context.object.data.materials.append(M['roof'])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.8, depth=10, location=(-62, 152, 11)); bpy.context.object.data.materials.append(M['mast'])
    for dx, dz, rr in ((-2, 18, 4.5), (2, 17, 4), (0, 20, 3.8)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rr, location=(-62 + dx, 152, dz)); bpy.context.object.data.materials.append(M['leaf'])


def person(path, P, height, cam_loc, coll):
    img = bpy.data.images.load(path); m, nt, Pn = nodes_mat(os.path.basename(path))
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Cubic'
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    asp = img.size[0] / img.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; coll.objects.link(o); bpy.context.collection.objects.unlink(o)
    me = o.data
    for v in me.vertices: v.co = Vector((v.co.x * height * asp, 0, (v.co.y + 0.5) * height))      # stands on its feet at the origin
    o.location = P; d = Vector(cam_loc) - Vector(P); o.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2
    o.data.materials.append(m); o.visible_shadow = True
    return o


def world(sc):
    wd = bpy.data.worlds.new('storm'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); el = r.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.55, 0.72, 0.9, 1); el[1].position, el[1].color = 0.22, (0.03, 0.06, 0.2, 1)
    e = el.new(0.03); e.color = (0.75, 0.85, 0.95, 1); e = el.new(0.1); e.color = (0.12, 0.2, 0.4, 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = 0.0; mp.inputs['From Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.9


def build(cam_loc, cam_tgt, lens):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    M = dict(deck=ramp_mat('deck', 'Object', 'X', [(0.0, (0.66, 0.4, 0.17)), (0.93, (0.12, 0.06, 0.02)), (0.5, (0.74, 0.47, 0.21))], scale=3.2, rough=0.55, noise=0.3),
             rope=flat('rope', (0.32, 0.22, 0.12), 0.9), lamp=flat('lamp', (1.0, 0.8, 0.35), 0.4, emit=3.0), crate=flat('crate', (0.5, 0.3, 0.12), 0.8),
             inner=ramp_mat('inner', 'Object', 'Z', [(0.0, (0.05, 0.32, 0.3)), (0.85, (0.45, 0.26, 0.1))], rough=0.6, wrap=False),
             hull=ramp_mat('hull', 'Object', 'Z', [(0.0, (0.2, 0.09, 0.05)), (0.25, (0.55, 0.03, 0.02)), (0.48, (0.9, 0.86, 0.78)), (0.66, (0.55, 0.03, 0.02)), (0.88, (0.75, 0.45, 0.18))],
                           scale=1 / 3.65, offset=2.6 / 3.65, wrap=False, rough=0.45),
             cap=flat('cap', (0.72, 0.43, 0.16), 0.45), mast=flat('mast', (0.6, 0.4, 0.16), 0.55), iron=flat('iron', (0.04, 0.04, 0.05), 0.4, metal=0.5),
             brass=flat('brass', (0.85, 0.55, 0.12), 0.25, metal=0.9), glass=flat('glass', (0.1, 0.25, 0.35), 0.05),
             sail=ramp_mat('sail', 'UV', 'X', [(0.0, (0.95, 0.93, 0.88)), (0.5, (0.75, 0.05, 0.04))], scale=6.0, rough=0.8),
             bucket=ramp_mat('bucket', 'Object', 'Z', [(0.0, (0.55, 0.32, 0.12)), (0.5, (0.4, 0.22, 0.08))], scale=10, rough=0.7),
             sea=flat('sea', (0.01, 0.16, 0.5), 0.3), rock=flat('rock', (0.55, 0.5, 0.45), 0.9), hut=flat('hut', (0.9, 0.86, 0.78), 0.8),
             roof=flat('roof', (0.6, 0.2, 0.15), 0.8), leaf=flat('leaf', (0.15, 0.55, 0.4), 0.8))
    ship(M); extras(M); ocean(M); sea_obj = bpy.context.object; island(M); world(sc)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(35))); s = bpy.context.object.data; s.energy = 4.5; s.angle = math.radians(6); s.color = (1.0, 0.93, 0.82)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(70), 0, math.radians(200))); s = bpy.context.object.data; s.energy = 0.6; s.color = (0.6, 0.75, 1.0)   # cool fill from the sky
    chars = bpy.data.collections.new('chars'); sc.collection.children.link(chars)
    sc.collection.objects.unlink(sea_obj); chars.objects.link(sea_obj)          # no ink lines on the sea
    person(os.path.join(HERE, 'rio_sailor.png'), (1.75, -0.6, 0.0), 1.75, cam_loc, chars)
    person(os.path.join(HERE, 'captain.png'), (1.0, -1.6, 0.0), 1.75, cam_loc, chars)
    bpy.ops.object.camera_add(location=cam_loc); c = bpy.context.object; d = Vector(cam_tgt) - Vector(cam_loc)
    from mathutils import Quaternion
    c.rotation_euler = (d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(-7))).to_euler(); c.data.lens = lens; sc.camera = c
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector((1.4, -1.1, 1.0)) - Vector(cam_loc)).length; c.data.dof.aperture_fstop = 4.0
    # black cartoon outlines on the 3D set only (characters already have their own lines)
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 2.2
    vl = sc.view_layers[0]; fs = vl.freestyle_settings; ls = fs.linesets[0] if fs.linesets else fs.linesets.new('lines')
    ls.select_by_collection = True; ls.collection = chars; ls.collection_negation = 'EXCLUSIVE'
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; fs.crease_angle = math.radians(140)
    if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('ink')
    ls.linestyle.color = (0.05, 0.04, 0.05); ls.linestyle.thickness = 2.2
    return sc


def render(sc, out, res, samples):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.2
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '1080x1920').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 24
    t0 = time.time(); sc = build(cam_loc=(3.7, -4.9, 2.9), cam_tgt=(-0.2, 8.0, 3.6), lens=18)
    print('build', round(time.time() - t0, 1)); print('render', round(render(sc, out, res, smp), 1), 's', res, smp); postgrade(out)

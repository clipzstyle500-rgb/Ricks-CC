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
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.26, radius2=0.33, depth=0.5, location=(2.35, -2.6, 1.55)); bk = bpy.context.object; bk.data.materials.append(M['bucket'])
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.025, location=(2.35, -2.6, 1.45)); bpy.context.object.data.materials.append(M['iron'])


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
    M = dict(deck=ramp_mat('deck', 'Object', 'X', [(0.0, (0.62, 0.38, 0.16)), (0.9, (0.28, 0.15, 0.06)), (0.45, (0.7, 0.45, 0.2))], scale=3.2, rough=0.6, noise=0.25),
             inner=ramp_mat('inner', 'Object', 'Z', [(0.0, (0.05, 0.32, 0.3)), (0.85, (0.45, 0.26, 0.1))], rough=0.6, wrap=False),
             hull=ramp_mat('hull', 'Object', 'Z', [(0.0, (0.2, 0.09, 0.05)), (0.25, (0.55, 0.03, 0.02)), (0.48, (0.9, 0.86, 0.78)), (0.66, (0.55, 0.03, 0.02)), (0.88, (0.75, 0.45, 0.18))],
                           scale=1 / 3.65, offset=2.6 / 3.65, wrap=False, rough=0.45),
             cap=flat('cap', (0.72, 0.43, 0.16), 0.45), mast=flat('mast', (0.6, 0.4, 0.16), 0.55), iron=flat('iron', (0.04, 0.04, 0.05), 0.4, metal=0.5),
             brass=flat('brass', (0.85, 0.55, 0.12), 0.25, metal=0.9), glass=flat('glass', (0.1, 0.25, 0.35), 0.05),
             sail=ramp_mat('sail', 'UV', 'X', [(0.0, (0.95, 0.93, 0.88)), (0.5, (0.75, 0.05, 0.04))], scale=6.0, rough=0.8),
             bucket=ramp_mat('bucket', 'Object', 'Z', [(0.0, (0.55, 0.32, 0.12)), (0.5, (0.4, 0.22, 0.08))], scale=10, rough=0.7),
             sea=flat('sea', (0.01, 0.16, 0.5), 0.3), rock=flat('rock', (0.55, 0.5, 0.45), 0.9), hut=flat('hut', (0.9, 0.86, 0.78), 0.8),
             roof=flat('roof', (0.6, 0.2, 0.15), 0.8), leaf=flat('leaf', (0.15, 0.55, 0.4), 0.8))
    ship(M); ocean(M); sea_obj = bpy.context.object; island(M); world(sc)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(35))); s = bpy.context.object.data; s.energy = 4.5; s.angle = math.radians(6); s.color = (1.0, 0.93, 0.82)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(70), 0, math.radians(200))); s = bpy.context.object.data; s.energy = 0.6; s.color = (0.6, 0.75, 1.0)   # cool fill from the sky
    chars = bpy.data.collections.new('chars'); sc.collection.children.link(chars)
    sc.collection.objects.unlink(sea_obj); chars.objects.link(sea_obj)          # no ink lines on the sea
    person(os.path.join(HERE, 'rio_sailor.png'), (1.75, -4.3, 0.0), 1.75, cam_loc, chars)
    person(os.path.join(HERE, 'captain.png'), (0.75, -5.1, 0.0), 1.75, cam_loc, chars)
    bpy.ops.object.camera_add(location=cam_loc); c = bpy.context.object; d = Vector(cam_tgt) - Vector(cam_loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; sc.camera = c
    c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector((1.3, -4.7, 1.0)) - Vector(cam_loc)).length; c.data.dof.aperture_fstop = 4.0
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
    t0 = time.time(); sc = build(cam_loc=(4.0, -9.4, 3.1), cam_tgt=(-0.6, 3.0, 2.6), lens=20)
    print('build', round(time.time() - t0, 1)); print('render', round(render(sc, out, res, smp), 1), 's', res, smp)

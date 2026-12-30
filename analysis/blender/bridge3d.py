"""Real-3D bridge set in Blender (bpy), Ricks-style: real geometry, sun + soft shadows, sky, depth.
Blender axes: x along the bridge, y along the river (negative = far / behind), z up. Deck top z = 3.2.
Characters stay flat cartoon cut-outs (image planes facing the camera), like the hits.
    python bridge3d.py OUT.png [--res 1080x1920] [--samples 16] [--engine CYCLES|EEVEE|WORKBENCH]
"""
import bpy, bmesh, math, sys, os, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
YD, X0, X1, ZW = 3.2, -15.0, 15.0, 2.0
TX, TT, TH, TZ = 16.0, 1.0, 11.5, 3.2


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, col, rough=0.6, metal=0.0, noise=0.0, scale=5.0, col2=None, bump=0.0, wave=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = rough; P.inputs['Metallic'].default_value = metal
    if noise or wave:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        if wave:                                                    # planks / stripes
            tx = nt.nodes.new('ShaderNodeTexWave'); tx.wave_type = 'BANDS'; tx.bands_direction = wave; tx.inputs['Scale'].default_value = scale
            tx.inputs['Distortion'].default_value = 2.0; tx.inputs['Detail'].default_value = 3
        else:
            tx = nt.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 4
        nt.links.new(tc.outputs['Object'], tx.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*[c * (1 - noise) for c in col], 1)
        ramp.color_ramp.elements[1].color = (*(col2 or [min(1, c * (1 + noise)) for c in col]), 1)
        nt.links.new(tx.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], P.inputs['Base Color'])
        if bump:
            b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
            nt.links.new(tx.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], P.inputs['Normal'])
    return m


def box(name, c, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL'); bv.width = bevel; bv.segments = 2
    return o


def cyl(c, r, h, m, rot=(0, 0, 0), verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c, rotation=rot); o = bpy.context.object; o.data.materials.append(m); return o


def ico(c, r, m, sub=2, sq=1.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=c); o = bpy.context.object; o.scale = (1, 1, sq)
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def tower(x, M):
    t = box('tower', (x, 0, (TH + YD) / 2), (2 * TT, 2 * TZ, TH - YD + YD), M['stone'], bevel=0.05); t.location.z = TH / 2; t.scale = (1, 1, 1)
    t.dimensions = (2 * TT, 2 * TZ, TH)
    cut = box('arch_cut', (x, 0, YD + 2.3), (2 * TT + 1, 2 * ZW + 0.2, 4.6), M['stone'])
    cc = cyl((x, 0, YD + 4.6), ZW + 0.1, 2 * TT + 1, M['stone'], rot=(0, math.pi / 2, 0), verts=32)
    for c_ in (cut, cc):
        bo = t.modifiers.new('arch', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = c_; c_.hide_render = True; c_.hide_viewport = True
    box('cap', (x, 0, TH + 0.2), (2 * TT + 0.5, 2 * TZ + 0.5, 0.4), M['stone2'], bevel=0.05)


def catenary(z_low=4.7, n=40):
    pts = []
    for i in range(n + 1):
        x = -TX + 2 * TX * i / n; s = (x / TX) ** 2; pts.append((x, z_low + (TH - 0.3 - z_low) * s))
    return pts


def chain(y, M):
    cu = bpy.data.curves.new('chain', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.16; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); P = catenary(); sp.points.add(len(P) - 1)
    for p, (x, z) in zip(sp.points, P): p.co = (x, y, z, 1)
    o = bpy.data.objects.new('chain', cu); bpy.context.collection.objects.link(o); o.data.materials.append(M['iron']); return P


def build():
    clear(); sc = bpy.context.scene
    M = dict(water=mat('water', (0.03, 0.18, 0.42), rough=0.08, noise=0.35, scale=0.6, bump=0.15),
             grass=mat('grass', (0.16, 0.42, 0.08), rough=0.9, noise=0.3, scale=0.15, col2=(0.3, 0.55, 0.12)),
             stone=mat('stone', (0.62, 0.55, 0.42), rough=0.85, noise=0.25, scale=3, bump=0.3),
             stone2=mat('stone2', (0.52, 0.45, 0.33), rough=0.85),
             plank=mat('plank', (0.42, 0.24, 0.1), rough=0.7, noise=0.45, scale=1.6, wave='X', bump=0.2),
             iron=mat('iron', (0.06, 0.065, 0.08), rough=0.4, metal=0.6),
             bankwall=mat('bankwall', (0.45, 0.4, 0.32), rough=0.9, noise=0.3, scale=2, bump=0.3),
             leaf=mat('leaf', (0.12, 0.38, 0.08), rough=0.8, noise=0.25, scale=2),
             leaf2=mat('leaf2', (0.2, 0.45, 0.1), rough=0.8, noise=0.25, scale=2),
             trunk=mat('trunk', (0.25, 0.14, 0.06), rough=0.9),
             wall=mat('wall', (0.85, 0.82, 0.74), rough=0.8), roof=mat('roof', (0.25, 0.27, 0.35), rough=0.7),
             brick=mat('brick', (0.5, 0.22, 0.14), rough=0.85, noise=0.2, scale=4),
             hill=mat('hill', (0.2, 0.42, 0.14), rough=1.0, noise=0.3, scale=0.05, col2=(0.35, 0.5, 0.18)))
    # ground: river + banks
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); w = bpy.context.object; w.scale = (32, 400, 1); w.data.materials.append(M['water'])
    for sx in (-1, 1):
        box('bank', (sx * (15.5 + 100), 0, YD / 2), (200, 400, YD), M['grass'])
        box('bankwall', (sx * 15.6, 0, YD / 2), (0.3, 400, YD), M['bankwall'])
    # far hills
    for (x, y, r, sq) in ((-120, -260, 90, 0.35), (0, -300, 120, 0.28), (140, -270, 100, 0.33), (-260, -120, 100, 0.3), (260, -140, 100, 0.3)):
        ico((x, y, 0), r, M['hill'], sub=4, sq=sq)
    # towers, deck, railings, chains, hangers
    for x in (-TX, TX): tower(x, M)
    box('deck', (0, 0, YD - 0.15), (30, 2 * ZW, 0.3), M['plank'])
    box('girder', (0, ZW + 0.05, YD - 0.35), (30, 0.12, 0.5), M['iron'], bevel=0.02); box('girder', (0, -ZW - 0.05, YD - 0.35), (30, 0.12, 0.5), M['iron'], bevel=0.02)
    for y in (-ZW, ZW):
        box('rail', (0, y, YD + 1.12), (30, 0.08, 0.07), M['iron']); box('rail2', (0, y, YD + 0.6), (30, 0.05, 0.05), M['iron'])
        for x in [X0 + 0.15 + 0.3 * i for i in range(100)]: box('post', (x, y, YD + 0.56), (0.035, 0.035, 1.12), M['iron'])
        P = chain(y * 1.2, M)
        for i in range(1, 20):
            x = X0 + 1.5 * i; zt = [z for xx, z in P if abs(xx - x) < 0.45][0]; h = zt - YD
            cyl((x, y * 1.2, YD + h / 2), 0.04, h, M['iron'], verts=6)
    # trees, cottages, mills
    import random; rr = random.Random(3)
    for (x, y) in ((-24, -9), (-34, -4), (-22, -16), (23, -8), (30, -12), (36, -2), (-40, -2), (26, -20), (-28, 12), (32, 10), (-50, -30), (48, -28)):
        cyl((x, y, YD + 1.6), 0.28, 3.2, M['trunk'], verts=8)
        for k in range(5): ico((x + rr.uniform(-1.4, 1.4), y + rr.uniform(-1.4, 1.4), YD + 4.3 + rr.uniform(-0.6, 1.2)), rr.uniform(1.4, 2.1), M['leaf' if k % 2 else 'leaf2'], sub=2)
    for (x, y, rot) in ((-34, -18, 0.2), (32, -20, -0.3), (-44, -8, 0.5), (44, -12, -0.1)):
        b = box('cottage', (x, y, YD + 1.6), (6, 4.5, 3.2), M['wall']); b.rotation_euler.z = rot
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.4, depth=2.6, location=(x, y, YD + 4.5), rotation=(0, 0, math.pi / 4 + rot)); r_ = bpy.context.object
        r_.scale = (1.0, 0.75, 1); r_.data.materials.append(M['roof'])
        box('chimney', (x + 1.6, y, YD + 4.6), (0.6, 0.6, 2.2), M['brick'])
    for (x, y) in ((-70, -90), (60, -100), (-10, -140)):
        box('mill', (x, y, YD + 4), (16, 8, 8), M['brick']); cyl((x + 5, y, YD + 11), 0.9, 22, M['brick'], verts=16)
    # characters: flat cut-outs facing the camera (filled in by add_people)
    # sky + sun
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']
    try:
        sk = nt.nodes.new('ShaderNodeTexSky'); sk.sun_elevation = math.radians(28); sk.sun_rotation = math.radians(140); nt.links.new(sk.outputs['Color'], bg.inputs['Color'])
        bg.inputs['Strength'].default_value = 0.35
    except Exception:
        bg.inputs['Color'].default_value = (0.45, 0.65, 0.95, 1); bg.inputs['Strength'].default_value = 1.0
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(58), 0, math.radians(-140))); s = bpy.context.object.data
    s.energy = 4.2; s.angle = math.radians(4); s.color = (1.0, 0.9, 0.75)
    return M


def plane_img(path, name):
    img = bpy.data.images.load(path); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], P.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], P.inputs['Alpha'])
    P.inputs['Roughness'].default_value = 0.9
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m, img.size[0] / img.size[1]


def add_people(cam_loc, front=6.0, rows=10):
    ms, asp = plane_img(os.path.join(HERE, 'soldier.png'), 'soldier'); mr, _ = plane_img(os.path.join(HERE, 'rio.png'), 'rio'); h = 1.5
    for i in range(rows):
        for j, y in enumerate((-1.35, -0.45, 0.45, 1.35)):
            x = front - i * 0.85; m = mr if (i, j) == (0, 2) else ms
            bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, YD + h / 2)); o = bpy.context.object; o.scale = (h * asp, 1, 1); o.rotation_euler.x = math.pi / 2
            o.scale = (h * asp, h, 1); o.data.materials.append(m)
            d = Vector(cam_loc) - o.location; o.rotation_euler.z = math.atan2(d.y, d.x) - math.pi / 2


def camera(loc, target, lens=26):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.sensor_width = 36; bpy.context.scene.camera = c
    c.data.dof.use_dof = True; c.data.dof.focus_distance = d.length; c.data.dof.aperture_fstop = 5.6
    return c


def render(out, res=(1080, 1920), samples=16, engine='CYCLES'):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.engine = {'EEVEE': 'BLENDER_EEVEE', 'CYCLES': 'CYCLES', 'WORKBENCH': 'BLENDER_WORKBENCH'}[engine]
    if engine == 'CYCLES':
        sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
        sc.render.threads_mode = 'FIXED'; sc.render.threads = os.cpu_count()
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '1080x1920').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 16
    eng = a[a.index('--engine') + 1] if '--engine' in a else 'CYCLES'
    t0 = time.time(); build(); cam = (-6.0, 22.0, 9.0); add_people(cam, front=4.0); camera(cam, (2.0, 0.0, 4.2), lens=24)
    print('build', round(time.time() - t0, 1), 's'); dt = render(out, res, smp, eng); print('render', round(dt, 1), 's', res, smp, eng)

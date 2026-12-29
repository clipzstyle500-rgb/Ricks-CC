"""Background plates for the real-3D bridge video: one Blender render per camera (no characters), plus a depth image
and the camera data, so the animator can put the flat cartoon cast into the 3D set (hidden by grass, rails, posts).
The deck can bounce (vertex displacement, real bending) and the far half can drop: those are rendered as a few
'levels' the animator blends between.
    python bridge_plates.py GROUP [--res 720x1280] [--samples 20]     GROUP = day | dusk | bolt | london | all
"""
import bpy, bmesh, math, os, sys, json, time
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bridge_real as B
from bridge_real import YD, TX, TH, ZW, box, plane, cyl, ball, flat, rope, camera, postgrade, bloom, physky, cloud, tree, house
import random

OUT = '/tmp/claude-0/s/543218172822/scratchpad/plates'
os.makedirs(OUT, exist_ok=True)
XA, XB = -TX + 1.1, TX - 1.1
DECKS = []


# ------------------------------------------------------------------ deck: join into two meshes that can bend
def prep_deck():
    hinge = bpy.data.objects['farhalf']
    for half, objs in enumerate(B.DECK):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.convert(target='MESH')
        if half == 1: bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
        bpy.ops.object.join(); o = bpy.context.view_layer.objects.active
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bm = bmesh.new(); bm.from_mesh(o.data)
        x0, x1 = (XA, 0.0) if half == 0 else (0.0, XB)
        for x in np.arange(x0 + 0.5, x1 - 0.2, 0.5):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        bm.to_mesh(o.data); bm.free(); o.data.update()
        if half == 1: o.parent = hinge; o.matrix_parent_inverse = hinge.matrix_world.inverted()
        n = len(o.data.vertices); co = np.zeros(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        x, z = co[:, 0], co[:, 2]; zc = 4.7 + (TH - 0.4 - 4.7) * (x / TX) ** 2
        w = np.where(z <= YD + 1.2, 1.0, np.clip((zc - z) / np.maximum(zc - YD - 1.2, 0.05), 0, 1))
        s = np.sin(np.pi * np.clip((x - XA) / (XB - XA), 0, 1))
        DECKS.append((o, co.copy(), s * w))


def bend(d):
    """Deck mode-1 bounce: mid-span moves d metres (up +)."""
    for o, co, sw in DECKS:
        c = co.copy(); c[:, 2] += d * sw; o.data.vertices.foreach_set('co', c.ravel()); o.data.update()


def drop(deg): bpy.data.objects['farhalf'].rotation_euler.y = math.radians(deg); bend(0.0) if DECKS else None


# ------------------------------------------------------------------ render helpers
RES, SMP = (720, 1280), 20


def setup(sc, expo):
    sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = expo
    sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'


def cam_json(sc, path):
    c = sc.camera
    json.dump(dict(mw=[list(r) for r in c.matrix_world], lens=c.data.lens, sensor=c.data.sensor_width, res=list(RES)), open(path, 'w'))


def depth_pass(sc, path):
    """Distance from the camera per pixel (float16 .npy, 1e4 = sky)."""
    hide = []
    for o in sc.objects:
        ms = [m.name for m in getattr(o.data, 'materials', []) if m] if o.data is not None and hasattr(o.data, 'materials') else []
        if not o.hide_render and any(n.startswith(('fog', 'cloud')) for n in ms): o.hide_render = True; hide.append(o)
    m = bpy.data.materials.get('_depth')
    if m is None:
        m = bpy.data.materials.new('_depth'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
        cd = nt.nodes.new('ShaderNodeCameraData'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
        nt.links.new(cd.outputs['View Distance'], em.inputs['Color']); nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    vl = sc.view_layers[0]; vl.material_override = m
    dof = sc.camera.data.dof.use_dof; sc.camera.data.dof.use_dof = False
    smp, den, flt = sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.filter_width
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.filter_width = 1, False, 0.01; sc.render.film_transparent = True
    fmt = sc.render.image_settings.file_format; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    tmp = os.path.join(OUT, '_d.exr'); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp); w, h = img.size; px = np.zeros(w * h * 4, np.float32); img.pixels.foreach_get(px); bpy.data.images.remove(img)
    px = px.reshape(h, w, 4)[::-1]; d = np.where(px[..., 3] > 0.5, px[..., 0], 1e4).astype(np.float16); np.save(path, d)
    vl.material_override = None; sc.camera.data.dof.use_dof = dof
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.filter_width = smp, den, flt; sc.render.film_transparent = False
    sc.render.image_settings.file_format = fmt
    for o in hide: o.hide_render = False


def shoot(sc, name, expo=-0.5, depth=True):
    out = os.path.join(OUT, name + '.png')
    if os.path.exists(out) and (not depth or os.path.exists(os.path.join(OUT, name + '_d.npy'))): print('skip', name); return
    setup(sc, expo); sc.cycles.samples = SMP; sc.render.filepath = out; t0 = time.time()
    bpy.ops.render.render(write_still=True); postgrade(out); bloom(out); cam_json(sc, os.path.join(OUT, name + '.json'))
    if depth: depth_pass(sc, os.path.join(OUT, name + '_d.npy'))
    print('plate', name, round(time.time() - t0, 1), 's', flush=True)


def cam(sc, loc, tgt, lens, roll=0.0, focus=None, fstop=5.6):
    camera(sc, loc, tgt, lens, roll=roll, focus=focus, fstop=fstop)


# levels: deck bounce displacements and drop angles (the animator blends the nearest two)
BOUNCE = [-0.45, -0.3, -0.15, 0.0, 0.15, 0.3, 0.45]
DROPS = [0, 3, 7, 12, 18, 25, 33, 42, 55]


def day():
    sc, M = B.build(); prep_deck()
    # extra: a strong branch with nothing on it yet for the swing (right bank tree at (34, 6))
    bk = B.tex_mat('bark2', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
    cyl((32.6, 6.0, YD + 3.55), 0.17, 3.6, bk, rot=(0, math.radians(84), 0), v=12)
    # static plates
    cam(sc, (-40, 34, 19), (-4, 0, 3), 24); shoot(sc, 'p03_wide')
    cam(sc, (-21.5, 7.5, 4.3), (-15.5, 0.5, 10.5), 18); shoot(sc, 'p04_tower')
    cam(sc, (-6, 15.5, 4.8), (-6, 0, 3.9), 26, focus=(-6, 0, 4), fstop=8); shoot(sc, 'p05_side')
    cam(sc, (-2.0, 2.9, 3.45), (-6, -0.3, 3.6), 22, focus=(-4.5, 0.4, 3.6), fstop=4); shoot(sc, 'p07_boots')
    cam(sc, (-9, 7, 15), (-6, 0, 3.2), 24); shoot(sc, 'p08_above')
    cam(sc, (1.6, 1.1, 4.1), (-6.0, -0.4, 5.6), 24, focus=(-1.0, 0.45, 4.0), fstop=4); shoot(sc, 'p10_front')
    cam(sc, (2.5, -0.6, 3.55), (-8, 0.3, 4.6), 22, focus=(-1.5, 0, 4.0), fstop=4); shoot(sc, 'p19_low')
    cam(sc, (32.6, -3.2, 4.9), (32.8, 6, 4.9), 30, focus=(32.6, 6, 4.5), fstop=4); shoot(sc, 'p18_swing')
    cam(sc, (-25, -5.8, 4.7), (-15, 0.5, 4.2), 26, focus=(-18.5, -2.4, 4), fstop=5); shoot(sc, 'p23_entrance')
    # bounce plates
    for cname, args in (('p06_col', ((-3.8, 7.4, 6.3), (-5, 0, 3.9), 30)), ('p09_span', ((0, 30, 6.5), (0, 0, 4.6), 18))):
        cam(sc, *args)
        for i, d in enumerate(BOUNCE): bend(d * (1.3 if cname == 'p09_span' else 1.0)); shoot(sc, f'{cname}_b{i}')
        bend(0.0)
    # drop plates (hook + wide) and the aftermath
    for cname, args in (('p01_hook', ((-11.5, 15.0, 6.6), (3.0, 0, 2.6), 22, -6)), ('p14_drop', ((-30, 26, 12), (2, 0, 2), 24))):
        cam(sc, *args)
        for i, a in enumerate(DROPS): drop(a); shoot(sc, f'{cname}_d{i}')
    drop(55)
    cam(sc, (-9, 14, 1.2), (6, 0, 1.0), 24); shoot(sc, 'p02_water')
    cam(sc, (-24.0, 10.5, 4.9), (-20.0, 4.0, 3.9), 30, focus=(-21.4, 6.9, 4), fstop=4); shoot(sc, 'p16_bank')


def dusk():
    sc, M = B.build(dusk=True); prep_deck()
    cam(sc, (-26, 24, 9), (0, 0, 5), 22)
    for i, d in enumerate((-0.25, 0.0, 0.25)): bend(d); shoot(sc, f'p17_dusk_b{i}', expo=-0.2)


def bolt():
    sc, M = B.build(night=True)
    bm = flat('bolt', (0.32, 0.3, 0.28), 0.3, metal=1.0)
    box((1.5, 2.25, 2.95), (0.7, 0.08, 0.9), M['rust'])
    for dz in (-0.25, 0.25): cyl((1.5, 2.25, 2.95 + dz), 0.05, 0.1, bm, rot=(math.pi / 2, 0, 0), v=12)
    cyl((1.5, 2.5, 2.95), 0.07, 0.55, bm, rot=(math.pi / 2, 0, 0), v=16)
    nut = cyl((1.5, 2.36, 2.95), 0.17, 0.12, bm, rot=(math.pi / 2, 0, 0), v=6)
    rope([(1.5, 2.25, 3.4), (1.5, 2.25, 8)], 0.05, M['iron'])
    bpy.ops.object.light_add(type='SPOT', location=(0.6, 3.4, 4.0)); l = bpy.context.object; l.data.energy = 60; l.data.spot_size = math.radians(35); l.data.color = (1, 0.65, 0.4)
    l.rotation_euler = (Vector((1.5, 2.4, 2.95)) - l.location).to_track_quat('-Z', 'Y').to_euler()
    cam(sc, (1.5, 3.55, 3.05), (1.5, 2.4, 2.95), 45, roll=-8, focus=(1.5, 2.45, 2.95), fstop=2.8)
    shoot(sc, 'p13_bolt', expo=0.3, depth=False)
    nut.hide_render = True; shoot(sc, 'p13_nonut', expo=0.3, depth=False); nut.hide_render = False
    # the nut alone (everything else holdout) so it can fly off in 2D
    for o in sc.objects:
        if o is not nut and o.type in ('MESH', 'CURVE'): o.is_holdout = True
    sc.render.film_transparent = True; shoot(sc, 'p13_nutonly', expo=0.3, depth=False)


def london():
    """Old stone ARCH bridge in a brick town, blank warning plate at the entrance (no words)."""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = B.mats(); B._HOUSES.clear()
    for st in range(3):
        for hc in (3.4, 5.2): house(0, 0, 0, M, 6, 4.5, hc, st).hide_render = True
    ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)
    plane((0, 0, 0), 40.6, 700, M['water'], apply=True)
    for sx in (-1, 1):
        plane((sx * 120.3, 0, YD), 200, 700, M['cobble'], apply=True)
        box((sx * 20.45, 0, YD / 2), (0.3, 700, YD), M['wall']); bpy.ops.object.transform_apply(scale=True)
        box((sx * 20.45, 0, YD + 0.5), (0.5, 700, 1.0), M['cap']); bpy.ops.object.transform_apply(scale=True)
    body = box((0, 0, (YD + 0.4 - 1.5) / 2), (46, 9, YD + 0.4 + 1.5), M['stone']); bpy.ops.object.transform_apply(scale=True)
    for xc in (-12.5, 0, 12.5):
        c = cyl((xc, 0, -2.2), 5.0, 11, M['stone'], rot=(math.pi / 2, 0, 0), v=48); c.hide_render = True
        bo = body.modifiers.new('a', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = c
    for sy in (-1, 1):
        box((0, sy * 4.3, YD + 0.4 + 0.6), (46, 0.45, 1.2), M['cap']); bpy.ops.object.transform_apply(scale=True)
        for x in range(-20, 21, 8): B.lamp_post(x, sy * 4.3, M)
    plane((0, 0, YD + 0.41), 46, 8.2, M['cobble'], apply=True)
    for sx in (-1, 1): plane((sx * 33, 0, YD + 0.02), 22, 8.2, M['cobble'], apply=True)
    # warning plate at the entrance: cream board, red edge, NO words
    cyl((-19.5, -4.9, YD + 1.5), 0.06, 2.2, M['iron'], v=10)
    box((-19.5, -4.9, YD + 2.7), (1.4, 0.08, 0.95), flat('signred', (0.55, 0.08, 0.06), 0.6))
    box((-19.5, -4.96, YD + 2.7), (1.25, 0.08, 0.8), flat('signcream', (0.9, 0.86, 0.72), 0.7))
    k = 0
    for sx in (-1, 1):
        for y in list(range(-80, -6, 8)) + list(range(10, 90, 8)):
            k += 1; house(sx * (27 + (k % 2) * 0.6), y, (math.pi / 2 if sx < 0 else -math.pi / 2), M, 6.5, 5, (5.2, 4.2, 5.0)[k % 3], 1 + (k % 2))
    B.church(-45, 30, M)
    R = random.Random(3)
    for k in range(10): tree(R.choice((-1, 1)) * R.uniform(24, 26), R.uniform(-60, 60), YD, R.uniform(1.2, 1.6), M['leaf'], M['leaf'], M['trunk'], n=5)
    B.boat(-12, -22, M); B.boat(9, 30, M)
    physky(sc, 26, -125, strength=0.08, sun_energy=4.0, sun_col=(1, 0.9, 0.76), haze=0.0005)
    for i, (x, y, z, s) in enumerate(((-140, -500, 160, 200), (160, -560, 220, 240))):
        for j in range(3): cloud((x + R.uniform(-.3, .3) * s, y + j, z), s * 0.7, seed=i * 10 + j, strength=0.9)
    cam(sc, (-8, -27, 13.5), (-14, 0, 3.0), 26, focus=(-20, -2, 4), fstop=8); shoot(sc, 'p24_london')


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--res' in a: RES = tuple(int(v) for v in a[a.index('--res') + 1].split('x'))
    if '--samples' in a: SMP = int(a[a.index('--samples') + 1])
    for g in (['day', 'dusk', 'bolt', 'london'] if a[0] == 'all' else [a[0]]):
        globals()[g](); DECKS.clear()

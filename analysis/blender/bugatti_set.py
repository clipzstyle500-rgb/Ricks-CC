"""Bugatti thief Short: mansion driveway set in the hits' semi-real 3D look (real sky + sun + shadows), flat cartoon cast on top.
No letters, logos or badges anywhere (USER_RULES). The car is a blue two-tone hypercar shape with no badge.
    python bugatti_set.py SHOT OUT.png [--res 540x960] [--samples 24]
Axes: house front faces -y. Driveway runs along y from the gate (y=-22) to the house (y=-4). z up, ground z=0.
"""
import bpy, math, os, sys, time, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from ship3d import nodes_mat, flat, person, postgrade
from scenes5 import tex_mat, box, plane, ball, cyl, real_tree, leaf_mat, physky, sky, stars, cloud, camera, bloom
from bridge_real import brick_mat

HERE = os.path.dirname(os.path.abspath(__file__)); SPR = os.path.join(HERE, 'bg_spr'); os.makedirs(SPR, exist_ok=True)
R = random.Random(11)
CAR_Y = -9.0                       # parking spot in front of the house


def mats():
    return dict(
        grass=tex_mat('grass', 'noise', (0.08, 0.22, 0.04), (0.2, 0.38, 0.09), scale=0.3, bump=0.4, lo=0.3, hi=0.7),
        pave=tex_mat('pave', 'voronoi', (0.66, 0.63, 0.58), (0.8, 0.77, 0.72), scale=1.2, bump=0.25),
        road=tex_mat('road', 'noise', (0.16, 0.16, 0.17), (0.24, 0.24, 0.25), scale=3, bump=0.2),
        white=tex_mat('render', 'noise', (0.88, 0.87, 0.84), (0.95, 0.94, 0.91), scale=1.5, bump=0.05),
        wood=tex_mat('cladding', 'wave', (0.36, 0.2, 0.1), (0.55, 0.33, 0.17), scale=3.0, mapscale=(1, 0.05, 1), bump=0.2),
        stone=brick_mat('stonewall', (0.6, 0.56, 0.5), (0.5, 0.46, 0.4), mortar=(0.3, 0.28, 0.25), scale=1.6),
        glass=flat('glass', (0.1, 0.16, 0.22), 0.04, metal=0.3), glasslit=flat('glasslit', (1.0, 0.74, 0.42), 0.3, emit=0.9),
        frame=flat('frame', (0.08, 0.08, 0.09), 0.4, metal=0.6), gold=flat('gold', (0.85, 0.62, 0.2), 0.25, metal=1.0),
        hedge=tex_mat('hedge', 'noise', (0.06, 0.2, 0.05), (0.16, 0.34, 0.08), scale=4, bump=0.6),
        palm=tex_mat('palmtrunk', 'wave', (0.34, 0.26, 0.17), (0.46, 0.37, 0.25), scale=6, mapscale=(0.02, 0.02, 1), bump=0.4),
        frond=tex_mat('frond', 'noise', (0.1, 0.3, 0.06), (0.22, 0.46, 0.1), scale=6, bump=0.3),
        water=flat('pool', (0.1, 0.55, 0.75), 0.05), lamp=flat('lamp', (1.0, 0.85, 0.6), 0.3, emit=6.0),
        paint=flat('paint_blue', (0.02, 0.08, 0.38), 0.18, metal=0.6), paint2=flat('paint_light', (0.25, 0.45, 0.85), 0.2, metal=0.6),
        tyre=flat('tyre', (0.03, 0.03, 0.035), 0.8), rim=flat('rim', (0.75, 0.76, 0.78), 0.2, metal=1.0),
        headl=flat('headl', (1.0, 0.98, 0.9), 0.2, emit=4.0), tail=flat('tail', (1.0, 0.08, 0.06), 0.3, emit=3.0),
        carglass=flat('carglass', (0.04, 0.05, 0.07), 0.05, metal=0.4), grille=flat('grille', (0.06, 0.06, 0.07), 0.4, metal=0.8))


def rbox(c, size, m, bevel=0.15, rot=0.0, segs=4):
    """Box with rounded edges (bevel modifier) - car parts, pillars."""
    o = box(c, size, m, rot); bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); return o


def car(x, y, M, rot=0.0, lights=False):
    """Low two-tone hypercar (no badge): dark-blue body, light-blue sides, glass bubble cabin, big wheels, horseshoe-shaped grille."""
    parts = []
    parts.append(rbox((0, 0, 0.42), (2.0, 4.4, 0.4), M['paint'], bevel=0.18, segs=6))                       # low skirt
    parts.append(ball((0, 0, 0.6), 1.0, M['paint'], sub=4, sq=(1.03, 2.3, 0.36)))                            # smooth sleek body
    for s in (-1, 1): parts.append(ball((s * 0.93, 0.15, 0.6), 1.0, M['paint2'], sub=3, sq=(0.1, 0.95, 0.27)))   # light-blue side curve
    cab = ball((0, 0.15, 0.88), 1.0, M['carglass'], sub=4, sq=(0.7, 1.25, 0.34)); parts.append(cab)        # glass bubble cabin
    parts.append(rbox((0, 0.25, 1.2), (0.08, 1.6, 0.05), M['paint2'], bevel=0.02))                           # roof fin
    parts.append(rbox((0, -2.24, 0.5), (0.42, 0.08, 0.3), M['grille'], bevel=0.12, segs=6))                # horseshoe grille (plain, no badge)
    for s in (-1, 1):
        parts.append(rbox((s * 0.68, -2.12, 0.62), (0.42, 0.08, 0.1), M['headl'] if lights else M['rim'], bevel=0.04))   # headlights
        parts.append(rbox((s * 0.6, 2.22, 0.62), (0.6, 0.08, 0.07), M['tail'], bevel=0.02))                 # tail light bar
        for wy in (-1.42, 1.42):                                                                             # wheels: tyre + silver rim
            parts.append(cyl((s * 0.98, wy, 0.4), 0.42, 0.34, M['tyre'], rot=(0, math.pi / 2, 0), v=32))
            parts.append(cyl((s * 1.16, wy, 0.4), 0.28, 0.04, M['rim'], rot=(0, math.pi / 2, 0), v=24))
    root = bpy.data.objects.new('car', None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent = root
    root.location = (x, y, 0); root.rotation_euler.z = rot; return root


def palm(x, y, h, M, seed=0):
    rr = random.Random(seed); bend = rr.uniform(-0.4, 0.4); pts = []
    for k in range(7):
        t = k / 6; pts.append((x + bend * t * t * h * 0.15, y, h * t))
    for a, b in zip(pts, pts[1:]):
        c = [(a[i] + b[i]) / 2 for i in range(3)]; d = Vector(b) - Vector(a)
        o = cyl(c, 0.22 - 0.06 * a[2] / h, d.length + 0.05, M['palm'], v=10); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    top = pts[-1]
    for k in range(9):                                                                                       # drooping fronds
        ang = k * 2 * math.pi / 9 + rr.uniform(-0.2, 0.2); L = rr.uniform(2.0, 2.6)
        o = ball((top[0] + math.cos(ang) * L * 0.5, top[1] + math.sin(ang) * L * 0.5, top[2] - 0.25), 1, M['frond'], sub=2, sq=(L * 0.5, 0.28, 0.06))
        o.rotation_euler = (0, rr.uniform(0.25, 0.45), ang)


def mansion(M, lit=False):
    """Modern two-storey villa: white render volumes, a wood-clad block, glass walls, flat roofs, garage, steps."""
    g = M['glasslit'] if lit else M['glass']
    box((0, 0, 2.0), (14, 8, 4.0), M['white'])                                    # ground floor
    box((2.0, 0.6, 5.9), (12, 7.6, 3.6), M['white'])                              # upper floor, cantilevered
    box((-5.2, -0.2, 3.9), (4.6, 7.8, 0.5), M['white'])                           # roof slab of the lower wing
    box((7.9, 0.6, 7.85), (16.2, 9.0, 0.3), M['white'])                           # thin upper roof slab
    box((-3.5, -4.03, 2.0), (3.2, 0.12, 3.8), M['wood'])                          # wood-clad block by the door
    for x0, w in ((2.0, 5.5),):                                                   # big glass wall, ground floor
        box((x0, -4.03, 1.9), (w, 0.08, 3.4), g)
        for k in range(5): box((x0 - w / 2 + k * w / 4, -4.08, 1.9), (0.07, 0.06, 3.4), M['frame'])
    box((3.0, -3.23, 5.9), (9.0, 0.08, 2.8), g)                                   # upper glass band
    for k in range(7): box((-1.5 + k * 1.5, -3.28, 5.9), (0.07, 0.06, 2.8), M['frame'])
    box((-0.9, -4.06, 1.5), (1.4, 0.1, 3.0), M['frame'])                          # tall front door (dark, no letters)
    box((-0.4, -4.14, 1.5), (0.05, 0.05, 1.0), M['gold'])                         # door handle bar
    for k in range(3): box((-0.9, -4.6 - k * 0.45, 0.075 + k * 0.0), (3.0, 0.45, 0.15 - k * 0.04), M['pave'])   # steps
    box((-10.2, -0.5, 1.8), (6.0, 7.0, 3.6), M['white'])                          # garage block
    box((-10.2, -4.03, 1.45), (4.8, 0.1, 2.7), M['frame'])                        # garage door
    for k in range(6): box((-10.2, -4.1, 0.35 + k * 0.45), (4.8, 0.04, 0.03), M['white'])
    for xx in (-6.6, 6.6):                                                        # wall lamps
        box((xx, -4.1, 2.6), (0.18, 0.12, 0.5), M['lamp'])
        if lit: bpy.ops.object.light_add(type='POINT', location=(xx, -4.6, 2.6)); bpy.context.object.data.energy = 120; bpy.context.object.data.color = (1, 0.8, 0.55)
    plane((9.5, 6, 0.02), 7, 4, M['water'])                                       # pool behind (seen in high shots)


def grounds(M):
    plane((0, -20, 0), 120, 80, M['grass'], apply=True)
    plane((0, -15.0, 0.01), 7.0, 12.0, M["pave"], apply=True)                     # driveway (gate -> forecourt)
    plane((-4.75, -6.5, 0.01), 16.5, 5.0, M["pave"], apply=True)                  # forecourt to the garage (no overlap with the driveway)
    plane((0, -26, 0.012), 120, 7, M['road'], apply=True)                         # street outside
    for s in (-1, 1):                                                             # front wall with hedges, gate pillars
        box((s * 13.5, -22.3, 0.6), (20, 0.5, 1.2), M['stone']); box((s * 13.5, -22.0, 1.5), (20, 0.7, 0.7), M['hedge'])
        rbox((s * 3.9, -22.3, 1.4), (0.9, 0.9, 2.8), M['stone'], bevel=0.05); box((s * 3.9, -22.3, 2.95), (1.1, 1.1, 0.2), M['white'])
        box((s * 3.9, -22.8, 2.6), (0.25, 0.1, 0.25), M['lamp'])
    for s in (-1, 1):
        for k in range(4): palm(s * 6.2, -20 + k * 3.6, R.uniform(5.5, 7.0), M, seed=k + (10 if s > 0 else 0))
    for (x, y) in ((-14, -8), (14, -9), (-17, -14), (16, -15)): ball((x, y, 0.7), 1.0, M['hedge'], sub=3, sq=(1.3, 1.3, 0.8))
    LM = leaf_mat(); BK = tex_mat('bark', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
    for (x, y, s, sd) in ((-22, 4, 1.7, 1), (22, 6, 1.8, 2), (-30, -10, 1.5, 3), (30, -6, 1.6, 4)): real_tree(x, y, 0, s, LM, BK, seed=sd)
    for k in range(10):                                                           # neighbours' villas far behind the street
        x = -60 + k * 13 + R.uniform(-2, 2); box((x, -45, 2.5), (9, 7, 5), M['white']); box((x, -41.4, 2.3), (5, 0.1, 2.4), M['glass'])


def gate(M, open_=0.0):
    """Gold bar gate between the pillars; open_ 0..1 swings both halves inward."""
    for s in (-1, 1):
        h = bpy.data.objects.new('gate%d' % s, None); bpy.context.collection.objects.link(h); h.location = (s * 3.4, -22.3, 0)
        bars = [box((-s * (0.2 + k * 0.42), 0, 1.25), (0.07, 0.07, 2.3), M['gold']) for k in range(8)]
        bars += [box((-s * 1.7, 0, z), (3.4, 0.08, 0.08), M['gold']) for z in (0.25, 1.3, 2.35)]
        for b in bars: b.location = (b.location.x + s * 3.4, -22.3, b.location.z); b.parent = h; b.matrix_parent_inverse = h.matrix_world.inverted()
        bpy.context.view_layer.update(); h.rotation_euler.z = s * math.radians(-95 * open_)


def build(night=False, morning=False, gate_open=0.0, car_here=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = mats()
    ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)
    grounds(M); mansion(M, lit=night); gate(M, gate_open)
    if car_here: car(0.8, CAR_Y, M, rot=math.radians(8), lights=night)
    if night:
        sky(sc, [(0.5, (0.12, 0.16, 0.34)), (0.56, (0.06, 0.09, 0.24)), (0.85, (0.01, 0.02, 0.08))], 0.9); stars(sc)
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(200))); bpy.context.object.data.energy = 0.6; bpy.context.object.data.color = (0.55, 0.7, 1)
    elif morning:
        physky(sc, 14, -55, strength=0.12, sun_energy=3.6, sun_col=(1, 0.78, 0.55), haze=0.0005)
    else:
        physky(sc, 38, -70, strength=0.09, sun_energy=4.4, sun_col=(1, 0.92, 0.8), haze=0.0003)
        for i, (x, y, z, s) in enumerate(((-140, -500, 160, 200), (120, -560, 220, 240))):
            for k in range(3): cloud((x + R.uniform(-.3, .3) * s, y + k, z + R.uniform(-.1, .2) * s), s * R.uniform(0.5, 0.85), seed=i * 10 + k, strength=0.9)
    return sc, M


# ---------- cast cards ----------
def sprite_png(kind, **pose):
    """Render one cast pose (bugatti_cast) to a PNG card, cached by pose."""
    import hashlib, json, numpy as np
    from PIL import Image
    import bugatti_cast as BC, milo_3d_sets as S
    key = hashlib.md5((kind + json.dumps(pose, sort_keys=True, default=str)).encode()).hexdigest()[:12]; path = os.path.join(SPR, f'{kind}_{key}.png')
    if not os.path.exists(path):
        c = dict(girl=BC.GIRL, thief=BC.THIEF, guard=BC.GUARD, cop=BC.COP)[kind]
        t, _ = S.milo_sprite(c, **pose)
        pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
        im = Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8), 'RGBA'); im.crop(im.getbbox()).save(path)
    return path


def actor(kind, P, cam, h=1.7, **pose):
    return person(sprite_png(kind, **pose), P, h, cam, bpy.data.collections['chars'])


# ---------- test shots ----------
def shot_hook():                     # night: the car is back in the driveway, masked Rio waves beside it
    cam = (2.6, -15.6, 1.7); sc, M = build(night=True)
    actor('thief', (-1.0, CAR_Y - 2.4, 0), cam, eyes='open', mouth='smirk', arm_r=(-160, 0.62))
    camera(sc, cam, (-0.2, CAR_Y - 0.5, 1.15), 28); return sc


def shot_police():                   # day: the girl on her phone in the doorway, the officer writes, the car is back behind him
    cam = (-1.2, -15.8, 1.5); sc, M = build()
    actor('girl', (-1.0, -7.4, 0), cam, eyes='open', mouth='O', arm_r=(-150, 0.5))
    actor('cop', (-2.7, -11.4, 0), cam, eyes='open', mouth='line', arm_l=(-100, 0.6))
    camera(sc, cam, (-0.6, -8.0, 1.3), 30); return sc


def shot_guards():                   # morning: empty spot, two guards with coffee and croissants
    cam = (0.4, -14.4, 1.5); sc, M = build(morning=True, car_here=False)
    actor('guard', (-0.6, CAR_Y - 1.0, 0), cam, eyes='half', mouth='smile', arm_r=(-140, 0.6))
    actor('guard', (1.4, CAR_Y - 0.6, 0), cam, eyes='open', mouth='line', arm_l=(-130, 0.6))
    camera(sc, cam, (0.4, CAR_Y - 0.6, 1.2), 30); return sc


SHOTS = dict(hook=shot_hook, police=shot_police, guards=shot_guards)
EXPO = dict(hook=-0.2, police=-0.5, guards=-0.4)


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

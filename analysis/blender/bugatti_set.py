"""Bugatti thief Short - all sets, built the way the user's reference video (Ferrari, Ricks Clips) builds them, in Rio Clips style.
Reference notes: analysis/rio_clips/bugatti_ferrari_ref_notes.md
  * one HERO angle: car in the middle of a paved courtyard, symmetric villa behind (day / night / morning)
  * car macro inserts (wheel, mirror + air freshener, GPS under seat, envelope on windshield)
  * street = one row of shops, same angle, car parked in front, only the sign icon changes
  * dark garage with a tyre stack; guards on a bench with coffee + croissants
No letters, numbers, logos or badges anywhere (USER_RULES) - signs are icons only.
    python bugatti_set.py SHOT OUT.png [--res 540x960] [--samples 24]
Axes: villa front at y=0 facing -y, courtyard y<0. Street set is far away at y=-400. z up.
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
CAR = (0.0, -8.0)                  # hero parking spot, centre of the courtyard
STREET_Y = -400.0                  # street set origin (far from the villa so they never see each other)


# ---------------- materials ----------------
def floor_mat(name, c1, c2, mortar, scale=0.5, bump=0.3):
    """Stone slabs on the ground (brick texture on x,y - brick_mat wraps walls, so it can't be used flat)."""
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = 0.75
    tc = nt.nodes.new('ShaderNodeTexCoord'); b = nt.nodes.new('ShaderNodeTexBrick')
    nt.links.new(tc.outputs['Object'], b.inputs['Vector'])
    b.inputs['Color1'].default_value = (*c1, 1); b.inputs['Color2'].default_value = (*c2, 1); b.inputs['Mortar'].default_value = (*mortar, 1)
    b.inputs['Scale'].default_value = scale; b.inputs['Mortar Size'].default_value = 0.012; b.inputs['Brick Width'].default_value = 1.4; b.inputs['Row Height'].default_value = 0.7
    b.offset = 0.5; b.squash = 1.0
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 6; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    nt.links.new(b.outputs['Color'], mx.inputs[6]); nt.links.new(n.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], P.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; nt.links.new(b.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m


def img_mat(name, path, emit=0.0):
    m, nt, P = nodes_mat(name); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.5
    if emit: nt.links.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m


def mats():
    return dict(
        grass=tex_mat('grass', 'noise', (0.08, 0.22, 0.04), (0.2, 0.38, 0.09), scale=0.3, bump=0.4, lo=0.3, hi=0.7),
        court=floor_mat('court', (0.62, 0.55, 0.46), (0.5, 0.44, 0.37), (0.22, 0.2, 0.18), scale=0.45),
        road=tex_mat('road', 'noise', (0.13, 0.13, 0.14), (0.22, 0.22, 0.23), scale=3, bump=0.2),
        walk=floor_mat('walk', (0.55, 0.54, 0.52), (0.48, 0.47, 0.45), (0.3, 0.3, 0.3), scale=0.9),
        line=flat('roadline', (0.9, 0.88, 0.8), 0.6),
        white=tex_mat('render', 'noise', (0.84, 0.82, 0.78), (0.92, 0.9, 0.86), scale=1.5, bump=0.05),
        cream=tex_mat('cream', 'noise', (0.8, 0.72, 0.6), (0.88, 0.8, 0.68), scale=2, bump=0.05),
        wood=tex_mat('cladding', 'wave', (0.3, 0.16, 0.08), (0.5, 0.29, 0.14), scale=3.0, mapscale=(1, 0.05, 1), bump=0.2),
        stone=brick_mat('stonewall', (0.62, 0.56, 0.48), (0.52, 0.46, 0.39), mortar=(0.3, 0.28, 0.25), scale=1.6),
        glass=flat('glass', (0.06, 0.1, 0.15), 0.04, metal=0.5), glasslit=flat('glasslit', (1.0, 0.72, 0.4), 0.3, emit=1.6),
        frame=flat('frame', (0.07, 0.07, 0.08), 0.4, metal=0.6), gold=flat('gold', (0.85, 0.62, 0.2), 0.25, metal=1.0),
        hedge=tex_mat('hedge', 'noise', (0.05, 0.18, 0.04), (0.14, 0.32, 0.07), scale=4, bump=0.6),
        pot=tex_mat('pot', 'noise', (0.24, 0.22, 0.2), (0.32, 0.3, 0.27), scale=5, bump=0.2),
        palm=tex_mat('palmtrunk', 'wave', (0.34, 0.26, 0.17), (0.46, 0.37, 0.25), scale=6, mapscale=(0.02, 0.02, 1), bump=0.4),
        frond=tex_mat('frond', 'noise', (0.1, 0.3, 0.06), (0.22, 0.46, 0.1), scale=6, bump=0.3),
        lamp=flat('lamp', (1.0, 0.85, 0.6), 0.3, emit=6.0),
        paint=flat('paint_blue', (0.015, 0.05, 0.3), 0.12, metal=0.7), paint2=flat('paint_light', (0.22, 0.42, 0.85), 0.15, metal=0.7),
        tyre=flat('tyre', (0.03, 0.03, 0.035), 0.8), rim=flat('rim', (0.78, 0.79, 0.81), 0.15, metal=1.0), caliper=flat('caliper', (0.05, 0.2, 0.75), 0.3),
        headl=flat('headl', (1.0, 0.98, 0.9), 0.2, emit=5.0), headoff=flat('headoff', (0.85, 0.88, 0.92), 0.05, metal=0.8),
        tail=flat('tail', (1.0, 0.08, 0.06), 0.3, emit=3.0),
        carglass=flat('carglass', (0.03, 0.04, 0.06), 0.03, metal=0.6), grille=flat('grille', (0.05, 0.05, 0.06), 0.4, metal=0.8),
        leather=tex_mat('leather', 'noise', (0.16, 0.07, 0.04), (0.24, 0.11, 0.06), scale=80, bump=0.15),
        dash=flat('dash', (0.06, 0.06, 0.07), 0.6), fresh=flat('freshener', (0.15, 0.55, 0.2), 0.7),
        paper=flat('paper', (0.95, 0.93, 0.86), 0.7), seal=flat('seal', (0.75, 0.05, 0.06), 0.3),
        gps=flat('gps', (0.05, 0.05, 0.06), 0.4), led=flat('led', (0.1, 1.0, 0.3), 0.3, emit=8.0),
        concrete=tex_mat('concrete', 'noise', (0.2, 0.2, 0.21), (0.3, 0.3, 0.31), scale=4, bump=0.15),
        darkwall=tex_mat('darkwall', 'noise', (0.12, 0.12, 0.13), (0.18, 0.18, 0.19), scale=3, bump=0.1),
        red=flat('redpaint', (0.6, 0.05, 0.05), 0.4), steel=flat('steel', (0.5, 0.5, 0.52), 0.3, metal=1.0),
        bench=tex_mat('benchwood', 'wave', (0.35, 0.2, 0.1), (0.5, 0.3, 0.15), scale=4, mapscale=(0.05, 1, 1), bump=0.2),
        croissant=flat('croissant', (0.85, 0.52, 0.18), 0.6), cup=flat('cup', (0.95, 0.95, 0.93), 0.4), lid=flat('lid', (0.3, 0.18, 0.1), 0.4))


def rbox(c, size, m, bevel=0.15, rot=0.0, segs=4):
    """Box with rounded edges (bevel modifier)."""
    o = box(c, size, m, rot); bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); return o


def group(name, parts, loc, rot):
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent = root
    root.location = loc; root.rotation_euler.z = rot; return root


# ---------------- the car (blue two-tone hypercar, no badge) ----------------
def wheel(x, y, s, M):
    out = [cyl((x, y, 0.4), 0.42, 0.34, M['tyre'], rot=(0, math.pi / 2, 0), v=40)]
    hx = x + s * 0.17
    out.append(cyl((hx, y, 0.4), 0.3, 0.03, M['grille'], rot=(0, math.pi / 2, 0), v=32))                    # dark rim well
    bpy.ops.mesh.primitive_torus_add(major_radius=0.285, minor_radius=0.025, location=(hx + s * 0.01, y, 0.4), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.data.materials.append(M['rim']); bpy.ops.object.shade_smooth(); out.append(o)              # rim lip ring
    for k in range(6):                                                                                     # 6 silver spokes
        a = k * math.pi / 3; o = box((hx + s * 0.035, y + math.cos(a) * 0.14, 0.4 + math.sin(a) * 0.14), (0.04, 0.08, 0.28), M['rim'])
        o.rotation_euler = (a + math.pi / 2, 0, 0); out.append(o)
    out.append(cyl((hx + s * 0.03, y, 0.4), 0.06, 0.03, M['rim'], rot=(0, math.pi / 2, 0), v=16))
    out.append(box((hx - s * 0.02, y + 0.16, 0.48), (0.03, 0.12, 0.2), M['caliper']))                      # blue brake caliper
    return out


def car(x, y, M, rot=0.0, lights=False, envelope=False):
    p = []
    p.append(rbox((0, 0, 0.42), (2.0, 4.4, 0.4), M['paint'], bevel=0.18, segs=6))                          # low skirt
    p.append(ball((0, 0, 0.62), 1.0, M['paint'], sub=4, sq=(1.03, 2.3, 0.37)))                               # sleek body
    for s in (-1, 1):
        p.append(ball((s * 0.94, 0.2, 0.62), 1.0, M['paint2'], sub=4, sq=(0.1, 1.0, 0.29)))                  # light-blue side curve
        p.append(ball((s * 0.96, 0.7, 0.62), 1.0, M['grille'], sub=3, sq=(0.08, 0.35, 0.15)))                # side air intake
        p.append(ball((s * 0.86, -0.75, 1.0), 1.0, M['paint'], sub=3, sq=(0.14, 0.08, 0.06)))                # mirror
        p.append(rbox((s * 0.66, -2.13, 0.64), (0.46, 0.1, 0.11), M['headl'] if lights else M['headoff'], bevel=0.04))   # headlights
        p.append(rbox((s * 0.55, 2.22, 0.64), (0.7, 0.08, 0.06), M['tail'], bevel=0.02))                     # tail light bar
        for wy in (-1.42, 1.42): p += wheel(s * 0.98, wy, s, M)
    p.append(ball((0, 0.2, 0.9), 1.0, M['carglass'], sub=4, sq=(0.7, 1.25, 0.34)))                          # glass bubble cabin
    p.append(rbox((0, 0.3, 1.22), (0.07, 1.7, 0.05), M['paint2'], bevel=0.02))                               # roof fin
    p.append(rbox((0, -2.22, 0.5), (0.44, 0.1, 0.32), M['grille'], bevel=0.13, segs=6))                    # horseshoe grille, plain
    p.append(rbox((0, -2.25, 0.5), (0.36, 0.06, 0.25), M['rim'], bevel=0.11, segs=6))                      # its chrome surround
    p.append(rbox((0, -2.29, 0.5), (0.3, 0.06, 0.2), M['grille'], bevel=0.09, segs=6))
    if envelope:                                                                                           # envelope on the windshield
        e = box((0.25, -0.9, 1.06), (0.62, 0.42, 0.02), M['paper']); e.rotation_euler = (math.radians(-28), 0, math.radians(8)); p.append(e)
        f = ball((0.25, -0.93, 1.085), 0.07, M['seal'], sub=2, sq=(1, 1, 0.35)); f.rotation_euler = (math.radians(-28), 0, 0); p.append(f)
    return group('car', p, (x, y, 0), rot)


# ---------------- plants ----------------
def palm(x, y, h, M, seed=0):
    rr = random.Random(seed); bend = rr.uniform(-0.4, 0.4); pts = []
    for k in range(7):
        t = k / 6; pts.append((x + bend * t * t * h * 0.15, y, h * t))
    for a, b in zip(pts, pts[1:]):
        c = [(a[i] + b[i]) / 2 for i in range(3)]; d = Vector(b) - Vector(a)
        o = cyl(c, 0.22 - 0.06 * a[2] / h, d.length + 0.05, M['palm'], v=10); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    top = pts[-1]
    for k in range(10):
        ang = k * 2 * math.pi / 10 + rr.uniform(-0.2, 0.2); L = rr.uniform(2.0, 2.6)
        o = ball((top[0] + math.cos(ang) * L * 0.5, top[1] + math.sin(ang) * L * 0.5, top[2] - 0.25), 1, M['frond'], sub=2, sq=(L * 0.5, 0.3, 0.06))
        o.rotation_euler = (0, rr.uniform(0.25, 0.45), ang)


def planter(x, y, M, tall=True):
    rbox((x, y, 0.45), (1.1, 1.1, 0.9), M['pot'], bevel=0.05)
    if tall:                                                                                # clipped cone tree (topiary)
        cyl((x, y, 1.0), 0.06, 0.5, M['palm'])
        cyl((x, y, 2.1), 0.55, 1.9, M['hedge'], v=16, r2=0.05)
    else: ball((x, y, 1.15), 0.6, M['hedge'], sub=3)


# ---------------- hero villa + courtyard ----------------
def villa(M, lit=False):
    g = M['glasslit'] if lit else M['glass']
    box((0, 3.0, 2.1), (26, 6.0, 4.2), M['white'])                                   # ground floor
    box((0, 3.4, 6.2), (22, 5.2, 4.0), M['white'])                                   # upper floor (set back)
    box((0, 2.7, 8.35), (24.5, 7.0, 0.3), M['white']); box((0, 2.7, 8.18), (24.3, 6.8, 0.06), M['wood'])   # roof slab + wood soffit
    box((0, 0.2, 4.35), (27, 1.6, 0.3), M['white']); box((0, 0.2, 4.19), (26.8, 1.5, 0.04), M['wood'])     # first-floor slab / canopy
    # centre entrance tower: wood cladding, tall glass double door, gold bars
    box((0, -0.35, 3.0), (5.4, 0.7, 6.0), M['wood'])
    box((0, -0.72, 1.6), (2.6, 0.06, 3.2), g)
    for xx in (-1.3, 0, 1.3): box((xx, -0.76, 1.6), (0.08, 0.06, 3.2), M['frame'])
    for xx in (-0.15, 0.15): box((xx, -0.8, 1.5), (0.05, 0.05, 1.2), M['gold'])
    box((0, -0.76, 3.25), (2.7, 0.06, 0.1), M['frame'])
    for k in range(3): box((0, -1.3 - k * 0.45, 0.06 + (2 - k) * 0.12), (9.0, 0.45, 0.12 + (2 - k) * 0.24), M['white'])   # wide steps
    # wings: big glass walls with mullions (ground) + glass band (upper) + glass balcony rail
    for s in (-1, 1):
        cx = s * 7.6
        box((cx, -0.02, 1.95), (9.0, 0.08, 3.5), g)
        for k in range(6): box((cx - 4.5 + k * 1.8, -0.07, 1.95), (0.08, 0.06, 3.5), M['frame'])
        box((s * 6.5, 0.78, 6.1), (7.6, 0.08, 3.0), g)
        for k in range(5): box((s * 6.5 - 3.8 + k * 1.9, 0.73, 6.1), (0.08, 0.06, 3.0), M['frame'])
        box((s * 6.5, -0.5, 5.0), (8.6, 0.05, 1.0), M['glass'])                       # balcony glass rail
        box((s * 6.5, -0.5, 5.52), (8.6, 0.08, 0.06), M['frame'])
        box((s * 12.6, 3.0, 2.1), (0.8, 6.2, 4.2), M['stone'])                        # stone end walls
        for xx in (s * 3.2, s * 12.0):                                                # wall lamps
            box((xx, -0.15, 3.0), (0.2, 0.15, 0.5), M['lamp'])
            if lit: bpy.ops.object.light_add(type='POINT', location=(xx, -0.8, 3.0)); bpy.context.object.data.energy = 150; bpy.context.object.data.color = (1, 0.78, 0.5)
        planter(s * 3.6, -1.6, M); planter(s * 5.0, -1.6, M, tall=False)
    if lit:
        for xx in (-7.6, 7.6, -6.5, 6.5):                                             # warm room light spilling out
            bpy.ops.object.light_add(type='AREA', location=(xx, 0.6, 2.0 if abs(xx) > 7 else 6.0)); o = bpy.context.object
            o.data.energy = 300; o.data.size = 6; o.data.color = (1, 0.72, 0.42); o.rotation_euler = (math.radians(-90), 0, 0)


def courtyard(M, lit=False):
    plane((0, -10, 0), 200, 200, M['grass'], apply=True)
    plane((0, -9.5, 0.01), 30, 19, M['court'], apply=True)                          # paved courtyard (one plane: no overlaps!)
    for s in (-1, 1):
        box((s * 15.4, -9.5, 0.6), (0.6, 19, 1.2), M['stone']); box((s * 15.4, -9.5, 1.45), (0.9, 19, 0.6), M['hedge'])
        for k in range(4): palm(s * 13.6, -16 + k * 4.2, R.uniform(6.0, 7.5), M, seed=k + (10 if s > 0 else 0))
        palm(s * 14.5, 5.0, 9.0, M, seed=30 + s)
        for k in range(3):                                                             # ground uplights along the side walls
            box((s * 14.6, -15 + k * 5, 0.1), (0.25, 0.25, 0.2), M['lamp'])
            if lit: bpy.ops.object.light_add(type='SPOT', location=(s * 14.6, -15 + k * 5, 0.3), rotation=(0, 0, 0)); o = bpy.context.object; o.data.energy = 120; o.data.color = (1, 0.8, 0.55); o.data.spot_size = 1.2
    LM = leaf_mat(); BK = tex_mat('bark', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
    for (x, y, sc_, sd) in ((-22, 8, 2.0, 1), (22, 9, 2.1, 2), (-28, -2, 1.7, 3), (28, -4, 1.8, 4)): real_tree(x, y, 0, sc_, LM, BK, seed=sd)
    gate(M)


def gate(M, open_=0.0):
    for s in (-1, 1):
        rbox((s * 4.2, -19.2, 1.5), (1.0, 1.0, 3.0), M['stone'], bevel=0.05); box((s * 4.2, -19.2, 3.1), (1.2, 1.2, 0.2), M['white'])
        box((s * 9.8, -19.2, 0.9), (10.2, 0.6, 1.8), M['stone'])
        h = bpy.data.objects.new('gate%d' % s, None); bpy.context.collection.objects.link(h); h.location = (s * 3.7, -19.2, 0)
        bars = [box((s * 3.7 - s * (0.2 + k * 0.45), -19.2, 1.3), (0.07, 0.07, 2.4), M['gold']) for k in range(8)]
        bars += [box((s * 3.7 - s * 1.85, -19.2, z), (3.7, 0.08, 0.08), M['gold']) for z in (0.25, 1.35, 2.45)]
        for b in bars: b.parent = h; b.matrix_parent_inverse = h.matrix_world.inverted()
        h.rotation_euler.z = s * math.radians(-95 * open_)
    plane((0, -24, 0.012), 200, 8, M['road'], apply=True)


def lighting(sc, tod):
    if tod == 'night':
        sky(sc, [(0.5, (0.1, 0.13, 0.3)), (0.56, (0.05, 0.08, 0.22)), (0.85, (0.01, 0.02, 0.07))], 0.9); stars(sc)
        bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(200))); bpy.context.object.data.energy = 0.5; bpy.context.object.data.color = (0.55, 0.7, 1)
    elif tod == 'morning':
        physky(sc, 14, -55, strength=0.1, sun_energy=3.4, sun_col=(1, 0.8, 0.58), haze=0.0004)
    else:
        physky(sc, 42, -60, strength=0.08, sun_energy=3.8, sun_col=(1, 0.93, 0.82), haze=0.0003)
        for i, (x, y, z, s) in enumerate(((-140, 500, 170, 200), (130, 560, 220, 240))):
            for k in range(3): cloud((x + R.uniform(-.3, .3) * s, y + k, z + R.uniform(-.1, .2) * s), s * R.uniform(0.5, 0.85), seed=i * 10 + k, strength=0.9)


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch); return sc, mats()


def hero(tod='day', car_here=True, lights=False, envelope=False):
    sc, M = new_scene(); lit = tod == 'night'
    villa(M, lit); courtyard(M, lit); lighting(sc, tod)
    if car_here: car(CAR[0], CAR[1], M, rot=math.radians(-24), lights=lights, envelope=envelope)
    return sc, M


# ---------------- street: one row of shops, sign icon changes ----------------
ICONS = ('bed', 'fork', 'plane', 'tooth', 'bag')
SIGN_COL = dict(bed=(26, 38, 70), fork=(110, 30, 30), plane=(20, 70, 90), tooth=(30, 110, 120), bag=(70, 40, 90))


def icon_png(kind):
    """Sign panel: cream icon on a coloured board. No letters."""
    from PIL import Image, ImageDraw
    path = os.path.join(SPR, f'icon_{kind}.png')
    if os.path.exists(path): return path
    W, H = 768, 192; im = Image.new('RGB', (W, H), SIGN_COL[kind]); d = ImageDraw.Draw(im); C = (245, 232, 200); cx, cy = W // 2, H // 2
    d.rectangle([6, 6, W - 7, H - 7], outline=(214, 170, 80), width=8)
    if kind == 'bed':
        d.rectangle([cx - 110, cy - 10, cx + 110, cy + 30], fill=C); d.rectangle([cx - 110, cy - 60, cx - 96, cy + 60], fill=C); d.rectangle([cx + 96, cy - 20, cx + 110, cy + 60], fill=C)
        d.ellipse([cx - 90, cy - 46, cx - 40, cy - 12], fill=C); d.rounded_rectangle([cx - 30, cy - 40, cx + 100, cy - 8], 12, fill=C)
    elif kind == 'fork':
        d.rectangle([cx - 60, cy - 30, cx - 50, cy + 70], fill=C)
        for k in range(4): d.rectangle([cx - 78 + k * 12, cy - 70, cx - 72 + k * 12, cy - 25], fill=C)
        d.rectangle([cx - 78, cy - 34, cx - 32, cy - 22], fill=C)
        d.rectangle([cx + 50, cy - 10, cx + 60, cy + 70], fill=C); d.pieslice([cx + 36, cy - 75, cx + 76, cy + 10], 180, 360, fill=C); d.rectangle([cx + 50, cy - 40, cx + 62, cy], fill=C)
        d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=C, width=8)
    elif kind == 'plane':
        d.polygon([(cx - 120, cy + 6), (cx + 110, cy - 6), (cx + 130, cy), (cx + 110, cy + 8), (cx - 120, cy + 16)], fill=C)
        d.polygon([(cx + 10, cy), (cx - 40, cy - 70), (cx - 15, cy - 70), (cx + 50, cy)], fill=C)
        d.polygon([(cx + 10, cy + 10), (cx - 40, cy + 75), (cx - 15, cy + 75), (cx + 50, cy + 10)], fill=C)
        d.polygon([(cx - 110, cy + 8), (cx - 130, cy - 35), (cx - 112, cy - 35), (cx - 90, cy + 6)], fill=C)
    elif kind == 'tooth':
        d.ellipse([cx - 60, cy - 70, cx + 4, cy - 10], fill=C); d.ellipse([cx - 4, cy - 70, cx + 60, cy - 10], fill=C)
        d.rectangle([cx - 58, cy - 40, cx + 58, cy + 10], fill=C)
        d.polygon([(cx - 58, cy + 5), (cx - 40, cy + 72), (cx - 18, cy + 72), (cx, cy + 20), (cx + 18, cy + 72), (cx + 40, cy + 72), (cx + 58, cy + 5)], fill=C)
        for s in (-1, 1): d.polygon([(cx + s * 120, cy - 20), (cx + s * 108, cy), (cx + s * 120, cy + 20), (cx + s * 132, cy)], fill=(214, 170, 80))   # sparkles
    elif kind == 'bag':
        d.rounded_rectangle([cx - 60, cy - 30, cx + 60, cy + 72], 10, fill=C); d.arc([cx - 34, cy - 74, cx + 34, cy - 4], 180, 360, fill=C, width=10)
    im.save(path); return path


def shopfront(x, kind, M):
    """3-storey modern block: glass grid upstairs, shop window + door + awning + icon sign at street level."""
    wall = M['cream'] if kind in ('fork', 'bag') else M['white']
    box((x, 6, 6), (13.6, 12, 12), wall)
    for fy in (5.2, 8.4, 11.2):                                                        # upper window rows
        for k in range(5): box((x - 5.2 + k * 2.6, -0.02, fy), (1.9, 0.08, 2.0), M['glass'])
    box((x - 2.5, -0.02, 1.7), (6.5, 0.08, 3.0), M['glasslit'] if kind != 'tooth' else M['glass'])  # shop window
    box((x + 3.6, -0.02, 1.5), (2.0, 0.1, 2.9), M['frame']); box((x + 3.6, -0.08, 1.5), (1.6, 0.06, 2.5), M['glass'])
    aw = flat('awning_' + kind, tuple(c / 255 * 0.9 for c in SIGN_COL[kind]), 0.6)
    o = box((x, -1.0, 3.4), (13.0, 2.0, 0.08), aw); o.rotation_euler.x = math.radians(-14)
    sg = plane((x, -0.17, 4.3), 7.6, 1.9, img_mat('sign_' + kind, icon_png(kind), emit=1.4), rot=(math.radians(90), 0, 0))
    box((x, -0.08, 4.3), (7.9, 0.1, 2.1), M['frame'])
    for s in (-1, 1): box((x + s * 6.75, -0.1, 6), (0.12, 0.3, 12), M['frame'])     # building edge pilasters


def street(kind='bed', tod='day', car_here=True):
    sc, M = new_scene(); x0 = 0.0
    plane((0, -12, 0), 300, 60, M['grass'], apply=True)
    plane((0, -2.5, 0.15), 120, 5, M['walk'], apply=True); box((0, -5.0, 0.075), (120, 0.25, 0.15), M['white'])   # pavement + kerb
    plane((0, -12, 0.01), 120, 14, M['road'], apply=True)
    plane((0, -23, 0.15), 120, 8, M['walk'], apply=True); box((0, -19.0, 0.075), (120, 0.25, 0.15), M['white'])
    for k in range(-6, 7): box((k * 6, -12, 0.02), (2.5, 0.15, 0.01), M['line'])
    for i, kd in enumerate(ICONS):                                                     # the whole row exists; the camera picks one shop
        shopfront((i - ICONS.index(kind)) * 14 + x0, kd, M)
    for s in (-1, 1):                                                                  # street lamps + trees in pots on the pavement
        cyl((s * 6.9, -4.4, 2.5), 0.07, 5.0, M['frame']); box((s * 6.9, -4.0, 5.0), (0.3, 0.9, 0.12), M['frame']); box((s * 6.9, -3.7, 4.92), (0.24, 0.3, 0.04), M['lamp'])
        planter(s * 5.0, -4.2, M, tall=False)
    for k in range(8): box((-50 + k * 14, 40, 12), (12, 10, 24 + (k % 3) * 8), M['white'])   # skyline behind
    lighting(sc, tod)
    if car_here: car(-0.3, -7.2, M, rot=math.radians(-90 + 16), lights=(tod == 'night'))
    return sc, M


# ---------------- garage ----------------
def garage():
    sc, M = new_scene()
    plane((0, 0, 0), 14, 14, M['concrete'], apply=True)
    box((0, 7, 3), (14, 0.3, 6), M['darkwall']); box((-7, 0, 3), (0.3, 14, 6), M['darkwall']); box((7, 0, 3), (0.3, 14, 6), M['darkwall']); box((0, 0, 6.1), (14, 14, 0.2), M['darkwall'])
    box((0, 6.84, 2.4), (6, 0.04, 2.0), M['steel'])                                    # tool board
    for k in range(8): box((-2.6 + k * 0.75, 6.8, 2.4 + (k % 2) * 0.3), (0.08, 0.06, 0.7 + (k % 3) * 0.2), M['red'] if k % 3 == 0 else M['frame'])
    rbox((-5.2, 6.2, 0.6), (2.4, 1.0, 1.2), M['red'], bevel=0.04)                     # red tool chest
    for j, (tx, ty) in enumerate(((-4.6, 2.0), (-4.0, 3.4))):                         # tyre stacks
        for k in range(4 - j):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.15, location=(tx, ty, 0.16 + k * 0.3)); o = bpy.context.object; o.data.materials.append(M['tyre']); bpy.ops.object.shade_smooth()
    cyl((4.6, 3.0, 0.35), 0.22, 0.7, M['seal'], v=24); cyl((4.6, 3.0, 0.75), 0.05, 0.12, M['frame'])  # oil can
    for xx in (-2.5, 2.5):                                                             # ceiling strip lights
        box((xx, 1, 5.95), (0.2, 5, 0.06), M['lamp'])
        bpy.ops.object.light_add(type='AREA', location=(xx, 1, 5.8)); o = bpy.context.object; o.data.energy = 380; o.data.size = 4; o.data.color = (1, 0.95, 0.85)
    sky(sc, [(0.5, (0.02, 0.02, 0.03)), (0.9, (0.01, 0.01, 0.02))], 0.5)
    car(0.3, 1.5, M, rot=math.radians(-30))
    return sc, M


# ---------------- car interior insert (mirror + air freshener, GPS under the seat) ----------------
def interior(tod='day', gps=False):
    sc, M = hero(tod, car_here=False)
    ox, oy = CAR
    box((ox, oy - 1.2, 0.85), (1.9, 0.6, 0.35), M['dash'])                              # dashboard
    for s in (-1, 1):
        rbox((ox + s * 0.45, oy + 0.2, 0.55), (0.6, 0.6, 0.2), M['leather'], bevel=0.06)      # seat base
        o = rbox((ox + s * 0.45, oy + 0.55, 0.95), (0.58, 0.18, 0.8), M['leather'], bevel=0.08); o.rotation_euler.x = math.radians(-12)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.025, location=(ox - 0.45, oy - 0.85, 1.0), rotation=(math.radians(70), 0, 0)); o = bpy.context.object; o.data.materials.append(M['dash'])
    o = box((ox - 1.0, oy - 0.95, 1.2), (0.04, 0.6, 0.5), M['paint']); o.rotation_euler.y = math.radians(-20)   # door + window frame
    box((ox, oy - 1.0, 1.45), (0.32, 0.04, 0.09), M['dash']); cyl((ox, oy - 1.0, 1.52), 0.012, 0.08, M['dash'])  # rear-view mirror
    cyl((ox, oy - 1.0, 1.36), 0.003, 0.14, M['frame'])
    box((ox, oy - 0.9, 1.6), (2.0, 1.4, 0.06), M['dash'])                                  # roof lining
    for s in (-1, 1):                                                                  # A-pillars framing the windshield
        o = box((ox + s * 0.9, oy - 1.25, 1.2), (0.12, 0.1, 0.9), M['paint']); o.rotation_euler.x = math.radians(-35)
    box((ox, oy - 1.65, 0.98), (2.0, 0.5, 0.04), M['paint'])                            # bonnet seen through the glass                                 # string
    o = cyl((ox, oy - 1.0, 1.21), 0.07, 0.17, M['fresh'], v=3, r2=0.005); o.rotation_euler.x = math.radians(90); o.rotation_euler.z = math.radians(30)   # tree freshener
    if gps:
        box((ox + 0.45, oy - 0.05, 0.4), (0.14, 0.09, 0.04), M['gps']); box((ox + 0.45, oy + 0.2, 0.36), (0.04, 0.7, 0.03), M['steel']); box((ox + 0.49, oy - 0.1, 0.425), (0.02, 0.02, 0.01), M['led'])
    return sc, M


# ---------------- cast cards ----------------
def sprite_png(kind, **pose):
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


# ---------------- test shots (one per set) ----------------
HERO_CAM = ((0.0, -15.8, 1.4), (0.0, -3.0, 4.3), 24)


def s_hero_day():
    sc, M = hero('day'); camera(sc, *HERO_CAM); return sc


def s_hero_night():
    sc, M = hero('night', lights=True); cam = HERO_CAM[0]
    actor('thief', (2.6, CAR[1] - 0.6, 0), cam, eyes='open', mouth='smirk', arm_l=(-150, 0.62)); camera(sc, *HERO_CAM); return sc


def s_girl_mcu():
    sc, M = hero('day'); cam = (0.9, CAR[1] - 4.6, 1.55)
    actor('girl', (0.9, CAR[1] - 2.6, 0), cam, eyes='open', mouth='O', arm_r=(-150, 0.5))
    camera(sc, cam, (0.9, CAR[1] - 2.6, 1.45), 30, focus=(0.9, CAR[1] - 2.6, 1.4), fstop=2.8); return sc


def s_wheel():
    sc, M = hero('day'); car_o = bpy.data.objects['car']; bpy.context.view_layer.update(); W_ = car_o.matrix_world
    tgt = W_ @ Vector((-1.15, -1.42, 0.42)); cam = W_ @ Vector((-2.9, -2.6, 0.55))
    camera(sc, tuple(cam), tuple(tgt), 42, focus=tuple(tgt), fstop=2.2); return sc


def s_freshener():
    sc, M = interior('day'); cam = (CAR[0] + 0.12, CAR[1] - 0.25, 1.25)
    camera(sc, cam, (CAR[0], CAR[1] - 1.0, 1.3), 30, focus=(CAR[0], CAR[1] - 1.0, 1.25), fstop=2.4); return sc


def s_gps():
    sc, M = interior('day', gps=True); cam = (CAR[0] + 0.25, CAR[1] - 0.6, 0.8)
    camera(sc, cam, (CAR[0] + 0.47, CAR[1] - 0.08, 0.4), 32, focus=(CAR[0] + 0.47, CAR[1] - 0.08, 0.4), fstop=2.0); return sc


def s_envelope():
    sc, M = hero('morning', envelope=True)
    import mathutils
    car_o = bpy.data.objects['car']; bpy.context.view_layer.update()
    tgt = car_o.matrix_world @ Vector((0.25, -0.9, 1.02)); cam = car_o.matrix_world @ Vector((0.5, -2.3, 2.3))
    camera(sc, tuple(cam), tuple(tgt), 38, focus=tuple(tgt), fstop=2.0); return sc


def s_guards():
    sc, M = hero('morning', car_here=False); cam = (1.0, -9.0, 1.2)
    box((1.0, -2.6, 0.45), (2.8, 0.6, 0.08), M['bench']); box((1.0, -2.35, 0.75), (2.8, 0.08, 0.5), M['bench'])
    for xx in (-0.2, 2.2): box((xx, -2.6, 0.22), (0.08, 0.5, 0.44), M['frame'])
    for xx, kind in ((0.1, 'smile'), (1.9, 'smile')):
        actor('guard', (xx, -2.75, 0.1), cam, h=1.7, legs='sit', eyes='closed', mouth=kind, arm_r=(-150, 0.5))
    cyl((1.0, -2.6, 0.55), 0.05, 0.12, M['cup'], v=16); cyl((1.0, -2.6, 0.62), 0.052, 0.02, M['lid'], v=16)
    o = ball((0.75, -2.62, 0.53), 0.12, M['croissant'], sub=3, sq=(1.3, 0.6, 0.45)); o.rotation_euler.z = 0.3
    camera(sc, cam, (1.0, -2.6, 1.1), 30); return sc


def s_street_hotel():
    sc, M = street('bed'); camera(sc, (0.0, -16.5, 1.4), (0.0, 0.0, 4.2), 24); return sc


def s_street_dentist():
    sc, M = street('tooth'); camera(sc, (0.0, -16.5, 1.4), (0.0, 0.0, 4.2), 24); return sc


def s_garage():
    sc, M = garage(); cam = (2.8, -5.8, 1.6)
    actor('thief', (-1.9, -0.6, 0), cam, eyes='open', mouth='smile', arm_r=(-140, 0.6))
    camera(sc, cam, (-0.2, 1.8, 1.0), 24); return sc


SHOTS = dict(hero_day=s_hero_day, hero_night=s_hero_night, girl_mcu=s_girl_mcu, wheel=s_wheel, freshener=s_freshener, gps=s_gps,
             envelope=s_envelope, guards=s_guards, street_hotel=s_street_hotel, street_dentist=s_street_dentist, garage=s_garage)
EXPO = dict(hero_night=0.0, garage=-0.5, freshener=-0.3, gps=-0.2)


def render(sc, out, res, samples, expo):
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = expo
    sc.render.filepath = out; t0 = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t0


if __name__ == '__main__':
    a = sys.argv[1:]; shot, out = a[0], a[1]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 24
    sc = SHOTS[shot](); dt = render(sc, out, res, smp, EXPO.get(shot, -0.4)); postgrade(out); bloom(out); print('render shot', shot, round(dt, 1), 's')

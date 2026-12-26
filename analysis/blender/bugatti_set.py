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
CAR = (0.0, -10.0)                  # hero parking spot, centre of the courtyard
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
        court=crazy_mat('court', [(0.55, 0.42, 0.32), (0.66, 0.56, 0.44), (0.47, 0.4, 0.36), (0.6, 0.47, 0.35), (0.42, 0.33, 0.27), (0.7, 0.6, 0.5)]),
        stucco=tex_mat('stucco', 'noise', (0.78, 0.48, 0.32), (0.86, 0.56, 0.38), scale=3, bump=0.08),
        stucco2=tex_mat('stucco2', 'noise', (0.86, 0.64, 0.44), (0.92, 0.72, 0.52), scale=3, bump=0.08),
        trim=flat('trim', (0.86, 0.82, 0.74), 0.6), tiles=tex_mat('tiles', 'wave', (0.5, 0.17, 0.08), (0.72, 0.3, 0.14), scale=14, mapscale=(0.02, 0.02, 1), bump=0.6),
        shutter=flat('shutter', (0.05, 0.42, 0.45), 0.5), shutterdk=flat('shutterdk', (0.03, 0.28, 0.3), 0.5), iron=flat('iron', (0.05, 0.05, 0.06), 0.4, metal=0.6),
        doorwood=tex_mat('doorwood', 'wave', (0.25, 0.12, 0.05), (0.38, 0.2, 0.09), scale=5, mapscale=(1, 0.05, 0.05), bump=0.3),
        bougain=tex_mat('bougain', 'noise', (0.55, 0.03, 0.3), (0.82, 0.12, 0.48), scale=12, bump=0.6), leaf=tex_mat('leafy', 'noise', (0.07, 0.24, 0.05), (0.15, 0.38, 0.08), scale=10, bump=0.5),
        lavender=tex_mat('lavender', 'noise', (0.36, 0.22, 0.62), (0.55, 0.4, 0.8), scale=14, bump=0.6), cypress=tex_mat('cypress', 'noise', (0.04, 0.15, 0.06), (0.1, 0.26, 0.1), scale=6, bump=0.7),
        soil=tex_mat('soil', 'noise', (0.16, 0.1, 0.06), (0.24, 0.16, 0.1), scale=8, bump=0.3),
        terra=tex_mat('terra', 'noise', (0.62, 0.26, 0.16), (0.7, 0.32, 0.2), scale=3, bump=0.08), mint=tex_mat('mint', 'noise', (0.5, 0.74, 0.62), (0.58, 0.8, 0.68), scale=3, bump=0.08),
        sky=tex_mat('skyblue', 'noise', (0.45, 0.62, 0.8), (0.52, 0.7, 0.86), scale=3, bump=0.08), sand=tex_mat('sand', 'noise', (0.85, 0.72, 0.45), (0.9, 0.78, 0.52), scale=3, bump=0.08),
        neon=flat('neon', (0.0, 0.6, 1.0), 0.3, emit=8.0), yellow=flat('yellowline', (0.95, 0.75, 0.05), 0.6),
        flower_r=flat('flower_r', (0.85, 0.06, 0.1), 0.6), flower_p=flat('flower_p', (0.95, 0.35, 0.65), 0.6), flower_y=flat('flower_y', (1.0, 0.8, 0.1), 0.6),
        road=tex_mat('road', 'noise', (0.13, 0.13, 0.14), (0.22, 0.22, 0.23), scale=3, bump=0.2),
        walk=floor_mat('walk', (0.55, 0.54, 0.52), (0.48, 0.47, 0.45), (0.3, 0.3, 0.3), scale=0.9),
        line=flat('roadline', (0.9, 0.88, 0.8), 0.6),
        white=tex_mat('render', 'noise', (0.84, 0.82, 0.78), (0.92, 0.9, 0.86), scale=1.5, bump=0.05),
        cream=tex_mat('cream', 'noise', (0.8, 0.72, 0.6), (0.88, 0.8, 0.68), scale=2, bump=0.05),
        wood=tex_mat('cladding', 'wave', (0.3, 0.16, 0.08), (0.5, 0.29, 0.14), scale=3.0, mapscale=(1, 0.05, 1), bump=0.2),
        stone=brick_mat('stonewall', (0.62, 0.56, 0.48), (0.52, 0.46, 0.39), mortar=(0.3, 0.28, 0.25), scale=1.6),
        glass=flat('glass', (0.06, 0.1, 0.15), 0.04, metal=0.5), glasslit=flat('glasslit', (1.0, 0.66, 0.34), 0.3, emit=0.5), shopwin=flat('shopwin', (0.55, 0.4, 0.25), 0.2, emit=0.25),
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
        leather=tex_mat('leather', 'noise', (0.0, 0.32, 0.55), (0.02, 0.4, 0.65), scale=80, bump=0.15),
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
    o = box(c, size, m, rot); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth(); return o


def group(name, parts, loc, rot):
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent = root
    root.location = loc; root.rotation_euler.z = rot; return root


# ---------------- the car: see bugatti_car.py (user's photo look: grey + cyan hypercar, no badge) ----------------
REAL_CAR = True      # v5: real CC-BY car model, logos hidden


def car(x, y, M, rot=0.0, lights=False, envelope=False):
    import bugatti_car as BCAR
    extras = []
    if envelope:                                                                       # envelope resting at the windshield base
        e = box((0.25, -1.25, 0.83), (0.46, 0.3, 0.015), M['paper']); e.rotation_euler = (math.radians(-8), 0, math.radians(10)); extras.append(e)
        f = ball((0.25, -1.26, 0.845), 0.05, M['seal'], sub=2, sq=(1, 1, 0.35)); extras.append(f)
        for sx in (-1, 1): ln = box((0.25 + sx * 0.11, -1.2, 0.84), (0.25, 0.012, 0.004), M['seal']); ln.rotation_euler = (0, 0, math.radians(10 + sx * 34)); extras.append(ln)
    if REAL_CAR and os.path.exists(BCAR.BOLIDE_GLB): root, _ = BCAR.bolide_car((x, y), rot, lights=lights, extras=extras)
    else: root, _ = BCAR.hypercar((x, y), rot, lights=lights, extras=extras)
    return root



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
def crazy_mat(name, stones, joint=(0.16, 0.13, 0.11), scale=2.0, joint_w=0.035, bump=0.0):
    """Crazy paving: random-shaped flat stones in several warm colours with dark joints (the hits' courtyard look)."""
    m, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = 0.7
    tc = nt.nodes.new('ShaderNodeTexCoord')
    v1 = nt.nodes.new('ShaderNodeTexVoronoi'); v1.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], v1.inputs['Vector'])
    v2 = nt.nodes.new('ShaderNodeTexVoronoi'); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], v2.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(v1.outputs['Color'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*stones[0], 1); e[1].position, e[1].color = 1.0 / len(stones), (*stones[1], 1)
    for i, c in enumerate(stones[2:], 2): x = e.new(i / len(stones)); x.color = (*c, 1)
    nt.links.new(sep.outputs[0], ramp.inputs['Fac'])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 0.3
    nt.links.new(ramp.outputs['Color'], mul.inputs[6]); nt.links.new(n.outputs['Color'], mul.inputs[7])
    jr = nt.nodes.new('ShaderNodeMath'); jr.operation = 'LESS_THAN'; jr.inputs[1].default_value = joint_w; nt.links.new(v2.outputs['Distance'], jr.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*joint, 1)
    nt.links.new(jr.outputs[0], mx.inputs['Factor']); nt.links.new(mul.outputs[2], mx.inputs[6]); nt.links.new(mx.outputs[2], P.inputs['Base Color'])
    if bump > 0:                                                        # raised stones, sunk joints, rough surface
        cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = joint_w * 2.5; nt.links.new(v2.outputs['Distance'], cl.inputs[0])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 1.0; nt.links.new(cl.outputs[0], ad.inputs[0])
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 40; nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        sc2 = nt.nodes.new('ShaderNodeMath'); sc2.operation = 'MULTIPLY'; sc2.inputs[1].default_value = 0.01; nt.links.new(n2.outputs['Fac'], sc2.inputs[0]); nt.links.new(sc2.outputs[0], ad.inputs[2])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.3
        nt.links.new(ad.outputs[0], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], P.inputs['Normal'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; nt.links.new(jr.outputs[0], bp.inputs['Height']); bp.invert = True
    nt.links.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m


def hip_roof(cx, cy, W, D, z, h, m, over=0.6):
    """Hip roof (4 slopes to a ridge) with an overhang - terracotta tiles."""
    import bmesh
    W2, D2 = W / 2 + over, D / 2 + over; r = max(W2 - D2, 0.05)
    me = bpy.data.meshes.new('roof'); bm = bmesh.new()
    a = [bm.verts.new(p) for p in ((-W2, -D2, 0), (W2, -D2, 0), (W2, D2, 0), (-W2, D2, 0))]; t = [bm.verts.new((-r, 0, h)), bm.verts.new((r, 0, h))]
    for f in ((a[0], a[1], t[1], t[0]), (a[1], a[2], t[1]), (a[2], a[3], t[0], t[1]), (a[3], a[0], t[0]), (a[3], a[2], a[1], a[0])): bm.faces.new(f)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('roof', me); bpy.context.collection.objects.link(o); o.location = (cx, cy, z); o.data.materials.append(m)
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.18
    box((cx, cy, z - 0.12), (W + 2 * over - 0.1, D + 2 * over - 0.1, 0.25), bpy.data.materials['trim'])     # white eave band under the tiles
    return o


def arch_shape(x, y, z0, w, h, m, n=20):
    """Flat arch (rectangle + half circle on top) facing -y, as one face."""
    import bmesh
    pts = [(x - w / 2, z0), (x + w / 2, z0)] + [(x + w / 2 * math.cos(math.pi * k / n), z0 + h + w / 2 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    me = bpy.data.meshes.new('arch'); bm = bmesh.new(); vs = [bm.verts.new((px, y, pz)) for (px, pz) in pts]; f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.y > 0: f.normal_flip()
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('arch', me); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o


def arch_window(x, y, z0, w, h, M, lit=False, shutters=True, door=False):
    """Arched window facing -y: white stone surround, dark glass (warm when lit), thin glazing bars, teal shutters."""
    g = (M['glasslit'] if lit else M['doorwood']) if door else (M['glasslit'] if lit else M['glass'])
    arch_shape(x, y - 0.03, z0 - 0.0, w + 0.34, h, M['trim'])                      # one-piece arch outlines: no coplanar overlaps
    arch_shape(x, y - 0.07, z0, w, h, g)
    box((x, y - 0.05, z0 - 0.08), (w + 0.5, 0.25, 0.12), M['trim'])                                  # sill
    if not door:
        box((x, y - 0.11, z0 + h / 2 + 0.2), (0.04, 0.03, h + w / 2 - 0.1), M['frame'])
        box((x, y - 0.11, z0 + h * 0.62), (w, 0.03, 0.04), M['frame'])
    else:
        box((x, y - 0.11, z0 + h / 2 + 0.2), (0.03, 0.03, h + w / 2 - 0.1), M['frame']); box((x + 0.12, y - 0.13, z0 + h * 0.45), (0.04, 0.04, 0.3), M['gold']); box((x - 0.12, y - 0.13, z0 + h * 0.45), (0.04, 0.04, 0.3), M['gold'])
    if shutters:
        for s in (-1, 1):
            o = box((x + s * (w / 2 + 0.42), y - 0.06, z0 + h / 2), (0.5 * w / 1.3, 0.06, h), M['shutter'])
            for k in range(6): box((x + s * (w / 2 + 0.42), y - 0.1, z0 + 0.2 + k * h / 6.5), (0.5 * w / 1.3 - 0.06, 0.02, 0.04), M['shutterdk'])


def balcony(x, y, z, w, M, flowers=True):
    box((x, y - 0.45, z), (w, 0.9, 0.15), M['trim'])
    for k in range(int(w / 0.18) + 1): box((x - w / 2 + k * 0.18, y - 0.88, z + 0.45), (0.025, 0.025, 0.8), M['iron'])
    box((x, y - 0.88, z + 0.86), (w, 0.06, 0.05), M['iron'])
    if flowers:
        box((x, y - 0.95, z + 0.9), (w * 0.9, 0.22, 0.16), M['pot'])
        for k in range(int(w * 6)): ball((x - w * 0.43 + k * w * 0.86 / max(int(w * 6) - 1, 1), y - 0.95 + R.uniform(-0.05, 0.05), z + 1.02 + R.uniform(0, 0.06)), R.uniform(0.07, 0.11), M[R.choice(('flower_r', 'flower_p', 'flower_y', 'leaf'))], sub=1)


def bougain(x, y, z, sx, sz, M, n=40, seed=0):
    """Bougainvillea: a magenta flower cloud climbing the wall, with leaves showing through."""
    rr = random.Random(seed)
    for k in range(n):
        ball((x + rr.uniform(-sx, sx), y - rr.uniform(0.05, 0.3), z + rr.uniform(-sz, sz)), rr.uniform(0.11, 0.2), M['bougain'] if rr.random() < 0.55 else M['leaf'], sub=2)


def cypress(x, y, h, M):
    cyl((x, y, 0.4), 0.12, 0.8, M['palm'])
    ball((x, y, h * 0.5 + 0.3), 1.0, M['cypress'], sub=3, sq=(0.55, 0.55, h * 0.5))


def villa(M, lit=False):
    """Warm Riviera villa: peach stucco, terracotta hip roofs, white stone trim, arched windows with teal shutters,
    a centre loggia (3 arches on columns) with a flower balcony above, bougainvillea, lanterns."""
    box((0, 4.0, 3.9), (26, 8, 7.8), M['stucco'])                                   # main block, 2 floors
    hip_roof(0, 4.0, 26, 8, 7.8, 2.4, M['tiles'])
    box((0, -0.04, 4.1), (26.1, 0.14, 0.22), M['trim']); box((0, -0.05, 0.25), (26.1, 0.12, 0.5), M['trim'])     # cornice + plinth
    for s in (-1, 1):
        for xx in (5.6, 8.9, 12.0):
            arch_window(s * xx, 0.0, 1.0, 1.4, 2.0, M, lit)
            arch_window(s * xx, 0.0, 4.8, 1.3, 1.7, M, lit)
        balcony(s * 8.9, 0.0, 4.55, 2.6, M)
        box((s * 13.0, 4.0, 3.9), (0.4, 8.2, 7.9), M['trim'])                     # corner quoins band
    # centre pavilion: loggia + balcony + its own taller roof
    box((0, -0.9, 4.6), (8.2, 2.0, 9.2), M['stucco2'])
    hip_roof(0, -0.9, 8.2, 2.0, 9.2, 1.4, M['tiles'], over=0.5)
    box((0, -1.95, 4.4), (8.3, 0.12, 0.22), M['trim'])
    for xx in (-2.6, 0.0, 2.6):                                                    # 3 arches: dark loggia, warm door in the middle
        arch_window(xx, -1.9, 0.5, 1.9, 2.6, M, lit=lit, shutters=False, door=(xx == 0.0))
    for xx in (-3.9, -1.3, 1.3, 3.9):
        cyl((xx, -2.1, 2.0), 0.2, 4.0, M['trim'], v=20); box((xx, -2.1, 4.05), (0.5, 0.5, 0.12), M['trim']); box((xx, -2.1, 0.06), (0.5, 0.5, 0.12), M['trim'])
    balcony(0, -1.9, 4.5, 7.6, M)
    for xx in (-2.4, 0.0, 2.4): arch_window(xx, -1.9, 5.3, 1.3, 2.0, M, lit, shutters=False)
    for k in range(3): box((0, -2.3 - k * 0.4, 0.07 + (2 - k) * 0.13), (8.6 - k * 0.0, 0.4, 0.14 + (2 - k) * 0.26), M['trim'])   # steps
    for s in (-1, 1):                                                              # lanterns + bougainvillea + lemon trees in big pots
        box((s * 4.4, -2.2, 3.0), (0.3, 0.3, 0.5), M['lamp']); box((s * 4.4, -2.2, 3.3), (0.38, 0.38, 0.08), M['iron']); box((s * 4.4, -2.2, 2.72), (0.38, 0.38, 0.06), M['iron'])
        if lit: bpy.ops.object.light_add(type='POINT', location=(s * 4.4, -2.8, 3.0)); bpy.context.object.data.energy = 70; bpy.context.object.data.color = (1, 0.72, 0.4)
        bougain(s * 4.5, -1.9, 6.2, 0.45, 2.4, M, n=140, seed=3 + s)
        bougain(s * 12.5, 0.0, 4.4, 0.5, 3.2, M, n=150, seed=7 + s)
        rbox((s * 5.4, -3.2, 0.45), (0.9, 0.9, 0.9), M['pot'], bevel=0.12)
        cyl((s * 5.4, -3.2, 1.2), 0.06, 0.8, M['palm']); ball((s * 5.4, -3.2, 2.0), 0.7, M['hedge'], sub=3)
        for k in range(7): ball((s * 5.4 + R.uniform(-0.5, 0.5), -3.2 + R.uniform(-0.5, 0.2), 2.0 + R.uniform(-0.4, 0.5)), 0.08, M['flower_y'], sub=1)
    if lit:
        for xx in (-8.9, 8.9):
            bpy.ops.object.light_add(type='AREA', location=(xx, -0.8, 2.4)); o = bpy.context.object
            o.data.energy = 120; o.data.size = 5; o.data.color = (1, 0.7, 0.4); o.rotation_euler = (math.radians(-90), 0, 0)


def courtyard(M, lit=False):
    plane((0, -10, 0), 200, 200, M['grass'], apply=True)
    plane((0, -11.0, 0.01), 30, 22, M['court'], apply=True)                          # crazy paving courtyard (one plane: no overlaps!)
    for s in (-1, 1):
        box((s * 15.4, -11.0, 0.55), (0.7, 22, 1.1), M['stone']); box((s * 15.4, -11.0, 1.15), (0.9, 22.2, 0.12), M['trim'])
        plane((s * 13.6, -11.0, 0.03), 2.6, 21.5, M['soil'], apply=True)             # flower beds along the side walls
        for k in range(30):
            yy = -21.4 + k * 0.7; ball((s * 13.6 + R.uniform(-0.8, 0.8), yy, 0.3), R.uniform(0.32, 0.45), M['lavender'] if k % 4 else M['hedge'], sub=2, sq=(1, 1, 0.8))
            if k % 3 == 0: ball((s * 12.6, yy + 0.3, 0.45), 0.12, M[R.choice(('flower_r', 'flower_p', 'flower_y'))], sub=1)
        for k in range(5): cypress(s * 14.3, -20.0 + k * 4.2, 6.5, M)
        palm(s * 14.8, 4.5, 10.0, M, seed=30 + s); palm(s * 17.5, -2.0, 8.5, M, seed=40 + s)
        for k in range(2):                                                         # iron lamp posts on the side walls
            yy = -14 + k * 7; cyl((s * 15.4, yy, 2.0), 0.06, 1.8, M['iron']); box((s * 15.4, yy, 3.05), (0.32, 0.32, 0.45), M['lamp']); box((s * 15.4, yy, 3.32), (0.42, 0.42, 0.08), M['iron'])
            if lit: bpy.ops.object.light_add(type='POINT', location=(s * 15.0, yy, 3.0)); o = bpy.context.object; o.data.energy = 160; o.data.color = (1, 0.75, 0.45)
    for (x, y) in ((-24, 10), (24, 12), (-30, 0), (30, 2), (-20, 20), (20, 22)): cypress(x, y, 9, M); palm(x + 3, y - 2, 11, M, seed=int(x))
    gate(M)
    import bugatti_props as BP
    BP.hills()
    BP.lounge_set(-6.4, -6.2, math.radians(20)); BP.lounge_set(6.6, -5.6, math.radians(-20))
    for s in (-1, 1):
        BP.flower_pot(s * 5.0, -2.9, 0.9); BP.flower_pot(s * 6.3, -2.6, 1.1)
        BP.lamp_post(s * 5.6, -14.0, 3.2, lit=lit); BP.sec_camera(s * 6.8, -0.12, 3.75)
        BP.bench(s * 11.6, -12.5, math.radians(90 * s))
        BP.flower_pot(s * 4.6, -15.6, 1.4); BP.flower_pot(s * 2.3, -17.4, 1.2)      # foreground pots near the lens



def gate(M, open_=0.0):
    for s in (-1, 1):
        rbox((s * 4.2, -22.2, 1.5), (1.0, 1.0, 3.0), M['stone'], bevel=0.05); box((s * 4.2, -22.2, 3.1), (1.2, 1.2, 0.2), M['white'])
        box((s * 9.8, -22.2, 0.9), (10.2, 0.6, 1.8), M['stone'])
        h = bpy.data.objects.new('gate%d' % s, None); bpy.context.collection.objects.link(h); h.location = (s * 3.7, -22.2, 0)
        bars = [box((s * 3.7 - s * (0.2 + k * 0.45), -22.2, 1.3), (0.07, 0.07, 2.4), M['gold']) for k in range(8)]
        bars += [box((s * 3.7 - s * 1.85, -22.2, z), (3.7, 0.08, 0.08), M['gold']) for z in (0.25, 1.35, 2.45)]
        for b in bars: b.parent = h; b.matrix_parent_inverse = h.matrix_world.inverted()
        h.rotation_euler.z = s * math.radians(-95 * open_)
    plane((0, -27, 0.012), 200, 8, M['road'], apply=True)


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


REAL = True          # v3 look ('ok'): real photo textures + real plants


STYLE = 'med'        # v4: Mediterranean villa built to the user's Ferrari reference (bugatti_med.py)


def hero(tod='day', car_here=True, lights=False, envelope=False):
    if STYLE == 'med':
        import bugatti_med as BM; sc, M = BM.hero_med(tod, car_here, lights, envelope); BM.fill_mats(M); return sc, M
    sc, M = new_scene(); lit = tod == 'night'
    villa(M, lit); courtyard(M, lit); lighting(sc, tod)
    if car_here: car(CAR[0], CAR[1], M, rot=math.radians(-24), lights=lights, envelope=envelope)
    if REAL: import bugatti_real as BR; BR.realify(M, tod)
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
    wall = dict(bed=M['stucco'], fork=M['terra'], plane=M['mint'], tooth=M['sky'], bag=M['sand'])[kind]
    box((x, 6, 6), (13.6, 12, 12), wall); hip_roof(x, 6, 13.6, 12, 12, 2.2, M['tiles'], over=0.4)
    box((x, -0.05, 4.95), (13.7, 0.16, 0.22), M['trim']); box((x, -0.05, 11.85), (13.7, 0.2, 0.3), M['trim'])
    for fy in (5.6, 8.9):                                                              # upper floors: arched windows + shutters
        for k in range(4): arch_window(x - 4.8 + k * 3.2, 0.0, fy, 1.1, 1.6, M, lit=False)
    if kind in ('bed', 'tooth'): bougain(x - 6.2, 0.0, 6.5, 0.45, 3.5, M, n=120, seed=len(kind))
    box((x - 2.5, -0.02, 1.7), (6.5, 0.08, 3.0), M['shopwin'])  # shop window (dim warm glow, not blown white)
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
        shopfront((i - ICONS.index(kind)) * 14.2 + x0, kd, M)
    import bugatti_props as BP
    BP.street_props(kind, M)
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
    rbox((-5.2, 6.2, 0.6), (2.4, 1.0, 1.2), M['red'], bevel=0.04)
    box((0, 6.82, 4.2), (12, 0.05, 0.08), M['neon']); box((-6.82, 0, 4.2), (0.05, 12, 0.08), M['neon'])
    for xx in (-3.2, 3.6): box((xx, 0.5, 0.012), (0.15, 9.0, 0.01), M['yellow'])                     # red tool chest
    for j, (tx, ty) in enumerate(((-4.6, 2.0), (-4.0, 3.4))):                         # tyre stacks
        for k in range(4 - j):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.15, location=(tx, ty, 0.16 + k * 0.3)); o = bpy.context.object; o.data.materials.append(M['tyre']); bpy.ops.object.shade_smooth()
    cyl((4.6, 3.0, 0.35), 0.22, 0.7, M['seal'], v=24); cyl((4.6, 3.0, 0.75), 0.05, 0.12, M['frame'])  # oil can
    for xx in (-2.5, 2.5):                                                             # ceiling strip lights
        box((xx, 1, 5.95), (0.2, 5, 0.06), M['lamp'])
        bpy.ops.object.light_add(type='AREA', location=(xx, 1, 5.8)); o = bpy.context.object; o.data.energy = 380; o.data.size = 4; o.data.color = (1, 0.95, 0.85)
    sky(sc, [(0.5, (0.02, 0.02, 0.03)), (0.9, (0.01, 0.01, 0.02))], 0.5)
    import bugatti_props as BP
    BP.garage_props(M)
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
    box((ox, oy - 1.65, 0.98), (2.0, 0.5, 0.04), M['paint'])                            # bonnet seen through the glass
    scr = flat('dashscreen', (0.1, 0.6, 1.0), 0.2, emit=3.0)
    for sx in (-0.45, 0.15): o = box((ox + sx, oy - 1.0, 1.06), (0.32, 0.02, 0.14), scr); o.rotation_euler.x = math.radians(-20)
    box((ox, oy - 0.6, 0.62), (0.22, 1.0, 0.2), M['dash'])                                # centre console
    for k in range(4): box((ox - 0.06 + k * 0.04, oy - 0.85, 0.73), (0.025, 0.025, 0.01), flat('btn%d' % k, (0.0, 0.7, 1.0), 0.3, emit=4.0))                                 # string
    o = cyl((ox, oy - 1.0, 1.21), 0.07, 0.17, M['fresh'], v=3, r2=0.005); o.rotation_euler.x = math.radians(90); o.rotation_euler.z = math.radians(30)   # tree freshener
    if gps:
        box((ox + 0.45, oy - 0.05, 0.4), (0.14, 0.09, 0.04), M['gps']); box((ox + 0.45, oy + 0.2, 0.36), (0.04, 0.7, 0.03), M['steel']); box((ox + 0.49, oy - 0.1, 0.425), (0.02, 0.02, 0.01), M['led'])
    return sc, M


# ---------------- cast cards ----------------
def sprite_png(kind, **pose):
    import hashlib, json, numpy as np
    from PIL import Image
    import bugatti_cast as BC, milo_3d_sets as S
    key = hashlib.md5((kind + json.dumps(pose, sort_keys=True, default=str) + str((S.HEAD_SCALE, S.TOR_SCALE, S.LEG_LEN, getattr(S, 'SPRITE_V', 1)))).encode()).hexdigest()[:12]; path = os.path.join(SPR, f'{kind}_{key}.png')
    if not os.path.exists(path) or not os.path.exists(path + '.box'):
        c = dict(girl=BC.GIRL, thief=BC.THIEF, thiefsuit=BC.THIEF_SUIT, guard=BC.GUARD, cop=BC.COP)[kind]
        t, _ = S.milo_sprite(c, **pose)
        pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
        im = Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8), 'RGBA'); bb = im.getbbox()
        if not os.path.exists(path): im.crop(bb).save(path)
        open(path + '.box', 'w').write(' '.join(map(str, bb)))          # crop box on the full canvas: lines up sprites of different poses
    return path


def actor(kind, P, cam, h=1.7, **pose):
    o = person(sprite_png(kind, **pose), P, h, cam, bpy.data.collections['chars'])
    o.scale.x = -1                     # person() shows the card mirrored: flip back so arm_r / look_r / props sit where the sprite draws them
    return o


# ---------------- test shots (one per set) ----------------
HERO_CAM = ((0.0, -19.6, 1.7), (0.0, -3.0, 3.7), 23)


def s_hero_day():
    sc, M = hero('day'); camera(sc, *HERO_CAM); return sc


def s_hero_night():
    sc, M = hero('night', lights=True); cam = HERO_CAM[0]
    actor('thief', (2.3, CAR[1] - 1.8, 0), cam, eyes='open', mouth='smirk', arm_r=(60, 0.6)); camera(sc, *HERO_CAM); return sc


def s_girl_mcu():
    sc, M = hero('day'); cam = (0.9, CAR[1] - 4.6, 1.55)
    actor('girl', (0.9, CAR[1] - 2.6, 0), cam, eyes='look_l', mouth='O', arm_l=(160, 0.55))
    camera(sc, cam, (0.9, CAR[1] - 2.6, 1.45), 30, focus=(0.9, CAR[1] - 2.6, 1.4), fstop=2.8); return sc


def s_wheel():
    sc, M = hero('day'); car_o = bpy.data.objects['car']; bpy.context.view_layer.update(); W_ = car_o.matrix_world
    tgt = W_ @ Vector((-1.15, -1.42, 0.42)); cam = W_ @ Vector((-2.9, -2.6, 0.55))
    camera(sc, tuple(cam), tuple(tgt), 42, focus=tuple(tgt), fstop=2.2); return sc


def tree_fresh(x, y, z, M, s=1.0):
    """Flat pine-tree air freshener on a string: 3 stacked triangles + trunk tab (clear silhouette)."""
    import bmesh
    me = bpy.data.meshes.new('fresh'); bm = bmesh.new()
    pts = [(0, 0.30), (0.10, 0.18), (0.05, 0.18), (0.14, 0.05), (0.07, 0.05), (0.17, -0.10), (0.03, -0.10), (0.03, -0.17),
           (-0.03, -0.17), (-0.03, -0.10), (-0.17, -0.10), (-0.07, 0.05), (-0.14, 0.05), (-0.05, 0.18), (-0.10, 0.18)]
    vs = [bm.verts.new((px * s, 0, pz * s)) for px, pz in pts]; f = bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=[f], thickness=0.008); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('fresh', me); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.data.materials.append(M['fresh'])
    o.rotation_euler.z = math.radians(18)
    cyl((x, y, z + 0.30 * s + 0.09), 0.0025, 0.18, M['red'])                            # red string to the mirror
    return o


def s_freshener():
    """Macro: mirror + pine air freshener in front of the sunny windshield (villa blurred behind)."""
    sc, M = hero('day', car_here=False); ox, oy = CAR[0], CAR[1]
    box((ox, oy - 0.2, 1.47), (0.34, 0.05, 0.1), M['dash']); cyl((ox, oy - 0.2, 1.56), 0.014, 0.1, M['dash'])          # rear-view mirror
    box((ox, oy - 0.225, 1.47), (0.3, 0.005, 0.075), flat('mirrorglass', (0.5, 0.62, 0.75), 0.05, metal=1.0))
    tree_fresh(ox, oy - 0.2, 1.05, M, s=0.75)
    box((ox, oy + 0.1, 1.64), (2.2, 1.2, 0.05), M['dash'])                                                              # roof lining
    for sx in (-1, 1): o = box((ox + sx * 0.75, oy - 0.3, 1.2), (0.1, 0.1, 1.2), M['paint']); o.rotation_euler.x = math.radians(-30)   # A-pillars
    o = box((ox, oy - 0.55, 0.78), (2.0, 0.7, 0.12), M['dash']); o.rotation_euler.x = math.radians(-8)                 # dash top
    box((ox, oy - 0.25, 0.86), (1.9, 0.03, 0.02), flat('dashled', (0.0, 0.6, 1.0), 0.3, emit=2.0))                      # cyan ambient strip
    cam = (ox + 0.05, oy + 0.55, 1.3)
    camera(sc, cam, (ox, oy - 0.2, 1.22), 40, focus=(ox, oy - 0.2, 1.2), fstop=2.0); return sc


def s_gps():
    """Macro: tiny black tracker with green LED stuck under the cyan seat, on dark carpet."""
    sc, M = hero('day', car_here=False); ox, oy = CAR[0], CAR[1]
    carpet = flat('carpet', (0.05, 0.05, 0.06), 0.95)
    box((ox, oy, 0.02), (3.0, 3.0, 0.04), carpet)                                                                       # floor
    rbox((ox, oy + 0.3, 0.5), (0.9, 0.85, 0.22), M['leather'], bevel=0.08)                                              # seat cushion
    for sx in (-1, 1): box((ox + sx * 0.38, oy + 0.3, 0.2), (0.05, 0.75, 0.38), M['steel'])                            # seat rails
    for sx in (-1, 1): box((ox + sx * 0.38, oy + 0.3, 0.05), (0.08, 0.9, 0.03), M['steel'])
    box((ox - 0.75, oy, 0.25), (0.08, 3.0, 0.5), M['paint'])                                                            # door sill
    box((ox - 0.71, oy, 0.5), (0.02, 3.0, 0.015), flat('sillled', (0.0, 0.6, 1.0), 0.3, emit=3.0))
    g = rbox((ox + 0.05, oy - 0.02, 0.36), (0.16, 0.1, 0.045), M['gps'], bevel=0.012)                                  # tracker under seat front
    ball((ox + 0.1, oy - 0.073, 0.36), 0.009, M['led'], sub=2)
    box((ox + 0.0, oy - 0.072, 0.36), (0.05, 0.002, 0.012), flat('gpsline', (0.3, 0.3, 0.32), 0.4))
    cyl((ox + 0.05, oy + 0.03, 0.38), 0.01, 0.05, M['frame'])                                                          # stub antenna
    o = box((ox + 0.3, oy - 0.9, 0.06), (0.3, 0.12, 0.08), flat('shoe', (0.85, 0.85, 0.85), 0.6))                     # sneaker toe for scale
    cam = (ox + 0.25, oy - 0.75, 0.18)
    camera(sc, cam, (ox + 0.07, oy - 0.02, 0.35), 30, focus=(ox + 0.07, oy - 0.05, 0.36), fstop=1.8); return sc


def s_envelope():
    """Macro: envelope with red wax seal lying on the grey bonnet, tucked under the wiper, windshield behind."""
    sc, M = hero('morning', car_here=False); ox, oy = CAR[0], CAR[1]
    grey = flat('bonnetgrey', (0.2, 0.215, 0.235), 0.25, metal=0.7); cyan = flat('bonnetcyan', (0.0, 0.45, 0.85), 0.3, metal=0.5)
    t = math.tan(math.radians(9))
    o = box((ox, oy - 0.9, 0.95), (2.2, 1.6, 0.04), grey); o.rotation_euler.x = math.radians(9)                        # bonnet
    o = box((ox, oy - 0.9, 0.975 + 0.0), (0.12, 1.6, 0.01), cyan); o.rotation_euler.x = math.radians(9)                # cyan centre stripe
    o = box((ox, oy + 0.12, 1.2), (2.0, 0.5, 0.02), flat('wsglass', (0.1, 0.16, 0.24), 0.02, metal=1.0)); o.rotation_euler.x = math.radians(58)            # windshield (steep: reflects villa + sky)
    box((ox, oy - 0.08, 1.06), (2.1, 0.1, 0.05), M['dash'])                                                             # cowl
    def on_bonnet(y, lift): return 0.97 + (y - (oy - 0.9)) * t + lift
    ye = oy - 0.42
    e = box((ox + 0.05, ye, on_bonnet(ye, 0.012)), (0.48, 0.32, 0.012), M['paper']); e.rotation_euler = (math.radians(9), 0, math.radians(-10))
    for sx in (-1, 1):
        ln = box((ox + 0.05 + sx * 0.11, ye + 0.05, on_bonnet(ye, 0.03)), (0.27, 0.008, 0.004), flat('fold', (0.75, 0.7, 0.62), 0.7))
        ln.rotation_euler = (math.radians(9), 0, math.radians(-10 + sx * 33))
    ball((ox + 0.05, ye, on_bonnet(ye, 0.025)), 0.045, M['seal'], sub=2, sq=(1, 1, 0.35))
    o = box((ox - 0.2, ye + 0.12, on_bonnet(ye + 0.12, 0.035)), (1.3, 0.03, 0.02), M['dash']); o.rotation_euler = (math.radians(9), 0, math.radians(-12))   # wiper over it
    cam = (ox + 0.15, oy - 1.35, 1.38)
    camera(sc, cam, (ox + 0.05, ye + 0.35, on_bonnet(ye, 0.12)), 34, focus=(ox + 0.05, ye, on_bonnet(ye, 0.0)), fstop=2.4); return sc


def s_guards():
    sc, M = hero('morning', car_here=False); cam = (1.0, -9.0, 1.2)
    box((1.0, -2.6, 0.45), (2.8, 0.6, 0.08), M['bench']); box((1.0, -2.35, 0.75), (2.8, 0.08, 0.5), M['bench'])
    for xx in (-0.2, 2.2): box((xx, -2.6, 0.22), (0.08, 0.5, 0.44), M['frame'])
    for xx, hold, ar in ((0.1, 'cup', (20, 0.45)), (1.9, 'croissant', (10, 0.5))):
        actor('guard', (xx, -2.75, 0.1), cam, h=1.7, legs='sit', eyes='closed', mouth='smile', arm_r=ar, hold=hold)
    cyl((1.0, -2.6, 0.55), 0.05, 0.12, M['cup'], v=16); cyl((1.0, -2.6, 0.62), 0.052, 0.02, M['lid'], v=16)
    o = ball((0.75, -2.62, 0.53), 0.12, M['croissant'], sub=3, sq=(1.3, 0.6, 0.45)); o.rotation_euler.z = 0.3
    camera(sc, cam, (1.0, -2.6, 1.1), 30); return sc


def s_street_hotel():
    sc, M = street('bed'); camera(sc, (0.0, -16.5, 1.4), (0.0, 0.0, 4.2), 24); return sc


def s_street_dentist():
    sc, M = street('tooth'); camera(sc, (0.0, -16.5, 1.4), (0.0, 0.0, 4.2), 24); return sc


def s_garage():
    sc, M = garage(); cam = (2.8, -5.8, 1.6)
    actor('thief', (1.9, -2.6, 0), cam, eyes='look_l', mouth='smile', arm_l=(140, 0.55))
    camera(sc, cam, (-0.2, 1.8, 1.0), 24); return sc


def s_girl_phone():                    # her living room: on the phone to the police
    sc, _ = new_scene(); import bugatti_props as BP; BP.living_room(None)
    cam = (-0.9, -3.6, 1.3)
    actor('girl', (-1.1, -0.9, 0.0), cam, h=1.6, eyes='open', mouth='O', arm_r=(80, 0.42), hold='phone')
    camera(sc, cam, (-0.4, 0.6, 1.25), 24); return sc


def s_laptop():                        # she checks the company page on her laptop
    sc, _ = new_scene(); import bugatti_props as BP; BP.living_room(None)
    cam = (1.3, -3.7, 1.35)
    actor('girl', (2.3, -1.9, 0.0), cam, h=1.6, eyes='look_r', mouth='O', arm_r=(20, 0.55))
    camera(sc, cam, (3.0, -1.4, 1.0), 26); return sc


SHOTS = dict(girl_phone=s_girl_phone, laptop=s_laptop, hero_day=s_hero_day, hero_night=s_hero_night, girl_mcu=s_girl_mcu, wheel=s_wheel, freshener=s_freshener, gps=s_gps,
             envelope=s_envelope, guards=s_guards, street_hotel=s_street_hotel, street_dentist=s_street_dentist, garage=s_garage)
EXPO = dict(girl_phone=-1.2, laptop=-0.9, street_hotel=-0.7, street_dentist=-0.7, hero_night=-0.25, hero_day=-0.75, girl_mcu=-0.7, wheel=-0.7, guards=-0.7, envelope=-0.3, garage=-0.5, freshener=-0.5, gps=-0.8)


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

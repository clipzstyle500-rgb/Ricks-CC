"""Furniture + set dressing for the Bugatti sets (user: "add more furnitures all image", "look up ricks clips all video").
What every Ricks frame has (15-video contact sheets + scene_inventory.csv): props in ~90% of shots, rugs, wall pictures,
hanging lamps, plants, shelves full of colourful items, a foreground object near the lens (~44%), strong colour.
No letters/logos anywhere: posters and screens are shapes and colours only.
"""
import bpy, math, random
from mathutils import Vector
from scenes5 import box, plane, ball, cyl, tex_mat
from ship3d import flat

R = random.Random(5)


def rb(c, size, m, bevel=0.04, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    o.rotation_euler.z = rot; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def torus(c, R_, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, location=c, rotation=rot); o = bpy.context.object
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def P():
    """Prop materials (made once per scene)."""
    g = bpy.data.materials.get
    if g('pp_velvet'): return PM[0]
    d = dict(
        velvet=tex_mat('pp_velvet', 'noise', (0.02, 0.3, 0.34), (0.05, 0.4, 0.45), scale=40, bump=0.2),
        cream=tex_mat('pp_cream', 'noise', (0.85, 0.8, 0.7), (0.92, 0.88, 0.8), scale=30, bump=0.15),
        coral=flat('pp_coral', (0.95, 0.35, 0.25), 0.6), mustard=flat('pp_mustard', (0.92, 0.65, 0.1), 0.6), pink=flat('pp_pink', (0.95, 0.45, 0.6), 0.6),
        navy=flat('pp_navy', (0.08, 0.12, 0.35), 0.6), white=flat('pp_white', (0.92, 0.92, 0.9), 0.5),
        gold=flat('pp_gold', (0.85, 0.62, 0.2), 0.25, metal=1.0), black=flat('pp_black', (0.04, 0.04, 0.045), 0.4, metal=0.5),
        wood=tex_mat('pp_wood', 'wave', (0.32, 0.17, 0.08), (0.5, 0.3, 0.15), scale=6, mapscale=(1, 0.1, 0.1), bump=0.2),
        terracotta=tex_mat('pp_terra', 'noise', (0.62, 0.28, 0.14), (0.72, 0.35, 0.18), scale=8, bump=0.3),
        stone=tex_mat('pp_stone', 'noise', (0.74, 0.7, 0.62), (0.84, 0.8, 0.72), scale=6, bump=0.3),
        water=flat('pp_water', (0.1, 0.5, 0.7), 0.03, metal=0.2), leaf=tex_mat('pp_leaf', 'noise', (0.06, 0.26, 0.06), (0.14, 0.42, 0.1), scale=10, bump=0.5),
        glass=flat('pp_glass', (0.6, 0.75, 0.8), 0.05, metal=0.3), bulb=flat('pp_bulb', (1.0, 0.85, 0.55), 0.3, emit=8.0),
        red=flat('pp_red', (0.75, 0.05, 0.06), 0.5), blue=flat('pp_blue', (0.1, 0.35, 0.8), 0.5), green=flat('pp_green', (0.1, 0.55, 0.25), 0.5),
        yellow=flat('pp_yellow', (0.95, 0.78, 0.1), 0.5), steel=flat('pp_steel', (0.55, 0.56, 0.58), 0.3, metal=1.0),
        screen=flat('pp_screen', (0.15, 0.55, 1.0), 0.2, emit=3.0), rubber=flat('pp_rubber', (0.03, 0.03, 0.03), 0.9),
        rug=rug_mat(), stripe=stripe_mat('pp_stripe', (0.95, 0.94, 0.9), (0.9, 0.3, 0.25)),
        herring=tex_mat('pp_floor', 'wave', (0.42, 0.25, 0.12), (0.6, 0.4, 0.22), scale=1.5, mapscale=(1, 1, 0.1), bump=0.2))
    PM[:] = [d]; return d


PM = []


def rug_mat():
    """Bold patterned rug: concentric rings in 4 colours (like the hits' spiral / star rugs)."""
    m = bpy.data.materials.new('pp_rug'); m.use_nodes = True; nt = m.node_tree; Pn = nt.nodes['Principled BSDF']; Pn.inputs['Roughness'].default_value = 0.9
    tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], gr.inputs['Vector'])
    mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'FRACT'; ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 5
    nt.links.new(gr.outputs['Fac'], ml.inputs[0]); nt.links.new(ml.outputs[0], mt.inputs[0])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.55, 0.06, 0.1, 1); e[1].position, e[1].color = 0.25, (0.92, 0.7, 0.3, 1)
    x = e.new(0.5); x.color = (0.05, 0.25, 0.4, 1); x = e.new(0.75); x.color = (0.9, 0.85, 0.75, 1)
    nt.links.new(mt.outputs[0], r.inputs['Fac']); nt.links.new(r.outputs['Color'], Pn.inputs['Base Color']); return m


def stripe_mat(name, c1, c2, scale=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; Pn = nt.nodes['Principled BSDF']; Pn.inputs['Roughness'].default_value = 0.7
    tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave')
    w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 0; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].position, e[0].color = 0, (*c1, 1); e[1].position, e[1].color = 0.5, (*c2, 1)
    nt.links.new(w.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], Pn.inputs['Base Color']); return m


# ---------------- outdoor ----------------
def flower_pot(x, y, s=1.0, col=None, M=None):
    M = M or P(); cyl((x, y, 0.3 * s), 0.32 * s, 0.6 * s, M['terracotta'], v=20, r2=0.24 * s)
    torus((x, y, 0.6 * s), 0.32 * s, 0.04 * s, M['terracotta'])
    ball((x, y, 0.78 * s), 0.34 * s, M['leaf'], sub=2, sq=(1, 1, 0.8))
    for k in range(9): ball((x + R.uniform(-0.28, 0.28) * s, y + R.uniform(-0.28, 0.28) * s, 0.85 * s + R.uniform(0, 0.2) * s), 0.07 * s, col or M[R.choice(('coral', 'pink', 'mustard', 'red'))], sub=1)


def lounge_set(x, y, rot=0.0):
    """Outdoor lounge: 2 cushioned armchairs, round table with drinks, striped parasol."""
    M = P(); c, s = math.cos(rot), math.sin(rot)
    def at(dx, dy): return (x + dx * c - dy * s, y + dx * s + dy * c)
    for sx in (-1, 1):
        px, py = at(sx * 1.0, 0)
        rb((px, py, 0.25), (0.8, 0.8, 0.3), M['wood'], 0.04, rot); rb((px, py, 0.45), (0.74, 0.74, 0.14), M['cream'], 0.06, rot)
        bx, by = at(sx * 1.0, 0.36); rb((bx, by, 0.72), (0.74, 0.14, 0.5), M['cream'], 0.06, rot)
        cx_, cy_ = at(sx * 1.0, 0.25); rb((cx_, cy_, 0.72), (0.34, 0.12, 0.3), M['coral'] if sx < 0 else M['mustard'], 0.06, rot)
    cyl((x, y, 0.32), 0.35, 0.04, M['glass'], v=32); cyl((x, y, 0.16), 0.04, 0.32, M['gold'], v=12)
    cyl((x - 0.1, y, 0.4), 0.04, 0.12, M['glass'], v=12); cyl((x + 0.12, y + 0.05, 0.38), 0.035, 0.08, M['coral'], v=12)
    cyl((x, y + 0.6, 1.3), 0.03, 2.6, M['white'], v=8); cyl((x, y + 0.6, 2.5), 1.4, 0.5, M['stripe'], v=16, r2=0.05)


def fountain(x, y, M=None):
    M = M or P(); cyl((x, y, 0.3), 1.6, 0.6, M['stone'], v=40); cyl((x, y, 0.58), 1.45, 0.05, M['water'], v=40)
    cyl((x, y, 0.9), 0.18, 0.7, M['stone'], v=16); cyl((x, y, 1.3), 0.6, 0.15, M['stone'], v=32, r2=0.4); cyl((x, y, 1.37), 0.5, 0.03, M['water'], v=32)
    ball((x, y, 1.55), 0.15, M['stone'], sub=2)


def lamp_post(x, y, h=3.2, lit=False, M=None):
    M = M or P(); cyl((x, y, h / 2), 0.06, h, M['black'], v=10); cyl((x, y, 0.1), 0.18, 0.2, M['black'], v=12)
    rb((x, y, h + 0.15), (0.3, 0.3, 0.4), M['bulb'] if lit else M['glass'], 0.02); rb((x, y, h + 0.4), (0.4, 0.4, 0.08), M['black'], 0.02)
    if lit: bpy.ops.object.light_add(type='POINT', location=(x, y, h + 0.1)); o = bpy.context.object; o.data.energy = 120; o.data.color = (1, 0.75, 0.45)


def bench(x, y, rot=0.0, M=None):
    M = M or P()
    rb((x, y, 0.45), (1.8, 0.45, 0.06), M['wood'], 0.02, rot); o = rb((x, y + 0.22, 0.75), (1.8, 0.06, 0.4), M['wood'], 0.02, rot)
    for sx in (-0.8, 0.8): rb((x + sx * math.cos(rot), y + sx * math.sin(rot), 0.22), (0.06, 0.45, 0.45), M['black'], 0.01, rot)


def sec_camera(x, y, z, M=None, face=-1):
    M = M or P(); rb((x, y, z), (0.08, 0.12, 0.08), M['white'], 0.01); o = rb((x, y + face * 0.18, z - 0.05), (0.14, 0.28, 0.14), M['white'], 0.04)
    cyl((x, y + face * 0.33, z - 0.05), 0.045, 0.02, M['black'], rot=(math.pi / 2, 0, 0), v=16)
    ball((x + 0.05, y + face * 0.32, z), 0.015, flat('pp_led', (1, 0.1, 0.1), 0.3, emit=10), sub=1)


def hills(M=None):
    """Depth layers behind the villa: green hills dotted with cypresses and small villas, blue-grey mountains, haze."""
    M = M or P()
    hill = tex_mat('pp_hill', 'noise', (0.22, 0.4, 0.12), (0.35, 0.5, 0.18), scale=0.05, bump=0.1)
    far = flat('pp_far', (0.45, 0.55, 0.68), 0.9)
    for (x, y, sx, sz) in ((-60, 90, 70, 18), (40, 110, 80, 22), (120, 95, 60, 16), (-130, 100, 60, 20)): ball((x, y, -2), 1, hill, sub=4, sq=(sx, 30, sz))
    for (x, y, sx, sz) in ((-90, 260, 140, 60), (80, 280, 160, 75), (230, 250, 120, 50), (-240, 270, 120, 55)): ball((x, y, -8), 1, far, sub=4, sq=(sx, 40, sz))
    villa_c = [flat('pp_v%d' % i, c, 0.6) for i, c in enumerate(((0.95, 0.85, 0.7), (0.95, 0.7, 0.55), (0.9, 0.9, 0.85)))]
    roof = flat('pp_vroof', (0.65, 0.25, 0.12), 0.7); cyp = flat('pp_cyp', (0.05, 0.2, 0.07), 0.8)
    for k in range(26):
        x = R.uniform(-110, 140); y = R.uniform(70, 95); z = R.uniform(4, 12)
        box((x, y, z), (3, 3, 2.4), R.choice(villa_c)); box((x, y, z + 1.4), (3.3, 3.3, 0.5), roof)
    for k in range(60):
        x = R.uniform(-140, 160); y = R.uniform(65, 100); ball((x, y, R.uniform(3, 12)), 1, cyp, sub=2, sq=(0.7, 0.7, 2.6))


# ---------------- living room (her house, inside) ----------------
def wall_art(x, y, z, w, h, M, face=-1, seed=0):
    """Framed abstract picture: shapes and colours only."""
    rr = random.Random(seed); rb((x, y, z), (w + 0.1, 0.05, h + 0.1), M['gold'], 0.01)
    box((x, y + face * 0.03, z), (w, 0.02, h), M['cream'])
    for k in range(3):
        m = M[rr.choice(('coral', 'navy', 'mustard', 'velvet', 'pink'))]
        cyl((x + rr.uniform(-w / 3, w / 3), y + face * (0.045 + k * 0.004), z + rr.uniform(-h / 4, h / 4)), rr.uniform(0.1, 0.25) * min(w, h) * 2, 0.005, m, rot=(math.pi / 2, 0, 0), v=32)


def sofa(x, y, w, M, rot=0.0):
    rb((x, y, 0.22), (w, 0.95, 0.36), M['velvet'], 0.08, rot); rb((x, y + 0.38, 0.62), (w, 0.22, 0.6), M['velvet'], 0.1, rot)
    for sx in (-1, 1): rb((x + sx * (w / 2 - 0.12), y, 0.5), (0.24, 0.95, 0.28), M['velvet'], 0.1, rot)
    for k in range(int(w)): rb((x - w / 2 + 0.6 + k * (w - 1.2) / max(int(w) - 1, 1), y + 0.15, 0.6), (0.42, 0.14, 0.38), M[('coral', 'mustard', 'pink', 'cream')[k % 4]], 0.08, rot - 0.1)
    for sx in (-1, 1): cyl((x + sx * (w / 2 - 0.2), y - 0.3, 0.03), 0.04, 0.06, M['gold'], v=8)


def bookshelf(x, y, w, h, M, face=-1, seed=1):
    rr = random.Random(seed); rb((x, y, h / 2), (w, 0.4, h), M['wood'], 0.01)
    for k in range(1, 5):
        z = k * h / 5; box((x, y + face * 0.01, z), (w - 0.06, 0.38, 0.03), M['wood'])
        xx = x - w / 2 + 0.08
        while xx < x + w / 2 - 0.1:
            bw = rr.uniform(0.04, 0.09); bh = rr.uniform(0.22, h / 5 - 0.08)
            box((xx + bw / 2, y + face * 0.02, z + 0.015 + bh / 2), (bw, 0.28, bh), M[rr.choice(('red', 'blue', 'green', 'yellow', 'navy', 'coral', 'cream'))]); xx += bw + 0.005
            if rr.random() < 0.06: xx += 0.15


def living_room(M_set, lit_lamps=True):
    """Her living room: herringbone floor, cream panelled walls, big arched windows to the sea, teal velvet sofa,
    patterned rug, glass+gold coffee table, bookshelf, abstract art, floor lamp, chandelier, monstera plants, desk + laptop."""
    M = P(); W, D, H = 10.0, 8.0, 4.2
    plane((0, 0, 0), W, D, M['herring'], apply=True)
    wall = tex_mat('pp_wall', 'noise', (0.9, 0.82, 0.68), (0.95, 0.88, 0.75), scale=3, bump=0.03)
    box((0, D / 2, H / 2), (W, 0.2, H), wall); box((-W / 2, 0, H / 2), (0.2, D, H), wall); box((W / 2, 0, H / 2), (0.2, D, H), wall); box((0, 0, H + 0.1), (W, D, 0.2), wall)
    for k in range(5): rb((-W / 2 + 1 + k * 2, D / 2 - 0.12, 0.55), (1.6, 0.04, 0.8), M['cream'], 0.02)                 # wainscot panels
    box((0, D / 2 - 0.12, 1.0), (W, 0.06, 0.06), M['gold'])
    # two tall arched windows on the back wall with the sea + sky outside
    import bugatti_set as BS
    for xx in (-2.6, 2.6):
        BS.arch_shape(xx, D / 2 - 0.1, 1.0, 1.9, 2.2, M['white'])
        BS.arch_shape(xx, D / 2 - 0.14, 1.05, 1.7, 2.15, flat('pp_window', (0.42, 0.68, 0.95), 0.1, emit=0.35))
        box((xx, D / 2 - 0.17, 2.3), (0.04, 0.02, 2.6), M['white']); box((xx, D / 2 - 0.17, 2.4), (1.7, 0.02, 0.04), M['white'])
        for sx in (-1, 1): rb((xx + sx * 1.15, D / 2 - 0.3, 2.0), (0.35, 0.12, 3.6), M['coral'], 0.05)                # curtains
    bpy.ops.object.light_add(type='AREA', location=(0, D / 2 - 0.6, 2.5)); o = bpy.context.object; o.data.energy = 110; o.data.size = 7; o.data.color = (1, 0.95, 0.88)
    o.rotation_euler = (math.radians(90), 0, 0)
    # rug + sofa + coffee table
    cyl((0, 0.3, 0.01), 2.2, 0.01, M['rug'], v=64)
    sofa(0, 1.9, 3.2, M); rb((-2.6, 0.9, 0.3), (0.9, 0.9, 0.6), M['mustard'], 0.12)                                 # armchair
    rb((-2.6, 1.25, 0.75), (0.9, 0.2, 0.6), M['mustard'], 0.1)
    cyl((0, 0.3, 0.42), 0.8, 0.04, M['glass'], v=40); torus((0, 0.3, 0.42), 0.8, 0.025, M['gold'])
    for a in range(4): cyl((0.6 * math.cos(a * math.pi / 2 + 0.78), 0.3 + 0.6 * math.sin(a * math.pi / 2 + 0.78), 0.21), 0.02, 0.42, M['gold'], v=8)
    cyl((0.25, 0.4, 0.55), 0.1, 0.22, M['white'], v=20); [ball((0.25 + R.uniform(-0.12, 0.12), 0.4 + R.uniform(-0.12, 0.12), 0.72 + R.uniform(0, 0.12)), 0.06, M[R.choice(('pink', 'coral', 'mustard'))], sub=1) for _ in range(8)]
    rb((-0.3, 0.2, 0.47), (0.35, 0.25, 0.05), M['navy'], 0.01)                                                        # book on table
    # bookshelf + art + plants + floor lamp + side table
    bookshelf(-3.4, D / 2 - 0.35, 1.4, 3.2, M, face=-1)
    wall_art(-W / 2 + 0.12, 0.6, 2.3, 1.2, 1.0, M, face=1, seed=3)
    wall_art(0.0, D / 2 - 0.12, 3.45, 1.4, 0.5, M, seed=4)
    for (x, y) in ((-4.2, 3.4), (4.2, 3.3)):
        cyl((x, y, 0.3), 0.3, 0.6, M['white'], v=20, r2=0.25)
        for k in range(9):
            a = k * 0.7; o = ball((x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, 1.0 + R.uniform(0, 0.8)), 0.3, M['leaf'], sub=2, sq=(1, 0.5, 0.12)); o.rotation_euler = (R.uniform(-0.5, 0.5), R.uniform(0.3, 0.8), a)
    cyl((2.4, 2.6, 0.9), 0.02, 1.8, M['gold'], v=8); cyl((2.4, 2.6, 0.02), 0.2, 0.04, M['gold'], v=16)
    cyl((2.4, 2.6, 1.9), 0.28, 0.35, M['cream'], v=24, r2=0.2)
    if lit_lamps: bpy.ops.object.light_add(type='POINT', location=(2.4, 2.6, 1.8)); o = bpy.context.object; o.data.energy = 60; o.data.color = (1, 0.8, 0.55)
    # chandelier: gold ring + glowing bulbs
    cyl((0, 0.5, H - 0.4), 0.01, 0.8, M['gold'], v=6); torus((0, 0.5, H - 0.85), 0.5, 0.025, M['gold'])
    for k in range(8): a = k * math.pi / 4; ball((0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a), H - 0.78), 0.06, M['bulb'], sub=1)
    bpy.ops.object.light_add(type='POINT', location=(0, 0.5, H - 1.0)); o = bpy.context.object; o.data.energy = 140; o.data.color = (1, 0.82, 0.6)
    # desk with laptop (screen = car shape + 5 stars, no text) by the right window
    rb((3.4, -1.6, 0.74), (1.6, 0.7, 0.05), M['wood'], 0.01)
    for sx in (-0.7, 0.7):
        for sy in (-0.28, 0.28): cyl((3.4 + sx, -1.6 + sy, 0.37), 0.025, 0.74, M['gold'], v=8)
    rb((3.4, -1.65, 0.78), (0.5, 0.34, 0.02), M['steel'], 0.005)
    o = rb((3.4, -1.48, 0.95), (0.5, 0.02, 0.33), M['steel'], 0.005); o.rotation_euler.x = math.radians(-12)
    scr = flat('pp_lap', (0.93, 0.95, 1.0), 0.2, emit=1.5); o = box((3.4, -1.5, 0.95), (0.46, 0.005, 0.29), scr); o.rotation_euler.x = math.radians(-12)
    o = rb((3.4, -1.505, 0.93), (0.26, 0.004, 0.06), flat('pp_lapcar', (0.15, 0.17, 0.2), 0.3), 0.02); o.rotation_euler.x = math.radians(-12)   # one car photo
    for k in range(5): o = ball((3.28 + k * 0.06, -1.507, 1.03), 0.014, flat('pp_star', (1.0, 0.75, 0.05), 0.3, emit=2.0), sub=1)     # 5 stars
    wall_art(W / 2 - 0.12, -1.6, 2.2, 1.0, 1.2, M, face=-1, seed=9); bpy.context.object.rotation_euler.z = 0
    for (x, y) in ((4.4, -3.2),):
        cyl((x, y, 0.3), 0.3, 0.6, M['coral'], v=20, r2=0.25)
        for k in range(9):
            a = k * 0.7; o = ball((x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, 1.0 + R.uniform(0, 0.8)), 0.3, M['leaf'], sub=2, sq=(1, 0.5, 0.12)); o.rotation_euler = (R.uniform(-0.5, 0.5), R.uniform(0.3, 0.8), a)
    rb((2.6, -1.0, 0.45), (0.5, 0.5, 0.08), M['velvet'], 0.04); rb((2.6, -0.78, 0.8), (0.5, 0.08, 0.6), M['velvet'], 0.04)   # desk chair
    return dict(W=W, D=D, H=H)


# ---------------- garage dressing ----------------
def garage_props(M_set):
    M = P()
    # shelves of colourful oil cans / boxes on the left wall
    for k in range(3):
        z = 1.0 + k * 0.9; box((-6.6, 1.0, z), (0.5, 5, 0.04), M['steel'])
        for j in range(16): cyl((-6.6, -1.3 + j * 0.3, z + 0.17), 0.1, 0.3, M[R.choice(('red', 'blue', 'yellow', 'green', 'coral'))], v=12)
    # hydraulic lift posts (red) + workbench + toolbox + drums + extinguisher + hanging lamp + posters
    for sx in (-1.8, 2.4):
        for sy in (-1.2, 4.0): rb((sx, sy, 1.6), (0.3, 0.3, 3.2), M['red'], 0.02)
    rb((3.6, 6.3, 0.9), (3.0, 0.8, 0.08), M['wood'], 0.01); rb((3.6, 6.3, 0.45), (2.9, 0.7, 0.8), M['navy'], 0.02)
    for j in range(5): rb((2.4 + j * 0.55, 6.3, 1.0), (0.3, 0.2, 0.12 + 0.05 * j), M[('red', 'yellow', 'blue', 'green', 'coral')[j]], 0.02)
    for j, c in enumerate(('blue', 'red', 'yellow')): cyl((5.9, 4.2 + j * 0.7, 0.45), 0.3, 0.9, M[c], v=24)
    cyl((-6.5, 5.5, 0.35), 0.12, 0.7, M['red'], v=16); cyl((-6.5, 5.5, 0.78), 0.03, 0.15, M['black'], v=8)
    for (x, c) in ((-2.4, 'mustard'), (-0.6, 'velvet'), (1.2, 'coral')):
        box((x, 6.83, 3.8), (1.1, 0.02, 0.8), M[c]); cyl((x, 6.81, 3.8), 0.25, 0.01, M['white'], rot=(math.pi / 2, 0, 0), v=24)
    for (x, y) in ((0.3, 1.5),):
        cyl((x, y, 5.2), 0.01, 1.6, M['black'], v=6); cyl((x, y, 4.35), 0.5, 0.3, M['black'], v=24, r2=0.08)
        bpy.ops.object.light_add(type='SPOT', location=(x, y, 4.2), rotation=(0, 0, 0)); o = bpy.context.object; o.data.energy = 600; o.data.spot_size = 1.6; o.data.color = (1, 0.9, 0.7)
    torus((-5.6, 3.0, 0.15), 0.36, 0.15, M['rubber']); torus((-5.6, 3.0, 0.45), 0.36, 0.15, M['rubber'])
    rb((-1.4, -1.0, 0.08), (0.5, 1.0, 0.08), M['red'], 0.02)                                                        # creeper board


# ---------------- street dressing ----------------
def street_props(kind, M_set, x=0.0):
    M = P()
    if kind == 'bed':                                    # hotel: red carpet, gold rope posts, luggage cart, doorman stand
        plane((x + 3.6, -2.2, 0.16), 2.0, 4.0, M['red'], apply=True)
        for sy in (-1, 1):
            for k in range(4): cyl((x + 3.6 + sy * 1.2, -3.6 + k * 1.0, 0.5), 0.04, 1.0, M['gold'], v=10); ball((x + 3.6 + sy * 1.2, -3.6 + k * 1.0, 1.02), 0.06, M['gold'], sub=1)
        rb((x + 6.0, -1.8, 0.4), (0.9, 0.6, 0.06), M['gold'], 0.01)
        for k, c in enumerate(('navy', 'coral', 'mustard')): rb((x + 6.0, -1.8, 0.65 + k * 0.32), (0.7, 0.45, 0.3), M[c], 0.05)
        torus((x + 6.0, -1.8, 1.9), 0.4, 0.03, M['gold'], rot=(math.pi / 2, 0, 0))
    if kind in ('fork', 'bed', 'bag'):                   # café tables with striped parasols
        for k, xx in enumerate((-4.5, -1.6) if kind != 'bed' else (-4.8,)):
            cyl((x + xx, -2.6, 0.38), 0.4, 0.04, M['white'], v=24); cyl((x + xx, -2.6, 0.2), 0.04, 0.4, M['black'], v=8)
            for sx in (-1, 1): rb((x + xx + sx * 0.6, -2.6, 0.25), (0.4, 0.4, 0.05), M['black'], 0.01); rb((x + xx + sx * 0.78, -2.6, 0.45), (0.05, 0.4, 0.45), M['black'], 0.01)
            cyl((x + xx, -2.6, 1.2), 0.03, 2.4, M['white'], v=8); cyl((x + xx, -2.6, 2.35), 1.2, 0.45, M['stripe'], v=16, r2=0.05)
    if kind == 'plane':                                  # airport: luggage trolleys + suitcases
        for k in range(3):
            rb((x - 4 + k * 1.4, -2.6, 0.3), (0.6, 0.9, 0.05), M['steel'], 0.01)
            for j, c in enumerate(('coral', 'navy', 'mustard')[:3 - k % 2]): rb((x - 4 + k * 1.4, -2.6, 0.55 + j * 0.42), (0.5, 0.75, 0.4), M[c], 0.06)
    if kind == 'tooth':                                  # dentist: bench + plants + bike
        bench(x - 4.0, -2.0, 0.0)
        for k in range(2):
            torus((x - 1.4 + k * 1.0, -2.6, 0.35), 0.33, 0.03, M['black'], rot=(math.pi / 2, 0, math.pi / 2))
        rb((x - 0.9, -2.6, 0.62), (1.0, 0.04, 0.04), M['coral'], 0.01)
    for k in range(5): flower_pot(x - 6.5 + k * 3.2, -0.6, 0.8)
    for sx in (-1, 1): lamp_post(x + sx * 6.9, -4.4, 4.0)
    cyl((x + 5.4, -4.6, 0.45), 0.25, 0.9, M['navy'], v=16)                                                          # bin
    cyl((x - 5.6, -4.7, 0.35), 0.13, 0.7, M['red'], v=12); ball((x - 5.6, -4.7, 0.72), 0.13, M['red'], sub=2)       # hydrant

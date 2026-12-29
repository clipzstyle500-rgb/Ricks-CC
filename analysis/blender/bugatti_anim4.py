"""Bugatti thief Short: FULL 63 s in the approved v4 style (user: "Great all ... make like other scene, if you need anything
Sketchfab get, make high real").
Shots 0-9.1 s are the approved test (bugatti_anim3). The rest uses the same rules: camera moving every frame, eased travels inside a
set, dissolves between sets, characters always moving, expressions only (no lip flap: the narrator speaks, nobody on screen talks),
real Sketchfab / Poly Haven props (see rio_clips/bugatti_scene/CREDITS.md), no text, logos or numbers anywhere.
Sets: night / day / morning = the villa courtyard; places = warehouse, hotel, cafe, airport, dentist; garage; living.
Usage: python bugatti_anim4.py SET [--range A B] [--step N]   frames -> scratchpad/bug3 (same folder as the test)
"""
import bpy, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_anim3 as B3
import bugatti_anim2 as B2
import bugatti_anim as BA
import bugatti_set as BS
import bugatti_real as BR
from bugatti_set import CAR, flat, box, cyl
from bugatti_anim import ease, lerp, lerpv, A, car_park, car_leave, CROT
from bugatti_anim2 import face_cam, head_of
from bugatti_anim3 import to_world, car_in, ARRIVE_ROT, car_axes, f_

G = BA.G
SF = os.path.join(HERE, 'sf')
U = dict(croissant='d6892307f73d4959ba36def29430389e', keyfob='ba39170c1def4e90ad5d868fe4664f05', tracker='07a87b56cdf747d9b6851cacfb1b2a1e',
         vacuum='ff52b849a1c84e7d89a9319977a6cdbc', sponge='d3cd1801237e479daccedf1f93e46ae7', bucket='cb484683659d465796ed5af8664cf58f',
         envelope='b2be990d9e93441d939631c49738f591', choc='9e47c2674361400cb39bdc9df4cb2489', laptop='7d870e900889481395b4a575b9fa8c3e',
         gate='7d5aaa6d438e44a8913123f1f061af5c', tires='f9d64bd1fdde49fe8571f83f59114663', oilcan='5f20b627716e4960bf48b4f80b0be05a',
         lift='c64bf7abd37f46c2b26323a59a7aaca9', clipboard='8650234a2e7949ca9fe9b4124e000d97', hotel='2e3fba6f6727468da18dc6b1c68134de',
         warehouse='daa7fd3ff88945298d00045ca40a4c03', cup='37e6805f2b7a4158a1d61fe75f8e2a33', tooth='419c4c03e05f4a83b565a29f354308e3',
         garage='778f5663b0c244508342bdc0f7a1db38', plane='65cc7c4349174f7bbb20ed70206377b5', living='afb8cb0cbee1488caf61471ef14041e9',
         house='798ffaeadacf4e08a2665785422fb45d')
ARR = dict(P=CAR, rot=ARRIVE_ROT)                  # parked after an arrival (nose to the villa)
WARE, HOTEL, CAFE, AIR, DENT = (300.0, 0.0), (400.0, 0.0), (412.0, 0.0), (500.0, 0.0), (600.0, 0.0)
GATE_Y = -16.5


# ------------------------------------------------------------------ prop import
def glb(key, size, pick=None, drop=None, axis=None, zmin=None, static=False):
    """Import a Sketchfab glb under an empty, scaled so its largest side (or `axis` 0/1/2) = size m, centred in x/y, base at z 0."""
    p = os.path.join(SF, U[key], 'model.glb')
    root = bpy.data.objects.new(key, None); bpy.context.collection.objects.link(root)
    if not os.path.exists(p):
        if not static: G.setdefault('props', {})[key] = root
        return root
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    for o in [o for o in new if o.type == 'MESH']:
        if (pick and not any(k in o.name for k in pick)) or (drop and any(k in o.name for k in drop)):
            bpy.data.objects.remove(o, do_unlink=True)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(q[i] for q in pts) for i in range(3)]); mx = Vector([max(q[i] for q in pts) for i in range(3)])
    ext = mx - mn; k = size / (ext[axis] if axis is not None else max(ext))
    inner = bpy.data.objects.new(key + '_in', None); bpy.context.collection.objects.link(inner); inner.parent = root
    for o in new:
        if o.parent is None: o.parent = inner
    inner.scale = (k, k, k); inner.location = (-(mn.x + mx.x) / 2 * k, -(mn.y + mx.y) / 2 * k, -(mn.z if zmin is None else zmin) * k)
    root['ext'] = tuple(ext * k)
    if not static: G.setdefault('props', {})[key] = root
    return root


def show(key, on):
    r = G.get('props', {}).get(key)
    if r is None: return
    for x in [r] + list(r.children_recursive): x.hide_render = not on


def set_mat(root, fn):
    for o in root.children_recursive:
        if o.type == 'MESH':
            for s in o.material_slots:
                m = fn(s.material)
                if m is not None: s.material = m


def img_plane(name, path, w, h, emit=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    o.data.materials.append(BS.img_mat(name, path, emit=emit)); return o


# ------------------------------------------------------------------ pictures drawn here (no text, no numbers)
def pics():
    from PIL import Image, ImageDraw
    d0 = BS.SPR
    hp = os.path.join(d0, 'heartcard.png')
    if not os.path.exists(hp):
        im = Image.new('RGB', (400, 300), (250, 244, 232)); d = ImageDraw.Draw(im)
        d.rectangle([12, 12, 388, 288], outline=(214, 166, 60), width=8)
        d.ellipse([108, 70, 208, 170], fill=(200, 20, 40)); d.ellipse([192, 70, 292, 170], fill=(200, 20, 40)); d.polygon([(112, 140), (288, 140), (200, 250)], fill=(200, 20, 40))
        im.save(hp)
    tp = os.path.join(d0, 'tree_fresh.png')                     # pine air freshener: green tree, no words
    if not os.path.exists(tp):
        im = Image.new('RGBA', (300, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = (20, 140, 60, 255)
        for k, (w, y) in enumerate(((60, 40), (100, 120), (135, 210), (150, 300))):
            d.polygon([(150, y - 40), (150 - w, y + 70), (150 + w, y + 70)], fill=g)
        d.rectangle([132, 370, 168, 470], fill=(20, 120, 50, 255)); d.ellipse([140, 4, 160, 24], outline=(240, 240, 240, 255), width=4)
        im.save(tp)
    sp = os.path.join(d0, 'fleet_stars.png')                    # company page: rows of gold stars + grey blocks, no text
    if not os.path.exists(sp):
        im = Image.new('RGB', (800, 500), (246, 246, 248)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 800, 70], fill=(22, 24, 32)); d.ellipse([24, 17, 60, 53], fill=(214, 166, 60))
        def star(cx, cy, r):
            pts = [(cx + (r if j % 2 == 0 else r * 0.45) * math.sin(math.pi * j / 5), cy - (r if j % 2 == 0 else r * 0.45) * math.cos(math.pi * j / 5)) for j in range(10)]
            d.polygon(pts, fill=(240, 180, 30))
        for row in range(5):
            y = 110 + row * 76; d.rounded_rectangle([40, y - 28, 760, y + 30], 10, fill=(255, 255, 255), outline=(225, 225, 230), width=2)
            d.ellipse([56, y - 20, 96, y + 20], fill=(200, 205, 215))
            for j in range(5): star(140 + j * 46, y, 18)
            d.rounded_rectangle([400, y - 8, 720, y + 8], 6, fill=(220, 222, 228))
        im.save(sp)
    pp = os.path.join(d0, 'fleet_photo.png')                    # the fleet page: ONE photo = her real Bugatti (a frame of this video)
    src = os.path.join(B3.FR, '0012.png')
    if not os.path.exists(pp) and os.path.exists(src):
        car = Image.open(src).convert('RGB'); W, H = car.size; car = car.crop((0, int(H * 0.25), W, int(H * 0.25) + int(W * 0.62)))
        im = Image.new('RGB', (800, 500), (246, 246, 248)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 800, 70], fill=(22, 24, 32)); d.ellipse([24, 17, 60, 53], fill=(214, 166, 60))
        car = car.resize((560, int(560 * car.size[1] / car.size[0]))); im.paste(car, (120, 92))
        d.rectangle([118, 90, 682, 92 + car.size[1] + 2], outline=(214, 166, 60), width=4)
        im.save(pp)
    return hp, tp, sp, pp


# ------------------------------------------------------------------ villa extras (gate, cleaning kit, freshener, gifts, guards' things)
def villa_props(which):
    hp, tp, sp, pp = pics()
    gold = flat('gate_gold', (0.83, 0.62, 0.22), 0.25, metal=1.0)
    g = glb('gate', 5.2, pick=['gate 11_'], axis=0, static=True)                       # one ornate gate leaf pair, ~5.2 m wide
    set_mat(g, lambda m: gold); G['gate_obj'] = g
    g.location = (2.2, GATE_Y, 0)
    gr = ground(1, BR.pbr(bpy.data.materials.new('out_grass'), 'leafy_grass', 2.5, tint=(0.62, 0.85, 0.42), bump=0.5))
    gr.scale = (240, 110, 1); gr.location = (0, GATE_Y - 56.0, 0.004)                     # outside the gate: a green lawn, not grey ground
    rd = ground(1, BR.pbr(bpy.data.materials.new('out_road'), 'clean_asphalt', 3.0, tint=(0.55, 0.55, 0.58), bump=0.3))
    rd.scale = (240, 6, 1); rd.location = (0, GATE_Y - 7.0, 0.006)
    ring(2.2, GATE_Y, 14, 48, 46, 7, ['island_tree_02', 'tree_small_02'], arc=(195, 345))
    cream = bpy.data.materials.get('creamstone') or flat('pil', (0.85, 0.8, 0.7), 0.6)
    for sx in (-1, 1):                                                     # stone pillars each side
        box((2.2 + sx * 3.05, GATE_Y, 1.9), (0.8, 0.8, 3.8), cream); box((2.2 + sx * 3.05, GATE_Y, 3.88), (0.95, 0.95, 0.16), cream)
        BR.load_gltf('Lantern_01', (2.2 + sx * 3.05, GATE_Y, 3.96), 2.2)
    G['gate_x0'] = 2.2
    BR.load_gltf('outdoor_table_chair_set_01', (5.9, -6.4, 0), 1.1, rot=math.radians(-30))     # colourful cafe corner by the guards' coffee spot
    inst('flower_gazania', [(2.4 + 0.3 * j, -4.4 + 0.15 * (j % 2), 40 * j, 1.3) for j in range(12)])
    BR.load_gltf('planter_pot_clay', (2.4, -4.5, 0), 3.0); BR.load_gltf('planter_pot_clay', (5.2, -5.0, 0), 3.0)
    b = glb('bucket', 0.42); s = glb('sponge', 0.28); v = glb('vacuum', 1.05); cup = glb('cup', 0.30, axis=2)
    cro = glb('croissant', 0.30); cro2 = glb('croissant', 0.30) if False else None
    k = glb('keyfob', 0.28, axis=2); set_mat(k, lambda m: flat('fob', (0.03, 0.03, 0.035), 0.3))
    tr = glb('tracker', 0.30); set_mat(tr, lambda m: flat('trk', (0.025, 0.025, 0.03), 0.45))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(0, 0, 0)); led = bpy.context.object; led.parent = tr
    led.location = (0.07, 0.0, 0.085); G['ledm'] = flat('trk_led', (0.1, 1.0, 0.3), 0.3, emit=6.0); led.data.materials.append(G['ledm'])
    cb = glb('clipboard', 0.42); set_mat(cb, lambda m: flat('paper_blank', (0.93, 0.93, 0.9), 0.7) if m and m.name.startswith('Paper') else None)
    e = glb('envelope', 0.46, pick=['envelope_low']); set_mat(e, lambda m: flat('env_paper', (0.8, 0.68, 0.5), 0.7) if m and m.name.startswith('pict') else None)
    ch = glb('choc', 0.50)
    # heart card (held) + cheque + card on the bonnet
    root = bpy.data.objects.new('card', None); bpy.context.collection.objects.link(root); o = img_plane('heartcard_p', hp, 0.40, 0.30, emit=0.0)
    o.parent = root; o.rotation_euler.x = math.radians(90); o.location = (0, 0, 0.15); G['props']['card'] = root
    root = bpy.data.objects.new('cheque', None); bpy.context.collection.objects.link(root)
    o = box((0, 0, 0.003), (0.55, 0.24, 0.005), flat('cheque', (0.78, 0.9, 0.8), 0.6)); o.parent = root
    for j in range(3):
        o = box((-0.1 + j * 0.04, -0.06 + j * 0.05, 0.007), (0.3 - j * 0.07, 0.008, 0.002), flat('chqline', (0.4, 0.55, 0.45), 0.6)); o.parent = root
    G['props']['cheque'] = root
    root = bpy.data.objects.new('cardflat', None); bpy.context.collection.objects.link(root); o = img_plane('heartcard_f', hp, 0.40, 0.30, emit=0.0); o.parent = root; o.location.z = 0.004
    G['props']['cardflat'] = root
    # pine freshener hanging from a small mirror stalk (car-local, set per shot)
    root = bpy.data.objects.new('fresh', None); bpy.context.collection.objects.link(root)
    o = img_plane('tree_fresh_p', tp, 0.13, 0.225, emit=0.15); o.parent = root; o.rotation_euler.x = math.radians(90); o.location = (0, 0, -0.30)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0025, depth=0.19, location=(0, 0, -0.095)); st = bpy.context.object; st.parent = root; st.data.materials.append(flat('string', (0.9, 0.9, 0.9), 0.6))
    G['props']['fresh'] = root
    for key in list(G['props']): show(key, False)


# ------------------------------------------------------------------ other sets
def ground(size, mat):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(mat); return o


_INST = {}
def inst(name, pts, scale=1.0):
    """Poly Haven model placed at many spots; the mesh data is loaded once and shared (light on memory). pts = (x, y, rotz_deg[, scale])."""
    from mathutils import Matrix
    if name not in _INST:
        new = BR.load_gltf(name, (0, 0, -1000), 1.0)
        bpy.context.view_layer.update()
        _INST[name] = [(o, o.matrix_world.copy()) for o in new if o.type == 'MESH']
    for p in pts:
        x, y, rz = p[:3]; k = scale * (p[3] if len(p) > 3 else 1.0)
        root = bpy.data.objects.new(name + '_i', None); bpy.context.collection.objects.link(root)
        for o, mw in _INST[name]:
            c = bpy.data.objects.new(o.name + '_c', o.data); bpy.context.collection.objects.link(c); c.parent = root
            c.matrix_basis = Matrix.Translation((0, 0, 1000)) @ mw
        root.location = (x, y, 0); root.rotation_euler.z = math.radians(rz); root.scale = (k, k, k)


def ring(cx, cy, r0, r1, n, seed, kinds, arc=(0, 360)):
    """n trees/shrubs scattered on a ring around (cx, cy), between radius r0 and r1, inside the arc (deg)."""
    import random
    R = random.Random(seed); by = {}
    for i in range(n):
        a = math.radians(R.uniform(*arc)); r = R.uniform(r0, r1)
        by.setdefault(R.choice(kinds), []).append((cx + r * math.cos(a), cy + r * math.sin(a), R.uniform(0, 360), R.uniform(0.8, 1.25)))
    for k, pts in by.items(): inst(k, pts)


def build_places():
    sc, M = BS.new_scene(); import bugatti_med as BM; BM.mats_med(M); BM.lighting_med(sc, 'day')
    grass = BR.pbr(bpy.data.materials.new('pl_grass'), 'leafy_grass', 2.5, tint=(0.62, 0.85, 0.42), bump=0.5)
    g = ground(1, grass); g.scale = (900, 400, 1); g.location = (450, 0, 0)
    pav = BR.pbr(bpy.data.materials.new('pl_pav'), 'red_brick_pavers', 1.6, tint=(1.0, 0.86, 0.78), bump=0.6)
    asph = BR.pbr(bpy.data.materials.new('pl_asph'), 'clean_asphalt', 3.0, tint=(0.55, 0.55, 0.58), bump=0.3)
    yel = flat('tarmac_line', (0.98, 0.78, 0.1), 0.6); wht = flat('road_line', (0.95, 0.95, 0.95), 0.6)
    # ---- warehouse: a yard with crates, barrels, a covered car, a red brick shed and a ring of trees
    a = ground(1, pav); a.scale = (60, 44, 1); a.location = (WARE[0], WARE[1] + 4, 0.01)
    inst('planter_box_02', [(WARE[0] + x, WARE[1] - 6.5, 0, 1.6) for x in (-5.5, 5.5)])
    inst('flower_gazania', [(WARE[0] + x + 0.4 * j, WARE[1] - 6.5, 30 * j, 3.0) for x in (-5.5, 5.5) for j in range(-2, 3)])
    w = glb('warehouse', 46.0, static=True); w.location = (WARE[0], WARE[1] + 23, 0); w.rotation_euler.z = 0
    set_mat(w, lambda m: BR.pbr(bpy.data.materials.new('ware_metal'), 'beige_wall_001', 3.0, tint=(0.3, 0.5, 0.9), bump=0.4))
    w2 = glb('warehouse', 30.0, static=True); w2.location = (WARE[0] + 38, WARE[1] + 18, 0); w2.rotation_euler.z = math.radians(-25)
    set_mat(w2, lambda m: BR.pbr(bpy.data.materials.new('ware_red'), 'beige_wall_001', 3.0, tint=(0.85, 0.42, 0.32), bump=0.4))
    inst('wooden_crate_01', [(WARE[0] - 6, WARE[1] - 1, 10, 2.2), (WARE[0] - 4.6, WARE[1] - 0.6, 40, 2.2), (WARE[0] - 5.3, WARE[1] - 0.8, 0, 2.2)])
    inst('barrel_03', [(WARE[0] + 6, WARE[1] - 2, 0, 1.6), (WARE[0] + 6.9, WARE[1] - 1.6, 50, 1.6), (WARE[0] + 6.4, WARE[1] - 3.0, 90, 1.6)])
    inst('plastic_crate_01', [(WARE[0] + 3.5, WARE[1] - 4, 20, 2.0), (WARE[0] + 4.2, WARE[1] - 4.6, 70, 2.0)])
    inst('covered_car', [(WARE[0] - 11, WARE[1] - 3, 75)])
    inst('hand_truck', [(WARE[0] + 2.5, WARE[1] - 1.0, 30, 1.2)])
    inst('wooden_crate_01', [(WARE[0] - 6.8, WARE[1] - 3.5, 15, 2.4), (WARE[0] - 5.8, WARE[1] - 4.2, 50, 2.4), (WARE[0] - 6.4, WARE[1] - 3.8, 30, 2.4)])
    inst('barrel_03', [(WARE[0] + 5.0, WARE[1] - 3.5, 0, 1.7), (WARE[0] + 5.8, WARE[1] - 3.0, 40, 1.7)])
    inst('cardboard_box_01', [(WARE[0] + 3.0, WARE[1] - 1.5, 20, 3.0), (WARE[0] + 3.5, WARE[1] - 2.1, 70, 3.0)])
    inst('island_tree_02', [(WARE[0] + x, WARE[1] + 52 + 6 * (i % 2), 37 * i, 2.2) for i, x in enumerate(range(-36, 40, 8))])
    inst('street_lamp_02', [(WARE[0] + x, WARE[1] - 3.5, 0, 1.3) for x in (-14, 14)])
    inst('island_tree_02', [(WARE[0] - 9.5, WARE[1] + 1.0, 20, 2.0), (WARE[0] + 10.0, WARE[1] + 2.0, 140, 2.1), (WARE[0] - 13, WARE[1] + 6.0, 80, 2.3), (WARE[0] + 14, WARE[1] + 7.0, 260, 2.3)])
    inst('tree_small_02', [(WARE[0] + x, WARE[1] + 30, 45 * i, 3.2) for i, x in enumerate((-14, -4, 6, 16))])
    inst('shrub_02', [(WARE[0] + x, WARE[1] - 0.5, 20 * i, 0.6) for i, x in enumerate((-8, -6.5, 6.5, 8))])
    stripe = flat('ware_stripe', (0.95, 0.75, 0.1), 0.5)
    for k in range(-5, 6): box((WARE[0] + k * 3.0, WARE[1] - 1.2, 0.02), (0.18, 5.0, 0.01), stripe)
    ring(WARE[0], WARE[1] + 10, 34, 55, 40, 1, ['island_tree_02', 'tree_small_02'])
    inst('island_tree_02', [(WARE[0] - 27 - 4 * i, WARE[1] + 2 + 6 * i, 50 * i, 1.3) for i in range(4)])
    inst('tree_small_02', [(WARE[0] - 21, WARE[1] - 2, 0, 1.2), (WARE[0] + 24, WARE[1] - 1, 90, 1.2)])
    inst('wooden_crate_01', [(WARE[0] - 4.5, WARE[1] - 2.0, 25, 2.2), (WARE[0] - 3.6, WARE[1] - 2.4, 5, 2.2)])
    # ---- hotel street: brick pavement, a road with white lines, lamps, jacaranda trees, flowers, a twin hotel on each side
    a = ground(1, pav); a.scale = (70, 14, 1); a.location = (HOTEL[0] + 6, HOTEL[1] - 4.0, 0.012)
    r = ground(1, asph); r.scale = (80, 7, 1); r.location = (HOTEL[0] + 6, HOTEL[1] - 14.5, 0.012)
    for k in range(-8, 10): box((HOTEL[0] + k * 4.0, HOTEL[1] - 14.5, 0.02), (2.0, 0.15, 0.01), wht)
    h = glb('hotel', 18.4, axis=0, static=True); h.location = (HOTEL[0] + 2, HOTEL[1] + 4.5, 0)
    for dx, tint in ((-19.5, (1.0, 0.82, 0.8)), (23.5, (0.8, 0.9, 1.0))):
        hh = glb('hotel', 18.4, axis=0, static=True); hh.location = (HOTEL[0] + dx, HOTEL[1] + 5.0, 0)
    for k, dx in enumerate((-3.0, 0.0, 3.0)):
        BR.load_gltf('outdoor_table_chair_set_01', (CAFE[0] + dx, CAFE[1] - 1.5, 0), 1.1, rot=math.radians(20 * k))
    for dx in (-4.0, 4.0): BR.load_gltf('potted_plant_02', (CAFE[0] + dx, CAFE[1] - 0.2, 0), 1.6)
    inst('street_lamp_02', [(HOTEL[0] + x, HOTEL[1] - 4.8, 0) for x in (-12, -6, 12, 20)])
    inst('planter_box_02', [(HOTEL[0] + x, HOTEL[1] - 0.6, 0, 1.6) for x in (-9, -5, 7, 16)])
    inst('flower_gazania', [(HOTEL[0] + x + 0.4 * j, HOTEL[1] - 0.6 + 0.2 * (j % 2), 30 * j, 3.0) for x in (-9, -5, 7, 16) for j in range(-2, 3)])
    inst('jacaranda_tree', [(HOTEL[0] + x, HOTEL[1] - 1.0, 40 * i, 0.7) for i, x in enumerate((-13, 13))])
    inst('fire_hydrant', [(HOTEL[0] + 5.0, HOTEL[1] - 4.6, 0)])
    ring(HOTEL[0] + 6, HOTEL[1], 22, 45, 30, 2, ['island_tree_02', 'tree_small_02'], arc=(190, 350))
    # ---- airport: grass between taxiways, a terminal, a second plane, lamps and trees far away
    a = ground(1, asph); a.scale = (120, 36, 1); a.location = (AIR[0], AIR[1] + 8, 0.01)
    for k in range(-14, 15): box((AIR[0] + k * 4.0, AIR[1] - 7.0, 0.02), (2.2, 0.18, 0.01), yel)
    pl = glb('plane', 11.0, axis=0, static=True); pl.location = (AIR[0] + 2.0, AIR[1] + 4.0, 0); pl.rotation_euler.z = math.radians(-30)
    pl2 = glb('plane', 11.0, axis=0, static=True); pl2.location = (AIR[0] + 22.0, AIR[1] + 14.0, 0); pl2.rotation_euler.z = math.radians(-60)
    glass = flat('term_glass', (0.35, 0.62, 0.85), 0.08, metal=0.6); wall = flat('term_wall', (0.93, 0.93, 0.95), 0.4)
    box((AIR[0] + 8, AIR[1] + 34, 4.0), (70, 10, 8.0), wall); box((AIR[0] + 8, AIR[1] + 28.9, 4.2), (66, 0.2, 5.0), glass)
    box((AIR[0] + 8, AIR[1] + 34, 8.3), (72, 11, 0.6), flat('term_roof', (0.9, 0.35, 0.2), 0.5))
    cyl((AIR[0] - 30, AIR[1] + 30, 10), 1.6, 20, wall, v=24); cyl((AIR[0] - 30, AIR[1] + 30, 21.5), 3.2, 3, glass, v=24)
    cyl((AIR[0] - 30, AIR[1] + 30, 23.3), 3.5, 0.6, flat('tow_roof', (0.9, 0.35, 0.2), 0.5), v=24)
    inst('street_lamp_02', [(AIR[0] + x, AIR[1] - 12, 0, 1.4) for x in (-34, 14, 30)])
    ring(AIR[0], AIR[1], 55, 90, 40, 3, ['island_tree_02', 'tree_small_02'])
    inst('island_tree_02', [(AIR[0] + x, AIR[1] + 44 + (i % 2) * 5, 40 * i, 1.4) for i, x in enumerate(range(-40, 56, 9))])
    inst('shrub_02', [(AIR[0] + x, AIR[1] - 11.5, 30 * i, 0.5) for i, x in enumerate((-22, -17, 8, 14, 20))])
    # ---- dentist street: a row of houses, a road with a white line, a lawn, hedges, flowers, trees, lamps
    r = ground(1, asph); r.scale = (120, 7, 1); r.location = (DENT[0], DENT[1] - 9.5, 0.012)
    for k in range(-14, 15): box((DENT[0] + k * 4.0, DENT[1] - 9.5, 0.02), (2.0, 0.15, 0.01), wht)
    dr = ground(1, pav); dr.scale = (8, 9, 1); dr.location = (DENT[0] + 1.5, DENT[1] - 3.5, 0.013)
    ho = glb('house', 19.5, axis=0, static=True); ho.location = (DENT[0], DENT[1] + 8.0, 0)
    for dx, rz in ((-24.0, 0), (25.0, 0), (-4.0, 180), (22.0, 180)):
        hh = glb('house', 17.0, axis=0, static=True); hh.location = (DENT[0] + dx, DENT[1] + (8.0 if rz == 0 else -30.0), 0); hh.rotation_euler.z = math.radians(rz)
    t = glb('tooth', 1.3, pick=['polySurface39', 'polySurface44', 'polySurface53'], axis=0, static=True)
    set_mat(t, lambda m: flat('tooth_white', (0.95, 0.95, 0.92), 0.25))
    cyl((DENT[0] + 4.8, DENT[1] - 2.0, 1.3), 0.05, 2.6, flat('pole', (0.85, 0.85, 0.88), 0.3, metal=1.0), v=16)
    box((DENT[0] + 4.8, DENT[1] - 2.0, 3.25), (1.7, 0.08, 1.6), flat('signbg', (0.1, 0.55, 0.65), 0.4))
    t.location = (DENT[0] + 4.8, DENT[1] - 2.06, 2.75)
    inst('shrub_02', [(DENT[0] + x, DENT[1] - 6.2, 15 * i, 0.55) for i, x in enumerate((-14, -11, -8, 9, 12, 15))])
    inst('flower_gazania', [(DENT[0] + x + 0.35 * j, DENT[1] - 5.8, 40 * j, 3.0) for x in (-11, -6, 9, 13) for j in range(-3, 4)])
    inst('street_lamp_02', [(DENT[0] + x, DENT[1] - 6.8, 0) for x in (-16, 14)])
    inst('jacaranda_tree', [(DENT[0] - 9, DENT[1] + 2, 20, 0.8), (DENT[0] + 13, DENT[1] + 1, 200, 0.8)])
    ring(DENT[0], DENT[1], 30, 55, 34, 4, ['island_tree_02', 'tree_small_02'])
    glb('croissant', 0.30)
    BS.car(CAR[0], CAR[1], M, rot=CROT)
    return sc


def build_garage():
    sc, M = BS.new_scene()
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.25
    # own clean, bright workshop (the Sketchfab car park was dirty, grey and had graffiti letters): tiled floor, blue + cream walls, roller door
    fl = ground(1, flat('g_floor', (0.16, 0.18, 0.21), 0.6)); fl.scale = (16, 16, 1)            # smooth epoxy floor, soft reflections
    wb = flat('g_wall_lo', (0.08, 0.32, 0.62), 0.6); wc = flat('g_wall_hi', (0.92, 0.85, 0.72), 0.8); ceil = flat('g_ceil', (0.85, 0.82, 0.78), 0.9)
    for c, sz in (((0, 4.0, 0), (16, 0.15, 1)), ((-7.5, -2, 0), (0.15, 14, 1)), ((7.5, -2, 0), (0.15, 14, 1))):
        box((c[0], c[1], 0.6), (sz[0], sz[1], 1.2), wb); box((c[0], c[1], 2.7), (sz[0], sz[1], 3.0), wc)
    box((0, -2, 3.8), (16, 14, 0.15), ceil)
    beam = flat('g_beam', (0.1, 0.18, 0.35), 0.4, metal=0.6)
    for y in (-5.0, -2.0, 1.0): box((0, y, 3.55), (16, 0.25, 0.35), beam)               # dark steel beams break up the ceiling
    cyl((-4.5, -2, 3.45), 0.25, 14, flat('g_duct', (0.75, 0.75, 0.78), 0.3, metal=1.0), rot=(math.pi / 2, 0, 0), v=24)
    art = box((-5.5, 3.9, 2.5), (2.4, 0.04, 1.2), art_mat()); box((-5.5, 3.92, 2.5), (2.55, 0.03, 1.35), flat('g_frame', (0.1, 0.1, 0.1), 0.4))
    door = flat('g_door', (0.95, 0.95, 0.93), 0.5)
    box((4.5, 3.9, 1.5), (3.0, 0.08, 3.0), door)
    for k in range(10): box((4.5, 3.85, 0.15 + k * 0.3), (3.0, 0.02, 0.03), flat('g_groove', (0.7, 0.7, 0.7), 0.5))
    peg = flat('g_peg', (0.85, 0.55, 0.25), 0.7); box((3.5, 3.9, 2.2), (2.6, 0.04, 1.2), peg)
    for k in range(7): box((2.4 + k * 0.36, 3.86, 2.2 + (k % 3) * 0.15 - 0.15), (0.06, 0.02, 0.4 + (k % 2) * 0.15), flat('g_tool', (0.15, 0.15, 0.17), 0.3, metal=1.0))
    for x in (-5.0, 0.0, 5.0):                                                    # ceiling lamp tubes
        box((x, -3.5, 3.7), (0.2, 3.0, 0.05), flat('g_tube', (1, 1, 1), 0.5, emit=6.0))
    lf = glb('lift', 5.2, static=True); lf.location = (0, 0, 0); G['lift'] = lf
    ti = glb('tires', 1.25, axis=2, static=True); ti.location = (-3.0, 1.6, 0)
    ti2 = glb('tires', 1.25, axis=2, static=True); ti2.location = (-3.9, 0.4, 0)
    oc = glb('oilcan', 0.45, axis=2)
    for x in range(-2, 3):                                                       # cool work lights in the ceiling
        bpy.ops.object.light_add(type='AREA', location=(x * 3.0, 0, 3.4)); o = bpy.context.object; o.data.energy = 500; o.data.size = 1.6; o.data.color = (0.92, 0.96, 1.0)
    bpy.ops.object.light_add(type='AREA', location=(4, -6, 2.5), rotation=(math.radians(60), 0, math.radians(30))); o = bpy.context.object; o.data.energy = 600; o.data.size = 3
    BS.car(CAR[0], CAR[1], M, rot=CROT)
    # user: "garage look not perfect ... some color": warm light + coloured workshop kit (rounded, bevelled, Ricks tips)
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'AREA']: o.data.color = (1.0, 0.88, 0.72)
    bpy.ops.object.light_add(type='AREA', location=(-1.0, 3.5, 2.6), rotation=(math.radians(-70), 0, 0)); o = bpy.context.object; o.data.energy = 450; o.data.size = 3; o.data.color = (1, 0.7, 0.45)   # warm back light: bright edges
    red = flat('g_red', (0.75, 0.06, 0.05), 0.35); blue = flat('g_blue', (0.05, 0.25, 0.65), 0.4); yel = flat('g_yel', (0.95, 0.72, 0.05), 0.5)
    stl = flat('g_steel', (0.7, 0.7, 0.72), 0.25, metal=1.0); blk = flat('g_blk', (0.03, 0.03, 0.03), 0.5)
    for x, col in ((-6.4, red), (-5.5, red), (-4.6, red)):                      # tool chests along the back wall
        BS.rbox((x, 3.5, 0.55), (0.85, 0.55, 1.1), col, bevel=0.04)
        for k in range(5): box((x, 3.22, 0.2 + k * 0.2), (0.72, 0.01, 0.015), stl)  # drawer handles
    BS.rbox((-5.5, 3.5, 1.17), (2.8, 0.6, 0.06), stl, bevel=0.02)
    BS.rbox((6.6, 1.0, 1.0), (1.2, 0.5, 2.0), blue, bevel=0.04)                   # tall blue cabinet
    for y in (-2.5, 2.5): box((0, y, 0.01), (5.0, 0.14, 0.02), yel)            # yellow floor lines round the lift (car on it at 0,0)
    for x in (-2.5, 2.5): box((x, 0, 0.01), (0.14, 5.0, 0.02), yel)
    box((-1.5, -3.4, 0.012), (8.0, 0.16, 0.024), yel); box((-1.5, -3.15, 0.012), (8.0, 0.05, 0.024), blk)   # safety line in front of the lift
    ti3 = glb('tires', 1.0, axis=2, static=True); ti3.location = (-4.4, -5.6, 0)
    box((-2.6, -4.1, 0.006), (1.6, 1.0, 0.012), flat('g_mat', (0.06, 0.06, 0.07), 0.9))   # dark rubber mat under him
    BR.load_gltf('plastic_crate_01', (-5.4, -1.2, 0), 1.0, rot=0.4); BR.load_gltf('barrel_03', (5.6, 3.2, 0), 1.0); BR.load_gltf('barrel_03', (6.3, 2.9, 0), 1.0)
    return sc


def art_mat():
    """A bright abstract painting (colour blocks and waves, no text) in place of the plain white wall panels."""
    m = bpy.data.materials.get('lv_art')
    if m: return m
    m = bpy.data.materials.new('lv_art'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 1.6; wv.inputs['Distortion'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (0.05, 0.35, 0.6, 1); e[1].color = (0.98, 0.75, 0.2, 1)
    e.new(0.35).color = (0.9, 0.25, 0.2, 1); e.new(0.65).color = (0.2, 0.65, 0.45, 1); cr.color_ramp.interpolation = 'CONSTANT'
    nt.links.new(wv.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.6
    return m


def room_mats():
    """Ricks-style warm room: peach walls, real wood parquet floor, coloured sofa, no plain white."""
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            if m.name.startswith('Structure'):
                fl = BR.pbr(bpy.data.materials.new('lv_floor'), 'herringbone_parquet', 1.2, tint=(1.0, 0.85, 0.7), bump=0.4)
                nt = fl.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
                wall = nt.nodes.new('ShaderNodeBsdfPrincipled'); wall.inputs['Base Color'].default_value = (0.93, 0.62, 0.45, 1); wall.inputs['Roughness'].default_value = 0.85
                geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
                pos = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], pos.inputs[0])
                up = nt.nodes.new('ShaderNodeMath'); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.7; nt.links.new(sep.outputs[2], up.inputs[0])
                low = nt.nodes.new('ShaderNodeMath'); low.operation = 'LESS_THAN'; low.inputs[1].default_value = 0.3; nt.links.new(pos.outputs[2], low.inputs[0])
                both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; nt.links.new(up.outputs[0], both.inputs[0]); nt.links.new(low.outputs[0], both.inputs[1])
                mix = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(both.outputs[0], mix.inputs[0]); nt.links.new(wall.outputs[0], mix.inputs[1]); nt.links.new(bs.outputs[0], mix.inputs[2])
                nt.links.new(mix.outputs[0], out.inputs['Surface']); sl.material = fl
            elif m.name.startswith('AbstractArt'): sl.material = art_mat()
            elif m.name.startswith('Sofa'): sl.material = flat('lv_sofa', (0.12, 0.42, 0.5), 0.8)
            elif m.name.startswith('Pillows'): sl.material = flat('lv_pill', (0.98, 0.75, 0.25), 0.8)
            elif m.name.startswith('TVStand') or m.name.startswith('CoffeeTable'): sl.material = BR.pbr(bpy.data.materials.new('lv_wood'), 'wood_planks', 0.8, tint=(0.8, 0.55, 0.35), bump=0.3)


def build_living():
    sc, M = BS.new_scene(); hp, tp, sp, pp = pics()
    import bugatti_med as BM; BM.lighting_med(sc, 'day')
    lv = glb('living', 11.8, axis=0, zmin=-0.21, static=True); lv.location = (0, -0.4, 0)          # model floor at z -0.21; coffee table back at y 0
    lp = glb('laptop', 0.40, axis=0, static=True); G['laptop'] = lp
    lp.location = (-0.23, 0.0, 0.32); lp.rotation_euler.z = math.radians(90)               # on the coffee table, screen faces +x (her side)
    ext = lp['ext']
    for nm, path in (('scr_stars', sp), ('scr_photo', pp)):
        o = img_plane(nm, path, ext[0] * 0.86, ext[2] * 0.8, emit=1.2); o.parent = lp
        o.rotation_euler.x = math.radians(90 - 3); o.location = (0, ext[1] * 0.44, ext[2] * 0.52); G[nm] = o
    room_mats()
    wm = bpy.data.materials['lv_floor']                                                   # the model is open at a corner (tree + sky showed behind her): close it with walls
    for c, sz in (((0, 2.58, 2.0), (12.0, 0.08, 6.0)), ((5.98, -0.4, 2.0), (0.08, 6.0, 6.0)), ((-5.98, -0.4, 2.0), (0.08, 6.0, 6.0))):
        box(c, sz, wm)
    wd = BR.pbr(bpy.data.materials.new('lv_panel'), 'wood_planks', 0.8, tint=(0.55, 0.33, 0.2), bump=0.3)   # dark wood panel low on the new walls: a darker band, like the model's own walls
    box((0, 2.53, 0.25), (12.0, 0.04, 0.95), wd); box((5.93, -0.4, 0.25), (0.04, 6.0, 0.95), wd)
    art = box((5.9, -0.6, 1.55), (0.03, 1.5, 0.95), art_mat()); fr = flat('lv_frame', (0.85, 0.65, 0.25), 0.4)
    box((5.92, -0.6, 1.55), (0.02, 1.62, 1.07), fr)
    L = BR.load_gltf
    rug = ground(1, flat('rug', (0.62, 0.12, 0.14), 0.9)); rug.scale = (3.6, 2.6, 1); rug.location = (-0.2, 0.0, -0.19)
    rb = ground(1, flat('rug_border', (0.95, 0.78, 0.35), 0.8)); rb.scale = (3.9, 2.9, 1); rb.location = (-0.2, 0.0, -0.195)
    inst('modern_arm_chair_01', [(1.9, 1.5, 230, 1.0)])
    inst('wooden_bookshelf_worn', [(2.8, 2.3, 180, 1.0), (-3.6, 2.3, 180, 1.0)])
    inst('decorative_book_set_01', [(2.8, 2.25, 180, 1.0)])
    inst('potted_plant_04', [(5.4, 1.6, 0, 1.8), (5.4, -2.6, 0, 1.8), (3.6, 1.9, 0, 1.6), (-2.4, -2.2, 60, 1.6), (4.6, -2.3, 30, 1.8)])
    inst('potted_plant_01', [(1.0, 2.2, 0, 1.4), (-1.0, 2.2, 90, 1.4)])
    inst('side_table_01', [(1.6, 0.6, 0, 1.0)]); inst('brass_vase_02', [(1.6, 0.6, 0, 1.4)])
    inst('ceramic_vase_03', [(0.9, 2.35, 0, 2.0)])
    inst('throw_pillows_01', [(-1.6, 0.0, 90, 1.1)])
    inst('modern_ceiling_lamp_01', [(-0.2, 0.0, 0, 1.0)])
    for o in [o for o in bpy.data.objects if o.name.startswith('modern_ceiling_lamp_01_i')]: o.location.z = 2.0
    inst('hanging_picture_frame_02', [(2.0, 2.42, 180, 1.4), (4.0, 2.42, 180, 1.4)])
    for o in [o for o in bpy.data.objects if o.name.startswith('hanging_picture_frame_02_i')]: o.location.z = 1.5
    lawn = ground(1, BR.pbr(bpy.data.materials.new('lv_lawn'), 'leafy_grass', 2.5, tint=(0.62, 0.85, 0.42), bump=0.5)); lawn.scale = (80, 60, 1); lawn.location = (0, -33.0, -0.25)
    ring(0, -2.6, 6, 22, 30, 11, ['island_tree_02', 'tree_small_02'], arc=(200, 340))
    inst('jacaranda_tree', [(-4.0, -7.5, 30, 0.6), (4.5, -8.5, 200, 0.6)])
    inst('island_tree_02', [(x, -5.5 - (i % 2) * 1.5, 50 * i, 1.5) for i, x in enumerate((-3.5, -1.2, 1.2, 3.5))])
    inst('shrub_02', [(x, -3.6, 30 * i, 0.45) for i, x in enumerate((-3.0, -1.0, 1.0, 3.0))])
    cur = flat('curtain', (0.75, 0.15, 0.18), 0.9)
    for x in (-2.35, 2.35): box((x, -2.45, 1.3), (0.45, 0.08, 2.7), cur)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(200))); o = bpy.context.object; o.data.energy = 3.2; o.data.color = (1, 0.86, 0.66); o.data.angle = 0.05
    for x, y in ((-1.5, -1.0), (1.5, -1.0), (2.5, 1.5)):
        bpy.ops.object.light_add(type='AREA', location=(x, y, 3.0)); o = bpy.context.object; o.data.energy = 380; o.data.size = 2.0; o.data.color = (1, 0.84, 0.66)
    bpy.ops.object.light_add(type='POINT', location=(-1.8, 1.95, 1.7)); o = bpy.context.object; o.data.energy = 60; o.data.color = (1, 0.7, 0.4)
    return sc


EXPO = dict(places=-0.6, garage=-0.9, living=-0.15)


def build(which):
    if which in ('night', 'day', 'morning'):
        sc = B3.build(which); villa_props(which); return sc
    sc = dict(places=build_places, garage=build_garage, living=build_living)[which]()
    sc = bpy.context.scene
    if 'chars' not in bpy.data.collections: ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o, do_unlink=True)
    r = sc.render; r.resolution_x, r.resolution_y = BA.RES; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = BA.SMP
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    r.use_persistent_data = True; r.use_motion_blur = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = EXPO[which]
    bpy.ops.object.camera_add(location=(0, -10, 2)); G['cam'] = bpy.context.object; sc.camera = G['cam']; G['cam'].data.clip_end = 3000
    G['car'] = bpy.data.objects.get('car'); G['fresh'] = None; G['led'] = None; G['gates'] = []
    B3.make_phone()
    if which != 'garage': pass
    return sc


# ------------------------------------------------------------------ shots
def orbit(c, R, a, z):
    a = math.radians(a); return (c[0] + R * math.sin(a), c[1] - R * math.cos(a), z)


def at(P, dz=0.0): return (P[0], P[1], (P[2] if len(P) > 2 else 0) + dz)


def s_report(u, t, f):       # "But before they finished the report,": the cop writes on a REAL clipboard, she taps her foot
    Pc = (-0.9, -12.4, 0); Pg = (0.7, -12.9, 0); hd, D = head_of(Pc, 1.7)
    cam, tgt = face_cam(Vector(hd).lerp(Vector(head_of(Pg, 1.75)[0]), 0.5), D, lerp(0.19, 0.25, u), 22, az=lerp(-16, 6, u), el=-6, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(-2, 1.5, u), car=None,
                actors=[A('cop', Pc, eyes='half', mouth='line', hold='phone', prop='clipboard', arm_r=(110, 0.55), motion='write'),
                        A('girl', Pg, h=1.75, eyes='look_l', mouth='flat', arm_l=(-30, 0.55), arm_r=(30, 0.55), motion='tap')])


def s_washed(u, t, f):       # "the car was back, washed, vacuumed": the car rolls in, the thief scrubs it with a REAL sponge, bucket + vacuum
    cr = car_in(t, 10.25, 11.15) if t < 11.15 else ARR
    P = to_world(CAR, ARRIVE_ROT, -1.75, 0.6); c = (lerp(CAR[0], P[0], 0.5), lerp(CAR[1], P[1], 0.5))
    a = lerp(-70, -20, ease(u)); R = lerp(6.0, 4.2, u)
    cam = orbit(c, R, a, lerp(1.6, 1.1, u)); tgt = (c[0], c[1], 0.75)
    if t > 11.7:                                                              # "vacuumed": swing onto the vacuum beside the door
        k = ease((t - 11.7) / 0.6); vz = Vector(to_world(CAR, ARRIVE_ROT, -1.5, -1.2)); tgt = tuple(Vector(tgt).lerp(vz + Vector((0, 0, 0.5)), k * 0.6))
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(3, -2, u), car=cr,
                props={'bucket': (to_world(CAR, ARRIVE_ROT, -1.55, 1.35), 0.3), 'vacuum': (to_world(CAR, ARRIVE_ROT, -1.55, -1.25), 1.2)} if t > 10.9 else {},
                actors=[A('thief', P, eyes='happy', mouth='smile', hold='phone', prop='sponge', arm_r=(95, 0.6), arm_l=(-40, 0.55), motion='scrub', t0=10.9)] if t > 10.9 else [])


def fresh_pos():
    return Vector(to_world(CAR, ARRIVE_ROT, -1.02, -0.55, 1.02))


def s_fresh(u, t, f):        # "with a brand new air freshener on the mirror": macro, the pine tree swings
    m = fresh_pos(); out, nose = car_axes(ARRIVE_ROT)
    cam = m + out * lerp(0.95, 0.7, u) + nose * lerp(-0.35, 0.05, u) + Vector((0, 0, lerp(-0.12, -0.05, u)))
    return dict(cam=tuple(cam), tgt=tuple(m + Vector((0, 0, -0.28))), lens=40, roll=lerp(-4, 2, u), car=ARR, dof=tuple(m + Vector((0, 0, -0.3))),
                props={'fresh': (tuple(m), math.degrees(math.atan2(out.y, out.x)) + 90, 18 * math.sin(t * 7.5) * math.exp(-1.2 * (t - 12.85)))}, actors=[])


def s_vanish(u, t, f):       # "Next morning, at exactly seven, it vanished again.": sunrise, she sips coffee, the car shoots off
    Pg = (2.6, -7.4, 0); cr = car_leave(t, 15.6, 16.5) if t > 15.6 else car_park()
    gone = t > 15.75; hd, D = head_of(Pg, 1.75)
    if t < 15.6:
        c0 = orbit((1.2, -9.0), lerp(7.0, 6.0, u), lerp(-28, -18, u), lerp(3.4, 2.7, u)); tg = (1.0, -8.6, 0.9); lens = 22
    else:
        k = ease((t - 15.6) / 0.6); c1, t1 = face_cam(hd, D, 0.42, 22, az=-22, el=-6, fy=0.45)
        c0 = lerpv(orbit((1.2, -9.0), 6.0, -18, 2.7), c1, k); tg = lerpv((1.0, -8.6, 0.9), t1, k); lens = 22
    return dict(cam=c0, tgt=tg, lens=lens, roll=lerp(-3, 2, u), car=cr,
                actors=[A('girl', Pg, h=1.75, eyes='wide' if gone else 'half', mouth='O' if gone else 'line', hold='phone', prop='cup', arm_r=(110, 0.55) if not gone else (130, 0.6),
                          arm_l=(-30, 0.55) if not gone else (-110, 0.6), motion='sip' if not gone else 'jolt', t0=15.75)])


def s_nightback(u, t, f):    # "At exactly eight that night, it was back.": headlights sweep in, the thief pops out, waves
    cr = car_in(t, 16.35, 17.5) if t < 17.5 else ARR
    P = to_world(CAR, ARRIVE_ROT, -1.7, -0.2)
    a = lerp(-200, -160, ease(u)); R = lerp(6.0, 4.5, u)
    cam = orbit((CAR[0] - 0.6, CAR[1] - 1.5), R, a, lerp(0.6, 1.2, u)); tgt = (lerp(cr['P'][0], P[0], 0.4), lerp(cr['P'][1], P[1], 0.4), 0.8)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(4, -1, u), car=cr,
                actors=[A('thief', P, eyes='happy', mouth='smile', arm_r=(140, 0.6), arm_l=(-30, 0.55), motion='wave', t0=17.4)] if t > 17.4 else [])


def gate_open(t, t0, t1, opening=True):
    k = ease((t - t0) / (t1 - t0)); return k if opening else 1 - k


def s_gate(u, t, f):         # "So the billionaire bought a $50,000 security gate.": the REAL gold gate slides shut, she stands proud
    Pg = (2.2, GATE_Y + 2.2, 0); hd, D = head_of(Pg, 1.75)
    c0 = (2.2 + lerp(1.6, 0.6, u), GATE_Y + lerp(8.0, 6.2, u), lerp(0.4, 1.4, ease(u))); tg = (2.2, GATE_Y, lerp(2.4, 1.7, u))
    return dict(cam=c0, tgt=tg, lens=lerp(20, 24, u), roll=lerp(-5, 0, u), car=car_park(), gate=gate_open(t, 18.4, 19.6, opening=False),
                actors=[A('girl', Pg, h=1.75, eyes='happy' if t > 19.8 else 'open', mouth='smirk' if t > 19.8 else 'smile', arm_l=(-150, 0.6), arm_r=(150, 0.6), motion='proud', t0=19.6)])


def s_remote(u, t, f):       # "By morning, the thief had his own remote,": outside the gate he clicks a REAL key fob, the gate glides open
    P = (3.4, GATE_Y - 2.0, 0); hd, D = head_of(P, 1.7); click = t > 21.95
    cam, tgt = face_cam(hd, D, lerp(0.30, 0.40, u), 22, az=lerp(150, 175, u), el=-10, fy=0.46)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(3, -2, u), car=None, gate=gate_open(t, 22.05, 22.75) if click else 0.0,
                actors=[A('thief', P, eyes='happy' if click else 'open', mouth='smirk', hold='phone', prop='keyfob', arm_r=(115, 0.6), arm_l=(-30, 0.5), motion='click', t0=21.95)])


def s_gps(u, t, f):          # "so she hid a GPS tracker in the car.": macro on the REAL tracker under the sill, green LED blinks, pull back to her
    trk = Vector(to_world(CAR, CROT, 1.15, 0.35, 0.18)); out = Vector((math.cos(CROT), math.sin(CROT), 0))
    Pg = to_world(CAR, CROT, 2.0, 1.5); hd, D = head_of(Pg, 1.75)
    k = ease(max(0, (t - 23.85) / 0.8))
    c0 = trk + out * lerp(0.75, 0.55, min(1, u * 2)) + Vector((0, -0.25, 0.1)); g0 = trk
    c1, g1 = face_cam(hd, D, 0.34, 22, az=-30, el=-8, fy=0.45)
    return dict(cam=lerpv(tuple(c0), c1, k), tgt=lerpv(tuple(g0), g1, k), lens=lerp(40, 22, k), roll=lerp(5, 0, k), car=car_park(),
                dof=tuple(trk) if k < 0.3 else None, led=1.0 if int(t * 4) % 2 == 0 else 0.1,
                props={'tracker': (tuple(trk - Vector((0, 0, 0.0))), math.degrees(CROT))},
                actors=[A('girl', Pg, h=1.75, eyes='happy', mouth='smirk', hold='phone', arm_r=(35, 0.6), arm_l=(-60, 0.55), motion='pace')])


def s_warehouse(u, t, f):    # "No secret warehouse,": an empty warehouse, doors shut, nobody: fast push
    c = (WARE[0], WARE[1]); cam = (c[0] + lerp(-4.5, -2.5, u), c[1] - lerp(11.5, 8.5, u), lerp(1.6, 2.3, u))
    return dict(cam=cam, tgt=(c[0] + 0.5, c[1] + 6.0, 2.6), lens=18, roll=lerp(-6, 0, u), car=None, actors=[])


def s_hotel(u, t, f):        # "fancy hotels,": the car under the hotel awning, the thief strolls to the door
    car = dict(P=(HOTEL[0] - 1.6, HOTEL[1] - 3.2), rot=math.radians(90)); P = (HOTEL[0] + 1.3, HOTEL[1] - 2.6, 0)
    cam = (HOTEL[0] + lerp(-3.4, -2.0, u), HOTEL[1] - lerp(8.2, 6.6, u), lerp(0.7, 1.1, u))
    return dict(cam=cam, tgt=(HOTEL[0] - 0.2, HOTEL[1] - 2.0, 1.9), lens=20, roll=lerp(4, -1, u), car=car,
                actors=[A('thief', P, eyes='happy', mouth='smirk', arm_r=(30, 0.55), arm_l=(-30, 0.55), motion='strut')])


def s_cafe(u, t, f):         # "restaurants,": the car by the cafe tables, the thief with a REAL croissant
    car = dict(P=(CAFE[0] + 5.5, CAFE[1] - 3.2), rot=math.radians(80)); P = (CAFE[0] + 1.2, CAFE[1] - 2.8, 0); hd, D = head_of(P, 1.7)
    cam, tgt = face_cam(hd, D, lerp(0.22, 0.30, u), 22, az=lerp(-35, -15, u), el=-4, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(-3, 2, u), car=car,
                actors=[A('thief', P, eyes='happy', mouth='smile', hold='phone', prop='croissant', arm_r=(60, 0.55), motion='bounce')])


def s_airport(u, t, f):      # "the airport.": the car parked on the apron by a plane
    car = dict(P=(AIR[0] - 3.5, AIR[1] - 4.0), rot=math.radians(60)); P = (AIR[0] - 1.0, AIR[1] - 5.5, 0)
    cam = (AIR[0] + lerp(-8.5, -6.5, u), AIR[1] - lerp(11.5, 9.5, u), lerp(0.8, 1.4, u))
    return dict(cam=cam, tgt=(AIR[0] - 1.0, AIR[1] - 2.0, 1.6), lens=22, roll=lerp(5, -2, u), car=car,
                actors=[A('thief', P, eyes='happy', mouth='smile', arm_r=(150, 0.6), arm_l=(-40, 0.55), motion='wave')])


def s_dentist(u, t, f):      # "One Tuesday, he spent 45 minutes outside a dentist.": the car under the tooth sign, he waits, bored
    car = dict(P=(DENT[0] - 0.6, DENT[1] - 4.3), rot=math.radians(-80)); P = (DENT[0] + 3.6, DENT[1] - 4.0, 0); hd, D = head_of(P, 1.7)
    if t < 29.6:
        cam = (DENT[0] + lerp(-6.0, -4.0, u * 2.2), DENT[1] - lerp(15.0, 12.5, u * 2.2), lerp(1.0, 1.6, u)); tgt = (DENT[0] + 2.0, DENT[1] - 2.5, 2.4)
    else:
        k = ease((t - 29.6) / 0.8); c1, g1 = face_cam(hd, D, lerp(0.34, 0.42, (t - 29.6) / 1.6), 22, az=lerp(-20, -6, (t - 29.6) / 1.6), el=-6, fy=0.46)
        c0 = (DENT[0] + lerp(-6.0, -4.0, min(1, u * 2.2)), DENT[1] - lerp(15.0, 12.5, min(1, u * 2.2)), lerp(1.0, 1.6, u))
        cam = lerpv(c0, c1, k); tgt = lerpv((DENT[0] + 2.0, DENT[1] - 2.5, 2.4), g1, k)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(2, -2, u), car=car,
                actors=[A('thief', P, eyes='half', mouth='line', arm_l=(-60, 0.5), arm_r=(25, 0.5), motion='wait')])


def s_guards(u, t, f):       # "So the billionaire hired two guards to watch the car day and night.": two guards by the car, she points
    G1 = to_world(CAR, CROT, 1.9, -0.6); G2 = to_world(CAR, CROT, 1.9, 0.6); Pg = to_world(CAR, CROT, 3.6, -1.6)
    c = ((G1[0] + Pg[0]) / 2, (G1[1] + Pg[1]) / 2)
    cam = orbit(c, lerp(4.6, 3.9, u), lerp(-40, -5, ease(u)), lerp(1.5, 1.2, u))
    return dict(cam=cam, tgt=(c[0], c[1], 1.15), lens=22, roll=lerp(-3, 2, u), car=car_park(),
                actors=[A('guard', G1, eyes='open', mouth='line', arm_l=(-15, 0.5), arm_r=(15, 0.5), motion='salute', t0=32.3),
                        A('guard', G2, h=1.78, eyes='open', mouth='line', arm_l=(-15, 0.5), arm_r=(15, 0.5), motion='salute', t0=32.45),
                        A('girl', Pg, h=1.75, eyes='open', mouth='smirk', arm_l=(-100, 0.6), arm_r=(20, 0.5), motion='point')])


def s_gone(u, t, f):         # "Next morning, the Bugatti was gone,": high swoop down onto the EMPTY spot
    a = lerp(-10, -60, ease(u))
    cam = orbit(CAR, lerp(5.5, 7.0, u), a, lerp(6.0, 2.6, ease(u)))
    return dict(cam=cam, tgt=(CAR[0], CAR[1] + lerp(1.5, 3.0, ease(u)), lerp(0.9, 1.6, ease(u))), lens=20, roll=lerp(7, 1, ease(u)), car=None, actors=[])


BENCH = (3.9, -5.9)
def s_coffee(u, t, f):       # "both guards were outside sipping free coffee and eating croissants.": REAL cups + croissants on the bench
    G1 = (BENCH[0] - 0.55, BENCH[1] - 0.25, 0.0); G2 = (BENCH[0] + 0.55, BENCH[1] - 0.15, 0.0); hd, D = head_of(G1, 1.7)
    c = Vector(((G1[0] + G2[0]) / 2, (G1[1] + G2[1]) / 2, hd[2]))
    cam, tgt = face_cam(tuple(c), D, lerp(0.17, 0.24, u), 22, az=lerp(-30, -8, u), el=-5, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(2, -2, u), car=None,
                actors=[A('guard', G1, eyes='happy', mouth='smile', hold='phone', prop='cup', arm_r=(110, 0.55), motion='sip'),
                        A('guard', G2, h=1.78, eyes='happy', mouth='smile', hold='phone', prop='croissant2', arm_r=(110, 0.55), motion='munch')])


def s_suit(u, t, f):         # "The thief had told them he was the driver. He wore a suit. He had the keys.": thief in a suit shows the REAL key
    P = to_world(CAR, CROT, 1.7, 0.2); hd, D = head_of(P, 1.7); keys = t > 41.0
    G1 = to_world(CAR, CROT, 3.6, -1.4)
    cam, tgt = face_cam(hd, D, lerp(0.30, 0.46, u), 22, az=lerp(-40, -12, u), el=-10, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(-3, 2, u), car=car_park(),
                actors=[A('thiefsuit', P, eyes='happy' if t > 40.2 else 'open', mouth='smirk', hold='phone' if keys else None, prop='keyfob' if keys else None,
                          arm_r=(120, 0.6) if keys else (20, 0.5), arm_l=(-25, 0.5), brows='one_up' if t > 40.2 else 'flat', motion='strut' if not keys else 'jingle', t0=41.0),
                        A('guard', G1, eyes='happy', mouth='smile', arm_r=(140, 0.6), arm_l=(-15, 0.5), motion='nod')])


def s_service(u, t, f):      # "Meanwhile, the car got new tires, new brakes, and fresh oil.": the car up on a REAL lift, tyres, oil can
    lift = lerp(0.0, 1.0, ease(min(1, (t - 41.95) / 1.2)))
    car = dict(P=(0.0, 0.0), rot=math.radians(90))
    P = (-2.6, -4.1, 0)
    cam = (lerp(-2.9, -2.4, u), lerp(-7.1, -6.4, u), lerp(1.3, 1.05, u))
    return dict(cam=cam, tgt=(lerp(-1.6, -1.9, u), lerp(-2.6, -3.3, u), lerp(1.35, 1.2, u)), lens=22, roll=lerp(-4, 2, u), car=car, lift=lift,
                props={'oilcan': ((-2.0, -4.5, 0.0), 20)},
                actors=[A('thief', P, eyes='happy', mouth='smile', arm_r=(140 if int(t * 4) % 2 else 100, 0.6), arm_l=(-40, 0.55), motion='bounce')])


def s_day365(u, t, f):       # "Then, on day 365, the Bugatti didn't disappear.": morning, the car is STILL there; she freezes mid-sip
    Pg = (2.4, -7.2, 0); hd, D = head_of(Pg, 1.75); surprised = t > 47.0
    cam, tgt = face_cam(Vector(hd).lerp(Vector((CAR[0], CAR[1], 1.0)), 0.08), D, lerp(0.30, 0.38, u), 22, az=lerp(38, 22, u), el=-6, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(3, -1, u), car=car_park(),
                actors=[A('girl', Pg, h=1.75, eyes='wide' if surprised else 'half', mouth='O' if surprised else 'line', hold='phone', prop='cup',
                          arm_r=(110, 0.55), arm_l=(-30, 0.55), motion='jolt' if surprised else 'sip', t0=47.0)])


def env_pos():
    return Vector(to_world(CAR, CROT, 0.15, -1.05, 0.95))


def s_envelope(u, t, f):     # "an envelope on the windshield, a thank you card, a box of chocolates, and a check": slide across the gifts
    e = env_pos(); fwd = Vector((math.sin(CROT), -math.cos(CROT), 0))            # toward the nose (car local -y)
    gifts = {'envelope': (tuple(e), math.degrees(CROT) + 10, -12)}
    if t > 49.9: gifts['cardflat'] = (tuple(Vector(to_world(CAR, CROT, -0.4, -1.35, 0.84))), math.degrees(CROT) + 8, -9)
    if t > 50.6: gifts['choc'] = (tuple(Vector(to_world(CAR, CROT, 0.45, -1.45, 0.82))), math.degrees(CROT) - 14, -9)
    if t > 51.5: gifts['cheque'] = (tuple(Vector(to_world(CAR, CROT, 0.0, -1.85, 0.78))), math.degrees(CROT) - 4, -9)
    Pg = to_world(CAR, CROT, 1.4, -2.9)
    path = [(48.0, (0.15, -1.95, 1.3), (0.15, -1.05, 0.93), 42), (49.9, (-0.6, -2.4, 1.6), (-0.4, -1.35, 0.85), 34),
            (50.6, (0.4, -2.6, 1.6), (0.45, -1.45, 0.85), 34), (51.5, (0.2, -3.0, 1.7), (0.0, -1.8, 0.8), 30), (53.45, (-0.6, -4.6, 2.2), (0.3, -1.7, 0.9), 24)]
    for j in range(len(path) - 1):
        if path[j][0] <= t < path[j + 1][0] or j == len(path) - 2:
            k = ease(min(1, max(0, (t - path[j][0]) / (path[j + 1][0] - path[j][0]))))
            cl = lerpv(path[j][1], path[j + 1][1], k); tl = lerpv(path[j][2], path[j + 1][2], k); lens = lerp(path[j][3], path[j + 1][3], k); break
    cam = to_world(CAR, CROT, cl[0], cl[1], cl[2] / 0.94); tgt = to_world(CAR, CROT, tl[0], tl[1], tl[2] / 0.94)
    return dict(cam=cam, tgt=tgt, lens=lens, roll=4 * math.sin(t * 0.9), car=car_park(), props=gifts,
                actors=[A('girl', Pg, h=1.75, eyes='wide', mouth='O' if t < 52.3 else 'smile', arm_l=(-100, 0.6), arm_r=(100, 0.6), motion='lean')] if t > 51.9 else [])


def s_card(u, t, f):         # "It said, thank you for an incredible first year.": she reads the REAL card, melts
    Pg = to_world(CAR, CROT, 1.4, -2.9); hd, D = head_of(Pg, 1.75)
    cam, tgt = face_cam(hd, D, lerp(0.40, 0.55, u), 24, az=lerp(-12, 10, u), el=-4, fy=0.46)
    return dict(cam=cam, tgt=tgt, lens=24, roll=lerp(-2, 2, u), car=car_park(),
                actors=[A('girl', Pg, h=1.75, eyes='happy', mouth='smile', brow=0.03, hold='phone', prop='card', arm_r=(115, 0.6), arm_l=(-40, 0.55), motion='sway')])


GIRL_LV = (0.45, 0.62, 0)
def s_laptop(u, t, f):       # "The name on the card led to a luxury chauffeur company with ... five-star reviews.": REAL laptop, rows of stars
    hd, D = head_of(GIRL_LV, 1.75); scr = Vector((-0.23, 0.0, 0.5))
    if t < 58.6:
        cam, tgt = face_cam(Vector(hd).lerp(scr, 0.4), D, lerp(0.32, 0.40, min(1, u * 1.3)), 22, az=lerp(-60, -40, u), el=-3, fy=0.45)
    else:
        k = ease((t - 58.6) / 1.1); c0, g0 = face_cam(Vector(hd).lerp(scr, 0.4), D, 0.40, 22, az=-42, el=-3, fy=0.45)
        c1 = (scr.x + 0.95, scr.y + 0.0, 0.75); cam = lerpv(c0, c1, k); tgt = lerpv(g0, tuple(scr), k)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(-2, 2, u), car=None, screen='stars',
                actors=[A('girl', GIRL_LV, h=1.75, eyes='look_l' if t < 57.5 else 'happy', mouth='line' if t < 57.5 else 'smile', arm_l=(-60, 0.6), arm_r=(60, 0.6), motion='type')])


def s_photo(u, t, f):        # "But when the billionaire clicked on their fleet, there was only one photo, her Bugatti.": push into the screen
    scr = Vector((-0.23, 0.0, 0.5)); photo = t > 61.35
    c0 = (scr.x + lerp(0.95, 0.55, ease(u)), scr.y + lerp(0.0, 0.02, u), lerp(0.75, 0.6, u))
    return dict(cam=c0, tgt=tuple(scr + Vector((0, 0, 0.02))), lens=lerp(22, 30, u), roll=lerp(2, -1, u), car=None, screen='photo' if photo else 'stars', actors=[])


def s_shock(u, t, f):        # "her Bugatti.": her shocked face, the camera snaps back with a roll
    hd, D = head_of(GIRL_LV, 1.75)
    cam, tgt = face_cam(hd, D, lerp(0.62, 0.42, ease(u)), 24, az=lerp(-40, -26, u), el=-4, fy=0.46)
    return dict(cam=cam, tgt=tgt, lens=24, roll=lerp(-6, 3, ease(u)), car=None, screen='photo',
                actors=[A('girl', GIRL_LV, h=1.75, eyes='wide', mouth='O', brow=0.05, arm_l=(-150, 0.6), arm_r=(150, 0.6), motion='jolt', t0=62.2)])


SHOTS = B3.SHOTS + [  # name, fn, set, t0, t1, transition-in
    ('report', s_report, 'day', 9.1, 10.4, 'travel'),
    ('washed', s_washed, 'day', 10.4, 12.85, 'travel'),
    ('fresh', s_fresh, 'day', 12.85, 13.95, 'travel'),
    ('vanish', s_vanish, 'morning', 13.95, 16.3, 'dissolve'),
    ('nightback', s_nightback, 'night', 16.3, 18.25, 'dissolve'),
    ('gate', s_gate, 'day', 18.25, 21.1, 'dissolve'),
    ('remote', s_remote, 'morning', 21.1, 22.75, 'dissolve'),
    ('gps', s_gps, 'day', 22.75, 24.75, 'dissolve'),
    ('warehouse', s_warehouse, 'places', 24.75, 25.8, 'dissolve'),
    ('hotel', s_hotel, 'places', 25.8, 26.8, 'cut'),
    ('cafe', s_cafe, 'places', 26.8, 27.5, 'cut'),
    ('airport', s_airport, 'places', 27.5, 28.3, 'cut'),
    ('dentist', s_dentist, 'places', 28.3, 31.2, 'cut'),
    ('guards', s_guards, 'day', 31.2, 34.1, 'dissolve'),
    ('gone', s_gone, 'morning', 34.1, 35.55, 'dissolve'),
    ('coffee', s_coffee, 'morning', 35.55, 38.6, 'travel'),
    ('suit', s_suit, 'morning', 38.6, 41.95, 'travel'),
    ('service', s_service, 'garage', 41.95, 44.75, 'dissolve'),
    ('day365', s_day365, 'morning', 44.75, 47.95, 'dissolve'),
    ('envelope', s_envelope, 'day', 47.95, 53.45, 'dissolve'),
    ('card', s_card, 'day', 53.45, 55.45, 'travel'),
    ('laptop', s_laptop, 'living', 55.45, 59.8, 'dissolve'),
    ('photo', s_photo, 'living', 59.8, 62.2, 'travel'),
    ('shock', s_shock, 'living', 62.2, 63.1, 'travel'),
]
# hotel -> cafe -> airport -> dentist are 'whip' cuts: the edit adds a whip smear (Ricks' fast montage), the camera never stops
B3.SHOTS[:] = SHOTS


# ------------------------------------------------------------------ extra motions (added to bugatti_anim3.move)
_move3 = B3.move
def to_raw(p):
    """Arms in this file are written as 'raise' angles (0 = hanging, 90 = out sideways, 180 = straight up);
    the sprite kit wants screen angles (right arm 0 = out right, left arm 180 = out left). Convert once per frame."""
    if p.pop('_raw', False): return
    if 'arm_r' in p: r, l_ = p['arm_r']; p['arm_r'] = (int(abs(r) - 90), l_)
    if 'arm_l' in p: r, l_ = p['arm_l']; p['arm_l'] = (int(-90 - abs(r)), l_)


def move(a, t):
    m = a['pose'].get('motion'); p = a['pose']; x, y, z = a['P']; t0 = a['pose'].get('t0', 0.0); k2 = int(t * 15) % 4
    extra = dict(rot=0.0, z=0.0, x=0.0)
    if m == 'write':
        p['arm_l'] = ((-30, 0.55), (-40, 0.6), (-25, 0.55), (-38, 0.6))[k2]; extra['z'] = 0.015 * math.sin(t * 6); extra['rot'] = 2 * math.sin(t * 3)
    elif m == 'tap':
        extra['z'] = 0.03 * abs(math.sin(t * 9)); extra['rot'] = 4 * math.sin(t * 4.5); p['arm_r'] = ((30, 0.55), (25, 0.5))[k2 % 2]
    elif m == 'scrub':
        p['arm_r'] = ((95, 0.6), (115, 0.6), (95, 0.55), (75, 0.6))[k2]; extra['rot'] = 6 * math.sin(t * 7.5); extra['z'] = 0.03 * abs(math.sin(t * 7.5))
    elif m == 'sip':
        extra['z'] = 0.02 * math.sin(t * 4); extra['rot'] = 3 * math.sin(t * 2.4)
        if int(t * 1.6) % 4 == 0: p['arm_r'] = (140, 0.5)                       # a sip now and then
    elif m == 'jolt':
        d = max(0.0, t - t0); extra['z'] = 0.18 * math.exp(-d * 6) * abs(math.sin(d * 18)); extra['rot'] = 8 * math.exp(-d * 4) * math.sin(d * 20)
    elif m == 'wave':
        p['arm_r'] = ((150, 0.6), (120, 0.6), (150, 0.6), (120, 0.6))[k2]; extra['z'] = 0.05 * abs(math.sin(t * 8)); extra['rot'] = 5 * math.sin(t * 4)
        if t0 and t - t0 < 0.4: extra['x'] = (1 - (t - t0) / 0.4) * 0.6
    elif m == 'proud':
        extra['z'] = 0.03 * abs(math.sin(t * 5)); extra['rot'] = 4 * math.sin(t * 2.5)
        if t > t0: p['arm_l'] = (-150, 0.6); p['arm_r'] = (150, 0.6)
        else: p['arm_l'] = (-30, 0.55); p['arm_r'] = (30, 0.55)
    elif m == 'click':
        d = t - t0
        if d < 0: extra['rot'] = 3 * math.sin(t * 5); extra['z'] = 0.02 * math.sin(t * 8)
        else: extra['z'] = 0.12 * abs(math.sin(d * 9)) * math.exp(-d * 1.5); extra['rot'] = 6 * math.sin(d * 9)
    elif m == 'strut':
        extra['x'] = -0.5 * math.sin(t * 1.3); extra['z'] = 0.05 * abs(math.sin(t * 10)); extra['rot'] = 7 * math.sin(t * 10)
    elif m == 'wait':                                                         # bored: slow sway, sighs
        extra['rot'] = 6 * math.sin(t * 1.4); extra['z'] = 0.02 * math.sin(t * 1.4)
        p['eyes'] = 'half' if int(t * 1.5) % 3 else 'closed'; p['arm_r'] = (25, 0.5) if int(t * 1.2) % 2 else (60, 0.55)
    elif m == 'salute':
        if t > t0: p['arm_r'] = (165, 0.55); extra['z'] = 0.06 * math.exp(-(t - t0) * 5)
        extra['rot'] = 2 * math.sin(t * 3)
    elif m == 'point':
        p['arm_l'] = ((-100, 0.6), (-95, 0.62))[k2 % 2]; extra['rot'] = 5 * math.sin(t * 3.5); extra['z'] = 0.02 * abs(math.sin(t * 7))
    elif m == 'munch':
        extra['z'] = 0.03 * abs(math.sin(t * 9)); extra['rot'] = 4 * math.sin(t * 4.5); p['arm_r'] = ((110, 0.55), (90, 0.55))[(int(t * 2.5)) % 2]
    elif m == 'jingle':
        d = t - t0; p['arm_r'] = ((120, 0.6), (132, 0.6))[int(d * 8) % 2]; extra['z'] = 0.08 * abs(math.sin(d * 9)) * math.exp(-d); extra['rot'] = 5 * math.sin(d * 9)
    elif m == 'nod':
        extra['z'] = 0.03 * abs(math.sin(t * 6)); extra['rot'] = 4 * math.sin(t * 6)
    elif m == 'lean':
        extra['rot'] = -9 + 3 * math.sin(t * 4); extra['z'] = 0.02 * math.sin(t * 6)
    elif m == 'sway':
        extra['rot'] = 6 * math.sin(t * 2.2); extra['z'] = 0.02 * abs(math.sin(t * 4.4))
    elif m == 'type':
        extra['z'] = 0.015 * math.sin(t * 7); extra['rot'] = 3 * math.sin(t * 2.0); p['arm_r'] = ((60, 0.6), (50, 0.6))[k2 % 2]; p['arm_l'] = ((-60, 0.6), (-50, 0.6))[(k2 + 1) % 2]
    else:
        to_raw(p); return _move3(a, t)
    to_raw(p)
    p.pop('motion', None); p.pop('t0', None)
    a['P'] = (x + extra['x'], y, z + extra['z']); a['rot'] = a.get('rot', 0.0) + extra['rot']
B3.move = move


# ------------------------------------------------------------------ apply: props, held props, gate, lift, screens
HELD = dict(clipboard=(0.40, 70), sponge=(0.26, 0), cup=(0.28, 0), croissant=(0.30, 80), croissant2=(0.30, 80), keyfob=(0.20, 0), card=(0.42, 0), oilcan=(0.4, 0))


_HAND = {}
def hand_uv(a):
    """The hand under the drawn phone of the hold='phone' sprite, mapped onto the sprite actually shown (crop boxes on the shared canvas)."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    pP = BS.sprite_png(a['kind'], **a['_ph']); pN = BS.sprite_png(a['kind'], **a['pose'])
    if (pP, pN) in _HAND: return _HAND[(pP, pN)]
    px = np.asarray(Image.open(pP).convert('RGBA')).astype(int)
    blue = (px[..., 2] > 140) & (px[..., 2] - px[..., 0] > 70) & (px[..., 3] > 200)
    lab, nl = ndimage.label(blue); best = None
    for sl, k in zip(ndimage.find_objects(lab), range(1, nl + 1)):
        hh_, ww_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if hh_ < 15 or ww_ < 6: continue
        if (lab[sl] == k).mean() > 0.8 and 1.3 < hh_ / ww_ < 3.5 and (best is None or hh_ > best[0]): best = (hh_, sl)
    if best is None: _HAND[(pP, pN)] = None; return None
    sl = best[1]; cx = (sl[1].start + sl[1].stop) / 2; cy = (sl[0].start + sl[0].stop) / 2; hp = best[0] / 0.8
    hx, hy = cx, cy + 0.35 * hp                                                # the fist sits at the phone's bottom end
    bP = [int(v) for v in open(pP + '.box').read().split()]; bN = [int(v) for v in open(pN + '.box').read().split()]
    x = hx + bP[0] - bN[0]; y = hy + bP[1] - bN[1]; W_, H_ = bN[2] - bN[0], bN[3] - bN[1]
    _HAND[(pP, pN)] = (x / W_, 1 - y / H_); return _HAND[(pP, pN)]


def place_held(actors):
    """Hand position = the drawn phone of the hold='phone' sprite (bottom end); a REAL prop goes there (or the real phone)."""
    used = set()
    for i, a in enumerate(actors):
        if '_ph' not in a: continue
        key = a.get('_prop') or 'phone'
        if key == 'phone': continue
        G.setdefault('props', {}); r = G['props'].get(key) if key != 'croissant2' else G['props'].get('croissant2') or G['props'].get('croissant')
        if r is None: continue
        hand = hand_uv(a); lh = G.setdefault('_lasthand', {})
        if hand is None:                                                                # retry on the same pose without lean / squash (the marker detector fails on some leans)
            def strip(d):
                if not isinstance(d, dict): return d
                return {k: strip(v) for k, v in d.items() if k not in ('lean', 'lean_side', 'squash', 'hip_dy')}
            try: hand = hand_uv(dict(a, pose=strip(a['pose']), _ph=strip(a['_ph'])))
            except Exception: hand = None
        if hand is None: hand = lh.get((a['kind'], key))                              # detector missed the marker on this pose: keep the last hand spot (prop never vanishes)
        if hand is None: continue
        lh[(a['kind'], key)] = hand
        card = G['cards'][i]; bpy.context.view_layer.update(); u, vh = hand
        loc = card.matrix_world @ Vector((0.5 - u, 0.0, vh))
        fwd = (card.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        size, tilt = HELD.get(key, (0.3, 0))
        ext = r.get('ext', (size, size, size)); hgt = max(ext); ex = Vector(ext)
        r.location = loc + fwd * 0.05 + Vector((0, 0, -0.3 * ex.z if key not in ('card', 'clipboard') else -0.12))
        r.rotation_euler = (math.radians(tilt), 0, card.rotation_euler.z + math.pi)
        show(key if key in G['props'] else 'croissant', True); used.add(key)
    return used


def apply(sc, s):
    for a in s['actors']:
        pr = a['pose'].pop('prop', None)
        if pr: a['_prop'] = pr
    held_phone = [a for a in s['actors'] if a['pose'].get('hold') == 'phone' and not a.get('_prop')]
    # B3.apply: swaps hold='phone' for the plain sprite, places the camera + roll, the nozzle and the REAL phone
    B3.apply(sc, s)
    if G.get('car') is not None and s.get('car') and 'z' in s['car']: G['car'].location.z = s['car']['z']
    for key in G.get('props', {}): show(key, False)
    o = G.get('phone')
    if o is not None and any(a.get('_prop') for a in s['actors']) and not held_phone:
        for x in [o] + list(o.children_recursive): x.hide_render = True
    for key, val in (s.get('props') or {}).items():
        r = G['props'].get(key)
        if r is None: continue
        r.location = val[0]; r.rotation_euler = (math.radians(val[2]) if len(val) > 2 and key != 'fresh' else 0, math.radians(val[2]) if key == 'fresh' else 0, math.radians(val[1]))
        if key in ('envelope', 'cardflat', 'choc', 'cheque'):              # gifts rest ON the car body, never float over a gap
            x0, y0, z0 = val[0]; r.location = (x0, y0, -50); bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get(); hz = []
            for dx, dy in ((0, 0), (0.08, 0.05), (-0.08, -0.05), (0.08, -0.05), (-0.08, 0.05)):
                hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x0 + dx, y0 + dy, z0 + 1.0)), Vector((0, 0, -1)))
                if hit: hz.append(loc.z)
            r.location = (x0, y0, (max(hz) + 0.006) if hz else z0)
        show(key, True)
    place_held(s['actors'])
    if G.get('ledm') is not None and 'led' in s: G['ledm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8 * s['led']
    g = G.get('gate_obj')
    if g is not None:
        g.location.x = G['gate_x0'] + 4.9 * s.get('gate', 1.0 if s.get('_t', 99) < 18.4 else 0.0)
    if G.get('lift') is not None and 'lift' in s:                       # scissor lift: platform top = car floor
        plat = 0.45 + 1.3 * s['lift']; G['lift'].scale.z = plat / G['lift']['ext'][2]
        if G.get('car') is not None: G['car'].location.z = plat
    for nm in ('scr_stars', 'scr_photo'):
        if G.get(nm) is not None: G[nm].hide_render = s.get('screen') != nm[4:]


B3.place_phone_orig = B3.place_phone


def _place_phone(actors):
    B3.place_phone_orig([a for a in actors if not a.get('_prop')] if False else actors)
    if any('_ph' in a and a.get('_prop') for a in actors) and not any('_ph' in a and not a.get('_prop') for a in actors):
        o = G.get('phone')
        if o is not None:
            for x in [o] + list(o.children_recursive): x.hide_render = True
B3.place_phone = _place_phone


def main():
    import time
    a = sys.argv[1:]; rng = None; step = 1
    if '--range' in a: i = a.index('--range'); rng = (float(a[i + 1]), float(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--step' in a: i = a.index('--step'); step = int(a[i + 1]); a = a[:i] + a[i + 2:]
    which = a[0]
    frames = []
    for j, (nm, fn, st, t0, t1, tr) in enumerate(SHOTS):
        if st != which: continue
        frames += list(range(f_(t0), f_(t1)))
    frames = frames[::step]
    if rng: frames = [f for f in frames if f_(rng[0]) <= f < f_(rng[1])]
    frames = [f for f in frames if not os.path.exists(os.path.join(B3.FR, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build(which); t0 = time.time()
    for n, f in enumerate(frames):
        s, nm = B3.state_at(f); s['_t'] = f / 30.0; apply(sc, s)
        sc.render.filepath = os.path.join(B3.FR, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        if n % 10 == 0: print(f'frame {f} shot {nm} {n + 1}/{len(frames)} {(time.time() - t0) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

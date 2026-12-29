"""Hypercar in the look the user asked for (their photo: matte grey body, bright cyan accents, horseshoe grille, sharp LED
headlights, big dark multi-spoke wheels with cyan rims, rear wing). NO badge, logo or letters anywhere (USER_RULES).
Body = one lofted shell (cross-sections along the length), smoothed with subdivision; wheel arches cut with booleans;
paint zones (glass, carbon stripe, black intakes) set per face.  Front points to -y, ground z=0, length ~4.6 m.
"""
import bpy, bmesh, math, os
from mathutils import Vector


def pmat(name, col, rough=0.35, metal=0.0, emit=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = rough; P.inputs['Metallic'].default_value = metal
    if coat: P.inputs['Coat Weight'].default_value = coat; P.inputs['Coat Roughness'].default_value = 0.08
    if emit: P.inputs['Emission Color'].default_value = (*col, 1); P.inputs['Emission Strength'].default_value = emit
    return m


def mesh_mat(name):
    """Black honeycomb-ish mesh for the grille and intakes."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']; P.inputs['Roughness'].default_value = 0.4; P.inputs['Metallic'].default_value = 0.6
    tc = nt.nodes.new('ShaderNodeTexCoord'); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 140
    nt.links.new(tc.outputs['Object'], v.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0.0, (0.12, 0.12, 0.13, 1); e[1].position, e[1].color = 0.08, (0.008, 0.008, 0.01, 1)
    nt.links.new(v.outputs['Distance'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], P.inputs['Base Color'])
    return m


def car_mats(lights=False):
    return dict(
        grey=pmat('cg_grey', (0.2, 0.215, 0.235), rough=0.2, metal=0.6, coat=1.0),
        dark=pmat('cg_dark', (0.11, 0.115, 0.125), rough=0.45, metal=0.5),
        carbon=pmat('cg_carbon', (0.025, 0.027, 0.03), rough=0.3, metal=0.3, coat=0.6),
        cyan=pmat('cg_cyan', (0.0, 0.45, 0.85), rough=0.25, metal=0.1, coat=0.5),
        glass=pmat('cg_glass', (0.01, 0.012, 0.016), rough=0.03, metal=0.7),
        mesh=mesh_mat('cg_mesh'), chrome=pmat('cg_chrome', (0.85, 0.86, 0.88), rough=0.08, metal=1.0),
        led=pmat('cg_led_on' if lights else 'cg_led', (1.0, 0.98, 0.94), rough=0.2, emit=12.0 if lights else 1.6),
        tail=pmat('cg_tail', (1.0, 0.04, 0.03), rough=0.3, emit=6.0 if lights else 1.2),
        tyre=pmat('cg_tyre', (0.025, 0.025, 0.028), rough=0.85), rim=pmat('cg_rim', (0.05, 0.05, 0.055), rough=0.22, metal=0.9),
        spoke=pmat('cg_spoke', (0.55, 0.56, 0.58), rough=0.15, metal=1.0), disc=pmat('cg_disc', (0.35, 0.35, 0.36), rough=0.5, metal=1.0),
        well=pmat('cg_well', (0.01, 0.01, 0.01), rough=0.9))


# ----- body profile (half width w, ground clearance zb, shoulder sh, roof top) along y -----
ST = [(-2.37, 0.55, 0.27, 0.45), (-2.32, 0.80, 0.20, 0.52), (-2.24, 0.90, 0.17, 0.6), (-2.05, 0.97, 0.16, 0.7), (-1.75, 1.00, 0.16, 0.84), (-1.42, 1.01, 0.16, 0.9),
      (-1.10, 0.99, 0.16, 0.86), (-0.75, 0.95, 0.16, 0.80), (-0.35, 0.95, 0.16, 0.81), (0.05, 0.97, 0.16, 0.83), (0.45, 1.0, 0.16, 0.86),
      (0.85, 1.02, 0.16, 0.9), (1.2, 1.03, 0.16, 0.94), (1.5, 1.02, 0.17, 0.95), (1.85, 0.99, 0.19, 0.92), (2.12, 0.94, 0.23, 0.87), (2.3, 0.86, 0.3, 0.83), (2.36, 0.62, 0.42, 0.74)]
CAB = (-1.05, 1.55)          # windshield base .. rear of the canopy


def roof(y, sh):
    """Canopy top height: rises from the windshield base, flat over the seats, falls to the engine cover."""
    a, b = CAB
    if y <= a or y >= b: return None
    t = (y - a) / (b - a)
    if t < 0.42: k = math.sin(t / 0.42 * math.pi / 2)            # fast windshield rake
    else: k = math.cos((t - 0.42) / 0.58 * math.pi / 2) ** 0.7
    return sh + 0.06 + (1.16 - sh - 0.06) * k


def section(y, w, zb, sh):
    top = roof(y, sh)
    if top is None: tw, ts, tc = 0.62 * w, sh - 0.03, sh - 0.075      # hood / engine deck: sculpted valley between raised fenders
    else: tw, ts, tc = 0.56, top - 0.07, top
    half = [(0, zb), (0.72 * w, zb), (0.94 * w, zb + 0.05), (w, zb + 0.2), (w, sh - 0.12), (0.97 * w, sh - 0.02), (0.9 * w, sh + 0.015),
            (tw, ts), (0.5 * tw, tc - 0.012), (0, tc)]
    full = half + [(-x, z) for (x, z) in reversed(half[1:-1])]
    return [(x, y, z) for (x, z) in full]


def loft(name, secs):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rows = [[bm.verts.new(p) for p in s] for s in secs]; n = len(secs[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    caps = [bm.faces.new(list(reversed(rows[0]))), bm.faces.new(rows[-1])]
    bmesh.ops.poke(bm, faces=caps)                       # fan caps: subdivision keeps the ends smooth (an ngon cap goes lumpy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def body(M):
    secs = [section(y, w, zb, sh) for (y, w, zb, sh) in ST]
    o = loft('car_body', secs)
    for k in ('grey', 'glass', 'carbon', 'mesh', 'dark'): o.data.materials.append(M[k])
    idx = {k: i for i, k in enumerate(('grey', 'glass', 'carbon', 'mesh', 'dark'))}
    shz = lambda y: min(ST, key=lambda s: abs(s[0] - y))[3]
    for f in o.data.polygons:
        c = f.center; sh = shz(c.y); r = roof(c.y, sh)
        if r is not None and c.z > sh + 0.07 and c.y > CAB[0] + 0.04: f.material_index = idx['glass']
        elif c.y < -2.0 and c.z < sh - 0.08 and c.z > 0.22 and abs(c.x) > 0.3: f.material_index = idx['mesh']      # big front intakes
        elif abs(c.x) < 0.09 and c.z > sh and (c.y < CAB[0] or c.y > CAB[1]): f.material_index = idx['carbon']   # centre spine
        elif c.z < 0.3: f.material_index = idx['dark']                                            # lower sill
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    cut = []
    for s in (-1, 1):
        for wy in (-1.42, 1.42):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.47, depth=0.7, location=(s * 1.0, wy, 0.4), rotation=(0, math.pi / 2, 0)); cut.append(bpy.context.object)
    for c in cut: c.select_set(True)
    bpy.context.view_layer.objects.active = cut[0]; bpy.ops.object.join(); cutter = bpy.context.object; cutter.name = 'arch_cut'
    cutter.data.materials.append(M['well']); cutter.hide_render = True; cutter.hide_viewport = True
    b = o.modifiers.new('arches', 'BOOLEAN'); b.object = cutter; b.solver = 'EXACT'; b.operation = 'DIFFERENCE'; b.material_mode = 'TRANSFER'
    for f in o.data.polygons: f.use_smooth = True
    return o, cutter


def curve(name, pts, bevel, m, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_cyclic_u = cyclic; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); return o


def rbox(c, size, m, bevel=0.03, name='part'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o


def wheel(x, y, s, M):
    out = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=0.4, depth=0.3, location=(x, y, 0.4), rotation=(0, math.pi / 2, 0)); t = bpy.context.object
    bv = t.modifiers.new('bev', 'BEVEL'); bv.width = 0.06; bv.segments = 4; t.data.materials.append(M['tyre']); bpy.ops.object.shade_smooth(); out.append(t)
    fx = x + s * 0.152
    bpy.ops.mesh.primitive_torus_add(major_radius=0.305, minor_radius=0.022, location=(fx, y, 0.4), rotation=(0, math.pi / 2, 0)); o = bpy.context.object
    o.data.materials.append(M['cyan']); bpy.ops.object.shade_smooth(); out.append(o)                             # cyan rim lip
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.29, depth=0.02, location=(fx - s * 0.06, y, 0.4), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(M['well']); out.append(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.2, depth=0.02, location=(fx - s * 0.05, y, 0.4), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(M['disc']); out.append(o)
    o = rbox((fx - s * 0.035, y + 0.14, 0.5), (0.05, 0.13, 0.17), M['carbon'], 0.02); out.append(o)              # caliper
    for k in range(10):                                                                                          # 10 split spokes, silver face
        a = k * math.pi / 5 + (0.09 if k % 2 else -0.09)
        o = rbox((fx, y + math.cos(a) * 0.15, 0.4 + math.sin(a) * 0.15), (0.03, 0.028, 0.27), M['spoke'], 0.008); o.rotation_euler = (a + math.pi / 2, 0, 0); out.append(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.055, depth=0.04, location=(fx, y, 0.4), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(M['rim']); out.append(o)
    return out


def hypercar(loc=(0, 0), rot=0.0, lights=False, extras=None):
    M = car_mats(lights); parts = []
    b, cutter = body(M); parts += [b, cutter]
    # arch liners (black) so the cut arches read as deep wells
    for s in (-1, 1):
        for wy in (-1.42, 1.42):
            parts += wheel(s * 0.9, wy, s, M)
    # horseshoe grille: chrome U + black mesh inside
    hs = [(0.22 * math.sin(a), -2.33, 0.48 + 0.2 * math.cos(a) * (1 if math.cos(a) > 0 else 0.6)) for a in [math.pi * (i / 24 - 0.5) * 1.75 + math.pi * 0.875 - math.pi * 0.875 for i in range(25)]]
    hs = [(0.16 * math.cos(t), -2.335, 0.47 + 0.21 * math.sin(t)) for t in [math.radians(-55 + i * 290 / 24) for i in range(25)]]
    parts.append(curve('horseshoe', hs, 0.022, M['chrome']))
    o = rbox((0, -2.31, 0.48), (0.36, 0.04, 0.34), M['mesh'], 0.12); parts.append(o)
    # cyan front splitter (wide blade), side sills, rear diffuser
    parts.append(rbox((0, -2.2, 0.15), (1.95, 0.42, 0.05), M['carbon'], 0.02, 'splitter'))   # v4: cyan plate read as a toy glow
    for s in (-1, 1):
        parts.append(rbox((s * 1.0, 0.0, 0.24), (0.07, 2.05, 0.1), M['cyan'], 0.03, 'sill'))
        # LED headlight: thin bright slash at the front corner + 4 small light bars
        parts.append(curve('headlight', [(s * 0.42, -2.2, 0.6), (s * 0.7, -2.08, 0.66), (s * 0.92, -1.85, 0.7)], 0.02, M['led']))
        for k in range(3): parts.append(rbox((s * (0.95 - k * 0.0), -1.55 + k * 0.12, 0.72), (0.05, 0.07, 0.03), M['cyan'], 0.01))
        # side intake behind the door (black mesh) with a cyan edge
        o = rbox((s * 1.0, 0.95, 0.5), (0.06, 0.65, 0.26), M['mesh'], 0.08); parts.append(o)
        parts.append(curve('intakeedge', [(s * 1.04, 0.6, 0.66), (s * 1.04, 1.3, 0.62), (s * 1.04, 1.3, 0.36)], 0.015, M['cyan']))
        # mirror on a thin stalk
        o = rbox((s * 1.02, -0.85, 0.98), (0.2, 0.12, 0.09), M['carbon'], 0.04); parts.append(o)
        o = rbox((s * 0.95, -0.85, 0.92), (0.06, 0.03, 0.08), M['carbon'], 0.01); parts.append(o)
        # rear wing end plates + struts
        parts.append(rbox((s * 0.82, 2.12, 1.05), (0.03, 0.4, 0.22), M['carbon'], 0.01))
        parts.append(rbox((s * 0.4, 2.05, 0.98), (0.03, 0.16, 0.2), M['carbon'], 0.01))
    parts.append(rbox((0, 2.14, 1.12), (1.68, 0.38, 0.035), M['grey'], 0.015, 'wing'))
    parts.append(rbox((0, 2.31, 0.62), (1.5, 0.04, 0.05), M['tail'], 0.015, 'taillight'))
    parts.append(rbox((0, 2.25, 0.26), (1.5, 0.3, 0.06), M['cyan'], 0.02, 'diffuser'))
    parts.append(rbox((0, 0.35, 1.18), (0.1, 1.0, 0.03), M['carbon'], 0.01, 'roofscoop'))
    for e in (extras or []): parts.append(e)
    root = bpy.data.objects.new('car', None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent = root
    root.location = (loc[0], loc[1], 0); root.rotation_euler.z = rot
    return root, M


if __name__ == '__main__':          # studio test: python bugatti_car.py OUT.png
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from scenes5 import camera, physky
    out = sys.argv[-1]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; fl.data.materials.append(pmat('floor', (0.6, 0.6, 0.62), rough=0.5))
    physky(sc, 35, -60, strength=0.12, sun_energy=3.5)
    view = sys.argv[-2] if len(sys.argv) > 2 else 'side'
    hypercar((0, 0), math.radians(-35) if view == 'side' else math.radians(35))
    camera(sc, (3.6, -6.2, 1.5) if view == 'side' else (4.2, -5.0, 1.25), (0, 0, 0.6), 35)
    sc.render.resolution_x, sc.render.resolution_y = 800, 600; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -0.4; sc.render.filepath = out; bpy.ops.render.render(write_still=True)


# ---------------- v5: real CC-BY car model (Sketchfab "Bugatti chiron", uid b28585c3e5bc4fc78db39d80fcd6b604) ----------------
# Credit (CC Attribution): Sketchfab model "Bugatti chiron" - put the author credit in the video description.
# Logos removed (USER_RULES: no badge/letters): Badge_Material + emblem meshes hidden. Paint set to the user's photo look:
# grey body, dark lower body, cyan accents.
REAL_GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', 'b28585c3e5bc4fc78db39d80fcd6b604', 'model.glb')


def real_car(loc=(0, 0), rot=0.0, lights=False, extras=None, scale=0.9):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=REAL_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('car', None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = root
        if o.type == 'MESH' and any(s.material and s.material.name.split('.')[0] in ('Badge_Material', 'emblem') for s in o.material_slots):
            o.hide_render = True; o['logo'] = 1
    def setc(name, col, rough=None, metal=None, coat=None, emit=None):
        m = bpy.data.materials.get(name)
        if not m or not m.use_nodes: return
        P = m.node_tree.nodes.get('Principled BSDF')
        if not P: return
        for l in list(P.inputs['Base Color'].links): m.node_tree.links.remove(l)
        P.inputs['Base Color'].default_value = (*col, 1)
        if rough is not None: P.inputs['Roughness'].default_value = rough
        if metal is not None: P.inputs['Metallic'].default_value = metal
        if coat is not None: P.inputs['Coat Weight'].default_value = coat
        if emit is not None: P.inputs['Emission Color'].default_value = (*col, 1); P.inputs['Emission Strength'].default_value = emit
    setc('body', (0.2, 0.215, 0.235), 0.22, 0.6, 1.0)
    setc('body2', (0.03, 0.035, 0.045), 0.25, 0.5, 1.0)
    setc('EXT_Caliper', (0.0, 0.55, 1.0), 0.3)
    setc('bump_plastic5_cp', (0.0, 0.55, 1.0), 0.3)
    if lights: setc('light_niz_rear', (1.0, 0.05, 0.03), emit=6.0)
    root.scale = (scale,) * 3; root.location = (loc[0], loc[1], 0); root.rotation_euler.z = rot
    for e in extras or []:
        e.parent = root; e.matrix_parent_inverse = root.matrix_world.inverted()
    if lights:                                                                       # headlight glow
        for s in (-1, 1):
            bpy.ops.object.light_add(type='SPOT', location=(s * 0.7, -2.4, 0.7)); l = bpy.context.object
            l.data.energy = 300; l.data.spot_size = math.radians(60); l.rotation_euler = (math.radians(95), 0, 0); l.parent = root
    return root, new


# ---------------- v6: the user's pick (2026-12-24): Sketchfab "Buggati Bolide [FREE]. Hypersport Car" by sudhakar2378, CC Attribution,
# uid 125f15f9025140078ac01b67351959ac. Credit the author in the video description. Small side-wing text painted out (base_clean.png).
BOLIDE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', '125f15f9025140078ac01b67351959ac')
BOLIDE_GLB = os.path.join(BOLIDE_DIR, 'model.glb')


def bolide_car(loc=(0, 0), rot=0.0, lights=False, extras=None, scale=0.94):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=BOLIDE_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    clean = os.path.join(BOLIDE_DIR, 'base_clean.png')
    if os.path.exists(clean):
        mats = {sl.material for o in new if o.type == 'MESH' for sl in o.material_slots if sl.material}   # ONLY the car's own materials
        for m in mats:
            if not m.use_nodes: continue
            P = m.node_tree.nodes.get('Principled BSDF')
            if not P or not P.inputs['Base Color'].links: continue
            n = P.inputs['Base Color'].links[0].from_node
            if n.type == 'TEX_IMAGE': n.image = bpy.data.images.load(clean, check_existing=True)
            P.inputs['Coat Weight'].default_value = 1.0; P.inputs['Coat Roughness'].default_value = 0.05   # glossy paint like the ref car
    inner = bpy.data.objects.new('car_model', None); bpy.context.collection.objects.link(inner); inner.rotation_euler.z = math.radians(-90)   # model nose +x -> local -y
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = inner
    root = bpy.data.objects.new('car', None); bpy.context.collection.objects.link(root); inner.parent = root
    root.scale = (scale,) * 3; root.location = (loc[0], loc[1], 0); root.rotation_euler.z = rot
    for e in extras or []:
        e.parent = root; e.matrix_parent_inverse = root.matrix_world.inverted()
    if lights:
        for sx in (-1, 1):
            bpy.ops.object.light_add(type='SPOT', location=(sx * 0.75, -2.45, 0.62)); l = bpy.context.object
            l.data.energy = 110; l.data.spot_size = math.radians(60); l.rotation_euler = (math.radians(-95), 0, 0); l.parent = root
            bpy.ops.object.light_add(type='POINT', location=(sx * 0.75, -2.5, 0.62)); l = bpy.context.object; l.data.energy = 6; l.data.shadow_soft_size = 0.05; l.parent = root
    return root, new


def BS_glow():
    m = bpy.data.materials.get('headglow')
    if m: return m
    m = bpy.data.materials.new('headglow'); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (0.85, 0.92, 1, 1); P.inputs['Emission Color'].default_value = (0.85, 0.92, 1, 1); P.inputs['Emission Strength'].default_value = 5.0
    return m

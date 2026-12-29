#!/usr/bin/env python3
"""One picture: "One more, please". Night soup stand in an old town: a tiny kid has eaten a tower of bowls taller than everyone.
python night_soup.py OUT.png [--scale 40] [--samples 24]"""
import sys, os, math, random
ARG = sys.argv[1:]; sys.argv = ['x', '--scale', '40']
import garden_test as T, bpy, numpy as np
from mathutils import Vector as V
from garden_test import mesh, dup, paint, P, cottage, box, flat, reach, mixP, B4, BS, BR, BM, B5, RR, RS, RD, G
B5.SPEC.update(cook='ns_cook', kid='ns_kid', tall='ns_tall'); H = dict(cook=1.75, kid=1.36, tall=1.75); D = {k: v / 2.69 for k, v in H.items()}; T.DM.update(D)
def opt(n, d): return ARG[ARG.index(n) + 1] if n in ARG else d
R = random.Random(11)


def light(kind, loc, e, col, size=0.1, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot); o = bpy.context.object; o.data.energy = e; o.data.color = col
    if kind == 'AREA': o.data.size = size
    else: o.data.shadow_soft_size = size
    return o


def bowl():
    prof = [(0.0, 0.012), (0.045, 0.012), (0.05, 0.0), (0.06, 0.0), (0.062, 0.018), (0.11, 0.045), (0.148, 0.085), (0.165, 0.128), (0.158, 0.130), (0.140, 0.088), (0.10, 0.05), (0.0, 0.034)]; K = 40; v, f, m = [], [], []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * k / K), r * math.sin(2 * math.pi * k / K), z) for k in range(K)]
    for i in range(len(prof) - 1):
        for k in range(K): f.append((i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k)); m.append(1 if i == 6 else (2 if i == 4 and (k // 4) % 2 else 0))
    o = mesh('bowl', v, f, flat('china', (0.82, 0.79, 0.72), 0.22), True); o.data.materials.append(flat('chinab', (0.05, 0.13, 0.42), 0.22)); o.data.materials.append(flat('chinar', (0.60, 0.07, 0.06), 0.25))
    for p, i in zip(o.data.polygons, m): p.material_index = i
    o.location = (0, 0, -5); return o


def steam_png():
    import cv2; p = os.path.join(T.OUT, 'steam.png'); h, w = 512, 256; rs = np.random.RandomState(3); n = np.zeros((h, w), np.float32)
    for s, a in ((8, 1.0), (16, 0.6), (32, 0.3)): n += a * cv2.resize(rs.rand(s, s // 2).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    n = (n - n.min()) / (n.max() - n.min()); y, x = np.mgrid[0:h, 0:w]; t = 1 - y / h; c = 0.5 + 0.12 * np.sin(t * 7); wd = 0.10 + 0.26 * t; a = np.exp(-(((x / w) - c) / wd) ** 2 * 2.2) * np.clip(n * 1.7 - 0.45, 0, 1) * np.clip(t * 7, 0, 1) * np.clip((1 - t) * 2.2, 0, 1)
    im = np.full((h, w, 4), 255, np.uint8); im[..., 3] = (np.clip(a, 0, 1) * 235).astype(np.uint8); cv2.imwrite(p, im); return p


def acard(path, loc, w, h, cam, emit=1.0):
    m = bpy.data.materials.new('ac'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = emit
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(t.outputs['Alpha'], x.inputs['Fac']); nt.links.new(tr.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    me = bpy.data.meshes.new('ac'); me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m)
    o = bpy.data.objects.new('ac', me); bpy.context.collection.objects.link(o); o.location = loc; o.scale = (w, 1, h); d = cam - V(loc); o.rotation_euler.z = math.atan2(d.y, d.x) + math.pi / 2; o.visible_shadow = False; return o


def lathe(name, prof, mat, K=40):
    v = [(r * math.cos(2 * math.pi * k / K), r * math.sin(2 * math.pi * k / K), z) for r, z in prof for k in range(K)]
    return mesh(name, v, [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(len(prof) - 1) for k in range(K)], mat, True)


def lantern(loc, r, col, e=40, on=6.0):
    """Paper lantern: ribbed glowing body, dark caps, tassel."""
    m = flat('lan%.2f' % R.random(), col, 0.6, emit=on); o = lathe('lant', [(r * (0.45 + 0.55 * math.sin(math.pi * (0.13 + 0.74 * t / 28))) * (1 + 0.035 * math.cos(math.pi * t)), -r * 1.05 + 2.1 * r * t / 28) for t in range(29)], m); o.location = loc
    dk = flat('lcap', (0.06, 0.03, 0.02), 0.4)
    for z in (-1.08, 1.08): bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.5, depth=r * 0.14, location=(loc[0], loc[1], loc[2] + z * r)); bpy.context.object.data.materials.append(dk)
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.05, depth=r * 0.9, location=(loc[0], loc[1], loc[2] - 1.6 * r)); bpy.context.object.data.materials.append(flat('tass', (0.75, 0.5, 0.12), 0.6))
    if e: light('POINT', (loc[0], loc[1] - r * 1.4, loc[2]), e, (1.0, 0.62, 0.30), r)


def wire(a, b, sag, n, cols, r=0.035, on=2.2):
    a, b = V(a), V(b); bl = flat('wire', (0.02, 0.02, 0.025), 0.6); pts = [a.lerp(b, i / 40) - V((0, 0, sag * 4 * (i / 40) * (1 - i / 40))) for i in range(41)]
    for p, q in zip(pts, pts[1:]):
        d = q - p; bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=d.length, vertices=6, location=(p + q) / 2); o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(bl)
    for i in range(n):
        t = (i + 0.5) / n; p = a.lerp(b, t) - V((0, 0, sag * 4 * t * (1 - t) + 0.07)); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=14, ring_count=8, location=p); o = bpy.context.object; o.scale.z = 1.3; c = cols[i % len(cols)]; o.data.materials.append(flat('blb%s' % (c,), c, 0.4, emit=on))


CAM = V((0.22, -4.95, 0.66)); TGT = V((0.02, 0, 1.92)); LENS = 28
def main():
    sc, M = BS.new_scene(); BM.mats_med(M)
    try: BM.lighting_med(sc, 'night')
    except KeyError: BS.sky(sc, [(0.5, (0.16, 0.22, 0.45)), (0.58, (0.07, 0.12, 0.34)), (0.85, (0.02, 0.04, 0.14))], 1.0); BS.stars(sc); light('SUN', (0, 0, 9), 1.1, (0.6, 0.72, 1), 0.02, (math.radians(50), 0, math.radians(200)))
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.45
    for n in sc.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= 0.62
    st = P('street', 'cobblestone_floor_08', 2.2, (0.55, 0.52, 0.56), 1.0); bs = next(n for n in st.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [st.node_tree.links.remove(l) for l in list(bs.inputs['Roughness'].links)]; bs.inputs['Roughness'].default_value = 0.17     # wet stones: they mirror the lamps
    g = B4.ground(1, st); g.scale = (80, 80, 1)
    lit = flat('litw', (1.0, 0.50, 0.13), 0.3, emit=0.95); trim = flat('tr', (0.52, 0.44, 0.34), 0.6); T.FL.clear()
    red, slate = P('rfR', 'clay_roof_tiles_02', 1.3, (0.75, 0.42, 0.36), 0.9), P('rfS', 'clay_roof_tiles_02', 1.3, (0.30, 0.34, 0.50), 0.9)
    for cx, cy, w, h, wall, rf, sh, dr in ((-4.7, 8.2, 4.4, 4.3, (0.42, 0.13, 0.09), slate, (0.09, 0.2, 0.2), (0.1, 0.24, 0.2)), (0.1, 9.4, 4.2, 5.2, (0.62, 0.36, 0.11), red, (0.12, 0.26, 0.32), (0.34, 0.1, 0.06)), (4.9, 8.0, 4.6, 4.0, (0.10, 0.27, 0.34), slate, (0.4, 0.13, 0.06), (0.5, 0.24, 0.06))):
        cottage(cx, cy, w, 4.2, h, paint('nw%.1f' % cx, wall), rf, trim, flat('nsh%.1f' % cx, sh, 0.5), flat('ndr%.1f' % cx, dr, 0.45), lit)
        y = cy - 2.1                                                                       # second row of windows
        for s in (-1, 1): box((cx + s * w * 0.3, y - 0.03, 3.25), (1.05, 0.1, 1.15), trim); box((cx + s * w * 0.3, y - 0.075, 3.25), (0.85, 0.03, 0.95), lit); box((cx + s * w * 0.3, y - 0.1, 3.25), (0.05, 0.04, 0.95), trim); box((cx + s * w * 0.3, y - 0.1, 3.25), (0.85, 0.04, 0.05), trim)
    gs = flat('lfn', (0.10, 0.28, 0.06), 0.6)
    for x, y, z, rz in T.FL:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, segments=10, ring_count=6, location=(x, y, z + 0.09)); bpy.context.object.data.materials.append(flat('nf%d' % (rz % 3), [(0.7, 0.08, 0.12), (0.85, 0.5, 0.1), (0.75, 0.3, 0.5)][rz % 3], 0.6))
    # ------------------------------------------------ the stand
    wd, wd2 = P('cw', 'wood_planks', 1.0, (0.95, 0.52, 0.30), 0.6), P('cw2', 'wood_planks', 0.8, (0.55, 0.30, 0.18), 0.6); cx, cy = 1.25, 2.35
    box((cx, cy, 0.62), (2.7, 0.95, 0.72), wd); box((cx, cy - 0.06, 1.02), (2.95, 1.2, 0.08), wd2)
    for s in (-1, 1): box((cx + s * 1.34, cy, 0.62), (0.10, 1.0, 0.82), wd2)
    for s in (-1, 1):                                                                      # spoked wheels
        for r0, th in ((0.40, 0.05),): bpy.ops.mesh.primitive_torus_add(major_radius=r0, minor_radius=th, location=(cx + s * 0.85, cy - 0.58, 0.44), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(flat('whl', (0.45, 0.07, 0.05), 0.45))
        for k in range(4): o = box((cx + s * 0.85, cy - 0.58, 0.44), (0.78, 0.04, 0.05), flat('whl2', (0.6, 0.36, 0.1), 0.5)); o.rotation_euler.y = k * math.pi / 4
    for sx in (-1, 1):
        for sy in (-1, 1): box((cx + sx * 1.36, cy + sy * 0.5, 1.75), (0.08, 0.08, 1.5), wd2)
    ra, rb = flat('awr', (0.62, 0.05, 0.05), 0.75), flat('awc', (0.80, 0.70, 0.52), 0.75)
    for k in range(12):
        x = cx - 1.65 + 3.3 * (k + 0.5) / 12; m = ra if k % 2 else rb; o = box((x, cy - 0.15, 2.62), (0.277, 1.75, 0.03), m); o.rotation_euler.x = math.radians(17)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.138, depth=0.03, location=(x, cy - 0.985, 2.32), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(m); o = box((x, cy - 0.93, 2.50), (0.275, 0.02, 0.36), m); o.rotation_euler.x = math.radians(-20)
    cop = flat('copper', (0.72, 0.30, 0.13), 0.28, metal=1.0); pot = lathe('pot', [(0, 0), (0.33, 0), (0.40, 0.06), (0.42, 0.42), (0.45, 0.44), (0.45, 0.47), (0.40, 0.47), (0.39, 0.36), (0, 0.36)], cop); pot.location = (cx - 0.42, cy - 0.1, 1.06)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=0.02, location=(cx - 0.42, cy - 0.1, 1.45)); bpy.context.object.data.materials.append(flat('soup', (0.85, 0.38, 0.06), 0.15, emit=0.25))
    B = bowl()
    for k in range(3): [dup(B, (cx + 0.35 + 0.36 * k, cy - 0.2 + 0.04 * k, 1.06 + 0.052 * j), k, 1.0) for j in range((5, 3, 6)[k])]
    # ------------------------------------------------ table with THE TOWER
    bpy.ops.mesh.primitive_cylinder_add(radius=0.50, depth=0.06, location=(0.02, 0.05, 0.72), vertices=48); bpy.context.object.data.materials.append(wd2)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.70, location=(0.02, 0.05, 0.36)); bpy.context.object.data.materials.append(wd2); bpy.ops.mesh.primitive_cylinder_add(radius=0.30, depth=0.05, location=(0.02, 0.05, 0.03)); bpy.context.object.data.materials.append(wd2)
    z = 0.75; x = 0.04
    for k in range(44):                                                                    # leaning, wobbly, still standing
        lean = 0.15 * math.sin(k * 0.17 - 0.2) + 0.05 * math.sin(k * 0.55) + 0.0035 * k; b = dup(B, (x + lean, 0.05 + 0.03 * math.sin(k * 0.4), z), R.uniform(0, 6), 1.12); b.rotation_euler.y = 0.10 * math.cos(k * 0.17 - 0.2) + R.uniform(-0.05, 0.05); b.rotation_euler.x = R.uniform(-0.05, 0.05); z += 0.074
    G['top'] = z
    for bx, by, r_ in ((-0.30, -0.22, 0.4), (0.38, -0.12, 0.2)): dup(B, (bx, by, 0.75), r_, 0.95)
    b = dup(B, (0.30, -1.05, 0.172), 0.5, 1.12); b.rotation_euler = (math.radians(68), 0.2, 0.7); dup(B, (0.72, -0.82, 0.0), 1.0, 1.12)      # two that already fell
    B4.inst('wooden_crate_01', [(-0.86, -0.12, 8, 1.0), (-3.0, 3.2, 20, 1.3), (-2.6, 4.1, 50, 1.1)]); B4.inst('barrel_03', [(3.25, 2.7, 10, 1.0), (3.3, 3.5, 70, 1.0), (-2.35, 5.0, 0, 1.0)]); B4.inst('street_lamp_01', [(-2.75, 4.6, 0, 1.0)]); B4.inst('potted_plant_04', [(-3.5, 5.6, 0, 1.8), (2.6, 5.7, 40, 1.8)])
    lamp = [o for o in bpy.data.objects if 'street_lamp' in o.name and o.type == 'MESH' and o.location.length < 900]
    light('POINT', (-2.75, 4.35, 3.4), 260, (1.0, 0.66, 0.34), 0.15)
    for k, (lx, ly, lz, r) in enumerate(((cx - 1.30, cy - 1.02, 1.98, 0.17), (cx + 1.32, cy - 1.02, 1.98, 0.17), (cx + 0.02, cy - 1.02, 2.02, 0.15))): lantern((lx, ly, lz), r, (1.0, 0.20, 0.03), 40, 1.25)
    warm = [(1.0, 0.55, 0.16), (1.0, 0.24, 0.12), (1.0, 0.70, 0.30), (0.25, 0.60, 1.0)]
    wire((-5.2, 5.6, 5.0), (4.9, 5.4, 4.7), 0.75, 19, warm); wire((-4.4, 3.4, 5.5), (5.0, 3.6, 5.3), 0.85, 17, warm, 0.04)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3.6, segments=48, ring_count=24, location=(-13, 62, 39)); bpy.context.object.data.materials.append(flat('moon', (0.96, 0.86, 0.62), 1.0, emit=0.85))
    sm_ = flat('star', (0.95, 0.95, 1.0), 1.0, emit=1.0); bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1, location=(0, 0, -50)); so = bpy.context.object; so.data.materials.append(sm_)
    for k in range(150): a = R.uniform(-0.42, 0.42); el = R.uniform(0.28, 1.0); d_ = 130; q = dup(so, (d_ * math.sin(a), d_ * math.cos(a), d_ * math.tan(el * 0.75)), 0, R.choice((0.09, 0.12, 0.16, 0.26)))
    light('AREA', (0.3, -3.2, 4.6), 62, (1.0, 0.74, 0.48), 2.4, (math.radians(34), 0, 0)); light('AREA', (1.2, 1.0, 2.25), 95, (1.0, 0.60, 0.28), 1.6, (math.radians(-20), 0, 0)); light('AREA', (-5.5, 0, 5.5), 110, (0.36, 0.5, 1.0), 3, (0, math.radians(-48), 0)); light('AREA', (6, 4.5, 6), 120, (0.40, 0.52, 1.0), 4, (0, math.radians(45), 0))
    # ------------------------------------------------ people
    hal = (112, 100, 122); act = []; crate = bpy.data.objects
    bpy.context.view_layer.update(); cz = max((o.matrix_world @ V(c)).z for o in bpy.data.objects if o.name.startswith('wooden_crate_01') and o.type == 'MESH' and abs(o.matrix_world.translation.x + 0.86) < 0.6 for c in o.bound_box if abs((o.matrix_world @ V(c)).z) < 3)
    def add(k, x, y, z, ang, Pr, e): act.append((k, (x, y, z), ang, dict(Pr, halo=hal), e))
    pk = dict(RR.idle(.25)); pk['arms'][1] = reach('kid', pk, 22, 1, 0.76, 1.95, 0.10, 0.10); pk['arms'][-1] = reach('kid', pk, 22, -1, -0.78, 0.98, 0.16, 0.06); pk['lean_side'] = -3; add('kid', -0.80, -0.30, cz + 0.015, 22, pk, 'laughing')       # spoon up, the other hand already asks for the next bowl
    pc = dict(RR.idle(.25)); pc['lean_side'] = 9; pc['arms'] = {1: [(0.40, -0.06, 0.10), (0.40, -0.58, 0.18)], -1: [(-0.40, -0.02, 0.10), (-0.44, -0.50, 0.18)]}; pc['legs'] = {1: [(0.06, 0.5, 0.05), (0.10, 1.0, 0)], -1: [(-0.03, 0.42, 0.12), (-0.12, 0.94, 0.10)]}; add('cook', 1.16, -0.18, 0.0, 322, pc, 'shocked')
    pt = dict(RR.idle(.25)); pt['lean_side'] = -5; pt['arms'][1] = [(0.36, 0.05, 0.20), (0.28, -0.40, 0.34)]; add('tall', -1.66, 0.95, 0.0, 34, pt, 'shocked')
    RA = []
    for k, Q, ang, Pr, e in act:
        r = B5.R(k, Q, 0, Pr, e, h=H[k]); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = H[k] * B5.CROP / B5.CHAR_PX; r['P'] = (Q[0], Q[1], Q[2] - 0.07 * B5.D_OUT / B5.CHAR_PX * H[k]); r['rot'] = 0.0; RA.append(r)
    B5._old_place(RA, tuple(CAM))
    # spoon in the raised hand, a bowl in the other hand
    dk = D['kid']; hx, hz = -0.80 + 0.76 * dk - 0.022, cz + 1.95 * dk - 0.035; sm = flat('spoon', (0.30, 0.12, 0.045), 0.45); o = box((hx + 0.02, -0.36, hz + 0.09), (0.034, 0.025, 0.36), sm); o.rotation_euler.y = 0.16
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(hx + 0.062, -0.36, hz + 0.29)); o = bpy.context.object; o.scale = (0.95, 0.35, 1.3); o.data.materials.append(sm); b = dup(B, (-0.80 - 0.78 * dk - 0.05, -0.42, cz + 0.98 * dk - 0.0), 0.3, 0.85)
    sp = steam_png(); acard(sp, (cx - 0.42, cy - 0.15, 1.45), 1.2, 2.3, CAM, 0.95); acard(sp, (cx - 0.25, cy - 0.35, 1.5), 0.9, 1.5, CAM, 0.85)
    cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = LENS; cd.clip_end = 600; c.location = CAM; c.rotation_euler = (TGT - CAM).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(1.6)); cd.dof.use_dof = True; cd.dof.focus_distance = 5.2; cd.dof.aperture_fstop = 1.6
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1080 * k), int(1920 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 128)); y.use_denoising = True; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.transparent_max_bounces = 14; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', 0)); r.filepath = os.path.abspath(ARG[0])
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1080, x1 / 1080, 1 - y1 / 1920, 1 - y0 / 1920      # patch one area
    print('tower top %.2f crate %.2f' % (z, cz)); bpy.ops.render.render(write_still=True)
if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Garden test "The carrot" (direction: rio_clips/garden_test/DIRECTION.md).
python garden_test.py --frames 0,40,120 | --range A B   [--scale 50] [--samples 48]   -> $GTFR (default scratchpad/garden)"""
import os, sys, math, random
A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
OUT = os.environ.get('GTFR', '/tmp/claude-0/s/543218172822/scratchpad/garden'); os.makedirs(OUT, exist_ok=True)
import bugatti_anim5 as B5, bpy
from mathutils import Vector as V
B4, BS, BR, BA, RR, RS, RD = B5.B4, B5.BS, B5.B4.BR, B5.BA, B5.RR, B5.RS, B5.RD
import bugatti_med as BM
ease, lerp, seg, E_, blink = B5.ease, B5.lerp, B5.seg, B5.E_, B5.blink
E = B5.E; E.setdefault('strain', dict(E['pain'])); E.setdefault('lookl', dict(E['deadpan'], look=-0.7)); E.setdefault('tired', dict(E['closed'], mouth='o'))
B5.SPEC.update(farmer='gt_farmer', farmer0='gt_farmer_nohat', granny='gt_granny', tube='gt_tube')
H = dict(farmer=1.75, granny=1.42, tube=1.75); DM = {k: v / 2.69 for k, v in H.items()}      # DM = metres per head width
box, flat = B4.box, B4.flat


# ================================================================ set
def mesh(name, v, f, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def dup(o, loc, rz=0.0, s=1.0, rx=0.0):
    c = bpy.data.objects.new(o.name + '_d', o.data); bpy.context.collection.objects.link(c); c.location = loc; c.rotation_euler = (rx, 0, rz); c.scale = (s, s, s); return c


def P(name, folder, size, tint, bump=0.5): return BR.pbr(bpy.data.materials.new(name), folder, size, tint=tint, bump=bump)


def paint(name, col, size=1.5, bump=0.5):
    """Painted planks: the wood photo gives only light/dark, the colour is the paint."""
    m = P(name, 'wood_planks', size, (1, 1, 1), bump); nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
    bw = nt.nodes.new('ShaderNodeRGBToBW'); rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position, e[1].position = 0.03, 0.32; e[0].color = (*[c * 0.55 for c in col], 1); e[1].color = (*col, 1)
    nt.links.new(im.outputs['Color'], bw.inputs[0]); nt.links.new(bw.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bs.inputs['Base Color']); return m


def cottage(cx, cy, w, d, h, wall, roof, trim, shut, door, lit):
    """Small cottage, front at cy - d/2 facing -y: plank walls, gable roof to the front, windows with shutters and flower boxes, door, chimney."""
    y = cy - d / 2; rh = w * 0.42
    box((cx, cy, h / 2), (w, d, h), wall); box((cx, cy, 0.18), (w + 0.12, d + 0.12, 0.36), P(f'base{cx:.0f}', 'stone_tiles_02', 1.0, (0.8, 0.75, 0.68)))
    mesh('gable', [(cx - w / 2, y, h), (cx + w / 2, y, h), (cx, y, h + rh), (cx - w / 2, cy + d / 2, h), (cx + w / 2, cy + d / 2, h), (cx, cy + d / 2, h + rh)], [(0, 1, 2), (4, 3, 5)], wall)
    L = math.hypot(w / 2, rh); a = math.atan2(rh, w / 2)
    for s in (-1, 1):
        o = box((cx + s * (w / 4 + 0.12), cy, h + rh / 2 - 0.02), (L + 0.55, d + 0.8, 0.16), roof); o.rotation_euler.y = s * a
        o = box((cx + s * (w / 4 + 0.12), y - 0.42, h + rh / 2 - 0.04), (L + 0.55, 0.07, 0.26), trim); o.rotation_euler.y = s * a
        box((cx + s * w / 2, y - 0.02, h / 2), (0.16, 0.16, h), trim)
    box((cx, y - 0.42, h + rh + 0.10), (0.34, 0.10, 0.30), trim)                             # cap where the two roof boards meet
    box((cx + w * 0.27, cy + 0.3, h + rh * 0.95), (0.6, 0.6, 1.5), P(f'chim{cx:.0f}', 'red_brick_pavers', 0.9, (1, 0.8, 0.7)))
    def win(x, z, ww, hh, fl=True):
        box((x, y - 0.03, z), (ww + 0.2, 0.1, hh + 0.2), trim); box((x, y - 0.075, z), (ww, 0.03, hh), lit)
        box((x, y - 0.1, z), (0.05, 0.04, hh), trim); box((x, y - 0.1, z), (ww, 0.04, 0.05), trim)
        for s in (-1, 1):
            box((x + s * (ww / 2 + 0.3), y - 0.05, z), (0.36, 0.06, hh + 0.12), shut)
            for k in range(5): box((x + s * (ww / 2 + 0.3), y - 0.09, z - hh / 2 + (k + 0.5) * hh / 5), (0.28, 0.03, 0.05), shut)
        if fl:
            box((x, y - 0.22, z - hh / 2 - 0.2), (ww + 0.25, 0.28, 0.22), trim)
            for k in range(7): FL.append((x - ww / 2 + k * ww / 6, y - 0.24, z - hh / 2 - 0.14, 50 * k))
    win(cx - w * 0.32, 1.62, 0.95, 1.1); win(cx + w * 0.32, 1.62, 0.95, 1.1); win(cx, h + rh * 0.34, 0.8, 0.85, False)
    box((cx, y - 0.03, 1.12), (1.15, 0.1, 2.25), trim); box((cx, y - 0.08, 1.08), (0.92, 0.06, 2.05), door)
    for z in (0.62, 1.52): box((cx, y - 0.12, z), (0.62, 0.03, 0.68), door)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(cx + 0.33, y - 0.16, 1.05)); bpy.context.object.data.materials.append(flat('knob', (0.9, 0.7, 0.25), 0.2, metal=1.0))
    box((cx, y - 0.45, 0.1), (1.7, 0.85, 0.2), P(f'step{cx:.0f}', 'stone_tiles_02', 1.0, (0.95, 0.88, 0.78)))
FL = []


def frond_mesh(L, mat, seed):
    """Feathery carrot leaf: an arched stalk with pairs of cut leaflets."""
    R = random.Random(seed); v, f = [], []; n = 16; bend = R.uniform(0.35, 0.8)
    pt = lambda t: V((0, bend * L * 0.55 * t * t, L * (t - 0.22 * bend * t * t)))
    for i in range(n):                                                                       # stalk: a thin square tube
        a, b = pt(i / n), pt((i + 1) / n); r0, r1 = 0.021 * (1 - 0.75 * i / n), 0.021 * (1 - 0.75 * (i + 1) / n); k = len(v)
        for p, r in ((a, r0), (b, r1)): v += [p + V((-r, -r, 0)), p + V((r, -r, 0)), p + V((r, r, 0)), p + V((-r, r, 0))]
        f += [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]
    for i in range(5, n + 1):
        t = i / n; p = pt(t); d = (pt(min(1, t + 0.02)) - pt(t - 0.02)).normalized(); lw = 0.21 * L * math.sin(math.pi * min(1, (t - 0.2) / 0.85)) ** 0.8 + 0.03
        for s in (-1, 1):
            side = V((s, 0, 0)); up = d.cross(side).normalized() * 0.25
            for q in range(4):                                                               # 4 small teeth per leaflet
                a = p + side * lw * q / 4 + d * lw * 0.35 * q / 4 + up * lw * 0.3 * q / 4; k = len(v); w = lw * 0.36 * (1 - q * 0.17)
                v += [a, a + side * w * 0.9 + d * w * 0.95, a + side * w * 1.1 + d * 0.0, a + side * w * 0.8 - d * w * 0.55]; f += [(k, k + 1, k + 2, k + 3)]
    return mesh(f'frond{seed}', v, f, mat)


def carrot_obj():
    """Giant carrot, origin at the crown (ground level when planted), body hangs down 1.35 m, leaves on their own empty."""
    m = bpy.data.materials.new('carrot'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.42
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 1.2, 9); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 5
    rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (0.58, 0.11, 0.008, 1); rp.color_ramp.elements[0].position = 0.32; rp.color_ramp.elements[1].color = (0.93, 0.27, 0.02, 1); rp.color_ramp.elements[1].position = 0.62
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs['Vector']); nt.links.new(no.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bs.inputs['Base Color']); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    R = random.Random(4); rings = [(R.uniform(0.05, 0.95), R.uniform(0, 6.28), R.uniform(0.8, 2.0)) for _ in range(26)]; v, f = [], []; N, K = 90, 48; Lz = 1.35; top = 0.34
    for i in range(N + 1):
        t = i / N; r = 0.37 * (min(1, t / 0.07) ** 0.45) * (1 - t) ** 0.62 + 0.012 * (1 - t); z = top - t * (Lz + top)
        for j in range(K):
            a = 2 * math.pi * j / K; g = 0.0
            for t0, a0, w in rings:                                                          # short creases round the root
                da = abs((a - a0 + math.pi) % (2 * math.pi) - math.pi)
                if da < w: g += math.exp(-((t - t0) / 0.007) ** 2) * (1 - (da / w) ** 2)
            rr = r * (1 - 0.055 * min(1, g)) * (1 + 0.02 * math.sin(3 * a + 5 * t)); v.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(N):
        for j in range(K): f.append((i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j))
    f.append(tuple(range(K - 1, -1, -1)))
    root = bpy.data.objects.new('carrot_root', None); bpy.context.collection.objects.link(root); b = mesh('carrot_body', v, f, m, True); b.parent = root
    lf = bpy.data.objects.new('carrot_leaves', None); bpy.context.collection.objects.link(lf); lf.parent = root; lf.location = (0, 0, top - 0.03)
    g1 = flat('leafg', (0.10, 0.36, 0.045), 0.55); g2 = flat('leafg2', (0.19, 0.5, 0.07), 0.55)
    for k in range(15):
        o = frond_mesh(R.uniform(0.72, 1.0), g1 if k % 2 else g2, 100 + k); o.parent = lf; a = k * 2.4; o.location = (0.07 * math.cos(a), 0.07 * math.sin(a), 0); o.rotation_euler = (math.radians(-6 + 5 * math.sin(k)), 0, a)
    return root, lf


def build():
    sc, M = BS.new_scene(); BM.mats_med(M); BM.lighting_med(sc, 'day')
    sun = next(o for o in bpy.data.objects if o.type == 'LIGHT'); sun.rotation_euler = (math.radians(50), 0, math.radians(-38)); sun.data.energy = 4.0; sun.data.angle = math.radians(1.2)
    nt = sc.world.node_tree; hs = next(n for n in nt.nodes if n.type == 'HUE_SAT'); hs.inputs['Value'].default_value = 1.35; hs.inputs['Saturation'].default_value = 0.9
    bgc = nt.nodes.new('ShaderNodeBackground'); lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); hz = nt.nodes.new('ShaderNodeMixRGB'); hz.inputs[0].default_value = 0.30; hz.inputs[2].default_value = (0.52, 0.72, 0.92, 1)
    bg0 = next(n for n in nt.nodes if n.type == 'BACKGROUND' and n is not bgc); bg0.inputs[1].default_value = 0.72; ow = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); nt.links.new(hs.outputs[0], hz.inputs[1]); nt.links.new(hz.outputs[0], bgc.inputs[0]); bgc.inputs[1].default_value = 1.12
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg0.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ow.inputs['Surface'])   # the visible sky: lighter, hazy blue
    g = B4.ground(1, P('grass', 'leafy_grass', 1.6, (0.60, 0.95, 0.34), 0.7)); g.scale = (260, 260, 1)
    lit = flat('winwarm', (0.95, 0.62, 0.28), 0.25, emit=0.35)
    trim = flat('trimw', (0.62, 0.58, 0.49), 0.6)
    cottage(-3.75, 6.6, 5.6, 4.2, 3.0, paint('wallY', (0.80, 0.47, 0.10)), P('roofR', 'clay_roof_tiles_02', 1.3, (1.0, 0.62, 0.5), 0.9), trim, flat('shR', (0.55, 0.09, 0.07), 0.5), flat('drR', (0.5, 0.1, 0.07), 0.45), lit)
    cottage(3.55, 7.0, 5.6, 4.2, 3.0, paint('wallB', (0.10, 0.34, 0.52)), P('roofS', 'clay_roof_tiles_02', 1.3, (0.38, 0.42, 0.55), 0.9), trim, flat('shB', (0.05, 0.13, 0.3), 0.5), flat('drO', (0.85, 0.36, 0.06), 0.45), lit)
    # garden path, vegetable bed with a plank edge, soil, rows of small carrots
    for k in range(9): o = box((-0.35 + 0.25 * math.sin(k * 1.7), 1.75 + k * 0.62, 0.02), (0.75, 0.46, 0.07), bpy.data.materials.get('stepst') or P('stepst', 'stone_tiles_02', 0.9, (0.95, 0.88, 0.78))); o.rotation_euler.z = 0.2 * math.sin(k * 2.3)
    soil = BS.tex_mat('soil', 'noise', (0.055, 0.026, 0.012), (0.17, 0.085, 0.04), scale=7, bump=0.9)
    N = 60; v = []; R = random.Random(2)
    for i in range(N + 1):
        for j in range(N + 1):
            x, y = -1 + 2 * i / N, -1 + 2 * j / N; e = max(abs(x), abs(y)); z = 0.11 * min(1, (1 - e) * 6) + 0.05 * math.exp(-((x * 2.9) ** 2 + (y * 1.45 - 0.33) ** 2) / 0.35) + R.uniform(-0.012, 0.018); v.append((x * 2.9, y * 1.45 - 0.33, z))
    bed = mesh('bed', v, [(i * (N + 1) + j, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1, i * (N + 1) + j + 1) for i in range(N) for j in range(N)], soil, True)
    pk = P('plank', 'wood_planks', 0.9, (0.75, 0.52, 0.34), 0.6)
    for y in (1.14, -1.80): box((0, y, 0.09), (5.9, 0.07, 0.2), pk)
    for x in (-2.93, 2.93): box((x, -0.33, 0.09), (0.07, 2.98, 0.2), pk)
    clod = mesh('clod', [(math.sin(a) * math.cos(b) * R.uniform(0.7, 1.1), math.sin(a) * math.sin(b) * R.uniform(0.7, 1.1), math.cos(a) * R.uniform(0.6, 1)) for a in (0.5, 1.2, 1.9, 2.6) for b in [k * 0.785 for k in range(8)]],
                [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(3) for j in range(8)] + [tuple(range(7, -1, -1)), tuple(range(24, 32))], soil); clod.location = (0, 0, -5)
    for k in range(420): x, y = R.uniform(-2.8, 2.8), R.uniform(-1.7, 1.05); dup(clod, (x, y, 0.125 + 0.03 * math.exp(-x * x)), R.uniform(0, 6), R.uniform(0.012, 0.035))
    gs = flat('leafs', (0.13, 0.42, 0.05), 0.55); fr = [frond_mesh(0.30, gs, 300 + k) for k in range(3)]
    for q in fr: q.location = (0, 0, -5)
    crn = flat('crowns', (0.85, 0.22, 0.02), 0.5); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0, -5)); cr = bpy.context.object; cr.data.materials.append(crn)
    for y in (0.62, 0.92):
        for k in range(15):
            x = -2.6 + k * 0.37
            if abs(x) < 0.6 and y < 0.8: continue
            dup(cr, (x, y, 0.12), 0, 1); [dup(fr[(k + j) % 3], (x, y, 0.13), 1.05 * j + k, R.uniform(0.8, 1.15)) for j in range(6)]
    for x, y in ((-2.45, -1.25), (-2.1, -1.45), (2.05, -1.35), (2.45, -1.15), (-1.72, -1.5), (1.62, -1.55)):
        dup(cr, (x, y, 0.12), 0, 1); [dup(fr[j % 3], (x, y, 0.13), 1.05 * j + x, R.uniform(0.8, 1.1)) for j in range(6)]
    # picket fence (white), flowers, shrubs, trees, hills
    fw = flat('fence', (0.60, 0.58, 0.53), 0.6); pic = mesh('picket', [(x, y, z) for y in (-0.018, 0.018) for x, z in ((-0.055, 0), (0.055, 0), (0.055, 0.86), (0, 0.97), (-0.055, 0.86))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5 + 0, (i + 1) % 5 + 5, i + 5) for i in range(5)], fw); pic.location = (0, 0, -5)
    for k in range(-52, 53):
        x = k * 0.17
        if -0.85 < x < 0.25: continue
        dup(pic, (x, 3.0, 0.03))
    for x0, x1 in ((-8.85, -0.85), (0.25, 8.85)):
        for z in (0.3, 0.68): box(((x0 + x1) / 2, 3.035, z), (x1 - x0, 0.04, 0.08), fw)
    B4.inst('flower_gazania', [(x + 0.05 * math.sin(9 * x), 2.72 + 0.1 * math.cos(7 * x), 60 * x, 1.9) for x in [-4.6 + 0.42 * k for k in range(23)] if not -1.0 < x < 0.4] + [(x, y - 0.0, 90 * x, 2.2) for x, y in ((-5.9, 4.1), (-5.2, 4.0), (-2.2, 4.1), (1.9, 4.4), (5.2, 4.4))])
    B4.inst('shrub_02', [(-6.9, 4.2, 30, 0.7), (-0.95, 5.2, 120, 0.42), (0.55, 5.4, 60, 0.42), (6.6, 4.5, 200, 0.7), (-6.4, 2.2, 10, 0.55), (6.4, 2.3, 80, 0.55)])
    B4.inst('island_tree_02', [(-8.8, 9.5, 40, 1.7), (-0.1, 12.5, 200, 2.1), (8.6, 10.5, 100, 1.8), (-12, 16, 10, 1.6), (12, 17, 70, 1.6), (4.5, 18, 160, 1.6), (-5, 18, 300, 1.6)])
    B4.ring(0, 0, 26, 46, 34, 5, ['island_tree_02', 'tree_small_02'], arc=(35, 145))
    hill = P('hill', 'leafy_grass', 6, (0.62, 0.92, 0.55), 0.2)
    for x, y, r, s in ((-50, 120, 60, 0.32), (30, 140, 75, 0.34), (95, 125, 55, 0.3), (-120, 140, 70, 0.33)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=32, location=(x, y, -4)); o = bpy.context.object; o.scale.z = s; o.data.materials.append(hill)
    fo = V((0, 0, 0)); gaz = [o for o in bpy.data.objects if o.name.startswith('flower_gazania')]
    for x, y, z, rz in FL:                                                                   # window box flowers: simple colour dots with leaves
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=10, ring_count=6, location=(x, y, z + 0.09)); bpy.context.object.data.materials.append(flat('bxf%d' % (rz % 3), [(0.8, 0.08, 0.12), (0.95, 0.55, 0.1), (0.85, 0.35, 0.55)][rz % 3], 0.6))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, segments=10, ring_count=6, location=(x + 0.04, y + 0.05, z)); bpy.context.object.data.materials.append(gs)
    # real grass blades near the camera
    gm = [flat('gb1', (0.10, 0.30, 0.035), 0.6), flat('gb2', (0.17, 0.42, 0.06), 0.6)]; tf = []
    for s in range(5):
        v, f = [], []
        for k in range(26):
            x, y, a, h_ = R.gauss(0, 0.06), R.gauss(0, 0.06), R.uniform(0, 6.28), R.uniform(0.05, 0.13); dx, dy = math.cos(a), math.sin(a); n = len(v); w = 0.005
            v += [(x - dy * w, y + dx * w, 0), (x + dy * w, y - dx * w, 0), (x + dx * h_ * 0.5, y + dy * h_ * 0.5, h_)]; f.append((n, n + 1, n + 2))
        o = mesh(f'tuft{s}', v, f, gm[s % 2]); o.location = (0, 0, -5); tf.append(o)
    for k in range(5200):
        x, y = R.uniform(-4.2, 4.2), R.uniform(-3.7, 3.4)
        if abs(x) < 2.98 and -1.86 < y < 1.2: continue
        dup(tf[k % 5], (x, y, 0), R.uniform(0, 6.28), R.uniform(0.8, 1.5))
    G['carrot'], G['leaves'] = carrot_obj()
    hole = mesh('hole', [(0.27 * math.cos(a) * (1 + 0.12 * math.sin(5 * a)), 0.27 * math.sin(a) * (1 + 0.1 * math.cos(3 * a)), 0) for a in [k * math.pi / 16 for k in range(32)]], [tuple(range(32))], flat('holem', (0.012, 0.006, 0.004), 1.0)); hole.location = (0, 0.03, 0.185); G['hole'] = [hole] + [dup(clod, (0.33 * math.cos(a) + R.uniform(-.05, .05), 0.03 + 0.31 * math.sin(a) + R.uniform(-.05, .05), 0.165), R.uniform(0, 6), R.uniform(0.05, 0.095)) for a in [k * 0.21 for k in range(30)]]
    G['clods'] = [dup(clod, (0, 0, -5), 0, R.uniform(0.03, 0.075)) for _ in range(34)]; G['cl'] = [(R.uniform(-1, 1), R.uniform(-1, 0.6), R.uniform(2.2, 4.6), R.uniform(0, 6)) for _ in range(34)]
    G['hatc'] = hat_card()
    cd = bpy.data.cameras.new('cam'); G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(G['cam']); sc.camera = G['cam']; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_end = 600
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1080 * k), int(1920 * k); r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(opt('--samples', 40))
    c.use_denoising = True; c.max_bounces = 2; c.diffuse_bounces = 1; c.denoising_quality = 'FAST'; c.glossy_bounces = 1; c.transparent_max_bounces = 10; c.caustics_reflective = c.caustics_refractive = False; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.27; r.threads_mode = 'AUTO'; return sc
G = BA.G


def hat_card():
    import numpy as np
    p = os.path.join(OUT, 'hat.png'); cv = RD.Canvas(900, 900); D = 234 * RD.SS; cv.D = D; cv.ol = max(3, int(0.034 * D)); cv.round = True; X, Y = cv.W / 2, cv.H / 2
    RD.hat(cv, RS.S['gt_farmer'], X, Y, D, 0.0); im = cv.im; bb = im.getbbox(); im.crop(bb).resize(((bb[2] - bb[0]) // RD.SS, (bb[3] - bb[1]) // RD.SS)).save(p)
    G['hat'] = dict(w=(bb[2] - bb[0]) / D, h=(bb[3] - bb[1]) / D, cy=((bb[1] + bb[3]) / 2 - Y) / D)      # size and centre (below the head centre) in heads
    m = bpy.data.materials.new('hatm'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p)
    e = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(t.outputs['Alpha'], x.inputs['Fac']); nt.links.new(tr.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    me = bpy.data.meshes.new('hatc'); me.from_pydata([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m)
    o = bpy.data.objects.new('hatc', me); bpy.context.collection.objects.link(o); o.hide_render = True; return o


# ================================================================ acting
def spec(k): return RS.S[B5.SPEC[k]]
def sho(k): return 0.1 - 0.95 * spec(k).get('tall', 1) + 0.22                        # shoulder height below the hip line (negative = up), in heads
def heady(k): return 0.1 - 0.95 * spec(k).get('tall', 1) - 0.34


def reach(k, Pr, ang, s, tx, ty, droop=0.12, out=0.0):
    """Arm (elbow, hand) so that the hand lands on the screen point (tx heads right of the body, ty heads above the ground), also when the body leans."""
    sp = spec(k); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); L = math.radians(Pr.get('lean', 0) * abs(sa) + Pr.get('lean_side', 0)); fl = -1 if ang > 180 else 1
    if ang > 180: tx = -tx; ca = math.cos(math.radians(360 - ang)); sa = math.sin(math.radians(360 - ang))
    hip = sp.get('legs_k', 1) - Pr.get('hip_dy', 0) + Pr.get('air', 0); y = -(ty - hip); x = tx
    x, y = x * math.cos(L) + y * math.sin(L), -x * math.sin(L) + y * math.cos(L)
    su = s * 0.8 * sp.get('build', 1) * 0.36; u = 0.0; f = (x - su * ca) / sa if sa > 0.3 else 0.3
    if sa <= 0.3: u = x - su * ca
    hd = (u, y - sho(k), f); return [(hd[0] * 0.5 + out * s, hd[1] * 0.5 + droop, hd[2] * 0.5), hd]


def YAW(ang, P_, cam):                                                             # world yaw that gives this rig angle from this camera
    a = math.degrees(math.atan2(cam[1] - P_[1], cam[0] - P_[0])); return a + ang
def mixP(k, a, b): return B5.mix(k, a, b)


STALK = (-0.02, -0.05, 0.74)                                                          # where he grips the leaves
def farmer(f, cam, solo=False):
    k = 'farmer'; D = DM[k]; Pr = dict(RR.idle(f / 48)); x = -0.92; ang = 48; e = 'strain'; leaf = 0.0; car = 0.0
    if f < 75:                                                                      # ---- shot 1: heave, heave, slip
        n = min(1, (f + 7) // 27); hv = min(1.0, (f + 7 - 27 * n) / 27.0)
        if f < 54:
            a = E_(hv, 0, 0.26) * (1 - E_(hv, 0.26, 0.60)); b = E_(hv, 0.26, 0.60) * (1 - E_(hv, 0.86, 1.0) * (n < 1)); sh = math.sin(f * 0.95) * (E_(hv, 0.6, 0.7) if n else math.sin(math.pi * seg(hv, 0.6, 0.86)))
            ln = 9 * a - 25 * b + 1.8 * sh - 3 * seg(f, 40, 54); Pr.update(lean_side=ln, lean=0, hip_dy=0.13 * a + 0.05 * b, breathe=0, head_dy=0.03 * b)
            sk = 0.06 * a - 0.20 * b
            Pr['legs'] = {1: [(0.02, 0.46 - 0.10 * a, 0.16 + 0.2 * a), (0.03, 1.0 - Pr['hip_dy'] / 0.78, 0.30)], -1: [(-0.02, 0.44 - 0.08 * a - 0.06 * b, 0.02 + 0.26 * b + 0.12 * a), (-0.03, 1.0 - Pr['hip_dy'] / 0.78, -0.26)]}
            x += sk * D; leaf = 4 * a - 15 * b + 0.8 * sh; car = 3.0 * -b
            lx = STALK[0] + math.sin(math.radians(leaf)) * 0.36; tx = (lx - x) / D; ty = (STALK[2] - 0.165) / D
            for s, dz in ((1, 0.10), (-1, -0.10)): Pr.setdefault('arms', {})[s] = reach(k, Pr, ang, s, tx - 0.03 * s, ty + dz, 0.05 + 0.14 * a)
            e = 'strain'; G['_x54'] = x
        else:                                                                       # hands slip off: arms fly up, body whips back, 2 quick steps back
            q = f - 54; w = E_(q, 0, 4); st = E_(q, 2, 17); x = -1.05 - 0.25 * st
            ln = lerp(-28, -32, E_(q, 0, 3)) * (1 - E_(q, 4, 14)) + 7 * math.sin(math.pi * seg(q, 10, 20)); Pr.update(lean_side=ln, lean=0, hip_dy=0.05 * (1 - w) + 0.07 * math.sin(math.pi * seg(q, 13, 21)))
            ph = 2 * math.pi * seg(q, 2, 18) * 1.0
            Pr['legs'] = {s: [(s * 0.02, 0.5 - 0.10 * max(0, math.cos(ph + (s > 0) * math.pi)) * (q < 18), 0.14 * w), (s * 0.03, 1.0 - 0.16 * max(0, math.sin(ph + (s > 0) * math.pi)) * (q < 18) - Pr['hip_dy'] / 0.78, (0.22 * math.cos(ph + (s > 0) * math.pi)) * (1 - seg(q, 14, 19)))] for s in (1, -1)}
            c = 2 * math.pi * seg(q, 0, 16); up = 1 - E_(q, 13, 21)
            Pr['arms'] = {s: mixP(up, RR.default_arm(s), [(s * 0.34, -0.12 + 0.12 * math.sin(c + s), 0.18), (s * (0.62 + 0.10 * math.cos(c + s)), -0.42 + 0.22 * math.sin(c + s), 0.26)]) for s in (1, -1)}
            leaf = -15 * math.exp(-q / 7.0) * math.cos(q * 0.75); e = 'shocked'; ang = 48 - 16 * E_(q, 8, 15)
        return 'farmer', (x, -0.46, 0.165), ang, Pr, e, leaf, car
    x = -1.10
    if f < 150 and not solo:                                                        # ---- shot 2: wipes his brow, sees her, laughs
        ang = lerp(28, 52, E_(f, 98, 104)); wip = E_(f, 77, 83) * (1 - E_(f, 95, 101)); s_ = math.sin((f - 83) * 0.55) * (83 < f < 96)
        Pr['arms'][1] = mixP(wip, RR.default_arm(1), reach(k, dict(lean_side=-4 * wip), ang, 1, 0.12 + 0.16 * s_, 2.25, 0.10, 0.22)); Pr['over'] = (1,) if wip > 0.6 else (); Pr['arms'][-1] = mixP(1, RR.default_arm(-1), [(-0.44, 0.22, 0.0), (-0.30, 0.50, 0.12)]); Pr['hip_dy'] = 0.02 + 0.02 * math.sin(f * 0.42); Pr['lean_side'] = -4 * wip
        e = 'tired' if f < 98 else 'sus_r'
        if f >= 106:
            l = E_(f, 106, 111) * (1 - 0.0); r = math.sin((f - 106) * 2 * math.pi / 13); Pr['lean_side'] = l * (-6 + 7 * r); Pr['head_dy'] = -0.02 * abs(r); Pr['hip_dy'] = 0.03 + 0.035 * abs(r)
            Pr['legs'] = {s: [(s * 0.07, 0.5 - 0.05 * abs(r), 0.05), (s * 0.05, 1.0 - Pr['hip_dy'] / 0.78, 0)] for s in (1, -1)}
            pt = E_(f, 109, 114)
            Pr['arms'][-1] = mixP(l, Pr['arms'][-1], [(-0.30, 0.36, 0.28), (0.02, 0.52, 0.44)]); Pr['arms'][1] = mixP(pt, Pr['arms'][1], [(0.30, 0.34 - 0.03 * r, 0.12), (0.06, 0.48 - 0.05 * r, 0.30)])
            e = blink(f, 106, 'sus_r', 'laughing')
        return 'farmer', (x, -0.46, 0.165), ang, Pr, e, 0.0, 0.0
    kind = 'farmer' if f < 170 or solo else 'farmer0'; ang = 50                             # ---- shot 3: still laughing, then the jolt
    if f < 170 or solo:
        r = math.sin((f - 106) * 2 * math.pi / 13); Pr.update(lean_side=-6 + 7 * r, hip_dy=0.03 + 0.03 * abs(r)); Pr['arms'][-1] = [(-0.30, 0.36, 0.28), (0.02, 0.52, 0.44)]; Pr['arms'][1] = [(0.30, 0.34 - 0.03 * r, 0.12), (0.06, 0.48 - 0.05 * r, 0.30)]
        Pr['legs'] = {s: [(s * 0.07, 0.5 - 0.05 * abs(r), 0.05), (s * 0.05, 1.0 - Pr['hip_dy'] / 0.78, 0)] for s in (1, -1)}; e = 'laughing'
    else:
        q = f - 170; j = RR.aoxs(q, 0, 4, 2, 6, 0, 0.25); hop = math.sin(math.pi * seg(q, 0, 9)); th = f - 194; h2 = math.sin(math.pi * seg(th, 0, 9)) if th >= 0 else 0; ld = math.sin(math.pi * seg(th, 9, 16)) if th >= 0 else 0
        Pr['air'] = 0.20 * hop + 0.14 * h2; Pr['hip_dy'] = 0.10 * math.sin(math.pi * seg(q, 9, 16)) + 0.10 * ld; Pr['lean_side'] = -12 * j + 4 * seg(q, 12, 24); Pr['head_dy'] = -0.05 * j
        up = E_(q, 1, 5); Pr['arms'] = {s: mixP(up, RR.default_arm(s), [(s * 0.36, -0.10, 0.10), (s * 0.44, -0.52 - 0.04 * math.sin(q * 0.9), 0.16)]) for s in (1, -1)}
        dn = E_(q, 34, 42); Pr['arms'] = {s: mixP(dn, Pr['arms'][s], [(s * 0.36, 0.0, 0.16), (s * 0.27, -0.46, 0.24)]) for s in (1, -1)}      # both hands to his bare head
        bn = Pr['hip_dy'] / 0.78 + 0.0; Pr['legs'] = {s: [(s * (0.05 + 0.08 * hop), 0.5 - 0.3 * bn, 0.06 + 0.10 * hop), (s * (0.05 + 0.08 * hop), 1.0 - bn - 0.12 * (hop + h2), 0)] for s in (1, -1)}
        e = 'shocked' if q < 40 else 'scared'
    return kind, (x, -0.46, 0.165), ang, Pr, e, 0.0, 0.0


GX1 = 0.71
def granny_solo(f, cam):
    """Shot 3, frames 140-185: looks the carrot up and down, turns to us (blink), pushes her glasses up, turns back angry."""
    Pr = dict(RR.idle(f / 40)); hip = [(0.40, 0.20, -0.04), (0.18, 0.46, 0.04)]; Pr['arms'][1] = hip; nod = math.sin(math.pi * seg(f, 141, 152)); Pr['head_dy'] = 0.06 * nod; Pr['lean_side'] = -8 * nod
    t = E_(f, 152, 158) * (1 - E_(f, 173, 179)); ang = 312 + 34 * t; g = E_(f, 160, 164) * (1 - E_(f, 169, 173)); push = math.sin(math.pi * seg(f, 163, 169)); o = math.sin(math.pi * seg(f, 157, 162))
    Pr['arms'][-1] = mixP(g, RR.default_arm(-1), reach('granny', dict(hip_dy=0.0), ang, -1, 0.0, 1.86 + 0.05 * push, 0.16, 0.16)); Pr['over'] = (-1,) if g > 0.25 else (); Pr['lean_side'] += 3 * o - 2 * push; Pr['hip_dy'] = 0.03 * o + 0.05 * math.sin(math.pi * seg(f, 173, 181)); Pr['head_dy'] -= 0.03 * push
    e = 'lookl' if f < 153 else (ex_blink(f, 153, 'lookl', 'deadpan') if f < 166 else (ex_blink(f, 166, 'deadpan', 'smug') if f < 174 else 'angry'))
    return 'granny', (GX1, -0.46, 0.165), ang % 360, Pr, e


def granny(f, cam):
    if f < 75: return None
    k = 'granny'; D = DM[k]; stride = 1.12 * D * 0.98 / 16; f1 = 118; x = GX1 + max(0, f1 - f) * stride; ang = 312; e = 'deadpan'
    if f < f1:
        p = ((f - f1) % 16) / 16; Pr = RR.walk(p); Pr['lean'] = 5; Pr['hip_dy'] = -0.05 * abs(math.sin(2 * math.pi * p)) + 0.03; Pr['lean_side'] = 2.5 * math.sin(2 * math.pi * p)
        Pr['arms'] = {s: [(s * 0.26, 0.34, v[0][2] * 1.2), (s * 0.28, 0.66, v[1][2] * 1.15)] for s, v in Pr['arms'].items()}
    else:
        Pr = dict(RR.idle(f / 48)); st = E_(f, f1, f1 + 5); Pr['hip_dy'] = 0.05 * math.sin(math.pi * seg(f, f1, f1 + 7))
        hp = E_(f, f1 + 4, f1 + 10); Pr['arms'][1] = mixP(hp, RR.default_arm(1), [(0.40, 0.20, -0.04), (0.18, 0.46, 0.04)])           # hand on hip
        ang = 312 + 0 * st; e = 'lookl' if f < 132 else ex_blink(f, 132, 'lookl', 'deadpan'); Pr['hat_tilt'] = 0; nod = math.sin(math.pi * seg(f, 122, 130)); Pr['head_dy'] = 0.05 * nod; Pr['lean_side'] = -5 * nod
    if f >= 150:
        a = E_(f, 150, 159); xk = E_(f, 160, 163); rec = E_(f, 168, 176); ang = lerp(312, 306, E_(f, 150, 155)); w = a * (1 - xk)
        Pr = dict(RR.idle(f / 48)); Pr['lean_side'] = 15 * w - 10 * xk * (1 - rec) + 1.5 * math.sin(f * 1.9) * (a > 0.9 and xk == 0); Pr['hip_dy'] = 0.07 * w + 0.02 * xk * (1 - rec); Pr['breathe'] = 0
        kick = [(0.0, 0.16, 0.42), (0.0, 0.26, 0.92)]; back = [(0.0, 0.50, -0.20), (0.0, 0.66, -0.56)]; stand = RR.default_leg(-1)
        leg = mixP(a, stand, back); leg = mixP(xk, leg, kick) if f >= 160 else leg; leg = mixP(rec, leg, stand); Pr['legs'] = {-1: leg, 1: [(0.03, 0.5 - 0.1 * w, 0.02 + 0.14 * w), (0.02, 1.0 - Pr['hip_dy'] / 0.74, 0.0)]}
        u = max(a * (1 - rec), 0); Pr['arms'] = {1: mixP(u, [(0.40, 0.20, -0.04), (0.18, 0.46, 0.04)], [(0.34, 0.12, -0.12), (0.60, -0.02 - 0.12 * xk, -0.16)]), -1: mixP(u, RR.default_arm(-1), [(-0.34, 0.14, 0.14), (-0.62, 0.02 + 0.10 * xk, 0.18)])}
        e = 'angry' if f < 170 else ('lookl' if f < 180 else 'closed')
        if f >= 172: Pr['hip_dy'] += 0.05 * math.sin(math.pi * seg(f, 172, 180))
        d = E_(f, 180, 185) * (1 - E_(f, 203, 208)); cl = abs(math.sin((f - 185) * math.pi / 8)) if 185 <= f <= 203 else 1                # dusts her hands off, 2 claps, like "easy"
        for s in (1, -1): Pr['arms'][s] = mixP(d, Pr['arms'][s], [(s * 0.32, 0.26, 0.22), (s * 0.02 * -1 + s * 0.11 * cl - s * 0.20, 0.34 + 0.05 * s * (1 - cl), 0.42)])
        hh = E_(f, 205, 211); Pr['arms'][1] = mixP(hh, Pr['arms'][1], [(0.42, 0.20, -0.02), (0.18, 0.46, 0.04)])
        if f >= 176: ang = 306 + 36 * E_(f, 176, 183)
        if f >= 192: Pr['air'] = 0.07 * math.sin(math.pi * seg(f, 194, 201))
        if f >= 205: e = ex_blink(f, 205, 'closed', 'smug'); Pr['lean_side'] = 3.5 * E_(f, 207, 213)
    return k, (x, -0.46, 0.165), ang % 360, Pr, e


def ex_blink(f, f0, old, new): return blink(f, f0, old, new)


def tube(f, cam):                                                                   # the thin neighbour by his fence: listens, giggles, then the big shock
    k = 'tube'; Pr = dict(RR.idle((f + 20) / 44)); P_ = (-0.93, 1.48, 0.03); ang = 22; e = 'deadpan'
    if f < 75:
        nod = math.sin(f * 0.30); Pr['lean_side'] = 2 * nod; Pr['arms'][1] = [(0.36, 0.22, 0.0), (0.16, 0.48, 0.06)]; e = 'smug'
    elif f < 173:
        l = E_(f, 114, 119); r = math.sin(f * 2 * math.pi / 15); Pr['lean_side'] = 5 * r * l; Pr['hip_dy'] = 0.03 * abs(r) * l; Pr['arms'][-1] = mixP(l, RR.default_arm(-1), [(-0.28, 0.05, 0.3), (0.02, -0.18, 0.34)]); e = ex_blink(f, 113, 'smug', 'happy') if f > 112 else 'smug'
    else:
        q = f - 173; j = RR.aoxs(q, 0, 4, 2, 6, 0, 0.3); th = f - 196; Pr['air'] = 0.16 * math.sin(math.pi * seg(q, 0, 9)) + (0.12 * math.sin(math.pi * seg(th, 0, 8)) if th > 0 else 0); up = E_(q, 1, 5); Pr['lean_side'] = 7 * j
        Pr['arms'] = {s: mixP(up, RR.default_arm(s), [(s * 0.34, 0.0, 0.08), (s * 0.30, -0.44, 0.16)]) for s in (1, -1)}; e = 'shocked'
    return k, P_, ang, Pr, e


def carrot(f, leaf, lean):
    """-> x, z of the crown base, tilt, squash, leaf bend, leaf droop phase"""
    if f < 163: return 0.0, 0.12, lean, 1.0, leaf
    if f < 166: k = (f - 162) / 3; return -0.03 * k, 0.12 - 0.05 * k, -7 * k, 1 - 0.10 * k, 9 * k                                    # pushed by the foot, squashes
    if f < 192: t = seg(f, 166, 192); h = 4 * t * (1 - t); G['cy'] = 0.45 * h; return -0.03 * (1 - t) - 0.30 * h, lerp(0.12, 1.16, t) + 1.30 * h, -7 * (1 - t) + 360 * ease(t) - 360 * (t >= 1), 1 + 0.10 * math.sin(math.pi * min(1, t * 3)) * (t < 0.34), 12 * math.sin(f * 0.8)
    q = f - 192; b = math.exp(-q / 6.0) * math.cos(q * 0.75); return 0.0, 1.16 - 0.07 * E_(q, 0, 2), 6.5 * b * (q > 0), 1 - 0.09 * math.exp(-q / 3.0) * math.cos(q * 0.9), -16 * b + (4.0 * math.exp(-(f - 204) / 4) * math.cos((f - 204) * 0.9) if f >= 204 else 0)


def camera(f):
    if f < 75: k = seg(f, 0, 74); k = 0.35 * k + 0.65 * ease(k); return V((0.75, -3.75, 0.72)).lerp(V((-0.28, -3.48, 0.66)), k), V((-0.70, -0.4, 1.16)).lerp(V((-0.90, -0.4, 1.18)), k), 27, lerp(-2.0, 1.0, k)
    if f < 140: A = [(75, (-1.62, -2.95, 0.74), (-1.00, -0.4, 1.20), 27, -1.8), (98, (-0.95, -3.62, 0.70), (-0.62, -0.4, 1.14), 27, -0.8), (118, (-0.05, -4.50, 0.66), (-0.31, -0.4, 1.10), 27, 0.6), (140, (0.22, -4.06, 0.68), (-0.30, -0.4, 1.12), 27, 1.0)]
    elif f < 200: A = [(140, (1.30, -2.95, 0.66), (0.42, -0.4, 0.96), 27, 1.4), (172, (1.12, -2.68, 0.58), (0.43, -0.4, 0.93), 27, 0.2), (200, (0.90, -2.70, 0.50), (0.37, -0.4, 0.90), 27, -1.2)]
    else: A = [(200, (0.36, -3.90, 0.48), (-0.23, -0.4, 1.18), 27, 1.2), (220, (0.16, -4.15, 0.56), (-0.20, -0.4, 1.50), 26, 0.2), (240, (0.00, -4.24, 0.64), (-0.25, -0.4, 1.36), 27, -0.4), (275, (-0.16, -4.04, 0.74), (-0.29, -0.4, 1.24), 27, -0.9)]
    i = max(0, min(len(A) - 2, next((j for j in range(len(A) - 1) if f < A[j + 1][0]), len(A) - 2))); a, b = A[i], A[i + 1]; pa, nb = A[max(0, i - 1)], A[min(len(A) - 1, i + 2)]; t = seg(f, a[0], b[0]); dt = b[0] - a[0]
    def he(p0, p1, p2, p3):                                                          # Hermite with slopes from the neighbours: no jump and no stop between keys
        m1 = (p2 - p0) / max(1, b[0] - pa[0]) * dt * (0.75 if i else 0.6); m2 = (p3 - p1) / max(1, nb[0] - a[0]) * dt * 0.75
        return (2 * t ** 3 - 3 * t * t + 1) * p1 + (t ** 3 - 2 * t * t + t) * m1 + (-2 * t ** 3 + 3 * t * t) * p2 + (t ** 3 - t * t) * m2
    v = lambda n: V([he(*[q[n][c] for q in (pa, a, b, nb)]) for c in range(3)]); return v(1), v(2), he(*[q[3] for q in (pa, a, b, nb)]), he(*[q[4] for q in (pa, a, b, nb)])


def apply(sc, f):
    cam, tgt, lens, roll = camera(f); c = G['cam']; c.location = cam; q = (tgt - cam).to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(roll)); c.data.lens = lens
    solo = 140 <= f < 200; F0 = f; f = f if f < 140 else (f - 36 if f >= 186 else 140)       # story time for the kick part
    kf, Pf, af, Prf, ef, leaf, cl = farmer(F0 if solo else f, cam, solo); act = [(kf, Pf, af, Prf, ef)]; g = granny_solo(F0, cam) if 140 <= F0 < 186 else granny(f, cam); t = tube(139 + (F0 - 139) % 15 if solo else f, cam); act += ([g] if g else []) + [t]
    if solo: act = [g]                                                              # granny's close shot: the others stand outside the frame
    R_ = []
    for k, P_, ang, Pr, e in act:
        Pr = {a: b for a, b in Pr.items()}; kk = k if k != 'farmer0' else 'farmer'
        R_.append(B5.R(k, P_, 0, Pr, e, h=H[kk])); R_[-1]['pose']['rig'].pop('yaw'); R_[-1]['pose']['rig']['ang'] = round(ang / 2) * 2 % 360
        h = H[kk]; R_[-1]['h'] = h * B5.CROP / B5.CHAR_PX; R_[-1]['P'] = (P_[0], P_[1], P_[2] - 0.07 * B5.D_OUT / B5.CHAR_PX * h); R_[-1]['rot'] = 0.0
    B5._old_place(R_, tuple(cam))
    x, z, tl, sq, lb = carrot(f, leaf, cl); r = G['carrot']; r.location = (x, 0.05 + (G.get('cy', 0) if 166 <= f < 192 else 0), z); r.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); r.rotation_euler = (0, math.radians(tl), 0); G['leaves'].rotation_euler = (0, math.radians(lb), 0)
    for o in G['hole']: o.hide_render = not (166 <= f)
    for o, (vx, vy, vz, a) in zip(G['clods'], G['cl']):
        t_ = (f - 165) / 30; zz = 0.2 + vz * t_ - 4.9 * t_ * t_
        o.location = (vx * 1.1 * t_ + vx * 0.3, 0.05 + vy * 0.8 * t_ + vy * 0.2, max(0.03, zz)) if t_ > 0 else (0, 0, -5)
        if t_ > 0 and zz < 0.03: ti = (vz + math.sqrt(vz * vz + 4 * 4.9 * 0.17)) / 9.8; o.location = (vx * 1.1 * ti + vx * 0.3, 0.05 + vy * 0.8 * ti + vy * 0.2, 0.05)
        o.rotation_euler = (a + 9 * min(t_, 0.9), a * 2 + 7 * min(t_, 0.9), 0)
    hc = G['hatc']; hc.hide_render = f < 170
    if f >= 170:                                                                    # the hat pops off, turns once in the air and lands on the carrot
        D = DM['farmer']; hz = 0.165 + (0.78 - heady('farmer') - G['hat']['cy']) * D; p0 = V((-1.10, -0.50, hz)); land = V((0.0, -0.66, 1.09 + 0.34 + 0.74)); t_ = seg(f, 170, 204); p = p0.lerp(land, t_ if t_ < 1 else 1); p.z += 4 * t_ * (1 - t_) * 0.62
        if f >= 204: b = math.exp(-(f - 204) / 4) * math.cos((f - 204) * 0.9); p.z -= 0.05 * b; ro = 7 * b - 6
        else: ro = lerp(-4, 354, ease(t_))
        d = cam - p; hc.location = p; s = D; hc.scale = (G['hat']['w'] * s, 1, G['hat']['h'] * s); hc.rotation_euler = (0, math.radians(ro), math.atan2(d.y, d.x) + math.pi / 2)


def opt(n, d): return A_[A_.index(n) + 1] if n in A_ else d
if __name__ == '__main__':
    import time
    fr = [int(v) for v in opt('--frames', '').split(',') if v] or list(range(int(A_[A_.index('--range') + 1]), int(A_[A_.index('--range') + 2])))
    t0 = time.time(); sc = build(); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, '%04d.png' % f)
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

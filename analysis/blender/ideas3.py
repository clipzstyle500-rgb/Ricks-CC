#!/usr/bin/env python3
"""Three idea pictures: python ideas3.py desert|sea|sweater OUT.png [--scale 40] [--samples 16] [--exp 0]"""
import sys, os, math, random
ARG = sys.argv[1:]; WHICH, OUTP = ARG[0], os.path.abspath(ARG[1]); sys.argv = ['x']
import night_soup as N, garden_test as T, bpy, numpy as np
from mathutils import Vector as V
from garden_test import mesh, dup, paint, P, cottage, box, flat, reach, mixP, B4, BS, BM, B5, RR, RS, RD, G
from night_soup import lathe, light, acard
opt = lambda n, d: ARG[ARG.index(n) + 1] if n in ARG else d
R = random.Random(5); S1 = (1, -1)
E = RD.EXPR; E['hot'] = dict(E['pain'], eyes='half', tilt=-0.4, mouth='tongue'); E['proud'] = dict(eyes='happy', brow=0.0, tilt=0.0, mouth='grin')


def sweep(name, pts, r, mat, K=24, ribs=0, rd=0.0, cap=True):
    """Tube along a path; r = number or function of t (0..1); ribs = grooves round it."""
    pts = [V(p) for p in pts]; n = len(pts); v, f = [], []; up = V((0.13, 0.97, 0.2)).normalized()
    for i, p in enumerate(pts):
        d = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); a = d.cross(up).normalized(); b = d.cross(a); rr = r(i / (n - 1)) if callable(r) else r
        v += [p + (a * math.cos(q) + b * math.sin(q)) * rr * (1 + rd * math.cos(ribs * q)) for q in [2 * math.pi * k / K for k in range(K)]]
    f = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)]
    if cap: f += [tuple(range(K - 1, -1, -1)), tuple(range((n - 1) * K, n * K))]
    return mesh(name, v, f, mat, True)


def bez(a, b, c, n=24): a, b, c = V(a), V(b), V(c); return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in [i / n for i in range(n + 1)]]
def ball(loc, r, mat, s=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc); o = bpy.context.object; o.scale = s; o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def grid(name, x0, x1, y0, y1, nx, ny, fz, mat):
    v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    return mesh(name, [(x, y, fz(x, y)) for x, y in v], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], mat, True)
def cloud(x, y, z, s, mat):
    for k in range(9): q = (k - 4) / 4; ball((x + q * 2.1 * s, y + R.uniform(-.4, .4) * s, z + R.uniform(0, .35) * s * (1 - q * q)), s * (0.55 + 0.6 * (1 - q * q)) * R.uniform(.85, 1.1), mat, (1.25, 1, 0.8), 24)


ACT = []
def add(k, h, x, y, z, ang, Pr, e): ACT.append((k, h, (x, y, z), ang, Pr, e)); B5.SPEC[k] = k; T.DM[k] = h / 2.69; T.H[k] = h
def shoot(sc, cam, tgt, lens, roll, focus, fstop, halo=None):
    RA = []
    for k, h, Q, ang, Pr, e in ACT:
        r = B5.R(k, Q, 0, dict(Pr, **({'halo': halo} if halo else {})), e, h=h); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = h * B5.CROP / B5.CHAR_PX; r['P'] = (Q[0], Q[1], Q[2] - 0.07 * B5.D_OUT / B5.CHAR_PX * h); r['rot'] = 0.0; RA.append(r)
    B5._old_place(RA, tuple(cam)); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.lens = lens; cd.clip_end = 900; c.location = cam
    c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(roll)); cd.dof.use_dof = True; cd.dof.focus_distance = focus; cd.dof.aperture_fstop = fstop
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1080 * k), int(1920 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 80)); y.use_denoising = True; y.max_bounces = 4; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', 0)); r.filepath = OUTP
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1080, x1 / 1080, 1 - y1 / 1920, 1 - y0 / 1920
    bpy.ops.render.render(write_still=True)
def sun(el, az, e, col, ang=1.0):
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(90 - el), 0, math.radians(az))); o = bpy.context.object; o.data.energy = e; o.data.color = col; o.data.angle = math.radians(ang)


# ================================================================ 1 desert: a snowman under a parasol
def desert(sc):
    BS.sky(sc, [(0.5, (0.86, 0.72, 0.50)), (0.56, (0.46, 0.66, 0.74)), (0.75, (0.12, 0.38, 0.66))], 0.75); sun(48, -38, 3.6, (1, 0.88, 0.68))
    sand = BS.tex_mat('sand', 'noise', (0.62, 0.33, 0.11), (0.82, 0.50, 0.20), scale=1.6, bump=0.25)
    def h(x, y):
        far = max(0, min(1, (y - 2.2) / 9)); z = far * (1.7 * math.sin(x * 0.16 + y * 0.10) + 1.3 * math.sin(x * 0.07 - y * 0.13 + 1.6) + 1.3) * (0.45 + y / 60)
        return z + 0.016 * math.sin(y * 17 + 1.6 * math.sin(x * 1.1) + 0.7 * math.sin(x * 2.7)) * max(0, 1 - max(0, y - 1) / 9)
    grid('near', -7, 7, -5, 9, 260, 420, h, sand); grid('dunes', -70, 70, 9, 130, 160, 140, h, sand)
    cac = BS.tex_mat('cac', 'noise', (0.05, 0.22, 0.08), (0.11, 0.36, 0.12), scale=5, bump=0.3); dome = lambda t: min(1, ((1 - t) / 0.13) ** 0.5) if t > 0.87 else 1.0
    for x, y, s in ((-2.35, 3.3, 1.15), (2.75, 5.2, 1.35), (-4.6, 9.5, 1.4), (5.6, 12, 1.5)):
        z = h(x, y) - 0.1; sweep('ct', [(x, y, z + s * 2.5 * i / 30) for i in range(31)], lambda t: 0.27 * s * dome(t) + 0.003, cac, 60, 12, 0.09)
        for sd, z1, l in ((-1, 1.0, 0.95), (1, 1.35, 0.75)): p = [V((x, y, z + s * z1)) + V((sd * 0.62 * s * math.sin(a), 0, 0)) for a in [i / 12 * math.pi / 2 for i in range(13)]]; p = bez((x, y, z + s * z1), (x + sd * 0.72 * s, y, z + s * (z1 - 0.05)), (x + sd * 0.68 * s, y, z + s * (z1 + l)), 26); sweep('ca', p, lambda t: 0.16 * s * dome(t) + 0.003, cac, 48, 10, 0.09)
        for k in range(5): a = k * 1.26; ball((x + 0.1 * s * math.cos(a), y - 0.03 + 0.1 * s * math.sin(a), z + s * 2.5), 0.055 * s, flat('cfl', (0.85, 0.16, 0.34), 0.6), seg=12)
    rock = P('rock', 'rock_tile_floor', 1.5, (1.0, 0.70, 0.46), 1.0)
    for x, y, s in ((-1.5, 2.3, 0.26), (3.1, 2.6, 0.42), (3.6, 2.3, 0.24), (-3.4, 5.6, 0.7)): ball((x, y, h(x, y)), s, rock, (1.3, 1, 0.7), 10)
    for x, y, s in ((-30, 118, 1.0), (30, 122, 1.35), (52, 125, 0.9)): o = lathe('mesa', [(15, 0), (11.5, 9), (9.5, 10), (9, 17), (8.4, 17.6), (0, 17.8)], rock, 18); o.location = (x, y, -1); o.scale = (s, s, s)
    for x, y, q in ((-0.98, -2.05, 0.15), (1.02, -1.75, 0.17), (1.22, -1.98, 0.11)): sweep('sc', [(x, y, q * 2.0 * i / 16 - 0.02) for i in range(17)], lambda t: q * (0.35 + 0.65 * math.sin(math.pi * min(1, t * 0.62 + 0.3))) * dome(t) + 0.002, cac, 48, 10, 0.10); ball((x, y, q * 1.98), q * 0.24, flat('cfl', (0.85, 0.16, 0.34), 0.6), seg=12)
    for x, y, s, cl in ((-9, 95, 5.0, 0), (22, 120, 7.0, 0), (-34, 130, 6.0, 0)): cloud(x, y, 44 + x * 0.15, s, flat('cl', (0.95, 0.90, 0.84), 1.0, emit=0.12))
    # ---- the snowman and his melting puddle
    sn = BS.tex_mat('snow', 'noise', (0.70, 0.80, 0.90), (0.88, 0.93, 0.97), scale=9, bump=0.25); X, Y = 0.36, 0.10; coal = flat('coal', (0.02, 0.02, 0.022), 0.5)
    ball((X, Y, 0.40), 0.56, sn, (1.06, 1.02, 0.94)); ball((X + 0.02, Y, 1.10), 0.41, sn, (1, 1, 0.95)); hx, hz = X - 0.02, 1.64; ball((hx, Y, hz), 0.31, sn)
    for sd in S1: ball((hx + sd * 0.105, Y - 0.275, hz + 0.07), 0.042, coal, seg=16)
    for k in range(6): a = math.radians(210 + k * 24); ball((hx + 0.165 * math.cos(a), Y - 0.265 - 0.0 * k, hz - 0.015 + 0.13 * math.sin(a)), 0.020, coal, seg=10)
    for k in range(3): ball((X + 0.02, Y - 0.392 + abs(k - 1) * 0.025, 1.24 - 0.15 * k), 0.034, coal, seg=12)
    sweep('nose', [(hx, Y - 0.27 - 0.36 * i / 10, hz - 0.01 + 0.02 * math.sin(i)) for i in range(11)], lambda t: 0.055 * (1 - t) + 0.006, flat('ncar', (0.88, 0.27, 0.03), 0.5), 16)
    sc_ = flat('scarf', (0.62, 0.05, 0.06), 0.85); sweep('sf', [(hx + 0.30 * math.cos(a), Y + 0.30 * math.sin(a), 1.41 + 0.02 * math.sin(3 * a)) for a in [i * 2 * math.pi / 40 for i in range(41)]], 0.075, sc_, 18, cap=False); sweep('sf2', bez((hx + 0.16, Y - 0.30, 1.40), (hx + 0.27, Y - 0.48, 1.25), (hx + 0.22, Y - 0.45, 0.93)), 0.068, sc_, 12)
    wd = flat('stick', (0.16, 0.08, 0.04), 0.8)
    for sd, p in ((1, ((0.36, 1.2), (0.62, 1.32), (0.92, 1.58))), (-1, ((-0.36, 1.2), (-0.55, 1.25), (-0.74, 1.08)))):
        sweep('arm', [(X + a, Y - 0.05, z) for a, z in p], 0.022, wd, 10); e = p[-1]
        for d in ((0.10 * sd, 0.09), (0.14 * sd, 0.0), (0.02, 0.13)): sweep('fg', [(X + e[0], Y - 0.05, e[1]), (X + e[0] + d[0], Y - 0.05, e[1] + d[1])], 0.013, wd, 8)
    wat = flat('puddle', (0.13, 0.22, 0.24), 0.02)
    for dx, dy, a_, b_ in ((0, -0.18, 0.88, 0.56), (0.62, -0.42, 0.40, 0.24), (-0.52, -0.46, 0.34, 0.20)): ball((X + dx, Y + dy, 0.012), 1.0, wat, (a_, b_, 0.034), 48)
    # ---- parasol over him, held by the man
    top = V((0.10, -0.10, 2.62)); cols = [flat('pa%d' % i, c, 0.7) for i, c in enumerate(((0.75, 0.10, 0.08), (0.86, 0.78, 0.62)))]; Kp = 80
    for i in range(10):
        v, f = [], []
        for a in range(9):
            q = 2 * math.pi * (i + a / 8) / 10
            for t in range(9): rr = 1.12 * t / 8; dr = 0.46 * (t / 8) ** 2 + 0.05 * math.sin(math.pi * a / 8) * (t / 8) ** 3 * -1; p = V((rr * math.cos(q), rr * math.sin(q), -dr)); v.append(top + V((p.x + 0.10 * p.z, p.y, p.z + 0.12 * p.x)))
        for a in range(8):
            for t in range(8): f.append((a * 9 + t, a * 9 + t + 1, (a + 1) * 9 + t + 1, (a + 1) * 9 + t))
        mesh('can', v, f, cols[i % 2], True)
    ball(top + V((0, 0, 0.05)), 0.05, wd, seg=12)
    # ---- the man: parasol in one hand, palm leaf fan in the other; the hot man
    k = 'ds_man'; hh = 1.86; mx, my = -0.62, -0.18; D = hh / 2.69; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 4; T.DM[k] = D; B5.SPEC[k] = k
    hs = (0.80, 2.02); Pr['arms'][1] = reach(k, Pr, 36, 1, hs[0], hs[1], 0.12, 0.08); hf = (-0.62, 1.25); Pr['arms'][-1] = reach(k, Pr, 36, -1, hf[0], hf[1], 0.14, 0.10); add(k, hh, mx, my, 0.0, 36, Pr, 'proud')
    hp = V((mx + hs[0] * D, my - 0.05, hs[1] * D)); sweep('pole', [hp - (top - hp) * 0.22, hp, top], 0.022, flat('pole', (0.50, 0.30, 0.14), 0.5), 12)
    fp = V((mx + hf[0] * D, my - 0.06, hf[1] * D)); gl = flat('palm', (0.16, 0.40, 0.08), 0.6)
    for i in range(9): a = math.radians(125 + (i - 4) * 17); tip = fp + V((0.62 * math.cos(a), 0, 0.12 + 0.62 * math.sin(a))); m = fp.lerp(tip, 0.5); s = V((-math.sin(a), 0, math.cos(a))) * 0.052; b0 = fp + V((0.12 * math.cos(math.radians(125)), 0, 0.12 * math.sin(math.radians(125)))); mesh('pl', [b0, m - s + V((0, -0.02, 0)), tip, m + s + V((0, 0.01, 0))], [(0, 1, 2, 3)], gl)
    sweep('ph', [fp - V((-0.06, 0, 0.09)), fp + V((-0.08, 0, 0.13))], 0.018, wd, 8)
    k = 'ds_hot'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -7; Pr['hip_dy'] = 0.05; Pr['arms'] = {1: [(0.36, 0.42, 0.04), (0.40, 0.86, 0.10)], -1: [(-0.34, 0.42, 0.06), (-0.38, 0.86, 0.14)]}; Pr['legs'] = {s: [(s * 0.06, 0.46, 0.08), (s * 0.05, 0.93, 0)] for s in S1}; add(k, 1.56, 1.32, 0.42, 0.0, 322, Pr, 'hot')
    box((-0.98, 0.55, 0.17), (0.56, 0.38, 0.34), flat('cool', (0.07, 0.30, 0.55), 0.35)); box((-0.98, 0.55, 0.37), (0.60, 0.42, 0.06), flat('cool2', (0.85, 0.85, 0.82), 0.4)); [ball((-0.98 + 0.13 * (i - 1.5), 0.50, 0.44), 0.085, sn, seg=16) for i in range(4)]
    shoot(sc, V((0.22, -4.75, 0.72)), V((0.16, 0, 1.94)), 27, -1.2, 4.6, 2.8)


# ================================================================ 2 sea: he pulled the plug
def sea(sc):
    BS.sky(sc, [(0.5, (0.98, 0.55, 0.30)), (0.54, (0.95, 0.50, 0.42)), (0.62, (0.55, 0.40, 0.60)), (0.85, (0.14, 0.22, 0.50))], 0.85); sun(17, 150, 2.4, (1, 0.62, 0.36), 2); sun(40, -30, 1.7, (1, 0.80, 0.66), 4)
    WX, WY = 0.92, 1.95
    def wz(x, y):
        r = math.hypot(x - WX, y - WY); th = math.atan2(y - WY, x - WX); fn = -1.7 / (1 + (r / 0.80) ** 2.4); sp = 0.075 * math.sin(3 * th + 5.2 * math.log(r + 0.12)) * math.exp(-((r - 1.1) / 1.5) ** 2)
        ed = max(0, min(1, (7.6 - y) / 3.5)) * max(0, min(1, (6.8 - x) / 2)) * max(0, min(1, (x + 5.8) / 2)); return ed * (fn + sp + 0.045 * math.sin(1.3 * x + 0.8 * y) * min(1, r / 3) + 0.03 * math.sin(2.9 * x - 2.2 * y + 1) * min(1, r / 3))
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.10; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
    no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5.0; no.inputs['Detail'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22; geo = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(geo.outputs['Position'], no.inputs['Vector']); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal'])
    def col(o):
        ca = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT')
        for i, v in enumerate(o.data.vertices):
            x, y = v.co.x, v.co.y; r = math.hypot(x - WX, y - WY); th = math.atan2(y - WY, x - WX); w = math.sin(3 * th + 5.2 * math.log(r + 0.12) + 0.5 * math.sin(9 * th + 7 * r)); f = max(0, min(1, (w - 0.45) / 0.5)) * math.exp(-((r - 1.15) / 1.45) ** 2); d = math.exp(-(r / 0.55) ** 2)
            c = [a * (1 - f) + b * f for a, b in zip((0.015, 0.20, 0.27), (0.80, 0.90, 0.90))]; c = [a * (1 - 0.85 * d) for a in c]; ca.data[i].color = (*c, 1)
    col(grid('s1', -6, 7, -5, 8, 620, 620, wz, m)); col(grid('s2', -160, 160, 8, 330, 90, 90, lambda x, y: 0.0, m)); [col(grid('s3', a, b, -5, 8, 30, 30, lambda x, y: 0.0, m)) for a, b in ((-60, -6), (7, 60))]
    ball((-26, 300, 13), 17, flat('sunb', (1.0, 0.62, 0.28), 1.0, emit=1.1))
    cm = flat('cl', (0.95, 0.62, 0.52), 1.0, emit=0.12)
    for x, y, z, s in ((-52, 210, 62, 8), (38, 230, 74, 10), (6, 260, 104, 8), (70, 240, 48, 9), (-85, 250, 88, 10)): cloud(x, y, z, s, cm)
    rk = P('isl', 'rock_tile_floor', 3, (0.62, 0.46, 0.42), 1.0); ball((-7.6, 26, -0.4), 3.4, rk, (1.5, 1, 0.55), 14); ball((-10.5, 27, -0.3), 2.0, rk, (1.4, 1, 0.5), 12); g_ = flat('gri', (0.10, 0.24, 0.08), 0.8); ball((-8.4, 26.5, 0.6), 2.4, g_, (1.4, 1, 0.36), 20)
    for i in range(6): o = lathe('lh', [(1.05 - 0.085 * i, 1.0 * i), (1.05 - 0.085 * (i + 1), 1.0 * (i + 1))], flat('lh%d' % (i % 2), ((0.66, 0.08, 0.07), (0.86, 0.80, 0.72))[i % 2], 0.6)); o.location = (-7.4, 25.5, 1.3)
    o = lathe('lt', [(0.85, 0), (0.85, 0.12), (0.45, 0.13), (0.45, 0.95), (0.72, 0.96), (0.0, 1.7)], flat('ltop', (0.10, 0.10, 0.13), 0.5)); o.location = (-7.4, 25.5, 7.3); o = lathe('lg', [(0.47, 0), (0.47, 0.72)], flat('lamp', (1.0, 0.75, 0.35), 0.4, emit=2.2)); o.location = (-7.4, 25.5, 7.46)
    # ---- the rowing boat
    BX, BY, L_ = -0.86, 0.0, 1.25; bz = -0.10; pl = P('plk', 'wood_planks', 0.8, (0.92, 0.50, 0.30), 0.7); rim = paint('rim', (0.70, 0.68, 0.58)); wt = lambda t: 0.56 * max(0, 1 - abs(t) ** 2.6) ** 0.75 + 0.012; zt = lambda t: bz + 0.62 + 0.26 * abs(t) ** 2.4; zb = lambda t: bz - 0.16 + 0.34 * abs(t) ** 3
    n, K = 44, 22; v = [(BX + L_ * t * (1 - 0.05 * math.sin(math.pi * k / K)), BY - wt(t) * math.cos(math.pi * k / K), zt(t) - (zt(t) - zb(t)) * math.sin(math.pi * k / K) ** 0.62) for t in [-1 + 2 * i / n for i in range(n + 1)] for k in range(K + 1)]
    hull = mesh('hull', v, [(i * (K + 1) + k, (i + 1) * (K + 1) + k, (i + 1) * (K + 1) + k + 1, i * (K + 1) + k + 1) for i in range(n) for k in range(K)], pl, True); md = hull.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.045
    st = flat('stripe', (0.62, 0.08, 0.07), 0.45)
    for s in S1: sweep('rm', [(BX + L_ * t, BY + s * wt(t), zt(t)) for t in [-1 + i / 30 for i in range(61)]], 0.036, rim, 12); sweep('st', [(BX + L_ * t * 0.993, BY + s * (wt(t) + 0.012), zt(t) - 0.13) for t in [-0.97 + 1.94 * i / 60 for i in range(61)]], 0.022, st, 10)
    # ---- fisherman, chain, THE PLUG
    k = 'sp_fisher'; hh = 1.80; fx, fy, fz = -0.50, -0.06, 0.02; D = hh / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -9; Pr['hip_dy'] = 0.04
    hd = (1.30, 2.32); Pr['arms'] = {1: reach(k, Pr, 40, 1, hd[0], hd[1], 0.06, 0.05), -1: reach(k, Pr, 40, -1, hd[0] - 0.16, hd[1] - 0.10, 0.20, 0.0)}; add(k, hh, fx, fy, fz, 40, Pr, 'shocked')
    a = V((fx + hd[0] * D, fy - 0.05, fz + hd[1] * D)); ch = flat('chain', (0.74, 0.60, 0.34), 0.22, metal=1.0); PZ = 0.80; ln = 9; px = a.x + 0.02
    for i in range(ln):
        z = a.z + 0.05 - (a.z + 0.05 - (PZ + 0.40)) * (i + 0.5) / ln; bpy.ops.mesh.primitive_torus_add(major_radius=0.052, minor_radius=0.013, location=(px, fy - 0.08, z), rotation=(math.pi / 2, 0, (i % 2) * math.pi / 2)); o = bpy.context.object; o.scale = (0.78, 1.25, 1); o.data.materials.append(ch)
    rub = flat('rubber', (0.045, 0.045, 0.055), 0.32); o = lathe('plug', [(0, 0), (0.27, 0), (0.31, 0.03), (0.36, 0.22), (0.37, 0.235), (0.45, 0.24), (0.47, 0.27), (0.45, 0.31), (0.20, 0.335), (0, 0.34)], rub, 56); o.location = (px, fy - 0.08, PZ); o.rotation_euler = (math.radians(14), math.radians(-7), 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.065, minor_radius=0.017, location=(px + 0.01, fy - 0.03, PZ + 0.37), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(ch)
    dr = flat('drop', (0.35, 0.62, 0.72), 0.05)
    for i in range(16): ball((px + R.uniform(-.38, .38), fy - 0.1 + R.uniform(-.25, .2), R.uniform(0.10, PZ - 0.03)), R.uniform(0.012, 0.026), dr, (0.8, 0.8, 1.6), 10)
    k = 'sp_kid'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -4; Pr['arms'] = {1: [(0.36, 0.0, 0.10), (0.30, -0.44, 0.18)], -1: [(-0.36, 0.0, 0.08), (-0.30, -0.44, 0.16)]}; add(k, 1.22, -1.40, 0.06, 0.12, 34, Pr, 'shocked')
    # ---- surprised fish thrown out by the whirl, one oar
    of, wf, bk = flat('fo', (0.90, 0.30, 0.05), 0.35), flat('fw', (0.9, 0.88, 0.8), 0.4), flat('fb', (0.02, 0.02, 0.03), 0.3)
    for x, y, z, s, a_ in ((1.38, 0.9, 0.62, 1.0, 35), (1.30, 1.7, 1.25, 1.1, -30), (0.98, 2.2, 1.75, 1.0, 80), (1.75, 2.3, 1.62, 0.85, 20)):
        e = bpy.data.objects.new('fish', None); bpy.context.collection.objects.link(e); q = [ball((0, 0, 0), 0.15, of, (1.45, 0.6, 1.0), 24), mesh('tl', [(-0.17, 0, 0), (-0.36, 0, 0.13), (-0.31, 0, 0), (-0.36, 0, -0.13)], [(0, 1, 2, 3)], of), mesh('fn', [(-0.08, 0, 0.13), (0.08, 0, 0.13), (-0.10, 0, 0.24)], [(0, 1, 2)], of), ball((0.115, -0.070, 0.035), 0.045, wf, seg=16), ball((0.125, -0.108, 0.035), 0.022, bk, seg=12), ball((0.205, -0.03, -0.03), 0.022, bk, seg=10)]
        for c in q: c.parent = e
        e.location = (x, y, z); e.scale = (s,) * 3; e.rotation_euler = (0, math.radians(-a_), 0)
        for j in range(4): ball((x + R.uniform(-.22, .22), y, z - R.uniform(.2, .5)), R.uniform(.012, .025), dr, seg=8)
    ye, og = flat('duck', (0.95, 0.66, 0.06), 0.3), flat('beak', (0.90, 0.28, 0.04), 0.4); dx, dy = 0.62, -1.55; ball((dx, dy, 0.10), 0.17, ye, (1.3, 0.95, 0.78)); ball((dx + 0.13, dy, 0.30), 0.105, ye); o = ball((dx - 0.20, dy, 0.18), 0.07, ye, (1.3, 0.8, 0.7)); o = ball((dx + 0.24, dy - 0.02, 0.285), 0.045, og, (1.35, 0.9, 0.45)); ball((dx + 0.175, dy - 0.085, 0.335), 0.018, bk, seg=12); ball((dx - 0.03, dy - 0.14, 0.13), 0.095, ye, (1.2, 0.4, 0.65))
    sweep('oar', [(-1.35, -0.40, 0.66), (-0.05, -0.92, 0.14)], 0.022, rim, 10); o = ball((0.02, -0.945, 0.115), 0.13, rim, (1.5, 0.75, 0.16), 20); o.rotation_euler = (0, 0.28, -0.25)
    shoot(sc, V((0.02, -4.95, 2.75)), V((-0.02, 0, 1.10)), 26, 1.6, 5.2, 3.2)


# ================================================================ 3 a sweater for the house
def knit(name, base, pats, st=0.085):
    """Knitted wool: V stitches with a coloured pattern, as one repeating picture (24 x 40 stitches)."""
    import cv2; nx, nz = 24, 40; s = 26; A = np.zeros((nz * s, nx * s, 3), np.float32); H = np.zeros((nz * s, nx * s), np.float32); y, x = np.mgrid[0:s, 0:s] / s
    hgt = np.zeros((s, s), np.float32)
    for sd in (-1, 1):
        for sh in (-1, 0, 1): u = (x - 0.5) * sd - 0.25; w = (y + sh - 0.5) + 0.0; c, si = math.cos(0.50), math.sin(0.50); a = u * c - w * si * 1.0; b = u * si + w * c; hgt = np.maximum(hgt, np.clip(1 - (a / 0.215) ** 2 - (b / 0.66) ** 2, 0, 1) ** 0.5)
    for j in range(nz):
        for i in range(nx): c = np.array(pats(i, j)); A[j * s:(j + 1) * s, i * s:(i + 1) * s] = c * (0.50 + 0.55 * hgt[..., None]); H[j * s:(j + 1) * s, i * s:(i + 1) * s] = hgt
    p, q = [os.path.join(T.OUT, f'{name}_{t}.png') for t in ('c', 'h')]; cv2.imwrite(p, (np.clip(A, 0, 1)[..., ::-1] * 255).astype(np.uint8)); cv2.imwrite(q, (H * 255).astype(np.uint8))
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = 0.95; ge = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (nx * st), 1 / (nx * st), 1 / (nz * st)); nt.links.new(ge.outputs['Position'], mp.inputs['Vector']); T_ = []
    for f, nc in ((p, 0), (q, 1)):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); t.projection = 'BOX'; t.projection_blend = 0.1; nt.links.new(mp.outputs[0], t.inputs['Vector']); T_.append(t)
        if nc: t.image.colorspace_settings.name = 'Non-Color'
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.03; nt.links.new(T_[1].outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal']); nt.links.new(T_[0].outputs[0], bs.inputs['Base Color']); return m


def sweater(sc):
    BS.sky(sc, [(0.5, (0.86, 0.80, 0.78)), (0.58, (0.52, 0.68, 0.84)), (0.80, (0.20, 0.42, 0.72))], 0.72); sun(28, -48, 3.3, (1, 0.82, 0.62), 1.5)
    sn = BS.tex_mat('snow', 'noise', (0.66, 0.74, 0.86), (0.82, 0.86, 0.92), scale=3, bump=0.18); hz = lambda x, y: 0.05 * math.sin(x * 1.1 + 0.5) * math.sin(y * 0.8) + 0.5 * max(0, min(1, (y - 9) / 14)) * (1.6 + math.sin(x * 0.2)); grid('gr', -40, 40, -6, 70, 200, 200, hz, sn)
    RED, CR, GN = (0.80, 0.16, 0.13), (0.96, 0.89, 0.74), (0.20, 0.52, 0.44)
    def pat(i, j):
        r = j % 40; k = i % 8; tri = min(k, 8 - k)
        if r in (0, 1, 20, 21): return CR
        if 3 <= r <= 7: return CR if abs(tri - (r - 3)) < 1 else RED
        if 9 <= r <= 17: d = abs((i % 12) - 6) + abs(r - 13); return CR if d <= 4 and d not in (2,) else GN
        if 23 <= r <= 27: return CR if tri == 27 - r or tri == 26 - r else RED
        if 30 <= r <= 31 or 36 <= r <= 37: return GN
        return CR if r in (33, 34) and i % 2 else RED
    kn = knit('kn', RED, pat); rb = knit('rb', CR, lambda i, j: CR if i % 2 else tuple(c * 0.72 for c in CR)); lit = flat('win', (1.0, 0.62, 0.24), 0.3, emit=0.7); tr = flat('trm', (0.66, 0.62, 0.54), 0.6); cx, cy, w, h_ = 0.12, 6.6, 5.0, 2.9; y0 = cy - 2.0
    cottage(cx, cy, w, 4.0, h_, kn, sn, tr, paint('sh', (0.09, 0.26, 0.30)), paint('dr', (0.10, 0.34, 0.36)), lit); rh = w * 0.42
    [box((cx + s * (w / 4 + 0.36), cy, 0.44), (w / 2 - 0.60, 4.14, 0.46), rb) for s in S1]; a = math.atan2(rh, w / 2); L = math.hypot(w / 2, rh)                                  # ribbed hem and ribbed neck band under the roof
    for s in S1: o = box((cx + s * w / 4, y0 - 0.06 + 0.006 * s, h_ + rh / 2 - 0.24), (L, 0.10, 0.30), rb); o.rotation_euler.y = s * a
    for s in S1: o = box((cx + s * (w / 4 + 0.16), cy - 0.02 + 0.012 * s, h_ + rh / 2 + 0.14), (L + 0.62, 4.95, 0.24), sn); o.rotation_euler.y = s * a
    box((cx, y0 - 0.48, h_ + rh - 0.02), (0.44, 0.08, 0.34), tr)
    ball((cx, cy - 0.02, h_ + rh + 0.10), 0.30, sn, (1.15, 8.35, 0.62), 24)
    for i in range(26): t = i / 25; s = -1 if t < 0.5 else 1; u = abs(t - 0.5) * 2; x = cx + s * u * (w / 2 + 0.42); z = h_ + rh * (1 - u * (1 + 0.42 / (w / 2))) - 0.02; l = R.uniform(0.10, 0.34); sweep('ic', [(x, y0 - 0.44, z), (x, y0 - 0.44, z - l)], lambda q: 0.032 * (1 - q) + 0.002, flat('ice', (0.62, 0.80, 0.92), 0.08), 10)
    for s in S1:                                                                                                                      # two sleeves hanging from the walls
        x0 = cx + s * (w / 2 - 0.1); p = bez((x0, y0 + 0.45, 2.35), (x0 + s * 1.05, y0 + 0.20, 2.42), (x0 + s * 0.98, y0 - 0.05, 0.95), 30); sweep('slv', p, lambda t: 0.44 - 0.12 * t, kn, 40); d = p[-1] - p[-3]; sweep('cuf', [p[-1] - d * 0.4, p[-1] + d.normalized() * 0.24], 0.355, rb, 40)
    o = lathe('smk', [(0.24, 0), (0.24, 0.1)], sn); o.location = (0, 0, -9); st = N.steam_png(); acard(st, (cx + w * 0.27, cy + 0.1, h_ + rh * 0.95 + 0.7), 1.5, 3.0, V((0, -5, 1)), 0.9)
    # ---- giant wool balls, yarn, granny knitting, the freezing neighbour
    def yarn(x, y, r, c):
        m = flat('yn%.2f' % x, c, 0.95); m2 = flat('yd%.2f' % x, tuple(v * 0.55 for v in c), 0.95); z = r * 0.95 + 0.0; ball((x, y, z), r * 0.965, m2)
        for g_ in range(6):
            ax = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized(); qt = ax.to_track_quat('Z', 'Y')
            for j in range(-5, 6): t = j * 0.105; rr = math.sqrt(max(0.05, 1 - t * t)) * r * 0.985; pts = [V((x, y, z)) + qt @ V((rr * math.cos(b), rr * math.sin(b), t * r)) for b in [k * 2 * math.pi / 48 for k in range(49)]]; sweep('w', pts, 0.036 * r / 0.5, m, 8, cap=False)
        return m
    ym = yarn(-1.42, 0.75, 0.52, (0.72, 0.09, 0.08)); yarn(-0.92, 1.45, 0.36, (0.12, 0.42, 0.35)); yarn(1.42, -0.75, 0.24, (0.88, 0.76, 0.54)); yarn(0.42, -1.75, 0.15, (0.12, 0.42, 0.35))
    k = 'sw_granny'; hh = 1.62; gx, gy = -0.52, -0.30; D = hh / 2.69; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -3; ha, hb = (0.70, 1.16), (-0.54, 1.16); Pr['arms'] = {1: reach(k, Pr, 24, 1, ha[0], ha[1], 0.26, 0.16), -1: reach(k, Pr, 24, -1, hb[0], hb[1], 0.26, 0.16)}; add(k, hh, gx, gy, 0.03, 24, Pr, 'proud')
    pa, pb = [V((gx + q[0] * D, gy - 0.07, 0.03 + q[1] * D)) for q in (ha, hb)]; nd = flat('nd', (0.80, 0.56, 0.20), 0.3, metal=0.6)
    for p, s in ((pa, 1), (pb, -1)): d = V((-s * 0.86, 0, 0.50)).normalized(); sweep('ndl', [p - d * 0.13, p + d * 0.44], 0.019, nd, 10); ball(p - d * 0.14, 0.036, ym, seg=16)
    mid = (pa + pb) / 2; v, f = [], []; nX, nZ = 14, 18
    for j in range(nZ + 1):
        for i in range(nX + 1): v.append((mid.x + (i / nX - 0.5) * 0.44, gy - 0.10 - 0.04 * math.sin(i * 0.9) * j / nZ, mid.z + 0.19 - 0.46 * j / nZ))
    mesh('piece', v, [(j * (nX + 1) + i, j * (nX + 1) + i + 1, (j + 1) * (nX + 1) + i + 1, (j + 1) * (nX + 1) + i) for j in range(nZ) for i in range(nX)], knit('kp', RED, lambda i, j: (CR if (j // 3) % 2 else RED), 0.040), True)
    sweep('ln', bez((mid.x - 0.22, gy - 0.10, mid.z - 0.25), (-0.86, gy - 0.05, -0.12), (-1.22, 0.24, 0.30), 40), 0.013, ym, 8)
    k = 'sw_cold'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 4; Pr['hip_dy'] = 0.05; Pr['arms'] = {1: [(0.30, 0.34, 0.24), (-0.20, 0.36, 0.42)], -1: [(-0.30, 0.30, 0.24), (0.18, 0.28, 0.44)]}; Pr['legs'] = {s: [(-s * 0.07, 0.48, 0.06), (s * 0.03, 0.95, 0)] for s in S1}; add(k, 1.90, 0.98, 0.10, 0.03, 330, Pr, 'scared')
    fw = flat('fc', (0.50, 0.36, 0.24), 0.8); 
    for i in range(-24, 25):
        x = i * 0.24
        if -0.75 < x - cx < 0.75: continue
        box((x, 3.3, 0.36), (0.13, 0.04, 0.72), fw); ball((x, 3.3, 0.74), 0.085, sn, (1, 0.7, 0.6), 12)
    for x0, x1 in ((-5.9, cx - 0.8), (cx + 0.8, 5.9)): [box(((x0 + x1) / 2, 3.34, z), (x1 - x0, 0.04, 0.07), fw) for z in (0.25, 0.55)]
    pg = BS.tex_mat('pine', 'noise', (0.03, 0.13, 0.08), (0.07, 0.24, 0.13), scale=8, bump=0.6)
    for x, y, s in ((-4.7, 9.6, 1.7), (4.9, 9.9, 1.8), (-7.6, 10, 2.0), (8.2, 11, 2.1), (-3.6, 13, 2.1), (4.2, 14, 2.2), (0.4, 16, 2.4), (-10.5, 15, 2.6), (11.5, 16, 2.6)):
        z = hz(x, y); sweep('tr', [(x, y, z), (x, y, z + s)], 0.13 * s, flat('trk', (0.16, 0.09, 0.05), 0.9), 10)
        for j in range(5): r = s * (1.05 - 0.19 * j); zz = z + s * (0.42 + 0.48 * j); o = lathe('pn', [(r, 0), (r * 0.30, s * 0.55), (0.01, s * 0.85)], pg, 22); o.location = (x, y, zz); o = lathe('ps', [(r * 0.80, s * 0.17), (r * 0.32, s * 0.575), (0.01, s * 0.90)], sn, 22); o.location = (x, y, zz)
    fl = flat('flk', (0.95, 0.96, 1.0), 1.0, emit=0.4); q0 = ball((0, 0, -30), 1.0, fl, seg=8)
    for i in range(170): yy = R.uniform(-3.4, 4); dup(q0, (R.uniform(-3, 3) * (0.35 + (yy + 4.5) / 6), yy, R.uniform(0.1, 5.2)), 0, R.uniform(0.009, 0.022))
    shoot(sc, V((0.14, -4.80, 0.80)), V((0.08, 0, 1.98)), 27, -1.4, 4.6, 2.6)


if __name__ == "__main__":
    sc, M = BS.new_scene(); dict(desert=desert, sea=sea, sweater=sweater)[WHICH](sc)

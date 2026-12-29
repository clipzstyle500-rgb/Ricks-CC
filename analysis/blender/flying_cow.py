#!/usr/bin/env python3
"""New story picture: the airline said no cows, so a farmer built his own plane from a bicycle, planks and old cloth - and flies his cow next to the big airliner.
python flying_cow.py OUT.png [--scale 50] [--samples 24]
Cow: "Dairy Cow" by cloud w (Sketchfab 6bd39061bfa54659a97aa138226db29f, CC Attribution). Airliner: "Boeing787" by manilov.ap (Sketchfab b6984cf34f894d3d9ca3b696dca1c77a, CC Attribution), letters and logo painted over."""
import sys, os
import train_breakfast as TB
from train_breakfast import *
q = random.Random(23); GZ = -120.0
RS.S['fc_man'] = dict(B_, main=(226, 74, 58), sec=(56, 92, 158), accent=(250, 214, 96), top='overalls', shape='pear', build=1.10, tall=1.0, legs_k=.86, shoe_col=(120, 74, 44), hat='bucket', hat_col=(240, 204, 118), hair='tufts', hair_col=(206, 112, 46), mustache='curly', must_col=(206, 112, 46), brow_col=(150, 80, 40), blush=True)


def haze(m, d0=4200., col=(.50, .68, .90)):
    """Air between camera and ground: mixes the colour toward the sky with distance."""
    nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); s0 = o.inputs['Surface'].links[0].from_socket; lp = nt.nodes.new('ShaderNodeLightPath'); mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'DIVIDE'; mr.inputs[1].default_value = -d0; ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Ray Length'], mr.inputs[0]); nt.links.new(mr.outputs[0], ex.inputs[0]); nt.links.new(ex.outputs[0], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(s0, mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface']); return m
def crop_mat(i, a, b, ang, wid):
    """Field from above: crop rows, soft patches, tractor lines."""
    m = bpy.data.materials.new('fld%d' % i); m.use_nodes = True; nt = m.node_tree; N_ = nt.nodes; L = nt.links; bs = N_['Principled BSDF']; bs.inputs['Roughness'].default_value = .95; tc = N_.new('ShaderNodeNewGeometry'); mp = N_.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, ang); L.new(tc.outputs['Position'], mp.inputs['Vector'])
    w = N_.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = wid; w.inputs['Distortion'].default_value = 1.2; w.inputs['Detail Scale'].default_value = .2; L.new(mp.outputs[0], w.inputs['Vector']); n = N_.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .035; n.inputs['Detail'].default_value = 8; L.new(tc.outputs['Position'], n.inputs['Vector']); mm = N_.new('ShaderNodeMath'); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = .42; L.new(w.outputs['Fac'], mm.inputs[0]); m2 = N_.new('ShaderNodeMath'); m2.operation = 'MULTIPLY_ADD'; m2.inputs[1].default_value = 1.5; m2.inputs[2].default_value = -.45; L.new(n.outputs['Fac'], m2.inputs[0]); L.new(m2.outputs[0], mm.inputs[2])
    r = N_.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[0].position = .15; r.color_ramp.elements[1].color = (*b, 1); r.color_ramp.elements[1].position = .85; L.new(mm.outputs[0], r.inputs[0]); L.new(r.outputs[0], bs.inputs['Base Color']); return haze(m)
def load(uid, M4):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, uid, 'model.glb')); bpy.context.view_layer.update(); r = []
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type == 'MESH': m = o.data.copy(); m.transform(M4 @ o.matrix_world); r.append((o.name, m))
        bpy.data.objects.remove(o)
    return r
def put(m, n='x'): o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o); return o


def land(M):
    """Fields far below: crooked grid of crops, hedges and trees on the borders, a river, lanes, farms."""
    FM = [crop_mat(i, *c) for i, c in enumerate((((.10, .26, .03), (.22, .42, .06), .3, .22), ((.52, .34, .05), (.76, .54, .11), 1.2, .30), ((.16, .36, .05), (.34, .52, .10), 2.0, .18), ((.34, .20, .10), (.52, .33, .18), .7, .34), ((.06, .20, .03), (.13, .32, .05), 1.6, .26), ((.62, .46, .03), (.82, .62, .05), .1, .20), ((.28, .46, .08), (.44, .60, .14), 2.6, .16)))]
    nx, ny, cx, cy = 34, 34, 74., 92.; ca, sa = math.cos(-.52), math.sin(-.52); G = {}
    for j in range(ny + 1):
        for i in range(nx + 1): x = (i - nx / 2) * cx + q.uniform(-20, 20); y = (j - 3) * cy + q.uniform(-24, 24); G[i, j] = V((x * ca - y * sa, x * sa + y * ca, GZ))
    P_ = [([], []) for _ in FM]; E_L = []
    for j in range(ny):
        for i in range(nx):
            v, f = P_[(i * 3 + j * 5 + q.randrange(4)) % len(FM)]; k = len(v); v += [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]; f.append((k, k + 1, k + 2, k + 3)); E_L += [(G[i, j], G[i + 1, j]), (G[i, j], G[i, j + 1])]
    for (v, f), m in zip(P_, FM): mesh('fields', v, f, m)
    hd = haze(BS.tex_mat('hedge', 'noise', (.03, .11, .015), (.08, .20, .03), scale=.6)); ln = haze(BS.tex_mat('lane', 'noise', (.62, .52, .38), (.78, .68, .52), scale=.4)); TR = []; LV, LF, HV, HF = [], [], [], []; cp = V((-4, -5, 0))
    for a, b in E_L:
        d = b - a; l = d.length; mid = (a + b) / 2; far = (mid - cp).length; n = V((-d.y, d.x, 0)) / l
        if q.random() < .13: k = len(LV); LF.append((k, k + 1, k + 2, k + 3)); LV.extend([a - n * 2.2 + V((0, 0, .12)), b - n * 2.2 + V((0, 0, .12)), b + n * 2.2 + V((0, 0, .12)), a + n * 2.2 + V((0, 0, .12))])
        else: k = len(HV); HF += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6)]; HV += [p + n * s * w + V((0, 0, h)) for p in (a, b) for s, w, h in ((-1, 1.6, 0), (-1, 1.1, 1.9), (1, 1.1, 1.9), (1, 1.6, 0))]
        if far < 620:
            for _ in range(int(l / (15 if far < 330 else 26))):
                if q.random() < .72: p = a.lerp(b, q.random()) + n * q.uniform(-3, 3); TR.append((p.x, p.y, GZ - .3, q.uniform(0, 360), q.uniform(1.3, 2.7)))
    mesh('ln', LV, LF, ln); mesh('hg', HV, HF, hd)
    for _ in range(9):                                                                          # small woods
        a = q.uniform(-.55, .55) + math.atan2(.77, .64); r = q.uniform(150, 420); c = cp + V((math.cos(a) * r, math.sin(a) * r, 0)); TR += [(c.x + q.gauss(0, 13), c.y + q.gauss(0, 13), GZ - .3, q.uniform(0, 360), q.uniform(1.6, 2.8)) for _ in range(34)]
    dup(made(K['tree_']), TR)
    wt = flat('water', (.10, .34, .60), .08); haze(wt); bk = haze(BS.tex_mat('bank', 'noise', (.50, .42, .28), (.66, .56, .38), scale=.3)); path = [cp + V((.64, .77, 0)) * d + V((.77, -.64, 0)) * (34 * math.sin(d / 74 + .6) + 20 * math.sin(d / 31) + 26) for d in np.linspace(10, 1500, 240)]
    for w, z, m in ((13, .3, bk), (9.5, .5, wt)):
        v = []
        for i, p in enumerate(path): d = (path[min(i + 1, 239)] - path[max(i - 1, 0)]).normalized(); n = V((-d.y, d.x, 0)); v += [V((p.x, p.y, GZ + z)) - n * w, V((p.x, p.y, GZ + z)) + n * w]
        mesh('river', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(239)], m)
    rf, wl = haze(BS.tex_mat('roofs', 'noise', (.42, .12, .07), (.60, .22, .12), scale=1.5)), haze(flat('walls', (.86, .80, .68), .8))
    for d, s in ((120, -34), (132, -20), (175, 78), (240, -70), (252, -52), (330, 40), (300, 120)):
        c = cp + V((.64, .77, 0)) * d + V((.77, -.64, 0)) * s; a = q.uniform(0, 3.1); X_, Y_ = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        for o_, l, w, h in ((V((0, 0, 0)), 9, 4.2, 5), (X_ * 3 + Y_ * 13, 6, 3.2, 4)): b = c + o_; b.z = GZ; v = [b + X_ * sx * l + Y_ * sy * w + V((0, 0, z)) for z in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mesh('hs', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], wl); v = [b + X_ * sx * (l + .6) + Y_ * sy * (w + .8) + V((0, 0, h + z)) for sx in S1 for sy, z in ((-1, -.3), (0, 3.6), (1, -.3))]; mesh('rf', v, [(0, 3, 4, 1), (1, 4, 5, 2), (0, 1, 2), (3, 5, 4)], rf)


def scene(sc):
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats'](); cam = V((-4.05, -4.9, 1.75)); fw = V((.64, .77, 0)); rt = V((.77, -.64, 0))
    # ---- airliner, letters gone
    s_ = 1.0; J = load('b6984cf34f894d3d9ca3b696dca1c77a', Matrix.Translation(cam + fw * 78 + rt * -3 + V((0, 0, 33))) @ Matrix.Rotation(math.radians(-8), 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((0, -4.05, -4.4)))
    wh, tl, gy, dg = flat('jw', (.86, .87, .88), .25), flat('jt', (.62, .05, .03), .3), flat('jg', (.50, .53, .58), .35), flat('jd', (.03, .04, .06), .2)
    for n, m in J:
        if n.startswith(('Cylinder01-', 'Cylinder02-', 'Line16-', 'Line21-', 'Cylinder03', 'Cylinder112', 'ChamferBox01', 'ChamferBox02', 'Box0', 'Box1', 'Torus01', 'Torus17', 'Cone', 'Sphere01', 'Sphere06')) or n.startswith('Cylinder') and any(n.startswith('Cylinder%d-' % i) for i in list(range(5, 27)) + list(range(152, 174))):
            o = put(m); m_ = tl if n.startswith(('Cylinder02-',)) else wh if n.startswith(('Cylinder01-', 'Torus', 'Chamfer')) else dg if n.startswith(('Cylinder', 'Sphere', 'Cone01', 'Cone06')) and not n.startswith(('Cylinder03', 'Cylinder112')) else gy; m.materials.clear(); m.materials.append(m_)
    Jm = Matrix.Translation(cam + fw * 78 + rt * -3 + V((0, 0, 33))) @ Matrix.Rotation(math.radians(-8), 4, 'X') @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((0, -4.05, -4.4))
    WV, WF = [], []
    def jb(c, d): k = len(WV); WV.extend(Jm @ (V(c) + V((a * d[0] / 2, b * d[1] / 2, e * d[2] / 2))) for a in S1 for b in S1 for e in S1); WF.extend(tuple(k + h for h in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)))
    JF = max((m for n, m in J if n.startswith('Cylinder01-')), key=lambda m: len(m.polygons)); inv = Jm.inverted(); sec = [inv @ v.co for v in JF.vertices]
    for i in range(46):                                                                          # row of passenger windows
        x = -17.5 + i * .72
        if abs(x + 5) < .7 or abs(x - 6.5) < .6: continue
        for y_, n_ in ((1.42, -1), (6.68, 1)): jb((x, y_ + .03 * -n_, 5.05), (.34, .16, .55))
    [jb((-23.0 + .0, 4.05 + s * .85, 4.95), (1.0, 1.0, .40)) for s in S1]; mesh('jwin', WV, WF, dg)
    # ---- clouds around and below
    for i, (d, s, z, w) in enumerate(((60, -34, -20, 26), (74, 30, -14, 30), (120, -10, -34, 46), (150, 66, -26, 56), (170, -84, -22, 62), (34, 17, -13, 11), (30, -13.5, -13.5, 9), (230, 20, -30, 80), *((620 + 30 * (h % 3), -330 + 95 * h, -28 - 9 * (h % 2), 150 + 25 * (h % 3)) for h in range(8)))): p = cam + fw * d + rt * s; W.acard(puff_png(i % 5 + 1, tone=1.06, op=236), (p.x, p.y, cam.z + z), w, w, cam, 1.0)
    # ---- the homemade plane
    pw = P('plk', 'wood_planks', .8, (1.25, .92, .62), 1.2); fr = P('frm', 'wood_planks', .5, (1.05, .66, .38), 1.2); rope = BS.tex_mat('rope', 'noise', (.45, .32, .16), (.70, .54, .30), scale=60, bump=.3); ir = flat('iron', (.12, .12, .14), .35, metal=.8); rb = flat('rubber', (.03, .03, .035), .7); red = W.paint('fcr', (.60, .05, .03))
    for i in range(9): o = box((-.62 + .155 * i, .25 + q.uniform(-.06, .06), -.03), (.145, 5.0 + q.uniform(-.15, .15), .06), pw); o.rotation_euler.y = q.uniform(-.012, .012)
    for y in (-1.95, -.9, .3, 1.5, 2.55): box((0, y, -.11), (1.5, .11, .10), fr)
    XS, YS = .62, (.18, 2.18); ZW = 3.02
    wz = lambda t: ZW + .20 * math.sin(math.pi * min(1, t * 1.15) ** .7) - .02
    for s in S1:
        for y in YS: sweep('stt', [(s * XS, y, -.1), (s * XS, y, ZW)], .040, fr, 10)
        [sweep('stb', [(s * XS, YS[h], .02 if s > 0 else 2.0), (s * (2.35 if s > 0 else 1.6), (.55, 1.95)[h], wz(((.55, 1.95)[h] - .02) / 2.1))], .028, fr, 8) for h in (0, 1)]
        sweep('wr', [(s * XS, YS[0], .05), (s * XS, YS[1], ZW)], .008, ir, 5); sweep('wr', [(s * XS, YS[1], .05), (s * XS, YS[0], ZW)], .008, ir, 5)
        for z in (.55, .95): sweep('rl', [(s * XS, YS[0], z), (s * XS, .9, z - .04), (s * XS, 1.5, z - .04), (s * XS, YS[1], z)], .016, rope, 8)           # rope fence for the cow
        sweep('bm', [(s * .42, 1.9, ZW + .05), (s * .30, 3.4, 2.75), (s * .16, 4.75, 2.45)], .035, fr, 8)
    PT = [flat('p%d' % i, c, .85) for i, c in enumerate(((.90, .82, .62), (.80, .13, .09), (.12, .34, .62), (.94, .66, .12), (.88, .84, .76), (.20, .52, .34), (.90, .44, .16), (.62, .76, .86)))]; ck = [flat('ck%d' % i, c, .85) for i, c in enumerate(((.92, .89, .82), (.76, .07, .06)))]; NX, NY = 11, 4; X0, X1, YA, YB = -2.45, 2.75, .02, 2.12
    def pz(u, t): return wz(t) + .035 * abs(u - .5) * 2
    for i in range(NX):                                                                          # wing: old cloth patches sewn over wooden ribs
        for j in range(NY):
            th_ = th_ if i + j else flat('thr', (.96, .94, .86), .8); k = (i * 5 + j * 3 + (i * j) % 4) % 9; n = 8 if k == 8 else 4; v, vv = [], {}
            for a in range(n + 1):
                for b in range(n + 1): u, t = (i + a / n) / NX, (j + b / n) / NY; sg = -.035 * math.sin(math.pi * a / n) * math.sin(math.pi * b / n); v.append((X0 + (X1 - X0) * u, YA + (YB - YA) * t, pz(u, t) + sg))
            F = [(a * (n + 1) + b, (a + 1) * (n + 1) + b, (a + 1) * (n + 1) + b + 1, a * (n + 1) + b + 1) for a in range(n) for b in range(n)]
            if k == 8: [mesh('pt', v, [f for h, f in enumerate(F) if (h // n + h % n) % 2 == c], ck[c]) for c in (0, 1)]
            else: mesh('pt', v, F, PT[k], True)
            if q.random() < .8:                                                                  # stitches along the seam
                for h in range(5): t = (j + (h + .5) / 5) / NY; x = X0 + (X1 - X0) * i / NX; box((x, YA + (YB - YA) * t, pz(i / NX, t) - .022), (.07, .012, .012), th_)
    for i in range(0, NX + 1): x = X0 + (X1 - X0) * i / NX; sweep('rib', [(x + .02, YA + (YB - YA) * t, pz(i / NX, t) + .012) for t in np.linspace(0, 1, 9)], .016, fr, 6)
    for t, r in ((0, .040), (.5, .026), (1, .024)): sweep('spr', [(X0 + (X1 - X0) * u, YA + (YB - YA) * t, pz(u, t)) for u in np.linspace(0, 1, 9)], r, fr, 8)
    # tail
    for i in range(5):
        x0, x1 = -1.05 + .42 * i, -1.05 + .42 * (i + 1); mesh('tp', [(x0, 4.35, 2.55), (x1, 4.35, 2.55), (x1, 5.05, 2.50), (x0, 5.05, 2.50)], [(0, 1, 2, 3)], PT[(i * 3 + 1) % 8])
    sweep('tf', [(-1.05, 4.35, 2.55), (1.05, 4.35, 2.55), (1.05, 5.05, 2.5), (-1.05, 5.05, 2.5), (-1.05, 4.35, 2.55)], .022, fr, 6); mesh('fin', [(0, 4.3, 2.55), (0, 5.25, 2.5), (0, 5.35, 3.45), (0, 4.85, 3.5)], [(0, 1, 2, 3)], PT[1]); sweep('ff', [(0, 4.3, 2.55), (0, 5.25, 2.5), (0, 5.35, 3.45), (0, 4.85, 3.5), (0, 4.3, 2.55)], .024, fr, 6)
    # propeller behind the cow, driven by a belt from the pedals
    pc = V((0, 2.72, 1.75)); [sweep('pp', [(s * .5, 2.5, -.05), (0, 2.62, 1.75)], .035, fr, 8) for s in S1]; o = lathe('hub', [(0, -.14), (.07, -.10), (.09, 0), (.07, .16), (0, .18)], red, 20); o.location = pc; o.rotation_euler.x = 1.571
    for a in (math.radians(62), math.radians(242)):
        d = V((math.cos(a), 0, math.sin(a))); n = V((-math.sin(a), 0, math.cos(a))); v = []; m = 12
        for i in range(m + 1): t = i / m; w = .05 + .11 * math.sin(math.pi * min(1, t * 1.02) ** .8); tw = .9 - .6 * t; c = pc + d * (.06 + 1.0 * t); e = n * math.cos(tw) + V((0, 1, 0)) * math.sin(tw); nn = e.cross(d); v += [c + e * w, c + nn * .018, c - e * w, c - nn * .018]
        mesh('bl', v, [(4 * i + h, 4 * i + (h + 1) % 4, 4 * i + 4 + (h + 1) % 4, 4 * i + 4 + h) for i in range(m) for h in range(4)] + [tuple(range(4 * m, 4 * m + 4))], red if a < 2 else red, True)
    # bicycle in front
    by = -1.05; sd = V((0, by, .66)); cr = V((0, by - .42, .30)); hb = V((0, by - .78, 1.02)); bc = W.paint('bike', (.10, .50, .62))
    for a, b in ((sd, cr), (cr, V((0, by - .72, .72))), (sd + V((0, -.03, -.10)), V((0, by - .72, .80))), (hb, V((0, by - .66, 0))), (cr, V((0, by - .1, 0))), (sd, V((0, by + .18, 0)))): sweep('fr', [a, b], .026, bc, 10)
    o = ball(sd + V((0, .02, .03)), .13, flat('sdl', (.30, .15, .08), .5), (.8, 1.2, .35), 18); sweep('hbr', [hb + V((-.34, .14, .02)), hb + V((-.22, .0, .03)), hb, hb + V((.22, .0, .03)), hb + V((.34, .14, .02))], .020, ir, 10)
    TB.lathe if False else None; o = lathe('gear', [(0, .012), (.12, .012), (.13, 0), (.12, -.012), (0, -.012)], ir, 24); o.location = cr + V((.07, 0, 0)); o.rotation_euler.y = 1.571; [sweep('ped', [cr + V((-.05, 0, 0)), cr + V((-.07, a, b)), cr + V((-.24, a, b))], .018, ir, 6) for a, b in ((-.12, -.03), (.12, -.17))]; sweep('blt', [cr + V((.07, 0, .13)), V((.07, 1.0, .16)), V((.07, 2.6, 1.86))], .010, rb, 6)
    ln = flat('lampg', (1, .86, .5), .2, emit=1.2); o = ball(hb + V((0, -.10, -.02)), .07, ln, (1, .7, 1), 16)
    # wheels
    for y in (-1.45, 1.75):
        for s in S1:
            rmm = flat('rim', (.72, .72, .74), .25, metal=.9); c = V((s * .84, y, -.42)); pts = [c + V((0, .33 * math.cos(a), .33 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 33)]; sweep('ty', pts, .030, rb, 8); sweep('rm', [c + (p - c) * .92 for p in pts], .012, rmm, 6); [sweep('sk', [c, c + V((0, .30 * math.cos(a), .30 * math.sin(a)))], .004, rmm, 4) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
        sweep('ax', [(-.88, y, -.42), (.88, y, -.42)], .022, ir, 8); [sweep('axs', [(s * .5, y, -.08), (s * .62, y, -.42)], .026, fr, 8) for s in S1]
    # ---- the cow: goggles and a scarf in the wind
    CO = V((0, 1.36, 0)); [put(m, n) for n, m in load('6bd39061bfa54659a97aa138226db29f', Matrix.Translation(CO) @ Matrix.Scale(10.4, 4))]
    ld = flat('gst', (.25, .12, .06), .5); br = flat('brs', (.80, .52, .16), .25, metal=.9); gl = flat('ggl', (.16, .50, .70), .05)
    for s in S1:
        c = CO + V((s * .135, -1.41, 1.185)); n = V((s * .80, -.58, .10)).normalized(); rq = n.to_track_quat('Z', 'Y'); g = lathe('gg', [(.058, -.05), (.085, -.02), (.085, .035), (.064, .035), (.062, .02)], br, 24); g.location = c; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = rq; g = lathe('gl', [(0, .030), (.064, .022)], gl, 24); g.location = c; g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = rq
        sweep('gs', [c + n * .0 + V((0, .06, .01)), CO + V((s * .165, -1.27, 1.20)), CO + V((s * .14, -1.16, 1.18))], .018, ld, 8)
    sweep('gb', [CO + V((-.10, -1.475, 1.20)), CO + V((0, -1.50, 1.22)), CO + V((.10, -1.475, 1.20))], .016, ld, 8)
    sf = BS.tex_mat('scf', 'noise', (.58, .04, .03), (.72, .09, .05), scale=40, bump=.15); ring = [CO + V((.185 * math.cos(a), -1.00 + .11 * math.sin(a), 1.07 + .275 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 29)]; [sweep('sr', [p + V((0, dy, 0)) for p in ring], .042, sf, 10) for dy in (-.03, .045)]
    for ph, dz in ((0, 0), (1.3, -.10)):                                                        # two loose ends flying back
        v = []; N_ = 48; st = CO + V((-.17, -.96, 1.24 + dz))
        for i in range(N_ + 1): t = i / N_; c = st + V((-.05 - .42 * t + .06 * math.sin(t * 10 + ph), .04 + 1.05 * t, .06 + (.85 - .2 * ph) * t + .085 * math.sin(t * 11 + ph) * min(1, t * 3))); h = .045 + .045 * t; tw = .5 * math.sin(t * 9 + ph); v += [c + V((math.sin(tw) * h, 0, math.cos(tw) * h)), c - V((math.sin(tw) * h, 0, math.cos(tw) * h))]
        mesh('sc', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N_)], sf, True)
    hy = BS.tex_mat('hay', 'noise', (.62, .42, .10), (.90, .70, .26), scale=50, bump=.5); o = ball((-.30, .02, .10), .20, hy, (1.2, .9, .6), 20); [sweep('hs', [(-.30 + q.gauss(0, .13), .02 + q.gauss(0, .10), .10 + q.uniform(0, .10)), (-.30 + q.gauss(0, .22), .02 + q.gauss(0, .16), .06 + q.uniform(0, .22))], .005, hy, 4) for _ in range(90)]
    # ---- the farmer on the bicycle
    k = 'fc_man'; H = 1.72; D = H / 2.69; T.DM[k] = D; B5.SPEC[k] = k; base = .02; seat = .66 - base; hip = .80 - seat / D; ft = 1 - hip / .80; Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = hip; Pr['lean_side'] = 5; Pr['legs'] = {-1: [(-.44, .10, .08), (-.34, ft - .42, .10)], 1: [(-.24, .20, .08), (-.20, ft - .16, .10)]}
    Pr['arms'] = {1: [(.40, .10, .06), (.60, .02, .12)], -1: [(-.36, .20, .06), (-.60, .17, .12)]}; add(k, H, -.64 * .24, by - .16 - .77 * .24, base, 322, Pr, 'joy')
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= .80; o.matrix_world = Matrix.Rotation(math.radians(-42), 4, 'Z') @ o.matrix_world
    land(M)
    E['joy'] = dict(E['happy'], mouth='grin_open')
    bpy.context.view_layer.update(); Q.finish(sc); shoot(sc, cam, V((.25, .30, 1.80)), 24, 2.5, 6.2, 9.0)


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

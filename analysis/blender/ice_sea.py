#!/usr/bin/env python3
"""Ice road video (UK), take L = shots 2-3, 4.7-11.15 s, frames 141-334 (rendered from 133: 8 frames to melt into the hook). One camera path.
"You see, this isn't really a road. It's the sea. When it freezes hard enough, Estonia puts out some signs, and lets people drive across it."
car skids to a stop on one lonely ice plate > seal pops up, throws a fish on the bonnet > the sea freezes in a white line that runs away > policeman hammers in the no-belt sign, leans on it, it sinks > cars cross behind him
python ice_sea.py --take L --frames 141,200 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/L0141.png
Models (Sketchfab, CC Attribution): see ice_hook.py and ice_under.py. Ice, sea, sign, mallet: own."""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'L']
import ice_hook as IH
from ice_hook import *
import ice_under as IU, water_real as WR_, bugatti_anim as BA_
F0, F1 = 133, 342; YS = -5.15; SX, SY = -.62, 7.0; PX, PY = .62, 7.05; SEA = (-2.42, -5.85)
ROWS = [(122, .04, 1.52, 2.22, -1.9, -.30, 1.80, .1), (141, .06, 1.60, 1.62, -4.3, .10, 1.50, -.2), (156, .17, 1.50, 2.12, -4.9, .05, 1.72, 0), (176, -.22, 1.16, 3.35, -5.2, -.40, 2.40, .3), (196, -.60, .90, 4.10, -5.2, -.80, 2.90, .3), (214, -.50, .84, 4.45, -5.0, -.60, 3.40, .1), (230, -.10, .80, 5.00, -3.4, -.20, 3.90, -.1), (248, .05, .90, 5.10, 1.2, .0, 3.70, 0), (266, .06, 1.10, 4.30, 5.4, .05, 3.00, .2), (288, .05, 1.30, 3.80, 7.0, .10, 2.30, .2), (312, .11, 1.38, 3.32, 7.0, .25, 2.00, 0), (342, .11, 1.44, 2.90, 7.0, .40, 1.85, -.2)]
PT = path(cam_keys(ROWS, F0, F1))
def carYL(f):
    """the hook's drive, then the brakes"""
    if f <= 141: return carY(f)
    t = min(1, (f - 141) / 19); return carY(141) + (YS - carY(141)) * (1 - (1 - t) ** 2.4)
def yaw(f): return -13 * E_(f, 143, 160) + 3 * bump(f, 163, 6)
def pitchL(f): return 3.4 * bump(f, 150, 12) - 1.5 * bump(f, 166, 7) + 1.6 * bump(f, 213, 5) + IH.pitch(f) * (f < 142)
def bob(f): return .018 * sin((f - 150) * .16) * E_(f, 156, 175) * (1 - E_(f, 232, 244))
def carM(f): return Matrix.Translation((.02 * sin(f * 2.1) * (1 - E_(f, 148, 160)), carYL(f) - 1.25, heave(f) * (1 - E_(f, 141, 155)) + bob(f))) @ Matrix.Rotation(D2R(yaw(f)), 4, 'Z') @ Matrix.Rotation(D2R(pitchL(f)), 4, 'X')
IH.carM = carM
def incar(f, p): return carM(f) @ (V(p) - V((0, -1.25, 0)))
IH.incar = incar
FZ = (226, 264)
def front(f): return float(np.interp(f, [0, FZ[0], 240, 252, FZ[1], 400], [-40, -11, 1, 14, 52, 200]))


# ---------------------------------------------------------------- set
def sheet():
    """new ice that grows over the sea: you see it only behind the running line; the line itself is white frost"""
    m = icemat('icn'); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; v = N('ShaderNodeValue'); v.name = 'FRONT'; g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .7; L(g.outputs['Position'], n.inputs['Vector'])
    def mth(op, x, y, z=None, clamp=False):
        q = N('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
        for i, k in enumerate((x, y, z)):
            if k is None: continue
            if isinstance(k, (int, float)): q.inputs[i].default_value = k
            else: L(k, q.inputs[i])
        return q.outputs[0]
    d = mth('SUBTRACT', mth('SUBTRACT', v.outputs[0], s.outputs['Y']), mth('MULTIPLY', n.outputs[0], 5.)); L(mth('MULTIPLY', d, 3., clamp=True), b.inputs['Alpha']); fr = mth('SUBTRACT', 1., mth('DIVIDE', d, 2.6), clamp=True); fr = mth('MULTIPLY', fr, fr); old = b.inputs['Base Color'].links[0].from_socket; k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.86, .93, .96, 1); L(fr, k.inputs[0]); L(old, k.inputs[6]); L(k.outputs[2], b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (.75, .95, 1, 1); L(mth('MULTIPLY', fr, .25), b.inputs['Emission Strength']); return m
def one_fish():
    L_ = [(n, m) for n, m in AH.load(AH.S_['herr']) if not n.startswith('Ico')]; B_ = [m for n, m in L_ if 'body' in m.materials[0].name]; cen = lambda m: sum((v.co for v in m.vertices), V()) / len(m.vertices); m = B_[0]; c = cen(m); P_ = np.array([v.co for v in m.vertices]); d = V(np.linalg.svd(P_ - P_.mean(0), full_matrices=False)[2][0])
    own = [q for k, q in L_ if q is m or ('body' not in q.materials[0].name and min(B_, key=lambda t: (cen(t) - cen(q)).length) is m and (cen(q) - c).length < .13)]; L0 = max(P_ @ np.array(d)) - min(P_ @ np.array(d))
    for q in own: AH.put(q.copy(), Matrix.Scale(1 / L0, 4) @ Matrix.Rotation(-math.atan2(d.y, d.x), 4, 'Z') @ Matrix.Translation(-c))
def build_l():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(5); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; skyworld(sc)
    ice = icemat('ice'); sd = icemat('icesd', True); snow = BS.tex_mat('snw', 'noise', (.70, .74, .86), (.92, .92, .96), scale=5, bump=.3); sea = water(); sea.name = 'sea'; e = next(n for n in sea.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; e[0].color = (.002, .018, .036, 1); e[1].color = (.010, .085, .125, 1)
    Z.grid('sea', -90, 90, -16, 46, 40, 20, lambda x, y: WL, sea); wp(Z.grid('icn', -90, 90, -16, 120, 60, 40, lambda x, y: .012, sheet()))
    # ---- floes: real broken plates with open water between them
    P_ = [(i * 2.1 + rr.uniform(-.62, .62) + (j % 2) * .9, -14 + j * 1.8 + rr.uniform(-.55, .55)) for j in range(33) for i in range(-10, 11)]; vo = Voronoi(np.array(P_)); G['flo'] = []; G['fdat'] = []
    def plate(pl, mat, k=.9, th=.26):
        c = np.mean(pl, 0); A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pl, pl[1:] + pl[:1])); pl = pl if A > 0 else pl[::-1]; q = []
        for a, b in zip(pl, pl[1:] + pl[:1]):                                                 # rough edges
            n_ = max(2, int(math.dist(a, b) / .16)); q += [(a[0] + (b[0] - a[0]) * i / n_ + rr.uniform(-.045, .045), a[1] + (b[1] - a[1]) * i / n_ + rr.uniform(-.045, .045)) for i in range(n_)]
        n = len(q); vs = [((p[0] - c[0]) * k, (p[1] - c[1]) * k, 0) for p in q] + [((p[0] - c[0]) * k * .95, (p[1] - c[1]) * k * .95, -th) for p in q]; o = mesh('floe', vs, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(j, (j + 1) % n, n + (j + 1) % n, n + j)[::-1] for j in range(n)], mat, False); o.data.materials.append(sd); [setattr(p, 'material_index', 1) for p in list(o.data.polygons)[1:]]; wp(o, (c[0], c[1], 0)); o.location = (c[0], c[1], 0); return o, c
    for r_ in vo.point_region:
        rg = vo.regions[r_]
        if -1 in rg or len(rg) < 3: continue
        pl = [tuple(vo.vertices[j]) for j in rg]; c = np.mean(pl, 0)
        if max(math.dist(p, c) for p in pl) > 2.4 or (abs(c[0]) < 2.9 and -9.2 < c[1] + 1.25 - 0 < -1.6) or math.dist(c, (-2.0, -5.9)) < 2.3 or rr.random() < (.42 if c[1] < 9 else .25): continue
        sn = rr.random() < .42; o, c = plate(pl, snow if sn else ice, rr.uniform(.72, .9)); G['flo'].append(o); G['fdat'].append((float(c[0]), float(c[1]), rr.uniform(0, 6.3), rr.random(), sn))
    o, c = plate([(-1.18, -8.35), (.1, -8.85), (1.35, -8.3), (1.62, -6.6), (1.45, -4.6), (1.1, -3.55), (-.2, -3.2), (-1.15, -3.7), (-1.28, -5.4), (-1.05, -7.0)], ice, 1., .30); G['own'] = o; G['ownc'] = (float(c[0]), float(c[1]))
    o, c = plate([(-1.6, 5.9), (.2, 5.4), (1.9, 5.8), (2.1, 7.4), (1.2, 8.5), (-.9, 8.4), (-1.9, 7.3)], snow, 1., .30); o.location.z = -.02
    hm = lambda x, y: .62 * math.exp(-((x - PX) / .62) ** 2 - ((y - PY + .52) / .26) ** 2) * (1 + .07 * sin(x * 7 + 1) + .04 * sin(x * 17 + y * 6)) - .03; Z.grid('mnd', PX - 1.4, PX + 1.4, PY - 1.15, PY + .15, 50, 26, hm, snow)
    pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.12); G['pol'] = []
    for i, (x, y, a) in enumerate(((-3.4, 1.5, 8), (3.6, 3.2, -9), (-4.1, 9.5, -6), (4.2, 10.5, 7), (-4.6, 26.5, 5), (4.9, 27.5, -5), (-3.0, 33.0, 3), (3.4, 34.0, -4))):
        def q(): box((0, 0, .85), (.055, .055, 1.9), pw); mesh('flg', [(.03, 0, 1.78), (.62, -.05, 1.70 + .05 * sin(i)), (.60, .04, 1.32), (.03, 0, 1.38)], [(0, 1, 2, 3)], of); ball((0, 0, -.02), .34, snow, (1.3, 1.1, .5), 16)
        g = grp('pol%d' % i, made(q)); g.location = (x, y, 0); g.rotation_euler = (0, D2R(a), 0); G['pol'].append(g)
    IH.coast(rr, snow, -3.6); IH.sign(); IH.car()
    # ---- four more cars, one colour each, for the people who cross
    kids = [o for o in bpy.data.objects if o.parent == G['car']]; G['cr'] = []
    for i, c in enumerate(((.90, .55, .04), (.05, .20, .50), (.82, .76, .62), (.04, .30, .20))):
        e = bpy.data.objects.new('cr%d' % i, None); bpy.context.collection.objects.link(e); G['cr'].append(e)
        for o in kids:
            n = o.copy(); bpy.context.collection.objects.link(n); n.parent = e
            if o.data.materials and o.data.materials[0].name.startswith('carbody'):
                n.data = o.data.copy(); m = o.data.materials[0].copy(); b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); n.data.materials.clear(); n.data.materials.append(m)
    wd, wd2 = BS.tex_mat('mlh', 'noise', (.30, .16, .07), (.44, .25, .11), scale=9, bump=.3), BS.tex_mat('mlk', 'noise', (.50, .34, .18), (.62, .44, .25), scale=14, bump=.2)
    G['mal'] = grp('mal', made(lambda: (sweep('mlk', [(-.10, 0, 0), (.62, 0, 0)], .024, wd2, 12), sweep('mlh', [(.62, 0, -.19), (.62, 0, .19)], .115, wd, 24), [sweep('mlb', [(.62, 0, z - .012), (.62, 0, z + .012)], .119, flat('mlr', (.25, .25, .28), .35, metal=.8), 24) for z in (-.13, .13)])))
    G['seal'] = grp('seal', made(IU.seal))
    for o in G['seal'].children:
        for m in o.data.materials:
            b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); l = b.inputs['Base Color'].links
            if l: m.node_tree.links.new(l[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55
    G['fish'] = grp('fish', made(one_fish))
    bm = BS.tex_mat('blt', 'noise', (.018, .018, .026), (.05, .05, .07), scale=70, bump=.4); G['blt'] = [mesh('blt', [(0, 0, 0)] * 34, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], bm) for _ in range(2)]
    dm = bpy.data.materials.new('drpw'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .84, .90, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Emission Color'].default_value = (.7, .88, .95, 1); b.inputs['Emission Strength'].default_value = .22
    G['dr'] = [ball(HID[:], .03, dm, seg=10) for _ in range(700)]; return lights(sc)


# ---------------------------------------------------------------- sea, floes, seal, fish, drops
def floes(f):
    fr = front(f) - 2.5
    for o, (x, y, a, u, sn) in zip(G['flo'], G['fdat']):
        k = E_(fr - y, 0, 6); w = 1 - k; o.location = (x + .05 * sin(f * .03 + a) * w, y, (-.17 - .10 * u + .035 * sin(f * .13 + a)) * w + (.035 if sn else -.05) * k); o.rotation_euler = ((.05 * sin(f * .11 + a) + .10 * (u - .5)) * w, (.05 * cos(f * .09 + a * 2) + .08 * (u - .5)) * w, 0)
    o = G['own']; o.location = (*G['ownc'], min(0, bob(f)) - .004); o.rotation_euler = (D2R(pitchL(f)) * .5 * (f > 142), .02 * sin(f * .1) * (1 - E_(f, 232, 244)), 0)
    for i, g in enumerate(G['pol']): g.location.z = -.12 * (1 - E_(front(f) - g.location.y, 0, 6)) + .02 * sin(f * .12 + i)
UP = (176, 189)
def sealM(f):
    """half out of the water beside the car, on its side as in a bath, head up at the plate"""
    k = E_(f, *UP); z = tri(k, -2.2, -.20) + .16 * bump(f, UP[1], 7) + .03 * sin(f * .17) - 2.0 * E_(f, 222, 234); tos = bump(f, 199, 6); fl = E_(f, 202, 208) * (1 - E_(f, 211, 220)); return Matrix.Translation((SEA[0] + .10 * fl, SEA[1], z)) @ Matrix.Rotation(D2R(-27 - 9 * bump(f, UP[1] - 1, 8) - 10 * tos + 12 * fl + 2 * sin(f * .13)), 4, 'Y') @ Matrix.Rotation(D2R(4), 4, 'Z') @ Matrix.Scale(1.36, 4)
MOUTH = V((.83, -.40, .15)); TH, SL = 203, 213                                          # throw, slap
def fishM(f):
    a = sealM(min(f, TH)) @ MOUTH; end = incar(SL, (.04, -1.50, 0)); end.z = G['bon'] + .035 + bob(f)
    if f <= TH: p, r = a, (.25 + .2 * sin(f * 1.3), .1 * sin(f * .9), .1)
    else:
        t = min(1, (f - TH) / (SL - TH)); p = a.lerp(end, t); p.z += 2.2 * t * (1 - t); q = 1 - t; w = .30 * math.exp(-max(0, f - SL) / 11) * sin(f * 1.5) * (f > SL); r = (tri(t, .25, 1.45), tri(t, 0, -6.28) + w * .4, tri(t, .1, .5) + w)
    return Matrix.Translation(p) @ Matrix.Rotation(r[2], 4, 'Z') @ Matrix.Rotation(r[1], 4, 'Y') @ Matrix.Rotation(r[0], 4, 'X') @ Matrix.Scale(.62, 4)
def drops(f):
    D_ = G['dr']; n = 0
    def burst(x, y, z0, t0, num, up, side, seed, sz=1.):
        nonlocal n; r = random.Random(seed)
        for _ in range(num):
            a = r.uniform(0, 6.283); v = r.uniform(.4, 1) * side; vz = r.uniform(.45, 1) * up; s0 = t0 + r.uniform(0, 5); q = r.uniform(.3, 1) ** 2 * 1.3 + .15; s = (f - s0) / 30; z = z0 + vz * s - 4.9 * s * s
            if s > 0 and z > WL and n < len(D_): o = D_[n]; n += 1; q0 = r.random() ** .5; o.location = (x + cos(a) * (.55 * q0 + v * s), y + sin(a) * (.36 * q0 + v * s), z); o.scale = (.021 * q * sz,) * 2 + (.021 * q * sz * (1 + .4 * abs(vz - 9.8 * s)),)
    for j in range(5): burst(1.0 * (-1) ** j, carYL(144 + 3 * j) - 2.0, .05, 143 + 3 * j, 34, 2.3, 1.7, j, 1.1)                                          # the skid throws ice
    burst(SEA[0] + .7, SEA[1], WL, UP[0] + 4, 230, 4.4, 1.5, 50, 1.2); burst(SEA[0] + 1.1, SEA[1], WL + .5, 201, 40, 2.0, 1.0, 52); burst(.2, YS - 1.6, .95, SL, 26, 1.6, 1.1, 53, .8); burst(SEA[0] + .6, SEA[1], WL, 224, 110, 2.4, 1.1, 54)
    for j, h in enumerate(HIT): burst(SX, SY, .05, h, 26, 1.9, 1.0, 60 + j, .9)
    [setattr(o, 'location', HID) for o in D_[n:]]


# ---------------------------------------------------------------- people
HIT = (272, 283, 294); LEAN, SINK = (299, 309), 317
def signz(f): return -.80 - 3. * (1 - E_(f, 238, 249)) - sum(.15 * E_(f, h, h + 2) for h in HIT) - .24 * E_(f, SINK, SINK + 5)
def sign_(f):
    g = G['sgn']; k = .75; g.scale = (k,) * 3; g.location = (SX, SY, signz(f)); wb = sum(2.6 * sin((f - h) * 1.1) * math.exp(-(f - h) / 5) for h in HIT if f >= h); g.rotation_euler = (0, D2R(-4 + 2 * E_(f, 270, 296) + wb - 5 * E_(f, SINK, SINK + 7)), 0)
    for o in g.children: o.hide_render = f < 236
ex('l_oh', 'shocked', mouth='o', brow=.09, tilt=-.9, pupil=(.0, .6)); ex('l_see', 'shocked', mouth='wavy', brow=.09, tilt=-1., pupil=(-.7, .3)); ex('l_dn', 'shocked', mouth='o', brow=.10, tilt=-1.1, pupil=(-.2, .9)); ex('l_gulp', 'shocked', mouth='line', brow=.09, tilt=-1.1, pupil=(.6, .85)); ex('l_two', 'shocked', mouth='wavy', brow=.08, tilt=-1., pupil=(-.8, .0)); ex('l_b', 'shocked', eyes='closed', mouth='line', brow=.06)
ex('q_see', 'shocked', mouth='o', brow=.09, tilt=-1., pupil=(-.8, .35)); ex('q_dn', 'shocked', mouth='line', brow=.10, tilt=-1.1, pupil=(.3, .9)); ex('q_two', 'shocked', mouth='wavy', brow=.09, tilt=-1., pupil=(-.8, .3)); ex('q_hit', 'angry', mouth='teeth', brow=.02, tilt=.7, pupil=(-.8, .1)); ex('q_up', 'shocked', mouth='smile', brow=.07, tilt=.3, pupil=(-.7, -.5)); ex('q_prd', 'happy', mouth='smile', brow=.07, tilt=.2); ex('q_wor', 'shocked', mouth='wavy', brow=.10, tilt=-1.1, pupil=(-.8, .55)); ex('q_cam', 'shocked', mouth='wavy', brow=.10, tilt=-1.1, pupil=(0, .1))
def driverL(f, cam):
    if f <= 146: return driver(f, cam)
    b = sin(f * .30); sk = bump(f, 152, 9); hd = .05 + .010 * b + .03 * sk; P_ = incar(f, DS); fr = bump(f, UP[0] + 7, 7) + .7 * bump(f, SL + 1, 5); up_ = E_(f, UP[0] + 3, UP[0] + 8) * (1 - E_(f, 205, 214)); pk = E_(f, 213, 221); Pr = base(KD, hd, lean_side=-2 + 7 * sk + 1.2 * b + 7 * up_ * .6 - 6 * pk, head_dy=-.02 * fr)
    w = {-1: (-.40, 1.36), 1: (.40, 1.36)}; t = {-1: (-.72, 1.66 + .03 * b), 1: (.66, 1.58 - .03 * b)}; Pr['arms'] = {s: rch(KD, Pr, 14, s, tri(up_, w[s][0], t[s][0]), tri(up_, w[s][1], t[s][1]), .10, .10) for s in S1}; Pr['hat_up'] = round(.11 * fr + .05 * sk, 3); Pr['hat_tilt'] = round(3 * b + 5 * sk, 1)
    e = 'd_scr' if f < 160 else 'l_oh' if f < 172 else 'l_b' if f < 174 else 'l_two' if f < 183 else 'd_scr2' if f < 199 else 'l_see' if f < 213 else 'l_dn' if f < 220 else 'l_gulp'; return KD, P_, 14, Pr, e, 0.
def policeL(f, cam):
    if f <= 146: return police(f, cam)
    b = sin(f * .27 + 1); sk = bump(f, 153, 9); fr = bump(f, UP[0] + 9, 7) + .6 * bump(f, SL + 2, 5); hd = .05 + .012 * b + .02 * sk; P_ = incar(f, PSEAT); Pr = base(KP, hd, lean_side=8 * sk + 1.0 * b + 5 * E_(f, UP[0] + 5, UP[0] + 12) - 9 * E_(f, 214, 224), head_dy=-.025 * fr); Pr['over'] = (); hh = E_(f, UP[0] + 5, UP[0] + 11) * (1 - E_(f, 206, 215)); Pr['arms'] = {s: rch(KP, Pr, 344, s, tri(hh, -s * .44, -s * .62), tri(hh, 1.30, 1.62 + .03 * b), .10, .10) for s in S1}; Pr['hat_up'] = round(.17 * fr + .05 * sk, 3); Pr['hat_tilt'] = round(4 * sk + 2 * b, 1)
    e = 'p_scr' if f < 162 else 'p_teeth' if f < 186 else 'p_scr' if f < 198 else 'q_see' if f < 214 else 'q_dn' if f < 222 else 'q_two'; return KP, P_, 344, Pr, e, 0.
MAL = [(252, -.98, 1.60, 112), (262, -1.02, 1.95, 92), (267, -1.02, 2.40, 66), (272, -.60, None, 176), (276, -.45, None, 165), (279, -.98, 2.70, 66), (283, -.60, None, 176), (287, -.45, None, 165), (290, -.98, 2.70, 66), (294, -.60, None, 176), (400, -.60, None, 176)]
def swing(f):
    """hand in head widths of the man + angle of the mallet; on the hit its head sits exactly on top of the sign"""
    D = HT[KP] / 2.69; top = lambda g: signz(g) + .75 * 4.07 + .0
    def at_(k):
        if k[2] is None: a = D2R(k[3]); zz = top(k[0] if k[0] < 300 else f) + (.06 if k[3] == 165 else 0); hx = SX - .62 * cos(a); hz_ = zz + .19 - .62 * sin(a); return ((hx - PX) / D, hz_ / D, k[3])
        return k[1:4]
    if f >= 294: a = D2R(176); zz = top(f); return [(SX - .62 * cos(a) - PX) / D, (zz + .19 - .62 * sin(a)) / D, 176]
    for a, b in zip(MAL, MAL[1:]):
        if f < b[0] or b[0] == 400:
            u = min(1, max(0, (f - a[0]) / (b[0] - a[0]))); u = u * u if b[2] is None and a[2] is not None else ease(u); p, q = at_(a), at_(b); return [tri(u, p[i], q[i]) for i in range(3)]
def policeS(f, cam):
    b = sin(f * .30 + 1); r = E_(f, 250, 259); z = tri(r, -2.3, 0) + .10 * bump(f, 260, 5); P_ = V((PX, PY, z)); ht = sum(bump(f, h + 1, 5) for h in HIT); bk = bump(f, 268, 6) + bump(f, 279, 5) + bump(f, 290, 5); ln = E_(f, *LEAN); sk = E_(f, SINK, SINK + 5); hd = .04 + .05 * ht + .012 * b + .03 * sk
    Pr = base(KP, hd, lean_side=-7 * ht + 6 * bk - 5 * ln - 4 * sk + 1.0 * b, head_dy=.02 * ht); Pr['over'] = (); tx, ty, an = swing(f); hip = rch(KP, Pr, 344, -1, .40, 1.06, .10, .26); Pr['arms'] = {1: rch(KP, Pr, 344, 1, tx, ty, .06, .05), -1: B5.mix(ln, rch(KP, Pr, 344, -1, .60, .98 + .04 * b, .10, .12), hip)}; Pr['hat_up'] = round(.09 * ht + .12 * bump(f, 262, 6) + .12 * bump(f, SINK + 4, 7), 3); Pr['hat_tilt'] = round(-3 * ht + 2 * b + 5 * sk, 1)
    e = 'q_up' if f < 268 else 'q_hit' if f < 297 else 'l_b' if f < 299 else 'q_up' if f < 303 else 'q_prd' if f < SINK + 1 else 'q_wor' if f < 331 else 'q_cam'; return (KP, P_, 344, Pr, e, 0.), (tx, ty, an, z)
CR = [(0, 19., 1, -7.6, 7.4, 0), (1, 23., -1, 9.0, 7.0, 0), (2, 27., 1, -11.5, 7.6, 0), (3, 31., -1, 13.0, 7.8, 0)]
CD = [spec('il_c%d' % i, 1.6, **B_, main=m, sec=(250, 240, 220), accent=a, top='sweater', shape=s, build=1.05, tall=1., legs_k=.8, shoe_col=(50, 40, 40), hat=h, hat_col=c, hair='tufts', hair_col=hc, blush=True) for i, (m, a, s, h, c, hc) in enumerate((((40, 130, 160), (250, 200, 60), 'bell', 'beanie', (226, 70, 60), (90, 54, 34)), ((230, 90, 60), (250, 220, 120), 'tube', 'beanie', (250, 200, 70), (40, 32, 34)), ((110, 70, 150), (250, 200, 80), 'egg', 'beanie', (60, 150, 90), (226, 180, 90)), ((60, 120, 70), (250, 220, 120), 'bell', 'beanie', (60, 90, 190), (190, 90, 40))))]
def cars(f, cam):
    R_ = []
    for i, y, s, x0, v, _ in CR:
        x = x0 + s * v * (f - 290) / 30; M4 = Matrix.Translation((x, y, .012 * sin(f * 1.3 + i))) @ Matrix.Rotation(D2R(90 * s), 4, 'Z'); G['cr'][i].matrix_world = M4 if f > 244 else Matrix.Translation(HID)
        if f > 244: Pr = base(CD[i], .05 + .01 * sin(f * .4 + i)); R_.append((CD[i], M4 @ V((-.36, 1.41, .20)), 60 if s > 0 else 300, Pr, 'happy', 0.))
    return R_
def lean_cards(f, cam, L, n0):
    """The camera flies over the two men: lay their cards back to it, or their heads look squashed flat."""
    from mathutils import Matrix as Mx
    t = E_(f, 220, 237)
    for i, q in enumerate(L):
        o = BA_.card(n0 + i); hp = .62 * HT[q[0]]; c = V(q[1]) + V((0, 0, hp)); d = V(cam) - c; a = .85 * t * math.atan2(d.z, math.hypot(d.x, d.y)); o.rotation_euler.x = a; o.location = o.location + Mx.Rotation(o.rotation_euler.z, 3, 'Z') @ V((0, math.sin(a) * hp, hp * (1 - math.cos(a))))
def apply_l(sc, f):
    G['hc'] = {1: (1.4, 0, .3), -1: (1.4, 0, -.3)}
    cam = set_cam(PT, f); bpy.data.materials['sea'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); G['fill'].location = (cam.x - 1.4, cam.y - 2, 4.4); bpy.data.materials['icn'].node_tree.nodes['FRONT'].outputs[0].default_value = front(f); fr = front(f); [setattr(o, 'hide_render', f < FZ[0]) for o in bpy.data.objects if o.name.startswith('icn')]
    G['car'].matrix_world = carM(f); bpy.context.view_layer.update()
    if 'bon' not in G:
        G['car'].matrix_world = carM(SL); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); p = incar(SL, (.04, -1.50, 0)); z = [0.]
        for o in G['car'].children:
            if o.data.materials and o.data.materials[0].name.startswith('carbody'): M_ = o.matrix_world.inverted(); h = o.ray_cast(M_ @ V((p.x, p.y, 2.)), (M_.to_3x3() @ V((0, 0, -1))).normalized()); z.append((o.matrix_world @ h[1]).z if h[0] else 0)
        G['bon'] = max(z); print('bonnet', z); G['car'].matrix_world = carM(f); bpy.context.view_layer.update()
    floes(f); drops(f); sign_(f); G['seal'].matrix_world = sealM(f) if f < 236 else Matrix.Translation(HID); G['fish'].matrix_world = fishM(f) if f > UP[0] else Matrix.Translation(HID); L_ = []
    if f < 252: d, p = driverL(f, cam), policeL(f, cam); belt(f, cam, d); L_ += [p, d]
    if f >= 250: p, (tx, ty, an, z) = policeS(f, cam); L_.append(p); h = off_card(p[1], HT[KP] / 2.69, cam, tx, ty, .12); G['mal'].matrix_world = Matrix.Translation(h) @ Matrix.Rotation(-D2R(an), 4, 'Y')
    else: G['mal'].matrix_world = Matrix.Translation(HID)
    C_ = cars(f, cam); people(C_ + L_, cam); [setattr(BA_.card(i).rotation_euler, 'x', 0) for i in range(len(C_ + L_))]
    if 220 < f < 250: lean_cards(f, cam, L_, len(C_))
if __name__ == '__main__': run('L', 'il_set', build_l, apply_l, PT, F0, F1)

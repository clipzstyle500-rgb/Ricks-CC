#!/usr/bin/env python3
"""Ice road video (UK), take M = shots 4-7, 11.15-20.7 s, frames 334-620 (rendered 326-629 to melt into L and N). One camera path that drives along with the car. Clear gold and blue morning.
"So imagine it's you, in your tiny car, eleven miles from one island to the next. No seat belt, because if the ice opens, you need to get out fast. Then you hear it. Crack. So you put your foot down."
tea on the dashboard > camera rises: tiny red car between two islands > he jumps on the seat with his tea > the seal under the clear ice nods > rings in the tea > CRACK > boot, the car leaps, hat stays in the air
python ice_drive.py --take M --frames 334,420 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/M0334.png"""
import os, sys
if '--take' not in sys.argv: sys.argv += ['--take', 'M']
import ice_hook as IH
from ice_hook import *
import ice_under as IU
from scipy.ndimage import gaussian_filter1d
F0, F1 = 326, 630; RZ = 58; HD = V((sin(D2R(RZ)), -cos(D2R(RZ)), 0)); NB = V((cos(D2R(RZ)), sin(D2R(RZ)), 0))       # way of the car, side behind the car
CRK, LEAP = 572, 606; VC = .125
_sp = np.array([VC * (1 - PQ.ss(540, 563, f)) + (max(0, f - LEAP) * .0125) for f in range(0, 760)]); _sp[:300] = VC; _X = np.cumsum(_sp) - np.cumsum(_sp)[326]; _XC = gaussian_filter1d(_X, 5.0) - .42 * np.array([PQ.ss(607, 615, f) * (1 - PQ.ss(619, 634, f)) for f in range(760)])
def along(f): return float(np.interp(f, range(760), _X))
def spot(f, a=0., b=0., z=0.): return HD * (along(f) + a) + NB * b + V((0, 0, z))
ROWS = [(326, .02, 1.45, 1.70, 0, -.30, 2.05, -.2), (338, .03, 1.43, 1.76, 0, -.40, 2.25, .1), (362, .06, 1.20, 2.75, 0, -.80, 3.20, .5), (390, .0, .75, 5.20, 0, -1.15, 4.50, .3), (418, -.1, .40, 8.00, 0, -1.00, 5.30, 0), (446, .0, .85, 5.00, 0, -.20, 4.20, -.2), (474, .05, 1.28, 2.90, 0, .35, 2.75, -.3), (492, .05, 1.36, 2.55, 0, .50, 2.50, -.2), (512, -.02, .74, 3.35, -.3, .50, 2.95, .1), (530, .05, .98, 2.85, -.2, .30, 2.80, .2), (550, .10, 1.32, 2.05, 0, .0, 2.50, .1), (567, .09, 1.42, 1.64, 0, -.15, 2.40, 0), (588, .18, 1.16, 2.50, 0, -.20, 2.70, -.2), (605, .10, 1.24, 2.10, 0, -.10, 2.40, .1), (630, .15, 1.15, 3.10, 0, .10, 2.20, .2)]
def keys():
    K0 = cam_keys(ROWS, F0, F1); o = []
    for f, c, t, ro, d, L in K0: q = HD * float(np.interp(f, range(760), _XC)); o.append((f, (c[0] + q.x, c[1] + q.y, c[2]), (t[0] + q.x, t[1] + q.y, t[2]), ro, d, L))
    return o
PT = path(keys())
def CV(u): return -1.35 - .09 * u + .22 * sin(u * .9 + 1)
def carM(f):
    lp = E_(f, LEAP, LEAP + 5) * (1 - E_(f, LEAP + 12, LEAP + 20)); return Matrix.Translation(spot(f, 1.25, 0, .010 * sin(f * 1.7) * (1 - E_(f, 545, 562)) + .05 * bump(f, LEAP + 3, 5))) @ Matrix.Rotation(D2R(RZ), 4, 'Z') @ Matrix.Rotation(D2R(-5.5 * lp + .5 * sin(f * 1.1) * (1 - E_(f, 545, 562)) + 1.3 * bump(f, 562, 8)), 4, 'X')
IH.carM = carM
def inc(f, p): return carM(f) @ (V(p) + V((0, 1.25, 0)))


# ---------------------------------------------------------------- set
def flag_hit(u):
    """frames in which the pole stands right above his hat"""
    n = 0
    for f in range(F0, F1, 2):
        c = cam_at(PT, f); C, T = V(c[0]), V(c[1]); d = (T - C).normalized(); r = d.cross(V((0, 0, 1))).normalized(); q = lambda p: (p - C).dot(r) / (p - C).dot(d); H = inc(f, DS) + V((0, 0, 1.)); P_ = HD * u + NB * 3.1; n += 2 * (abs(q(P_) - q(H)) < .30 / (H - C).dot(d))
    return n
def morning(sc):
    skyworld(sc); nt = sc.world.node_tree; r = next(n for n in nt.nodes if n.type == 'VALTORGB').color_ramp.elements
    for e in r: e.position = e.position * .62
    for e, c in zip(r, ((.50, .52, .60), (1.0, .74, .40), (1.0, .66, .42), (.78, .66, .66), (.34, .52, .80), (.07, .22, .58))): e.color = (*c, 1)
    for n in nt.nodes:
        if n.type == 'MIX' and tuple(round(v, 2) for v in n.inputs[7].default_value)[:3] == (1.0, .52, .36): n.inputs[7].default_value = (1.0, .88, .78, 1)
def clear(m):
    """look through the ice: dark clear places let you see the water below; snow and white cracks do not. A band beside the road is blown free of snow, so the seal shows"""
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']; col = b.inputs['Base Color'].links[0].from_socket; g = N('ShaderNodeNewGeometry'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 6; L(g.outputs['Position'], n.inputs['Vector'])
    def mth(op, x, y):
        q = N('ShaderNodeMath'); q.operation = op
        for k, v in enumerate((x, y)):
            if isinstance(v, (int, float)): q.inputs[k].default_value = v
            else: L(v, q.inputs[k])
        return q.outputs[0]
    def rng(v, a, b_, c, d, t='SMOOTHSTEP'):
        r = N('ShaderNodeMapRange'); r.interpolation_type = t; L(v, r.inputs['Value'])
        for k, q in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d)): r.inputs[k].default_value = q
        return r.outputs[0]
    def dot(w): d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = w; L(g.outputs['Position'], d.inputs[0]); return d.outputs['Value']
    wob = mth('MULTIPLY', mth('SUBTRACT', n.outputs[0], .5), 1.6); v = mth('ADD', dot(NB), wob); u = mth('ADD', dot(HD), wob); a0, a1 = along(492), along(534); msk = mth('MULTIPLY', mth('MULTIPLY', rng(v, -4.2, -3.5, 0, 1), rng(v, -1.3, -.8, 1, 0)), mth('MULTIPLY', rng(u, a0 - 2.5, a0 - 1.4, 0, 1), rng(u, a1 + 1.2, a1 + 2.4, 1, 0)))
    k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.inputs[7].default_value = (.008, .10, .13, 1); L(mth('MULTIPLY', msk, .86), k.inputs[0]); L(col, k.inputs[6]); L(k.outputs[2], b.inputs['Base Color']); bw = N('ShaderNodeRGBToBW'); L(k.outputs[2], bw.inputs[0]); L(rng(bw.outputs[0], .09, .40, .36, 1, 'LINEAR'), b.inputs['Alpha']); return m
ISL = [(-15., 62., 17., 1.0), (46., 58., 19., 1.25)]
def hill(x, y):
    h = -.35
    for cx, cy, w, k in ISL: u = ((x - cx) / w) ** 2 + ((y - cy) / 13) ** 2; h = max(h, -.35 + k * (4.4 * math.exp(-u * 1.3) + .9 * math.exp(-u * 1.3) * sin(x * .5 + cx) * cos(y * .4) + 1.1 * max(0, 1 - u) ** .5 * (u < 1)))
    return h
def chunk(p, r, rr, mat):
    """broken piece of ice: an uneven slab, never a cube"""
    import bmesh
    b = bmesh.new()
    for _ in range(13): a = rr.uniform(0, 6.283); q = rr.uniform(.55, 1.5); b.verts.new((r * q * cos(a), r * q * .8 * sin(a), r * rr.uniform(-.3, .55)))
    bmesh.ops.convex_hull(b, input=b.verts); m = bpy.data.meshes.new('chk'); b.to_mesh(m); b.free(); m.materials.append(mat); o = bpy.data.objects.new('chk', m); bpy.context.collection.objects.link(o); o.location = (p.x, p.y, r * .15); o.rotation_euler = (rr.uniform(-.5, .5), rr.uniform(-.5, .5), rr.uniform(0, 6))
FLG = [-18.]
while FLG[-1] < 58: FLG.append(min(np.arange(FLG[-1] + 4.5, FLG[-1] + 9, .25), key=lambda u: (max(0, flag_hit(u) - 6), abs(u - FLG[-1] - 6.5))))
def build_m():
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(8); K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; morning(sc)
    ice, sd = clear(icemat('ice')), icemat('icesd', True); snow = BS.tex_mat('snw', 'noise', (.74, .80, .90), (.95, .95, .97), scale=5, bump=.3)
    wp(Z.grid('icb', -140, 200, -60, 190, 60, 50, lambda x, y: 0., ice)); dp = Z.grid('dpw', -140, 200, -60, 190, 4, 4, lambda x, y: -2.6, IU.emis('dpw', (.012, .12, .17), 1.)); dp.visible_shadow = False
    Z.grid('cst', -45, 80, 38, 88, 150, 60, hill, snow); AH.LIB['fir'] = AH.load(AH.S_['fir']); n = 0
    while n < 120:
        cx, cy, w, k = ISL[n % 2]; x, y = cx + rr.uniform(-1, 1) * w, cy + rr.uniform(-.9, 1) * 12; h = hill(x, y)
        if h > .5: AH.place('fir', rr.uniform(2.8, 5.6), x, y, h - .2, rr.uniform(0, 360)); n += 1
    lit, wood = flat('lit', (1, .72, .28), .5, emit=2.0), flat('hwd', (.20, .09, .05), .8); cl = [flat('hc%d' % i, c, .75) for i, c in enumerate(((.66, .05, .04), (.92, .54, .08), (.07, .26, .50), (.10, .36, .26)))]
    for i, (x, y, s, a) in enumerate(((-26, 52.5, 1.5, 16), (-20, 50.4, 1.7, 8), (-13.5, 50., 1.5, -4), (-7, 51.3, 1.6, -12), (34, 48.5, 1.6, 14), (41, 46.2, 1.8, 6), (48.5, 46., 1.6, -6), (56, 47.5, 1.7, -14))): hut(x, y, max(.0, min(hill(x + q * s, y - r * s) for q in (-1, 0, 1) for r in (0, 1.1))) - .12, s, a, cl[i % 4], snow, lit, wood)
    lx, ly = 51.5, 55.; lz = hill(lx, ly) - .2; wh, rd = flat('lhw', (.90, .88, .86), .6), flat('lhr', (.76, .04, .03), .6)
    for i in range(6): sweep('lhs', [(lx, ly, lz + 1.9 * i), (lx, ly, lz + 1.9 * (i + 1))], 1.25 - .09 * i, (rd, wh)[i % 2], 24)
    sweep('lhs', [(lx, ly, lz + 11.4), (lx, ly, lz + 11.7)], 1.15, wood, 24); sweep('lhs', [(lx, ly, lz + 11.7), (lx, ly, lz + 13.0)], .62, lit, 20); ball((lx, ly, lz + 13.1), .85, rd, (1, 1, .8), 20)
    # ---- the ice road: low snow bank behind, poles with flags, ice blocks
    R_ = Matrix((( HD.x, NB.x, 0, 0), (HD.y, NB.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); bk = lambda u, v: -.10 + .52 * math.exp(-((v - 3.35 - .22 * sin(u * .9) - .12 * sin(u * 2.3 + 1)) / (.42 + .12 * sin(u * 1.7))) ** 2) * (.72 + .26 * sin(u * 1.3) + .20 * sin(u * 3.1 + 2 * v) + .10 * sin(u * 7 + 5 * v)); o = Z.grid('bnk', -22, 62, 2.0, 4.8, 520, 26, bk, snow); o.data.transform(R_)
    pw, of = flat('pw', (.28, .16, .08), .8), flat('ofl', (.96, .24, .02), .6, emit=.10)
    for i, u in enumerate(FLG):
        if i == 5: continue                                                                # this flag stood right behind his hat (frames 500-515)
        p = HD * float(u) + NB * 3.1; box((p.x, p.y, .85), (.055, .055, 1.9), pw); mesh('flg', [(p.x + .03, p.y, 1.78), (p.x + .62, p.y - .05, 1.70 + .05 * sin(i)), (p.x + .60, p.y + .04, 1.32), (p.x + .03, p.y, 1.38)], [(0, 1, 2, 3)], of)
    for _ in range(90): p = HD * rr.uniform(-20, 60) + NB * rr.choice((rr.uniform(4.2, 16), rr.uniform(4.2, 9))); r = rr.uniform(.08, .34); chunk(p, r, rr, sd if rr.random() < .6 else snow)
    IH.car(); G['cup'] = grp('cup', made(lambda: [AH.put(m) for n, m in AH.load(AH.S_['cup'])])); tm = flat('tea', (.40, .14, .03), .10); nr, na = 14, 40; vs = [(0, 0, 0)] + [(.056 * (i + 1) / nr * cos(a), .056 * (i + 1) / nr * sin(a), 0) for i in range(nr) for a in np.linspace(0, 6.2832, na, endpoint=False)]; fs = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [(1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na) for i in range(nr - 1) for j in range(na)]; t = mesh('teas', vs, fs, tm, True); t.parent = G['cup']; t.location = (0, 0, .098); G['tea'] = t
    G['seal'] = grp('seal', made(IU.seal))
    for o in G['seal'].children:
        for m in o.data.materials:
            b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); l = b.inputs['Base Color'].links
            if l: m.node_tree.links.new(l[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9
    dk_, pl_ = flat('crk', (.001, .012, .024), .3), flat('crl', (.50, .74, .80), .6, emit=.03); r2 = random.Random(4); n = 110; n = 440; fz = [sum(r2.uniform(-.5, .5) * 0 + a * sin(i * q + p) for a, q, p in ((.10, .11, 1), (.055, .27, 2), (.03, .61, .5), (.016, 1.7, 3))) + r2.uniform(-.012, .012) for i in range(n)]; u0 = along(CRK); pt = []
    for i in range(n): u = 8 - 15 * i / (n - 1); pt.append((u, CV(u) + fz[i], .024 * (1 + .45 * sin(i * .07) + .3 * sin(i * .31)) * r2.uniform(.75, 1.25)))
    G['cpt'] = [(u0, pt, 0)] ; G['crk'] = [mesh('crk', [(0, 0, 0)] * (2 * n), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], m) for m in (pl_, dk_)]
    for k in range(11):                                                                    # side branches
        i0 = 30 + 36 * k; u, v, w = pt[i0]; s = (-1) ** k; ln_ = r2.uniform(.45, 1.2); br = [(u - ln_ * .035 * j + .02 * sin(j * .8 + k), v + s * ln_ * .030 * j + .035 * sin(j * .5 + k) + r2.uniform(-.008, .008), .013 * (1 - j / 40)) for j in range(41)]; G['cpt'].append((u0, br, i0)); G['crk'] += [mesh('crk', [(0, 0, 0)] * 82, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)], m) for m in (pl_, dk_)]
    dm = bpy.data.materials.new('drpw'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.80, .92, .96, 1); b.inputs['Roughness'].default_value = .2; G['dr'] = [ball(HID[:], .03, dm, seg=10) for _ in range(260)]; G['td'] = [ball(HID[:], .03, tm, seg=10) for _ in range(40)]
    lights(sc); s = bpy.data.objects['sun'].data; s.color = (1, .78, .52); s.energy = 3.8; s = bpy.data.objects['key'].data; s.color = (1, .93, .86); s.energy = 1.9; return sc


# ---------------------------------------------------------------- things
GRAB, JMP, SIT, PUT = 463, 474, 526, 540
def dash(f): return inc(f, (.02, G['dsh'][0], G['dsh'][1]))
def rings(f):
    v = []; a = .0012 * (1 - E_(f, 540, 548)) + .0068 * E_(f, 548, 556) * (1 + .5 * bump(f, CRK + 3, 9)); nr, na = 14, 40; v += [0, 0, a * sin(f * .9)]
    for i in range(nr):
        r = (i + 1) / nr; z = a * sin(f * .9 - r * 15) * (1 - .3 * r)
        for g in np.linspace(0, 6.2832, na, endpoint=False): v += [.056 * r * cos(g), .056 * r * sin(g), z]
    G['tea'].data.vertices.foreach_set('co', v); G['tea'].data.update()
def crack(f):
    k = ease(seg(f, CRK - 3, CRK + 8)) if f < CRK + 8 else 1.
    for j, (u0, pt, i0) in enumerate(G['cpt']):
        n = len(pt); h = k * 445 - i0 if i0 == 0 else min(n, (k * 445 - i0) * .5)
        for q, (wk, zz) in enumerate(((1.9, .006), (1., .010))):
            o = G['crk'][2 * j + q]; v = []; o.hide_render = h < 1
            for i, (a, b, w) in enumerate(pt): i2 = min(i, max(0, int(h))); a, b, w = pt[min(n - 1, i2)]; w *= wk * min(1, max(0, (h - i) / 14)); p = HD * (u0 + a) + NB * b; v += [p.x - NB.x * w, p.y - NB.y * w, zz, p.x + NB.x * w, p.y + NB.y * w, zz]
            o.data.vertices.foreach_set('co', v); o.data.update()
def drops(f, cup):
    D_ = G['dr']; n = 0; r = random.Random(3)
    for _ in range(120):                                                                   # ice dust out of the crack
        u = r.uniform(-7, 7); t0 = CRK - 3 + 11 * (8 - u) / 15 + r.uniform(0, 2); s = (f - t0) / 30; z = .02 + r.uniform(1.0, 3.2) * s - 4.9 * s * s; q = r.uniform(.4, 1.1); vx, vy = r.uniform(-.5, .5), r.uniform(-.5, .5)
        if s > 0 and z > 0: p = HD * (along(CRK) + u + vx * s) + NB * (CV(u) + vy * s); o = D_[n]; n += 1; o.location = (p.x, p.y, z); o.scale = (.022 * q,) * 3
    for j in range(110):                                                                   # wheels throw ice when the car leaps
        t0 = LEAP + r.uniform(0, 16); s = (f - t0) / 30; a, vz, q = r.uniform(-4.5, -1.2), r.uniform(.8, 3.0), r.uniform(.4, 1.3); z = .05 + vz * s - 4.9 * s * s; b = r.choice((-.62, .62)) + r.uniform(-.25, .25)
        if s > 0 and z > 0 and n < len(D_): p = spot(t0, -1.2 + a * s, b); o = D_[n]; n += 1; o.location = (p.x, p.y, z); o.scale = (.024 * q,) * 3
    [setattr(o, 'location', HID) for o in D_[n:]]; T_ = G['td']; n = 0
    for t0 in (JMP + 5, JMP + 12, SIT + 5):
        for _ in range(12):
            s = (f - t0 - r.uniform(0, 2)) / 30; vx, vy, vz, q = r.uniform(-.5, .5), r.uniform(-.5, .3), r.uniform(.8, 2.0), r.uniform(.3, .7)
            if 0 < s < .6 and n < len(T_): o = T_[n]; n += 1; o.location = cup[int(t0)] + V((vx * s, vy * s, .2 + vz * s - 4.9 * s * s)); o.scale = (.026 * q,) * 3
    [setattr(o, 'location', HID) for o in T_[n:]]
ex('m_brave', 'shocked', mouth='smile', brow=.07, tilt=-.5, pupil=(.55, .05)); ex('m_cup', 'shocked', mouth='smile', brow=.07, tilt=-.3, pupil=(.5, .75)); ex('m_hero', 'happy', mouth='smile', brow=.03, tilt=.5); ex('m_up', 'shocked', mouth='o', brow=.08, tilt=-.6, pupil=(.2, -.6)); ex('m_seal', 'shocked', mouth='wavy', brow=.10, tilt=-1.1, pupil=(.1, .95)); ex('m_still', 'shocked', mouth='line', brow=.05, tilt=-.6, pupil=(.6, .75)); ex('m_eyl', 'shocked', mouth='line', brow=.07, tilt=-.8, pupil=(-.9, .0)); ex('m_eyr', 'shocked', mouth='line', brow=.07, tilt=-.8, pupil=(.9, .0)); ex('m_big', 'shocked', mouth='o', brow=.13, tilt=-1.2, pupil=(.0, -.1)); ex('m_back', 'shocked', mouth='wavy', brow=.12, tilt=-1.2, pupil=(.85, -.5)); ex('m_tee', 'angry', mouth='teeth', brow=.0, tilt=.7, pupil=(.5, .0)); ex('m_go', 'shocked', mouth='teeth', brow=.08, tilt=-.8, pupil=(.6, 0)); ex('m_b', 'shocked', eyes='closed', mouth='smile', brow=.06); ex('m_b2', 'shocked', eyes='closed', mouth='line', brow=.06)
AN = 30
def person(f, cam):
    b = sin(f * .28); D = HT[KD] / 2.69; cr = bump(f, JMP - 2, 7); j = ease(seg(f, JMP, JMP + 10)); dn = E_(f, SIT, SIT + 7); up = j * (1 - dn); arc = bump(f, JMP + 5, 6); st = E_(f, 542, 556) * (1 - E_(f, CRK - 2, CRK + 2)); jl = bump(f, CRK + 3, 6); rai = E_(f, 594, 601) * (1 - E_(f, 601, 605)); stp = bump(f, 606, 5); lp = E_(f, LEAP, LEAP + 6)
    P_ = inc(f, DS) + V((0, 0, .42 * up + .20 * arc - .05 * cr * (1 - j) + .05 * jl)); hd = .05 + (.010 * b) * (1 - st) + .12 * cr * (1 - j) + .12 * bump(f, JMP + 12, 5) * up + .03 * stp; lean = 1.5 * b * (1 - st) + 3 * cr - 4 * up + 9 * lp * (1 - E_(f, 618, 628)) * -1 + 5 * rai
    Pr = base(KD, hd, lean_side=lean, head_dy=-.02 * jl); kn = 1 - up; Pr['legs'] = {s: B5.mix(E_(up, 0, 1), [(s * .44, -.16 + .03 * sin(f * .5 + s), .26), (s * .36, .50, .30)], legs(KD, hd)[s]) for s in S1}
    if rai + stp > .01: Pr['legs'][1] = [(.52, tri(rai, -.16, -.52), .30), (.86, tri(rai, .40, -.64), .36)]
    # hands: wheel, cup on the dashboard, cup high in the air
    dsp = dash(f); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); w = dsp - P_; cx, cz = w.dot(rt) / D, w.z / D; g = E_(f, GRAB - 7, GRAB); rel = E_(f, PUT - 6, PUT); hi = E_(f, JMP, JMP + 11) * (1 - E_(f, SIT, SIT + 8)); hx, hz_ = tri(hi, cx, .98), tri(hi, cz + .05 + .10 * bump(f, GRAB + 5, 7), 1.98 + .03 * b); WH = {-1: (-.72, 1.68), 1: (.62, 1.02)}                 # near elbow on the door, hand up: never across the chest (it looked like a seat belt)
    in_ = g * (1 - E_(f, PUT, PUT + 8)); tx = tri(in_, WH[1][0], hx - .02); ty = tri(in_, WH[1][1], hz_)
    l = {k: tri(up, WH[-1][k], (-.72, 1.66)[k]) for k in (0, 1)}; Pr['arms'] = {-1: rch(KD, Pr, AN, -1, l[0], l[1] + .02 * b * up + .03 * (1 - up) * (1 - st) * abs(sin(f * .33)), tri(up, .30, .10), .10), 1: rch(KD, Pr, AN, 1, tx, ty, .10, .08)}
    Pr['hat_up'] = round(.10 * jl + .12 * bump(f, JMP + 9, 6) + .42 * bump(f, LEAP + 7, 9), 3); Pr['hat_tilt'] = round(2 * b * (1 - st) - 14 * bump(f, LEAP + 7, 9) + 4 * arc, 1)
    e = 'm_cup' if f < 342 else 'm_brave' if f < 384 else 'm_b' if f < 386 else 'm_brave' if f < 455 else 'm_cup' if f < JMP else 'm_up' if f < JMP + 10 else 'm_hero' if f < 510 else 'm_seal' if f < 531 else 'm_b2' if f < 533 else 'm_still' if f < 551 else 'm_eyl' if f < 560 else 'm_eyr' if f < CRK - 1 else 'm_big' if f < 582 else 'm_back' if f < 594 else 'm_tee' if f < LEAP + 2 else 'm_go'
    return (KD, P_, AN, Pr, e, 0.), off_card(P_, D, cam, hx, hz_, .13)
def cupM(f, h):
    held = GRAB <= f < PUT; p = h if held else dash(f); rt_ = 0 if held else (1 - E_(f, 545, 560)) * .010; return Matrix.Translation(p + V((rt_ * sin(f * 2.9), rt_ * cos(f * 2.3), abs(rt_ * sin(f * 3.7)) + .0))) @ Matrix.Rotation(D2R(5 * sin(f * 2.1) * rt_ * 50 + (9 * sin(f * .8) * bump(f, JMP + 8, 10) if held else 0)), 4, 'Y') @ Matrix.Rotation(D2R(200), 4, 'Z') @ Matrix.Scale(1.9, 4)
SB = (-.35, -2.15)
def sealM(f):
    k = E_(f, 482, 500) * (1 - E_(f, 534, 556)); nod = bump(f, 514, 5) + bump(f, 524, 5); p = spot(f, SB[0] + 1.3 * (E_(f, 480, 500) - 1) - 1.5 * E_(f, 534, 560), SB[1], tri(k, -3.4, -.86)); return Matrix.Translation(p) @ Matrix.Rotation(D2R(-12 * k + 9 * nod + 3 * sin(f * .2)), 4, 'Y') @ Matrix.Rotation(D2R(-6), 4, 'Z') @ Matrix.Rotation(D2R(-22), 4, 'X') @ Matrix.Scale(1.45, 4)
def find_dash(sc):
    """top of the dashboard in front of the driver, in car coordinates"""
    G['car'].matrix_world = Matrix(); bpy.context.view_layer.update(); best = []
    for y in np.arange(-.75, -.10, .05):
        z = []
        for o in G['car'].children:
            if o.type != 'MESH': continue
            M_ = o.matrix_world.inverted(); h = o.ray_cast(M_ @ V((.02, float(y) + 1.25, 2.)), (M_.to_3x3() @ V((0, 0, -1))).normalized())
            if h[0]: z.append(((o.matrix_world @ h[1]).z, o.data.materials[0].name if o.data.materials else ''))
        best.append((round(float(y), 2), max(z) if z else None))
    print('dash', best); q = [b for b in best if b[1]]; y = -.40; G['dsh'] = (y, min(q, key=lambda b: abs(b[0] - y))[1][0])
def apply_m(sc, f):
    cam = set_cam(PT, f); G['fill'].location = (cam.x - 1.4, cam.y - 2, 4.4); c0 = spot(f); G['fill'].rotation_euler = (c0 + V((0, 0, .9)) - G['fill'].location).to_track_quat('-Z', 'Y').to_euler()
    if 'dsh' not in G: find_dash(sc)
    if 'cups' not in G: G['cups'] = {t: person(t, V(cam_at(PT, t)[0]))[1] for t in (JMP + 5, JMP + 12, SIT + 5)}
    G['car'].matrix_world = carM(f); rings(f); crack(f); p, h = person(f, cam); G['cup'].matrix_world = cupM(f, h); G['seal'].matrix_world = sealM(f); drops(f, G['cups']); people([p], cam)
if __name__ == '__main__': run('M', 'im_set', build_m, apply_m, PT, F0, F1)

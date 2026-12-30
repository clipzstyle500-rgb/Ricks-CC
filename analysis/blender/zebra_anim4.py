#!/usr/bin/env python3
"""Zebra cows video, takes E + F: shots 13-15 (26.1-32.8 s). Same farm as zebra_anim.py ... zebra_anim3.py.
E, frames 782-894: a shaking crate > she opens it > a hundred frogs jump out, past the camera and into her bathtub on the lawn > she stands there in her bathrobe, one foot up
F, frames 872-988: "Nice zebras" over the fence with a frog on her head > the camera falls back > the farmer waves kindly > ribbit
python zebra_anim4.py --take E --frames 800,830 | --range 782 895  [--scale 66.67] [--samples 6]  -> $GTFR/E0800.png ;  --cam = only measure the camera
Models (Sketchfab, CC Attribution): "Frog" by Micow.Chiang, "Classic Bathtub" by renderartestudio, "Chicken Character" by JordanBrayne."""
import zebra_anim3 as Z3
from zebra_anim3 import *
import frog_kit as FK
TAKE = opt('--take', 'E'); q = random.Random(33)
KO = KN; KN = 'zf_lady_nohat_b'; RS.S[KN] = dict(RS.S[KO], brow_under=True); HT[KN] = HT[KL]; B5.SPEC[KN] = KN; T.DM[KN] = HT[KN] / 2.69; T.H[KN] = HT[KN]     # new name: drawings are kept on disk by name
KR = 'zf_lady_robe_b'; RS.S[KR] = dict(RS.S[KN], top='robe', main=(250, 150, 180), sec=(255, 246, 240)); HT[KR] = HT[KL]; B5.SPEC[KR] = KR; T.DM[KR] = HT[KR] / 2.69; T.H[KR] = HT[KR]
CR = V((10.0, -.55, 0)); CW, CD, CH = 1.20, .86, .72; LA_ = V((11.0, -.42, 0)); TB = V((6.95, -.10, 0)); TRZ = 28.; LB_ = V((5.72, -.42, 0)); LC_ = V((4.92, -.42, 0)); FC_ = V((3.22, -.80, 0)); SC_ = V((7.35, 1.00, 0))
OPEN0, OPEN1 = 795, 808; HF = .30                                                         # words: buys 806, hundred 814, frogs 821, They 841, move 851, bathtub 864, Nice 884-922, again 934, loud 964-972


# ------------------------------------------------------------------ models
_ball, _box, MC = ball, box, {}
def _copy(k, fn, mat):                                                                     # one mesh, many copies: much faster than the add operator in a full scene
    if k not in MC: o = fn(); MC[k] = o.data.copy(); MC[k].materials.clear(); bpy.data.objects.remove(o)
    m = MC[k].copy(); m.materials.append(mat); o = bpy.data.objects.new(m.name, m); bpy.context.collection.objects.link(o); return o
def ball(loc, r, mat, s=(1, 1, 1), seg=32): o = _copy(seg, lambda: _ball((0, 0, 0), 1, mat, (1, 1, 1), seg), mat); o.location = loc; o.scale = [r * v for v in s]; return o
def box(c, size, mat): o = _copy('b', lambda: _box((0, 0, 0), (1, 1, 1), mat), mat); o.location = c; o.scale = size; return o
def crate():
    wd, dk = P('crw', 'wood_planks', .5, (1.0, .74, .44), .5), flat('crd', (.035, .05, .02), .8); w, d, h = CW / 2, CD / 2, CH
    box((0, 0, .03), (CW, CD, .05), wd); [box((x, y, h / 2), (.08, .08, h), wd) for x in (-w, w) for y in (-d, d)]
    for i in range(4):
        z = .11 + i * .175; [box((0, y, z), (CW, .028, .125), wd) for y in (-d - .03, d + .03)]; [box((x, 0, z), (.028, CD, .125), wd) for x in (-w - .03, w + .03)]
    [sweep('crn', [(x, -d - .046, z), (x, -d - .056, z)], .013, flat('crn', (.30, .30, .32), .3, metal=.8), 8) for x in (-w + .03, w - .03) for z in (.11, .285, .46, .635)]
def lid():
    wd = bpy.data.materials['crw']; [box((0, -CD * (i + .5) / 5, .02), (CW + .10, CD / 5 - .012, .035), wd) for i in range(5)]; [box((x, -CD / 2, .05), (.08, CD, .03), wd) for x in (-.42, .42)]; sweep('lkn', [(-.10, -CD + .03, .05), (-.07, -CD + .03, .12), (.07, -CD + .03, .12), (.10, -CD + .03, .05)], .016, flat('lkm', (.62, .40, .10), .3, metal=.8), 10)
def bath():
    for n, m in load('7427e2c0c32c44b89deb058f6583742a'): put(m, Matrix.Scale(.98, 4))
    fm = flat('foam', (.93, .95, .97), .55); rr = random.Random(4)
    for i in range(70): a, r = rr.uniform(0, 6.28), rr.random() ** .5; ball((.62 * r * cos(a), .24 * r * sin(a), .53 + rr.uniform(-.02, .04)), rr.uniform(.05, .10), fm, (1, 1, .7), 14)
    yl, be, bl = flat('duy', (.95, .68, .03), .3), flat('duo', (.92, .25, .02), .35), flat('dub', (.01, .01, .01), .1); ball((-.50, -.16, .63), .085, yl, (1.25, 1, .8), 24); ball((-.55, -.17, .735), .060, yl, seg=24); ball((-.605, -.18, .728), .026, be, (1.4, 1, .5), 16); [ball((-.590, -.17 + s * .034, .752), .011, bl, seg=10) for s in S1]
def screen():
    wd, a, b = P('scw', 'wood_planks', .4, (1.0, .70, .40), .4), flat('sca', (.95, .60, .68), .7), flat('scb', (.96, .90, .82), .7); W_, H_ = .62, 1.62
    box((-.30, .02, H_ + .055), (.44, .20, .03), wd)
    for i, (x0, y0, x1, y1) in enumerate(((-.95, .16, -.36, 0), (-.36, 0, .24, .18), (.24, .18, .84, .02))):
        p, r = V((x0, y0, 0)), V((x1, y1, 0)); d = (r - p); L = d.length; an = math.atan2(d.y, d.x); R_ = Matrix.Rotation(an, 3, 'Z')
        for c, s, m in [((.03, 0, H_ / 2 + .03), (.05, .04, H_), wd), ((L - .03, 0, H_ / 2 + .03), (.05, .04, H_), wd), ((L / 2, 0, H_ + .01), (L, .05, .06), wd), ((L / 2, 0, .16), (L, .04, .05), wd)] + [((.06 + (L - .12) * (k + .5) / 6, 0, H_ / 2 + .09), ((L - .12) / 6, .016, H_ - .16), (a, b)[k % 2]) for k in range(6)]: o = box(p + R_ @ V(c), s, m); o.rotation_euler.z = an
def stool():
    wd, t1, t2 = P('stw', 'wood_planks', .4, (1.0, .74, .46), .4), flat('tw1', (.97, .93, .88), .85), flat('tw2', (.95, .55, .66), .85); lathe('sto', [(0, .40), (.19, .40), (.20, .42), (.20, .45), (.18, .465), (0, .465)], wd, 40); [sweep('stl', [(.12 * cos(a), .12 * sin(a), .41), (.17 * cos(a), .17 * sin(a), 0)], .020, wd, 10) for a in (.5, 2.6, 4.7)]; [ball((0, 0, .50 + .065 * i), .15, t, (1.05, .85, .24), 28) for i, t in enumerate((t1, t2, t1))]
def mat_():
    lathe('mat', [(0, .035), (.40, .035), (.43, .02), (.43, .0)], flat('bma', (.95, .62, .70), .9), 48); lathe('matr', [(.30, .036), (.32, .044), (.34, .036)], flat('bmb', (.97, .93, .88), .9), 48)
def cap_():
    pk, wt = flat('cpk', (.90, .22, .42), .4), flat('cwt', (.97, .94, .92), .5); o = ball((0, 0, .09), .27, pk, (1, 1, .82), 36); N_ = 90; v = []
    for r, z in ((.262, .055), (.315, .015), (.30, -.02), (.25, .02)): v += [((r + .022 * sin(18 * a)) * cos(a), (r + .022 * sin(18 * a)) * sin(a), z + .012 * cos(18 * a)) for a in np.arange(N_) * 2 * pi / N_]
    mesh('cpf', v, [(i * N_ + j, i * N_ + (j + 1) % N_, (i + 1) * N_ + (j + 1) % N_, (i + 1) * N_ + j) for i in range(3) for j in range(N_)], pk, True)
    for i in range(26): z = 1 - (i + .5) / 26 * .85; r = math.sqrt(1 - z * z); a = i * 2.4; ball((.27 * r * cos(a), .27 * r * sin(a), .09 + .27 * .82 * z), .030, wt, seg=12)
def brush_():
    wd, br = bpy.data.materials['stw'], flat('bbr', (.97, .92, .80), .8); sweep('bbh', [(0, 0, -.12), (0, 0, .30), (.02, 0, .52)], lambda t: .020 + .004 * sin(t * 6), wd, 12); ball((.03, 0, .60), .085, wd, (.42, .75, 1.25), 24); [sweep('bbb', [(.05, y, z), (.115, y * 1.15, z)], .014, br, 6) for y in np.linspace(-.045, .045, 4) for z in np.linspace(.53, .67, 6)]


# ------------------------------------------------------------------ the frogs: every frog is a list of jumps
def tubw(x, y, z): a = D2R(TRZ); return TB + V((x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z))
def frogs_():
    rr = random.Random(7); L = []; cols = ((1, 1, 1), (1.18, 1.02, .75), (.78, 1.0, .85), (1.05, 1.08, 1.0)); slots = []
    for lay, (n, z) in enumerate(((15, .52), (13, .635), (7, .75), (4, .85))):                       # places in the tub, three layers of frogs
        for i in range(n): a = i * 2.4 + lay; r = ((i + .5) / n) ** .5 * (1 - .20 * lay); slots.append((tubw(.55 * r * cos(a), .15 * r * sin(a), z), lay))
    order = slots                                                                          # nobody sits on the thin rim: a frog there hangs in the air
    spots = [V((x, y, 0)) for x, y in ((6.15, -.95), (6.60, -1.15), (7.55, -1.05), (8.05, -.60), (8.35, -1.3), (7.95, .35), (8.6, .15), (5.35, .35), (6.10, .55), (8.9, -.75))] + [V((9.25, -.25, 0)), V((8.02, -.12, .67))]
    for i in range(100):
        s = rr.uniform(.85, 1.12); c = cols[i % 4]; j = []; pre = i < 12; ground = i >= len(order) and i < len(order) + len(spots); st = V((CR.x + rr.uniform(-.42, .42), CR.y + rr.uniform(-.24, .24), rr.uniform(.42, .62)))
        if pre: L.append(dict(p=order[i][0], j=[], s=s, c=c, ph=rr.uniform(0, 6.28), slot=1, rz=rr.uniform(-.7, .7))); continue
        end = order[i][0] if i < len(order) else spots[i - len(order)] if ground else V((rr.uniform(5.0, 9.4), rr.uniform(-1.7, 1.9), 0)); t0 = 806 + (i - 12) * .62 + rr.uniform(-1, 1); p = st; k = 0
        if i >= len(order) + len(spots):                                                    # the rest: everywhere on the lawn, some come past the camera
            w = i % 4; end = V((rr.uniform(9.0, 10.5), rr.uniform(-2.5, -1.7), 0)) if w == 0 else V((rr.uniform(8.3, 9.6), rr.uniform(-2.3, -1.4), 0)) if w == 1 else V((rr.uniform(8.2, 9.3), rr.uniform(.6, 2.2), 0)) if w == 2 else V((rr.uniform(6.9, 8.6), rr.uniform(-2.3, -1.4), 0)); t0 = 806 + (i - len(order) - len(spots)) * .95 + rr.uniform(-1, 1)
        intub = i < len(order); last = V((end.x, end.y, 0)) + (V((rr.uniform(.35, .75), -rr.uniform(.62, 1.05), 0)) if intub or end.z > .3 else V((0, 0, 0))); d = V((last.x - p.x, last.y - p.y, 0)); n = max(1, round(d.length / rr.uniform(.78, .98)))
        for h in range(n):
            u = (h + 1) / n; g = V((lerp(st.x, last.x, u), lerp(st.y, last.y, u), 0)) + (V((rr.uniform(-.12, .12), rr.uniform(-.40, .34), 0)) if h < n - 1 else V((0, 0, 0))); g.z = hz(g.x, g.y) + .03; T_ = rr.uniform(9.5, 11.5) + (4 if h == 0 else 0); j.append((t0, t0 + T_, p.copy(), g, .85 + rr.uniform(0, .35) if h == 0 else rr.uniform(.30, .46))); t0 += T_ + rr.uniform(1.5, 3.); p = g
        if intub or end.z > .3: j.append((t0, t0 + 11.5, p.copy(), end.copy(), .72 + end.z * .35)); p = end
        L.append(dict(p=st, j=j, s=s, c=c, ph=rr.uniform(0, 6.28), slot=int(intub), rz=rr.uniform(-.8, .8)))
    return L
FR_ = frogs_(); GSP = [V((x, y, 0)) for x, y in ((6.15, -.95), (6.60, -1.15), (7.55, -1.05), (8.05, -.60), (8.35, -1.3), (6.10, .55)) + (((3.55, -1.9), (4.50, -1.75), (4.05, -1.55), (5.15, -1.5), (2.72, -1.5), (4.40, -1.15), (5.55, -.9)) if TAKE == 'F' else ())]
def croak(f, ph, per=46): t = (f + ph * 40) % per; return sin(pi * t / 12) if t < 12 else 0.
def frog(i, f):
    """place, turn (x, z), size, mesh of frog i in take E."""
    a = FR_[i]; h = HF * a['s']; B = G['fb']; sit = lambda k: B['sit'][int(round(3 * k))]; j = a['j']
    if not j: b = .012 * sin(f * .35 + a['ph']); return a['p'] + V((0, 0, b)), (0, 0, a['rz'] + .15 * sin(f * .09 + a['ph'])), (h, h, h), sit(croak(f, a['ph']))
    if f < j[0][0]: b = .03 * abs(sin(f * .6 + a['ph'])); return a['p'] + V((0, 0, b)), (0, 0, a['rz']), (h, h, h), sit(0)
    prev = None
    for t0, t1, p0, p1, H_ in j:
        dr = math.atan2(p1.x - p0.x, -(p1.y - p0.y))
        if f < t0: return prev[0], (0, 0, lerpa(prev[1], dr, seg(f, prev[2], t0))), sq(h, f - prev[2]), sit(0)
        if f <= t1: u = (f - t0) / (t1 - t0); p = p0.lerp(p1, u); p.z = lerp(p0.z, p1.z, u) + 4 * H_ * u * (1 - u); vz = (p1.z - p0.z) + 4 * H_ * (1 - 2 * u); hv = max(.35, (p1 - p0).xy.length); g = min(1, u / .22) * (1 - .85 * seg(u, .62, 1)); return p, (-.75 * math.atan2(vz, hv), 0, dr), (h, h, h), B['jump'][int(round(6 * g))]
        prev = (p1, dr, t1)
    p, dr, t1 = prev; t = f - t1; fin = a['rz']; dip = -.10 * math.exp(-t / 5) * cos(t * .5) if a['slot'] else 0; return p + V((0, 0, dip + (.012 * sin(f * .35 + a['ph']) if a['slot'] else 0))), (0, 0, lerpa(dr, fin, ease(min(1, t / 12)))), sq(h, t), sit(croak(f, a['ph']) if t > 8 else 0)
def lerpa(a, b, t): return a + ((b - a + pi) % (2 * pi) - pi) * t
def sq(h, t): k = .28 * math.exp(-t / 2.6) * cos(t * .9); return (h * (1 + .5 * k), h * (1 + .5 * k), h * (1 - k))
def set_frog(o, r): p, ro, s, m = r; o.data = m; o.location = p; o.rotation_euler = ro; o.scale = s


def build4():
    sc = Z3.build3()
    for o in bpy.data.objects:                                                             # the fan is gone: show the fence and the sunflowers again
        if o.type == 'MESH' and o.hide_render and abs(o.matrix_world.translation.x - FAN.x) < 2.6 and abs(o.matrix_world.translation.y - FAN.y) < 2.4 and ((o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('pwf', 'pstw')) or o.data.name.startswith('sunf')): o.hide_render = False
    for k in ('fan', 'lvb', 'lva', 'hat'): G[k].location = HID
    G['blade'].matrix_world = Matrix.Translation(HID)
    for o in G['fl']: o.hide_render = True
    for o in [*G['bits'], *G['spl'], *G['hens']]: o.location = HID
    for x in (CR, LA_, LB_, LC_, FC_):                                                     # low grass where people and the crate stand
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.name.startswith(('gp', 'ball', 'st', 'Sphere')) and max(o.dimensions) < 1.2 and (o.matrix_world.translation - x).xy.length < (.62 if x is CR else .34) and o.matrix_world.translation.z < .3: o.hide_render = x is CR or o.dimensions.z > .16 and o.data.name.startswith('gp')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.name.startswith(('gp', 'ball', 'st', 'Sphere')) and max(o.dimensions) < 1.2 and -.05 < o.matrix_world.translation.z < .3:
            r = o.matrix_world.translation - TB; a = D2R(-TRZ); x, y = r.x * cos(a) - r.y * sin(a), r.x * sin(a) + r.y * cos(a)
            if (x / .95) ** 2 + (y / .52) ** 2 < 1 or (o.matrix_world.translation - V((8.02, -.12, 0))).xy.length < .28 or (o.matrix_world.translation - LB_).xy.length < .74 or (not o.data.name.startswith('gp') and any((o.matrix_world.translation - w).xy.length < .34 for w in GSP)): o.hide_render = True
    for x in (LA_, LC_, FC_) if TAKE == 'F' else (LA_,):                                   # shoes stay visible: nothing grows on or right in front of them
        if (x is LA_) != (TAKE == 'E'): continue
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.name.startswith(('gp', 'ball', 'st', 'Sphere')) and max(o.dimensions) < 1.2:
                r = o.matrix_world.translation - x
                if abs(r.x) < .42 and -.62 < r.y < .22 and -.05 < o.matrix_world.translation.z < .3: o.hide_render = True
    G['cr'] = grp('crate', made(crate)); G['cr'].location = CR; G['ld'] = grp('lid', made(lid)); G['tb'] = grp('bath', made(bath)); G['tb'].location = TB; G['tb'].rotation_euler = (0, 0, D2R(TRZ)); G['sc'] = grp('screen', made(screen)); G['sc'].location = SC_; G['sto'] = grp('stool', made(stool)); G['sto'].location = (8.02, -.12, 0); G['mt'] = grp('mat', made(mat_)); G['mt'].location = (LB_.x + .02, LB_.y - .04, 0); G['mt'].scale = (1.15, .9, 1); G['cap'] = grp('cap', made(cap_)); G['bb'] = grp('bbrush', made(brush_))
    G['fb'] = FK.bakes(); G['fr'] = []
    for i in range(108): o = put(G['fb']['sit'][0]); c = FR_[i % 100]['c']; o.color = (*c, 1); o.location = HID; G['fr'].append(o)
    bm = bpy.data.materials.new('bub'); bm.use_nodes = True; nt = bm.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; lw, rp, tr, em, mx, ot = [N_('ShaderNode' + k) for k in ('LayerWeight', 'ValToRGB', 'BsdfTransparent', 'Emission', 'MixShader', 'OutputMaterial')]; lw.inputs['Blend'].default_value = .5
    e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .55, (.03, .03, .03, 1), .95, (.85, .85, .85, 1); em.inputs['Color'].default_value = (.80, .93, 1, 1); em.inputs['Strength'].default_value = .95; [nt.links.new(a, b) for a, b in ((lw.outputs['Facing'], rp.inputs['Fac']), (rp.outputs['Color'], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], ot.inputs['Surface']))]
    G['bub'] = [ball(HID[:], 1, bm, seg=24) for _ in range(22)]; G['bbr'] = [q.uniform(.020, .048) for _ in G['bub']]; G['bbv'] = [(q.uniform(-.7, .7), q.uniform(-.25, .25), q.uniform(0, 1), q.uniform(.012, .02), q.uniform(0, 6)) for _ in G['bub']]
    wa = flat('wat', (.75, .88, .96), .05); G['sps'] = [ball(HID[:], q.uniform(.012, .026), wa, seg=10) for _ in range(90)]
    pw, ps = bpy.data.materials['pwf'], bpy.data.materials['pstw']; pts = [(4.44, 1.15), (4.24, .10), (4.05, -.95)]; G['mt'].location = HID if TAKE == 'F' else G['mt'].location; G['fence'] = made(lambda: [box((x, y, .45), (.11, .11, .96), ps) for x, y in pts] + [box((x, y, .95), (.32, .32, .045), ps) for x, y in pts])
    for (x0, y0), (x1, y1) in zip([(4.5, 2.0)] + pts, pts):
        for h in (.30, .66): a, b = V((x0 - .07, y0, h)), V((x1 - .07, y1, h)); o = box((a + b) / 2, ((b - a).length - .004, .035, .12), pw); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler(); G['fence'].append(o)
    if TAKE == 'E': [setattr(o, 'hide_render', True) for o in G['fence']]
    import wifi_road as WR; gn = flat('fgs', (.10, .32, .04), .7); fc = [flat('fl4%d' % i, c, .55) for i, c in enumerate(((.95, .93, .88), (.97, .62, .05), (.92, .30, .42)))]; rr = random.Random(12)    # flowers in front, so the lawn is never empty
    pr = [made(lambda i=i: [ball((.045 * cos(a), .045 * sin(a), .17), .031, fc[i], (1, 1, .45), 10) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .178), .024, fc[1 if i != 1 else 2], seg=10), sweep('st', [(0, 0, 0), (.01, 0, .17)], .006, gn, 5)] + [ball((.05 * j, .01, .05), .045, gn, (1, .35, .18), 10) for j in S1]) for i in range(3)]; FL = [[], [], []]
    for _ in range(260 if TAKE == 'E' else 110):
        x, y = (rr.uniform(4.9, 11.2), rr.uniform(-3.3, -1.12)) if TAKE == 'E' else (rr.uniform(2.7, 5.5), rr.uniform(-3.1, -.95))
        if TAKE == 'E' and x > 9.2 and y < -2.35 or any((V((x, y, 0)) - w).xy.length < .30 for w in GSP + [LC_, FC_]) or any(abs(x - w.x) < .42 and -.62 < y - w.y < .22 for w in ((LA_,) if TAKE == 'E' else (LC_, FC_))) or any(abs(x - a) + abs(y - b) < .17 for l in FL for a, b, *_ in l): continue
        FL[rr.choice((0, 0, 1, 1, 2))].append((x, y, hz(x, y), rr.uniform(0, 360), rr.uniform(.85, 1.35)))
    def bunch():                                                                            # the kind farmer waves flowers at her
        cs = (2, 0, 2, 1, 2, 0, 2); pts = [(0, 0, .40)] + [(.115 * cos(a), .07 * sin(a), .33 + .02 * (i % 2)) for i, a in enumerate(np.arange(0, 6.2, 1.047))]
        for i, (x, y, z) in zip(cs, pts):
            [ball((x + .046 * cos(a), y - .01, z + .046 * sin(a)), .034, fc[i], (1, .55, 1), 12) for a in np.arange(0, 6.2, 1.047)]; ball((x, y - .03, z), .026, fc[1 if i != 1 else 2], seg=12); sweep('bst', [(0, 0, -.10), (x * .3, y * .3, z * .45), (x, y, z)], .009, gn, 6)
        [ball((sx * .07, -.02, .14), .06, gn, (.5, .3, 1.2), 12) for sx in S1]
    G['bun'] = grp('bun', made(bunch))
    for p, l in zip(pr, FL): WR.dup_now(p, l); [setattr(o, 'location', HID) for o in p]
    return sc


# ------------------------------------------------------------------ camera: one smooth path per take
KEYS = {'E': [(774, (10.38, -2.78, .78), (10.76, -.5, .98), 1.0, 2.2, 1.08), (790, (10.33, -3.04, .80), (10.70, -.5, 1.02), .8, 2.5, 1.03), (804, (10.14, -3.34, .88), (10.56, -.5, 1.14), .4, 2.9, .97), (818, (9.72, -3.92, 1.0), (10.14, -.5, 1.18), -.2, 3.4, .94), (832, (8.82, -4.48, 1.12), (9.05, -.45, 1.04), -.8, 3.6, .94), (846, (7.62, -4.62, 1.20), (7.62, -.35, 1.00), -.6, 3.6, .96), (860, (6.68, -4.08, 1.24), (6.54, -.2, .92), 0, 3.4, .99), (876, (6.16, -3.28, 1.27), (6.22, -.2, .94), .5, 3.0, 1.03), (892, (5.97, -2.84, 1.30), (6.15, -.2, .97), .8, 2.7, 1.07), (902, (5.90, -2.66, 1.32), (6.13, -.2, .99), .9, 2.5, 1.09)],
        'F': [(864, (4.54, -2.86, 1.30), (4.86, -.4, 1.30), .8, 2.5, 1.04), (882, (4.60, -2.50, 1.38), (4.86, -.4, 1.38), .6, 2.1, 1.08), (902, (4.66, -2.16, 1.44), (4.88, -.4, 1.45), .3, 1.8, 1.12), (920, (4.63, -2.05, 1.46), (4.84, -.4, 1.46), 0, 1.7, 1.12), (936, (4.52, -2.62, 1.41), (4.68, -.3, 1.39), -.4, 2.3, 1.04), (952, (4.30, -3.50, 1.34), (4.34, -.2, 1.25), -.5, 3.0, .98), (968, (4.07, -4.22, 1.29), (4.07, -.2, 1.17), -.3, 3.4, .96), (984, (3.96, -4.56, 1.27), (4.00, -.2, 1.14), 0, 3.7, .95), (998, (3.90, -4.76, 1.26), (3.98, -.2, 1.13), .1, 3.9, .95)]}
def path(k): t = np.array([x[0] for x in KEYS[k]]); return [CubicSpline(t, np.array([np.atleast_1d(x[i]) for x in KEYS[k]]), bc_type='natural') for i in (1, 2, 3, 4)], PchipInterpolator(t, [x[5] for x in KEYS[k]])
SP4 = {k: path(k) for k in KEYS}
def camera4(f): S, _ = SP4[TAKE]; return V(S[0](f)), V(S[1](f)), float(S[2](f)[0]), float(S[3](f)[0])


# ------------------------------------------------------------------ acting
E['hope'] = dict(E['happy'], mouth='smile', pupil=(-.5, -.5)); E['yay'] = dict(E['happy'], mouth='laugh', pupil=(-.6, -.2)); E['yay2'] = dict(E['happy'], mouth='grin', pupil=(-.7, -.2)); E['frz'] = dict(E['shocked'], mouth='o', pupil=(.6, -.55)); E['frz2'] = dict(E['shocked'], mouth='wavy', pupil=(.6, -.55)); E['rol'] = dict(E['smug'], eyes='half', mouth='teeth', brow=.0, one_up=True, look=-.2, pupil=(0, .9)); E['kind'] = dict(E['happy'], mouth='smile', pupil=(.7, .0)); E['kind2'] = dict(E['happy'], mouth='grin', pupil=(.7, .0))
def shake(f): return (1 - E_(f, 800, 806)) * (.5 + .5 * abs(sin(f * .23)))
def lidang(f): return .05 * shake(f) * abs(sin(f * 1.5)) + 1.95 * E_(f, OPEN0, OPEN1) + .16 * math.exp(-max(0, f - OPEN1) / 5) * sin(max(0, f - OPEN1) * .8)
def cratepos(f): s = shake(f); return CR + V((.014 * s * sin(f * 1.7), 0, .018 * s * abs(sin(f * 1.3)))), .022 * s * sin(f * 1.9)
def lady_a(f, cam):
    k = KN; D = HT[k] / 2.69; b = sin(f * .19); ang = 332.; Pr = dict(RR.idle(0), breathe=0); jo = E_(f, 809, 817); hop = abs(sin((f - 812) * .30)) * jo; hd = .04 + .012 * b + .05 * bump(f, 794, 8) + .06 * jo * (1 - hop); Pr['hip_dy'] = hd; Pr['lean_side'] = -9 * (1 - E_(f, 797, 808)) + 2 * b + 4 * jo * sin(f * .3); Pr['head_dy'] = -.02 * b - .03 * hop
    Pr['legs'] = {s: [(s * .12, .47 - .5 * hd, .08), (s * .15, 1 - hd / .84, 0)] for s in S1}; P0 = LA_.copy(); P0.z = .05 + .13 * hop; a = lidang(f); cp, _ = cratepos(f); e = cp + V((CW / 2 - .02, CD / 2 - CD * cos(a), CH + .06 + CD * sin(a))); hx, hy = on_card(P0, D, cam, e); hx = max(-1.05, min(-.35, hx)); hy = max(.75, min(1.9, hy))
    up = {s: rch(k, Pr, ang, s, -s * .72 + .08 * sin(f * .5 + s), 1.86 + .10 * hop, .06, .05) for s in S1}; hold = rch(k, Pr, ang, 1, hx, hy, .08, .06); hip = [(-.44, .24, .06), (-.24, .50, .14)]; Pr['arms'] = {1: B5.mix(jo, hold, up[1]), -1: B5.mix(jo, hip, up[-1])}
    ex = 'hope' if f < 806 else blink(f, 806, 'hope', 'yay') if f < 812 else ('yay', 'yay2')[(f // 5) % 2]; return k, P0, ang, Pr, ex, 0.
def lady_b(f, cam):
    """Frozen: one foot up over the tub, bath brush in the hand, only small shaking and the eyes move."""
    k = KR; b = sin(f * .21); sh = .010 * sin(f * 1.6); Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = .03 + .008 * b; Pr['lean_side'] = -5 + 1.2 * b + .5 * sin(f * 1.6); Pr['head_dy'] = -.015 * b; Pr['legs'] = {-1: [(-.10, .45, .06), (-.12, 1 - Pr['hip_dy'] / .84, 0)], 1: [(.34, .10 + .02 * b, .12), (.50 + sh, .52 + .03 * b, .10)]}
    G['brt'] = (.80 + sh, 1.36 + .02 * b); Pr['arms'] = {1: rch(k, Pr, 28, 1, *G['brt'], .10, .06), -1: [(-.46, .24, .06), (-.24, .50 + .01 * b, .14)]}; return k, LB_ + V((0, 0, .085)), 28., Pr, 'frz' if f < 868 else blink(f, 868, 'frz', 'frz2'), 0.
def rms4():
    if 'rm4' not in G: import librosa; y, sr = librosa.load(VO, sr=24000, offset=29.0, duration=2.2); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rm4'] = v / np.percentile(v[14:52], 95)
    return G['rm4']
def lady_c(f, cam):
    k = KN; b = sin(f * .2); ang = 330.; Pr = dict(RR.idle(0), breathe=0); i = f - 870; tk = rms4()[i] if 0 <= i < len(rms4()) else 0; nod = sin(pi * seg(f, 884, 896)) + .8 * sin(pi * seg(f, 900, 918)); Pr['hip_dy'] = .03 + .01 * b; Pr['lean_side'] = -5 + 1.2 * b - 3 * nod; Pr['head_dy'] = .03 * nod - .012 * b; Pr['legs'] = {s: [(s * .12, .455, .08), (s * .15, 1 - Pr['hip_dy'] / .84, 0)] for s in S1}
    fold = {-1: [(-.46, .24, .06), (-.22, .48, .14)], 1: rch(k, Pr, ang, 1, -.72, .98 + .02 * b, .10, .06)}; Pr['arms'] = fold; r_ = ('o', 'teeth', 'line') if tk < .55 else ('grin_open', 'teeth', 'o'); sp_ = 884 <= f < 923 and tk > .13
    ex = 'mean_' + (r_[(f // 2 * 7) % 3] if sp_ else 'teeth') if f < 928 else blink(f, 932, 'mean_teeth', 'rol') if f < 955 else blink(f, 960, 'rol', 'mean_line'); return k, LC_ + V((0, 0, .05)), ang, Pr, ex, 0.
def farmer_c(f, cam):
    k = KF; b = sin(f * .17); ang = 16.; Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = .04 + .012 * b; Pr['lean_side'] = 3 + 1.5 * b; Pr['head_dy'] = -.012 * b; Pr['legs'] = {s: [(s * .12, .455, .10), (s * .15, 1 - Pr['hip_dy'] / .82, 0)] for s in S1}; w = sin((f - 930) * .42) * E_(f, 928, 938); G['wv'] = (1.02 + .08 * w, 1.60 - .06 * w, w); Pr['arms'] = {1: rch(k, Pr, ang, 1, *G['wv'][:2], .12, .10), -1: [(-.46, .24, .06), (-.30, .52, .12)]}; return k, FC_ + V((0, 0, .05)), ang, Pr, 'kind2' if f < 958 else blink(f, 958, 'kind2', 'kind'), 0.


def hair_top(L_, cam):
    """Where a frog sits on her curls: read from the drawing itself (middle of the head, top of the hair), whole frog in front of the card so it can't sink into the hair."""
    k, P_, ang, Pr, e, _ = L_; W, H = 560, 600; P2 = dict(Pr); im = RR.draw_rig(RS.S[k], round(ang / 2) * 2 % 360, P2, e, (W, H)); a = np.array(im)[..., 3] > 128; u = .42 * W * .62; g = H * RR.GROUND; r = np.where(a.any(1))[0][0]; b = a[r:r + int(1.0 * u)]; w = b.sum(1); i = int(np.argmax(w)); xs = np.where(b[i])[0]; cx = (xs[0] + xs[-1]) / 2; top = np.median([np.where(a[:, int(cx) + d])[0][0] for d in range(-14, 15)])
    D = HT[k] / 2.69; n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); return P_ + rt * ((cx - W / 2) / u * D) + V((0, 0, (g - top) / u * D - .085)) + n * .19


def apply4(sc, f):
    cam, tgt, roll, foc = camera4(f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2R(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(SP4[TAKE][1](f)); G['fill'].location = (cam.x - 1.4, min(-5.5, cam.y - 2), 4.4); G['zb'].outputs[0].default_value = .60; ch = 2 * pi * f / 16
    for i, cw in enumerate(G['cows']):
        if i in RUN: x, y, rz = COW3[i]; runcow(cw, x, y, hz(x, y), rz + 3 * sin(f * .06 + i), 0, 0., [(0, 0)] * 4, .25 * sin(f * .06 + i), .08 * sin(f * .12 + i), sin(f * .2 + i)); Z2.neck_set(G['neck'][RUN.index(i)], cw); continue
        movecow(cw, .15 * sin(f * .045 + i), .05 * sin(f * .2 + i), sin(f * .15 + i), .008 * sin(f * .13 + i))
        if i in HERD: a = cw['b']; w = cw['jw']; a[:, 0] += .030 * sin(ch) * w; a[:, 2] -= .026 * (.5 + .5 * cos(ch)) * w; me = cw['o'].data; me.vertices.foreach_set('co', a.ravel()); me.update()
    act = [lady_a(f, cam)] if TAKE == 'E' and f < 846 else [lady_b(f, cam)] if TAKE == 'E' else [farmer_c(f, cam), lady_c(f, cam)]; RA = []
    for k, P_, ang, Pr, e, rot in act:
        o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * HT[k]); o['rot'] = 0.; RA.append(o)
    B5._old_place(RA, tuple(cam))
    if TAKE == 'F': x, y, w = G['wv']; G['bun'].location = off_card(FC_ + V((0, 0, .05)), HT[KF] / 2.69, cam, x, y, .05); G['bun'].rotation_euler = (0, .30 + .20 * w, 0); G['bun'].scale = (1.25,) * 3
    else: G['bun'].location = HID
    # crate and lid
    cp, cr = cratepos(f); G['cr'].location = cp; G['cr'].rotation_euler = (0, cr, 0); l = G['ld']; l.location = cp + V((0, CD / 2 + .02, CH + .01)); l.rotation_euler = (-lidang(f), cr, 0)
    # chickens: the one with the hat sits on the screen, three more pick on the lawn
    B = G['hb']
    for i, h in enumerate(G['hens']):
        t = (f * .9 + 13 * i) % 40; pk = 0 if t < 16 else sin(pi * (t - 16) / 24); m = B['idle'] if pk < .15 else B['peck'][min(3, int(pk * 4))]; pl = [(SC_.x - .30, SC_.y + .02, 1.688, 0), (8.75, 1.35, 0, 1.2), (9.5, 1.15, 0, -1.), (6.2, 1.7, 0, .6)]
        if i > 3 or (i == 0 and TAKE == 'F'): h.location = HID; h.matrix_world = Matrix.Translation(HID); continue
        x, y, z, rz = pl[i]; h.data = B['idle'] if i == 0 else m; h.matrix_world = Matrix.Translation((x, y, z + (hz(x, y) if i else 0))) @ Matrix.Rotation(rz + .25 * sin(f * .09 + i), 4, 'Z') @ Matrix.Rotation(.06 * sin(f * .23 + i), 4, 'X') @ Matrix.Scale(HK * (.80 if i == 0 else .9), 4)
        if i == 0: M_ = h.matrix_world; ht = G['hat']; ht.rotation_mode = 'QUATERNION'; ht.rotation_quaternion = M_.to_quaternion(); ht.location = M_ @ G['htop']; ht.scale = (.42,) * 3
    if TAKE == 'F': G['hat'].location = HID
    # frogs
    if TAKE == 'E':
        for i in range(100):
            r = frog(i, f); o = G['fr'][i]; set_frog(o, r); o.hide_render = (r[0] - cam).length < .75
        i = 24; p, ro, s, m = frog(i, f); M_ = Matrix.Translation(p) @ Euler(ro).to_matrix().to_4x4(); G['cap'].matrix_world = M_ @ Matrix.Translation((0, -.10 * s[1], .665 * s[2])) @ Matrix.Rotation(.22, 4, 'X') @ Matrix.Scale(HF * 1.02, 4)
    else:
        L_ = act[1]; tp = hair_top(L_, cam); k = .55 * bump(f, 896, 6) + 1.0 * (bump(f, 976, 7) + bump(f, 944, 5) * .5); G['cap'].location = HID; ho = .035 * bump(f, 976, 5); yw = .18 * sin(f * .07)
        L4 = [(tp + V((0, 0, ho)), (0, 0, yw), 1.10, min(1, k)), (V((4.24, .12, .974)), (0, 0, .25 + .15 * sin(f * .06)), .82, croak(f, .4)), (V((5.55, -.75, .02)), (0, 0, -.5), 1.0, croak(f, 2.)), (V((5.75, .15, .02)), (0, 0, .2), 1.1, croak(f, .8)), (V((4.40, -1.00, .02)), (0, 0, .4), .95, croak(f, 1.6)), (V((2.72, -1.35, .02)), (0, 0, .6), 1.0, croak(f, .1)), (V((3.55, -1.75, .02)), (0, 0, .5), 1.05, croak(f, .9)), (V((4.50, -1.60, .02)), (0, 0, -.4), 1.1, croak(f, .3)), (V((4.05, -1.42, .02)), (0, 0, .1), .9, croak(f, 1.3)), (V((5.15, -1.35, .02)), (0, 0, .7), 1.0, croak(f, 1.9))]
        for o in G['fr']: o.location = HID
        for o, (p, ro, s, k) in zip(G['fr'], L4): h = HF * s; b = .01 * sin(f * .33 + p.x * 9); set_frog(o, (p, ro, (h * (1 - b), h * (1 - b), h * (1 + b)), G['fb']['sit'][int(round(3 * min(1, k)))]))
    # bubbles over the tub, drops when a frog lands in it, bath brush in her hand
    for o, (x, y, t0, v, ph), br in zip(G['bub'], G['bbv'], G['bbr']): u = (t0 + f * v) % 1; o.location = tubw(x + .06 * sin(f * .1 + ph), y, .80 + 1.25 * u) if TAKE == 'E' and f > 826 else HID; s = br * min(1, u * 6, (1 - u) * 10); o.scale = (s,) * 3
    for o in G['sps']: o.location = HID
    n = 0
    if TAKE == 'E':
        for a in FR_:
            if a['slot'] and a['j'] and 0 < f - a['j'][-1][1] < 13:
                t = (f - a['j'][-1][1]) / 30; p = a['j'][-1][3]
                for w in range(7):
                    if n < 90: an = w * .9 + a['ph']; G['sps'][n].location = p + V((.75 * cos(an) * t, .6 * sin(an) * t, .05 + 1.9 * t * (.7 + .3 * sin(w * 2)) - 4.9 * t * t)); n += 1
    if TAKE == 'E' and f >= 846: L_ = act[0]; D = HT[KR] / 2.69; G['bb'].location = off_card(L_[1], D, cam, *G['brt'], -.04); G['bb'].rotation_euler = (0, .30 + .03 * sin(f * 1.6), 0)
    else: G['bb'].location = HID


if __name__ == '__main__':
    F0, F1 = (782, 894) if TAKE == 'E' else (872, 988)
    if '--cam' in A_:
        for n, v in (('camera', camera4), ('F0', F0), ('F1', F1)): setattr(Z2, n, v)
        Z2.measure(); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = build4(); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (TAKE, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply4(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

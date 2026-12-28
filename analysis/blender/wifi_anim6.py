#!/usr/bin/env python3
"""Wi-Fi road shots 25-28 (49.50-58.64 s, frames 1485-1759). Three camera travels.
K  1485-1586  shot 25: a plain red round sign, three cars race past, it spins like a top
L  1574-1698  shots 26-27: over the happy slow queue > down to four people with phones, they turn them round: a sad grey Wi-Fi sign on each
M  1686-1774  shot 28: the painter's room by candle light, he lifts the blanket: the old turtle in her tiny bed
python wifi_anim6.py --frames K1500,M1750 | --range K 1485 1586 | --room OUT.png  [--scale 66.67] [--samples 6]"""
import wifi_anim5 as Y5
from wifi_anim5 import *
A = Y5.A; Z = Y5.Y4.Z; RO = V((400, 0, -150))                                              # the room stands far under the street, so only its own lamps light it


# ------------------------------------------------------------------ models
def sign6():
    """Round road sign, plain red with a white rim, no words: disc turns on its pole. Origin = foot of the pole."""
    rd, wt, bk, wd = flat('sg_r', (.80, .025, .02), .3), flat('sg_w', (.93, .92, .88), .35), flat('sg_b', (.45, .47, .50), .4), flat('sg_p', (.78, .78, .80), .3)
    def disc():
        for s in S1:
            for nm, pr, m in (('sd', [(0, .020), (.375, .020), (.375, 0)], rd), ('sw', [(.372, 0), (.372, .024), (.44, .024), (.455, .012), (.455, 0)], wt)): o = lathe(nm, pr, m, 48); o.rotation_euler = (s * math.pi / 2, 0, 0)
        box((0, 0, -.462), (.10, .075, .05), bk)
    p = group('sgp', made(lambda: [sweep('sp', [(0, 0, 0), (0, 0, 1.27)], .034, wd, 14), ball((0, 0, .02), .10, flat('sgs', (.42, .36, .28), .8), (1, 1, .45), 14)])); return p, group('sgd', made(disc))
def phone6(i):
    """Phone: coloured back on -y ... the other side shows one sad grey Wi-Fi sign with a little unhappy face."""
    e = bpy.data.objects.new('ph6', None); bpy.context.collection.objects.link(e); Z.cover(e, i); y = -.0135; gr, dk = flat('p6g', (.30, .33, .38), .5), flat('p6d', (.03, .03, .04), .5); sc_ = flat('p6s', (.70, .78, .86), .4, emit=.35)
    def mk():
        box((0, -.0115, 0), (.093, .003, .187), sc_)
        for k in range(3): r = .022 + .0165 * k; sweep('p6a', [(r * math.sin(a), y, -.030 + r * math.cos(a)) for a in [math.radians(q) for q in range(-46, 47, 6)]], .0044, gr, 6)
        ball((0, y, -.040), .017, gr, (1, .22, 1), 18); [ball((s * .0060, y - .0040, -.0365), .0024, dk, (1, .4, 1), 8) for s in S1]; sweep('p6m', [(.0075 * math.sin(a), y - .0042, -.0520 + .0065 * math.cos(a)) for a in [math.radians(q) for q in range(-75, 76, 15)]], .0014, dk, 5)
    for o in made(mk): mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    return e
BED = V((-.02, 1.50, 0)); MT_ = .30                                                        # bed in the room, top of the mattress
def bed6():
    w = [flat('bd%d' % i, c, .6) for i, c in enumerate(((.60, .30, .10), (.70, .38, .14)))]; wh = flat('bdw', (.90, .88, .82), .8); pw = flat('bdp', (.93, .91, .97), .8)
    for x, h in ((.47, .56), (-.47, .42)):
        for s in S1: sweep('bp', [(x, s * .25, 0), (x, s * .25, h)], .026, w[0], 12); ball((x, s * .25, h + .02), .036, w[1], seg=14)
        for k in range(3): box((x, 0, MT_ - .02 + .075 * k), (.026, .48, .055), w[1])
    [box((0, s * .25, .21), (.94, .030, .09), w[0]) for s in S1]; Z.BUS.bev(box((0, 0, MT_ - .035), (.90, .47, .10), wh), .03); o = ball((.33, 0, MT_ + .035), .1, pw, (1.05, 2.0, .48), 24)
BN, BM = 44, 34
def blanket():
    v = [(0, 0, 0)] * (BN * BM); f = [(i * BM + j, i * BM + j + 1, i * BM + BM + j + 1, i * BM + BM + j) for i in range(BN - 1) for j in range(BM - 1)]; ms = [flat('bl%d' % i, c, .85) for i, c in enumerate(((.80, .06, .08), (.95, .70, .16), (.06, .42, .50), (.92, .88, .78)))]
    o = mesh('blk', v, f, ms[0], True); [o.data.materials.append(m) for m in ms[1:]]
    for n, p in enumerate(o.data.polygons): i, j = n // (BM - 1), n % (BM - 1); p.material_index = 3 if i > BN - 5 else ((i // 7) + 2 * (j // 7)) % 3
    return o
def cap6():
    m, w = flat('ncp', (.10, .30, .72), .8), flat('ncw', (.95, .93, .88), .8); H_ = V((.105, 0, .180)); sweep('nc', bez(H_, H_ + V((-.035, .010, .100)), H_ + V((-.105, .045, .060)), 14), lambda t: .050 * (1 - t) ** .8 + .006, m, 20); ball(H_ + V((-.108, .046, .056)), .021, w, seg=14); sweep('ncr', [H_ + V((.051 * math.cos(a), .051 * math.sin(a), .004 + .010 * math.cos(a) * -1)) for a in [k * math.pi / 12 for k in range(25)]], .013, w, 10, cap=False)
def room6():
    q = random.Random(6); pl = [flat('rf%d' % i, c, .55) for i, c in enumerate(((.47, .24, .09), (.55, .29, .12), (.42, .21, .075)))]; wl = flat('rwl', (.07, .33, .37), .85); wn = [flat('rwn%d' % i, c, .6) for i, c in enumerate(((.62, .34, .14), (.68, .39, .17)))]; wt = flat('rwt', (.90, .87, .80), .6); bm = flat('rbm', (.33, .16, .06), .7)
    box((0, .7, -.05), (5.2, 4.6, .04), flat('rfu', (.16, .07, .03), .8))
    for i in range(15): [box((x, -1.5 + .30 * i, -.02), (2.072, .294, .04), pl[(i + k) % 3]) for k, x in enumerate((-3.83 + .5 * (i % 2), -1.75 + .5 * (i % 2), .33 + .5 * (i % 2), 2.41 + .5 * (i % 2)))]
    box((0, 2.72, 1.5), (5.2, .10, 3.1), wl); [box((s * 2.35, .7, 1.5), (.10, 4.4, 3.1), wl) for s in S1]; box((0, .7, 2.86), (5.2, 4.4, .08), flat('rcl', (.72, .56, .36), .8))
    for k in range(18): box((-2.21 + .26 * k, 2.655, .46), (.25, .03, .92), wn[k % 2])
    for s in S1: [box((s * 2.285, 2.5 - .26 * k, .46), (.03, .25, .92), wn[k % 2]) for k in range(15)]; box((s * 2.27, .7, .95), (.06, 4.2, .06), wt); box((s * 2.27, .7, .06), (.06, 4.2, .12), wt)
    box((0, 2.63, .95), (4.7, .06, .06), wt); box((0, 2.63, .06), (4.7, .05, .12), wt); [box((x, .7, 2.76), (.14, 4.2, .16), bm) for x in (-1.5, 0, 1.5)]
    # window: evening sky, moon, hills, red curtains
    x, z = .60, 1.78; box((x, 2.664, z), (.94, .02, .94), flat('rsk', (.10, .17, .46), .9, emit=.55)); ball((x + .23, 2.65, z + .22), .095, flat('rmn', (1, .93, .70), .8, emit=1.3), (1, .06, 1), 24); [ball((x + a, 2.65, z + b), .011, flat('rst', (1, 1, .9), .8, emit=1.8), (1, .3, 1), 6) for a, b in ((-.32, .30), (-.12, .36), (-.22, .08), (.05, .14), (.36, .02), (-.38, .0))]
    for a, b, r, c in ((-.17, -.33, .165, (.05, .20, .16)), (.21, -.36, .17, (.04, .15, .15))): ball((x + a, 2.655, z + b), r, flat('rhl%.1f' % a, c, .9, emit=.25), (1.45, .02, .8), 24)
    for a, b, sx, sz in ((0, .50, 1.10, .08), (0, -.50, 1.16, .09), (-.51, 0, .08, 1.0), (.51, 0, .08, 1.0), (0, 0, .035, .96), (0, 0, .96, .035)): box((x + a, 2.63 + (.006 if sx < sz else 0), z + b), (sx, .07, sz), wt)
    rc_, dt = flat('rcu', (.78, .05, .06), .85), flat('rcd', (.95, .88, .74), .85)
    for s in S1:
        n, k = 9, 13; v = [(x + s * (.62 - (.40 - .20 * math.sin(math.pi * min(1, i / (n - 1) * 1.05)) ** 1.0 * (i > 0)) * j / (k - 1) * (1 - .35 * (i / (n - 1)))), 2.585 - .030 * math.sin(j * 1.45), z + .60 - 1.18 * i / (n - 1)) for i in range(n) for j in range(k)]; o = mesh('cu', v, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(n - 1) for j in range(k - 1)], rc_, True)
    sweep('crd', [(x - .74, 2.56, z + .62), (x + .74, 2.56, z + .62)], .018, bm, 10); [ball((x + s * .76, 2.56, z + .62), .036, bm, seg=12) for s in S1]
    # rug
    for i, (r, c) in enumerate(((1.02, (.90, .84, .70)), (.90, (.74, .07, .07)), (.68, (.95, .68, .18)), (.50, (.06, .40, .46)), (.27, (.90, .84, .70)))): o = lathe('rug', [(0, .012 + .004 * i), (r - .01, .012 + .004 * i), (r, .004)], flat('rug%d' % i, c, .95), 48); o.location = (.30, 1.25, 0)
    # table: candle, lettuce, brushes in a jar
    tx, ty = -1.42, 1.72; Z.BUS.bev(box((tx, ty, .73), (1.0, .66, .05), wn[1]), .015); [box((tx + sx * .42, ty + sy * .25, .355), (.06, .06, .71), wn[0]) for sx in S1 for sy in S1]; box((tx, ty - .27, .66), (.86, .03, .09), wn[0]); gd = flat('rgd', (.93, .55, .10), .25, metal=.55)
    cx, cy = tx + .10, ty - .14; o = lathe('chd', [(0, 0), (.115, 0), (.125, .022), (.105, .014), (.045, .014), (.045, .055), (.052, .06), (.036, .06), (0, .05)], gd, 28); o.location = (cx, cy, .755); sweep('chr', [(cx + .125 + .034 * math.cos(a), cy, .785 + .034 * math.sin(a)) for a in [k * math.pi / 10 for k in range(21)]], .008, gd, 8, cap=False)
    wx = flat('wax', (.96, .90, .74), .5, emit=.18); sweep('can', [(cx, cy, .80), (cx, cy, 1.00)], .033, wx, 18); [sweep('cdr', [(cx + .033 * math.cos(a), cy + .033 * math.sin(a), 1.0), (cx + .036 * math.cos(a), cy + .036 * math.sin(a), 1.0 - l)], .010, wx, 8) for a, l in ((3.8, .09), (5.0, .13), (5.9, .06))]; sweep('cwk', [(cx, cy, 1.0), (cx + .004, cy, 1.028)], .004, flat('cwk', (.03, .02, .02), .8), 6); G['cdl'] = V((cx, cy, 1.035))
    jr = lathe('jar', [(0, 0), (.055, 0), (.062, .02), (.060, .13), (.066, .14), (.055, .14), (.052, .02), (0, .02)], flat('jar', (.90, .88, .80), .3), 22); jr.location = (tx - .30, ty + .10, .755)
    for a, l, c in ((-.35, .30, (.80, .03, .03)), (.0, .34, (.95, .62, .05)), (.33, .29, (.05, .40, .75))): p = V((tx - .30, ty + .10, .78)); d = V((math.sin(a), .1, math.cos(a))); sweep('brh', [p, p + d * l], .009, wn[1], 8); sweep('brt', [p + d * l, p + d * (l + .025), p + d * (l + .075)], lambda t: .017 * (1 - t) ** .6 + .003, flat('brt%.1f' % a, c, .6), 10)
    # shelf with paint tins
    sx, sz = -1.40, 1.72; Z.BUS.bev(box((sx, 2.52, sz), (1.25, .24, .045), wn[1]), .01); [box((sx + s * .48, 2.58, sz - .09), (.04, .14, .15), wn[0]) for s in S1]
    for i, c in enumerate(((.80, .03, .03), (.95, .64, .06), (.05, .42, .72), (.12, .55, .20))):
        x_ = sx - .45 + .30 * i; o = lathe('tin', [(0, 0), (.095, 0), (.10, .012), (.098, .20), (.104, .212), (.09, .212), (.088, .19), (0, .19)], flat('tin', (.70, .72, .75), .3, metal=.6), 24); o.location = (x_, 2.52, sz + .022); m = flat('tnp%d' % i, c, .3); o = lathe('tnp', [(0, .196), (.089, .196)], m, 24); o.location = (x_, 2.52, sz + .022); o = lathe('tnb', [(.0995, .045), (.1005, .045), (.1005, .15), (.0995, .15)], m, 24); o.location = (x_, 2.52, sz + .022)
        [sweep('tdr', [(x_ + .103 * math.cos(a), 2.52 + .103 * math.sin(a), sz + .235), (x_ + .103 * math.cos(a), 2.52 + .103 * math.sin(a), sz + .235 - l)], .011, m, 8) for a, l in ((4.4, .07 + .02 * i), (4.9, .05))]
    # pictures he painted: turtle and strawberry
    for px, pz, kind in ((1.52, 1.86, 't'), (-.32, 1.95, 's')):
        [box((px + a, 2.655, pz + b), (w, .04 + (.006 if w > h else 0), h), gd) for a, b, w, h in ((0, .25, .56, .05), (0, -.25, .56, .05), (-.255, 0, .05, .5), (.255, 0, .05, .5))]; box((px, 2.662, pz), (.5, .02, .48), flat('pcb' + kind, (.95, .86, .62) if kind == 't' else (.60, .84, .90), .8)); pm = lambda c, n: flat('pc' + n, c, .7)
        if kind == 't': ball((px - .03, 2.648, pz - .02), .13, pm((.50, .28, .08), 'sh'), (1.1, .08, .75), 24); ball((px + .15, 2.648, pz + .02), .05, pm((.22, .48, .12), 'gn'), (1, .15, 1), 16); [ball((px - .03 + a, 2.650, pz - .11), .035, pm((.22, .48, .12), 'gn'), (.8, .15, 1.2), 12) for a in (-.09, .08)]; box((px, 2.650, pz - .18), (.48, .012, .09), pm((.30, .62, .16), 'gr'))
        else: ball((px, 2.648, pz - .02), .12, pm((.82, .04, .05), 'st'), (.95, .10, 1.15), 24); [ball((px + a, 2.640, pz + .11), .045, pm((.10, .45, .06), 'lf'), (1.2, .15, .6), 10) for a in (-.06, 0, .06)]; [ball((px + a, 2.632, pz + b), .009, pm((.98, .85, .40), 'sd'), (1, .6, 1.4), 6) for a, b in ((-.05, .03), (.05, .03), (0, -.02), (-.04, -.07), (.045, -.07), (0, .06), (0, -.11))]
    # right corner: roller, red bucket, sunflower pot, little lamp shelf
    o = lathe('bk6', [(0, .01), (.13, 0), (.165, .29), (.178, .30), (.155, .30), (.15, .25), (0, .25)], flat('bk6', (.72, .74, .76), .3, metal=.7), 26); o.location = (1.62, 2.05, 0); o = lathe('bp6', [(0, .262), (.152, .262)], flat('ypaint6', (.74, .012, .014), .25), 26); o.location = (1.62, 2.05, 0)
    sweep('rp6', [(2.02, 2.20, .12), (2.12, 2.55, 1.55)], .020, wn[1], 10); sweep('rr6', [(1.86, 2.18, .10), (2.18, 2.18, .10)], .075, flat('ypaint6', (.74, .012, .014), .25), 20); sweep('rh6', [(2.02, 2.20, .22), (2.02, 2.10, .22), (1.84, 2.10, .22), (1.84, 2.18, .11)], .010, flat('bk6', (.72, .74, .76), .3, metal=.7), 6)
    o = lathe('pt6', [(0, 0), (.13, 0), (.17, .24), (.19, .25), (.19, .29), (.16, .29), (0, .26)], flat('pt6', (.72, .28, .10), .7), 24); o.location = (-2.0, .95, 0)
    gn = flat('gn6', (.10, .42, .05), .6)
    for a in range(9): d = V((math.cos(a * 2.4), math.sin(a * 2.4), 0)); p = V((-2.0, .95, .27)); sweep('lf6', bez(p, p + d * .10 + V((0, 0, .30)), p + d * .27 + V((0, 0, .20 + .05 * (a % 3))), 10), lambda t: .006 + .024 * math.sin(math.pi * t), gn, 8)
def flame6(): return [sweep('fl6', [(0, 0, .0), (0, 0, .03), (0, 0, .06), (0, 0, .12)], lambda t: .024 * math.sin(math.pi * min(1, .15 + t * .85)) ** .9 + .001, flat('fl6', (1., .55, .10), .5, emit=6.), 14), ball((0, -.012, .035), .011, flat('fi6', (1., .92, .62), .5, emit=10.), (1, 1, 1.9), 12)]
def light6(kind, p, t, e, col, size=1.):
    l = bpy.data.lights.new('L6', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('L6', l); bpy.context.collection.objects.link(o); o.location = RO + V(p); o.visible_camera = False
    if kind == 'AREA': l.size = size; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    else: l.shadow_soft_size = size
    return o
def rooms():
    G['room'] = group('room6', made(room6)); G['bed'] = group('bed6', made(bed6)); G['blk'] = blanket(); G['flm'] = group('flm6', made(flame6)); G['room'].location = RO; G['bed'].location = RO + BED
    G['L6'] = [light6('POINT', G['cdl'] + V((0, -.10, .10)), 0, 16, (1, .62, .26), .05), light6('AREA', (-1.3, -1.6, 2.5), (.2, 1.5, .6), 72, (1, .82, .60), 1.4), light6('AREA', (2.0, -1.4, 1.9), (.2, 1.6, .8), 34, (.62, .76, 1.), 1.6), light6('AREA', (.6, 2.45, 2.3), (.3, 1.3, .3), 11, (.55, .70, 1.), .8)]
    cs = made(cap6); t = G['t5']['head']; G['cap'] = cs
    for o in cs: mw = o.matrix_world.copy(); o.parent = t; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
def build6():
    sc = Y5.build5(); t0 = time.time(); G['sign'] = sign6(); G['ph6'] = [phone6(i) for i in range(4)]; rooms(); q = random.Random(66); G['pet'] = []
    ms = [flat('pt6%d' % i, c, .6) for i, c in enumerate(((.95, .93, .90), (.98, .62, .03), (.92, .16, .38), (.42, .20, .75), (.25, .55, .10)))]; pr = [ball((0, 0, -60), .034, m, (1.3, .8, .12), 10) for m in ms]
    for i in range(54): c = pr[i % 5].copy(); bpy.context.collection.objects.link(c); G['pet'].append((c, i % 3, q.uniform(0, 1), q.uniform(-1, 1), q.uniform(0, 1), q.uniform(0, 6.28)))
    print('SIX %.0fs' % (time.time() - t0)); return sc


# ------------------------------------------------------------------ acting
hide6 = V((0, 0, -60)); SG = (31.0, 2.80)                                                  # the sign: place along the lane, metres to the right
PASSING = ((1513, .62), (1534, .80), (1554, .70)); QT = 640
def sk(i, f): t, v = PASSING[i]; return SG[0] - v * (f - t)
E['sadw'] = dict(eyes='wide', brow=.06, tilt=-1.0, mouth='frown'); E['hope'] = dict(E['happy']); E['tender'] = dict(E['happy'], mouth='smile'); E['lookbed'] = dict(eyes='wide', brow=.04, tilt=-.3, mouth='smile', pupil=(-.7, .8)); E['whisper'] = dict(eyes='half', brow=.05, tilt=.5, mouth='smile')
def signM(f):
    a = lane(SG[0] - .5); b = lane(SG[0] + .5); yaw = -math.atan2((b - a).x, (b - a).y); th = 0; tl = 0; dr = 0
    for (t, v), turns in zip(PASSING, (1.5, 2.5, 3.0)):
        u = f - t - 1
        if u > 0: th += turns * 2 * math.pi * (1 - math.exp(-u / 15)); tl += 15 * math.exp(-u / 12) * math.sin(u * .55); dr = max(dr, 1 - math.exp(-u / 20))
    th += .10 * math.sin(f * .12); return Matrix.Translation(V(rc(SG[0], SG[1], 0))) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(tl + 7 * dr), 4, 'Y') @ Matrix.Rotation(math.radians(.4 * tl), 4, 'X'), th
def mat6(o, s, ax, rock, pitch=0): return onlane(o, s, ax, 1, rock, pitch)
def e_(): return bpy.data.objects.get('porE') or bpy.data.objects.new('porE', None)
def people_k(f, cam):
    out = []; Mc = mat6(G['cars'][0], sk(0, f), 1.2, .5 * math.sin(f * 1.5)); Mj = mat6(G['jet'][0], sk(1, f), 1.45, .5 * math.sin(f * 1.3))
    k, P_, a, Pr, e = driver(570 + (f - 1485), Mc); out.append((k, P_, a, Pr, 'happy')); out.append(Y5.Y4.Y3.f_rich(700 + (f - 1485) % 50, cam, Mj)); return out
# --- take L
def sl(f): return 9.75 - .004 * (f - 1574)
def queue6(f):
    s = sl(f); G['M'] = dict(car=onlane(G['cars'][0], s, 1.2, 1, .3 * math.sin(f * .3)), bus1=onlane(G['bus1'], s + 6.3, 2.6, SB, .5 * math.sin(f * .21)), bus2=onlane(G['bus2'], s + 14.4, 2.6, SB, .5 * math.sin(f * .23 + 1)))
WHO = (('pt_lady', 1.66, (-2.90, 6.95)), ('pt_teen', 1.62, (-1.90, 7.15)), ('pt_kid', 1.12, (-1.00, 6.60))); FLIP = (1674, 1670, 1666)
def phoner(i, f, cam):
    n, h, xy = WHO[i]; D = h / 2.69; t = FLIP[i]; b = math.sin(f * .21 + i * 1.7); u = E_(f, t, t + 7); an = math.sin(math.pi * seg(f, t - 5, t)); jl = math.sin(math.pi * seg(f, t + 5, t + 13)); P_ = V((*xy, 0)); Pr = dict(RR.idle(0), breathe=0); hz = headz(n) / D
    Pr['lean_side'] = 3 * b - 5 * an + 4 * jl; Pr['hip_dy'] = .03 + .025 * b + .05 * an; Pr['air'] = .05 * abs(b) * (1 - u) * (n == 'pt_kid'); Pr['head_dy'] = .03 * u; tx, ty = -.86, hz - .10 + .04 * b + .16 * u - .05 * an
    Pr['arms'] = {-1: T.reach(n, Pr, 10, -1, tx + .02, ty - .10, .10, .06), 1: mixP(u, [(.34, .24, .02), (.30, .48 + .04 * b, .08)], [(.42, .16, .06), (.60, -.04 - .06 * b, .12)])}; X['ph6'][i] = (P_, D, tx, ty, u, an); CROP[n] = -9
    return n, P_, 10, Pr, ('glad' if i % 2 else 'glad2') if f < t - 5 else blink(f, t + 1, 'jumpy', 'sadw') if f >= t - 2 else 'jumpy'
def people_l(f, cam):
    queue6(f); M = G['M']; out = []; q = QT + f - 1574; k, P_, a, Pr, e = driver(q, M['car']); out.append((k, P_, a, Pr, 'happy')); act = ('phone', 'wave', 'phone', 'cheer', 'phone', 'wave')
    for b, st in ((1, 'bus1'), (2, 'bus2')):
        out.append(busman(('dr_bus', 'dr_bus2')[b - 1], q, M[st], 560))
        for i, n in enumerate(PASS[b]):
            if b == 2 and n in ('ps0', 'ps1', 'ps2'): n = {'ps0': 'ps5', 'ps1': 'ps3', 'ps2': 'ps4'}[n]
            r = rider(n, i, q, M[st], -1, act[i], 560); out.append(r); act[i] == 'phone' and X['ph2at'].append((r, 2 * ((q + 7 * i) // 2) % (24, 28, 32, 20, 28, 24)[i] / (24, 28, 32, 20, 28, 24)[i]))
    if f > 1600: out += [phoner(i, f, cam) for i in range(len(WHO))]
    return out
# --- take M
PM = RO + V((.76, 1.32, 0)); UP = 1737
def edge(f): return lerp(.445, -.10, E_(f, UP, UP + 15)), .11 * math.sin(math.pi * seg(f, UP - 2, UP + 15))
def lump(x, y, br):
    a = 1 - ((x + .03) / .32) ** 2 - (y / .275) ** 2; b = 1 - ((x - .25) / .185) ** 2 - ((y + .06) / .20) ** 2; p = (.250 + br) * math.sqrt(a) if a > 0 else 0; q = .345 * math.sqrt(b) if b > 0 else 0; return (p ** 6 + q ** 6) ** (1 / 6)
def blanketpose(f):
    xe, li = edge(f); pl = E_(f, UP, UP + 15); br = .012 * math.sin(f * .16); me = G['blk'].data; c = []
    for i in range(BN):
        s = i / (BN - 1); x = lerp(-.445, xe, s)
        for j in range(BM):
            w = -.43 + .86 * j / (BM - 1); y = max(-.288, min(.288, w)); dr = max(0, abs(w) - .288); z = MT_ + .022 + lump(x, y, br) * (1 if x < .40 else max(0, (.445 - x) / .045)) - dr + li * s ** 4 + pl * .020 * (1 + math.sin(s * 30)) * s ** 1.5 + .004 * math.sin(9 * w + 14 * s) + (.030 * pl * s ** 12); c += [x, y + (1 if w > 0 else -1) * .010 * math.sin(s * 22) * (dr > 0), z]
    me.vertices.foreach_set('co', c); me.update(); G['blk'].location = RO + BED
def turtlebed(f):
    g = G['t5']; up = E_(f, UP + 9, UP + 21); br = .5 * math.sin(f * .16); bd = Matrix.Translation(RO + BED + V((-.03, 0, MT_ - .045 + .004 * br))) @ Matrix.Rotation(-.30, 4, 'Z'); g['body'].matrix_world = bd; g['tail'].matrix_world = bd @ Matrix.Translation((-.215, 0, .055))
    g['head'].matrix_world = bd @ Matrix.Translation((.205, 0, lerp(.0, .062, up))) @ Matrix.Rotation(lerp(.15, -.62, up) + .42 * E_(f, 1756, 1767) + .03 * br, 4, 'Z') @ Matrix.Rotation(lerp(.35, -.16, up) + .02 * br, 4, 'Y')
    for i, (lx, ly) in enumerate(((.15, .13), (.17, -.13), (-.135, .125), (-.135, -.125))): g['legs'][i].matrix_world = bd @ Matrix.Translation((lx, ly, .100)) @ Matrix.Rotation(-.5 if i < 2 else 0, 4, 'Y')
def painter_m(f, cam):
    k = KQ; D = DQ; b = math.sin(f * .16); P_ = PM.copy(); Pr = dict(RR.idle(0), breathe=0); ang = 330; sh = E_(f, 1709, 1717) * (1 - E_(f, 1725, 1733)); ov = math.sin(math.pi * seg(f, 1716, 1728)); go = E_(f, UP - 9, UP); pt = E_(f, UP + 17, UP + 23); pa = math.sin((f - UP - 20) * .42)
    Pr['hip_dy'] = .50 + .010 * b; Pr['lean_side'] = 1.8 * b - 8 * go + 3 * sh; Pr['head_dy'] = -.015 * b - .05 * sh + .05 * go; Pr['legs'] = {1: [(.25, .16, .10), (.27, .54, .10)], -1: [(-.16, .15, .10), (-.18, .54, .10)]}
    xe, li = edge(f); hw = RO + BED + V((xe - .02, -.20, MT_ + .05 + lump(max(-.05, xe - .06), -.1, 0) * .9 + li)); hp = RO + BED + V((.09, -.06, MT_ + .225 + .028 * pa)); hw = hw.lerp(hp, pt); rest = [(-.30, .22, .10), (-.12, .42, .12)]; shr = lambda s: [(s * .40, .10, .08), (s * .74, -.06 - .05 * ov, .12)]
    ra = [tuple(q) for q in T.reach(k, Pr, ang, -1, *on_card(P_, D, cam, hw), .12, .06)]; ra[0] = (ra[0][0], ra[0][1] - .17 * pt, *ra[0][2:]); Pr['arms'] = {-1: mixP(go, mixP(sh, rest, shr(-1)), ra), 1: mixP(sh, [(.36, .22, .06), (.33, .47, .12)], shr(1))}; CROP[k] = -900
    return k, P_, ang, Pr, ('smug' if f < 1708 else blink(f, 1708, 'smug', 'whisper') if f < UP - 4 else blink(f, UP - 4, 'whisper', 'lookbed') if f < UP + 14 else blink(f, UP + 14, 'lookbed', 'tender')), None


# ------------------------------------------------------------------ hooks
_pp6, _app6, _apl6, _ptr6 = TW.people, TW.apply, Y5.apply, A.painter
def people6(f, cam, S):
    if S not in 'KLM': return _pp6(f, cam, S)
    Z._people(560 + (f - 955) % 400, cam, 'B'); X['ph2at'] = []; X['ph6'] = {}; at = X['at']['pt_seller']; X['at']['pt_seller'] = (hide6.copy(),) + tuple(at[1:]); queue(1000, 'C'); G['MT'], G['shk'] = Matrix.Translation(hide6), 0
    return people_k(f, cam) if S == 'K' else people_l(f, cam) if S == 'L' else []
def apply6p(f, cam, S): _app6(600 + (f - 955) % 300, cam, 'B' if S != 'L' else 'D') if S in 'KLM' else _app6(f, cam, S)
def painter6(f, cam):
    S = G.get('S')
    if S == 'M': return painter_m(f, cam)
    return (KQ, hide6.copy(), 330, dict(RR.idle(0), breathe=0), 'happy', None) if S in ('K', 'L') else _ptr6(f, cam)
TW.people = people6; TW.apply = apply6p; A.painter = painter6; ro = lambda x, y, z: tuple(RO + V((x, y, z)))
A.CAMS.update({
    'K': [(1485, rc(29.35, 3.75, 1.75), rc(31.0, 2.35, 1.72), 27.5, 1.6), (1505, rc(28.3, 3.55, 1.45), rc(31.3, 2.10, 1.66), 27.5, .8), (1530, rc(26.7, 2.75, 1.00), rc(31.2, 1.95, 1.55), 27.5, -1.0), (1556, rc(27.6, 2.45, 1.20), rc(31.2, 2.30, 1.60), 27.5, -.4), (1587, rc(28.9, 2.75, 1.60), rc(31.0, 2.60, 1.74), 27.5, 1.2)],
    'L': [(1574, rc(19.0, -3.6, 2.7), rc(23.5, -.2, 1.7), 27.5, 1.4), (1596, rc(14.6, -3.2, 3.0), rc(19.5, -.2, 1.6), 27.5, .4), (1620, rc(7.6, -2.6, 3.3), rc(13.0, -.4, 1.4), 27.5, -.8), (1643, (-1.75, 1.0, 2.35), (-1.75, 7.0, 1.25), 27.5, -.2), (1666, (-2.0, 1.85, 1.62), (-2.0, 7.0, 1.20), 27.5, .4), (1698, (-2.25, 2.70, 1.36), (-2.06, 7.0, 1.16), 27.5, 1.0)],
    'M': [(1686, ro(-1.72, .55, 1.20), ro(-1.05, 2.0, 1.12), 27.5, -1.4), (1704, ro(-1.00, -1.15, 1.42), ro(.18, 1.5, 1.02), 27.5, -.4), (1726, ro(-.15, -1.62, 1.38), ro(.36, 1.4, .98), 27.5, .4), (1750, ro(.28, -1.50, 1.20), ro(.46, 1.4, .92), 27.5, .4), (1775, ro(.56, -1.05, 1.02), ro(.50, 1.4, .84), 27.5, -.8)]})
def petals(f):
    for o, c, a, b, h, ph in G['pet']:
        t = (f - PASSING[c][0] + 3 - 5 * a) / 34; o.location = hide6
        if G['S'] == 'K' and 0 < t < 1: s = SG[0] + 3 - 4.5 * a - 5.5 * (1 - (1 - t) ** 2); o.location = V(rc(s, 1.7 + .9 * b + .5 * math.sin(5 * t + ph), .05 + (1.1 + 1.1 * h) * math.sin(math.pi * min(1, t * 1.02)) ** .8)); o.rotation_euler = (9 * t + ph, 7 * t, ph + 5 * t); (o.location - G['cam'].location).length < 2.3 and setattr(o, 'location', hide6)
def apply(sc, S, f):
    G['S'] = S; M_ = S == 'M'; [setattr(o, 'hide_render', not M_) for o in G['L6'] + G['cap']]; p, d = G['sign']
    if S not in 'KLM':
        [setattr(o, 'location', hide6) for o in [p, d, G['blk']] + G['ph6'] + [q[0] for q in G['pet']]]; return _apl6(sc, S, f)
    [setattr(q, 'location', hide6 if S in 'KL' else p0) for (q, _), p0 in zip(X['flags'], X.setdefault('fl0', [q.location.copy() for q, _ in X['flags']]))]
    A.apply(sc, S, f); hide9(); props4(f, 'I'); ck = [G['car'], *G['cars'], G['bus1'], G['bus2'], G['pole'], G['roll'], G['bucket'], G['cone'], p, d, G['blk'], *G['ph6'], G['jet'][0], G['flm']]
    for o in ck: o.location = hide6
    for e in G['pfl'] + [q[0] for q in G['smoke']] + [q[0] for q in X['fly']]: e.location = hide6
    petals(f)
    if S == 'K':
        M, th = signM(f); p.matrix_world = M; d.matrix_world = M @ Matrix.Translation((0, 0, 1.72)) @ Matrix.Rotation(th, 4, 'Z'); mat6(G['cars'][0], sk(0, f), 1.2, .5 * math.sin(f * 1.5)); Mj = mat6(G['jet'][0], sk(1, f), 1.45, .5 * math.sin(f * 1.3)); G['car'].matrix_world = mat6(e_(), sk(2, f), 1.25, .4 * math.sin(f * 1.4)) @ G['porM']
        for i, (e, s) in enumerate(G['jet'][1]): e.matrix_world = Mj @ Matrix.Translation((s * .40, 2.50, 1.36)) @ Matrix.Diagonal((1, 1 + .22 * math.sin(f * 2.1 + i * 1.7), 1, 1))
        e, Ws = X['dove'][0]; t = (f - 1508) / 30; top = M @ V((0, 0, 2.27)); top.z -= .0                                                                  # a dove sits on the sign until the first car comes
        if t < 0: e.location = top; e.rotation_euler = (math.radians(14 * max(0, math.sin(f * .33))), 0, .5 + .3 * math.sin(f * .09))
        else: r = V(rc(SG[0], 3.8, 0)) - V(rc(SG[0], 2.8, 0)); e.location = top + r * (1.6 * t) + V((0, .6 * t, 1.9 * t + .5 * t * t)) if t < 2 else hide6; e.rotation_euler = (math.radians(-22), 0, .9)
        for o, s in Ws: o.rotation_euler = (0, -s * math.radians(55 * math.sin(f * 1.5)), 0) if t >= 0 else (0, s * math.radians(82), 0); o.scale = (1, 1, 1) if t >= 0 else (.01, .01, .01)
    elif S == 'L':
        queue6(f)
        for i, (P_, D, tx, ty, u, an) in X['ph6'].items():
            e = G['ph6'][i]; c = G['cam'].location; e.location = off_card(P_, D, c, tx, ty, .12); k = .5 * (1 + math.cos(math.pi * u)); e.rotation_euler = (0, math.radians(7 + 5 * math.sin(f * .2 + i)), math.atan2(c.y - P_.y, c.x - P_.x) - math.pi / 2 + math.pi * (1 - k) - .5 * an); e.scale = (2.35,) * 3
    else:
        fl = 1 + .10 * math.sin(f * .9) + .06 * math.sin(f * 2.3); G['flm'].location = RO + G['cdl']; G['flm'].scale = (1, 1, fl); G['flm'].rotation_euler = (0, .10 * math.sin(f * .35), 0); G['L6'][0].data.energy = 16 * fl; blanketpose(f); turtlebed(f)
        G['crate'].location = PM + V((.13, .245, 0)); G['crate'].rotation_euler = (0, 0, -.25); G['let'].location = RO + V((-1.70, 1.50, .755)); G['let'].rotation_euler = (0, 0, .4)
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build6(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

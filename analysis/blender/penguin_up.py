#!/usr/bin/env python3
"""Penguin general video, take D: shots 11-15 (18.72-27.33 s, frames 562-831). Parade square of penguin_anim.py + a stone stair with blue carpet.
the officer puts a tiny hat on the penguin and shakes his flipper > he hops up, one more medal on every step, our soldier gets older beside him > the Commander's sword touches both shoulders > red cape and feather hat fall on him, the whole square > "Promoted!"
python penguin_up.py --frames 562,640 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/D0562.png"""
import penguin_anim as PA
from penguin_anim import *
KO, KY, KM = 'pz_off', 'pz_sol2', 'pg_mid'; F0, F1 = 562, 832; SHO = 784
RS.S[KM] = dict(RS.S['pg_soldier'], mustache=False, hair_col=(128, 112, 104), brow_col=(90, 78, 74))                                      # our soldier in the middle years
for k_, h_ in ((KO, 1.84), (KY, 1.86), (KM, 1.86)): HT[k_] = h_; B5.SPEC[k_] = k_; T.DM[k_] = h_ / 2.69; T.H[k_] = h_
SY, SD = -1.0, 1.30; RUN = [(-.96, -.42, .24), (-.42, .10, .48), (.10, .62, .72), (.62, 2.95, .96)]                                    # stair: x from, x to, top
SPOT = [(-1.32, .02), (-.69, .24), (-.16, .48), (.36, .72), (1.02, .96)]; LAND = [642, 657, 675, 691]; HOP = 11                          # places of the penguin, landing frames
def w2c(P_, D, cam, p):
    """card point (tx, ty) that covers the world point p in the picture"""
    P_, cam, p = V(P_), V(cam), V(p); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); d = p - cam; q = cam + d * ((P_ - cam).dot(n) / d.dot(n)) - P_; return q.dot(rt) / D, q.z / D


# ------------------------------------------------------------------ set
def tiny_hat():
    bk, gd, yl = flat('th_k', (.022, .018, .030), .55), flat('th_g', (.95, .56, .08), .4), flat('th_y', (.98, .66, .10), .7); n = 40; pr = [(.070, 0), (.074, .012), (.080, .085), (.066, .096), (0, .097)]
    mesh('thb', [(r * cos(6.2832 * i / n), r * sin(6.2832 * i / n), z) for r, z in pr[:-1] for i in range(n)] + [(0, 0, .097)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)], bk, True)
    mesh('thp', [(.074 * cos(a), .074 * sin(a), .008) for a in np.linspace(pi * 1.12, pi * 1.88, 17)] + [(.078 * cos(a), .118 * sin(a), -.006) for a in np.linspace(pi * 1.12, pi * 1.88, 17)], [(i, i + 1, 18 + i, 17 + i) for i in range(16)], bk, True); sweep('thr', [(.0755 * cos(a), .0755 * sin(a), .020) for a in np.linspace(0, 6.2832, 41)], .006, gd, 8); ball((0, -.080, .054), .017, gd, (1, .4, 1), 18)
    for i in range(9): a = (i - 4) / 4; sweep('thf', [(a * .010, -.058, .088), (a * .022, -.060, .125), (a * .034, -.058, .158 - .010 * abs(a))], .0062, yl, 7)
def sword():
    st, gd, rd = PK.mat('sw_s', (.86, .88, .92), .16, .9), PK.mat('cp_gold', (.90, .52, .10), .28, .9), flat('sw_r', (.36, .02, .03), .5); L = .98
    mesh('bld', [(.07, 0, .021), (.07, .006, 0), (.07, 0, -.021), (.07, -.006, 0), (L - .08, 0, .016), (L - .08, .005, 0), (L - .08, 0, -.016), (L - .08, -.005, 0), (L, 0, 0)], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)] + [(3, 2, 1, 0)], st)
    sweep('grd', [(.065 - .02 * abs(t) ** 2, 0, .092 * t) for t in np.linspace(-1, 1, 15)], .0095, gd, 10); [ball((.045, 0, s * .092), .016, gd, seg=14) for s in S1]; sweep('grp', [(.06, 0, 0), (-.075, 0, 0)], .013, rd, 10); [sweep('grw', [(x, 0, .0), (x + .006, 0, 0)], .0155, gd, 10) for x in np.arange(-.06, .05, .022)]; ball((-.088, 0, 0), .021, gd, seg=16)
def build_d():
    sc = PA.build(); bpy.context.view_layer.update(); PK.lshow(G['pg'], False); rr = random.Random(5)
    st, tp = P('dst', 'stone_tiles_02', .9, (1.0, .80, .56), 1.0), P('dtp', 'stone_tiles_02', 1.5, (1.0, .90, .74), 1.0); crp, crg = bpy.data.materials['crp'], bpy.data.materials['crg']
    for i, (a, b, z) in enumerate(RUN):
        box(((a + b) / 2, SY, z / 2 - .03), (b - a, SD, z - .06), st); box(((a + b) / 2, SY, z - .03), (b - a + .05, SD + .06, .06), tp); w = .86
        box(((a + b) / 2, SY, z + .004), (b - a + .054, w, .012), crp); box((a - .029, SY, z - .12), (.012, w, .25), crp); [box(((a + b) / 2, SY + s * (w / 2 + .02), z + .005), (b - a + .056, .04, .014), crg) for s in S1]; [box((a - .030, SY + s * (w / 2 + .02), z - .12), (.014, .04, .25), crg) for s in S1]
    # ---- flower boxes along the front of the stair, so the stone is not empty
    wd = bpy.data.materials['tub']; lf = [bpy.data.materials['lf%d' % i] for i in range(2)]; fc = [bpy.data.materials['flw%d' % i] for i in range(4)]
    def fbox(x, y, w, c, n=16):
        box((x, y, .12), (w, .26, .24), wd)
        for m in range(2):
            v, f = [], []
            for _ in range(n * 9): a, b_, z = x + rr.uniform(-w / 2, w / 2), y + rr.uniform(-.13, .12), rr.uniform(.20, .40); t, l = rr.uniform(0, 6.28), rr.uniform(.06, .10); k0 = len(v); v += [(a, b_, z), (a + l * .5 * cos(t + .5), b_ + l * .5 * sin(t + .5), z + .03), (a + l * cos(t), b_ + l * sin(t), z + .035), (a + l * .5 * cos(t - .5), b_ + l * .5 * sin(t - .5), z + .03)]; f.append((k0, k0 + 1, k0 + 2, k0 + 3))
            mesh('lfb', v, f, lf[m])
        for _ in range(n): a, b_, z = x + rr.uniform(-w / 2, w / 2) * .95, y + rr.uniform(-.15, .10), rr.uniform(.34, .50); [ball((a + .034 * cos(t), b_ - .01, z + .034 * sin(t)), .027, fc[c], (1, .5, 1), 8) for t in np.arange(0, 6.2, 1.257)]; ball((a, b_ - .022, z), .019, fc[1 if c != 1 else 0], seg=8)
    for x, w, c in ((.22, .70, 1), (1.02, .78, 0), (1.86, .78, 2), (2.66, .66, 3)): fbox(x, SY - SD / 2 - .20, w, c)
    # ---- flower garland on the stone of the high step
    v, f, ln = [], [], []
    for k_ in range(4): ln += [(.66 + .56 * (k_ + t), SY - SD / 2 - .035, .86 - .17 * sin(pi * t)) for t in np.linspace(0, 1, 40)]
    for m in range(2):
        v, f = [], []
        for _ in range(420): a = rr.choice(ln); t, l = rr.uniform(0, 6.28), rr.uniform(.05, .085); a, b_, z = a[0] + rr.gauss(0, .012), a[1] - rr.uniform(0, .04), a[2] + rr.gauss(0, .016); k0 = len(v); v += [(a, b_, z), (a + l * .5 * cos(t + .5), b_ - .02, z + l * .5 * sin(t + .5)), (a + l * cos(t), b_ - .012, z + l * sin(t)), (a + l * .5 * cos(t - .5), b_ - .02, z + l * .5 * sin(t - .5))]; f.append((k0, k0 + 1, k0 + 2, k0 + 3))
        mesh('lfg', v, f, lf[m])
    for i in range(0, 160, 6): a, b_, z = ln[i]; c = (0, 1, 2)[i // 6 % 3]; [ball((a + .026 * cos(t), b_ - .05, z + .026 * sin(t)), .021, fc[c], (1, .5, 1), 8) for t in np.arange(0, 6.2, 1.257)]; ball((a, b_ - .062, z), .015, fc[1 if c != 1 else 0], seg=8)
    gd = bpy.data.materials['cp_gold']
    for s in S1: x = 2.86; box((x, SY + s * .55, .96 + .06), (.20, .20, .12), tp); sweep('pst', [(x, SY + s * .55, 1.06), (x, SY + s * .55, 1.42)], .022, gd, 12); ball((x, SY + s * .55, 1.46), .05, gd, seg=20)
    # ---- the hero with everything he will wear; what he wears now is switched per frame
    g = PK.General(cape=False, hat=False, medals=0); n0 = len(g.parts); g.cape(); n1 = len(g.parts); g.hat(); n2 = len(g.parts); g.medals(7); G['h'] = g.live(PH); G['cape'] = g.parts[n0:n1]; G['bhat'] = g.parts[n1:n2]; M = g.parts[n2:]; G['mdl'] = [M[5 * i:5 * i + 5] for i in range(7)]; G['mc'] = [tuple(g.skin(z, a, 1.)) for z, a in ((74.5, -10), (74.5, 10), (74.5, 29))]; h = g.hd['Head']; G['hh'] = (0, h.y - 3.0, h.z + 7.2); vg = [v for v, w in zip(g.R, g.W) if any('R_Elbow' in n and x > .5 for n, x in w)]; G['ftip'] = tuple(min(vg, key=lambda v: v.z)); print('tip', G['ftip'])
    G['th'] = grp('th', made(tiny_hat)); G['sw'] = grp('sw', made(sword)); hb = G['hb'] = ball(HID[:], .040, flat('hbk', (.006, .004, .008), 1.0), seg=16); [setattr(i_, 'default_value', 0.) for i_ in bpy.data.materials['hbk'].node_tree.nodes['Principled BSDF'].inputs if i_.name in ('Specular IOR Level', 'Specular')]
    c_ = bpy.data.curves.new('arm3', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = .015; c_.bevel_resolution = 3; c_.splines.new('POLY').points.add(20); c_.materials.append(bpy.data.materials['hbk']); G['arm3'] = o_ = bpy.data.objects.new('arm3', c_); bpy.context.collection.objects.link(o_)
    b = gd.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1.0, .64, .13, 1); b.inputs['Metallic'].default_value = .55; b.inputs['Emission Color'].default_value = (1.0, .55, .06, 1); b.inputs['Emission Strength'].default_value = .16
    # ---- white birds that leave the trees
    wh, gy, yl = flat('bdw', (.93, .93, .92), .6), flat('bdg', (.62, .66, .72), .6), flat('bdy', (.95, .55, .08), .5); G['bd'] = []
    for i in range(9):
        bd = grp('bd', made(lambda: [ball((0, 0, 0), .10, wh, (1.7, .8, .8), 14), ball((.17, 0, .055), .062, wh, seg=12), ball((.24, 0, .05), .02, yl, (1.8, .7, .7), 8), mesh('btl', [(-.13, .03, 0), (-.13, -.03, 0), (-.32, -.09, .01), (-.32, .09, .01)], [(0, 1, 2, 3)], gy)])); w = []
        for s in S1: q_ = grp('bw', made(lambda: [mesh('bwg', [(.09, 0, 0), (-.09, 0, 0), (-.12, s * .20, .0), (.05, s * .22, .0), (-.10, s * .42, 0), (-.02, s * .44, 0)], [(0, 1, 2, 3), (3, 2, 4, 5)], wh)])); q_.parent = bd; q_.matrix_parent_inverse = Matrix(); w.append(q_)
        G['bd'].append((bd, w))
    return sc


# ------------------------------------------------------------------ camera
ROWS = [(562, -1.52, 1.34, 1.72, SY, -1.02, 1.20, .6), (586, -1.58, 1.26, 1.42, SY, -1.14, 1.10, .3), (610, -1.56, 1.22, 1.48, SY, -1.20, 1.04, .0), (636, -1.08, 1.14, 1.90, SY, -.86, 1.02, -.3), (657, -.50, 1.24, 1.96, SY, -.36, 1.08, -.4), (675, .02, 1.46, 1.88, SY, .02, 1.26, -.2), (691, .52, 1.68, 1.86, SY, .40, 1.46, .1), (708, 1.40, 1.80, 2.14, SY, .92, 1.60, .4), (724, 1.78, 1.88, 2.26, SY, 1.38, 1.74, .3), (740, 1.70, 1.90, 2.42, SY, 1.54, 1.86, .1), (754, 1.66, 1.88, 2.72, SY, 1.50, 2.10, -.1), (770, 1.50, 1.76, 3.36, SY, 1.24, 2.40, -.3), (786, 1.60, 1.84, 2.92, SY, 1.24, 2.08, -.2), (800, 1.60, 1.92, 2.66, SY, 1.34, 1.88, .1), (818, 1.54, 1.92, 2.92, SY, 1.42, 1.84, .3), (842, 1.52, 1.90, 3.36, SY, 1.48, 1.86, .3)]
PT = path(cam_keys(ROWS, F0, F1))


# ------------------------------------------------------------------ people
E['d_fit'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, tilt=-.6, pupil=(.75, .6)); E['d_tea'] = dict(E['happy'], mouth='laugh', brow=.07, tilt=-1.4, tears=True); E['d_tea2'] = dict(E['d_tea'], mouth='smile'); E['d_up'] = dict(E['happy'], eyes='wide', mouth='grin_open', brow=.08, pupil=(.8, -.4))
E['y1'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.04, pupil=(.8, -.1)); E['y2'] = dict(E['shocked'], mouth='line', brow=.05, tilt=-.6, pupil=(.8, -.2)); E['y3'] = dict(E['shocked'], mouth='wavy', brow=.07, tilt=-1.1, pupil=(.8, -.2)); E['y4'] = dict(E['deadpan'], eyes='half', mouth='wavy', brow=.02, tilt=-.8, pupil=(.6, .3)); E['bk'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.03, pupil=(.8, .4)); E['bk2'] = dict(E['deadpan'], eyes='half', mouth='smile', brow=.03, pupil=(.8, .4))
E['c_cal'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.02, tilt=.1); E['c_wow'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.6); E['c_yay'] = dict(E['happy'], mouth='laugh', brow=.06); E['c_sq'] = dict(E['shocked'], eyes='pain', mouth='wavy', brow=0, tilt=.4)
E['r_in'] = dict(E['happy'], eyes='closed', mouth='o', brow=.09); E['r_end'] = dict(E['happy'], eyes='closed', mouth='smile', brow=.05, tilt=.6)
def rmsd():
    if 'rmd' not in G: import librosa; y, sr = librosa.load(VO, sr=24000, offset=SHO / 30, duration=1.2); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rmd'] = v / max(1e-6, np.percentile(v, 92))
    return G['rmd']
def officer(f, cam):
    k = KO; D = HT[k] / 2.69; b = sin(f * .16); put = E_(f, 562, 582); dn = E_(f, 590, 598); sh = E_(f, 597, 601) * (1 - E_(f, 618, 626)); wv = E_(f, 626, 634); st = E_(f, 588, 600) * (1 - E_(f, 618, 632)); P_ = V((-2.02, SY - .22, .022)); hd = .05 + .012 * b + .05 * st + .03 * sh * abs(sin((f - 597) * .62)); Pr = base(k, hd, lean_side=9 + 4 * put + 7 * st - 12 * wv + 1.2 * b, head_dy=.03 * st - .01 * b + .02 * wv * abs(sin(f * .5)))
    fl = PK.lbone(G['h'], 'REl', V(G['ftip'])).translation if f > 588 else V((0, 0, 0)); ht = V(hat_at(f)); a, c = w2c(P_, D, cam, ht + V((-.10, -.05, .05))), w2c(P_, D, cam, ht + V((-.02, -.09, .155))); r1 = V(a); l1 = V(c)
    fp = V(w2c(P_, D, cam, fl)) if f > 588 else r1; rest = V((.72, 1.05)); wa = V((.62 + .10 * sin(f * .75), 1.92 + .03 * sin(f * .75))); r = r1.lerp(V((.80, 1.30)), dn) if f < 597 else V((.80, 1.30)).lerp(fp, E_(f, 595, 601)); r = r.lerp(wa, wv); hh = V((.10, 1.36 + .01 * b)); l = hh.lerp(V((-.46, 1.10)), wv)
    Pr['arms'] = {1: rch(k, Pr, 40, 1, r.x, r.y, .10, .04), -1: rch(k, Pr, 40, -1, l.x, l.y, .12, .06)}; Pr['over'] = (1, -1)
    e = 'd_fit' if f < 592 else blink(f, 592, 'd_fit', 'd_tea') if f < 612 else blink(f, 612, 'd_tea', 'd_tea2') if f < 626 else blink(f, 626, 'd_tea2', 'd_up'); return k, P_, 40, Pr, e, 0.
def oldie(f, cam):
    """our soldier goes along behind the stair; on every medal he is older"""
    i = 0 if f < LAND[1] + 3 else 1 if f < LAND[2] + 3 else 2; k = (KY, KM, KS)[i]; b = sin(f * .16 + 2); xf = lambda q: -1.02 - .26 * E_(q, 622, 638) + .44 * E_(q, 648, 664) + .48 * E_(q, 668, 684) + .58 * E_(q, 688, 708); x = xf(f); j = max(bump(f, t + 3, 6) for t in LAND[1:]); hd = .05 + .012 * b - .05 * j + .05 * E_(f, 694, 706); Pr = base(k, hd, lean_side=1.2 * b + 4 * E_(f, 640, 660) - 3 * j, head_dy=-.02 * j + .06 * E_(f, 694, 706)); walk(Pr, k, hd, xf, f, .40)
    if j > .02: Pr['hat_up'] = round(.30 * j, 3); Pr['hat_tilt'] = round(10 * j, 1)
    u = E_(f, 755, 763) * (1 - E_(f, 784, 790)); hh = E_(f, 787, 792); a0 = {s: [(s * .36, .32, .03), (s * .28, .64, .04)] for s in S1}; a1 = {1: [(.42, .20, .10), (.34, -.02, .26)], -1: a0[-1]}; p_ = E_(f, 650, 658) * (1 - E_(f, 690, 700)); Pr['arms'] = {s: B5.mix(hh, B5.mix(p_, a0[s], a1[s]), [(s * .52, -.16, .06), (s * .40, -.66, .14)]) for s in S1}; Pr['over'] = (1, -1) if hh > .5 else ()
    e = 'y1' if i == 0 and f < 650 else blink(f, 650, 'y1', 'y2') if i == 0 else 'y2' if f < 668 else 'y3' if f < 696 else blink(f, 696, 'y3', 'y4') if f < 788 else 'c_sq'; return k, V((x, -.02, .012)), 30, Pr, e, 0.
def swd(f):
    """hand and tip of the sword"""
    K_ = [(690, (1.92, 1.62), (1.98, 2.60)), (700, (1.92, 1.62), (1.96, 2.60)), (712, (1.86, 1.84), (1.24, 1.79)), (715, (1.86, 1.80), (1.20, 1.735)), (718, (1.86, 1.81), (1.20, 1.75)), (724, (1.88, 2.22), (1.00, 2.40)), (730, (1.80, 1.98), (.90, 1.80)), (733, (1.80, 1.96), (.87, 1.735)), (736, (1.80, 1.97), (.88, 1.76)), (744, (1.88, 2.05), (1.25, 2.55)), (752, (1.90, 1.66), (1.96, 2.62)), (780, (1.90, 1.62), (1.96, 2.60)), (789, (1.60, 2.34), (1.44, 3.30)), (832, (1.60, 2.32), (1.45, 3.28))]
    a = np.array([(k[0], *k[1], *k[2]) for k in K_], float); v = PchipInterpolator(a[:, 0], a[:, 1:])(min(max(f, 690), 832)); w = .02 * sin(f * .2); y = SY - .30 + .02 * sin(f * .3); return V((v[0], y, v[1] + w)), V((v[2], y - .0, v[3] + w))
def boss_d(f, cam):
    k = KB; D = HT[k] / 2.69; b = sin(f * .16 + 1); P_ = V((2.44, SY - .06, .985)); inh = E_(f, 774, 782) * (1 - E_(f, 784, 787)); sho = E_(f, 784, 788) * (1 - E_(f, 811, 820)); i = f - SHO; tk = float(rmsd()[i]) if 0 <= i < len(rmsd()) else 0.; kn = E_(f, 704, 713) * (1 - E_(f, 738, 748)); stm = bump(f, 785, 6); hd = .05 + .012 * b + .03 * kn - .02 * inh - .03 * sho + .05 * bump(f, 786, 4)
    Pr = base(k, hd, lean_side=1.4 * b + 3 * kn - 9 * inh + 7 * sho + 2.5 * tk * sho, head_dy=-.03 * inh + .035 * sho * tk - .01 * b)
    if stm > 0: L_ = Pr['legs']; Pr['legs'] = {**L_, 1: [(.16, .30, .16), (.18, L_[1][1][1] - .30 * stm, .10)]}
    if sho > .1: Pr['hat_up'] = round(.10 * sho * (.4 + .6 * tk), 3); Pr['hat_tilt'] = round(5 * sin(f * .9) * sho, 1)
    Pr['arms'] = {1: [(-.10, .20, -.30), (-.22, .30, -.34)], -1: B5.mix(sho, [(-.44, .24, .04), (-.30, .54, .08)], [(-.56, -.02, .06), (-.62 - .03 * tk, -.40 - .06 * tk, .12)])}
    e = blink(f, 700, 'bk', 'bk2') if f < 738 else 'bk' if f < 774 else 'r_in' if f < SHO + 1 else 'b_' + ('c' if tk < .10 else ('s', 's', 'o')[(f // 2 * 7) % 3] if tk > .25 else 'o') if f < 811 else 'r_end'
    h, t = swd(f); G['hb'].location = h; hy = 1.347 - Pr['hip_dy']; ln = D2R(Pr['lean_side']); q0 = off_card(P_, D, cam, -.42 - .72 * sin(ln), hy, .05); m_ = (h + q0) / 2 + V((-.02, -.03, -.13 + .06 * E_(f, 780, 788))); [setattr(q_, 'co', (*((1 - u) ** 2 * h + 2 * u * (1 - u) * m_ + u * u * q0), 1)) for q_, u in ((q_, i_ / 20) for i_, q_ in enumerate(G['arm3'].data.splines[0].points))]
    sw = G['sw']; sw.location = h; sw.rotation_mode = 'QUATERNION'; sw.rotation_quaternion = (t - h).to_track_quat('X', 'Z'); return k, P_, 326, Pr, e, 0.
CR = [('pg_g0', -1.02, 1.25, 1), ('pg_g4', -.18, 1.62, 0), ('pg_g2', .62, 1.30, 2), ('pg_g6', 1.34, 1.66, 1), ('pg_g5', 2.12, 1.34, 0), ('pg_g1', 2.92, 1.62, 2), ('pg_g7', 3.62, 1.10, 1), ('pg_g3', -1.86, 1.60, 2), ('pg_g1', -2.72, 1.20, 0), ('pg_g7', 3.90, -.35, 2), ('pg_g4', 4.55, .55, 1), ('pg_g5', -3.20, .20, 1)]
def crowd(i, f, cam):
    """moves in steps of two frames over a loop, so the pictures can be used again"""
    k, x, y, ph = CR[i]; f_ = f // 2 * 2; q = (f_ // 2 + 5 * ph + 3 * i) % 20; b = sin(2 * pi * q / 20); ang = int(max(8, min(44, 8 + 11 * abs(1.4 - x)))); ang = ang if x < 1.4 else 360 - ang; yay = f_ >= 762 + 2 * (i % 5) and f_ < 786; hh = f_ >= 788 + (i % 3); jm = abs(b) * yay; hd = .05 + .012 * b - .05 * jm; Pr = base(k, hd, lean_side=1.2 * b + (3 * b if yay else 0), head_dy=-.01 * b); a = {s: [(s * .36, .32, .03), (s * .28, .64, .04)] for s in S1}
    if yay: a = {s: [(s * .48, -.16, .04), (s * (.46 + .05 * b), -.62 - .05 * b * s, .08)] for s in S1}
    if hh: a = {s: [(s * .52, -.16, .06), (s * .42, -.64, .14)] for s in S1}; Pr['over'] = (1, -1); Pr['hat_up'] = round(.05 + .05 * abs(b), 2); Pr['lean_side'] = (6 if x > 1.4 else -6) * (-1 if ang > 180 else 1) + 1.5 * b
    Pr['arms'] = a; e = 'c_sq' if hh else 'c_yay' if yay else 'c_wow' if 752 <= f_ else 'g_cal' if q > 1 else 'c_cal'; return k, V((x, y, .012)), ang, Pr, e, 0.


# ------------------------------------------------------------------ the penguin
FL = PA.FL
def place(f):
    x0, z0 = SPOT[0]; x, z, hp, sq = x0, z0, 0., 1.
    for i, t in enumerate(LAND):
        x1, z1 = SPOT[i + 1]
        if f >= t: x0, z0 = x, z = x1, z1; sq -= .11 * bump(f, t + 2, 4)
        elif f > t - HOP: u = seg(f, t - HOP, t); x = lerp(x0, x1, u); z = lerp(z0, z1, u) + (.26 + .06 * (i == 3)) * 4 * u * (1 - u) * .8; hp = sin(pi * u); break
        else: sq -= .09 * bump(f, t - HOP, 6); break
    return x, z, hp, sq
def hero(f):
    p = G['h']; b = sin(f * .2); x, z, hp, sq = place(f); shk = E_(f, 597, 601) * (1 - E_(f, 618, 626)); hatd = bump(f, 584, 6); tr = E_(f, 619, 636); up = E_(f, 696, 706); gen = E_(f, 762, 770); rz = -30 * (1 - tr) + 52 * tr - 22 * up - 14 * gen; look = -34 * E_(f, 645, 652) * (1 - up); md = max(bump(f, t + 5, 7) for t in LAND[1:]); wd = E_(f, 786, 791) * (1 - E_(f, 812, 822)); tap = bump(f, 716, 5) + bump(f, 734, 5); yaw = look + 10 * sin(f * .06) * (1 - up) * (1 - shk) + 14 * bump(f, 780, 14); nod = 3 * b + 9 * hatd + 14 * md * (hp < .1) - 8 * up - 6 * gen + 3 * tap
    A = dict(FL(8 + 3 * b + 58 * hp), Chest=(-3 * up - 4 * gen + 1.5 * b, 0, 0), N1=(nod * .25, 0, yaw * .2), N2=(nod * .25, 0, yaw * .25), N3=(nod * .25, 0, yaw * .25), Head=(nod * .25, 2 * sin(f * .07), yaw * .3))
    if shk > 0: w = 15 * sin((f - 597) * .62); A['RArm'] = (0, lerp(8, 58 + w, shk), 0); A['REl'] = (0, .3 * w * shk, 0)
    if wd > 0: A['Chest'] = (-3 - 5 * wd, 0, 2 * sin(f * .8) * wd)
    PK.lput(p, x, SY - .02, z + .012, rz, -5 * hp - 3 * wd, 1.2 * sin(f * .11) - 4 * wd, sq + .008 * b); PK.lpose(p, A); PK.lwink(p, any(a <= f < a + 4 for a in (583, 606, 646, 667, 700, 717, 735, 777, 806)))
    # ---- what he wears
    c0, h0 = 753, 762
    for i, L in enumerate(G['mdl']):
        on = f >= c0 + 5 or (i in (1, 2, 3) and f >= LAND[i])
        for o in L: o.hide_render = not on
    for L, t0, dz, gr in ((G['cape'], c0, 390, .55), (G['bhat'], h0, 330, .0)):
        u = seg(f, t0 - 11, t0); s = 1 + gr * (1 - u ** 3); z_ = dz * (1 - u ** 1.35) - 3 * bump(f, t0 + 2, 3) * (gr == 0)
        for o in L: o.hide_render = f < t0 - 11; o.location = (0, 0, z_); o.scale = (s, s, 1)
    G['th'].scale = (1.12,) * 3
    if f < 582: G['th'].location = hat_at(f); G['th'].rotation_mode = 'XYZ'; G['th'].rotation_euler = (0, .18 * (1 - E_(f, 566, 582)), D2R(-30))
    elif f < h0: G['th'].matrix_world = PK.lbone(p, 'Head', V(G['hh'])) @ Matrix.Rotation(D2R(-6), 4, 'X') @ Matrix.Rotation(D2R(5), 4, 'Y') @ Matrix.Scale(1.12 / p['k'], 4) @ Matrix.Translation((0, 0, .02 * hp))
    else: G['th'].location = HID
    m = G['med']; m.location = HID; m.rotation_mode = 'XYZ'                                    # the new medal flies in and lands with him
    for i, t in enumerate(LAND[1:]):
        if t - 9 <= f < t: u = seg(f, t - 9, t); q = PK.lbone(p, 'Chest', V(G['mc'][i])).translation; m.location = V((q.x + 1.15 * (1 - u), q.y - .10 - .25 * (1 - u), q.z + .10 + .62 * sin(pi * .5 * (1 - u)))); m.rotation_euler = (0, 5.5 * (1 - u), .5 * (1 - u)); m.scale = (.72,) * 3
def hat_at(f): u = E_(f, 562, 582); a = V((-1.12, SY - .10, 1.30)); c = V((SPOT[0][0] - .035, SY - .075, 1.055)); return tuple(a.lerp(c, u) + V((0, 0, .06 * sin(pi * u))))


def apply_d(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0)
    for l in ('dr', 'rg', 'mk'): [setattr(o, 'location', HID) for o in G[l]]
    G['web'].hide_render = True; G['spd'].location = HID; PK.lshow(G['pg'], False); G['fill'].location = (cam.x - 1.2, cam.y - 1.5, 3.6); G['fill'].rotation_euler = (V((cam.x, SY, 1.2)) - G['fill'].location).to_track_quat('-Z', 'Y').to_euler(); hero(f); bpy.context.view_layer.update()
    for i, p in enumerate(G['fr']): PK.lput(p, (-4.1, 4.2, 4.75)[i], YE + .06, .80, (35, -30, -45)[i] + 10 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(FL(8 + 40 * abs(sin(f * .7 + i)) * (762 < f < 786)), N3=(4 * sin(f * .07 + i), 0, 14 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
    L = [crowd(i, f, cam) for i in range(len(CR))] + [oldie(f, cam), boss_d(f, cam)] + ([officer(f, cam)] if f < 700 else []); people(L, cam); rr = random.Random(4)
    for i, (bd, w) in enumerate(G['bd']):
        t0 = 787 + rr.uniform(0, 9); sd = 1 if i % 2 else -1; p0 = V((sd * rr.uniform(4.6, 6.8), rr.uniform(9.5, 12), hz(6, 11) + rr.uniform(2.4, 4.2))); v = V((-sd * rr.uniform(.02, .10), -.05, rr.uniform(.06, .10))); t = f - t0; bd.location = p0 + v * t + V((0, 0, .0006 * t * t)) if t > 0 else HID; bd.scale = (1.7,) * 3; bd.rotation_euler = (0, -.45, math.atan2(v.y, v.x)); a = .9 * sin(t * 1.15 + i); w[0].rotation_euler = (-a if w[0] else 0, 0, 0); w[1].rotation_euler = (a, 0, 0)


if __name__ == '__main__': run('D', 'pu_set', build_d, apply_d, PT, F0, F1)

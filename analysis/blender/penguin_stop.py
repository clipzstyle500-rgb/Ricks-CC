#!/usr/bin/env python3
"""Penguin general video, shots 22-25 (40.02-48.30 s, frames 1201-1460). Same square and set as penguin_parade.py (take G).
The penguin general waddles past the first man (belly in) and the second (shaking), stops with one foot in the air, looks up at our soldier, down at the pocket,
walks up politely, takes the fish by the tail with two small pulls, steps back and bows.
python penguin_stop.py --take G --frames 1201,1300 | --range a b [--scale] [--samples] | --cam   -> $GTFR/G1300.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'G']
import penguin_parade as PP
from penguin_parade import *
F0, F1 = 1201, 1461
LIFT, STOP, LOOKF, LOOKP, GO, GRAB, OUTF, BOWF = 1287, 1298, 1314, 1340, 1364, 1402, 1417, 1425
ROWS = [(1201, -0.55, 0.97, 2.42, 0.55, 0.98, 0.74, 0.6), (1224, -0.42, 1.01, 2.62, 0.15, 0.98, 0.78, 0.4), (1240, -0.31, 1.04, 2.74, -0.15, 0.92, 0.8, 0.3), (1257, -0.458, 1.07, 2.66, -0.65, 0.76, 0.86, 0.2), (1273, -0.448, 1.09, 2.38, -1.05, 0.52, 0.92, 0), (1292, -0.6, 1.12, 1.88, -1.28, 0.18, 0.98, -0.3), (1314, -0.6, 1.17, 1.62, -1.28, -0.08, 1.1, -0.4), (1330, -0.6, 1.16, 1.66, -1.28, 0.04, 1.07, -0.1), (1352, -0.565, 1.12, 1.82, -1.28, 0.2, 0.98, 0.2), (1376, -0.61, 1.16, 1.68, -1.28, -0.04, 1.04, 0.2), (1404, -0.7, 1.23, 1.4, -1.28, -0.32, 1.1, 0.2), (1418, -0.64, 1.18, 1.55, -1.28, -0.24, 1.04, 0.1), (1432, -0.47, 1.06, 1.98, -1.28, -0.04, 0.96, 0.1), (1446, -0.36, 1.02, 2.32, -1.28, 0.16, 0.9, 0), (1470, -0.28, 1.02, 2.62, -1.28, 0.4, 0.86, 0)]
PT = path(cam_keys(ROWS, F0, F1))
KG = 'pg_solG'; RS.S[KG] = dict(RS.S[KS], hook=False); HT[KG] = HT[KS]; B5.SPEC[KG] = KG; T.DM[KG] = HT[KG] / 2.69; T.H[KG] = HT[KG]                          # the hook half behind the coat edge reads as a number: not shown in this take
LG = (('pg_g7', -1.20, 2.10, 40), ('pg_g1', -1.24, 1.32, 38), ('pg_g3', -1.20, .52, 34), ('pg_g2', -1.12, -.30, 32)); TP = {2: 1236, 3: 1257}
for i_, b_ in enumerate((1.26, 1.14, 1.02)): k_ = 'pg_g3b%d' % i_; RS.S[k_] = dict(RS.S['pg_g3'], build=b_); HT[k_] = HT['pg_g3']; B5.SPEC[k_] = k_; T.DM[k_] = HT[k_] / 2.69; T.H[k_] = HT[k_]
YG = PchipInterpolator([1190, 1201, 1236, 1257, 1280, STOP - 4, 1500], [1.20, 1.04, .46, -.32, -.98, -1.30, -1.30]); XG = PchipInterpolator([1190, 1236, 1262, STOP - 4, 1500], [.0, -.04, -.12, -.34, -.34])
E['p_in'] = dict(E['pg_puff'], pupil=(.6, .6)); E['p_st2'] = dict(E['p_st'], pupil=(.7, .5)); E['p_gu2_t'] = dict(E['p_gu'], sweat_x=-.20, pupil=(.75, .8))
E['s_w'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.03, pupil=(.85, .15)); E['s_sw_t'] = dict(E['shocked'], mouth='wavy', brow=.07, tilt=-.8, sweat=True, sweat_x=-.24, pupil=(.85, .55)); E['s_fk_t'] = dict(E['happy'], eyes='wide', mouth='grin', brow=.08, tilt=-.7, sweat=True, sweat_x=-.24, pupil=(.8, .65)); E['s_fd_t'] = dict(E['s_fk_t'], pupil=(.35, .95)); E['s_fz_t'] = dict(E['s_fk_t'], mouth='wavy', pupil=(.7, .9)); E['s_o'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-1.0, pupil=(.4, .95)); E['s_dr'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-1.1, pupil=(.85, .8))


# ------------------------------------------------------------------ people
def man(i, f, cam):
    k, x, y, ang = LG[i]; tp = TP.get(i, 1190); c_ = cam; x = lerp(x, c_.x + (SP_.x - .02 - c_.x) * (y - c_.y) / (SP_.y - c_.y), E_(f, 1276, 1300)); near = E_(f, tp - 20, tp - 9) * (1 - E_(f, tp + 12, tp + 20)); ou = E_(f, tp + 13, tp + 18) * (1 - E_(f, tp + 28, tp + 36)); b = sin(f * .16 + 1.7 * i); q_ = sin(f * 1.9) * near * (i == 3); hd = .05 + .012 * b + .015 * abs(q_) + .04 * ou - .02 * near * (i == 2)
    Pr = base(k, hd, lean_side=(-6 if i == 3 else -2) * near + 3 * ou + .8 * b + .9 * q_, head_dy=(-.04 * near if i == 2 else .02 * near) + .03 * ou - .01 * b); Pr['legs'] = {s: [(s * .10 + .035 * q_, .47 - .5 * hd, .07), Pr['legs'][s][1]] for s in S1}; tk = 1 - .75 * E_(f, 1276, 1298); Pr['arms'] = {s: [(s * .36 * tk, .30, .03), (s * .26 * tk, .64, .04)] for s in S1}
    if i == 2: k = 'pg_g3b%d' % int(round(2 * near)); e = 'p_in' if near > .3 else 'p_ok' if ou > .3 else 'p_st2'
    else: e = 'p_gu2_t' if near > .35 and i == 3 else 'p_ok' if ou > .3 and i == 3 else 'p_st2'
    return k, V((x, y, .012)), ang, Pr, e, 0.
def bossG(f, cam):
    k = KB; yf = lambda q: 1.76 * E_(q, 1394, 1430); b = sin(f * .16); hd = .06 + .012 * b; Pr = base(k, hd, lean_side=1.0 * b, head_dy=-.01 * b); w = stepy(Pr, k, hd, yf, f); Pr['hip_dy'] += .03 * abs(w); Pr['lean_side'] += 2.6 * w; Pr['arms'] = {1: [(.42, .26, .04), (.30 + .06 * w, .56, .10)], -1: [(-.44, .26, .04), (-.30 + .06 * w, .56, .10)]}
    return k, V((1.98 - yf(f), .15, .022)), 334, Pr, 'x_o' if f >= GRAB + 8 else 'bk', 0.
def soldierG(f, cam):
    P0 = SP_ + V((-.66 * (1 - E_(f, 1233, 1250)), 0, 0))                                  # he steps quickly into the line: he is never seen as half a man at the edge for long
    k = KG; D = HT[k] / 2.69; b = sin(f * .16); nr = E_(f, 1282, 1296); up = E_(f, LOOKF, LOOKF + 8); pk_ = E_(f, LOOKP + 2, LOOKP + 10); p1, p2 = bump(f, GRAB + 5, 4), bump(f, GRAB + 11, 5); lt = E_(f, OUTF, OUTF + 8); sh_ = sin(f * 1.7) * (nr * (1 - up) + pk_ * (1 - lt) * .7); hd = .05 + .012 * b + .02 * nr * (1 - up) - .01 * up
    Pr = base(k, hd, lean_side=-3 * nr * (1 - up) + 1.0 * b + .5 * sh_ - 2 * pk_ * (1 - lt) + 4 * (p1 + p2) - 3 * lt, head_dy=-.02 * nr + .03 * up - .01 * b); ang = ANG; w_ = stepy(Pr, k, hd, lambda q: .66 * E_(q, 1233, 1250), f); Pr['hip_dy'] = Pr.get('hip_dy', 0) + .03 * abs(w_); Pr['lean_side'] += 2.5 * w_
    ln = D2R(Pr['lean_side']); sh = {s: off_card(P0, D, cam, s * .29 + .75 * sin(ln), 1.80 - hd, .05) for s in S1}; oc = lambda tx, ty, fr: off_card(P0, D, cam, tx + (ty - 1.0) * sin(ln), ty - hd + .05, fr); n = V((cam.x - P0.x, cam.y - P0.y, 0)).normalized(); fa = math.atan2(n.x, -n.y); G['fa'] = fa
    pk = G['pk']; pk.location = oc(.125, PY, .080); pk.rotation_euler = (0, 0, fa); G['fp'] = oc(.125, PY + .02 + .07 * E_(f, GRAB + 1, GRAB + 6) + .09 * E_(f, GRAB + 7, GRAB + 12), .045); G['nn'] = n
    gd_ = E_(f, 1346, 1354) * (1 - E_(f, 1376, 1386)); hL = oc(-.36 + .02 * b, 1.06 + .01 * b, .09).lerp(oc(-.52, 1.50, .10), lt); hR = oc(.44 + .01 * sh_, 1.06 + .01 * b, .08).lerp(oc(.86, 2.28 + .02 * sh_, .06), max(E_(f, GO + 16, GRAB - 6), lt))
    for i, s in enumerate(S1):
        h, q0 = V(hL if s < 0 else hR), sh[s]; G['hb2'][i].location = h; el = (h + q0) / 2 + V((s * .15, -.03, -.07)); [setattr(q_, 'co', (*((1 - u) ** 2 * h + 2 * u * (1 - u) * el + u * u * q0), 1)) for q_, u in ((q_, i_ / 20) for i_, q_ in enumerate(G['arms'][i].data.splines[0].points))]
    Pr['arms'] = {s: [(s * -.08, .20, -.30), (s * -.16, .30, -.34)] for s in S1}
    e = 's_w' if f < 1288 else blink(f, 1288, 's_w', 's_sw_t') if f < LOOKF + 6 else blink(f, LOOKF + 6, 's_sw_t', 's_fk_t') if f < LOOKP + 4 else blink(f, LOOKP + 4, 's_fk_t', 's_fd_t') if f < LOOKP + 18 else blink(f, LOOKP + 18, 's_fd_t', 's_fk_t') if f < 1378 else blink(f, 1378, 's_fk_t', 's_fz_t') if f < GRAB else 's_o' if f < BOWF else 's_dr'; return k, P0, ang, Pr, e, 0.
ANG = 20


# ------------------------------------------------------------------ the penguin
def heroG(f):
    p = G['h']; x, y = float(XG(f)), float(YG(f)); v = math.hypot(float(XG(f + 1)) - float(XG(f - 1)), float(YG(f + 1)) - float(YG(f - 1))) / 2; mv = min(1, v / .010) * (1 - E_(f, LIFT, STOP - 6)); ph = 13.5 * y; b = sin(f * .2)
    go = E_(f, GO, GRAB - 8); bk_ = E_(f, OUTF - 1, BOWF + 5); wk = sin(pi * seg(f, GO, GRAB - 8)) ** .5 if GO < f < GRAB - 8 else sin(pi * seg(f, OUTF, BOWF + 2)) ** .5 if OUTF < f < BOWF + 2 else 0.; p2_ = 2 * pi * (f - GO) / 14; rl = 8 * sin(ph) * mv + 7 * sin(p2_) * wk; sw = 24 * sin(ph) * mv + 20 * sin(p2_) * wk
    lm = E_(f, 1236 - 14, 1236 - 4) * (1 - E_(f, 1236 + 4, 1236 + 12)) + E_(f, 1257 - 9, 1257 - 2) * (1 - E_(f, 1257 + 6, 1257 + 14)); lk = E_(f, LOOKF - 8, LOOKF); up = E_(f, LOOKF - 2, LOOKF + 8) * (1 - E_(f, LOOKP - 2, LOOKP + 8)); dn = E_(f, LOOKP - 2, LOOKP + 8); rch_ = E_(f, GRAB - 12, GRAB - 2) * (1 - E_(f, OUTF - 2, BOWF)); bw = E_(f, BOWF, BOWF + 13); bs = bump(f, BOWF + 15, 6)
    pull = .7 * bump(f, GRAB + 5, 5.5) + bump(f, GRAB + 11, 6); lift = E_(f, LIFT, LIFT + 6) * (1 - E_(f, STOP - 3, STOP)); rz = -74 * E_(f, GO, GO + 14) + 32 * E_(f, OUTF, BOWF + 10); yaw = -58 * lm + (-64 + 52 * E_(f, GO, GO + 14)) * lk * (1 - .8 * rch_) * (1 - bw) + 6 * sin(ph) * mv; nod = -16 * min(1, lm) - 34 * up + 6 * dn + 2 * b + 8 * lift
    A = {a: tuple((bw + .06 * bs) * q for q in v_) for a, v_ in PK.BOW.items()}; ad = lambda k, a: A.__setitem__(k, tuple(i + j for i, j in zip(A.get(k, (0, 0, 0)), a)))
    for k, a in PA.FL(16 + 8 * sin(ph) * mv + 3 * b + 8 * wk + 22 * pull).items(): ad(k, tuple(q * (1 - .6 * bw) for q in a))
    ad('Chest', (-5 * (1 - bw) + NK[0] * rch_ - 9 * pull, 0, -10 * min(1, lm + lk) * (1 - rch_) * (1 - bw))); [ad(k, (nod * .25 + NK[1] * rch_ - 4 * pull, 0, yaw * w)) for k, w in (('N1', .2), ('N2', .25), ('N3', .25))]; ad('Head', (nod * .25 + NK[2] * rch_, -.5 * rl, yaw * .3)); A.update(LUp=(-max(0, sw) - 40 * lift, 0, 0), RUp=(-max(0, -sw), 0, 0)); PK.lpose(p, A)
    wa = E_(f, GO, GRAB - 8); x1, y1 = lerp(x, X1[0], wa), lerp(y, X1[1], wa); hop = .022 * abs(cos(ph)) * mv + .018 * abs(cos(p2_)) * wk; sq = [1 + .006 * b]; put = lambda X, Y: (PK.lput(p, X, Y, .02 + hop, rz, 6 * bw, rl + 3 * lift, sq[0]), bpy.context.view_layer.update()); put(x1, y1); fi = G['fi']; fp, fa = G['fp'], G['fa']; tl = fp + V((0, 0, TL)) + G['nn'] * .10; w = E_(f, GRAB - 12, GRAB - 1)
    if w > 0:                                                                             # the beak meets the tail: shift the feet so that it really touches
        if f < OUTF: q = PK.lbone(p, 'Head', V(G['bk0'])).translation; sq[0] += w * min(.13, max(-.04, (tl.z - q.z) / max(.5, q.z))); put(x1, y1); q = PK.lbone(p, 'Head', V(G['bk0'])).translation; d = tl - q; x1 += d.x * w; y1 += d.y * w; G['dz'] = d.z; put(x1, y1)
        else: sq[0] += .115 * (1 - E_(f, OUTF - 1, OUTF + 8)); put(lerp(XB[0][0], XB[1][0], bk_), lerp(XB[0][1], XB[1][1], bk_))
    PK.lwink(p, any(a <= f < a + 4 for a in (1216, 1275, 1306, 1352, 1390, 1446))); bpy.context.view_layer.update(); q = PK.lbone(p, 'Head', V(G['bk0'])).translation; fi.rotation_mode = 'XYZ'; fi.scale = (1, 1, 1)
    if '--pos' in sys.argv: print('POS', f, 'hero %.3f %.3f' % (x1, y1), 'beak %.3f %.3f %.3f' % tuple(q), 'tail %.3f %.3f %.3f' % tuple(tl), flush=True)
    if f < OUTF - 5: fi.location = fp; fi.rotation_euler = (0, pi / 2, fa)
    else: u = E_(f, OUTF - 5, OUTF + 1); sw_ = .30 * sin((f - OUTF) * .55) * math.exp(-max(0, f - OUTF) / 16); a_ = pi / 2 - .25 * u + sw_; fi.rotation_euler = (0, a_, fa); fi.location = fp.lerp(q + V((TL * cos(a_), -.01, -TL * sin(a_) - .01)), u)
NK = [8, -8, -12]; X1 = (-.52, -1.42); TL = .165; PY = 1.27; XB = ((-.723, -1.322), (-.38, -1.44)); LAST = {}


def apply_g(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0)
    for l in ('dr', 'rg', 'mk', 'fe', 'stk'): [setattr(o, 'location', HID) for o in G[l]]
    G['web'].hide_render = True; G['spd'].location = HID; G['med'].location = HID; G['dm'].location = HID; PK.lshow(G['pg'], False)
    for i, p in enumerate(G['fr']): PK.lput(p, (-3.7, 2.95, 4.2)[i], YE + .06, .80, (30, -30, -40)[i] + 10 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(PA.FL(8), N3=(4 * sin(f * .07 + i), 0, 14 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
    L = [(lambda q: (q[0], q[1] + V((1.5 * E_(f, 1335, 1400), 0, 0)), *q[2:]))(PP.band(1, f, cam))] + [man(i, f, cam) for i in range(4)] + [(lambda q: (q[0], q[1] + V((.55, 0, 0)), *q[2:]))(PP.kid(i, f, cam)) for i in range(3)] + [bossG(f, cam), soldierG(f, cam)]; heroG(f); bpy.context.view_layer.update(); people(L, cam)


if __name__ == '__main__': run('G', 'pf_set', build_f, apply_g, PT, F0, F1)

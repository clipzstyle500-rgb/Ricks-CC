#!/usr/bin/env python3
"""Penguin general video, shots 26-28 (48.30-53.40 s, frames 1449-1612). Same square and set as penguin_parade.py (take H).
the whole army holds its breath (round cheeks, along the row) > the Commander's lip shakes, one tear > "Promoted!", crying and happy: all let their breath out, hats fly, the camera falls back
python penguin_army.py --take H --frames 1449,1500 | --range a b [--scale] [--samples] | --cam   -> $GTFR/H1500.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'H']
import penguin_stop as PS
from penguin_stop import *
F0, F1 = 1449, 1613
INH, FULL, RISE, TEAR, SHO, SHE, CHEER = 1458, 1468, 1484, 1516, 1565, 1587, 1572
ROWS = [(1449, -1.52, 1.20, 2.10, .85, -1.24, 1.18, .4), (1468, -1.02, 1.18, 2.22, .85, -.88, 1.22, .2), (1488, -.36, 1.14, 2.34, .80, -.40, 1.26, .0), (1506, .30, 1.17, 1.98, .62, .05, 1.22, -.2), (1526, .66, 1.27, 1.44, .55, .40, 1.22, -.3), (1550, .72, 1.32, 1.20, .55, .60, 1.28, -.1), (1565, .71, 1.32, 1.24, .55, .62, 1.26, .0), (1583, .53, 1.24, 1.76, .55, .54, 1.18, .2), (1602, .27, 1.18, 2.50, .55, .34, 1.10, .3), (1624, .20, 1.16, 2.90, .55, .20, 1.06, .2)]
PT = path(cam_keys(ROWS, F0, F1))
RW = (('pg_g5', -1.34, .98, 14), ('pg_g4', -.60, 1.06, 10), ('pg_g0', .16, .92, 350)); SO = V((-2.02, .62, .012)); BO = V((.72, .55, .022)); PE = (-.12, -.16)
E['a_cal'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.04, tilt=-.3, pupil=(.2, .7)); E['a_in'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.6, pupil=(.2, .7)); E['a_puf'] = dict(E['pg_puff'], pupil=(.2, .7)); E['a_pu2'] = dict(E['pg_puff'], pupil=(.85, .1)); E['a_yay'] = dict(E['happy'], mouth='laugh', brow=.07); E['a_ya2'] = dict(E['happy'], eyes='closed', mouth='grin_open', brow=.05)
E['a_so'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-1.0, pupil=(.6, .7)); E['a_sr'] = dict(E['shocked'], mouth='line', brow=.08, tilt=-.8, pupil=(.9, .2)); E['b_lk'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, tilt=-.8, pupil=(-.8, .6))
for i_ in range(6): E['b_we%d' % i_] = dict(E['happy'], eyes='wide', mouth='wavy', brow=.05, tilt=-1.5, pupil=(-.55, .45), weep=.12 * i_)
E['b_wi'] = dict(E['r_in'] if 'r_in' in E else dict(E['happy'], eyes='closed', mouth='o', brow=.09), weep=.6); E['b_wd'] = dict(E['happy'], eyes='closed', mouth='smile', brow=.05, tilt=-.8, weep=.6)
for m_, n_ in (('o', 'o'), ('c', 'smile'), ('s', 'shout')): E['bw_' + m_] = dict(E['happy'], eyes='closed', mouth=n_, brow=.04, tilt=-.4, weep=.6)
_r = []
def loud(f):
    """how loud the Commander is on this frame, 0..1, from the real voice"""
    if not _r:
        import librosa; x, sr = librosa.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rio_clips/voice/penguin_general_dialogue.mp3'), sr=16000); q = [float(np.sqrt((x[int(k / 30 * sr):int((k + 1) / 30 * sr)] ** 2).mean())) for k in range(SHO, SHE)]; _r.extend([min(1., v / (max(q) * .8)) for v in q])
    return _r[f - SHO] if SHO <= f < SHE else 0.
def puff(f): return E_(f, INH + 3, FULL)
def cheer(f, d=0): return E_(f, CHEER + d, CHEER + d + 9)


def armyman(i, f, cam):
    k, x, y, ang = RW[i]; x -= (.45 * (f > 1545), .09 * (f > 1545), 0)[i]; xf = lambda q: x + (i == 2) * (.06 * E_(q, 1535, 1572) - .70 * E_(q, 1510, 1527) * (1 - E_(q, 1571, 1587))); d = 2 * i; b = sin(f * .16 + 1.7 * i); p = puff(f - i) * (1 - cheer(f, d)); c = cheer(f, d); jm = abs(sin((f - CHEER - d) * .30)) * c; q = sin(f * 1.5 + i) * E_(f, 1520, 1560) * (1 - c); hd = .05 + .012 * b * (1 - p) - .03 * p - .07 * jm + .03 * bump(f, CHEER + d, 6)
    Pr = base(k, hd, lean_side=1.0 * b * (1 - .6 * p) + .6 * q + 2.5 * c * sin(f * .30 + i), head_dy=-.035 * p - .01 * b); a0 = {s: [(s * .36, .30, .03), (s * .28, .62, .05)] for s in S1}
    hu = round(c * (.05 + .07 * abs(sin((f - CHEER) * .16 + i))), 2)
    if i == 0: G['tb'].location = off_card(V((x, y, .012)), HT[k] / 2.69, cam, .02, .44 + .01 * b, .22); G['tb'].rotation_euler = (0, .04 * b, 0); G['tb'].scale = (.86,) * 3; Pr['arms'] = {s: [(s * .44, .26, .08), (s * .22, .52, .26)] for s in S1}
    else: Pr['arms'] = {s: B5.mix(c * (i < 2), a0[s], [(s * .24, -.14, .06), (s * .20, -.80 - hu, .16)]) for s in S1}
    if c > .5: Pr['over'] = (1, -1) if i == 1 else ()
    if c > .05: Pr['hat_up'] = hu; Pr['hat_tilt'] = round(4 * sin(f * .22 + 2 * i) * c, 1)
    e = 'a_cal' if f < INH + i else 'a_in' if f < FULL - 2 + i else ('a_puf' if f < 1500 else 'a_pu2') if f < CHEER + d else ('a_yay', 'a_ya2')[((f + 9 * i) // 12) % 2]; walk(Pr, k, hd, xf, f)
    return k, V((xf(f), y, .012)), ang, Pr, e, 0.
def soldierH(f, cam):
    k = KG; D = HT[k] / 2.69; b = sin(f * .16); sh_ = sin(f * 1.7) * (1 - E_(f, 1496, 1510)); c = cheer(f, 4); hd = .05 + .012 * b; Pr = base(k, hd, lean_side=1.0 * b + .5 * sh_ + 2 * c, head_dy=-.02 * E_(f, INH, FULL) - .01 * b); Pr['arms'] = {s: [(s * .36, .30 + .01 * b, .03), (s * .28, .62 + .01 * b, .05)] for s in S1}
    n = V((cam.x - SO.x, cam.y - SO.y, 0)).normalized(); ln = D2R(Pr['lean_side']); G['pk'].location = off_card(SO, D, cam, .125 + .27 * sin(ln), PY - hd + .05, .06); G['pk'].rotation_euler = (0, 0, math.atan2(n.x, -n.y)); return k, SO, 22, Pr, 'a_so' if f < 1512 else blink(f, 1512, 'a_so', 'a_sr'), 0.
def bossH(f, cam):
    k = KB; b = sin(f * .16 + 1); tk = loud(f); wp = E_(f, TEAR - 4, TEAR + 6) * (1 - E_(f, SHO - 9, SHO - 5)); inh = E_(f, SHO - 9, SHO - 3) * (1 - E_(f, SHO - 1, SHO + 2)); sho = E_(f, SHO - 1, SHO + 4); q = sin(f * 1.7) * wp; hd = .06 + .012 * b + .006 * q - .02 * inh - .05 * sho * abs(sin((f - SHO) * .24)) + .04 * bump(f, SHO, 5)
    Pr = base(k, hd, lean_side=1.0 * b + .7 * q - 6 * inh + 3 * sho * sin((f - SHO) * .24), head_dy=.012 * abs(q) + .02 * wp - .03 * inh + .03 * tk - .01 * b); a0 = {s: [(s * .44, .26, .04), (s * .30, .56, .10)] for s in S1}; a1 = {s: [(s * .46, .16, .12), (s * .12, .16, .26)] for s in S1}; a2 = {-1: [(-.52, -.06, .06), (-.52 - .03 * sin(f * .5), -.62 - .06 * tk, .12)], 1: [(.30, .30, .16), (-.10, .26 + .02 * sin(f * .5), .30)]}
    Pr['arms'] = {s: B5.mix(sho, B5.mix(wp, a0[s], a1[s]), a2[s]) for s in S1}
    if sho > .1: Pr['hat_up'] = round(.12 * sho * (.4 + .6 * tk), 3); Pr['hat_tilt'] = round(5 * sin(f * .9) * sho, 1)
    e = 'b_lk' if f < TEAR else 'b_we%d' % int(round(5 * seg(f, TEAR + 4, TEAR + 32))) if f < SHO - 9 else 'b_wi' if f < SHO else 'bw_' + ('c' if tk < .12 else 's' if tk > .35 else 'o') if f < SHE else 'b_wd'; return k, BO, 338, Pr, e, 0.
def heroH(f):
    p = G['h']; b = sin(f * .2); bw = 1 - E_(f, RISE, RISE + 18); tu = E_(f, RISE + 6, RISE + 26); nod = 2 * b - 12 * tu; yaw = 16 * tu; A = {a: tuple(bw * q for q in v) for a, v in PK.BOW.items()}; ad = lambda k, a: A.__setitem__(k, tuple(i + j for i, j in zip(A.get(k, (0, 0, 0)), a)))
    for k, a in PA.FL(16 + 3 * b + 30 * cheer(f) * abs(sin(f * .3))).items(): ad(k, tuple(q * (1 - .6 * bw) for q in a))
    ad('Chest', (-5 * (1 - bw), 0, 0)); [ad(k, (nod * .25, 0, yaw * w)) for k, w in (('N1', .2), ('N2', .25), ('N3', .25), ('Head', .3))]; st = sin(pi * seg(f, RISE + 6, RISE + 26)); A.update(LUp=(-18 * max(0, sin(f * .45)) * st, 0, 0), RUp=(-18 * max(0, -sin(f * .45)) * st, 0, 0)); PK.lpose(p, A); PK.lput(p, PE[0] + .08 * (f > 1545), PE[1], .02, -42 + 74 * tu, 6 * bw, 5 * st * sin(f * .45), 1 + .006 * b); PK.lwink(p, any(a <= f < a + 4 for a in (1504, 1548, 1592))); bpy.context.view_layer.update()
    q = PK.lbone(p, 'Head', V(G['bk0'])).translation; fi = G['fi']; fi.rotation_mode = 'XYZ'; a_ = pi / 2 - .25 + .08 * sin(f * .25) + .16 * st * sin(f * .45); fi.scale = (1, 1, 1); fi.rotation_euler = (0, a_, math.atan2((G['cam'].location.x - q.x), -(G['cam'].location.y - q.y))); fi.location = q + V((TL * cos(a_), -.01, -TL * sin(a_) - .01))


def apply_h(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0)
    for l in ('dr', 'rg', 'mk', 'fe', 'stk', 'hb2'): [setattr(o, 'location', HID) for o in G[l]]
    [setattr(o, 'hide_render', True) for o in G['arms']]; G['web'].hide_render = True; G['spd'].location = HID; G['med'].location = HID; G['dm'].location = HID; PK.lshow(G['pg'], False)
    for i, p in enumerate(G['fr']): PK.lput(p, (-5.2, 2.95, 4.2)[i], YE + .06, .80, (30, -30, -40)[i] + 10 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(PA.FL(8), N3=(4 * sin(f * .07 + i), 0, 14 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
    L = [armyman(i, f, cam) for i in range(len(RW))] + [soldierH(f, cam), bossH(f, cam)]; heroH(f); bpy.context.view_layer.update(); people(L, cam)


if __name__ == '__main__': run('H', 'pf_set', build_f, apply_h, PT, F0, F1)

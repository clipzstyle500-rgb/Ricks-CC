#!/usr/bin/env python3
"""Ice road video (UK), take N = shots 8-10, 20.4-27.3 s, frames 613-823 (8 frames to melt out of M and into O). Same road, same car, one camera path that drives along. Morning turns slowly into evening.
"Slowly! Slowly!" (policeman) "So you do the sensible thing. You slow down to twenty. And that is the worst thing you could do."
policeman jumps out of the snow bank and runs beside the car > driver lifts his tea like a gentleman > a dial pops up, the needle falls into the red middle > policeman slaps both cheeks > the seal swims by with a swim ring, camera goes down to the ice
python ice_slow.py --take N --frames 620,700 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/N0620.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'N']
import ice_drive as D
from ice_drive import *
F0, F1 = 613, 824; NF = 900
_v = np.array([D.VC * (1 - PQ.ss(540, 563, f)) + max(0, f - D.LEAP) * .0125 for f in range(NF)]); _v[:300] = D.VC; _v0 = .0125 * (624 - D.LEAP)
for f in range(624, NF): _v[f] = .070 + .035 * (1 - PQ.ss(700, 740, f)) + (_v0 - .105) * (1 - PQ.ss(622, 648, f)) + .0125 * min(4, f - 624) * (1 - PQ.ss(624, 640, f))
_X2 = np.cumsum(_v) - np.cumsum(_v)[326]; _XC2 = gaussian_filter1d(_X2, 5.0) - .42 * np.array([PQ.ss(607, 615, f) * (1 - PQ.ss(619, 634, f)) for f in range(NF)])
def along(f): return float(np.interp(f, range(NF), _X2))
D.along = along
def spot(f, a=0., b=0., z=0.): return HD * (along(f) + a) + NB * b + V((0, 0, z))
D.spot = spot
ROWS = [(588, .18, 1.16, 2.50, 0, -.20, 2.70, -.2), (605, .10, 1.24, 2.10, 0, -.10, 2.40, .1), (630, .24, 1.24, 3.00, 0, .10, 2.20, .2), (650, .32, 1.46, 2.55, .2, .25, 2.05, -.1), (668, .28, 1.45, 2.44, .2, .20, 1.98, -.2), (688, .12, 1.41, 2.10, 0, .05, 1.98, .1), (708, .06, 1.37, 1.80, 0, .0, 1.95, .2), (733, .09, 1.34, 1.72, 0, .05, 1.84, 0), (745, .07, 1.34, 1.70, 0, .08, 1.84, -.1), (768, .16, 1.46, 2.22, .2, .20, 1.95, -.2), (784, .28, 1.34, 2.50, .2, .22, 2.10, 0), (802, .16, .80, 3.20, 0, .15, 2.35, .2), (824, .02, .10, 3.30, -.5, .05, 1.95, 0)]
def keys():
    K0 = cam_keys(ROWS, F0, F1); o = []
    for f, c, t, ro, d, L in K0: q = HD * float(np.interp(f, range(NF), _XC2)); o.append((f, (c[0] + q.x, c[1] + q.y, c[2]), (t[0] + q.x, t[1] + q.y, t[2]), ro, d, L))
    return o
PT = path(keys())
BRK = 628                                                                                 # he sees the policeman and brakes
def carM(f):
    lp = E_(f, LEAP, LEAP + 5) * (1 - E_(f, LEAP + 12, LEAP + 20)); nose = 2.6 * bump(f, BRK + 12, 14) + 1.4 * bump(f, 731, 9); return Matrix.Translation(spot(f, 1.25, 0, .008 * sin(f * 1.7) + .05 * bump(f, LEAP + 3, 5))) @ Matrix.Rotation(D2R(RZ), 4, 'Z') @ Matrix.Rotation(D2R(-5.5 * lp + .5 * sin(f * 1.1) + nose), 4, 'X')
D.carM = IH.carM = carM
def inc(f, p): return carM(f) @ (V(p) + V((0, 1.25, 0)))
D.inc = inc
FL_N = [u for i, u in enumerate(D.FLG[:8]) if i not in (5, 7)] + [56.0]


# ---------------------------------------------------------------- set
def dial():
    """round speed dial without any number: green - RED middle - green; chrome stalk"""
    ch, fc, bk = flat('dch', (.72, .74, .78), .18, metal=.9), flat('dfc', (.90, .87, .78), .5, emit=.10), flat('dbk', (.03, .03, .04), .4); col = [flat('dz%d' % i, c, .5, emit=.16) for i, c in enumerate(((.05, .42, .12), (.80, .02, .02), (.05, .42, .12)))]
    sweep('ds', [(0, .02, -.30), (0, .02, -.14)], .012, ch, 12); sweep('dr_', [(0, -.012, 0), (0, .05, 0)], .158, ch, 48); dsc = lambda r, y, m: mesh('dd', [(r * cos(a), y, r * sin(a)) for a in np.linspace(0, 6.2832, 64, endpoint=False)], [tuple(range(64))], m); dsc(.140, -.0135, fc)
    for (a0, a1), m in zip(((200, 122), (118, 62), (58, -20)), col):
        v = [(r * cos(D2R(a)), -.016, r * sin(D2R(a))) for a in np.linspace(a0, a1, 24) for r in (.094, .130)]; mesh('dz', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(23)], m)
    for a in np.linspace(200, -20, 12): v = [(r * cos(D2R(a)) - s * .0022 * sin(D2R(a)), -.018, r * sin(D2R(a)) + s * .0022 * cos(D2R(a))) for r in (.100, .130) for s in S1]; mesh('dt', v, [(0, 1, 3, 2)], bk)
def needle():
    m = flat('dnd', (.03, .03, .04), .35); mesh('dn', [(-.03, -.024, -.008), (-.03, -.024, .008), (.116, -.024, .002), (.116, -.024, -.002)], [(0, 1, 2, 3)], m); sweep('dh', [(0, -.030, 0), (0, -.012, 0)], .017, m, 20)
def ring():
    """blow-up swim ring, orange and white"""
    a_, b_ = flat('rgo', (.95, .22, .02), .28, emit=.35), flat('rgw', (.92, .92, .90), .28, emit=.35); n, k = 64, 20; R_, r = .335, .105; v = [(r * sin(6.2832 * j / k), (R_ + r * cos(6.2832 * j / k)) * cos(6.2832 * i / n), (R_ + r * cos(6.2832 * j / k)) * sin(6.2832 * i / n)) for i in range(n) for j in range(k)]
    o = mesh('rng', v, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], a_, True); o.data.materials.append(b_)
    for p in o.data.polygons: p.material_index = (p.index // k) // 8 % 2
    return o
def build_n():
    old, oc, of_ = D.along, D.clear, D.FLG
    def clear2(m): D.along = lambda f: old(788) if f == 492 else old(836); r = oc(m); D.along = old; return r
    D.clear = clear2; D.FLG = [u if i != 5 else -18. for i, u in enumerate(FL_N)]; sc = D.build_m()
    G['dia'] = grp('dia', made(dial)); G['ndl'] = grp('ndl', made(needle)); G['ring'] = grp('ring', made(ring))
    sm_ = BS.tex_mat('snd2', 'noise', (.80, .85, .93), (.97, .97, .99), scale=9, bump=.3); G['dr2'] = [ball(HID[:], .03, sm_, seg=10) for _ in range(900)]; return sc


# ---------------------------------------------------------------- sky: morning > evening
EVE = [(.0, (.30, .22, .30)), (.02, (1.0, .50, .16)), (.10, (.98, .36, .20)), (.22, (.70, .24, .34)), (.42, (.26, .17, .42)), (.80, (.07, .10, .32))]; MOR = [(p * .62, c) for (p, _), c in zip(EVE, ((.50, .52, .60), (1.0, .74, .40), (1.0, .66, .42), (.78, .66, .66), (.34, .52, .80), (.07, .22, .58)))]
def sky(sc, f):
    k = E_(f, 634, 800); nt = sc.world.node_tree; r = next(n for n in nt.nodes if n.type == 'VALTORGB').color_ramp.elements; mx = lambda a, b: tuple(x + (y - x) * k for x, y in zip(a, b))
    order = list(range(6)) if k < .5 else list(range(6))[::-1]
    for i in order: r[i].position = MOR[i][0] + (EVE[i][0] - MOR[i][0]) * k; r[i].color = (*mx(MOR[i][1], EVE[i][1]), 1)
    if 'cln' not in G: G['cln'] = next(n.name for n in nt.nodes if n.type == 'MIX' and tuple(round(v, 2) for v in n.inputs[7].default_value)[:3] == (1.0, .88, .78))
    nt.nodes[G['cln']].inputs[7].default_value = (*mx((1., .88, .78), (1., .52, .36)), 1); s = bpy.data.objects['sun'].data; s.color = mx((1, .78, .52), (1, .62, .34)); s.energy = 3.8 - .4 * k; s = bpy.data.objects['key'].data; s.color = mx((1, .93, .86), (1, .90, .82)); s.energy = 1.9 + .3 * k


# ---------------------------------------------------------------- things
POP, TW, SLAP = 714, 740, 763                                                             # dial pops up, needle in the red, hands on the cheeks
DL = (.32, -.56)
def dialM(f, cam):
    k = E_(f, POP, POP + 6); w = math.exp(-max(0, f - POP - 5) / 6) * sin((f - POP - 5) * .95) * (f > POP + 5); p = inc(f, (DL[0], DL[1], G['dsh'][1])) + V((0, 0, -.16 + .42 * k + .035 * w)); d = V((cam.x - p.x, cam.y - p.y, 0)); return Matrix.Translation(p) @ Matrix.Rotation(math.atan2(d.y, d.x) + pi / 2, 4, 'Z') @ Matrix.Rotation(D2R(-10 + 7 * w), 4, 'X') @ Matrix.Rotation(D2R(6 * w), 4, 'Y')
def ndl(f):
    a = 8 + 82 * ease(seg(f, 722, TW)) + 7 * bump(f, TW + 3, 5) + 1.5 * sin(f * 1.9) * (f < 722 or f > TW + 6); return Matrix.Rotation(D2R(-a), 4, 'Y')
def sealN(f):
    k = E_(f, 778, 800); nod = bump(f, 806, 6); p = spot(f, .05 + 1.9 * (E_(f, 776, 802) - 1) + .10 * sin(f * .1), -1.95, tri(k, -3.2, -.90)); return Matrix.Translation(p) @ Matrix.Rotation(D2R(-12 * k + 8 * nod + 3 * sin(f * .2)), 4, 'Y') @ Matrix.Rotation(D2R(-10), 4, 'Z') @ Matrix.Rotation(D2R(-22), 4, 'X') @ Matrix.Scale(1.45, 4)
JO = 612                                                                                  # the policeman comes out of the snow
def copP(f):
    """place beside the car on the far side: he flies out of the snow bank, then runs along (the car hides his legs)"""
    j = ease(seg(f, JO, JO + 17)); a, b = tri(j, 3.3, -.12) + 1.97 * E_(f, 684, 702) * (1 - E_(f, 747, 760)) + .50 * E_(f, 747, 760), tri(j, 3.1, 1.42); z = tri(E_(f, JO, JO + 7), -1.9, 0) + .75 * bump(f, JO + 9, 9); run_ = E_(f, JO + 18, JO + 24); jog = .065 * abs(sin(f * .42)) * run_ * (1 - .5 * E_(f, SLAP - 6, SLAP)); return spot(f, a, b, z + jog), run_
def snow(f):
    D_ = G['dr2']; n = 0; r = random.Random(7); P0 = spot(JO, 3.3, 3.1)
    for _ in range(700):
        a, v, vz, q, s0 = r.uniform(0, 6.283), r.uniform(.3, 2.2), r.uniform(1.0, 5.2), r.uniform(.25, 1) ** 2 * 2.0 + .25, r.uniform(0, 4); s = (f - JO - 1 - s0) / 30; z = .35 + vz * s - 4.9 * s * s
        if s > 0 and z > -.05: o = D_[n]; n += 1; o.location = P0 + V((cos(a) * (.25 + v * s), sin(a) * (.2 + .7 * v * s), z)); o.scale = (.015 * q,) * 3
    for j in range(120):                                                                   # his running boots throw a little snow over the bonnet line
        t0 = JO + 20 + j * 1.55; s = (f - t0) / 30; vx, vz, q = r.uniform(-1.2, .2), r.uniform(1.6, 3.2), r.uniform(.3, .9); z = .1 + vz * s - 4.9 * s * s
        if 0 < s < 1 and z > 0 and n < len(D_): o = D_[n]; n += 1; o.location = spot(t0, .4 + vx * s, 1.5 + r.uniform(-.2, .3), z); o.scale = (.013 * q,) * 3
    [setattr(o, 'location', HID) for o in D_[n:]]


# ---------------------------------------------------------------- people
ex('n_eek', 'shocked', mouth='o', brow=.12, tilt=-1.2, pupil=(.9, -.2)); ex('n_sq', 'shocked', mouth='teeth', brow=.08, tilt=-.8, pupil=(.8, -.1)); ex('n_ok', 'shocked', mouth='line', brow=.07, tilt=-.4, pupil=(.8, -.1)); ex('n_bl', 'shocked', eyes='closed', mouth='line', brow=.05); ex('n_idea', 'shocked', mouth='smile', brow=.08, tilt=-.2, pupil=(.5, .2)); ex('n_smug', 'happy', eyes='closed', mouth='smile', brow=.06, tilt=.3); ex('n_dial', 'shocked', mouth='smile', brow=.07, tilt=-.3, pupil=(.85, .55)); ex('n_sm', 'shocked', mouth='smile', brow=.05, tilt=-.2, pupil=(.3, .1)); ex('n_bs', 'happy', eyes='closed', mouth='smile', brow=.04)
ex('c_s', 'shocked', mouth='teeth', brow=.10, tilt=-1.1, pupil=(-.7, .2)); ex('c_o', 'shocked', mouth='o', brow=.11, tilt=-1.2, pupil=(-.7, .2)); ex('c_a', 'shocked', mouth='shout', brow=.12, tilt=-1.2, pupil=(-.7, .2)); ex('c_l', 'shocked', mouth='line', brow=.10, tilt=-1.0, pupil=(-.7, .2)); ex('c_ph', 'shocked', mouth='smile', brow=.08, tilt=-.5, pupil=(-.8, .2)); ex('c_b', 'shocked', eyes='closed', mouth='line', brow=.07); ex('c_lk', 'shocked', mouth='wavy', brow=.09, tilt=-.9, pupil=(-.9, .7)); ex('c_hor', 'shocked', mouth='shout', brow=.14, tilt=-1.3, pupil=(-.5, .35)); ex('c_hor2', 'shocked', mouth='wavy', brow=.13, tilt=-1.3, pupil=(0, 0))
SAY = ['c_s', 'c_o', 'c_o', 'c_a', 'c_l', 'c_a', 'c_s', 'c_a']
def driverN(f, cam):
    b = sin(f * .28); D_ = HT[KD] / 2.69; jl = bump(f, BRK + 2, 6); nose = bump(f, BRK + 12, 14); g = E_(f, 684, 692); hi = E_(f, 692, 704); nod = bump(f, 712, 7); lk = E_(f, 718, 726) * (1 - E_(f, 750, 758)); P_ = inc(f, DS) + V((0, 0, .05 * jl)); hd = .05 + .010 * b + .03 * nose + .05 * nod; lean = 1.5 * b + 8 * nose - 3 * hi + 4 * lk - 6 * bump(f, BRK + 1, 7) - 9 * E_(f, LEAP, LEAP + 6) * (1 - E_(f, 618, 628))
    Pr = base(KD, hd, lean_side=lean, head_dy=-.02 * jl + .03 * nod); dsp = D.dash(f); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); w = dsp - P_; cx, cz = w.dot(rt) / D_, w.z / D_; hx, hz_ = tri(hi, cx, 1.00 + .03 * b), tri(hi, cz + .05, 1.90 + .04 * b + .10 * nod); tx, ty = tri(g, .62, hx - .02), tri(g, 1.02, hz_)
    Pr['arms'] = {-1: rch(KD, Pr, 30, -1, -.72, 1.68 + .03 * abs(sin(f * .33)), .30, .10), 1: rch(KD, Pr, 30, 1, tx, ty, .10, .08)}; Pr['hat_up'] = round(.12 * jl + .05 * bump(f, 733, 6) + .42 * bump(f, LEAP + 7, 9), 3); Pr['hat_tilt'] = round(2 * b + 6 * nose - 14 * bump(f, LEAP + 7, 9), 1)
    e = 'm_go' if f < 624 else 'n_eek' if f < 638 else 'n_sq' if f < 652 else 'n_ok' if f < 676 else 'n_bl' if f < 679 else 'n_idea' if f < 700 else 'n_smug' if f < 719 else 'n_dial' if f < 747 else 'n_smug' if f < 758 else 'n_sm' if f < 786 else 'n_bs' if f < 789 else 'n_sm'; return (KD, P_, 30, Pr, e, 0.), off_card(P_, D_, cam, hx, hz_, .13)
def cop(f, cam):
    P_, run_ = copP(f); b = sin(f * .42); up = 1 - E_(f, 680, 692); ph = E_(f, 686, 696) * (1 - E_(f, 722, 730)); sl = ease(seg(f, SLAP - 6, SLAP)); hit = bump(f, SLAP + 2, 6); an = bump(f, SLAP - 8, 7); hd = .05 + .02 * b * run_ + .05 * hit - .03 * an; lean = -7 * up * b * .6 - 5 * ph - 10 * E_(f, 722, 732) * (1 - E_(f, 752, 758)) + 1.2 * b + 5 * sl
    Pr = base(KP, hd, lean_side=lean, head_dy=-.02 * hit); wv = f * .55; A_up = {s: (s * (.78 + .10 * sin(wv + s)), 2.02 + .34 * sin(wv + s * 1.4)) for s in S1}; A_dn = {s: (s * .62, 1.22 + .05 * sin(f * .42 + s * 1.5)) for s in S1}; A_sl = {s: (s * .47, 1.84) for s in S1}; A_an = {s: (s * .92, 1.70) for s in S1}
    w_an = E_(f, SLAP - 13, SLAP - 6); mx = lambda k, p, q: [tuple(x + (y - x) * k for x, y in zip(a, b_)) for a, b_ in zip(p, q)]; AR = {}
    for s in S1:
        u_ = [(s * .34, -.06 - .05 * sin(wv + s * 1.4), .06), (s * (.50 + .12 * sin(wv + s)), -.56 - .16 * sin(wv + s * 1.4), .14)]; an_ = [(s * .40, .02, .05), (s * .74, -.34, .12)]; sl_ = [(s * .46, .02, .16), (s * .20, -.44, .30)]; AR[s] = mx(sl, mx(w_an, mx(up, rch(KP, Pr, 334, s, *A_dn[s], .12, .12), u_), an_), sl_)
    Pr['arms'] = AR; Pr['over'] = (-1, 1) if sl > .5 else (); Pr['hat_up'] = round(.30 * bump(f, JO + 15, 9) + .10 * up * abs(sin(f * .42)) * run_ + .24 * hit, 3); Pr['hat_tilt'] = round(5 * b * up + 9 * hit, 1)
    e = 'c_a' if f < 621 else SAY[(f - 621) // 3 % 8] if f < 647 else 'c_l' if f < 650 else SAY[(f - 650) // 3 % 8] if f < 678 else 'c_l' if f < 688 else 'c_ph' if f < 708 else 'c_b' if f < 711 else 'c_ph' if f < 722 else 'c_lk' if f < 747 else 'c_hor' if f < 792 else 'c_hor2'; return KP, P_, 334, Pr, e, 0.
def cupN(f, h):
    held = f >= 691; p = h if held else D.dash(f); sl = .07 * bump(f, BRK + 14, 15); return Matrix.Translation(p + (HD * sl if not held else V())) @ Matrix.Rotation(D2R(5 * sin(f * .9) * bump(f, BRK + 12, 14)), 4, 'Y') @ Matrix.Rotation(D2R(200), 4, 'Z') @ Matrix.Scale(1.9, 4)
def ringsN(f):
    a = .0010 + .006 * bump(f, BRK + 12, 14) + .0072 * E_(f, 766, 776); D_r = []; nr, na = 14, 40; v = [0, 0, a * sin(f * .9)]
    for i in range(nr):
        r = (i + 1) / nr; z = a * sin(f * .9 - r * 15) * (1 - .3 * r)
        for g in np.linspace(0, 6.2832, na, endpoint=False): v += [.056 * r * cos(g), .056 * r * sin(g), z]
    G['tea'].data.vertices.foreach_set('co', v); G['tea'].data.update()
def apply_n(sc, f):
    cam = set_cam(PT, f); G['fill'].location = (cam.x - 1.4, cam.y - 2, 4.4); c0 = spot(f); G['fill'].rotation_euler = (c0 + V((0, 0, .9)) - G['fill'].location).to_track_quat('-Z', 'Y').to_euler()
    if 'dsh' not in G: D.find_dash(sc)
    sky(sc, f); G['car'].matrix_world = carM(f); ringsN(f); D.crack(f); D.drops(f, {}); snow(f); p, h = driverN(f, cam); G['cup'].matrix_world = cupN(f, h)
    if 'lh' not in G: G['lh'] = [(o, o.location.copy()) for o in bpy.data.objects if o.name.startswith('lhs') or (o.type == 'MESH' and (o.location.xy - V((51.5, 55.))).length < .1)]
    sh = 1.2 * E_(f, 622, 664) - 10.5 * E_(f, 686, 772)                                        # far away behind the trees: keep the lighthouse out from behind his hat
    for o, l in G['lh']: o.location = l + V((sh, 0, 0))
    m = dialM(f, cam); on = f >= POP; G['dia'].matrix_world = m if on else Matrix.Translation(HID); G['ndl'].matrix_world = m @ ndl(f) if on else Matrix.Translation(HID); s = sealN(f); G['seal'].matrix_world = s; G['ring'].matrix_world = s @ Matrix.Translation((.22, 0, .0))
    people([cop(f, cam), p], cam)
if __name__ == '__main__': run('N', 'in_set', build_n, apply_n, PT, F0, F1)

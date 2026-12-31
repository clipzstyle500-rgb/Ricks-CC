#!/usr/bin/env python3
"""Penguin general video, shots 29-31, the end (53.40-60.20 s, frames 1602-1806). Same square and set (take I).
the Commander pins the medal on our soldier (first real smile) > gives him a bucket full of fish (smile freezes), he carries it behind the penguin general, the line salutes the PENGUIN
> the penguin takes a fish and goes away; the soldier turns his medal round: a gold FISH. He holds it out to us: same picture as frame 0 (loop).
python penguin_medal.py --take I --frames 1602,1700 | --range a b [--scale] [--samples] | --cam   -> $GTFR/I1700.png"""
import sys
if '--take' not in sys.argv: sys.argv += ['--take', 'I']
import penguin_stop as PS
from penguin_stop import *
F0, F1 = 1602, 1808
PINM, TAKEH, GIVE, WALK, HALT, OFFM, TURN, GRABF, GOAW, OUTM = 1640, 1655, 1669, 1685, 1731, 1737, 1757, 1757, 1766, 1768
ROWS = [(1602, .00, 1.12, 2.36, .30, -.10, 1.12, .0), (1620, -.06, 1.16, 2.20, .28, -.16, 1.15, .2), (1640, -.12, 1.19, 2.03, .25, -.22, 1.18, .3), (1656, -.06, 1.12, 2.14, .22, -.18, 1.12, .1), (1674, .00, 1.06, 2.42, .10, -.10, 1.05, -.1), (1692, -.08, 1.06, 2.50, -.20, -.06, 1.02, -.2), (1712, -.22, 1.10, 2.48, -.70, -.06, 1.04, .0), (1732, -.36, 1.14, 2.36, -1.0, -.08, 1.08, .3), (1756, -.54, 1.20, 2.10, -1.0, -.11, 1.14, .6), (1782, -.73, 1.25, 1.84, -1.0, -.13, 1.18, .8), (1806, -.80, 1.26, 1.72, -1.0, -.14, 1.20, .9), (1826, -.80, 1.27, 1.64, -1.0, -.14, 1.21, .9)]
PT = path(cam_keys(ROWS, F0, F1))
WY = PchipInterpolator([1602, WALK, WALK + 8, HALT - 6, HALT, 1900], [.25, .25, .13, -.92, -1.0, -1.0]); WX = lambda f: -.72 - .08 * E_(f, WALK, HALT)
SX = lambda f: V((WX(f), float(WY(f)), .022)); ANG = 24
PG = np.array([(1590, 1.75, -.42, -80), (1662, 1.62, -.42, -80), (1684, .55, -.52, -62), (1698, .26, -.78, -16), (1731, .14, -1.42, -8), (1742, .10, -1.42, -50), (1752, .02, -1.40, -92), (GOAW, .04, -1.40, -92), (1774, .20, -1.42, 20), (1792, 1.25, -1.45, 88), (1812, 2.4, -1.45, 88)], float)
GX, GY, GR = [PchipInterpolator(PG[:, 0], PG[:, i]) for i in (1, 2, 3)]
_d = np.concatenate([[0], np.cumsum([math.hypot(float(GX(q + 1) - GX(q)), float(GY(q + 1) - GY(q))) for q in range(1590, 1811)])]); GD = lambda f: float(np.interp(f, range(1590, 1812), _d))
E['i_wait'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.8, pupil=(.85, .4)); E['i_joy'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.07, tilt=-.8, pupil=(.5, .9)); E['i_wet'] = dict(E['happy'], eyes='closed', mouth='grin_open', brow=.06, tilt=-.8, weep=.35); E['i_buc'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, tilt=-.4, pupil=(.9, .6)); E['i_frz'] = dict(E['shocked'], eyes='wide', mouth='teeth', brow=.08, tilt=-.8, pupil=(.85, .95)); E['i_tir'] = dict(E['deadpan'], eyes='half', mouth='line', brow=.0, tilt=-.6, pupil=(.5, .3)); E['i_look'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.03, tilt=-.3, pupil=(.4, .9)); E['i_fish'] = dict(E['shocked'], eyes='wide', mouth='wavy', brow=.08, tilt=-1.0, pupil=(.4, .9)); E['i_us'] = dict(E['deadpan'], eyes='half', mouth='wavy', brow=.02, tilt=-.9, pupil=(0, 0)); E['i_end'] = dict(E['deadpan'], eyes='closed', mouth='line', brow=.02, tilt=-.8)
E['ib_s'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, tilt=-.6, pupil=(-.8, .4)); E['ib_h'] = dict(E['happy'], eyes='closed', mouth='smile', brow=.05); E['ig_c'] = dict(E['deadpan'], eyes='wide', mouth='smile', brow=.03, tilt=.1); E['ig_s'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.0, tilt=.12, pupil=(.2, .3))


# ------------------------------------------------------------------ new things: medal with two sides, bucket of fish
def goldfish():
    """Front (-y): a gold fish; back: plain with a ring. Ribbon as in shot 1."""
    gold = bpy.data.materials['cp_gold']; blu, cre = flat('rbb9', (.03, .12, .46), .7), flat('rbc9', (.92, .88, .80), .7); dk = flat('gfe', (.10, .04, .01), .4)
    for x0, x1, m in ((-.028, -.010, blu), (-.010, .010, cre), (.010, .028, blu)): mesh('rbn', [(x0, 0, .02), (x1, 0, .02), (x1 * .8, -.002, -.10), (x0 * .8, -.002, -.10)], [(0, 1, 2, 3)], m)
    c = V((0, 0, -.175)); r_ = .078; n = 64
    for sg in (-1, 1):
        prf = [(r_, 0), (r_, sg * .006), (r_ * .94, sg * .012), (r_ * .86, sg * .012), (r_ * .82, sg * .007)] + ([(r_ * .60, sg * .007), (r_ * .56, sg * .011), (r_ * .50, sg * .011), (r_ * .46, sg * .007)] if sg > 0 else []) + [(0, sg * .007)]; vs = []
        for a, y in prf[:-1]: vs += [c + V((a * cos(6.2832 * i / n), y, a * sin(6.2832 * i / n))) for i in range(n)]
        vs.append(c + V((0, sg * .007, 0))); k = len(prf) - 1; mesh('mdl', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [((k - 1) * n + i, (k - 1) * n + (i + 1) % n, k * n) for i in range(n)], gold)
    A, B_ = .046, .030; cx = -.012; q = 40; vs, fs = [], []
    for j, (s, h) in enumerate(((1, 0), (.97, .009), (.80, .016), (.5, .021), (.2, .023))): vs += [c + V((cx + A * s * cos(6.2832 * i / q), -.007 - h, B_ * s * sin(6.2832 * i / q) * (1 - .12 * cos(6.2832 * i / q)))) for i in range(q)]
    vs.append(c + V((cx, -.031, 0))); mesh('gfb', vs, [(j * q + i, j * q + (i + 1) % q, (j + 1) * q + (i + 1) % q, (j + 1) * q + i) for j in range(4) for i in range(q)] + [(4 * q + i, 4 * q + (i + 1) % q, 5 * q) for i in range(q)], gold, True)
    fd = flat('gfd', (.62, .30, .03), .45, metal=.5); mesh('gfg0', [c + V((r_ * .815 * cos(6.2832 * i / n), -.0078, r_ * .815 * sin(6.2832 * i / n))) for i in range(n)], [tuple(range(n))], fd)
    t = [(.022, 0), (.061, .036), (.047, 0), (.061, -.036)]; mesh('gft', [c + V((x, -.007, z)) for x, z in t] + [c + V((x * .97 + .001, -.018, z * .86)) for x, z in t], [(4, 5, 6), (4, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], gold)
    for zz in S1: mesh('gff', [c + V((-.020, -.010, zz * .024)), c + V((.006, -.010, zz * .040)), c + V((.012, -.010, zz * .020))] + [c + V((-.002, -.020, zz * .028))], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], gold)
    ball(tuple(c + V((-.036, -.0235, .008))), .0072, dk, (1, .6, 1), 14); sweep('gfg', [c + V((-.018 + .006 * cos(a), -.0285 + .004 * abs(sin(a)), .015 * sin(a))) for a in np.linspace(-1.3, 1.3, 12)],   .0022, dk, 6)
    sweep('mrg', [c + V((.016 * cos(a), 0, .088 + .016 * sin(a))) for a in np.linspace(0, 6.28, 16)], .0045, gold, 8); box((0, 0, .018), (.066, .012, .012), gold)
BZ = -.44                                                                                 # bucket floor below the handle top
def pail():
    st = flat('pls', (.46, .50, .54), .32, metal=.75); rm = flat('plr', (.70, .10, .08), .45); wd = flat('plw', (.62, .32, .12), .6)
    o = lathe('pal', [(0, 0), (.098, 0), (.104, .012), (.134, .235), (.142, .242), (.142, .256), (.128, .256), (.122, .235), (.094, .02), (0, .02)], st, 44); o.location = (0, 0, BZ)
    for z, r in ((.075, .117), (.175, .130)): sweep('plb', [(r * cos(a), r * sin(a), BZ + z) for a in np.linspace(0, 6.2832, 40)], .009, rm, 8)
    sweep('plh', [(.138 * cos(a), 0, BZ + .235 + .205 * sin(a)) for a in np.linspace(0, pi, 26)], .0065, st, 8); sweep('plg', [(x, 0, BZ + .44 - x * x * 1.2) for x in np.linspace(-.05, .05, 8)], .015, wd, 10)
    for s in S1: ball((s * .138, 0, BZ + .235), .015, rm, seg=12)
FS = ((-.050, .035, .07, .30), (.050, .035, .08, 2.6), (-.055, -.030, .06, -.5), (.005, .055, .05, 1.4), (.058, -.030, -.06, .6))      # x, y, lean, turn of the fish that stay in the bucket
def things():
    if 'gf' in G: return
    G['gf'] = grp('gfm', made(goldfish)); G['pl'] = grp('pal', made(pail)); G['fb'] = [grp('fb%d' % i, PQ.fish(Matrix.Identity(4), .27)) for i in range(5)]
    hb = bpy.data.materials['hbk']; c_ = bpy.data.curves.new('armC', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = .016; c_.bevel_resolution = 3; c_.splines.new('POLY').points.add(20); c_.materials.append(hb); G['armC'] = o_ = bpy.data.objects.new('armC', c_); bpy.context.collection.objects.link(o_); G['hbC'] = ball(HID[:], .042, hb, seg=16)
    g_ = bpy.data.materials['cp_gold'].node_tree.nodes['Principled BSDF']; g_.inputs['Base Color'].default_value = (1.0, .64, .13, 1); g_.inputs['Metallic'].default_value = .55; g_.inputs['Emission Color'].default_value = (1.0, .55, .06, 1); g_.inputs['Emission Strength'].default_value = .16
def bend(o, h, q0, m_): [setattr(q_, 'co', (*((1 - u) ** 2 * h + 2 * u * (1 - u) * m_ + u * u * q0), 1)) for q_, u in ((q_, i_ / 20) for i_, q_ in enumerate(o.data.splines[0].points))]


# ------------------------------------------------------------------ where things are
CM0 = V((.62, .32, .022))
BK0 = V((.10, .02, .012 - BZ))                                                            # the bucket waits on the ground beside the Commander
def soldierI(f, cam):
    k = KG; D = HT[k] / 2.69; P0 = SX(f); b = sin(f * .16); joy = E_(f, PINM + 2, PINM + 9) * (1 - E_(f, GIVE - 2, GIVE + 4)); hv = bump(f, GIVE + 5, 6); ld = E_(f, GIVE, GIVE + 6); hd = .05 + .012 * b + .09 * hv - .02 * joy; ct = E_(f, 1604, 1612) * (1 - E_(f, PINM, PINM + 6))
    Pr = base(k, hd, lean_side=1.0 * b - 3 * ct + 6 * hv + 2.0 * ld, head_dy=-.03 * ct - .02 * joy + .03 * hv - .01 * b); w = stepy(Pr, k, hd, lambda q: -float(WY(q)), f); Pr['hip_dy'] += .03 * abs(w); Pr['lean_side'] += 2.6 * w
    hd = Pr['hip_dy']; ln = D2R(Pr['lean_side']); oc = lambda tx, ty, fr: off_card(P0, D, cam, tx + (ty - 1.0) * sin(ln), ty - hd + .05, fr); n = V((cam.x - P0.x, cam.y - P0.y, 0)).normalized(); fa = math.atan2(n.x, -n.y); G['fa'] = fa; sh = {s: oc(s * .29, 1.75, .05) for s in S1}
    # right hand (our right): takes the bucket, then carries it
    rest = oc(.44, 1.06, .08); reach = oc(.72, 1.20, .12); carry = oc(.62, .92 + .012 * w, .12); r_ = E_(f, GIVE - 12, GIVE - 2); hR = rest.lerp(reach, r_).lerp(carry, ld) - V((0, 0, .05 * hv)); G['bk_s'] = hR; G['meet'] = reach
    # left hand (our left): waits, then takes the medal from his chest and holds it out to us
    pin = oc(.16, 1.60, .070); G['pin'] = pin; cl, _, _, _ = cam_at(PT, 1806); H0 = V((-.25, -2.66, 1.10)); K_ = 1.90; end = cl + (H0 - cl) * K_ + (cam - cl) * .9 * (f < 1806); G['endm'] = end; rl = oc(-.40 - .02 * w, 1.06 + .01 * b, .09); tk = E_(f, OFFM, OFFM + 9); show = oc(.10, 1.42, .30); mv = E_(f, OFFM + 11, OFFM + 20); ot = E_(f, OUTM, 1800)
    ms = pin.lerp(show, mv).lerp(end, ot); hL = rl.lerp(ms + V((0, -.012, .03)), tk); G['ms'] = ms; G['msc'] = .86 + .14 * mv + (K_ - 1) * ot
    for i, s in enumerate(S1):
        h, q0 = hL if s < 0 else hR, sh[s]; G['hb2'][i].location = h; G['arms'][i].hide_render = False; el = (h + q0) / 2 + V((s * (.13 if s > 0 else lerp(.15, .05, tk)), -.03, -.07 - .10 * tk * (s < 0))); bend(G['arms'][i], h, q0, el)
    Pr['arms'] = {s: [(s * -.08, .20, -.30), (s * -.16, .30, -.34)] for s in S1}
    e = 'i_wait' if f < 1618 else blink(f, 1618, 'i_wait', 'i_joy') if f < PINM + 3 else 'i_wet' if f < GIVE - 13 else 'i_buc' if f < GIVE + 1 else 'i_frz' if f < 1692 else blink(f, 1692, 'i_frz', 'i_tir') if f < OFFM else blink(f, OFFM, 'i_tir', 'i_look') if f < TURN + 7 else 'i_fish' if f < 1780 else blink(f, 1780, 'i_fish', 'i_us') if f < 1799 else 'i_end'; return k, P0, ANG, Pr, e, 0.
def bossI(f, cam):
    k = KB; D = HT[k] / 2.69; st = lambda q: -.20 * E_(q, 1608, 1632) + .66 * E_(q, 1672, 1694) + 1.3 * E_(q, 1736, 1760); b = sin(f * .16 + 1); P_ = CM0 + V((st(f), .55 * E_(f, 1674, 1696), 0)); lo = bump(f, TAKEH, 11); nr = E_(f, 1612, 1636) * (1 - E_(f, PINM + 2, TAKEH)) + .8 * E_(f, TAKEH + 3, GIVE - 3) * (1 - E_(f, GIVE + 1, GIVE + 10)); hd = .05 + .012 * b + .20 * lo; Pr = base(k, hd, lean_side=1.2 * b - 8 * nr - 5 * lo, head_dy=-.01 * b); w = stepy(Pr, k, hd, st, f); Pr['lean_side'] += 2 * w
    ln = D2R(Pr['lean_side']); q0 = off_card(P_, D, cam, -.42 + .72 * sin(ln), 1.347 - hd, .05); pin = G['pin']; hp = pin + V((.0, -.012, .03)); s0 = V((.02, .06, 1.12)); hd_ = BK0 + V((0, 0, .015)); aw = off_card(P_, D, cam, -.62, .95, .08)
    h = s0.lerp(hp, E_(f, 1610, PINM - 3)); h = h.lerp(hd_, E_(f, PINM + 2, TAKEH)); h = h.lerp(G['meet'] + V((0, 0, .015)), E_(f, TAKEH + 2, GIVE - 2)); h = h.lerp(aw, E_(f, GIVE + 1, GIVE + 9)); G['hC'] = h; G['hbC'].location = h; m_ = (h + q0) / 2 + V((.02, -.05, -.10)); bend(G['armC'], h, q0, m_)
    sa = E_(f, 1692, 1699); Pr['arms'] = {1: [(-.10, .20, -.30), (-.22, .30, -.34)], -1: B5.mix(sa, [(-.44, .24, .04), (-.30, .54, .08)], [(-.56, -.10, .04), (-.40, -.60, .14)])}; Pr['over'] = (-1,) if sa > .5 else ()
    return k, P_, 334, Pr, blink(f, 1652, 'ib_s', 'ib_s') if f < GIVE + 4 else 'ib_h' if f < 1690 else 'ib_s', 0.
IG = (('pg_g2', -2.75, 1.42, 14), ('pg_g4', -.64, 1.50, 8), ('pg_g1', .02, 1.42, 352), ('pg_g3', 2.75, 1.50, 346))
def guardI(i, f, cam):
    k, x, y, ang = IG[i]; b = sin(f * .15 + i * 1.7); so_ = SX(min(f, 1686)); x = x if i != 1 else lerp(cam.x + (so_.x - .03 - cam.x) * (y - cam.y) / (so_.y - cam.y), x, E_(f, 1688, 1714)); s0 = 1686 + 2 * i; u = E_(f, s0, s0 + 7) * (1 - E_(f, 1748, 1760)); ov = bump(f, s0 + 8, 4); hd = .04 + .012 * b - .02 * u; Pr = base(k, hd, lean_side=b - 2 * u, head_dy=-.01 * b - .02 * u); o = -1 if ang > 180 else 1; Pr['arms'] = {o: B5.mix(u, [(o * .38, .30, .03), (o * .32, .64, .04)], [(o * (.52 + .03 * ov), -.14, .04), (o * .37, -.58 - .04 * ov, .14)]), -o: [(-o * .38, .30, .03), (-o * .32, .64, .04)]}
    if u > .5: Pr['over'] = (o,)
    if i == 1: tk = lerp(.3, 1, E_(f, 1690, 1704)); Pr['arms'] = {s: [(q[0] * tk,) + tuple(q[1:]) for q in v] for s, v in Pr['arms'].items()}
    return k, V((x, y, .012)), ang, Pr, 'ig_c' if f < s0 else 'ig_s' if f < 1756 else 'g_cal', 0.
NF = [10, -4, -10]
def heroI(f):
    p = G['h']; x, y, rz = float(GX(f)), float(GY(f)), float(GR(f)); v = (GD(f + 1) - GD(f - 1)) / 2; mv = min(1, v / .010); ph = 2 * pi * GD(f) / .30; b = sin(f * .2); rl = 8 * sin(ph) * mv; sw = 24 * sin(ph) * mv; rc = E_(f, GRABF - 9, GRABF - 1) * (1 - E_(f, GRABF + 3, GRABF + 10)); pl = bump(f, GRABF + 4, 5); fl = bump(f, GOAW - 1, 6)
    A = dict(PA.FL(16 + 8 * sin(ph) * mv + 3 * b + 20 * pl + 30 * fl), Chest=(-5 * (1 - rc) + NF[0] * rc, 0, 0)); nod = 2 * b - 6 * pl; [A.__setitem__(k, (nod * .25 + NF[1] * rc, 0, 6 * sin(ph) * mv * w)) for k, w in (('N1', .2), ('N2', .25), ('N3', .25))]; A['Head'] = (nod * .25 + NF[2] * rc, -.5 * rl, 0); A.update(LUp=(-max(0, sw), 0, 0), RUp=(-max(0, -sw), 0, 0)); PK.lpose(p, A); hop = .022 * abs(cos(ph)) * mv; sq = 1 + .006 * b
    put = lambda X, Y: (PK.lput(p, X, Y, .02 + hop, rz, 0, rl, sq), bpy.context.view_layer.update()); put(x, y); fp = G['fp']; tl = fp + V((0, 0, TI))
    if rc > 0:
        q = PK.lbone(p, 'Head', V(G['bk0'])).translation; sq *= 1 + rc * min(.10, max(-.16, (tl.z - q.z) / q.z)); put(x, y); q = PK.lbone(p, 'Head', V(G['bk0'])).translation; d = tl - q; x += d.x * rc; y += d.y * rc; G['dz'] = d.z; put(x, y)
    if '--pos' in sys.argv: print('POS', f, 'hero %.2f %.2f' % (x, y), 'tail', [round(q, 2) for q in tl], 'dz %.3f' % G.get('dz', 0), flush=True)
    PK.lwink(p, any(a <= f < a + 4 for a in (1700, 1739, 1772))); bpy.context.view_layer.update(); q = PK.lbone(p, 'Head', V(G['bk0'])).translation; fi = G['fi']; fi.rotation_mode = 'XYZ'; fi.scale = (.82,) * 3
    u = E_(f, GRABF, GRABF + 3); a_ = pi / 2 + .25 * sin((f - GRABF) * .5) * u; fi.rotation_euler = (0, a_, G['fa'] + D2R(rz + 92) * u); fi.location = fp.lerp(q + V((TI * cos(a_), -.01, -TI * sin(a_) - .01)), u)
TI = .165 * .82


def apply_i(sc, f):
    cam = set_cam(PT, f); things(); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0)
    for l in ('dr', 'rg', 'mk', 'fe', 'stk'): [setattr(o, 'location', HID) for o in G[l]]
    G['web'].hide_render = True; G['spd'].location = HID; G['med'].location = HID; G['dm'].location = HID; G['tb'].location = HID; G['pk'].location = HID; PK.lshow(G['pg'], False)
    for i, p in enumerate(G['fr']): PK.lput(p, (-5.2, 2.95, 4.2)[i], YE + .06, .80, (30, -30, -40)[i] + 10 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(PA.FL(8), N3=(4 * sin(f * .07 + i), 0, 14 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
    L = [guardI(i, f, cam) for i in range(4)]; so = soldierI(f, cam); bo = bossI(f, cam); L += [bo, so]; m = G['gf']; m.rotation_mode = 'XYZ'; m.scale = (G['msc'],) * 3; fa = G['fa']
    if f < PINM: m.location = G['hC'] - V((0, -.012, .03)); sw = .22 * sin(f * .45) * (1 - E_(f, 1628, PINM))
    else: m.location = G['ms']; sw = .16 * sin((f - PINM) * .5) * math.exp(-(f - PINM) / 14) + .05 * sin(f * .3) * E_(f, OFFM, OFFM + 10)
    m.rotation_euler = (0, sw, fa + pi * (1 - E_(f, TURN, TURN + 11)))
    bk = G['pl']; bk.location = BK0 if f < TAKEH + 2 else (G['hC'] - V((0, 0, .015)) if f < GIVE else G['bk_s']); bk.rotation_mode = 'XYZ'; t = max(0, f - GIVE); bk.rotation_euler = (0, .16 * sin(t * .5) * math.exp(-t / 14) + .05 * sin(f * .28) * (f > GIVE), .35); bpy.context.view_layer.update(); M_ = bk.matrix_world
    for o, (x, y, ln, tz) in zip(G['fb'], FS): o.matrix_world = M_ @ Matrix.Translation((x, y, BZ + .262)) @ Matrix.Rotation(tz, 4, 'Z') @ Matrix.Rotation(pi / 2 + ln, 4, 'Y')
    G['fp'] = M_ @ V((-.005, -.060, BZ + .27)); heroI(f); bpy.context.view_layer.update(); people(L, cam)


if __name__ == '__main__': run('I', 'pf_set', build_f, apply_i, PT, F0, F1)

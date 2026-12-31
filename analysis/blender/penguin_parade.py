#!/usr/bin/env python3
"""Penguin general video, shots 19-21 (32.86-40.02 s, frames 986-1212). Sunny parade day on the square of penguin_anim.py.
take F: the penguin general walks along the line, the Commander behind him > our soldier looks round and hides a fish in his pocket > sly smile
take Q: what he dreams (same square, frames 1122-1200): one sniff, the penguin jumps on the Commander's head, tuba falls, men run in circles. penguin_join.py shows it in a growing pink cloud.
python penguin_parade.py [--take Q] --frames 990,1050 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/F0990.png"""
import penguin_anim as PA
from penguin_anim import *
DREAM = TAKE == 'Q'; F0, F1 = (1122, 1201) if DREAM else (986, 1213)
SP_ = V((-1.02, -1.25, .012)); CATCH, HOPA, HOPB = 1137, 1142, 1154
for i_, c_ in enumerate((((250, 196, 62), (236, 120, 60), (150, 76, 36)), ((236, 110, 130), (250, 220, 120), (236, 180, 80)), ((110, 190, 230), (250, 240, 220), (60, 42, 34)))):
    k_ = 'pk_%d' % i_; RS.S[k_] = dict(RS.S['pg_kid'], main=c_[0], sec=c_[1], accent=c_[1], hair_col=c_[2], hair=('cowlick', 'tufts', 'cowlick')[i_]); HT[k_] = (1.22, 1.12, 1.28)[i_]; B5.SPEC[k_] = k_; T.DM[k_] = HT[k_] / 2.69; T.H[k_] = HT[k_]


# ------------------------------------------------------------------ set
def tuba():
    gd = bpy.data.materials['cp_gold']; p = [(0, 0, .82), (0, 0, .78), (0, 0, .70), (0, 0, .55), (0, 0, .30), (0, 0, .16)] + [(.13 - .13 * cos(a), 0, .14 - .13 * sin(a)) for a in np.linspace(.3, pi - .1, 9)] + [(.26, 0, .25), (.26, 0, .42)] + [(.19 + .07 * cos(a), -.02, .46 + .07 * sin(a)) for a in np.linspace(.2, pi - .2, 7)] + [(.12, -.05, .30), (.12, -.09, .24)]
    s_ = np.linspace(0, 1, len(p)); q_ = np.linspace(0, 1, 90); P3 = np.column_stack([PchipInterpolator(s_, [a[i] for a in p])(q_) for i in range(3)]); sweep('tub', [tuple(a) for a in P3], lambda t: .030 + .045 * max(0, 1 - t * 1.5) + .125 * max(0, 1 - t / .13) ** 2.2, gd, 32, cap=False); sweep('tbr', [(.196 * cos(a), .196 * sin(a), .82) for a in np.linspace(0, 6.2832, 41)], .010, gd, 8)
    ball((0, 0, .60), .062, flat('tbi', (.10, .04, .01), .8), seg=16); sweep('tbm', [(.12, -.09, .24), (.10, -.16, .36), (.06, -.19, .50)], .010, gd, 8); ball((.06, -.19, .51), .020, gd, seg=12)
    for i in range(3): sweep('tbv', [(.09 + .045 * i, -.065, .20), (.09 + .045 * i, -.065, .37)], .018, gd, 12); ball((.09 + .045 * i, -.065, .39), .016, flat('tbw', (.95, .92, .84), .3), (1, 1, .5), 10)
def drum():
    bl, cr, gd = flat('drb', (.02, .16, .42), .4), flat('drc', (.94, .90, .80), .6), bpy.data.materials['cp_gold']; lathe('dru', [(.0, 0), (.20, 0), (.20, .26), (0, .26)], bl, 40); lathe('drt', [(0, .262), (.195, .262)], cr, 40); [sweep('drr', [(.204 * cos(a), .204 * sin(a), z) for a in np.linspace(0, 6.2832, 41)], .016, gd, 8) for z in (.01, .25)]
    for i in range(8): a, b = 6.2832 * i / 8, 6.2832 * (i + .5) / 8; sweep('drz', [(.206 * cos(a), .206 * sin(a), .03), (.206 * cos(b), .206 * sin(b), .23), (.206 * cos(a + .785), .206 * sin(a + .785), .03)], .005, cr, 5)
def build_f():
    sc = PA.build(); bpy.context.view_layer.update(); PK.lshow(G['pg'], False); rr = random.Random(8); gd = bpy.data.materials['cp_gold']; b = gd.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1.0, .64, .13, 1); b.inputs['Metallic'].default_value = .55; b.inputs['Emission Color'].default_value = (1.0, .55, .06, 1); b.inputs['Emission Strength'].default_value = .16
    # ---- rope with gold posts, children behind it
    rp = flat('rop', (.05, .22, .50), .7); ps = [(1.30, y) for y in (2.0, 1.15, .30, -.55, -1.40, -2.25)]
    for x, y in ps: lathe('pst', [(0, 0), (.10, 0), (.10, .02), (.03, .05), (.022, .10), (.022, .66), (.034, .68), (.034, .70), (0, .72)], gd, 24); o = bpy.context.collection.objects[-1]; o.location = (x, y, .01); ball((x, y, .75), .042, gd, seg=16)
    for (x0, y0), (x1, y1) in zip(ps, ps[1:]): sweep('rpe', [(lerp(x0, x1, t), lerp(y0, y1, t), .67 - .13 * sin(pi * t) + .01) for t in np.linspace(0, 1, 16)], .018, rp, 10)
    # ---- strings with small flags between tall poles
    fm = [flat('bn%d' % i, c, .75) for i, c in enumerate(((.95, .56, .06), (.93, .90, .82), (.04, .36, .42), (.92, .34, .42)))]; wd = bpy.data.materials['tub']; pl = [(-2.35, 2.1), (2.35, 2.1), (-2.5, -.9), (2.5, -.9)]
    for x, y in pl: sweep('ple', [(x, y, 0), (x, y, 3.35)], .035, wd, 12); ball((x, y, 3.40), .07, gd, seg=16)
    for a, b_ in ((0, 1), (0, 3), (2, 1)):
        A3, B3 = V((*pl[a], 3.25)), V((*pl[b_], 3.25)); n = 40; ln = [A3.lerp(B3, t) + V((0, 0, -.42 * sin(pi * t))) for t in np.linspace(0, 1, n)]; sweep('stg', ln, .007, fm[1], 5); d = (B3 - A3).normalized()
        for i in range(1, n - 1, 2): p = ln[i]; mesh('bnt', [tuple(p - d * .085), tuple(p + d * .085), tuple(p + V((rr.uniform(-.02, .02), rr.uniform(-.03, .03), -.21)))], [(0, 1, 2)], fm[(i // 2) % 4])
    # ---- hero, fish, pocket, arms, tuba, drum, feathers
    g = PK.General(cape=True, hat=True, medals=7); h_ = g.hd['Head']; G['bk0'] = (0, h_.y - 20, h_.z - 4.5); G['h'] = g.live(PH); G['fi'] = grp('fiF', PQ.fish(Matrix.Identity(4), .33)); G['tb'] = grp('tba', made(tuba)); G['stk'] = [grp('stk', made(lambda: [sweep('stk', [(-.02, 0, 0), (.15, 0, 0)], .010, flat('stkw', (.85, .62, .36), .5), 8), ball((.15, 0, 0), .017, bpy.data.materials['stkw'], seg=10), ball((0, 0, 0), .030, flat('stkh', (.006, .004, .008), .9), seg=12)])) for _ in S1]; G['dm'] = grp('drm', made(drum))
    tl, D = flat('pkt', (.010, .125, .150), .75), HT[KS] / 2.69; w, h = .125 * D, .27 * D; n = 16
    def pocket():
        v, f = [], []
        for j in range(n + 1):
            for i in range(n + 1): u, t = -1 + 2 * i / n, j / n; sx = w * (1 - .10 * (1 - t) ** 2); r_ = max(0, (.22 - t) / .22); v.append((u * sx * (1 - .25 * r_ ** 2 * abs(u)), -.040 * (1 - abs(u) ** 2.6) * (1 - .55 * (1 - t) ** 2) - .004, h * (t - 1)))
        f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; mesh('pkt', v, f, tl, True); top, side = v[-(n + 1):], [v[j * (n + 1)] for j in range(n, -1, -1)] + v[:n + 1] + [v[j * (n + 1) + n] for j in range(n + 1)]
        sweep('pkr', [(p[0], p[1] - .002, p[2]) for p in top], .0085, bpy.data.materials['cp_gold'], 8); sweep('pks', [(p[0], p[1] - .001, p[2]) for p in side], .0065, flat('pko', (.012, .010, .016), .8), 6); ball((0, -.050, -.06), .016, bpy.data.materials['cp_gold'], (1, .5, 1), 14)
    G['pk'] = grp('pkE', made(pocket)); hb = flat('hbk', (.006, .004, .008), 1.0); [setattr(i_, 'default_value', 0.) for i_ in hb.node_tree.nodes['Principled BSDF'].inputs if i_.name in ('Specular IOR Level', 'Specular')]; G['hb2'] = [ball(HID[:], .042, hb, seg=16) for _ in S1]; G['arms'] = []
    for _ in S1: c_ = bpy.data.curves.new('arm3', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = .016; c_.bevel_resolution = 3; c_.splines.new('POLY').points.add(20); c_.materials.append(hb); o_ = bpy.data.objects.new('arm3', c_); bpy.context.collection.objects.link(o_); G['arms'].append(o_)
    fe = flat('fea', (.95, .94, .92), .7); fk = flat('fek', (.05, .05, .07), .7); G['fe'] = [mesh('fea', [(0, 0, -.06), (.018, .004, -.02), (.020, .008, .03), (0, .012, .07), (-.020, .008, .03), (-.018, .004, -.02)], [(0, 1, 2, 3, 4, 5)], fk if i % 3 == 0 else fe) for i in range(46)]; return sc


# ------------------------------------------------------------------ camera
if DREAM: ROWS = [(1122, .05, .78, 1.70, -1.1, -.62, .80, -1.0), (1138, .0, .94, 2.15, -1.0, -.36, .92, -.6), (1154, .04, 1.30, 2.55, -.8, .05, 1.14, .2), (1170, .02, 1.40, 2.72, -.7, .50, 1.20, .8), (1186, .0, 1.40, 2.80, -.7, .86, 1.22, 1.0), (1204, .0, 1.40, 2.80, -.7, 1.1, 1.22, 1.0)]
else: ROWS = [(986, .00, .78, 1.62, 1.15, .30, .62, .8), (1006, -.20, .86, 1.86, .60, .30, .66, .5), (1026, -.32, .96, 2.18, .0, .24, .76, .2), (1044, -.64, 1.04, 2.34, -.55, .10, .90, .0), (1060, -.76, 1.09, 2.00, -.95, -.10, 1.02, -.2), (1078, -.86, 1.15, 1.58, -1.25, -.40, 1.08, -.3), (1096, -.92, 1.27, 1.32, -1.25, -.66, 1.14, -.2), (1112, -.95, 1.42, 1.17, -1.25, -.84, 1.28, .0), (1130, -.95, 1.52, 1.07, -1.25, -.95, 1.42, .2), (1160, -.95, 1.53, 1.05, -1.25, -1.00, 1.44, .2), (1188, -.95, 1.49, 1.13, -1.25, -.96, 1.42, .1), (1222, -.90, 1.40, 1.44, -1.25, -.80, 1.32, .0)]
PT = path(cam_keys(ROWS, F0, F1))


# ------------------------------------------------------------------ people
E['bk'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.03, pupil=(.8, .4)); E['bk2'] = dict(E['deadpan'], eyes='half', mouth='smile', brow=.03, pupil=(.8, .4))
E['p_st'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.04, tilt=-.4); E['p_gu'] = dict(E['shocked'], mouth='wavy', brow=.08, tilt=-1.0, sweat=True, pupil=(.5, .9)); E['p_ok'] = dict(E['happy'], eyes='closed', mouth='o', brow=.06, tilt=-.6)
E['h_st'] = dict(E['deadpan'], eyes='wide', mouth='line', brow=.02, pupil=(.4, .3)); E['h_l'] = dict(E['deadpan'], eyes='wide', mouth='smirk', brow=.05, tilt=.3, pupil=(-.95, .0)); E['h_r'] = dict(E['h_l'], pupil=(.95, .0)); E['h_dn'] = dict(E['h_l'], brow=.02, pupil=(.2, .95)); E['h_wq'] = dict(E['smug'], eyes='half', mouth='smirk', brow=-.01, tilt=.6, pupil=(.2, .9)); E['h_sl'] = dict(E['smug'], eyes='half', mouth='grin', brow=-.01, tilt=.9, pupil=(.6, .0)); E['h_up'] = dict(E['smug'], eyes='wide', mouth='smile', brow=.05, pupil=(.5, -.9)); E['h_la'] = dict(E['happy'], eyes='closed', mouth='laugh', brow=.04); E['h_la2'] = dict(E['happy'], eyes='closed', mouth='grin_open', brow=.03)
E['x_scr'] = dict(E['shocked'], mouth='shout', brow=.10, tilt=-1.2); E['x_sq'] = dict(E['shocked'], eyes='pain', mouth='shout', brow=.05, tilt=-.6); E['x_run'] = dict(E['shocked'], mouth='laugh', brow=.09, tilt=-1.0); E['x_o'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-.8, pupil=(.3, .8)); E['k_y'] = dict(E['happy'], mouth='laugh', brow=.06); E['k_w'] = dict(E['happy'], eyes='wide', mouth='grin_open', brow=.06, pupil=(-.7, .2))
YP = PchipInterpolator([960, 986, 1010, 1034, 1052, 1070, 1300], [1.98, 1.28, .62, -.04, -.44, -.62, -.62])
def stepy(Pr, k, hd, yf, f, amp=1., step=.34):
    v = abs(float(yf(f + 1)) - float(yf(f - 1))) / 2; mv = min(1, v / .012)
    if mv < .02: return 0.
    lk = RS.S[k].get('legs_k', 1); ph = 2 * pi * float(yf(f)) / step; L = Pr['legs']; Pr['legs'] = {s: B5.mix(mv, L[s], [(s * .13, .44, .16 * max(0, cos(ph + (s > 0) * pi))), (s * .15, 1 - hd / lk - .16 * amp * max(0, cos(ph + (s > 0) * pi)), .06)]) for s in S1}; return mv * sin(ph)
LN = (('pg_g7', -1.16, 1.72, 40), ('pg_g1', -1.32, .94, 38), ('pg_g3', -1.28, .36, 36), ('pg_g2', -1.12, -.22, 34))
def guardF(i, f, cam):
    k, x, y, ang = LN[i]; c_ = cam; x = lerp(x, c_.x + (SP_.x - .03 - c_.x) * (y - c_.y) / (SP_.y - c_.y), E_(f, 1076, 1092)); tp = next((q for q in range(960, 1080) if YP(q) < y - .02), 1080); b = sin(f * .16 + 1.7 * i); nr = E_(f, tp - 12, tp - 5) * (1 - E_(f, tp + 14, tp + 22)); ou = E_(f, tp + 16, tp + 21) * (1 - E_(f, tp + 32, tp + 40)); q_ = sin(f * 1.9 + i) * nr; hd = .05 + .012 * b + .015 * abs(q_) + .04 * ou; Pr = base(k, hd, lean_side=-6 * nr + 4 * ou + .8 * b + .8 * q_, head_dy=-.03 * nr + .03 * ou - .01 * b)
    Pr['legs'] = {s: [(s * .10 + .035 * q_, .47 - .5 * hd, .07), Pr['legs'][s][1]] for s in S1}; Pr['arms'] = {s: B5.mix(ou, [(s * .36, .30, .03), (s * .26, .64, .04)], [(s * .40, .22, .06), (s * .12, .34, .20)]) if s > 0 else [(s * .36, .30, .03), (s * .26, .64, .04)] for s in S1}; tk = 1 - .75 * E_(f, 1076, 1090); Pr['arms'] = {s: [(q[0] * tk,) + tuple(q[1:]) for q in v] for s, v in Pr['arms'].items()}; e = 'p_st' if nr < .35 and ou < .3 else 'p_gu' if ou < .5 else 'p_ok'; return k, V((x, y, .012)), ang, Pr, e, 0.
def band(i, f, cam):
    """0 = drummer, 1 = tuba man; both at the back by the pool"""
    k, x, y, ang = (('pg_g6', -.62, 2.05, 20), ('pg_g5', 1.52, 2.30, 340))[i]; xf = lambda q: x + 2.35 * float(np.clip((q - 1046) / 56, 0, 1)) ** 1.35; b = sin(f * .2 + i); hd = .05 + .014 * abs(b); Pr = base(k, hd, lean_side=1.4 * b)
    if i == 0 and f > 1044: w = stepy(Pr, k, hd, xf, f); Pr['hip_dy'] = Pr.get('hip_dy', 0) + .03 * abs(w); Pr['lean_side'] += 2 * w; x = xf(f)
    P_ = V((x, y, .012)); D = HT[k] / 2.69
    if i == 0: G['dm'].location = off_card(P_, D, cam, 0, .84, .24) + V((0, 0, 0)); 
    if i == 0:
        A = {}
        for j, s in enumerate(S1): u = max(0, sin((f - 988) * pi / 15 + (s > 0) * pi)) ** .6; ty = 1.42 + .16 * u; A[s] = rch(k, Pr, ang, s, s * .24, ty, .16, .06); a_, b_ = off_card(P_, D, cam, s * .24, ty, .30), off_card(P_, D, cam, s * .05, 1.265 + .13 * u, .30); q = G['stk'][j]; q.location = a_; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = (b_ - a_).to_track_quat('X', 'Z')
        Pr['arms'] = A; Pr['over'] = (1, -1)
    else: G['tb'].location = off_card(P_, D, cam, -.10, 1.02, .20); G['tb'].rotation_euler = (0, .05 * b, 0); G['tb'].scale = (.95,) * 3; Pr['arms'] = {s: [(s * .42, .24, .06), (s * .18, .36, .24)] for s in S1}
    return k, P_, ang, Pr, ('g_cal' if i == 0 else 'g_bit'), 0.
def kid(i, f, cam):
    k, x, y, ph = (('pk_0', 1.72, 1.05, 0), ('pk_1', 1.78, .30, 2), ('pk_2', 1.70, -.42, 4))[i]; b = abs(sin(f * .23 + ph)); hd = .06 - .10 * b * (i != 1); w = sin(f * .62 + ph); Pr = base(k, hd, lean_side=3 * w, head_dy=-.02 * b); Pr['arms'] = {1: [(.44, -.10, .06), (.42 + .10 * w, -.56, .10)], -1: [(-.44, -.06, .06), (-.40 + .10 * w, -.50, .10)] if i == 1 else [(-.36, .30, .05), (-.26, .56, .10)]}; e = ('k_y', 'k_w')[((f + 13 * i) // 26) % 2]; return k, V((x, y, .012)), 322, Pr, e, 0.
def bossF(f, cam):
    k = KB; yf = lambda q: float(YP(q)) + .92; b = sin(f * .16); hd = .06 + .012 * b; Pr = base(k, hd, lean_side=1.0 * b, head_dy=-.01 * b); w = stepy(Pr, k, hd, yf, f); Pr['hip_dy'] += .03 * abs(w); Pr['lean_side'] += 2.6 * w; Pr['arms'] = {1: [(.42, .26, .04), (.30 + .06 * w, .56, .10)], -1: [(-.44, .26, .04), (-.30 + .06 * w, .56, .10)]}; e = blink(f, 1016, 'bk', 'bk2') if f < 1046 else 'bk'; return k, V((.60 + .75 * E_(f, 1046, 1080), yf(f), .022)), 334, Pr, e, 0.
FZ = PchipInterpolator([1070, 1076, 1082, 1088, 1092, 1097, 1100, 1105, 1110], np.array([(-.40, 1.12, -.07), (-.62, 1.24, .02), (-.30, 1.46, .20), (.06, 1.65, .13), (.125, 1.665, .055), (.125, 1.50, .045), (.125, 1.52, .045), (.125, 1.42, .045), (.125, 1.42, .045)]))
def soldierF(f, cam):
    k = KS; D = HT[k] / 2.69; b = sin(f * .16); lk_ = E_(f, 1056, 1061); lr = E_(f, 1065, 1070); bk = E_(f, 1072, 1080); psh = bump(f, 1096, 5) + bump(f, 1104, 4); sl = E_(f, 1108, 1116); la = E_(f, 1184, 1190); lj = abs(sin(f * .62)) * la; ps = E_(f, 1026, 1036) * (1 - E_(f, 1050, 1056)); hd = .05 + .012 * b + .03 * psh + .03 * bk - .02 * sl + .03 * lj
    Pr = base(k, hd, lean_side=-3 * lk_ * (1 - lr) + 4 * lr * (1 - bk) + 2 * bk * (1 - sl) + 3 * sl + 1.0 * b + 1.5 * psh, head_dy=.03 * psh - .01 * b + .025 * lj); ang = int(30 - 24 * lk_ * (1 - lr) + 4 * lr * (1 - bk) - 12 * bk * (1 - sl) - 6 * sl) // 2 * 2
    ln = D2R(Pr['lean_side']); sh = {s: off_card(SP_, D, cam, s * .29 + .75 * sin(ln), 1.80 - hd, .05) for s in S1}; F_ = FZ(min(max(f, 1070), 1110)); oc = lambda tx, ty, fr: off_card(SP_, D, cam, tx + (ty - 1.0) * sin(ln), ty - hd + .05, fr); fi = G['fi']; pt = oc(.125, 1.40, .080); n = V((cam.x - SP_.x, cam.y - SP_.y, 0)).normalized(); yw = math.atan2(n.x, -n.y) * -1
    pk = G['pk']; pk.location = pt; pk.rotation_euler = (0, 0, math.atan2(n.x, -n.y) * 1); fi.location = oc(*F_) if f >= 1062 else HID; tw = lerp(1.9, pi / 2, E_(f, 1072, 1090)) + .05 * sin(f * .9) * (1 - E_(f, 1100, 1106)); fi.rotation_mode = 'XYZ'; fi.rotation_euler = (0, tw, math.atan2(n.x, -n.y)); G['ftl'] = 1
    hf = oc(F_[0] + .02, F_[1] + .16 * E_(f, 1078, 1090), F_[2] + .05); pat = oc(-.02, 1.22 + .02 * b, .11); rel = E_(f, 1107, 1115); rest = oc(-.34, 1.02 + .01 * b, .10); h0 = oc(-.36, 1.14, -.06); hL = h0 if f < 1070 else hf.lerp(rest, rel) + n * .06 * sin(pi * rel); hR = oc(.44, 1.06 + .01 * b, .06).lerp(oc(.36, 1.30, .11), E_(f, 1086, 1094) * (1 - E_(f, 1108, 1116)))
    if la > 0: hL = hL.lerp(oc(-.06, 1.86, .16), 0)
    for i, s in enumerate(S1):
        h, q0 = V(hL if s < 0 else hR), sh[s]; G['hb2'][i].location = h; el = (h + q0) / 2 + V((s * (.14 if s > 0 or f > 1082 else .20), -.02 - .05 * (f > 1076), -.07)); [setattr(q_, 'co', (*((1 - u) ** 2 * h + 2 * u * (1 - u) * el + u * u * q0), 1)) for q_, u in ((q_, i_ / 20) for i_, q_ in enumerate(G['arms'][i].data.splines[0].points))]
    Pr['arms'] = {s: [(s * -.08, .20, -.30), (s * -.16, .30, -.34)] for s in S1}
    e = blink(f, 1030, 'h_st', 'h_st') if f < 1055 else blink(f, 1055, 'h_st', 'h_l') if f < 1064 else blink(f, 1064, 'h_l', 'h_r') if f < 1074 else blink(f, 1074, 'h_r', 'h_dn') if f < 1088 else 'h_wq' if f < 1107 else blink(f, 1107, 'h_wq', 'h_sl') if f < 1120 else blink(f, 1120, 'h_sl', 'h_up') if f < 1160 else 'h_up' if f < 1183 else ('h_la', 'h_la2')[(f // 4) % 2] if f < 1207 else 'h_sl'; return k, SP_, ang, Pr, e, 0.
# ---- the dream
CX, CY = .10, -.62
def bossQ(f, cam):
    k = KB; hit = bump(f, HOPB + 2, 6); go = E_(f, HOPB, HOPB + 6); t = f - HOPB; w = sin(t * .50) * go; hd = .05 + .10 * hit + .03 * abs(w); x = CX + .16 * w; st = bump(f, 1136, 8); Pr = base(k, hd, lean_side=9 * w - 6 * E_(f, 1140, 1148) * (1 - go), head_dy=.05 * hit); lk = RS.S[k]['legs_k']; ph = t * .75; Pr['legs'] = {s: B5.mix(go, Pr['legs'][s], [(s * .16, .42, .10), (s * .17 + .05 * sin(ph), 1 - hd / lk - .26 * max(0, sin(ph + (s > 0) * pi)), .05)]) for s in S1}
    a0 = {s: [(s * .44, .26, .04), (s * .30, .56, .10)] for s in S1}; a1 = {s: [(s * .58, -.02, .06), (s * (.62 + .06 * sin(f * 1.1 + s)), -.40 - .12 * sin(f * 1.1 + 2 * s), .10)] for s in S1}; Pr['arms'] = {s: B5.mix(go, a0[s], a1[s]) for s in S1}; G['bqx'] = (x, 9 * w - 0, hd); e = 'bk' if f < 1134 else 'x_o' if f < HOPB else ('x_scr', 'x_sq')[(f // 7) % 2]; return k, V((x, CY, .022)), 340, Pr, e, 0.
RUNQ = (('pg_g2', .10), ('pg_g4', .95), ('pg_g1', 2.25), ('pg_g0', 3.05))
def runner(i, f, cam):
    k, a0 = RUNQ[i]; go = E_(f, HOPB - 4 + 2 * i, HOPB + 6 + 2 * i); w_ = .088; a = a0 + w_ * max(0, f - (HOPB - 4 + 2 * i)) * 1.0; x, y = CX + 1.24 * cos(a), .62 + .70 * sin(a); vx = -sin(a); ang = (300 if vx < 0 else 60) if abs(vx) > .25 else (330 if vx < 0 else 30); ang = ang if go > .1 else (330 if x > 0 else 30); ph = f * .78 + i; hd = .05 + .05 * go * abs(sin(ph)); lk = RS.S[k].get('legs_k', 1); Pr = base(k, hd, lean_side=8 * go); sg = 1
    Pr['legs'] = {s: B5.mix(go, Pr['legs'][s], [(s * .06 + .20 * sin(ph + (s > 0) * pi), .42, .08), (s * .07 + .34 * sin(ph + (s > 0) * pi), 1 - hd / lk - .20 * max(0, cos(ph + (s > 0) * pi)), 0)]) for s in S1}; Pr['arms'] = {s: B5.mix(go, [(s * .36, .30, .03), (s * .26, .64, .04)], [(s * .50, -.12, .05), (s * (.46 + .08 * sin(f * .9 + s)), -.60, .10)]) for s in S1}; hu = go * (.16 + .16 * abs(sin(f * .33 + 2 * i))); Pr['hat_up'] = round(hu, 2); Pr['hat_tilt'] = round(14 * sin(f * .33 + i) * go, 1); return k, V((x, y, .012)), ang, Pr, 'p_gu' if go < .2 else ('x_run', 'x_sq')[(f // 9 + i) % 2], 0.
def tubaQ(f, cam):
    """he jumps back, the tuba slips out of his arms, falls on its bell and rolls"""
    k = 'pg_g5'; x, y = -.84, -.70; P_ = V((x, y, .012)); D = HT[k] / 2.69; j = E_(f, HOPB - 2, HOPB + 5); t = f - (HOPB + 1); hd = .05 + .03 * abs(sin(f * .8)) * j; Pr = base(k, hd, lean_side=-7 * j); Pr['arms'] = {s: B5.mix(j, [(s * .42, .30, .06), (s * .20, .62, .24)], [(s * .52, -.06, .05), (s * .50, -.52 + .06 * sin(f * 1.0), .10)]) for s in S1}; tb = G['tb']; p0 = off_card(P_, D, cam, .04, .50, .24); tb.scale = (.80,) * 3; tb.rotation_mode = 'XYZ'
    if t <= 0: tb.location = p0; tb.rotation_euler = (0, .05 * sin(f * .2), 0)
    else:
        T1 = 11; z = p0.z - .0016 * t * t if t < T1 else .17 + .14 * max(0, 1 - ((t - T1 - 7) / 7) ** 2) * (t < T1 + 14); r_ = min(1, t / (T1 + 12)); tb.location = (p0.x + .10 * r_, p0.y - .34 * r_, max(.17, z)); tb.rotation_euler = (0, 1.62 * min(1, t / T1) + .10 * sin(t * .5) * math.exp(-t / 14), .6 * r_)
    return k, P_, 30, Pr, 'g_bit' if f < 1138 else 'x_o' if f < HOPB else ('x_scr', 'x_sq')[(f // 8 + 1) % 2], 0.


# ------------------------------------------------------------------ the penguin
def heroF(f):
    p = G['h']; y = float(YP(f)); v = abs(float(YP(f + 1)) - float(YP(f - 1))) / 2; v += .85 * abs(E_(f + 1, 1056, 1088) - E_(f - 1, 1056, 1088)) / 2; mv = min(1, v / .010); ph = 13.5 * (y - .85 * E_(f, 1056, 1088)); b = sin(f * .2); rl = 8 * sin(ph) * mv; ys = [next((q for q in range(960, 1080) if YP(q) < g[2] + .10), 1076) for g in LN]; look = max(E_(f, t - 5, t + 2) * (1 - E_(f, t + 10, t + 18)) if t < 1050 else E_(f, t - 5, t + 2) for t in ys); yaw = -58 * look + 6 * sin(ph) * mv; nod = -16 * look + 2 * b
    A = dict(PA.FL(16 + 8 * sin(ph) * mv + 3 * b), Chest=(-5, 0, -10 * look), N1=(nod * .25, 0, yaw * .2), N2=(nod * .25, 0, yaw * .25), N3=(nod * .25, -.3 * rl, yaw * .25), Head=(nod * .25, -.5 * rl, yaw * .3)); sw = 24 * sin(ph) * mv; A.update(LUp=(-max(0, sw), 0, 0), RUp=(-max(0, -sw), 0, 0)); gx = E_(f, 1056, 1088); PK.lput(p, .06 + .85 * gx, y, .02 + .022 * abs(cos(ph)) * mv, 40 * sin(pi * gx), 0, rl, 1 + .006 * b); PK.lpose(p, A); PK.lwink(p, any(a <= f < a + 4 for a in (993, 1015, 1046, 1088, 1110)))
def heroQ(f):
    p = G['h']; dp = E_(f, 1129, CATCH) * (1 - E_(f, CATCH, HOPA)); sn = E_(f, 1118, 1124) * (1 - E_(f, 1130, 1137)); ex = E_(f, CATCH + 1, HOPA); u = seg(f, HOPA, HOPB); on = f >= HOPB; fl_ = abs(sin(f * 1.25)) * ex; x0, y0, z0 = .14, -1.20, .02; bx, rl, hd = G['bqx']; hz_ = 1.70 - .669 * hd; x1 = bx + sin(D2R(rl)) * 1.5; y1 = CY - .02
    if not on: x, y, z = lerp(x0, x1, u), lerp(y0, y1, u), lerp(z0, hz_, u) + .55 * 4 * u * (1 - u) * .8; rot = 0
    else: x, y, z = x1, y1, hz_ + .07 * abs(sin((f - HOPB) * .42)) * E_(f, HOPB + 3, HOPB + 8); rot = rl * .8
    rz = (-34 + 12 * sin(f * .3)) * on - 20 * (1 - u) - 52 * dp * (not on); nk = 11 * sn - 5 * ex + 9 * dp; A = {a: tuple(.85 * dp * q for q in v) for a, v in PK.BOW.items()}; A.update(PA.FL(16 + 84 * fl_ + 40 * dp)); A.update(Chest=(16 * sn - 6 * ex + 16 * dp, 0, 8 * sin(f * .8) * ex), N1=(nk, 0, 0), N2=(nk, 0, 0), N3=(nk, 0, 10 * sin(f * .6) * ex), Head=(8 * sn - 6 * ex - 14 * dp + 5 * sin(f * 1.3) * sn, 0, 8 * sin(f * .9) * ex)); PK.lput(p, x, y, z, rz, 34 * dp, rot + 5 * sin(f * .7) * ex, 1 - .10 * bump(f, HOPA - 1, 4) - .10 * bump(f, HOPB + 2, 4)); PK.lpose(p, A); PK.lwink(p, 1127 <= f < 1130); bpy.context.view_layer.update()
    h = G['fi']; h.rotation_mode = 'XYZ'; bk = PK.lbone(p, 'Head', V(G['bk0'])).translation; g_ = V((-.53, -1.42, .07))
    if f < CATCH - 1: h.location = g_; h.rotation_euler = (pi / 2 - .1, .0, .5)
    else: q_ = E_(f, CATCH - 2, CATCH + 1); h.location = g_.lerp(bk + V((0, -.03, -.045)), q_); h.rotation_euler = (lerp(pi / 2 - .1, 0, q_), .25 * sin(f * 1.3) * q_, .5 + .3 * sin(f * .9) * q_)
    h.scale = (lerp(1, .8, E_(f, CATCH - 2, CATCH + 2)),) * 3; rr = random.Random(6)
    for i, o in enumerate(G['fe']):
        t0 = HOPB - 8 + rr.uniform(0, 34); t = f - t0; a = rr.uniform(0, 6.28); v = rr.uniform(.012, .034); o.location = HID if t < 0 else V((x1 + v * cos(a) * 30 * (1 - math.exp(-t / 14)) * .9, y1 - .10 + v * sin(a) * 9 * (1 - math.exp(-t / 14)), hz_ + .45 + .5 * (1 - math.exp(-t / 9)) * rr.uniform(.2, 1.) - .014 * t)); o.rotation_mode = 'XYZ'; o.rotation_euler = (.7 * sin(t * .22 + i), .9 * sin(t * .27 + 2 * i), i + t * .07)


def apply_f(sc, f):
    cam = set_cam(PT, f); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .018 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .16 * f, 0)
    for l in ('dr', 'rg', 'mk'): [setattr(o, 'location', HID) for o in G[l]]
    G['web'].hide_render = True; G['spd'].location = HID; G['med'].location = HID; PK.lshow(G['pg'], False)
    for i, p in enumerate(G['fr']): PK.lput(p, (-3.7, 2.95, 4.2)[i], YE + .06, .80, (30, -30, -40)[i] + 10 * sin(f * .04 + 2 * i), 0, 2 * sin(f * .08 + i)); PK.lpose(p, dict(PA.FL(8 + 40 * abs(sin(f * .7 + i)) * DREAM), N3=(4 * sin(f * .07 + i), 0, 14 * sin(f * .035 + 1.7 * i)))); PK.lwink(p, (f + 37 * i) % 90 < 4)
    if DREAM:
        G['pk'].location = HID; G['dm'].location = HID; [setattr(o, 'location', HID) for o in G['stk']]; [setattr(o, 'location', HID) for o in G['hb2']]; [setattr(o, 'hide_render', True) for o in G['arms']]; L = [kid(i, f, cam) for i in range(3)] + [runner(i, f, cam) for i in range(4)] + [tubaQ(f, cam), bossQ(f, cam)]; heroQ(f)
    else: [setattr(o, 'location', HID) for o in G['fe']]; heroF(f); L = [band(i, f, cam) for i in range(2)] + [guardF(i, f, cam) for i in range(4)] + [kid(i, f, cam) for i in range(3)] + [bossF(f, cam), soldierF(f, cam)]
    bpy.context.view_layer.update(); people(L, cam)


if __name__ == '__main__': run('Q' if DREAM else 'F', 'pf_set', build_f, apply_f, PT, F0, F1)

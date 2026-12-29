#!/usr/bin/env python3
"""Wi-Fi road shots 20-24 (38.96-49.50 s, frames 1172-1485) in ONE camera travel (take J). Same street as wifi_anim4.py.
racing in front of his angry face, he peeks at the words > out over the red words, the truck brakes > up to him leaning out, he reads with his finger >
down the giant wheel to the ground > round the tiny old turtle > back up: tiny turtle and big man together
python wifi_anim5.py --frames J1200,J1400 | --range J 1172 1496  [--scale 66.67] [--samples 6]"""
import wifi_anim4 as Y4
from wifi_anim4 import *
A = Y4.A


# ------------------------------------------------------------------ models
def skin():
    return BS.tex_mat('tsk5', 'noise', (.20, .30, .09), (.40, .50, .20), scale=38, bump=.45)
def shell():
    """High old shell: 13 raised plates with growth rings, dark grooves, a light rim. Head end = +x, 0.44 m long."""
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); mx = lambda p, q, t: tuple(a + (b - a) * t for a, b in zip(p, q)); m_ = bpy.data.materials.new('shl5'); m_.use_nodes = True; nt = m_.node_tree; b_ = nt.nodes['Principled BSDF']; b_.inputs['Roughness'].default_value = .5; at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'col'; nt.links.new(at_.outputs['Color'], b_.inputs['Base Color'])
    c = [(x, 0) for x in (-.80, -.40, 0, .40, .80)] + [(x, s * .62) for s in S1 for x in (-.62, -.21, .21, .62)] + [(math.cos(a) * 1.12, math.sin(a) * 1.12) for a in [2 * math.pi * k / 22 for k in range(22)]]
    N_, K_ = 80, 260; v, f, cl = [], [], []
    def at(i, j):
        a = math.pi / 2 * i / N_; q = 2 * math.pi * j / K_; x, y = math.sin(a) * math.cos(q), math.sin(a) * math.sin(q); e = sorted((math.hypot(x - p, y - r), n) for n, (p, r) in enumerate(c)); g = min(1, (e[1][0] - e[0][0]) / .10); return x, y, math.cos(a), g, e[0][0]
    T_ = [[at(i, j) for j in range(K_)] for i in range(N_ + 1)]
    for i in range(N_ + 1):
        for x, y, z, g, m in T_[i]: k = 1 + .055 * g ** .5 + .030 * max(0, .30 - m) / .30; v.append((.215 * x * k, .175 * y * k, .055 + .150 * (z ** .82 if z > 0 else 0) * k)); w = .5 + .5 * math.cos(m / .062 * math.pi); q_ = mx((.24, .12, .035), (.46, .27, .08), w); q_ = mx((.66, .45, .17), q_, sm(.05, .13, m)); cl.append((*mx((.085, .045, .018), q_, sm(.35, .75, g)), 1))
    for i in range(N_):
        for j in range(K_): x, y, z, g, m = T_[i][j]; f.append((i * K_ + j, i * K_ + (j + 1) % K_, (i + 1) * K_ + (j + 1) % K_, (i + 1) * K_ + j))
    o = mesh('shl', v, f, m_, True); ca = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', [x for q in cl for x in q])
    rm = flat('srm', (.55, .38, .15), .55); [ball((.222 * math.cos(q), .182 * math.sin(q), .066), .030, rm, (1.05, 1.05, .62), 14) for q in [2 * math.pi * k / 24 for k in range(24)]]; ball((0, 0, .055), .19, flat('spl', (.62, .50, .22), .6), (1.05, .86, .16), 24)
def tleg(front):
    def mk():
        m = skin(); L = .085; sweep('tl', bez((0, 0, -.012), (.030 if front else -.030, 0, -.02), (.034 if front else -.034, 0, -L), 10), lambda t: .036 - .004 * math.sin(math.pi * t), m, 16); ball((.040 if front else -.028, 0, -L), .037, m, (1.15, 1.0, .55), 18)
        cl = flat('tcl', (.70, .62, .45), .4); [ball((.076 if front else .010, y, -L - .006), .010, cl, (1.4, .8, .8), 8) for y in (-.022, 0, .022)]
    return mk
def thead():
    """Neck and head, turning round the front of the shell. Heavy lids, white old brows, small round gold glasses."""
    m = skin(); mk = flat('tk5', (.02, .018, .016), .25); w = flat('tw5', (.93, .92, .88), .3); gd = flat('tg5', (.95, .60, .10), .22, metal=.6); br = flat('tb5', (.90, .89, .86), .8)
    sweep('tn5', bez((-.03, 0, .0), (.075, 0, .0), (.105, 0, .105), 16), lambda t: .040 - .006 * t, m, 20); [sweep('tw_', [(p.x + .0362 * math.cos(a) * u.x, .0362 * math.sin(a), p.z + .0362 * math.cos(a) * u.z) for a in [k * math.pi / 10 for k in range(21)]], .0034, m, 6, cap=False) for p, u in ((V((.045, 0, .012)), V((-.35, 0, .94))), (V((.070, 0, .030)), V((-.6, 0, .8))), (V((.088, 0, .055)), V((-.85, 0, .5))))]
    H_ = V((.128, 0, .135)); ball(H_, .058, m, (1.22, .92, .90), 28); ball(H_ + V((.045, 0, -.012)), .040, m, (1.15, .95, .78), 22)
    sweep('tm5', [H_ + V((.092 - .20 * a * a, .046 * math.sin(a * 1.9), -.022 + .016 * abs(a) ** 2)) for a in [k / 10 for k in range(-7, 8)]], .0022, flat('tmo', (.09, .10, .03), .6), 6)
    for s in S1:
        e = H_ + V((.034, s * .041, .018)); ball(e, .0215, w, (1, 1, 1), 18); ball(e + V((.0125, s * .0095, -.004)), .0105, mk, (1, 1, 1), 12); o = ball(e + V((0, 0, .0045)), .0238, m, (1, 1, .82), 18); o.rotation_euler = (0, .42, 0)
        sweep('tbr', bez(e + V((.010, -s * .016, .034)), e + V((.020, s * .006, .050)), e + V((.000, s * .034, .024)), 8), lambda t: .0040 + .0050 * math.sin(math.pi * t), br, 10); d = V((.80, s * .60, 0)); u = V((-s * .60, .80, 0)); q = e + d * .0245
        sweep('gl5', [q + u * (.0265 * math.cos(a)) + V((0, 0, .0265 * math.sin(a) - .002)) for a in [k * math.pi / 12 for k in range(25)]], .0028, gd, 6, cap=False)
        sweep('ga5', [q - u * (-s * .026), e + V((-.045, s * .016, .006))], .0024, gd, 6)
    sweep('gb5', bez(H_ + V((.070, -.024, .018)), H_ + V((.086, 0, .032)), H_ + V((.070, .024, .018)), 8), .0028, gd, 6)
def turtle5():
    g = {'body': group('t5b', made(shell))}; g['head'] = group('t5h', made(thead)); g['legs'] = [group('t5l%d' % i, made(tleg(i < 2))) for i in range(4)]; g['tail'] = group('t5t', made(lambda: sweep('tt5', [(0, 0, 0), (-.05, 0, -.012), (-.085, .006, -.03)], lambda t: .020 * (1 - .85 * t), skin(), 12))); return g
def build5():
    sc = Y4.build4(); t0 = time.time(); G['t5'] = turtle5(); print('TURTLE %.0fs' % (time.time() - t0)); return sc


# ------------------------------------------------------------------ acting
S9 = 10.25; V9 = .28; BR0, BR1 = 1212, 1300                                                # the truck stands still here (nose just behind the word WIFI); brake from .. to
def s9(f):
    d = BR1 - BR0; st = S9 + V9 * d / 2
    if f < BR0: return st + V9 * (BR0 - f)
    if f < BR1: u = (f - BR0) / d; return st - V9 * d * (u - u * u / 2)
    return S9
def truck9(f):
    run = 1 - E_(f, BR0, BR1); brk = E_(f, BR0, BR0 + 14) * (1 - E_(f, BR1 - 6, BR1 + 2)); w = max(0, f - BR1); e = bpy.data.objects.get('trE') or bpy.data.objects.new('trE', None)
    M = onlane(e, s9(f), 1.1, 1, .35 * math.sin(f * 1.7) * run); hop = .030 * abs(math.sin(f * .55)) * run; c = V((0, 0, .6)); pit = 2.2 * brk - 2.0 * math.exp(-w / 9) * math.sin(w * .42) * (w > 0)                 # nose dips while he brakes, rocks back when it stands
    return Matrix.Translation((0, 0, hop)) @ M @ Matrix.Translation(c) @ Matrix.Rotation(math.radians(pit), 4, 'X') @ Matrix.Translation(-c), .012 * math.sin(f * 2.3) * (.4 + .6 * run)
E['peek'] = dict(eyes='wide', brow=.03, tilt=.3, mouth='line', pupil=(-.55, .9)); E['read'] = dict(eyes='wide', brow=.05, tilt=-.3, mouth='o', pupil=(-.35, .95)); E['read2'] = dict(E['read'], pupil=(.35, .95)); E['read3'] = dict(E['read'], mouth='smirk', pupil=(.0, .95)); E['front'] = dict(E['angry'], mouth='line')
E['seeT'] = dict(eyes='wide', brow=.08, tilt=-.8, mouth='o', pupil=(-.55, .95)); E['bite'] = dict(eyes='wide', brow=.05, tilt=-1., mouth='wavy', pupil=(-.55, .95))
LK, LN = 1201, 1262                                                                       # he peeks at the words, he leans out
def j_rich(f, cam, M):
    k = KR; b = math.sin(f * .19); pk = E_(f, LK, LK + 9) * (1 - E_(f, 1218, 1224)) + E_(f, 1231, 1239); ln = E_(f, LN, LN + 16); ov = math.sin(math.pi * seg(f, LN + 8, LN + 24)); sh = E_(f, 1444, 1450) * (1 - E_(f, 1452, 1462)); run = 1 - E_(f, BR0, BR1)
    P_ = M @ V((lerp(.10, -.34, ln), -.42, 0)); sill = (M @ V((-.62, -.42, 2.50))).z; P_.z = sill + .74 - headz(k) + .10 * ln + .07 * sh; X['cz'] = sill; CROP[k] = sill
    Pr = dict(RR.idle(0), breathe=0); up_ = E_(f, 1404, 1420); P_ = P_ + M.to_3x3() @ V((-.26, 0, 0)) * up_; P_.z += .24 * up_; Pr['hip_dy'] = .012 * b; j = math.sin(f * 2.1) * run; Pr['lean_side'] = 2.2 * b * (1 - .5 * ln) + 1.0 * j - 5 * pk * (1 - ln) - 11 * ln - 6 * up_ - 4 * ov + 6 * sh; Pr['head_dy'] = -.012 * b + .05 * pk + .03 * ln + .006 * j - .05 * sh
    wl = [M @ V((.20 + s * .17, -.83, 2.64)) for s in S1[::-1]] if S1[0] > 0 else [M @ V((.20 + s * .17, -.83, 2.64)) for s in S1]; g = {s: T.reach(k, Pr, 10, s, *on_card(P_, DR, cam, wl[0 if s < 0 else 1]), .12, .05) for s in S1}
    rd = seg(f, 1274, 1322); tap = abs(math.sin((f - 1274) * .33)) * (0 < rd < 1); pt = [(-.56, -.10, .10), (-.96 + .22 * rd, .10 + .08 * tap, .16)]; hold = [(-.52, .06, .10), (-.70, .20 + .012 * b, .14)]                 # the finger runs along the letters
    a_ = mixP(ln, g[-1], pt); a_ = mixP(E_(f, 1322, 1334), a_, hold); Pr['arms'] = {-1: mixP(sh, a_, [(-.48, -.02, .10), (-.62, -.30, .14)]), 1: g[1]}
    e = 'angry' if f < 1190 else blink(f, 1190, 'angry', 'front') if f < LK + 2 else 'peek' if f < 1220 else 'front' if f < 1233 else 'peek' if f < LN + 4 else (('read', 'read2')[((f - 1266) // 13) % 2]) if f < 1322 else blink(f, 1326, 'read', 'read3') if f < 1392 else 'seeT' if f < 1458 else blink(f, 1458, 'seeT', 'bite'); return k, P_, 10, Pr, e
T0_ = 1330
def tpos(f):
    """The turtle: x along the road's width (she walks to the left), how far the legs have walked; stops 1441-1462 to look up at him."""
    v = .0042; a = f - T0_; stop = min(max(0, f - 1441), 21); return .78 - v * (a - stop), v * (a - stop)
def turtle9(f):
    if f < 1324: return hide9()                                                            # nobody sees her before the camera comes down
    g = G['t5']; x, w = tpos(f); ph = w / .115 * 2 * math.pi; K_ = 1.0; up = E_(f, 1443, 1454) * (1 - E_(f, 1472, 1484)); wk = 0 if 1442 < f < 1461 else 1; yw = math.pi + .10
    B_ = Matrix.Translation((x, 7.13, .012 + .006 * abs(math.sin(ph)) * wk)) @ Matrix.Rotation(yw, 4, 'Z') @ Matrix.Scale(K_, 4); bd = B_ @ Matrix.Translation((0, 0, .040)) @ Matrix.Rotation(math.radians(2.6 * math.sin(ph)), 4, 'X') @ Matrix.Rotation(math.radians(1.2 * math.sin(2 * ph)), 4, 'Y')
    g['body'].matrix_world = bd; g['tail'].matrix_world = bd @ Matrix.Translation((-.215, 0, .055)) @ Matrix.Rotation(.25 * math.sin(ph * .5), 4, 'Z')
    nod_ = .16 * math.sin(ph) * wk; g['head'].matrix_world = bd @ Matrix.Translation((.205 + .012 * math.sin(ph) * wk, 0, .062)) @ Matrix.Rotation(-.18 * math.sin(ph * .5) * wk + .62 * up, 4, 'Z') @ Matrix.Rotation(.10 * nod_ - .30 * up, 4, 'Y')
    for i, (lx, ly, d) in enumerate(((.135, .125, 0), (.135, -.125, math.pi), (-.135, .125, math.pi), (-.135, -.125, 0))):
        a = math.sin(ph + d); h = max(0, math.cos(ph + d)); g['legs'][i].matrix_world = B_ @ Matrix.Translation((lx, ly, .094 + .016 * h * wk)) @ Matrix.Rotation(-.34 * a, 4, 'Y')
def hide9():
    g = G['t5']; [setattr(o, 'location', V((0, 0, -60))) for o in [g['body'], g['head'], g['tail']] + g['legs']]


# ------------------------------------------------------------------ hooks
_pp5, _app5, _apl5, _cam5, _ptr5 = TW.people, TW.apply, Y4.apply, A.camera, A.painter
def people5(f, cam, S):
    if S != 'J': return _pp5(f, cam, S)
    Z._people(560 + (f - 955) % 400, cam, 'B'); out = []; X['ph2at'] = []; at = X['at']['pt_seller']; X['at']['pt_seller'] = (V((0, 0, -60)),) + tuple(at[1:])                # nobody else on the street this morning, his balloons neither
    queue(1000, 'C'); [setattr(G[n], 'location', V((0, 0, -60))) for n in ('bus1', 'bus2')]
    G['MT'], G['shk'] = truck9(f); out.append(j_rich(f, cam, Matrix.Translation((0, 0, G['shk'])) @ G['MT'])); return out
def apply5p(f, cam, S): _app5(600 + (f - 955) % 300, cam, 'B') if S == 'J' else _app5(f, cam, S)
def painter5(f, cam): return (KQ, V((0, 0, -60)), 330, dict(RR.idle(0), breathe=0), 'happy', None) if G.get('S') == 'J' else _ptr5(f, cam)
def camera5(S, f):
    if S != 'J': return _cam5(S, f)
    b = sum(s9(f + d) for d in range(-8, 9)) / 17; p, t, l, r = _cam5(S, f); return V(rc(b + p.x, p.y, p.z)), V(rc(b + t.x, t.y, t.z)), l, r
TW.people = people5; TW.apply = apply5p; A.painter = painter5; A.camera = camera5
A.CAMS.update({'J': [(1172, (-3.5, -2.3, 3.55), (-.42, .05, 3.15), 27.5, -1.2), (1198, (-4.4, -2.3, 3.45), (-.45, -.05, 3.0), 27.5, .4), (1246, (-17.8, -.9, 5.6), (-4.3, -.1, .8), 27.5, 1.2), (1264, (-16.6, -1.9, 6.2), (-4.6, -.2, .6), 27.5, .8), (1282, (-11.4, -1.9, 4.3), (-1.9, -.40, 1.9), 27.5, 0), (1304, (-4.6, -2.5, 3.0), (-.5, -.55, 2.75), 27.5, -1.0),
    (1328, (-4.9, -2.6, 1.7), (-1.6, -.75, 1.5), 27.5, -.4), (1354, (-4.5, -2.0, .46), (-3.05, -.22, .30), 27.5, .8), (1384, (-3.95, -1.50, .31), (-3.10, -.32, .19), 27.5, -.8), (1424, (-4.25, -1.38, .30), (-3.10, -.55, .23), 27.5, .6), (1450, (-5.80, -1.95, .44), (-2.6, -.58, 1.10), 27.5, 0), (1497, (-4.95, -2.25, .62), (-2.2, -.56, 1.26), 27.5, -1.0)]})
def apply(sc, S, f):
    G['S'] = S; X.setdefault('fl0', [q.location.copy() for q, _ in X['flags']]); [setattr(q, 'location', V((0, 0, -60)) if S == 'J' else p0) for (q, _), p0 in zip(X['flags'], X['fl0'])]                 # the flag line hangs lower than his head: away while the truck is under it
    if S != 'J': hide9(); return _apl5(sc, S, f)
    hide = V((0, 0, -60)); A.apply(sc, S, f); queue(1000, 'C'); G['car'].location = hide; [setattr(G[n], 'location', hide) for n in ('pole', 'roll', 'bucket', 'cone', 'bus1', 'bus2')]; G['cars'][0].location = hide
    M, sh = G['MT'], G['shk']; props4(f, 'I'); b, w = G['truck']; b.matrix_world = Matrix.Translation((0, 0, sh)) @ M; w.matrix_world = M; sp = (s9(1172) - s9(f)) / 1.055
    for e in G['pfl']: e.location = hide
    for o, *_ in G['smoke']: o.location = hide
    for o in w.children: c = V((0, -1.33 if 'Tire1' in o.data.materials[0].name else 1.215, 1.055)); o.matrix_basis = Matrix.Translation(c) @ Matrix.Rotation(sp, 4, 'X') @ Matrix.Translation(-c)
    turtle9(f)
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build5(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

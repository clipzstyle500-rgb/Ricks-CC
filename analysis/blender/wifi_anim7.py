#!/usr/bin/env python3
"""Wi-Fi road shots 29-32 (58.64-67.0 s, frames 1759-2010). Two camera travels. The end of the video.
N  1759-1927  shots 29-30: over the red words and the empty street, down to the rich man: he sits alone on small golden steps before his truck, with a lettuce for the turtle > he speaks, hand on his heart, she walks past his shoes
O  1915-2010  shots 31-32: his garden: the turtle comes under the fence > big bite of his best strawberry > up to him: he drops his golden watering can
python wifi_anim7.py --frames N1800,O1960 | --range N 1759 1927  [--scale 66.67] [--samples 6]"""
import wifi_anim6 as Y6
from wifi_anim6 import *
A = Y6.A; Z = Y6.Z; Y5 = Y6.Y5; Y4 = Y5.Y4
YC = 1.20; HB = V((-6.12, 1.10, 0))                                                        # she comes under the fence here; the best strawberry


# ------------------------------------------------------------------ models
def steps7():
    """Small golden stairs with a red carpet. Origin = middle of the front edge on the ground, going up to +y."""
    gd, rd, dk = flat('s7g', (.95, .58, .08), .24, metal=.45), flat('s7r', (.72, .02, .03), .85), flat('s7d', (.62, .33, .04), .35, metal=.4)
    for i in range(4):
        z = .34 + .27 * i; y = .30 * i; Z.BUS.bev(box((0, y + .15, z - .03), (.92, .34, .06), gd), .014); box((0, y + .15, z + .006), (.50, .35, .012), rd); box((0, y - .024, z - .03), (.50, .012, .075), rd); box((0, y + .30, z - .14), (.86, .02, .25), dk)
    box((0, .02, .15), (.86, .02, .30), dk); box((0, .008, .15), (.50, .012, .30), rd)
    for s in S1: sweep('s7s', [(s * .47, .02, .02), (s * .47, .02, .30), (s * .47, 1.16, 1.15), (s * .47, 1.16, .02)], .026, gd, 12); [ball((s * .47, y, z), .046, gd, seg=16) for y, z in ((.02, .02), (1.16, .02), (1.16, 1.17))]
def can7():
    """Golden watering can. Origin = the grip of the handle; the spout points to -x."""
    gd = flat('c7g', (.95, .58, .08), .22, metal=.5); o = lathe('c7b', [(0, 0), (.115, 0), (.125, .02), (.115, .20), (.122, .215), (.108, .215), (.100, .19), (0, .18)], gd, 30); o.location = (.02, 0, -.29)
    sweep('c7s', [(-.08, 0, -.24), (-.22, 0, -.14), (-.31, 0, .0)], lambda t: .030 - .012 * t, gd, 14); o = lathe('c7r', [(0, .02), (.050, .02), (.020, -.03), (0, -.03)], gd, 20); o.location = (-.32, 0, .01); o.rotation_euler = (0, -.72, 0)
    sweep('c7h', [(.02 + .115 * math.cos(a), 0, -.10 + .115 * math.sin(a)) for a in [k * math.pi / 14 for k in range(15)]], .015, gd, 10)
def sberry(bit):
    """Giant best strawberry, 0.30 m high, lying a little to the turtle's side. bit = with her bite in it (cream inside)."""
    rd, sd, gn = flat('b7r', (.78, .012, .02), .22), flat('b7s', (.96, .74, .20), .5), flat('b7g', (.10, .44, .05), .6); wt = flat('b7w', (.96, .55, .48), .5); q = random.Random(5)
    prof = [(0, 0), (.030, .004), (.062, .030), (.098, .085), (.122, .150), (.126, .200), (.105, .240), (.060, .258), (0, .262)]; n = 60
    pr = [(float(np.interp(k / n, np.linspace(0, 1, len(prof)), [p[0] for p in prof])), float(np.interp(k / n, np.linspace(0, 1, len(prof)), [p[1] for p in prof]))) for k in range(n + 1)]; BC, BR = V((.090, -.095, .165)), .080
    m = 90; v, f = [], []; cut = lambda p: (p - BC).length < BR
    for r, z in pr:
        for j in range(m):
            a = 2 * math.pi * j / m; p = V((r * math.cos(a), r * math.sin(a), z)); d = p - BC
            if bit and d.length < BR: p = BC + V((-1, .15, 0)) * .0 + (d.normalized() * BR if False else d); u = V((-.70, .72, .0)).normalized(); b = d.dot(u); c = d.length_squared - BR * BR; p = p + u * (-b + math.sqrt(max(0, b * b - c))); p += V((0, 0, .006 * math.sin(14 * a + 40 * z)))
            v.append(p[:])
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]; o = mesh('b7', v, f, rd, True); o.data.materials.append(wt)
    if bit:
        for i, pl in enumerate(o.data.polygons):
            r, z = pr[i // m]; a = 2 * math.pi * (i % m + .5) / m
            if cut(V((r * math.cos(a), r * math.sin(a), z))): pl.material_index = 1
    for i in range(9):
        z = .030 + .025 * i; r = float(np.interp(z, [p[1] for p in pr], [p[0] for p in pr])); k = max(4, round(2 * math.pi * r / .052))
        for j in range(k):
            a = 2 * math.pi * (j + .5 * (i % 2)) / k; p = V((r * math.cos(a), r * math.sin(a), z))
            if not (bit and (p - BC).length < BR + .008): ball(p, .0044, sd, (1, 1, 1.5), 8)
    for i in range(8): a = i * math.pi / 4; d = V((math.cos(a), math.sin(a), 0)); sweep('b7l', bez(V((0, 0, .262)), V((0, 0, .285)) + d * .06, V((0, 0, .235)) + d * (.125 + .015 * (i % 2)), 8), lambda t: .004 + .017 * math.sin(math.pi * min(1, .12 + t)), gn, 8)
    sweep('b7k', bez(V((0, 0, .26)), V((-.02, .02, .33)), V((-.08, .05, .36)), 8), .010, gn, 8)
def bush7():
    """Same strawberry bush as on the street, but round and with seeds, for close to the camera."""
    g = [flat('bl%d' % i, c, 0.6) for i, c in enumerate(((0.05, 0.26, 0.02), (0.12, 0.42, 0.04)))]; rd = flat('bry', (0.72, 0.015, 0.02), 0.25); sd = flat('b7s', (.96, .74, .20), .5); q = random.Random(4)
    for i in range(16): a = i * 2.4; d = 0.05 + 0.012 * i; ball((d * math.cos(a), d * math.sin(a), 0.10 + 0.12 * q.random()), 0.085, g[i % 2], (1, 1, .55), 32)
    for i in range(8):
        a = i * .8 + .3; c = V((0.23 * math.cos(a), 0.23 * math.sin(a), 0.07 + 0.12 * (i % 3) / 2)); ball(c, 0.045, rd, (1, 1, 1.25), 28)
        for k in range(16): u = 1 - 2 * (k + .5) / 16; b = k * 2.4; w = math.sqrt(1 - u * u); ball(c + V((.045 * w * math.cos(b), .045 * w * math.sin(b), .056 * u)), .0034, sd, (1, 1, 1.4), 6)
def garden7():
    """Rich man's garden left of the road: a gap under the fence, rows of strawberries, flowers."""
    n = 0; w = flat('fnc', (0.86, 0.84, 0.80), 0.5)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.hide_render: continue
        bb = [o.matrix_world @ V(c) for c in o.bound_box]; c = sum(bb, V()) / 8; sy = max(p.y for p in bb) - min(p.y for p in bb); sz = max(p.z for p in bb) - min(p.z for p in bb)
        if not -1 < c.z < 1.0: continue
        if -4.85 < c.x < -4.70 and ((sy < .2 and abs(c.y - YC) < .30) or (sy > 6 and c.z < .3 and -1 < c.y < 1)): o.hide_render = True; n += 1       # pickets over the gap, the low rail
        elif -4.65 < c.x < -2.9 and abs(c.y - YC) < .34 and sz < .4 and c.z > -.06 and sy < 1: o.hide_render = True; n += 1                                   # strawberry bushes in her way
        elif -9 < c.x < -4.86 and -2.6 < c.y < 3.2 and sz < .4 and sy < .6: o.hide_render = True; n += 1                                                                        # old grass tufts inside
    a, b = -3.5, 3.6
    for y0, y1 in ((a, YC - .33), (YC + .33, b)): box((-4.75, (y0 + y1) / 2, .22), (.035, y1 - y0, .06), w)
    for i, d in enumerate((-.24, 0, .24)): box((-4.78, YC + d, .53), (.035, .11, .24), w)
    print('GARDEN hidden', n); q = random.Random(9); mk = W.berry_
    W.dup_now(made(mk), [(-5.25 - .46 * i, 2.95 + .08 * (i % 2), -.03, 50 * i, 1.0 + .2 * (i % 3)) for i in range(10) if i > 0] + [(-5.4 - .5 * i, 3.75, -.03, 70 * i, 1.15) for i in range(9)] + [(-7.15 - .42 * i, 1.30 + .35 * (i % 2), -.03, 40 * i, 1.0) for i in range(5)] + [(-6.62, 1.10, -.03, 0, .95), (-6.40, 1.34, -.03, 90, 1.05), (-6.05, 1.44, -.03, 200, .85)])
    W.dup_now(made(bush7), [(-4.98 - .43 * i, .40 - .06 * (i % 2), -.05, 65 * i, .72 + .08 * (i % 3)) for i in range(7)])
    W.dup_now(made(W.tuft_), [(x, y, -.03, q.uniform(0, 360), q.uniform(.8, 1.5)) for x, y in [(q.uniform(-9.5, -4.95), q.uniform(-2.4, 4.4)) for _ in range(330)] if not (x > -6.5 and .70 < y < 1.55) and not (-6.6 < x < -5.2 and y < .75)])
    for i, c in enumerate(((.95, .93, .90), (.92, .16, .38), (.98, .55, .03))):
        def fl_(): g = flat('mfg4', (.09, .36, .03), .6); m = flat('mf7%d' % i, c, .5); sweep('mfs', [(0, 0, 0), (.01, 0, .24)], .010, g, 6); [ball((.055 * math.cos(k * 1.257), .055 * math.sin(k * 1.257), .25), .040, m, (1, 1, .5), 28) for k in range(5)]; ball((0, 0, .265), .030, flat('mfd4', (.95, .55, .02), .6), seg=24)
        W.dup_now(made(fl_), [(-4.98 - q.uniform(0, .25), y, -.03, q.uniform(0, 360), q.uniform(.8, 1.2)) for y in [q.uniform(1.75, 3.5) for _ in range(9)]] + [(-5.1 - .47 * k, .22 + .05 * (k % 2), -.10, 50 * k, .9) for k in range(6)] + [(q.uniform(-9, -7.2), q.uniform(.2, 2.6), -.03, 0, q.uniform(.8, 1.2)) for _ in range(9)])
def build7():
    sc = Y6.build6(); t0 = time.time(); G['car0'] = G['car'].matrix_world.copy(); garden7(); G['st7'] = group('st7', made(steps7)); G['can7'] = group('can7', made(can7)); G['b7'] = [group('b7%d' % i, made(lambda: sberry(i))) for i in (0, 1)]
    rd, wt, bl = flat('b7r', (.78, .012, .02), .22), flat('b7w', (.96, .55, .48), .5), flat('w7', (.45, .74, .95), .12, emit=.15); q = random.Random(12); G['bt7'] = [(ball((0, 0, -60), q.uniform(.008, .020), (rd, wt)[i % 3 == 0], (1, .8, 1), 10), q.uniform(-1, 1), q.uniform(-1, .2), q.uniform(.7, 2.0)) for i in range(18)]; G['wd7'] = [(ball((0, 0, -60), .011, bl, (1, 1, 1.5), 8), q.uniform(-1, 1), q.uniform(-1, 1)) for i in range(26)]; G['tear'] = ball((0, 0, -60), .020, bl, (1, .7, 1.35), 16)
    print('SEVEN %.0fs' % (time.time() - t0)); return sc


# ------------------------------------------------------------------ acting
END7 = 2010; SN = 10.95; TK0, TK1 = 1853, 1913; BI = 1957                                  # truck stands here; he speaks TK0..TK1; her bite
def soft_(m, **k): return dict(dict(eyes='wide', brow=.06, tilt=-.85, mouth=m), **k)
for m_ in ('o', 'grin_open', 'laugh', 'teeth', 'line', 'smile'): E['soft_' + m_] = soft_(m_)
E['wait'] = soft_('smile', brow=.03, tilt=-.3, pupil=(.9, .35)); E['wait2'] = soft_('smile', brow=.03, tilt=-.3, pupil=(-.9, .2)); E['seeN'] = soft_('smile', brow=.06, pupil=(.75, .9)); E['garden'] = dict(E['happy'], mouth='smile'); E['seeO'] = soft_('o', brow=.08, tilt=-.4, pupil=(.55, .95)); E['shock7'] = dict(E['shocked'], mouth='o', brow=.10, tilt=-1.1); E['cry7'] = dict(E['shocked'], mouth='teeth', brow=.10, tilt=-1.2)
def talk7(f, rest):
    x = float(max(rms()[f:f + 2])) if TK0 <= f < TK1 else 0
    return rest if x < .13 else (('o', 'line', 'teeth'), ('grin_open', 'teeth', 'o'), ('laugh', 'grin_open', 'o'))[0 if x < .4 else 1 if x < .8 else 2][(f // 2 * 7) % 3]
def truck7(): e = bpy.data.objects.get('trE') or bpy.data.objects.new('trE', None); return onlane(e, SN, 1.1)
SP_ = V((0, -3.62, 0)); SEAT = .34                                                        # steps in the truck's own space (nose = -y)
def n_rich(f, cam, M):
    k = KR; D = DR; b = math.sin(f * .15); P_ = M @ (SP_ + V((0, -.10, 0))); P_.z = 0; Pr = dict(RR.idle(0), breathe=0); hr = E_(f, 1843, 1853); lk = E_(f, 1786, 1796); nd = math.sin(math.pi * seg(f, 1870, 1882)) + math.sin(math.pi * seg(f, 1893, 1905)); hip = .76 - SEAT / D
    tp = max(0, math.sin(f * .42)) * (1 - E_(f, 1838, 1846)); Pr['hip_dy'] = hip + .010 * b; Pr['lean_side'] = 2.4 * b + 5 * lk * (1 - hr) - 3 * hr + 3 * nd; Pr['head_dy'] = -.016 * b + .045 * nd; ft = 1 - hip / .76
    Pr['legs'] = {1: [(.24, .22, .10), (.24, ft, .10)], -1: [(-.20, .21 - .03 * tp, .10), (-.22, ft - .06 * tp, .10)]}
    ho = E_(f, 1800, 1812); lt = [(.34, .24, .10), (.46 + .06 * ho, .22 - .06 * ho + .02 * b, .16)]; Pr['arms'] = {-1: mixP(hr, [(-.36, .22, .08), (-.26, .44, .14)], [(-.26, .34, .20), (.36, .20 - .03 * nd, .34)]), 1: lt}; Pr['over'] = (-1,); X['lt7'] = (P_, D, Pr)
    e = 'wait' if f < 1775 else blink(f, 1775, 'wait', 'wait2') if f < 1788 else blink(f, 1788, 'wait2', 'wait') if f < 1822 else blink(f, 1822, 'wait', 'seeN') if f < TK0 - 3 else blink(f, TK0 - 3, 'seeN', 'soft_smile') if f < TK0 + 1 else 'soft_' + talk7(f, 'smile') if f < 1916 else blink(f, 1916, 'soft_smile', 'seeN'); CROP[k] = -9; return k, P_, 10, Pr, e
OP = V((-5.38, 2.72, 0)); SEE, DRP = BI + 6, BI + 14
def o_rich(f, cam):
    k = KR; D = DR; b = math.sin(f * .2); P_ = OP.copy(); Pr = dict(RR.idle(0), breathe=0); sh = E_(f, DRP - 2, DRP + 6); an = math.sin(math.pi * seg(f, SEE, DRP)); hop = math.sin(math.pi * seg(f, DRP - 1, DRP + 9)); land = math.sin(math.pi * seg(f, DRP + 8, DRP + 18)); tr = math.sin(f * 1.9) * E_(f, DRP + 12, DRP + 18)
    Pr['air'] = .16 * hop; Pr['hip_dy'] = .02 + .015 * b + .05 * an + .08 * land; Pr['lean_side'] = 2.5 * b - 6 * (1 - E_(f, SEE, SEE + 5)) + 4 * hop + 1.0 * tr; Pr['head_dy'] = -.05 * hop + .05 * land
    Pr['legs'] = {s: [(s * .08, .48 - .05 * land, .05), (s * .09, 1. - Pr['hip_dy'] / .76 - .08 * hop, 0)] for s in S1}; pour = .06 * math.sin(f * .25)
    Pr['arms'] = {-1: mixP(sh, [(-.42, .16, .10), (-.76, .10 + pour, .16)], [(-.52, -.24, .06), (-.38 + .01 * tr, -.70, .14)]), 1: mixP(sh, [(.36, .22, .04), (.26, .46, .10)], [(.52, -.24, .06), (.38 + .01 * tr, -.70, .14)])}; X['cn7'] = (P_, D, Pr); CROP[k] = -9
    e = 'garden' if f < SEE - 2 else blink(f, SEE - 2, 'garden', 'seeO') if f < DRP - 2 else 'shock7' if f < DRP + 14 else blink(f, DRP + 14, 'shock7', 'cry7'); return k, P_, 10, Pr, e
def hand7(q, cam, s):
    """World place of a hand: shoulder of the card + arm."""
    P_, D, Pr = q; h = B5.B4R_hand(KR, Pr, 10, s) if hasattr(B5, 'B4R_hand') else None; x, y = Pr['arms'][s][1][:2]; x0, y0 = G.get('sh7', (.30, 1.24)); L = math.radians(Pr.get('lean_side', 0)); y_ = y0 - y - Pr.get('hip_dy', 0) + Pr.get('air', 0); return off_card(P_, D, cam, x + x0 * s + math.sin(L) * (y0 - .6 - y), y_, .13)
def turtleM(x, y, yaw, w, st, hy=0, hp=0, hz_=0, wk=1):
    g = G['t5']; ph = w / st * 2 * math.pi; B_ = Matrix.Translation((x, y, .012 + .008 * abs(math.sin(ph)) * wk)) @ Matrix.Rotation(yaw, 4, 'Z'); bd = B_ @ Matrix.Translation((0, 0, .040)) @ Matrix.Rotation(math.radians(3.0 * math.sin(ph) * wk), 4, 'X') @ Matrix.Rotation(math.radians(1.4 * math.sin(2 * ph) * wk), 4, 'Y')
    g['body'].matrix_world = bd; g['tail'].matrix_world = bd @ Matrix.Translation((-.215, 0, .055)) @ Matrix.Rotation(.3 * math.sin(ph * .5), 4, 'Z'); g['head'].matrix_world = bd @ Matrix.Translation((.205 + .012 * math.sin(ph) * wk + hz_, 0, .062)) @ Matrix.Rotation(-.12 * math.sin(ph * .5) * wk + hy, 4, 'Z') @ Matrix.Rotation(hp, 4, 'Y')
    for i, (lx, ly, d) in enumerate(((.135, .125, 0), (.135, -.125, math.pi), (-.135, .125, math.pi), (-.135, -.125, 0))): a = math.sin(ph + d) * wk; h = max(0, math.cos(ph + d)) * wk; g['legs'][i].matrix_world = B_ @ Matrix.Translation((lx, ly, .094 + .018 * h)) @ Matrix.Rotation(-.36 * a, 4, 'Y')
def turtle7(f, S):
    if S == 'N':
        P_ = truck7() @ SP_; w = .0086 * (f - 1759); turtleM(P_.x + 1.12 - w, P_.y - .58, math.pi + .10, w, .13, .55 * E_(f, 1862, 1872) * 0); return
    x1 = HB.x + .46; u = min(1, (f - 1915) / (BI - 8 - 1915)); e = u if u < .8 else .8 + .2 * math.sin((u - .8) / .2 * math.pi / 2) * 1.0; x0 = x1 + 1.16; x = x0 + (x1 - x0) * (e if u < 1 else 1); w = x0 - x; bk = E_(f, BI - 8, BI - 3) * (1 - E_(f, BI - 2, BI + 1)); lg = E_(f, BI - 2, BI + 1) * (1 - E_(f, BI + 4, BI + 10)); ch = E_(f, BI + 8, BI + 12) * math.sin((f - BI) * .75)
    turtleM(x + .02 * bk - .05 * lg, YC - .03 * u - .05, math.pi + .10, w, .20, -.05 + .55 * E_(f, BI + 9, BI + 16), -.28 * bk + .16 * lg + .07 * ch, .012 * lg - .010 * bk, 1 if u < 1 else 0)


# ------------------------------------------------------------------ hooks
_pp7, _app7, _apl7, _ptr7 = TW.people, TW.apply, Y6.apply, A.painter
def people7(f, cam, S):
    if S not in 'NO': return _pp7(f, cam, S)
    Z._people(560 + (f - 955) % 400, cam, 'B'); X['ph2at'] = []; X['ph6'] = {}; at = X['at']['pt_seller']; X['at']['pt_seller'] = (hide6.copy(),) + tuple(at[1:]); queue(1000, 'C'); G['MT'], G['shk'] = truck7(), 0
    return [n_rich(f, cam, G['MT']) if S == 'N' else o_rich(f, cam)]
def apply7p(f, cam, S): _app7(600 + (f - 955) % 300, cam, 'B') if S in 'NO' else _app7(f, cam, S)
def painter7(f, cam): return (KQ, hide6.copy(), 330, dict(RR.idle(0), breathe=0), 'happy', None) if G.get('S') in ('N', 'O') else _ptr7(f, cam)
TW.people = people7; TW.apply = apply7p; A.painter = painter7
A.CAMS.update({
    'N': [(1759, rc(-5.4, -1.05, 4.7), rc(5.6, -.75, .55), 27.5, -1.6), (1790, rc(-2.0, -1.10, 3.9), rc(6.6, -.45, .60), 27.5, -.8), (1822, rc(2.5, -.70, 2.35), rc(7.2, -.12, .70), 27.5, .2), (1850, rc(4.65, -.42, 1.42), rc(7.3, .0, .76), 27.5, .8), (1885, rc(5.02, -.60, 1.20), rc(7.3, .0, .78), 27.5, .2), (1928, rc(5.28, -1.10, 1.10), rc(7.3, -.06, .80), 27.5, -.8)],
    'O': [(1915, (-5.35, -.30, .34), (-5.09, 1.2, .27), 27.5, 1.4), (1935, (-5.65, -.32, .36), (-5.42, 1.2, .28), 27.5, .6), (1956, (-6.02, -.24, .40), (-5.84, 1.1, .30), 27.5, -.4), (1965, (-6.03, -.42, .55), (-5.86, 1.3, .43), 27.5, -.4), (1986, (-5.86, -1.15, 1.12), (-5.50, 2.4, .80), 27.5, .4), (2011, (-5.76, -.80, 1.10), (-5.60, 2.4, .82), 27.5, 1.0)]})
def apply(sc, S, f):
    G['S'] = S; hide = hide6; new = [G['st7'], G['can7'], G['tear'], *G['b7']] + [q[0] for q in G['bt7'] + G['wd7']]
    for o in new: o.location = hide
    if S not in 'NO': return _apl7(sc, S, f)
    X.setdefault('fl0', [q.location.copy() for q, _ in X['flags']]); [setattr(q, 'location', hide) for q, _ in X['flags']]; [setattr(o, 'hide_render', True) for o in G['L6'] + G['cap']]
    [setattr(o, 'location', hide) for o in [*G['sign'], G['blk'], G['flm']] + G['ph6'] + [q[0] for q in G['pet']]]
    A.apply(sc, S, f); props4(f, 'I')
    for o in [G['car'], *G['cars'], G['bus1'], G['bus2'], G['pole'], G['roll'], G['bucket'], G['cone'], G['jet'][0], *G['pfl'], *[q[0] for q in G['smoke']], *[q[0] for q in X['fly']]]: o.location = hide
    M = G['MT']; b, w = G['truck']; b.matrix_world = M; w.matrix_world = M; [setattr(o, 'matrix_basis', Matrix()) for o in w.children]; cam = G['cam'].location; turtle7(f, S)
    if S == 'N':
        G['st7'].matrix_world = M @ Matrix.Translation(SP_); p = hand7(X['lt7'], cam, 1); G['let'].location = p + V((-.01, 0, .09)); G['let'].rotation_euler = (.2, .15 * math.sin(f * .15), .4); G['let'].scale = (.8,) * 3
        t = seg(f, 1880, 1912)
        if 0 < t < 1: P_, D, Pr = X['lt7']; ex, ey = G.get('eye7', (.27, 1.70)); G['tear'].location = off_card(P_, D, cam, ex - .04 * t + 1.25 * math.sin(math.radians(Pr['lean_side'] + 3.7)), ey - .24 * t * t - Pr['head_dy'], .06); G['tear'].scale = (min(1, t * 5),) * 3
    else:
        G['let'].scale = (1,) * 3; G['car'].matrix_world = G['car0']; bt = f >= BI; g = G['b7'][int(bt)]; wb = .16 * math.exp(-max(0, f - BI) / 7) * math.sin((f - BI) * .9) * bt; g.location = HB; g.rotation_euler = (.04, .10 - wb, 0)
        src = HB + V((.13, -.03, .17))
        for o, a, c, h in G['bt7']: t = (f - BI) / 30; p = src + V((.8 * a, .7 * c, h)) * t - V((0, 0, 4.9 * t * t)); o.location = p if 0 < t < .9 and p.z > 0 else hide
        c = G['can7']; p = hand7(X['cn7'], cam, -1); c.rotation_euler = (0, -.55 + .10 * math.sin(f * .25), 0)
        p = p + V((-.065, 0, .035))
        if f < DRP: c.location = p; X['cp7'] = p.copy()
        else:
            t = (f - DRP) / 30; p0 = X.get('cp7') or p; z0, gz = p0.z, .125; tf = math.sqrt(2 * (z0 - gz) / 9.8); a = min(1, t / tf); u = t - tf; bz = .10 * math.sin(math.pi * min(1, max(0, u) / .24)); c.location = (p0.x - .10 * min(t, tf + .3), p0.y - .12, max(gz, z0 - 4.9 * t * t) + (bz if u > 0 else 0)); c.rotation_euler = (0, -.55 - 1.0 * a, .25 * a)
        sp = c.matrix_basis @ V((-.35, 0, .03)) if f < DRP else None
        for i, (o, a, h) in enumerate(G['wd7']):
            t = ((f * 1.0 + i * 13 / 26) % 13) / 30; o.location = hide
            if sp is not None and f - t * 30 < SEE + 3: v = V((-.45 + .10 * a, -.10 + .10 * h, .15)); q_ = sp + v * t - V((0, 0, 4.9 * t * t)); o.location = q_ if q_.z > .10 else hide
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build7(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

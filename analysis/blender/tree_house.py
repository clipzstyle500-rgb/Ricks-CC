#!/usr/bin/env python3
"""New story picture: an old granny built her house around a giant tree so nobody could cut it down. python tree_house.py OUT.png [--scale 50] [--samples 24]"""
import sys, os
A0 = sys.argv[1:]; sys.argv = ['x', 'hook'] + A0
import wifi_road as W, wifi_town as TW, wifi_real as Q
from wifi_road import *
class _A: pass
Q.install(W, TW, _A); K = Q.K; P = W.P; made = W.made; dup = W.dup_now; q = random.Random(11)
B_ = dict(bendy=True)
RS.S['th_granny'] = dict(B_, main=(58, 96, 160), sec=(250, 240, 214), accent=(180, 206, 240), top='apron', shape='bell', build=1.14, tall=1.0, legs_k=.74, shoe_col=(214, 70, 60), hair='bun', hair_col=(228, 224, 234), glasses=True, brow_col=(150, 146, 156), blush=True)
RS.S['th_axe'] = dict(B_, main=(206, 56, 44), sec=(52, 74, 118), top='overalls', accent=(240, 200, 90), shape='egg', build=1.42, tall=1.14, legs_k=.80, shoe_col=(110, 68, 42), hat='beanie', hat_col=(236, 170, 50), hair='tufts', hair_col=(140, 70, 34), mustache='curly', must_col=(140, 70, 34))
_boss = dict(B_, main=(66, 70, 92), sec=(244, 240, 232), top='suit', shape='tube', build=.74, tall=1.12, legs_k=1.2, shoe_col=(40, 34, 40), hat='bowler', hat_col=(52, 46, 58), mustache=True, must_col=(52, 40, 36))
GX, GY, AX, AY = -.80, -.30, .98, -.45; CX, CY, HW, HD, HH = .35, 6.6, 5.0, 4.2, 2.9; YF = CY - HD / 2                               # house: centre, width, depth, wall height


def hz(x, y): return .06 * math.sin(x * .9 + .4) * math.sin(y * .7) * min(1, max(abs(x - .3) / 4, max(0, y - 9) / 4)) - .02 * (y < 9) + .035 * max(0, y - 14) * (1 + .3 * math.sin(x * .13 + 1))
def limb(name, pts, r0, r1, m, ribs=9, rd=.07, n=26):
    pts = [V(p) for p in pts]; out = []
    for i in range(n + 1):                                                                     # smooth curve through the points
        t = i / n * (len(pts) - 1); k = min(len(pts) - 2, int(t)); u = t - k; a, b, c, d = pts[max(0, k - 1)], pts[k], pts[k + 1], pts[min(len(pts) - 1, k + 2)]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return sweep(name, out, lambda t: r0 + (r1 - r0) * t ** .8, m, 22, ribs, rd)


def scene(sc):
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats']()
    mw = BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1); W.grid('gr', -70, 70, -9, 120, 150, 150, hz, mw); path_m = BS.tex_mat('verge', 'noise', (.3, .2, .1), (.5, .36, .2), scale=10)
    W.path([(CX, YF - .2), (CX + .15, 2.6), (.55, 1.0), (.35, -1.2), (-.1, -4), (-.5, -8)], -.62, .62, .012, path_m)
    # ---- the house, old mustard paint
    lit = flat('winw', (.95, .70, .36), .2); tr = paint_('trim7', (.80, .76, .66)); roof = P('rr', 'clay_roof_tiles_02', 1.2, (.92, .46, .34), 1.1)
    cottage(CX, CY, HW, HD, HH, W.paint('wh', (.90, .56, .13)), roof, tr, W.paint('sh', (.10, .42, .44)), W.paint('dr', (.66, .12, .09)), lit); rh = HW * .42
    # ---- the giant tree: trunk bursts through the roof, thick roots push out of the walls
    bk = P('bk7', 'bark_brown_02', 1.5, (.95, .80, .66), 1.6); tx, ty = CX + .10, CY - 1.0; bx = CX - 1.30; by = YF + 1.14
    limb('trunk', [(bx - .05, by, 1.2), (bx, by, 3.2), (bx + .28, by, 4.7), (tx - .15, ty, 6.5), (tx + .05, ty, 8.2)], 1.05, .58, bk, 11, .09)
    ends = []
    for a, z0, l, up, r in ((200, 5.0, 3.5, 2.0, .42), (-15, 5.3, 3.4, 2.1, .40), (250, 5.9, 2.4, 1.9, .30), (300, 6.2, 2.5, 2.1, .30), (155, 6.4, 3.0, 2.2, .32), (35, 6.6, 3.0, 2.3, .30), (90, 6.9, 2.4, 2.3, .28), (225, 7.2, 2.3, 2.4, .26), (330, 7.3, 2.2, 2.6, .26)):
        d = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); s = V((bx + .30 + (tx - bx - .30) * min(1, max(0, (z0 - 4.7) / 1.9)), ty, z0)); e = s + d * l + V((0, 0, up)); limb('br', [s, s + d * l * .30 + V((0, 0, up * .22)), s + d * l * .68 + V((0, 0, up * .50)), e], r, r * .28, bk, 7, .06, 18); ends.append((e, 1.0)); n_ = V((-d.y, d.x, 0))
        for sg in S1: f = s + d * l * .62 + V((0, 0, up * .48)); g = f + n_ * sg * 1.05 + d * .35 + V((0, 0, .75)); limb('br2', [f, f.lerp(g, .5) + V((0, 0, .10)), g], r * .42, r * .13, bk, 5, .05, 10); ends.append((g, .8))
    heaps = [(tuple(e), r_ * q.uniform(1.0, 1.25)) for e, r_ in ends] + [((tx + x, ty + y, z), r_) for x, y, z, r_ in ((0, 0, 9.9, 1.5), (-1.7, -.3, 9.4, 1.35), (1.8, -.2, 9.5, 1.35), (0, -1.6, 9.2, 1.2), (-3.4, 0, 8.0, 1.2), (3.6, .1, 8.2, 1.2), (.3, .6, 11.0, 1.3), (-1.2, -1.7, 8.5, .9), (1.6, -1.6, 8.6, .95))]
    Q.crown(mesh, heaps + [(c, r_ * .62) for c, r_ in heaps], 640, .215, M['g'][1:] and M['g'], None, 21)
    for i in range(40):                                                                        # broken shingles and boards standing up round the trunk
        a = i / 40 * 6.283; x = bx + .08 + 1.16 * math.cos(a); y = by + 1.10 * math.sin(a); z = HH + rh * (1 - abs(x - CX) / (HW / 2)) + .16; o = box((x, max(y, YF - .12), z + .08), (.32 * q.uniform(.7, 1.3), .05, .46 * q.uniform(.7, 1.3)), roof if i % 3 else tr); o.rotation_euler = (q.uniform(-.75, -.25), q.uniform(-.5, .5), a - 1.571)
    for x0, z0, pts, r in ((-1.62, .46, [(-1.95, -.42, .30), (-2.4, -1.0, .10), (-3.2, -1.6, .02), (-4.1, -1.9, -.10)], .36), (-.98, .34, [(-1.10, -.55, .30), (-1.25, -1.25, .06), (-1.75, -2.2, -.02), (-2.0, -3.0, -.12)], .27), (1.02, .36, [(1.18, -.50, .36), (1.45, -1.2, .08), (2.1, -1.9, .0), (2.9, -2.2, -.10)], .30), (1.75, .46, [(2.15, -.40, .32), (2.7, -.85, .14), (3.6, -1.15, .02), (4.6, -1.2, -.10)], .34)):
        limb('root', [(CX + x0, YF + .35, z0 + .22), (CX + x0 * 1.02, YF - .10, z0)] + [(CX + x, YF + y, z) for x, y, z in pts], r, r * .30, bk, 7, .09, 26)
        for k in range(6): a = k * 1.05; o = box((CX + x0 + .34 * math.cos(a) * r / .22, YF - .06, z0 + .06 + .30 * math.sin(a) * r / .22), (.26, .035, .10), W.paint('wb%.1f' % x0, (.90, .56, .13)) if k % 2 else tr); o.rotation_euler = (q.uniform(-.5, .1), a + q.uniform(-.3, .3), 0)
    # rope swing, bird houses, washing line, flower pots
    rp = flat('rope', (.52, .38, .22), .9); wd = P('swg', 'wood_planks', .6, (.62, .42, .26), 1.0); sx, sy = 3.95, 4.3; [sweep('rp', [(sx + s * .30, sy, .62), (sx + s * .28, sy + .5, 7.6)], .020, rp, 8) for s in S1]; box((sx, sy, .60), (.78, .26, .05), wd)
    for x, y, z, c in ((-.62, 4.42, 5.35, (.70, .13, .10)), (.30, 4.72, 6.55, (.12, .42, .52))): m = W.paint('bhs%.0f' % z, c); box((x, y, z), (.36, .34, .40), m); [setattr(box((x + s * .13, y, z + .29), (.40, .46, .04), wd).rotation_euler, 'y', s * .72) for s in S1]; o = W.lathe('hole', [(0, 0), (.07, 0)], flat('hol', (.01, .008, .006), 1)); o.location = (x, y - .172, z + .03); o.rotation_euler.x = 1.571; sweep('per', [(x, y - .16, z - .10), (x, y - .27, z - .10)], .012, wd, 6)
    cols = [flat('fp' + n, c, .5) for n, c in (('r', (.80, .04, .05)), ('w', (.92, .88, .82)), ('y', (.95, .62, .04)), ('p', (.88, .24, .44)), ('u', (.40, .14, .62)))]
    for i, (x, y, s_) in enumerate(((-.62, YF - .75, 1.15), (1.33, YF - .8, 1.05), (-2.75, YF - .45, 1.0))): pr = made(lambda: K['tub']((cols[i], cols[(i + 2) % 5]), 30 + i)); dup(pr, [(x + .0, y, 0, 30 * i, s_)])
    pw = [(-5.2, 5.2), (-2.55, 4.9)]; line = lambda t: V((-5.2 + 2.5 * t, 5.2 - .3 * t, 2.12 - .20 * 4 * t * (1 - t))); sweep('wl', [line(i / 20) for i in range(21)], .010, rp, 6); sweep('wp', [(-5.2, 5.2, 0), (-5.2, 5.2, 2.2)], .05, wd, 10)
    for i, (t, w, h_, c) in enumerate(((.16, .46, .62, (.86, .82, .74)), (.38, .40, .50, (.62, .14, .12)), (.60, .48, .66, (.16, .34, .56)), (.82, .36, .44, (.90, .62, .20)))):
        a = line(t); m = flat('cl%d' % i, c, .9); mesh('cloth', [(a.x - w / 2 + w * u / 8, a.y - .05 * math.sin(u * 1.1 + i) * v_ / 5, a.z - h_ * v_ / 5) for v_ in range(6) for u in range(9)], [(r_ * 9 + u, r_ * 9 + u + 1, r_ * 9 + u + 10, r_ * 9 + u + 9) for r_ in range(5) for u in range(8)], m, True)
    # ---- everything else is cut down: stumps with rings, logs, chips, all the way back
    def rings():
        m = BS.tex_mat('ring', 'wave', (.50, .30, .14), (.78, .56, .32), scale=9, bump=.3); nt = m.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_WAVE'); t.wave_type = 'RINGS'; t.rings_direction = 'Z'; t.inputs['Distortion'].default_value = 1.2; return m
    rg = rings(); chip = flat('chip', (.74, .52, .28), .9)
    def stump(): sweep('stp', [(0, 0, -.1), (0, 0, .08), (0, 0, .22), (0, 0, .46)], lambda t: .36 + .20 * max(0, .35 - t), bk, 28, 9, .07); o = W.lathe('top', [(0, 0), (.30, .0), (.345, -.012)], rg, 28); o.location.z = .468
    sp = [(-2.15, -.35, 0, 20, 1.0), (2.55, -1.9, 0, 80, 1.25), (-3.6, 2.2, 0, 140, 1.15), (4.3, 1.5, 0, 200, 1.0), (-1.45, -3.2, 0, 10, .85)]
    for _ in range(150):
        y = q.uniform(8, 62); x = q.uniform(-1, 1) * (6 + y * .75)
        if abs(x - CX) < 3.6 and y < 11 or any((x - a[0]) ** 2 + (y - a[1]) ** 2 < 2.2 for a in sp): continue
        sp.append((x, y, hz(x, y), q.uniform(0, 360), q.uniform(.8, 1.6)))
    dup(made(stump), sp)
    def log(): sweep('lg', [(-1.5, 0, 0), (-.5, 0, .01), (.5, 0, 0), (1.5, 0, .01)], .27, bk, 22, 8, .06); [setattr(W.lathe('le', [(0, 0), (.25, 0)], rg, 24), 'matrix_world', Matrix.Translation((s * 1.503, 0, 0)) @ Matrix.Rotation(1.571, 4, 'Y')) for s in S1]
    L_ = [(8.2 + .3 * j % 2, 11 + .56 * i + .28 * j, .27 + .47 * j, 0, 1.0) for j in range(3) for i in range(4 - j)] + [(-9.0, 13 + .56 * i + .28 * j, .27 + .47 * j + .1, 8, 1.05) for j in range(3) for i in range(4 - j)] + [(-4.3, .55, .24, 62, .8)]; dup(made(log), L_)
    def chips():
        v, f = [], []
        for _ in range(70): c = V((q.gauss(0, .30), q.gauss(0, .26), .015 + .02 * q.random())); a = q.uniform(0, 6.28); l = q.uniform(.02, .06); w = q.uniform(.01, .025); k = len(v); u = V((math.cos(a), math.sin(a), q.uniform(-.4, .4))) * l; n_ = V((-math.sin(a), math.cos(a), 0)) * w; v += [c - u - n_, c + u - n_, c + u + n_, c - u + n_]; f.append((k, k + 1, k + 2, k + 3))
        mesh('chips', v, f, chip)
    dup(made(chips), [(x + .3, y - .4, .02, 40 * i, 1.2) for i, (x, y, *_) in enumerate(sp[:5])] + [(1.75, -1.0, .02, 0, 1.3)])
    pb = [BS.tex_mat('pb%d' % i, 'noise', a, b, scale=14, bump=.5) for i, (a, b) in enumerate((((.20, .15, .11), (.42, .34, .27)), ((.12, .11, .12), (.27, .25, .26)), ((.34, .22, .13), (.52, .38, .24))))]
    for i in range(3): pr = made(lambda: ball((0, 0, .25), 1, pb[i], (1.2, .9, .55), 9)); PQ = []; [PQ.append(((CX + .2 - .11 * max(0, 1.5 - yy)) + sd * q.gauss(.62, .07), yy, .012, q.uniform(0, 360), q.choice((.02, .03, .045, .055, .068)))) for sd in S1 for yy in np.arange(-5.2, 4.2, .11)]; [PQ.append((CX + .2 - .11 * max(0, 1.5 - yy) + q.uniform(-.5, .5), yy, .010, q.uniform(0, 360), q.choice((.010, .014, .02, .028)))) for yy in np.arange(-5.2, 4.2, .05)]; dup(pr, PQ)
    # grass, bushes, sunflowers, young tree line on the hills
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.16, .36, .025), (.27, .42, .05)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 560, .42, .42, .05, .17, s, gm[s % 2])) for s in range(3)]; PL = [[], [], []]
    pathx = lambda y: CX + .2 - .11 * max(0, 1.5 - y) if y < 4.4 else CX
    for y in np.arange(-5.5, 16, .60):
        for x in np.arange(-9, 9.5, .60):
            x_ = x + q.uniform(-.22, .22); y_ = y + q.uniform(-.22, .22)
            if abs(x_ - pathx(y_)) < .70 and y_ < 4.4 or any((x_ - CX - u) ** 2 + (y_ - YF - v_) ** 2 < .16 for u, v_ in ((-2.4, -1.0), (-3.0, -1.5), (-1.25, -1.25), (-1.6, -1.9), (1.45, -1.2), (1.9, -1.7), (2.7, -.85), (3.4, -1.1))) or (abs(x_ - CX) < 2.55 and YF - .25 < y_ < CY + 2.1): continue
            low = any((x_ - u) ** 2 + ((y_ - v_) * .8) ** 2 < .30 for u, v_ in ((GX, GY), (AX, AY), (GX, GY - .55), (AX, AY - .55), (AX + .5, AY - .1))); PL[q.randrange(3)].append((x_, y_, hz(x_, y_) - .02, q.uniform(0, 360), q.uniform(.38, .5) if low else q.uniform(.6, 1.35))); [PL[q.randrange(3)].append((x_ + dx, y_ + dy, -.01, q.uniform(0, 360), q.uniform(.36, .5))) for dx, dy in ((.22, .1), (-.2, .15), (.05, -.22)) if low]
    for p, l in zip(pr, PL): dup(p, l)
    dup(made(K['sunf_']), [(2.75 + .34 * (k % 4) + q.uniform(-.08, .08), YF + .25 + .30 * (k // 4), 0, q.uniform(-14, 14), q.uniform(1.15, 1.6)) for k in range(12)])
    dup(made(K['berry_']), [(-3.35 + .42 * k, YF + .10 - .12 * (k % 2), 0, 60 * k, 1.35) for k in range(4)])
    dup(made(K['tree_']), [(-62 + 6.3 * k + q.uniform(-2, 2), 84 + q.uniform(-4, 8), 2.2, 47 * k, q.uniform(1.2, 1.9)) for k in range(21)])
    hl = BS.tex_mat('hill', 'noise', (.10, .30, .05), (.16, .40, .08), scale=.05); [ball((x, y, -6), r, hl, (1, 1, .26), 48) for x, y, r in ((-80, 190, 80), (30, 225, 95), (120, 200, 80))]
    # ---- people: granny proud with her tea, the lumberjack cannot believe it, the boss tears his hair
    cam = V((-.15, -5.7, 1.30)); D = 1.62 / 2.69; k = 'th_granny'; x, y = GX, GY; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -4; Pr['arms'] = {1: reach(k, Pr, 24, 1, .66, 1.20, .16, .10), -1: [(-.40, .26, .04), (-.24, .56, .10)]}; add(k, 1.62, x, y, .02, 24, Pr, 'happy')
    hx, hy, hz_ = x + .66 * D, y - .10, 1.20 * D + .02; cp = flat('cup', (.92, .90, .86), .15); cb = flat('cupb', (.10, .30, .62), .2); o = W.lathe('cup', [(0, .01), (.045, 0), (.060, .02), (.088, .10), (.092, .13), (.080, .13), (.052, .03), (0, .025)], cp); o.location = (hx, hy, hz_); o = W.lathe('cupr', [(.0885, .092), (.0925, .112)], cb); o.location = (hx, hy, hz_); o = W.lathe('sau', [(0, 0), (.10, .008), (.135, .030), (.13, .034), (0, .012)], cp); o.location = (hx, hy, hz_ - .015); o = W.lathe('tea', [(0, .115), (.083, .115)], flat('tea', (.30, .10, .02), .1)); o.location = (hx, hy, hz_)
    sweep('cuh', [(hx + .085, hy, hz_ + .11), (hx + .135, hy, hz_ + .10), (hx + .13, hy, hz_ + .055), (hx + .072, hy, hz_ + .04)], .010, cp, 8); W.acard(N.steam_png(), (hx, hy, hz_ + .12), .24, .52, cam, .9)
    k = 'th_axe'; D = 1.86 / 2.69; x, y = AX, AY; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 5; Pr['hip_dy'] = .04; Pr['arms'] = {-1: reach(k, Pr, 336, -1, .82, .98, .12, .14), 1: [(.50, .02, .06), (.74, -.46, .10)]}; Pr['legs'] = {s: [(s * .10, .47, .06), (s * .12, .96, 0)] for s in S1}; add(k, 1.86, x, y, .02, 336, Pr, 'wowbig')
    ax, ay = x + .82 * D, y - .10; a, b = V((ax + .06, ay, .06)), V((ax - .015, ay, 1.02)); sweep('axh', [a, a.lerp(b, .5) + V((.012, 0, 0)), b], .021, P('axw', 'wood_planks', .4, (.90, .62, .36), .6), 12); st = flat('axs', (.62, .64, .68), .22, metal=.9); rd = flat('axr', (.62, .05, .04), .35)
    c = a.lerp(b, .10); mesh('axb', [c + V(p) for p in ((-.05, -.03, .075), (.06, -.03, .07), (.20, -.004, .15), (.20, -.004, -.12), (.06, -.03, -.05), (-.05, -.03, -.055), (-.05, .03, .075), (.06, .03, .07), (.20, .004, .15), (.20, .004, -.12), (.06, .03, -.05), (-.05, .03, -.055))], [(0, 5, 4, 1), (1, 4, 3, 2), (6, 7, 10, 11), (7, 8, 9, 10), (0, 1, 7, 6), (1, 2, 8, 7), (5, 11, 10, 4), (4, 10, 9, 3), (0, 6, 11, 5), (2, 3, 9, 8)], st); box((c.x + .005, c.y, c.z + .01), (.115, .066, .132), rd)
    E['wowbig'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-1.0)
    bpy.context.view_layer.update(); Q.finish(sc)
    shoot(sc, cam, V((.18, 6.0, 3.62)), 22.5, -1.0, 6.4, 9.0)


def paint_(n, c): return W.paint(n, c)
if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

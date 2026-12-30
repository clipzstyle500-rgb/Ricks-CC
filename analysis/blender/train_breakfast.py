#!/usr/bin/env python3
"""New story picture: a man eats breakfast on the railway and a giant steam train has to stop - the bridge behind him is gone, he saves them all.
python train_breakfast.py OUT.png [--scale 50] [--samples 24]
Locomotive: "4-6-0 Baldwin Steam Locomotive" by Geoffrey The Purple Engine (Sketchfab f69c8612ec114a75834d5cac3d8fdb16, CC Attribution), letters painted over."""
import sys, os
A0 = sys.argv[1:]; sys.argv = ['x', 'hook'] + A0
import wifi_road as W, wifi_town as TW, wifi_real as Q
from wifi_road import *
class _A: pass
Q.install(W, TW, _A); K = Q.K; P = W.P; made = W.made; dup = W.dup_now; q = random.Random(17); B_ = dict(bendy=True)
RS.S['tb_man'] = dict(B_, main=(248, 206, 92), sec=(60, 120, 110), accent=(250, 240, 214), top='sweater', shape='egg', build=1.34, tall=1.0, legs_k=.80, shoe_col=(196, 70, 60), hat='flatcap', hat_col=(66, 128, 118), hair='tufts', hair_col=(236, 236, 240), mustache='curly', must_col=(236, 236, 240), brow_col=(150, 150, 158), blush=True)
RS.S['tb_driver'] = dict(B_, main=(196, 214, 232), sec=(44, 62, 112), top='overalls', accent=(220, 60, 50), shape='tube', build=.76, tall=1.14, legs_k=1.2, shoe_col=(60, 44, 40), hat='cap', hat_col=(44, 62, 112), hair='tufts', hair_col=(56, 40, 36), mustache=True, must_col=(56, 40, 36))
RS.S['tb_guard'] = dict(B_, main=(40, 88, 74), accent=(244, 204, 90), top='uniform', shape='bell', build=1.16, tall=1.04, legs_k=.92, shoe_col=(40, 34, 40), hat='peaked', hat_col=(40, 88, 74), hair='tufts', hair_col=(186, 92, 40))
EDGE = -1.55; TZ = .30; GA = .62; MZ = .17                                                    # cliff edge, top of the rails, half gauge, top of the ballast between the sleepers


def edge(x): return EDGE + .22 * math.sin(x * 1.7 + 1) + .13 * math.sin(x * 4.1) + .06 * abs(x) ** 1.2
def hz(x, y): s = max(0, abs(x) - 2.0); return -.55 * min(1, s / 1.6) ** 1.3 + .10 * math.sin(x * .5 + 1) * math.sin(y * .33) * min(1, s / 3) + .05 * max(0, y - 22) * min(1, s / 6)
def strip(name, pts, w, h, m):
    """Bar with a square section along a path (rails, bent boards); w across, h up."""
    pts = [V(p) for p in pts]; v, f = [], []
    for i, p in enumerate(pts):
        d = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); a = d.cross(V((0, 0, 1))); a = a.normalized() if a.length > .05 else V((1, 0, 0)); b = a.cross(d); v += [p + a * sx * w / 2 + b * sy * h / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(pts) - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(len(v) - 4 + j for j in range(4))]; return mesh(name, v, f, m)
def puff_png(seed, n=34, sz=640, tone=1.0, op=246):
    """Painted steam cloud: heap of soft balls, light from the upper left, blue grey below, torn soft edge."""
    rs = np.random.RandomState(seed); y, x = np.mgrid[0:sz, 0:sz].astype(np.float32) / sz; nz = sum(cv2.resize(rs.rand(k, k).astype(np.float32), (sz, sz), interpolation=cv2.INTER_CUBIC) * a for k, a in ((7, .5), (15, .3), (34, .2))) - .5; x2, y2 = x + nz * .10, y + np.roll(nz, 90, 0) * .10; hgt = np.zeros((sz, sz), np.float32)
    for _ in range(n): a = rs.uniform(0, 6.28); d = rs.uniform(0, .27); cx, cy, r = .5 + d * math.cos(a), .52 + d * .8 * math.sin(a), rs.uniform(.07, .17); hgt = np.maximum(hgt, np.sqrt(np.clip(1 - ((x2 - cx) ** 2 + (y2 - cy) ** 2) / r ** 2, 0, 1)) * r * 5 + .15 * (1 - d))  if False else np.maximum(hgt, np.clip(1 - ((x2 - cx) ** 2 + (y2 - cy) ** 2) / r ** 2, 0, 1) ** .5 * r * 5)
    hb = cv2.GaussianBlur(hgt, (0, 0), 5); gx = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=5) * 1.2; gy = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=5) * 1.2; l = np.clip(.62 - .16 * (gx * -1) * -1 - .20 * gy * -1 + .0 - .55 * (y - .5), 0, 1); l = .5 * np.round(l * 5) / 5 + .5 * l; l = cv2.GaussianBlur(l, (0, 0), 3)[..., None]
    lo, hi = np.array([176, 160, 150], np.float32), np.array([236, 246, 255], np.float32); al = cv2.GaussianBlur(np.clip(hgt * 2.4, 0, 1), (0, 0), 5); al = np.clip((al - .12) / .7, 0, 1); im = np.dstack([(lo + (hi - lo) * l) * tone, al * op]).clip(0, 255).astype(np.uint8); p = os.path.join(T.OUT, f'puff{seed}_{int(tone * 100)}_{op}.png'); cv2.imwrite(p, im); return p


def scene(sc):
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats'](); cam = V((-1.05, -5.7, 2.45))
    # ---- ground with a broken edge, rock face below
    mw = BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1); xs = np.concatenate([np.linspace(-70, -7, 40), np.linspace(-6.8, 6.8, 90), np.linspace(7, 70, 40)]); ys = np.concatenate([[0], np.linspace(.05, 6, 50), np.linspace(6.5, 125, 90)]); n = len(xs); v = [(x, edge(x) + y, hz(x, edge(x) + y) - .05 * (y == 0)) for y in ys for x in xs]; mesh('gr', v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)], mw, True)
    rk = P('rock7', 'rock_face_03', 3.2, (.95, .78, .62), 1.4); ds = np.linspace(0, 11, 70); xs = np.linspace(-13, 13, 170); n = len(xs)
    def rock(x, d): u = min(1, d / .5); return edge(x) + .02 - u * .10 - .30 * d ** .8 * (.35 + .25 * math.sin(x * .8 + 2)) - u * (.26 * abs(math.sin(x * 1.3 + math.sin(d * 1.1))) + .12 * math.sin(x * 3.7 + d * 2.3) + .10 * math.sin(d * 5 + x * .8))
    mesh('rock', [(x, rock(x, d), hz(x, edge(x)) - d) for d in ds for x in xs], [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(len(ds) - 1) for i in range(n - 1)], rk, True)
    soil = BS.tex_mat('verge', 'noise', (.3, .2, .1), (.5, .36, .2), scale=10); bed = [(-2.45, -.16), (-1.45, .12), (1.45, .12), (2.45, -.16)]; ye = np.concatenate([[-.02, 0], np.linspace(.1, 120, 58)]); mesh('bed', [(x, edge(x) - .05 + y, z - .45 * (y < 0)) for y in ye for x, z in bed], [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(59) for i in range(3)], soil)
    # ---- track: sleepers, rails, ballast stones; the end hangs over the edge, twisted
    slp = P('slp', 'wood_planks', .8, (.42, .30, .22), 1.3); rl = BS.tex_mat('rail7', 'noise', (.16, .08, .05), (.34, .21, .15), scale=20, bump=.3); top = flat('railt', (.62, .60, .60), .25, metal=.9)
    for k in range(95): y = EDGE + .55 + .58 * k; o = box((q.uniform(-.04, .04), y, .115), (2.25, .24, .16), slp); o.rotation_euler.z = q.uniform(-.03, .03)
    y0 = EDGE + .15
    for s, side, dn in ((-1, -.30, .75), (1, .22, .45)):
        end = [(s * GA + side * t ** 2, y0 - (1.25 if s < 0 else .95) * t + .20 * t * t, TZ - .07 - dn * t ** 1.8 + .10 * math.sin(t * 7) * t) for t in np.linspace(0, 1, 22)]; path_ = [(s * GA, 60, TZ - .07), (s * GA, y0 + .05, TZ - .07)] + end; strip('rail', path_, .055, .14, rl); strip('railtop', [(a, b, c + .072) for a, b, c in path_], .062, .012, top)
        if s < 0: L_ = end
        else: R_ = end
    for t, tw, dx in ((7, .10, .0), (15, -.35, -.16)): a, b = V(L_[t]), V(R_[t]); c = (a + b) / 2 + V((dx, 0, -.13)); d = (b - a).normalized(); o = box((0, 0, 0), (2.0, .22, .15), slp); sc_ = o.scale.copy(); o.matrix_world = Matrix.Translation(c) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(tw, 4, 'X') @ Matrix.Diagonal((*sc_, 1))
    sm = [BS.tex_mat('st%d' % i, 'noise', a, b, scale=14, bump=.5) for i, (a, b) in enumerate((((.20, .15, .11), (.42, .34, .27)), ((.12, .11, .12), (.27, .25, .26)), ((.34, .22, .13), (.52, .38, .24))))]
    def stones(seed):
        q = random.Random(seed)
        for m in sm:
            v, f = [], []
            for _ in range(75):
                r = q.choice((.022, .03, .04, .05)) * q.uniform(.8, 1.25); c = V((q.uniform(-.40, .40), q.uniform(-.40, .40), r * .3)); k = len(v); sx, sy, sz = q.uniform(.8, 1.3), q.uniform(.8, 1.3), q.uniform(.6, .95); n = 6
                v += [c + V((0, 0, r * sz))] + [c + V((r * sx * math.cos(a) * w, r * sy * math.sin(a) * w, r * h * sz)) for h, w in ((.62, .72), (-.1, 1.05)) for a in (6.283 * j / n + q.uniform(-.25, .25) for j in range(n))]; f += [(k, k + 1 + j, k + 1 + (j + 1) % n) for j in range(n)] + [(k + 1 + j, k + 1 + n + j, k + 1 + n + (j + 1) % n, k + 1 + (j + 1) % n) for j in range(n)]
            mesh('stn', v, f, m)
    PL = [[], []]
    for y in np.arange(EDGE + .22, 26, .50):
        for x in np.arange(-2.2, 2.25, .46): PL[q.randrange(2)].append((x + q.uniform(-.1, .1), y + edge(x) - EDGE * 1, .11 if abs(x) < 1.35 else .11 - (abs(x) - 1.35) * .32, q.uniform(0, 360), 1.0))
    for s, pl in zip((1, 2), PL): dup(made(lambda: stones(s)), pl)
    dup(made(lambda: ball((0, 0, 0), 1, sm[0], (1.1, .8, .8), 7)), [(q.uniform(-1.6, 1.6), EDGE - q.uniform(.3, 1.2), -q.uniform(.4, 3.2), q.uniform(0, 360), q.uniform(.03, .10)) for _ in range(9)])      # stones still falling
    # ---- the red steam train
    b0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, 'f69c8612ec114a75834d5cac3d8fdb16', 'model.glb')); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in b0]; sL = .072; NOSE = 2.35; root = bpy.data.objects.new('loco', None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None: mw = o.matrix_world.copy(); o.parent = root; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    root.matrix_world = Matrix.Translation((0, NOSE + 185.6 * sL, TZ + 9.8 * sL)) @ Matrix.Scale(sL, 4); red = W.paint('coach', (.80, .10, .08)); cr = flat('cream', (.86, .78, .60), .5); dk = flat('cdk', (.05, .045, .05), .5); gl = flat('winw', (.95, .7, .36), .2)
    yl = NOSE + 185.6 * sL
    for s in S1: box((s * 1.24, yl + 1.65 - .1, 2.35), (.03, 3.1, 1.15), red)                  # plain boards over the letters on the tender
    for c in range(3):                                                                          # three coaches
        y = yl + 4.2 + 8.6 * c + 4.0; box((0, y, 2.35), (2.5, 8.2, 2.3), red); box((0, y, 1.10), (2.3, 8.2, .3), dk); box((0, y, 2.10), (2.54, 8.2, .10), cr); o = lathe('rf', [(1.36, -4.2), (1.36, 4.2)], dk, 32); o.location = (0, y, 3.25); o.rotation_euler.x = 1.571; o.scale = (1, .42, 1)
        for j in range(7): [box((s * 1.255, y - 3.5 + 1.17 * j, 2.75), (.03, .72, .80), cr if m_ else gl) if m_ == 0 else box((s * 1.25, y - 3.5 + 1.17 * j, 2.75), (.03, .86, .94), cr) for s in S1 for m_ in (1, 0)]
    hl = lathe('hlg', [(0, 0), (.17, 0), (.20, .02), (.20, -.02)], flat('hlm', (1, .86, .55), .2, emit=3.0), 24)
    hl.location = (0, 0, -50)
    # smoke and steam
    for i, (x, y, z, s) in enumerate(((-.02, 4.05, 4.92, .80), (.14, 4.4, 5.42, 1.2), (.36, 4.75, 5.95, 1.5), (.62, 5.1, 6.45, 1.8), (1.25, 6.0, 7.2, 2.4), (2.2, 7.2, 8.2, 3.2), (3.6, 9.0, 9.5, 4.3))): W.acard(puff_png(i % 5 + 1, tone=.62 + .03 * i), (x, y, z - s / 2), s, s, cam, 1.0)
    # ---- breakfast table on the rails
    wd = P('tbw', 'wood_planks', .6, (.80, .52, .30), 1.0); tx, ty, th = -.42, .10, TZ + .74; cw = [flat('chk%d' % i, c, .85) for i, c in enumerate(((.90, .87, .80), (.72, .05, .05), (.80, .45, .42)))]; N_ = 12; R_t = .50
    v = [(tx - R_t + 2 * R_t * i / N_, ty - R_t + 2 * R_t * j / N_, th) for j in range(N_ + 1) for i in range(N_ + 1)]
    for c in range(3): mesh('clo', v, [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(N_) for i in range(N_) if (0 if (i + j) % 2 == 0 and i % 2 == 0 else 1 if i % 2 and j % 2 else 2) == c], cw[c])
    for (x0, y0_), (x1, y1_) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1))):       # hanging cloth with soft folds
        v2 = []; H_ = 3
        for j in range(H_ + 1):
            for i in range(N_ + 1): t = i / N_; w = .025 * math.sin(t * 17) * j / H_; nx, ny = (y1_ - y0_) / 2, -(x1 - x0) / 2; v2.append((tx + R_t * (x0 + (x1 - x0) * t) + nx * (w + .012 * j), ty + R_t * (y0_ + (y1_ - y0_) * t) + ny * (w + .012 * j), th - .083 * j))
        for c in range(3): mesh('clh', v2, [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(H_) for i in range(N_) if (0 if (i + j) % 2 and i % 2 == 0 else 1 if i % 2 and j % 2 == 0 else 2) == c], cw[c])
    [box((tx + a * .42, ty + b * .42, (th - .02 + MZ) / 2), (.05, .05, th - .02 - MZ), wd) for a in S1 for b in S1]
    ch = flat('china', (.92, .90, .86), .12); bl = flat('chb', (.08, .26, .58), .2); g_ = lambda n, pf, m, x, y, z=0, k=1.0: setattr(lathe(n, [(r * k, h * k) for r, h in pf], m, 28), 'location', (tx + x, ty + y, th + z))
    g_('pot', [(0, 0), (.06, 0), (.10, .05), (.105, .10), (.07, .165), (.03, .18), (.035, .195), (0, .21)], bl, -.26, .12, 0, 1.25); sweep('spt', [(tx - .15, ty + .12, th + .09), (tx - .07, ty + .11, th + .14), (tx - .04, ty + .10, th + .21)], .017, bl, 10); sweep('hnd', [(tx - .38, ty + .12, th + .19), (tx - .47, ty + .12, th + .17), (tx - .46, ty + .12, th + .08), (tx - .37, ty + .12, th + .06)], .012, bl, 8)
    g_('plt', [(0, .006), (.10, .008), (.155, .028), (.15, .032), (0, .014)], ch, .10, -.18); ball((tx + .07, ty - .19, th + .020), .075, ch, (1.2, 1, .12), 20); ball((tx + .07, ty - .19, th + .032), .030, flat('yolk', (.95, .52, .03), .2), (1, 1, .7), 16); sweep('saus', [(tx + .13, ty - .24, th + .035), (tx + .18, ty - .19, th + .035), (tx + .185, ty - .12, th + .035)], .020, flat('sau', (.42, .13, .05), .35), 12)
    tst = BS.tex_mat('tst', 'noise', (.62, .34, .12), (.86, .58, .28), scale=30, bump=.4); [setattr(box((tx - .22 + .05 * i, ty - .24, th + .06), (.022, .13, .12), tst).rotation_euler, 'y', .12 * i - .1) for i in range(3)]; ball((tx - .30, ty - .06, th + .035), .035, flat('jam', (.55, .02, .03), .1), (1, 1, 1), 14); g_('vase', [(0, 0), (.035, 0), (.045, .05), (.02, .10), (.026, .13)], ch, -.02, .30)
    v, f = [], []; K['petals'](v, f, V((tx - .02, ty + .28, th + .30)), V((0, -1, .3)), .07, 9, .05, q); mesh('flw', v, f, Q.leafmat('fwp', (.85, .30, .42), .2, .3)); ball((tx - .02, ty + .27, th + .30), .022, flat('fwc', (.9, .6, .05), .6), seg=10); sweep('fst', [(tx - .02, ty + .30, th + .10), (tx - .02, ty + .29, th + .29)], .006, flat('fsg', (.10, .32, .05), .7), 6)
    # ---- people
    k = 'tb_man'; D = 1.70 / 2.69; hx_, hy_ = .60, .10; T.DM[k] = D; B5.SPEC[k] = k; seat = .46; hip = .80 - seat / D; ft = 1 - hip / .80; Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = hip; Pr['lean_side'] = -3; Pr['legs'] = {1: [(.16, .26, .10), (.16, ft, .10)], -1: [(-.26, .25, .10), (-.27, ft, .10)]}; cu = (-.56, 1.36); Pr['arms'] = {-1: reach(k, Pr, 12, -1, cu[0], cu[1], .22, .10), 1: [(.44, .24, .06), (.34, .50, .16)]}; add(k, 1.70, hx_, hy_, MZ + .03, 12, Pr, 'calm')
    cw_ = P('chr', 'wood_planks', .5, (.50, .26, .13), 1.0); [box((hx_ + a * .23, hy_ + .22 + b * .18, MZ + .23), (.05, .05, .50), cw_) for a in S1 for b in S1]; box((hx_, hy_ + .22, MZ + .47), (.54, .44, .05), cw_); [box((hx_ + a * .24, hy_ + .42, MZ + .78), (.05, .05, .66), cw_) for a in S1]; [box((hx_, hy_ + .42, MZ + z), (.46, .03, .08), cw_) for z in (.74, .92, 1.08)]
    cx_, cy_, cz = hx_ + cu[0] * D, hy_ - .11, MZ + .03 + cu[1] * D; o = lathe('cup', [(0, .01), (.045, 0), (.060, .02), (.082, .09), (.085, .115), (.074, .115), (.050, .03), (0, .025)], ch); o.location = (cx_ - .02, cy_, cz - .03); o = lathe('cr_', [(.0815, .078), (.0855, .098)], bl); o.location = (cx_ - .02, cy_, cz - .03); sweep('cuh', [(cx_ + .06, cy_, cz + .065), (cx_ + .105, cy_, cz + .05), (cx_ + .10, cy_, cz + .01), (cx_ + .045, cy_, cz)], .010, ch, 8); W.acard(N.steam_png(), (cx_ - .02, cy_ + .02, cz + .09), .20, .40, cam, .9)
    k = 'tb_driver'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 7; Pr['hip_dy'] = .05; Pr['arms'] = {s: [(s * .50, -.22, .04), (s * .37, -.68, .06)] for s in S1}; Pr['legs'] = {s: [(s * .10, .47, .06), (s * .12, .95, 0)] for s in S1}; add(k, 1.82, -2.02, .95, -.02, 24, Pr, 'panic')
    k = 'tb_guard'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -5; Pr['hip_dy'] = .04; Pr['arms'] = {-1: [(-.50, -.02, .06), (-.40, -.52, .10)], 1: [(.44, .16, .06), (.24, .42, .12)]}; Pr['legs'] = {s: [(s * .10, .47, .06), (s * .12, .96, 0)] for s in S1}; add(k, 1.72, 2.12, 1.05, -.02, 332, Pr, 'angry')
    E['panic'] = dict(E['shocked']); E['calm'] = dict(E['happy'], mouth='smile')
    # ---- grass, bushes, trees, telegraph poles with wires, hills
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.16, .36, .025), (.27, .42, .05)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 560, .42, .42, .06, .21, s, gm[s % 2])) for s in range(3)]; PG = [[], [], []]
    for y in np.arange(0, 22, .56):
        for x in np.arange(-13, 13.1, .58):
            x_ = x + q.uniform(-.2, .2); y_ = edge(x_) + .22 + y + q.uniform(-.15, .15)
            if abs(x_) < 1.92 or abs(x_) > 3.5 + .75 * (y_ + 7): continue
            if (x_ + 2.02) ** 2 + (y_ - .8) ** 2 < .5 or (x_ - 2.12) ** 2 + (y_ - .9) ** 2 < .5: s_ = .45
            else: s_ = q.uniform(.7, 1.5)
            PG[q.randrange(3)].append((x_, y_, hz(x_, y_) - .02, q.uniform(0, 360), s_))
    for y in np.arange(20, 62, 1.5):
        for x in np.arange(-34, 34, 1.4):
            if abs(x) > 2.6 and abs(x) < 6 + .5 * y: x_ = x + q.uniform(-.6, .6); y_ = y + q.uniform(-.6, .6); PG[q.randrange(3)].append((x_, y_, hz(x_, y_) - .02, q.uniform(0, 360), q.uniform(2.2, 3.0)))
    for p, l in zip(pr, PG): dup(p, l)
    dup(made(K['tree_']), [(-7.2, 9.5, -.5, 30, 1.35), (7.6, 11, -.5, 130, 1.45), (-11, 17, -.4, 220, 1.6), (11.5, 19, -.4, 300, 1.7), (-9, 27, 0, 80, 1.6)] + [(sd * q.uniform(8, 48), q.uniform(34, 95), 1.5, 47 * i, q.uniform(1.3, 2.1)) for i in range(44) for sd in (S1[i % 2],)])
    pol = P('pol', 'wood_planks', .8, (.46, .32, .22), 1.2); cer = flat('cer', (.80, .84, .80), .15); PY = [4.2 + 9 * i for i in range(9)]; xp = -4.2
    for y in PY: sweep('pl', [(xp, y, -.8), (xp, y, 6.4)], .10, pol, 10); box((xp, y, 5.95), (1.6, .10, .12), pol); box((xp, y, 5.45), (1.2, .10, .12), pol); [lathe('ins', [(.045, 0), (.05, .06), (.03, .10), (0, .12)], cer, 10).__setattr__('location', (xp + a, y, z + .06)) for a, z in ((-.7, 5.95), (.7, 5.95), (-.5, 5.45), (.5, 5.45))]
    wr = flat('wire', (.03, .03, .035), .5)
    for a, z in ((-.7, 6.15), (.7, 6.15), (-.5, 5.65), (.5, 5.65)):
        for y0_, y1_ in zip([-8] + PY, PY): sweep('wi', [(xp + a, y0_ + (y1_ - y0_) * t / 12, z - .45 * 4 * (t / 12) * (1 - t / 12)) for t in range(13)], .012, wr, 5, cap=False)
    h_ = BS.tex_mat('hill', 'noise', (.10, .30, .05), (.16, .40, .08), scale=.05); [ball((x, y, -4), r, h_, (1, 1, .34), 48) for x, y, r in ((-95, 190, 80), (40, 250, 95), (120, 200, 85))]
    bpy.context.view_layer.update(); Q.finish(sc); shoot(sc, cam, V((.06, 1.5, 1.50)), 24, -2.0, 6.1, 9.0)


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

#!/usr/bin/env python3
"""Little sister bodyguard (long video, 16:9), look picture: he rests on the softest "rock" of the zoo; Mia keeps the lion quiet; the zookeeper comes round the corner.
python lion_rock.py OUT.png [--scale 50] [--samples 24]        (first: scripts/fetch_models.py 2c724cd1629641389f58eaffce7e8a37 9d27c353c65e46409d29170449925b8f, scripts/fetch_textures.py ...)
Models (Sketchfab, CC Attribution): "Black-Maned Male Lion - Rigged & Animated" by Animal Animator, "Collection with 17 Animals" by Jungle Jim. Textures: Poly Haven (CC0)."""
from zebra_farm import *
import zebra_farm as ZF, lion_pose as LP
from mathutils import noise
q = random.Random(7); S_['zoo'] = '9d27c353c65e46409d29170449925b8f'
RS.S['lr_boy'] = dict(B_, main=(206, 58, 66), sec=(250, 240, 222), accent=(250, 240, 222), top='jacket_zip', shape='tube', build=.86, tall=1.0, legs_k=.92, shoe_col=(250, 240, 222), hair='spiky', hair_col=(122, 66, 34), brow_col=(92, 48, 26), blush=True)
RS.S['lr_mia'] = dict(B_, main=(250, 200, 44), top='raincoat', shape='bell', build=1.0, tall=.80, legs_k=.50, shoe_col=(214, 64, 58), hat='beanie', hat_col=(226, 84, 120), pompom=True, hair='cowlick', hair_col=(150, 80, 40), brow_col=(110, 58, 30), blush=True)
RS.S['lr_keeper'] = dict(B_, main=(150, 160, 92), top='khaki', accent=(240, 200, 90), shape='egg', build=1.2, tall=1.06, legs_k=.86, shoe_col=(104, 66, 40), hat='bucket', hat_col=(196, 166, 104), hair='tufts', hair_col=(196, 96, 44), mustache=True, must_col=(196, 96, 44), brow_col=(150, 70, 34))
E['bliss'] = dict(E['closed'], mouth='smile'); E['shh'] = dict(E['shocked'], mouth='o', brow=.03, tilt=-.9, pupil=(.7, .1)); E['lr_jaw'] = dict(E['shocked'], mouth='o', mouth_s=2.1, brow=.085, tilt=-1., sweat=True, pupil=(-.8, .2))
CAM = V((0, -6.2, 1.55)); LK = 1.28; LX, LY, LR = .10, .55, -62                                      # lion: scale, place, turn


def gz(x, y): return 2.1 * ss(4.2, 13, y) + 2.6 * ss(16, 60, y) + .02 * math.sin(x * 1.3) * math.sin(y * 1.1)
def rock(x, y, z, s, sc3, m, sd):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; o.data.materials.append(m); d = V((sd * 3.1, sd, sd * 7))
    for v in o.data.vertices: p = v.co.copy(); c = noise.cell(p * 1.5 + d); v.co = p * (1 + .26 * noise.noise(p * .9 + d) + .16 * noise.ridged_multi_fractal(p * 1.5 + d, 1, 2, 5, 1, 2) * .5 - .30 * noise.voronoi(p * 1.6 + d)[0][0] + .03 * noise.noise(p * 9))
    o.location = (x, y, z); o.scale = [s * k for k in sc3]; o.rotation_euler.z = sd; bpy.ops.object.shade_smooth(); return o
def on(p, y):                                                                       # the point on the plane y that covers p in the picture
    p = V(p); return CAM + (p - CAM) * ((y - CAM.y) / (p.y - CAM.y))
def shoot169(sc, cam, tgt, lens, roll, focus, fstop):
    RA = []
    for k, h, Q_, ang, Pr, e in ACT:
        r = B5.R(k, Q_, 0, dict(Pr), e, h=h); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = h * B5.CROP / B5.CHAR_PX; r['P'] = (Q_[0], Q_[1], Q_[2] - .07 * B5.D_OUT / B5.CHAR_PX * h); r['rot'] = 0.; RA.append(r)
    B5._old_place(RA, tuple(cam)); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = lens; cd.clip_end = 900; c.location = cam
    c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(roll)); cd.dof.use_dof = True; cd.dof.focus_distance = focus; cd.dof.aperture_fstop = fstop
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1920 * k), int(1080 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 80)); y.use_denoising = True; y.max_bounces = 5; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transparent_max_bounces = 24; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', 0)); r.filepath = OUTP
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
    bpy.ops.render.render(write_still=True)


def scene(sc):
    K['sky'](sc, None); W.sun(0, 0, 0, 0); K['mats'](); W.grid('gr', -75, 75, -9, 130, 170, 190, gz, P('grd', 'leafy_grass', 1.1, (.80, 1.25, .42), 1.0))
    # lion
    L4 = Matrix.Translation((LX, LY, .02)) @ Matrix.Rotation(math.radians(LR), 4, 'Z') @ Matrix.Scale(LK, 4)
    for n, m in LP.lying(head=(4, 34, -6), lid=(.35, 1.35), tail=-1): put(m, L4)
    J = {k: L4 @ V(p) for k, p in LP.lying.end.items()}; print({k: tuple(round(c, 2) for c in v) for k, v in J.items()})
    # rocks, fence, gate
    rk = P('rk', 'rock_face_03', 1.6, (1.0, .80, .60), 1.0)
    for a in ((-6.0, 6.4, .7, 2.3, (1.25, .9, .85), 1), (-3.4, 7.2, .7, 1.7, (1.4, .9, .70), 2), (-8.2, 8, 1.2, 2.6, (1, .9, 1.25), 3), (.2, 8.2, 1.0, 1.25, (1.5, .9, .6), 4), (3.9, -1.2, .02, .34, (1.3, .9, .65), 6), (BX + .66, BY + .12, .05, .22, (1.45, 1.0, .85), 8)): rock(*a[:3], a[3], a[4], rk, a[5])
    wd = P('fw', 'wood_planks', .5, (.92, .62, .36), 1.0); mt = flat('gmt', (.10, .10, .11), .4, metal=.8)
    def post(x, y, h=1.35, r=.085): sweep('ps', [(x, y, gz(x, y) - .1), (x + .01, y, gz(x, y) + h)], r, wd, 12); ball((x + .01, y, gz(x, y) + h), r * 1.02, wd, (1, 1, .45), 16)
    def rails(a, b):
        for h in (.38, .78, 1.16): sweep('rl', [(a[0], a[1] - .07, gz(*a) + h + q.uniform(-.02, .02)), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .07, gz((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) + h - .015), (b[0], b[1] - .07, gz(*b) + h + q.uniform(-.02, .02))], .048, wd, 10)
    F_ = [(-9.6, 4.3), (-7.7, 4.4), (-5.8, 4.5), (-3.9, 4.5), (-2.0, 4.6), (-.1, 4.6), (1.75, 4.6)]; [post(*p) for p in F_]; [rails(a, b) for a, b in zip(F_, F_[1:])]
    G_ = [(3.55, 4.6), (5.5, 4.5), (7.4, 4.4), (9.3, 4.2)]; [post(*p) for p in G_]; [rails(a, b) for a, b in zip(G_, G_[1:])]
    gx, gy, ga, gw = 1.80, 4.52, math.radians(-62), 1.62; d = V((math.cos(ga), math.sin(ga), 0)); o_ = V((gx, gy, gz(gx, gy)))                      # the little gate stands open
    for h in (.22, .66, 1.10): sweep('gr_', [o_ + d * .03 + V((0, 0, h)), o_ + d * gw + V((0, 0, h))], .040, wd, 10)
    for t in (.06, .5, .97): sweep('gu', [o_ + d * gw * t + V((0, 0, .12)), o_ + d * gw * t + V((0, 0, 1.22))], .042, wd, 10)
    sweep('gx', [o_ + d * gw * .06 + V((0, -.03, .22)), o_ + d * gw * .97 + V((0, -.03, 1.10))], .034, wd, 10); sweep('gl', [o_ + d * gw + V((-.05, -.05, .80)), o_ + d * (gw + .16) + V((0, -.05, .80))], .018, mt, 8)
    # sandy path through the gate
    pt = P('path', 'gravel_floor_02', 1.5, (1.0, .80, .54), .7); cp = [(3.35, -9), (3.0, -4), (2.85, -1), (2.75, 2), (2.68, 4.6), (3.0, 8), (4.6, 12.5)]; pv = []
    for a, b in zip(cp, cp[1:]):
        for t in np.linspace(0, 1, 16, endpoint=False): pv.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    n_ = 6; vs = [(x + (j / n_ - .5) * 1.5 * (1 + .08 * math.sin(i * .9 + j)), y, gz(x + (j / n_ - .5) * 1.5, y) + .025) for i, (x, y) in enumerate(pv) for j in range(n_ + 1)]; mesh('path', vs, [(i * (n_ + 1) + j, i * (n_ + 1) + j + 1, (i + 1) * (n_ + 1) + j + 1, (i + 1) * (n_ + 1) + j) for i in range(len(pv) - 1) for j in range(n_)], pt, True)
    def onpath(x, y, w=.74): return abs(x - np.interp(y, [c[1] for c in cp], [c[0] for c in cp])) < w and y < 13
    # trees, giraffe that looks over the fence
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(-5.2, 11.5, gz(0, 11.5) - .1, 10, 1.45), (6.9, 9.5, gz(0, 9.5) - .1, 80, 1.55), (-10.8, 13, gz(0, 13), 200, 1.7), (11.5, 14, gz(0, 14), 130, 1.8), (1.2, 19, gz(0, 19), 40, 1.25)] + [(q.uniform(-48, 48), q.uniform(34, 60), gz(0, 45) - .2, 50 * i, q.uniform(1.0, 1.7)) for i in range(26)])
    ms = load(S_['zoo']); print([n for n, _ in ms]); GI = [m for n, m in ms if n.startswith(ZOO)]
    if GI: lo, hi = bbox(GI); s = 3.45 / (hi.z - lo.z); [put(m, Matrix.Translation((3.7, 10.2, gz(3.7, 10.2) - .1)) @ Matrix.Rotation(math.radians(GR), 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))) for m in GI]
    # ---- people
    k = 'lr_boy'; h = 1.55; D = h / 2.69; x, y, a = BX, BY, 38; T.DM[k] = D; B5.SPEC[k] = k; ft = .30; Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = .92 - .10 / D; Pr['lean_side'] = BL
    Pr['legs'] = {1: [(.34, -.52, .56), (.50, -.30, 1.10)], -1: [(.30, -.34, .60), (.40, -.24, 1.22)]}; ic = (.98, 1.42); Pr['arms'] = {1: reach(k, Pr, a, 1, *ic, .20, .10), -1: [(-.34, .24, -.10), (-.42, .44, .10)]}; add(k, h, x, y, .03, a, Pr, 'bliss')
    p = V((x + ic[0] * D - .022, y + .015, .03 + ic[1] * D)); wf = BS.tex_mat('wf', 'noise', (.62, .32, .09), (.80, .48, .17), scale=40, bump=.6); o = lathe('cone', [(0, -.16), (.052, .035), (.056, .045), (.050, .05)], wf, 24); o.location = p
    for i, (z, r, c) in enumerate(((.075, .064, (.93, .42, .50)), (.155, .058, (.95, .88, .70)), (.225, .050, (.40, .20, .10)))): ball(p + V((.006 * (-1) ** i, 0, z)), r, BS.tex_mat('sc%d' % i, 'noise', c, tuple(min(1, v * 1.12) for v in c), scale=30, bump=.5), (1, 1, .9), 32)
    k = 'lr_mia'; h = 1.30; D = h / (2.69 - .50); T.DM[k] = h / 2.69; D = h / 2.69; B5.SPEC[k] = k; x, y, a = MX, MY, 36; Pr = dict(RR.idle(.25)); Pr['lean_side'] = ML; top = on(J['eye.R'] * .5 + J['eye.L'] * .5 + V(TP), y); mz = on((J['eye.R'] + J['eye.L']) / 2 + V(MP), y); st = MZ_
    Pr['arms'] = {1: reach(k, Pr, a, 1, (top.x - x) / D, (top.z - st) / D, -.12, .04), -1: reach(k, Pr, a, -1, (mz.x - x) / D, (mz.z - st) / D, .16, .02)}; Pr['legs'] = {s: [(s * .06, .5, .06), (s * .10, 1, .03)] for s in S1}; add(k, h, x, y, st, a, Pr, 'shh'); print('mia', top, mz)
    k = 'lr_keeper'; h = 1.78; D = h / 2.69; x, y, a = 2.52, .95, 332; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 5; Pr['hip_dy'] = .04; bk = (.62, .90); Pr['arms'] = {1: reach(k, Pr, a, 1, *bk, .12, .10), -1: [(-.50, -.02, .06), (-.42, -.44, .12)]}; Pr['legs'] = {1: [(.12, .47, .06), (.20, .96, .02)], -1: [(-.14, .47, .10), (-.24, .96, .10)]}; add(k, h, x, y, .03, a, Pr, 'lr_jaw')
    hd = V((x + bk[0] * D, y - .06, .03 + bk[1] * D)); zn = flat('znc', (.50, .53, .56), .34, metal=.85); bs_ = 1.0; bz = hd.z - .41; o = lathe('bk', [(0, 0), (.118, 0), (.122, .012), (.160, .24), (.170, .25), (.160, .257), (.150, .24), (.146, .20), (0, .20)], zn, 36); o.location = (hd.x, hd.y, bz)
    sweep('bkh', [(hd.x + .165 * math.cos(t), hd.y, bz + .235 + .175 * math.sin(t)) for t in np.linspace(0, math.pi, 14)], .008, zn, 8)
    me = BS.tex_mat('meat', 'noise', (.50, .035, .03), (.66, .10, .07), scale=14, bump=.4); fat = flat('fat', (.86, .70, .58), .4); bn = flat('bone', (.90, .84, .70), .5)
    for dx, dy, dz, r, t in ((-.075, 0, .30, .095, .45), (.07, .03, .30, .10, -.5), (.01, -.05, .27, .085, 1.2)):                 # steaks: red slice, pale fat rim, round bone
        for m_, k_, y_ in ((fat, 1.0, 0), (me, .84, -.016), (fat, .26, -.036), (bn, .15, -.044)): o = ball((hd.x + dx, hd.y + dy + y_, bz + dz), r * k_, m_, (1.25, .22, .92), 32); o.rotation_euler.y = t
    sweep('bone', [(hd.x + .05, hd.y - .02, bz + .30), (hd.x + .13, hd.y - .03, bz + .42)], .017, bn, 10); [ball((hd.x + .13 + a_, hd.y - .03, bz + .43 + b_), .024, bn, seg=16) for a_, b_ in ((-.014, .012), (.020, -.004))]
    # grass and flowers
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.17, .35, .03), (.25, .42, .045), (.36, .44, .07)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 460, .42, .42, .05, .17, s, gm[s])) for s in range(3)]; PL = [[], [], []]; ca, sa = math.cos(math.radians(-LR)), math.sin(math.radians(-LR))
    def near(x, y, k=1.):
        u, v = x - LX, y - LY; lx, ly = u * ca - v * sa, u * sa + v * ca
        return abs(lx) < .50 * LK * k and -1.25 * LK * k < ly < 1.0 * LK * k or (x - BX) ** 2 / 1.1 + (y - BY) ** 2 / .3 < k or (x - MX) ** 2 + (y - MY) ** 2 < .12 * k or .4 < x < 1.6 and BY - .7 < y < BY + .1
    for y in np.concatenate([np.arange(-5.2, 5, .50), np.arange(5, 17, .46)]):
        w = 1.6 + .62 * (y + 6.2)
        for x in np.arange(-w, w, .50):
            x_, y_ = x + q.uniform(-.24, .24), y + q.uniform(-.24, .24)
            if onpath(x_, y_): continue
            t = ss(1, 9, y_) + q.uniform(-.4, .4); PL[0 if t < .3 else 1 if t < .85 else 2].append((x_, y_, gz(x_, y_) - .02, q.uniform(0, 360), q.uniform(.42, .55) if near(x_, y_) else q.uniform(.55, 1.05)))
            if near(x_, y_): PL[0] += [(x_ + q.uniform(-.25, .25), y_ + q.uniform(-.25, .25), -.02, q.uniform(0, 360), q.uniform(.38, .5)) for _ in range(5)]
    PL = [[(*g[:4], g[4] * (.30 if abs(g[0] - MX) < .42 and MY - .75 < g[1] < MY + .35 else 1)) for g in l] for l in PL]                 # both of Mia's feet stay in sight
    for p_, l in zip(pr, PL): dup(p_, l)
    fc = [flat('flw%d' % i, c, .6) for i, c in enumerate(((.93, .90, .84), (.95, .62, .05), (.80, .16, .30)))]; prf = [made(lambda i=i: [ball((.035 * math.cos(a), .035 * math.sin(a), .19), .024, fc[i], (1, 1, .5), 8) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .195), .018, fc[1 if i != 1 else 2], seg=8), sweep('st', [(0, 0, 0), (.01, 0, .19)], .005, gm[0], 5)]) for i in range(3)]; FL = [[], [], []]
    for cx, cy, n, r in ((-3.3, -1.6, 22, .7), (-2.4, 3.6, 26, 1.2), (4.3, 2.6, 24, .8), (1.0, 3.7, 14, .6), (-4.6, 2.2, 22, 1.0), (4.0, -2.0, 10, .5), (-1.6, -2.7, 10, .7)):
        for _ in range(n):
            x_, y_ = q.gauss(cx, r * .6), q.gauss(cy, r * .4)
            if not onpath(x_, y_, .85) and not near(x_, y_, 1.4): FL[q.randrange(3)].append((x_, y_, gz(x_, y_), q.uniform(0, 360), q.uniform(.8, 1.3)))
    for p_, l in zip(prf, FL): dup(p_, l)
    dup(made(K['sunf_']), [(x_ + q.uniform(-.08, .08), 4.15 + q.uniform(-.1, .1), 0, q.uniform(-14, 14), q.uniform(1.0, 1.35)) for x_ in (-5.1, -4.7, -4.3, 4.9, 5.3)])
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 90; ar.size = 5; ar.color = (1, .88, .70); o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.8, 4.4); o.rotation_euler = (V((0, .4, .7)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); shoot169(sc, CAM, V((.22, 1.0, 1.12)), 36, -1.5, 5.7, 7.)


BX, BY, BL, MX, MY, ML, MZ_ = .46, -.40, -24, -1.56, -1.22, 9, .03; TP, MP = (.03, -.05, .185), (-.17, -.22, -.33); ZOO, GR = opt('--zoo', 'Object_10'), float(opt('--gr', 200))
if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

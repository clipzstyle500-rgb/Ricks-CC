#!/usr/bin/env python3
"""Zebra cows video, take D: shots 11-12 (22.6-26.3 s, frames 674-800) in ONE unbroken camera path. Same farm as zebra_anim.py / zebra_anim2.py.
she pulls the big lever > the giant fan starts > the wind blows her up like a flag > her hat flies off > then her chickens, and one of them wears the hat
python zebra_anim3.py --frames 690,730 | --range 674 800  [--scale 66.67] [--samples 6]  -> $GTFR/D0690.png ;  --cam = only measure the camera
Models (Sketchfab, CC Attribution): "Vintage Fan" by donnichols, "Chicken Character" by JordanBrayne."""
import zebra_anim2 as Z2
from zebra_anim2 import *
F0, F1 = 674, 800; q = random.Random(21); COW3 = {8: (9.55, 2.75, 215), 9: (11.35, 2.30, 200), 10: (12.9, 2.9, 240)}
ZA.COWS = [c if i < 8 else ('brown', 20, COW3[i][0], COW3[i][1], COW3[i][2], *c[5:]) for i, c in enumerate(ZA.COWS)]
FAN, FH, FRZ = V((5.15, 2.75, 0)), 5.5, 38.; WD = V((sin(D2R(FRZ)), -cos(D2R(FRZ)), 0)); LV = V((7.34, -1.02, 0)); LP3 = V((8.00, -.90, 0)); LEN = .60; PIV = .36
KN = 'zf_lady_nohat'; RS.S[KN] = {k: v for k, v in RS.S[KL].items() if k not in ('hat', 'hat_col', 'band')}; HT[KN] = HT[KL]; B5.SPEC[KN] = KN; T.DM[KN] = HT[KN] / 2.69; T.H[KN] = HT[KN]
HOFF, PULL0, PULL1 = 755, 692, 703                                                        # words: giant 710, fan 720, blows 739, away 744, hat 754, chickens 777
gust = lambda f: E_(f, 722, 744)
sway = lambda f, x, y: gust(f) * (.80 + .20 * sin(f * .75 - (x * WD.x + y * WD.y) * 2.2))
HENS = [((9.10, -.55), 760, 1.0, (1, 1, 1), (.28, .24, 3.3)), ((9.95, -1.10), 756, .92, (1.7, 1.45, .95), (.78, -.08, 3.9)), ((8.95, .55), 765, .95, (.55, .48, .52), (.02, .66, 4.6)), ((10.4, -.15), 758, 1.0, (1, 1, 1), (.80, .74, 4.5)), ((9.75, .75), 768, .9, (1.7, 1.45, .95), (-.42, .72, 5.6)), ((10.9, -.85), 763, .95, (.55, .48, .52), (.98, .30, 5.2)), ((10.3, .95), 771, .92, (1, 1, 1), (.40, .80, 6.2))]     # place on the ground, take-off, size, colour, place in the picture at frame 786
HK = 3.3


# ------------------------------------------------------------------ models
def fan_model():
    ms = load('75aef1cc5aca4330bc7eaa26754b87fd'); lo, hi = bbox([m for _, m in ms]); k = FH / (hi.z - lo.z); hd = next(m for n, m in ms if n.startswith('head')); v = np.array([w.co[:] for w in hd.vertices]); c = V(v[v[:, 1] < v[:, 1].min() + .012].mean(0)); print('HUB', c)
    b = grp('fan', [put(m) for n, m in ms if m is not hd]); hd.transform(Matrix.Translation(-c)); G['blade'] = put(hd); G['fan'] = b; G['fk'] = k; G['hub'] = c; b.scale = (k,) * 3; b.location = FAN; b.rotation_euler = (0, 0, D2R(FRZ))
def blade_ang(f, _c={}):
    if not _c: v = np.array([39. * E_(g, 704, 742) for g in range(900)]); _c['p'] = np.cumsum(v)
    return float(_c['p'][int(f)])
def lever():
    gn, br, rd, dk = flat('lvg', (.05, .26, .20), .35), flat('lvb', (.85, .58, .16), .25, metal=.8), flat('lvr', (.80, .03, .03), .22), flat('lvd', (.03, .03, .035), .4)
    box((0, 0, .15), (.46, .34, .30), gn); box((0, 0, .015), (.58, .46, .05), dk); box((0, 0, .305), (.40, .10, .02), dk); [ball((x, -.175, z), .016, br, seg=12) for x in (-.19, .19) for z in (.06, .25)]
    o = lathe('lvw', [(0, .0), (.13, 0), (.13, .05), (.0, .05)], br, 32); o.rotation_euler = (pi / 2, 0, 0); o.location = (0, -.16, PIV - .04)
    sweep('lvc', [(-.24, .05, .08), (-.55, .4, .03), (-1.0, 1.3, .03), (-1.1, 2.2, .05)], .030, dk, 10)
def lever_arm():
    br, rd = flat('lvm', (.62, .64, .66), .22, metal=.9), bpy.data.materials['lvr']; sweep('lva', [(0, 0, 0), (0, 0, LEN)], .030, br, 14); ball((0, 0, LEN + .03), .085, rd, seg=28)
def hat3():
    rd, wt = flat('htr', (.62, .022, .035), .55), flat('htb', (.92, .86, .74), .6); D = HT[KL] / 2.69
    lathe('htc', [(0, .33 * D), (.16 * D, .32 * D), (.30 * D, .27 * D), (.40 * D, .17 * D), (.45 * D, .02 * D), (.46 * D, 0), (.80 * D, -.035 * D), (.82 * D, -.05 * D), (.80 * D, -.06 * D), (.44 * D, -.03 * D), (.40 * D, .10 * D)], rd, 56); lathe('htw', [(.455 * D, .01 * D), (.468 * D, .012 * D), (.450 * D, .13 * D), (.430 * D, .13 * D)], wt, 56)
def hen_bakes():
    """The chicken's own skeleton posed for flapping, as ready meshes that are swapped frame by frame."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, '000d148dfb07452eb890dccd2b2552aa', 'model.glb')); new = [o for o in bpy.data.objects if o not in old]; arm = next(o for o in new if o.type == 'ARMATURE'); ms = [o for o in new if o.type == 'MESH' and not o.name.startswith('Ico')]; arm.animation_data_clear(); BN = {b.name: b for b in arm.pose.bones}; bpy.context.scene.frame_set(0); aw = arm.matrix_world.copy(); ai = aw.inverted(); rest = {n: b.matrix_basis.copy() for n, b in BN.items()}
    for m in {m for o in ms for m in o.data.materials}:
        bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links
        if l and 'aterial_4' in m.name: nt = m.node_tree; oi = nt.nodes.new('ShaderNodeObjectInfo'); mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY'; nt.links.new(l[0].from_socket, mx.inputs[0]); nt.links.new(oi.outputs['Color'], mx.inputs[1]); nt.links.new(mx.outputs[0], bs.inputs['Base Color'])
    def turn(n, ax, a):
        b = next(b for k, b in BN.items() if k.startswith(n)); h = aw @ b.head; b.matrix = ai @ Matrix.Translation(h) @ Matrix.Rotation(a, 4, ax) @ Matrix.Translation(-h) @ aw @ b.matrix; bpy.context.view_layer.update()
    def bake(wing=0., fore=0., ll=0., lr=0., knee=0., neck=0., jaw=0.):
        for n, b in BN.items(): b.matrix_basis = rest[n]
        bpy.context.view_layer.update()
        for s, u, fo in ((1, 'Base HumanLUpperarm', 'Base HumanLForearm'), (-1, 'Base HumanRUpperarm', 'Base HumanRForearm')):
            sx = 1 if (aw @ next(b for k, b in BN.items() if k.startswith(u)).head).x > 0 else -1
            if wing or fore: turn(u, 'Y', -sx * wing); turn(fo, 'Y', -sx * fore)
        if ll: turn('Base HumanLThigh', 'X', ll)
        if lr: turn('Base HumanRThigh', 'X', lr)
        if knee: turn('Base HumanLCalf', 'X', knee); turn('Base HumanRCalf', 'X', knee)
        if neck: turn('Base HumanNeck1', 'X', neck); turn('Base HumanNeck2', 'X', neck * .7); turn('Base HumanHead_036', 'X', -neck * .6)
        if jaw: turn('bottom jaw', 'X', jaw)
        d = bpy.context.evaluated_depsgraph_get(); vs, fs, uv, mi, mats = [], [], [], [], []
        for o in ms:
            e = o.evaluated_get(d); m = e.to_mesh(); W_ = e.matrix_world; b0 = len(vs); vs += [W_ @ v.co for v in m.vertices]; ul = m.uv_layers.active; mt = o.data.materials[0]
            if mt not in mats: mats.append(mt)
            for p in m.polygons: fs.append([b0 + v for v in p.vertices]); mi.append(mats.index(mt)); uv += [tuple(ul.data[i].uv) for i in p.loop_indices]
            e.to_mesh_clear()
        r = bpy.data.meshes.new('hen'); r.from_pydata(vs, [], fs); [r.materials.append(m) for m in mats]; ul = r.uv_layers.new(); ul.data.foreach_set('uv', np.array(uv).ravel()); r.polygons.foreach_set('material_index', mi); r.polygons.foreach_set('use_smooth', [True] * len(fs)); r.update(); return r, np.array([v[:] for v in vs])
    B = {}; B['idle'], v0 = bake(); B['peck'] = [bake(neck=a, jaw=.0)[0] for a in (.35, .7, 1.05, 1.3)]; B['flap'] = [bake(wing=.25 + 1.0 * (.5 + .5 * cos(2 * pi * i / 8)) + .1, fore=.35 * cos(2 * pi * i / 8 - 1), ll=.55 * sin(2 * pi * i / 8), lr=-.55 * sin(2 * pi * i / 8), knee=-.3, neck=-.12, jaw=.38)[0] for i in range(8)]
    G['htop'] = V((0, float(v0[v0[:, 2] > v0[:, 2].max() - .05, 1].mean()), float(v0[:, 2].max()) - .012)); [bpy.data.objects.remove(o) for o in new]; return B


def build3():
    sc = Z2.build2()
    for k in ('pail', 'straw'): G[k].location = HID
    for o in [*G['spl'], G['dro'], *G['tuft'], *G['ropes'], *G['rings']]: o.location = HID
    for o in G['fl'][60:]: o.hide_render = True
    # more farm on the right, where the camera ends: golden grass and flowers, trees, one more red barn; no milk cans in front of the cows
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        if o.data in [m for _, m in LIB['churn']]: o.hide_render = True; continue
        x, y, z = o.location; n = o.data.name
        if o.parent or abs(z - hz(x, y)) > .3: continue
        if 3.95 < y < 9.0 and 4.6 < x < 11.9 and max(o.dimensions) < 1.6:
            for dx in (7.3, 14.6): c = o.copy(); bpy.context.collection.objects.link(c); c.location = (x + dx, y, z + hz(x + dx, y) - hz(x, y))
        elif abs(x - 21) < .1 and abs(y - 20) < .1:
            for tx, ty, k in ((14.2, 12.5, .60), (18.6, 13.2, .72), (24.5, 16, .8), (30, 20, 1.)): c = o.copy(); bpy.context.collection.objects.link(c); c.location = (tx, ty, hz(tx, ty) - .1); c.scale = [v * k for v in o.scale]
        if FAN.x - 1.75 < x < FAN.x + 1.75 and FAN.y - 1.75 < y < FAN.y + 1.75 and n.split('.')[0] in ('sunf',): o.hide_render = True
    place('barn2', 5.2, 21.5, 18.5, hz(21.5, 18.5) - .3, -40)
    for o in bpy.data.objects:                                                             # the fan stands where the small fence was
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('pwf', 'pstw'):
            c = o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8); d = c - FAN; a_, b_ = d.x * WD.x + d.y * WD.y, d.x * WD.y - d.y * WD.x
            if abs(a_) < 2.35 and abs(b_) < 1.75: o.hide_render = True
    fan_model(); G['lvb'] = grp('lvbase', made(lever)); G['lvb'].location = LV; G['lva'] = grp('lvarm', made(lever_arm)); G['hat'] = grp('hat', made(hat3)); G['hb'] = hen_bakes(); G['hens'] = []
    for (x, y), t0, s, c, _ in HENS: o = put(G['hb']['idle']); o.color = (*c, 1); G['hens'].append(o)
    lf = [Q.leafmat('bit%d' % i, c, .3, .4) for i, c in enumerate(((.20, .42, .04), (.75, .55, .12), (.92, .88, .80)))]; G['bits'] = [mesh('bit', [(-.05, 0, 0), (0, -.022, .008), (.055, 0, .004), (0, .022, .008)], [(0, 1, 2, 3)], lf[i % 3]) for i in range(80)]; G['bv'] = [(q.random(), q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(.75, 1.25), q.uniform(0, 6.28)) for _ in G['bits']]
    # plants that bend in the wind: a push to the side that grows with the height, different for each plant
    e = bpy.data.objects.new('wind', None); bpy.context.collection.objects.link(e); G['pl'] = []; hub = FAN
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.parent: continue
        n = o.data.name; x, y, z = o.location
        if not n.startswith(('gp', 'st', 'ball', 'Sphere', 'sun', 'flw')) and not (o.name.startswith('gp')): continue
        if not (4.4 < x < 16 and -6 < y < 3.7) or abs(z - hz(x, y)) > .3 or max(o.dimensions) > 1.6 or o.hide_render: continue
        r = o.location - hub; a, b = r.x * cos(-D2R(FRZ)) - r.y * sin(-D2R(FRZ)), r.x * sin(-D2R(FRZ)) + r.y * cos(-D2R(FRZ))
        if abs(a) < 1.06 and abs(b) < 1.52 or (o.location - LV).xy.length < .42 and n.startswith('gp'): bpy.data.objects.remove(o); continue
        d = abs(r.x * WD.y - r.y * WD.x); al = r.dot(WD); w = math.exp(-(d / 2.6) ** 2) * S_(-.2, 1.5, al); o.parent = e; o.matrix_parent_inverse = Matrix()
        if w > .04: G['pl'].append((o, x, y, z, float(w)))
    print('PLANTS', len(G['pl'])); return sc


# ------------------------------------------------------------------ camera: ONE smooth path
CAM3 = [(664, (7.55, -2.55, 1.30), (7.80, -.9, 1.18), .4, 1.7), (680, (7.68, -2.86, 1.28), (7.80, -.9, 1.22), .4, 2.0), (694, (8.02, -3.60, 1.20), (7.74, -.7, 1.48), .1, 2.7), (708, (8.35, -4.75, 1.12), (7.38, -.2, 2.02), -.5, 3.9), (722, (8.35, -5.45, 1.14), (7.15, 0, 2.36), -.9, 4.6), (738, (7.75, -5.40, 1.24), (7.42, -.2, 2.16), -.6, 4.6), (754, (6.95, -5.00, 1.42), (8.05, -.4, 1.78), .1, 4.3), (770, (6.45, -4.25, 1.30), (8.60, -.3, 1.78), .8, 4.0), (786, (6.55, -3.75, 1.32), (9.00, .2, 2.15), 1.0, 4.4), (802, (6.95, -3.40, 1.50), (9.45, .6, 2.50), .8, 4.8)]
_t3 = np.array([k[0] for k in CAM3]); SP3 = [CubicSpline(_t3, np.array([np.atleast_1d(k[i]) for k in CAM3]), bc_type='natural') for i in (1, 2, 3, 4)]
LENS3 = PchipInterpolator([664, 684, 706, 724, 742, 766, 784, 802], [1.12, 1.10, .96, .90, .94, 1.06, 1.08, 1.02])
def camera(f): return V(SP3[0](f)), V(SP3[1](f)), float(SP3[2](f)[0]), float(SP3[3](f)[0])
def measure3():
    for n, v in (('camera', camera), ('F0', F0), ('F1', F1)): setattr(Z2, n, v)
    Z2.measure()


# ------------------------------------------------------------------ acting
E['evil'] = dict(E['mean_grin'], look=.6); E['glad'] = dict(E['happy'], mouth='grin', pupil=(.5, .7)); E['ohno'] = dict(E['slip'], pupil=(.4, .5)); E['blow'] = dict(E['dip'], tilt=-.8)
def tilt(f): return -.24 + .06 * -bump(f, 688, 8) + .56 * E_(f, PULL0, PULL1) + .012 * sin(f * 1.9) * gust(f)
def knob(f): a = tilt(f); return LV + V((LEN * sin(a), 0, PIV + LEN * cos(a) + .03))
def lady3(f, cam):
    k = KL if f < HOFF else KN; D = HT[k] / 2.69; lk = .84; b = sin(f * .19); ang = 330.; w = gust(f); Pr = dict(RR.idle(0), breathe=0); pu = bump(f, 698, 12); an = bump(f, 688, 8); K_ = knob(f); up = E_(f, 742, 764); fl = sin(f * .62); fl2 = sin(f * .62 + 1.3)
    hd = .03 + .012 * b + .05 * an + .04 * pu + .05 * w * (1 - up); Pr['hip_dy'] = hd * (1 - up); Pr['lean_side'] = 2 * b - 7 * an + 9 * pu + 5 * bump(f, 722, 14) * b - 11 * E_(f, 728, 742) * (1 - up) + 4 * fl * up; Pr['head_dy'] = -.02 * b - .03 * abs(sin(f * .42)) * E_(f, 706, 712) * (1 - w)
    st = {s: [(s * .12, .47 - .5 * hd, .08), (s * .15, 1 - hd / lk, 0)] for s in S1}; ky = {1: [(-.06 + .05 * fl, .48, .10), (-.16 + .12 * fl, .92 - .06 * fl2, .05)], -1: [(.16 - .05 * fl2, .44, .10), (.24 - .14 * fl2, .86 + .06 * fl, .05)]}; Pr['legs'] = {s: B5.mix(up, st[s], ky[s]) for s in S1}
    rot = -(4 * E_(f, 734, 744) * (1 - up) + (50 + 5 * sin(f * .31)) * up); P0 = LP3; tx, ty = on_card(P0, D, cam, K_); hx, hy = lerp(tx, -.66, up), lerp(ty, 1.62, up); ra = math.radians(rot); n = V((cam.x - P0.x, cam.y - P0.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); hw = rt * (hx * cos(ra) + hy * sin(ra)) * D + V((0, 0, (-hx * sin(ra) + hy * cos(ra)) * D)); P1 = K_ - n * .06 - hw; P_ = P0.lerp(P1, E_(f, 736, 746)); P_.z = max(P_.z, 0.)
    lfist = [(-.44, .24, .06), (-.24, .50, .14)]; joy = rch(k, Pr, ang, -1, .80, 1.62 + .10 * abs(sin(f * .42)), .10, .06); rea = rch(k, Pr, ang, -1, .98, 1.30 + .10 * fl, .08, .06); Pr['arms'] = {1: rch(k, Pr, ang, 1, hx, hy, .10, .06), -1: B5.mix(E_(f, 740, 756), B5.mix(E_(f, 706, 716), lfist, joy), rea)}
    e = 'evil' if f < 708 else blink(f, 708, 'evil', 'glad') if f < 734 else blink(f, 734, 'glad', 'ohno') if f < 768 else blink(f, 768, 'ohno', 'blow'); return k, P_, ang, Pr, e, rot
def head_top(L_, cam, hy=2.36):
    k, P_, ang, Pr, e, rot = L_; D = HT[k] / 2.69; ra = math.radians(rot); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); return P_ + rt * hy * sin(ra) * D + V((0, 0, hy * cos(ra) * D)) + n * .02
def in_view(at, f):
    c, t, *_ = camera(f); fw = (t - c).normalized(); rt = fw.cross(V((0, 0, 1))).normalized(); th = 18 / (28 * float(LENS3(f))); return c + (fw + rt * at[0] * th * .5625 + rt.cross(fw) * at[1] * th) * at[2]
def hen(i, f):
    """place, turn, mesh of chicken i."""
    (x, y), t0, s, _, at = HENS[i]; h = HK * s; w = sway(f, x, y); ph = i * 1.9; to_fan = math.degrees(math.atan2(-WD.x, WD.y)) + 180; B = G['hb']
    if f < 730 + i:
        t = (f * .9 + 13 * i) % 40; pk = 0 if t < 16 else sin(pi * (t - 16) / 24); m = B['idle'] if pk < .15 else B['peck'][min(3, int(pk * 4))]; return V((x, y, hz(x, y))), (0, 0, D2R(150 + 47 * i + 8 * sin(f * .1 + i))), h, m
    m = B['flap'][int((f * 1.0 + 3 * i) % 8)]; run = E_(f, 730 + i, 742 + i); sl = .010 * max(0, f - 742) * (1 + .3 * sin(f * .5 + ph)); p = V((x, y, 0)) + WD * sl; rz0 = D2R(150 + 47 * i); rzf = D2R({0: 330}.get(i, 300 + 25 * i)); t = max(0, f - t0) / 30.; rz = lerp(rz0, rz0 + ((rzf - rz0 + pi) % (2 * pi) - pi), run)
    u = min(1, t / .25); e = in_view(at, 786) - V((0, 0, .40)); v = (f - t0) / (786. - t0)
    if v > 0: g = (1 - math.exp(-1.5 * v ** 1.45)) / (1 - math.exp(-1.5)); p = p + (e - p) * g; p.z += .35 * sin(pi * min(1, v)) + .08 * sin(f * .4 + ph) * u
    p.z += hz(x, y) + .07 * abs(sin(f * .8 + ph)) * run * (1 - u)
    return p, ((.42 * u + .06 * sin(f * .23)) if i == 0 else .35 * u * sin(f * .23 + ph) - .25 * run * (1 - u), (.18 if i == 0 else .55) * u * sin(f * .19 + ph), rz + .5 * u * sin(f * .13 + ph)), h, m
def hen_mat(i, f): p, r, h, m = hen(i, f); return Matrix.Translation(p) @ Euler(r).to_matrix().to_4x4() @ Matrix.Scale(h, 4), m
from mathutils import Euler, Quaternion


def apply3(sc, f):
    cam, tgt, roll, foc = camera(f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2R(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(LENS3(f)); G['fill'].location = (cam.x - 1.4, min(-5.5, cam.y - 2), 4.4); G['zb'].outputs[0].default_value = .60
    for i, cw in enumerate(G['cows']):
        if i not in RUN: movecow(cw, .15 * sin(f * .045 + i), .05 * sin(f * .2 + i), sin(f * .15 + i), .008 * sin(f * .13 + i)); continue
        x, y, rz = COW3[i]; w = sway(f, x, y); it = 1 - w; k_ = max(0, sin(f * .7 + i * 2)); runcow(cw, x + .10 * w, y, hz(x, y), rz + 3 * sin(f * .2 + i) * it, .04 * w, 0., [(.12 * w - .25 * k_ * it, .5 * k_ * it), (-.10 * w, 0), (.16 * w, 0), (.05 * w, 0)], (.3 * sin(f * .12 + i)) * it + .12 * sin(f * .8 + i) * w, .10 * sin(f * .25 + i) - .10 * w, 1.0 * sin(f * .3 + i) * it + (1.2 + .4 * sin(f * 1.1 + i)) * w); Z2.neck_set(G['neck'][RUN.index(i)], cw)
    L_ = lady3(f, cam); k, P_, ang, Pr, e, rot = L_; o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2]); ra = math.radians(rot); n = V((cam.x - P_.x, cam.y - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); dn = .07 * B5.D_OUT / B5.CHAR_PX * HT[k]; o['P'] = tuple(V(o['P']) - rt * dn * sin(ra) - V((0, 0, dn * cos(ra)))); o['rot'] = rot * ZA.RS_; B5._old_place([o], tuple(cam))
    # fan, lever
    G['blade'].matrix_world = G['fan'].matrix_basis @ Matrix.Translation(G['hub']) @ Matrix.Rotation(D2R(blade_ang(f)), 4, 'Y'); G['fan'].rotation_euler = (.006 * sin(f * 1.7) * gust(f), .006 * sin(f * 2.3) * gust(f), D2R(FRZ)); a = G['lva']; a.location = LV + V((0, 0, PIV)); a.rotation_euler = (0, tilt(f), 0)
    # chickens, then the hat
    for i, h in enumerate(G['hens']): h.matrix_world, h.data = hen_mat(i, f); h.visible_shadow = f < HENS[i][1] + 8
    ht = G['hat']; t = (f - HOFF) / 27.
    if f < HOFF: ht.location = HID
    else:
        if 'h0' not in G: cm = camera(HOFF)[0]; L0 = lady3(HOFF, cm); G['h0'] = head_top(L0, cm, 2.56); G['r0'] = L0[5]
        M_ = hen_mat(0, f)[0]; top = M_ @ G['htop']; q1 = M_.to_quaternion(); u = min(1, max(0, t)); h0 = G['h0']; p1 = h0 + V((.35, -.1, 1.15)); p2 = top + V((.1, 0, .85)); s = .55 * u + .45 * u * u * (3 - 2 * u); p = h0 * (1 - s) ** 3 + p1 * 3 * s * (1 - s) ** 2 + p2 * 3 * s * s * (1 - s) + top * s ** 3; ht.location = p; ht.rotation_mode = 'QUATERNION'; q0 = Euler((.9 * sin(pi * min(1, u * 1.2)) + .2 * sin(f * .5), -2 * pi * ease(min(1, u * 1.15)) + D2R(G['r0']) * (1 - u), .4 * u)).to_quaternion(); ht.rotation_quaternion = q0.slerp(q1, ease(seg(u, .72, 1.))); ht.scale = (lerp(1, .52, ease(seg(u, .3, 1.))),) * 3
    # flies go round the cows, then the wind takes them
    for i, (o, a) in enumerate(zip(G['fl'][:60], FLY)):
        cw = COW3[RUN[i % 3]] if i % 5 else (LP3.x, LP3.y); th = a['dr'] * f * a['w'] + a['p']; r = a['r'] * (1 if i % 5 else 1.0); p = V((cw[0] + r * cos(th), cw[1] + r * .7 * sin(th) + (0 if i % 5 else .5), (a['h'] if i % 5 else 2.15 + .3 * a['r']) + .12 * sin(f * .27 + a['p']))); t0 = 736 + (i * 7) % 16; t = max(0, f - t0) / 30.; p += WD * (6 * t * t + 1.2 * t) + V((1.5 * t, 0, 2.6 * t * t)); o.location = p if t < 1.1 and (p - cam).length > 1.6 else HID; o.scale = (a['s'] * .75,) * 3; o.instance_collection = G['fw'][(f * 2 + i) % 3]; o.rotation_euler = (t * 7, .22 * sin(f * .13 + a['p']), th + pi / 2 * a['dr'] + t * 5)
    # leaves, straw and petals in the wind
    hb = G['fan'].matrix_basis @ G['hub']; face = head_top(L_, cam, 1.95); sd = V((-WD.y, WD.x, 0))
    for o, (s0, a_, b_, v, ph) in zip(G['bits'], G['bv']):
        s = (s0 * 9 + max(0, f - 726) * .15 * v) % 9; p = hb + WD * (s + .5) + sd * a_ * (1.2 + .16 * s) + V((0, 0, b_ * 1.5 - .5 + .25 * sin(f * .3 + ph) + .10 * s)); g = E_(f, 730, 740) * min(1, s * 2); d = p - cam; hl = (face - cam); near = (d - hl.normalized() * d.dot(hl.normalized())).length < .80 and d.length < hl.length + .2; o.location = p if g > 0 and d.length > 1.9 and p.z > .1 and not near else HID; o.scale = (g * 1.25,) * 3; o.rotation_euler = (f * .4 + ph, f * .33 * v + ph, f * .2)
    for o, x, y, z, w in G['pl']: s = .85 * w * sway(f, x, y); S = Matrix.Identity(4); S[0][2] = WD.x * s; S[1][2] = WD.y * s; S[2][2] = 1 - .28 * s; S[0][3] = -WD.x * s * z; S[1][3] = -WD.y * s * z; S[2][3] = z * .28 * s; o.matrix_parent_inverse = S


if __name__ == '__main__':
    if '--cam' in A_: measure3(); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = build3(); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, 'D%04d.png' % f)
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply3(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

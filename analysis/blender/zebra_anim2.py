#!/usr/bin/env python3
"""Zebra cows video, take C: shots 7-10 (12.4-22.6 s, frames 366-690) in ONE unbroken camera path. Same farm as zebra_anim.py.
the biting flies come over the hill > her cows kick, jump and run round her > one drop of milk > his striped cows just stand there and chew
python zebra_anim2.py --frames 380,430 | --range 366 691  [--scale 66.67] [--samples 6]  -> $GTFR/C0380.png ;  --cam = only measure the camera"""
import zebra_anim as ZA
from zebra_anim import *
F0, F1 = 366, 691; A_ = ZA.A_; q = random.Random(11); CC = V((6.5, -.42, 0)); D2R = math.radians
#          kind   pose  x     y    rz  paint h     lid
ZA.COWS = [('zebra', 150, -.02, .98, 34, 0, 1.56, .34), ('zebra', 95, -5.6, 6.6, 60, 3, 1.40, .42), ('zebra', 200, -2.75, 7.0, -68, 1, 1.40, .4), ('zebra', 95, .30, 6.6, 60, 2, 1.36, .4),
           ('zebra', 20, 1.52, 1.10, 38, 1, 1.50, .40), ('zebra', 290, 2.86, 1.06, 32, 2, 1.48, .46), ('zebra', 35, -2.62, 1.00, 16, 3, 1.52, .42), ('zebra', 20, 3.1, 3.05, -40, 3, 1.36, .4),
           ('brown', 20, 8.15, .5, 210, 5, 1.36, .10), ('brown', 20, 6.7, 1.45, 265, 6, 1.32, .10), ('brown', 20, 4.6, -.4, 0, 7, 1.36, .10)]
HERD = [0, 4, 5, 6]; RUN = [8, 9, 10]; S_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
bump = lambda f, c, w: max(0., cos(pi * min(1, abs(f - c) / w)) * .5 + .5) if abs(f - c) < w else 0.


# ------------------------------------------------------------------ extra things
def fly_parts():
    dk, th, wh, pu, li, mo = flat('flb', (.018, .022, .045), .22), flat('flt', (.05, .075, .12), .3), flat('fle', (.93, .92, .88), .12), flat('flp', (.006, .005, .006), .08), flat('fll', (.030, .038, .070), .35), flat('flm', (.30, .012, .02), .4)
    ball((0, .40, -.02), .30, dk, (1, 1.35, .95), 20); [ball((0, y, -.02), .30 * s, flat('flr', (.30, .27, .10), .4), (1.015, .16, .965), 20) for y, s in ((.36, 1.0), (.56, .88))]; ball((0, .0, .04), .23, th, seg=18); ball((0, -.32, .04), .27, dk, (1.06, .95, 1), 22)
    for s in S1:
        ball((s * .150, -.47, .15), .175, wh, seg=20); ball((s * .125, -.625, .135), .060, pu, seg=14); o = ball((s * .150, -.465, .165), .190, li, seg=20); bm_lid(o, s)
        for i, y in enumerate((-.14, .02, .18)): sweep('flg', [(s * .14, y, -.10), (s * .34, y + .02 * i, -.16), (s * .40, y + .05, -.40), (s * .46, y + .02, -.46)], .020, dk, 6)
        sweep('ant', [(s * .07, -.44, .32), (s * .10, -.56, .46), (s * .16, -.64, .48)], .013, dk, 6)
    ball((0, -.535, -.055), .115, mo, (1.15, .55, .62), 16); [mesh('tth', [(s * .045 - .032, -.600, -.010), (s * .045 + .032, -.600, -.010), (s * .045, -.612, -.092), (s * .045, -.560, -.02)], [(0, 1, 2), (0, 2, 3), (1, 3, 2)], wh) for s in S1]
def bm_lid(o, s):
    """Upper half of a ball as an angry lid, lower on the inner side."""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); n = V((-s * .55, .15, 1)).normalized(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if V(v.co).dot(n) < .19 * .18], context='VERTS'); bm.to_mesh(o.data); bm.free()
def wing_mat():
    m = bpy.data.materials.new('wng'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.72, .84, .95, 1); b.inputs['Alpha'].default_value = .48; b.inputs['Roughness'].default_value = .15; return m
def wing(up, m):
    for s in S1:
        v, f = [], []; n = 12
        for i in range(n + 1): t = i / n; w = .19 * sin(pi * min(1, t * .93 + .07)) ** .7; c = V((s * (.10 + .78 * t * cos(up)), .10 + .22 * t, .20 + .78 * t * sin(up))); v += [c + V((0, -w, 0)), c + V((0, w, 0))]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; mesh('wng', v, f, m, True)
def coll(n, fn):
    c = bpy.data.collections.new(n)
    for o in made(fn): c.objects.link(o); [u.objects.unlink(o) for u in list(o.users_collection) if u != c]
    return c
def rope_curve(m, r=.017):
    c = bpy.data.curves.new('rope', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('POLY'); s.points.add(39); o = bpy.data.objects.new('rope', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def neck_curve(c, m, n=28):
    """Rope ring on the skin of the neck: rays from the middle of the neck find the points, they move with the cow."""
    R0 = np.array(FC.C['rest']); k = (R0[:, 1] > -.74) & (R0[:, 1] < -.60) & (R0[:, 2] > .55); ce = V(((0, *R0[k][:, 1:].mean(0)))); ax = V((0, -1, .25)).normalized(); u = V((1, 0, 0)); w = ax.cross(u); idx = []
    for i in range(n): d = u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n); h = FC.C['bvh'].ray_cast(ce, d)[0] or ce + d * .2; ds = ((R0 - np.array(h)) ** 2).sum(1); idx.append(np.argsort(ds)[:6])
    c['nk'] = idx; o = rope_curve(m, .020) 
    o.data.splines.clear(); s = o.data.splines.new('POLY'); s.points.add(n - 1); s.use_cyclic_u = True; return o
def neck_set(o, c):
    P_ = np.array([c['b'][i].mean(0) for i in c['nk']]); P_ = (np.roll(P_, 1, 0) + 2 * P_ + np.roll(P_, -1, 0)) / 4; m = P_.mean(0); d = P_ - m; P_ = P_ + d / np.linalg.norm(d, axis=1)[:, None] * .022; M4 = c['o'].matrix_world; W_ = [M4 @ V(p) for p in P_]
    for p, w in zip(o.data.splines[0].points, W_): p.co = (*w, 1)
    return W_
def set_rope(o, a, b, sag):
    for i, p in enumerate(o.data.splines[0].points): t = i / 39; w = a.lerp(b, t); w.z -= sag * 4 * t * (1 - t); w.z = .045 + .05 * math.log1p(math.exp(min(60, (w.z - .045) / .05))); p.co = (*w, 1)
_cow0 = FC.cow
def _cow(kind, *a, **k):
    FC.PUP[:] = [.74, .66, 1.45] if kind == 'brown' else [.50, .86, 1.]; return _cow0(kind, *a, **k)      # brown cows: pupils seen from the side too
FC.cow = _cow
def build2():
    sc = ZA.build(); mil, zn = bpy.data.materials['milk'], bpy.data.materials['znc']; rp = BS.tex_mat('rope', 'noise', (.55, .38, .17), (.80, .62, .34), scale=40, bump=.4)
    for o in list(bpy.data.objects):                                                       # the two paint buckets and her milk tub are not in this part
        if o.type == 'MESH' and o.name.split('.')[0] in ('bk', 'bkp', 'bkr', 'bkh', 'drp') and o.users_collection:
            c = o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8)
            if -2.1 < c.x < -.2 and -.8 < c.y < .4: o.hide_render = True
    for k in ('truck', 'tub', 'cup', 'crown', 'mlk', 'bfe', 'bhd', 'ros'): G[k].location = HID + V((0, 0, -20))
    for l in ('drops', 'drip', 'pdr'): [setattr(o, 'location', HID) for o in G[l]]
    for x, y, s in ((1.95, -.62, 1.0), (1.30, -.95, 1.05), (.55, -.72, .98), (-.02, -1.02, 1.04), (-2.02, -.62, 1.0), (-2.62, -.92, 1.04)): bucket(x, y, hz(x, y), s, zn, mil, None)
    bucket_ = made(lambda: bucket(0, 0, 0, .98, zn, zn, None))
    for o in [o for o in bucket_ if o.name.startswith(('bkp', 'drp'))]: bucket_.remove(o); bpy.data.objects.remove(o)
    for o in bucket_: o.location.z -= .14 if o.name.startswith(('bk.', 'bkr')) or o.name == 'bk' else .14
    G['pail'] = grp('pail', bucket_); G['dro'] = ball(HID[:], .038, mil, seg=20); G['spl'] = [ball(HID[:], .010, mil, seg=8) for _ in range(9)]
    fb = coll('flyb', fly_parts); wm = wing_mat(); G['fw'] = []
    for i, up in enumerate((1.05, .35, -.35)):
        c = coll('flyw%d' % i, lambda: wing(up, wm)); [c.objects.link(o) for o in fb.objects]; G['fw'].append(c)
    for c in G['fw']:
        for o in c.objects: o.visible_shadow = False                                     # fly shadows look like dirt on the cows
    G['fl'] = []
    for i in range(170):
        e = bpy.data.objects.new('fly', None); e.instance_type = 'COLLECTION'; e.visible_shadow = False; e.instance_collection = G['fw'][0]; bpy.context.collection.objects.link(e); G['fl'].append(e)
    G['ropes'] = [rope_curve(rp) for _ in RUN]; G['rings'] = [sweep('ring', [(cos(a), sin(a), .02 * sin(2 * a + i)) for a in np.linspace(0, 2 * pi, 49)], .017 / .25, rp, 8, cap=False) for i in range(5)]; G['neck'] = [neck_curve(G['cows'][i], rp) for i in RUN]
    gm = bpy.data.materials['gr0']; G['tuft'] = [grp('tuft', made(lambda i=i: [sweep('tf', [(0, 0, 0), (s * .07, -.05, -.02), (s * .13 + .01 * j, -.07, -.09 - .02 * j)], lambda t: .009 * (1.05 - t), gm, 5) for j, s in enumerate((1, .6, 1.3, -.7, .2))])) for i in HERD]; st = flat('straw', (.86, .66, .20), .6); G['straw'] = grp('straw', made(lambda: [sweep('strw', [(0, 0, 0), (.12, -.02, .010), (.25, -.03, -.02)], .010, st, 6), ball((.265, -.03, -.026), .016, st, (1.8, 1, 1), 8)]))
    for i in RUN: legrig(G['cows'][i])
    for i in HERD: c = G['cows'][i]; R = c['R']; c['jw'] = S_(1.02, 1.14, -R[:, 1]) * S_(-.86, -.76, -R[:, 2]) * (np.arange(len(R)) < len(FC.C['rest'])); c['mi'] = int(np.argmin(((R[:len(FC.C['rest'])] - np.array([.05, -1.27, .74])) ** 2).sum(1)))
    return sc


# ------------------------------------------------------------------ running cows: own leg movement on the model
def leg_weights(_c={}):
    """The four legs as loose parts of the mesh below the belly, then blended softly up into the body."""
    if _c: return _c['r']
    from scipy.sparse import coo_matrix, diags; from scipy.sparse.csgraph import connected_components
    R = np.array(FC.C['rest']); _, inv = np.unique(R.round(4), axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1; P = np.zeros((n, 3)); P[inv] = R; ed = np.array([e.vertices[:] for e in FC.C['o'].data.edges]); ed = inv[ed]; ed = ed[ed[:, 0] != ed[:, 1]]; A = coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), (n, n)).tocsr(); A = ((A + A.T) > 0).astype(float)
    low = (P[:, 2] < .40) & (P[:, 1] > -.9) & ~((abs(P[:, 0]) < .10) & (P[:, 1] > .5)); idx = np.where(low)[0]; k, lb = connected_components(A[idx][:, idx]); near = {}
    big = [i for i in range(k) if (lb == i).sum() > 40 and P[idx[lb == i], 2].min() < .12]; W_ = np.zeros((n, len(big)))
    for j, i in enumerate(big): W_[idx[lb == i], j] = 1
    for j in range(len(big)):                                                            # back legs: the thigh above the hock belongs to the leg too (no skin fins in a kick)
        m = W_[:, j] > 0
        if P[m, 1].mean() > .4: W_[(P[:, 2] >= .36) & (P[:, 2] < .64) & (abs(P[:, 0] - P[m, 0].mean()) < .115) & (P[:, 1] > .70), j] = 1
    fix = W_.sum(1) > 0; W0 = W_.copy(); D_ = diags(1 / np.maximum(A.sum(1).A1 if hasattr(A.sum(1), 'A1') else np.asarray(A.sum(1)).ravel(), 1))
    free = (P[:, 2] < 1.15) & ~fix & (P[:, 1] > -.75)
    for _ in range(140): W_ = np.where(free[:, None], D_ @ (A @ W_), W0)
    r = []
    bk = np.zeros(n)                                                                      # skin smoother for the hocks, run after the bend
    for j in range(len(big)):
        if P[W0[:, j] > 0, 1].mean() > .4: bk = np.maximum(bk, W_[:, j])
    q = np.clip(bk * 1.4, 0, 1) * np.clip((P[:, 2] - .16) / .08, 0, 1) * np.clip((.86 - P[:, 2]) / .16, 0, 1); q[(abs(P[:, 0] + .05) < .09) & (P[:, 1] > .5)] = 0; M_ = diags(1 - .75 * q) + diags(.75 * q) @ (D_ @ A); MM = M_
    for _ in range(15): MM = MM @ M_
    f1 = np.zeros(n, int); f1[inv] = np.arange(len(inv)); _c['s'] = (MM.tocsr(), f1, inv)
    for j in range(len(big)): m = W0[:, j] > 0; r.append((P[m, 0].mean(), P[m & (P[:, 2] > .2) & (P[:, 2] < .40), 1].mean(), W_[inv, j], P[m, 1].mean() < .4))
    r.sort(key=lambda t: (not t[3], t[0])); print('LEGS', [(round(a, 2), round(b, 2), f) for a, b, _, f in r]); _c['r'] = r; return r
def legrig(c):
    R = c['R']; n = len(FC.C['rest']); c['z0'] = c['a'][:, 2].min(); c['k'] = c['o'].scale.x; c['L'] = []
    for x0, y0, w, fr in leg_weights():
        W_ = np.zeros(len(R)); W_[:n] = w; up = np.maximum(1 - (S_(.46, .82, R[:, 2]) if fr else S_(.64, 1.14, R[:, 2])), 0); c['L'].append((y0, .80 if fr else .92, np.minimum(1, W_ * 1.15) * np.where(R[:, 2] < .40, 1, up ** .7), W_ * (1 - S_(.22, .50, R[:, 2]))))
def rotx(a, w, y0, z0, th):
    t = th * w; dy, dz = a[:, 1] - y0, a[:, 2] - z0; a[:, 1] = y0 + dy * np.cos(t) - dz * np.sin(t); a[:, 2] = z0 + dy * np.sin(t) + dz * np.cos(t)
def runcow(c, x, y, z, rz, pitch, air, legs, yaw, nod, tail, kick=0.):
    """legs = 4 x (swing, knee): front left/right, back left/right; the lowest hoof touches the ground when air = 0."""
    a = c['a'].copy(); a[:, 0] += tail * c['tl'] ** 1.5 * .5; a[:, 2] += abs(tail) * c['tl'] ** 1.5 * .35
    for (y0, s, w1, w2), (th, kn) in zip(c['L'], legs): rotx(a, w2, y0, .36, kn); rotx(a, w1, y0, s, th)
    MM, f1, inv = leg_weights.__defaults__[0]['s']; a[:len(inv)] = (MM @ a[f1])[inv]
    w = c['hw']; d = a - c['pv']; ya, pa = yaw * w, nod * w; y1 = d[:, 1] * np.cos(pa) - d[:, 2] * np.sin(pa); z1 = d[:, 1] * np.sin(pa) + d[:, 2] * np.cos(pa); a = c['pv'] + np.stack([d[:, 0] * np.cos(ya) - y1 * np.sin(ya), d[:, 0] * np.sin(ya) + y1 * np.cos(ya), z1], 1)
    rotx(a, 1., .3, .8, pitch); a[:, 2] -= min(a[:, 2].min(), c['z0'] + .04); c['b'] = a; me = c['o'].data; me.vertices.foreach_set('co', a.ravel()); me.update(); c['o'].matrix_world = Matrix.Translation((x, y, z + air)) @ Matrix.Rotation(D2R(rz), 4, 'Z') @ Matrix.Scale(c['k'], 4)
KICK = {8: (467, 493), 9: (478,), 10: (484, 500)}; JUMP = {8: (), 9: (508,), 10: ()}      # words: kick 493, jump 508, run 521, circles 530
TRAV = {8: (30, 350), 9: (85, 358), 10: (180, 312)}; ENDZ = {8: 700, 9: 632, 10: 742}
def prog(f, _c={}):
    if not _c: v = np.array([E_(g, 501, 518) * (1 - E_(g, 546, 578)) for g in range(700)]); _c['p'] = np.cumsum(v) / v.sum(); _c['v'] = v
    return float(np.interp(f, range(700), _c['p'])), float(np.interp(f, range(700), _c['v']))
def cowstate(i, f):
    j = RUN.index(i); u, v = prog(f); a0, tr = TRAV[i]; an = a0 + tr * u; end = E_(f, 556, 584); an += {8: -14, 9: 8, 10: 0}[i] * v; r = 1.92 + .55 * end + (.32 * v if i == 9 else 0); th = D2R(an); x, y = CC.x + r * cos(th), CC.y + r * .92 * sin(th); rz = an + 180; rz += (ENDZ[i] - (a0 + tr + 180)) * end - (32 * (1 - E_(f, 500, 520)) if i == 8 else 0); w = 2 * pi * f / 11 + j * 2.1; itch = E_(f, 448 + 3 * j, 460 + 3 * j) * (1 - E_(f, 503, 515)); dance = E_(f, 565, 580) * (1 - .7 * E_(f, 600, 640))
    pitch = .11 * v * sin(w); air = .13 * v * max(0, sin(w + .6)); fr = lambda o, k_: (.72 * v * sin(w + o), k_ * v * max(0, -cos(w + o))); L = [list(fr(0, .85)), list(fr(1.1, .85)), list(fr(pi - .3, -.55)), list(fr(pi + .6, -.55))]; w2 = 2 * pi * f / 9 + j
    for m_, amp in ((itch, .30), (dance, .34)):
        for n_ in range(4): h = max(0, sin(w2 / (1 if amp < .32 else 1.35) + n_ * pi / 2 * (1 if n_ < 2 else 1.5))); L[n_][0] += m_ * amp * h * (-1 if n_ < 2 else .6); L[n_][1] += m_ * 1.1 * h * (1 if n_ < 2 else -.8)
        rz += 5 * m_ * sin(w2 * .5)
    for t in KICK[i]:
        an_ = bump(f, t - 8, 7); k = bump(f, t, 8) if f < t else bump(f, t, 11); kk = min(1, 1.8 * k); L[2][1] *= 1 - kk; L[3][1] *= 1 - kk; L[2][0] *= 1 - kk; L[3][0] *= 1 - kk; pitch += .56 * k - .08 * an_; L[2][0] += .92 * k; L[3][0] += .78 * k; L[2][1] += -.7 * an_; L[3][1] += -.7 * an_; air += .10 * k
    for t in JUMP[i]:
        cr = bump(f, t - 9, 7) + bump(f, t + 12, 7); k = max(0, 1 - ((f - t) / 9.) ** 2); air += .78 * k; pitch += -.16 * sin(pi * max(-1, min(1, (f - t) / 9.))) * (k > 0) * -1; [(L[n_].__setitem__(0, L[n_][0] + (.7 if n_ > 1 else -.7) * k), L[n_].__setitem__(1, L[n_][1] + (-.5 if n_ > 1 else .8) * (k * .5 + cr * .5))) for n_ in range(4)]
    look = .35 * sin(f * .06 + j) * (1 - itch) * (1 - v) + .5 * itch * sin(f * .5 + j); nod = .28 * (1 - E_(f, 425, 440)) + .16 * sin(w) * v + .10 * itch * sin(f * .7) - .06 + .10 * dance * sin(f * .35 + j); tail = sin(f * .16 + j) * .6 * (1 - itch) + 1.5 * itch * sin(f * .8 + j) + .9 * v * sin(w)
    return x, y, 0., rz, pitch, air, L, look, nod, tail


# ------------------------------------------------------------------ camera: ONE smooth path (frame, place, looks at, roll, focus)
CAM2 = [(360, (9.15, 7.3, 3.05), (9.75, 13, 4.1), .4, 3), (384, (9.0, 6.0, 2.62), (9.35, 11, 3.15), .7, 2.4), (406, (9.15, 3.9, 2.25), (8.85, 8.4, 2.2), .3, 2.6), (426, (9.85, 1.3, 2.10), (8.05, 5.0, 1.65), -.4, 4), (446, (10.55, -1.4, 2.35), (7.1, 1.2, 1.40), -1.0, 4.4), (466, (10.05, -3.4, 2.5), (7.05, .0, 1.62), -1.2, 4.6), (493, (8.75, -4.7, 2.68), (7.50, -.3, 1.62), -.8, 4.7), (522, (7.05, -5.2, 2.95), (6.68, -.4, 1.58), .2, 4.8), (546, (6.42, -4.85, 2.75), (6.47, -.4, 1.44), .7, 4.5), (572, (6.12, -3.25, 1.45), (6.36, -.42, 1.02), .7, 3.0), (592, (5.90, -2.72, 1.12), (6.33, -.42, .86), .3, 2.4), (610, (5.25, -2.65, 1.14), (5.45, .3, .92), -.2, 3.2), (628, (3.75, -2.90, 1.32), (2.85, .4, 1.05), -.8, 3.4), (650, (1.90, -3.05, 1.34), (.95, .3, 1.05), -.7, 3.4), (672, (.16, -3.10, 1.28), (-.34, .35, 1.02), .0, 3.3), (692, (-.42, -2.95, 1.22), (-.42, .35, 1.02), .5, 3.2)]
_t = np.array([k[0] for k in CAM2]); SP2 = [CubicSpline(_t, np.array([np.atleast_1d(k[i]) for k in CAM2]), bc_type='natural') for i in (1, 2, 3, 4)]
LENS2 = PchipInterpolator([360, 384, 400, 426, 446, 472, 493, 510, 532, 553, 590, 612, 632, 650, 676, 692], [1.10, 1.08, .98, .90, .82, .90, 1.07, 1.00, 1.00, 1.03, 1.12, .95, .92, .95, 1.01, 1.03])
def camera(f): return V(SP2[0](f)), V(SP2[1](f)), float(SP2[2](f)[0]), float(SP2[3](f)[0])
def measure():
    p0 = d0 = None; a, b = [], []
    for f in range(F0, F1): p, t, *_ = camera(f); d = (t - p).normalized(); (a.append((p - p0).length * 30), b.append(math.degrees(d.angle(d0)) * 30)) if p0 else 0; p0, d0 = p, d
    a, b = np.array(a), np.array(b); print('CAMERA m/s min %.2f max %.2f | turn deg/s max %.1f | biggest change per frame %.3f m/s, %.2f deg/s' % (a.min(), a.max(), b.max(), abs(np.diff(a)).max(), abs(np.diff(b)).max())); print('m/s  ', [round(float(v), 1) for v in a[::12]]); print('deg/s', [round(float(v)) for v in b[::12]])


# ------------------------------------------------------------------ acting
E['uhoh'] = dict(E['shocked'], mouth='o', brow=.06, tilt=-.7, pupil=(.5, .5)); E['jerk'] = dict(E['shocked'], mouth='wavy', brow=.07, tilt=-.8); E['spin'] = dict(E['eye_spiral'], mouth='wavy', tilt=-.6); E['diz'] = dict(E['eye_dizzy'], mouth='wavy', tilt=-.6); E['look1'] = dict(E['shocked'], mouth='line', brow=.05, tilt=-.8, pupil=(.7, .6)); E['sad1'] = dict(E['eye_sad'], mouth='frown', pupil=(-.6, -.5)); E['chw1'] = dict(E['deadpan'], mouth='smile', brow=.03); E['chw2'] = dict(E['deadpan'], mouth='line', brow=.03); E['chw3'] = dict(E['happy'], mouth='smile')
LP2 = V((6.5, -.45, 0))
def pull(f): return sum(s * bump(f, t + 3, 9) for t, s in ((467, .8), (478, -.5), (485, -.8), (493, 1.), (500, .4), (508, -1.)))
def lady2(f, cam):
    k = KL; D = HT[k] / 2.69; lk = .84; b = sin(f * .19); P_ = LP2.copy(); pl = pull(f); u, v = prog(f); ang = 330.; dz = E_(f, 516, 526) * (1 - E_(f, 552, 566)); w = 2 * pi * f / 17; bk = E_(f, 552, 560) * (1 - E_(f, 564, 573)); hold = E_(f, 552, 560)
    Pr = dict(RR.idle(0), breathe=0); hd = .03 + .012 * b + .06 * abs(pl) + .06 * dz * abs(sin(w)) + .24 * bk; Pr['hip_dy'] = hd; Pr['lean_side'] = 2 * b + 13 * pl + 9 * dz * sin(w) - 17 * bk - 3 * E_(f, 574, 584); Pr['head_dy'] = -.02 * b - .03 * dz * cos(w) + .05 * E_(f, 593, 603); P_.x += .10 * pl + .06 * dz * cos(w); st = .05 * dz
    Pr['legs'] = {s: [(s * (.12 + st), .47 - .5 * hd, .08), (s * (.15 + st) + .05 * dz * sin(w + s), 1 - hd / lk - .10 * dz * max(0, sin(w * 1.0 + s * pi / 2)), 0)] for s in S1}; ang = (330 + 42 * dz * (.5 + .5 * sin(w * .5)) + 20 * dz) % 360
    rope = {s: rch(k, Pr, ang, s, -s * .16 + .10 * pl, 1.02 + .03 * s, .10, .12) for s in S1}; out = {s: [(s * .40, .02 + .05 * sin(w + s), .06), (s * .74, -.16 + .16 * sin(w + s * 1.5), .08)] for s in S1}
    lift = E_(f, 563, 575); hx, hy = lerp(-.70, -.88, lift), lerp(.55, 1.30, lift) + .015 * b - .05 * E_(f, 594, 604); G['bh'] = (hx, hy); A1 = B5.mix(dz, rope[1], out[1]); A2 = B5.mix(dz, rope[-1], out[-1]); hip = [(-.44, .24, .06), (-.24, .50, .14)]
    Pr['arms'] = {1: B5.mix(hold, A1, rch(k, Pr, ang, 1, hx, hy, .12, .08)), -1: B5.mix(E_(f, 556, 568), A2, hip)}
    e = 'prou' if f < 424 else blink(f, 424, 'prou', 'uhoh') if f < 452 else blink(f, 452, 'uhoh', 'jerk') if f < 517 else blink(f, 517, 'jerk', 'spin') if f < 553 else blink(f, 553, 'spin', 'diz') if f < 568 else blink(f, 568, 'diz', 'look1') if f < 592 else blink(f, 592, 'look1', 'sad1'); return k, P_, ang, Pr, e, 0.
def farmer2(f, cam):
    k = KF; D = HT[k] / 2.69; ang = 24; b = sin(f * .13); c_ = sin(2 * pi * f / 16); pat = bump(f, 650, 6) + bump(f, 661, 6); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = 9 + 1.2 * b; Pr['hip_dy'] = .04 + .012 * b; Pr['head_dy'] = -.012 * c_; Pr['legs'] = {1: [(.13, .46, .10), (.17, 1 - Pr['hip_dy'] / .82, 0)], -1: [(-.10, .46, .08), (.02, 1 - Pr['hip_dy'] / .82, 0)]}
    tx, ty = on_card(FA, D, cam, G['back']); hx, hy = min(1.0, tx), min(1.60, ty) + .10 * pat; Pr['arms'] = {1: rch(k, Pr, ang, 1, hx, hy, .10, .08), -1: [(-.46, .20, .06), (-.24, .48 + .02 * b, .14)]}
    e = blink(f, 636, 'chw3', 'chw1') if f < 640 else blink(f, 668, 'chw1', 'chw3') if f >= 668 else ('chw1' if c_ > 0 else 'chw2'); e = ('chw3' if f < 636 else e); return k, FA, ang, Pr, e, 0.


# ------------------------------------------------------------------ flies
FLY = []; _q = random.Random(4)
HERO = [(1.55, .02, -.02, .26), (2.0, -.62, .34, .25), (2.1, .66, -.36, .25), (2.7, -.55, -.55, .24), (2.9, .45, .52, .24)]
for i in range(170):
    if i < 5: d, x, y, s = HERO[i]
    else: d = _q.uniform(2.6, 9.5); x, y = _q.uniform(-1.1, 1.1), _q.uniform(-.9, .95); s = _q.uniform(.10, .19)
    FLY.append(dict(d=d, x=x, y=y, s=s, p=_q.uniform(0, 6.28), w=_q.uniform(.16, .30), t=_q.uniform(414, 440) if i > 4 else 424 + 3 * i, tg='far' if i % 5 in (1, 3) else 'lady' if i % 17 == 0 else RUN[i % 3], r=_q.uniform(.55, 1.25), h=_q.uniform(.75, 1.75), dr=_q.choice((-1, 1)), ph=i))
def flypos(a, f):
    cam, tgt, *_ = camera(min(f, 452)); fw = (tgt - cam).normalized(); rt = fw.cross(V((0, 0, 1))).normalized(); up = rt.cross(fw); come = 1 - E_(f, 346, 388); d = a['d'] * (1 + .10 * sin(f * .09 + a['p'])) + 5 * come; wob = V((.05 * sin(f * a['w'] * 1.7 + a['p']), 0, .05 * cos(f * a['w'] * 2.3 + 2 * a['p'])))
    p = cam + fw * d + rt * (a['x'] + .10 * sin(f * a['w'] * .6 + a['p'])) * d * .36 + up * (a['y'] + .08 * sin(f * a['w'] * .8 + 2 * a['p'])) * d * .60 + wob * (1 + .3 * d); p.z = max(p.z, hz(p.x, p.y) + .55 + .2 * a['r'])
    u = ease(seg(f, a['t'], a['t'] + 34))
    if u > 0:
        th = a['dr'] * f * a['w'] + a['p']
        if a['tg'] == 'lady': c = LP2 + V((.85 * a['r'] * cos(th), .60 * sin(th), 1.95 + .32 * a['r'] + .08 * sin(f * .3 + a['p'])))
        elif a['tg'] == 'far': c = CC + V((3.1 * a['r'] * cos(th * .5), 2.2 + 1.6 * sin(th * .5), 1.5 + 1.1 * a['h'] + .2 * sin(f * .2 + a['p'])))
        else: x, y, *_ = cowstate(a['tg'], f - 2); c = V((x + a['r'] * cos(th), y + a['r'] * sin(th), a['h'] + .12 * sin(f * .27 + a['p'])))
        p = p.lerp(c, u)
    c2 = camera(f)[0]; q_ = p - c2
    if q_.length < 1.3: p = c2 + q_.normalized() * 1.3
    h_ = LP2 + V((pull(f) * .1, -.1, 1.27)) - c2; hl = h_.length; q_ = p - c2; t = q_.dot(h_) / hl                        # never across her face
    if .3 < t < hl + .1:
        off = q_ - h_ * (t / hl); lim = (.46 + a['s'] * .5) * t / hl
        if off.length < lim: off = off.normalized() if off.length > 1e-3 else V((0, 0, 1)); p = c2 + h_ * (t / hl) + off * lim
    return p


def apply(sc, f):
    cam, tgt, roll, foc = camera(f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2R(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(LENS2(f)); G['fill'].location = (cam.x - 1.4, min(-5.5, cam.y - 2), 4.4)
    G['zb'].outputs[0].default_value = .60; ch = 2 * pi * f / 16; T_ = iter(G['tuft'])
    for i, cw in enumerate(G['cows']):
        if i in RUN: continue
        near = cw['o'].location; ya = .20 * sin(f * .045 + i) if i not in HERD else .10 * sin(f * .05 + i) - .22 * bump(f, {0: 672, 4: 648, 5: 632, 6: 690}[i], 22); movecow(cw, ya, .05 * sin(f * .2 + i), sin(f * .15 + i), .008 * sin(f * .13 + i))
        if i in HERD:                                                                      # chewing: jaw goes round, all together
            a = cw['b']; w = cw['jw']; a[:, 0] += .030 * sin(ch) * w; a[:, 2] -= .026 * (.5 + .5 * cos(ch)) * w; me = cw['o'].data; me.vertices.foreach_set('co', a.ravel()); me.update(); t = next(T_); t.location = cw['o'].matrix_world @ V(a[cw['mi']]); t.rotation_euler = (.12 * cos(ch), .25 * sin(ch), D2R(COWZ[i]))
    c0 = G['cows'][0]
    if 'bi' not in G: R = c0['R']; G['bi'] = int(np.argmin(((R - np.array([-.24, -.10, 1.16])) ** 2).sum(1)))
    G['back'] = c0['o'].matrix_world @ V(c0['b'][G['bi']])
    act = []; L_ = lady2(f, cam); act += [L_] if f < 660 else []; act += [farmer2(f, cam)] if f > 596 else []; RA = []
    for k, P_, ang, Pr, e, rot in act:
        o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * HT[k]); o['rot'] = 0.; RA.append(o)
    B5._old_place(RA, tuple(cam))
    # her three cows on their ropes
    P_, D = L_[1], HT[KL] / 2.69; wst = off_card(P_, D, cam, .05 * pull(f), lerp(1.02, .93, E_(f, 520, 545)), .12); u, v = prog(f)
    for j, i in enumerate(RUN):
        cw = G['cows'][i]; s = cowstate(i, f); runcow(cw, *s); M4 = cw['o'].matrix_world; NK = neck_set(G['neck'][j], cw); nk = min(NK, key=lambda p: (p - wst).length); set_rope(G['ropes'][j], wst, nk, max(.02, .35 * (1 - E_(f, 446, 458)) + .50 * E_(f, 556, 572) + .03 - .03 * v))
    for i, o in enumerate(G['rings']): g = E_(f, 519 + 7 * i, 526 + 7 * i); o.location = P_ + V((0, 0, (.80 + .085 * i) * D)); r_ = (.40 - .022 * i) * D; o.scale = (r_ * g, r_ * .80 * g, r_ * g) if g else (0, 0, 0); o.rotation_euler = (.10 * sin(i * 2.), .09 * cos(i * 1.7), i)
    # empty bucket, one drop
    ti = E_(f, 566, 578); pa = G['pail']; a = 2.72 * ti; g0 = V((LP2.x - .46, LP2.y - .16, .14)); hd = off_card(P_, D, cam, *G['bh'], -.10); pc = hd + V((0, 0, -.17)); up = E_(f, 560, 565); p = g0.lerp(pc, up) if f < 565 else pc; pa.location = p; pa.rotation_euler = (0, -a, 0); lip = p + V((.02 * ti, -.12, -.165)) if ti > .9 else p
    dr = G['dro']; t = (f - 582) / 30
    if 572 <= f < 582: g = seg(f, 572, 582); dr.location = lip + V((0, 0, -.022 * g)); dr.scale = (.25 + .7 * g, .25 + .7 * g, .25 + 1.1 * g)
    elif t >= 0 and 'lip' in G and G['lip'].z - 4.9 * t * t * .55 > .03: dr.location = G['lip'] + V((0, 0, -.022 - 4.9 * t * t * .55)); dr.scale = (.9, .9, 1.35)
    else: dr.location = HID
    if f <= 582 or 'lip' not in G: cm = camera(582)[0]; l2 = lady2(582, cm); h2 = off_card(l2[1], D, cm, *G['bh'], -.10); G['lip'] = h2 + V((.02, -.12, -.17 - .165)); lady2(f, cam)
    T0 = 582 + 30 * math.sqrt(max(0, G['lip'].z - .05) / (4.9 * .55)); t = (f - T0) / 30
    for i, o in enumerate(G['spl']): an = i * 2 * pi / 9; o.location = V((G['lip'].x, G['lip'].y, .06)) + V((.5 * cos(an) * t, .5 * sin(an) * t, 1.5 * t - 4.9 * t * t)) if 0 < t < .30 else HID
    # straw in the farmer's mouth
    if f > 596: D_ = HT[KF] / 2.69; h_ = off_card(FA, D_, cam, *STRAW, .05); G['straw'].location = h_ + V((0, 0, .006 * sin(ch))); G['straw'].rotation_euler = (0, .20 * sin(ch), 0)
    else: G['straw'].location = HID
    # flies
    for i, (o, a) in enumerate(zip(G['fl'], FLY)):
        p = flypos(a, f); vv = flypos(a, f + 1.5) - p; o.location = p; o.scale = (a['s'] * (1 - .25 * E_(f, a['t'], a['t'] + 34)),) * 3; o.instance_collection = G['fw'][(f * 2 + i) % 3]; fr = max(0, 1 - max(0, f - a['t']) / 20); tocam = cam - p; yw = math.atan2(vv.y, vv.x) + pi / 2; yc = math.atan2(tocam.y, tocam.x) + pi / 2 + .45 * sin(f * .07 + a['p']); dy = (yc - yw + pi) % (2 * pi) - pi; o.rotation_euler = (.12 * sin(f * .2 + a['p']), .22 * sin(f * .13 + a['p']), yw + dy * fr)
STRAW = (.245, 1.735); COWZ = {i: c[4] for i, c in enumerate(ZA.COWS)}


if __name__ == '__main__':
    if '--cam' in A_: measure(); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = build2(); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, 'C%04d.png' % f)
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

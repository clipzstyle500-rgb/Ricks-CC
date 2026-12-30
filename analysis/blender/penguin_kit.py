#!/usr/bin/env python3
"""The penguin general: real king penguin with a skeleton, dressed in our own red cape, feather hat and medals (everything moves with his bones).
Penguin: "King Penguin" by kenchoo (Sketchfab 7a4f8d01f0b34c7aaa57c4e68cff7908, CC Attribution). Clothes: own.
g = General(cape=True, hat=True, medals=7); g.pose({'Chest': (20, 0, 0), ...}); g.bake(h, x, y, z, rz)
Angles are degrees round the world axes of the penguin looking to -y: x + = bend forward, z + = turn to his left."""
import bpy, os, math, random
import numpy as np
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf'); UID = '7a4f8d01f0b34c7aaa57c4e68cff7908'
B = dict(Root='Root_42', Sp1='Spine01_16', Sp2='Spine02_15', Sp3='Spine03_14', Chest='Chest_13', LSh='L_Shoulder_4', LArm='L_Arm_3', LEl='L_Elbow_2', RSh='R_Shoulder_7', RArm='R_Arm_6', REl='R_Elbow_5', N1='Neck01_12', N2='Neck02_11', N3='Neck03_10', Head='Head_9', Jaw='Jaw_8', LUp='leftLeg1_LoResUpperLeg_27', LLo='leftLeg1_LoResLowerLeg_26', LFt='leftLeg1_LoResFoot_25', RUp='rightLeg1_LoResUpperLeg_38', RLo='rightLeg1_LoResLowerLeg_37', RFt='rightLeg1_LoResFoot_36', T1='Tail01_40')
ORDER = list(B)


def mat(n, c, r=.5, metal=0., sheen=0.):
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal
        if sheen: b.inputs['Sheen Weight'].default_value = sheen
    return m


class General:
    def __init__(s, cape=True, hat=True, medals=7):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SF, UID, 'model.glb')); new = [o for o in bpy.data.objects if o not in b]
        for o in list(new):
            if o.type == 'MESH' and o.name.startswith('Ico'): new.remove(o); bpy.data.objects.remove(o)
        s.arm = next(o for o in new if o.type == 'ARMATURE'); s.body = next(o for o in new if o.type == 'MESH'); s.arm.animation_data_clear(); s.new = new
        for p in s.arm.pose.bones: p.matrix_basis = Matrix()
        bpy.context.view_layer.update(); e = s.body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); s.R = [e.matrix_world @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
        s.bvh = BVHTree.FromPolygons(s.R, F); s.kd = KDTree(len(s.R)); [s.kd.insert(p, i) for i, p in enumerate(s.R)]; s.kd.balance(); s.gn = [g.name for g in s.body.vertex_groups]; s.W = [[(s.gn[g.group], g.weight) for g in v.groups] for v in s.body.data.vertices]
        s.hd = {k: s.arm.matrix_world @ s.arm.data.bones[n].head_local for k, n in B.items()}; s.parts = [s.body]
        s.eyes()
        if cape: s.cape()
        if hat: s.hat()
        if medals: s.medals(medals)

    def mesh(s, name, v, f, m, smooth=True, bone=None, k=12, uv=None):
        """Own mesh in rest space, tied to one bone or to the skin under it."""
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); G = {}
        for i, p in enumerate(v):
            w = {B[bone]: 1.} if bone else {}
            if not bone:
                near = s.kd.find_n(V(p), k); tot = sum(1 / (d + 1.) for _, _, d in near)
                for _, j, d in near:
                    for g, x in s.W[j]:
                        if any(q in g for q in ('Arm', 'Elbow', 'Shoulder')): g = B['Chest']                    # clothes follow the body, not the flippers
                        if any(q in g for q in ('Leg', 'Toe', 'Foot', 'Tail')): g = B['Root']
                        w[g] = w.get(g, 0) + x / (d + 1.) / tot
            for g, x in w.items():
                if g not in G: G[g] = o.vertex_groups.new(name=g)
                G[g].add([i], x, 'REPLACE')
        md = o.modifiers.new('a', 'ARMATURE'); md.object = s.arm; s.parts.append(o); return o
    def tube(s, name, pts, r, m, K=10, **kw):
        pts = [V(p) for p in pts]; n = len(pts); v = []
        for i, p in enumerate(pts):
            d = (pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); a = d.cross(V((.13, .2, .97))).normalized(); b = d.cross(a); rr = r(i / (n - 1)) if callable(r) else r; v += [p + (a * math.cos(q) + b * math.sin(q)) * rr for q in [6.2832 * k / K for k in range(K)]]
        return s.mesh(name, v, [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n - 1) for k in range(K)] + [tuple(range(K - 1, -1, -1)), tuple(range((n - 1) * K, n * K))], m, **kw)
    def skin(s, z, a, out=0.):
        """Point on the body at height z seen from the spine axis in direction a (degrees, 0 = front)."""
        a = math.radians(a); d = V((math.sin(a), -math.cos(a), 0)); c = V((0, 3.0 if z < 60 else 0, z)); q = c + d * 70; best = None
        hit = s.bvh.ray_cast(c + d * .5, d); return (hit[0] if hit[0] else c + d * 18) + d * out

    def cape(s):
        """Red cape: closed at the neck, open in front, wide folds, gold edge, cream lining seen at the edge."""
        nu, nv = 73, 30; red = mat('cp_red', (.46, .004, .010), .55, sheen=.05); gold = mat('cp_gold', (.90, .52, .10), .28, .9); P = []
        prof = []                                                                   # body radius without the flippers
        for j in range(nv):
            z = 95 - 89 * j / (nv - 1); r = [(s.skin(z, a) - V((0, 0, z))).length for a in (150, 165, 180, 195, 210)]; prof.append((z, float(np.median(r))))
        for j, (z, rb) in enumerate(prof):
            t = j / (nv - 1); half = 78 + 26 * min(1, t * 2.2) - 8 * t; rad = max(rb, 12.5) + 1.6 + 9.5 * math.sin(min(1, t * 2.1) * math.pi / 2) + 9 * t ** 1.4
            for i in range(nu):
                u = -1 + 2 * i / (nu - 1); a = math.radians(180 + u * (half + 0)); fold = (1.9 * math.sin(u * 25) + .9 * math.sin(u * 41 + 1)) * min(1, t * 2.4); side = min(31, (s.skin(z, 180 + u * half) - V((0, 0, z))).length + 2.2); R_ = max(rad, side * (1 - min(1, max(0, t - .22) * 3))) + fold * min(1, t * 4); P.append(V((math.sin(a) * R_ * 1.02, -math.cos(a) * R_ * .98 + 1.5, z)))
        F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]; o = s.mesh('cape', P, F, red, k=40); sd = o.modifiers.new('t', 'SOLIDIFY'); sd.thickness = 1.1; s.P = P; s.nu = nu; s.nv = nv
        edge = [P[j * nu] for j in range(nv)] + [P[(nv - 1) * nu + i] for i in range(1, nu)] + [P[j * nu + nu - 1] for j in range(nv - 2, -1, -1)]; s.tube('edge', edge, 1.15, gold, k=40)
        col = [V((math.sin(a) * 15.2, -math.cos(a) * 14.6 - 1.0, 89.0 + 2.2 * math.cos(a) * -1)) for a in np.linspace(math.radians(70), math.radians(290), 30)]; s.tube('coll', [V((p.x * .98, p.y, p.z + 5.5)) for p in col], 2.2, gold, bone='Chest')
        a, b = P[0], P[nu - 1]; fr = [s.skin(z_, a_, 1.6) for a_, z_ in [(x, 80 - 5.0 * math.cos(math.radians(x * .95))) for x in np.linspace(74, -74, 20)]]; s.tube('cord', [b if b.x > 0 else a] + fr + [a if b.x > 0 else b], .85, gold, bone='Chest')

    def hat(s):
        """Admiral hat worn side to side: dark blue, gold edge, gold button, big white and red feathers."""
        nv = mat('ht_navy', (.012, .022, .070), .55, sheen=.3); gold = mat('cp_gold', (.90, .52, .10), .28, .9); h = s.hd['Head']; C = V((0, h.y - 2.0, h.z + 6.2)); Wd, T_, n, m = 20, 9.8, 41, 14; vs = []
        zb = lambda u: 3.6 * abs(u) ** 2.4 - 1.2; zt = lambda u: 1.0 + zb(u) + 13.2 * max(0, 1 - abs(u) ** 2.1) ** .62
        for i in range(n):
            u = -1 + 2 * i / (n - 1); u *= .999; th = T_ * math.sqrt(max(0, 1 - u * u)) + .5
            for j in range(2 * m):
                sd = 1 if j < m else -1; t = (j + .5) / m if j < m else (2 * m - j - .5) / m; z = zb(u) + (zt(u) - zb(u)) * t; vs.append(C + V((Wd * u, -sd * th * (1 - t ** 1.8) - sd * .5, z)))
        K = 2 * m; F = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)] + [tuple(range(K)), tuple(range((n - 1) * K, n * K))[::-1]]; s.mesh('hat', vs, F, nv, bone='Head')
        s.tube('hte', [C + V((Wd * u, -.6, zt(u) + .1)) for u in np.linspace(-.995, .995, 40)], .85, gold, bone='Head'); fy = lambda u, t: C + V((Wd * u, -(T_ * math.sqrt(max(0, 1 - u * u)) + .5) * (1 - t ** 1.8) - .9, zb(u) + (zt(u) - zb(u)) * t))
        for t in (.10,): s.tube('htb', [fy(u, t) for u in np.linspace(-.93, .93, 36)], .6, gold, bone='Head')
        c = fy(.0, .42); s.disc(c + V((0, -.8, 0)), V((0, -1, .35)), 3.1, gold, 'Head'); s.disc(c + V((0, -1.4, .1)), V((0, -1, .35)), 1.6, mat('ht_red', (.62, .02, .03), .4), 'Head')
        rr = random.Random(4); base = c + V((0, 1.5, 6)); wh, rd = mat('fe_w', (.90, .87, .80), .8, sheen=.5), mat('fe_r', (.72, .03, .03), .8, sheen=.5)
        for l, (sx, L, sw, mt) in enumerate(((-.2, 22, -4, wh), (.5, 25, 5, rd), (-1.0, 18, -9, rd), (1.4, 19, 11, wh), (.1, 27, 1, wh))):                      # each feather: soft curved spine with fine side hairs
            sp = [base + V((sx * 2 + sw * t ** 1.5, 2.5 * l * .3 + 7 * t ** 2.2, L * math.sin(t * 1.75) / math.sin(1.57) * .98)) for t in np.linspace(0, 1, 24)]; v, f = [], []
            for i in range(1, 24):
                d = (sp[i] - sp[i - 1]).normalized(); sd = d.cross(V((0, 1, 0))).normalized(); t = i / 23
                for q in range(5):
                    p = sp[i - 1].lerp(sp[i], q / 5)
                    for g in (1, -1): ln = 4.6 * math.sin(math.pi * min(1, .12 + t * .86)) ** .7 * rr.uniform(.8, 1.1); e = p + sd * g * ln + d * ln * .75 + V((0, rr.uniform(-1.4, 1.4), -ln * .12)); w = d * .52; k0 = len(v); v += [p - w, p + w, e + d * .16, e]; f.append((k0, k0 + 1, k0 + 2, k0 + 3))
            s.mesh('fea', v, f, mt, bone='Head'); s.tube('fsp', sp, lambda t: .42 * (1 - .8 * t), mt, 6, bone='Head')

    def eyes(s, lid=.35):
        """Bigger simple eyes, so his look can be read: white, black pupil, small light, dark heavy lid."""
        h = s.hd['Head']; wh, bk, sh, ld = mat('ey_w', (.92, .90, .84), .25), mat('ey_b', (.006, .005, .006), .12), mat('ey_s', (1, 1, 1), .3), mat('ey_l', (.018, .018, .024), .6)
        for sd in (1, -1):
            a = math.radians(54 * sd); d = V((math.sin(a), -math.cos(a), .10)).normalized(); c = V((0, h.y - 1.5, h.z + 1.6)); hit = s.bvh.ray_cast(c + d * .2, d)[0]; p = hit - d * 1.3; u = V((0, 0, 1)); r = 2.45; f = (d + V((-.22 * sd, -.35, 0))).normalized()
            def ball(n, q, rr, m, cut=None):
                v, F = [], []; N_, M_ = 20, 12
                for i in range(M_ + 1):
                    for j in range(N_): t, g = math.pi * i / M_, 6.2832 * j / N_; v.append(q + V((math.sin(t) * math.cos(g), math.sin(t) * math.sin(g), math.cos(t))) * rr)
                for i in range(M_ if cut is None else cut): F += [(i * N_ + j, (i + 1) * N_ + j, (i + 1) * N_ + (j + 1) % N_, i * N_ + (j + 1) % N_) for j in range(N_)]
                return s.mesh(n, v, F, m, bone='Head')
            ball('eye', p, r, wh); ball('pup', p + f * r * .52, r * .62, bk); ball('shi', p + f * r * 1.02 + V((0, 0, .75)) + f.cross(u) * .45, r * .14, sh); ball('lid', p, r * 1.09, ld, cut=5); s.shut = getattr(s, 'shut', []) + [ball('shut', p, r * 1.12, ld)]; s.shut[-1].hide_render = True
    def disc(s, c, nrm, r, m, bone=None, star=0, th=.9):
        nrm = V(nrm).normalized(); a = nrm.cross(V((0, 0, 1))).normalized(); b = a.cross(nrm); n = 40; f_ = lambda i: r * ((1 if i % 8 < 4 else 1) if not star else .5 + .5 * abs(((i / n * star * 2) % 2) - 1)); ring = [a * math.sin(i / n * 6.2832) * f_(i) + b * math.cos(i / n * 6.2832) * f_(i) for i in range(n)]
        v = [c + p for p in ring] + [c + p + nrm * th * .7 for p in ring] + [c + p * .86 + nrm * th for p in ring] + [c + nrm * th * (1.6 if star else .75)]
        F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; return s.mesh('disc', v, F, m, smooth=not star, bone=bone)
    def medals(s, k):
        """Ribbons with gold discs and stars in rows on his chest."""
        gold, sil = mat('cp_gold', (.90, .52, .10), .28, .9), mat('md_sil', (.78, .80, .84), .25, .9); C = [((.60, .02, .03), (.92, .88, .80)), ((.03, .12, .46), (.90, .62, .08)), ((.04, .32, .16), (.92, .88, .80)), ((.42, .05, .36), (.90, .62, .08)), ((.90, .42, .03), (.03, .12, .46)), ((.03, .12, .46), (.92, .88, .80)), ((.60, .02, .03), (.90, .62, .08))]
        rows = [(74.5, [-29, -10, 10, 29]), (61, [-20, 0, 20])]; spots = [(z, a) for z, l in rows for a in l][:k]
        for i, (z, a) in enumerate(spots):
            c1, c2 = C[i % 7]; w = 3.1; top, bot = z, z - 6.4
            for q, (x0, x1, col) in enumerate(((-1, -.4, c1), (-.4, .4, c2), (.4, 1, c1))):
                g = lambda x, zz: s.skin(zz, a, 0) + V((0, -1.0, 0)) + V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * x * w; v = [g(x0, top), g(x1, top), g(x1 * .82, bot), g(x0 * .82, bot)]; s.mesh('rib', v, [(0, 1, 2, 3)], mat('rb%d%d' % (i % 7, q % 2), col, .7), False, bone='Chest' if z > 70 else 'Sp3')
            p = s.skin(bot - 2.6, a, 1.0); nr = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), .06)); s.disc(p, nr, 4.3 if i % 2 else 3.9, sil if i in (2, 5) else gold, 'Chest' if z > 70 else 'Sp3', star=(5, 0, 8, 0, 6, 0, 5)[i % 7]); s.tube('bar', [s.skin(top, a, 1.0) + V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * x * w * 1.12 for x in (-1, 0, 1)], .55, gold, 6, bone='Chest' if z > 70 else 'Sp3')

    def pose(s, A):
        """A = {part: (x, y, z) degrees}; parents first; each turn is round the world axes of the standing penguin."""
        for p in s.arm.pose.bones: p.matrix_basis = Matrix()
        Mi = s.arm.matrix_world.to_3x3().normalized().inverted()
        for k in ORDER:
            if k not in A: continue
            bpy.context.view_layer.update(); p = s.arm.pose.bones[B[k]]; R_ = Mi @ Euler([math.radians(v) for v in A[k]]).to_matrix() @ Mi.inverted(); h = p.matrix.translation.copy(); p.matrix = Matrix.Translation(h) @ R_.to_4x4() @ Matrix.Translation(-h) @ p.matrix
        bpy.context.view_layer.update()
    def bone(s, k): return s.arm.matrix_world @ s.arm.pose.bones[B[k]].matrix

    def bake(s, h, x, y, z, rz, keep=False):
        """Still copy, height h of the bare standing penguin, feet on z, turned rz. Gives back the placing matrix."""
        d = bpy.context.evaluated_depsgraph_get(); k = h / 117.5; M4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(k, 4); out = []
        for o in [o for o in s.parts if o not in getattr(s, 'shut', [])]: e = o.evaluated_get(d); m = bpy.data.meshes.new_from_object(e, depsgraph=d); m.transform(M4 @ e.matrix_world); q = bpy.data.objects.new(o.name + '_b', m); bpy.context.collection.objects.link(q); out.append(q)
        for o in s.new + s.parts: o.hide_render = True
        s.M4 = M4; return out
    def at(s, k, off=(0, 0, 0)): return s.M4 @ (s.bone(k) @ Matrix.Translation(off)).translation
    def follow(s, k, p):
        """World place of a point given in the standing penguin's space, moved with bone k."""
        r = s.arm.matrix_world @ s.arm.data.bones[B[k]].matrix_local; return s.M4 @ s.bone(k) @ r.inverted() @ V(p)

    def live(s, h=1.05):
        """For video: everything on one empty. Gives a plain dict that can be saved with the set."""
        e = bpy.data.objects.new('pgE', None); bpy.context.collection.objects.link(e); k = h / 117.5
        for o in s.new + s.parts:
            if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix()
        e.scale = (k, k, k); return dict(e=e, arm=s.arm, shut=getattr(s, 'shut', []), parts=list(s.parts), k=k)


REST = Matrix.Identity(3)
_MI = {}
def lpose(p, A):
    """Pose a live penguin (see General.pose). Bone places are worked out here, without scene updates: fast."""
    a = p['arm']
    if a.name not in _MI:
        bpy.context.view_layer.update(); L0 = p['e'].matrix_world.inverted() @ a.matrix_world; bs = list(a.pose.bones); _MI[a.name] = (L0.to_3x3().normalized().inverted(), [(b.name, b.parent.name if b.parent else None, (b.parent.bone.matrix_local.inverted() @ b.bone.matrix_local) if b.parent else b.bone.matrix_local.copy()) for b in bs])
    Mi, L = _MI[a.name]; by = {B[k]: v for k, v in A.items()}; pm = {}
    for n, pa, rel in L:
        m = pm[pa] @ rel if pa else rel.copy(); b = a.pose.bones[n]
        if n in by: h = m.translation.copy(); R_ = Mi @ Euler([math.radians(v) for v in by[n]]).to_matrix() @ Mi.inverted(); q = Matrix.Translation(h) @ R_.to_4x4() @ Matrix.Translation(-h) @ m; b.matrix_basis = m.inverted() @ q; m = q
        else: b.matrix_basis = Matrix()
        pm[n] = m
def lput(p, x, y, z, rz=0., pitch=0., roll=0., sq=1., piv=0.):
    """Feet on (x, y, z); pitch 90 = on his belly, head forward; piv = height of the turning point in metres."""
    k = p['k']; p['e'].matrix_world = Matrix.Translation((x, y, z + piv)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Translation((0, 0, -piv)) @ Matrix.Diagonal((k / sq ** .5, k / sq ** .5, k * sq, 1))
def lwink(p, on): [setattr(o, 'hide_render', not on) for o in p['shut']]
def lshow(p, on):
    for o in p['parts']: o.hide_render = not on or o in p['shut']
def lbone(p, k, q):
    """Matrix that carries a thing given in the standing penguin's own units along with bone k."""
    a = p['arm']; w = a.matrix_world; L0 = p['e'].matrix_world.inverted() @ w; r = L0 @ a.data.bones[B[k]].matrix_local; return w @ a.pose.bones[B[k]].matrix @ r.inverted() @ Matrix.Translation(q)


BOW = dict(Sp1=(8, 0, 0), Sp2=(14, 0, 0), Sp3=(16, 0, 0), Chest=(16, 0, 0), N1=(4, 0, 0), N2=(3, 0, 0), N3=(0, 0, 0), LSh=(0, 18, 0), LArm=(14, 14, 0), LEl=(0, 8, 0), RSh=(0, -18, 0), RArm=(14, -14, 0), REl=(0, -8, 0))
PROUD = dict(Chest=(-4, 0, 0), N3=(-6, 0, 0), LSh=(0, 20, 0), LArm=(0, 16, 0), RSh=(0, -20, 0), RArm=(0, -16, 0))
if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); g = General(); sc = bpy.context.scene
    for i, (A, rz) in enumerate(((PROUD, 0), (PROUD, 45), (PROUD, 150), (BOW, 50), (BOW, 90), (BOW, 10))): g.pose(A); g.bake(1.0, (i % 3 - 1) * 1.25, 0, -(i // 3) * 1.45, rz)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (0, -9, .4); co.rotation_euler = (V((0, 0, -.08)) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 85; sc.camera = co
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .7, .85, 1); sc.world = w; l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.4; q = bpy.data.objects.new('s', l); q.rotation_euler = (.8, .1, .6); sc.collection.objects.link(q)
    sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x = 1200; sc.render.resolution_y = 1000; sc.render.filepath = os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True)

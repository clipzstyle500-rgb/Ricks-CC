#!/usr/bin/env python3
"""Penguin general video, take C: shots 7-10 (11.14-18.72 s, frames 334-573), "years ago", golden light. Set: the penguin yard of the zoo with a low wall, leaf gate, ice cream cart, castle hill.
guards come through the gate with ice cream > the officer leans over the wall and stares, his ice cream melts > five penguins in a perfect line, a seagull lands on one > his jacket full of ice cream > the clean white belly
python penguin_zoo.py --frames 334,380 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/C0334.png
Seagull: "Seagull" by Dayvable (Sketchfab dc42ffc81c86480e9e7f7752fa134174, CC Attribution)."""
import penguin_anim as PA
from penguin_anim import *
from mathutils import Euler
KO, KY = 'pz_off', 'pz_sol2'; F0, F1 = 334, 574
for k_, h_ in ((KO, 1.84), (KY, 1.84)): HT[k_] = h_; B5.SPEC[k_] = k_; T.DM[k_] = h_ / 2.69; T.H[k_] = h_
PNX = [1.05 + .50 * i for i in range(5)]; PNY, PNH, WT = -.62, 1.05, .62; GULL = 2; TL = 492          # penguin places, wall top, which one gets the gull, landing frame
def pool(x, y): return PQ.ss(.62 + .14 * sin(y * 2.3) - .3 * y * (y < -1.2) * 0, .22 + .14 * sin(y * 2.3), x) * PQ.ss(-.36, -.72, y)
def fl(x, y): return .012 * sin(x * 2.1 + y) * sin(y * 3.3) - .55 * pool(x, y)


# ------------------------------------------------------------------ set
def gull():
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(PK.SF, 'dc42ffc81c86480e9e7f7752fa134174', 'model.glb')); new = [o for o in bpy.data.objects if o not in b]
    for o in list(new):
        if o.type == 'MESH' and o.name.startswith('Ico'): new.remove(o); bpy.data.objects.remove(o)
    arm = next(o for o in new if o.type == 'ARMATURE'); arm.animation_data_clear(); [setattr(p, 'matrix_basis', Matrix()) for p in arm.pose.bones]; bpy.context.view_layer.update(); body = next(o for o in new if o.type == 'MESH'); k = arm.matrix_world.to_scale().x; hd = arm.matrix_world @ arm.data.bones['Bn-Head_2'].head_local
    e = bpy.data.objects.new('gullE', None); bpy.context.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix()
    wh, bk, yl = flat('ge_w', (.95, .94, .90), .3), flat('ge_b', (.006, .005, .006), .15), flat('ge_y', (.95, .55, .06), .5); hp = bpy.data.objects.new('gullH', None); bpy.context.collection.objects.link(hp); ey = []
    for s in S1: ey += [ball((-.055, s * .046, .040), .034, wh, seg=18), ball((-.080, s * .056, .042), .017, bk, seg=12)]
    for o in ey: o.parent = hp; o.matrix_parent_inverse = Matrix()
    lg = [sweep('gleg', [(.13, s * .040, .10), (.10, s * .045, .005)], .009, yl, 8) for s in S1] + [ball((.08, s * .045, .004), .028, yl, (1.2, .8, .3), 12) for s in S1]
    for o in lg: o.parent = e; o.matrix_parent_inverse = Matrix()
    return dict(e=e, arm=arm, hp=hp, hd=tuple(e.matrix_world.inverted() @ hd), eyes=ey, legs=lg)
def cone(c1, c2, seed):
    wf = BS.tex_mat('waf', 'noise', (.62, .32, .10), (.82, .50, .18), scale=30, bump=.4); a, b = [flat('ice%d' % abs(hash(c)) if 0 else 'ice%02d%02d' % (c[0] * 99, c[1] * 99), c, .35) for c in (c1, c2)]; n = 20; mesh('con', [(.010 * cos(6.2832 * i / n), .010 * sin(6.2832 * i / n), -.13) for i in range(n)] + [(.048 * cos(6.2832 * i / n), .048 * sin(6.2832 * i / n), .02) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1]], wf)
    for i in range(6): sweep('wfl', [(.049 * lerp(.25, 1, t) * cos(i * 1.047 + 1.2 * t), .049 * lerp(.25, 1, t) * sin(i * 1.047 + 1.2 * t), lerp(-.13, .018, t)) for t in np.linspace(0, 1, 8)], .0028, flat('wfd', (.40, .19, .05), .7), 6); sweep('wfl', [(.049 * lerp(.25, 1, t) * cos(i * 1.047 - 1.2 * t), .049 * lerp(.25, 1, t) * sin(i * 1.047 - 1.2 * t), lerp(-.13, .018, t)) for t in np.linspace(0, 1, 8)], .0028, flat('wfd', (.40, .19, .05), .7), 6)
    ball((0, 0, .050), .062, a, seg=24); ball((.008, 0, .128), .052, b, seg=24); [ball((.050 * cos(t), .050 * sin(t), .020), .020, a, seg=12) for t in np.arange(0, 6.2, .9)]
def build_c():
    import wifi_road as WR
    old = PQ.hz; sc = PA.build(); rr = random.Random(21); keep = set()
    for v in list(G.values()):
        for o in (v if isinstance(v, (list, tuple)) else [v]):
            if isinstance(o, bpy.types.Object): keep |= {o, *o.children_recursive}
            elif isinstance(o, dict): keep |= {o['e'], *o['e'].children_recursive, *o['parts'], o['arm']}
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):                                                       # the parade square and its pool go away, castle, hill, trees and sky stay
        if o in keep or o.type != 'MESH' or (o.parent and o.parent in keep): continue
        P_ = [o.matrix_world @ V(b) for b in o.bound_box]; c = sum(P_, V((0, 0, 0))) / 8; big = (P_[6] - P_[0]).length
        if abs(c.x) < 7.6 and -9 < c.y < 11.2 and big < 20 and c.z > -5: bpy.data.objects.remove(o)
        elif o.name.startswith(('sq', 'crp', 'crg', 'wat', 'gr.')) and big < 40: bpy.data.objects.remove(o)
    rk = P('zrk', 'rock_face_03', 1.5, (1.0, .84, .66), 1.0); st = P('zst', 'stone_tiles_02', 1.1, (1.0, .82, .60), 1.0); cap = P('zcp', 'stone_tiles_02', 1.7, (1.0, .90, .74), 1.0); cob = P('zcb', 'cobblestone_floor_08', 1.2, (1.0, .84, .64), 1.0); wet = PA.tint('zwt', P('zw0', 'rock_face_03', 1.3, (.92, .76, .60), .8), .22)
    Z.grid('yard', -9, 9, -7, .1, 150, 110, lambda x, y: fl(x, y), wet); wt = bpy.data.materials['wat']; Z.grid('zwa', -9, .75, -7, -.3, 40, 40, lambda x, y: -.055, wt)
    Z.grid('path', -9, 9, .25, 9.8, 60, 60, lambda x, y: 0., cob); Z.grid('zlw', -30, 30, .3, 10, 90, 40, lambda x, y: -.03 if abs(x) < 8.8 else hz(x, y) - .02, BS.tex_mat('zgs', 'noise', (.08, .24, .01), (.16, .36, .03), scale=1))
    for i in range(24): x = -9 + .78 * i; box((x + rr.uniform(-.01, .01), .14, .27), (.755, .27, .56), st)
    for i in range(16): box((-9 + 1.17 * i, .14, WT - .045), (1.15, .37, .09), cap)
    # ---- rocks round the pool, with a small waterfall
    def rock(x, y, r, h_, m=rk):
        n, v = 22, []; hs = [-.9, .3 * h_, .62 * h_, .9 * h_, h_]; rs = [1.18, 1.10, 1.02, .97, .80]; of = [rr.uniform(-.12, .12) for _ in range(n)]
        for z, k_ in zip(hs, rs): v += [(x + r * (k_ + of[i] + rr.uniform(-.04, .04)) * cos(6.2832 * i / n), y + r * (k_ + of[i] + rr.uniform(-.04, .04)) * sin(6.2832 * i / n), z) for i in range(n)]
        v.append((x, y, h_ + .01)); mesh('rock', v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)] + [(4 * n + i, 4 * n + (i + 1) % n, 5 * n) for i in range(n)], m)
    for x, y, r, h_ in ((-3.3, -.55, .42, .55), (-3.95, -.7, .55, 1.0), (-4.7, -1.0, .7, 1.45), (-5.5, -1.7, .8, 1.2), (-5.9, -2.8, .9, .9), (-2.75, -.42, .26, .24), (.42, -.30, .14, .10), (4.4, -.55, .4, .45), (5.0, -.8, .55, .85), (5.8, -1.2, .7, 1.2)): rock(x, y, r, h_)
    wsh = bpy.data.materials['wsh']; Z.grid('zfl', -4.62, -4.12, -2.25, -.85, 10, 40, lambda x, y: -.06 + 1.42 * PQ.ss(-1.95, -1.25, y) + .015 * sin(x * 30), wsh)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data in [m for _, m in AH.LIB['castle']]: o.location.z -= 1.9
    # ---- leaf gate, hedges, trees, flower tubs
    wd = P('zwd', 'wood_planks', .5, (.80, .46, .24), .8); lf = [Q.leafmat('zlf%d' % i, c, .4, .45) for i, c in enumerate(((.10, .28, .03), (.20, .40, .04), (.34, .44, .06)))]; fc = [flat('zfw%d' % i, c, .6) for i, c in enumerate(((.95, .92, .86), (.96, .60, .05), (.90, .16, .22), (.94, .42, .52)))]
    def leaves(pts, n, sp, sz=.10):
        for m in range(3):
            v, f = [], []
            for _ in range(n // 3):
                p = V(rr.choice(pts)) + V([rr.gauss(0, sp) for _ in range(3)]); a = V((rr.uniform(-1, 1), rr.uniform(-1, .2), rr.uniform(-.8, .8))).normalized(); b = a.cross(V((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1)))).normalized(); l = sz * rr.uniform(.7, 1.3); k0 = len(v); v += [p, p + a * l * .5 + b * l * .30, p + a * l, p + a * l * .5 - b * l * .30]; f.append((k0, k0 + 1, k0 + 2, k0 + 3))
            mesh('lvs', v, f, lf[m])
    for s in S1: box((s * 1.75, 5.4, 1.0), (.46, .46, 2.0), st); box((s * 1.75, 5.4, 2.05), (.60, .60, .12), cap); ball((s * 1.75, 5.4, 2.30), .21, cap, seg=24)
    arc = [(1.75 * cos(a), 5.4, 2.15 + 1.15 * sin(a)) for a in np.linspace(0, pi, 40)]; sweep('arc', arc, .07, wd, 12); leaves(arc, 2600, .13, .13)
    for p in rr.sample(arc, 26): ball(V(p) + V((rr.gauss(0, .12), -.16, rr.gauss(0, .12))), .045, rr.choice(fc), (1, .6, 1), 10)
    for s in S1:
        hd = [(s * x, 5.55, z) for x in np.arange(2.3, 8.6, .16) for z in np.arange(.15, 1.05, .16)]; box((s * 5.4, 5.65, .5), (6.2, .42, 1.0), lf[0]); leaves(hd, 5200, .10, .12)
        for x in np.arange(2.5, 8.4, .33): ball((s * x, 5.36, rr.uniform(.75, 1.10)), .05, rr.choice(fc), (1, .6, 1), 10)
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    WR.dup_now(tr_, [(-4.4, 7.2, 0, 10, 1.15), (4.7, 7.4, 0, 90, 1.2), (-8.6, 4.4, 0, 60, 1.35), (8.9, 4.2, 0, 130, 1.3), (-11.5, 1.2, 0, 200, 1.5), (-9.9, 8.6, 0, 250, 1.5), (-14, 6, 0, 30, 1.7), (11.6, 7.5, 0, 30, 1.6), (-2.9, 12.5, hz(-2.9, 12.5), 170, 1.1), (3.6, 13, hz(3.6, 13), 20, 1.1)])
    def tubf(x, y, z, w, c, n=16):
        box((x, y, z + .10), (w, .26, .20), wd); pt = [(x + rr.uniform(-w / 2, w / 2) * .9, y + rr.uniform(-.08, .08), z + rr.uniform(.18, .34)) for _ in range(n * 2)]; leaves(pt, n * 14, .04, .085)
        for _ in range(n): a, b, h_ = x + rr.uniform(-w / 2, w / 2) * .95, y + rr.uniform(-.13, .10), z + rr.uniform(.24, .42); [ball((a + .026 * cos(t), b, h_ + .026 * sin(t)), .021, fc[c], (1, .5, 1), 7) for t in np.arange(0, 6.2, 1.257)]; ball((a, b - .012, h_), .015, fc[1 if c != 1 else 0], seg=7)
    for x, y, c in ((-2.75, 4.7, 2), (2.75, 4.7, 3), (-6.6, 1.0, 1), (-4.6, .75, 3), (4.9, .75, 2), (6.4, .8, 0)): tubf(x, y, 0, .95, c)
    gm = [Q.leafmat('zgr%d' % i, c, .4, .45) for i, c in enumerate(((.20, .36, .03), (.40, .44, .06)))]; pr = [made(lambda s=s: K['blades']('zg%d' % s, 90, .12, .10, .05, .15, s, gm[s])) for s in range(2)]
    for i, p in enumerate(pr): WR.dup_now(p, [(rr.uniform(-6, 6), rr.uniform(-.10, -.02), .0, rr.uniform(0, 360), rr.uniform(.6, 1.15)) for _ in range(26)] + [(rr.uniform(-6, 6), .42 + rr.uniform(0, .06), 0, rr.uniform(0, 360), rr.uniform(.5, .9)) for _ in range(16)])
    # ---- ice cream cart with a striped sunshade
    cx, cy = 3.05, 3.05; cm = [flat('ct%d' % i, c, .5) for i, c in enumerate(((.93, .88, .78), (.90, .34, .40), (.10, .48, .50)))]; go = flat('ctg', (.86, .56, .14), .35, metal=.7); box((cx, cy, .72), (1.25, .62, .62), cm[2]); box((cx, cy, 1.05), (1.35, .72, .06), cm[0]); box((cx, cy - .315, .72), (1.05, .02, .42), cm[0])
    for i in range(3): x = cx - .36 + .36 * i; ball((x, cy - .33, .72), .10, (cm[1], flat('ctm', (.55, .80, .52), .5), flat('cty', (.96, .80, .40), .5))[i], (1, .25, 1), 20); mesh('ctk', [(x - .07, cy - .345, .66), (x + .07, cy - .345, .66), (x, cy - .345, .52)], [(0, 1, 2)], flat('ctw', (.76, .44, .16), .6))
    for s in S1: o = sweep('whl', [(cx + s * .42 + .30 * cos(a), cy - .36, .30 + .30 * sin(a)) for a in np.linspace(0, 6.2832, 40)], .028, go, 10); [sweep('spk', [(cx + s * .42, cy - .36, .30), (cx + s * .42 + .29 * cos(a), cy - .36, .30 + .29 * sin(a))], .010, go, 6) for a in np.arange(0, 6.2, .785)]
    sweep('pol', [(cx, cy, 1.05), (cx, cy, 2.35)], .028, go, 12); n = 16
    for i in range(n):
        a, b = 6.2832 * i / n, 6.2832 * (i + 1) / n; r_ = 1.15; mesh('shd', [(cx, cy, 2.62), (cx + .6 * r_ * cos(a), cy + .6 * r_ * sin(a), 2.42), (cx + .6 * r_ * cos(b), cy + .6 * r_ * sin(b), 2.42), (cx + r_ * cos(a), cy + r_ * sin(a), 2.12), (cx + r_ * cos(b), cy + r_ * sin(b), 2.12), (cx + r_ * cos(a), cy + r_ * sin(a), 1.99), (cx + r_ * cos(b), cy + r_ * sin(b), 1.99)], [(0, 1, 2), (1, 3, 4, 2), (3, 5, 6, 4)], cm[i % 2])
    # ---- coloured flags on a line between the gate and the trees (plain triangles)
    for x0, x1, y0 in ((-1.75, -7.6, 5.3), (1.75, 7.6, 5.3)):
        ln = [(lerp(x0, x1, t), y0, 2.55 - .55 * sin(pi * t) + .3 * t) for t in np.linspace(0, 1, 30)]; sweep('flr', ln, .008, wd, 6); [mesh('flg', [(p[0] - .10, p[1], p[2]), (p[0] + .10, p[1], p[2]), (p[0], p[1] - .03, p[2] - .24)], [(0, 1, 2)], (cm[1], fc[1], cm[2], fc[0])[i % 4]) for i, p in enumerate(ln[1:-1:2])]
    # ---- fifth penguin, gull, ice creams, drips, stain, shine ring, gold dust
    G['p5'] = PK.General(cape=False, hat=False, medals=0).live(PNH); G['gl'] = gull(); PNK, CRM, MIN, YEL = (.94, .40, .50), (.95, .86, .66), (.50, .80, .55), (.96, .74, .26)
    G['cn'] = [grp('cn%d' % i, made(lambda c=c: cone(*c, 0))) for i, c in enumerate(((PNK, CRM), (CRM, MIN), (YEL, PNK), (MIN, CRM)))]; pk = bpy.data.materials['ice%02d%02d' % (PNK[0] * 99, PNK[1] * 99)]; cr = bpy.data.materials['ice%02d%02d' % (CRM[0] * 99, CRM[1] * 99)]
    G['dp'] = [ball(HID[:], 1, pk if i % 3 else cr, seg=14) for i in range(40)]; em = flat('shr', (1.0, .93, .70), .4, emit=3.2); G['sh'] = grp('shr', made(lambda: [sweep('shr', [(s0 * cos(a), 0, s0 * sin(a)) for s0 in (1 - .0,)], .001, em, 4) for a in ()] + [mesh('shs', [(0, 0, r1), (.085 * r1, 0, .085 * r1), (r1, 0, 0), (.085 * r1, 0, -.085 * r1), (0, 0, -r1), (-.085 * r1, 0, -.085 * r1), (-r1, 0, 0), (-.085 * r1, 0, .085 * r1)], [(0, 1, 2, 3, 4, 5, 6, 7)], em) for r1 in (1.,)]))
    dm = flat('dst', (1.0, .80, .40), .5, emit=2.2); G['du'] = [ball(HID[:], .006, dm, seg=6) for _ in range(46)]
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        print('light', l.name, l.data.type, l.data.energy, tuple(l.data.color), tuple(l.rotation_euler))
        if l.data.type == 'SUN': l.data.color = (1, .74, .40); l.data.energy *= 1.12
    nt = sc.world.node_tree
    for bg in [n for n in nt.nodes if n.type == 'BACKGROUND' and n.inputs[0].links]: s0 = bg.inputs[0].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value = .09; mx.inputs[2].default_value = (1.0, .60, .26, 1); nt.links.new(s0, mx.inputs[1]); nt.links.new(mx.outputs[0], bg.inputs[0])
    return sc


# ------------------------------------------------------------------ camera
ROWS_OLD = [(334, .02, 1.42, 1.50, 2.75, .34, 1.30, .8), (346, -.04, 1.32, 1.82, 2.15, .30, 1.22, .6), (366, -.28, 1.10, 2.72, .95, .16, 1.08, .2), (380, -.22, 1.10, 2.72, .52, .05, 1.10, 0), (402, .16, 1.30, 1.66, .50, -.15, 1.20, -.4), (424, .30, 1.42, 1.08, .50, -.22, 1.30, -.5), (446, .66, 1.20, 1.48, .1, .95, 1.26, -.3), (468, 1.34, 1.02, 2.30, -.45, 3.10, 1.22, .3), (482, 1.40, 1.08, 1.98, -.55, 3.15, 1.16, .5), (498, 1.26, 1.22, 1.26, -.55, 2.60, 1.20, .4), (512, .82, 1.18, 1.34, -.2, 1.90, 1.20, .1), (526, .36, 1.12, 1.30, .3, 1.15, 1.18, -.2), (540, .52, .96, .98, -.3, .95, 1.02, -.3), (554, .73, .74, .70, -.60, .92, .82, -.3), (574, .75, .71, .58, -.62, .90, .78, -.3)]
ROWS = [(334, -.02, 1.42, 1.50, 2.75, .20, 1.30, .8), (346, -.16, 1.32, 1.85, 2.15, .12, 1.22, .6), (366, -.62, 1.10, 2.80, .95, -.10, 1.08, .2), (380, -.60, 1.10, 2.86, .52, -.16, 1.10, 0), (402, .06, 1.32, 1.70, .50, -.20, 1.22, -.4), (424, .28, 1.46, 1.10, .50, -.16, 1.32, -.5), (446, .92, 1.16, 1.75, .1, 1.45, 1.28, -.3), (468, 1.92, 1.02, 2.66, -.45, 3.80, 1.26, .3), (482, 1.98, 1.12, 2.10, -.55, 3.65, 1.18, .5), (498, 1.84, 1.26, 1.36, -.55, 3.10, 1.24, .4), (510, 1.36, 1.27, 1.32, -.3, 2.40, 1.26, .1), (526, .58, 1.24, 1.46, .3, 1.15, 1.24, -.2), (540, .72, 1.02, .98, -.3, 1.10, 1.06, -.3), (554, 1.04, .74, .70, -.60, 1.22, .82, -.3), (574, 1.06, .71, .58, -.62, 1.20, .78, -.3)]
PT = path(cam_keys(ROWS, F0, F1))


# ------------------------------------------------------------------ people
E['y_hap'] = dict(E['happy'], mouth='smile', brow=.03); E['y_lau'] = dict(E['happy'], mouth='laugh', brow=.05, tilt=.4); E['y_lic'] = dict(E['happy'], eyes='closed', mouth='tongue', brow=.05); E['y_see'] = dict(E['happy'], eyes='wide', mouth='smile', brow=.05, pupil=(.7, -.3)); E['y_loo'] = dict(E['smug'], eyes='wide', mouth='smirk', one_up=True, brow=.02, pupil=(.9, .0))
E['o_wow'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-.9, pupil=(.85, -.5)); E['o_wow2'] = dict(E['o_wow'], mouth='grin_open', brow=.10); E['o_wowc'] = dict(E['o_wow'], eyes='closed'); E['o_dn'] = dict(E['shocked'], mouth='line', brow=.05, tilt=-.3, pupil=(-.35, -1.)); E['o_sh'] = dict(E['shocked'], mouth='wavy', brow=.07, tilt=-1.1, pupil=(-.3, -.95)); E['o_lov'] = dict(E['happy'], eyes='wide', mouth='grin_open', brow=.09, tilt=-1.0, pupil=(.9, -.55)); E['o_lvc'] = dict(E['o_lov'], eyes='happy')
CREW = ((KO, 0., .52, 380, 0), (KY, -.94, .62, 383, 1), ('pg_g0', -1.98, .80, 387, 2))             # person, last x, last y, stops at frame, which ice cream
def crew(i, f, cam):
    k, x1, y1, t1, ic = CREW[i]; D = HT[k] / 2.69; b = sin(f * .16 + 1.3 * i); t = min(f, t1); v = (f - t1) if f < t1 else 0; go = 1 - seg(f, t1 - 9, t1); d = 1.42 * (t1 - t) / 30; d = d if t1 - t > 9 else 1.42 / 30 * (t1 - t) ** 2 / 18 + 0 if t < t1 else 0
    d = 1.42 / 30 * ((t1 - f) - 4.5) if f < t1 - 9 else 1.42 / 30 * max(0, t1 - f) ** 2 / 18; x = x1 * (1 - .22 * min(1, d / 2.4)) ; P_ = V((x, y1 + d, .012)); lk = RS.S[k].get('legs_k', 1); ph = 2 * pi * d / 1.05 + 1.9 * i; hd = .05 + .012 * b + .035 * go * abs(sin(ph)); lean = 1.2 * b + 3.2 * go * sin(ph); ang = (4, 14, 20, 340)[i]; Pr = base(k, hd, lean_side=lean, head_dy=-.01 * b + .015 * go * abs(cos(ph)))
    if go > 0: Pr['legs'] = {s: [(s * .05, .47 - .10 * go * max(0, sin(ph + (s > 0) * pi)), .10 + .16 * go * max(0, sin(ph + (s > 0) * pi))), (s * .05, 1 - hd / lk - .24 * go * max(0, sin(ph + (s > 0) * pi)), .16 * go * cos(ph + (s > 0) * pi))] for s in S1}
    L = -1 if ang < 180 else 1                                                            # the arm on the left side of the picture
    if i == 0:                                                                            # the officer
        see = E_(f, 380, 388); le = E_(f, 388, 408) + .05 * bump(f, 411, 6); dn = E_(f, 513, 521) * (1 - E_(f, 536, 543)); lv = E_(f, 536, 546); ang = lerp(4, 30, see) - 12 * dn; le = le * (1 - .42 * dn); Pr['lean_side'] = lean - 3 * bump(f, 385, 6) + 19 * le + 1.5 * sin(f * .11) * le; Pr['head_dy'] = Pr['head_dy'] - .04 * bump(f, 386, 7) + .07 * dn + .02 * le; hd = Pr['hip_dy'] = hd + .05 * le; Pr['legs'] = legs(k, hd) if go <= 0 else Pr['legs']; ln = D2R(Pr['lean_side'])
        hc = (lerp(-.50, -.40, le), lerp(1.42, 1.46, le)); hc = (hc[0], hc[1] + .03 * sin(ph * 2) * go + .012 * b + .16 * bump(f, 352, 11)); hf = (lerp(.50, .80, le) - .04 * dn, lerp(1.02 + .05 * sin(ph) * go, 1.0, le)); u_ = E_(f, 515, 523) * (1 - E_(f, 538, 545)); hf = (lerp(hf[0], .30, u_), lerp(hf[1], 1.40, u_)); hf = (lerp(hf[0], .62, lv * .9), lerp(hf[1], 1.96, lv * .9))
        e = 'y_lic' if 345 < f < 358 else 'y_hap' if f < 380 else blink(f, 380, 'y_hap', 'o_wow') if f < 398 else blink(f, 400, 'o_wow', 'o_wow2') if f < 440 else 'o_wowc' if 441 < f < 445 else 'o_wow2' if f < 514 else blink(f, 514, 'o_wow2', 'o_dn') if f < 524 else blink(f, 526, 'o_dn', 'o_sh') if f < 538 else blink(f, 538, 'o_sh', 'o_lov')
        if i == 0: G['off'] = (P_, D, hc, le); G['lean0'] = Pr['lean_side']
    else:
        lo = E_(f, (0, 398, 404, 408)[i], (0, 406, 412, 416)[i]); ang = lerp(ang, (0, 34, 38, 326)[i], lo) if i != 3 else lerp(340, 322, lo); lick = bump((f + 23 * i) % 74, 30, 13); hc = (-.50, 1.36 + .22 * lick + .03 * sin(2 * ph) * go); hf = (.50, .92 + .05 * sin(ph) * go + .02 * b); lg_ = E_(f, 418 + 5 * i, 424 + 5 * i) * (1 - E_(f, 452, 462)); Pr['lean_side'] += 5 * lo * (1 if ang < 180 else -1) + 1.5 * lg_ * sin(f * .9); Pr['hip_dy'] += .02 * lg_ * abs(sin(f * .9)); e = 'y_lic' if lick > .5 else 'y_hap' if f < 396 else 'y_loo' if lg_ < .3 else 'y_lau'
    Pr['arms'] = {L: rch(k, Pr, ang % 360, L, *hc, .20, .16), -L: rch(k, Pr, ang % 360, -L, *hf, .10, .05)}
    if i == 0 and f > 530: Pr['over'] = (-L,) if lv > .5 else ()
    ti = 0 if i else .95 * E_(f, 396, 420); G['cn'][3].location = HID; G['cn'][ic].location = off_card(P_, D, cam, hc[0] + .02 + .17 * sin(ti), hc[1] + .02 + .17 * cos(ti), .07); G['cn'][ic].rotation_euler = (.12, .16 * sin(ph) * go + ti + .04 * b, .4 * i); sc_ = 1.25; G['cn'][ic].scale = (sc_, sc_, sc_ * (1 - (0 if i else .22) * E_(f, 405, 500))); return k, P_, ang % 360, Pr, e, 0.


# ------------------------------------------------------------------ melting ice cream: runs over the glove, drips, stays on his jacket
ST_ = [(-.20, .86, .105, 412), (-.12, .80, .080, 419), (-.24, .72, .072, 426), (-.14, .67, .085, 433), (-.04, .87, .060, 438), (-.19, .59, .058, 444), (-.08, .72, .034, 450), (-.23, .52, .030, 458), (-.13, .52, .026, 466), (-.02, .79, .028, 472)]
def melt(f, cam):
    P_, D, hc, le = G['off']; d = G['dp']; [setattr(o, 'location', HID) for o in d]; ln = D2R(G['lean0']); hy = 1.06 - .06; ti = .95 * E_(f, 396, 420)
    if f < 404: return
    n = 0
    for j, (dx, dy, r_, t0) in enumerate(((.20, -.05, .050, 404), (.14, -.055, .042, 410), (.08, -.05, .040, 416), (.02, -.05, .038, 424))):       # on the hand
        s = E_(f, t0, t0 + 14); o = d[n]; n += 1
        if s > .02: o.location = off_card(P_, D, cam, hc[0] + .02 + dx * sin(ti), hc[1] + .02 + dx * cos(ti) + dy - .02 * s, .115); o.scale = [r_ * D * s * v for v in (1.1, .6, 1.2)]
    for t0, dx in ((414, .02), (425, -.05), (437, .05), (449, .01), (470, -.02), (506, .02), (519, -.04)):                                                                                          # drops that fall
        t = f - t0; o = d[n]; n += 1
        if 0 < t < 26:
            g_ = max(0, t - 9); y = hc[1] - .13 - .05 * min(1, t / 9) - .012 * g_ * g_ * .5
            if y > 1.0: s = min(1, t / 6); o.location = off_card(P_, D, cam, hc[0] + dx, y, .14); o.scale = [.022 * D * 1.5 * s * v for v in (.8, .8, 1.25 + .05 * g_)]
    for x, y, r_, t0 in ST_:                                                              # spots on the jacket, they turn with his body
        s = E_(f, t0, t0 + 8); o = d[n]; n += 1; o2 = d[n]; n += 1
        if s > .02:
            for q_, (xx, yy, rr_, sz) in ((o, (x, y, r_, 1.1)), (o2, (x + .01, y - r_ * (.5 + 1.0 * E_(f, t0 + 6, t0 + 60)), r_ * .45, 1.6))):
                u, v = xx + .07, yy + .70 - hy; q_.location = off_card(P_, D, cam, u * cos(ln) + v * sin(ln), hy + v * cos(ln) - u * sin(ln), .032); m_ = (cam - P_); q_.rotation_euler = (0, 0, math.atan2(m_.y, m_.x) + pi / 2); q_.scale = [rr_ * D * s * w_ for w_ in (1, .09, sz)]


# ------------------------------------------------------------------ penguins and the gull
def line(f):
    L = [G['pg'], G['p5'], G['fr'][1], G['fr'][0], G['fr'][2]]
    for i, p in enumerate(L):
        b = sin(f * .10 + .5 * i); hit = bump(f, TL + 3, 6) if i == GULL else 0; h_ = PNH / 117.5; p['k'] = h_; lk = bump(f, 546, 14) if i == 0 else 0; PK.lput(p, PNX[i], PNY, fl(PNX[i], PNY) + .004, 24, 0, .35 * b, 1 + .006 * b - .035 * hit); PK.lpose(p, dict(FL(4 + 1.2 * b), Chest=(-3 + .8 * b, 0, 0), N1=(-1 + 5 * hit, 0, 0), N2=(5 * hit, 0, 0), N3=(-2, 0, 1.5 * b), Head=(2 + .8 * b, 0, 0))); PK.lwink(p, any(a <= f < a + 4 for a in ((472, 540), (476, 503, 507, 530), (480, 520), (470, 500), (485, 512))[i]))
WB, WF = 0, (0, -86, -2, 2)
def gullpose(f, cam):
    g = G['gl']; a = g['arm']; bpy.context.view_layer.update(); top = PK.lbone(G['fr'][1], 'Head', V(G['htop'])).translation
    if '--top' in A_:
        o_ = max(G['fr'][1]['parts'], key=lambda o: len(o.data.vertices)); e_ = o_.evaluated_get(bpy.context.evaluated_depsgraph_get()); m_ = e_.to_mesh(); print('TOP', max((tuple(round(c, 3) for c in e_.matrix_world @ v.co) for v in m_.vertices), key=lambda c: c[2]), 'have', top[:])
    u = seg(f, 462, TL); land = E_(f, TL, TL + 9); w_ = 1 - land
    st = V((3.6, 1.7, 2.75)); p = st.lerp(top, ease(u) * .35 + .65 * u) + V((0, -.35 * sin(pi * u), .30 * sin(pi * u) * (1 - u))); sit = V((.011, -.063, .002)); hop = .05 * bump(f, TL + 14, 5); hd = lerp(118, 100, land) if u < 1 else 100 + 0; flap = sin((f - TL) * .95); e = g['e']; S_g = .80
    e.location = p + sit + V((0, 0, hop + .010 * sin(f * .3) * land)); e.scale = (S_g,) * 3; pit = -26 * bump(f, TL - 5, 14) + 5 * land; e.rotation_mode = 'XYZ'; e.rotation_euler = (0, D2R(pit), D2R(hd))
    for n_, q_ in a.pose.bones.items(): q_.rotation_mode = 'XYZ'; q_.matrix_basis = Matrix()
    def rot(n_, x=0, y=0, z=0, s=1.):
        q_ = a.pose.bones[n_]; R_ = q_.bone.matrix_local.to_3x3(); q_.matrix_basis = (R_.inverted() @ Euler((D2R(x), D2R(y), D2R(z))).to_matrix() @ R_).to_4x4() @ Matrix.Scale(s, 4)
    am = 30 + 14 * bump(f, TL - 6, 16)
    for s_, c in ((-1, 'L'), (1, 'R')):                                                    # flap round the level wing, then fold the wings flat on the back
        rot('Bn-%s-Wing-1_%d' % (c, 8 if c == 'L' else 12), s_ * (WB + am * flap) * w_ + s_ * WF[0] * land, 0, s_ * WF[1] * land, lerp(1, .50, land)); rot('Bn-%s-Wing-2_%d' % (c, 7 if c == 'L' else 11), s_ * 12 * flap * w_, 0, s_ * WF[2] * land); rot('Bn-%s-Wing-3_%d' % (c, 6 if c == 'L' else 10), s_ * 16 * sin((f - TL) * .95 - .7) * w_, 0, s_ * WF[3] * land)
    yaw = 0 if f < TL + 12 else 32 * E_(f, TL + 12, TL + 16) - 66 * E_(f, TL + 23, TL + 27) + 40 * E_(f, TL + 36, TL + 41); nod = 14 * E_(f, TL + 5, TL + 10) * (1 - E_(f, TL + 12, TL + 16)); rot('Bn-Neck_3', 0, -nod * .5 - 14 * land, yaw * .45); rot('Bn-Head_2', 0, -nod * .5 + 14 * land, yaw * .55)
    bpy.context.view_layer.update(); hb = a.pose.bones['Bn-Head_2']; M_ = a.matrix_world @ hb.matrix @ hb.bone.matrix_local.inverted() @ a.matrix_world.inverted() @ e.matrix_world @ Matrix.Translation(V(g['hd'])); g['hp'].matrix_world = M_
    k_ = (1 + .35 * E_(f, TL + 4, TL + 8)); g['hp'].scale = g['hp'].scale * k_ if False else g['hp'].scale
    for o in g['legs']: o.hide_render = f < TL - 12
    if f < 460 or f > 536: e.location = HID


def apply_c(sc, f):
    if 'htop' not in G:
        b_ = G['fr'][1]; hd_ = b_['arm'].data.bones[PK.B['Head']]; G['htop'] = (0, -7.5, 117.2)
    cam = set_cam(PT, f); G['fill'].location = (cam.x - 1.0, cam.y - 1.2, 2.6); G['fill'].rotation_euler = (V((cam.x * .4 + .3, .2, 1.0)) - G['fill'].location).to_track_quat('-Z', 'Y').to_euler(); bpy.data.materials['wat'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (.010 * f, .012 * f, .02 * f); bpy.data.materials['wsh'].node_tree.nodes['WMAP'].inputs['Location'].default_value = (0, .10 * f, 0)
    for l in ('dr', 'rg', 'mk'): [setattr(o, 'location', HID) for o in G[l]]
    G['med'].location = HID; G['web'].hide_render = True; G['spd'].location = HID; line(f); gullpose(f, cam); people([crew(i, f, cam) for i in (2, 1, 0)], cam); melt(f, cam)
    u = seg(f, 543, 561); s = .10 * sin(pi * u) ** .7 if 0 < u < 1 else 0; G['sh'].location = V((PNX[0] + .13, PNY - .30, .66)) if s else HID; m_ = cam - G['sh'].location; G['sh'].rotation_mode = 'XYZ'; G['sh'].rotation_euler = (0, .5 * u, math.atan2(m_.y, m_.x) + pi / 2); G['sh'].scale = (max(s, .001),) * 3


if __name__ == '__main__': run('C', 'pz_set', build_c, apply_c, PT, F0, F1)

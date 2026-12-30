#!/usr/bin/env python3
"""Zebra cows video, take G: shots 16-18 (32.6-38.6 s, frames 979-1160) in ONE unbroken camera path, at night. Same farm as zebra_anim.py.
low in the moonlit grass > she climbs over his fence with a lantern, her dress catches > in at the barn door behind her > she throws his things out of the old chest > one bucket of paint > down into the black paint
python zebra_night.py --frames 990,1030 | --range 979 1161  [--scale 66.67] [--samples 6]  -> $GTFR/G0990.png ;  --cam = only measure the camera
Models (Poly Haven, CC0): lantern, rubber boots, watering can, garden gnome, plunger, treasure chest, barrels, ladder, spade, broom, axe, basket, crate."""
import pickle
import zebra_anim as ZA
ZA.COWS[0] = ('zebra', 150, -1.22, 2.22, 84, 0, 1.50, .30)                                # one of his cows sleeps in the barn and watches her
from zebra_anim import *
F0, F1 = 979, 1161; D2R = math.radians; q = random.Random(44); PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ph')
def bump(f, c, w): return max(0., 1 - ((f - c) / w) ** 2) ** 2 if abs(f - c) < w else 0.
KN = 'zf_lady_night'; HALO = (112, 118, 142); RS.S[KN] = {k: v for k, v in RS.S[KL].items() if k not in ('hat', 'hat_col', 'band')} | dict(brow_under=True); HT[KN] = HT[KL]; B5.SPEC[KN] = KN; T.DM[KN] = HT[KN] / 2.69; T.H[KN] = HT[KN]; D = HT[KN] / 2.69
FX = lambda y: float(np.interp(y, [-4.1, -3.05, -2.0, -.95, .10, 1.15, 2.0], [3.80, 3.86, 3.94, 4.05, 4.20, 4.40, 4.5]))      # the fence between the two farms
SY = -.42; ST = V((FX(SY) + .62, SY, 0)); LD = V((FX(SY) - .80, SY, 0)); IN = V((.10, .35, .03)); RAIL = .80
BX0, BX1, BY0, BY1, EV, RG = -3.6, 2.2, -2.25, 2.95, 2.95, 4.7; DY0, DY1, DH = -1.15, 1.65, 2.55; CH = V((.80, 1.10, .02)); BK = V((-1.02, .02, .38)); BS_ = 1.30
UP0, TOP_, FALL, LAND, RUN0, RUN1 = 989, 1004, 1011, 1022, 1030, 1060                      # words: climbs 998, over 1005, fence 1016, steal 1027, secret 1040, looks 1060, spray 1070, looks 1091, net 1101, only 1123, bucket 1135, paint 1145-1155
TH = [(1070, 'boot'), (1081, 'can'), (1092, 'gnome'), (1103, 'plunger')]; SEE = 1114


_ball, _box, MC = ball, box, {}
def _copy(k, fn, mat):                                                                     # one mesh, many copies: much faster than the add operator in a full scene
    if k not in MC: o = fn(); MC[k] = o.data.copy(); MC[k].materials.clear(); bpy.data.objects.remove(o)
    m = MC[k].copy(); m.materials.append(mat); o = bpy.data.objects.new(m.name, m); bpy.context.collection.objects.link(o); return o
def ball(loc, r, mat, s=(1, 1, 1), seg=32): o = _copy(seg, lambda: _ball((0, 0, 0), 1, mat, (1, 1, 1), seg), mat); o.location = loc; o.scale = [r * v for v in s]; return o
def box(c, size, mat): o = _copy('b', lambda: _box((0, 0, 0), (1, 1, 1), mat), mat); o.location = c; o.scale = size; return o


# ------------------------------------------------------------------ the built set is kept in a file: the next start takes seconds
class Pk(pickle.Pickler):
    def persistent_id(self, o):
        if isinstance(o, bpy.types.Object): return ('o', o.name)
        if isinstance(o, bpy.types.Mesh): return ('m', o.name)
        if isinstance(o, bpy.types.Node): return ('zb', '')
class Up(pickle.Unpickler):
    def persistent_load(self, i): return bpy.data.objects[i[1]] if i[0] == 'o' else bpy.data.meshes[i[1]] if i[0] == 'm' else next(n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.name == 'zb')
def saved(fn, path):
    if '--new' in A_ or not os.path.exists(path + '.blend'):
        sc = fn(); d = {}
        for k, v in G.items():
            try: import io; Pk(io.BytesIO()).dump(v); d[k] = v
            except Exception as ex: print('not kept', k, ex)
        for m in {v.data for v in d.values() if isinstance(v, bpy.types.Object) and v.data and v.type == 'MESH'}: pass
        Pk(open(path + '.pkl', 'wb')).dump(d); bpy.ops.file.pack_all() if False else None; bpy.ops.wm.save_as_mainfile(filepath=path + '.blend', relative_remap=False, copy=True); return sc
    bpy.ops.wm.open_mainfile(filepath=path + '.blend'); G.clear(); G.update(Up(open(path + '.pkl', 'rb')).load()); BA.G.pop('cards', None); sc = bpy.context.scene; r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); sc.cycles.samples = int(opt('--samples', 8)); return sc


# ------------------------------------------------------------------ real things from Poly Haven
def phl(n, only=None):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='%s/%s/%s.gltf' % (PH, n, n)); bpy.context.view_layer.update(); r = []
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type == 'MESH' and (only is None or any(o.name.startswith(k) for k in only)): m = o.data.copy(); m.transform(o.matrix_world); r.append((o.name, m))
        bpy.data.objects.remove(o)
    return r
def thing(n, h, mid=False, only=None, ax=2):
    """Real model on one empty, height h; origin = middle of the bottom (or the middle)."""
    ms = [m for _, m in phl(n, only)]; lo, hi = bbox(ms); k = h / (hi[ax] - lo[ax]); c = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2 if mid else lo.z)); return grp(n, [put(m, Matrix.Scale(k, 4) @ Matrix.Translation(-c)) for m in ms])
def at(e, p, rz=0., rx=0., ry=0.): e.location = p; e.rotation_euler = (rx, ry, rz); return e


def sky_night(sc):
    nt = sc.world.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); src = bg.inputs[0].links[0].from_socket; N, L = nt.nodes.new, nt.links.new
    bw = N('ShaderNodeSeparateColor'); L(src, bw.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = .10; mr.inputs[2].default_value = .85; L(bw.outputs[0], mr.inputs[0])                                                     # red channel = clouds
    g = N('ShaderNodeNewGeometry'); z = N('ShaderNodeSeparateXYZ'); L(g.outputs['Incoming'], z.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .0, (.085, .150, .43, 1), .75, (.012, .026, .125, 1); ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(z.outputs[2], ab.inputs[0]); L(ab.outputs[0], r.inputs[0])
    mx = N('ShaderNodeMixRGB'); mx.inputs[2].default_value = (.17, .25, .56, 1); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.inputs[1].default_value = .62; L(mr.outputs[0], f.inputs[0]); L(f.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[1]); L(mx.outputs[0], bg.inputs[0])
def stars():
    rr = random.Random(9); v, f = [], []
    for _ in range(420):
        a, el = rr.uniform(0, 2 * pi), math.asin(rr.uniform(.10, .97)); d = V((cos(a) * cos(el), sin(a) * cos(el), sin(el))); c = d * 600; u = d.cross(V((0, 0, 1))).normalized(); w = d.cross(u); s = rr.choice((.8, 1.0, 1.0, 1.4, 2.0)); k = len(v); v += [c + (u * cos(t) + w * sin(t)) * s for t in np.arange(6) * pi / 3]; f.append(tuple(range(k, k + 6)))
    mesh('stars', v, f, flat('star', (.85, .90, 1.0), .5, emit=1.0)); 
MOON = V((sin(D2R(-12)) * cos(D2R(29.5)), cos(D2R(-12)) * cos(D2R(29.5)), sin(D2R(29.5))))


# ------------------------------------------------------------------ his barn, with an inside
def barn_():
    rd = [P('nbr%d' % i, 'wood_planks', .9, c, .8) for i, c in enumerate(((.62, .13, .09), (.52, .10, .07), (.70, .17, .11)))]; wn = [P('nbw%d' % i, 'wood_planks', .8, c, .8) for i, c in enumerate(((.66, .44, .26), (.52, .34, .20), (.78, .53, .32)))]; wt = P('nbt', 'wood_planks', .8, (.92, .86, .76), .5); bm_ = P('nbb', 'wood_planks', .6, (.42, .26, .15), .8); rf = P('nrf', 'wood_planks', .9, (.40, .32, .30), .8); rr = random.Random(2); my = (BY0 + BY1) / 2
    top = lambda y: EV + (RG - EV) * (1 - abs(y - my) / ((BY1 - BY0) / 2))
    def board(x, y, z0, z1, w, ax, m, t=.035): box((x, y, (z0 + z1) / 2), (t, w - .010, z1 - z0) if ax == 'y' else (w - .010, t, z1 - z0), m)
    n = 26; w = (BY1 - BY0) / n
    for i in range(n):
        y = BY0 + w * (i + .5); z0 = DH if DY0 < y < DY1 else 0; board(BX1 + .02, y, z0, top(y) - .02, w, 'y', rr.choice(rd)); board(BX1 - .03, y, z0, top(y) - .02, w, 'y', rr.choice(wn))
        if -.95 < y < -.05: board(BX0, y, 0, 1.45, w, 'y', rr.choice(wn)); board(BX0, y, 2.25, top(y) - .02, w, 'y', rr.choice(wn))
        else: board(BX0, y, 0, top(y) - .02, w, 'y', rr.choice(wn))
    n = 29; w = (BX1 - BX0) / n
    for i in range(n):
        x = BX0 + w * (i + .5)
        for y in (BY0, BY1): board(x, y, 0, EV, w, 'x', rr.choice(wn)); board(x, y + (.04 if y > 0 else -.04), 0, EV, w, 'x', rr.choice(rd))
    # white frame of the door, two wide doors with a cross, open
    for y in (DY0 - .06, DY1 + .06): box((BX1 + .02, y, DH / 2 + .06), (.12, .13, DH + .12), wt)
    box((BX1 + .02, (DY0 + DY1) / 2, DH + .10), (.12, DY1 - DY0 + .40, .15), wt)
    for s in S1:                                                                           # white edge under the roof
        a, b = V((BX1 + .10, my, RG + .02)), V((BX1 + .10, my + s * ((BY1 - BY0) / 2 + .35), EV - .20)); o = box((a + b) / 2, ((b - a).length, .06, .16), wt); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
        a, b = V(((BX0 + BX1) / 2, my, RG + .07)), V(((BX0 + BX1) / 2, my + s * ((BY1 - BY0) / 2 + .40), EV - .16)); o = box((a + b) / 2, (BX1 - BX0 + .5, (b - a).length, .06), rf); o.rotation_euler = (math.atan2(b.z - a.z, b.y - a.y), 0, 0)
        for x in np.linspace(BX0 + .3, BX1 - .35, 6): a2, b2 = V((x, my, RG - .06)), V((x, my + s * (BY1 - BY0) / 2, EV - .06)); o = box((a2 + b2) / 2, ((b2 - a2).length, .08, .12), bm_); o.rotation_euler = (b2 - a2).to_track_quat('X', 'Z').to_euler()
    for x in (BX0 + .25, -.75, BX1 - .20):
        box((x, my, 2.72), (.15, BY1 - BY0, .17), bm_)
        for y in (BY0 + .12, BY1 - .12): box((x, y, EV / 2), (.15, .15, EV), bm_)
    for y in (-.95, -.05): box((BX0 + .03, y, 1.85), (.07, .06, .86), wt)
    for z in (1.45, 1.85, 2.25): box((BX0 + .03, -.5, z), (.07, .92, .05), wt)
    box((-3.0, my, 2.22), (1.20, BY1 - BY0, .07), wn[0]); box((-2.42, my, 2.20), (.08, BY1 - BY0, .18), bm_)
    # stall of the cow
    for z in (.48, .88): box((-1.17, 1.60, z), (2.95, .05, .13), wn[2])
    for x in (-2.6, .30): box((x, 1.62, .55), (.12, .12, 1.10), bm_)
def door_(m, wt):
    W_, H_ = (DY1 - DY0) / 2, DH - .04
    for i in range(6): box((0, W_ * (i + .5) / 6, H_ / 2 + .03), (.05, W_ / 6 - .008, H_), m[i % 3])
    for z in (.12, H_ / 2, H_ - .06): box((.0, W_ / 2, z), (.09, W_, .11), wt)
    for z0, z1 in ((.17, H_ / 2 - .05), (H_ / 2 + .05, H_ - .11)):
        a, b = V((0, .06, z0)), V((0, W_ - .06, z1)); o = box((a + b) / 2, ((b - a).length, .075, .09), wt); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
def bale(m, sm):
    rr = random.Random(5); box((0, 0, .22), (.92, .46, .43), m); v, f = [], []
    for _ in range(1500):
        ax = rr.choice((0, 0, 1, 2, 2)); s = rr.choice(S1); p = V((rr.uniform(-.46, .46), rr.uniform(-.23, .23), rr.uniform(0, .44))); p[ax] = ((.46 * s, .23 * s, .44)[ax]) if ax < 2 else .435; d = V([rr.uniform(-1, 1) for _ in range(3)]).normalized() * rr.uniform(.03, .08); d[ax] = abs(d[ax]) * (.7 if ax == 2 else .7 * s); w = d.cross(V((.3, .5, .8))).normalized() * .0035; k = len(v); v += [p - d * .4 - w, p - d * .4 + w, p + d + w * .5, p + d - w * .5]; f.append((k, k + 1, k + 2, k + 3))
    mesh('blh', v, f, sm); tw = flat('twn', (.35, .16, .05), .8); [sweep('blt', [(x, -.236, .0), (x, -.240, .445), (x, .240, .445), (x, .236, 0)], .008, tw, 6) for x in (-.22, .22)]
def straw(m):
    rr = random.Random(6); v, f = [], []
    for _ in range(5200):
        x, y = rr.uniform(BX0 + .1, BX1 + .9), rr.uniform(BY0 + .1, BY1 - .1)
        if x > BX1 and not DY0 < y < DY1: continue
        a = rr.uniform(0, 6.28); l = rr.uniform(.03, .10); d = V((cos(a), sin(a), rr.uniform(-.1, .25))) * l; w = V((-sin(a), cos(a), 0)) * .0035; p = V((x, y, .030)); k = len(v); v += [p - w, p + w, p + d + w, p + d - w]; f.append((k, k + 1, k + 2, k + 3))
    mesh('strw', v, f, m)


def buck(zn, blk):
    """Zinc bucket full of black paint, thin runs of paint stuck to the wall, handle hanging at the back."""
    lathe('bk', [(0, 0), (.118, 0), (.122, .012), (.160, .27), (.166, .283), (.170, .287), (.166, .292), (.158, .290), (.152, .27), (.146, .235)], zn, 72); lathe('bkp', [(0, .276), (.1535, .276)], blk, 72); [lathe('bkr', [(.1205 + h * .146, h - .007), (.127 + h * .146, h), (.1205 + h * .146, h + .007)], zn, 72) for h in (.07, .19)]
    sweep('bkh', [(-.168 * cos(a), .02 + .155 * sin(a), .27 - .10 * sin(a)) for a in np.linspace(0, pi, 24)], .006, zn, 8); rr = random.Random(8)
    for i, a in enumerate((-2.75, -2.3, -2.05, -1.5, -1.15, -.55, -.2)):
        l = (.07, .16, .10, .19, .06, .13, .09)[i]; w = (.010, .012, .009, .014, .010, .012, .009)[i]; wr = lambda z: .1205 + .146 * z; pt = [(.150, .283), (.163, .2945), (.171, .288)] + [(wr(z) + .0015, z) for z in np.linspace(.268, .285 - l, 12)]; sweep('drp', [(r * cos(a), r * sin(a), z) for r, z in pt], lambda t, w=w: w * (1 + .45 * max(0, (t - .72) / .28)) * (1 if t < .995 else .55), blk, 14)
def build_n():
    sc = build(); G['zb'].outputs[0].default_value = .60; bpy.context.view_layer.update()
    # clear his yard: the barn stands here; things of the day are put away
    for k in ('cup', 'tub', 'crown', 'bfe'): G[k].location = HID
    for o in (*G['drops'], *G['drip'], *G['pdr'], G['mlk'], G['bhd'], G['ros']): o.location = HID
    G['zeb'].hide_render = True
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.parent or o in [c['o'] for c in G['cows']]: continue
        n = o.data.name; g_ = n.startswith(('gp', 'ball', 'st', 'Sphere', 'gh', 'sun')); c = o.matrix_world.translation if g_ else o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8); dm = max(o.dimensions)
        if dm > 3: continue
        if BX0 - .3 < c.x < BX1 + .30 and BY0 - .3 < c.y < BY1 + .3 and c.z < 2: o.hide_render = True
        elif g_ and dm < 1.2 and (BX1 < c.x < BX1 + .75 and DY0 < c.y < DY1 or any(abs(c.x - x.x) < .50 and -.55 < c.y - x.y < .20 for x in (ST, LD))):
            if n.startswith('gp') and c.x > BX1 + .8: o.scale = (o.scale.x, o.scale.y, o.scale.z * .28)
            else: o.hide_render = True
    gp = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.name.startswith('gp') and not o.hide_render and max(o.dimensions) < 1.2][:40]
    for i in range(74):
        t = i / 73; x, y = (BX1 + .15 + .62 * min(1, t * 3), DY0 - .13) if t < 1 / 3 else (BX1 + .86, lerp(DY0, DY1, (t - 1 / 3) * 3)) if t < 2 / 3 else (BX1 + .15 + .62 * (1 - (t - 2 / 3) * 3), DY1 + .12)
        c = q.choice(gp).copy(); bpy.context.collection.objects.link(c); c.location = (x + q.uniform(-.10, .10), y + q.uniform(-.10, .10), 0); c.rotation_euler = (0, 0, q.uniform(0, 6)); c.scale = (q.uniform(.4, .6),) * 2 + (q.uniform(.25, .5),)
    for i in range(150):                                                                   # short grass on the empty green where she lands and runs
        x, y = q.uniform(2.95, 5.4), q.uniform(-2.7, .9); near = any(abs(x - w.x) < .42 and -.60 < y - w.y < .22 for w in (ST, LD))
        if x < BX1 + 1.0 and DY0 < y: continue
        c = q.choice(gp).copy(); bpy.context.collection.objects.link(c); c.location = (x, y, -.01); c.rotation_euler = (0, 0, q.uniform(0, 6)); c.scale = (q.uniform(.7, 1.0),) * 2 + (q.uniform(.16, .22) if near else q.uniform(.40, .65),)
    # light: blue night, big moon behind, warm lantern
    sky_night(sc); stars(); mm = bpy.data.materials.new('moon'); mm.use_nodes = True; nt = mm.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; tc, ns, rp, em, ot = [N_('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'ValToRGB', 'Emission', 'OutputMaterial')]; ns.inputs['Scale'].default_value = 1.9; ns.inputs['Detail'].default_value = 3; e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .40, (.70, .62, .44, 1), .56, (1.0, .92, .70, 1); [nt.links.new(a, b) for a, b in ((tc.outputs['Object'], ns.inputs['Vector']), (ns.outputs[0], rp.inputs[0]), (rp.outputs[0], em.inputs[0]), (em.outputs[0], ot.inputs[0]))]; o = ball(MOON * 560, 31, mm, seg=48)
    hm = bpy.data.materials.new('halo'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; tc, gr, rp, em, tr, ad, ot = [N_('ShaderNode' + k) for k in ('TexCoord', 'TexGradient', 'ValToRGB', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]; gr.gradient_type = 'SPHERICAL'; rp.color_ramp.interpolation = 'EASE'; e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0, (0, 0, 0, 1), .95, (.17, .20, .30, 1); x_ = e.new(.45); x_.color = (.035, .045, .08, 1); [nt.links.new(a, b) for a, b in ((tc.outputs['Object'], gr.inputs[0]), (gr.outputs[0], rp.inputs[0]), (rp.outputs[0], em.inputs[0]), (em.outputs[0], ad.inputs[0]), (tr.outputs[0], ad.inputs[1]), (ad.outputs[0], ot.inputs[0]))]
    h = mesh('halo', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], hm); h.location = MOON * 555; h.scale = (150,) * 3; h.rotation_euler = MOON.to_track_quat('Z', 'Y').to_euler()
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        if l.data.type == 'SUN': l.data.energy = 2.8; l.data.color = (.42, .60, 1.0); l.data.angle = D2R(1.2); l.rotation_euler = V((.40, .52, .66)).to_track_quat('Z', 'Y').to_euler()
        else: l.data.energy = 75; l.data.color = (.50, .66, 1.0)
    def lamp(n, e, col, r, loc, kind='POINT'): d = bpy.data.lights.new(n, kind); d.energy = e; d.color = col; o = bpy.data.objects.new(n, d); bpy.context.collection.objects.link(o); o.location = loc; o.visible_glossy = n not in ('inside', 'up', 'win'); (setattr(d, 'size', r) if kind == 'AREA' else setattr(d, 'shadow_soft_size', r)); return o
    G['lamp'] = lamp('lant', 55, (1.0, .56, .22), .07, HID); G['roof'] = lamp('inside', 90, (1.0, .66, .36), 3.0, ((BX0 + BX1) / 2, .4, 2.62), 'AREA'); G['spot'] = lamp('spot', 0, (1.0, .72, .40), .10, BK + V((.75, -.9, 1.7)), 'SPOT'); G['spot'].data.spot_size = D2R(38); G['spot'].data.spot_blend = .8; G['spot'].rotation_euler = (BK + V((0, 0, .25)) - G['spot'].location).to_track_quat('-Z', 'Y').to_euler(); G['up'] = lamp('up', 38, (1.0, .62, .32), 1.6, (-.6, .3, 1.7), 'AREA'); G['up'].rotation_euler = (pi, 0, 0); lamp('win', 70, (.42, .60, 1.0), .9, (BX0 + .25, -.5, 1.9), 'AREA').rotation_euler = V((-1, 0, .35)).to_track_quat('Z', 'Y').to_euler()
    # fence between the farms, one longer piece in front
    pw, ps = bpy.data.materials['pwf'], bpy.data.materials['pstw']; pts = [(FX(y), y) for y in (1.15, .10, -.95, -2.0, -3.05, -4.1)]; [(box((x, y, .45), (.11, .11, .96), ps), box((x, y, .95), (.17, .17, .045), ps)) for x, y in pts]
    for (x0, y0), (x1, y1) in zip([(4.5, 2.0)] + pts, pts):
        for h_ in (.34, RAIL - .06): a, b = V((x0, y0, h_)), V((x1, y1, h_)); o = box((a + b) / 2, ((b - a).length - .004, .045, .12), pw); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
    a, b = V((BX1 + .08, 2.0, .40)), V((2.98, 2.0, .40)); box((a + b) / 2, ((b - a).length, .035, .12), pw)
    # the barn and everything in it
    barn_(); m3 = [bpy.data.materials['nbr%d' % i] for i in range(3)]; wt = bpy.data.materials['nbt']; G['dl'] = grp('dl', made(lambda: door_(m3, wt))); at(G['dl'], (BX1 + .10, DY0, 0), D2R(-172)); G['dr'] = grp('dr', made(lambda: door_(m3, wt))); G['dr'].location = (BX1 + .10, DY1, 0)
    fl_ = P('nfl', 'gravel_floor_02', 1.6, (.62, .44, .28), .6); W.grid('bfl', BX0, BX1 + .55, BY0, BY1, 12, 10, lambda x, y: .022, fl_); st = flat('strw', (.80, .56, .18), .7); st2 = BS.tex_mat('hay', 'noise', (.42, .26, .06), (.74, .52, .16), scale=26); straw(st)
    bl = made(lambda: bale(st2, st)); E0 = grp('bale0', bl); at(E0, (-3.0, -1.72, .02), .05); BL = [(-2.95, -1.72, .46, -.12), (-2.0, -1.85, .02, .10), (-3.15, -1.05, .02, 1.5), (-1.02, -1.92, .02, -.06), (-1.5, -1.90, .46, .08), (-2.25, -1.86, .90, .06), (1.60, 2.55, .02, .08), (1.6, 2.6, .46, -.1), (-3.2, .42, .02, 1.6), (-3.2, .42, .46, 1.5)] + [(-2.95, y, 2.26, r) for y, r in ((-1.6, 1.5), (-.75, 1.65), (.2, 1.5), (1.15, 1.6), (2.1, 1.45))] + [(-3.0, y, 2.70, r) for y, r in ((-1.2, 1.6), (.7, 1.5), (1.65, 1.62))]
    for x, y, z, r in BL:
        M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r, 4, 'Z')
        for o in bl: c = o.copy(); c.parent = None; bpy.context.collection.objects.link(c); c.matrix_world = M_ @ o.matrix_basis
    at(thing('wooden_ladder', 2.3), (-3.05, .95, .02), 1.45, 0, 0); at(thing('rusted_spade_01', 1.25), (-.25, BY0 + .13, .35)); at(thing('wooden_broom', 1.35), (.45, BY0 + .16, .03), .2, .06); at(thing('wooden_axe', .95), (.12, BY0 + .10, .95)); at(thing('garden_hose_wall_mounted_01', .5), (.95, BY0 + .10, 1.25)); pass
    at(thing('barrel_03', .85), (.95, 2.56, .02), 1.4); at(thing('wooden_barrels_01', .55, only=('wooden_barrels_01_barrel01',)), (1.55, 2.50, .90), .2)
    def cr2(): w1, w2 = P('cr2', 'wood_planks', .5, (.95, .66, .38), .6), bpy.data.materials['nbb']; [box((x, y, .18), (.055, .055, .35), w2) for x in (-.36, .36) for y in (-.27, .27)]; [(box((0, s * .285, z), (.76, .025, .098), w1), box((s * .375, 0, z), (.025, .56, .098), w1)) for s in S1 for z in (.065, .175, .285)]; [box((x, 0, .352), (.146, .60, .022), w1) for x in (-.30, -.15, 0, .15, .30)]
    at(grp('cr2', made(cr2)), (BK.x, BK.y, .02), .30); rp_ = flat('rpe', (.52, .36, .17), .85); mt_ = flat('irn', (.16, .15, .16), .4, metal=.8)
    def coil(): [sweep('col', [((.17 + .012 * sin(3 * i)) * cos(a), (.17 + .012 * cos(5 * i)) * sin(a), .018 + .026 * i) for a in np.linspace(0, 6.2832, 30)], .015, rp_, 8) for i in range(5)]
    [at(c_, p_, 0, *r_) for c_, p_, r_ in ((grp('coil2', made(coil)), (1.70, BY0 + .12, 1.75), (pi / 2, 0)), (grp('coil3', made(coil)), (-.75, -.70, 2.42), (0, pi / 2)), (grp('coil4', made(coil)), (-.75, 1.05, 2.40), (0, pi / 2)))]
    for y, l in ((-1.45, .30), (.25, .22), (1.75, .34)): sweep('hk', [(-.75, y, 2.66), (-.75, y, 2.66 - l)], .009, rp_, 6)
    for y, l, n_ in ((-1.45, .30, 'wooden_bucket_01'), (.25, .22, 'wicker_basket_01'), (1.75, .34, 'watering_can_metal_01')): h1 = {'wooden_bucket_01': .36, 'wicker_basket_01': .20}.get(n_, .30); at(thing(n_, h1), (-.75, y, 2.66 - l - h1 + .01), .5 * y)
    ms = phl('treasure_chest'); lo, hi = bbox([m for _, m in ms]); k = .98 / (hi.x - lo.x); c = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); print('CHEST', lo, hi); body = [m for n, m in ms if 'lid' not in n and 'lock' not in n]; li = [m for n, m in ms if 'lid' in n]; bb = bbox(body); hz_ = V((0, bb[1].y, bb[1].z)); R0 = Matrix.Scale(k, 4)
    G['chest'] = grp('chest', [put(m, R0 @ Matrix.Translation(-c)) for m in body] + [put(m, R0 @ Matrix.Translation(-c) @ Matrix.Translation(hz_) @ Matrix.Rotation(D2R(-105), 4, 'X') @ Matrix.Translation(-hz_)) for m in li]); at(G['chest'], CH, D2R(62)); G['cht'] = k * (bb[1].z - lo.z)
    G['boot'] = thing('rubber_boots', .36, True, ('rubber_boots_l',)); G['can'] = thing('watering_can_metal_01', .34, True); G['gnome'] = thing('garden_gnome', .44, True); G['plunger'] = thing('plunger', .52, True); G['boot2'] = thing('rubber_boots', .36, False, ('rubber_boots_r',)); at(G['boot2'], (1.45, 1.75, .02), 2.0)
    zn = flat('znc2', (.50, .53, .56), .32, metal=.85); blk = flat('bpt2', (.004, .004, .005), .05); G['bk'] = grp('bkt', made(lambda: buck(zn, blk))); at(G['bk'], BK, .4); G['bk'].scale = (BS_,) * 3
    hd = P('brw2', 'wood_planks', .4, (1.0, .66, .34), .5); G['pb'] = grp('pbr', made(lambda: [box((.21, 0, .0), (.30, .034, .020), hd), box((.37, 0, .0), (.05, .046, .022), hd), box((.035, 0, .0), (.075, .090, .026), zn)] + [box((-.045 - .012 * (j % 2), -.036 + .012 * j, -.003), (.10, .0125, .020), blk) for j in range(7)])); G['pb'].location = BK + V((.03, .115, .295 * BS_ + .012)); G['pb'].rotation_euler = (0, .0, -.35); G['pb'].scale = (1.2,) * 3
    n, m_ = 22, 60; v = [(0, 0, 0)] + [(.153 * i / n * cos(j * 2 * pi / m_), .153 * i / n * sin(j * 2 * pi / m_), 0) for i in range(1, n + 1) for j in range(m_)]; f = [(0, 1 + j, 1 + (j + 1) % m_) for j in range(m_)] + [(1 + i * m_ + j, 1 + (i + 1) * m_ + j, 1 + (i + 1) * m_ + (j + 1) % m_, 1 + i * m_ + (j + 1) % m_) for i in range(n - 1) for j in range(m_)]; G['pnt'] = mesh('pnt', v, f, blk, True); G['pnt'].location = BK + V((0, 0, .2775 * BS_)); G['pnt'].scale = (BS_,) * 3; G['pv'] = np.array(v); G['dp'] = ball(HID[:], .016, blk, seg=16)
    # lantern, torn piece of the dress, fireflies, ramp of the zoo truck
    G['lan'] = thing('Lantern_01', .42); G['flm'] = ball(HID[:], .030, flat('flame', (1.0, .62, .18), .5, emit=6.0), (1, 1, 1.7), 16)
    for m in bpy.data.materials:
        if 'antern' in m.name and 'glass' in m.name.lower(): b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); [m.node_tree.links.remove(l) for l in list(b.inputs['Alpha'].links)]; b.inputs['Alpha'].default_value = .12
    rg = flat('rag', (.66, .025, .04), .75); G['rag'] = mesh('rag', [(0, 0, 0)] * 15, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)], rg, True)
    ff = flat('ffl', (1.0, .80, .10), .5, emit=1.25); G['ff'] = [ball(HID[:], .017, ff, seg=8) for _ in range(34)]; G['fv'] = [(q.uniform(2.6, 7.2), q.uniform(.45, 4.8), q.uniform(.35, 1.9), q.uniform(0, 6.28), q.uniform(.03, .07)) for _ in G['ff']]
    tx = -1.6; G['truck'].location = (tx, LY - .1, hz(tx, LY) + .03); bpy.context.view_layer.update(); M4 = G['truck'].matrix_world; bd = M4 @ G['bed']; b0 = V((bd.x + 1.25, bd.y - .05, bd.z)); b1 = V((bd.x + 2.75, bd.y - .30, hz(bd.x + 2.75, bd.y) + .06)); o = box((b0 + b1) / 2, ((b1 - b0).length, .95, .05), wt); o.rotation_euler = (b1 - b0).to_track_quat('X', 'Z').to_euler()
    for i in range(6): p = b0.lerp(b1, (i + .5) / 6) + V((0, 0, .04)); c = box(p, (.06, .95, .04), bpy.data.materials['nbb']); c.rotation_euler = o.rotation_euler
    lamp('trk', 90, (1.0, .70, .36), .25, bd + V((.4, -1.9, 1.7)))
    fc = [flat('fl4%d' % i, c, .55) for i, c in enumerate(((.95, .93, .88), (.97, .62, .05), (.92, .30, .42)))]; gn = flat('fgs', (.10, .32, .04), .7); rr = random.Random(12); import wifi_road as WR
    pr = [made(lambda i=i: [ball((.045 * cos(a), .045 * sin(a), .17), .031, fc[i], (1, 1, .45), 10) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .178), .024, fc[1 if i != 1 else 2], seg=10), sweep('st', [(0, 0, 0), (.01, 0, .17)], .006, gn, 5)]) for i in range(3)]; FL = [[], [], []]
    for _ in range(300):
        x, y = rr.uniform(2.5, 7.0), rr.uniform(-3.4, 1.6)
        if any(abs(x - w_.x) < .46 and -.62 < y - w_.y < .25 for w_ in (ST, LD)) or abs(x - FX(y)) < .12 or x < 3.0 and y > DY0 - .1 or any((V((x, y, 0)) - V((c_[0], c_[1], 0))).length < 1.0 for c_ in (COWS[4][2:4],)): continue
        FL[rr.choice((0, 0, 1, 2))].append((x, y, hz(x, y), rr.uniform(0, 360), rr.uniform(.85, 1.35)))
    for p, l in zip(pr, FL): WR.dup_now(p, l); [setattr(o, 'location', HID) for o in p]
    return sc


# ------------------------------------------------------------------ camera: ONE smooth path
KEYS = [(968, (6.12, -3.22, .60), (4.86, -.40, 1.02), 1.2, 3.0, .98), (985, (5.88, -3.12, .68), (4.70, -.40, 1.06), 1.0, 2.9, 1.0), (1000, (5.28, -2.98, 1.10), (4.34, -.40, 1.32), .5, 2.7, 1.04), (1012, (4.50, -2.92, 1.46), (3.86, -.40, 1.28), 0, 2.7, 1.0), (1024, (3.92, -2.72, 1.46), (3.36, -.34, 1.04), -.4, 2.7, .97), (1040, (3.66, -1.98, 1.36), (2.42, .02, 1.02), -.6, 2.7, .96), (1056, (3.12, -1.14, 1.30), (.72, .42, 1.02), -.4, 2.7, .96), (1072, (2.52, -.72, 1.28), (.20, .47, 1.04), 0, 2.4, 1.0), (1090, (2.22, -.94, 1.29), (.18, .46, 1.07), .4, 2.3, 1.05), (1106, (2.02, -1.18, 1.31), (.02, .42, 1.04), .6, 2.4, 1.03), (1119, (1.62, -1.26, 1.28), (-.28, .28, .96), .5, 2.3, 1.0), (1132, (.74, -1.05, 1.20), (-.74, .10, .82), .2, 1.6, 1.02), (1144, (-.36, -.52, 1.10), (-.98, .00, .75), 0, .85, 1.0), (1152, (-.80, -.17, .97), (-1.03, -.01, .74), 0, .33, 1.0), (1158, (-.985, -.035, .815), (-1.035, -.005, .74), 0, .10, 1.0), (1166, (-1.01, -.022, .790), (-1.035, -.005, .74), 0, .07, 1.0)]
_t = np.array([k[0] for k in KEYS]); SPN = [CubicSpline(_t, np.array([np.atleast_1d(k[i]) for k in KEYS]), bc_type='natural') for i in (1, 2, 3, 4)]; LNN = PchipInterpolator(_t, [k[5] for k in KEYS])
def camera_n(f): return V(SPN[0](f)), V(SPN[1](f)), float(SPN[2](f)[0]), max(.06, float(SPN[3](f)[0]))


# ------------------------------------------------------------------ acting
E['snk'] = dict(E['smug'], eyes='half', mouth='smirk', brow=.0, one_up=False, look=-.7, tilt=.3); E['snk2'] = dict(E['snk'], look=.7); E['snk3'] = dict(E['snk'], mouth='line', look=-.6); E['oops'] = dict(E['shocked'], mouth='o', pupil=(-.4, -.4)); E['dig'] = dict(E['smug'], eyes='half', mouth='teeth', brow=-.02, one_up=False, tilt=.5, pupil=(.7, -.6)); E['dig2'] = dict(E['dig'], mouth='line'); E['whatb'] = dict(E['shocked'], mouth='o', pupil=(-.8, -.35))
def digc(f):
    """0 = hand deep in the chest, 1 = hand high after a throw."""
    v = 0.
    for t0, _ in TH: v = max(v, E_(f, t0 - 5, t0 + 1) * (1 - E_(f, t0 + 3, t0 + 7)))
    return v * E_(f, RUN1, RUN1 + 2)
def lady_n(f, cam):
    """place, angle, pose, face; also G['lh'] = lantern hand (picture units), G['rh'] = the other hand."""
    k = KN; b = sin(f * .2); lk = .84; P_ = V((0, 0, 0)); Pr = dict(RR.idle(0), breathe=0, halo=HALO)
    if f < RUN0:                                                                           # over the fence
        up = E_(f, UP0, TOP_); fa = seg(f, FALL, LAND); xt = FX(SY); wob = sin((f - TOP_) * .9) * bump(f, 1009, 7); x = lerp(ST.x, xt + .02, E_(f, UP0 + 2, TOP_)); x = lerp(x, LD.x, ease(fa)); z = .045 + (RAIL - .045) * up; z = z if f < FALL else RAIL + .42 * 4 * fa * (1 - fa) * .55 - (RAIL - .045) * fa ** 1.6
        hd = .04 + .012 * b + .24 * bump(f, 995, 8) + .16 * up * (1 - seg(f, FALL, FALL + 4)) + .30 * bump(f, LAND + 3, 7) + .04 * E_(f, 1026, 1030); ang = 318 - 14 * E_(f, 984, 992) - 6 * fa; Pr['lean_side'] = -4 + 2 * b - 8 * bump(f, 998, 9) + 9 * wob - 9 * bump(f, FALL + 5, 8) + 6 * bump(f, LAND + 3, 7); Pr['hip_dy'] = hd; Pr['head_dy'] = -.02 * b + .05 * bump(f, LAND + 4, 6)
        kl = .5 * hd; step = bump(f, 992, 9); fly = sin(pi * fa); Pr['legs'] = {1: [(.14 + .10 * fly, .46 - kl - .18 * step, .14 + .10 * hd + .22 * step), (.15 + .12 * fly, 1 - hd / lk - .34 * step - .22 * fly, .10 * step + .20 * fly)], -1: [(-.12 - .08 * fly, .46 - kl, .12 + .10 * hd), (-.14 - .14 * fly, 1 - hd / lk - .10 * fly, -.12 * fly)]}
        P_ = V((x, SY, z)); lh = (-.84 + .05 * wob, 1.50 + .05 * b + .12 * fly + .10 * wob); rh = (lerp(.72, .80, up), lerp(.95, 1.35, up) + .22 * fly + .18 * abs(wob)); e = 'snk' if f < 987 else blink(f, 987, 'snk', 'snk3') if f < 1006 else blink(f, 1006, 'snk3', 'oops') if f < 1026 else blink(f, 1027, 'oops', 'snk')
    elif f < RUN1 + 1:                                                                     # quick big tiptoe steps into the barn
        u = seg(f, RUN0, RUN1); uu = lerp(u, ease(u), .55); A0, A1 = LD, IN; P_ = A0.lerp(A1, uu); P_.y += .10 * sin(pi * uu); dist = (A1 - A0).length * uu; ph = 2 * pi * dist / 1.42; amp = min(1, u * 8, (1 - u) * 7); hd = .10 + .05 * cos(2 * ph) * amp - .05 * (1 - amp); ang = lerp(298, 300, u) if u < .82 else lerp(300, 400, E_(f, RUN1 - 6, RUN1 + 1)); Pr['hip_dy'] = hd; Pr['lean_side'] = -8 * amp + 3 * sin(ph) * amp; Pr['head_dy'] = .03 * sin(2 * ph) * amp
        L_ = {}
        for s in S1: w = ph + (0 if s > 0 else pi); lift = max(0, sin(w)) * amp; fz = .34 * cos(w) * amp * -1; L_[s] = [(s * .10, .44 - .5 * hd - .20 * lift, .12 + .5 * fz + .20 * lift), (s * .10, 1 - hd / lk - .26 * lift, fz)]
        Pr['legs'] = L_; P_.z = .045 + .02 * abs(sin(ph)) * amp; lh = (-.86, 1.46 + .06 * sin(2 * ph) * amp); rh = (.60, 1.20 + .08 * cos(2 * ph)); e = 'snk' if f < 1050 else blink(f, 1050, 'snk', 'dig2')
    else:                                                                                  # throws his things out, then sees the bucket
        c_ = digc(f); sr = E_(f, RUN1, RUN1 + 5) * (1 - E_(f, 1107, 1112)); see = E_(f, SEE - 4, SEE + 4); ang = lerp(40, -30, see) % 360; P_ = IN + V((0, 0, .015)); hd = .07 + .10 * sr * (1 - c_) + .012 * b + .07 * bump(f, SEE + 6, 8); Pr['hip_dy'] = hd; Pr['lean_side'] = 13 * sr * (1 - c_) - 7 * sr * c_ + 1.4 * b - 7 * see; Pr['head_dy'] = .03 * sr * (1 - c_) - .05 * bump(f, SEE + 2, 6)
        Pr['legs'] = {s: [(s * .15, .46 - .5 * hd, .10), (s * .19, 1 - hd / lk, 0)] for s in S1}; lh = (-.80 + .04 * see, 1.52 + .05 * b - .16 * see); dg = (.98 + .05 * sin(f * 1.3), .66 + .05 * sin(f * 1.7)); hi_ = (.98, 1.92); rest = (.46, .84); rh = (lerp(lerp(rest[0], dg[0], sr), hi_[0], c_), lerp(lerp(rest[1], dg[1], sr), hi_[1], c_)); e = ('dig', 'dig2')[(f // 9) % 2] if f < SEE - 3 else blink(f, SEE - 2, 'dig2', 'whatb')
    ang %= 360; left = 1 if ang > 180 else -1; Pr['arms'] = {left: rch(k, Pr, ang, left, *lh, .12, .05), -left: rch(k, Pr, ang, -left, *rh, .12, .06)}; G['lh'], G['rh'] = lh, rh; return k, P_, ang, Pr, e
REST = {'boot': ((1.08, .60, .085), (pi / 2, 0, .7)), 'can': ((1.72, .95, .19), (0, 0, 2.2)), 'gnome': ((.80, .32, .245), (0, 0, .95)), 'plunger': ((1.80, 1.75, .05), (pi / 2, 0, 1.9))}


def apply_n(sc, f):
    cam, tgt, roll, foc = camera_n(f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2R(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(LNN(f)); c.data.clip_start = .03
    G['fill'].location = (cam.x + .8, min(-4.6, cam.y - 1.6), 3.4)
    for i, cw in enumerate(G['cows']): movecow(cw, (-.12 + .10 * sin(f * .045) + .30 * E_(f, 1070, 1080) - .25 * E_(f, 1112, 1124)) if i == 0 else .12 * sin(f * .045 + i), (-.30 + .05 * sin(f * .2)) if i == 0 else .16 + .04 * sin(f * .1 + i), sin(f * .12 + i), .012 * sin(f * .10 + i))
    G['cows'][4]['o'].location = HID; G['cows'][3]['o'].location = HID; L_ = lady_n(f, cam); k, P_, ang, Pr, e = L_; lh, rh = G['lh'], G['rh']; o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * HT[k]); o['rot'] = 0.; B5._old_place([o], tuple(cam))
    BA.card(0).hide_render = f > 1146
    # lantern hangs from her hand and swings
    hp = off_card(P_, D, cam, *lh, .09); sw = .16 * sin(f * .42) * (1 if f > RUN0 and f < RUN1 + 8 else .45); ln = G['lan']; dn = V((sin(sw), 0, -cos(sw))); ln.location = hp + dn * .395; ln.rotation_euler = (0, -sw, .4); fl = hp + dn * .275; G['flm'].location = fl; G['flm'].scale = [.030 * v for v in (1, 1, 1.7 + .25 * sin(f * 1.9))]; G['lamp'].location = fl + (cam - fl).normalized() * .16; G['lamp'].data.energy = 58 * (1 + .05 * sin(f * 1.3) + .04 * sin(f * 2.9))
    see = E_(f, SEE, SEE + 12); G['spot'].data.energy = 150 * see; G['roof'].data.energy = 95 - 25 * see; G['up'].data.energy = 38 - 10 * see
    G['dr'].rotation_euler = (0, 0, D2R(-30 - 125 + 22 * E_(f, 1046, 1060) - 22 + 3 * sin(f * .5) * math.exp(-max(0, f - 1058) / 8)))
    # thrown things: lie in the chest, go up with her hand, fly out to the right, land
    for t0, n in TH:
        g = G[n]; land, rr_ = REST[n]; T_ = 17.
        if f < t0 - 4: g.location = HID; continue
        if f <= t0: g.location = off_card(P_, D, cam, rh[0] + .06, rh[1] + .10, .10); g.rotation_euler = (.3, .4 * sin(f), .5); continue
        if 'p' + n not in G: cm = camera_n(t0)[0]; keep = G['lh'], G['rh']; a = lady_n(t0, cm); G['p' + n] = off_card(a[1], D, cm, G['rh'][0] + .06, G['rh'][1] + .10, .10); G['lh'], G['rh'] = keep
        u = min(1, (f - t0) / T_); p = G['p' + n].lerp(V(land), u); p.z += .62 * 4 * u * (1 - u) + .10 * abs(sin(pi * min(1, max(0, f - t0 - T_) / 7))); p += V((.6, .8, 0)) * (.42 * sin(pi * u)); g.location = p; g.rotation_euler = [lerp(a_ + 2 * pi * k_, a_, ease(u) * .4 + .6 * u) for a_, k_ in zip(rr_, (1, 1, .5))]
    # a piece of her dress stays on the fence post
    if f >= FALL:
        t = f - FALL; a0 = V((FX(-.95) + .03, -.95 - .09, .86)); v = []
        for i in range(5):
            for j in range(3): d = i / 4; v += [*(a0 + V((.02 + .17 * d, -.02 + .04 * d * sin(f * .5 + 3 * d), (j - 1) * (.050 - .012 * (i % 2) * (j != 1)) * (1 - .35 * d) - .05 * d + .030 * d * sin(f * .45 + 4 * d))))]
        G['rag'].data.vertices.foreach_set('co', v); G['rag'].data.update(); G['rag'].location = (0, 0, 0)
    else: G['rag'].location = HID
    for o, (x, y, z, ph, v) in zip(G['ff'], G['fv']): p = V((x + .35 * sin(f * v + ph), y + .3 * cos(f * v * .8 + ph), z + .18 * sin(f * v * 1.3 + 2 * ph))); on = .5 + .5 * sin(f * .16 + ph * 3); o.location = p if (p - cam).length > .9 and p.x > BX1 + .3 else HID; o.scale = [.003 + .010 * on] * 3
    # paint: a drop falls from the brush, rings on the surface
    d0 = 1138; t = f - d0; src = BK + V((-.10, .115, .295 * BS_ + .01)); zt = G['pnt'].location.z; pd = src - V((0, 0, .016 * max(0, t) + .004 * max(0, t) ** 2)); G['dp'].location = pd if t > -6 and pd.z > zt else HID; G['dp'].scale = [.016 * min(1, .3 + .1 * max(0, t + 6))] * 3
    mv = G['pv'].copy(); r = np.hypot(mv[:, 0] + .10 / BS_, mv[:, 1] - .115 / BS_); h_ = max(0, f - d0 - 2); mv[:, 2] =   .0014 * np.cos(55 * r - .9 * h_) * math.exp(-h_ / 14) * (h_ > 0) * np.exp(-np.maximum(0, r - .016 * h_) * 60) + .0006 * np.sin(20 * mv[:, 0] + f * .2); G['pnt'].data.vertices.foreach_set('co', mv.ravel()); G['pnt'].data.update()


if __name__ == '__main__':
    if '--cam' in A_:
        ps = [camera_n(f) for f in range(F0, F1)]; sp = np.array([(b[0] - a[0]).length * 30 for a, b in zip(ps, ps[1:])]); dr = [(p[1] - p[0]).normalized() for p in ps]; tu = np.array([math.degrees(a.angle(b)) * 30 for a, b in zip(dr, dr[1:])]); print('m/s', np.round(sp[::6], 1), 'max step', abs(np.diff(sp)).max().round(3)); print('deg/s', np.round(tu[::6]), 'max step', abs(np.diff(tu)).max().round(2)); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = saved(build_n, os.path.join(os.path.dirname(OUT.rstrip('/')), 'night_set')); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, 'G%04d.png' % f)
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply_n(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

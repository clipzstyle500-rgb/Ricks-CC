#!/usr/bin/env python3
"""Penguin general video, take E: shots 16-18 (27.33-32.86 s, frames 820-997). Evening, warm lamp, the soldiers' bedroom in the castle; sunset outside the window.
our soldier sits on his bed and brushes one boot very fast, twenty years of polish tins behind him > his own sad face shows in the shiny toe, he sighs, it gets foggy > the empty hook > out of the window the penguin general jumps like crazy for a thrown fish > he smiles
python penguin_bed.py --frames 820,900 | --range a b [--scale] [--samples] [--new] | --cam   -> $GTFR/E0820.png"""
import penguin_anim as PA
from penguin_anim import *
from mathutils.bvhtree import BVHTree
F0, F1 = 820, 998; KEEP = 'pz_keep'; PY_ = -.27                                               # y of our soldier
RS.S[KEEP] = dict(bendy=True, main=(232, 120, 40), sec=(250, 210, 90), accent=(250, 210, 90), top='raincoat', shape='tube', build=.95, tall=1.05, legs_k=1.0, shoe_col=(40, 90, 60), hair='tufts', hair_col=(120, 60, 30), blush=True)
for k_, h_ in ((KEEP, 1.72),): HT[k_] = h_; B5.SPEC[k_] = k_; T.DM[k_] = h_ / 2.69; T.H[k_] = h_
WX0, WX1, WZ0, WZ1, YW = .74, 2.24, 1.00, 2.42, 1.9                                           # window hole and back wall
BT = V((.46, -.62, .84)); BR_ = (D2R(24), 0, D2R(4))                                          # boot in his hand while he polishes: toe looks at us
PGX, PGY, PGZ = 1.56, 3.35, .92


# ------------------------------------------------------------------ set
def boot(m, sole):
    """High black parade boot, sole on z=0, heel at y=+.17, big round toe at y=-.25."""
    n, k = 34, 40; v = []
    for i in range(n + 1):
        t = i / n; y = .17 - .42 * t; w = .070 + .010 * sin(pi * t) + .026 * PQ.ss(.45, .80, t); h = .13 + .03 * PQ.ss(.5, .2, t) + .020 * PQ.ss(.60, .85, t); e = max(0, (t - .72) / .28); q_ = max(.02, 1 - e ** 2.6) ** .5; b = max(0, (.10 - t) / .10); q_ *= max(.05, 1 - b ** 2.5) ** .5; w *= q_; hh = h * (.42 + .58 * q_)
        for j in range(k): a = 2 * pi * j / k; c, s_ = cos(a), sin(a); v.append((w * abs(c) ** .85 * (1 if c > 0 else -1), y, .018 + max(0, hh * (.40 + .60 * s_)) if s_ > -.66 else .018))
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)] + [tuple(range(k))[::-1], tuple(range(n * k, n * k + k))]; ft = mesh('btf', v, f, m, True); vv, ff = v, f
    v = []; zs = np.linspace(.06, .46, 26)
    for z in zs:
        t = (z - .06) / .40; rx = lerp(.076, .094, t ** 1.3) + .004 * sin(z * 95) * (z < .22); ry = lerp(.090, .100, t); y0 = .070 + .012 * t
        for j in range(k): a = 2 * pi * j / k; v.append((rx * cos(a), y0 + ry * sin(a), z + (.022 * -sin(a) if z > .45 else 0)))
    N_ = len(zs); f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(N_ - 1) for j in range(k)]; mesh('bts', v, f, m, True)
    top = v[-k:]; sweep('btr', [(*p[:2], p[2]) for p in top] + [top[0]], .008, m, 8); mesh('bti', [(p[0] * .96, .082 + (p[1] - .082) * .96, p[2] - .03) for p in top], [tuple(range(k))], flat('btin', (.16, .07, .03), .8))
    sl = [(1.06 * vv[i * k + j][0], vv[i * k + j][1] - (.006 if i > n * .8 else 0)) for j, rng in ((0, range(n + 1)), (k // 2, range(n, -1, -1))) for i in rng]; m_ = len(sl); mesh('sol', [(x, y, 0) for x, y in sl] + [(x, y, .022) for x, y in sl], [tuple(range(m_))[::-1], tuple(range(m_, 2 * m_))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], sole); box((0, .115, -.014), (.115, .10, .030), sole)
    return vv, ff
def refl(vv, ff):
    """His face in the polished toe: a patch laid on the toe, shown like in a round mirror."""
    from PIL import Image; T_ = BVHTree.FromPolygons([V(p) for p in vv], ff); G['rf'] = {}
    E['m_sad'] = dict(E['shocked'], eyes='wide', mouth='frown', brow=.03, tilt=-1.8, weep=.4, pupil=(0, .55)); E['m_dry'] = dict(E['m_sad'], weep=0); E['m_sad2'] = dict(E['m_sad'], eyes='closed'); E['m_sigh'] = dict(E['m_sad'], eyes='closed', mouth='o')
    n = 44; d = V((0, 1, -.42)).normalized(); up = V((0, .42, 1)).normalized(); c = V((0, -.60, .275)); pv, uv = [], []
    for i in range(n + 1):
        for j in range(n + 1):
            u, w = -1 + 2 * j / n, -1 + 2 * i / n; o = c + V((u * .098, 0, 0)) + up * w * .085; h = T_.ray_cast(o, d); r = min(1.42, math.hypot(u, w)); s_ = (.62 + .38 * r * r) * 1.0; pv.append(tuple(h[0] + h[1] * .0012 * (1 if h[1].y < .2 else -1)) if h[0] else None); uv.append((.5 + .5 * u * s_, .5 + .5 * w * s_))
    idx = {}; V_, U_ = [], []
    for i, p in enumerate(pv):
        if p: idx[i] = len(V_); V_.append(p); U_.append(uv[i])
    F_ = [q_ for i in range(n) for j in range(n) for q_ in [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j)] if all(x in idx for x in q_)]; F_ = [tuple(idx[x] for x in q_) for q_ in F_]
    def patch(nm, off, mat):
        me = bpy.data.meshes.new(nm); me.from_pydata([(p[0], p[1] - off, p[2] + off * .4) for p in V_], [], F_); ul = me.uv_layers.new(name='UV'); [setattr(ul.data[l], 'uv', U_[me.loops[l].vertex_index]) for l in range(len(me.loops))]; me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(F_)); o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); return o
    def rnode(nt, r0, r1):
        N, L = nt.nodes.new, nt.links.new; tc = N('ShaderNodeTexCoord'); vm = N('ShaderNodeVectorMath'); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (.5, .5, 0); L(tc.outputs['UV'], vm.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = r0; mr.inputs[2].default_value = r1; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L(vm.outputs['Value'], mr.inputs[0]); return mr, tc
    for e in ('m_sad', 'm_dry', 'm_sad2', 'm_sigh'):
        im = RR.draw_rig(RS.S[KS], 0, dict(RR.idle(0), breathe=0), e, (900, 1500)).convert('RGBA'); a = np.array(im); ys = np.where(a[..., 3].max(1) > 60)[0]; D = .42 * 900 * .62; y0 = int(ys[0] + .50 * D); w = int(1.46 * D); bg = Image.new('RGBA', (w, w), (92, 52, 30, 255)); cr = im.crop((450 - w // 2, y0, 450 - w // 2 + w, y0 + w)); bg.alpha_composite(cr); p = os.path.join(os.path.dirname(OUT.rstrip('/')), 'refl_%s.png' % e); bg.convert('RGB').save(p)
        m = bpy.data.materials.new('rf_' + e); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(p); it.image.pack(); it.extension = 'EXTEND'; mr, tc = rnode(nt, .34, .50); L(tc.outputs['UV'], it.inputs[0]); em = N('ShaderNodeEmission'); mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (.62, .55, .50, 1); L(it.outputs[0], mu.inputs[6]); L(mu.outputs[2], em.inputs[0]); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); ml = N('ShaderNodeMath'); ml.name = 'AMT'; ml.operation = 'MULTIPLY'; L(mr.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = .9; L(ml.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); ot = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], ot.inputs[0]); G['rf'][e] = patch('rf', .0004, m)
    m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; mr, tc = rnode(nt, .10, .46); mr.name = 'RAD'; ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 7; L(tc.outputs['UV'], ns.inputs['Vector']); m1 = N('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(mr.outputs[0], m1.inputs[0]); a1 = N('ShaderNodeMapRange'); a1.inputs[1].default_value = .3; a1.inputs[2].default_value = .7; a1.inputs[3].default_value = .72; a1.inputs[4].default_value = 1; L(ns.outputs[0], a1.inputs[0]); L(a1.outputs[0], m1.inputs[1]); m2 = N('ShaderNodeMath'); m2.name = 'AMT'; m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0; L(m1.outputs[0], m2.inputs[0]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (.66, .62, .62, 1); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(m2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); ot = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], ot.inputs[0]); G['fog'] = patch('fogp', .0012, m)
def brush():
    wd, hr = P('brw', 'wood_planks', .3, (1.0, .62, .32), .4), flat('brh', (.05, .035, .030), .8); lathe_ = [ball((0, 0, .020), .05, wd, (1.75, .80, .40), 24)]; rr = random.Random(2)
    for i in range(13):
        for j in range(5): x, y = -.066 + .011 * i, -.024 + .012 * j; sweep('brs', [(x, y, .008), (x + rr.uniform(-.004, .004), y * 1.25, -.034)], .0052, hr, 5)
def build_e():
    import wifi_road as WR
    sc, I_M = BS.new_scene(); BM.mats_med(I_M); rr = random.Random(11); K['mats']()
    # ---- sunset sky, own colours
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; g = N('ShaderNodeTexCoord'); z = N('ShaderNodeSeparateXYZ'); L(g.outputs['Generated'], z.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .0, (1.0, .42, .10, 1); e[1].position, e[1].color = .75, (.03, .06, .26, 1)
    for p_, c_ in ((.07, (1.0, .50, .20, 1)), (.17, (.86, .28, .28, 1)), (.34, (.26, .14, .42, 1))): x_ = e.new(p_); x_.color = c_
    ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.2; ns.inputs['Detail'].default_value = 4; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 5); L(g.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], ns.inputs['Vector']); cr = N('ShaderNodeMapRange'); cr.interpolation_type = 'SMOOTHSTEP'; cr.inputs[1].default_value = .52; cr.inputs[2].default_value = .68; cr.inputs[4].default_value = .75; L(ns.outputs[0], cr.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(cr.outputs[0], mx.inputs[0]); L(z.outputs[2], r.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (1.0, .56, .36, 1); bg = N('ShaderNodeBackground'); bg.inputs[1].default_value = .62; L(mx.outputs[2], bg.inputs[0]); ot = N('ShaderNodeOutputWorld'); L(bg.outputs[0], ot.inputs[0])
    # ---- room
    fl = P('bfl', 'wood_planks', 1.2, (1.0, .58, .30), .7); st = P('bst', 'stone_tiles_02', .95, (1.0, .74, .50), 1.0); ps = P('bpl', 'beige_wall_001', 1.6, (1.0, .72, .42), .8); wd = P('bwd', 'wood_planks', .55, (.72, .36, .17), .8); wd2 = P('bwe', 'wood_planks', .42, (.95, .56, .28), .7); cap = P('bcp', 'stone_tiles_02', 1.5, (1.0, .84, .62), 1.0)
    X0, X1, ZT, Y0 = -2.7, 2.95, 3.15, -3.9; box((.12, -1.0, -.05), (X1 - X0, 5.8, .10), fl); d = .55
    def wall(x0, x1, z0, z1): box(((x0 + x1) / 2, YW + d / 2, (z0 + z1) / 2), (x1 - x0, d, z1 - z0), ps)
    wall(X0, WX0, 0, ZT); wall(WX1, X1, 0, ZT); wall(WX0, WX1, 0, WZ0); wall(WX0, WX1, WZ1, ZT)
    for x in (X0, X1): box((x + (-.1 if x < 0 else .1), -1.0, ZT / 2), (.2, 5.8, ZT), ps)
    # stone frame of the window, sill, bars, open shutters
    rr_ = [(WX0 - .10, z, .24) for z in np.arange(WZ0 + .10, WZ1, .235)] + [(WX1 + .10, z, .24) for z in np.arange(WZ0 + .10, WZ1, .235)]
    for i, (x, z, w_) in enumerate(rr_): box((x, YW - .02, z), (w_ + (.07 if i % 2 else 0), .10, .225), cap)
    for i in range(7): x = lerp(WX0 - .06, WX1 + .06, (i + .5) / 7); box((x, YW - .03, WZ1 + .12 + .03 * (i == 3)), (.215, .12, .25 + .06 * (i == 3)), cap)
    box(((WX0 + WX1) / 2, YW + .10, WZ0 - .03), (WX1 - WX0 + .5, .72, .09), cap)
    for x in (WX0 + .025, WX1 - .025): box((x, YW + .42, (WZ0 + WZ1) / 2), (.05, .06, WZ1 - WZ0), wd2)
    for s, x in ((-1, WX0 - .02), (1, WX1 + .02)):
        for i in range(3): box((x + s * (.24 + .145 * i), YW - .09, (WZ0 + WZ1) / 2), (.138, .035, WZ1 - WZ0 - .02), wd2)
        for z in (WZ0 + .22, WZ1 - .22): box((x + s * .385, YW - .115, z), (.42, .03, .09), wd)
    # wood panel on the lower wall, ceiling beams
    for i in range(24):
        x = X0 + .12 + .238 * i
        box((x, YW - .025, .46), (.228, .05, .92), wd2)
    box((.12, YW - .045, .95), (X1 - X0, .10, .07), wd); box((.12, YW - .045, .06), (X1 - X0, .10, .13), wd); box((.12, -1.0, ZT + .05), (X1 - X0, 5.8, .1), ps)
    for x in (-2.0, -.75, .5, 1.75): box((x, -1.0, ZT - .11), (.20, 5.8, .22), wd)
    # ---- beds: carved posts, mattress, teal blanket, pillow
    sh, bl, bs2 = flat('bsh', (.90, .84, .72), .8), BS.tex_mat('blk', 'noise', (.010, .16, .19), (.018, .24, .27), scale=45, bump=.5), flat('bss', (.90, .60, .14), .7); gd = flat('gdb', (.95, .58, .12), .35, metal=.7)
    def bed(x0, x1, y0, y1, h=.47):
        for x in (x0, x1):
            for y in (y0, y1): lz = 1.15 if x == x0 else .92; box((x, y, lz / 2), (.10, .10, lz), wd); ball((x, y, lz + .06), .075, wd2, seg=20); box((x, y, lz - .12), (.13, .13, .05), wd2)
        for y in (y0, y1): box(((x0 + x1) / 2, y, h - .15), (x1 - x0, .06, .16), wd)
        for x, zz in ((x0, 1.0), (x1, .78)): [box((x, lerp(y0, y1, (i + .5) / 5), zz / 2 + .15), (.045, (y1 - y0) / 5 - .015, zz - .3), wd2) for i in range(5)]
        nx, ny = 60, 26; v = []
        for j in range(ny + 1):
            for i in range(nx + 1): u, t = i / nx, j / ny; x, y = lerp(x0 + .05, x1 - .05, u), lerp(y0 - .085, y1 - .03, t); e_ = min(1, t / .10, (1 - t) / .10); z_ = h - .21 * (1 - e_) ** 1.6 + .012 * sin(x * 13 + 2 * sin(y * 7)) + .010 * sin(y * 17 + x * 4); v.append((x, y - .035 * (1 - e_), z_))
        f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; k0 = int(nx * .30); mesh('sht', v, [q_ for q_ in f if q_[0] % (nx + 1) < k0], sh, True); mesh('bla', [(p[0], p[1], p[2] + .012) for p in v], [q_ for q_ in f if q_[0] % (nx + 1) >= k0 and not nx * .80 < q_[0] % (nx + 1) < nx * .86], bl, True); mesh('bls', [(p[0], p[1], p[2] + .012) for p in v], [q_ for q_ in f if nx * .80 < q_[0] % (nx + 1) < nx * .86], bs2, True)
        o = ball((x0 + .27, (y0 + y1) / 2, h + .09), 1, sh, (.20, .30, .095), 32)
    bed(-1.42, 1.02, -.06, .78); bed(-2.35, -.60, 1.0, 1.78, .55)
    # ---- twenty years of empty polish tins: shelves and a tower on the trunk
    cols = [flat('tn%d' % i, c, .30, metal=.25) for i, c in enumerate(((.72, .05, .04), (.02, .30, .33), (.90, .48, .05), (.10, .10, .32), (.36, .05, .26), (.10, .34, .10)))]; tnk = flat('tnk', (.012, .010, .012), .2); prs = []
    for c in cols: prs.append(made(lambda c=c: [mesh('tin', [(r_ * cos(6.2832 * i / 28), r_ * sin(6.2832 * i / 28), z_) for r_, z_ in ((.054, 0), (.056, .004), (.056, .026)) for i in range(28)], [(j * 28 + i, j * 28 + (i + 1) % 28, (j + 1) * 28 + (i + 1) % 28, (j + 1) * 28 + i) for j in range(2) for i in range(28)], c, True), mesh('tnl', [(r_ * cos(6.2832 * i / 28), r_ * sin(6.2832 * i / 28), z_) for r_, z_ in ((.0585, .024), (.0585, .036), (.054, .041), (.030, .041), (.026, .044)) for i in range(28)] + [(0, 0, .044)], [(j * 28 + i, j * 28 + (i + 1) % 28, (j + 1) * 28 + (i + 1) % 28, (j + 1) * 28 + i) for j in range(4) for i in range(28)] + [(112 + i, 112 + (i + 1) % 28, 140) for i in range(28)], gd, True)]))
    spots = [[] for _ in cols]
    def tin(x, y, z, tilt=0): spots[rr.randrange(6)].append((x + rr.uniform(-.004, .004), y + rr.uniform(-.004, .004), z, rr.uniform(0, 360), 1.0))
    SHX = (-1.02, .46)
    for z in (1.38, 1.80, 2.22):
        box(((SHX[0] + SHX[1]) / 2, YW - .13, z - .02), (SHX[1] - SHX[0] + .1, .26, .04), wd2)
        for x in (SHX[0] + .1, SHX[1] - .1): box((x, YW - .10, z - .09), (.04, .18, .11), wd)
        x = SHX[0] + .06
        while x < SHX[1] - .02:
            for j in range(rr.choice((3, 4, 5, 6, 7))): tin(x, YW - .14, z + .044 * j)
            x += .125
    tz = .56; box((.52, 1.38, .28), (.62, .46, .56), wd); [box((.52 + s * .22, 1.14, .28), (.05, .02, .56), gd) for s in S1]
    for lv in range(9):
        for i in range(9 - lv if lv < 5 else 0): tin(.52 - .062 * (4 - lv) + .124 * i - .062 * (4 - 0) * 0 - .062 * 0, 1.30, tz + .044 * lv) if abs(-.062 * (4 - lv) + .124 * i) < .30 else None
    for pr, l in zip(prs, spots): WR.dup_now(pr, l); [setattr(o, 'location', HID) for o in pr]
    # ---- lamp on a chain, coat pegs with a hat, rug, boots in a row, bucket, stool with tins and a candle
    G['lan'] = at(thing('Lantern_01', .46), (-.34, .95, 2.18)); sweep('chn', [(-.34, .95, 2.60), (-.34, .95, 3.0)], .012, gd, 8); rm = flat('rgm', (.66, .16, .10), .9); rc = [flat('rg%d' % i, c, .9) for i, c in enumerate(((.03, .22, .26), (.86, .60, .26), (.03, .22, .26), (.60, .20, .08), (.86, .60, .26)))]
    for i, c in enumerate(rc): a_, b_ = 1.45 - .22 * i, .80 - .13 * i; n = 60; mesh('rug', [(.10 + a_ * cos(6.2832 * j / n), -1.02 + b_ * sin(6.2832 * j / n), .006 + .004 * i) for j in range(n)], [tuple(range(n))], c)
    bk = flat('blk1', (.006, .005, .007), .055); so = flat('bso', (.10, .040, .014), .5); pm = grp('bt0', made(lambda: G.__setitem__('_b', boot(bk, so))))
    for i, x in enumerate((-1.18, -.94, 1.28, 1.52)): c = [o for o in pm.children]; e_ = bpy.data.objects.new('bte', None); bpy.context.collection.objects.link(e_); [(lambda q_: (bpy.context.collection.objects.link(q_), setattr(q_, 'parent', e_), setattr(q_, 'matrix_parent_inverse', Matrix())))(o.copy()) for o in c]; at(e_, (x, -.34 + .03 * (i % 2), .03), D2R(6 - 12 * (i % 2))); e_.scale = (.92,) * 3
    def hero_boot(): vv, ff = boot(bk, so); refl(vv, ff)
    G['bt'] = grp('btH', made(hero_boot)); G.pop('_b')
    G['br'] = grp('brE', made(brush)); G['tn'] = None; at(thing('wooden_stool_01', .46), (1.46, .55, 0), .4); at(thing('wooden_bucket_01', .34), (-2.05, -.35, 0), .5)
    for i, x in enumerate((2.36, 2.70)): sweep('peg', [(x, YW - .02, 1.92), (x, YW - .16, 1.96)], .016, gd, 8)
    # ---- arms (3D: they must pass in front of the coat and behind the boot)
    hb = flat('hbk', (.006, .004, .008), 1.0); [setattr(i_, 'default_value', 0.) for i_ in hb.node_tree.nodes['Principled BSDF'].inputs if i_.name in ('Specular IOR Level', 'Specular')]; G['hb2'] = [ball(HID[:], .042, hb, seg=16) for _ in S1]; G['arms'] = []
    for _ in S1: c_ = bpy.data.curves.new('arm3', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = .016; c_.bevel_resolution = 3; c_.splines.new('POLY').points.add(20); c_.materials.append(hb); o_ = bpy.data.objects.new('arm3', c_); bpy.context.collection.objects.link(o_); G['arms'].append(o_)
    # ---- washing line with socks and a towel under the ceiling, small flame in the lamp
    ln = [(lerp(-2.6, 2.8, t), 1.25, 2.86 - .16 * sin(pi * t)) for t in np.linspace(0, 1, 40)]; sweep('lin', ln, .007, flat('lnm', (.80, .66, .44), .8), 6); sc_ = [flat('sk%d' % i, c, .9) for i, c in enumerate(((.88, .82, .70), (.03, .30, .34), (.88, .52, .10), (.62, .20, .12)))]
    for i, x in enumerate((-1.7, -1.5, .06, .26, .62, .82, 1.5, 1.7, 2.1)):
        z0 = 2.86 - .16 * sin(pi * (x + 2.6) / 5.4); m_ = sc_[(i // 2) % 4]; sweep('sck', [(x, 1.25, z0), (x, 1.25, z0 - .20), (x + .02, 1.24, z0 - .26), (x + .09, 1.23, z0 - .285)], .042, m_, 12); ball((x + .10, 1.23, z0 - .287), .043, m_, seg=14); [sweep('skb', [(x + .044 * cos(a), 1.25 + .044 * sin(a), z0 - .05 - .05 * q_) for a in np.linspace(0, 6.2832, 16)], .008, sc_[(i // 2 + 1) % 4], 6) for q_ in (0, 1)]
    ball((-.34, .95, 2.37), .030, flat('flm', (1, .70, .25), .5, emit=6.), (1, 1, 1.7), 14)
    # ---- outside: rocks, pool, wall, grass, trees, castle against the evening sky
    rk = P('ork', 'rock_face_03', 1.4, (1.0, .74, .52), 1.0); ow = P('owl', 'stone_tiles_02', .9, (1.0, .72, .48), 1.0); W.grid('og', -60, 60, 2.9, 120, 90, 90, lambda x, y: .60 + 3.2 * PQ.ss(9, 34, y) + .10 * sin(x * .7) * PQ.ss(6, 9, y), BS.tex_mat('ogr', 'noise', (.10, .20, .02), (.22, .30, .04), scale=1)); Z.grid('orc', -.6, 3.0, 2.9, 4.6, 60, 40, lambda x, y: PGZ - .01 + .05 * sin(x * 5 + y * 3) * sin(y * 7) * (abs(x - PGX) > .35) - .7 * PQ.ss(2.05, 2.5, x), rk)
    for i in range(26): box((-9 + .74 * i, 5.6, 1.0), (.72, .34, .95), ow)
    box((0, 5.6, 1.52), (20, .46, .09), cap); LF = [Q.leafmat('olf%d' % i, c, .4, .45) for i, c in enumerate(((.10, .22, .03), (.24, .32, .04), (.40, .34, .06)))]
    tr_ = made(K['tree_']); [(tr_.remove(o), bpy.data.objects.remove(o)) for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]]; WR.dup_now(tr_, [(-.9, 9.0, .7, 10, 1.0), (6.3, 9.5, .7, 90, 1.1), (8.8, 13, 1.2, 40, 1.4), (-3.4, 12, 1.2, 120, 1.4)]); [setattr(o, 'location', HID) for o in tr_]
    AH.LIB['castle'] = AH.load(S_['castle']); AH.place('castle', 15, 3.4, 40, 2.8, 200)
    # ---- penguin general, fish, keeper's bucket
    g_ = PK.General(cape=True, hat=True, medals=7); h_ = g_.hd['Head']; G['bk0'] = (0, h_.y - 20, h_.z - 4.5); G['h'] = g_.live(PH); fs = PQ.fish(Matrix.Identity(4), .34); G['fi'] = grp('fiE', fs)
    dm = bpy.data.materials.new('drpw'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .86, .96, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Emission Color'].default_value = (.5, .8, .95, 1); b.inputs['Emission Strength'].default_value = .2; G['dr'] = [ball(HID[:], .012, dm, seg=8) for _ in range(40)]
    # ---- light
    def lamp(n, e, col, r, loc, kind='POINT', to=None):
        d = bpy.data.lights.new(n, kind); d.energy = e; d.color = col; o = bpy.data.objects.new(n, d); bpy.context.collection.objects.link(o); o.location = loc; setattr(d, 'size' if kind == 'AREA' else 'shadow_soft_size', r)
        if to: o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    G['lamp'] = lamp('lamp', 46, (1.0, .60, .26), .10, (-.34, .80, 2.40)); lamp('key', 55, (1.0, .68, .38), .8, (-1.5, -1.7, 2.75), 'AREA', (0, .3, .9)); lamp('wall', 34, (1.0, .62, .30), 1.0, (-.5, .3, 2.9), 'AREA', (-.4, 1.9, 1.5)); lamp('out', 260, (1.0, .84, .66), 2.4, (-.5, 2.75, 4.6), 'AREA', (1.6, 4.2, 1.2)); s = lamp('sun', 2.6, (1.0, .74, .48), .05, (0, 0, 0), 'SUN'); s.rotation_euler = V((-.95, -.25, .34)).to_track_quat('Z', 'Y').to_euler()
    G['fill'] = lamp('fill', 26, (1.0, .74, .50), 3.0, (-1.0, -3.6, 2.6), 'AREA', (0, 0, 1.0)); G['fill'].visible_glossy = False
    bpy.context.view_layer.update(); Q.finish(sc); cd = bpy.data.cameras.new('cam'); c = G['cam'] = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36; cd.clip_start = .03; cd.clip_end = 900; cd.lens = 28; cd.dof.use_dof = True; cd.dof.aperture_fstop = 9
    r = sc.render; k = float(opt('--scale', 66.6667)) / 100; r.resolution_x, r.resolution_y = int(round(1080 * k)), int(round(1920 * k)); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 8)); y.use_denoising = True; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.0; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc


# ------------------------------------------------------------------ camera
TOE = (.30, 1.09)
ROWS = [(820, -.06, 1.16, 1.98, PY_, -.36, 1.26, .5), (840, .02, 1.12, 1.62, PY_, -.18, 1.20, .3), (862, .16, 1.05, 1.19, -.42, .08, 1.13, .1), (884, .28, .995, .82, -.68, .22, 1.09, -.1), (905, .325, .985, .60, -.82, .27, 1.09, -.2), (912, .325, .99, .59, -.82, .27, 1.09, -.2), (922, .31, 1.01, .66, -.74, .26, 1.11, -.2), (934, .28, 1.08, .81, -.54, .26, 1.14, -.1), (946, .24, 1.23, 1.07, -.36, .20, 1.24, .0), (958, .34, 1.36, 1.36, PY_, .20, 1.36, .1), (970, .40, 1.41, 1.60, PY_, .22, 1.44, .1), (986, .40, 1.42, 1.76, PY_, .24, 1.47, .0), (1006, .39, 1.43, 1.86, PY_, .24, 1.49, .0)]
PT = path(cam_keys(ROWS, F0, F1))


# ------------------------------------------------------------------ people
E['q_wk'] = dict(E['happy'], eyes='half', mouth='tongue', brow=-.01, tilt=.5, pupil=(.5, .9)); E['q_wk2'] = dict(E['q_wk'], eyes='closed'); E['q_sad'] = dict(E['shocked'], eyes='wide', mouth='frown', brow=.03, tilt=-1.8, weep=.4, pupil=(.2, .95)); E['q_sadb'] = dict(E['q_sad'], weep=0); E['q_sigh'] = dict(E['q_sad'], eyes='closed', mouth='o'); E['q_see'] = dict(E['shocked'], mouth='o', brow=.09, tilt=-.3, pupil=(.9, -.1)); E['q_up'] = dict(E['deadpan'], eyes='wide', mouth='smirk', brow=.06, tilt=.3, pupil=(.9, -.05)); E['q_evil'] = dict(E['smug'], eyes='half', mouth='grin', brow=-.01, tilt=.9, pupil=(.8, .0))
E['k_h'] = dict(E['happy'], mouth='laugh', brow=.05); E['z_sl'] = dict(E['happy'], eyes='closed', mouth='line', brow=.03); E['z_sl2'] = dict(E['z_sl'], mouth='o')
def sitl(k, x1=.30, dz=0): return {s: [(s * .10 + x1, .12, .14), (s * .13 + x1 + .04, .70 + dz, .10)] for s in S1}
def bootM(f):
    lo = E_(f, 932, 952); wk = 1 - E_(f, 872, 884); w = .006 * sin(f * 1.7) * wk; loc = BT + V((w, w * .5, .012 * sin(f * .13) * wk)) + V((.02, .20, -.40)) * lo; return loc, (BR_[0] - D2R(20) * lo + .02 * sin(f * 1.7) * wk, 0, BR_[2] + D2R(26) * lo)
def soldier_e(f, cam):
    k = KS; D = HT[k] / 2.69; wk = 1 - E_(f, 872, 884); b = sin(f * .15); jig = sin(f * 1.7) * wk; win = E_(f, 950, 958); ev = E_(f, 970, 980); sg = bump(f, 921, 11); Pr = base(k, .05, lean_side=6 * wk + 2 * (1 - wk) * (1 - win) + 3 * win - 5 * ev + 1.3 * jig + 1.0 * b, head_dy=.012 * jig + .05 * sg + .03 * (1 - wk) * (1 - win) - .02 * win + .02 * ev * abs(sin(f * .55))); Pr['legs'] = sitl(k); lk = RS.S[k]['legs_k']; P_ = V((0, PY_, .03 - (lk - .70 - .05) * D)); ang = int(28 - 22 * E_(f, 908, 930) + 28 * E_(f, 946, 960) - 8 * ev)
    M = G['bt'].matrix_world; hl = M @ V((-.02, .175, .33)); brl = G['br'].matrix_world @ V((0, 0, .045)); hy = 1.80 - Pr['hip_dy']; ln = D2R(Pr['lean_side']); sh = {s: off_card(P_, D, cam, s * .29 + .75 * sin(ln), hy, .05) for s in S1}; ch = off_card(P_, D, cam, .02, 1.60, .16); rest = off_card(P_, D, cam, -.40, .98, .20); r = brl.lerp(ch  , 0 * E_(f, 962, 974)); hands = {-1: r, 1: hl}
    for i, s in enumerate(S1):
        h, q0 = V(hands[s]), sh[s]; G['hb2'][i].location = h; el = (h + q0) / 2 + V((s * .13, -.05, -.14)); [setattr(q_, 'co', (*((1 - u) ** 2 * h + 2 * u * (1 - u) * el + u * u * q0), 1)) for q_, u in ((q_, i_ / 20) for i_, q_ in enumerate(G['arms'][i].data.splines[0].points))]
    Pr['arms'] = {s: [(s * -.08, .20, -.30), (s * -.16, .30, -.34)] for s in S1}
    e = blink(f, 846, 'q_wk', 'q_wk') if f < 872 else 'q_sadb' if f < 892 else 'q_sigh' if 915 <= f < 930 else 'q_sad' if f < 948 else blink(f, 948, 'q_sad', 'q_see') if f < 966 else blink(f, 966, 'q_see', 'q_up') if f < 974 else 'q_evil'; return k, P_, ang // 2 * 2, Pr, e, 0.
def brushM(f):
    """fast strokes over the toe, then down on his knee"""
    M = G['bt'].matrix_world; a = E_(f, 868, 882); s = sin(f * 1.7); p = M @ V((.055 * s, -.165 + .035 * cos(f * .85), .205)); rest = V((-.20, PY_ - .22, .70)); return p.lerp(rest, a) + V((0, -.10, .02)) * sin(pi * a), (lerp(D2R(24), 0, a), 0, lerp(.25 * s, -.5, a))
def sleeper(f, cam):
    b = sin(f * .10); Pr = base('pg_g0', .05 + .015 * b, lean_side=-7 + 1.5 * b, head_dy=.03 + .015 * b); Pr['arms'] = {s: [(s * .36, .30, .08), (s * -.02, .50, .12)] for s in S1}; return 'pg_g0', V((-1.00, 1.24, .10)), 18, Pr, 'z_sl2' if b > .3 else 'z_sl', 0.
def keeper(f, cam):
    th = E_(f, 947, 953) * (1 - E_(f, 961, 971)); wu = E_(f, 937, 946) * (1 - E_(f, 947, 953)); b = abs(sin(f * .3)); Pr = base(KEEP, .05 + .02 * b, lean_side=-5 * wu + 6 * th); Pr['arms'] = {1: [(.40, -.10, .05), (.30 + .55 * th, -.50 + .1 * th, .10)] if wu + th > .1 else [(.38, .25, .06), (.46, .50, .12)], -1: [(-.34, .30, .05), (-.30, .60, .06)]}; return KEEP, V((2.46, 3.62, .55)), 320, Pr, 'k_h', 0.


# ------------------------------------------------------------------ penguin and fish outside
CATCH = 966
def hero_e(f):
    p = G['h']; hop = lambda t0, h: h * 4 * max(0, (u := (f - t0) / 13)) * (1 - u) if 0 < f - t0 < 13 else 0
    z = max(hop(930, .12), hop(944, .16), hop(960, .40), hop(974, .10), hop(988, .10)); fl_ = abs(sin(f * 1.25)); rz = 40 * (1 - E_(f, 969, 977)) + 10; up = E_(f, 940, 948) * (1 - E_(f, 969, 977)); A = dict(PA.FL(18 + 70 * fl_), Chest=(-5 * up, 0, 6 * sin(f * .7)), N1=(-6 * up, 0, 0), N2=(-8 * up, 0, 0), N3=(-10 * up, 0, 5 * sin(f * .5)), Head=(-10 * up, 0, 0)); PK.lput(p, PGX + .03 * sin(f * .33), PGY, PGZ + z, rz, -4 * (z > .02), 5 * sin(f * .62), 1 - .08 * bump(f, 959, 4) - .06 * bump(f, 973, 4) + .05 * (z > .05)); PK.lpose(p, A); PK.lwink(p, f in range(979, 983)); bpy.context.view_layer.update()
    bk = PK.lbone(p, 'Head', V(G['bk0'])).translation if 'bk0' in G else V((PGX, PGY, PGZ + 1)); h = G['fi']; a = V((2.18, 3.40, 2.05))
    if f < 951 or f > 987: h.location = HID
    elif f < CATCH: u = (f - 951) / (CATCH - 951); q_ = a.lerp(bk, u); h.location = q_ + V((0, 0, 1.1 * u * (1 - u))); h.rotation_euler = (0, 5.5 * u, .4)
    else: u = E_(f, 974, 986); h.location = bk + V((-.03, -.03, .02 + .02 * sin(f * 1.4))); h.rotation_euler = (0, .5 + .25 * sin(f * 1.3), .4 + (1 - u) * .2); h.scale = (1 - .75 * u,) * 3
    if f < CATCH: h.scale = (1, 1, 1)
    rr = random.Random(3)
    for o in G['dr']:
        t = f - CATCH; v = V((rr.uniform(-.03, .03), rr.uniform(-.03, 0), rr.uniform(.01, .05))); o.location = bk + v * t + V((0, 0, -.004 * t * t)) if 0 < t < 16 else HID


def apply_e(sc, f):
    cam = set_cam(PT, f); G['fill'].location = (cam.x - 1.2, min(-3.0, cam.y - 1), 2.7); bt = G['bt']; bt.location, r_ = bootM(f)[0], bootM(f)[1]; bt.rotation_mode = 'XYZ'; bt.rotation_euler = r_; bpy.context.view_layer.update(); br = G['br']; p, r2 = brushM(f); br.location = p; br.rotation_euler = r2
    hero_e(f); bpy.context.view_layer.update()
    am = .92 * E_(f, 870, 888) * (1 - E_(f, 944, 954)); cur = 'm_sad2' if f in range(890, 894) else 'm_sigh' if 915 <= f < 930 else 'm_dry' if f < 892 else 'm_sad'
    for e, o in G['rf'].items(): o.hide_render = e != cur or am < .01; bpy.data.materials['rf_' + e].node_tree.nodes['AMT'].inputs[1].default_value = am
    fg = E_(f, 917, 928) * (1 - E_(f, 938, 958)); G['fog'].hide_render = fg < .01; nt = bpy.data.materials['fog'].node_tree.nodes; nt['AMT'].inputs[1].default_value = .93 * fg; nt['RAD'].inputs[2].default_value = .20 + .30 * E_(f, 917, 930)
    people(([sleeper(f, cam)] if f < 905 else []) + [keeper(f, cam), soldier_e(f, cam)], cam)


if __name__ == '__main__': run('E', 'pe_set', build_e, apply_e, PT, F0, F1)

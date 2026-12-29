#!/usr/bin/env python3
"""New story picture: he bought one plane ticket and never left - he made his living room inside the airport.
python airport_home.py OUT.png [--scale 50] [--samples 24]
Models (Sketchfab, CC Attribution): "Airport Seats" by Bucks, "Victorian Armchair" by Graham, "1920s Standing Floor Lamps Type A" by Mad_Lobster_Workshop, "Luggage / Suitcase" by Ellis Fossett,
"Monstera Deliciosa Potted Mid-Century" by Giora, "Suitcases" by Olli_one, "Boeing 737 100" by helijah (airline name and logo erased, own colours)."""
import sys, os
import train_breakfast as TB
from train_breakfast import *
q = random.Random(31)
RS.S['ah_man'] = dict(B_, main=(108, 170, 224), sec=(246, 246, 250), accent=(246, 246, 250), top='stripes', shape='pear', build=1.24, tall=1.0, legs_k=.80, shoe_col=(222, 60, 60), hat='beanie', hat_col=(214, 62, 62), hair='tufts', hair_col=(120, 72, 40), mustache='curly', must_col=(120, 72, 40), brow_col=(90, 54, 32), blush=True)
RS.S['ah_guard'] = dict(B_, main=(38, 62, 128), accent=(250, 204, 80), top='uniform', shape='bell', build=1.30, tall=1.06, legs_k=.92, shoe_col=(34, 30, 40), hat='peaked', hat_col=(38, 62, 128), hair='tufts', hair_col=(48, 36, 34), mustache=True, must_col=(48, 36, 34))
RS.S['ah_girl'] = dict(B_, main=(250, 196, 62), sec=(236, 120, 60), accent=(236, 120, 60), top='raincoat', shape='bell', build=1.0, tall=.92, legs_k=.86, shoe_col=(214, 70, 60), hair='cowlick', hair_col=(150, 76, 36), blush=True)
RS.S['ah_trav'] = dict(B_, main=(96, 150, 104), sec=(60, 60, 84), accent=(240, 232, 210), top='sweater', shape='tube', build=.84, tall=1.16, legs_k=1.12, shoe_col=(70, 48, 38), hair='tufts', hair_col=(60, 42, 34), glasses=True)
S_ = dict(seats='abf141b715274340bef239a1a9930641', chair='8ab8caf90a0b4d47ac2dc7911febfa66', lamp='ca1cf1c435ec4012b9b6d5128333ad83', case='2f6a7100f287455c9c8283f7d812e094', plant='1ab9bf841df04c07b1819be596327629', trunk='998cccab49ed496586994d9f4774daa0', jet='28e201042a8441f1bd4403578eda1231')


def load(uid):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, uid, 'model.glb')); bpy.context.view_layer.update(); r = []
    for o in [o for o in bpy.data.objects if o not in b]:
        if o.type == 'MESH': m = o.data.copy(); m.transform(o.matrix_world); r.append((o.name, m))
        bpy.data.objects.remove(o)
    return r
def bbox(ms): P_ = [v.co for m in ms for v in m.vertices]; return V([min(p[i] for p in P_) for i in range(3)]), V([max(p[i] for p in P_) for i in range(3)])
def put(m, M4=None):
    o = bpy.data.objects.new('p', m); bpy.context.collection.objects.link(o)
    if M4 is not None: o.matrix_world = M4
    return o
LIB = {}
def place(key, h, x, y, z=0., rz=0., pick=None, pre=0.):
    """Real model, stood on z with height h, turned rz degrees."""
    if key not in LIB: LIB[key] = load(S_[key])
    ms = [m for i, (n, m) in enumerate(LIB[key]) if pick is None or pick(i, n)]; lo, hi = bbox(ms); k = h / (hi.z - lo.z); c = V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); M4 = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz + pre), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-c); return [put(m, M4) for m in ms]
def poly(name, pts, x, y, z, m, thick=.012, wav=.02):
    """Flat cloth shape hanging on the line: outline in metres, soft fold."""
    import mathutils.geometry as g
    f = g.tessellate_polygon([[V((a, b, 0)) for a, b in pts]]); v = [(x + a, y + wav * math.sin(a * 14 + b * 5), z + b) for a, b in pts]; return mesh(name, v, [tuple(t) for t in f], m)
def jet(M4):
    """Detailed airliner with its real panel lines, doors, cockpit glass, engines and wheels; own paint (jet_paint.py)."""
    im = bpy.data.images.load(os.path.join(B4.SF, S_['jet'], 'paint.png')); gls = flat('jgl', (.03, .05, .08), .06); seen = set()
    for n, m in load(S_['jet']):
        mt = m.materials[0]; nm = mt.name
        if nm.startswith('transparentExt'): m.materials.clear(); m.materials.append(gls)
        elif nm.split('.')[0] != 'DefaultWhite' or 'png' in nm: continue
        else:
            for nd in mt.node_tree.nodes:
                if nd.type == 'TEX_IMAGE': nd.image = im
                if nd.type == 'BSDF_PRINCIPLED' and nm not in seen: nd.inputs['Roughness'].default_value = .28; seen.add(nm)
        m.transform(M4); put(m)


SEE = []
SM = set()
_ac = W.acard
def _acard(*a, **k): b = set(bpy.data.objects); r = _ac(*a, **k); SEE.extend(o for o in bpy.data.objects if o not in b); return r
W.acard = _acard


def scene(sc):
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats'](); cam = V((-.85, -4.85, 1.30)); YW = 5.4; HC = 6.7; XW = 4.6; WX = 1.35
    # ---- the hall: shiny stone floor, wood ceiling with round lamps, glass front
    fl = bpy.data.materials.new('flr'); fl.use_nodes = True; nt = fl.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .16; tc = nt.nodes.new('ShaderNodeNewGeometry'); br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0; br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 1.6; br.inputs['Row Height'].default_value = 1.6; br.inputs['Mortar Size'].default_value = .006; br.inputs['Color1'].default_value = (.52, .33, .20, 1); br.inputs['Color2'].default_value = (.48, .30, .18, 1); br.inputs['Mortar'].default_value = (.16, .10, .07, 1); nt.links.new(tc.outputs['Position'], br.inputs['Vector'])
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 130; ns.inputs['Detail'].default_value = 3; nt.links.new(tc.outputs['Position'], ns.inputs['Vector']); rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .36; rp.color_ramp.elements[0].color = (.70, .67, .64, 1); rp.color_ramp.elements[1].position = .62; rp.color_ramp.elements[1].color = (1.15, 1.12, 1.05, 1); nt.links.new(ns.outputs['Fac'], rp.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .3; nt.links.new(br.outputs['Color'], mx.inputs[6]); nt.links.new(rp.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
    box((0, 0, -.05), (2 * XW + 8, 2 * YW + 6, .10), fl)
    wd = P('cw', 'wood_planks', .7, (1.0, .66, .38), .8); dk = flat('dkm', (.07, .075, .09), .4, metal=.6); cr = flat('crw', (.78, .66, .50), .7); tl_ = BS.tex_mat('teal', 'noise', (.05, .26, .28), (.08, .34, .36), scale=6)
    tc_ = BS.tex_mat('ceil', 'noise', (.16, .50, .52), (.19, .56, .58), scale=.6); ow = BS.tex_mat('owall', 'noise', (.90, .56, .17), (.95, .61, .21), scale=.7)
    o = box((0, 1.6, HC + .2), (2 * XW + 1, 9, .3), P('ceilw', 'wood_planks', 2.2, (1.25, .80, .46), .5)); no_sh = [o]
    gb = flat('glb', (1, .84, .58), .3, emit=3.2)
    # one hanging lamp
    lx, ly_, lz = -1.0, 1.5, 4.05; sweep('lcb', [(lx, ly_, HC), (lx, ly_, lz + .40)], .012, dk, 6); o = lathe('lsh', [(.05, .42), (.07, .40), (.10, .34), (.34, .14), (.38, 0), (.36, 0), (.32, .12), (.08, .31)], flat('lshm', (.70, .10, .07), .35), 40); o.location = (lx, ly_, lz); ball((lx, ly_, lz + .06), .11, gb, seg=24)

    # calm yellow wall on the right, big window on the left
    box((WX + 2.5, YW + .1, HC / 2), (5, .3, HC), ow); box((WX + 2.5, YW - .07, .16), (5, .05, .32), wt0 := flat('skt', (.86, .80, .68), .6)); box((WX + .02, YW - .08, HC / 2), (.16, .10, HC), wt0); box((XW + .5, 2, HC / 2), (.2, 7, HC), ow)
    gl = bpy.data.materials.new('glz'); gl.use_nodes = True; nt = gl.node_tree; o_ = nt.nodes['Material Output']; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.96, .985, 1, 1); g_ = nt.nodes.new('ShaderNodeBsdfGlossy'); g_.inputs['Roughness'].default_value = .02; m_ = nt.nodes.new('ShaderNodeMixShader'); m_.inputs[0].default_value = .05; nt.links.new(tr.outputs[0], m_.inputs[1]); nt.links.new(g_.outputs[0], m_.inputs[2]); nt.links.new(m_.outputs[0], o_.inputs['Surface']); mesh('gls', [(-XW, YW, 0), (WX, YW, 0), (WX, YW, HC), (-XW, YW, HC)], [(0, 1, 2, 3)], gl)
    for x in (-4.9, -1.9): box((x, YW, HC / 2), (.09, .14, HC), dk)
    for z in (.12, HC - .06): box(((WX - 9) / 2, YW, z), (WX + 9, .13, .10), dk)
    box((-4, YW + .02, HC + .22), (11, .2, .5), dk)
    # outside: concrete, the airliner at the gate, trees, hills
    ap = BS.tex_mat('apr', 'noise', (.40, .39, .37), (.56, .55, .52), scale=.5); box((0, 95, -.40), (400, 178, .1), ap); yl = flat('yel', (.86, .60, .05), .7); [box((x, 40, -.34), (.35, 70, .02), yl) for x in (-9, 7)]
    jet(Matrix.Translation((4.6, 30.0, 5.63 - .35)) @ Matrix.Rotation(math.radians(30), 4, 'Z'))
    dup(made(K['tree_']), [(q.uniform(-85, 85), q.uniform(92, 125), -1.4, 40 * i, q.uniform(1.3, 2.0)) for i in range(60)]); h_ = BS.tex_mat('hill', 'noise', (.10, .30, .08), (.18, .42, .14), scale=.05); [ball((x, y, -8), r, h_, (1, 1, .30), 48) for x, y, r in ((-110, 240, 95), (40, 290, 110), (150, 230, 85))]
    # hanging sign without letters: a white plane
    ys = flat('sgn', (.92, .58, .03), .45); wt = flat('wht', (.95, .94, .90), .5); sx, sy, sz = 3.0, 5.12, 4.75; box((sx, sy, sz), (1.55, .10, .52), ys); box((sx, sy, sz), (1.61, .08, .58), dk); None
    pl = [(-.20, .0), (-.17, .025), (-.04, .03), (.05, .17), (.085, .17), (.045, .03), (.15, .028), (.185, .075), (.21, .075), (.195, 0)]; pl = pl + [(a, -b) for a, b in reversed(pl[1:-1])]; mesh('ico', [(sx - .38 - a * 1.1, sy - .056, sz + b * 1.1) for a, b in pl], [tuple(range(len(pl)))], dk); mesh('arr', [(sx + .30 + a, sy - .056, sz + b) for a, b in ((-.20, .045), (.05, .045), (.05, .13), (.22, 0), (.05, -.13), (.05, -.045), (-.20, -.045))], [tuple(range(7))], dk)
    # ---- airport seats; one row is his bed
    place('seats', .86, -2.6, 3.6, 0, 0, pre=90); cw = [flat('q%d' % i, c, .85) for i, c in enumerate(((.80, .13, .09), (.92, .84, .66), (.10, .42, .46), (.94, .62, .12), (.86, .42, .34)))]
    # ---- his living room
    for r, c, z in ((1.55, 0, .012), (1.40, 1, .015), (1.28, 2, .018), (1.02, 1, .021), (.88, 3, .024), (.48, 0, .027)): o = lathe('rug', [(0, z), (r, z), (r + .01, z - .012)], cw[c], 64); o.location = (.05, .45, 0); o.scale = (1.15, .95, 1)
    for i in range(90): a = i / 90 * 2 * math.pi; x, y = .05 + 1.55 * 1.15 * math.cos(a), .45 + 1.55 * .95 * math.sin(a); sweep('frg', [(x, y, .012), (x + .07 * math.cos(a), y + .07 * math.sin(a), .006)], .008, cw[1], 4)
    hx, hy = .05, .15; place('chair', 1.36, hx, hy + .58, .02, 0)
    place('plant', 1.40, -2.22, 2.6, 0, 30); ln = len(load(S_['lamp'])); place('lamp', 1.95, 1.02, 1.35, .02, 0, pick=lambda i, n: i == 1); la = bpy.data.lights.new('lpp', 'POINT'); la.energy = 38; la.color = (1, .70, .38); la.shadow_soft_size = .12; o = bpy.data.objects.new('lpp', la); bpy.context.collection.objects.link(o); o.location = (1.02, 1.35, 1.72); o.visible_glossy = False
    place('trunk', .62, .98, .55, .02, -14)
    # goldfish bowl on his old suitcases
    bx, by, bz = .92, .50, .655; gw = bpy.data.materials.new('bowl'); gw.use_nodes = True; nt = gw.node_tree; o_ = nt.nodes['Material Output']; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .94, .98, 1); g_ = nt.nodes.new('ShaderNodeBsdfGlossy'); g_.inputs['Roughness'].default_value = .03; m_ = nt.nodes.new('ShaderNodeMixShader'); fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value = .25; nt.links.new(fr.outputs['Facing'], m_.inputs[0]); nt.links.new(tr.outputs[0], m_.inputs[1]); nt.links.new(g_.outputs[0], m_.inputs[2]); nt.links.new(m_.outputs[0], o_.inputs['Surface'])
    o = lathe('bwl', [(.07, 0), (.13, .03), (.165, .11), (.155, .19), (.115, .245), (.125, .26)], gw, 36); o.location = (bx, by, bz); o = lathe('sand', [(0, .035), (.125, .035), (.11, .012), (0, .006)], BS.tex_mat('snd', 'noise', (.75, .52, .22), (.92, .72, .40), scale=60), 24); o.location = (bx, by, bz); o = lathe('wtr', [(0, .20), (.148, .20)], flat('wtt', (.55, .82, .90), .05), 24)
    o.location = (bx, by, bz - 50); og = flat('gfs', (.95, .28, .02), .35); ball((bx - .02, by - .02, bz + .125), .042, og, (1.35, .7, .9), 18); mesh('gft', [(bx + .03, by - .02, bz + .125), (bx + .095, by - .02, bz + .175), (bx + .08, by - .02, bz + .125), (bx + .095, by - .02, bz + .075)], [(0, 1, 2), (0, 2, 3)], og); [ball((bx - .052, by - .02 + s * .024, bz + .135), .009, dk, seg=8) for s in S1]; sweep('wed', [(bx + .07, by + .04, bz + .03), (bx + .055, by + .04, bz + .10), (bx + .075, by + .04, bz + .17)], .007, M['g'][0], 6)
    # washing line between the columns
    ly, zl = 3.4, 3.62; LZ = lambda x: zl + .10 * (x + 1.4) ** 2; sweep('lin', [(x, ly + max(0, x + .2) * 1.05, LZ(x)) for x in np.linspace(-5.2, 1.32, 30)], .010, flat('lnr', (.85, .80, .70), .7), 6)
    def peg(x): box((x, ly, LZ(x) + .01), (.022, .035, .085), flat('peg', (.86, .55, .24), .6))
    sh = [(-.30, 0), (-.10, .0), (0, -.05), (.10, 0), (.30, 0), (.50, -.24), (.37, -.34), (.27, -.22), (.27, -.66), (-.27, -.66), (-.27, -.22), (-.37, -.34), (-.50, -.24)]; bxr = [(-.26, 0), (.26, 0), (.31, -.38), (.03, -.38), (0, -.22), (-.03, -.38), (-.31, -.38)]; sk = [(-.075, 0), (.075, 0), (.075, -.28), (.21, -.36), (.19, -.45), (.02, -.45), (-.075, -.36)]
    for x, s_, m in ((-2.12, sh, cw[2]), (-1.24, bxr, flat('bxw', (.94, .92, .88), .8)), (-.72, sk, cw[0]), (-.38, sk, cw[0])):
        z = LZ(x) - .02; poly('cl', s_, x, ly, z, m); [peg(x + a) for a in ((-.24, .24) if s_ is not sk else (-.05, .05))]
        if s_ is bxr: ht = [(0, -.03), (.03, .01), (.022, .035), (0, .02), (-.022, .035), (-.03, .01)]; [mesh('hrt', [(x + a + u * 1.3, ly - .03, z + b + w * 1.3) for u, w in ht], [tuple(range(6))], cw[0]) for a, b in ((-.17, -.08), (0, -.11), (.17, -.08), (-.19, -.25), (.19, -.25))]
        if s_ is sk: mesh('skb', [(x + a, ly - .025, z + b) for a, b in ((-.078, -.03), (.078, -.03), (.078, -.09), (-.078, -.09))], [(0, 1, 2, 3)], wt)
    # breakfast on the floor: camping stove, pan with eggs, his slippers, a kettle
    fx, fy = -.36, -1.36; o = lathe('stv', [(0, 0), (.13, 0), (.13, .07), (.10, .09), (0, .09)], flat('stvm', (.10, .34, .52), .35), 28); o.location = (fx, fy, .034); [sweep('stl', [(fx, fy, .09), (fx + .12 * math.cos(a), fy + .12 * math.sin(a), .125)], .008, dk, 6) for a in (0, 1.57, 3.14, 4.71)]; [sweep('flm', [(fx + .05 * math.cos(a), fy + .05 * math.sin(a), .09), (fx + .075 * math.cos(a), fy + .075 * math.sin(a), .125)], lambda t: .012 * (1 - t) + .002, flat('flmb', (.15, .45, 1), .4, emit=4), 6) for a in np.linspace(0, 5.6, 9)]
    o = lathe('pan', [(0, .13), (.15, .13), (.19, .175), (.182, .175), (.145, .14), (0, .14)], flat('panm', (.045, .045, .05), .35, metal=.5), 36); o.location = (fx, fy, .034); sweep('pnh', [(fx + .17, fy - .03, .20), (fx + .42, fy - .07, .235)], .016, flat('pnhm', (.48, .20, .08), .5), 10)
    sm0 = set(bpy.data.objects); ew = flat('egw', (.93, .91, .86), .3); ey = flat('egy', (.96, .52, .03), .2); [(ball((fx + a, fy + b, .181), .062, ew, (1.15, .95, .10), 20), ball((fx + a, fy + b, .189), .026, ey, (1, 1, .65), 14)) for a, b in ((-.055, -.03), (.065, .035))]; SM.update(o.name for o in bpy.data.objects if o not in sm0); W.acard(N.steam_png(), (fx, fy + .05, .22), .24, .40, cam, .8)
    for c in (0, 1):                                                                            # checked picnic cloth, bread, milk, jam
        N_ = 14; vv = [(-.98 + 1.62 * i / N_, -1.86 + .92 * j / N_, .034 + .006 * math.sin(i * 1.7 + j)) for j in range(N_ + 1) for i in range(N_ + 1)]; mesh('pcl', vv, [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(N_) for i in range(N_) if (i + j) % 2 == c], flat('pc%d' % c, ((.92, .89, .82), (.74, .07, .06))[c], .85))
    bd = BS.tex_mat('bread', 'noise', (.55, .28, .08), (.82, .52, .20), scale=22, bump=.3); sweep('bag', [(.08, -1.68, .08), (.22, -1.60, .092), (.38, -1.52, .08)], lambda t: .052 * math.sin(math.pi * (.12 + .76 * t)) ** .5, bd, 14)
    o = lathe('mlk', [(0, 0), (.052, 0), (.055, .02), (.055, .15), (.024, .20), (.024, .235), (0, .235)], flat('mlkm', (.93, .92, .88), .12), 24); o.location = (.40, -1.16, .032); o = lathe('mlc', [(.028, .232), (.028, .25), (0, .252)], cw[2], 20); o.location = (.40, -1.16, .032)

    o = lathe('jam', [(0, 0), (.045, 0), (.05, .07), (.04, .08), (0, .08)], flat('jamm', (.55, .02, .04), .08), 20); o.location = (-.76, -1.42, .032); o = lathe('jml', [(.046, .078), (.046, .10), (0, .102)], cw[3], 20); o.location = (-.76, -1.42, .032)
    # ---- people
    k = 'ah_man'; H = 1.72; D = H / 2.69; T.DM[k] = D; B5.SPEC[k] = k; seat = .50; hip = .80 - seat / D; ft = 1 - hip / .80; Pr = dict(RR.idle(0), breathe=0); Pr['hip_dy'] = hip; Pr['lean_side'] = -3; Pr['legs'] = {1: [(.20, .24, .10), (.20, ft, .10)], -1: [(-.24, .24, .10), (-.25, ft, .10)]}; cu = (-.60, 1.34); Pr['arms'] = {-1: reach(k, Pr, 4, -1, cu[0], cu[1], .22, .10), 1: [(.44, .24, .06), (.30, .50, .14)]}; add(k, H, hx, hy, .05, 4, Pr, 'calm')
    ch = flat('china', (.92, .90, .86), .12); cx, cy, cz = hx + cu[0] * D, hy - .11, .05 + cu[1] * D; o = lathe('cup', [(0, .01), (.045, 0), (.060, .02), (.082, .09), (.085, .115), (.074, .115), (.050, .03), (0, .025)], ch); o.location = (cx - .02, cy, cz - .03); o = lathe('cr_', [(.0815, .068), (.0858, .098)], cw[0]); o.location = (cx - .02, cy, cz - .03); sweep('cuh', [(cx + .06, cy, cz + .065), (cx + .105, cy, cz + .05), (cx + .10, cy, cz + .01), (cx + .045, cy, cz)], .010, ch, 8); W.acard(N.steam_png(), (cx - .02, cy + .02, cz + .09), .20, .42, cam, .9)
    k = 'ah_guard'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = -7; Pr['hip_dy'] = .04; Pr['arms'] = {1: [(.50, -.02, .06), (.86, -.10, .10)], -1: [(-.46, .20, .06), (-.28, .46, .12)]}; Pr['legs'] = {s: [(s * .11, .47, .06), (s * .15, .96, 0)] for s in S1}; add(k, 1.80, 1.22, -.22, .0, 340, Pr, 'furious')
    k = 'ah_girl'; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 5; Pr['hip_dy'] = .03; Pr['arms'] = {1: [(.40, -.20, .06), (.46, -.62, .10)], -1: [(-.42, .06, .06), (-.62, .30, .08)]}; Pr['legs'] = {s: [(s * .10, .47, .06), (s * .13, .97, 0)] for s in S1}; add(k, 1.28, -1.05, -.42, .0, 20, Pr, 'joy')
    place('case', .74, -1.52, -.12, 0, 12)
    E['calm'] = dict(E['happy'], mouth='smile'); E['joy'] = dict(E['happy'], mouth='grin_open'); E['furious'] = dict(E['angry'], mouth='mouth_teeth' if False else E['angry'].get('mouth', 'teeth'))
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 90; ar.size = 5; ar.color = (1, .88, .72); o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1, -5.5, 4.6); o.rotation_euler = (V((0, 1.5, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    # window light: a big sheet above the hall with openings, so the sun falls in a warm pool on his home and as a window patch on the calm wall
    ZG = 9.; dv = (.616 / .559, .555 / .559); up = lambda x, y, z: (x - dv[0] * (ZG - z), y - dv[1] * (ZG - z))
    fl_ = [up(x, y, 0) for x, y in ((-2.6, -2.5), (3.3, -2.7), (3.6, 2.1), (-1.6, 2.3))]; wl = [[up(x, YW - .05, z) for x, z in ((a, b), (a + .62, b + .10), (a + .62, b + .92), (a, b + .82))] for a in (2.15, 2.87) for b in (2.35, 3.28)]
    import mathutils.geometry as g_eo
    lp = [[V((x, y, ZG)) for x, y in p] for p in [[(-30, -30), (20, -30), (20, 3.3), (-30, 3.3)], fl_] + wl]; fc = g_eo.tessellate_polygon(lp); gob = mesh('gobo', [tuple(p) for l in lp for p in l], [tuple(f) for f in fc], dk); gob.visible_camera = gob.visible_diffuse = gob.visible_glossy = False
    for o in no_sh: o.visible_shadow = False
    bpy.context.view_layer.update(); Q.finish(sc); b4 = set(bpy.data.objects); shoot(sc, cam, V((.12, 1.0, 1.60)), 24, 2.6, 4.9, 4.0)
    import ink_lines; ink_lines.ink(sc, sc.render.filepath, [o for o in bpy.data.objects if o not in b4 and o.type == 'MESH'], SEE + [o for o in bpy.data.objects if o.name.startswith('gls') or o.name in SM or o.name.split('.')[0] in ('frg', 'peg', 'lin', 'skb', 'hrt', 'pcl')], skip=[gob])


if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

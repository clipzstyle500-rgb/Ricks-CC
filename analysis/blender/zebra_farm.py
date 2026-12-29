#!/usr/bin/env python3
"""Zebra cows video, look picture: the farmer paints his cow, the rich lady next door laughs, the zoo truck slows down behind them.
python zebra_farm.py OUT.png [--scale 50] [--samples 24]
Models (Sketchfab, CC Attribution): "Cow" by kenchoo, "Cartoon Zebra with 7 animations" by jungle_jim, "1938 Vairogs V8 flatbed truck" by robinmikart, "Red Barn" by volvor, "Milk churn" by Teemu_D."""
import airport_home as AH
from airport_home import *
import farm_cow as FC
from mathutils.bvhtree import BVHTree
q = random.Random(5); S_.update(zebra='c77056f81b564805a1001f3933d5d0fc', truck='1986239266ee44c788fd6effe4055704', barn='906b74a1b8d7443eb66545dcc8a1b1c7', churn='19cc737aa275493885465828473a8e25')
RS.S['zf_farmer2'] = dict(B_, main=(244, 232, 204), sec=(58, 104, 178), accent=(244, 200, 84), top='overalls', shape='egg', build=1.36, tall=1.04, legs_k=.82, shoe_col=(120, 74, 44), hat='strawflat', hat_col=(236, 190, 92), band=(58, 104, 178), hair='tufts', hair_col=(196, 194, 198), mustache=True, must_col=(196, 194, 198), brow_col=(130, 126, 130), blush=True)
RS.S['zf_lady2'] = dict(B_, sho_k=.25, main=(208, 34, 44), sec=(255, 246, 230), accent=(246, 206, 104), top='gala', shape='bell', build=1.16, tall=1.06, legs_k=.84, shoe_col=(208, 34, 44), hat='strawflat', hat_col=(214, 40, 48), band=(255, 244, 226), hair='curly', hair_col=(246, 200, 96), brow_col=(150, 100, 40), blush=True)
FA, LA = (-1.14, -.10), (1.27, -.35); CAM = V((.05, -5.5, 1.30))


RS.S['zf_driver'] = dict(B_, main=(226, 196, 120), top='khaki', accent=(240, 200, 90), shape='tube', build=.8, tall=1.0, legs_k=.8, hat='cap', hat_col=(120, 82, 46), hair='tufts', hair_col=(60, 42, 34), mustache=True, must_col=(60, 42, 34))


def ss(a, b, v): t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def hz(x, y): return 3.15 * ss(2.4, 12.2, y) * (1 + .06 * math.sin(x * .35 + 1)) + 3.2 * ss(15, 60, y) * (.75 + .25 * math.sin(x * .07 + 2)) + .03 * math.sin(x * 1.1) * math.sin(y * .9)
def zebra(x, y, z, h, rz):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, S_['zebra'], 'model.glb')); new = [o for o in bpy.data.objects if o not in b]; bpy.context.scene.frame_set(20); d = bpy.context.evaluated_depsgraph_get()
    o = next(o for o in new if o.type == 'MESH' and 'Ico' not in o.name); e = o.evaluated_get(d); m = bpy.data.meshes.new_from_object(e); m.transform(e.matrix_world)
    for o in new: bpy.data.objects.remove(o)
    for n in m.materials[0].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': [m.materials[0].node_tree.links.remove(l) for l in list(n.inputs['Alpha'].links)]; n.inputs['Alpha'].default_value = 1; n.inputs['Roughness'].default_value = .5
    lo, hi = bbox([m]); return put(m, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(h / (hi.z - lo.z), 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
def recol(m, c, r=.3):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; [m.node_tree.links.remove(l) for l in list(i.links)]; i.default_value = (*c, 1); b.inputs['Roughness'].default_value = r
def bucket(x, y, z, s, met, liq, band):
    """Zinc bucket, paint to the top, runs of paint down the side."""
    o = lathe('bk', [(0, 0), (.118, 0), (.122, .012), (.160, .27), (.170, .285), (.160, .292), (.150, .27), (.146, .235)], met, 36); o.location = (x, y, z); o.scale = (s, s, s); o = lathe('bkp', [(0, .276), (.153, .276)], liq, 36); o.location = (x, y, z); o.scale = (s, s, s)
    for h in (.07, .19): o = lathe('bkr', [(.124 + h * .14, h - .008), (.131 + h * .14, h), (.124 + h * .14, h + .008)], met, 36); o.location = (x, y, z); o.scale = (s, s, s)
    sweep('bkh', [(x + s * .165 * math.cos(a), y - s * .10 * math.sin(a) - .01, z + s * (.27 + .03 * math.sin(a))) for a in np.linspace(0, 3.1416, 14)], .007 * s, met, 8)
    for i, a in enumerate((-2.2, -1.75, -1.5, -1.1, -.7)): l = q.uniform(.06, .19); sweep('drp', [(x + s * (.163 - .14 * t * l / .27 * .27) * math.cos(a), y + s * (.163 - .038 * t * l / .27) * math.sin(a), z + s * (.285 - l * t)) for t in np.linspace(0, 1, 6)], lambda t: s * (.012 + .008 * (t > .8)), liq, 8)


def scene(sc):
    # cows first (their walking rig sets the frame)
    H = 1.50; hero = FC.cow('zebra', 150, -.02, .98, 0, 34, 1.56, 0, lid=.30); more = [(-1.06, 9.0, -72, 200, 1, 1.32), (.86, 7.8, 14, 95, 2, .92)]
    for x, y, a, f, s, h in more: FC.cow('zebra', f, x, y, hz(x, y) - .02, a, h, s, lid=.40)
    bpy.context.view_layer.update()
    K['sky'](sc, None); W.sun(0, 0, 0, 0); M = K['mats'](); W.grid('gr', -75, 75, -9, 130, 170, 190, hz, BS.tex_mat('grs', 'noise', (.05, .2, .01), (.1, .3, .02), scale=1))
    wd = P('fw', 'wood_planks', .5, (.86, .62, .40), 1.0); pw = W.paint('pwf', (.90, .86, .76)); zn = flat('znc', (.50, .53, .56), .34, metal=.85); blk = flat('bpt', (.010, .010, .012), .12); wht = flat('wpt', (.90, .88, .83), .22)
    # fence along the field, with the gate open between the two farms
    def fence(pts):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for x, y in ((x0, y0), (x1, y1)): o = box((x, y, hz(x, y) + .45), (.11, .11, 1.0), pw); o.rotation_euler.z = q.uniform(-.1, .1); mesh('cap', [(x + a * .07, y + b * .07, hz(x, y) + .95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, hz(x, y) + 1.05)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], pw)
            for h in (.36, .72): a, b = V((x0, y0 - .06, hz(x0, y0) + h + q.uniform(-.03, .03))), V((x1, y1 - .06, hz(x1, y1) + h + q.uniform(-.03, .03))); o = box((a + b) / 2, ((b - a).length + .12, .035, .13), pw); o.rotation_euler = ((b - a).to_track_quat('X', 'Z')).to_euler()
    fence([(-7.0 + 1.55 * i, 3.9 + .12 * math.sin(i)) for i in range(10)])
    # lane on the hill with the zoo truck; a real zebra looks out of the back at the painted cow
    ly = 11.8; path_m = BS.tex_mat('verge', 'noise', (.3, .2, .1), (.5, .36, .2), scale=10); W.grid('lane', -30, 30, ly - 1.5, ly + 1.6, 120, 8, lambda x, y: hz(x, y) + .03, path_m)
    tx, ty = 2.85, ly - .1; tz = hz(tx, ty) + .03; ms = load(S_['truck']); teal, cream = (.02, .235, .24), (.80, .64, .36)
    for n, m in ms:
        for t in m.materials:
            nm = t.name.split('.')[0]
            if nm == 'van_paint_2': recol(t, teal, .22)
            elif nm == 'paint2': recol(t, cream, .25)
            elif nm == 'v8wheel': recol(t, cream, .3)
            elif nm == 'Glass': g_ = next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [t.node_tree.links.remove(l) for l in list(g_.inputs['Alpha'].links)]; g_.inputs['Alpha'].default_value = .10
            elif nm == 'textureford': recol(t, cream, .4)
    lo, hi = bbox([m for _, m in ms]); lo.z = min(v.co.z for n, m in ms if 'tyre' in n for v in m.vertices) + .16; k = .98; T4 = Matrix.Translation((tx, ty, tz)) @ Matrix.Rotation(math.radians(-90 + TR), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))); [put(m, T4) for _, m in ms]
    pl = next(m for n, m in ms if 'planks' in n); a, b = bbox([pl]); bed = T4 @ V(((a.x + b.x) / 2, (a.y + b.y) / 2, b.z)); zebra(bed.x - .05, bed.y - .10, bed.z, 1.80, ZR); gs = [bbox([m]) for n, m in ms if n.startswith(('Cube.072_Glass', 'Cube.001_Glass'))]; c = sum(((a + b) / 2 for a, b in gs), V((0, 0, 0))) / len(gs); DRV.append(T4 @ c)
    # barn, hay, windmill, trees
    for n, m in load(S_['barn']):
        for t in m.materials:
            bs = next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links
            if l: h_ = t.node_tree.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Hue'].default_value = .555; h_.inputs['Saturation'].default_value = 1.15; h_.inputs['Value'].default_value = 1.7; s_ = l[0].from_socket; t.node_tree.links.new(s_, h_.inputs['Color']); t.node_tree.links.new(h_.outputs[0], bs.inputs['Base Color'])
        LIB.setdefault('barn', []).append((n, m))
    place('barn', 6.2, -7.4, 22, hz(-6, 18) - .3, 28)
    W.windmill(3.6, 44, 1.7, 25) if WM else None
    tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(7.9, 19, hz(7.9, 19), 10, 1.75), (9.4, 19, hz(9, 19), 80, 2.0), (-1.9, 27, hz(-1, 27), 150, 1.25), (-15.5, 20, hz(-15, 20), 60, 1.9)] + [(q.uniform(-46, 46), q.uniform(48, 66), hz(0, 56) - .2, 50 * i, q.uniform(1.0, 1.7)) for i in range(26)])
    hl = BS.tex_mat('hill', 'noise', (.16, .32, .05), (.30, .42, .08), scale=.05); [ball((x, y, -4), r, hl, (1, 1, .26), 48) for x, y, r in ((-80, 190, 80), (30, 225, 95), (120, 200, 80))]
    # paint, buckets, the lady's wide milk tub with churns
    bucket(-.52, -.80, 0, 1.02, zn, blk, None); bucket(-1.36, -.95, 0, .98, zn, wht, None)
    mx_, my_ = .26, -1.70; o = lathe('tub', [(0, 0), (.40, 0), (.41, .02), (.47, .34), (.485, .36), (.47, .37), (.445, .35), (.44, .30)], zn, 48); o.location = (mx_, my_, 0); o.scale = (.86, .86, .86); [[setattr(o, 'location', (mx_, my_, 0)), setattr(o, 'scale', (.86, .86, .86))] for o in [lathe('trb', [(.405 + z * .19, z - .012), (.418 + z * .19, z), (.405 + z * .19, z + .012)], zn, 48) for z in (.09, .25)]]; [sweep('thd', [(mx_ + s * .86 * (.462 + b), my_ - .02, .86 * z) for b, z in ((-.01, .30), (.055, .30), (.065, .24), (.0, .22))], .012, zn, 8) for s in S1]; o = lathe('mlk', [(0, .315), (.44, .315)], flat('milk', (.95, .93, .87), .10), 48); o.location = (mx_, my_, 0); o.scale = (.86, .86, .86); [recol(t, (.46, .49, .50), .42) for _, m in LIB.setdefault('churn', load(S_['churn'])) for t in m.materials]; place('churn', .74, 2.04, 1.0, 0, 20)
    def splat(x, y, r, m, sd): rr = random.Random(sd); n = 22; mesh('spl', [(x, y, .035)] + [(x + r * (1 + (rr.uniform(.1, .5) if i % 3 == 0 else -rr.uniform(0, .2))) * math.cos(i / n * 6.283), y + .7 * r * (1 + (rr.uniform(.1, .5) if i % 3 == 0 else -rr.uniform(0, .2))) * math.sin(i / n * 6.283), .03) for i in range(n)], [(0, i + 1, (i + 1) % n + 1) for i in range(n)], m, True)
    # grass: greener near, golden on the hill; flowers and sunflowers at the fence
    gm = [Q.leafmat('gr%d' % i, c, .4, .45) for i, c in enumerate(((.17, .35, .03), (.36, .42, .06), (.50, .46, .08)))]; pr = [made(lambda s=s: K['blades']('gp%d' % s, 460, .42, .42, .05, .17, s, gm[s])) for s in range(3)]; PL = [[], [], []]; clear = [(FA[0] + .06, FA[1], .40), (LA[0], LA[1], .36), (-.52, -.8, .24), (-1.42, -.95, .24), (mx_, my_, .44), (.45, .15, .4), (-.4, 1.6, .3), (2.12, 1.05, .25), (mx_, my_ - .34, .20), (LA[0], LA[1] - .4, .3), (FA[0], FA[1] - .4, .3)]
    for y in np.concatenate([np.arange(-4.6, 3, .52), np.arange(3, 17, .40)]):
        for x in np.arange(-1.2 - .47 * (y + 5.5), 1.3 + .47 * (y + 5.5), .52 if y < 3 else .46):
            j = .2 if y < 3 else .42; x_, y_ = x + q.uniform(-j, j), y + q.uniform(-j, j)
            if abs(y_ - ly) < 1.2: continue
            low = any((x_ - a) ** 2 + ((y_ + .15 - b) * .75) ** 2 < r * r for a, b, r in clear); g = ss(1, 9, y_) + q.uniform(-.4, .4); PL[0 if g < .22 else 1 if g < .8 else 2].append((x_, y_, hz(x_, y_) - .02, q.uniform(0, 360), q.uniform(.26, .36) if low else q.uniform(.55, 1.15) * (1 if y_ < 3 else 1.35)))
    hill = [a for l in PL for a in l if a[1] > 2.6]; PL = [[a for a in l if a[1] <= 2.6] for l in PL]; PL[0] += [(a + q.uniform(-r, r), b + q.uniform(-r, r) - .1, -.02, q.uniform(0, 360), q.uniform(.26, .36)) for a, b, r in clear[:4] + clear[4:6] for _ in range(26)]
    for p, l in zip(pr, PL): dup(p, l)
    SL = (0., .12, .24, .36, .48); HP = {}
    for x, y, z, _, s in hill:
        sl = (hz(x, y + .3) - hz(x, y - .3)) / .6; i = min(range(5), key=lambda i: abs(SL[i] - sl)); c = 2 if ss(1, 9, y) + q.uniform(-.4, .4) > .6 else 1; HP.setdefault((i, c), []).append((x, y, z, q.choice((0, 0, -4, 4)), s))
    for (i, c), l in HP.items():
        o = made(lambda: K['blades']('gh', 460, .42, .42, .05, .17, 10 * i + c, gm[c]))
        for ob in o:
            for v in ob.data.vertices: v.co.z += SL[i] * v.co.y
        dup(o, l)
    dup(made(K['sunf_']), [(x + q.uniform(-.1, .1), 3.72 + q.uniform(-.1, .1), 0, q.uniform(-14, 14), q.uniform(1.0, 1.35)) for x in (-4.6, -4.2, -3.9)])
    fc = [flat('flw%d' % i, c, .6) for i, c in enumerate(((.93, .90, .84), (.95, .62, .05), (.80, .06, .05)))]; prf = [made(lambda i=i: [ball((.035 * math.cos(a), .035 * math.sin(a), .19), .024, fc[i], (1, 1, .5), 8) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .195), .018, fc[1 if i != 1 else 2], seg=8), sweep('st', [(0, 0, 0), (.01, 0, .19)], .005, gm[0], 5)]) for i in range(2)]
    FL = [[], []]
    for _ in range(150):
        y = q.uniform(-3.1, 3.5); x = q.uniform(-1, 1) * (1.2 + .47 * (y + 5.5))
        if abs(x) < .9 and y < 2.4 and q.random() < .8 or any((x - a) ** 2 + (y - b) ** 2 < (r + .22) ** 2 for a, b, r in clear + [(-.5, -1.2, .2), (-1.4, -1.35, .2), (FA[0], -.8, .3)]): continue
        FL[q.randrange(2)].append((x, y, 0, q.uniform(0, 360), q.uniform(.8, 1.25)))
    for p, l in zip(prf, FL): dup(p, l)
    # ---- people
    k = 'zf_farmer2'; h = 1.74; D = h / 2.69; x, y = FA; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 6; Pr['hip_dy'] = .05; bh = (.98, 1.42); Pr['arms'] = {1: reach(k, Pr, 24, 1, *bh, .16, .10), -1: [(-.46, .18, .06), (-.30, .50, .12)]}; Pr['legs'] = {s: [(s * .11, .46, .08), (s * .15, .95, 0)] for s in S1}; add(k, h, x, y, .02, 24, Pr, 'busy')
    hd = V((x + bh[0] * D, y - .06, bh[1] * D + .055)); me = hero.data; bv = BVHTree.FromPolygons([hero.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ray = (hd + V((.43, .10, .10)) - CAM).normalized(); hit = bv.ray_cast(CAM, ray)[0] or bv.find_nearest(hd)[0]; print('brush', hd, hit, (hit - hd).length)
    d = (hit - hd).normalized(); print(d); tip = hit; fer = tip - d * .17; st = hd - d * .10; hdl = flat('hdl', (.80, .20 * 2, .10), .35); sweep('brh', [st, hd, fer - d * .06], lambda t: .021 + .010 * math.sin(t * 3.1), P('brw', 'wood_planks', .4, (1.0, .66, .34), .5), 12); sweep('brf', [fer - d * .08, fer], .052, zn, 14); sweep('brb', [fer, fer.lerp(tip, .6), tip], lambda t: .058 - .008 * t ** 3, blk, 14)
    k = 'zf_lady2'; h = 1.72; D = h / 2.69; x, y = LA; T.DM[k] = D; B5.SPEC[k] = k; Pr = dict(RR.idle(.25)); Pr['lean_side'] = 7; Pr['hip_dy'] = .03; Pr['arms'] = {1: [(.36, .14, .06), (.58, .02, .10)], -1: [(-.44, .24, .06), (-.18, .44, .16)]}; Pr['legs'] = {s: [(s * .10, .47, .06), (s * .13, .97, 0)] for s in S1}; add(k, h, x, y, .02, 338, Pr, 'ladyl')
    for n, h, xy, a, L in (('pt_granny', 1.75, (-4.25, 9.6), 24, -5), ('pt_teen', 1.85, (-3.12, 9.3), 24, 6)): Pr = dict(RR.idle(.6)); Pr['lean_side'] = L; Pr['hip_dy'] = .05; s = 1; Pr['arms'] = {s: [(s * .44, -.10, .06), (s * .74, -.26, .10)], -s: [(-s * .44, .22, .06), (-s * .18, .46, .14)]}; add(n, h, *xy, hz(*xy) + .02, a, Pr, 'laughing')
    k = 'zf_driver'; h = .86; p_ = DRV[0]; Pr = dict(RR.idle(.25)); Pr['arms'] = {s: [(s * .2, .2, .06), (s * .24, .3, .12)] for s in S1}; add(k, h, p_.x + .15, p_.y - .25, p_.z - .66 * h, 336, Pr, 'wowd'); E['wowd'] = dict(E['shocked'], mouth='o', brow=.05, tilt=-.8); E['ladyl'] = dict(E['laughing'], brow=-.035)
    E['busy'] = dict(E['happy'], eyes='wide', mouth='tongue', brow=.02, pupil=(.75, .25))
    ar = bpy.data.lights.new('fill', 'AREA'); ar.energy = 60; ar.size = 5; ar.color = (1, .88, .70); o = bpy.data.objects.new('fill', ar); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.4); o.rotation_euler = (V((0, 1.2, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); Q.finish(sc); shoot(sc, CAM, V((.05, 1.5, 1.98)), 28, -1.5, 5.6, 9.0)


TR, ZR, WM = 10, 128, False; DRV = []
if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

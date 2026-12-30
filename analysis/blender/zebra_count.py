#!/usr/bin/env python3
"""Zebra cows video, takes J + K: shots 25-26 (counting) and 27-30 (washing, the zebra, "Nice... zebra."). One set: ten painted cows in a row and the zoo's zebra as number eleven.
J, frames 1538-1690: the farmer walks along the row and pats one back on each number > eleven? he looks at his hand, looks back > slow push to his face
K, frames 1676-1926: he washes cow after cow, the stripes run down, brown under them > the last one stays striped, the sponge falls apart > the lady over the low fence in zebra pyjamas > "Nice... zebra." > back: all three, the empty zoo truck, the driver with a carrot
python zebra_count.py [--take K] --frames 1700 | --range a b  [--scale] [--samples] [--new] | --cam   -> $GTFR/J1600.png, K1700.png"""
import zebra_kit as ZK
from zebra_kit import *
RR.HK[0] = 1.42; TAKE = opt('--take', 'J'); CXS = [-6.85 + 1.45 * i for i in range(10)]; CY = .78; RZ = 37; ZX, ZY, ZRZ = 8.28, .72, 143.
_p = (150, 95, 200, 20, 95, 150, 20, 200, 150, 95); ZA.COWS = [('zebra', _p[i], x, CY + .05 * sin(i * 2.1), RZ + 4 * sin(i * 1.7), i, 1.50 + .04 * sin(i * 3.), .34 + .08 * (i % 3 == 1)) for i, x in enumerate(CXS)]
FY = -.62; LP = V((10.02, -.30, 0)); FN = [(9.72, 2.3), (9.62, 1.15), (9.50, .02), (9.37, -1.10)]
_d = dict(RS.S['zf_driver']); KD = spec('zf_driver_b', 1.66, **_d)
KL2 = spec('zf_lady_zpj', 1.66, bendy=True, zcloth=True, main=STRIPE, sec=STRIPE, accent=(250, 220, 120), top='pyjama', shape='bell', build=1.12, tall=1.06, legs_k=.84, shoe_col=(240, 150, 170), hair='curly', hair_col=(246, 200, 96), brow_col=(150, 100, 40), brow_under=True, blush=True)
SP0, BRK = 1764, 1783                                                                      # the last one: fast rubbing, sponge falls apart


def wash_nodes():
    """The paint on every cow gets a washing line: above it the paint is gone. Runs keep the edge uneven."""
    G['wash'] = []
    for cw in G['cows']:
        me = cw['o'].data; lv = None
        for k, m in enumerate(list(me.materials)):
            if m.name.startswith('cow_zebra'):
                m = m.copy(); me.materials[k] = m; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; bs = nt.nodes['Principled BSDF']; cm = bs.inputs['Base Color'].links[0].from_node; cov = cm.inputs[0].links[0].from_socket
                at = next(n for n in nt.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'rest'); sp = N('ShaderNodeSeparateXYZ'); L(at.outputs['Vector'], sp.inputs[0]); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (15, 15, 1.1); L(at.outputs['Vector'], mp.inputs[0]); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1; L(mp.outputs[0], ns.inputs['Vector'])
                a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L(ns.outputs[0], a.inputs[0]); a.inputs[1].default_value = -1.15; L(sp.outputs[2], a.inputs[2]); v = N('ShaderNodeValue'); v.name = 'WASH'; lv = m.name; d = N('ShaderNodeMath'); d.operation = 'SUBTRACT'; L(a.outputs[0], d.inputs[0]); L(v.outputs[0], d.inputs[1])
                r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = -.02; r.inputs[2].default_value = .02; r.inputs[3].default_value = 1; r.inputs[4].default_value = 0; L(d.outputs[0], r.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(cov, mu.inputs[0]); L(r.outputs[0], mu.inputs[1])
                for l in list(cov.links):
                    if l.to_node != mu: s = l.to_socket; nt.links.remove(l); L(mu.outputs[0], s)
            elif m.name.startswith('clid'): m = m.copy(); me.materials[k] = m; ld = m.name
        G['wash'].append((lv, ld))
def zturn(yaw, pch, ch=0.):
    v, w = G['z2v'], G['z2w']; d = v - G['z2p']; a = yaw * w; p = pch * w; y1 = d[:, 1] * np.cos(p) - d[:, 2] * np.sin(p); z1 = d[:, 1] * np.sin(p) + d[:, 2] * np.cos(p); G['z2'].data.vertices.foreach_set('co', (G['z2p'] + np.stack([d[:, 0] * np.cos(a) - y1 * np.sin(a), d[:, 0] * np.sin(a) + y1 * np.cos(a), z1], 1)).ravel()); G['z2'].data.update()
def build():
    sc = ZA.build(); hide_props(('truck',)); no_old_buckets(); blk, zn, wht, st = [bpy.data.materials[n] for n in ('bpt', 'znc', 'wpt', 'pstw')]
    for o in bpy.data.objects:                                                             # the small yard fence and the tall plants behind the row
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ('pwf', 'pstw'):
            c = o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8)
            if 1.2 < c.x < 4.8 and 1.8 < c.y < 3.6: o.hide_render = True
        elif o.type == 'MESH' and o.data.name.split('.')[0] == 'sunf' and o.location.y < 3.1: o.hide_render = True
    z = zebra(ZX, ZY, .02, 1.86, ZRZ); G['z2'] = z; me = z.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); G['z2v'] = v; ln = np.ptp(v[:, 1]); fr = 1 if v[v[:, 2] > np.percentile(v[:, 2], 97), 1].mean() > v[:, 1].mean() else -1; y_ = v[:, 1] * fr; t = np.clip((y_ - (y_.max() - .42 * ln)) / (.20 * ln), 0, 1) * np.clip((v[:, 2] - v[:, 2].min() - .42 * np.ptp(v[:, 2])) / (.25 * np.ptp(v[:, 2])), 0, 1); G['z2w'] = t * t * (3 - 2 * t); G['z2p'] = v[(G['z2w'] > .15) & (G['z2w'] < .6)].mean(0); hd = v[:, 1] * fr > y_.max() - .06 * ln; G['z2m'] = v[hd].mean(0)
    wash_nodes(); dx = .16; feet = [(x + dx, FY) for x in np.arange(-1.2, 7.4, .5)]; hoof = [(x + a, CY + b) for x in CXS + [ZX] for a, b in ((-.35, .45), (.35, -.35), (0, 0), (.1, .5), (-.1, -.4))]
    low_grass(feet + hoof + [(LP.x, LP.y), (8.75, -.72)]); flowers(260, -1.5, 11.6, -3.1, -1.0, [(8.75, -.72), (LP.x, LP.y)] + feet); flowers(150, 6.2, 11.2, -4.9, -2.9, [], 31)
    pw = bpy.data.materials['pwf']
    for x, y in FN: box((x, y, .40), (.11, .11, .82), st)
    for (x0, y0), (x1, y1) in zip(FN, FN[1:]):
        a, b = V((x0, y0 + .10, .83)), V((x1, y1 - .10, .83)); o = box((a + b) / 2, ((b - a).length + .05, .15, .035), pw); o.location.z += .002 * (y1 > 0); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
        for h in (.27, .56): a, b = V((x0 - .06, y0, h)), V((x1 - .06, y1, h)); o = box((a + b) / 2, ((b - a).length - .004, .035, .11), pw); o.rotation_euler = (b - a).to_track_quat('X', 'Z').to_euler()
    # sponge in six pieces, foam, drops, bucket with soap water, carrot
    ye = BS.tex_mat('spg', 'noise', (.98, .62, .05), (.86, .42, .02), scale=60); hl = flat('sph', (.52, .24, .01), .9); rr = random.Random(4); G['sp'] = []
    for i in range(6):
        cx, cz = (i % 3 - 1) * .078, (i // 3 - .5) * .078
        def pc():
            o = box((0, 0, 0), (rr.uniform(.07, .10), .085, rr.uniform(.06, .09)), ye); o.rotation_euler = (rr.uniform(-.6, .6), rr.uniform(-.6, .6), 0); md = o.modifiers.new('b', 'BEVEL'); md.width = .024; md.segments = 4; [ball((rr.uniform(-.03, .03), -.042, rr.uniform(-.03, .03)), rr.uniform(.006, .011), hl, (1, .5, 1), 8) for _ in range(5)]
        g = grp('sp', made(pc)); g['c'] = (cx, 0, cz); G['sp'].append(g)
    def whole(): o = box((0, 0, 0), (.25, .11, .16), ye); md = o.modifiers.new('b', 'BEVEL'); md.width = .035; md.segments = 5; [ball((rr.uniform(-.10, .10), -.053, rr.uniform(-.06, .06)), rr.uniform(.006, .013), hl, (1, .5, 1), 8) for _ in range(26)]
    G['sp0'] = grp('sp0', made(whole))
    fm = flat('foam', (.95, .97, 1.0), .25); G['fo'] = []; proto = [mesh_join([ball((rr.uniform(-.05, .05), rr.uniform(-.03, .02), rr.uniform(-.045, .045)), rr.uniform(.022, .045), fm, seg=14) for _ in range(9)]) for _ in range(3)]
    WC_ = (6, 7, 8, 9, 'z'); G['fv'] = {}
    for k in WC_:
        if k == 'z': M4 = z.matrix_world; P_ = np.array([(M4 @ V(p))[:] for p in v]); nr = np.array([(M4.to_3x3() @ n.vector)[:] for n in me.vertex_normals]); R = None
        else: c = G['cows'][k]; M4 = c['o'].matrix_world; P_ = np.array([(M4 @ V(p))[:] for p in c['a']]); nr = np.array([(M4.to_3x3() @ n.vector)[:] for n in c['o'].data.vertex_normals])
        ok = np.where((nr[:, 1] < -.35) & (P_[:, 2] > .72) & (P_[:, 2] < 1.32) & (P_[:, 1] > .15))[0]; ix = [int(rr.choice(ok)) for _ in range(46)]; G['fv'][k] = []
        for j in ix: o = proto[j % 3].copy(); bpy.context.collection.objects.link(o); o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), 0); G['fv'][k].append((o, j, rr.random(), rr.uniform(.7, 1.35)))
    [setattr(o, 'location', HID) for o in proto]; G['wd'] = [(ball(HID[:], .017, (blk, wht)[i % 2], (1, 1, 1.5), 8), rr.random(), rr.uniform(-.55, .45), rr.uniform(-.2, .3), rr.uniform(.6, 1.1)) for i in range(40)]
    b_ = made(lambda: (bucket(0, 0, 0, 1.0, zn, wht, None), [ball((rr.uniform(-.12, .12), rr.uniform(-.12, .12), .29 + rr.uniform(0, .03)), rr.uniform(.03, .05), fm, seg=12) for _ in range(26)]))
    for o in [o for o in b_ if o.name.startswith('drp')]: b_.remove(o); bpy.data.objects.remove(o)
    G['pail'] = grp('pail', b_); ora = flat('crt', (.95, .30, .02), .4); gn = flat('crg', (.10, .42, .05), .6); G['crt'] = grp('crt', made(lambda: (sweep('crt', [(0, 0, 0), (0, 0, .30)], lambda t: .010 + .036 * min(1, t * 1.25) * (1 - .3 * (t > .93)), ora, 14), [sweep('crl', [(0, 0, .29), (.05 * cos(a), .05 * sin(a), .37), (.10 * cos(a), .10 * sin(a), .42)], .010, gn, 6) for a in (0, 1.3, 2.5, 3.8, 5.)])))
    G['grs'] = grp('grs', made(lambda: [sweep('gs', [(0, 0, 0), (.03 * i, -.04, -.05), (.05 * i, -.05, -.13 - .02 * abs(i))], .007, bpy.data.materials['gr0'], 5) for i in (-2, -1, 0, 1, 2)])); G['zeb'].hide_render = True; return sc
def mesh_join(obs):
    vs, fs = [], []
    for o in obs:
        M4 = o.matrix_world if o.matrix_world != Matrix() else Matrix.LocRotScale(o.location, o.rotation_euler, o.scale); k = len(vs); vs += [M4 @ v.co for v in o.data.vertices]; fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
    m = obs[0].data.materials[0]; [bpy.data.objects.remove(o) for o in obs]; o = mesh('foam', vs, fs, m, True); return o


if TAKE == 'J':
    F0, F1 = 1538, 1691
    KEYS = [(1530, (-.65, -4.05, 1.42), (.40, .1, 1.20), 1.0, 4.0, .96), (1556, (.70, -4.15, 1.36), (1.50, .1, 1.20), .6, 4.2, .96), (1580, (2.45, -4.05, 1.30), (3.15, .1, 1.20), .1, 4.1, .97), (1604, (4.25, -3.85, 1.27), (4.85, .1, 1.21), -.4, 3.9, .98), (1626, (5.95, -3.55, 1.28), (6.55, .1, 1.23), -.7, 3.6, .98), (1645, (6.88, -3.14, 1.33), (7.22, .0, 1.28), -.7, 2.9, 1.0), (1664, (6.92, -2.78, 1.40), (7.13, -.1, 1.33), -.4, 2.45, 1.01), (1694, (6.90, -2.44, 1.46), (7.09, -.1, 1.38), 0, 2.1, 1.02)]
else:
    F0, F1 = 1675, 1927
    KEYS = [(1668, (2.15, -3.60, 1.30), (2.70, .1, 1.20), .8, 3.4, 1.0), (1690, (2.60, -3.66, 1.28), (3.08, .1, 1.20), .6, 3.5, 1.0), (1714, (3.70, -3.74, 1.27), (4.12, .1, 1.20), .2, 3.6, 1.0), (1738, (4.95, -3.72, 1.26), (5.32, .1, 1.21), -.2, 3.6, 1.0), (1760, (6.10, -3.68, 1.28), (6.42, .1, 1.21), -.4, 3.6, 1.0), (1782, (6.98, -3.80, 1.32), (7.20, .1, 1.22), -.3, 3.7, 1.0), (1802, (8.00, -3.84, 1.36), (8.14, .1, 1.24), -.1, 3.5, 1.0), (1822, (9.24, -3.36, 1.40), (9.40, -.1, 1.27), .4, 2.9, 1.02), (1846, (9.66, -2.72, 1.43), (9.74, -.1, 1.33), .6, 2.4, 1.03), (1872, (9.56, -2.62, 1.45), (9.66, -.1, 1.34), .5, 2.3, 1.03), (1894, (9.10, -3.60, 1.43), (9.14, .1, 1.36), .2, 3.2, .98), (1914, (8.52, -5.25, 1.34), (8.50, .1, 1.52), 0, 5.0, .93), (1932, (8.44, -6.02, 1.30), (8.42, .1, 1.60), 0, 5.8, .92)]
PT = path(KEYS)
if TAKE == 'K':                                                                          # keep the farmer whole while the sponge breaks: this path only between 1725 and 1850
    OLD = {1760: (1760, (6.25, -3.55, 1.28), (6.58, .1, 1.21), -.5, 3.5, 1.0), 1782: (1782, (7.35, -3.38, 1.32), (7.58, .1, 1.22), -.5, 3.3, 1.0), 1802: (1802, (8.30, -3.50, 1.36), (8.42, .1, 1.24), -.1, 3.2, 1.0), 1822: (1822, (9.30, -3.25, 1.40), (9.40, -.1, 1.27), .4, 2.9, 1.02)}
    _o = path([OLD.get(k_[0], k_) for k_ in KEYS]); _n = PT; _w = lambda f: ease(seg(f, 1725, 1747)) * (1 - ease(seg(f, 1832, 1850)))
    PT = ([(lambda f, a_=a_, b_=b_: a_(f) + (b_(f) - a_(f)) * _w(f)) for a_, b_ in zip(_o[0], _n[0])], _n[1])
E['cnt'] = dict(E['happy'], mouth='smile', pupil=(.8, -.1)); E['cnt2'] = dict(E['happy'], mouth='line', pupil=(.8, -.1)); E['hm1'] = dict(E['happy'], mouth='line', eyes='wide', pupil=(.6, .4), brow=.03); E['hm2'] = dict(E['shocked'], mouth='smirk', brow=.05, tilt=-.3, pupil=(-.85, .0)); E['hm3'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.6, pupil=(.0, .05)); E['hm4'] = dict(E['shocked'], mouth='wavy', brow=.08, tilt=-.7, pupil=(.85, .05))
E['wsh'] = dict(E['happy'], mouth='smile', pupil=(.8, .0)); E['wsh2'] = dict(E['happy'], mouth='teeth', brow=-.02, tilt=.3, pupil=(.8, .0)); E['wsh3'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.6, pupil=(.8, -.2)); E['wsh4'] = dict(E['shocked'], mouth='wavy', brow=.08, tilt=-.7, pupil=(.9, .25))
E['trd'] = dict(E['happy'], eyes='half', mouth='line', brow=.0, tilt=0., pupil=(-.7, .0)); E['trd_o'] = dict(E['trd'], mouth='o'); E['trd_t'] = dict(E['trd'], mouth='teeth'); E['zsh'] = dict(E['shocked'], mouth='o', brow=.08, tilt=-.6, pupil=(-.75, .05)); E['zsh_t'] = dict(E['zsh'], mouth='teeth'); E['zsh_g'] = dict(E['zsh'], mouth='grin_open'); E['zsh_l'] = dict(E['zsh'], mouth='wavy'); E['zsh_c'] = dict(E['zsh'], mouth='o', pupil=(-.2, .0)); E['srch'] = dict(E['shocked'], mouth='o', brow=.06, tilt=-.5, pupil=(.8, .1)); E['srch2'] = dict(E['srch'], pupil=(-.8, .1))
TAP = {6: 1564, 7: 1581, 8: 1598, 9: 1614, 'z': 1633}; px = lambda i: 6.86 if i == 'z' else CXS[i] - .62
_FJ = PchipInterpolator([1525, 1540, 1562, 1567, 1579, 1584, 1596, 1601, 1612, 1617, 1631, 1700], [px(6) - 1.6, px(6) - 1.0, px(6) - .06, px(6) + .06, px(7) - .06, px(7) + .06, px(8) - .06, px(8) + .06, px(9) - .06, px(9) + .06, px('z'), px('z')])
_FK = PchipInterpolator([1660, 1700, 1718, 1732, 1748, 1759, 1772, 1788, 1800, 1840, 1870, 1930], [px(7) - .05, px(7) + .1, px(8) - .05, px(8) + .1, px(9) - .05, px(9) + .1, px('z') - .02, px('z') + .02, px('z') - .10, px('z') - .10, px('z') + .34, px('z') + .34])
def rms5():
    if 'rm5' not in G: import librosa; y, sr = librosa.load(VO, sr=24000, offset=1830 / 30, duration=2.6); n = sr // 30; v = np.array([np.sqrt((y[i * n:(i + 1) * n] ** 2).mean()) for i in range(len(y) // n)]); G['rm5'] = v / max(1e-6, np.percentile(v[9:69], 95))
    return G['rm5']
def farmer(f, cam):
    k = KF; b = sin(f * .19); X = _FJ if TAKE == 'J' else _FK; x = float(X(f)); vx = float(X(f + .5) - X(f - .5)); mv = min(1, abs(vx) / .045); D = HT[k] / 2.69; Pr = dict(RR.idle(0), breathe=0); ph = 2 * pi * x / 1.15; hd = .045 + .012 * b + .03 * mv * abs(sin(ph)); ang = 40; y = FY
    Pr['hip_dy'] = hd; Pr['head_dy'] = -.015 * b; Pr['lean_side'] = 5 * mv + 1.5 * b; Pr['legs'] = {}
    for s in S1: sw = sin(ph + (0 if s > 0 else pi)); lf = max(0, cos(ph + (0 if s > 0 else pi))); Pr['legs'][s] = [(s * .11 * (1 - .5 * mv) + .17 * mv * sw + .06 * mv, .46 - .5 * hd - .05 * mv * lf, .08), (s * .15 * (1 - .6 * mv) + .27 * mv * sw, 1 - hd / .82 - .13 * mv * lf, 0)]
    if TAKE == 'J':
        kf, t = min(((k_, t_) for k_, t_ in TAP.items()), key=lambda a: abs(a[1] - f)); pat = max(bump(f, t_, 8) for t_ in TAP.values()); dn = max(bump(f, t_, 3.5) for t_ in TAP.values()); tx, ty = lerp(.62, 1.08 if kf == 'z' else .92, pat), 1.62 + .22 * max(bump(f, t_ - 6, 6) for t_ in TAP.values()) - .16 * dn
        q_ = E_(f, 1640, 1650); tx, ty = lerp(tx, .62, q_), lerp(ty, 1.52 + .02 * b, q_); back = E_(f, 1653, 1662) * (1 - E_(f, 1669, 1678)); a_ = 40 * (1 - E_(f, 1674, 1680) * .5) - 72 * back; ang = a_ % 360; r_, l_ = (1, -1) if a_ >= 0 else (-1, 1); tx, ty = lerp(tx, .44, back), lerp(ty, 1.02 + .02 * b, back); Pr['arms'] = {r_: rch(k, Pr, ang, r_, tx, ty, .14, .08), l_: B5.mix(q_, [(-.42, .24, -.04 * mv), (-.40 - .14 * mv * sin(ph), .52, .10)], [(-.46, .22, .06), (-.26, .48, .14)]) if back == 0 else rch(k, Pr, ang, l_, -.46, 1.02 + .02 * b, .14, .08)}; G['fh'] = None
        Pr['head_dy'] -= .03 * bump(f, 1650, 6); e = ('cnt', 'cnt2')[int(f > 1638)] if f < 1646 else blink(f, 1646, 'cnt2', 'hm1') if f < 1656 else blink(f, 1656, 'hm1', 'hm2') if f < 1672 else blink(f, 1672, 'hm2', 'hm3') if f < 1683 else blink(f, 1683, 'hm3', 'hm4')
    else:
        fast = E_(f, SP0, SP0 + 5) * (1 - E_(f, BRK + 2, BRK + 6)); st = E_(f, BRK + 3, BRK + 10); w = f * (.62 if f < SP0 else 0) + (SP0 * .62 + (f - SP0) * 1.75 if f >= SP0 else 0); rx, ry = .90 + .13 * cos(w), 1.42 + .20 * sin(w); rx, ry = lerp(rx, 1.12 + .09 * cos(w), fast), lerp(ry, 1.42 + .13 * sin(w), fast); rx, ry = lerp(rx, .60, st), lerp(ry, 1.46 + .02 * b, st); dr = E_(f, 1800, 1812); rx, ry = lerp(rx, .40, dr), lerp(ry, .82 + .02 * b, dr); G['fh'] = (rx, ry); Pr['lean_side'] += 6 * fast * (.6 + .4 * sin(w)) - 5 * st; Pr['head_dy'] += .03 * fast * sin(w * 1.0)
        Pr['arms'] = {1: rch(k, Pr, ang, 1, rx, ry, .14, .08), -1: B5.mix(st, rch(k, Pr, ang, -1, -.52, 1.05 + .03 * sin(ph), .10, .08), [(-.46, .24, .06), (-.42, .56, .10)])}; ang = 40 if f < 1812 else 26; e = 'wsh' if f < SP0 else blink(f, SP0, 'wsh', 'wsh2') if f < BRK + 3 else blink(f, BRK + 3, 'wsh2', 'wsh3') if f < 1800 else blink(f, 1800, 'wsh3', 'wsh4') if f < 1902 else blink(f, 1902, 'wsh4', 'hm3' if (f // 14) % 2 else 'wsh4')
    Pr['halo'] = (250, 246, 230); Pr['halo_arms'] = 1; P_ = V((x, y, hz(x, y) + .035)); return k, P_, ang, Pr, e, 0.
def lady(f, cam):
    k = KL2; b = sin(f * .17); i = f - 1830; tk = rms5()[i] if 0 <= i < len(rms5()) else 0; sh = E_(f, 1866, 1872); nod = bump(f, 1846, 8); ang = 326; Pr = dict(RR.idle(0), breathe=0); hd = .05 + .014 * b - .03 * sh; Pr['hip_dy'] = hd; Pr['lean_side'] = -8 * (1 - .8 * sh) + 1.4 * b; Pr['head_dy'] = .03 * (1 - sh) + .03 * nod - .012 * b - .03 * sh
    Pr['legs'] = {s: [(s * .11, .47 - .5 * hd, .08), (s * .14, 1 - hd / .84, 0)] for s in S1}; Pr['arms'] = {}
    for s in S1: y_ = -.62 if s > 0 else -.14; w_ = V((9.50 + (y_ - .02) * .116, y_, .875)); tx, ty = on_card(LP + V((0, 0, .035)), HT[k] / 2.69, cam, w_); Pr['arms'][s] = rch(k, Pr, ang, s, tx, ty, .16, .08)
    sp_ = 1838 <= f < 1901 and tk > .13; r_ = ('o', 't', 'o') if f < 1866 else ('t', 'g', 'o') if tk > .5 else ('o', 't', 'o')
    if f < 1866: e = 'trd_' + r_[(f // 2 * 7) % 3] if sp_ else 'trd'
    elif f < 1901: m = r_[(f // 2 * 7) % 3]; e = ('zsh' if m == 'o' else 'zsh_' + m) if sp_ else 'zsh_l'
    else: e = blink(f, 1906, 'zsh_l', 'zsh') if f < 1914 else blink(f, 1914, 'zsh', 'zsh_l')
    Pr['halo'] = (250, 246, 230); Pr['halo_arms'] = 1; return k, LP + V((0, 0, hz(LP.x, LP.y) + .035)), ang, Pr, e, 0.
def driver2(f, cam):
    k = KD; ru = max(0., (1860 - f) / 38); x = 10.6 + .75 * sin((f - 1880) * .07) + 4.2 * ru ** 1.4; y = LY - 1.35; w = f * .2; left = cos((f - 1880) * .07) < 0; ang = 325 if left else 35; Pr = dict(RR.idle(0), breathe=0); mv = max(min(1, ru * 4), abs(cos((f - 1880) * .07))); ph = f * .45; hd = .04 + .03 * mv * abs(sin(ph)); Pr['hip_dy'] = hd; Pr['legs'] = {s: [(s * .1 + .12 * mv * sin(ph + (s > 0) * pi), .46 - .5 * hd, .08), (s * .13 + .2 * mv * sin(ph + (s > 0) * pi), 1 - hd / .84 - .1 * mv * max(0, cos(ph + (s > 0) * pi)), 0)] for s in S1}
    c = (-.70 if left else .70, 1.50 + .10 * sin(f * .4)); G['dc'] = c; s0 = 1 if left else 1; Pr['arms'] = {1: rch(k, Pr, ang, 1, *c, .12, .08), -1: [(.40, .20, .06), (.34, .0, .14)] if False else [(-.42, .24, .06), (-.24, .50, .14)]}; return k, V((x, y, hz(x, y) + .04)), ang, Pr, 'srch' if not left else 'srch2', 0.


SCR = {7: (1682, 1706), 8: (1714, 1737), 9: (1742, 1762)}                                 # rubbing time of each cow
def apply(sc, f):
    cam = set_cam(PT, f); J = TAKE == 'J'; bpy.context.view_layer.update()
    for i, cw in enumerate(G['cows']):
        hit = max((bump(f, t + 3, 9) for k_, t in TAP.items() if k_ == i), default=0) if J else 0; lk = 0
        if J and i >= 6: lk = -.45 * E_(f, TAP[i] - 4, TAP[i] + 8)
        if (cw['o'].location.x - cam.x) ** 2 < 60: a, b_ = SCR.get(i, (0, 0)); rb = 0 if J else E_(f, a, a + 4) * (1 - E_(f, b_, b_ + 4)); movecow(cw, .14 * sin(f * .055 + i * 1.3) + lk + .10 * rb * sin(f * .5), .05 * sin(f * .2 + i) + .10 * hit, sin(f * .15 + i) + .5 * hit, .008 * sin(f * .13 + i))
        a, b_ = SCR.get(i, (0, 0)); lv = 3. if J else -2.5 if i < 7 else lerp(1.05, -1.35, ease(seg(f, a + 3, b_ + 12)) * .55 + .45 * seg(f, a + 3, b_ + 12)); v, ld = G['wash'][i]; v = bpy.data.materials[v].node_tree.nodes['WASH'].outputs[0]; ld = bpy.data.materials[ld].node_tree.nodes['Principled BSDF'].inputs['Base Color']; v.default_value = lv; dn = lv < -.35; ld.default_value = (.30, .10, .032, 1) if dn else (.013, .012, .014, 1)
    chw = sin(f * .75); hs = 0 if J else E_(f, 1786, 1803); lk2 = 0 if J else E_(f, 1868, 1880); zy = .10 * sin(f * .06) + (0 if J else -.62 * hs + .70 * lk2 - .45 * E_(f, 1905, 1916)); zturn(float(opt('--zs', 1)) * zy, .05 * sin(f * .3) * .6 + .035 * chw)
    tx = 10.4; G['truck'].location = (tx, LY - .1, hz(tx, LY) + .03); bpy.context.view_layer.update(); M4 = G['z2'].matrix_world; me = G['z2'].data; mth = M4 @ V(G['z2p']); G['zb'].outputs[0].default_value = .6
    L = [farmer(f, cam)]
    if not J: L += [lady(f, cam)] * (f > 1780) + [driver2(f, cam)] * (f > 1820)
    people(L, cam); k, P_, ang, *_ = L[0]; D = HT[k] / 2.69
    # sponge, foam, water
    G['pail'].location = HID if J else V((8.75, -.75, hz(8.75, -.75) + .01)); G['grs'].location = HID
    G['sp0'].location = HID
    if not J and f <= BRK: G['sp0'].location = off_card(P_, D, cam, *G['fh'], .14); G['sp0'].rotation_euler = (0, .25 * sin(f * .7), 0); sq = .10 * sin(f * 1.3); G['sp0'].scale = (1 + sq, 1, 1 - sq)
    for i, g in enumerate(G['sp']):
        c = V(g['c'])
        if J: g.location = HID; continue
        fa, fb = farmer(BRK, cam)[1], None
        if f <= BRK: g.location = HID
        else:
            t = f - BRK; G['fh_'] = G.get('fh_') or None; farmer(BRK, cam); h = off_card(fa, D, cam, *G['fh'], .16); farmer(f, cam); vx, vy, vz = (i % 3 - 1) * .022 + .004, -.012 - .006 * (i % 2), .035 + .012 * (i // 3) - .006 * (i % 3); z = h.z + c.z + vz * t - .0062 * t * t; gd = hz(h.x, h.y) + .06; tl = (vz + math.sqrt(vz * vz + 4 * .0062 * max(0, h.z + c.z - gd))) / (2 * .0062); t2 = min(t, tl); g.location = (h.x + c.x + vx * t2, h.y + vy * t2, max(gd, z)); g.rotation_euler = (.11 * t2 * (1 + i % 2), .13 * t2, .07 * t2)
    for k_, l in G['fv'].items():
        a, b_ = SCR.get(k_, (SP0, BRK)); zb_ = k_ == 'z'
        for o, j, u, s in l:
            on = 0 if J else E_(f, a + u * (b_ - a) * .8, a + u * (b_ - a) * .8 + 5); off = 0 if zb_ else seg(f, b_ - 2 + 6 * u, b_ + 20 + 10 * u)
            if k_ == 6: on = 0 if J else 1; off = seg(f, 1662, 1692 + 10 * u)
            if on <= 0 or off >= 1: o.location = HID; continue
            if zb_: p = M4 @ me.vertices[j].co
            else: c = G['cows'][k_]; p = c['o'].matrix_world @ V(c['b'][j])
            sl = .10 * seg(f, BRK, 1926) * u if zb_ else .75 * off * off; o.location = p + V((0, -.02, -sl)); o.scale = (s * on * (1 - .85 * off) * (.75 if zb_ else 1),) * 3
    for o, u, dx_, dy_, s in G['wd']:
        o.location = HID
        for i, (a, b_) in SCR.items():
            t = (f + u * 40) % 13
            if not J and a + 6 < f < b_ + 14: z = .68 - .0060 * t * t * 1.0; o.location = (CXS[i] + dx_ + .15, CY + dy_ - .30, z) if z > .03 and (u * 10) % 3 < 2.2 else HID; o.scale = (.017 * s, .017 * s, .026 * s)
    if not J and f > 1820: k, P_, ang, *_ = L[2]; h = off_card(P_, HT[k] / 2.69, cam, *G['dc'], .09); G['crt'].location = h + V((0, 0, -.22)); G['crt'].rotation_euler = (0, (-.3 if G['dc'][0] < 0 else .3) + .2 * sin(f * .4), 0); G['crt'].scale = (1.9,) * 3
    else: G['crt'].location = HID


if __name__ == '__main__': run(TAKE, 'count_set', build, apply, PT, F0, F1)

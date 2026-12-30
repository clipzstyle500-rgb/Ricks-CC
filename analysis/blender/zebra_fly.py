#!/usr/bin/env python3
"""Zebra cows video, take H: shots 19-20 (38.6-44.1 s, frames 1146-1334) in ONE unbroken camera path. Same farm as zebra_anim.py.
very close: a fly comes in like a small plane along the stripes, its eyes spin, it bonks and bounces off > back and round: scientists paint a cow > the flies split, half turn away, the rest go to the brown cow
python zebra_fly.py --frames 1190,1250 | --range 1146 1335  [--scale 66.67] [--samples 6] [--new]  -> $GTFR/H1190.png ;  --cam = only measure the camera"""
import zebra_kit as ZK
from zebra_kit import *
F0, F1 = 1146, 1335; q = random.Random(71)
C1, C2 = (5.55, .55, 78), (8.95, .60, -34)                                                 # striped cow (side to us), brown cow
ZA.COWS = [('zebra', 150, -.02, .98, 34, 0, 1.56, .34), ('zebra', 95, -5.6, 6.6, 60, 3, 1.40, .42), ('zebra', 200, -2.75, 7.0, -68, 1, 1.40, .4), ('zebra', 95, .30, 6.6, 60, 2, 1.36, .4), ('zebra', 20, *C1, 2, 1.56, .34), ('brown', 20, *C2, 5, 1.52, .12)]
WC = dict(main=(240, 241, 238), sec=(120, 170, 210), top='coat', accent=(130, 140, 150), bendy=True)
KA = spec('zs_paint_c', 1.76, **WC, shape='egg', build=1.22, tall=1.04, legs_k=.84, hair='tufts', hair_col=(200, 200, 204), mustache=True, must_col=(200, 200, 204), brow_col=(140, 140, 144), glasses=True, shoe_col=(70, 60, 56))
KB = spec('zs_note_c', 1.70, **WC, shape='bell', build=1.06, tall=1.04, legs_k=.86, hair='bun', hair_col=(196, 92, 40), brow_col=(130, 66, 34), glasses=True, shoe_col=(40, 120, 130), blush=True)
KC = spec('zs_look_c', 1.66, **WC, shape='tube', build=.98, tall=1.04, legs_k=.86, hair='cowlick', hair_col=(60, 42, 34), brow_col=(50, 38, 32), shoe_col=(200, 60, 50))
PA, PB, PC = [V((x, y, hz(x, y) + .035)) for x, y in ((4.24, -.12), (7.42, -.42), (10.12, -.30))]
FK_ = V((5.44, .235, 1.03))                                                                # landing place on the striped side
COWF = V((8.32, -.38, 1.26)); HS = .215; BONK = 1197


def build():
    sc = ZA.build(); hide_props(('bfe', 'bhd')); blk, zn = bpy.data.materials['bpt'], bpy.data.materials['znc']; no_old_buckets()
    low_grass([(p.x, p.y) for p in (PA, PB, PC)] + [(3.62, -.42), (4.75, .55), (5.4, .5), (6.2, .4), (8.6, .1), (9.2, .7)]); bucket(3.62, -.42, 0, 1.0, zn, blk, None)
    flowers(170, 3.0, 11.9, -3.0, -.9, [(p.x, p.y) for p in (PA, PB, PC)] + [(3.62, -.42)])
    fb = coll('flyb', fly_parts); wm = wing_mat()
    for i, up in enumerate((1.05, .35, -.35)):
        c = coll('flyw%d' % i, lambda: wing(up, wm)); [c.objects.link(o) for o in fb.objects]; c.use_fake_user = True
        for o in c.objects: o.visible_shadow = False
    G['fl'] = []
    for i in range(110): e = bpy.data.objects.new('fly', None); e.instance_type = 'COLLECTION'; e.instance_collection = bpy.data.collections['flyw0']; bpy.context.collection.objects.link(e); G['fl'].append(e)
    # the hero fly: own pupils that run round, spirals when it is dizzy, three wing positions
    b = made(fly_parts); pu = [o for o in b if o.data.materials[0].name.startswith('flp')]; G['pup'] = sorted(pu, key=lambda o: o.location.x); G['hw'] = [made(lambda u=u: wing(u, wm)) for u in (1.05, .35, -.35)]
    dk = bpy.data.materials['flp']; G['spi'] = [grp('spi', made(lambda: sweep('spr', [(.017 * a * cos(a) / 2.6, 0, .017 * a * sin(a) / 2.6) for a in np.linspace(.6, 17, 70)], .011, dk, 6))) for _ in S1]
    [setattr(o, 'visible_shadow', False) for w in G['hw'] for o in w]; G['hero'] = grp('hero', [o for o in b if o not in pu] + [o for w in G['hw'] for o in w]); [setattr(o, 'parent', G['hero']) for o in G['pup'] + G['spi']]
    st = flat('dzs', (.98, .70, .04), .35); G['dz'] = [mesh('dzs', [(r * sin(i * pi / 5), 0, r * cos(i * pi / 5)) for i in range(10) for r in [(.045, .020)[i % 2]]] + [(0, -.012, 0), (0, .012, 0)], [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], st) for _ in range(4)]
    wd = P('clw', 'wood_planks', .4, (1.0, .72, .42), .45); pp = flat('clp', (.94, .93, .89), .8); mt = flat('clm', (.62, .64, .67), .25, metal=.8); G['clip'] = grp('clip', made(lambda: (box((0, 0, 0), (.27, .018, .36), wd), box((0, -.012, -.012), (.23, .006, .29), pp), box((0, -.018, .160), (.11, .022, .04), mt)))); G['pen'] = grp('pen', made(lambda: (sweep('pnb', [(0, 0, 0), (0, 0, .13)], .011, flat('pnc', (.85, .10, .06), .3), 10), sweep('pnt', [(0, 0, -.03), (0, 0, 0)], lambda t: .002 + .009 * t, mt, 10))))
    gl = bpy.data.materials.new('mgl'); gl.use_nodes = True; bs = gl.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.75, .9, 1, 1); bs.inputs['Alpha'].default_value = .22; bs.inputs['Roughness'].default_value = .05
    G['mag'] = grp('mag', made(lambda: (sweep('mgr', [(.115 * cos(a), 0, .29 + .115 * sin(a)) for a in np.linspace(0, 2 * pi, 41)], .014, mt, 10), sweep('mgh', [(0, 0, 0), (0, 0, .175)], .019, wd, 12), lathe('mgg', [(0, 0), (.112, 0)], gl, 40)))); g_ = next(o for o in G['mag'].children if o.name.startswith('mgg')); g_.rotation_euler = (pi / 2, 0, 0); g_.location = (0, 0, .29)
    return sc


KEYS = [(1138, (4.98, -.98, 1.17), (5.18, .24, 1.05), 1.0, 1.15, 1.0), (1160, (5.00, -.88, 1.15), (5.22, .24, 1.05), .8, 1.05, 1.0), (1184, (5.22, -.80, 1.10), (5.42, .24, 1.03), .3, .92, 1.03), (1200, (5.42, -.86, 1.08), (5.50, .24, 1.03), -.2, .85, 1.03), (1216, (5.48, -1.42, 1.10), (5.46, .24, 1.06), -.6, 1.3, .98), (1234, (5.36, -2.80, 1.16), (5.26, .15, 1.16), -.8, 2.8, .93), (1254, (5.50, -4.00, 1.20), (5.36, .0, 1.22), -.5, 3.9, .92), (1276, (6.60, -4.24, 1.20), (6.60, .0, 1.22), 0, 4.1, .96), (1300, (7.98, -3.98, 1.18), (8.10, .0, 1.20), .5, 3.9, .97), (1320, (8.94, -3.64, 1.16), (9.08, -.05, 1.18), .7, 3.6, .98), (1338, (9.34, -3.34, 1.15), (9.44, -.1, 1.17), .6, 3.3, .99)]
PT = path(KEYS)
E['sci1'] = dict(E['happy'], mouth='line', pupil=(.8, -.1)); E['sci2'] = dict(E['happy'], mouth='smile', pupil=(.8, .1)); E['note1'] = dict(E['happy'], mouth='smile', pupil=(-.2, -.8)); E['note2'] = dict(E['shocked'], mouth='o', pupil=(-.6, .3)); E['note3'] = dict(E['happy'], mouth='grin', pupil=(-.6, .2)); E['mag1'] = dict(E['happy'], mouth='o', eyes='wide', pupil=(-.8, -.1)); E['mag2'] = dict(E['shocked'], mouth='wavy', brow=.06, tilt=-.6, pupil=(-.5, .5)); E['mag3'] = dict(E['shocked'], mouth='o', brow=.07, tilt=-.7, pupil=(.4, .6))


# ------------------------------------------------------------------ people
def sci_a(f, cam):
    """Paints the last stripe on the cow, then looks up proud."""
    D = HT[KA] / 2.69; b = sin(f * .2); s_ = sin(f * .30); ang = 30; dn = E_(f, 1262, 1274); Pr = dict(RR.idle(0), breathe=0); hd = .05 + .015 * b + .05 * max(0, -s_) * (1 - dn); Pr['hip_dy'] = hd; Pr['lean_side'] = 7 + 2 * s_ * (1 - dn) - 6 * dn; Pr['head_dy'] = -.02 * b
    Pr['legs'] = {s: [(s * .13, .46 - .5 * hd, .10), (s * .16, 1 - hd / .84, 0)] for s in S1}; hx, hy = lerp(.80, .66, dn), lerp(1.40 + .20 * s_, 1.62, dn); G['ah'] = (hx, hy); Pr['arms'] = {1: rch(KA, Pr, ang, 1, hx, hy, .14, .08), -1: [(-.46, .20, .06), (-.28, .50 + .02 * b, .14)]}
    return KA, PA, ang, Pr, 'sci1' if f < 1262 else blink(f, 1262, 'sci1', 'sci2'), 0.
def sci_b(f, cam):
    b = sin(f * .19 + 1); up = E_(f, 1282, 1290) * (1 - E_(f, 1306, 1314)); nod = bump(f, 1299, 7); ang = 338; Pr = dict(RR.idle(0), breathe=0); hd = .04 + .014 * b + .05 * nod; Pr['hip_dy'] = hd; Pr['lean_side'] = 2 * b - 5 * up; Pr['head_dy'] = -.02 * b - .03 * nod; Pr['legs'] = {s: [(s * .11, .47 - .5 * hd, .08), (s * .14, 1 - hd / .86, 0)] for s in S1}
    w = (1 - up) * sin(f * 1.1); G['bc'] = (-.20, .94 + .02 * b); G['bp'] = (lerp(.02 + .035 * w, .74, up), lerp(1.02 + .02 * sin(f * 1.7) * (1 - up), 1.50, up)); Pr['arms'] = {1: rch(KB, Pr, ang, 1, -.36, .84 + .02 * b, .10, .10), -1: rch(KB, Pr, ang, -1, G['bp'][0] + .05, G['bp'][1] - .02, .12, .12)}
    return KB, PB, ang, Pr, 'note1' if f < 1282 else blink(f, 1282, 'note1', 'note2') if f < 1308 else blink(f, 1308, 'note2', 'note3'), 0.
def sci_c(f, cam):
    """Looks at the brown cow through the glass; then the flies come round him and he swings his arms."""
    b = sin(f * .21 + 2); p = E_(f, 1296, 1306); w = f * .62; ang = 330; Pr = dict(RR.idle(0), breathe=0); hd = .05 + .015 * b + .05 * p * abs(sin(w)); Pr['hip_dy'] = hd; Pr['lean_side'] = 8 * (1 - p) + 1.5 * b - 7 * p * sin(w * .5); Pr['head_dy'] = -.02 * b + .03 * p * sin(w)
    Pr['legs'] = {s: [(s * .12, .47 - .5 * hd - .05 * p * max(0, sin(w + s)), .08), (s * (.15 + .03 * p), 1 - hd / .86 - .07 * p * max(0, sin(w + s * pi / 2)), 0)] for s in S1}; m = (lerp(-.72, -.80, p), lerp(1.34 + .03 * b, 1.55 + .26 * sin(w), p)); G['mg'] = m; Pr['arms'] = {1: rch(KC, Pr, ang, 1, *m, .12, .07), -1: B5.mix(p, [(-.44, .22, .06), (-.26, .50, .14)], rch(KC, Pr, ang, -1, .78, 1.62 + .26 * sin(w + 2), .10, .07))}
    return KC, PC, ang, Pr, 'mag1' if f < 1296 else blink(f, 1296, 'mag1', 'mag2') if f < 1310 else ('mag2', 'mag3')[(f // 7) % 2], 0.


# ------------------------------------------------------------------ flies
HP_ = [(1140, (-.78, -.52, .26)), (1156, (-.46, -.42, .20)), (1170, (-.26, -.36, .13)), (1182, (-.11, -.33, .08)), (1190, (-.03, -.29, .035)), (BONK, (.045, -.115, .0)), (1201, (.07, -.24, .03)), (1207, (.10, -.36, .035)), (1216, (.16, -.40, .00)), (1226, (.36, -.46, .06)), (1240, (.95, -.70, .42)), (1262, (2.3, -.6, 1.10)), (1300, (4.0, .1, 1.2))]
_hs = [PchipInterpolator([k[0] for k in HP_], [k[1][i] for k in HP_]) for i in range(3)]
def hero(f): return FK_ + V([float(s(f)) for s in _hs]) + V((0, 0, .012 * sin(f * .9)))
FQ = []; _q = random.Random(9)
for i in range(110): FQ.append(dict(g=i % 2, a=_q.uniform(0, 6.28), r=_q.uniform(.45, 1.15), h=_q.uniform(-.45, .55), w=_q.choice((-1, 1)) * _q.uniform(.12, .24), t=_q.uniform(1252, 1272), s=_q.uniform(.085, .13), p=_q.uniform(0, 6.28), st=V((_q.uniform(9.5, 12.5), _q.uniform(2.2, 5.5), _q.uniform(2.3, 4.3))), sit=(_q.random() < .42)))
def flypos(i, f):
    a = FQ[i]; u = ease(seg(f, a['t'], a['t'] + 30)); th = a['a'] + a['w'] * f; bob = .05 * sin(f * .3 + a['p']); br = V((C2[0] - .15 + a['r'] * 1.05 * cos(th), C2[1] - .25 + .75 * a['r'] * sin(th), 1.25 + a['h'] + bob)); st = a['st'] + V((.3 * sin(f * .1 + a['p']), 0, .2 * cos(f * .13 + a['p'])))
    if a['g'] == 0:                                                                        # to the brown cow; some go on to the man with the glass
        p = st.lerp(br, u)
        if i % 5 == 0: v = E_(f, 1290 + i % 9, 1304 + i % 9); c = PC + V((.62 * cos(th), .42 * sin(th) - .05, 1.62 + .34 * sin(f * .17 + a['p']))); p = p.lerp(c, v)
        return p
    u2 = ease(seg(f, a['t'] + 4, a['t'] + 24)); near = V((C1[0] + 1.15 + .55 * cos(a['a']), C1[1] - .3 + .55 * sin(a['a']), 1.45 + .75 * a['h'])); v = seg(f, a['t'] + 24, a['t'] + 58); away = V((near.x + (1.2 + 1.8 * cos(a['a'])) * v + (2.4 + 3.6 * sin(a['p'])) * v * v, near.y + 5.0 * v * v, near.z + .3 * sin(pi * min(1, v * 2)) + (2.7 + 1.9 * a['h'] + 1.5 * cos(3 * a['p'])) * v * v))      # come close, turn round, fly away over the hill
    return st.lerp(near + V((0, 0, bob)), u2) if v <= 0 else away
def safe(p, cam, heads):
    c = p - cam
    if c.length < 1.5: p = cam + c.normalized() * 1.5
    for h, r in heads:                                                                     # never in front of a face
        d = h - cam; L_ = d.length; t = (p - cam).dot(d) / L_
        if .2 < t < L_ + .15:
            o = p - cam - d * (t / L_); lim = r * t / L_
            if o.length < lim: p = cam + d * (t / L_) + (o.normalized() if o.length > 1e-3 else V((0, 0, 1))) * lim
    return p


def apply(sc, f):
    cam = set_cam(PT, f)
    for i, cw in enumerate(G['cows']):
        if i == 4: movecow(cw, .12 * sin(f * .05) - .16 * E_(f, 1228, 1250), .05 * sin(f * .2), sin(f * .15), .006 * sin(f * .14))
        elif i == 5: v = E_(f, 1276, 1288); movecow(cw, .10 * sin(f * .06) + .34 * v * sin(f * .42), .05 * sin(f * .2) + .14 * v * sin(f * .55), (1 + .7 * v) * sin(f * (.15 if f < 1276 else .15) + v * f * .3), .008 * sin(f * .13))
        else: movecow(cw, .15 * sin(f * .05 + i), .05 * sin(f * .2 + i), sin(f * .15 + i), .008 * sin(f * .13 + i))
    G['zb'].outputs[0].default_value = .60; L = [fn(f, cam) for fn, a in ((sci_a, 0), (sci_b, 1), (sci_c, 2))]; people(L, cam); [setattr(BA.card(i), 'hide_render', f < 1212) for i in range(3)]
    # brush, clipboard and pen, magnifying glass: always in a hand
    D = HT[KA] / 2.69; hd = off_card(PA, D, cam, *G['ah'], .09); dn = E_(f, 1262, 1274); d = V((.80, .42, .10)).normalized().lerp(V((.25, -.1, 1)), dn).normalized(); s0 = hd - d * .13; G['bfe'].location = s0 + d * .42; rot_to(G['bfe'], d); G['bhd'].location = s0; rot_to(G['bhd'], d); G['bhd'].scale = (1, 1, .34)
    D = HT[KB] / 2.69; G['clip'].location = off_card(PB, D, cam, *G['bc'], .13); G['clip'].rotation_euler = (-.35, .06 * sin(f * .19), -.10); pp = off_card(PB, D, cam, *G['bp'], .19); G['pen'].location = pp; G['pen'].rotation_euler = (.25, .45 - .3 * E_(f, 1282, 1290), 0)
    D = HT[KC] / 2.69; G['mag'].location = off_card(PC, D, cam, *G['mg'], .09) + V((0, 0, -.06)); G['mag'].rotation_euler = (0, -.45 + .25 * sin(f * .31) * E_(f, 1296, 1306), 0)
    # hero fly
    h = G['hero']; p = hero(f); v = hero(f + 1.5) - hero(f - .5); az = pi / 2 - .30 if f < 1172 else lerp(pi / 2 - .30, pi - .45, E_(f, 1178, 1192)); tocam = cam - p; face = math.atan2(tocam.y, tocam.x) + pi / 2
    if f >= BONK: az = lerp(pi - .45, 2 * pi + (face if face < pi else face - 2 * pi) + 0., E_(f, BONK + 1, BONK + 8)); az = lerp(az, 2 * pi + pi / 2, E_(f, 1226, 1240))
    dz = E_(f, 1178, 1186); h.location = p; sqz = .45 * bump(f, BONK, 3.2); h.rotation_euler = (-.10 + .10 * sin(f * .3) + .35 * bump(f, BONK + 3, 6), .30 * dz * sin(f * .55) * (f < 1228) + .10 * sin(f * .25), az); h.scale = (HS * (1 + .5 * sqz), HS * (1 - sqz), HS * (1 + .5 * sqz))
    for i, w in enumerate(G['hw']): [setattr(o, 'hide_render', i != (f * 2) % 3) for o in w]
    spn = f >= BONK
    for o, e_, s in zip(G['pup'], G['spi'], S1):
        c = V((s * .150, -.47, .15)); an = f * .85 * s; k = dz; d_ = (V((-s * .14, -.88, -.05)).normalized() if k == 0 else V((-s * .14 * (1 - k) + .50 * k * cos(an), -.86, -.05 * (1 - k) + .42 * k * sin(an))).normalized()); o.location = c + d_ * .150 if not spn else HID; e_.location = c + V((-s * .012, -.88, -.03)).normalized() * .186 if spn else HID; e_.rotation_euler = (0, f * .45 * s, 0); e_.scale = (1, .3, 1)
    [setattr(o, 'hide_render', spn) for o in G['pup']]; [setattr(c, 'hide_render', not spn) for e_ in G['spi'] for c in e_.children]
    for i, o in enumerate(G['dz']): on = E_(f, BONK + 2, BONK + 7) * (1 - E_(f, 1226, 1236)); an = f * .28 + i * pi / 2; o.location = p + V((.135 * cos(an), .05 * sin(an) - .02, .115 + .012 * sin(2 * an) + .03)) if on > 0 else HID; o.scale = (.55 * on,) * 3; o.rotation_euler = (0, f * .2 + i, 0)
    heads = [(off_card(P_, HT[k] / 2.69, cam, 0, 1.98, .1), .46) for k, P_, *_ in L] + [(COWF, .30), (V((6.95, .30, 1.22)), .34)]
    for i, o in enumerate(G['fl']):
        p = safe(flypos(i, f), cam, heads) if f > 1236 else HID; o.location = p
        if f > 1236: vv = flypos(i, f + 1.5) - flypos(i, f); s = FQ[i]['s']; o.scale = (s,) * 3; o.instance_collection = bpy.data.collections['flyw%d' % ((f * 2 + i) % 3)]; o.rotation_euler = (.12 * sin(f * .2 + i), .2 * sin(f * .13 + i), math.atan2(vv.y, vv.x) + pi / 2)


if __name__ == '__main__': run('H', 'fly_set', build, apply, PT, F0, F1)

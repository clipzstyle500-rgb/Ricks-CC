#!/usr/bin/env python3
"""Wi-Fi road shots 12-15 (23.36-31.84 s, frames 701-955). Same street and queue as wifi_anim2.py, always the same place behind the second bus.
E  701-766  shot 12: he bolts a giant golden horn on the Porsche and blows it
F  756-800  shot 13: a finned jet car races in and stops at the same bus
G  790-965  shots 14-15: a monster truck falls from the sky, he climbs up and shouts from the roof
python wifi_anim3.py --frames E740,G900 | --range G 790 966  [--scale 66.67] [--samples 6]"""
import wifi_anim2 as Z
from wifi_anim2 import *
A = Z.A; TRUCK, JET = '33098ac994d7437f83c235033b849bc6', 'b1cc3110ed6e41248b0ccadb28e41e54'
HT['jeer0'], HT['jeer1'] = 1.66, 1.2


# ------------------------------------------------------------------ models
def fade_mat(m):                                                                          # dust fades out by itself (object colour alpha), it never shrinks into bubbles
    t = m.node_tree; n = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(n.outputs['Alpha'], t.nodes['Principled BSDF'].inputs['Alpha'])


def imp(u):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(B4.SF, u, 'model.glb')); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in a]
def bake(o, M_, keep=None):
    """Copy of o in the coordinates M_ (nose to -y, ground z 0); keep(face middle) filters its faces."""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(M_ @ o.matrix_world)
    if keep: bmesh.ops.delete(bm, geom=[q for q in bm.faces if not keep(q.calc_center_median())], context='FACES')
    m = o.data.copy(); bm.to_mesh(m); bm.free(); q = bpy.data.objects.new('m3', m); bpy.context.collection.objects.link(q); return q
def hue(mat, h_, s_=1., v_=1.):
    nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = h_, s_, v_
    if i.links: nt.links.new(i.links[0].from_socket, h.inputs['Color'])
    else: h.inputs['Color'].default_value = i.default_value
    nt.links.new(h.outputs['Color'], i); return b
def truck():
    """Monster truck (Sketchfab 33098ac9..., Jorma Rysky, CC-BY), painted purple like his suit; wheels 2.1 m = as tall as a door."""
    new = imp(TRUCK); K = .8; M_ = Matrix.Scale(K, 4) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((-31.08, 124.525, -3.21)); body, wh = [], []
    for o in [o for o in new if o.type == 'MESH']:
        b = [o.matrix_world @ V(c) for c in o.bound_box]; lo = [min(p[i] for p in b) for i in range(3)]; hi = [max(p[i] for p in b) for i in range(3)]
        if lo[0] < 28 or hi[0] > 34 or lo[1] < -128 or hi[1] > -121: continue
        if hi[1] - lo[1] > 4: wh.append(bake(o, M_, lambda c: abs(c.x) < INW))
        else: body.append(bake(o, M_))
    [hue(m, .27, .92, 1.05) for m in {sl.material for o in body + wh for sl in o.material_slots if sl.material}]; [bpy.data.objects.remove(o, do_unlink=True) for o in new]; bpy.context.view_layer.update()
    print('TRUCK', len(body), len(wh), [round(max(abs(v.co.x) for v in o.data.vertices), 2) for o in wh]); return group('tbody', body), group('twheels', wh)
INW = 1.52
def jet():
    """Orion Skylark GT (Sketchfab b1cc3110..., dark_igorek, CC-BY), roof cut off, two jet engines on the back."""
    new = imp(JET); K = 1.12; M_ = Matrix.Scale(K, 4) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'); out = []
    for o in [o for o in new if o.type == 'MESH']:
        gl = 'glass' in o.name; out.append(bake(o, M_, lambda c: not (c.z > .745 * K and (-.22 if gl else -.30) * K < c.y < 1.38 * K)))
    for m in {s.material for o in out for s in o.material_slots if s.material}:
        if m.name.startswith('body_'): b = hue(m, .5, 1.35, 1.0); b.inputs['Roughness'].default_value = .25; [m.node_tree.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value = 0
    [bpy.data.objects.remove(o, do_unlink=True) for o in new]
    def eng():
        st, dk, gd = flat('je', (.62, .64, .68), .22, metal=.7), flat('jd', (.03, .03, .035), .5), flat('jg', (.95, .55, .06), .3, metal=.4)
        for s in S1:
            q = lathe('jl', [(.10, 0), (.20, .02), (.265, .10), (.28, .30), (.27, .85), (.215, 1.12), (.19, 1.12), (.17, .95), (0, .95)], st); q.rotation_euler = (-math.pi / 2, 0, 0); q.location = (s * .40, 1.45, 1.36)
            q = lathe('ji', [(0, .06), (.17, .07), (.22, .015), (.262, -.01), (.275, .06), (.272, .10)], gd); q.rotation_euler = (-math.pi / 2, 0, 0); q.location = (s * .40, 1.45, 1.36)
            ball((s * .40, 1.47, 1.36), .17, dk, (1, .25, 1), 20); [box((s * .40 + .10 * math.cos(a), 1.425, 1.36 + .10 * math.sin(a)), (.03, .02, .03), st) for a in [k * math.pi / 3 for k in range(6)]]
            box((s * .40, 1.95, 1.03), (.10, .70, .22), dk)
    out += made(eng); g = group('jetcar', out); fl = []
    for s in S1:
        for nm, c, r, L_, e_ in (('jf1', (1., .30, .02), .17, 1.25, 3.), ('jf2', (1., .75, .18), .11, .80, 5.)):
            o = sweep(nm, [(0, 0, 0), (0, .5 * L_, 0), (0, L_, 0)], lambda t, r=r: r * (1 - t) ** .7 + .004, flat(nm, c, .5, emit=e_), 16); o.visible_shadow = False; e = group('jfe', [o]); fl.append((e, s))
    return g, fl
def horn():
    """Giant golden bulb horn, mouth to -y. Origin = its foot on the car roof."""
    g_ = flat('hg', (.96, .55, .05), .16, metal=.55); g2 = flat('hg2', (.42, .16, .01), .4); rd = flat('hr', (.10, .04, .20), .35); mt = flat('hm', (.55, .57, .6), .25, metal=.8)
    def b():
        q = lathe('hb', [(.045, 0), (.055, .30), (.075, .75), (.12, 1.10), (.22, 1.38), (.40, 1.58), (.50, 1.64), (.515, 1.66), (.50, 1.68), (.38, 1.62), (.20, 1.42), (.09, 1.10), (0, 1.05)], g_); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (0, .55, .42)
        q = lathe('hbi', [(.36, 1.605), (.19, 1.41), (.085, 1.10), (0, 1.055)], g2); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (0, .548, .42)
        for y in (.25, -.45): sweep('hp', [(0, y, 0), (0, y, .40)], .030, mt, 10); box((0, y, .012), (.26, .16, .024), mt); [ball((s * .09, y, .035), .030, mt, (1, 1, .7), 8) for s in S1]
        sweep('hn', [(0, .55, .42), (0, .66, .42)], .055, mt, 12)
    g = group('horn', made(b)); u = group('bulb', [ball((0, 0, 0), .19, rd, (1, 1.15, 1), 28)]); return g, u
def ring():
    m = flat('rg', (1., .93, .70), .5, emit=1.2); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .75; out = []
    for _ in range(4): o = sweep('rg', [(math.cos(a), 0, math.sin(a)) for a in [k * math.pi / 24 for k in range(49)]], .022, m, 8, cap=False); o.visible_shadow = False; out.append(o)
    return out
def build3():
    sc = Z.build(); G['truck'] = truck(); G['jet'] = jet(); G['horn'] = horn(); G['rings'] = ring(); y = flat('ldy', (.95, .60, .04), .35); mt = flat('wrm', (.62, .64, .68), .25, metal=.7)
    G['ladder'] = group('ladder', made(lambda: [sweep('ld', [(s * .24, 0, 0), (s * .24, 0, 1)], .030, y, 8) for s in S1] + [sweep('lr', [(-.24, 0, z), (.24, 0, z)], .020, y, 8) for z in [.07 + .096 * k for k in range(10)]]))
    G['wrench'] = group('wrench', made(lambda: [sweep('wr', [(0, 0, .06), (0, 0, .50)], .024, mt, 8), sweep('wj', [(.075 * math.cos(a), 0, .075 * math.sin(a)) for a in [math.radians(d) for d in range(-230, 51, 20)]], .026, mt, 8)]))
    q = random.Random(9); du = [flat('du%d' % i, c, 1.) for i, c in enumerate(((.52, .40, .25), (.62, .50, .34)))]; [fade_mat(m) for m in du]; G['dust'] = [(ball((0, 0, -60), 1, du[i % 2], (1, 1, .85), 16), q.uniform(0, 6.28), q.uniform(.7, 1.3), q.uniform(.22, .50)) for i in range(90)]; [setattr(o, 'visible_shadow', False) for o, *_ in G['dust']]
    q = random.Random(21)                                                                # a real flower meadow in the empty grass before the truck
    def spots(n, lo=4.35, hi=7.6): return [(*rc(q.uniform(23.6, 31.5), q.uniform(lo, hi), -.03), q.uniform(0, 360), q.uniform(.9, 1.45)) for _ in range(n)]
    for i, c in enumerate(((.95, .93, .90), (.98, .62, .03), (.92, .16, .38), (.42, .20, .75))):
        def fl_(): g = flat('mfg3', (.09, .36, .03), .6); m = flat('mf3%d' % i, c, .5); sweep('mfs', [(0, 0, 0), (.01, 0, .24)], .010, g, 6); [ball((.055 * math.cos(k * 1.257), .055 * math.sin(k * 1.257), .25), .040, m, (1, 1, .5), 10) for k in range(5)]; ball((0, 0, .265), .030, flat('mfd%d' % i, (.95, .55, .02) if i != 1 else (.40, .16, .03), .6), seg=10)
        W.dup_now(made(fl_), spots(24))
    W.dup_now(made(W.tuft_), [(x, y, z, r, k * 1.3) for x, y, z, r, k in spots(170)]); W.dup_now(made(W.berry_), spots(9, 4.6, 7.4))
    sc.cycles.transparent_max_bounces = 40                                                 # many see-through dust puffs in one line: fewer bounces turn them black
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); t = G['truck'][0]; t.location = (0, 0, 300); bpy.context.view_layer.update(); dg.update()
    for y_ in [-2.2 + .2 * k for k in range(23)]:
        h = sc.ray_cast(dg, V((0.12, y_, 320)), V((0, 0, -1))); print('ROOF %.1f %.2f' % (y_, h[1].z - 300) if h[0] and h[1].z > 290 else 'ROOF %.1f -' % y_)
    t.location = (0, 0, -60); bpy.context.view_layer.update(); return sc


# ------------------------------------------------------------------ acting
SJ = SC_ + 20.9; ST = SC_ + 20.6; ZR, YR = 2.90, -.55                                  # where the jet car and the truck stand; roof of the cab
HONK = 740; LAND = 811; C0, C1 = 836, 876; TOP = 886
def smooth(t): return t * t * (3 - 2 * t)
def mouth3(f, rest):                                                                   # shot 15 only: his own voice, frames 891-952
    x = float(max(A.rms()[f:f + 2])) if 891 <= f < 953 else 0
    return rest if x < .13 else (('o', 'line', 'teeth'), ('grin_open', 'teeth', 'o'), ('laugh', 'grin_open', 'laugh'))[0 if x < .4 else 1 if x < .8 else 2][(f // 2 * 7) % 3]
def pm_(v): return V(v)
HORN = V((.42, .42, 1.27)); BULB = HORN + V((0, .84, .42)); BOLT = HORN + V((.08, .56, .42))
def e_rich(f, cam, M):
    k = KR; D = DR; b = math.sin(f * .21); P_ = M @ V((1.42, .92, 0)); P_.z = 0; Pr = dict(RR.idle(0), breathe=0); w = 1 - E_(f, 724, 731); sq = E_(f, HONK - 3, HONK) * (1 - E_(f, HONK + 17, HONK + 22)); wu = E_(f, 729, 735) * (1 - E_(f, HONK - 3, HONK)); tr = math.sin(f * 2.3) * sq
    an = math.sin((f - 701) * 2 * math.pi / 13); bolt = M @ BOLT; he = M @ (BOLT + V((.10, .20 + .10 * an, -.40 + .06 * an * an))); X['wr'] = (bolt, he, w)
    bu = M @ (BULB + V((.02, .10 + .06 * wu, 0)))
    Pr['lean_side'] = 6 * w * an - 7 * wu + 9 * sq + 2 * tr + 2 * b; Pr['hip_dy'] = .03 + .05 * abs(an) * w + .07 * wu + .02 * abs(b); Pr['head_dy'] = -.02 * wu
    ang = 338; h1 = T.reach(k, Pr, ang, -1, *on_card(P_, D, cam, he), .12, .06); h2 = T.reach(k, Pr, ang, -1, *on_card(P_, D, cam, bu), .10, .06)
    Pr['arms'] = {-1: mixP(1 - w, h1, h2), 1: mixP(sq, [(.36, .24, .04), (.20, .50, .08)], [(.46, .0, .12), (.52, -.40 - .05 * tr, .14)])}; Pr['legs'] = {s: [(s * .10, .48, .05), (s * .12, 1. - Pr['hip_dy'] / .76, 0)] for s in S1}
    CROP[k] = -9; return k, P_, ang, Pr, ('busy' if f < 728 else 'smug' if f < HONK - 2 else 'laughing' if f < HONK + 21 else 'proud')
def f_rich(f, cam, M):
    k = KR; st = 785; u = E_(f, st - 20, st); b = math.sin(f * .42); j = nod(f, st, 1.); P_ = M @ V((.36, .18, 0)); P_.z = 1.50 - headz(k); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = -10 * (1 - u) + 8 * j + 1.5 * b; Pr['hip_dy'] = 0
    Pr['arms'] = {-1: mixP(E_(f, st - 2, st + 6), [(-.50, .02 - .04 * b, .08), (-.80, -.30 - .10 * b, .12)], [(-.42, .22, .04), (-.52, .46, .08)]), 1: mixP(E_(f, st - 2, st + 6), [(.46, .04, .08), (.74, -.26 + .10 * b, .12)], [(.42, .22, .04), (.52, .46, .08)])}
    CROP[k] = .74; return k, P_, 340, Pr, ('laughing' if f < st - 6 else 'shocked' if f < st + 4 else blink(f, st + 4, 'shocked', 'grump'))
LF, LT = V((2.40, -.12, 0)), V((1.08, -.12, 2.90))                                        # ladder foot and top, beside the truck between its wheels
def g_rich(f, cam, M):
    k = KR; D = DR; b = math.sin(f * .19); Pr = dict(RR.idle(0), breathe=0); ang = 340; CROP[k] = -9
    W0 = M @ V((2.05, 2.70, 0)); L0 = M @ (LF + V((.22, 0, 0))); L1 = M @ (LT + V((.34, 0, -.62))); R0 = M @ V((.62, YR + .1, ZR)); R1 = M @ V((.12, YR, ZR)); legs = lambda hip, l=0, r=0: {s: [(s * .10, .48 - .10 * (r if s > 0 else l), .05 + .06 * (r if s > 0 else l)), (s * .12, 1. - hip / .76 - .22 * (r if s > 0 else l), .08 * (r if s > 0 else l))] for s in S1}
    if f < C0:
        lk = 1 - E_(f, LAND, LAND + 3); hop = math.sin(math.pi * seg(f, LAND + 1, LAND + 11)); sq = math.sin(math.pi * seg(f, LAND + 10, LAND + 17)); wk = smooth(seg(f, 819, C0)); mv = math.sin(math.pi * seg(f, 819, C0)); s_ = math.sin((f - 819) * 2 * math.pi / 9) * mv
        P_ = W0.lerp(L0, wk); P_.z = 0; Pr['air'] = .30 * hop; Pr['hip_dy'] = .03 + .10 * sq + .02 * abs(b); Pr['lean_side'] = 4 * b + 6 * s_
        up = {-1: [(-.46, -.10, .10), (-.62, -.56 - .05 * b, .14)], 1: [(.36, .22, .04), (.22, .50, .08)]}; jp = {s: [(s * .46, -.06, .10), (s * .62, -.44, .14)] for s in S1}; st = {s: [(s * .36, .20, .05), (s * .34 - .18 * s_, .46, .08)] for s in S1}; a = E_(f, LAND, LAND + 3); c = E_(f, LAND + 9, LAND + 16)
        Pr['arms'] = {s: mixP(c, mixP(a, up[s], jp[s]), st[s]) for s in S1}; Pr['legs'] = legs(Pr['hip_dy'], max(0, s_), max(0, -s_)); return k, P_, ang, Pr, ('proud' if f < LAND - 1 else 'laughing' if f < LAND + 14 else 'smug')
    if f < C1 + 1:
        N = 6; x = seg(f, C0, C1) * N; i = min(int(x), N - 1); fr_ = smooth(x - i); u = (i + fr_) / N; P_ = L0.lerp(L1, u); od = i % 2; g = math.sin(math.pi * (x - i)); Pr['hip_dy'] = .03 + .05 * g; Pr['lean_side'] = (5 if od else -5) * g
        def hand(s): up = od == (s > 0); z = P_.z + 1.52 + (.20 * g if up else -.04 * g) + (.12 if s > 0 else 0); t_ = min(1.24, z / LT.z); return M @ (LF.lerp(LT, t_) + V((.05, -s * .20, 0)))
        Pr['arms'] = {s: T.reach(k, Pr, ang, s, *on_card(P_, D, cam, hand(s)), .10, .06) for s in S1}; Pr['legs'] = legs(Pr['hip_dy'], g if od else 0, 0 if od else g); return k, P_, ang, Pr, ('busy' if (f // 11) % 2 else 'proud')
    t = seg(f, C1, TOP); P_ = L1.lerp(R0, smooth(min(1, t * 1.6))) if t < .625 else R0.lerp(R1, smooth((t - .625) / .375)); P_.z = lerp(L1.z, ZR + M.translation.z, smooth(min(1, t * 1.6))); s_ = math.sin(t * 2 * math.pi) * (t < 1); sp = E_(f, 886, 893); bt = [E_(f, a, a + 5) * (1 - E_(f, a + 8, a + 17)) for a in (900, 917, 929, 939)]; pu = max(bt); ot = E_(f, 953, 961)
    Pr['hip_dy'] = .03 + .04 * abs(s_) + .05 * pu + .02 * abs(b); Pr['lean_side'] = 3 * b + 5 * s_ + 4 * math.sin(f * .37) * sp * (1 - ot) - 3 * ot; Pr['head_dy'] = .02 * pu; Pr['legs'] = legs(Pr['hip_dy'], max(0, s_), max(0, -s_))
    wide = {s: [(s * .48, .02 - .06 * pu, .08), (s * .86, -.22 - .26 * pu, .12)] for s in S1}; hp = {s: [(s * .42, .24, .02), (s * .24, .52, .08)] for s in S1}; st = {s: [(s * .38, .16, .05), (s * .40 + .12 * s_, .40, .08)] for s in S1}
    Pr['arms'] = {s: mixP(ot, mixP(sp, st[s], wide[s]), hp[s]) for s in S1}; m_ = mouth3(f, 'smirk'); return k, P_, 350, Pr, ('proud' if f < 890 or f > 954 else 'cry_' + m_)
def ears(n, i, f, t0):
    p = ((2 * (f // 2)) % 10) / 10; s_ = math.sin(2 * math.pi * p); u = E_(f, t0, t0 + 5); Pr = dict(RR.idle(0), breathe=0); Pr['lean_side'] = round(8 * u + 2.5 * s_, 1); Pr['hip_dy'] = round(.04 + .08 * u + .02 * s_, 3); h = headz(n) * 2.69 / HT[n]
    Pr['arms'] = {s: mixP(round(u, 2), [(s * .34, .24, .02), (s * (.24 + .04 * s_), .50, .06)], [(s * .52, .02, .06), (s * .40, -.30, .10)]) for s in S1}; return Pr
def crowd(f, cam, S):
    out = []
    for i, (n, s0, o_, a_) in enumerate((('jeer0', SC_ + 21.0, -2.75, 12), ('jeer1', SC_ + 22.35, -2.65, 16))):
        if S in 'EF' and n == 'jeer1': continue                                          # the horn or the car would hide half of the kid
        if S == 'F': s0 += 1.4
        if S == 'G': s0 -= 4.6 if n == 'jeer0' else 4.4                                # never behind the truck
        p, r = lane(s0), lane(s0 + .1) - lane(s0); r.normalize(); w = p + V((r.y, -r.x, 0)) * (o_ - OFF); P_, Pr = TW.pose(n, HT[n], (w.x, w.y), a_, ('cheer', 'hop')[i], (24, 26)[i], 9, f, 'D'); e = 'laughing'
        if S == 'E' and f >= HONK: Pr = ears(n, i, f, HONK + 1 + 2 * i); P_ = V((w.x, w.y, 0)); e = 'jumpy'
        if S == 'F': e = 'jumpy' if f < 784 else 'laughing'
        if S == 'G' and LAND - 8 < f < LAND + 26: Pr = ears(n, i, f, LAND - 7); P_ = V((w.x, w.y, .22 * math.sin(math.pi * seg(f, LAND + 1, LAND + 9)))); e = 'jumpy'
        out.append((n, P_, a_, Pr, e))
    return out
def s_jet(f): return drive(f, SJ, .80, 24, 785)
def tpose(f):
    """Truck height and spring: falls, wheels bounce once, the body dips after them."""
    t = f - LAND; fall = 10.5 * (1 - seg(f, LAND - 15, LAND) ** 2) if t < 0 else .42 * math.sin(math.pi * seg(f, LAND, LAND + 10)) + .08 * math.sin(math.pi * seg(f, LAND + 10, LAND + 16)); sp = 0 if t < 0 else -.26 * math.exp(-t / 9) * math.cos(t * .62); return fall, sp
def props(f, S):
    hide = V((0, 0, -60)); M = G['M']['por']; h, bu = G['horn']; q = E_(f, HONK - 3, HONK) * (1 - E_(f, HONK + 17, HONK + 22)); tr = math.sin(f * 2.6) * q
    def at(o, M_): o.matrix_world = M_
    if S == 'E':
        at(h, M @ Matrix.Translation(HORN) @ Matrix.Rotation(math.radians(3.0 * tr), 4, 'X') @ Matrix.Diagonal((1 + .12 * q + .07 * tr, 1 - .04 * q + .05 * tr, 1 + .12 * q + .07 * tr, 1))); at(bu, M @ Matrix.Translation(BULB) @ Matrix.Diagonal((1 + .22 * q, 1 - .45 * q, 1 + .22 * q, 1)))
        bo, he, w = X['wr']; d = he - bo; at(G['wrench'], Matrix.Translation(bo) @ V((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()) if w > .5 else setattr(G['wrench'], 'location', hide)
    else: h.location = bu.location = G['wrench'].location = hide
    for i, o in enumerate(G['rings']):
        t = (f - HONK - 1 - 5 * i) / 10 if i < 0 else 9                                         # off: it looked like a hoop
        if S == 'E' and 0 < t < 1: at(o, M @ Matrix.Translation(HORN + V((0, -1.16 - .42 * t, .42))) @ Matrix.Scale(.53 + .16 * t, 4) @ Matrix.Diagonal((1, .5, 1, 1))); 
        else: o.location = hide
    if S != 'E': G['car'].location = hide
    j, fl = G['jet']
    if S == 'F':
        MJ = onlane(j, s_jet(f), 1.45, 1, .5 * math.sin(f * 1.3), nod(f, 785, 2.0)); on = 1 - E_(f, 766, 776)
        for i, (e, s) in enumerate(fl): e.matrix_world = MJ @ Matrix.Translation((s * .40, 2.50, 1.36)) @ Matrix.Diagonal((max(.01, on), max(.01, on * (1 + .22 * math.sin(f * 2.1 + i * 1.7))), max(.01, on), 1))
    else: j.location = hide; [setattr(e, 'location', hide) for e, _ in fl]
    b, w = G['truck']; L = G['ladder']
    if S == 'G':
        z, sp = tpose(f); MT = G['MT'] = onlane(w, ST, 1.1); r = Matrix.Translation((0, 0, z)); w.matrix_world = r @ MT; b.matrix_world = Matrix.Translation((0, 0, z + sp + .012 * math.sin(f * .9) * (f > LAND + 25))) @ MT @ Matrix.Rotation(math.radians(5 * sp), 4, 'X')
        u = smooth(seg(f, 818, 829)); a, c = LF, LT; d = c - a; Lk = Matrix.Translation(a) @ V((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((1, 1, max(.01, d.length * 1.28 * u), 1)); L.matrix_world = MT @ Lk if u > 0 else Matrix.Translation(hide)
    else: b.location = w.location = L.location = hide
    for i, (o, a, v, r_) in enumerate(G['dust']):
        o.location = hide
        if S == 'G': t = (f - LAND) / 10.5; c = MT @ V((0, 0, 0)); d = 1.3 + 1.3 * (1 - (1 - min(1, max(0, t))) ** 2) * v
        elif S == 'F': t = (f - 766 - i * 1.1) / 11 if i < 17 else 9; c = G['jet'][0].matrix_world @ V(((-1) ** i * .85, 1.6, 0)); d = .15 + .5 * max(0, t)
        else: continue
        if 0 < t < 1: s = r_ * (1.0 if S == 'G' else .55) * min(1, .55 + .9 * t); o.color = (1, 1, 1, .30 * (1 - t) ** 1.4); o.location = c + V((d * math.cos(a), d * math.sin(a), (.06 + .75 * t * (i % 5) / 4) * v)); o.scale = (s, s, s * .85)


# ------------------------------------------------------------------ hooks
_people2, _apply2, _aply = Z.people2, Z.apply2, Z.apply
def people3(f, cam, S):
    if S not in 'EFG': return _people2(f, cam, S)
    out = [q for q in _people2(f, cam, 'D') if q[0] not in (KR, 'jeer0', 'jeer1')]; M = G['M']['por']; out += crowd(f, cam, S)
    if S == 'E': out.append(e_rich(f, cam, M))
    elif S == 'F': out.append(f_rich(f, cam, onlane(G['jet'][0], s_jet(f), 1.45, 1, .5 * math.sin(f * 1.3), nod(f, 785, 2.0))))
    else:
        MT = onlane(G['truck'][1], ST, 1.1); z, sp = tpose(f); on = f >= C1; out.append(g_rich(f, cam, Matrix.Translation((0, 0, (sp if on else 0))) @ MT))
    return out
def apply3(f, cam, S): _apply2(f, cam, 'D' if S in 'EFG' else S)
TW.people = people3; TW.apply = apply3
A.CAMS.update({
    'E': [(701, rc(28.3, 3.7, 1.75), rc(29.8, .9, 1.45), 27.5, 1.8), (726, rc(26.9, 4.0, 1.55), rc(29.4, .8, 1.40), 27.5, .6), (748, rc(25.2, 4.2, 2.3), rc(28.6, .2, 1.40), 27.5, -.8), (767, rc(24.4, 4.4, 3.0), rc(28.6, -.3, 1.30), 27.5, -1.4)],
    'F': [(756, rc(25.6, 3.3, .75), rc(33.0, .3, 1.20), 27.5, -2.0), (772, rc(25.4, 3.8, 1.0), rc(30.4, .3, 1.20), 27.5, -.8), (787, rc(25.6, 4.5, 1.6), rc(29.3, .4, 1.25), 27.5, .6), (801, rc(26.4, 4.9, 2.1), rc(29.3, .4, 1.25), 27.5, 1.4)],
    'G': [(790, rc(25.6, 6.4, 1.35), rc(29.9, .9, 2.8), 27.5, 1.4), (812, rc(25.3, 7.2, 1.4), rc(29.65, .7, 2.1), 27.5, .4), (842, rc(26.4, 6.3, 1.9), rc(29.7, .9, 2.0), 27.5, -.6), (878, rc(26.0, 5.6, 3.0), rc(29.0, .5, 3.1), 27.5, .4), (918, rc(24.8, 3.6, 3.2), rc(28.9, .1, 3.55), 27.5, 1.0), (966, rc(24.7, 1.7, 3.7), rc(28.9, 0, 3.75), 27.5, -.8)]})
def apply(sc, S, f):
    if S not in 'EFG': return _aply(sc, S, f)
    A.apply(sc, S, f); queue(f, 'D'); props(f, S); b = abs(math.sin((f - LAND) * 1.9)) * math.exp(-(f - LAND) / 6) * .06 if S == 'G' and f >= LAND else 0; G['cam'].location.z += b
if __name__ == '__main__':
    A_ = A.A_; fr = [(v[0], int(v[1:])) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = [(A_[i + 1], f) for f in range(int(A_[i + 2]), int(A_[i + 3]))]
    t0 = time.time(); sc = build3(); print('built %.0fs' % (time.time() - t0), flush=True)
    for S, f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (S, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, S, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %s%d draw %.1f render %.1f' % (S, f, t2 - t1, time.time() - t2), flush=True)

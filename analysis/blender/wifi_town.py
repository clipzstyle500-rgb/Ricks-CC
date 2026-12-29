#!/usr/bin/env python3
"""Life in the Wi-Fi street (used by wifi_anim.py): townspeople who always move, doves, hot-air balloons, bunting, balloon bunch, market stall, flower tubs, parasol, butterflies.
build() after street(); people(f, cam, S) -> actors; apply(f, cam, S) moves the things."""
import math, random, sys
from wifi_road import *
import wifi_road as W
BA = sys.modules['bugatti_anim']; seg, lerp, E_ = B5.seg, B5.lerp, B5.E_; X = {}
def sprite(kind, pose, _o=BA.sprite):                                                  # keep the pictures that are in use (last used = last thrown away)
    r = _o(kind, pose); d = BA.G['img']; p = next(k for k, v in reversed(d.items()) if v is r); d[p] = d.pop(p); return r
BA.sprite = sprite
B_ = dict(bendy=True)
SP = {
 'pt_seller': dict(B_, main=(246, 244, 238), sec=(226, 74, 66), accent=(240, 200, 90), top='stripes', shape='tube', build=.72, tall=1.1, legs_k=1.2, shoe_col=(60, 60, 90), hat='bowler', hat_col=(66, 92, 160), mustache='curly', must_col=(70, 44, 34)),
 'pt_kid': dict(B_, main=(250, 190, 50), top='raincoat', shape='bell', build=1.02, tall=.8, legs_k=.5, shoe_col=(40, 130, 190), hair='cowlick', hair_col=(170, 90, 44), blush=True),
 'pt_lady': dict(B_, main=(36, 150, 170), sec=(250, 240, 214), accent=(180, 236, 230), top='apron', shape='bell', build=1.05, tall=1.0, legs_k=.86, shoe_col=(226, 70, 90), hair='curly', hair_col=(206, 92, 40), blush=True),
 'pt_teen': dict(B_, main=(120, 200, 90), collar=(250, 250, 240), top='sweater', shape='tube', build=.7, tall=1.0, legs_k=1.2, shoe_col=(240, 240, 240), hat='beanie', hat_col=(250, 140, 50), hair='tufts', hair_col=(60, 40, 34)),
 'pt_baker': dict(B_, main=(250, 248, 240), accent=(226, 60, 60), top='chef', shape='egg', build=1.4, tall=1.1, legs_k=.76, shoe_col=(70, 60, 80), hat='chef', hat_col=(250, 250, 246), mustache=True, must_col=(90, 56, 36)),
 'pt_granny': dict(B_, main=(214, 88, 140), sec=(250, 238, 214), accent=(250, 190, 214), top='apron', shape='bell', build=1.12, tall=1.0, legs_k=.72, shoe_col=(60, 110, 170), hair='bun', hair_col=(228, 224, 234), glasses=True, brow_col=(150, 146, 156)),
 'pt_stroll': dict(B_, main=(70, 90, 170), accent=(240, 200, 90), top='coat', shape='tube', build=.74, tall=1.14, legs_k=1.3, shoe_col=(120, 70, 44), hat='flatcap', hat_col=(150, 104, 70), glasses=True),
 'pt_post': dict(B_, main=(52, 120, 200), accent=(250, 210, 90), top='uniform', shape='egg', build=1.2, tall=1.05, legs_k=.95, shoe_col=(40, 40, 60), hat='peaked', hat_col=(40, 84, 160), hair='tufts', hair_col=(200, 150, 70)),
 'pt_girl': dict(B_, main=(250, 130, 60), sec=(255, 244, 220), accent=(255, 214, 150), top='apron', shape='bell', build=.96, tall=.9, legs_k=.74, shoe_col=(90, 70, 160), hair='quiff', hair_col=(50, 36, 44), blush=True)}
E['glad'] = dict(E['happy']); E['glad2'] = dict(E['smug']); E['jumpy'] = dict(E['shocked'])
# name, height, (x, y), body angle, action, loop length, start offset, takes, face
CAST = [('pt_seller', 1.88, (3.02, 7.9), 330, 'sway', 36, 0, 'AB', 'glad'), ('pt_kid', 1.12, (2.66, 5.75), 330, 'hop', 28, 5, 'AB', 'glad'), ('pt_lady', 1.66, (-3.10, 8.8), 26, 'phone', 32, 8, 'AB', 'glad2'),
        ('pt_teen', 1.62, (-2.56, 11.2), 30, 'cheer', 24, 0, 'AB', 'glad'), ('pt_baker', 1.82, (-3.35, 13.0), 24, 'wave', 28, 10, 'AB', 'glad'), ('pt_granny', 1.55, (3.12, 10.2), 336, 'wave', 32, 4, 'AB', 'glad'),
        ('pt_stroll', 1.86, (-2.8, 23.0), 12, 'stroll', 28, 0, 'AB', 'glad2'), ('pt_post', 1.76, (-2.45, 15.6), 22, 'wave', 32, 20, 'AB', 'glad2')]
for n, h, *_ in CAST: RS.S[n] = SP[n]; B5.SPEC[n] = n; T.DM[n] = h / 2.69; T.H[n] = h
CARS = (178, 198, 219); JUMP = (170, 236)


def group(name, objs):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update()
    for o in objs: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    return e
def flag(a, b, sag, n, cols, size=.34):
    """String of little flags between two points."""
    a, b = V(a), V(b); P_ = [a.lerp(b, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; root = bpy.data.objects.new('bunt', None); bpy.context.collection.objects.link(root); root.location = a; d = (b - a).normalized(); obs = [sweep('bs', P_, .012, flat('bstr', (.8, .78, .7), .6), 6)]
    for c in range(len(cols)):
        v, f = [], []
        for i in range(c, n, len(cols)): p, q = P_[i], P_[i + 1]; m = (p + q) / 2; k = len(v); v += [p.lerp(q, .1), p.lerp(q, .9), m - V((0, 0, size))]; f.append((k, k + 1, k + 2))
        if v: obs.append(mesh('bf', v, f, cols[c]))
    for o in obs: o.parent = root; o.matrix_parent_inverse = Matrix.Translation(-a)
    X.setdefault('flags', []).append((root, d)); return root
def hotair(x, y, z, s, c1, c2):
    n = 16; prof = [(.10, -1.25), (.34, -1.02), (.66, -.62), (.90, -.18), (1.0, .22), (.94, .58), (.72, .88), (.40, 1.06), (0.02, 1.13)]; obs = []
    for q, col in enumerate((c1, c2)):
        v, f = [], []
        for g in range(q, n, 2):
            for j in range(4):
                k = len(v); a0, a1 = [2 * math.pi * (g + (j + e) / 4) / n for e in (0, 1)]; bul = lambda t: 1 + .035 * math.sin(math.pi * t)
                for r, h in prof: v += [(r * bul(j / 4) * math.cos(a0), r * bul(j / 4) * math.sin(a0), h), (r * bul((j + 1) / 4) * math.cos(a1), r * bul((j + 1) / 4) * math.sin(a1), h)]
                f += [(k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2) for i in range(len(prof) - 1)]
        obs.append(mesh('ha', v, f, col, True))
    br = flat('hab', (.42, .20, .07), .7); obs.append(box((0, 0, -1.85), (.34, .34, .26), br)); obs += [sweep('hr', [(sx * .16, sy * .16, -1.72), (sx * .09, sy * .09, -1.22)], .012, br, 6) for sx in S1 for sy in S1]
    e = bpy.data.objects.new('hot', None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update()
    for o in obs: o.parent = e
    e.scale = (s,) * 3; e.location = (x, y, z); X.setdefault('hot', []).append((e, V((x, y, z)), s))
def wings(mat, body, w=.22, l=.13):
    """Small flying thing: body + two wings that turn round the body line."""
    e = bpy.data.objects.new('fly', None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update(); W_ = []
    for o in body: o.parent = e
    for s in S1: o = mesh('wg', [(0, l * .55, 0), (0, -l * .55, 0), (s * w * .30, -l * .82, 0), (s * w * .62, -l * .72, 0), (s * w * .90, -l * .30, 0), (s * w, l * .22, 0), (s * w * .80, l * .30, 0), (s * w * .72, l * .62, 0), (s * w * .52, l * .50, 0), (s * w * .40, l * .80, 0), (s * w * .2, l * .62, 0)], [tuple(range(11))], mat); o.parent = e; W_.append((o, s))
    return e, W_
def tub(cols, seed):
    q = random.Random(seed); lathe('tb', [(0, 0), (.24, 0), (.30, .34), (.31, .36), (.27, .36), (.26, .30), (0, .30)], flat('tbw', (.50, .22, .08), .7), 20); g = flat('tbg', (.07, .36, .03), .6)
    for i in range(14): a = i * 2.4; d = .05 + .017 * i; ball((d * math.cos(a), d * math.sin(a), .38 + .10 * q.random()), .10, g, (1, 1, .7), 10)
    for i in range(20): a = i * 2.4 + .7; d = .04 + .014 * i; ball((d * math.cos(a), d * math.sin(a), .50 + .13 * (1 - d / .33) + .05 * q.random()), .058, cols[i % len(cols)], (1, 1, .8), 10)


def build():
    red, wht, yel, blu, pnk, tea, orn, pur = [flat('tn' + n, c, .5) for n, c in (('r', (.80, .03, .03)), ('w', (.90, .87, .80)), ('y', (.95, .60, .03)), ('b', (.03, .28, .72)), ('p', (.90, .22, .42)), ('t', (.02, .52, .50)), ('o', (.95, .27, .02)), ('u', (.36, .10, .55)))]
    flag((-3.75, 9.6, 4.0), (3.75, 11.3, 4.0), .75, 21, [red, wht, yel, blu, pnk]); flag((-4.4, 16.8, 4.6), (4.3, 9.6, 3.5), .5, 24, [tea, wht, orn, yel, red]) if 0 else None
    for x, y, z, s, a, b in ((-13, 74, 27, 5.2, red, wht), (17, 96, 41, 6.0, yel, orn), (6, 130, 27, 5.0, blu, wht), (-34, 120, 47, 6.0, tea, yel), (-24, 60, 15, 3.0, pnk, wht)): hotair(x, y, z, s, a, b)
    # market stall: striped roof, crates of strawberries
    x, y = -4.55, 13.6; wd = flat('stw', (.55, .30, .12), .7); [box((x + sx * .95, y + sy * .6, 1.05), (.07, .07, 2.1), wd) for sx in S1 for sy in S1]; box((x, y - .25, .45), (2.0, .9, .9), wd)
    for i in range(8): x0 = x - 1.2 + .3 * i; m = (red, wht)[i % 2]; mesh('aw', [(x0, y - 1.15, 1.86), (x0 + .3, y - 1.15, 1.86), (x0 + .3, y + .7, 2.5), (x0, y + .7, 2.5), (x0, y - 1.17, 1.60), (x0 + .15, y - 1.17, 1.52), (x0 + .3, y - 1.17, 1.60)], [(0, 1, 2, 3), (0, 4, 5, 6, 1)], m)
    q = random.Random(4)
    for i in range(3):
        box((x - .62 + .62 * i, y - .36, .98), (.54, .56, .14), flat('crt', (.70, .46, .22), .7)); [ball((x - .62 + .62 * i + q.uniform(-.2, .2), y - .36 + q.uniform(-.22, .22), 1.07 + q.uniform(0, .06)), .062, (red, orn, yel)[i] if i else red, (1, 1, 1.15), 10) for _ in range(16)]
    # parasol + round table
    x, y = 4.05, 8.6; sweep('pp', [(x, y, 0), (x, y, 2.35)], .03, wht, 8); [mesh('pr', [(x, y, 2.45)] + [(x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), 1.95) for a in (k * math.pi / 5, (k + 1) * math.pi / 5)], [(0, 1, 2)], (red, wht)[k % 2]) for k in range(10)]; o = lathe('tbl', [(0, .70), (.48, .70), (.50, .74), (.48, .77), (0, .77)], wht, 24); o.location = (x, y, 0)
    for n, (cols, pl) in enumerate((((red, wht), [(2.78, -1.75, 1.0), (-2.75, 8.0, .95), (2.80, 4.45, .9), (-2.9, 14.9, 1.1)]), ((yel, pnk), [(-2.72, -1.55, 1.0), (2.82, 9.1, .95), (2.8, 11.2, 1.05)]), ((pur, wht), [(3.32, -.45, .95), (-2.8, 10.1, .9)]))): dup(made(lambda: tub(cols, n)), [(a, b, 0, 40 * i, c) for i, (a, b, c) in enumerate(pl)])
    # balloons of the seller
    X['bl'] = []; q = random.Random(9)
    for i, m in enumerate((red, yel, blu, pnk, tea, orn, wht)):
        g = m.copy(); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .12; e = group('blg', [ball((0, 0, 0), .20, g, (1, 1, 1.18), 24), ball((0, 0, -.25), .03, g, (1, 1, .8), 10)]); st = sweep('bst', [(0, 0, 0), (0, 0, 1)], .006, wht, 5); X['bl'].append((e, st, V(((i % 3 - 1) * .33 + .08 * (i // 3), .10 * (i % 2), .92 + .34 * (i // 3) + .10 * (i % 2)))))
    X['phone'] = [group('phg', [box((0, 0, 0), (.085, .014, .165), flat('phb', (.02, .02, .03), .3)), box((0, .009, 0), (.070, .004, .145), flat('phs', (.25, .70, 1.0), .2, emit=1.2))]) for _ in range(2)]
    dv = flat('dove', (.80, .82, .88), .6); ey = flat('dvk', (.01, .01, .01), .3); X['dove'] = []
    for i in range(6):
        b = [ball((0, 0, 0), .085, dv, (.85, 1.55, .85), 14), ball((0, -.125, .075), .05, dv, (1, 1, 1), 12), sweep('dt', [(0, .10, 0), (0, .24, .02)], lambda t: .045 + .02 * t, dv, 8), sweep('dk', [(0, -.165, .075), (0, -.205, .065)], lambda t: .016 * (1.05 - t), orn, 6)] + [ball((sx * .044, -.145, .085), .011, ey, seg=8) for sx in S1] + [sweep('dl', [(sx * .03, 0, -.06), (sx * .03, -.01, -.10)], .007, orn, 5) for sx in S1]; X['dove'].append(wings(dv, b, .30, .17))
    for e in [q_[0] for q_ in X['dove'] + X['bl']] + X['phone']: e.location = (0, 0, -60)
    X['fly'] = [wings((orn, yel, blu, pnk, wht, orn)[i], [ball((0, 0, 0), .012, flat('bfb', (.03, .02, .02), .5), (1, 4, 1), 8)], .085, .10) for i in range(6)]
    for e, Ws in X['fly']:
        for o in e.children: o.visible_shadow = False


# ------------------------------------------------------------------ acting
def pose(n, h, xy, ang, act, L, off, f, S):
    g = 2 * (int(f + off) // 2); p = (g % L) / L; s_, c_ = math.sin(2 * math.pi * p), math.cos(2 * math.pi * p); Pr = dict(RR.idle(p)); Pr['breathe'] = 0; P_ = V((*xy, .0)); q = round
    if act == 'wave': Pr['arms'] = {1: [(.30, -.10, .04), (.36 + .14 * s_, -.52, .05)], -1: [(-.36, .26, 0), (-.22, .52, .06)]}; Pr['lean_side'] = q(4 * s_, 1); Pr['hip_dy'] = q(.03 + .03 * abs(c_), 3)
    elif act == 'hop': u = max(0, s_); Pr['air'] = q(.34 * u, 3); d = max(0, -s_); Pr['hip_dy'] = q(.12 * d, 3); Pr['arms'] = {s: [(s * .30, -.02 - .10 * u + .2 * d, 0), (s * .38, -.36 - .20 * u + .5 * d, 0)] for s in S1}; Pr['legs'] = {s: [(s * .06, .48 - .10 * u - .06 * d, .05), (s * .10, 1. - .10 * u - Pr['hip_dy'], .02)] for s in S1}
    elif act == 'cheer': u = abs(s_); Pr['air'] = q(.10 * u, 3); Pr['arms'] = {s: [(s * .30, .0 - .06 * u, 0), (s * (.34 + .06 * c_), -.40 - .14 * u, 0)] for s in S1}; Pr['lean_side'] = q(5 * c_, 1)
    elif act == 'phone': Pr['arms'] = {1: T.reach(n, Pr, ang, 1, .52, 1.62 + .05 * s_, .12, .06), -1: [(-.34, .30, 0), (-.18, .56, .08)]}; Pr['lean_side'] = q(3 * s_, 1); Pr['hip_dy'] = q(.02 + .02 * s_, 3)
    elif act == 'sway': Pr['arms'] = {1: T.reach(n, Pr, ang, 1, .50, 1.90, .10, .08), -1: [(-.32, .30, .02), (-.36 - .05 * s_, .60 - .04 * c_, .05)]}; Pr['lean_side'] = q(5 * s_, 1); Pr['hip_dy'] = q(.03 + .03 * c_, 3)
    elif act == 'stroll': wk = RR.walk(p); Pr = dict(wk, breathe=0); P_.y -= .021 * f; P_.x += W.bend(P_.y)
    return P_, Pr
def scare(n, i, f):
    """The fast cars: everyone near the road throws the arms up and leans away (first car reaches each of them at its own time)."""
    p = ((2 * (f // 2)) % 12) / 12; s_ = math.sin(2 * math.pi * p); Pr = dict(RR.idle(0)); Pr['breathe'] = 0; Pr['lean_side'] = round(9 + 3 * s_, 1); Pr['hip_dy'] = round(.07 + .02 * s_, 3); Pr['arms'] = {s: [(s * .36, -.04, .06), (s * (.50 + .05 * s_), -.42 - .06 * s_, .10)] for s in S1}; return Pr
def people(f, cam, S):
    out = []; X['at'] = {}
    for i, (n, h, xy, ang, act, L, off, tk, e) in enumerate(CAST):
        if S not in tk: continue
        P_, Pr = pose(n, h, xy, ang, act, L, off, f, S); hit = 178 - (P_.y - 3.3) / .53
        if S == 'A' and act not in ('sway', 'stroll') and hit - 5 < f < hit + 54: Pr = scare(n, i, f); e = 'jumpy'; Pr['lean_side'] *= 1 if P_.x > 0 else -1
        X['at'][n] = (P_, Pr, h / 2.69, act if e != 'jumpy' else 'scare'); out.append((n, P_, ang, Pr, e))
    return out


def off_(P_, D, cam, tx, ty, front=.09):
    n = V((cam[0] - P_.x, cam[1] - P_.y, 0)).normalized(); rt = V((-n.y, n.x, 0)); return P_ + rt * tx * D + V((0, 0, ty * D)) + n * front
HID = V((0, 0, -60))
def apply(f, cam, S):
    F = f if S == 'A' else f + 40
    for i, (r, d) in enumerate(X['flags']): r.rotation_mode = 'QUATERNION'; r.rotation_quaternion = Matrix.Rotation(math.radians(15 * math.sin(F * .10 + i) + 6 * math.sin(F * .23)), 3, d).to_quaternion()
    for i, (e, p, s) in enumerate(X['hot']): e.location = p + V((.020 * F * (1 + .3 * i) * (-1) ** i, 0, .9 * math.sin(F * .022 + 2 * i) + .010 * F)); e.rotation_euler = (math.radians(2.5 * math.sin(F * .03 + i)), 0, .004 * F)
    P_, Pr, D, a = X['at']['pt_seller']; hp = off_(P_, D, cam, .50, 1.90, .10)
    for i, (e, st, o) in enumerate(X['bl']):
        gust = sum(.5 * math.exp(-max(0, f - c) / 9) * (f >= c) for c in CARS) if S == 'A' else 0; sw = .07 * math.sin(F * .09 + i * 1.3); p = hp + o + V((sw + .5 * gust, 0, .03 * math.sin(F * .13 + 2 * i) - .10 * gust)); e.location = p; e.rotation_euler = (0, .5 * sw + .4 * gust, 0); d = p + V((0, 0, -.26)) - hp; st.location = hp; st.rotation_mode = 'QUATERNION'; st.rotation_quaternion = V((0, 0, 1)).rotation_difference(d.normalized()); st.scale = (1, 1, d.length)
    for o, n in zip(X['phone'], ('pt_lady', 'pt_none')):
        q = X['at'].get(n)
        if not q or q[3] != 'phone': o.location = HID; continue
        P_, Pr, D, a = q; ang = next(c[3] for c in CAST if c[0] == n); el, hd = Pr['arms'][1]; o.location = off_(P_, D, cam, .52 if ang < 180 else .52, 1.62 + .10 + .05 * math.sin(2 * math.pi * (((2 * ((f + next(c[6] for c in CAST if c[0] == n)) // 2)) % 32) / 32)), .10); o.rotation_euler = (0, math.radians(8), math.atan2(cam[1] - P_.y, cam[0] - P_.x) + math.pi / 2)
    # doves peck on the road, then burst up when the first car comes
    for i, (e, Ws) in enumerate(X['dove']):
        q = random.Random(i + 5); g = V(((1.55, 1.98, 1.78, -1.62, -1.92, 1.42)[i], (2.78, 2.62, 3.55, 3.7, 4.5, 6.95)[i], .10)); t0 = 172 - (g.y - 3.3) / .53 * .8 - 7 + q.randint(-3, 3) - 9 * (i == 5)
        if S != 'A': e.location = HID; continue
        yaw = (1.2, -1.0, 1.5, -1.3, 1.1, -1.5)[i] + q.uniform(-.2, .2)
        if f < t0:
            pk = max(0, math.sin((f + 17 * i) * .33)); e.location = g + V((.05 * math.sin(f * .05 + i), .04 * math.sin(f * .04 + 2 * i), 0)); e.rotation_euler = (math.radians(38 * pk), 0, yaw + .4 * math.sin(f * .045 + i)); wa = 82
        else:
            t = (f - t0) / 30; vx, vy = -1.5 - 1.0 * q.random() + (.8 if g.x < 0 else 0), .5 + 1.2 * q.random(); e.location = g + V((vx * t, vy * t, 2.5 * t + .9 * t * t)); e.rotation_euler = (math.radians(-28), 0, math.atan2(vx, -vy) * -1); wa = 55 * math.sin(f * 1.5 + i)
            if t > 2.4: e.location = HID
        for o, s in Ws: o.rotation_euler = (0, -s * math.radians(wa) if f >= t0 else s * math.radians(wa), 0); o.scale = (1, 1, 1) if f >= t0 else (.01, .01, .01)
    for i, (e, Ws) in enumerate(X['fly']):
        if S == 'B' and i != 5: e.location = HID; continue
        b = [(.55, -2.0, .95), (2.5, -1.2, 1.35), (-.9, -.6, 1.2), (3.2, 2.2, 1.35), (-2.9, 2.3, 1.15), (-3.3, 4.0, 1.75)][i]; t = F * .045 + i * 1.9; e.location = V(b) + V((.42 * math.sin(t), .30 * math.cos(t * .8), .22 * math.sin(t * 2.1))); e.rotation_euler = (math.radians(35), 0, t + 1.2)
        for o, s in Ws: o.rotation_euler = (0, -s * math.radians(38 + 42 * math.sin(F * 1.15 + i)), 0)

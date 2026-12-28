#!/usr/bin/env python3
"""Clean school bus in the design the user picked (picture 4): orange-yellow, black lines, white roof, dark bonnet, many small open windows. No words, no numbers.
school_bus() -> empty with all parts, nose to -y, wheels on z = 0, length 7.9 m (y -4.0 .. 3.9), width 2.3, height 2.95. Seats: SEAT = window middles (y), sill 1.52, top 2.36.
python wifi_bus.py test OUT.png"""
import math, sys
from ideas3 import *
import ideas3 as I
from mathutils import Matrix, Vector
WN = 6; Y0_, Y1_ = -2.05, 3.85; SILL, TOP = 1.50, 2.36; HW = 1.12
PIT = (Y1_ - Y0_ - .30) / WN; SEAT = [Y0_ + .15 + PIT * (i + .5) for i in range(WN)]
def bev(o, w=.03, s=3): m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = s; m.limit_method = 'ANGLE'; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; n = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); return o
def cyl(c, r, w, mat, n=32, ax='X'):
    v, f = [], []
    for s in (-1, 1):
        for i in range(n): a = 2 * math.pi * i / n; p = (s * w / 2, r * math.cos(a), r * math.sin(a)); v.append(tuple(c[k] + (p if ax == 'X' else (p[1], p[0], p[2]))[k] for k in range(3)))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; return mesh('cy', v, f, mat)
def slab(prof, y0, y1, mat, smooth=True):
    """Closed shape with the outline prof (x, z), pulled along y."""
    n = len(prof); v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]; return mesh('sl', v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]], mat, smooth)
def parts():
    ye = flat('by', (.93, .40, .012), .32); yd = flat('byi', (.88, .52, .13), .7); bk = flat('bk_', (.018, .018, .022), .45); wh = flat('bw', (.86, .85, .80), .5); dk = flat('bh', (.030, .036, .060), .28); red = flat('br', (.78, .02, .02), .25, emit=.25); orr = flat('bo', (.95, .26, .01), .25, emit=.3); gy = flat('bg', (.50, .52, .55), .35, metal=.6); lg = flat('bl', (.95, .90, .72), .12, emit=.5); fl = flat('bfl', (.16, .20, .26), .8); L = Y1_ - Y0_; ym = (Y0_ + Y1_) / 2
    gl = flat('bgl', (.55, .80, .95), .06); gl.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .16
    for s in S1:                                                                       # side walls: lower panel, header, window posts
        x = s * HW; bev(box((x, ym, (.62 + SILL) / 2), (.07, L, SILL - .62), ye), .02); bev(box((x, ym, (TOP + 2.60) / 2), (.07, L, 2.60 - TOP), ye), .02)
        for i in range(WN + 1): yy = Y0_ + .15 + PIT * i; w = .30 if i in (0, WN) else .13; box((x, yy - (.075 if i == 0 else -.075 if i == WN else 0), (SILL + TOP) / 2), (.07, w, TOP - SILL), ye)
        for yy in SEAT:                                                                # thin pale frames like on the real bus
            for z in (SILL + .012, TOP - .012): box((x + s * .012, yy, z), (.075, PIT - .13, .03), wh)
            for d in S1: box((x + s * .010, yy + d * (PIT / 2 - .078), (SILL + TOP) / 2), (.074, .026, TOP - SILL - .054), wh)
        for z in (.78, 1.12, 1.42): bev(box((x + s * .045, ym, z), (.045, L - .04, .062), bk), .015)
        for z in (.90, .95, 1.0): box((x + s * .037, ym, z), (.012, L - .1, .012), flat('bys', (.62, .24, .01), .5))
        for yy, r in ((2.55, .47), (-3.12, .47)):                                      # wheels
            cyl((s * .93, yy, r), r, .30, bk, 40); cyl((s * 1.085, yy, r), r * .60, .012, gy, 32); cyl((s * 1.09, yy, r), r * .25, .05, bk, 20); [cyl((s * 1.10, yy + .19 * math.cos(a), r + .19 * math.sin(a)), .028, .02, bk, 10) for a in [k * math.pi / 4 for k in range(8)]]
        a = [math.pi * k / 16 for k in range(17)]; q0 = math.asin(.16 / .53); b_ = [q0 + (math.pi - 2 * q0) * k / 20 for k in range(21)]    # rear: thin black lip over a round wheel, only above the body edge
        mesh('ar', [(x + s * d, 2.55 + rr * math.cos(q), .47 + rr * math.sin(q)) for d, rr in ((.050, .44), (.050, .545)) for q in b_], [(i, i + 1, i + 22, i + 21) for i in range(20)], bk)
        cyl((s * 1.165, 2.55, .47), .465, .03, bk, 40); cyl((s * 1.185, 2.55, .47), .28, .015, gy, 32); cyl((s * 1.195, 2.55, .47), .115, .05, bk, 20); [cyl((s * 1.20, 2.55 + .19 * math.cos(t), .47 + .19 * math.sin(t)), .028, .02, bk, 10) for t in [k * math.pi / 4 for k in range(8)]]
        # front wing, lamp, mirror
        P_ = [(-3.12 + .66 * math.cos(q), .50 + .68 * math.sin(q)) for q in a]; v = [(s * .72, y, z) for y, z in P_] + [(s * 1.10, y, z) for y, z in P_] + [(s * 1.10, -3.12 + .55 * math.cos(q), .50 + .56 * math.sin(q)) for q in a]; mesh('wg', v, [(17 * j + i, 17 * j + i + 1, 17 * j + i + 18, 17 * j + i + 17) for j in range(2) for i in range(16)], ye, True)
        cyl((s * .80, -3.93, .98), .135, .06, gy, 28, 'Y'); cyl((s * .80, -3.965, .98), .11, .03, lg, 28, 'Y'); cyl((s * .80, -3.95, .76), .055, .05, orr, 20, 'Y')
        sweep('mr', [(s * 1.0, -2.05, 1.72), (s * 1.30, -2.45, 1.80), (s * 1.33, -2.50, 1.95)], .014, bk, 6); ball((s * 1.34, -2.50, 2.03), .11, bk, (.85, .45, 1.45), 18)
    arc = lambda x0, z0, h, n=16: [(-x0 * math.cos(math.pi * k / n), z0 + h * math.sin(math.pi * k / n) ** .8) for k in range(n + 1)]
    slab([(-HW - .055, 2.49)] + arc(HW + .055, 2.53, .39) + [(HW + .055, 2.49)], Y0_ - .10, Y1_ + .06, wh); [slab([(-HW - .062, 2.51)] + arc(HW + .062, 2.53, .397) + [(HW + .062, 2.51)], yy, yy + .03, flat('bws', (.70, .69, .66), .6)) for yy in (-.6, .9, 2.4)]
    box((0, ym, .66), (2 * HW, L, .08), fl); box((0, ym, .50), (1.7, L - .3, .28), bk)
    [box((sx * .52, yy + .30, 1.18), (.80, .10, .74), flat('bst', (.12, .32, .42), .7)) for sx in S1 for yy in SEAT[1:]]
    # back
    y = Y1_; bev(box((0, y, 1.06), (2 * HW + .07, .08, .90), ye)); bev(box((0, y, 2.46), (2 * HW + .07, .08, .22), ye)); [box((x, y, 1.93), (w, .08, .88), ye) for x, w in ((-1.06, .19), (1.06, .19), (-.40, .14), (.40, .14))]; [box((x, y + .005, 1.93), (w, .02, .86), gl) for x, w in ((-.72, .50), (.72, .50), (0, .66))]
    for z in (.78, 1.12, 1.42): box((0, y + .055, z), (2 * HW + .12, .035, .062), bk)
    [cyl((sx * x, y + .06, 1.27), .08, .05, m, 24, 'Y') for sx in S1 for x, m in ((.95, red), (.72, red))]; [cyl((sx * x, y + .06, 2.47), .075, .05, m, 24, 'Y') for sx in S1 for x, m in ((.95, red), (.72, orr))]; bev(box((0, y + .12, .60), (2.3, .16, .20), bk))
    # front wall and windscreen
    y = Y0_; box((0, y, 2.46), (2 * HW + .07, .10, .22), ye); [box((sx * 1.075, y, 1.60), (.17, .12, 1.96), ye) for sx in S1]; box((0, y, 1.18), (2 * HW + .05, .10, .60), ye); box((0, y - .01, 1.93), (.05, .05, .84), bk)                         # open windscreen: glass made the driver a pale ghost
    [box((sx * .5, y - .02, z), (.98, .05, .035), bk) for sx in S1 for z in (1.51, 2.34)]; [sweep('wp', [(sx * .12, y - .05, 1.54), (sx * .62, y - .05, 1.80)], .011, bk, 5) for sx in S1]
    bev(box((0, y - .10, 2.62), (1.16, .20, .24), bk), .04); bev(box((0, y - .19, 2.62), (1.04, .05, .16), ye), .015); [cyl((sx * x, y - .10, 2.60), .085, .12, m, 24, 'Y') for sx in S1 for x, m in ((.95, red), (.74, orr))]
    # bonnet
    pr = lambda w, zt: [(-w, .55), (-w, zt - .20), (-w * .95, zt - .09), (-w * .80, zt - .02), (0, zt + .02), (w * .80, zt - .02), (w * .95, zt - .09), (w, zt - .20), (w, .55)]
    for a_, b_, mt in ((pr(.98, 1.44), pr(.86, 1.28), ye),): n = 9; v = [(x, Y0_, z) for x, z in a_] + [(x, -3.86, z) for x, z in b_]; mesh('bn', v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n, 2 * n))], mt)
    up = lambda p, d=.012: [(x * 1.004, z + d) for x, z in p[2:7]]; A_, B_ = up(pr(.98, 1.44)), up(pr(.86, 1.28)); mesh('bt', [(x, Y0_, z) for x, z in A_] + [(x, -3.80, z) for x, z in B_], [(i, i + 1, 6 + i, 5 + i) for i in range(4)], dk)
    bev(box((0, -3.89, .94), (1.16, .07, .56), bk), .03); [bev(box((0, -3.935, .72 + .088 * i), (1.08, .04, .040), ye), .01, 2) for i in range(6)]
    bev(box((0, -3.98, .52), (2.16, .16, .24), bk), .05); [box((sx * .55, -4.07, .52), (.14, .02, .10), gy) for sx in S1]
def school_bus():
    a = set(bpy.data.objects); parts(); bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o not in a]; e = bpy.data.objects.new('bus', None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update()
    for o in obs: mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = mw
    return e
def copy_bus(e):
    q = bpy.data.objects.new('bus', None); bpy.context.collection.objects.link(q)
    for o in e.children: c = o.copy(); bpy.context.collection.objects.link(c); c.parent = q; c.matrix_parent_inverse = Matrix(); c.matrix_basis = o.matrix_basis.copy()
    return q
if __name__ == '__main__':
    sc, M = BS.new_scene(); BM.mats_med(M); b = school_bus(); mesh('gr', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], flat('gr', (.13, .12, .13), .9)); BS.sky(sc, [(0.5, (0.46, 0.76, 0.93)), (0.55, (0.16, 0.56, 0.88)), (0.72, (0.022, 0.31, 0.76))], 1.0)
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 4.3; s.data.color = (1, .93, .80); s.rotation_euler = (math.radians(48), 0, math.radians(-40)); bpy.context.collection.objects.link(s)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(c); sc.camera = c; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 800, 560, 100; sc.view_settings.view_transform = 'Standard'
    for i, (p, t) in enumerate((((-6, -9, 3.2), (0, -.4, 1.3)), ((7.5, -7, 4.5), (0, -.2, 1.2)), ((6, 9, 3), (0, .6, 1.3)), ((-3.2, .5, 2.2), (0, .3, 1.7)))):
        c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); r.filepath = OUTP[:-4] + '%d.png' % i; bpy.ops.render.render(write_still=True)

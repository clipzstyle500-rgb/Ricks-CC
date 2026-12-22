"""Detailed 1880s-style private steam yacht for the oil Short (our own design: no name, no flag, no letters).
Clipper bow with bowsprit, counter stern, white hull with a gold cove line and copper bottom, teak deck,
varnished deckhouse with lit windows, wheelhouse with wheel and brass binnacle, tall raked buff funnel,
two raked schooner masts with furled sails, shrouds and ratlines, ventilator cowls, skylights, ship's boats
on davits, lifebuoys, rails with stanchions, anchors, stern lamp.
Long axis y (bow at +y), waterline z = 0, rig origin at midship waterline.
"""
import bpy, bmesh, math
from mathutils import Vector
from ship3d import flat, ramp_mat, obj_from_bm, rope, sag

LEN, BEAM, FREE, KEEL = 34.0, 3.3, 2.0, 2.1          # length, half-breadth, midship freeboard, keel depth


def _link(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o); return o


def _add(prim, mat, coll, **kw):
    getattr(bpy.ops.mesh, 'primitive_%s_add' % prim)(**kw); o = bpy.context.object; o.data.materials.append(mat); return _link(o, coll)


def half_breadth(t):
    """t: 0 stern .. 1 bow tip."""
    if t > 0.55: return BEAM * max(0.0, 1 - ((t - 0.55) / 0.45) ** 1.7) ** 0.75
    return BEAM * (0.62 + 0.38 * math.sin(math.pi / 2 * min(1, t / 0.55)) ** 0.8)


def sheer(t):                      # deck edge height: rises to the bow and a little to the stern
    return FREE + 1.3 * max(0, (t - 0.45) / 0.55) ** 2 + 0.45 * max(0, (0.3 - t) / 0.3) ** 2


def bottom(t):                     # keel line: cut-away forefoot and a counter stern lifted out of the water
    b = -KEEL * (1 - abs(2 * t - 1) ** 5)
    if t < 0.12: b = b * (t / 0.12) + 0.55 * (1 - t / 0.12)
    return b


def ypos(t, z):                    # clipper bow rakes forward as it rises; counter stern overhangs aft
    y = -LEN / 2 + LEN * t
    if t > 0.8: y += (z - bottom(t)) * 0.9 * ((t - 0.8) / 0.2) ** 1.5
    if t < 0.06: y -= (z - bottom(t)) * 0.4 * (1 - t / 0.06)
    return y


def deck_z(y):
    t = min(1, max(0, (y + LEN / 2) / LEN)); return sheer(t)


def hull_mesh(mat, coll, NS=48, NP=12):
    bm = bmesh.new(); rows = []
    for i in range(NS + 1):
        t = i / NS; B = half_breadth(t); zt, zb = sheer(t), bottom(t); row = []
        for sg in (-1, 1):
            pts = []
            for k in range(NP + 1):
                ph = k / NP * math.pi / 2; z = zb + (zt - zb) * (1 - math.cos(ph)); x = sg * max(0.01, B * math.sin(ph) ** 0.55)
                pts.append(bm.verts.new((x, ypos(t, z), z)))
            row.append(pts)
        rows.append(row)
    for i in range(NS):
        for s in (0, 1):
            a, b = rows[i][s], rows[i + 1][s]
            for k in range(NP):
                f = (a[k], b[k], b[k + 1], a[k + 1]) if s == 1 else (a[k], a[k + 1], b[k + 1], b[k])
                bm.faces.new(f)
    tr = rows[0][0][::-1] + rows[0][1]                        # transom
    try: bm.faces.new(tr)
    except ValueError: pass
    o = obj_from_bm('yacht_hull', bm, mat, smooth=True); return _link(o, coll)


def deck_mesh(mat, coll, NS=48):
    bm = bmesh.new(); l, r = [], []
    for i in range(NS + 1):
        t = i / NS; B = half_breadth(t) * 0.97; z = sheer(t) - 0.05
        l.append(bm.verts.new((-B, ypos(t, sheer(t)), z))); r.append(bm.verts.new((B, ypos(t, sheer(t)), z)))
    for i in range(NS): bm.faces.new((l[i], r[i], r[i + 1], l[i + 1]))
    return _link(obj_from_bm('yacht_deck', bm, mat), coll)


def edge_curve(off_in, dz, NS=48, t0=0.0, t1=1.0):
    pts = []
    for sg in (-1, 1):
        side = []
        for i in range(NS + 1):
            t = t0 + (t1 - t0) * i / NS; B = half_breadth(t)
            side.append((sg * max(0.02, B - off_in), ypos(t, sheer(t) + dz), sheer(t) + dz))
        pts.append(side)
    return pts


def mats():
    return dict(
        hull=ramp_mat('y_hull', 'Object', 'Z', [(0.0, (0.55, 0.16, 0.07)), (0.495, (0.55, 0.16, 0.07)), (0.5, (0.12, 0.1, 0.1)), (0.52, (0.95, 0.94, 0.9))],
                      scale=0.1, offset=0.5, wrap=False, rough=0.3, constant=True),
        deck=ramp_mat('y_deck', 'Object', 'X', [(0.0, (0.78, 0.6, 0.38)), (0.92, (0.3, 0.2, 0.1))], scale=6.0, noise=0.25, rough=0.6),
        teak=ramp_mat('y_teak', 'Object', 'Z', [(0.0, (0.5, 0.25, 0.08)), (0.9, (0.36, 0.17, 0.05))], scale=4.0, rough=0.25),
        white=flat('y_white', (0.95, 0.94, 0.9), 0.4), gold=flat('y_gold', (0.95, 0.68, 0.18), 0.2, metal=0.9), brass=flat('y_brass', (0.9, 0.62, 0.2), 0.2, metal=0.95),
        buff=flat('y_buff', (0.88, 0.66, 0.32), 0.45), black=flat('y_black', (0.03, 0.03, 0.035), 0.4), spar=flat('y_spar', (0.72, 0.5, 0.25), 0.35),
        window=flat('y_window', (1.0, 0.78, 0.4), 0.2, emit=5.0), sailc=flat('y_sail', (0.93, 0.9, 0.82), 0.85), rope=flat('y_rope', (0.2, 0.15, 0.1), 0.9),
        red=flat('y_red', (0.8, 0.08, 0.05), 0.5), iron=flat('y_iron', (0.06, 0.06, 0.07), 0.4, metal=0.6), smoke=flat('y_smoke', (0.07, 0.07, 0.09), 0.95),
        buoy=ramp_mat('y_buoy', 'Object', 'X', [(0.0, (0.85, 0.1, 0.06)), (0.25, (0.96, 0.96, 0.94)), (0.5, (0.85, 0.1, 0.06)), (0.75, (0.96, 0.96, 0.94))], scale=0.6, rough=0.5),
        boat=ramp_mat('y_boat', 'Object', 'Z', [(0.0, (0.95, 0.94, 0.9)), (0.85, (0.55, 0.3, 0.12))], scale=1.6, offset=0.3, wrap=False, rough=0.4),
        foam=flat('y_foam', (0.92, 0.95, 1.0), 0.6, emit=0.2), glass=flat('y_glass', (0.15, 0.3, 0.4), 0.05))


def steam_yacht(coll, smoke=True, sink=0.0, lit=True):
    """Builds the yacht at the origin; returns the list of objects (caller parents them)."""
    Y = mats(); O = []
    O.append(hull_mesh(Y['hull'], coll)); O.append(deck_mesh(Y['deck'], coll))
    # gold cove line, varnished cap rail, white bulwark rail with stanchions
    for side in edge_curve(0.02, -0.35): r = rope(side, 0.05, Y['gold'], 'cove'); O.append(_link(r, coll))
    for side in edge_curve(0.06, 0.55, t1=0.985): r = rope(side, 0.07, Y['teak'], 'caprail'); O.append(_link(r, coll))
    for side in edge_curve(0.06, 0.28, t1=0.985): r = rope(side, 0.03, Y['white'], 'midrail'); O.append(_link(r, coll))
    for i in range(1, 46):
        t = i / 47
        for sg in (-1, 1):
            B = half_breadth(t) - 0.06; z = sheer(t)
            O.append(_add('cylinder', Y['white'], coll, vertices=6, radius=0.035, depth=0.55, location=(sg * B, ypos(t, z), z + 0.27)))
    # brass portholes along both sides
    for y in [v * 1.6 for v in range(-7, 7)]:
        t = (y + LEN / 2) / LEN; B = half_breadth(t); z = sheer(t) - 1.0
        for sg in (-1, 1):
            O.append(_add('torus', Y['brass'], coll, major_radius=0.16, minor_radius=0.04, location=(sg * (B + 0.0), y, z), rotation=(0, math.pi / 2, 0)))
            O.append(_add('cylinder', Y['window'] if lit else Y['glass'], coll, vertices=12, radius=0.13, depth=0.03, location=(sg * (B - 0.01), y, z), rotation=(0, math.pi / 2, 0)))
    dz = deck_z(0)
    # long varnished deckhouse with white roof and lit windows
    h = _add('cube', Y['teak'], coll, size=1, location=(0, -3.0, dz + 0.85)); h.scale = (3.6, 12.0, 1.7); O.append(h)
    r = _add('cube', Y['white'], coll, size=1, location=(0, -3.0, dz + 1.78)); r.scale = (4.0, 12.6, 0.14); O.append(r)
    for y in [-8.2 + 1.3 * k for k in range(9)]:
        for sg in (-1, 1):
            w = _add('cube', Y['window'] if lit else Y['glass'], coll, size=1, location=(sg * 1.81, y, dz + 1.05)); w.scale = (0.04, 0.7, 0.75); O.append(w)
            fr = _add('cube', Y['white'], coll, size=1, location=(sg * 1.83, y, dz + 1.05)); fr.scale = (0.02, 0.86, 0.9); O.append(fr)
    for x in (-1.2, 1.2):                                                           # skylights on the roof
        s = _add('cube', Y['teak'], coll, size=1, location=(x * 0.5, -6.5 + x * 2, dz + 2.05)); s.scale = (1.0, 1.6, 0.4); O.append(s)
        g = _add('cube', Y['window'] if lit else Y['glass'], coll, size=1, location=(x * 0.5, -6.5 + x * 2, dz + 2.28)); g.scale = (0.9, 1.5, 0.06); O.append(g)
    # wheelhouse forward with big windows, wheel and binnacle on the open bridge above
    wy = 5.2; wz = deck_z(wy)
    w = _add('cube', Y['teak'], coll, size=1, location=(0, wy, wz + 1.1)); w.scale = (3.0, 2.2, 2.2); O.append(w)
    w = _add('cube', Y['white'], coll, size=1, location=(0, wy, wz + 2.28)); w.scale = (3.6, 2.8, 0.14); O.append(w)
    for x in (-0.95, 0.0, 0.95):
        g = _add('cube', Y['window'] if lit else Y['glass'], coll, size=1, location=(x, wy + 1.11, wz + 1.45)); g.scale = (0.75, 0.04, 0.8); O.append(g)
    for sg in (-1, 1):                                                              # bridge rail
        O.append(_link(rope([(sg * 1.75, wy - 1.35, wz + 2.9), (sg * 1.75, wy + 1.35, wz + 2.9)], 0.03, Y['white']), coll))
    O.append(_link(rope([(-1.75, wy + 1.35, wz + 2.9), (1.75, wy + 1.35, wz + 2.9)], 0.03, Y['white']), coll))
    O.append(_add('cylinder', Y['brass'], coll, vertices=12, radius=0.18, depth=0.9, location=(0.6, wy + 0.6, wz + 2.8)))
    wh = _add('torus', Y['teak'], coll, major_radius=0.45, minor_radius=0.05, location=(-0.4, wy + 0.4, wz + 3.0), rotation=(math.pi / 2, 0, 0)); O.append(wh)
    for k in range(8):
        a = k * math.pi / 4; O.append(_add('cylinder', Y['teak'], coll, vertices=6, radius=0.025, depth=1.15, location=(-0.4, wy + 0.4, wz + 3.0), rotation=(0, a, 0)))
    # tall raked funnel: buff with black top band, brass whistle, steam pipe
    fy = 0.5; fz = deck_z(fy); rk = math.radians(-9)
    f = _add('cylinder', Y['buff'], coll, vertices=28, radius=0.85, depth=6.0, location=(0, fy - 0.45, fz + 4.6), rotation=(rk, 0, 0)); O.append(f)
    f = _add('cylinder', Y['black'], coll, vertices=28, radius=0.88, depth=1.0, location=(0, fy - 0.95, fz + 7.3), rotation=(rk, 0, 0)); O.append(f)
    O.append(_add('cylinder', Y['brass'], coll, vertices=10, radius=0.09, depth=1.2, location=(0, fy + 0.95, fz + 6.4), rotation=(rk, 0, 0)))
    O.append(_add('cone', Y['brass'], coll, vertices=10, radius1=0.16, depth=0.3, location=(0, fy + 0.85, fz + 7.1), rotation=(rk, 0, 0)))
    # ventilator cowls (white, red mouths)
    for x, y in ((-1.2, 2.6), (1.2, 2.6), (-1.2, -10.5), (1.2, -10.5)):
        z = deck_z(y); O.append(_add('cylinder', Y['white'], coll, vertices=14, radius=0.2, depth=1.6, location=(x, y, z + 0.8)))
        m = _add('cylinder', Y['white'], coll, vertices=16, radius=0.34, depth=0.5, location=(x, y + 0.15, z + 1.75), rotation=(math.radians(70), 0, 0)); O.append(m)
        O.append(_add('cylinder', Y['red'], coll, vertices=16, radius=0.27, depth=0.05, location=(x, y + 0.38, z + 1.83), rotation=(math.radians(70), 0, 0)))
    # two raked masts, booms with furled sails, gaffs, topmasts
    masts = []
    for my, ht in ((8.6, 19.0), (-7.4, 17.0)):
        mz = deck_z(my); rake = math.radians(-6)
        base = Vector((0, my, mz)); top = base + Vector((0, -math.sin(-rake) * ht, math.cos(rake) * ht)); masts.append((base, top))
        O.append(_link(rope([tuple(base), tuple(top)], 0.18, Y['spar']), coll))
        O.append(_link(rope([tuple(top), tuple(top + Vector((0, -0.4, 4.0)))], 0.08, Y['spar']), coll))
        for zz in (2.5, ht * 0.62):
            c = base.lerp(top, zz / ht); O.append(_add('torus', Y['iron'], coll, major_radius=0.2, minor_radius=0.04, location=tuple(c)))
        b0 = base + Vector((0, 0, 2.3)); b1 = b0 + Vector((0, -8.5, 0.6))
        O.append(_link(rope([tuple(b0), tuple(b1)], 0.11, Y['spar']), coll))
        O.append(_link(rope([tuple(b0 + Vector((0, -0.3, 0.3))), tuple(b1 + Vector((0, 0.4, 0.3)))], 0.32, Y['sailc']), coll))   # furled sail on the boom
        g0 = base.lerp(top, 0.62); g1 = g0 + Vector((0, -6.0, 2.4)); O.append(_link(rope([tuple(g0), tuple(g1)], 0.08, Y['spar']), coll))
        O.append(_link(rope(sag(tuple(g1), tuple(b1), dz=0.2), 0.02, Y['rope']), coll))
        for sg in (-1, 1):                                                          # shrouds and ratlines
            ch = [Vector((sg * (half_breadth((my + d + LEN / 2) / LEN) + 0.05), my + d, deck_z(my + d) + 0.55)) for d in (-1.6, -0.5, 0.6)]
            for c in ch: O.append(_link(rope([tuple(base.lerp(top, 0.85)), tuple(c)], 0.03, Y['rope']), coll))
            for k in range(1, 12):
                f = k / 13; a = base.lerp(top, 0.85).lerp(ch[0], 1 - f); b = base.lerp(top, 0.85).lerp(ch[2], 1 - f)
                O.append(_link(rope([tuple(a), tuple(b)], 0.012, Y['rope']), coll))
    # bowsprit and jib-boom, forestays to the masthead, triatic stay between masts, backstay to the counter
    tb = 1.0; bow = Vector((0, ypos(tb, sheer(tb)), sheer(tb))); spr = bow + Vector((0, 7.5, 1.0))
    O.append(_link(rope([tuple(bow - Vector((0, 2.0, 0.1))), tuple(spr)], 0.15, Y['spar']), coll))
    O.append(_link(rope(sag(tuple(masts[0][1]), tuple(spr), dz=0.3), 0.035, Y['rope']), coll))
    O.append(_link(rope(sag(tuple(masts[0][0].lerp(masts[0][1], 0.75)), tuple(bow + Vector((0, 3.5, 0.5))), dz=0.3), 0.03, Y['rope']), coll))
    O.append(_link(rope(sag(tuple(masts[0][1]), tuple(masts[1][1]), dz=0.4), 0.03, Y['rope']), coll))
    O.append(_link(rope(sag(tuple(masts[1][1]), (0, ypos(0, sheer(0)) + 0.3, sheer(0) + 0.6), dz=0.4), 0.03, Y['rope']), coll))
    O.append(_link(rope([tuple(spr), tuple(bow + Vector((0, 1.5, -2.2)))], 0.03, Y['iron']), coll))                # bobstay
    # gold scroll at the clipper bow (a curl, no figure, no letters)
    sc = [tuple(bow + Vector((sg * 0.0, -1.4 + 0.25 * k, -0.6 - 0.25 * math.sin(k / 2)))) for k in range(10) for sg in (0,)]
    for sg in (-1, 1):
        pts = [(sg * (half_breadth(0.96 - 0.012 * k) + 0.02), ypos(0.96 - 0.012 * k, sheer(0.96) - 0.5), sheer(0.96) - 0.5 - 0.35 * math.sin(k / 3)) for k in range(12)]
        O.append(_link(rope(pts, 0.05, Y['gold']), coll))
    # anchors at the bow (stock + shank + arms)
    for sg in (-1, 1):
        t = 0.9; p = Vector((sg * (half_breadth(t) + 0.08), ypos(t, sheer(t) - 0.8), sheer(t) - 0.8))
        O.append(_add('cylinder', Y['iron'], coll, vertices=8, radius=0.07, depth=1.4, location=tuple(p)))
        O.append(_add('cylinder', Y['iron'], coll, vertices=8, radius=0.05, depth=1.1, location=tuple(p + Vector((0, 0, 0.6))), rotation=(0, 0, 0)))
        O.append(_add('torus', Y['iron'], coll, major_radius=0.4, minor_radius=0.06, location=tuple(p - Vector((0, 0, 0.6))), rotation=(0, math.pi / 2, 0)))
    # ship's boats on curved davits, both sides aft of the funnel
    for sg in (-1, 1):
        for by in (-4.0,):
            t = (by + LEN / 2) / LEN; B = half_breadth(t); z = sheer(t)
            bt = _add('uv_sphere', Y['boat'], coll, radius=1.0, location=(sg * (B + 0.4), by, z + 1.6), segments=20, ring_count=10); bt.scale = (0.55, 2.4, 0.42); O.append(bt)
            for d in (-1.8, 1.8):
                O.append(_link(rope([(sg * (B - 0.1), by + d, z + 0.5), (sg * (B - 0.1), by + d, z + 2.6), (sg * (B + 0.4), by + d, z + 2.9)], 0.06, Y['white']), coll))
                O.append(_link(rope([(sg * (B + 0.4), by + d, z + 2.9), (sg * (B + 0.4), by + d * 0.9, z + 1.9)], 0.015, Y['rope']), coll))
    # lifebuoys on the rails, ensign staff (bare), stern lamp
    for sg in (-1, 1):
        for y in (3.4, -12.5):
            t = (y + LEN / 2) / LEN
            O.append(_add('torus', Y['buoy'], coll, major_radius=0.34, minor_radius=0.1, location=(sg * (half_breadth(t) + 0.08), y, sheer(t) + 0.3), rotation=(0, math.pi / 2, 0)))
    st = Vector((0, ypos(0.02, sheer(0.02)) + 0.4, sheer(0.02)))
    O.append(_link(rope([tuple(st), tuple(st + Vector((0, -0.8, 3.2)))], 0.05, Y['spar']), coll))
    O.append(_add('cylinder', Y['window'], coll, vertices=10, radius=0.12, depth=0.25, location=tuple(st + Vector((0, 0.3, 1.0)))))
    if lit:
        for y in (-3.0, 5.2):
            bpy.ops.object.light_add(type='POINT', location=(0, y, deck_z(y) + 1.0)); L = bpy.context.object; L.data.energy = 300; L.data.color = (1, 0.75, 0.4); O.append(_link(L, coll))
    if smoke:                                                                       # black smoke rolling back off the funnel
        import random; rnd = random.Random(7)
        greys = [flat('y_smoke%d' % i, (g, g, g * 1.08), 0.95) for i, g in enumerate((0.05, 0.12, 0.22, 0.35))]
        for k in range(26):                                                            # billowing, loosening and greying as it drifts back
            f = k / 25; r = 0.7 + 2.4 * f * rnd.uniform(0.7, 1.2)
            c = (rnd.uniform(-0.8, 0.8) * (0.3 + 2 * f) + 1.2 * f, fy - 1.2 - 15 * f + rnd.uniform(-0.6, 0.6), fz + 8.0 + 4.0 * f + rnd.uniform(-0.8, 0.8) * (0.3 + f))
            o = _add('ico_sphere', greys[min(3, int(f * 4))], coll, subdivisions=2, radius=r, location=c)
            o.scale = (rnd.uniform(0.8, 1.2), rnd.uniform(0.9, 1.4), rnd.uniform(0.7, 1.0)); O.append(o)
    if sink:
        for k in range(16):
            O.append(_add('ico_sphere', Y['foam'], coll, subdivisions=2, radius=0.6 + 0.3 * (k % 3), location=(2.6 * math.cos(k * 1.7), -12 + 1.6 * k, 0.4 + 0.3 * math.sin(k))))
    return O

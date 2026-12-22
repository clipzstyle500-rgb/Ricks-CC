"""Richer set dressing for the oil Short (our own designs, no letters or logos):
lighthouse on cliffs for the storm, Victorian park around the pond, lifeboat-house interior, lifeboat detail parts."""
import bpy, math
from mathutils import Vector
from ship3d import flat, ramp_mat, rope, sag


def _link(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o); return o


def _add(prim, mat, coll, **kw):
    getattr(bpy.ops.mesh, 'primitive_%s_add' % prim)(**kw); o = bpy.context.object; o.data.materials.append(mat); return _link(o, coll)


_M = {}
def m(name):
    try: ok = bool(_M) and _M['cliff'].name in bpy.data.materials
    except ReferenceError: ok = False
    if not ok:
        _M.clear(); _M.update(
            cliff=flat('s_cliff', (0.16, 0.17, 0.24), 0.9), cliff_day=flat('s_cliffd', (0.45, 0.42, 0.38), 0.9), turf=flat('s_turf', (0.12, 0.3, 0.12), 0.9),
            tower=ramp_mat('s_tower', 'Object', 'Z', [(0.0, (0.95, 0.94, 0.9)), (0.5, (0.8, 0.08, 0.06))], scale=0.12, rough=0.5),
            lamp=flat('s_lamp', (1.0, 0.92, 0.6), 0.2, emit=25.0), beam=flat('s_beam', (0.9, 0.9, 0.75), 0.2, emit=0.35), black=flat('s_black', (0.04, 0.04, 0.05), 0.4),
            gravel=flat('s_gravel', (0.34, 0.29, 0.22), 0.9), bench=flat('s_bench', (0.42, 0.24, 0.1), 0.6), iron=flat('s_iron', (0.08, 0.1, 0.09), 0.4, metal=0.5),
            glass=flat('s_glass', (1.0, 0.95, 0.8), 0.2, emit=0.6), flower_r=flat('s_fr', (0.9, 0.15, 0.2), 0.7, emit=0.25), flower_y=flat('s_fy', (1.0, 0.82, 0.15), 0.7, emit=0.25),
            flower_w=flat('s_fw', (0.97, 0.95, 0.9), 0.7, emit=0.25), hedge=flat('s_hedge', (0.1, 0.38, 0.12), 0.85), duck=flat('s_duck', (0.95, 0.94, 0.88), 0.6),
            beak=flat('s_beak', (1.0, 0.6, 0.1), 0.5), brick=ramp_mat('s_brick', 'Object', 'Z', [(0.0, (0.62, 0.3, 0.2)), (0.9, (0.45, 0.2, 0.14))], scale=3.0, rough=0.8),
            roofs=flat('s_roof', (0.3, 0.32, 0.4), 0.7), win=flat('s_win', (0.55, 0.75, 0.9), 0.1), plank=ramp_mat('s_plank', 'Object', 'X', [(0.0, (0.6, 0.4, 0.22)), (0.95, (0.3, 0.18, 0.08))], scale=3.0, noise=0.25, rough=0.7),
            beam_w=flat('s_beamw', (0.35, 0.2, 0.1), 0.7), rope=flat('s_rope', (0.6, 0.48, 0.3), 0.9), white=flat('s_white', (0.95, 0.94, 0.9), 0.5),
            red=flat('s_red', (0.78, 0.1, 0.06), 0.5), oar=flat('s_oar', (0.82, 0.64, 0.38), 0.5), sun=flat('s_sunlight', (1.0, 0.9, 0.7), 0.3, emit=0.35),
            cork=flat('s_cork', (0.8, 0.6, 0.35), 0.8), wheel=flat('s_wheel', (0.25, 0.25, 0.3), 0.6), lantern=flat('s_lant', (1.0, 0.75, 0.35), 0.3, emit=8.0))
    return _M[name]


# ------------------------------------------------------------------ storm coast
def lighthouse_coast(coll, at=(-70, 170, 0), scale=1.0, day=False):
    """Dark cliffs with a red-and-white lighthouse throwing a beam (Ricks' storm has a lighthouse on the skyline)."""
    X = Vector(at); c = m('cliff_day' if day else 'cliff')
    for dx, dy, r, h in ((0, 0, 22, 18), (30, 10, 18, 12), (-28, 6, 20, 14), (55, 20, 16, 9), (-55, 14, 18, 10)):
        o = _add('cone', c, coll, vertices=7, radius1=r * scale, radius2=r * 0.55 * scale, depth=h * scale, location=tuple(X + Vector((dx, dy, h / 2 - 2)) * 1))
        o.rotation_euler.z = dx * 0.1
        _add('cylinder', m('turf'), coll, vertices=7, radius=r * 0.56 * scale, depth=0.8, location=tuple(X + Vector((dx, dy, h - 1.6))))
    top = X + Vector((0, 0, 16.5)); H = 16 * scale
    _add('cone', m('tower'), coll, vertices=24, radius1=2.6 * scale, radius2=1.7 * scale, depth=H, location=tuple(top + Vector((0, 0, H / 2))))
    _add('cylinder', m('black'), coll, vertices=24, radius=2.3 * scale, depth=0.4, location=tuple(top + Vector((0, 0, H + 0.2))))
    _add('cylinder', m('lamp'), coll, vertices=16, radius=1.3 * scale, depth=1.8, location=tuple(top + Vector((0, 0, H + 1.3))))
    _add('cone', m('black'), coll, vertices=16, radius1=1.7 * scale, depth=1.4, location=tuple(top + Vector((0, 0, H + 2.9))))
    _add('cylinder', m('white'), coll, vertices=12, radius=3.2 * scale, depth=3, location=tuple(top + Vector((4.5, 2, 1.5))))      # keeper's cottage
    if not day:
        b = _add('cone', m('beam'), coll, vertices=24, radius1=0.3, radius2=5 * scale, depth=60 * scale, location=tuple(top + Vector((24, -26, H + 1.3))),
                 rotation=(math.radians(90), 0, math.radians(-133)))
        b.visible_shadow = False
        bpy.ops.object.light_add(type='POINT', location=tuple(top + Vector((0, 0, H + 1.3)))); L = bpy.context.object; L.data.energy = 60000; L.data.color = (1, 0.9, 0.6); _link(L, coll)


# ------------------------------------------------------------------ lifeboat detail
def lifeboat_detail(coll, half_breadth, L=7.0, top=0.9):
    """Grab-line rope loops along both sides, a red sheer band, rudder and tiller, stem and stern posts, cork life-belts on the thwarts."""
    objs = []
    for sg in (-1, 1):
        pts = []
        for k in range(29):
            y = -L / 2 * 0.9 + L * 0.9 * k / 28; w = half_breadth(y) + 0.03; z = top - 0.28 - 0.12 * abs(math.sin(k * math.pi / 2))
            pts.append((sg * w, y, z))
        objs.append(_link(rope(pts, 0.018, m('rope')), coll))
        band = [(sg * (half_breadth(y) + 0.005), y, top - 0.08) for y in [-L / 2 * 0.95 + L * 0.95 * k / 30 for k in range(31)]]
        objs.append(_link(rope(band, 0.045, m('red')), coll))
    for yy, sgn in ((L / 2, 1), (-L / 2, -1)):
        objs.append(_link(rope([(0, yy - sgn * 0.1, -0.5), (0, yy + sgn * 0.05, top + 0.35)], 0.07, m('oar')), coll))
    r = _add('cube', m('oar'), coll, size=1, location=(0, -L / 2 - 0.25, 0.1)); r.scale = (0.06, 0.5, 1.1); objs.append(r)
    objs.append(_link(rope([(0, -L / 2 - 0.2, 0.75), (0, -L / 2 + 1.0, 0.95)], 0.035, m('oar')), coll))
    for y in (-1.0, 1.4):
        objs.append(_add('torus', m('cork'), coll, major_radius=0.2, minor_radius=0.07, location=(0.35, y, 0.62)))
    return objs


def oar(coll, a, b):
    """An oar from the oarlock point a to the blade tip b, blade flattened at the end."""
    coll = bpy.data.collections.get('nolines', coll)                       # no ink lines on thin oars (they turn into black poles)
    a, b = Vector(a), Vector(b); objs = [_link(rope([tuple(a + (a - b).normalized() * 1.0), tuple(b)], 0.035, m('oar')), coll)]
    d = (b - a).normalized(); c = b - d * 0.4
    bl = _add('cube', m('oar'), coll, size=1, location=tuple(c)); bl.scale = (0.05, 0.85, 0.2)
    bl.rotation_euler = d.to_track_quat('Y', 'Z').to_euler(); objs.append(bl)
    return objs


# ------------------------------------------------------------------ park
def park(coll, cx=0.0, cy=12.0, R=10.0):
    """Victorian park around a round pond: gravel ring path, iron benches, gas lamps, flower beds, hedges, ducks, a row of houses beyond."""
    C = Vector((cx, cy, 0))
    _add('torus', m('gravel'), coll, major_radius=R + 2.2, minor_radius=1.6, location=(cx, cy, -1.52)).scale.z = 1.0
    for k in range(10):
        a = k / 10 * 2 * math.pi + 0.2; p = C + Vector((math.cos(a), math.sin(a), 0)) * (R + 4.2)
        if k % 2 == 0:                                                                        # bench facing the pond
            b = _add('cube', m('bench'), coll, size=1, location=tuple(p + Vector((0, 0, 0.45)))); b.scale = (1.8, 0.45, 0.08); b.rotation_euler.z = a + math.pi / 2
            bb = _add('cube', m('bench'), coll, size=1, location=tuple(p + (p - C).normalized() * 0.25 + Vector((0, 0, 0.8)))); bb.scale = (1.8, 0.06, 0.4); bb.rotation_euler.z = a + math.pi / 2
            for s in (-0.8, 0.8):
                q = p + Vector((-math.sin(a), math.cos(a), 0)) * s
                _add('cube', m('iron'), coll, size=1, location=tuple(q + Vector((0, 0, 0.22)))).scale = (0.06, 0.45, 0.44)
        else:                                                                                 # gas lamp
            _add('cylinder', m('iron'), coll, vertices=10, radius=0.07, depth=3.2, location=tuple(p + Vector((0, 0, 1.6))))
            _add('cylinder', m('iron'), coll, vertices=10, radius=0.18, depth=0.2, location=tuple(p + Vector((0, 0, 0.1))))
            _add('cylinder', m('glass'), coll, vertices=6, radius=0.22, depth=0.45, location=tuple(p + Vector((0, 0, 3.4))))
            _add('cone', m('iron'), coll, vertices=6, radius1=0.3, depth=0.25, location=tuple(p + Vector((0, 0, 3.75))))
    for k in range(14):                                                                       # flower beds and clipped hedges outside the path
        a = k / 14 * 2 * math.pi; p = C + Vector((math.cos(a), math.sin(a), 0)) * (R + 7.5)
        for j in (-1, 0, 1):                                                                  # round leafy bushes, not boxes
            q = p + Vector((-math.sin(a), math.cos(a), 0)) * j * 1.05
            h = _add('ico_sphere', m('hedge'), coll, subdivisions=2, radius=0.62 + 0.08 * ((j + k) % 2), location=tuple(q + Vector((0, 0, 0.5)))); h.scale.z = 0.85
        for j in range(9):
            q = p + Vector((math.cos(a), math.sin(a), 0)) * -1.2 + Vector((-math.sin(a), math.cos(a), 0)) * (j - 4) * 0.35
            _add('ico_sphere', (m('flower_r'), m('flower_y'), m('flower_w'))[(j + k) % 3], coll, subdivisions=2, radius=0.2, location=tuple(q + Vector((0, 0, 0.2))))
    for k, (dx, dy, rz) in enumerate(((-3, 2, 0.4), (-2.2, 2.8, 0.9), (3.5, 5, 2.3), (4.2, 4.2, 2.0))):  # ducks
        p = C + Vector((dx, dy, 0.1))
        b = _add('uv_sphere', m('duck'), coll, radius=0.22, location=tuple(p + Vector((0, 0, 0.1))), segments=12, ring_count=8); b.scale = (0.8, 1.2, 0.7)
        _add('uv_sphere', m('duck'), coll, radius=0.11, location=tuple(p + Vector((0, 0.22, 0.32))), segments=10, ring_count=6)
        _add('cone', m('beak'), coll, vertices=8, radius1=0.04, depth=0.12, location=tuple(p + Vector((0, 0.35, 0.31))), rotation=(math.radians(-90), 0, 0))
    for k in range(9):                                                                        # row of brick houses beyond the trees
        x = cx - 40 + k * 10; y = cy + 42; h = 9 + 2 * (k % 3)
        b = _add('cube', m('brick'), coll, size=1, location=(x, y, h / 2)); b.scale = (9.6, 8, h)
        r = _add('cone', m('roofs'), coll, vertices=4, radius1=7.2, depth=4, location=(x, y, h + 2), rotation=(0, 0, math.pi / 4)); r.scale = (1.0, 0.8, 1)
        for wx in (-2.5, 0, 2.5):
            for wz in (h * 0.35, h * 0.7):
                w = _add('cube', m('win'), coll, size=1, location=(x + wx, y - 4.02, wz)); w.scale = (1.0, 0.05, 1.5)
        _add('cube', m('brick'), coll, size=1, location=(x + 3, y, h + 3.2)).scale = (0.8, 0.8, 2.0)


# ------------------------------------------------------------------ lifeboat house
def boathouse(coll):
    """Inside a lifeboat house: plank walls and floor, big open doors with daylight, roof trusses, lifeboat on its carriage,
    oars on a rack, coiled ropes, cork life-belts and lanterns on hooks."""
    f = _add('plane', m('plank'), coll, size=1, location=(0, 4, 0)); f.scale = (16, 22, 1)
    for x in (-8, 8):
        w = _add('cube', m('plank'), coll, size=1, location=(x, 4, 3.5)); w.scale = (0.2, 22, 7); w.rotation_euler.z = 0
    back = _add('cube', m('plank'), coll, size=1, location=(0, 15, 3.5)); back.scale = (16, 0.2, 7)
    for y in (-2, 3, 8, 13):                                                                   # roof trusses
        _add('cube', m('beam_w'), coll, size=1, location=(0, y, 6.4)).scale = (16, 0.3, 0.3)
        for s in (-1, 1):
            t = _add('cube', m('beam_w'), coll, size=1, location=(s * 4, y, 7.6)); t.scale = (8.6, 0.28, 0.28); t.rotation_euler.y = s * math.radians(-17)
        _add('cube', m('beam_w'), coll, size=1, location=(0, y, 7.7)).scale = (0.25, 0.25, 2.6)
    for s in (-1, 1):                                                                           # sloping roof
        r = _add('cube', m('plank'), coll, size=1, location=(s * 4, 4, 8.8)); r.scale = (8.8, 22, 0.15); r.rotation_euler.y = s * math.radians(-17)
    # boat carriage: two big wheels + frame
    for s in (-1, 1):
        _add('cylinder', m('wheel'), coll, vertices=24, radius=0.9, depth=0.15, location=(s * 1.4, 9, 0.9), rotation=(0, math.pi / 2, 0))
    _add('cube', m('beam_w'), coll, size=1, location=(0, 9, 1.0)).scale = (2.6, 6.5, 0.2)
    # oar rack along the right wall
    for k in range(8):
        oar(coll, (7.6, 1.0 + 0.45 * k, 0.4), (7.6, 1.0 + 0.45 * k + 0.25, 4.0))
    _add('cube', m('beam_w'), coll, size=1, location=(7.75, 2.6, 2.2)).scale = (0.15, 4.2, 0.15)
    # coiled ropes, cork belts and lanterns on the left wall
    for k in range(3):
        for j in range(4): _add('torus', m('rope'), coll, major_radius=0.45 - 0.05 * j, minor_radius=0.06, location=(-7.4, 2 + 1.6 * k, 0.07 + 0.11 * j))
    for k in range(4):
        _add('torus', m('cork'), coll, major_radius=0.34, minor_radius=0.1, location=(-7.85, 0.5 + 1.2 * k, 2.8), rotation=(0, math.pi / 2, 0))
    for y in (1.0, 9.0):
        _add('cylinder', m('lantern'), coll, vertices=10, radius=0.14, depth=0.3, location=(-7.6, y, 3.8))
        bpy.ops.object.light_add(type='POINT', location=(-7.3, y, 3.8)); L = bpy.context.object; L.data.energy = 120; L.data.color = (1, 0.75, 0.4); _link(L, coll)
    # daylight through the big doors behind the camera side: bright doorway glow + sun patch on the floor
    pass

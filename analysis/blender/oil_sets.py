"""Richer set dressing for the oil Short (our own designs, no letters or logos):
lighthouse on cliffs for the storm, Victorian park around the pond, lifeboat-house interior, lifeboat detail parts."""
import bpy, math
from mathutils import Vector
from ship3d import flat, ramp_mat, rope, sag


def brick_mat(name, c1, c2, mortar, scale):
    """Real brick wall: Blender brick pattern in world space (bricks ~0.25 x 0.08 m * 1/scale), mortar lines with depth (bump), colour variation."""
    from ship3d import nodes_mat
    m_, nt, P = nodes_mat(name); P.inputs['Roughness'].default_value = 0.85
    tc = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
    mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); nt.links.new(tc.outputs['Position'], mp.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(mp.outputs[0], b.inputs['Vector'])
    b.inputs['Color1'].default_value = (*c1, 1); b.inputs['Color2'].default_value = (*c2, 1); b.inputs['Mortar'].default_value = (*mortar, 1)
    b.inputs['Scale'].default_value = scale; b.inputs['Mortar Size'].default_value = 0.025; b.inputs['Brick Width'].default_value = 0.5; b.inputs['Row Height'].default_value = 0.2
    b.offset = 0.5; b.squash = 1.0
    b.inputs['Bias'].default_value = 0.0; b.inputs['Mortar Smooth'].default_value = 0.25
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nt.links.new(mp.outputs[0], nz.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 0.35
    nt.links.new(b.outputs['Color'], mx.inputs[6]); nt.links.new(nz.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], P.inputs['Base Color'])
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1.0; nt.links.new(b.outputs['Fac'], bu.inputs['Height'])
    bu.invert = True; nt.links.new(bu.outputs['Normal'], P.inputs['Normal'])
    return m_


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
            beak=flat('s_beak', (1.0, 0.6, 0.1), 0.5), brick=brick_mat('s_brick', (0.6, 0.3, 0.2), (0.42, 0.2, 0.13), (0.72, 0.68, 0.62), 2.4), trim=flat('s_trim', (0.9, 0.88, 0.82), 0.6), slate=brick_mat('s_slate', (0.3, 0.32, 0.4), (0.22, 0.24, 0.3), (0.15, 0.15, 0.18), 0.9), door=flat('s_door', (0.12, 0.22, 0.18), 0.4), ash_cream=brick_mat('s_ashc', (0.86, 0.78, 0.6), (0.74, 0.66, 0.5), (0.55, 0.5, 0.42), 0.9), ash_grey=brick_mat('s_ashg', (0.66, 0.66, 0.64), (0.52, 0.52, 0.52), (0.38, 0.38, 0.38), 0.9), plinth=flat('s_plinth', (0.4, 0.38, 0.36), 0.8), glass_d=flat('s_glassd', (0.08, 0.12, 0.18), 0.05), pot=flat('s_pot', (0.75, 0.38, 0.2), 0.7),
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
    for k in range(7):                                                                        # terrace of detailed 3D houses beyond the trees
        house(coll, cx - 36 + k * 12, cy + 42, 11.6, 10 + 2 * (k % 3), k)


def _wedge(coll, mat, x, y, z, w, d, h):
    """Gable roof prism (ridge along x)."""
    import bmesh
    bm = bmesh.new(); V = [bm.verts.new(v) for v in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (-w / 2, 0, h), (w / 2, 0, h))]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)): bm.faces.new([V[i] for i in f])
    me = bpy.data.meshes.new('roof'); bm.to_mesh(me); o = bpy.data.objects.new('roof', me); o.location = (x, y, z); me.materials.append(mat); coll.objects.link(o); return o


def house(coll, x, y, w, h, k):
    """Victorian terrace house: stone-block front, plinth, bay window, deep sash windows with frames, stone door case and steps,
    cornice, slate gable roof with dormer, chimney stacks with pots. No signs or letters."""
    wall = (m('ash_cream'), m('ash_grey'), m('brick'))[k % 3]; d = 8.0; fy = y - d / 2
    _add('cube', wall, coll, size=1, location=(x, y, h / 2)).scale = (w, d, h)
    _add('cube', m('plinth'), coll, size=1, location=(x, fy - 0.08, 0.45)).scale = (w + 0.05, 0.3, 0.9)
    _add('cube', m('trim'), coll, size=1, location=(x, fy - 0.25, h - 0.25)).scale = (w + 0.4, 0.6, 0.5)                 # cornice
    _add('cube', m('trim'), coll, size=1, location=(x, fy - 0.12, h * 0.5)).scale = (w + 0.1, 0.3, 0.22)                 # string course
    def window(wx, wz, ww=1.2, wh=1.9, fy_=fy):
        _add('cube', m('glass_d'), coll, size=1, location=(wx, fy_ + 0.12, wz)).scale = (ww, 0.3, wh)                    # recessed dark glass
        for sx, sz, dx, dz in ((ww + 0.2, 0.12, 0, wh / 2), (ww + 0.2, 0.12, 0, -wh / 2), (0.12, wh, ww / 2, 0), (0.12, wh, -ww / 2, 0), (ww, 0.08, 0, 0.1), (0.07, wh, 0, 0)):
            _add('cube', m('trim'), coll, size=1, location=(wx + dx, fy_ - 0.02, wz + dz)).scale = (sx, 0.12, sz)
        _add('cube', m('trim'), coll, size=1, location=(wx, fy_ - 0.18, wz - wh / 2 - 0.12)).scale = (ww + 0.5, 0.4, 0.16)   # sill
        _add('cube', m('plinth'), coll, size=1, location=(wx, fy_ - 0.08, wz + wh / 2 + 0.25)).scale = (ww + 0.4, 0.2, 0.35)  # lintel
    side = -1 if k % 2 else 1
    bx = x + side * w * 0.22; bw = 3.4; bd = 1.2; bh = h * 0.5 - 0.2                                                    # bay window block
    _add('cube', wall, coll, size=1, location=(bx, fy - bd / 2, bh / 2)).scale = (bw, bd, bh)
    _add('cube', m('trim'), coll, size=1, location=(bx, fy - bd / 2 - 0.05, bh + 0.1)).scale = (bw + 0.3, bd + 0.3, 0.25)
    for dx in (-1.05, 0.0, 1.05): window(bx + dx, bh * 0.55, 0.8, 1.9, fy - bd)
    dx_ = x - side * w * 0.25                                                                                        # door case + steps
    _add('cube', m('door'), coll, size=1, location=(dx_, fy + 0.05, 1.6)).scale = (1.3, 0.3, 2.6)
    for sx, sz, ddx, dz in ((0.35, 3.0, 0.8, 1.6), (0.35, 3.0, -0.8, 1.6), (2.1, 0.4, 0, 3.2)):
        _add('cube', m('trim'), coll, size=1, location=(dx_ + ddx, fy - 0.15, dz)).scale = (sx, 0.35, sz)
    for j in range(3): _add('cube', m('plinth'), coll, size=1, location=(dx_, fy - 0.35 - 0.35 * j, 0.15 + 0.1 * (2 - j))).scale = (2.0, 0.35 + 0.0, 0.3 + 0.2 * (2 - j))
    for wx in (x - w * 0.3, x, x + w * 0.3): window(wx, h * 0.72, 1.2, 2.0)
    _wedge(coll, m('slate'), x, y, h, w + 0.3, d + 0.6, 3.6)
    _add('cube', wall, coll, size=1, location=(x, fy + 1.0, h + 1.0)).scale = (1.8, 1.4, 2.0)                           # dormer
    _add('cube', m('glass_d'), coll, size=1, location=(x, fy + 0.3, h + 1.0)).scale = (1.0, 0.1, 1.2)
    _wedge(coll, m('slate'), x, fy + 1.0, h + 2.0, 2.1, 1.8, 0.8).rotation_euler.z = math.pi / 2
    for cxx in (x - w / 2 + 0.4, x + w / 2 - 0.4):                                                                   # chimney stacks with pots
        _add('cube', m('brick'), coll, size=1, location=(cxx, y, h + 3.2)).scale = (0.9, 2.2, 2.4)
        _add('cube', m('trim'), coll, size=1, location=(cxx, y, h + 4.45)).scale = (1.1, 2.4, 0.15)
        for py_ in (-0.6, 0.0, 0.6): _add('cylinder', m('pot'), coll, vertices=10, radius=0.16, depth=0.6, location=(cxx, y + py_, h + 4.8))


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

"""Animated oil-bag lifeboat Short: every shot of shot_list_v3 rendered as a moving 3D shot (no slideshow).
Camera travels inside each shot (push, pull, crane, truck, orbit, whip, roll, shake), the sea moves, boats rock,
rowers swap poses, the knife stabs, drops fall, the slick spreads. Frames go to one folder with global numbers.
    python oil_video.py OUTDIR [shot ...] [--fps 15] [--res 540x960] [--samples 4]
"""
import bpy, math, os, sys, csv, random
from mathutils import Vector, Quaternion, Euler, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oil3d as O
import oil_anim as OA
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CSV = os.path.join(HERE, '..', 'rio_clips', 'oil_scene', 'shot_list_v3.csv')
TIMES = {int(r['shot']): (float(r['start_s']), float(r['end_s'])) for r in csv.DictReader(open(CSV))}
TIMES[33] = (TIMES[33][0], 60.06)

# shot: builder, base-camera override (loc, tgt, lens) or None, camera moves, extras, flash times (0..1 of the shot)
R = math.radians
SPEC = {
    1:  ('01_hook', None, [('pull', 0.9)], [], [0.0]),
    2:  ('01_hook', ((0.95, -1.35, 1.55), (0.42, -0.1, 1.3), 34), [('push', 0.35)], ['knife'], []),
    3:  ('03_tie_bag', None, [('crane', 1.6)], ['row'], []),
    4:  ('04_wreck', None, [('push', 7.0)], [], []),
    5:  ('04_wreck', ((-3.5, 21.0, 2.0), (0.0, 30.0, 3.6), 30), [('push', 2.0)], ['surge'], [0.25]),
    6:  ('06_captain', None, [('push', 1.3)], [], []),
    7:  ('06_captain', ((-0.45, -3.75, 1.72), (0.0, -2.4, 1.6), 34), [('roll', -14, 6), ('push', 0.25)], [], [0.1]),
    8:  ('03_tie_bag', ((-2.8, 3.2, 2.3), (0.5, 2.1, 0.9), 26), [('truck', 1.6)], ['row'], []),
    9:  ('09_yacht', None, [('truck', 3.0), ('push', 1.2)], ['charge'], []),
    10: ('09_yacht', None, [('aim', 'yacht_laugh'), ('zoom', 40, 95), ('push', 1.0)], [], []),
    11: ('09_yacht', None, [('aim', 'yacht_laugh'), ('zoom', 120, 140), ('tilt', 0.2)], [], []),
    12: ('09_yacht', None, [('pull', 3.0)], ['charge2'], []),
    13: ('13_yacht_spins', None, [('aim', 'yacht_wave'), ('zoom', 45, 62), ('whip', 20), ('roll', 5, -3)], ['spin', 'nomoon', 'nofoam', 'lift:yacht_wave:0.7:1.6'], [0.5]),
    14: ('13_yacht_spins', None, [('aim', 'yacht_wave'), ('zoom', 40, 58), ('push', 2.0)], ['sink', 'nomoon', 'nofoam', 'lift:yacht_wave:0.7:1.6'], []),
    15: ('06_captain', ((1.7, -1.6, 1.75), (0.4, 0.4, 1.5), 30), [('push', 0.6)], [], []),
    16: ('13_yacht_spins', None, [('aim', 'yacht_wave'), ('zoom', 110, 130), ('push', 1.0)], ['sink2', 'nomoon', 'nofoam', 'lift:yacht_wave:0.7:1.6'], [0.6]),
    17: ('28_row_trail', None, [('orbit', 50)], ['row'], []),
    18: ('16_big_wave', ((-1.2, -7.0, 0.9), (0.0, 4.0, 4.0), 20), [('push', 2.0), ('roll', -4, 4)], ['wave'], []),
    19: ('16_big_wave', ((2.3, -3.8, 1.6), (0.0, -0.6, 1.25), 28), [('push', 0.8), ('roll', 0, 9)], ['wave2'], [0.7]),
    20: ('01_hook', ((1.7, -1.7, 1.45), (0.35, -0.1, 1.1), 30), [('push', 0.25)], ['drip', 'dimlane'], []),
    21: ('19_silver_trail', ((-3.5, -9.0, 2.2), (0.0, -2.0, 0.0), 24), [('orbit', -35), ('push', 2.0)], ['row'], []),
    22: ('19_silver_trail', None, [('crane', 5.0), ('pull', 2.0)], ['row'], []),
    23: ('20_locker_day', None, [('push', 0.6)], [], []),
    24: ('22_pond_spoon', None, [('push_late', 0.45)], ['drops'], []),
    25: ('23_pond_wide', ((-8.0, -1.0, 2.2), (-1.0, 10.0, 0.0), 28), [('crane', 9.0)], ['slick:0.2:0.7'], []),
    26: ('23_pond_wide', ((0.0, -15.0, 25.0), (0.0, 11.0, 0.0), 30), [('pull', 12.0), ('orbit', 20)], ['slick:0.7:0.86'], []),
    27: ('23_pond_wide', ((-13.0, 3.0, 1.8), (0.0, 12.0, 0.2), 30), [('truck', -5.0)], ['slick:0.86:0.86'], []),
    28: ('28_row_trail', ((10.0, 0.5, 0.7), (0.0, 0.5, 0.8), 26), [('truck', 2.0)], ['row', 'dimlane'], []),
    29: ('28_row_trail', None, [('push', 0.6)], ['row', 'carry', 'dimlane'], []),
    30: ('28_row_trail', ((2.4, -5.5, 0.9), (0.0, 1.0, 1.1), 22), [('bob', 0.3)], ['row', 'carry', 'dimlane'], []),
    31: ('29_rescue', None, [('push', 1.0)], [], []),
    32: ('33_end', ((-1.0, -5.2, 1.6), (-0.35, -3.5, 1.45), 34), [('whip', 40)], ['swapc:rio_calm:rio_ear', 'cliprope:9'], []),
    33: ('33_end', None, [('push', 0.7)], ['cliprope:9'], []),
}
# character animation (main chat method): what each card does, who speaks a quoted line, head turns (card, at, look a -> b)
ACT = {'rower_row': 'row', 'rower_row2': 'row', 'rower_scared': 'scared', 'rower_cheer': 'cheer', 'fisher1': 'wave', 'fisher2': 'wave',
       'fisher3': 'wave', 'yacht_wave': 'wave', 'yacht_laugh': 'laugh', 'skipper_shout': 'shout', 'rio_knife': 'stab', 'rio_pull': 'pull',
       'rio_point': 'point', 'yacht_ask': 'point', 'rio_tie': 'pull'}
SPEAK = {7: 'skipper_shout', 11: 'yacht_laugh', 6: 'skipper_shout'}        # quoted lines; elsewhere Rio narrates (lip-sync)
# every character's emotion per shot: [(fraction of shot, preset in oil_anim.EMO)]; swaps hide inside a blink
W_ = 'worried'
MOOD = {
    1: {'rio_knife': [(0, 'deadpan'), (0.6, 'smug')], 'rower_row': [(0, W_)], 'rower_row2': [(0, W_)]},
    2: {'rio_knife': [(0, 'focus')], 'rower_row': [(0, W_)], 'rower_row2': [(0, 'shock')]},
    3: {'rio_tie': [(0, 'focus')], 'rower_row': [(0, W_)], 'rower_row2': [(0, W_), (0.5, 'shock')]},
    4: {'fisher1': [(0, 'panic')], 'fisher2': [(0, 'terror')], 'fisher3': [(0, 'scared')]},
    5: {'fisher1': [(0, 'terror')], 'fisher2': [(0, 'panic')], 'fisher3': [(0, 'terror')]},
    6: {'skipper_shout': [(0, 'angry')], 'rio_calm': [(0, 'deadpan'), (0.6, 'bored')]},
    7: {'skipper_shout': [(0, 'panic'), (0.5, 'angry')], 'rio_calm': [(0, 'unimpressed')]},
    8: {'rio_tie': [(0, 'deadpan')], 'rower_row': [(0, W_), (0.5, 'shock')], 'rower_row2': [(0, 'shock')]},
    9: {'yacht_laugh': [(0, 'smug')], 'rio_calm': [(0, 'unimpressed')]},
    10: {'yacht_laugh': [(0, 'laugh')], 'rio_calm': [(0, 'unimpressed')]},
    11: {'yacht_laugh': [(0, 'smug')], 'rio_calm': [(0, 'unimpressed')]},
    12: {'yacht_laugh': [(0, 'laugh')], 'rio_calm': [(0, 'bored')]},
    13: {'yacht_wave': [(0, 'shock'), (0.4, 'panic')]},
    14: {'yacht_wave': [(0, 'terror')]},
    15: {'rio_calm': [(0, 'deadpan'), (0.55, 'unimpressed')], 'skipper_shout': [(0, 'shock')]},
    16: {'yacht_wave': [(0, 'panic')]},
    17: {'rio_calm': [(0, 'focus')], 'rower_row': [(0, W_)], 'rower_row2': [(0, 'scared')]},
    18: {'rio_calm': [(0, 'focus')], 'rower_scared': [(0, 'terror')]},
    19: {'rio_calm': [(0, 'deadpan')], 'rower_scared': [(0, 'panic'), (0.5, 'terror')]},
    20: {'rio_knife': [(0, 'deadpan')], 'rio_point': [(0, 'deadpan')], 'rower_row': [(0, W_)], 'rower_row2': [(0, W_)]},
    21: {'rio_tie': [(0, 'deadpan')], 'rower_row': [(0, W_)], 'rower_row2': [(0, W_)]},
    22: {'rio_tie': [(0, 'smug')], 'rower_row': [(0, 'shock')], 'rower_row2': [(0, 'shock')]},
    23: {'rio_point': [(0, 'explain')], 'rio_calm': [(0, 'explain')]},
    24: {'rio_spoon': [(0, 'explain'), (0.6, 'smug')]},
    25: {'rio_spoon': [(0, 'explain')]},
    26: {'rio_spoon': [(0, 'happy')]},
    27: {'rio_spoon': [(0, 'explain'), (0.5, 'smug')]},
    28: {'rio_calm': [(0, 'smug')], 'rower_row': [(0, 'shock')], 'rower_row2': [(0, 'shock'), (0.5, 'happy')]},
    29: {'rio_calm': [(0, 'smug')], 'rower_row': [(0, 'happy')], 'rower_row2': [(0, 'cheer')], 'rower_cheer': [(0, 'cheer')]},
    30: {'rio_calm': [(0, 'smug')], 'rower_row': [(0, 'relief'), (0.5, 'happy')], 'rower_row2': [(0, 'happy')]},
    31: {'rio_pull': [(0, 'strain'), (0.6, 'happy')], 'fisher2_swim': [(0, 'panic'), (0.6, 'relief')], 'fisher1': [(0, 'cheer')], 'rower_cheer': [(0, 'cheer')]},
    32: {'rio_calm': [(0, 'happy'), (0.4, 'shock')]},
    33: {'yacht_ask': [(0, 'plead')], 'rio_calm': [(0, 'deadpan'), (0.5, 'unimpressed')]},
}
TURN = {32: ('rio_calm', 0.4, 0.0, -0.5), 6: ('rio_calm', 0.55, 0.0, 0.45), 20: ('rio_calm', 0.5, 0.35, -0.2), 23: ('rio_calm', 0.5, 0.0, 0.4),
        33: ('rio_calm', 0.35, 0.0, -0.45), 15: ('rio_calm', 0.5, 0.4, 0.0), 1: ('rio_knife', 0.6, 0.0, 0.3), 24: ('rio_spoon', 0.6, 0.3, 0.0)}
FAST = {4, 5, 12, 13, 18, 25, 26, 32}             # Ricks fast travels: hard ease-out


def ease(t, fast=False):
    return 1 - (1 - t) ** 3 if fast else 0.5 - 0.5 * math.cos(math.pi * t)


def look(c, L, T, lens, roll):
    d = Vector(T) - Vector(L); c.location = L
    c.rotation_euler = (d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))).to_euler(); c.data.lens = lens


def cards():
    out = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.split('.png')[0] != o.data.materials[0].name:
            out.append(o)
    return out


def card_img(o, name):
    set_img(o, os.path.join(O.CARDS, name + '.png'))


def set_img(o, path):
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            old = n.image; n.image = bpy.data.images.load(path, check_existing=True)
            if old and old != n.image and old.users == 0: bpy.data.images.remove(old)


def cname(o):
    return o.data.materials[0].name.split('.png')[0]


def build(n):
    key, ov, moves, extras, flashes = SPEC[n]; fn, kind, ws = O.SHOTS[key]
    sc, M, nol, st = O.base(kind, ws); fx = fn(sc, M, nol, st); c = sc.camera; bpy.context.view_layer.update()
    # base camera from the still shot: location, target along its view, lens, roll 0
    L0 = Vector(c.location); fwd = c.matrix_world.to_quaternion() @ Vector((0, 0, -1)); foc = c.data.dof.focus_distance or 8.0
    T0 = L0 + fwd * foc; lens0 = c.data.lens
    up_ref = c.matrix_world.to_quaternion() @ Vector((1, 0, 0)); roll0 = 0.0
    q = fwd.to_track_quat('-Z', 'Y'); xr = q @ Vector((1, 0, 0)); roll0 = math.degrees(math.atan2(up_ref.cross(xr).dot(fwd), up_ref.dot(xr)))
    Ls, Ts, lenss, rolls = L0.copy(), T0.copy(), lens0, roll0                 # the set's own camera (base of other shots in this set)
    if ov: L0, T0, lens0 = Vector(ov[0]), Vector(ov[1]), ov[2]; roll0 = 0.0
    if c.data.dof.use_dof and ov: c.data.dof.focus_distance = (T0 - L0).length
    rigs = [o for o in bpy.data.objects if o.name.startswith(('lifeboat_rig', 'yacht_rig'))]
    rest = {r.name: (r.location.copy(), r.rotation_euler.copy(), r.matrix_world.copy()) for r in rigs}
    bind = []
    for o in cards():                                       # cards ride the nearest boat so they rock with it
        best = None
        for r in rigs:
            rad = 5.0 if r.name.startswith('lifeboat') else 22.0; dd = (Vector(o.location) - r.location).length
            if dd < rad and (best is None or dd < best[0]): best = (dd, r)
        bind.append((o, best[1] if best else None, (rest[best[1].name][2].inverted() @ Vector(o.location)) if best else Vector(o.location)))
    ocs = [m for o in bpy.data.objects for m in o.modifiers if m.type == 'OCEAN']
    st_ = dict(L0=L0, T0=T0, lens0=lens0, roll0=roll0, Ls=Ls, Ts=Ts, lenss=lenss, rolls=rolls, foc0=c.data.dof.focus_distance, rigs=rigs, rest=rest, bind=bind, ocs=ocs, fx=fx, kind=kind, M=M, nol=nol)
    for e in extras: setup_extra(e, st_)
    return sc, st_


def setup_extra(e, S):
    if e == 'knife':
        S['knife'] = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'iron' and abs(o.scale.z - 0.3) < 1e-3][0]
        S['knife0'] = S['knife'].location.copy()
    if e == 'drip':
        S['drop'] = O.add('uv_sphere', S['M']['oil'], S['nol'], radius=0.028, location=(0.45, -0.1, 1.05), segments=12, ring_count=8)
    if e == 'drops':
        S['drops'] = [(o, o.location.copy()) for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'oil']
        S['rips'] = [(o, o.scale.copy()) for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('rip')]
    if e.startswith('lift'):                                 # move a deck card up/toward the lens so the wheelhouse does not hide it
        _, nm, up, side = e.split(':')
        for i, (o, r, loc) in enumerate(S['bind']):
            if cname(o) == nm and r:
                W = S['rest'][r.name][2] @ loc; v = (S['L0'] - W); v.z = 0; W = W + v.normalized() * float(side) + Vector((0, 0, float(up)))
                S['bind'][i] = (o, r, S['rest'][r.name][2].inverted() @ W)
    if e == 'dimlane':                                       # low cameras: the mirror lane reflects the bright sky, tone it down
        for m in bpy.data.materials:
            if m.name.startswith('sea') and m.node_tree:
                for nd in m.node_tree.nodes:
                    if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Metallic'].default_value > 0.8:
                        nd.inputs['Emission Strength'].default_value = 0.08; nd.inputs['Base Color'].default_value = (0.3, 0.38, 0.6, 1); nd.inputs['Roughness'].default_value = 0.18
    if e.startswith('cliprope'):                             # ink lines are not hidden by the flat cards: drop ropes that pass near the lens
        lim = float(e.split(':')[1]); cam = S['L0']
        for o in bpy.data.objects:
            if o.type == 'CURVE' and o.name.startswith('rope'):
                pts = [o.matrix_world @ p.co.xyz for sp in o.data.splines for p in (list(sp.points) + list(sp.bezier_points))]
                for k in range(len(pts) - 1):
                    for j in range(11):
                        if ((pts[k].lerp(pts[k + 1], j / 10)) - cam).length < lim: o.hide_render = True
    if e == 'nomoon':
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'moon': o.hide_render = True
    if e == 'nofoam':
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('foam') and o.location.z < 10: o.hide_render = True
    if e.startswith('slick'):
        s = bpy.data.objects.get('slick')
        if s:
            em = bpy.data.objects.new('slick_c', None); bpy.context.collection.objects.link(em); em.location = (0, 9.7, 0.0)
            s.parent = em; s.matrix_parent_inverse = em.matrix_world.inverted(); S['slick'] = em
    if e in ('wave', 'wave2'):
        S['wall'] = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'wall'] + \
                    [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'foam' and o.location.z > 14]
        S['wall0'] = [o.location.copy() for o in S['wall']]


TF = 9          # USER_RULES: travels eased ~18 frames in + 18 out at 30 fps (9 + 9 here at 15 fps), switch at peak speed


def campose(S, n, t, tg):
    """Camera (L, T, lens, roll) of shot n at shot time t (0..1). Works for any shot built on the same set."""
    key, ov, moves, extras, flashes = SPEC[n]; fast = n in FAST
    if ov: L, T, lens, roll = Vector(ov[0]), Vector(ov[1]), ov[2], 0.0
    else: L, T, lens, roll = S['Ls'].copy(), S['Ts'].copy(), S['lenss'], S['rolls']
    d = (T - L).normalized(); rgt = d.cross(Vector((0, 0, 1))).normalized()
    e = ease(t, fast); push = 0.0
    for m in moves:
        if m[0] == 'push': L = L + d * m[1] * e; push += m[1] * e
        if m[0] == 'push_late': u = ease(max(0, (t - 0.35) / 0.65)); L = L + d * m[1] * u; push += m[1] * u
        if m[0] == 'pull': L = L + d * m[1] * (1 - e); push += m[1] * (1 - e)          # starts close, ends at base
        if m[0] == 'crane': L = L + Vector((0, 0, m[1] * e))
        if m[0] == 'truck': L = L + rgt * m[1] * (e - 0.5); T = T + rgt * m[1] * (e - 0.5) * 0.5
        if m[0] == 'orbit':
            a = math.radians(m[1]) * (e - 0.5); v = L - T; L = T + Matrix.Rotation(a, 3, 'Z') @ v
        if m[0] == 'spiral':
            a = math.radians(m[1]) * e; v = L - T; v = Matrix.Rotation(a, 3, 'Z') @ v; v.z -= m[2] * e; L = T + v
        if m[0] == 'tilt': T = T + Vector((0, 0, m[1] * (e - 0.5)))
        if m[0] == 'roll': roll += m[1] + (m[2] - m[1]) * e
        if m[0] == 'zoom': lens = m[1] + (m[2] - m[1]) * e
        if m[0] == 'whip':
            w = 1 - ease(min(1.0, t / 0.22), True); a = math.radians(m[1]) * w; v = T - L; T = L + Matrix.Rotation(a, 3, 'Z') @ v
        if m[0] == 'bob': L = L + Vector((0, 0, m[1] * math.sin(2 * math.pi * tg / 1.6)))
        if m[0] == 'aim':
            for o in cards():
                if cname(o).startswith(m[1]): T = Vector(o.location) + Vector((0, 0, o.dimensions.z * 0.78)); break
    return L, T, lens, roll, push                                           # USER_RULES: zero camera shake (old 'shake' moves ignored)


def same_set(a, b): return a in SPEC and b in SPEC and SPEC[a][0] == SPEC[b][0]


def frame(sc, S, n, t, tg, fps, k):
    key, ov, moves, extras, flashes = SPEC[n]; c = sc.camera; fast = n in FAST
    nf = max(1, round((TIMES[n][1] - TIMES[n][0]) * fps)); tf = min(TF, nf // 2)
    L, T, lens, roll, push = campose(S, n, t, tg)
    nb, w = None, 0.0
    if same_set(n, n + 1) and k >= nf - tf:                                    # ease out of this shot toward the next one's start
        u = (k - (nf - tf) + 1) / (tf + 1); nb, w = campose(S, n + 1, 0.0, tg), 0.5 * u * u
    elif same_set(n, n - 1) and k < tf:                                        # arrive from the previous shot's end at full speed
        u = (k + 1) / (tf + 1); nb, w = campose(S, n - 1, 1.0, tg), 0.5 * (1 - u) ** 2
    if nb:
        L, T = L.lerp(nb[0], w), T.lerp(nb[1], w); lens, roll = lens + (nb[2] - lens) * w, roll + (nb[3] - roll) * w
    if 'carry' in extras: off = Vector((0, 0.9 * tg - 0.9 * TIMES[n][0], 0)); L = L + off; T = T + off
    else: off = Vector((0, 0, 0))
    # sea and boats
    for oc in S['ocs']: oc.time = 5.0 + tg * 0.9
    for r in S['rigs']:
        l0, r0, _ = S['rest'][r.name]; big = r.name.startswith('yacht'); s = 0.45 if big else 1.0
        r.location = l0 + off + Vector((0, 0, (0.06 if big else 0.13) * math.sin(2 * math.pi * tg / 2.3)))
        r.rotation_euler = (r0.x + R(3.0 * s) * math.sin(2 * math.pi * tg / 2.7), r0.y + R(2.5 * s) * math.sin(2 * math.pi * tg / 3.3 + 1), r0.z)
        if big and 'spin' in extras: r.rotation_euler.z = r0.z - R(28) * (1 - ease(t, True)); r.rotation_euler.y += R(10) * ease(t)
        if big and 'charge' in extras: r.location = r.location + (Vector((0.0, -5.0, 0)) * ease(t))
        if big and 'charge2' in extras: r.location = r.location + (Vector((-1.5, -9.0, 0)) * ease(t, True))
        if big and 'sink' in extras: r.location.z -= 0.5 * t; r.rotation_euler.x += R(4) * t
        if big and 'sink2' in extras: r.location.z -= 0.5 + 0.4 * t; r.rotation_euler.x += R(4)
    bpy.context.view_layer.update()
    for o, r, loc in S['bind']:
        P = (r.matrix_world @ loc) if r else loc
        o.location = P; dv = (L if True else L) - Vector(P); o.rotation_euler.z = math.atan2(dv.y, dv.x) - math.pi / 2
        o.location.z += 0.012 * math.sin(2 * math.pi * tg / 1.7 + len(cname(o)) * 1.3)     # idle life: breathing bob (USER_RULES)
    nf = max(1, round((TIMES[n][1] - TIMES[n][0]) * fps))
    fw = (T - L).normalized(); rg = fw.cross(Vector((0, 0, 1))).normalized()
    sx = lambda P: (Vector(P) - L).dot(rg) / max(0.1, (Vector(P) - L).dot(fw))      # screen x of a world point
    names = {}
    for o, r, loc in S['bind']:
        nm = cname(o)
        for e_ in extras:
            if e_.startswith('swapc') and t > 0.45 and nm == e_.split(':')[1]: nm = e_.split(':')[2]
        names.setdefault(nm, o)
    tgt_name = SPEAK.get(n) or next((x for x in names if x.startswith('rio_')), None)
    for i, (o, r, loc) in enumerate(S['bind']):
        nm = cname(o)
        for e_ in extras:
            if e_.startswith('swapc') and t > 0.45 and nm == e_.split(':')[1]: nm = e_.split(':')[2]
        if nm not in OA.OC.CARDS: continue
        spk = (nm == SPEAK[n]) if n in SPEAK else nm.startswith('rio_')
        la = None                                                                # heads look at the speaker / Rio (pass 42)
        if tgt_name and nm != tgt_name and tgt_name in names:
            dx = sx(names[tgt_name].location) - sx(o.location); la = (0.5 if dx > 0 else -0.5) if abs(dx) > 0.02 else 0.0
        elif tgt_name and nm == tgt_name and n in SPEAK:
            oth = [x for x in names if x != nm]
            if oth: dx = sx(names[oth[0]].location) - sx(o.location); la = (0.45 if dx > 0 else -0.45) if abs(dx) > 0.02 else 0.0
        tn = TURN.get(n); turn = (int(tn[1] * nf), tn[2], tn[3]) if tn and tn[0] == nm else None
        set_img(o, OA.pose(nm, ACT.get(nm, ''), k, fps, tg, speaker=spk, seed=i + 1, turn=turn, emo=MOOD.get(n, {}).get(nm), nf=nf, look_at=la))
    for e_ in extras:
        if e_ == 'knife':
            p = abs(math.sin(math.pi * 3 * t)) ** 2; S['knife'].location = S['knife0'] + Vector((0.05, 0.04, -0.07)) * p
        if e_ == 'drip':
            u = (t * 2.2) % 1.0; S['drop'].location = (0.45, -0.1, 1.06 - 0.55 * u * u); S['drop'].scale = (1, 1, 1 + 0.8 * u)
        if e_ == 'drops':
            for o, l0 in S['drops']: o.location = l0 + Vector((0, 0, -((t * 1.6) % 1.0) * 0.35))
            for j, (o, s0) in enumerate(S['rips']): f = 1 + 1.4 * ((t * 1.3 + j * 0.33) % 1.0); o.scale = (s0.x * f, s0.y * f, s0.z)
        if e_.startswith('slick') and 'slick' in S:
            _, a, b = e_.split(':'); f = float(a) + (float(b) - float(a)) * ease(t, True); S['slick'].scale = (f, f, 1)
        if e_ in ('wave', 'wave2') and 'wall' in S:
            for o, l0 in zip(S['wall'], S['wall0']): o.location = l0 + Vector((0, -2.5 * t, (-6.0 * (1 - ease(t))) if e_ == 'wave' else 1.0 * t))
    d = (S['T0'] - S['L0']).normalized()
    c.data.dof.focus_distance = max(0.4, S['foc0'] - d.dot(L - S['L0']))
    look(c, L, T, lens, roll)
    # flash strength for this frame
    fl = 0.0
    for f0 in flashes:
        dt = t - f0
        if -1e-6 <= dt * (TIMES[n][1] - TIMES[n][0]) <= 0.25: fl = max(fl, 1.0 - dt * (TIMES[n][1] - TIMES[n][0]) / 0.25)
    return fl


def post(path, fx, fl, seed, kind, wind=0.0):
    im = Image.open(path).convert('RGB'); w, h = im.size; a = np.asarray(im).astype(np.float32) / 255
    if fl > 0:
        ov = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ov); r = np.random.default_rng(seed // 7); x, y = w * r.uniform(0.6, 0.85), 0; pts = [(x, y)]
        while y < h * 0.42: x += r.normal(0, w * 0.03); y += r.uniform(h * 0.02, h * 0.05); pts.append((x, y))
        d.line(pts, fill=255, width=max(3, w // 140)); glow = ov.filter(ImageFilter.GaussianBlur(w // 40))
        a = a * (1 + 0.25 * fl) + 0.08 * fl + fl * (np.asarray(ov, np.float32)[..., None] / 255 + np.asarray(glow, np.float32)[..., None] / 255 * np.array([0.5, 0.6, 1.0]) * 1.5)
    if fx.get('rain'):
        ov = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ov); r = np.random.default_rng(seed)
        for _ in range(int(500 * fx['rain'])):
            x, y = r.uniform(0, w), r.uniform(0, h); L = r.uniform(h * 0.02, h * 0.06)
            d.line([(x, y), (x + L * 0.12, y + L)], fill=int(r.uniform(40, 110)), width=1)
        o = np.asarray(ov, np.float32)[..., None] / 255; a = a * (1 - o) + 0.88 * o
    if wind:
        ov = Image.new('L', (w, h), 0); d = ImageDraw.Draw(ov); r = np.random.default_rng(3)
        for j in range(9):
            y = r.uniform(h * 0.45, h * 0.9); x = ((seed * 22 + r.uniform(0, w)) % (w * 1.6)) - w * 0.3; L = r.uniform(w * 0.15, w * 0.35)
            d.line([(x, y), (x + L, y - L * 0.05)], fill=150, width=2)
        o = np.asarray(ov.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255; a = a * (1 - o) + o
    a = np.clip(a, 0, 1); lum = a.mean(2, keepdims=True)
    hi = Image.fromarray((np.clip((lum - 0.82) / 0.18, 0, 1) * a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w // 45))
    a = np.clip(a + np.asarray(hi, np.float32) / 255 * 0.55, 0, 1); Image.fromarray((a * 255).astype(np.uint8)).save(path); O.postgrade(path)


def run(out, n, fps, res, smp):
    sc, S = build(n); s0, s1 = TIMES[n]; f0, f1 = round(s0 * fps), round(s1 * fps)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = smp
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 16; sc.render.use_persistent_data = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    test = '--test' in sys.argv; fr = list(range(f0, f1)); pick = {fr[0], fr[len(fr) // 2], fr[-1]}
    for k, gf in enumerate(fr):
        if test and gf not in pick: continue
        t = k / max(1, f1 - f0 - 1); tg = gf / fps
        fl = frame(sc, S, n, t, tg, fps, k); p = os.path.join(out, '%04d.png' % gf)
        sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        post(p, S['fx'] if S['kind'] == 'storm' else {}, fl, gf * 13 + 1, S['kind'], wind=1.0 if n == 27 else 0.0)
    print('SHOT', n, f1 - f0, 'frames', flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]; os.makedirs(out, exist_ok=True)
    fps = int(a[a.index('--fps') + 1]) if '--fps' in a else 15
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 4
    skip = {a[i + 1] for i, x in enumerate(a) if x.startswith('--') and x != '--test'}
    shots = [int(x) for x in a[1:] if not x.startswith('--') and x not in skip] or sorted(SPEC)
    for n in shots: run(out, n, fps, res, smp)

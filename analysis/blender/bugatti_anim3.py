"""Bugatti thief Short v3 test (after "camera angle and camera travel Ricks style more need, fuel 3D scene bad, phone real,
sound effects, hook must grab").
Ricks camera grammar (PLAYBOOK sec. 5): transitions are mostly camera TRAVELS (eased fly from shot to shot, switch at peak speed,
arc over the set), some dissolves, almost no hard cuts; hook = action from frame 1, high angle, fast; small rolls; push-ins.
- hook: the real car launches out of its spot at night, camera swoops down from high above with a roll.
- the fuel gauge is gone: a real 3D fuel nozzle in the car's side, the thief beside it.
- the girl holds a real 3D phone (modelled here: glass front, metal frame, camera bump; no logo).
Usage: python bugatti_anim3.py SET [--range A B] [--step N]    (SET = night | day). Frames -> scratchpad/bug3
"""
import bpy, math, os, sys
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_anim2 as B2
import bugatti_anim as BA
import bugatti_set as BS
from bugatti_set import CAR, flat
from bugatti_anim import ease, lerp, lerpv, A, car_park, car_leave, CROT
from bugatti_anim2 import face_cam, head_of, talk, FPS

FR = '/tmp/claude-0/s/543218172822/scratchpad/bug3'; os.makedirs(FR, exist_ok=True)
B2.FR = FR
G = BA.G
ARRIVE_ROT = math.radians(156)
SF = os.path.join(HERE, 'sf')
NOZZLE_GLB = os.path.join(SF, '5343a980106c41609a4ba34786d8a088', 'model.glb')   # "Gas Pump Nozzle" by ghostbusterjeffrey, CC BY


def f_(t): return int(round(t * FPS))


def to_world(P, rot, lx, ly, lz=0.0):
    """car-local (x right, y back, z up; nose = -y) -> world, car at P with z-rotation rot (root scale 0.94)."""
    c, s = math.cos(rot), math.sin(rot); lx *= 0.94; ly *= 0.94
    return (P[0] + c * lx - s * ly, P[1] + s * lx + c * ly, lz * 0.94)


def car_in(t, t0, t1):
    """Drives in from the gate and stops on the spot, nose to the villa (headlights toward the villa)."""
    u = ease((t - t0) / (t1 - t0)); p0 = (2.2, -19.5)
    x = lerp(p0[0], CAR[0], u); y = lerp(p0[1], CAR[1], 1 - (1 - u) ** 1.7)
    return dict(P=(x, y), rot=math.radians(lerp(178, 156, u)))


# ------------------------------------------------------------------ shots (all night except the police call)
def s_hook(u, t, f):         # "This thief stole": the car launches off its spot toward the gate; camera swoops from high to low with a roll
    cr = car_leave(t, 0.05, 1.5); P = cr['P']
    a = math.radians(lerp(-35, -128, ease(u))); R = lerp(4.4, 5.4, u)
    cam = (P[0] + R * math.cos(a), P[1] + R * math.sin(a), lerp(3.3, 0.8, ease(u))); tgt = (P[0], P[1], 0.55)
    return dict(cam=cam, tgt=tgt, lens=lerp(22, 26, u), roll=lerp(8, 1.5, ease(u)), car=cr, actors=[])


def s_driver(u, t, f):       # "the exact same Bugatti 365 times": thief by his car, LOW angle, push in on his face
    P = to_world(CAR, CROT, 1.45, 0.3); hd, D = head_of(P, 1.7)
    cam, tgt = face_cam(hd, D, lerp(0.40, 0.50, ease(u)), 20, az=lerp(26, 16, u), el=-14, fy=0.44)
    return dict(cam=cam, tgt=tgt, lens=20, roll=lerp(-3, 0, u), car=car_park(),
                actors=[A('thief', P, eyes='happy' if 2.3 < t < 2.6 else 'open', mouth=talk(f, 'smirk'),
                          arm_l=(-35, 0.6), arm_r=(70 + 15 * math.sin(t * 9), 0.6), brows='one_up' if t > 2.0 else 'flat')])


def s_counter(u, t, f):      # "times,": HIGH angle orbit over the spot, the car pops in / out, the thief beside it
    on = int((t - 2.9) * 5.0) % 2 == 0
    a = math.radians(lerp(-30, 10, ease(u))); R = lerp(4.6, 4.0, u); P = to_world(CAR, CROT, 1.5, -0.4); c = (lerp(CAR[0], P[0], 0.55), lerp(CAR[1], P[1], 0.55))
    cam = (c[0] + R * math.sin(a), c[1] - R * math.cos(a), lerp(3.1, 2.7, u))
    return dict(cam=cam, tgt=(c[0], c[1], 0.9), lens=20, roll=lerp(4, -2, u), car=car_park() if on else None,
                actors=[A('thief', P, eyes='happy', mouth=talk(f, 'smirk'), arm_r=(60 + 30 * math.sin(t * 12), 0.6))])


def s_back(u, t, f):         # "and every single night he brought it back": car drives in with headlights; ground-level camera pans, then on the thief
    P = (-2.3, CAR[1] - 2.6, 0); hd, D = head_of(P, 1.7)
    cr = car_in(t, 4.1, 5.3)
    k = ease(min(1, max(0, (t - 4.75) / 0.6)))
    c0 = (-2.9, -15.6, 0.5); t0_ = (cr['P'][0], cr['P'][1], 0.6)
    c1, t1_ = face_cam(hd, D, 0.42, 22, az=-26, el=-8, fy=0.45)
    return dict(cam=lerpv(c0, c1, k), tgt=lerpv(t0_, t1_, k), lens=lerp(24, 22, k), roll=lerp(-4, 0, k), car=cr,
                actors=[A('thief', P, eyes='look_r' if t < 5.0 else 'open', mouth=talk(f, 'smirk'), arm_r=(60, 0.6) if t > 5.1 else (20, 0.5),
                          hold='thumb' if t > 5.1 else None)])


FILL = (-1.0, 1.15, 0.8)            # fuel filler on the camera-side rear flank (car local)
def car_axes(rot):
    out = Vector((math.cos(rot + math.pi), math.sin(rot + math.pi), 0))           # car local -x in world
    nose = Vector((math.sin(rot), -math.cos(rot), 0))                              # car local -y in world
    return out, nose


def s_fuel(u, t, f):         # "with a full tank of gas": macro on the REAL nozzle in the filler, then pull back to the thief beside it
    rot = ARRIVE_ROT; n = Vector(to_world(CAR, rot, *FILL)); out, nose = car_axes(rot)
    P = to_world(CAR, rot, -1.75, 2.05); hd, D = head_of(P, 1.7); hd = Vector(hd)
    k = ease(min(1, max(0, (t - 5.95) / 0.8)))
    c0 = n + out * 0.75 + nose * 0.45 + Vector((0, 0, 0.08)); g0 = n
    mid = n.lerp(hd, 0.8); c1 = mid + out * 1.9 + nose * 0.55 + Vector((0, 0, -0.5)); g1 = mid + Vector((0, 0, 0.05))
    return dict(cam=tuple(c0.lerp(c1, k)), tgt=tuple(g0.lerp(g1, k)), lens=lerp(28, 22, k), roll=lerp(4, 0, k),
                car=dict(P=CAR, rot=rot), nozzle=True,
                actors=[A('thief', P, eyes='happy', mouth=talk(f, 'smirk'), arm_l=(-70, 0.6), arm_r=(60, 0.6), hold='thumb')])


def s_police(u, t, f):       # "the first time, the young billionaire called the police": she phones (REAL phone), camera arcs and pushes
    P = (1.6, -11.8, 0.0); h = 1.75; hd, D = head_of(P, h)
    cam, tgt = face_cam(hd, D, lerp(0.40, 0.49, ease(u)), 22, az=lerp(-2, -14, u), el=-8, fy=0.46)
    return dict(cam=cam, tgt=tgt, lens=22, roll=lerp(2.5, 0, u), car=car_park(),
                actors=[A('girl', P, h=h, eyes='open', mouth=talk(f, 'flat'), brow=0.04 if t > 8.3 else 0.0, arm_r=(35, 0.6), hold='phone',
                          arm_l=(-100 + 25 * math.sin(t * 5), 0.6))])


SHOTS = [  # name, fn, set, t0, t1, transition-in
    ('hook', s_hook, 'night', 0.0, 1.25, None),
    ('driver', s_driver, 'night', 1.25, 2.9, 'travel'),
    ('counter', s_counter, 'night', 2.9, 4.1, 'travel'),
    ('back', s_back, 'night', 4.1, 5.6, 'travel'),
    ('fuel', s_fuel, 'night', 5.6, 6.9, 'dissolve'),
    ('police', s_police, 'day', 6.9, 9.1, 'dissolve'),
]
TW = 0.3        # travel half-window (s): ~9 frames speeding up, the switch at peak speed, ~9 slowing down


def raw(i, t):
    nm, fn, st, t0, t1, tr = SHOTS[i]
    return fn(min(max((t - t0) / (t1 - t0), 0), 1), t, f_(t))


def state_at(f):
    t = f / FPS; i = max(j for j, s in enumerate(SHOTS) if f_(s[3]) <= f)
    s = raw(i, t); b = None
    if SHOTS[i][5] == 'travel' and t < SHOTS[i][3] + TW: b = i
    elif i + 1 < len(SHOTS) and SHOTS[i + 1][5] == 'travel' and t >= SHOTS[i + 1][3] - TW: b = i + 1
    if b is not None:                                             # eased travel from shot b-1's framing to shot b's, arcing up over the set
        tb = SHOTS[b][3]; a = raw(b - 1, min(t, tb)); z = raw(b, max(t, tb)); k = ease((t - (tb - TW)) / (2 * TW)); k = ease(k)
        cam = Vector(lerpv(a['cam'], z['cam'], k)); cam.z += math.sin(math.pi * k) * 0.9
        s['cam'] = tuple(cam); s['tgt'] = lerpv(a['tgt'], z['tgt'], k); s['lens'] = lerp(a['lens'], z['lens'], k)
        s['roll'] = lerp(a.get('roll', 0), z.get('roll', 0), k) + 5 * math.sin(math.pi * k)
    BA.life(s, SHOTS[i][0], t)
    return s, SHOTS[i][0]


# ------------------------------------------------------------------ real props
def make_phone():
    """Modern phone: rounded slab, black glass front, graphite frame, camera bump. Real proportions (71 x 147 x 8 mm). No logo."""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = 'phone'; o.scale = (0.071, 0.008, 0.147)
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.009; bv.segments = 6; bv.limit_method = 'NONE'
    frame = flat('ph_frame', (0.18, 0.19, 0.21), 0.25, metal=1.0); o.data.materials.append(frame)
    glass = flat('ph_glass', (0.01, 0.012, 0.016), 0.04)
    gl = bpy.data.materials['ph_glass']; P = gl.node_tree.nodes.get('Principled BSDF')
    if P: P.inputs['Coat Weight'].default_value = 1.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.0042, 0)); s = bpy.context.object; s.scale = (0.066, 0.001, 0.142); s.data.materials.append(glass); s.parent = o
    scr = flat('ph_screen', (0.10, 0.16, 0.30), 0.1, emit=0.9)                      # lit screen (dark blue, no text)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.0048, 0)); g = bpy.context.object; g.scale = (0.062, 0.0004, 0.136); g.data.materials.append(scr); g.parent = o
    lit = flat('ph_call', (0.2, 0.9, 0.4), 0.2, emit=2.0)                             # round green call button
    bpy.ops.mesh.primitive_cylinder_add(radius=0.009, depth=0.0006, location=(0, -0.0053, -0.05), rotation=(math.pi / 2, 0, 0)); b = bpy.context.object; b.data.materials.append(lit); b.parent = o
    bump = flat('ph_bump', (0.08, 0.085, 0.09), 0.2, metal=0.6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.016, 0.0055, 0.05)); c = bpy.context.object; c.scale = (0.03, 0.003, 0.03); c.data.materials.append(bump); c.parent = o
    lens = flat('ph_lens', (0.0, 0.0, 0.0), 0.02)
    for dx, dz in ((-0.023, 0.057), (-0.009, 0.057), (-0.016, 0.043)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0055, depth=0.004, location=(dx, 0.0075, dz), rotation=(math.pi / 2, 0, 0)); l = bpy.context.object; l.data.materials.append(lens); l.parent = o
    for x in [o] + list(o.children): x.hide_render = True
    G['phone'] = o


def make_nozzle():
    if not os.path.exists(NOZZLE_GLB): return
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=NOZZLE_GLB)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('nozzle', None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new: o.parent = root
    inner = [o for o in new if o.parent is root]
    G['nozzle'] = root; G['nozzle_parts'] = [o for o in new if o.type == 'MESH']
    # hose: thick black rubber bezier from the handle down to the ground and off to the pump
    cu = bpy.data.curves.new('hose', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.022; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    ob = bpy.data.objects.new('hose', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(flat('hose', (0.015, 0.015, 0.017), 0.45))
    G['hose'] = ob
    for o in G['nozzle_parts'] + [ob]: o.hide_render = True


def place_nozzle(on):
    if G.get('nozzle') is None: return
    for o in G['nozzle_parts'] + [G['hose']]: o.hide_render = not on
    if G.get('fuel_lamp') is not None: G['fuel_lamp'].hide_render = not on
    if not on: return
    rot = ARRIVE_ROT; n = Vector(to_world(CAR, rot, *FILL)); out, nose = car_axes(rot)
    if G.get('fuel_lamp') is None:
        bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); G['fuel_lamp'] = bpy.context.object; G['fuel_lamp'].data.color = (1, 0.75, 0.5); G['fuel_lamp'].data.shadow_soft_size = 0.4
    G['fuel_lamp'].location = n + out * 1.3 + nose * 0.6 + Vector((0, 0, 0.9)); G['fuel_lamp'].data.energy = 60
    r = G['nozzle']; sc_ = 0.085; r.scale = (sc_,) * 3                            # model ~5.1 m long -> ~0.43 m (Ricks props read big)
    r.location = n + out * (2.2 * sc_) + Vector((0, 0, 0.02)); r.rotation_euler = (0, 0, math.atan2(out.y, out.x))   # spout (model -x) into the filler
    bpy.context.view_layer.update()
    hp = r.location + out * (2.45 * sc_) + Vector((0, 0, -1.6 * sc_))
    pts = [hp, hp + out * 0.3 + Vector((0, 0, -0.5)), hp + out * 2.2 - nose * 1.4 + Vector((0, 0, -hp.z + 0.03))]
    sp = G['hose'].data.splines[0]
    for p, v in zip(sp.bezier_points, pts):
        p.co = v; p.handle_left_type = p.handle_right_type = 'AUTO'


_PH = {}
def phone_marker(path):
    """centre + height of the drawn phone in the sprite (screen colour 70,150,230 / body 24,24,28), as card uv."""
    if path in _PH: return _PH[path]
    import numpy as np
    im = bpy.data.images.load(path, check_existing=True); w, h = im.size
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = (px.reshape(h, w, 4) * 255)
    from scipy import ndimage
    blue = (px[..., 2] > 140) & (px[..., 2] - px[..., 0] > 70) & (px[..., 3] > 200)
    lab, nl = ndimage.label(blue); best = None
    for sl, k in zip(ndimage.find_objects(lab), range(1, nl + 1)):           # the phone screen: a filled tall rectangle (flowers are round)
        hh_, ww_ = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if hh_ < 15 or ww_ < 6: continue
        fill = (lab[sl] == k).mean(); ar = hh_ / ww_
        if fill > 0.8 and 1.3 < ar < 3.5 and (best is None or hh_ > best[0]): best = (hh_, sl)
    if best is None: _PH[path] = None; return None
    sl = best[1]; cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2; hgt = best[0] / 0.8
    _PH[path] = (cx / w, cy / h, hgt / h); return _PH[path]


def place_phone(actors):
    o = G.get('phone')
    if o is None: return
    show = False
    for i, a in enumerate(actors):
        if a['pose'].get('hold') != 'phone': continue
        path = BS.sprite_png(a['kind'], **a['pose']); m = phone_marker(path)
        if not m: continue
        card = G['cards'][i]; bpy.context.view_layer.update()
        u, v, hh = m                                                    # bpy pixels start bottom-left; card uv is mirrored in x
        loc = card.matrix_world @ Vector((0.5 - u, 0.0, v))
        fwd = (card.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        o.location = loc + fwd * 0.05
        H = hh * card.scale[2] * 1.45; k = H / 0.147
        o.scale = (k, k, k); o.rotation_euler = (0, math.radians(-10), card.rotation_euler.z + math.radians(160))
        show = True
    for x in [o] + list(o.children): x.hide_render = not show


# ------------------------------------------------------------------ build / apply / main
def build(which):
    sc = B2.build(which)
    make_phone(); make_nozzle()
    r = sc.render; r.use_motion_blur = False
    return sc


def apply(sc, s):
    B2.apply(sc, s)
    c = G['cam']; d = Vector(s['tgt']) - Vector(s['cam'])
    q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(s.get('roll', 0.0)))
    c.rotation_euler = q.to_euler()
    place_nozzle(bool(s.get('nozzle'))); place_phone(s['actors'])


def main():
    import time
    a = sys.argv[1:]; rng = None; step = 1
    if '--range' in a: i = a.index('--range'); rng = (float(a[i + 1]), float(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--step' in a: i = a.index('--step'); step = int(a[i + 1]); a = a[:i] + a[i + 2:]
    which = a[0]
    frames = []
    for j, (nm, fn, st, t0, t1, tr) in enumerate(SHOTS):
        if st != which: continue
        frames += list(range(f_(t0), f_(t1)))
    frames = frames[::step]
    if rng: frames = [f for f in frames if f_(rng[0]) <= f < f_(rng[1])]
    frames = [f for f in frames if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build(which); t0 = time.time()
    for n, f in enumerate(frames):
        s, nm = state_at(f); apply(sc, s)
        sc.render.filepath = os.path.join(FR, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        if n % 10 == 0: print(f'frame {f} shot {nm} {n + 1}/{len(frames)} {(time.time() - t0) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

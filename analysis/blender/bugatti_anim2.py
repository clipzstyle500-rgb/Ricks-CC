"""Bugatti thief Short v2 (after v1 'not good'): Ricks camera = TRACK THE CHARACTER.
- Character shots are medium close-ups: head ~0.40-0.50 of frame width, face locked at x 0.50 / y 0.44, push-in +17 % on the face.
- The character in shot talks with the voice (mouth swaps nearly every frame, 6 shapes), blinks, looks at the action, gestures.
- Thief drives: seated card at the wheel (interior set). Car macros (wheel, fuel gauge) like the reference.
Test first (USER_RULES): python bugatti_anim2.py SET --test-range A B ; full: python bugatti_anim2.py SET
"""
import bpy, math, os, sys, json, time, random, subprocess
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_set as BS
import bugatti_anim as BA
from bugatti_set import CAR, flat, box, ball, cyl, rbox
from bugatti_anim import ease, lerp, lerpv, f_, A, car_park, CROT

FR = '/tmp/claude-0/s/543218172822/scratchpad/bug2'; os.makedirs(FR, exist_ok=True)
FPS = 30; G = BA.G
VOICE = os.path.join(HERE, '..', 'rio_clips', 'voice', 'bugatti_rio_fast.mp3')


# ------------------------------------------------------------------ voice-driven mouth (pass 20: ~16 swaps/s, 6 shapes)
def rms():
    if 'rms' not in G:
        import numpy as np
        wv = os.path.join(FR, '_voice.wav')
        if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', '16000', wv], check=True)
        from scipy.io import wavfile
        _, v = wavfile.read(wv); v = v.astype(np.float64) / 32767; hop = 16000 // FPS
        r = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(len(v) // hop + 1)])
        G['rms'] = r / (np.percentile(r, 95) + 1e-9)
    return G['rms']


SHAPES = (('small', 'flat', 'line'), ('teeth', 'open', 'small'), ('big', 'open', 'teeth'))
def talk(f, rest='line'):
    r = rms(); x = r[f] if 0 <= f < len(r) else 0
    if x < 0.12: return rest
    b = 0 if x < 0.4 else 1 if x < 0.75 else 2
    return SHAPES[b][(f * 7 + b) % 3]


# ------------------------------------------------------------------ camera that tracks a face
SENSOR = 36.0
def face_cam(head, D, frac, lens, az=0.0, el=4.0, fy=0.44):
    """Camera so the head (centre `head`, width D) fills `frac` of the frame width, sits at x 0.5 / y fy.
    az: degrees around the head (0 = in front, toward -y); el: camera height angle."""
    fw = D / frac; fh = fw * 16 / 9; d = fh * lens / SENSOR
    a, e = math.radians(az), math.radians(el)
    dirv = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = Vector(head) + dirv * d
    tgt = Vector(head) - Vector((0, 0, (0.5 - fy) * fh))
    return tuple(cam), tuple(tgt)


def head_of(P, h):
    """Head centre and width for a standing cast card of height h at feet P (measured on the sprites: head D ~ 0.36 h, centre 0.80 h)."""
    return (P[0], P[1], P[2] + 0.79 * h), 0.30 * h          # v3 proportions (bigger head, longer legs)


def car_world(loc):
    m = Matrix.Translation((CAR[0], CAR[1], 0)) @ Matrix.Rotation(CROT, 4, 'Z'); return tuple(m @ Vector(loc))


# ------------------------------------------------------------------ test shots 0-9.1 s
def s_wheel(u, t):          # "This thief stole": low macro glide along the front wheel (reference opens on the wheel)
    return dict(cam=(0, 0, 0), tgt=(0, 1, 0), lens=lerp(38, 44, ease(u)), car=car_park(), actors=[],
                local=(lerpv((-3.1, -3.0, 0.5), (-2.8, -2.2, 0.55), ease(u)), (-1.0, -1.42, 0.42)))


THIEF_SEAT = None
def s_driver(u, t, f):      # "the exact same Bugatti 365 times": thief leans on his real car by the driver door, push in on his face, he talks
    P = (1.25, CAR[1] - 0.6, 0); hd, D = head_of(P, 1.7)                     # by the right door (car rot -24)
    cam, tgt = face_cam(hd, D, lerp(0.40, 0.48, ease(u)), 22, az=lerp(22, 16, u), el=-7, fy=0.45)
    return dict(cam=cam, tgt=tgt, lens=22, car=car_park(),
                actors=[A('thief', P, eyes='happy' if 2.2 < t < 2.5 else 'open', mouth=talk(f, 'smirk'),
                          arm_l=(-35, 0.6), arm_r=(70 + 15 * math.sin(t * 9), 0.6), brows='one_up' if t > 2.0 else 'flat')])


def s_counter(u, t, f):     # "times": the car is there / gone / there; the thief beside it, medium-wide, camera pushes (no small far thief)
    on = int(t * 4.2) % 2 == 0
    P = (1.9, CAR[1] - 1.7, 0); hd, D = head_of(P, 1.7)
    cam, tgt = face_cam(hd, D, lerp(0.26, 0.31, ease(u)), 20, az=-8, el=-6, fy=0.40)
    tgt = (tgt[0] - 0.55, tgt[1], tgt[2])                                       # thief right third, the flickering car left/centre
    return dict(cam=cam, tgt=tgt, lens=20, car=car_park() if on else None,
                actors=[A('thief', P, eyes='happy', mouth=talk(f, 'smirk'), arm_r=(60 + 30 * math.sin(t * 12), 0.6))])


def s_night_thief(u, t, f):  # "every single night he brought it back": night, travel from the hero wide into the thief (medium), car behind
    P = (1.7, CAR[1] - 2.2, 0); hd, D = head_of(P, 1.7)
    c1, t1 = face_cam(hd, D, 0.46, 22, az=-14, el=-7, fy=0.46)
    k = ease(min(1, u / 0.55)); c0, t0 = (-0.6, -16.8, 1.2), (0.2, -2.0, 3.4)
    look = 'look_l' if t < 5.0 else 'open'
    return dict(cam=lerpv(c0, c1, k), tgt=lerpv(t0, t1, k), lens=lerp(20, 22, k), car=car_park(),
                actors=[A('thief', P, eyes=look, mouth=talk(f, 'smirk'), arm_r=(60, 0.6) if t > 5.0 else (20, 0.5), hold='thumb' if t > 5.0 else None)])


def s_gauge(u, t, f):        # "with a full tank of gas": fuel gauge macro, needle swings to full
    g = G.get('gauge_c', (0, 0, 1)); k = ease((t - 5.85) / 0.7)
    return dict(cam=lerpv((g[0] + 0.05, g[1] - 0.34, g[2] + 0.02), (g[0] + 0.02, g[1] - 0.27, g[2] + 0.01), u), tgt=g, lens=40, car=None, actors=[],
                needle=lerp(-60, 60, k), dof=g)


def s_police(u, t, f):       # "the young billionaire called the police": her medium close-up on the phone, push in, she talks
    P = (1.6, -11.8, 0.0); h = 1.75; hd, D = head_of(P, h)            # ref: owner big in front of the villa, car at the frame edge
    cam, tgt = face_cam(hd, D, lerp(0.42, 0.49, ease(u)), 22, az=lerp(-4, -10, u), el=-7, fy=0.47)
    return dict(cam=cam, tgt=tgt, lens=22, car=car_park(),
                actors=[A('girl', P, h=h, eyes='open', mouth=talk(f, 'flat'), brow=0.04 if t > 8.3 else 0.0, arm_r=(35, 0.6), hold='phone',
                          arm_l=(-100 + 25 * math.sin(t * 5), 0.6))])


SHOTS = [  # name, fn, set, t0, t1, transition-out
    ('wheel', lambda u, t, f: s_wheel(u, t), 'day', 0.0, 1.4, 'cut'),
    ('driver', s_driver, 'day', 1.4, 2.9, 'cut'),
    ('counter', s_counter, 'day', 2.9, 4.1, 'dissolve'),
    ('nightthief', s_night_thief, 'night', 4.1, 5.6, 'cut'),
    ('gauge', s_gauge, 'gauge', 5.6, 6.9, 'cut'),
    ('police', s_police, 'day', 6.9, 9.1, 'cut'),
]
EXPO = dict(BA.EXPO, interior=-0.7, gauge=-0.4)


def state_at(f):
    i = max(j for j, s in enumerate(SHOTS) if f_(s[3]) <= f); nm, fn, st, t0, t1, tr = SHOTS[i]; t = f / FPS
    s = fn(min(max((t - t0) / (t1 - t0), 0), 1), t, f)
    BA.life(s, nm, t)
    for a in s['actors']:                                         # keep the voice-driven mouth (life() only touches eyes/bob/sway)
        pass
    return s, nm


# ------------------------------------------------------------------ sets
def build(which):
    if which == 'interior':
        sc, M = BS.interior('day'); G['M'] = M; cockpit(M)
    elif which == 'gauge':
        sc, M = BS.new_scene(); BS.lighting(sc, 'day'); build_gauge(M)
    else:
        return BA.build(which)
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o, do_unlink=True)
    r = sc.render; r.resolution_x, r.resolution_y = BA.RES; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = BA.SMP
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.cycles.use_adaptive_sampling = True
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = EXPO[which]
    bpy.ops.object.camera_add(location=(0, -10, 2)); G['cam'] = bpy.context.object; sc.camera = G['cam']; G['cam'].data.clip_end = 3000
    G['car'] = None
    return sc


def cockpit(M):
    """Close the cabin so the driver reads as INSIDE the car: door panels with cyan LED strip, rear bulkhead, side window frames, big steering wheel."""
    ox, oy = CAR
    grey = M['paint']; dark = M['dash']; led = flat('cabled', (0.0, 0.7, 1.0), 0.3, emit=4.0)
    for sx in (-1, 1):
        box((ox + sx * 0.98, oy - 0.3, 0.62), (0.08, 2.0, 0.66), grey)                     # door panel
        box((ox + sx * 0.93, oy - 0.3, 0.86), (0.02, 1.8, 0.02), led)                      # ambient LED strip
        box((ox + sx * 0.98, oy - 0.3, 1.57), (0.1, 2.0, 0.08), grey)                      # roof rail
        box((ox + sx * 0.98, oy + 0.62, 1.25), (0.1, 0.12, 0.7), grey)                     # B-pillar
    box((ox, oy + 0.8, 0.95), (2.0, 0.08, 1.3), dark)                                       # rear bulkhead
    box((ox, oy + 0.76, 1.3), (0.9, 0.02, 0.22), flat('rearwin', (0.25, 0.35, 0.45), 0.1, emit=0.6))   # small rear window
    box((ox, oy + 0.75, 0.9), (1.6, 0.02, 0.02), led)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.03, location=(ox - 0.45, oy - 0.38, 1.0), rotation=(math.radians(62), 0, 0))
    o = bpy.context.object; o.data.materials.append(dark)
    box((ox - 0.45, oy - 0.38, 1.0), (0.34, 0.03, 0.04), dark).rotation_euler.x = math.radians(62)
    cyl((ox - 0.45, oy - 0.38, 1.0), 0.06, 0.05, flat('hub', (0.0, 0.6, 1.0), 0.3, emit=2.0), rot=(math.radians(62), 0, 0), v=24)


def build_gauge(M):
    """Dark carbon dashboard with two round dials (cyan rings, white ticks, red needle). No letters; green 'full' zone."""
    ox, oy, z = 0.0, 0.0, 1.0
    carbon = flat('gcarbon', (0.03, 0.03, 0.035), 0.35); face = flat('gface', (0.015, 0.015, 0.02), 0.5)
    tick = flat('gtick', (0.95, 0.95, 0.95), 0.4, emit=0.6); cyan = flat('gcyan', (0.0, 0.6, 1.0), 0.3, emit=1.0)
    red = flat('gred', (1.0, 0.08, 0.05), 0.3, emit=1.4); green = flat('ggreen', (0.1, 1.0, 0.3), 0.3, emit=2.5); chrome = flat('gchrome', (0.8, 0.8, 0.82), 0.1, metal=1.0)
    box((ox, oy + 0.05, z), (1.4, 0.06, 0.7), carbon)
    for k, cx in enumerate((-0.2, 0.2)):
        c = (ox + cx, oy, z)
        cyl(c, 0.16, 0.02, face, rot=(math.pi / 2, 0, 0), v=48)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.165, minor_radius=0.008, location=(c[0], oy - 0.012, z), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(cyan)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.175, minor_radius=0.012, location=(c[0], oy - 0.005, z), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(chrome)
        for j in range(11):
            a = math.radians(-60 + 12 * j); r = 0.13
            o = box((c[0] + r * math.sin(a), oy - 0.012, z + r * math.cos(a)), (0.006, 0.004, 0.03 if j % 5 == 0 else 0.018), green if (k == 1 and j >= 9) else red if (k == 1 and j <= 1) else tick)
            o.rotation_euler.y = a
        if k == 1:
            piv = bpy.data.objects.new('needle', None); bpy.context.collection.objects.link(piv); piv.location = (c[0], oy - 0.016, z)
            n = box((c[0], oy - 0.016, z + 0.055), (0.008, 0.004, 0.12), red); n.parent = piv; n.matrix_parent_inverse = piv.matrix_world.inverted()
            cyl((c[0], oy - 0.02, z), 0.018, 0.01, chrome, rot=(math.pi / 2, 0, 0), v=24)
            G['needle'] = piv; G['gauge_c'] = c
        else:
            piv = bpy.data.objects.new('needle2', None); bpy.context.collection.objects.link(piv); piv.location = (c[0], oy - 0.016, z)
            n = box((c[0], oy - 0.016, z + 0.055), (0.008, 0.004, 0.12), red); n.parent = piv; n.matrix_parent_inverse = piv.matrix_world.inverted(); piv.rotation_euler.y = math.radians(-20)
            cyl((c[0], oy - 0.02, z), 0.018, 0.01, chrome, rot=(math.pi / 2, 0, 0), v=24)
    bpy.ops.object.light_add(type='AREA', location=(ox, oy - 0.8, z + 0.6)); l = bpy.context.object; l.data.energy = 25; l.data.size = 1.0
    l.rotation_euler = (Vector((ox, oy, z)) - l.location).to_track_quat('-Z', 'Y').to_euler()


def apply(sc, s):
    BA.apply(sc, s)
    if 'local' in s and G.get('car') is not None:
        bpy.context.view_layer.update(); W_ = G['car'].matrix_world; c = G['cam']
        loc = W_ @ Vector(s['local'][0]); tg = W_ @ Vector(s['local'][1])
        c.location = loc; c.rotation_euler = (tg - loc).to_track_quat('-Z', 'Y').to_euler()
        c.data.dof.use_dof = True; c.data.dof.focus_distance = (tg - loc).length; c.data.dof.aperture_fstop = 2.2
    if 'needle' in s and G.get('needle') is not None: G['needle'].rotation_euler.y = math.radians(s['needle'])


def main():
    a = sys.argv[1:]; rng = None
    if '--range' in a: i = a.index('--range'); rng = (float(a[i + 1]), float(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--res' in a: i = a.index('--res'); BA.RES[:] = [int(v) for v in a[i + 1].split('x')]; a = a[:i] + a[i + 2:]
    if '--samples' in a: i = a.index('--samples'); BA.SMP = int(a[i + 1]); a = a[:i] + a[i + 2:]
    step = 1
    if '--step' in a: i = a.index('--step'); step = int(a[i + 1]); a = a[:i] + a[i + 2:]
    which = a[0]
    frames = [f for nm, fn, st, t0, t1, tr in SHOTS if st == which for f in range(f_(t0), f_(t1), step)]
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

"""Bugatti thief Short: every frame rendered in Blender on the approved sets (bugatti_set.py v5).
One process per set (built once); frames already on disk are skipped. Real 3D camera moves, the car drives in/out,
cast cards blink, breathe and sway. No words, letters or logos anywhere. Captions OFF.
    python bugatti_anim.py SET [--test] [--frames A B] [--res WxH] [--samples N]     frames -> scratchpad/bug_anim/
    python bugatti_anim.py list                                                     shot list with sets
"""
import bpy, math, os, sys, json, time, random, hashlib
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_set as BS
from bugatti_set import CAR, flat, box, ball, cyl, rbox

FR = '/tmp/claude-0/s/543218172822/scratchpad/bug_anim'; os.makedirs(FR, exist_ok=True)
FPS = 30; RES = [540, 960]; SMP = 6; N = int(63.1 * FPS)
G = {}
CROT = math.radians(-24)
FRONT = (math.sin(CROT), -math.cos(CROT))                       # car nose direction (local -y) in the world


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def lerpv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def f_(t): return int(round(t * FPS))
def blink(t, ph, per):
    k = int(round(((t + ph) % per) * FPS)); return ('half', 'closed', 'half')[k] if k <= 2 else None


# ------------------------------------------------------------------ cars
def car_park(): return dict(P=(CAR[0], CAR[1]), rot=CROT)
def car_gone(): return None
def car_arrive(t, t0, t1):
    """Drives in from the gate (passes right of the hero camera), turns and stops on the spot, nose to the villa."""
    u = ease((t - t0) / (t1 - t0)); p0 = (3.2, -26.0)
    x = lerp(p0[0], CAR[0], u); y = lerp(p0[1], CAR[1], 1 - (1 - u) ** 1.6)
    return dict(P=(x, y), rot=math.radians(lerp(180, 156, u)))
def car_leave(t, t0, t1):
    """Pulls away nose-first toward the gate (exits frame left), fast."""
    u = max(0.0, (t - t0) / (t1 - t0)); d = 14 * u * u
    return dict(P=(CAR[0] + FRONT[0] * d, CAR[1] + FRONT[1] * d), rot=CROT - math.radians(25) * ease(u))


# ------------------------------------------------------------------ shots
# each: name, set, t0, t1, transition-out ('move' = camera travels to the next shot in the same set, 'cut', 'dissolve', 'whip')
HC = BS.HERO_CAM


def A(kind, P, h=1.7, **pose): return dict(kind=kind, P=(P[0], P[1], P[2] if len(P) > 2 else 0.0), h=h, pose=pose)


def s_hook(u, t):           # night driveway: car parked lights on, the thief waves; push in
    cam = lerpv((0.0, -20.6, 1.6), (0.6, -16.0, 1.5), u)
    return dict(cam=cam, tgt=lerpv((0.0, -3.0, 3.4), (0.9, -9.0, 1.4), u), lens=lerp(23, 26, u), car=car_park(),
                actors=[A('thief', (2.3, CAR[1] - 1.8), eyes='open', mouth='smirk', arm_r=(60 + 25 * math.sin(t * 9), 0.6))])


def s_times(u, t):          # garage: the thief admires the car, slow slide
    cam = lerpv((3.6, -6.2, 1.5), (2.0, -5.4, 1.7), u)
    return dict(cam=cam, tgt=(-0.2, 1.8, 1.0), lens=24, car=None, actors=[A('thief', (1.9, -2.6), eyes='look_l', mouth='smile', arm_l=(140, 0.55))])


def s_back(u, t):           # night: the car drives back in, taillights, the camera pans with it
    c = car_arrive(t, 4.1, 6.4)
    return dict(cam=(0.0, -19.6, 1.7), tgt=lerpv((2.0, -14.0, 1.2), (0.3, -8.0, 1.4), ease(u * 1.3)), lens=24, car=c, actors=[])


def s_police(u, t):         # living room: she calls the police
    cam = lerpv((-0.9, -3.9, 1.3), (-1.0, -3.0, 1.35), u)
    return dict(cam=cam, tgt=(-0.5, 0.6, 1.25), lens=24, car=None,
                actors=[A('girl', (-1.1, -0.9), h=1.6, eyes='open', mouth=('O', 'teeth', 'O', 'small')[int(t * 6) % 4], arm_r=(80, 0.42), hold='phone')])


def s_report(u, t):         # day: police officer writes the report; the car rolls in behind him
    c = car_arrive(t, 9.3, 10.4)
    return dict(cam=lerpv((1.4, -17.5, 1.5), (1.2, -16.6, 1.5), u), tgt=(0.6, -10.0, 1.5), lens=28, car=c,
                actors=[A('cop', (1.9, -14.2), eyes='look_l' if t > 10.0 else 'open', mouth='O' if t > 10.1 else 'line', arm_r=(20, 0.45))])


def s_washed(u, t):         # day: the car sparkles (washed, vacuumed); slow orbit close on the car
    a = math.radians(lerp(-40, -10, u)); r = 6.2
    cam = (CAR[0] + r * math.sin(a), CAR[1] - r * math.cos(a), lerp(1.3, 1.0, u))
    return dict(cam=cam, tgt=(CAR[0], CAR[1], 0.6), lens=30, car=car_park(), actors=[], sparkle=1.0)


def s_fresh(u, t):          # insert: the air freshener swings on the mirror
    return dict(cam=lerpv((CAR[0] + 0.05, CAR[1] + 0.62, 1.3), (CAR[0] + 0.03, CAR[1] + 0.45, 1.27), u), tgt=(CAR[0], CAR[1] - 0.2, 1.22), lens=40,
                car=None, actors=[], swing=math.radians(14) * math.sin(t * 5.5) * math.exp(-(t - 13.0) * 0.6), dof=(CAR[0], CAR[1] - 0.2, 1.2))


def s_vanish(u, t):         # morning: car on the spot at seven, then it pulls away fast
    c = car_park() if t < 15.6 else car_leave(t, 15.6, 16.35)
    return dict(cam=HC[0], tgt=HC[1], lens=HC[2], car=c, actors=[])


def s_night_back(u, t):     # night: same angle, the car is back
    c = car_arrive(t, 16.4, 17.9)
    return dict(cam=lerpv(HC[0], (0.0, -18.2, 1.6), u), tgt=HC[1], lens=HC[2], car=c, actors=[])


def s_gate(u, t):           # day: the new gold gate swings shut, she smiles
    return dict(cam=lerpv((0.8, -28.6, 1.6), (0.5, -27.8, 1.6), u), tgt=(-0.2, -18.0, 1.8), lens=24, car=None, gate=1 - ease((t - 18.6) / 1.6),
                actors=[A('girl', (-0.9, -20.2), h=1.6, eyes='happy' if t > 20.2 else 'open', mouth='smile', arm_r=(20, 0.55))])


def s_remote(u, t):         # day: the thief clicks his own remote, the gate swings open, her jaw drops
    return dict(cam=lerpv((0.5, -27.8, 1.6), (0.3, -27.2, 1.55), u), tgt=(0.1, -18.0, 1.7), lens=24, car=None, gate=ease((t - 21.9) / 0.9),
                actors=[A('thief', (1.2, -24.6), eyes='open', mouth='smirk', arm_r=(80, 0.42), hold='phone'),
                        A('girl', (-0.9, -20.2), h=1.6, eyes='open' if t < 22.0 else 'closed' if t < 22.1 else 'open', mouth='O' if t > 22.0 else 'smile',
                          arm_l=(120, 0.6) if t > 22.0 else None)])


def s_gps(u, t):            # insert: tracker under the seat, green LED blinks
    return dict(cam=lerpv((CAR[0] + 0.32, CAR[1] - 0.85, 0.18), (CAR[0] + 0.22, CAR[1] - 0.68, 0.19), u), tgt=(CAR[0] + 0.07, CAR[1] - 0.02, 0.35), lens=30,
                car=None, actors=[], led=1.0 if int(t * 2.5) % 2 == 0 else 0.05, dof=(CAR[0] + 0.07, CAR[1] - 0.05, 0.36))


def s_street(u, t):         # street fronts: the car parked outside, camera trucks along
    return dict(cam=lerpv((-1.0, -16.5, 1.4), (1.0, -16.5, 1.4), u), tgt=lerpv((-1.0, 0.0, 4.2), (1.0, 0.0, 4.2), u), lens=24, car=None, actors=[])


def s_dentist(u, t):        # dentist: car outside, the thief grins by the door
    return dict(cam=lerpv((0.0, -16.5, 1.4), (1.2, -13.5, 1.5), u), tgt=lerpv((0.0, 0.0, 4.2), (1.6, -2.0, 2.0), u), lens=24, car=None,
                actors=[A('thief', (2.2, -4.5, 0.15), eyes='happy', mouth='teeth', arm_r=(60, 0.6))])


def s_guards_hired(u, t):   # day: two guards beside the car, she points
    return dict(cam=lerpv((0.3, -18.4, 1.6), (0.3, -17.4, 1.6), u), tgt=(0.2, -11.0, 1.4), lens=21, car=car_park(),
                actors=[A('guard', (-1.7, -12.6), eyes='open', mouth='line', arm_r=(20, 0.45)), A('guard', (1.9, -12.2), eyes='open', mouth='line', arm_l=(160, 0.45)),
                        A('girl', (0.9, -15.3), h=1.6, eyes='look_l', mouth='smile', arm_l=(160, 0.55))])


def s_gone(u, t):           # morning: empty spot
    return dict(cam=lerpv(HC[0], (0.0, -18.0, 1.6), u), tgt=HC[1], lens=HC[2], car=None, actors=[])


def s_coffee(u, t):         # morning: guards on the bench with coffee and croissants
    cam = lerpv((1.0, -9.6, 1.2), (1.0, -8.4, 1.2), u)
    sip = int(t * 1.2) % 3 == 0
    return dict(cam=cam, tgt=(1.0, -2.6, 0.95), lens=30, car=None, bench=True,
                actors=[A('guard', (0.1, -2.75, 0.1), legs='sit', eyes='closed', mouth='O' if sip else 'smile', arm_r=(40, 0.42) if sip else (20, 0.45), hold='cup'),
                        A('guard', (1.9, -2.75, 0.1), legs='sit', eyes='closed', mouth='smile', arm_r=(10 + 25 * (int(t * 1.5) % 2), 0.5), hold='croissant')])


def s_driver(u, t):         # day: the thief told them he was the driver, he has the keys; push in to him
    cam = lerpv((2.0, -16.5, 1.5), (2.4, -14.6, 1.5), u)
    return dict(cam=cam, tgt=(2.4, -10.8, 1.3), lens=lerp(28, 34, u), car=car_park(),
                actors=[A('thief', (2.6, -11.9), eyes='happy' if t > 41.0 else 'open', mouth='smirk', arm_r=(60, 0.6) if t > 40.9 else (20, 0.5), hold='thumb' if t > 40.9 else None)])


def s_service(u, t):        # garage: new tyres, brakes, oil; slide past the car
    return dict(cam=lerpv((-2.8, -5.8, 1.4), (2.6, -5.2, 1.5), u), tgt=lerpv((-1.2, 1.4, 0.8), (0.4, 1.8, 0.8), u), lens=24, car=None,
                actors=[A('thief', (1.6, -1.4), eyes='look_l', mouth='smile', arm_l=(160, 0.55))])


def s_day365(u, t):         # morning: the car is still there; she blinks, surprised
    bl = 'closed' if 46.9 < t < 47.0 or 47.2 < t < 47.3 else 'open'
    return dict(cam=lerpv((0.9, -15.6, 1.55), (0.9, -14.4, 1.55), u), tgt=(0.9, -12.6, 1.45), lens=30, car=car_park(),
                actors=[A('girl', (0.9, CAR[1] - 2.6), h=1.6, eyes=bl, mouth='O' if t > 47.0 else 'flat', arm_l=(160, 0.55) if t > 47.3 else None)])


def s_envelope(u, t):       # insert: the envelope on the bonnet, then pull back to the card, chocolates and the cheque
    ye = CAR[1] - 0.42; tz = 0.97 + (ye - (CAR[1] - 0.9)) * math.tan(math.radians(9))
    a = (CAR[0] + 0.15, CAR[1] - 1.35, 1.38); b = (CAR[0] + 0.15, CAR[1] - 2.2, 1.9)
    k = ease((t - 49.8) / 1.4)
    return dict(cam=lerpv(a, b, k), tgt=lerpv((CAR[0] + 0.05, ye + 0.35, tz + 0.12), (CAR[0] + 0.05, ye - 0.1, tz), k), lens=lerp(34, 30, k), car=None,
                actors=[], gifts=t > 49.9, dof=(CAR[0] + 0.05, ye, tz))


def s_card(u, t):           # insert: the card, a big red heart (no words)
    ye = CAR[1] - 0.42; tz = 0.97 + (ye - (CAR[1] - 0.9)) * math.tan(math.radians(9))
    P = (CAR[0] - 0.55, ye - 0.15, tz)
    return dict(cam=lerpv((P[0] + 0.1, P[1] - 0.75, P[2] + 0.75), (P[0] + 0.05, P[1] - 0.5, P[2] + 0.55), u), tgt=P, lens=36, car=None, actors=[], gifts=True, dof=P)


def s_laptop(u, t):         # living room: she checks the company page (rows of gold stars)
    return dict(cam=lerpv((1.3, -3.9, 1.35), (1.4, -3.55, 1.33), u), tgt=(2.9, -1.5, 1.05), lens=25, car=None,
                actors=[A('girl', (2.3, -1.9), h=1.6, eyes='look_r', mouth='O' if t > 57.8 else 'flat', arm_r=(20, 0.55))])


def s_photo(u, t):          # living room: push into the screen; one photo fills it: her own car; she is shocked
    k = ease((t - 59.9) / 1.3)
    cam = lerpv((2.4, -2.9, 1.15), (3.4, -2.25, 1.02), k)
    return dict(cam=cam, tgt=(3.4, -1.5, 0.95), lens=lerp(30, 34, k), car=None, photo=t > 61.6, actors=[])


def s_shock(u, t):          # her shocked face, pull back
    return dict(cam=lerpv((2.0, -3.0, 1.35), (1.4, -3.9, 1.35), u), tgt=(2.3, -1.9, 1.25), lens=30, car=None, photo=True,
                actors=[A('girl', (2.3, -1.9), h=1.6, eyes='open' if int(t * 10) % 7 else 'closed', mouth='O', arm_l=(120, 0.6), arm_r=(60, 0.6))])


SHOTS = [  # name, fn, set, t0, t1, transition-out
    ('hook', s_hook, 'night', 0.0, 2.9, 'cut'), ('times', s_times, 'garage', 2.9, 4.1, 'cut'), ('back', s_back, 'night', 4.1, 6.9, 'cut'),
    ('police', s_police, 'living', 6.9, 9.1, 'cut'), ('report', s_report, 'day', 9.1, 10.4, 'move'), ('washed', s_washed, 'day', 10.4, 13.0, 'cut'),
    ('fresh', s_fresh, 'fresh', 13.0, 14.0, 'cut'), ('vanish', s_vanish, 'morning', 14.0, 16.4, 'dissolve'), ('nightback', s_night_back, 'night', 16.4, 18.3, 'cut'),
    ('gate', s_gate, 'day', 18.3, 21.1, 'move'), ('remote', s_remote, 'day', 21.1, 22.8, 'cut'), ('gps', s_gps, 'gps', 22.8, 24.8, 'cut'),
    ('hotel', s_street, 'bed', 24.8, 26.5, 'whip'), ('cafe', s_street, 'fork', 26.5, 27.3, 'whip'), ('airport', s_street, 'plane', 27.3, 27.8, 'dissolve'),
    ('dentist', s_dentist, 'tooth', 27.8, 31.2, 'cut'), ('guards', s_guards_hired, 'day', 31.2, 34.2, 'dissolve'), ('gone', s_gone, 'morning', 34.2, 35.6, 'move'),
    ('coffee', s_coffee, 'morning', 35.6, 38.5, 'cut'), ('driver', s_driver, 'day', 38.5, 42.0, 'cut'), ('service', s_service, 'garage', 42.0, 44.8, 'dissolve'),
    ('day365', s_day365, 'morning', 44.8, 48.0, 'cut'), ('envelope', s_envelope, 'env', 48.0, 53.5, 'move'), ('card', s_card, 'env', 53.5, 55.5, 'cut'),
    ('laptop', s_laptop, 'living', 55.5, 59.8, 'move'), ('photo', s_photo, 'living', 59.8, 62.0, 'cut'), ('shock', s_shock, 'living', 62.0, 63.1, 'end'),
]
# hero('morning') has no car for 'vanish' at the start: the 'morning' set holds the car and moves it; 'night' = night set without the thief
EXPO = dict(night=-0.25, night2=-0.25, day=-0.75, morning=-0.7, morning2=-0.7, living=-1.0, garage=-0.5, fresh=-0.5, gps=-0.8, env=-0.3,
            bed=-0.7, fork=-0.7, plane=-0.7, tooth=-0.7)
DISS = 6; TF = 15


def frames_of(i):
    nm, fn, st, t0, t1, tr = SHOTS[i]; return range(f_(t0), min(f_(t1), N))


def shot_at(f):
    return max(i for i, s in enumerate(SHOTS) if f_(s[3]) <= f)


def state_at(f):
    i = shot_at(f); nm, fn, st, t0, t1, tr = SHOTS[i]; t = f / FPS
    def st_(j, ff):
        n_, fn_, s_, a0, a1, _ = SHOTS[j]; return fn_(min(max((ff / FPS - a0) / (a1 - a0), 0), 1), ff / FPS)
    s = st_(i, f)
    for j in range(len(SHOTS) - 1):                                                     # camera travel across a 'move' cut in one set
        if SHOTS[j][5] != 'move' or SHOTS[j][2] != SHOTS[j + 1][2]: continue
        n0 = f_(SHOTS[j + 1][3]); w = f - n0
        if -TF <= w < TF:
            A_ = st_(j, n0 - TF - 1); B_ = st_(j + 1, n0 + TF); q = ease((w + TF + 0.5) / (2 * TF)); lift = math.sin(math.pi * q)
            s['cam'] = lerpv(A_['cam'], B_['cam'], q); s['cam'] = (s['cam'][0], s['cam'][1], s['cam'][2] + 0.6 * lift)
            s['tgt'] = lerpv(A_['tgt'], B_['tgt'], q); s['lens'] = lerp(A_['lens'], B_['lens'], q)
    life(s, nm, t)
    return s, nm


def life(s, nm, t):
    """Idle life: breathing bob, sway, own blink rhythm."""
    for i, a in enumerate(s['actors']):
        r = random.Random(f'{nm}{i}{a["kind"]}'); ph = r.uniform(0, 6); per = r.uniform(2.4, 4.2)
        a['P'] = (a['P'][0], a['P'][1], a['P'][2] + 0.01 * math.sin(2 * math.pi * t / 1.7 + ph)); a['rot'] = 2.0 * math.sin(2 * math.pi * t / 2.6 + ph)
        p = {k: v for k, v in a['pose'].items() if v is not None}
        b = blink(t, ph, per)
        if b and p.get('eyes', 'open') in ('open', 'look_l', 'look_r', 'half'): p['eyes'] = b
        a['pose'] = p


# ------------------------------------------------------------------ cast cards (pool; image swapped per frame)
def sprite(kind, pose):
    path = BS.sprite_png(kind, **pose)
    if path not in G.setdefault('img', {}):
        im = bpy.data.images.load(path); G['img'][path] = (im, im.size[0] / im.size[1])
        if len(G['img']) > 160:
            old = next(iter(G['img'])); bpy.data.images.remove(G['img'].pop(old)[0])
    return G['img'][path]


def card(i):
    pool = G.setdefault('cards', [])
    while len(pool) <= i:
        me = bpy.data.meshes.new(f'card{len(pool)}')
        me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((1, 0), (0, 0), (0, 1), (1, 1)))]   # mirrored like person() + flip = sprite as drawn
        m = bpy.data.materials.new(f'cardm{len(pool)}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.name = 'img'; tx.interpolation = 'Cubic'
        em = nt.nodes.new('ShaderNodeEmission'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tx.outputs['Color'], em.inputs['Color']); nt.links.new(tx.outputs['Alpha'], mx.inputs['Fac'])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        o = bpy.data.objects.new(f'card{len(pool)}', me); o.data.materials.append(m); bpy.data.collections['chars'].objects.link(o); pool.append(o)
    return pool[i]


def place_actors(actors, cam):
    for i, a in enumerate(actors):
        o = card(i); im, asp = sprite(a['kind'], a['pose']); nt = o.data.materials[0].node_tree
        if nt.nodes['img'].image is not im: nt.nodes['img'].image = im
        P = a['P']; d = Vector(cam) - Vector(P); o.location = P
        o.rotation_euler = (0, math.radians(a.get('rot', 0)), math.atan2(d.y, d.x) - math.pi / 2)
        o.scale = (a['h'] * asp, 1, a['h']); o.hide_render = False
    for o in G.get('cards', [])[len(actors):]: o.hide_render = True


# ------------------------------------------------------------------ set building
def build(which):
    if which in ('night', 'night'): sc, M = BS.hero('night', lights=True)
    elif which == 'day': sc, M = BS.hero('day'); build_bench(M, hidden=True)
    elif which in ('morning', 'morning'): sc, M = BS.hero('morning'); build_bench(M, hidden=which == 'morning')
    elif which == 'living':
        sc, M = BS.new_scene(); import bugatti_props as BP; BP.living_room(None)
        ph = BS.img_mat('carphoto', crop_photo(), emit=0.7)
        o = box((3.4, -1.522, 0.95), (0.44, 0.004, 0.27), ph); o.rotation_euler.x = math.radians(-12); o.hide_render = True; G['photo'] = o
        bpy.data.materials['pp_lap'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.8
    elif which == 'garage':
        sc, M = BS.garage()
    elif which == 'fresh': sc = BS.s_freshener(); M = None
    elif which == 'gps': sc = BS.s_gps(); M = None
    elif which == 'env': sc = BS.s_envelope(); M = BS.mats(); build_gifts(M)
    else: sc, M = BS.street(which)
    sc = bpy.context.scene
    if 'chars' not in bpy.data.collections: ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)
    for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in bpy.data.collections['chars'].objects]: bpy.data.objects.remove(o, do_unlink=True)   # set-test actors: live cast instead
    r = sc.render; r.resolution_x, r.resolution_y = RES; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SMP
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 12
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = EXPO[which]
    bpy.ops.object.camera_add(location=(0, -10, 2)); G['cam'] = bpy.context.object; sc.camera = G['cam']; G['cam'].data.clip_end = 3000
    G['car'] = bpy.data.objects.get('car') if which in ('night', 'night', 'day', 'morning', 'morning') else None
    G['fresh'] = bpy.data.objects.get('fresh'); G['led'] = bpy.data.materials.get('led')
    G['gates'] = [bpy.data.objects.get('gate-1'), bpy.data.objects.get('gate1')]
    return sc


def crop_photo():
    """The 'one photo' on the fleet page = the car (front view from the approved studio sheet), no text."""
    out = os.path.join(BS.SPR, 'carphoto.png')
    if not os.path.exists(out):
        from PIL import Image
        im = Image.open(os.path.join(HERE, '..', 'rio_clips', 'bugatti_sets_v5.jpg')).convert('RGB')   # approved hero_day still: villa + her car
        im.crop((0, 290, 360, 515)).resize((640, 400)).save(out)
    return out


def build_bench(M, hidden):
    objs = [box((1.0, -2.6, 0.45), (2.8, 0.6, 0.08), M['bench']), box((1.0, -2.35, 0.75), (2.8, 0.08, 0.5), M['bench'])]
    objs += [box((xx, -2.6, 0.22), (0.08, 0.5, 0.44), M['frame']) for xx in (-0.2, 2.2)]
    objs += [cyl((1.0, -2.6, 0.55), 0.05, 0.12, M['cup'], v=16), cyl((1.0, -2.6, 0.62), 0.052, 0.02, M['lid'], v=16)]
    G['bench'] = objs
    for o in objs: o.hide_render = hidden


def build_gifts(M):
    """Opened envelope's contents on the bonnet: heart card, chocolate box with gold ribbon, plain cheque (no text)."""
    from PIL import Image, ImageDraw
    ox, oy = CAR; ye = oy - 0.42; t9 = math.tan(math.radians(9))
    def z(y, lift): return 0.97 + (y - (oy - 0.9)) * t9 + lift
    hp = os.path.join(BS.SPR, 'heartcard.png')
    if not os.path.exists(hp):
        im = Image.new('RGB', (400, 300), (250, 244, 232)); d = ImageDraw.Draw(im)
        d.rectangle([12, 12, 388, 288], outline=(214, 166, 60), width=8)
        d.ellipse([108, 70, 208, 170], fill=(200, 20, 40)); d.ellipse([192, 70, 292, 170], fill=(200, 20, 40)); d.polygon([(112, 140), (288, 140), (200, 250)], fill=(200, 20, 40))
        im.save(hp)
    objs = []
    bpy.ops.mesh.primitive_plane_add(size=1, location=(ox - 0.55, ye - 0.15, z(ye - 0.15, 0.012))); o = bpy.context.object; o.scale = (0.4, 0.3, 1)
    o.data.materials.append(BS.img_mat('heartcard', hp, emit=0.3)); o.rotation_euler = (math.radians(9), 0, math.radians(8)); objs.append(o)
    o = rbox((ox + 0.6, ye - 0.1, z(ye - 0.1, 0.05)), (0.42, 0.42, 0.08), flat('chocbox', (0.5, 0.05, 0.12), 0.35), bevel=0.01); o.rotation_euler = (math.radians(9), 0, math.radians(-14)); objs.append(o)
    for ang in (-14, 76):
        o = box((ox + 0.6, ye - 0.1, z(ye - 0.1, 0.092)), (0.44, 0.05, 0.006), BS.mats()['gold'] if M is None else M['gold']); o.rotation_euler = (math.radians(9), 0, math.radians(ang)); objs.append(o)
    o = box((ox + 0.05, ye - 0.42, z(ye - 0.42, 0.01)), (0.55, 0.24, 0.005), flat('cheque', (0.78, 0.9, 0.8), 0.6)); o.rotation_euler = (math.radians(9), 0, math.radians(-4)); objs.append(o)
    for k in range(3):
        o = box((ox - 0.03 + k * 0.03, ye - 0.42 - 0.04 + k * 0.04, z(ye - 0.42, 0.014)), (0.32 - k * 0.08, 0.008, 0.002), flat('chqline', (0.4, 0.55, 0.45), 0.6)); o.rotation_euler = (math.radians(9), 0, math.radians(-4)); objs.append(o)
    ball((ox + 0.27, ye - 0.42, z(ye - 0.42, 0.018)), 0.03, M['gold'], sub=2, sq=(1, 1, 0.3)); objs.append(bpy.context.object)
    G['gifts'] = objs


def apply(sc, s):
    c = G['cam']; loc = Vector(s['cam']); d = Vector(s['tgt']) - loc
    c.location = loc; c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.lens = s['lens']
    if s.get('dof'): c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(s['dof']) - loc).length; c.data.dof.aperture_fstop = 2.2
    else: c.data.dof.use_dof = False
    if G.get('car') is not None:
        cr = s.get('car'); car = G['car']; hide = cr is None
        for o in car.children_recursive: o.hide_render = hide or o.name.startswith('arch_cut') or o.display_type in ('WIRE', 'BOUNDS') or bool(o.get('logo'))
        if cr: car.location = (cr['P'][0], cr['P'][1], 0); car.rotation_euler.z = cr['rot']
    for o in G.get('bench', []): o.hide_render = not s.get('bench')
    for o in G.get('gifts', []): o.hide_render = not s.get('gifts')
    if G.get('photo') is not None: G['photo'].hide_render = not s.get('photo')
    if G.get('fresh') is not None and 'swing' in s: G['fresh'].rotation_euler.y = s['swing']
    if G.get('led') is not None and 'led' in s: G['led'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 8 * s['led']
    if 'gate' in s:
        for k, g in enumerate(G['gates']):
            if g is not None: g.rotation_euler.z = (-1 if k == 0 else 1) * math.radians(-95 * min(max(s['gate'], 0), 1))
    place_actors(s['actors'], s['cam'])


def main():
    a = sys.argv[1:]
    if a and a[0] == 'list':
        for nm, fn, st, t0, t1, tr in SHOTS: print(f'{nm:10s} {st:9s} {t0:5.1f}-{t1:5.1f} {tr}')
        return
    test = '--test' in a; a = [x for x in a if x != '--test']; rng = None; global FR, SMP
    if '--frames' in a: i = a.index('--frames'); rng = (int(a[i + 1]), int(a[i + 2])); a = a[:i] + a[i + 3:]
    if '--res' in a: i = a.index('--res'); RES[:] = [int(v) for v in a[i + 1].split('x')]; a = a[:i] + a[i + 2:]
    if '--samples' in a: i = a.index('--samples'); SMP = int(a[i + 1]); a = a[:i] + a[i + 2:]
    which = a[0]; only = set(a[1:])
    idx = [i for i, s in enumerate(SHOTS) if s[2] == which and (not only or s[0] in only)]
    if test:
        FR = FR + '_test'; os.makedirs(FR, exist_ok=True)
        frames = sorted({f for i in idx for f in (frames_of(i)[2], frames_of(i)[len(frames_of(i)) // 2], frames_of(i)[-3])})
    else: frames = [f for i in idx for f in frames_of(i)]
    if rng: frames = [f for f in frames if rng[0] <= f < rng[1]]
    frames = [f for f in frames if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build(which); t0 = time.time()
    for n, f in enumerate(frames):
        s, nm = state_at(f); apply(sc, s)
        sc.render.filepath = os.path.join(FR, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        json.dump(dict(shot=nm, set=which), open(os.path.join(FR, f'{f:04d}.json'), 'w'))
        if n % 10 == 0: print(f'frame {f} shot {nm}  {n + 1}/{len(frames)}  {(time.time() - t0) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

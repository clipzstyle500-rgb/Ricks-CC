"""Bridge Short v5: every frame rendered in Blender (real 3D camera travel, Ricks style, no picture zooms).
The flat cartoon cast are cards standing in the set (real shadows, hidden by rails/grass/towers), the deck really
bends and drops, splash droplets / foam / sparks / glow are 3D objects. One process per set; frames already on
disk are skipped, so a scene can be re-rendered on its own.
    python bridge_anim.py SET [SHOT ...]     SET = day | bolt | dusk | london      (frames -> scratchpad/anim/)
"""
import bpy, math, os, sys, json, time, hashlib, random
import numpy as np
from mathutils import Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bridge_real as B
import bridge_plates as BP
from bridge_real import YD, TX, flat, box, plane, cyl, ball, rope

FR = '/tmp/claude-0/s/543218172822/scratchpad/anim'; SPR = '/tmp/claude-0/s/543218172822/scratchpad/anim_spr'
os.makedirs(FR, exist_ok=True); os.makedirs(SPR, exist_ok=True)
FPS = 30; RES = (540, 960); SMP = 5
XA, XB = -14.9, 14.9
COLS = (-1.35, -0.45, 0.45, 1.35); RIO_AT = (1, 2)
G = {}


def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def lerpv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))


# ------------------------------------------------------------------ sprites -> PNG cache
def _spr_mods():
    if 'S' not in G:
        import milo_3d_sets as S, rio_3d_cockpit_fx as FX, rio_3d_bridge as RB
        G.update(S=S, FX=FX, RB=RB, img={})
        G['cost'] = dict(sol=S.COST['Soldier'], rio=S.COST['Rifleman'], off=dict(S.COST['Soldier'], name='Officer', main=(46, 56, 98)),
                         vil1=S.COST['Farmer'], vil2=S.COST['Traveller'], vil3=S.COST['Sailor'],
                         vil4=dict(S.COST['Everyday'], name='Villager', main=(120, 84, 60), hair_col=(70, 46, 30)),
                         vil5=dict(S.COST['Everyday'], name='Villager2', main=(96, 120, 70), hair_col=(40, 34, 30)))


def sprite_img(kind, pose):
    """-> (bpy image, aspect w/h, card height m). Feet (anchor) at the bottom-centre of the image."""
    key = kind + json.dumps(pose, sort_keys=True, default=str); hk = hashlib.md5(key.encode()).hexdigest()[:16]
    if hk in G.get('img', {}): return G['img'][hk]
    _spr_mods(); from PIL import Image
    path = os.path.join(SPR, hk + '.png'); Hm = 2.4 if kind == 'horse' else 1.6 if kind == 'rio' else 1.45 if kind.startswith('vil') else 1.55
    if not (os.path.exists(path) and os.path.exists(path[:-4] + '.json')):          # json last: a killed run leaves no half sprite
        S = G['S']
        if kind == 'horse': t, anc = G['RB'].horse_cart(pose.get('k', 0))
        else:
            p = dict(pose); fx = tuple(p.pop('fx', ())); p.pop('head', None)
            c = G['cost'][kind if kind in G['cost'] else 'sol']
            if fx: t, anc = G['FX'].fx_sprite(c, p, (1, 1, 1), fx)[:2]
            else: t, anc = S.milo_sprite(c, **p)
            if len(S._cache) > 24: S._cache.clear()                          # each cached sprite is ~15 MB: keep memory low (worker OOM)
        a = t.pyr[0].astype(np.float32); h0 = a.shape[0]; al = a[..., 3:4] / 255
        rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-3), 0); a = np.dstack([rgb.clip(0, 255), a[..., 3]]).astype(np.uint8)
        ax, ay = int(round(anc[0])), int(round(anc[1]))
        if pose.get('head'): ay = int(h0 * 0.42); a = a[:ay].copy(); a[-12:, :, 3] = (a[-12:, :, 3] * np.linspace(1, 0, 12)[:, None]).astype(np.uint8)
        else: a = a[:ay + 2]
        w = a.shape[1]; half = max(ax, w - ax); pad = np.zeros((a.shape[0], 2 * half, 4), np.uint8); pad[:, half - ax:half - ax + w] = a
        Image.fromarray(pad).save(path); json.dump(dict(h0=h0), open(path[:-4] + '.json', 'w'))
    h0 = json.load(open(path[:-4] + '.json'))['h0']
    im = bpy.data.images.load(path); im.alpha_mode = 'STRAIGHT'; w, h = im.size
    G['img'][hk] = (im, w / h, Hm * h / h0); return G['img'][hk]


def free_images(keep_ticks=40):
    """Head turns + idle life make thousands of sprite poses: drop images not used lately (a worker ran out of memory)."""
    tick = G.get('tick', 0); used = G.setdefault('used', {})
    for hk in [h for h, t in used.items() if tick - t > keep_ticks]:
        e = G['img'].pop(hk, None); used.pop(hk, None)
        if e is not None:
            try: bpy.data.images.remove(e[0])
            except Exception: pass


# ------------------------------------------------------------------ actor pool (cards)
def card_mat(i):
    m = bpy.data.materials.new(f'card{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.interpolation = 'Cubic'; t.name = 'img'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0; mx.name = 'tint'
    nt.links.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (1, 1, 1, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.name = 'em'; nt.links.new(mx.outputs[2], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], ms.inputs['Fac']); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m


def pool_card(i):
    pool = G.setdefault('cards', [])
    while len(pool) <= i:
        me = bpy.data.meshes.new(f'card{len(pool)}')
        me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(); [setattr(uv.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        o = bpy.data.objects.new(f'card{len(pool)}', me); bpy.data.collections['chars'].objects.link(o); o.data.materials.append(card_mat(len(pool)))
        pool.append(o)
    return pool[i]


def place_actors(actors, cam_loc):
    """actors: list of dict(kind, P, pose, tint, lie, rot, glow)."""
    G['tick'] = G.get('tick', 0) + 1
    if G['tick'] % 25 == 0: free_images()
    for i, a in enumerate(actors):
        o = pool_card(i); im, asp, hm = sprite_img(a['kind'], a['pose']); nt = o.data.materials[0].node_tree
        G.setdefault('used', {})[hashlib.md5((a['kind'] + json.dumps(a['pose'], sort_keys=True, default=str)).encode()).hexdigest()[:16]] = G['tick']
        if nt.nodes['img'].image is not im: nt.nodes['img'].image = im
        nt.nodes['tint'].inputs[7].default_value = (*a.get('tint', (1, 1, 1)), 1); nt.nodes['em'].inputs['Strength'].default_value = a.get('glow', 1.0)
        P = a['P']; o.location = P; d = Vector(cam_loc) - Vector(P)
        o.rotation_euler = (0, math.radians(a.get('rot', 0)), math.atan2(d.y, d.x) - math.pi / 2)
        if a.get('lie'): o.rotation_euler = (math.radians(-90), 0, math.atan2(d.y, d.x) - math.pi / 2); o.location = (P[0], P[1], P[2] + 0.06)
        o.scale = (hm * asp, 1, hm); o.hide_render = False
    for o in G.get('cards', [])[len(actors):]: o.hide_render = True


# ------------------------------------------------------------------ droplets / foam / glow (3D effect pools)
def fx_setup():
    G['drop_m'] = flat('dropm', (0.92, 0.96, 1.0), 0.15, emit=0.6)
    G['spark_m'] = flat('sparkm', (1.0, 0.7, 0.3), 0.3, emit=25)
    G['drip_m'] = flat('dripm', (0.6, 0.8, 1.0), 0.05, emit=0.8)
    me = bpy.data.meshes.new('drop'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(me); bm.free()
    G['drop_mesh'] = me
    # foam: radial alpha disc
    m, nt, P = B.nodes_mat('foamdisc'); nt.nodes.remove(P); tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector']); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; nt.links.new(gr.outputs['Fac'], ml.inputs[0]); nt.links.new(nz.outputs['Fac'], ml.inputs[1])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.05; rr.inputs['From Max'].default_value = 0.3; nt.links.new(ml.outputs[0], rr.inputs['Value'])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.name = 'amt'; am.inputs[1].default_value = 1.0; nt.links.new(rr.outputs[0], am.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.92, 0.95, 1, 1); em.inputs['Strength'].default_value = 0.9
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(am.outputs[0], ms.inputs['Fac'])
    nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    G['foam_m'] = m
    # glow wave strip along the deck: strength = gain * exp(-((x - xw) / w)^2)
    m, nt, P = B.nodes_mat('glowwave'); nt.nodes.remove(P); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.name = 'xw'; nt.links.new(sp.outputs['X'], sub.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 2.5; nt.links.new(sub.outputs[0], dv.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'MULTIPLY'; nt.links.new(dv.outputs[0], pw.inputs[0]); nt.links.new(dv.outputs[0], pw.inputs[1])
    ng = nt.nodes.new('ShaderNodeMath'); ng.operation = 'MULTIPLY'; ng.inputs[1].default_value = -1; nt.links.new(pw.outputs[0], ng.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; nt.links.new(ng.outputs[0], ex.inputs[0])
    gn = nt.nodes.new('ShaderNodeMath'); gn.operation = 'MULTIPLY'; gn.name = 'gain'; gn.inputs[1].default_value = 0.0; nt.links.new(ex.outputs[0], gn.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.55, 0.2, 1); nt.links.new(gn.outputs[0], em.inputs['Strength'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    o = plane((0, 0, 0), 29.8, 3.6, m); o.name = 'glowstrip'; o.hide_render = True; o.visible_shadow = False; G['glow'] = o; G['glow_m'] = m


def place_dots(name, P, R, mat):
    pool = G.setdefault(name, [])
    if name + '_mesh' not in G: me = G['drop_mesh'].copy(); me.materials.append(mat); G[name + '_mesh'] = me
    for i, (p, r) in enumerate(zip(P, R)):
        while len(pool) <= i:
            o = bpy.data.objects.new(f'{name}{len(pool)}', G[name + '_mesh']); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; pool.append(o)
        o = pool[i]; o.location = tuple(float(v) for v in p); o.scale = (float(r),) * 3; o.hide_render = False
    for o in pool[len(P):]: o.hide_render = True


def place_foam(F):
    """F: list of (center, rx, ry, amount)."""
    pool = G.setdefault('foam', [])
    for i, (c, rx, ry, a) in enumerate(F):
        while len(pool) <= i:
            o = plane((0, 0, 0), 2.0, 2.0, G['foam_m'].copy()); o.visible_shadow = False; pool.append(o)
        o = pool[i]; o.location = (c[0], c[1], 0.03); o.scale = (rx, ry, 1); o.hide_render = False
        o.data.materials[0].node_tree.nodes['amt'].inputs[1].default_value = a
    for o in pool[len(F):]: o.hide_render = True


def set_glow(xw, gain, d=0.0):
    o = G.get('glow')
    if o is None: return
    o.hide_render = gain <= 0.01; o.location = (0, 0, YD + 0.05 + d * 0.9)
    nt = G['glow_m'].node_tree; nt.nodes['xw'].inputs[1].default_value = xw; nt.nodes['gain'].inputs[1].default_value = gain


# ------------------------------------------------------------------ cast logic (pure python)
def blink(k, at, eyes='open'): return {0: 'half', 1: 'closed', 2: 'half'}.get(k - at, eyes)
RIF = dict(hold='rifle', arm_r=(-75, 0.55, 0.25))
def march(step, **kw): d = dict(RIF, legs=(-0.13, 0.13) if step % 2 else (0.13, -0.13)); d.update(kw); return d
SCARED = dict(eyes='wide', mouth='O', arm_l=(120, 0.7, 0.2), arm_r=(60, 0.7, 0.2))
def scared(step): return dict(SCARED, legs=(-0.15, 0.15) if step % 2 else (0.15, -0.15))


def talk(f, rest='smile'):
    if 'rms' not in G:
        import bridge_video_3d as BV; G['rms'] = BV._rms()
    import pilots_video_3d as PV
    PV.RMS = G['rms']; return PV.talk(f, rest)


def deck_z(x, d): return YD + d * math.sin(math.pi * min(max((x - XA) / (XB - XA), 0), 1)) if XA <= x <= XB else YD
def bounce(t, a, per=0.82): return a * math.sin(2 * math.pi * t / per)


def column(front, t, rows=18, d=0.0, pose='march', rio_pose=None, per=0.41, drop=None, keep=None, tint=(1, 1, 1), loose=False, seed=3, z0=0.0):
    rng = np.random.default_rng(seed); jit = rng.normal(0, 0.12, (rows, 4, 2)); ph = rng.uniform(0, 1, (rows, 4)); out = []
    for i in range(rows):
        for j, y in enumerate(COLS):
            x = front - i * 0.95; yy = y; st = int(t / per)
            if loose: x += jit[i, j, 0] * 2.5; yy += jit[i, j, 1]; st = int(t / per + ph[i, j] * 2)
            z = deck_z(x, d) + z0
            if drop is not None and x > 0:
                a, fall = drop; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                x, z = x * ca, YD - x * sa; z -= fall * (0.5 + 0.5 * math.sin(i * 1.7 + j)); z = max(z, -0.5)
            if keep and not keep(x, yy): continue
            rio = (i, j) == RIO_AT
            if rio and rio_pose is not None: p = rio_pose
            elif pose == 'march': p = march(st)
            elif pose == 'scared': p = scared(st)
            elif pose == 'grin': p = march(st, eyes='half', mouth='smile')
            else: p = pose
            out.append(dict(kind='rio' if rio else 'sol', P=(x, yy, z), pose=p, tint=tint))
    return out


def rio_pos(front, d=0.0): x = front - 0.95; return (x, COLS[2], deck_z(x, d))


def spray(t, P0, n=220, seed=17, power=1.0):
    if t <= 0: return [], []
    rr = np.random.default_rng(seed); v = np.stack([rr.normal(0, 2.2, n), rr.normal(0, 1.8, n), rr.uniform(3, 10, n) * power], 1)
    tau = t * rr.uniform(0.7, 1.1, n)[:, None]; P = np.asarray(P0, float) + v * tau + np.array([0, 0, -4.9]) * tau ** 2
    ok = P[:, 2] > 0.02; return list(P[ok]), list(rr.uniform(0.05, 0.14, n)[ok])


def crown(t, P0, R0=1.4, n=90, seed=9):
    if not 0 < t < 2.2: return [], []
    rr = np.random.default_rng(seed); a = rr.uniform(0, 2 * math.pi, n); vz = rr.uniform(2.5, 7.5, n); vr = rr.uniform(1.0, 2.6, n)
    tau = t * rr.uniform(0.85, 1.1, n); z = vz * tau - 4.9 * tau ** 2; rad = R0 + vr * tau; ok = z > 0.02
    P = np.stack([P0[0] + rad * np.cos(a), P0[1] + rad * np.sin(a), z], 1)[ok]; return list(P), list(rr.uniform(0.06, 0.13, n)[ok])


def swimmers(t, t_in, spots, rio=None, k=0, out=None, foam=None):
    for i, (x, y) in enumerate(spots):
        up = ease((t - t_in - 0.12 * i) / 0.5)
        if up <= 0: continue
        z = -0.5 + 0.55 * up + 0.05 * math.sin(t * 3 + i); foam.append(((x, y), 0.55, 0.55, 0.7 * up))
        is_rio = rio is not None and i == rio[0]
        pose = rio[1] if is_rio else dict(eyes=blink(k, 7 + i * 9, 'open'), mouth=('O', 'flat', 'smile')[i % 3])
        out.append(dict(kind='rio' if is_rio else 'sol', P=(x, y, z), pose=dict(pose, head=True)))


# ------------------------------------------------------------------ shots: each returns a state dict
def S(cam, tgt, lens, actors=(), roll=0.0, d=0.0, drop=0.0, dots=None, foam=None, sparks=None, drips=None, glow=None, post=None, extra=None):
    return dict(cam=cam, tgt=tgt, lens=lens, roll=roll, actors=list(actors), d=d, drop=drop, dots=dots or ([], []), foam=foam or [],
                sparks=sparks or ([], []), drips=drips or ([], []), glow=glow, post=post or {}, extra=extra)


def shake(t, a):
    """Ricks rule: zero camera shake. Big moments get a slow roll instead (up to ~7 deg/s), no jitter."""
    return (0.0, 0.0, 0.0), a * 2.5 * math.sin(t * 2.2)


def addv(a, b): return tuple(x + y for x, y in zip(a, b))


def s1(u, k, f, t):         # hook: close on the boots at the far end, the deck snaps and swings down, fast pull-out + crane down + dutch roll
    a = 55 * ease((t - 0.6) / 1.0) if t > 0.6 else 0.0; e = ease((t - 0.45) / 1.15)
    cam = lerpv((5.0, 3.0, 4.7), (-11.5, 15.0, 6.6), e); tgt = lerpv((9.5, 0.0, 4.0), (3.0, 0, 2.6), e)
    sh, r = shake(t, 1.2 if 0.6 < t < 1.1 else 0); fall = max(0.0, t - 1.0) * 3.0
    act = column(9.5 + 0.9 * t, t, rows=12, pose='march' if t < 0.7 else 'scared', rio_pose=scared(int(t / 0.41)) if t >= 0.7 else march(int(t / 0.41)), drop=(a, fall))
    P1, R1 = spray(t - 1.45, (6, 0, 0)); P2, R2 = crown(t - 1.45, (6, 0, 0))
    fo = [((6, 0), 1.4 + 1.2 * min(t - 1.45, 1.5), 1.4 + 1.2 * min(t - 1.45, 1.5), 0.8)] if t > 1.45 else []
    return S(addv(cam, sh), tgt, lerp(24, 22, e), act, roll=lerp(0, -6, e) + r, drop=a, dots=(P1 + P2, R1 + R2), foam=fo, post=dict(snap=0.65))


def s2(u, k, f, t):         # splash: push in low over the water, heads pop up
    e = ease(u); tt = t - 1.45; P1, R1 = spray(tt, (6, 0, 0), power=1.2); P2, R2 = crown(tt, (6, 0, 0)); act = []; fo = [((6, 0), 3.5, 3.0, 0.7)]
    swimmers(t, 2.6, [(3.0, 3.5), (5.5, 1.0), (1.2, 5.8), (4.0, 5.0), (6.8, 2.6)], rio=(2, dict(eyes='wide', mouth='O')), k=k, out=act, foam=fo)
    return S(lerpv((-6, 16, 1.5), (-1.5, 10.5, 1.0), e), lerpv((5, 1, 0.8), (3.5, 3.5, 0.5), e), 24, act, drop=55, dots=(P1 + P2, R1 + R2), foam=fo)


def s3(u, k, f, t):         # 1831: high crane down onto the intact bridge, the column marches in on the left bank
    e = ease(u); fr = -21.0 + 1.0 * (t - 4.0)
    return S(lerpv((-46, 20, 26), (-36, 14, 13.5), e), lerpv((-12, 0, 4), (-18.5, 0, 3.8), e), 24, column(fr, t))


def s4(u, k, f, t):         # Broughton, 5 years old: arc round the left tower, then tilt up the chain to the tower top
    e = ease(u); fr = -18.5 + 1.0 * (t - 5.28); rp = rio_pos(fr); up = ease((u - 0.35) / 0.65)       # v6: medium on Rio first, then tilt up the tower
    cam = lerpv((rp[0] - 1.4, rp[1] + 2.5, rp[2] + 1.5), (rp[0] - 2.4, rp[1] + 4.6, rp[2] + 0.6), e)
    tgt = lerpv((rp[0], rp[1], rp[2] + 1.15), (-16, 0, 10.8), up)
    keep = lambda x, y: not (x < rp[0] - 0.3 and y > 0.0 and x > rp[0] - 4.0)
    return S(cam, tgt, lerp(28, 22, e), column(fr, t, rows=10, rio_pose=march(int(t / 0.41), eyes=blink(k, 22), mouth=talk(f, 'smile')), keep=keep))


def s5(u, k, f, t):         # carts and horses: truck along with the cart
    x = lerp(-2.0, -9.5, u)
    return S((x - 1.6, 6.4, 4.7), (x - 0.6, -0.4, 4.3), 26, [dict(kind='horse', P=(x, -0.4, YD), pose=dict(k=int(t / 0.22) % 2))])


def s6(u, k, f, t):         # perfect step: side truck with the column, Rio in the front rows
    fr = -6.0 + 1.0 * (t - 11.24)
    return S((fr - 2.0, 7.2, 5.4), (fr - 3.2, 0, 4.0), 28, column(fr, t, rio_pose=march(int(t / 0.41), eyes=blink(k, 30), mouth='smirk')))


BEATS = (13.32, 13.72, 14.10, 14.56)
def s7(u, k, f, t):         # left, right, left, right: low ground-level close, the deck kicks on every word
    kick = max([math.exp(-(t - b) * 14) for b in BEATS if t >= b] + [0]); st = sum(t >= b for b in BEATS); e = ease(u)
    fr = -5.4 + 0.6 * (t - 13.32)                                    # v6: INSERT - plank-level close on the front boots stamping
    return S(addv(lerpv((fr + 1.1, 0.25, YD + 0.32), (fr + 0.8, 0.15, YD + 0.3), e), (0, 0, 0.04 * kick)), (fr - 1.6, 0.5, YD + 0.42), 24,
             column(-5.4 + 0.6 * (t - 13.32), t, rows=8, pose=march(st), rio_pose=march(st, mouth='smirk')), d=-0.05 * kick)


def s8(u, k, f, t):         # four men wide: crane up over the column
    e = ease(u); fr = -3.8 + 1.0 * (t - 15.08)
    return S(lerpv((fr - 2.0, 4.8, 6.4), (fr - 4.5, 4.2, 8.0), e), (fr - 6.5, 0, 3.5), 26, column(fr, t))   # v6: high 3/4, closer, less water


def s9(u, k, f, t):         # the bridge starts to bounce: wide side view, pan along
    e = ease(u); d = bounce(t, lerp(0.12, 0.32, u)) * 1.3
    return S(lerpv((-1, 5.6, 4.4), (3.5, 5.4, 4.3), e), lerpv((-1.5, 0, 4.0), (2.5, 0, 4.0), e), 26, column(4.0 + 1.0 * (t - 17.96), t, d=d), d=d, post=dict(creak=d))   # v6: closer


def front10(t): return -1.6
def s10(u, k, f, t):        # thought it was fun: front rows grin, camera rides the bounce
    b = bounce(t, 0.2); e = ease(u)
    return S(lerpv((1.8, 1.4, 4.1 + b * 0.8), (1.3, 1.0, 4.05 + b * 0.8), e), (-6, -0.4, 5.0), 24,
             column(front10(t), t, d=b, pose='grin', rio_pose=march(int(t / 0.41), eyes='half', mouth='smile')), d=b)


def clear_front(rp): return lambda x, y: not (x > rp[0] + 0.3 and abs(y - rp[1]) < 1.0)


def s11(u, k, f, t):        # whistling: push in on Rio
    b = bounce(t, 0.22); e = ease(min(u / 0.7, 1)); rp = rio_pos(front10(t), b); head = (rp[0], rp[1], rp[2] + 1.25)
    return S(lerpv((1.3, 1.0, 4.05 + b * 0.8), (rp[0] + 1.9, rp[1] + 0.35, rp[2] + 1.45 + b * 0.5), e), lerpv((-6, -0.4, 5.0), head, e), lerp(24, 30, e),
             column(front10(t), t, d=b, pose='grin', rio_pose=march(int(t / 0.41), eyes=blink(k, 20, 'half'), mouth='O'), keep=clear_front(rp)), d=b)


def s12(u, k, f, t):        # stamped even harder: big bounce, low 3/4 with shake
    d = bounce(t, lerp(0.3, 0.45, u)); e = ease(u); sh, r = shake(t, 0.7)
    return S(addv(lerpv((0.2, 4.4, 5.1), (0.8, 3.6, 4.8), e), sh), (-4.5, 0, 4.0), 24, column(-2.0 + 0.5 * (t - 22.44), t, d=d, pose='grin', per=0.36), d=d, roll=r)


def s13(u, k, f, t):        # a bolt snapped (bolt set): crack glows, snap, nut flies, sparks, red flash
    snap = 25.72; q = max(0.0, t - snap); e = ease(u); sh, r = shake(t, 0.3 * ease((t - 25.3) / 0.4) if t < snap else 1.4 * math.exp(-q * 3))
    sp = ([], [])
    if q > 0:
        rr = np.random.default_rng(5); m = 50; v = np.stack([rr.normal(0, 1.2, m), rr.normal(0.6, 0.8, m), rr.uniform(0.5, 2.5, m)], 1)
        v[:, 0] += 1.2; P = np.array([1.6, 2.4, 2.95]) + v * q + np.array([0, 0, -4.9]) * q * q; sp = (list(P), [0.012 * max(0, 1 - q * 1.5)] * m)
    nut = None if q <= 0 else ((1.5 + 2.4 * q, 2.36 + 0.5 * q, 2.95 + 2.2 * q - 4.9 * q * q), 900 * q)
    return S(addv(lerpv((2.9, 4.9, 3.7), (2.3, 4.0, 3.35), e), sh), (1.55, 2.3, 2.95), 32, roll=-8 + r, sparks=sp,
             extra=dict(crack=ease((t - 24.95) / 0.75), nut=nut), post=dict(red=0.35 * math.exp(-q * 5) if q > 0 else 0))


def s14(u, k, f, t):        # one whole end dropped into the river: wide pull-back
    a = 55 * ease((t - 26.3) / 1.5); e = ease(u); sh, r = shake(t, 0.8 if 26.3 < t < 26.9 else 0); fall = max(0.0, t - 26.9) * 3.0
    act = column(9.0, t, rows=16, pose='scared' if t > 26.25 else 'march', rio_pose=scared(int(t / 0.41)), drop=(a, fall), keep=lambda x, y: x > -14.5)
    P1, R1 = spray(t - 27.7, (6, 0, 0), power=1.3); P2, R2 = crown(t - 27.7, (6, 0, 0))
    fo = [((6, 0), 1.4 + 1.2 * min(t - 27.7, 1.5), 1.4 + 1.2 * min(t - 27.7, 1.5), 0.8)] if t > 27.7 else []
    return S(addv(lerpv((-17, 17, 7.5), (-30, 26, 12), e), sh), lerpv((4, 0, 2.5), (2, 0, 2), e), 24, act, drop=a, dots=(P1 + P2, R1 + R2), foam=fo, roll=r)


SPOTS = [(1.0, 5.0), (3.5, 3.2), (-2.6, 6.2), (2.2, 8.4), (5.6, 1.8), (-1.5, 7.5), (0.2, 9.6), (4.4, 5.6)]
def s15(u, k, f, t):        # dozens went down, nobody died: low over the water, push in to Rio, he pops up and smiles
    e = ease(u); act = []; fo = [((6, 0), 4.0, 3.4, 0.55 * (1 - 0.5 * u))]
    swimmers(t, 28.5, SPOTS[:5] + SPOTS[6:], k=k, out=act, foam=fo)
    swimmers(t, 30.05, [SPOTS[5]], rio=(0, dict(eyes=blink(k, 70, 'open'), mouth='smile' if t > 30.6 else 'O')), k=k, out=act, foam=fo)
    return S(lerpv((-9, 17, 1.4), (-2.5, 11.0, 0.75), e), lerpv((4, 2, 0.6), (-1.5, 7.5, 0.35), e), lerp(24, 30, e), act, drop=55, foam=fo)


def s16(u, k, f, t):        # 20 men hurt + how can boots break a bridge? wet soldiers, push in to Rio, he shrugs
    e = ease(u); wet = (0.9, 0.94, 1.0); act = []
    for (x, y) in ((-21.0, 4.3), (-19.0, 6.6)): act.append(dict(kind='sol', P=(x, y, YD), pose=dict(eyes='closed', mouth='flat'), lie=True, tint=wet))
    for i, (x, y) in enumerate(((-22.8, 5.0), (-19.6, 4.6), (-23.6, 7.6))):
        act.append(dict(kind='sol', P=(x, y, YD), pose=dict(eyes=blink(k, 20 + i * 31, 'half'), mouth='flat', arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2)), tint=wet))
    rio = dict(eyes=blink(k, 40, 'half'), mouth=talk(f, 'flat'), arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2)) if t < 34.3 else \
        dict(eyes='half', mouth=talk(f, 'smirk'), arm_l=(160, 0.6, 0.5), arm_r=(20, 0.6, 0.5))
    act.append(dict(kind='rio', P=(-21.4, 6.9, YD), pose=rio, tint=wet))
    dr = []
    for i, (x, y) in enumerate(((-22.8, 5.0), (-19.6, 4.6), (-21.4, 6.9))):
        for j in range(3): ph = (t * 1.4 + j / 3 + i * 0.37) % 1; dr.append((x + 0.15 * (j - 1), y, YD + 1.0 - 1.0 * ph * ph))
    e = ease(min(u / 0.75, 1))
    return S(lerpv((-24.6, 11.0, 5.4), (-22.6, 9.4, 4.6), e), lerpv((-20.6, 5.2, 3.9), (-21.4, 6.9, 4.1), e), lerp(30, 34, e), act, drop=55,   # v6: closer
             drips=(dr, [0.025] * len(dr)))


def s17(u, k, f, t):        # DUSK: the empty bridge sways; a warm glow wave starts running along the deck (slow wide orbit)
    d = bounce(t, 0.2, per=1.6); e = ease(u)                                     # v6: low on the deck, the bridge fills the frame
    return S(lerpv((-9.5, 1.3, YD + 1.5), (-7.0, 1.0, YD + 1.25), e), lerpv((6, -0.4, YD + 1.2), (6, -0.2, YD + 0.9), e), 24, d=d,
             glow=(XA + ((t * 9) % 40), 3.0 * ease((t - 37.4) / 0.8)), roll=lerp(-3, 2, e))


PIV = (31.6, 6.0, 6.48); ROPE = 2.5
def swing_state(t):
    T = 2.2; A_ = math.radians(lerp(12, 30, ease((t - 39.98) / 3.1))); th = A_ * math.sin(2 * math.pi * (t - 39.98) / T); return th, A_


def s18(u, k, f, t):        # push a swing at the right moment: Rio on a tree swing goes higher every time (side view tracking the swing)
    th, A_ = swing_state(t); seat = (PIV[0] + ROPE * math.sin(th), PIV[1], PIV[2] - ROPE * math.cos(th))
    back = math.sin(2 * math.pi * (t - 39.98) / 2.2) < -0.8
    push = dict(eyes='open', mouth='smile', arm_l=(-20, 0.75, 0.2), arm_r=(-10, 0.75, 0.2)) if back else dict(eyes='open', mouth='smile', arm_l=(-110, 0.7, 0.2), arm_r=(-70, 0.7, 0.2))
    act = [dict(kind='sol', P=(PIV[0] - ROPE * math.sin(A_) - 0.55, 6.3, YD), pose=push),
           dict(kind='rio', P=(seat[0], seat[1] - 0.05, seat[2] - 0.42), pose=dict(legs='sit', eyes='open', mouth=talk(f, 'smile'), arm_l=(150, 0.6, 0.2), arm_r=(30, 0.6, 0.2)), rot=-math.degrees(th) * 0.6)]
    cx = lerp(PIV[0], seat[0], 0.35)
    return S((cx, 2.2, 5.0), (cx, 6, 4.8), 24, act, extra=dict(swing=th))


def s19(u, k, f, t):        # 74 men stepping together: the column marches at the camera, low front dolly back
    e = ease(u); return S(lerpv((1.2, -0.3, 3.65), (3.6, -0.4, 3.75), e), (-8, 0.2, 4.4), 22, column(-3.6 + 0.8 * (t - 43.12), t))


def s20(u, k, f, t):        # pushing at exactly the right moment: wide, glow on each step, bounce grows
    e = ease(u); d = bounce(t, lerp(0.18, 0.4, u)) * 1.3; pulse = math.exp(-((t % 0.41) / 0.12))
    return S(lerpv((5, 8.2, 5.0), (0, 8.6, 4.9), e), lerpv((2, 0, 4.1), (0, 0, 4.1), e), 24, column(5.5 + 0.9 * (t - 44.82), t, d=d), d=d,   # v6: closer
             glow=(0.0, 1.6 * pulse), extra=dict(wide_glow=True), post=dict(creak=d))


def s21(u, k, f, t):        # again and again until something had to give: huge bounce, soldiers scared (3/4 with roll shake)
    d = bounce(t, 0.45); e = ease(u); sh, r = shake(t, 0.9)
    return S(addv(lerpv((0.5, 6.8, 5.0), (-1.2, 6.0, 4.6), e), sh), (-3.2, 0, 4.0), 26,
             column(-2.0, t, d=d, pose='scared' if t > 47.8 else 'grin', rio_pose=scared(int(t / 0.41)) if t > 47.8 else None), d=d, roll=r + 3 * math.sin(t * 4))


def s22(u, k, f, t):        # that's called resonance: close on Rio, glow behind
    e = ease(min(u / 0.65, 1)); rp = rio_pos(front10(t)); head = (rp[0], rp[1], rp[2] + 1.2)
    act = column(front10(t), t, pose=dict(RIF, eyes='half', mouth='flat'), rio_pose=dict(RIF, eyes=blink(k, 14), mouth=talk(f)), keep=clear_front(rp))
    return S(lerpv((rp[0] + 2.2, rp[1] + 0.5, rp[2] + 1.5), (rp[0] + 1.6, rp[1] + 0.3, rp[2] + 1.4), e), head, 30, act, glow=(-6.0, 2.5))


def s23(u, k, f, t):        # new rule, break step: the officer raises a hand, then the soldiers walk past him out of step (pull back + truck)
    e = ease(u); op = (-17.0, -1.3, YD); hand = t > 51.0
    act = column(-19.0 + 1.2 * max(0.0, t - 51.8), t, rows=10, loose=True, per=0.5)
    act.append(dict(kind='off', P=op, pose=dict(eyes=blink(k, 50, 'open'), mouth=talk(f, 'flat') if hand else 'flat', arm_l=(-110, 0.7, 0.2),
                                                   arm_r=(150, 0.7, 0.2) if hand else (-70, 0.7, 0.2))))
    return S(lerpv((-23.5, -5.2, 4.7), (-27, -7.6, 5.6), e), lerpv((-17.0, -1.3, 4.1), (-15.5, 0.0, 4.0), e), lerp(36, 32, e), act)


def s24(u, k, f, t):        # London (london set): push in on the stone arch bridge and the blank plate, troops stroll past out of step
    e = ease(u); return S(lerpv((-8, -27, 13.5), (-13, -15, 7.5), e), lerpv((-14, 0, 3), (-18, -3, 4.2), e), 26,
                          column(-16.5 + 1.0 * (t - 55.4), t, rows=8, loose=True, seed=5, per=0.5, z0=0.41))


def rio_x(t): return -6.0 + 1.1 * (min(t, 62.55) - 59.98)


def s25(u, k, f, t):        # if you march across a bridge: Rio alone, side truck
    d = bounce(t, lerp(0.05, 0.14, u), per=0.8); x = rio_x(t)
    return S((x + 0.7, 3.7, 4.6 + d * 0.3), (x - 0.3, 0.45, 4.3), 28, [dict(kind='rio', P=(x, 0.45, deck_z(x, d)), pose=march(int(t / 0.4), eyes=blink(k, 25), mouth=talk(f, 'smirk')))], d=d)


def s26(u, k, f, t):        # the bridge might start marching with you: push in, it bounces, he freezes, winks
    a = min(0.6, 0.12 + 0.5 * (t - 61.58)); b = bounce(t, a, per=0.8) if t < 62.55 else 0.0; x = rio_x(t); e = ease(u)
    if t < 62.55: pose = march(int(t / 0.4), eyes=blink(k, 10), mouth=talk(f, 'smirk'))
    elif t < 62.95: pose = dict(RIF, eyes='wide', mouth='O')
    else: pose = dict(RIF, eyes='open', mouth='smirk', brows='one_up', fx=('wink',))
    P = (x, 0.45, deck_z(x, b)); sh, r = shake(t, 0.5 if 62.55 < t < 62.95 else 0)
    return S(addv(lerpv((x + 3.0, 1.0, 4.6), (x + 1.7, 0.7, 4.45), e), sh), (x, 0.45, P[2] + 1.15), lerp(26, 30, e), [dict(kind='rio', P=P, pose=pose)], d=b, roll=r)


SHOT_FN = {'1': s1, '2': s2, '3': s3, '4': s4, '6': s5, '7': s6, '8': s7, '9': s8, '10': s9, '11': s10, '12': s11, '13': s12, '14': s13,
           '15': s14, '16': s15, '18': s16, '20': s17, '22': s18, '23': s19, '24': s20, '25': s21, '26': s22, '27': s23, '29': s24,
           '31': s25, '32': s26}
SETS = {'14': 'bolt', '20': 'dusk', '29': 'london'}


def set_of(name): return SETS.get(name, 'day')


def shots():
    import csv
    rows = list(csv.DictReader(open(os.path.join(HERE, '..', 'rio_clips/bridge_scene/shot_list_v3.csv'))))
    return [(r['fn'], int(round(float(r['start_s']) * FPS)), int(round(float(r['end_s']) * FPS)), r['transition_out']) for r in rows]


# ------------------------------------------------------------------ head turns (pass 42: Ricks heads turn to look at the speaker / action)
TURN_F = 6                                                     # a turn takes ~6 eased frames, then a 3-frame blink hides the swap
QUIET = ('line', 'flat', 'smile', 'smirk', 'O', None)


def _turn_plan(key, rio):
    """Per-actor schedule: list of (start_time, mode). Modes: 'focus' (look at Rio / the action), 'cam', 'other' (glance away)."""
    pl = G.setdefault('plans', {})
    if key not in pl:
        r = random.Random(key); t = -r.uniform(0, 1.5); out = []
        while t < 80:
            m = r.choices(('focus', 'cam', 'other'), (0.4, 0.45, 0.15) if rio else (0.5, 0.3, 0.2))[0]
            out.append((t, m)); t += r.uniform(1.0, 2.3)
        pl[key] = out
    return pl[key]


def _talking(f):
    try: return any(talk(f + j, 'line') not in QUIET for j in range(-5, 6, 2))
    except Exception: return False


def add_heads(s, name, f):
    """Give every character a head turn: face slides on the head (0.14 head widths), head tilts, pupils lead, blink after the turn."""
    t = f / FPS; acts = s['actors']; cam = Vector(s['cam']); fw = (Vector(s['tgt']) - cam).normalized(); right = fw.cross(Vector((0, 0, 1))).normalized()
    rio = next((a for a in acts if a.get('kind') == 'rio'), None)
    for i, a in enumerate(acts):
        if not (a.get('kind') in ('rio', 'sol', 'off') or a.get('kind', '').startswith('vil')) or a.get('lie'): continue
        p = a['pose']
        if not isinstance(p, dict) or p.get('fx') or 'slide' in p: continue
        isr = a['kind'] == 'rio'; P = Vector(a['P'])
        focus = Vector(s['tgt']) if (isr or rio is None) else Vector(rio['P'])
        def target(mode):
            if mode == 'cam': return 0.0
            dx = (focus - P).dot(right)
            if abs(dx) < 0.25: dx = (1 if (i % 2) else -1) * 0.6                    # focus straight ahead: look to a neighbour
            v = -math.copysign(min(1.0, abs(dx) / 0.8), dx) * 0.14                 # cards show the image mirrored -> minus
            return -v if mode == 'other' else v
        plan = _turn_plan(f'{name}:{i}:{a["kind"]}', isr)
        j = max(k for k, (ts, _) in enumerate(plan) if ts <= t) if plan[0][0] <= t else 0
        if isr and _talking(f):                                                    # Rio looks at the viewer while he talks
            cur, prev, tc = 0.0, 0.0, -9
        else:
            cur = target(plan[j][1]); prev = target(plan[j - 1][1]) if j > 0 else cur; tc = plan[j][0]
        q = (t - tc) * FPS / TURN_F
        if q < 1: v = lerp(prev, cur, ease(q)); tilt = 9 * math.sin(math.pi * min(max(q, 0), 1)) * (1 if cur > prev else -1)
        else: v = cur; tilt = 3 * (1 if cur > 0 else -1 if cur < 0 else 0)
        np_ = dict(p); np_['slide'] = round(v / 0.02) * 0.02; np_['tilt'] = float(round(tilt / 2) * 2)
        np_['look'] = round(max(-1, min(1, cur / 0.14)) * 2) / 2
        fb = int(round((q - 1) * TURN_F)) if cur != prev else -1                   # frames since the turn ended
        if 0 <= fb <= 2 and p.get('eyes', 'open') not in ('closed', 'wide'): np_['eyes'] = ('half', 'closed', 'half')[fb]
        a['pose'] = np_
    for i, a in enumerate(acts):                                                   # idle life on every character: no paper cut-outs standing still
        if not (a.get('kind') in ('rio', 'sol', 'off') or a.get('kind', '').startswith('vil')) or a.get('lie') or not isinstance(a['pose'], dict): continue
        life(a, f'{name}:{i}:{a["kind"]}', t, f)
    return s


GESTURES = [(-115, 0.75, 0.0), (-100, 0.72, 0.2), (-140, 0.7, 0.3), (150, 0.62, 0.45), (-160, 0.62, 0.3), (-115, 0.75, 0.0)]


def life(a, key, t, f):
    """Breathing bob, body sway, random blinks, arm swing on the march, hand gestures and chatting when standing."""
    r = random.Random(key + 'life'); ph = r.uniform(0, 6.3); p = dict(a['pose'])
    x, y, z = a['P']; a['P'] = (x, y, z + 0.012 * math.sin(2 * math.pi * t / 1.7 + ph))
    a['rot'] = a.get('rot', 0) + 2.0 * math.sin(2 * math.pi * t / 2.6 + ph)                # weight shift / sway
    per = r.uniform(2.2, 4.5); k = int(round(((t + ph) % per) * FPS))                    # own blink rhythm
    if k <= 2 and p.get('eyes', 'open') in ('open', 'half'): p['eyes'] = ('half', 'closed', 'half')[k]
    marching = isinstance(p.get('legs'), tuple) and abs(p['legs'][0]) > 0.05
    scared = p.get('eyes') == 'wide'
    if marching and 'arm_l' not in p: p['arm_l'] = (-100, 0.72, 0.2) if p['legs'][0] > 0 else (-128, 0.72, 0.2)   # arm swings with the step
    elif not marching and not scared and 'arm_l' not in p:
        g = GESTURES[int((t + ph * 3) / r.uniform(1.4, 2.6)) % len(GESTURES)]; p['arm_l'] = g
    if not marching and not scared and p.get('mouth', 'line') in ('line', 'flat', 'smile') and a['kind'] != 'rio':
        cyc = (t + ph) % 6.0                                                             # chat with a neighbour now and then
        if cyc < 1.4: p['mouth'] = ('open', 'small', 'line', 'teeth', 'small', 'line')[int(t * FPS / 3) % 6]
    a['pose'] = p


LIFT = {'3': 6.0}                                              # travel 3->4 passed through a tree: go over it
DISS = 6                                                       # dissolve length in the editor (frames)
VIL = [('vil1', -18.4, -3.2), ('vil2', -19.2, -4.0), ('vil3', -18.0, 4.0), ('vil4', 18.4, 3.5), ('vil5', 19.0, -3.6), ('vil2', -23.5, -6.5),
       ('vil1', 22.6, 6.4), ('vil4', -18.8, -5.5), ('vil5', 19.6, 4.8), ('vil3', 20.2, -2.2), ('vil2', 23.8, -5.4), ('vil5', -24.5, -3.0)]


def villagers():
    """Townspeople on the banks watching the soldiers: real cast cards with head turns and idle life (were flat still pictures)."""
    return [dict(kind=k, P=(x, y, YD), pose={}) for k, x, y in VIL]


TF = 18                                                         # half-length of a camera 'move' between two shots in the same set


def state_at(sh, f):
    """Shot content for frame f; on a 'move' cut inside one set, the camera travels from A's end pose to B's start pose."""
    i = max(j for j, s in enumerate(sh) if s[1] <= f); name, f0, f1, _ = sh[i]
    def st(j, ff):
        nm, a0, a1, _ = sh[j]; n = a1 - a0; k = ff - a0
        if j > 0 and (sh[j - 1][3] in ('dissolve', 'whip') or set_of(sh[j - 1][0]) != set_of(nm)):   # Ricks: camera still during a dissolve
            u = min(max((k - DISS) / max(n - 1 - DISS, 1), 0), 1)
        else: u = min(max(k / max(n - 1, 1), 0), 1)
        return SHOT_FN[nm](u, k, ff, ff / FPS)
    s = st(i, f)
    if set_of(name) == 'day': s['actors'] = s['actors'] + villagers()
    for j in range(len(sh) - 1):
        n0 = sh[j + 1][1]; w = f - n0
        if sh[j][3] == 'move' and -TF <= w < TF and set_of(sh[j][0]) == set_of(sh[j + 1][0]):
            A_ = st(j, n0 - TF - 1); B_ = st(j + 1, n0 + TF); q = ease((w + TF + 0.5) / (2 * TF)); lift = math.sin(math.pi * q)
            s['cam'] = addv(lerpv(A_['cam'], B_['cam'], q), (0, 0, LIFT.get(sh[j][0], 1.6) * lift)); s['tgt'] = lerpv(A_['tgt'], B_['tgt'], q)
            s['lens'] = lerp(A_['lens'], B_['lens'], q); s['roll'] = lerp(A_['roll'], B_['roll'], q); s['post']['moveblur'] = lift
    return add_heads(s, name, f), name


# ------------------------------------------------------------------ set building
def build_set(which):
    if which == 'day':
        sc, M = B.build(); BP.prep_deck()
        bk = B.tex_mat('bark2', 'noise', (0.12, 0.08, 0.05), (0.28, 0.2, 0.13), scale=20, bump=0.5)
        cyl((32.6, 6.0, YD + 3.55), 0.17, 3.6, bk, rot=(0, math.radians(84), 0), v=12)
        # swing: two ropes + seat on a pivot empty (rotates about y)
        pv = bpy.data.objects.new('swingpiv', None); bpy.context.scene.collection.objects.link(pv); pv.location = (31.6, 6.0, 6.48)
        rm = flat('ropem', (0.36, 0.27, 0.16), 0.9); wm = flat('seatm', (0.45, 0.3, 0.16), 0.7)
        for dy in (-0.26, 0.26):
            r_ = cyl((31.6, 6.0 + dy, 6.48 - 1.25), 0.02, 2.5, rm, v=6); r_.parent = pv; r_.matrix_parent_inverse = pv.matrix_world.inverted()
        s_ = box((31.6, 6.0, 6.48 - 2.5), (0.3, 0.65, 0.05), wm); s_.parent = pv; s_.matrix_parent_inverse = pv.matrix_world.inverted()
        G['swing'] = pv
    elif which == 'dusk': sc, M = B.build(dusk=True); BP.prep_deck()
    elif which == 'bolt':
        sc, M = B.build(night=True)
        bm = flat('bolt', (0.32, 0.3, 0.28), 0.3, metal=1.0)
        box((1.5, 2.25, 2.95), (0.7, 0.08, 0.9), M['rust'])
        for dz in (-0.25, 0.25): cyl((1.5, 2.25, 2.95 + dz), 0.05, 0.1, bm, rot=(math.pi / 2, 0, 0), v=12)
        cyl((1.5, 2.5, 2.95), 0.07, 0.55, bm, rot=(math.pi / 2, 0, 0), v=16)
        G['nut'] = cyl((1.5, 2.36, 2.95), 0.17, 0.12, bm, rot=(math.pi / 2, 0, 0), v=6)
        cm = flat('crackm', (1, 0.45, 0.15), 0.5, emit=0.001); G['crack_m'] = cm
        for cx, cz, ang, ln in ((1.74, 3.08, 0.5, 0.26), (1.86, 3.22, -0.3, 0.18), (1.27, 2.78, 0.9, 0.2)):
            ck = box((cx, 2.30, cz), (ln, 0.012, 0.022), cm); ck.rotation_euler.y = ang
        rope([(1.5, 2.25, 3.4), (1.5, 2.25, 8)], 0.05, M['iron'])
        bpy.ops.object.light_add(type='SPOT', location=(0.6, 3.4, 4.0)); l = bpy.context.object; l.data.energy = 60; l.data.spot_size = math.radians(35); l.data.color = (1, 0.65, 0.4)
        l.rotation_euler = (Vector((1.5, 2.4, 2.95)) - l.location).to_track_quat('-Z', 'Y').to_euler()
    elif which == 'london':
        BP.london.__globals__['shoot'] = lambda *a, **k: None; BP.london(); sc = bpy.context.scene
    sc = bpy.context.scene
    for o in [o for o in bpy.data.objects if o.name.startswith('villager')]: bpy.data.objects.remove(o, do_unlink=True)   # live cast instead
    if 'chars' not in bpy.data.collections:
        ch = bpy.data.collections.new('chars'); sc.collection.children.link(ch)
    fx_setup()
    for ps in bpy.data.particles:                                   # lighter grass for animation (speed)
        if ps.type == 'HAIR': ps.rendered_child_count = min(ps.rendered_child_count, 3); ps.count = int(ps.count * 0.8)
    r = sc.render; r.resolution_x, r.resolution_y = RES; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SMP
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = {'bolt': 0.3, 'dusk': -0.2}.get(which, -0.5)
    bpy.ops.object.camera_add(location=(0, -10, 5)); G['cam'] = bpy.context.object; sc.camera = G['cam']; G['cam'].data.clip_end = 3000
    return sc


def apply_state(sc, s):
    c = G['cam']; loc = Vector(s['cam']); d = Vector(s['tgt']) - loc
    c.location = loc; c.rotation_euler = (d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(s['roll']))).to_euler(); c.data.lens = s['lens']
    if BP.DECKS:
        BP.bend(s['d']); bpy.data.objects['farhalf'].rotation_euler.y = math.radians(s['drop'])
    place_actors(s['actors'], s['cam'])
    place_dots('drops', *s['dots'], G['drop_m']); place_dots('sparks', *s['sparks'], G['spark_m']); place_dots('drips', *s['drips'], G['drip_m'])
    place_foam(s['foam'])
    if s['glow']: set_glow(s['glow'][0], s['glow'][1], s['d'])
    else: set_glow(0, 0)
    ex = s['extra'] or {}
    if 'swing' in ex and 'swing' in G: G['swing'].rotation_euler.y = -ex['swing']
    if 'nut' in G:
        G['crack_m'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 14 * ex.get('crack', 0)
        if ex.get('nut'): p, ang = ex['nut']; G['nut'].location = p; G['nut'].rotation_euler = (math.pi / 2 + math.radians(ang), math.radians(ang * 0.7), 0)


def main():
    a = sys.argv[1:]; test = '--test' in a; a = [x for x in a if x != '--test']; rng = None
    if '--frames' in a: i = a.index('--frames'); rng = (int(a[i + 1]), int(a[i + 2])); a = a[:i] + a[i + 3:]
    which = a[0]; only = set(a[1:])
    sh = shots(); todo = [s for s in sh if set_of(s[0]) == which and (not only or s[0] in only)]
    global FR
    if test:                                                    # 3 stills per shot (start / middle / end)
        FR = FR + '_test'; os.makedirs(FR, exist_ok=True)
        frames = sorted({f for s in todo for f in (s[1] + 2, (s[1] + s[2]) // 2, s[2] - 3)})
    else: frames = [f for s in todo for f in range(s[1], s[2])]
    if rng: frames = [f for f in frames if rng[0] <= f < rng[1]]
    frames = [f for f in frames if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
    if not frames: print('nothing to do'); return
    sc = build_set(which); t0 = time.time(); meta = {}
    for n, f in enumerate(frames):
        s, name = state_at(sh, f); apply_state(sc, s)
        sc.render.filepath = os.path.join(FR, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
        json.dump(dict(shot=name, post=s['post']), open(os.path.join(FR, f'{f:04d}.json'), 'w'))
        if n % 10 == 0: print(f'frame {f} shot {name}  {n + 1}/{len(frames)}  {(time.time() - t0) / (n + 1):.1f}s/frame', flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Shared parts for the last takes of the zebra cows video (shots 19-30): saved set, people cards, low grass at the feet, smooth camera, render loop.
Every take file sets ZA.COWS, gives build / apply / camera keys and calls run()."""
import zebra_anim as ZA
import zebra_anim2 as Z2
import zebra_night as ZN
from zebra_anim import *
from zebra_anim2 import fly_parts, wing, wing_mat, coll, runcow, legrig, rope_curve, set_rope, neck_curve, neck_set
from zebra_night import saved, thing, at, _copy
ball, box = ZN.ball, ZN.box; D2R = math.radians; A_ = ZA.A_
def bump(f, c, w): return max(0., 1 - ((f - c) / w) ** 2) ** 2 if abs(f - c) < w else 0.
def spec(n, h, **k):
    """New drawn person. Drawings are kept on disk by name: a changed look needs a new name."""
    RS.S[n] = k; HT[n] = h; B5.SPEC[n] = n; T.DM[n] = h / 2.69; T.H[n] = h; return n
def hide_props(keep=()):
    for k in ('truck', 'tub', 'cup', 'crown', 'mlk', 'bfe', 'bhd', 'ros'):
        if k not in keep: G[k].location = HID + V((0, 0, -20))
    for l in ('drops', 'drip', 'pdr'): [setattr(o, 'location', HID) for o in G[l]]
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data in [m for _, m in LIB.get('churn', [])]: o.hide_render = True
def no_old_buckets():
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.split('.')[0] in ('bk', 'bkp', 'bkr', 'bkh', 'drp') and o.users_collection:
            c = o.matrix_world @ (sum((V(b) for b in o.bound_box), V((0, 0, 0))) / 8)
            if -2.1 < c.x < -.2 and -.8 < c.y < .4: o.hide_render = True
def small(o): return o.type == 'MESH' and o.data.name.startswith(('gp', 'ball', 'st', 'Sphere')) and max(o.dimensions) < 1.2 and -.05 < o.matrix_world.translation.z - hz(*o.matrix_world.translation.xy) < .3
def low_grass(pts, rx=.42, back=.24, front=.66, short=True):
    """Nothing grows on or right in front of shoes and hooves; short grass instead, so the ground is not empty."""
    L = [o for o in bpy.data.objects if small(o)]
    for o in L:
        t = o.matrix_world.translation
        if any(abs(t.x - x) < rx and -front < t.y - y < back for x, y in pts): o.hide_render = True
    if not short: return
    gp = [o for o in L if o.data.name.startswith('gp') and not o.hide_render][:3]; rr = random.Random(8)
    for x, y in pts:
        for _ in range(26):
            a, b = x + rr.uniform(-rx, rx), y + rr.uniform(-front, back)
            if abs(a - x) < .27 and -.17 < b - y < .04: continue
            c = rr.choice(gp).copy(); bpy.context.collection.objects.link(c); c.location = (a, b, hz(a, b) - .01); c.rotation_euler = (0, 0, rr.uniform(0, 6)); s = rr.uniform(.6, .95); c.scale = (s, s, rr.uniform(.16, .24))
def low_line(a, b, w=.5):
    """The same for a long way (a walk): straight line from a to b."""
    n = max(2, int((V((*b, 0)) - V((*a, 0))).length / .55)); low_grass([(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)) for i in range(n + 1)], w)
def flowers(n, x0, x1, y0, y1, avoid=(), seed=12, r=.42):
    import wifi_road as WR; gn = flat('fgs', (.10, .32, .04), .7); fc = [flat('fl4%d' % i, c, .55) for i, c in enumerate(((.95, .93, .88), (.97, .62, .05), (.92, .30, .42)))]; rr = random.Random(seed)
    pr = [made(lambda i=i: [ball((.045 * cos(a), .045 * sin(a), .17), .031, fc[i], (1, 1, .45), 10) for a in np.arange(0, 6.2, 1.047)] + [ball((0, 0, .178), .024, fc[1 if i != 1 else 2], seg=10), sweep('st', [(0, 0, 0), (.01, 0, .17)], .006, gn, 5)] + [ball((.05 * j, .01, .05), .045, gn, (1, .35, .18), 10) for j in S1]) for i in range(3)]; FL = [[], [], []]
    for _ in range(n):
        x, y = rr.uniform(x0, x1), rr.uniform(y0, y1)
        if any(abs(x - a) < r and -.72 < y - b < .3 for a, b in avoid) or any(abs(x - a) + abs(y - b) < .17 for l in FL for a, b, *_ in l): continue
        FL[rr.choice((0, 0, 1, 1, 2))].append((x, y, hz(x, y), rr.uniform(0, 360), rr.uniform(.85, 1.35)))
    for p, l in zip(pr, FL): WR.dup_now(p, l); [setattr(o, 'location', HID) for o in p]
def people(L, cam):
    RA = []
    for k, P_, ang, Pr, e, rot in L:
        o = B5.R(k, tuple(P_), 0, dict(Pr), e, h=HT[k]); o['pose']['rig'].pop('yaw'); o['pose']['rig']['ang'] = round(ang / 2) * 2 % 360; o['h'] = HT[k] * B5.CROP / B5.CHAR_PX; o['P'] = (P_[0], P_[1], P_[2] - .07 * B5.D_OUT / B5.CHAR_PX * HT[k]); o['rot'] = -rot; RA.append(o)
    B5._old_place(RA, tuple(cam))
def path(keys):
    t = np.array([x[0] for x in keys]); return [CubicSpline(t, np.array([np.atleast_1d(x[i]) for x in keys]), bc_type='natural') for i in (1, 2, 3, 4)], PchipInterpolator(t, [x[5] for x in keys])
def cam_at(pt, f): S, _ = pt; return V(S[0](f)), V(S[1](f)), float(S[2](f)[0]), max(.06, float(S[3](f)[0]))
def set_cam(pt, f):
    cam, tgt, roll, foc = cam_at(pt, f); c = G['cam']; c.location = cam; c.rotation_mode = 'XYZ'; c.rotation_euler = (tgt - cam).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2R(roll)); c.data.dof.focus_distance = foc; c.data.lens = 28 * float(pt[1](f)); c.data.clip_start = .03; G['fill'].location = (cam.x - 1.4, min(-5.5, cam.y - 2), 4.4); return cam
def measure(pt, F0, F1):
    ps = [cam_at(pt, f) for f in range(F0, F1)]; sp = np.array([(b[0] - a[0]).length * 30 for a, b in zip(ps, ps[1:])]); dr = [(p[1] - p[0]).normalized() for p in ps]; tu = np.array([math.degrees(a.angle(b)) * 30 for a, b in zip(dr, dr[1:])])
    print('m/s', np.round(sp[::8], 1), 'min %.2f max step %.3f' % (sp.min(), abs(np.diff(sp)).max())); print('deg/s', np.round(tu[::8]), 'max step %.2f' % abs(np.diff(tu)).max())
STRIPE = (255, 0, 200)                                                                     # clothes drawn in this colour become zebra cloth
_dr = RR.draw_rig
def draw_rig(sp, ang, P_, expr, size, *a, **k):
    from PIL import Image, ImageFilter
    im = _dr(sp, ang, P_, expr, size, *a, **k)
    if not sp.get('zcloth'): return im
    A = np.array(im).astype(np.float32); H_, W_ = A.shape[:2]; r, g, b, al = [A[..., i] for i in range(4)]; D = .42 * W_ * .62; mx = np.maximum(r, b); mn = np.minimum(r, b); m = np.clip(((mn - g) / np.maximum(mn, 1) - .30) / .25, 0, 1) * (al > 0); yy, xx = np.mgrid[:H_, :W_].astype(np.float32); u, v = xx / D, yy / D
    w = .055 * np.sin(5.2 * u + 1.1 * v) + .035 * np.sin(11 * u - 3 * v + 1.3) + .02 * np.sin(23 * u + 7 * v); s = np.sin((v * 5.6 + np.abs(u - W_ / 2 / D) * 1.5 + w * 4.4) * 2 * pi); st = np.clip(s * 5 + .3, 0, 1); shade = np.clip(r / 235., .55, 1.06)
    for i, (wh, bk) in enumerate(((240, 22), (236, 20), (226, 24))): A[..., i] = A[..., i] * (1 - m) + m * (wh * (1 - st) + bk * st) * shade
    return Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA')
RR.draw_rig = draw_rig
def run(L, name, build, apply, pt, F0, F1):
    if '--cam' in A_: measure(pt, F0, F1); sys.exit()
    fr = [int(v) for v in opt('--frames', '').split(',') if v]
    if '--range' in A_: i = A_.index('--range'); fr = list(range(int(A_[i + 1]), int(A_[i + 2])))
    t0 = time.time(); sc = saved(build, os.path.join(os.path.dirname(OUT.rstrip('/')), name)); print('built %.0fs' % (time.time() - t0), flush=True)
    for f in fr:
        p = os.path.join(OUT, '%s%04d.png' % (L, f))
        if os.path.exists(p) and '--range' in A_: continue
        t1 = time.time(); apply(sc, f); t2 = time.time(); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('frame %d draw %.1f render %.1f' % (f, t2 - t1, time.time() - t2), flush=True)

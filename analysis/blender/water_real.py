"""Real-looking breaking wave (own): mesh with ripples, see-through green lip, lace foam, fine spray. Used by ice_under.py"""
import bpy, math, random, numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter as GF, zoom
# side view of the wave, height 1, breaking to -y. BR = curling over, SH = not broken yet
BR = [(3.2, 0), (2.1, .16), (1.25, .52), (.62, .86), (.12, 1.0), (-.42, .97), (-.86, .78), (-1.08, .46), (-.98, .43), (-.76, .68), (-.36, .83), (.08, .74), (.26, .46), (.12, .18), (-.35, .04), (-1.1, .0), (-2.2, 0)]
SH_ = [(3.2, 0), (2.1, .16), (1.3, .45), (.75, .76), (.35, .95), (.10, 1.0), (-.02, .97), (-.10, .90), (-.15, .82), (-.20, .72), (-.26, .61), (-.33, .49), (-.42, .37), (-.56, .24), (-.82, .11), (-1.3, .03), (-2.2, 0)]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def fbm(shape, cells, seed, oct=4):
    r = np.random.default_rng(seed); out = np.zeros(shape); amp = 1.
    for o in range(oct):
        c = (max(2, int(cells[0] * 2 ** o)) + 3, max(2, int(cells[1] * 2 ** o)) + 3); g = r.standard_normal(c); z = zoom(g, (shape[0] / (c[0] - 2) + .01, shape[1] / (c[1] - 2) + .01), order=3)[:shape[0], :shape[1]]; z = np.pad(z, ((0, shape[0] - z.shape[0]), (0, shape[1] - z.shape[1])), 'edge'); out += amp * z; amp *= .5
    return out
def water_mat():
    m = bpy.data.materials.new('rwat'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; b = nt.nodes['Principled BSDF']
    def mth(op, x, y=0., z=None, clamp=False):
        q = N('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    def attr(n): a = N('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Vector']
    def split(v): s = N('ShaderNodeSeparateXYZ'); L(v, s.inputs[0]); return s.outputs
    q = split(attr('wq')); fl = attr('wuv')                                                # wq = (thin 0..1, foam 0..1, height 0..1), wuv = (along the flow, across)
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, 1.5, 1); L(fl, mp.inputs[0]); wn = N('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 2.2; wn.inputs['Detail'].default_value = 6; L(mp.outputs[0], wn.inputs['Vector']); mx = N('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = (.85, .85, .85); L(wn.outputs['Color'], mx.inputs[0]); L(mp.outputs[0], mx.inputs[2])
    lace = None
    for sc, w in ((5.5, .85), (14., .85), (34., .8)):
        v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; L(mx.outputs[0], v.inputs['Vector']); e = mth('MULTIPLY', v.outputs[0], sc * .0 + 2.6); e = mth('SUBTRACT', 1., e, clamp=True); e = mth('MULTIPLY', e, w); lace = e if lace is None else mth('MAXIMUM', lace, e)
    big = N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 1.6; big.inputs['Detail'].default_value = 4; L(fl, big.inputs['Vector']); f = mth('MULTIPLY_ADD', big.outputs[0], .9, -.45); f = mth('ADD', q['Y'], mth('MULTIPLY', f, mth('MULTIPLY', q['Y'], 2.6)))
    foam = mth('MULTIPLY', mth('SUBTRACT', mth('ADD', lace, mth('MULTIPLY', f, 1.35)), 1.10), 3.2, clamp=True); foam = mth('MULTIPLY', foam, mth('MULTIPLY', q['Y'], 6., clamp=True))
    r = N('ShaderNodeValToRGB'); c = r.color_ramp.elements; c[0].position = 0; c[0].color = (.001, .020, .034, 1); c[1].position = 1; c[1].color = (.17, .52, .46, 1)
    for p, col in ((.30, (.003, .075, .10, 1)), (.60, (.010, .16, .19, 1)), (.82, (.045, .33, .33, 1))): x = c.new(p); x.color = col
    st = N('ShaderNodeTexNoise'); st.inputs['Scale'].default_value = 1.; st.inputs['Detail'].default_value = 5; m2 = N('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (.7, 5., 1); L(fl, m2.inputs[0]); L(m2.outputs[0], st.inputs['Vector']); L(mth('ADD', q['X'], mth('MULTIPLY_ADD', st.outputs[0], .36, -.18), clamp=True), r.inputs[0])
    k = N('ShaderNodeMix'); k.data_type = 'RGBA'; L(foam, k.inputs[0]); L(r.outputs[0], k.inputs[6]); k.inputs[7].default_value = (.66, .74, .77, 1); L(k.outputs[2], b.inputs['Base Color']); L(r.outputs[0], b.inputs['Emission Color']); L(mth('MULTIPLY', mth('SUBTRACT', 1., foam), .62), b.inputs['Emission Strength']); L(mth('MULTIPLY_ADD', foam, .6, .07), b.inputs['Roughness']); b.inputs['IOR'].default_value = 1.33
    n1 = N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 7; n1.inputs['Detail'].default_value = 6; m3 = N('ShaderNodeMapping'); m3.inputs['Scale'].default_value = (.6, 1.6, 1); L(fl, m3.inputs[0]); L(m3.outputs[0], n1.inputs['Vector']); bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .05; L(mth('ADD', n1.outputs[0], mth('MULTIPLY', foam, .8)), bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); return m
def ico(): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; v = np.array([p.co[:] for p in o.data.vertices]); f = np.array([p.vertices[:] for p in o.data.polygons]); bpy.data.objects.remove(o); return v, f
def cloud(name, P, R, mat):
    """thousands of drops as one mesh"""
    v, f = ico(); n = len(P); V_ = (P[:, None] + v[None] * R[:, None, None]).reshape(-1, 3); F = (f[None] + (np.arange(n) * len(v))[:, None, None]).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V_.tolist(), [], F.tolist()); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def wave_real(H=2.5, L_=9., curl=(-2.6, 1.6), peak=0., wide=3.4, nx=560, nu=520, seed=2, drops=22000, M=None, cut=None):
    """returns [objects]; the wave runs along x, breaks to -y, foot at z = 0. curl: from broken (left) to not broken (right)"""
    t = np.linspace(0, 1, len(BR)); u = np.linspace(0, 1, nu); A, B = CubicSpline(t, np.array(BR))(u), CubicSpline(t, np.array(SH_))(u); x = np.linspace(-L_ / 2, L_ / 2, nx); k = 1 - sm(curl[0], curl[1], x)[:, None]; h = (.42 + .58 * np.exp(-np.abs((x - peak) / wide) ** 2.4))[:, None] * H
    nz = fbm((nx, nu), (5, 3), seed); k = np.clip(k + .10 * GF(nz, 12) * k, 0, 1.08); Y = (A[None, :, 0] * k + B[None, :, 0] * (1 - k)) * h * 1.02; Z = np.maximum(A[None, :, 1], -.01) * k * h + B[None, :, 1] * (1 - k) * h; X = np.repeat(x[:, None], nu, 1)
    uu = u[None]; lip = np.exp(-((uu - .47) / .055) ** 2); jag = fbm((nx, nu), (26, 2), seed + 1, 3); Y -= .10 * lip * k * jag * .5; Z += .07 * lip * k * jag * .6                                                              # torn lip
    P = np.stack([X, Y, Z], -1); du, dx = np.gradient(P, axis=1), np.gradient(P, axis=0); nr = np.cross(dx, du); nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-9
    s_ = np.concatenate([np.zeros((nx, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1)
    top = np.exp(-((uu - .30) / .07) ** 2) * (.25 + .75 * k); under_ = sm(.49, .53, uu) * sm(.80, .74, uu); foamy = np.clip(1.15 * lip * sm(.25, .6, k) * (1 - .92 * under_) + .34 * top + .34 * np.exp(-((uu - .88) / .05) ** 2) * sm(.2, .7, k) + .24 * np.exp(-((uu - .70) / .09) ** 2) * (1 - .8 * k) + .16 * (uu < .25) + .30 * sm(.86, 1.0, k) * sm(.70, .80, uu) * sm(.98, .88, uu), 0, 1.2)
    rip = .030 * fbm((nx, nu), (30, 7), seed + 2, 4) + .045 * fbm((nx, nu), (8, 4), seed + 3, 3); rip *= .45 + .55 * sm(.0, .3, Z / H); rip += np.minimum(foamy, .8) ** 2 * .028 * np.abs(fbm((nx, nu), (90, 60), seed + 4, 3)); P += nr * rip[..., None]
    thin = np.clip(.10 + .80 * sm(.30, 1.0, Z / h) * (uu > .24) + .25 * np.exp(-((uu - .60) / .05) ** 2) * k - .55 * np.exp(-((uu - .735) / .06) ** 2) * k, 0, 1); thin = thin * (.72 + .28 * sm(.2, .9, 1 - k))
    if M is not None: P = P @ np.array(M)[:3, :3].T + np.array(M)[:3, 3]; nr = nr @ np.array(M)[:3, :3].T
    f = np.arange(nx * nu).reshape(nx, nu); F = np.stack([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]], -1).reshape(-1, 4); p_ = P.reshape(-1, 3); p_[:, 1] = np.where((p_[:, 1] < cut) & (p_[:, 1] > cut - .03), cut, p_[:, 1]) if cut is not None else p_[:, 1]; F = F[(p_[F][:, :, 1] >= cut - 1e-6).all(1)] if cut is not None else F; me = bpy.data.meshes.new('rwave'); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); me.materials.append(water_mat()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for nme, a in (('wq', np.stack([thin, foamy, Z / H], -1)), ('wuv', np.stack([s_, X, 0 * X], -1))): at = me.attributes.new(nme, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', a.astype(np.float32).ravel())
    o = bpy.data.objects.new('rwave', me); bpy.context.collection.objects.link(o)
    # spray: many fine drops thrown off the lip and out of the crash zone
    r = np.random.default_rng(seed + 9); w = (lip * sm(.35, .8, k)) ** 2; w = (w / w.sum()).ravel(); i = r.choice(w.size, drops, p=w); base = P.reshape(-1, 3)[i]; far = r.exponential(.13, drops)[:, None]; d = r.normal(size=(drops, 3)) * (.45, .7, .7) + (0, -.8, .05); d = d @ np.array(M)[:3, :3].T if M is not None else d; Q_ = base + d * far; R = np.clip(r.lognormal(-5.15, .55, drops), .0018, .013) * (1 - .4 * np.clip(far[:, 0], 0, 1)); dm = bpy.data.materials.new('spray'); dm.use_nodes = True; b = dm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.84, .90, .92, 1); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Color'].default_value = (.6, .85, .88, 1); b.inputs['Emission Strength'].default_value = .10
    return [o, cloud('spray', Q_, R, dm)]

def splash(cx, cy, zf, rx, ry, rot, n, mat, seed=5):
    """broken water around a body that lies in the sea: ring of fine drops and foam"""
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); d = 1 + r.normal(0, .07, n) + r.exponential(.05, n); x, y = np.cos(a) * rx * d, np.sin(a) * ry * d; c, s = math.cos(rot), math.sin(rot); X, Y = cx + x * c - y * s, cy + x * s + y * c; up = r.exponential(.028, n) * (1 + 1.5 * (np.cos(a) > .3)); Z = np.array([zf(p, q) for p, q in zip(X, Y)]) + up; return cloud('spl', np.stack([X, Y, Z], 1), np.clip(r.lognormal(-5., .5, n), .002, .016), mat)

def body_foam(o, cx, cy, rx, ry, rot):
    """lace foam painted into the water round a body, with a trail behind it (to -x)"""
    me = o.data; n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); a = me.attributes['wq']; q = np.empty(n * 3, np.float32); a.data.foreach_get('vector', q); q = q.reshape(-1, 3); c, s = math.cos(rot), math.sin(rot); x, y = P[:, 0] - cx, P[:, 1] - cy; u, v = (x * c + y * s) / rx, (-x * s + y * c) / ry; d = np.hypot(u, v); ring = np.exp(-(np.maximum(d - 1, 0) / .22) ** 2) * .74; tr = np.exp(-(v / (.9 + .25 * np.maximum(-u, 0))) ** 2) * sm(-3.2, -1.2, u) * (u < -.6) * .52; q[:, 1] = np.maximum(q[:, 1], np.maximum(ring, tr)); a.data.foreach_set('vector', q.ravel()); me.update()

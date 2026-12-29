#!/usr/bin/env python3
"""Green cartoon frog with own jumping legs. Model: "Frog" by Micow.Chiang (Sketchfab ebc42901b4d44ef284da6df23c401312, CC Attribution), painted green here.
The model has no skeleton: every leg point knows how far it is from the toes (measured on the skin), so foot, shin and thigh can turn round heel, knee and hip.
bakes() -> {'sit': [4 meshes, throat small to big], 'jump': [6 meshes, crouch to full stretch], 'land': mesh}; nose looks to -y, feet on z = 0, length about 1.25."""
import bpy, os, numpy as np
from mathutils import Vector as V
SF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf'); UID = 'ebc42901b4d44ef284da6df23c401312'
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def rot(P, c, ax, th):
    """Turn every point round the line (c, ax) by its own angle th."""
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); d = P - c; co, si = np.cos(th)[:, None], np.sin(th)[:, None]; return c + d * co + np.cross(ax, d) * si + ax * (d @ ax)[:, None] * (1 - co)
def paint(m):
    nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links[0].from_node; l = next(i.links[0].from_socket for i in l.inputs if i.links and i.links[0].from_node.type == 'TEX_IMAGE') if l.type != 'TEX_IMAGE' else l.outputs[0]; N, L = nt.nodes.new, nt.links.new; at = N('ShaderNodeAttribute'); at.attribute_name = 'eye'; oi = N('ShaderNodeObjectInfo')
    bw = N('ShaderNodeSeparateColor'); L(l, bw.inputs[0])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .04; e[0].color = (.035, .16, .012, 1); e[1].position = .72; e[1].color = (.62, .78, .16, 1); x = e.new(.30); x.color = (.16, .46, .03, 1); L(bw.outputs[1], r.inputs[0])
    ti = N('ShaderNodeVectorMath'); ti.operation = 'MULTIPLY'; L(r.outputs[0], ti.inputs[0]); L(oi.outputs['Color'], ti.inputs[1]); mx = N('ShaderNodeMixRGB'); L(at.outputs['Fac'], mx.inputs[0]); L(ti.outputs[0], mx.inputs[1]); L(l, mx.inputs[2]); L(mx.outputs[0], bs.inputs['Base Color'])
    [nt.links.remove(k) for k in list(bs.inputs['Metallic'].links)]; bs.inputs['Metallic'].default_value = 0; [nt.links.remove(k) for k in list(bs.inputs['Roughness'].links)]; bs.inputs['Roughness'].default_value = .42
def tube(pts, rad, n=14, m=30):
    """Smooth tube through the points (Catmull-Rom), round ends."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    p = np.array(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, t[-1], m); c = CubicSpline(t, p)(u) if len(p) > 2 else np.stack([np.interp(u, t, p[:, i]) for i in range(3)], 1); r = PchipInterpolator(t, rad)(u); e = np.minimum(u, t[-1] - u); r = r * np.sqrt(np.clip(1 - (1 - np.clip(e / np.maximum(r, 1e-6), 0, 1)) ** 2, .0004, 1)); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; v, f = [], []; a = np.array([1., 0, 0])
    for i in range(m):
        a = a - d[i] * (a @ d[i]); a /= np.linalg.norm(a); b = np.cross(d[i], a); th = np.arange(n) * 2 * np.pi / n; v.append(c[i] + r[i] * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b))
    for i in range(m - 1): f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    return np.concatenate(v), f
CR = np.array([(.13, .46, -.12), (.36, .26, -.10), (.30, .70, -.24), (.40, .36, -.35)]); ST = np.array([(.13, .48, -.12), (.31, .84, -.10), (.21, 1.24, -.20), (.31, 1.52, -.33)])   # hip, knee, heel, toes: folded and stretched
def hind(u):
    """Both long back legs, u = 0 folded ... 1 stretched."""
    J = CR * (1 - u) + ST * u; J[1, 0] += .12 * 4 * u * (1 - u); V_, F_ = [], []; k = 0
    def add(v, f, s):
        nonlocal k; v = v * np.array([s, 1, 1]); V_.append(v); F_.extend([tuple(k + i for i in (q if s > 0 else q[::-1])) for q in f]); k += len(v)
    for s in (1, -1):
        h, kn, he, to = J; add(*tube([h, (h + kn) / 2 + (0, 0, .015), kn, (kn + he) / 2 + (0, 0, -.012), he, (he + to) / 2, to], [.125, .108, .068, .066, .040, .030, .032], 16, 64), s); d = (to - he) / np.linalg.norm(to - he)
        for i, a in enumerate((-.62, -.15, .30, .75)):
            q = np.array([d[0] * np.cos(a) + d[1] * np.sin(a), d[1] * np.cos(a) - d[0] * np.sin(a), d[2] * .4]); L = (.17, .23, .24, .18)[i]; add(*tube([to, to + q * L * .6, to + q * L], [.018, .013, .012], 8, 10), s); add(*tube([to + q * (L - .018), to + q * (L + .024)], [.025, .025], 8, 8), s)
    t, f = np.linspace(0, np.pi, 13)[1:-1], np.arange(24) * 2 * np.pi / 24; vv = np.array([(.198 * np.sin(a) * np.cos(b), .40 + .345 * np.cos(a), -.135 + .185 * np.sin(a) * np.sin(b)) for a in t for b in f]); V_.append(vv); F_.extend([(k + i * 24 + j, k + (i + 1) * 24 + j, k + (i + 1) * 24 + (j + 1) % 24, k + i * 24 + (j + 1) % 24) for i in range(10) for j in range(24)])      # the round body behind the legs
    return np.concatenate(V_), F_
def bakes():
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SF, UID, 'model.glb')); new = [o for o in bpy.data.objects if o not in old]; o = next(o for o in new if o.type == 'MESH'); me = o.data; W = o.matrix_world.copy(); R = np.array([W @ v.co for v in me.vertices]); mat = me.materials[0]; paint(mat)
    F0 = [tuple(p.vertices) for p in me.polygons]; ul = me.uv_layers.active.data; UV = np.array([[ul[i].uv[:] for i in p.loop_indices] for p in me.polygons]); x, y, z = np.abs(R[:, 0]), R[:, 1], R[:, 2]; low = R[:, 2].min()
    eye = np.zeros(len(R)); c = np.array([.165, -.25, .165]); q = np.stack([x, y, z], 1) - c; d = q / np.linalg.norm(q, axis=1)[:, None]; par = list(range(len(R)))                          # the two eyeballs are loose parts
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    _, inv = np.unique(R.round(4), axis=0, return_inverse=True); first = {}
    for i, k in enumerate(inv.ravel()): j = first.setdefault(k, i); par[fd(i)] = fd(j)
    for e in me.edges: a, b = e.vertices; par[fd(a)] = fd(b)
    lab = np.array([fd(i) for i in range(len(R))]); big = np.bincount(lab).argmax(); eye[lab != big] = 1
    body0 = R[(x < .15) & (y > .2) & (z > 0)]; ref = int(np.argmin(((R - np.array([.185, .16, -.06])) ** 2).sum(1))); uvr = next(UV[i][list(f).index(ref)] for i, f in enumerate(F0) if ref in f)
    def out(P, legs=None):
        keep = np.ones(len(P), bool); V_, F_, U_, E_ = P, F0, UV, eye
        if legs is not None:
            cut = ((x > .19) & (y > .10) & (eye == 0)) | ((x > .30) & (y > -.05) & (z < -.22)) | ((y > .55) & (z < -.17) & (x > .10)); ok = [i for i, f in enumerate(F0) if not any(cut[v] for v in f)]; lv, lf = legs; n = len(P); V_ = np.concatenate([P, lv]); F_ = [F0[i] for i in ok] + [tuple(n + v for v in f) for f in lf]; U_ = [UV[i] for i in ok] + [np.repeat(uvr[None], 4, 0)] * len(lf); E_ = np.r_[eye, np.zeros(len(lv))]
        r = bpy.data.meshes.new('frog'); r.from_pydata([tuple(v) for v in V_ - np.array([0, 0, low])], [], F_); r.materials.append(mat); u = r.uv_layers.new(); uvs = np.concatenate([np.ravel(a) for a in U_]).astype(np.float32); u.data.foreach_set('uv', uvs); a = r.attributes.new('eye', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array(E_, np.float32)); r.polygons.foreach_set('use_smooth', [True] * len(F_)); r.update(); return r
    def pose(throat=0., arm=0.):
        P = R.copy(); w = sm(.20, .05, x) * sm(-.50, -.34, y) * sm(.10, -.10, y) * sm(.06, -.06, z) * sm(-.27, -.21, z) * (eye == 0); P[:, 2] -= .20 * throat * w; P[:, 1] -= .10 * throat * w; P[:, 0] *= 1 + .55 * throat * w
        if arm:
            wa = np.maximum(sm(.12, .20, x) * sm(-.02, -.16, z), sm(-.20, -.27, z) * sm(-.02, -.10, y - .10)) * sm(.20, .12, y) * (eye == 0)
            for s in (1, -1): m = R[:, 0] * s > 0; P[m] = rot(P[m], np.array([s * .16, .06, -.08]), (1, 0, 0), -arm * wa[m])
        return P
    B = dict(sit=[out(pose(t)) for t in (0, .35, .7, 1.)], jump=[out(pose(0, .75 * u), hind(u)) for u in np.linspace(0, 1, 7)]); [bpy.data.objects.remove(o) for o in new]; return B
if __name__ == '__main__':
    import sys; bpy.ops.wm.read_factory_settings(use_empty=True); B = bakes(); sc = bpy.context.scene; m = B['sit'][0]; print('UVS', [l.name for l in m.uv_layers], [tuple(round(c, 3) for c in m.uv_layers[0].data[i].uv) for i in (0, 500, 9000)], [(n.type, n.name, [l.from_node.type for i in n.inputs for l in i.links]) for n in m.materials[0].node_tree.nodes]); L = B['sit'][::3] + B['jump'][::2]
    for i, m in enumerate(L): o = bpy.data.objects.new('f', m); sc.collection.objects.link(o); o.location = ((i % 3) * 1.7, 0, -(i // 3) * 1.45); o.rotation_euler = (0, 0, -.9 if i < 3 else -1.1); o.color = (1, 1, 1, 1)
    c = V((1.75, 0, -.55)); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 5.6; cam.location = c + V((0, -8, 1.6)); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); sc.collection.objects.link(l); l.data.energy = 3; l.rotation_euler = (.7, .3, .5); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .8, 1); sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.render.resolution_x = 1500; sc.render.resolution_y = 900; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)

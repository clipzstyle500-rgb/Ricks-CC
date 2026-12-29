#!/usr/bin/env python3
"""The painted cow: brown farm cow with a hand-painted zebra coat, or plain brown. Real walking model baked to a still pose.
Cow: "Cow" by kenchoo (Sketchfab 4fe2c9d43532498081a30f1794758954, CC Attribution); own paint."""
import bpy, os, math
from mathutils import Vector as V, Matrix
SF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf'); UID = '4fe2c9d43532498081a30f1794758954'; C = {}


def rig():
    if 'o' in C: return C
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SF, UID, 'model.glb')); C['new'] = [o for o in bpy.data.objects if o not in b]
    C['o'] = next(o for o in C['new'] if o.type == 'MESH' and 'Ico' not in o.name); C['arm'] = next(o for o in C['new'] if o.type == 'ARMATURE')
    for o in C['new']: o.hide_render = True
    C['rest'] = pts(15); z = min(p.z for p in C['rest']); C['z0'] = z; n = len(C['rest']); C['c'] = V((sum(p.x for p in C['rest']) / n, sum(p.y for p in C['rest']) / n, z)); C['rest'] = [p - C['c'] for p in C['rest']]
    return C
def pts(f):
    s = bpy.context.scene; s.frame_set(int(f), subframe=f - int(f)); d = bpy.context.evaluated_depsgraph_get(); e = C['o'].evaluated_get(d); m = e.to_mesh(); r = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return r
def head(f): s = bpy.context.scene; s.frame_set(int(f)); a = C['arm']; return a.matrix_world @ a.pose.bones['Cow_Head_TopSHJnt_18'].matrix


def mat(kind, seed=0):
    """zebra = white coat and black stripes painted over a brown cow; brown = the cow itself."""
    m = bpy.data.materials.new('cow_' + kind); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .62 if kind == 'brown' else .45
    at = N('ShaderNodeAttribute'); at.attribute_name = 'rest'; P = at.outputs['Vector']; sp = N('ShaderNodeSeparateXYZ'); L(P, sp.inputs[0]); X, Y, Z = sp.outputs
    def M_(op, a, b=0., c=0.):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)): (L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v))
        return n.outputs[0]
    def noise(s, d=3, off=0.): mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed * 3.1 + off, seed * 1.7, off); L(P, mp.inputs[0]); t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = s; t.inputs['Detail'].default_value = d; L(mp.outputs[0], t.inputs['Vector']); return M_('SUBTRACT', t.outputs[0], .5)
    def step(v, e, w=.02): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = e - w; r.inputs[2].default_value = e + w; L(v, r.inputs[0]); return r.outputs[0]
    def mix(f, a, b):
        n = N('ShaderNodeMixRGB'); L(f, n.inputs[0]) if hasattr(f, 'links') else setattr(n.inputs[0], 'default_value', f)
        for i, v in ((1, a), (2, b)): (L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', (*v, 1)))
        return n.outputs[0]
    # the brown cow: chestnut, darker on the back, cream belly and muzzle, dark hooves
    fur = N('ShaderNodeTexNoise'); fur.inputs['Scale'].default_value = 60; fur.inputs['Detail'].default_value = 4; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .35, .35); L(P, mp.inputs[0]); L(mp.outputs[0], fur.inputs['Vector'])
    br = mix(fur.outputs[0], (.20, .062, .020), (.46, .175, .058)); br = mix(step(noise(2.2), .06, .16), br, (.30, .10, .032)); zz = M_('ADD', Z, M_('MULTIPLY', noise(9), .10)); br = mix(step(zz, .13, .02), (.055, .038, .030), br)
    yy = M_('ADD', Y, M_('MULTIPLY', noise(8), .05)); muz = M_('SUBTRACT', 1., step(yy, C['muz'], .03)); br = mix(muz, br, (.62, .30, .24)); hornm = M_('MULTIPLY', step(M_('ADD', Z, M_('MULTIPLY', M_('ABSOLUTE', X), .7)), 1.375, .010), M_('SUBTRACT', 1., step(Y, -.80, .02))); hcol = mix(step(Z, 1.34, .05), (.74, .62, .42), (.10, .07, .05)); br = mix(hornm, br, hcol); col = br
    if kind == 'zebra':
        wob = M_('ADD', M_('MULTIPLY', noise(2.4, 2, 3.), .55), M_('MULTIPLY', noise(9, 2, 5.), .10)); leg = M_('SUBTRACT', 1., step(Z, .60, .16)); hd = M_('SUBTRACT', 1., step(Y, C['neck'], .10))
        ph = N('ShaderNodeMix'); ph.inputs[2].default_value = 0; body = M_('ADD', M_('MULTIPLY', Y, 5.0), M_('MULTIPLY', M_('ABSOLUTE', X), .9)); lg = M_('MULTIPLY', Z, 8.0)
        a = M_('ADD', M_('MULTIPLY', body, M_('SUBTRACT', 1., leg)), M_('MULTIPLY', lg, leg)); hdv = M_('ADD', M_('MULTIPLY', Y, 7.5), M_('MULTIPLY', Z, 3.0)); a = M_('ADD', M_('MULTIPLY', a, M_('SUBTRACT', 1., hd)), M_('MULTIPLY', hdv, hd))
        s = M_('SINE', M_('MULTIPLY', M_('ADD', a, wob), 6.283)); st = step(M_('ADD', s, M_('MULTIPLY', noise(16, 3, 7.), .9)), .02, .10)
        wh = mix(step(noise(30, 4), .10, .12), (.80, .78, .73), (.62, .57, .50)); paint = mix(st, wh, (.012, .011, .013))
        dr = N('ShaderNodeTexNoise'); mp2 = N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (16, 16, 1.3); L(P, mp2.inputs[0]); L(mp2.outputs[0], dr.inputs['Vector']); dr.inputs['Scale'].default_value = 1; dv = M_('SUBTRACT', dr.outputs[0], .5)          # paint runs down the legs
        cover = step(M_('ADD', Z, M_('MULTIPLY', dv, .75)), .34, .012); cover = M_('MULTIPLY', cover, step(M_('ADD', Y, M_('MULTIPLY', noise(7, 3, 9.), .22)), C['face'], .012)); cover = M_('MULTIPLY', cover, M_('SUBTRACT', 1., hornm)); cover = M_('MULTIPLY', cover, step(noise(3.2, 5, 11.), -.225, .008)); col = mix(cover, br, paint)
        r = N('ShaderNodeMapRange'); r.inputs[3].default_value = .7; r.inputs[4].default_value = .34; L(cover, r.inputs[0]); L(r.outputs[0], bs.inputs['Roughness'])
    L(col, bs.inputs['Base Color']); bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; bp.inputs['Distance'].default_value = .01; L(fur.outputs[0], bp.inputs['Height']); L(bp.outputs[0], bs.inputs['Normal']); return m


def flat_(n, c, r=.4):
    m = bpy.data.materials.get(n)
    if not m: m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    return m
def eyes(me, P, kind, lid, look):
    """Big simple eyes with a heavy lid (bored look), stuck to the head: joined into the cow mesh."""
    import numpy as np, bmesh
    from mathutils.bvhtree import BVHTree
    R = C['rest']
    if 'bvh' not in C: C['bvh'] = BVHTree.FromPolygons(R, [tuple(p.vertices) for p in C['o'].data.polygons]); C['hv'] = [i for i, p in enumerate(R) if p.y < -.98 and p.z > .8]
    a = np.array([R[i] for i in C['hv']]); b = np.array([P[i] - C['c'] for i in C['hv']]); ca, cb = a.mean(0), b.mean(0); u, _, vt = np.linalg.svd((a - ca).T @ (b - cb)); r = vt.T @ np.diag([1, 1, np.linalg.det(vt.T @ u.T)]) @ u.T     # head turn from the rest pose
    HM = Matrix.Translation(V(cb)) @ Matrix(r.tolist()).to_4x4() @ Matrix.Translation(-V(ca)); bm = bmesh.new(); bm.from_mesh(me); n0 = len(me.materials)
    for m in (flat_('ceye', (.93, .92, .88), .15), flat_('cpup', (.008, .007, .008), .08), flat_('clid_' + kind, (.30, .10, .032) if kind == 'brown' else (.013, .012, .014), .5)): me.materials.append(m)
    for s in (-1, 1):
        h, n, *_ = C['bvh'].ray_cast(V((s * .6, EY, EZ)), V((-s, 0, 0))); c = h - V((s * .020, 0, 0)); d = V((s * PUP[0], -PUP[1], -.04 + look)).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q = Matrix.Translation(c) @ q
        def part(M4, idx, cut=None):
            g = bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=1, matrix=Matrix()); vs = g['verts']; fs = {f for v in vs for f in v.link_faces}
            if cut is not None: kill = [v for v in vs if v.co.z < cut]; bmesh.ops.delete(bm, geom=kill, context='VERTS'); vs = [v for v in vs if v.is_valid]; fs = {f for v in vs for f in v.link_faces}
            for v in vs: v.co = HM @ (M4 @ (v.co if cut is None else V((v.co.x, v.co.z, -v.co.y))))
            for f in fs: f.material_index = idx; f.smooth = True
        up = V((0, 0, 1)); z_ = d; x_ = up.cross(z_).normalized(); y_ = z_.cross(x_); B = Matrix((x_, y_, z_)).transposed().to_4x4(); B = Matrix.Translation(c) @ B; rr = .066
        part(B @ Matrix.Diagonal((rr, rr, rr, 1)), n0); part(B @ Matrix.Translation((0, -.006, rr * .72)) @ Matrix.Diagonal((.026 * PUP[2], .028 * PUP[2], .020 * min(PUP[2], 1.15), 1)), n0 + 1); part(B @ Matrix.Diagonal((rr * 1.10, rr * 1.10, rr * 1.10, 1)), n0 + 2, 1 - 2 * lid * .98)
    bm.to_mesh(me); bm.free()


EY, EZ = -1.03, .99; PUP = [.50, .86, 1.]                                     # eyes look out / forward, pupil size
C.update(muz=-1.19, face=-1.16, neck=-.70); MT = {}
def cow(kind, f, x, y, z=0., rz=0., h=1.5, seed=0, lid=.5, look=0.):
    """Cow standing on z, back height h, turned rz (0 = looks at the camera, -Y)."""
    rig(); P = pts(f); key = (kind, seed)
    if key not in MT: MT[key] = mat(kind, seed)
    src = C['o'].data; me = bpy.data.meshes.new('cow'); me.from_pydata([p - C['c'] for p in P], [], [tuple(p.vertices) for p in src.polygons]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for p in C['rest'] for c in p]); me.materials.append(MT[key]); me.update()
    eyes(me, P, kind, lid, look)
    o = bpy.data.objects.new('cow', me); bpy.context.collection.objects.link(o); k = h / 1.43; zmin = min(v.co.z for v in me.vertices); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -zmin)); return o


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; mode = sys.argv[1]; rig(); R = C['rest']
    print('Y', min(p.y for p in R), max(p.y for p in R), 'X', max(p.x for p in R), 'Z', max(p.z for p in R))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .75, 1, 1); l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; o = bpy.data.objects.new('s', l); o.rotation_euler = (.8, .25, .6); s.collection.objects.link(o)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cam = bpy.data.objects.new('c', cd); s.collection.objects.link(cam); s.camera = cam; s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.view_settings.view_transform = 'Standard'
    if mode == 'poses':
        for i, f in enumerate((15, 55, 95, 130, 165, 200, 235, 270, 305)): cow('zebra' if i != 8 else 'brown', f, (i % 3) * 3.0, 0, -(i // 3) * 2.0, 90, seed=i)
        c, d, sc_, rx, ry = V((3, 0, -1.2)), V((0, -1, .12)), 9.6, 1500, 1000
    else: cow('zebra', 15, 0, 0, 0, 0); cow('zebra', 15, 1.7, 0, 0, 40); cow('brown', 15, 3.2, 0, 0, 40, lid=.3); c, d, sc_, rx, ry = V((2.0, -.4, .98)), V((0, -1, .10)), 4.2, 1500, 560
    cd.ortho_scale = sc_; cam.location = c + d * 20; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = rx, ry; s.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)

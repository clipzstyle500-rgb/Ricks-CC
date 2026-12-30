#!/usr/bin/env python3
"""The lion for the little sister video: "Black-Maned Male Lion - Rigged & Animated" by Animal Animator (Sketchfab 2c724cd1629641389f58eaffce7e8a37, CC Attribution).
The model has no lying pose, so its bones are turned here: belly on the ground, front legs forward, back legs folded, mouth closed, sleepy eyes.
lying() returns still meshes: nose towards -y, belly on z = 0."""
import bpy, os, math
from mathutils import Vector as V, Matrix, Quaternion
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', '2c724cd1629641389f58eaffce7e8a37', 'model.glb')


def lying(head=(0, 0, 0), jaw=0., lid=(.6, .6), warm=True, tail=1):
    """head = (nod down, turn to its left, tilt) in degrees."""
    b0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=F); new = [o for o in bpy.data.objects if o not in b0]; arm = next(o for o in new if o.type == 'ARMATURE')
    for t in list(arm.animation_data.nla_tracks): t.mute = True
    a = next(a for a in bpy.data.actions if a.name.startswith('Idle')); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
    PB = {b.name.rsplit('_', 1)[0]: b for b in arm.pose.bones}; M = {k: b.matrix.copy() for k, b in PB.items()}; arm.animation_data.action = None
    for k, b in PB.items(): b.matrix_basis = Matrix()
    W = arm.matrix_world; Wi = W.inverted()
    order = [b.name.rsplit('_', 1)[0] for b in arm.pose.bones]; par = {k: (PB[k].parent.name.rsplit('_', 1)[0] if PB[k].parent else None) for k in order}; kids = {k: [c for c in order if par[c] == k] for k in order}
    M = {k: W @ m for k, m in M.items()}                                                     # everything below in world space
    def sub(k): r = [k]; [r.extend(sub(c)) for c in kids[k]]; return r
    def turn(k, q, piv=None):
        p = piv or M[k].translation.copy(); T = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p)
        for s in sub(k): M[s] = T @ M[s]
    def aim(k, child, d): turn(k, (M[child].translation - M[k].translation).rotation_difference(V(d)))
    def move(k, v):
        for s in sub(k): M[s] = Matrix.Translation(v) @ M[s]
    ax = lambda a, d: Quaternion(a, math.radians(d)); X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
    lying.info = {k: tuple(round(c, 2) for c in M[k].translation) for k in ('pelvis', 'chest', 'head', 'jaw', 'upperarm.L', 'forearm.L', 'hand.L', 'fingers.L', 'thigh.L', 'shin.L', 'foot.L', 'toes.L', 'tail_01', 'eye.L')}
    root = next(k for k in order if k.startswith('root')); move(root, V((0, 0, -DROP))); turn(root, ax(X, -REAR), M['chest'].translation)
    for s, n in ((1, '.L'), (-1, '.R')):
        sx = 1 if M['upperarm' + n].translation.x > 0 else -1
        aim('upperarm' + n, 'forearm' + n, (sx * .20, .75, -.42)); aim('forearm' + n, 'hand' + n, (sx * .02, -1, -.32)); aim('hand' + n, 'fingers' + n, (0, -1, -.16))
        aim('thigh' + n, 'shin' + n, (sx * .50, -.85, -.16)); aim('shin' + n, 'foot' + n, (sx * .12, .95, -.20)); aim('foot' + n, 'toes' + n, (sx * .10, -1, -.10)); aim('toes' + n, 'claws_hind' + n, (sx * .1, -1, -.30)); aim('fingers' + n, 'claws_fore' + n, (0, -1, -.34))
    # tail curls round on the ground
    T_ = ['tail_0%d' % i for i in range(1, 10)]
    for i, k in enumerate(T_[:-1]): g = [-.75, -.55, -.10, 0, 0, 0, 0, 0][i]; an = math.radians([0, 4, 14, 30, 50, 72, 95, 118][i]); aim(k, T_[i + 1], (tail * math.sin(an), math.cos(an), g))
    nod, yaw, tilt = head
    for k, w in (('neck_01', .25), ('neck_02', .25), ('neck_03', .2), ('head', .3)): turn(k, ax(Z, yaw * w) @ ax(X, nod * w))
    f = (M['head'].to_quaternion() @ (lying.fwd if hasattr(lying, 'fwd') else V((0, 1, 0)))); turn('head', ax((M['jaw'].translation - M['head'].translation).normalized(), tilt))
    eyes = [M['eye.L'].translation, M['eye.R'].translation]; side = (eyes[0] - eyes[1]).normalized()
    turn('jaw', Quaternion(side, math.radians(jaw + JAW)))
    for n, l_ in zip(('.L', '.R'), lid): turn('eyelid_upper' + n, Quaternion(side, math.radians(LID * l_ * 42)), M['eye' + n].translation); turn('eyelid_lower' + n, Quaternion(side, math.radians(-LID * l_ * 14)), M['eye' + n].translation)
    lying.end = {k: tuple(round(c, 2) for c in M[k].translation) for k in ('forearm.L', 'hand.L', 'hand.R', 'fingers.L', 'shin.L', 'foot.L', 'toes.L', 'head', 'jaw', 'eye.L', 'eye.R', 'chest', 'pelvis', 'spine_02')}
    for k in order: PB[k].matrix = Wi @ M[k]; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in new:
        if o.type == 'MESH' and 'Ico' not in o.name:
            e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(e.matrix_world)
            if any('body' in t.name and 'fur' not in t.name for t in m.materials):
                nn = [v.normal.copy() for v in m.vertices]
                for v, n_ in zip(m.vertices, nn): v.co -= n_ * .012 * min(1, max(0, (v.co.z - .22) / .1))       # skin just under the fur
            out.append((o.name, m))
    for o in new: bpy.data.objects.remove(o)
    if warm:
        for m in {t for _, me in out for t in me.materials}:
            nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); l = bs.inputs['Base Color'].links; nm = m.name
            if not l or not any(w in nm for w in ('head', 'body', 'mane')): continue
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (1.75, 1.08, .50, 1) if 'head' in nm else (1.15, .86, .48, 1) if 'body' in nm else (2.0, 1.25, .62, 1); s_ = l[0].from_socket; nt.links.new(s_, x.inputs[6]); nt.links.new(x.outputs[2], bs.inputs['Base Color'])
    return out
DROP, REAR, JAW, LID = .56, 7, -19, 1


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ms = lying((8, 25, 0)); print(lying.end); print([(n, len(m.vertices), [x.name for x in m.materials], round(min(v.co.z for v in m.vertices), 2)) for n, m in ms])
    for n, m in ms: sc.collection.objects.link(bpy.data.objects.new(n, m))
    P = [v.co for _, m in ms for v in list(m.vertices)[::9]]; print('lo', [round(min(p[i] for p in P), 2) for i in range(3)], 'hi', [round(max(p[i] for p in P), 2) for i in range(3)])
    g = bpy.data.meshes.new('g'); g.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', g))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.render.resolution_x = 760; sc.render.resolution_y = 520; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); sc.view_settings.view_transform = 'Standard'
    s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; s.rotation_euler = (.8, -.3, -.6); sc.collection.objects.link(s); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 45
    for i, (p, t) in enumerate((((3.4, -2.0, 1.0), (0, -.2, .45)), ((1.2, -3.6, .9), (0, -.6, .5)), ((.9, -2.0, .7), (.05, -.95, .62)))):
        c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sys.argv[1]}{i}.png'; bpy.ops.render.render(write_still=True)

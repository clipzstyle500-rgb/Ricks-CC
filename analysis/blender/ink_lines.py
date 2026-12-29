#!/usr/bin/env python3
"""Thin dark drawn lines on the SET only (never over people), like the Ricks sets: edges of depth and surface direction, about 3-4 px at 1080.
Call after the picture is rendered: ink(sc, out_png, people_cards)."""
import bpy, os, cv2, numpy as np


def _mat(kind):
    m = bpy.data.materials.new('ink_' + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0])
    if kind == 'n':
        g = nt.nodes.new('ShaderNodeNewGeometry'); a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); nt.links.new(g.outputs['Normal'], a.inputs[0]); nt.links.new(a.outputs[0], e.inputs[0])
    else:
        c = nt.nodes.new('ShaderNodeCameraData'); d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[0].default_value = 1.; nt.links.new(c.outputs['View Distance'], d.inputs[1]); nt.links.new(d.outputs[0], e.inputs[0])
    return m


def ink(sc, out, cards, see_through=(), strength=.85, far=22., skip=()):
    r = sc.render; tmp = out + '_tmp.png'; vl = bpy.context.view_layer; objs = list(bpy.data.objects); hid = {o.name: o.hide_render for o in objs}
    sc.view_settings.view_transform = 'Raw'; sc.view_settings.exposure = 0; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.camera.data.dof.use_dof = False; r.image_settings.color_depth = '16'; r.filepath = tmp
    def go(): bpy.ops.render.render(write_still=True); return cv2.imread(tmp, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
    for o in list(cards) + list(see_through) + list(skip): o.hide_render = True
    vl.material_override = _mat('n'); n = go()[..., :3]; vl.material_override = _mat('d'); d = go()[..., 0]; vl.material_override = None
    for o in objs: o.hide_render = o not in cards if o.type == 'MESH' else hid[o.name]
    r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; al = go()[..., 3]
    for o in objs: o.hide_render = hid[o.name]
    os.remove(tmp); k = d.shape[1] / 1080
    lap = np.abs(cv2.Laplacian(d, cv2.CV_32F, ksize=1)) / np.maximum(d, 1e-3); sob = sum(np.hypot(cv2.Sobel(n[..., i], cv2.CV_32F, 1, 0), cv2.Sobel(n[..., i], cv2.CV_32F, 0, 1)) for i in range(3))
    e = np.maximum(np.clip((lap - .05) / .14, 0, 1), np.clip((sob - 1.3) / 2.2, 0, 1)); e = cv2.GaussianBlur(e, (0, 0), .75 * k); e = np.clip(e * 1.35, 0, 1)
    dist = 1 / np.maximum(d, 1e-3); e *= np.where(dist > far, .35, 1) * (dist < 90); e *= 1 - np.clip(cv2.GaussianBlur(cv2.dilate(al, np.ones((3, 3))), (0, 0), 1), 0, 1); a = (strength * e)[..., None]
    im = cv2.imread(out)[..., :3].astype(np.float32); cv2.imwrite(out, (im * (1 - a) + np.array([34, 22, 30]) * a).clip(0, 255).astype(np.uint8))

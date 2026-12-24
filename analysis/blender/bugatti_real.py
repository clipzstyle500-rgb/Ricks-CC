"""Bugatti v3 realism pass (user: 'Background toy look' vs Ricks): swap the toy materials of the hero set for real
CC0 photo textures (Poly Haven, downloaded to blender/ph/, gitignored), add an HDRI sky and real potted plants.
Ricks sets = realistic stone/plaster/wood under warm sun, flat cartoon characters on top."""
import bpy, os, math
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ph')


def pbr(mat, folder, size=1.0, tint=(1, 1, 1), bump=0.6, rough=None):
    """Rebuild `mat` in place as a world-space box-projected photo texture. size = metres per texture tile."""
    d = os.path.join(PH, folder)
    if not os.path.exists(os.path.join(d, 'diff.jpg')): return mat
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])

    def img(name, non_color=False):
        p = os.path.join(d, name)
        if not os.path.exists(p): return None
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.25; nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    di = img('diff.jpg'); mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
    mix.inputs[2].default_value = (*tint, 1); nt.links.new(di.outputs['Color'], mix.inputs[1]); nt.links.new(mix.outputs[0], bs.inputs['Base Color'])
    ro = img('rough.jpg', True)
    if ro is not None and rough is None: nt.links.new(ro.outputs['Color'], bs.inputs['Roughness'])
    else: bs.inputs['Roughness'].default_value = rough if rough is not None else 0.8
    no = img('nor.jpg', True)
    if no is not None:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        nt.links.new(no.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    return mat


def realify(M, tod='day'):
    pbr(M['court'], 'rock_tile_floor', 2.2, tint=(1.0, 0.92, 0.82), bump=0.8)        # irregular flagstones like the ref courtyard
    pbr(M['stucco'], 'beige_wall_001', 2.5, tint=(1.0, 0.78, 0.6), bump=0.5)          # warm plaster
    pbr(M['stucco2'], 'beige_wall_001', 2.5, tint=(1.0, 0.86, 0.7), bump=0.5)
    pbr(M['trim'], 'marble_01', 1.5, tint=(1.0, 0.96, 0.9), bump=0.3)                 # stone trim, columns, steps
    pbr(M['tiles'], 'clay_roof_tiles_02', 1.6, bump=0.9)
    pbr(M['doorwood'], 'wood_planks', 1.2, tint=(0.8, 0.6, 0.45), bump=0.5)
    pbr(M['stone'], 'stone_tiles_02', 1.4, tint=(1.0, 0.92, 0.82), bump=0.8)
    pbr(M['pot'], 'patterned_paving', 0.8, tint=(0.9, 0.6, 0.45), bump=0.4)
    for o in bpy.data.objects:                                                   # toy ball bougainvillea -> gone (real plants instead)
        if o.type == 'MESH' and o.active_material is not None and (o.active_material.name.startswith('bougain') or (o.active_material.name.startswith('leafy') and o.location.z > 1.5)): o.hide_render = True
    plants()


def load_gltf(name, loc, scale=1.0, rot=0.0):
    p = os.path.join(PH, name, name + '.gltf')
    if not os.path.exists(p): return []
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None or o.parent not in new]
    for r in roots:
        r.location = (r.location[0] + loc[0], r.location[1] + loc[1], r.location[2] + loc[2])
        r.scale = tuple(v * scale for v in r.scale); r.rotation_euler.z += rot
    return new


def plants():
    """Real potted plants along the villa front and by the car, like the ref's leafy pots on the steps."""
    spots = [(-5.0, -2.6, 2.2), (5.0, -2.6, 2.2), (-3.4, -3.3, 1.6), (3.4, -3.3, 1.6), (-7.6, -1.0, 2.6), (7.6, -1.0, 2.6),
             (-10.2, -0.8, 2.2), (10.2, -0.8, 2.2)]
    kinds = ['potted_plant_01', 'potted_plant_04', 'potted_plant_02', 'potted_plant_02', 'potted_plant_04', 'potted_plant_01', 'planter_box_01', 'planter_box_01']
    for (x, y, s), k in zip(spots, kinds): load_gltf(k, (x, y, 0.0), s, rot=x)

"""Rio Clips still: Rio knocked face-down in the dirt of a dusty western street, his hat flying off.
Own design (Rio cowboy outfit, own town, no signs or text); only Ricks techniques: low camera in the dirt, warm sun, blue sky,
dust puffs, foreground grass + pebbles, a stranger standing far behind, STYLE.md colour/light targets.
Usage: python western_still.py OUT.png [--res 1080x1920] [--samples 48]
"""
import bpy, math, os, sys, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_set as BS
import bugatti_real as BR
from ship3d import flat, postgrade, person
from scenes5 import box, physky, camera, cloud, tex_mat

R = random.Random(5)
SPR = '/tmp/claude-0/s/543218172822/scratchpad/west_spr'


def sprite(name, **pose):
    import milo_3d_sets as S, wardrobe as wd
    from PIL import Image
    os.makedirs(SPR, exist_ok=True)
    c = [c for c in wd.COSTUMES if c['name'] == name][0]
    if 'hat' in pose: c = dict(c, name=c['name'] + '_' + str(pose['hat']), hat=pose.pop('hat'))
    t, _ = S.milo_sprite(c, **pose)
    pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
    im = Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8), 'RGBA'); im = im.crop(im.getbbox())
    p = os.path.join(SPR, c['name'].replace(' ', '_') + '_%d.png' % R.randint(0, 99999)); im.save(p); return p


def cyl(r, h, loc, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts); o = bpy.context.object; o.data.materials.append(m); return o


def store(x, y, w, d, h, front_h, M, seed):
    """Wooden false-front store facing +x (toward the street): body, tall flat front, porch roof on posts, door, two windows."""
    wood, dark, trim, glass, porch = M
    box((x, y, h / 2), (d, w, h), wood)
    box((x + d / 2 + 0.06, y, front_h / 2), (0.12, w, front_h), wood)                                     # false front
    box((x + d / 2 + 0.14, y, front_h + 0.08), (0.2, w + 0.2, 0.16), trim)                                 # cornice
    for k in range(int(w / 1.2)): box((x + d / 2 + 0.13, y - w / 2 + 0.6 + k * 1.2, front_h - 0.5), (0.03, 0.05, 0.7), dark)   # board battens
    box((x + d / 2 + 1.3, y, 2.75), (2.6, w + 0.1, 0.1), porch)                                            # porch roof
    for s in (-1, 1): box((x + d / 2 + 2.5, y + s * (w / 2 - 0.1), 1.35), (0.14, 0.14, 2.7), trim)        # posts
    box((x + d / 2 + 1.3, y, 0.12), (2.6, w + 0.1, 0.24), porch)                                           # boardwalk
    box((x + d / 2 + 0.14, y, 1.1), (0.06, 1.0, 2.0), dark)                                                # door
    for s in (-1, 1):
        if w > 3.2:
            box((x + d / 2 + 0.14, y + s * w * 0.3, 1.45), (0.05, 1.0, 1.2), glass)
            box((x + d / 2 + 0.17, y + s * w * 0.3, 1.45), (0.03, 1.1, 0.08), trim)


def build(shot='fall'):
    sc, M = BS.new_scene()
    physky(sc, 38, 200, strength=0.2, sun_energy=3.0, sun_col=(1, 0.9, 0.76), angle=2.0)    # sun from behind-left: warm rim, blue sky
    for i, (x, z, s) in enumerate(((-30, 60, 40), (40, 75, 50), (10, 95, 36))):
        for k in range(3): cloud((x + R.uniform(-8, 8), 160 + k, z + R.uniform(-4, 4)), s * R.uniform(0.5, 0.9), seed=i * 10 + k, strength=1.2)

    dirt = tex_mat('dirt', 'noise', (0.62, 0.38, 0.14), (0.8, 0.56, 0.24), scale=0.6, rough=0.95, bump=0.25, extra=[(0.5, (0.72, 0.47, 0.19))])
    box((0, 30, -0.05), (120, 140, 0.1), dirt)
    rut = flat('rut', (0.54, 0.38, 0.23), 0.95)
    for s in (-0.9, 0.9): box((s + 0.3, 30, 0.003), (0.35, 120, 0.004), rut)                              # wagon ruts down the street

    wood = flat('wood', (0.5, 0.33, 0.2), 0.8); BR.pbr(wood, 'wood_planks', size=1.6, tint=(1.0, 0.78, 0.58))
    wood2 = flat('wood2', (0.62, 0.3, 0.22), 0.8); BR.pbr(wood2, 'wood_planks', size=1.6, tint=(1.0, 0.55, 0.45))
    wood3 = flat('wood3', (0.5, 0.52, 0.5), 0.8); BR.pbr(wood3, 'wood_planks', size=1.6, tint=(0.7, 0.8, 0.85))
    dark = flat('wdark', (0.18, 0.12, 0.09), 0.8); trim = flat('trim', (0.86, 0.8, 0.68), 0.7)
    glass = flat('glass', (0.16, 0.24, 0.34), 0.15, emit=0.15); porch = flat('porch', (0.36, 0.24, 0.15), 0.85)
    y = 2.0
    for i, (w, h, fh, wm) in enumerate(((4.4, 3.6, 5.2, wood2), (3.6, 3.2, 4.4, wood), (5.0, 4.0, 6.0, wood3), (3.4, 3.0, 4.2, wood2), (4.6, 3.8, 5.4, wood), (4.0, 3.4, 4.8, wood3))):
        store(-8.2, y + w / 2, w, 6.0, h, fh, (wm, dark, trim, glass, porch), i); y += w + 0.4
    for k in range(5): BR.load_gltf('barrel_03', (-5.0, 3.4 + k * 0.05 + (k // 2) * 6.5, 0.24), 1.0)
    BR.load_gltf('wooden_crate_01', (-5.1, 9.6, 0.24), 1.2); BR.load_gltf('wooden_crate_01', (-5.0, 15.2, 0.24), 1.0, rot=0.4)

    mesa = flat('mesa', (0.74, 0.42, 0.3), 0.9); mesa2 = flat('mesa2', (0.66, 0.36, 0.3), 0.9)
    for (x, yy, w, d, h, m) in ((25, 120, 40, 14, 22, mesa), (-20, 150, 30, 12, 30, mesa2), (60, 140, 36, 12, 16, mesa2), (8, 170, 50, 14, 36, mesa)):
        box((x, yy, h / 2 - 2), (w, d, h), m); box((x, yy, h - 1.4), (w * 1.06, d * 1.06, 1.4), m)
    cac = flat('cactus', (0.3, 0.52, 0.3), 0.7)
    for (x, yy, h) in ((7.5, 18, 2.6), (12, 34, 3.2), (5.5, 48, 2.2)):
        cyl(0.22, h, (x, yy, h / 2), cac, verts=12)
        for s, hh in ((-1, 0.55), (1, 0.7)):
            cyl(0.14, 0.7, (x + s * 0.45, yy, h * hh), cac, rot=(0, math.radians(90), 0), verts=10); cyl(0.14, 0.9, (x + s * 0.8, yy, h * hh + 0.4), cac, verts=10)
    pole = flat('pole', (0.32, 0.22, 0.15), 0.8); wire = flat('wire2', (0.08, 0.07, 0.07), 0.6)
    for k in range(5):                                                                                      # telegraph poles down the right side
        py = 6 + k * 12; cyl(0.12, 7.0, (4.6, py, 3.5), pole, verts=8); box((4.6, py, 6.6), (1.6, 0.12, 0.12), pole)
        if k < 4:
            for s in (-0.6, 0.6): box((4.6 + s, py + 6, 6.75), (0.02, 12, 0.02), wire)

    grass = flat('drygrass', (0.78, 0.62, 0.3), 0.8); peb = flat('pebble', (0.7, 0.6, 0.5), 0.85)
    for _ in range(70):                                                                                     # dry tufts + pebbles, thick near the lens
        gx, gy = R.uniform(-4, 6), R.uniform(-1.2, 30) ** 1.0
        if R.random() < 0.5:
            for j in range(6):
                bpy.ops.mesh.primitive_cone_add(radius1=0.025, depth=R.uniform(0.25, 0.55), location=(gx, gy, 0.15), rotation=(R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), 0), vertices=4)
                bpy.context.object.data.materials.append(grass)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=R.uniform(0.04, 0.12), location=(gx, gy, 0.02), segments=10, ring_count=6)
            o = bpy.context.object; o.scale.z = 0.5; o.data.materials.append(peb)

    if shot == 'draw':                                                                                       # plate only: Rio + effects are composited in 2D (western_draw.py)
        camera(sc, (0.4, -1.2, 1.0), (0.2, 8.0, 1.9), 30, roll=-4.0, focus=(0.2, 0.9, 1.2), fstop=1.4); return sc
    # Rio face-down in the dirt (card tipped onto its side), hat flying off above him; the stranger stands far down the street
    cam = (1.6, -2.6, 0.42)
    coll = bpy.data.collections['chars']
    rio = person(sprite('Rio cowboy', hat='messy', eyes='wide', mouth='O', arm_l=(-160, 0.55), arm_r=(-20, 0.55)), (0.2, 0.9, 0.0), 1.75, cam, coll)
    rio.scale.x = -1; rio.rotation_euler = (0, math.radians(84), rio.rotation_euler.z); rio.location.z = 0.36; rio.location.x = -0.55
    strg = person(sprite('Detective', eyes='squint', mouth='smirk'), (1.2, 12.0, 0), 1.75, cam, coll); strg.scale.x = -1
    hat_m = flat('hat3d', (0.8, 0.6, 0.38), 0.7); band = flat('band', (0.24, 0.15, 0.11), 0.6)
    hx, hy, hz = 0.9, 1.4, 1.15
    cyl(0.4, 0.03, (hx, hy, hz), hat_m, rot=(math.radians(28), math.radians(-20), 0), verts=32)
    cyl(0.2, 0.24, (hx - 0.03, hy - 0.06, hz + 0.11), hat_m, rot=(math.radians(28), math.radians(-20), 0), verts=24)
    cyl(0.205, 0.05, (hx - 0.015, hy - 0.03, hz + 0.04), band, rot=(math.radians(28), math.radians(-20), 0), verts=24)
    for k in range(7):                                                                                      # dust puffs where he hit the ground
        cloud((R.uniform(-0.9, 1.1), 0.9 + R.uniform(-0.2, 0.4), R.uniform(0.1, 0.5)), R.uniform(0.35, 0.7), col=(0.9, 0.74, 0.52), seed=100 + k, strength=0.9)
    camera(sc, cam, (0.3, 6.0, 1.05), 28, roll=-3.0, focus=(0.2, 0.9, 0.3), fstop=4.0)
    return sc


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 32
    sc = build(); print('render', round(BS.render(sc, out, res, smp, -0.3), 1), 's'); postgrade(out)

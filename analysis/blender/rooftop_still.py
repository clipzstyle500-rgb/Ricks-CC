"""Rio Clips still: the girl on a rooftop at sunset, built to STYLE.md (pass 44).
01 colour: frame L ~48, sat ~45, one signature colour (orange sky); 03 light: sun BEHIND her (rim light), warm highlights,
blue-violet shadows, ~1% clipped; 02 line: sprite outline thin on the lit side, thicker on the shadow side.
No text, letters, logos or numbers anywhere.  Usage: python rooftop_still.py OUT.png [--res 1080x1920] [--samples 48]
"""
import bpy, math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import bugatti_set as BS
import bugatti_real as BR
from ship3d import flat, postgrade
from scenes5 import box, physky, camera, bloom, cloud, sky

R = random.Random(7)
RC = random.Random(99)      # clouds: own stream, so the city layout stays fixed


def build():
    sc, M = BS.new_scene()
    # sunset: low sun behind the girl (camera looks toward +y, sun at the far left-back), warm orange key, cool fill from the sky
    physky(sc, 3.0, 97, strength=0.55, sun_energy=3.2, sun_col=(1.0, 0.56, 0.3), angle=2.0)
    sky(sc, [(0.5, (1.0, 0.42, 0.16)), (0.53, (1.0, 0.55, 0.25)), (0.6, (0.95, 0.45, 0.38)), (0.72, (0.55, 0.36, 0.55)), (0.9, (0.2, 0.22, 0.48))], 1.0)   # sunset gradient (signature orange)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(60), 0, math.radians(-150)))
    f = bpy.context.object.data; f.energy = 0.9; f.color = (0.62, 0.64, 1.0); f.angle = math.radians(20)   # blue-violet shadow fill
    for i, (x, z, s) in enumerate(((-60, 26, 34), (25, 34, 40), (70, 20, 26))):
        for k in range(3): cloud((x + R.uniform(-8, 8), 220 + k, z * 0.7 + R.uniform(-3, 4)), s * R.uniform(0.5, 0.9), col=(1.0, 0.62, 0.42), seed=i * 10 + k, strength=1.1)

    sun = flat('sundisc', (1.0, 0.78, 0.45), 0.5, emit=9)                 # the low sun itself, half behind the far blocks
    bpy.ops.mesh.primitive_uv_sphere_add(radius=7, location=(-58, 200, 19)); bpy.context.object.data.materials.append(sun)
    glow = flat('sunglow', (1.0, 0.6, 0.3), 0.5, emit=1.6)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=18, location=(-58, 230, 19)); bpy.context.object.data.materials.append(glow)
    for i, (x, z, w) in enumerate(((-40, 62, 40), (30, 80, 46), (55, 44, 30), (-10, 100, 52))):   # pink sunset clouds in the upper sky
        for k in range(3): cloud((x + RC.uniform(-10, 10), 200 + k, z + RC.uniform(-4, 4)), w * RC.uniform(0.6, 1.0), col=(1.0, 0.66, 0.6), seed=50 + i * 10 + k, strength=1.4)
    # roof deck: stone tiles, low parapet with a cap, a water tank, a vent box, plants, a bench, string of warm bulbs
    deck = flat('deck', (0.6, 0.52, 0.46), 0.7); BR.pbr(deck, 'stone_tiles_02', size=1.2, tint=(1.0, 0.84, 0.72))
    box((0, 3, -0.1), (16, 16, 0.2), deck)
    wall = flat('parapet', (0.78, 0.62, 0.5), 0.8); BR.pbr(wall, 'beige_wall_001', size=1.5, tint=(1.0, 0.86, 0.74))
    cap = flat('cap', (0.86, 0.8, 0.72), 0.6)
    for c, s in (((0, 7.0, 0.5), (16, 0.3, 1.0)), ((-6.0, 3, 0.5), (0.3, 8, 1.0))):
        box(c, s, wall); box((c[0], c[1], 1.05), (s[0] + 0.12, s[1] + 0.12, 0.1), cap)
    tank = flat('tank', (0.36, 0.42, 0.55), 0.45, metal=0.5)
    leg = flat('leg', (0.12, 0.12, 0.14), 0.5, metal=0.6)
    box((3.6, 6.1, 0.45), (1.4, 0.9, 0.9), flat('vent', (0.55, 0.57, 0.6), 0.4, metal=0.4))
    BR.load_gltf('painted_wooden_bench', (1.9, 6.2, 0), 1.0, rot=math.radians(180))
    BR.load_gltf('potted_plant_04', (-1.6, 6.3, 0), 1.3)
    BR.load_gltf('potted_plant_02', (1.25, 3.6, 0), 1.2)
    BR.load_gltf('planter_box_01', (-1.9, 2.2, 0), 1.0, rot=math.radians(90))
    bulb = flat('bulb', (1.0, 0.72, 0.38), 0.3, emit=1.4)
    wire = flat('wire', (0.05, 0.05, 0.06), 0.5)
    for i in range(11):                                            # sagging string of bulbs across the back of the roof
        x = -4.0 + i * 0.8; z = 2.5 - 0.4 * math.sin(math.pi * i / 10)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(x, 6.7, z)); bpy.context.object.data.materials.append(bulb)
        box((x + 0.4, 6.7, z - 0.03), (0.8, 0.012, 0.012), wire)

    # city below: blocks in blue-violet shade, warm lit windows, sun rim on the tops (no signs, no text)
    bmat = [flat('bld%d' % i, c, 0.85) for i, c in enumerate(((0.26, 0.28, 0.42), (0.34, 0.3, 0.44), (0.22, 0.26, 0.38), (0.4, 0.34, 0.42)))]
    win = flat('win', (1.0, 0.7, 0.4), 0.4, emit=3.0)
    for row, (y0, zt) in enumerate(((32, -30), (58, -32), (95, -36), (150, -42))):
        x = -60.0
        while x < 60:
            w = R.uniform(4, 9); h = R.uniform(24, 40) + row * 7; d = R.uniform(4, 8)
            box((x + w / 2, y0 + R.uniform(-2, 2), zt + h / 2), (w, d, h), R.choice(bmat))
            if row < 2:
                for k in range(int(h / 2.2)):
                    for j in range(int(w / 1.6)):
                        if R.random() < 0.3: box((x + 0.8 + j * 1.6, y0 - d / 2 - 0.05, zt + 1.5 + k * 2.2), (0.6, 0.05, 0.9), win)
            x += w + R.uniform(0.5, 2.5)

    bounce = bpy.data.lights.new('bounce', 'AREA'); bounce.energy = 120; bounce.size = 4; bounce.color = (1.0, 0.75, 0.55)   # warm bounce off the deck onto her front
    o = bpy.data.objects.new('bounce', bounce); sc.collection.objects.link(o); o.location = (0.6, -2.5, 0.6); o.rotation_euler = (math.radians(70), 0, 0)
    # the girl: medium shot, three-quarter, happy, one hand up shading her eyes toward the sunset
    cam = (0.6, -1.5, 1.2)
    BS.actor('girl', (0.35, 0.9, 0), cam, h=1.75, eyes='happy', mouth='smile', arm_l=(-150, 0.6), arm_r=(150, 0.6))
    camera(sc, cam, (0.2, 4.0, 1.75), 30, roll=1.2, focus=(0.35, 0.9, 1.4), fstop=3.2)
    return sc


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]
    res = tuple(int(v) for v in (a[a.index('--res') + 1] if '--res' in a else '540x960').split('x'))
    smp = int(a[a.index('--samples') + 1]) if '--samples' in a else 32
    sc = build(); print('render', round(BS.render(sc, out, res, smp, -0.3), 1), 's'); postgrade(out)

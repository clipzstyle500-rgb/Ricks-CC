#!/usr/bin/env python3
"""The lazy spy (long video, 16:9), hook picture: he sleeps with his head hanging off the sofa, his family is angry; nobody sees the helicopter, the penguin and the golden case.
python lazy_spy_hook.py OUT.png [--scale 50] [--samples 24] [--box x0,y0,x1,y1]        (first: scripts/fetch_models.py with the uids in M2, scripts/fetch_textures.py wood_planks plastered_wall_02 wood_floor_worn beige_wall_001)
Models (Sketchfab, CC Attribution): "Sofa" by meipal, "African penguin (Spheniscus demersus) Low poly" by Major, "US Army UH-60M Black Hawk low poly model" by Yi Tsung Lee, "Briefcase (low poly, game ready)" by TampaJoey,
"Monstera Deliciosa Potted Mid-Century plant" by Giora, "Sleepy Comfy Cat" by Leonard_Doye / Leoskateman, "Cafe Wall Pictures" by Guy in a Poncho, "Persian Qashqai Rug" by mfb64. Textures: Poly Haven (CC0)."""
from whistler_room import *
import whistler_room as WR
q = random.Random(4)
WR.M_.update(sofa='25e5fc831bde40308b30a9c15ef9ac39', penguin='9e59070815fe451d93398e2ebdb9bb92', heli='854bf0feee5b42dc92ac5329976f7942', case='93e424f7d6864bcea92179969aa6cb53', plant='1ab9bf841df04c07b1819be596327629', cat='2c2baa9563db4f20ba23f869ec3288dc', pics='7016b8389cdc45658bb1399f476fad00')
RS.S['ls_boy'] = dict(B_, main=(74, 168, 84), sec=(250, 240, 222), accent=(250, 240, 222), top='jacket_zip', shape='tube', build=.86, tall=1.0, legs_k=.92, shoe_col=(214, 48, 44), hair='spiky', hair_col=(226, 104, 36), brow_col=(160, 70, 26), blush=True)
RS.S['ls_dad'] = dict(B_, main=(240, 184, 62), sec=(70, 92, 130), accent=(250, 240, 222), top='sweater', shape='pear', build=1.22, tall=1.04, legs_k=.84, shoe_col=(104, 66, 40), hat='bucket', hat_col=(150, 158, 96), hair='tufts', hair_col=(176, 84, 36), mustache=True, must_col=(176, 84, 36), brow_col=(130, 60, 26))
RS.S['ls_mum'] = dict(B_, main=(206, 62, 116), sec=(255, 246, 230), accent=(250, 214, 110), top='blouse', shape='bell', build=1.06, tall=1.04, legs_k=.86, shoe_col=(206, 62, 116), hair='bun', hair_col=(140, 62, 34), brow_col=(110, 48, 26), blush=True)
RS.S['ls_nora'] = dict(B_, main=(118, 92, 206), sec=(255, 246, 230), accent=(250, 204, 80), top='stripes', shape='bell', build=.94, tall=.84, legs_k=.66, shoe_col=(250, 240, 222), hair='cowlick', hair_col=(226, 104, 36), brow_col=(160, 70, 26), glasses=True, blush=True)
E['ls_zz'] = dict(E['closed'], mouth='o', mouth_s=2.3); E['ls_dad'] = dict(E['angry'], mouth='teeth', pupil=(-.8, .55)); E['ls_mum'] = dict(E['angry'], mouth='o', mouth_s=1.8, pupil=(-.8, .5)); E['ls_nora'] = dict(E['smug'], eyes='half', mouth='frown', pupil=(-.85, .3))
CAM = V((.0, -5.75, 1.42)); TGT = V((.02, .6, 1.06)); X0, X1, Y1, HC = -3.0, 3.0, 2.2, 2.95; SX, SY = -.72, .05; CAST = []
def posed(key, h, M4, skip='Icosphere'):
    """Model with bones, baked in its own standing pose, feet on the ground."""
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sf', WR.M_[key], 'model.glb')); new = [o for o in bpy.data.objects if o not in b]; bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ms = []
    for o in new:
        if o.type == 'MESH' and not o.name.startswith(skip): e = o.evaluated_get(dg); m = bpy.data.meshes.new_from_object(e); m.transform(o.matrix_world); ms.append(m)
    for o in new: bpy.data.objects.remove(o)
    lo, hi = bbox(ms); return [put(m, M4 @ Matrix.Scale(h / (hi.z - lo.z), 4) @ Matrix.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))) for m in ms]
def who(k, h, x, y, z, ang, Pr, e, rot=0.): T.DM[k] = h / 2.69; B5.SPEC[k] = k; CAST.append((k, h, (x, y, z), ang, Pr, e, rot))


def scene(sc):
    BS.sky(sc, [(.49, (.86, .90, .92)), (.52, (.62, .82, .95)), (.60, (.26, .58, .92)), (.75, (.10, .36, .80))], 1.0); K['mats']()
    wall = P('wl', 'plastered_wall_02', 2.2, (.12, .42, .86), 1.); wood = P('wd', 'wood_planks', .8, (.95, .66, .42), .8); wht = P('wp', 'wood_planks', .9, (1.25, 1.15, 1.0), .3); flr = P('fl', 'wood_floor_worn', 2.0, (1.1, .80, .58), 1.); cel = P('ce', 'beige_wall_001', 1.8, (.98, .90, .76), .4)
    box((0, -1.6, -.05), (9, 8.4, .1), flr); box((0, -1.6, HC + .05), (9, 8.4, .1), cel)
    wx, wz, ww, wh = -1.02, 1.80, 2.30, 1.22
    for c, s in ((((X0 - 1 + wx - ww / 2) / 2, HC / 2), (wx - ww / 2 - X0 + 1, HC)), (((wx + ww / 2 + X1 + 1) / 2, HC / 2), (X1 + 1 - wx - ww / 2, HC)), ((wx, (wz - wh / 2) / 2), (ww, wz - wh / 2)), ((wx, (wz + wh / 2 + HC) / 2), (ww, HC - wz - wh / 2))): box((c[0], Y1 + .08, c[1]), (s[0], .16, s[1]), wall)
    lw = (-2.3, -.5, .9, 2.4)
    for y0, y1, z0, z1 in ((-5.8, lw[0], 0, HC), (lw[1], Y1 + .1, 0, HC), (lw[0], lw[1], 0, lw[2]), (lw[0], lw[1], lw[3], HC)): box((X0 - .06, (y0 + y1) / 2, (z0 + z1) / 2), (.12, y1 - y0, z1 - z0), wall)
    box((X1 + .06, -1.6, HC / 2), (.12, 8.4, HC), wall)
    for z, h, d in ((.09, .18, .035), (HC - .05, .10, .05)): box((0, Y1 - d / 2, z), (X1 - X0, d, h), wht); box((X0 + d / 2, -1.6, z), (d, 8, h), wht); box((X1 - d / 2, -1.6, z), (d, 8, h), wht)
    # window: outer frame, sill, one thin bar, so the helicopter stays free
    for c, s in (((wx, wz + wh / 2 + .05), (ww + .26, .11)), ((wx - ww / 2 - .06, wz), (.12, wh)), ((wx + ww / 2 + .06, wz), (.12, wh)), ((wx - .46, wz), (.055, wh))): box((c[0], Y1 - .01, c[1]), (s[0], .09 if s[0] != .055 else .06, s[1]), wood)
    box((wx, Y1 - .02, wz - wh / 2 - .03), (ww + .30, .14, .06), wood)
    # garden and town hill outside, helicopter
    box((0, 42, -3.1), (160, 78, .1), P('grd', 'leafy_grass', 1.4, (.80, 1.25, .42), 1.0)); tr_ = made(K['tree_'])
    for o in [o for o in tr_ if o.data.materials and o.data.materials[0].name.startswith('ldk')]: tr_.remove(o); bpy.data.objects.remove(o)
    dup(tr_, [(-5.6, 15, -2.3, 10, .95), (-3.2, 19, -2.3, 80, .90), (1.3, 17, -2.3, 200, .95), (3.0, 21, -2.3, 30, 1.0), (-8, 22, -2.3, 130, 1.1), (-1.0, 25, -2.3, 60, .9)] + [(q.uniform(-26, 20), q.uniform(34, 48), -3.2, 50 * i, q.uniform(1.0, 1.4)) for i in range(16)])
    tint(real('heli', (None, None, 1.75 * HK), T_(*HP, HR, 0, 9)), (.55, .60, .75), .6)
    # curtains
    cu = weave('cu', (.82, .42, .08), (.92, .55, .14), 70)
    for sx, w in ((-1, .30), (1, .30)):
        xs = np.linspace(0, 1, 60); zs = np.linspace(0, 1, 18); x0 = wx + sx * (ww / 2 + .07); vs = [(x0 + sx * (u - .35) * w * (1 - .35 * math.sin(math.pi * min(1, v * 1.25))), Y1 - .16 - .035 * math.sin(u * 26) * (.6 + .4 * v), wz + wh / 2 + .17 - v * (wh + .46)) for v in zs for u in xs]; mesh('cur', vs, [(i * 60 + j, i * 60 + j + 1, i * 60 + 61 + j, i * 60 + 60 + j) for i in range(17) for j in range(59)], cu, True)
    sweep('rod', [(wx - 1.48, Y1 - .16, wz + wh / 2 + .18), (wx + 1.48, Y1 - .16, wz + wh / 2 + .18)], .018, wood, 12); [ball((wx + s * 1.49, Y1 - .16, wz + wh / 2 + .18), .036, wood, seg=16) for s in S1]
    # furniture and props: all real models
    tint(real('sofa', (2.62, 1.10, 1.06), T_(SX, SY, 0), rz=SRZ), (1.55, 1.30, .40), 1.15); real('rug', (3.6, 1.75, .012), T_(.10, -1.15, .002, 3))
    tint(real('cat', (.74, None, None), T_(SX - .70, SY - .24, .465, 0), lambda i, n: True, CR), (1.5, 1.45, 1.4), .8)
    posed('penguin', .80, T_(-1.72, -1.16, .012, PR))
    for o in real('case', (.56, None, None), T_(-2.02, -.80, .012, 8)): gold = flat('gld', (1.0, .56, .10), .24, metal=1.); o.data.materials.clear(); o.data.materials.append(gold)
    real('plant', (None, None, 1.62), T_(-2.62, 1.72, 0, 40)); [real('pics', (w, .03, None), T_(x, Y1 - .02, z), lambda i, n, f=f: f in n, -90) for f, w, x, z in (('picture_2', .34, .68, 2.12), ('picture_1', .42, 1.98, 2.22))]
    # ---- people
    Pr = dict(RR.idle(0), breathe=0, lean=.2); Pr['arms'] = {1: [(.44, -.02, .10), (.62, -.42, .10)], -1: [(-.40, .20, .10), (-.14, .34, .30)]}; Pr['legs'] = {1: [(.20, .44, .08), (.24, .88, .06)], -1: [(-.02, .44, .06), (.12, .88, .04)]}; who('ls_boy', 2.14, *BP_, 14, Pr, 'ls_zz', 180 + BR)
    Pr = dict(RR.idle(.25)); Pr['lean_side'] = -5; Pr['arms'] = {-1: [(-.46, .20, .06), (-.24, .46, .16)], 1: [(.42, .06, .16), (.84, .12, .26)]}; Pr['legs'] = {s: [(s * .08, .5, .05), (s * .13, 1, .02)] for s in S1}; who('ls_dad', 1.86, 1.06, 1.35, .075, 328, Pr, 'ls_dad')
    Pr = dict(RR.idle(.25)); Pr['lean_side'] = -6; Pr['arms'] = {1: [(.44, .20, .06), (.15, .44, .14)], -1: [(-.44, .20, .06), (-.24, .44, .14)]}; Pr['legs'] = {s: [(s * .08, .5, .05), (s * .13, 1, .02)] for s in S1}; who('ls_mum', 1.80, 2.42, 1.20, .075, 326, Pr, 'ls_mum')
    Pr = dict(RR.idle(.25)); Pr['lean_side'] = 3; Pr['arms'] = {1: [(.40, .18, .06), (.13, .40, .14)], -1: [(-.40, .18, .06), (-.22, .40, .14)]}; Pr['legs'] = {s: [(s * .07, .5, .05), (s * .12, 1, .02)] for s in S1}; who('ls_nora', 1.28, 1.64, .62, .07, 330, Pr, 'ls_nora')
    # ---- light: warm morning sun from the left window, soft sky help
    sd = V((1, .52, -.42)); bpy.ops.object.light_add(type='SUN', rotation=sd.to_track_quat('-Z', 'Y').to_euler()); s = bpy.context.object.data; s.energy = 5.; s.color = (1, .80, .54); s.angle = D2(1.2)
    def area(loc, to, e, size, col): a = bpy.data.lights.new('a', 'AREA'); a.energy = e; a.size = size; a.color = col; o = bpy.data.objects.new('a', a); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-.4, -4.6, 2.6), (0, .8, .9), 95, 2.6, (1, .90, .76)); area((-2.7, -1.6, 2.0), (.4, .9, .9), 40, 1.1, (1, .84, .62)); area((2.7, -1.8, 2.4), (.6, .8, 1.0), 22, 1.2, (.70, .82, 1))
    area((.1, -3.9, 2.1), (-.4, -1.1, .7), 34, 1.2, (1, .90, .74))
    bpy.context.view_layer.update(); shoot2()
def shoot2():
    RA = []; sc = bpy.context.scene
    for k, h, Q_, ang, Pr, e, rot in CAST: r = B5.R(k, Q_, 0, dict(Pr), e, h=h); r['pose']['rig'].pop('yaw'); r['pose']['rig']['ang'] = ang % 360; r['h'] = h * B5.CROP / B5.CHAR_PX; r['P'] = (Q_[0], Q_[1], Q_[2] - .07 * B5.D_OUT / B5.CHAR_PX * h * (1 if not rot else -1)); r['rot'] = rot; RA.append(r)
    b4 = set(bpy.data.objects); B5._old_place(RA, tuple(CAM)); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in b4]:                          # the sleeper lies against the sofa: lean his picture back
        c = o.matrix_world.translation; print(o.name, [round(a, 2) for a in c], [round(a, 2) for a in o.dimensions])
        if abs(c.x - BP_[0]) < .25 and abs(c.y - BP_[1]) < .1: o.matrix_world = Matrix.Translation((0, BP_[1], .30)) @ Matrix.Rotation(-D2(TILT), 4, 'X') @ Matrix.Translation((0, -BP_[1], -.30)) @ o.matrix_world
    cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(c); sc.camera = c; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = 38; cd.clip_end = 900; c.location = CAM; c.rotation_euler = (TGT - CAM).to_track_quat('-Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', D2(-1.2)); cd.dof.use_dof = True; cd.dof.focus_distance = 5.2; cd.dof.aperture_fstop = 8
    r = sc.render; k = float(opt('--scale', 100)) / 100; r.resolution_x, r.resolution_y = int(1920 * k), int(1080 * k); r.engine = 'CYCLES'; y = sc.cycles; y.device = 'CPU'; y.samples = int(opt('--samples', 80)); y.use_denoising = True; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 2; y.transparent_max_bounces = 24; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4.
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(opt('--exp', .42)); r.filepath = OUTP
    if '--box' in ARG: x0, y0, x1, y1 = [float(v) for v in opt('--box', '').split(',')]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080
    bpy.ops.render.render(write_still=True)


BP_ = tuple(float(v) for v in opt('--bp', '-1.62,-1.12,1.40').split(',')); BR = float(opt('--br', 62)); TILT = 8; SRZ, CR, PR = 0, -70, 20; HP, HR, HK = (-1.60, 17, 2.75), 218, .74
if __name__ == '__main__': sc, I_M = BS.new_scene(); BM.mats_med(I_M); scene(sc)

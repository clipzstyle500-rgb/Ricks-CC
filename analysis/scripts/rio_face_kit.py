"""Character kit (2026-12-25), built on the 14 Ricks hits (character_deep_dive.md §2, PLAYBOOK pass 20 + 42):
1. every character + outfit, front and 3/4 view (3/4 = features slid ~0.16 head widths round the ball, head tilted, as in the hits);
2. Rio's six hit expressions (deadpan 47 %, happy 18 %, smug 12 %, angry 9 %, shocked 7 %, eyes closed 6 %),
   each split into separate EYES / BROWS / MOUTH pieces (transparent PNGs) + the full face;
3. blink test video: eyes lead, head follows 3 frames later (5-6 eased frames), blink every 3-4 s
   (squint-closed-squint, hides the expression swap). Left = subtle, right = exaggerated.
Usage: python rio_face_kit.py [sheet|faces|blink|all]
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milo_3d_sets as S, milo_animation as ma, wardrobe as wd, bugatti_cast as BC

OUT = os.path.join(HERE, '..', 'rio_clips', 'characters')
COST = {c['name']: c for c in wd.COSTUMES}
RIO = COST['Rio']
ma.RICKS_EYES = True
CAST = [('Rio', RIO), ('Rio cowboy', COST['Rio cowboy']), ('Girl', BC.GIRL), ('Thief', BC.THIEF), ('Guard', BC.GUARD), ('Cop', BC.COP)]
EXPR = [  # name, face pose (eyes, brows, mouth as separate controls)
    ('1_deadpan', dict(eyes='half', brows='flat', brow=0.0, brow_tilt=0.0, mouth='line')),
    ('2_happy', dict(eyes='happy', brows='flat', brow=0.02, brow_tilt=-0.2, mouth='grin')),
    ('3_smug', dict(eyes='half', look=0.6, brows='one_up', brow=0.0, brow_tilt=0.0, mouth='smirk')),
    ('4_angry', dict(eyes='open', brows='flat', brow=-0.01, brow_tilt=1.0, mouth='teeth')),
    ('5_shocked', dict(eyes='wide', brows='flat', brow=0.05, brow_tilt=-0.7, mouth='O')),
    ('6_eyes_closed', dict(eyes='closed', brows='flat', brow=0.02, brow_tilt=-0.3, mouth='smile')),
]


def to_img(t):
    pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
    return Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8), 'RGBA')


def body(c, **pose):
    t, _ = S.milo_sprite(c, **pose); im = to_img(t); return im.crop(im.getbbox())


def sheet():
    W, H = 6 * 300, 2 * 620; out = Image.new('RGB', (W, H), (226, 216, 202))
    for i, (n, c) in enumerate(CAST):
        for r, pose in enumerate((dict(eyes='open', mouth='smile'), dict(eyes='look_r', mouth='smile', slide=0.16, tilt=-6.0))):
            im = body(c, **pose); im.thumbnail((280, 590)); out.paste(im, (i * 300 + (300 - im.width) // 2, r * 620 + 600 - im.height), im)
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, 'cast_front_and_34.png'); out.save(p); return p


def head(pose, D=400, c=RIO, slide=0.0, tilt=0.0):
    """Head on its own layer with the shading finish; face features drawn by ma.face via head_layer."""
    pz = dict(pose, slide=slide, tilt=tilt)
    S.ck.OUTLINE = S.LIT_LINE
    L, neck = ma.head_layer(D, pz, c=c, fill=S.FACE_WHITE)
    S.ck.OUTLINE = 0.034
    return S.ricks_head_finish(S.sphere_shade(L, D, 1), D, 1)


def pieces(pose, D=400):
    """EYES / BROWS / MOUTH as separate transparent layers, same canvas and anchor as head()."""
    Sz = int(D * 2.6); X = Sz / 2; cy = Sz * 0.55 + D * 0.03; out = {}
    ma.RICKS_EYES = True
    for part in ('eyes', 'brows', 'mouth'):
        L = Image.new('RGBA', (Sz, Sz)); d = ImageDraw.Draw(L)
        kw = dict(eyes='none', brows='none', mouth='none', look=pose.get('look', 0.0), brow=pose.get('brow', 0.0), brow_tilt=pose.get('brow_tilt', 0.0))
        if part == 'eyes': kw['eyes'] = pose['eyes']
        if part == 'brows': kw['brows'] = pose['brows']; kw['eyes'] = '_brow_only'
        if part == 'mouth': kw['mouth'] = pose['mouth']
        ma.face(d, X, cy, D * 0.95, **kw); out[part] = L
    return out


def faces():
    d0 = os.path.join(OUT, 'expressions'); os.makedirs(d0, exist_ok=True)
    tiles = []
    for name, pose in EXPR:
        full = head(pose); full.save(os.path.join(d0, f'rio_{name}_full.png'))
        bare = head(dict(eyes='none', brows='none', mouth='none'))
        pc = pieces(pose); row = [full.crop(full.getbbox())]
        for part in ('eyes', 'brows', 'mouth'):
            pc[part].save(os.path.join(d0, f'rio_{name}_{part}.png'))
            t = bare.copy(); g = Image.new('RGBA', t.size, (0, 0, 0, 0)); g.alpha_composite(pc[part])
            t2 = Image.new('RGBA', t.size, (255, 255, 255, 0)); t2.alpha_composite(Image.eval(t, lambda v: v).point(lambda v: v) if False else t)
            faint = t.copy(); a = np.asarray(faint).copy(); a[..., 3] = (a[..., 3] * 0.25).astype(np.uint8); faint = Image.fromarray(a)
            faint.alpha_composite(pc[part]); row.append(faint.crop(full.getbbox()))
        tiles.append(row)
    tw = 260; th = int(tw * tiles[0][0].height / tiles[0][0].width)
    out = Image.new('RGB', (4 * (tw + 20) + 20, len(tiles) * (th + 20) + 20), (232, 226, 216))
    for r, row in enumerate(tiles):
        for c_, im in enumerate(row):
            im = im.resize((tw, th)); out.paste(im, (20 + c_ * (tw + 20), 20 + r * (th + 20)), im)
    p = os.path.join(OUT, 'expressions_sheet.png'); out.save(p); return p


# ---------------- blink / look test ----------------
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def track(t, amp, fps=30):
    """Pose at time t. Eyes lead (pupils snap first), head follows 3 frames later over 6 eased frames.
    Blinks at 3.0, 6.4, 9.8 s (every 3-4 s) hide the expression swaps."""
    look, slide, tilt = 0.0, 0.0, 0.0
    lead = 3 / fps; turn = 6 / fps
    for t0, tgt in ((1.4, 1), (5.4, -1), (8.4, 0)):                          # look right, look left, back to camera
        prev = {1.4: 0, 5.4: 1, 8.4: -1}[t0]
        if t >= t0:
            e_eye = ease((t - t0) / (2 / fps)); look = prev + (tgt - prev) * e_eye
            u = (t - t0 - lead) / turn; e = ease(u)
            over = (math.sin(min(1, max(0, u)) * math.pi) * 0.25 * amp) if amp > 0.7 else 0     # exaggerated: overshoot then settle
            slide = (prev + (tgt - prev) * (e + over * (1 if tgt != prev else 0))) * 0.17 * amp
            tilt = -(tgt - prev) * 12 * amp * math.sin(min(1, max(0, u)) * math.pi) + -tgt * 3 * amp
    expr = '1_deadpan'
    for tb, nxt in ((3.0, '3_smug'), (6.4, '2_happy'), (9.8, '5_shocked')):
        if t >= tb: expr = nxt
    pose = dict(dict(EXPR)[expr]); pose['look'] = look * (0.8 if amp < 0.7 else 1.0)
    squash = 0.0
    for tb in (3.0, 6.4, 9.8):                                                  # blink frames
        k = int(round((t - tb) * fps))
        seq = (['squint', 'closed', 'squint'] if amp < 0.7 else ['squint', 'closed', 'closed', 'squint'])
        if -1 <= k < len(seq) - 1:
            pose['eyes'] = seq[k + 1]; pose['mouth'] = pose['mouth'] if k >= 0 else dict(EXPR)['1_deadpan']['mouth']
            squash = 0.04 * amp if pose['eyes'] == 'closed' else 0.02 * amp
    bob = math.sin(t * 2 * math.pi / 2.2) * 0.012                              # characters always move: slow breathing bob
    return pose, slide, tilt, squash, bob


def blink():
    import subprocess, tempfile
    fps, dur, Wv, Hv = 30, 12.0, 540, 960
    tmp = tempfile.mkdtemp(dir='/tmp/claude-0/s/543218172822/scratchpad')
    bodies = {}
    def bust(amp, t):
        pose, slide, tilt, squash, bob = track(t, amp)
        L = head(pose, D=300, slide=slide, tilt=tilt); L = L.crop(L.getbbox())
        if squash: L = L.resize((int(L.width * (1 + squash)), int(L.height * (1 - squash))))
        if 'b' not in bodies:                                                   # body only: head layer swapped for an empty one
            keep = ma.head_layer
            ma.head_layer = lambda D, pose, c=None, fill=None: (Image.new('RGBA', (int(D * 2.6),) * 2), (D * 1.3, D * 1.43 + D * 0.55 * 2.6 - D * 1.43))
            try: bodies['b'] = body(dict(RIO, name='Rio_bodyonly'), eyes='none', mouth='none', brows='none')
            finally: ma.head_layer = keep
        b = bodies['b']; k = Wv * 0.95 / b.width; b2 = b.resize((int(b.width * k), int(b.height * k)))
        fr = Image.new('RGBA', (Wv, Hv)); y = np.linspace(0, 1, Hv)[:, None]
        g = (np.array([238, 214, 186]) * (1 - y) + np.array([196, 160, 150]) * y).astype(np.uint8)
        fr = Image.fromarray(np.repeat(g[:, None, :], Wv, 1).reshape(Hv, Wv, 3)).convert('RGBA')
        by = int(Hv * (0.5 + bob)); fr.alpha_composite(b2, (int(Wv / 2 - b2.width / 2), by))
        hk = Wv * 0.86 / L.width; L = L.resize((int(L.width * hk), int(L.height * hk)))
        fr.alpha_composite(L, (int(Wv / 2 - L.width / 2 + slide * Wv * 0.25), int(Hv * (0.06 + bob) + (squash * L.height))))
        return fr.convert('RGB')
    n = int(dur * fps)
    for i in range(n):
        t = i / fps; f = Image.new('RGB', (Wv * 2 + 8, Hv), (20, 20, 20))
        f.paste(bust(0.45, t), (0, 0)); f.paste(bust(1.0, t), (Wv + 8, 0)); f.save(os.path.join(tmp, '%04d.png' % i))
    p = os.path.join(OUT, 'blink_test_subtle_vs_exaggerated.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(tmp, '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', p], check=True)
    return p


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    os.makedirs(OUT, exist_ok=True)
    if what in ('sheet', 'all'): print(sheet())
    if what in ('faces', 'all'): print(faces())
    if what in ('blink', 'all'): print(blink())

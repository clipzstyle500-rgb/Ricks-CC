#!/usr/bin/env python3
"""Milo face rig + a 4 s test animation timed from face_tracking_frames.csv (pass 19).
    python milo_animation.py OUTDIR  -> milo_animation.mp4, milo_animation.gif, milo_face_rig.png
Fake-3D tricks measured in the hits, all done on a FLAT head:
  1. face slide  - eyes/brows/mouth slide toward the edge (up to ~0.15 head width), far eye shrinks, outline stays
  2. head tilt   - the whole head (hat/hair included) rotates 8-15 deg around the neck
  3. eye look    - pupils move to the side the head turns to, one frame BEFORE the slide
  4. camera push - the head scale grows 20-40 % across a shot
Timings: mouth drawing held 3 frames at 30 fps (~10 drawings/s), blink = half/closed/closed/half (4 frames),
turn = 5 frames eased, then held."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck, head_shapes as hs, wardrobe as wd

K = ck.K; DOME = wd.DOME; SS = 2
COST = [c for c in wd.COSTUMES if c['name'] == 'Everyday Milo'][0]
MOUTH = ['line', 'small', 'open', 'wide', 'teeth', 'O', 'smile', 'smirk']
EYES = ['half', 'open', 'closed', 'happy', 'squint']


def face(d, X, cy, D, eyes='half', look=0.0, brow=0.0, brow_tilt=0.0, mouth='line', slide=0.0):
    """slide: -0.3..0.3 head widths (fake turn). look: pupil shift -1..1. brow: + raises. brow_tilt: + angry V."""
    ol = max(3, int(D * 0.05)); lw = max(3, int(D * 0.04))
    fx = X + slide * D; sq = 1 - abs(slide) * 0.9               # features squeeze toward the edge
    ey = cy; ew, eh = D * 0.17, D * 0.14; sp = D * 0.145 * sq
    for s in (-1, 1):
        far = (s * slide) < 0                                    # eye on the far side shrinks
        k = 1 - (abs(slide) * 1.5 if far else 0)
        ex = fx + s * sp; w, h = ew * k, eh
        px = look * w * 0.25
        if eyes == 'half':
            d.chord([ex - w / 2 + px, ey - h / 2, ex + w / 2 + px, ey + h / 2], 0, 180, fill=(30, 26, 30))
            d.line([(ex - w * 0.6, ey), (ex + w * 0.6, ey)], fill=K, width=lw)
        elif eyes == 'open':
            d.ellipse([ex - w * 0.38 + px, ey - h * 0.55, ex + w * 0.38 + px, ey + h * 0.55], fill=(30, 26, 30))
            d.ellipse([ex - w * 0.12 + px, ey - h * 0.36, ex + w * 0.06 + px, ey - h * 0.12], fill=(255, 255, 255))
        elif eyes == 'squint':
            d.chord([ex - w / 2 + px, ey - h * 0.25, ex + w / 2 + px, ey + h * 0.35], 0, 180, fill=(30, 26, 30))
            d.line([(ex - w * 0.6, ey), (ex + w * 0.6, ey)], fill=K, width=lw)
        elif eyes == 'closed':
            d.arc([ex - w * 0.55, ey - h * 0.6, ex + w * 0.55, ey + h * 0.4], 20, 160, fill=K, width=lw)
        elif eyes == 'happy':
            d.arc([ex - w * 0.55, ey - h * 0.3, ex + w * 0.55, ey + h * 0.9], 200, 340, fill=K, width=lw)
        by = ey - D * 0.15 - brow * D; bw = D * 0.15 * k; t = brow_tilt * D * 0.04
        d.line([(ex - bw / 2, by - s * t), (ex + bw / 2, by + s * t)], fill=K, width=lw)
    Dm = D * 1.5; mx, my = fx + slide * D * 0.15, cy + D * 0.23; mw = sq; dark = (70, 25, 35); tng = (220, 110, 120)
    sw = max(2, ol // 2)
    if mouth == 'line':
        d.line([(mx - Dm * 0.04 * mw, my), (mx + Dm * 0.04 * mw, my)], fill=K, width=sw + 1)
    elif mouth == 'small':
        d.ellipse([mx - Dm * 0.035 * mw, my - Dm * 0.02, mx + Dm * 0.035 * mw, my + Dm * 0.03], fill=dark, outline=K, width=sw)
    elif mouth == 'open':
        b = [mx - Dm * 0.06 * mw, my - Dm * 0.035, mx + Dm * 0.06 * mw, my + Dm * 0.07]
        d.ellipse(b, fill=dark, outline=K, width=sw)
        d.chord([mx - Dm * 0.04 * mw, my + Dm * 0.02, mx + Dm * 0.04 * mw, my + Dm * 0.08], 180, 360, fill=tng)
    elif mouth == 'wide':
        d.chord([mx - Dm * 0.1 * mw, my - Dm * 0.06, mx + Dm * 0.1 * mw, my + Dm * 0.08], 0, 180, fill=dark, outline=K, width=sw)
        d.rectangle([mx - Dm * 0.07 * mw, my + Dm * 0.005, mx + Dm * 0.07 * mw, my + Dm * 0.025], fill=(255, 255, 255))
    elif mouth == 'teeth':
        d.rounded_rectangle([mx - Dm * 0.09 * mw, my - Dm * 0.03, mx + Dm * 0.09 * mw, my + Dm * 0.04], Dm * 0.015, fill=(255, 255, 255), outline=K, width=sw)
        for j in (-1, 0, 1): d.line([(mx + j * Dm * 0.045 * mw, my - Dm * 0.03), (mx + j * Dm * 0.045 * mw, my + Dm * 0.04)], fill=K, width=2)
        d.line([(mx - Dm * 0.09 * mw, my + Dm * 0.005), (mx + Dm * 0.09 * mw, my + Dm * 0.005)], fill=K, width=2)
    elif mouth == 'O':
        d.ellipse([mx - Dm * 0.03 * mw, my - Dm * 0.035, mx + Dm * 0.03 * mw, my + Dm * 0.05], fill=dark, outline=K, width=sw)
    elif mouth == 'smile':
        d.arc([mx - Dm * 0.07 * mw, my - Dm * 0.06, mx + Dm * 0.07 * mw, my + Dm * 0.03], 20, 160, fill=K, width=sw + 1)
    elif mouth == 'smirk':
        d.arc([mx - Dm * 0.02, my - Dm * 0.06, mx + Dm * 0.09 * mw, my + Dm * 0.02], 20, 140, fill=K, width=sw + 1)


def head_layer(D, pose, c=COST):
    """Head + hat on its own RGBA layer, rotated about the neck. Returns (layer, neck point inside layer)."""
    S = int(D * 2.6); X = S / 2; cy = S * 0.55
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    hs.draw_head(d, X, cy, D, DOME, face=False)
    face(d, X, cy + D * 0.03, D * 0.95, **{k: v for k, v in pose.items() if k not in ('tilt', 'arm_l', 'arm_r')})
    wd.hat(d, X, cy - DOME[2] * D, D, c['hat'], c)
    neck = (X, cy + DOME[3] * D)
    L = L.rotate(pose.get('tilt', 0.0), resample=Image.BICUBIC, center=neck)
    return L, neck


def body_only(im, X, Fy, D, **pose):
    keep_h, keep_hat = hs.draw_head, wd.hat
    hs.draw_head = lambda *a, **k: None; wd.hat = lambda *a, **k: None
    try: wd.milo(im, X, Fy, D, COST, **pose)
    finally: hs.draw_head, wd.hat = keep_h, keep_hat


def background(W, H):
    y = np.linspace(0, 1, H)[:, None, None]
    wall = np.array([118, 170, 150]) * (1 - y * 0.25) + np.array([40, 30, 40]) * y * 0.25
    img = np.repeat(wall, W, axis=1)
    fl = int(H * 0.78); img[fl:] = np.array([176, 120, 80]) * (1 - (y[fl:] - 0.78) * 0.8)
    img[fl:fl + 6] = (35, 20, 33)
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


def frame(pose, push=1.0, bob=0.0, W=540, H=960):
    w, h = W * SS, H * SS; im = background(w, h)
    D = 190 * SS * push; X = w / 2; Fy = h * 0.80 + (push - 1) * h * 0.35
    body_only(im, X, Fy, D, arm_l=pose.get('arm_l', (-115, 0.75)), arm_r=pose.get('arm_r', (-65, 0.75)))
    head_bot = Fy - D * 0.9 - D * 0.95 + bob * D
    L, neck = head_layer(D, pose)
    im.paste(L, (int(X - neck[0]), int(head_bot - neck[1])), L)
    return im.resize((W, H), Image.LANCZOS)


def ease(t): return t * t * (3 - 2 * t)


def timeline(n=120):
    """Per-frame poses (30 fps) built from the measured timings."""
    P = []
    talk = ['small', 'open', 'wide', 'small', 'teeth', 'open', 'O', 'small', 'wide', 'line', 'open', 'small']  # held 3 fr each
    for f in range(n):
        p = dict(eyes='half', look=0.0, brow=0.0, brow_tilt=0.0, mouth='line', slide=0.0, tilt=0.0); bob = 0.0
        if 16 <= f <= 19: p['eyes'] = ['squint', 'closed', 'closed', 'squint'][f - 16]           # blink (4 fr)
        if 24 <= f < 24 + 3 * len(talk):                                                           # talk, 3-frame holds
            i = (f - 24) // 3; p['mouth'] = talk[i]; p['eyes'] = 'open'; p['brow'] = 0.03 if talk[i] in ('wide', 'O') else 0.0
            bob = -0.015 if talk[i] in ('wide', 'teeth') else 0.0                                  # accent head bob
        if 62 <= f < 98:                                                                           # turn to the right
            p['look'] = 1.0                                                                        # eyes lead by 1 frame
            t = ease(min(1, max(0, (f - 63) / 5))); p['slide'] = 0.15 * t; p['tilt'] = -9 * t
            if f >= 74: p['eyes'] = 'squint'; p['mouth'] = 'smirk'; p['brow_tilt'] = 0.6
            if f in (82, 83): p['eyes'] = 'closed'
        if f >= 98:                                                                                # snap back + happy
            t = ease(min(1, (f - 98) / 4)); p['slide'] = 0.15 * (1 - t); p['tilt'] = -9 * (1 - t) + 6 * t
            p['eyes'] = 'happy'; p['mouth'] = 'smile' if f < 104 else 'wide'; p['brow'] = 0.04
            p['arm_r'] = (40, 0.8)
        push = 1.0 + 0.18 * (f / n)                                                                # slow camera push
        if f >= 98: push += 0.12                                                                   # scale pop on the gag
        P.append((p, push, bob))
    return P


def rig_sheet(out):
    W, H = 2400, 1500; im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(ck.FONT, n)
    d.text((40, 24), "Milo face rig - shapes measured from the hits' faces", font=f(48), fill=K)
    rows = [('MOUTHS (talk = change every 3 frames)', [dict(mouth=m) for m in MOUTH], MOUTH),
            ('EYES  (blink = squint, closed, closed, squint)', [dict(eyes=e) for e in EYES] + [dict(eyes='open', look=-1), dict(eyes='open', look=1)], EYES + ['look L', 'look R']),
            ('FAKE 3D TURN (slide + tilt, 5 frames)', [dict(slide=s, tilt=-t, look=(1 if s else 0), eyes='open') for s, t in ((0, 0), (0.04, 2), (0.09, 5), (0.13, 7.5), (0.15, 9), (-0.15, -9), (0, 12), (0, -12))],
             ['0', '1', '2', '3', '4', 'other side', 'tilt L', 'tilt R'])]
    for r, (title, poses, labels) in enumerate(rows):
        y0 = 110 + r * 460; d.text((40, y0), title, font=f(34), fill=(200, 40, 60))
        for i, (p, lab) in enumerate(zip(poses, labels)):
            L, _ = head_layer(220, p); x = 40 + i * 292
            im.paste(L.resize((280, 280), Image.LANCZOS), (x, y0 + 50), L.resize((280, 280), Image.LANCZOS))
            d.text((x + 100, y0 + 345), lab, font=f(28), fill=K)
    im.save(os.path.join(out, 'milo_face_rig.png'))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    rig_sheet(out)
    tmp = os.path.join(out, '_frames'); os.makedirs(tmp, exist_ok=True)
    frames = [frame(*pp) for pp in timeline()]
    for i, fr in enumerate(frames): fr.save(os.path.join(tmp, f'{i:04d}.png'))
    os.system(f'ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 {out}/milo_animation.mp4')
    small = [fr.resize((270, 480), Image.LANCZOS) for fr in frames]
    small[0].save(os.path.join(out, 'milo_animation.gif'), save_all=True, append_images=small[1:], duration=33, loop=0)
    strip = Image.new('RGB', (12 * 180, 2 * 320))
    for k, i in enumerate(range(0, 120, 5)):
        strip.paste(frames[i].resize((180, 320)), ((k % 12) * 180, (k // 12) * 320))
    strip.save(os.path.join(out, 'milo_animation_strip.jpg'))
    import shutil; shutil.rmtree(tmp)

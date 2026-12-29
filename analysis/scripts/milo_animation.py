#!/usr/bin/env python3
import numpy as np
import math
"""Milo face rig + a 4 s test animation timed from face_tracking_frames.csv (pass 19).
    python milo_animation.py OUTDIR  -> milo_animation.mp4, milo_animation.gif, milo_face_rig.png
Fake-3D tricks measured in the hits, all done on a FLAT head:
  1. face slide  - eyes/brows/mouth slide toward the edge (up to ~0.15 head width), far eye shrinks, outline stays
  2. head tilt   - the whole head (hat/hair included) rotates 8-15 deg around the neck
  3. eye look    - pupils move to the side the head turns to, one frame BEFORE the slide
  4. camera push - the head scale grows 20-40 % across a shot
Timings (corrected in pass 20 from frames labelled by eye): talking mouth swaps almost every frame
(median hold 1 frame, about 16 changes/s, 6 shapes); blink = squint/closed/squint (3 frames) and hides an instant
expression swap; a turn is a 1-frame tilted in-between, then the new pose is held while the camera pushes in."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck, head_shapes as hs, wardrobe as wd

K = ck.K; DOME = wd.DOME; SS = 2
COST = [c for c in wd.COSTUMES if c['name'] == 'Everyday Milo'][0]
MOUTH = ['line', 'flat', 'small', 'open', 'big', 'wide', 'teeth', 'grin', 'O', 'smile', 'smirk']
RICKS_EYES = False
EYES = ['half', 'open', 'wide', 'closed', 'happy', 'squint']


BROW_V2 = True
EYE_K = 1.0          # 0.82 = Ricks-size small eyes (2026-12-25 cast)


def face(d, X, cy, D, eyes='half', look=0.0, brow=0.0, brow_tilt=0.0, mouth='line', slide=0.0, brows='flat'):
    """slide: -0.3..0.3 head widths (fake turn). look: pupil shift -1..1. brow: + raises. brow_tilt: + angry V."""
    ol = max(3, int(D * 0.05)); lw = max(3, int(D * 0.04))
    fx = X + slide * D; sq = 1 - abs(slide) * 0.9               # features squeeze toward the edge
    ey = cy; ew, eh = D * 0.18, D * 0.155; sp = D * 0.145 * sq
    for s in (-1, 1):
        far = (s * slide) < 0                                    # eye on the far side shrinks
        k = 1 - (abs(slide) * 1.5 if far else 0)
        ex = fx + s * sp; w, h = ew * k, eh
        px = look * w * 0.25
        if eyes in ('look_r', 'look_l'): px = (1 if eyes == 'look_r' else -1) * w * 0.25; eyes_ = 'open'
        else: eyes_ = eyes
        if eyes_ == 'half':
            d.chord([ex - w / 2 + px, ey - h / 2, ex + w / 2 + px, ey + h / 2], 0, 180, fill=(30, 26, 30))
            d.line([(ex - w * 0.6, ey), (ex + w * 0.6, ey)], fill=K, width=lw)
        elif eyes_ == 'open':
            if RICKS_EYES:                                   # hits: solid tall black ovals, no shine dot (pass 27)
                k_ = EYE_K; d.ellipse([ex - w * 0.33 * k_ + px, ey - h * 0.62 * k_, ex + w * 0.33 * k_ + px, ey + h * 0.62 * k_], fill=(30, 20, 18))   # hits' eyes: warm near-black (RGB ~30,20,18), no colour iris
            else:
                d.ellipse([ex - w * 0.38 + px, ey - h * 0.55, ex + w * 0.38 + px, ey + h * 0.55], fill=(30, 26, 30))
                d.ellipse([ex - w * 0.12 + px, ey - h * 0.36, ex + w * 0.06 + px, ey - h * 0.12], fill=(255, 255, 255))
        elif eyes_ == 'wide':                                 # pass 38: hits' surprised eyes: white ball, thick black ring, black pupil
            r = w * 0.52; ring = max(3, int(D * 0.035))
            d.ellipse([ex - r, ey - r * 1.05, ex + r, ey + r * 1.05], fill=(255, 255, 255), outline=(24, 18, 18), width=ring)
            pr = r * 0.36; d.ellipse([ex - pr + px * 1.2, ey - pr, ex + pr + px * 1.2, ey + pr], fill=(24, 18, 18))
        elif eyes == 'squint':
            d.chord([ex - w / 2 + px, ey - h * 0.25, ex + w / 2 + px, ey + h * 0.35], 0, 180, fill=(30, 26, 30))
            d.line([(ex - w * 0.6, ey), (ex + w * 0.6, ey)], fill=K, width=lw)
        elif eyes == 'closed':
            d.arc([ex - w * 0.55, ey - h * 0.6, ex + w * 0.55, ey + h * 0.4], 20, 160, fill=K, width=lw)
        elif eyes == 'happy':
            d.arc([ex - w * 0.55, ey - h * 0.3, ex + w * 0.55, ey + h * 0.9], 200, 340, fill=K, width=lw)
        by = ey - D * 0.15 - brow * D; bw = D * 0.15 * k; t = brow_tilt * D * 0.04
        if brows == 'none': continue
        if brows == 'one_up' and s > 0: by -= D * 0.05; brow = brow + 0.05
        if RICKS_EYES and BROW_V2:                           # 2026-12-25: thick tapered brow, low enough to clear the fringe; tilt is symmetric
            bw2 = bw * 1.2; by2 = ey - D * 0.128 - brow * D; inner = brow_tilt * D * 0.05   # + = angry (inner ends DOWN), - = worried
            xo, xi = ex + s * bw2 / 2, ex - s * bw2 / 2                                     # outer / inner end (inner = toward the nose)
            pts = [(xo + (xi - xo) * u, by2 - D * 0.018 * math.sin(u * math.pi) + inner * u) for u in np.linspace(0, 1, 9)]
            d.line(pts, fill=K, width=int(lw * 1.6), joint='curve')
            for q in (pts[0], pts[-1]): r_ = lw * 0.78; d.ellipse([q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_], fill=K)
        elif RICKS_EYES:                                     # hits: thick, slightly arched brows
            bw2 = bw * 1.25; d.arc([ex - bw2 / 2, by - s * t - D * 0.03, ex + bw2 / 2, by + s * t + D * 0.05], 200, 340, fill=K, width=int(lw * 1.5))
        else:
            d.line([(ex - bw / 2, by - s * t), (ex + bw / 2, by + s * t)], fill=K, width=lw)
    Dm = D * 1.5; mx, my = fx + slide * D * 0.15, cy + D * 0.23; mw = sq; dark = (70, 25, 35); tng = (220, 110, 120)
    sw = max(2, ol // 2)
    if mouth == 'flat':                                          # dark wide slot (talking, 'mm/ee' between opens)
        d.rounded_rectangle([mx - Dm * 0.07 * mw, my - Dm * 0.015, mx + Dm * 0.07 * mw, my + Dm * 0.02], Dm * 0.015, fill=dark, outline=K, width=sw)
    elif mouth == 'big':                                         # tall open with tongue (loud vowel)
        d.rounded_rectangle([mx - Dm * 0.075 * mw, my - Dm * 0.04, mx + Dm * 0.075 * mw, my + Dm * 0.09], Dm * 0.05, fill=dark, outline=K, width=sw)
        d.chord([mx - Dm * 0.05 * mw, my + Dm * 0.03, mx + Dm * 0.05 * mw, my + Dm * 0.11], 180, 360, fill=tng)
    elif mouth == 'line':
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
    elif mouth == 'teeth':                                       # hits: boxed clenched grin, pure-white teeth in a black grid
        tw = max(2, int(sw * 0.8))
        d.rounded_rectangle([mx - Dm * 0.085 * mw, my - Dm * 0.04, mx + Dm * 0.085 * mw, my + Dm * 0.045], Dm * 0.025, fill=(255, 255, 255), outline=K, width=sw)
        for j in (-1.5, -0.5, 0.5, 1.5): d.line([(mx + j * Dm * 0.036 * mw, my - Dm * 0.04), (mx + j * Dm * 0.036 * mw, my + Dm * 0.045)], fill=K, width=tw)
        d.line([(mx - Dm * 0.085 * mw, my + Dm * 0.002), (mx + Dm * 0.085 * mw, my + Dm * 0.002)], fill=K, width=tw)
    elif mouth == 'grin':                                        # hits: wide open D-grin, white top teeth row, dark inside
        b = [mx - Dm * 0.11 * mw, my - Dm * 0.07, mx + Dm * 0.11 * mw, my + Dm * 0.08]
        d.chord(b, 0, 180, fill=dark, outline=K, width=sw)
        d.chord([mx - Dm * 0.06 * mw, my + Dm * 0.025, mx + Dm * 0.06 * mw, my + Dm * 0.085], 180, 360, fill=tng)
        d.rectangle([mx - Dm * 0.095 * mw, my + Dm * 0.004, mx + Dm * 0.095 * mw, my + Dm * 0.032], fill=(255, 255, 255))
        for j in (-1.5, -0.5, 0.5, 1.5): d.line([(mx + j * Dm * 0.038 * mw, my + Dm * 0.004), (mx + j * Dm * 0.038 * mw, my + Dm * 0.032)], fill=K, width=max(2, int(sw * 0.6)))
        d.line([(b[0], my + Dm * 0.005), (b[2], my + Dm * 0.005)], fill=K, width=sw)
    elif mouth == 'O':
        d.ellipse([mx - Dm * 0.03 * mw, my - Dm * 0.035, mx + Dm * 0.03 * mw, my + Dm * 0.05], fill=dark, outline=K, width=sw)
    elif mouth == 'smile':
        d.arc([mx - Dm * 0.07 * mw, my - Dm * 0.06, mx + Dm * 0.07 * mw, my + Dm * 0.03], 20, 160, fill=K, width=sw + 1)
    elif mouth == 'smirk':
        d.arc([mx - Dm * 0.02, my - Dm * 0.06, mx + Dm * 0.09 * mw, my + Dm * 0.02], 20, 140, fill=K, width=sw + 1)


def glasses(d, X, ey, D, slide, kind):
    """Bugatti girl: 'round' clear glasses or 'sun' dark sunglasses, sliding with the face on a head turn."""
    fx = X + slide * D; sq = 1 - abs(slide) * 0.9; sp = D * 0.145 * sq; lw = max(3, int(D * 0.035))
    for s in (-1, 1):
        far = (s * slide) < 0; k = 1 - (abs(slide) * 1.5 if far else 0); ex = fx + s * sp; w, h = D * 0.13 * k, D * 0.11
        box = [ex - w, ey - h, ex + w, ey + h]
        if kind == 'mask': continue
        if kind == 'sun':
            d.rounded_rectangle(box, D * 0.05, fill=(28, 26, 34), outline=K, width=lw)
            d.line([(ex - w * 0.5, ey - h * 0.45), (ex - w * 0.1, ey - h * 0.7)], fill=(150, 150, 170), width=max(2, lw // 2))   # shine
        elif kind == 'thin': w2, h2 = w * 0.85, h * 0.78; d.rounded_rectangle([ex - w2, ey - h2, ex + w2, ey + h2], D * 0.03, outline=K, width=max(2, lw // 2))
        else: d.ellipse(box, outline=K, width=lw)
    if kind == 'mask':                                          # thief: black eye mask band with two eye holes (eyes drawn again on top)
        y0, y1 = ey - D * 0.13, ey + D * 0.12; xl, xr = fx - sp - D * 0.24 * sq, fx + sp + D * 0.24 * sq
        d.rounded_rectangle([xl, y0, xr, y1], D * 0.08, fill=(22, 22, 26), outline=K, width=lw)
        for s in (-1, 1):
            far = (s * slide) < 0; k = 1 - (abs(slide) * 1.5 if far else 0); ex = fx + s * sp; w, h = D * 0.11 * k, D * 0.09
            d.ellipse([ex - w, ey - h, ex + w, ey + h], fill=(255, 255, 255))
            d.ellipse([ex - w * 0.45, ey - h * 0.7, ex + w * 0.45, ey + h * 0.7], fill=(30, 20, 18))
        return
    if kind == 'thin': d.line([(fx - sp + D * 0.11, ey - D * 0.03), (fx + sp - D * 0.11, ey - D * 0.03)], fill=K, width=max(2, lw // 2)); return
    d.line([(fx - sp + D * 0.13 * (1 - (abs(slide) * 1.5 if slide > 0 else 0)), ey - D * 0.02), (fx + sp - D * 0.13 * (1 - (abs(slide) * 1.5 if slide < 0 else 0)), ey - D * 0.02)], fill=K, width=lw)


def head_layer(D, pose, c=COST, fill=None):
    """Head + hat on its own RGBA layer, rotated about the neck. Returns (layer, neck point inside layer)."""
    S = int(D * 2.6); X = S / 2; cy = S * 0.55
    L = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    hs.draw_head(d, X, cy, D, DOME, face=False, **({'fill': fill} if fill else {}))
    face(d, X, cy + D * 0.03, D * 0.95, **{k: v for k, v in pose.items() if k not in ('tilt', 'arm_l', 'arm_r')})
    wd.hat(d, X, cy - DOME[2] * D, D, c['hat'], c)
    if c.get('glasses'): glasses(d, X, cy + D * 0.03, D * 0.95, pose.get('slide', 0.0), c['glasses'])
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
    """Per-frame poses (30 fps), timings from the hand-labelled frames (pass 20, reverse_check_labels.csv)."""
    import pandas as pd
    L = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reverse_check_labels.csv'))
    talk = L[(L.shot == 4) & L.frame.between(4, 51)].mouth.tolist()       # the real per-frame mouth track (48 frames)
    P = []
    for f in range(n):
        p = dict(eyes='half', look=0.0, brow=0.0, brow_tilt=0.0, mouth='line', slide=0.0, tilt=0.0, brows='flat'); bob = 0.0
        if 10 <= f < 10 + len(talk):                                       # talk: mouth swaps almost every frame
            p['mouth'] = talk[f - 10]; p['eyes'] = 'open'
            bob = -0.012 if p['mouth'] == 'big' else 0.0
            if f - 10 in (28, 29, 30): p['eyes'] = ['squint', 'closed', 'closed'][f - 38]   # blink, as in the hit
        if 58 <= f <= 60: p['eyes'] = ['squint', 'closed', 'squint'][f - 58]                # blink hides the swap
        if 61 <= f < 82:                                                   # instant swap to smug, face slid right
            p.update(eyes='open', look=1.0, mouth='smirk', slide=0.12, brows='one_up')
        if f == 82: p.update(eyes='look_r', mouth='smirk', slide=0.12, tilt=-12, brows='one_up')   # 1-frame tilted in-between
        if 83 <= f <= 96: p.update(eyes='look_r', mouth='small', slide=0.14, brows='one_up')
        if 97 <= f <= 99: p.update(eyes=['squint', 'closed', 'squint'][f - 97], slide=0.0)
        if f >= 100: p.update(eyes='happy', mouth='smile', brows='none', tilt=5); p['arm_r'] = (40, 0.8)
        push = 1.0 + 0.18 * (f / n)                                        # slow camera push
        if f >= 83: push += 0.10                                           # push-in on the turn, as in Cashiers 25
        P.append((p, push, bob))
    return P


def rig_sheet(out):
    W, H = 2400, 1500; im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(ck.FONT, n)
    d.text((40, 24), "Milo face rig - shapes measured from the hits' faces", font=f(48), fill=K)
    rows = [('MOUTHS (talk = new shape almost every frame)', [dict(mouth=m) for m in MOUTH], MOUTH),
            ('EYES  (blink = squint, closed, squint)', [dict(eyes=e) for e in EYES] + [dict(eyes='open', look=-1), dict(eyes='open', look=1)], EYES + ['look L', 'look R']),
            ('FAKE 3D TURN (slide + 1 tilted in-between frame)', [dict(slide=s, tilt=-t, look=(1 if s else 0), eyes='open') for s, t in ((0, 0), (0.04, 2), (0.09, 5), (0.13, 7.5), (0.15, 9), (-0.15, -9), (0, 12), (0, -12))],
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

#!/usr/bin/env python3
"""Reverse-engineering check (pass 20): rebuild a real hit shot with our own pipeline and compare side by side.
    python reverse_check.py OUTDIR
Inputs : face_tracking_frames.csv (smoothed head path per frame = camera), reverse_check_labels.csv (mouth/eyes/brows
         per frame, labelled by eye), the original video (only to MEASURE colours and to show the left half).
Output : reverse_check_<shot>.mp4 (original | rebuild), reverse_check_sheet.jpg, reverse_check_metrics.csv
The rebuild draws Milo (our character), not the hit's character: only timing, camera, colours and layout are copied."""
import os, sys, glob, subprocess
import cv2, numpy as np, pandas as pd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import milo_animation as ma, wardrobe as wd

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
VID = glob.glob('/root/.claude/uploads/*/8c047806*')[0]      # Why Cashiers Keep Winning The Lottery
SHOTS = [4, 25]


def grab(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); return cap.read()[1]


def measure_shot(frames, P, W, H):
    """Colour-block map of the set (18x32 cell medians away from the character, blurred), shirt and hair colours."""
    gw, gh = 18, 32; acc = np.zeros((gh, gw, 3)); cnt = np.zeros((gh, gw)); shirt, hair = [], []
    for im, (_, p) in zip(frames, P.iterrows()):
        hx, hy, r = p.head_x * W, p.head_y * H, p.head_r * W
        rgb = im[..., ::-1].astype(np.float32)
        for j in range(gh):
            for i in range(gw):
                x0, y0 = i * W // gw, j * H // gh; cx, cy = x0 + W / gw / 2, y0 + H / gh / 2
                if abs(cx - hx) < 1.3 * r and cy > hy - 1.2 * r: continue        # skip the character (head + body below)
                acc[j, i] += np.median(rgb[y0:y0 + H // gh, x0:x0 + W // gw].reshape(-1, 3), 0); cnt[j, i] += 1
        sy = int(hy + 1.45 * r); shirt.append(np.median(rgb[sy:sy + int(0.3 * r), int(hx - 0.3 * r):int(hx + 0.3 * r)].reshape(-1, 3), 0))
        ty = int(hy - 0.8 * r); hair.append(np.median(rgb[ty:ty + int(0.15 * r), int(hx - 0.3 * r):int(hx + 0.3 * r)].reshape(-1, 3), 0))
    grid = (acc / np.maximum(cnt, 1)[..., None]).astype(np.float32)
    hole = (cnt == 0).astype(np.uint8)
    g8 = grid.clip(0, 255).astype(np.uint8)
    if hole.any(): g8 = cv2.inpaint(g8, hole, 3, cv2.INPAINT_TELEA)            # fill cells hidden by the character
    bg = cv2.resize(g8, (W, H), interpolation=cv2.INTER_CUBIC)
    bg = cv2.GaussianBlur(bg, (0, 0), W / 60)                                      # shallow depth of field, as in the hits
    return bg, tuple(int(v) for v in np.median(shirt, 0)), tuple(int(v) for v in np.median(hair, 0))


def rebuild(bg, p, lab, W, H, cost, SS=2):
    im = Image.fromarray(bg).resize((W * SS, H * SS))
    hx, hy, r = p.head_x * W * SS, p.head_y * H * SS, p.head_r * W * SS
    D = 2 * r / 1.1; head_bot = hy + r * 0.95; Fy = head_bot + D * 1.85    # dome is taller than wide: match its size to the round head
    keep = ma.COST
    ma.COST = cost
    try:
        ma.body_only(im, hx, Fy, D, arm_l=(-115, 0.75), arm_r=(-65, 0.75))
        pose = dict(eyes=lab.eyes, mouth=lab.mouth, brows=lab.brows, slide=float(lab.face_slide), tilt=float(lab.tilt_deg))
        L, neck = ma.head_layer(D, pose, c=cost)
    finally:
        ma.COST = keep
    im.paste(L, (int(hx - neck[0]), int(head_bot - neck[1])), L)
    return np.array(im.resize((W, H), Image.LANCZOS))[..., ::-1]


def main(out):
    os.makedirs(out, exist_ok=True)
    T = pd.read_csv(os.path.join(A, 'face_tracking_frames.csv')); Lb = pd.read_csv(os.path.join(A, 'reverse_check_labels.csv'))
    cap = cv2.VideoCapture(VID); W, H = int(cap.get(3)), int(cap.get(4))
    sheet, metrics = [], []
    for shot in SHOTS:
        P = T[(T.video == 'Cashiers') & (T.shot == shot)].sort_values('frame').reset_index(drop=True)
        lab = Lb[Lb.shot == shot].set_index('frame')
        frames = [grab(cap, t) for t in P.t]
        bg, shirt, hair = measure_shot(frames, P, W, H)
        cost = dict(name='rebuild', main=shirt, sec=(250, 250, 246), detail='hoodie', hat='beanie', hat_col=hair)
        tmp = os.path.join(out, f'_f{shot}'); os.makedirs(tmp, exist_ok=True)
        pairs = []
        for k, (o, (_, p)) in enumerate(zip(frames, P.iterrows())):
            if p.frame not in lab.index: continue
            rb = rebuild(bg, p, lab.loc[p.frame], W, H, cost)
            pair = np.hstack([o, rb]); cv2.putText(pair, 'ORIGINAL', (20, 50), 0, 1.4, (255, 255, 255), 4)
            cv2.putText(pair, 'REBUILD (Milo, our code)', (W + 20, 50), 0, 1.4, (255, 255, 255), 4)
            cv2.putText(pair, f'f{int(p.frame)} mouth={lab.loc[p.frame].mouth} eyes={lab.loc[p.frame].eyes}', (W + 20, H - 40), 0, 1.0, (255, 255, 255), 3)
            pair = cv2.resize(pair, (W, H // 2)); cv2.imwrite(os.path.join(tmp, f'{len(pairs):04d}.png'), pair); pairs.append(pair)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                        '-crf', '18', os.path.join(out, f'reverse_check_cashiers_{shot}.mp4')])
        for k in np.linspace(4, len(pairs) - 4, 4).astype(int): sheet.append(pairs[k])
        mid = len(frames) // 2; cv2.imwrite(os.path.join(out, f'_orig{shot}.png'), frames[mid])
        cv2.imwrite(os.path.join(out, f'_reb{shot}.png'), rebuild(bg, P.iloc[mid], lab.loc[P.frame[mid]], W, H, cost))
        metrics.append(dict(shot=shot, frames=len(pairs), shirt_rgb=shirt, hair_rgb=hair))
        import shutil; shutil.rmtree(tmp)
    cv2.imwrite(os.path.join(out, 'reverse_check_sheet.jpg'), np.vstack(sheet), [cv2.IMWRITE_JPEG_QUALITY, 85])
    pd.DataFrame(metrics).to_csv(os.path.join(out, 'reverse_check_colours.csv'), index=False)


if __name__ == '__main__':
    main(sys.argv[1])

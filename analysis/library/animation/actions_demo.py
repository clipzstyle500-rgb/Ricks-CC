"""Rig demo, Ricks style: full 360 turn, breathing + blink, walk, run, jump, swim, sneak, wave, point, celebrate, scared.
No words on screen. Usage: python animation/actions_demo.py <character_id>"""
import os, sys, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import ricks_rig as RR, ricks_specs as RS, ricks_draw as RD
cid = sys.argv[1]; sp = RS.S[cid]; FPS = 30; W, H = 720, 1280; RW, RH = 720, 1200
OUT = os.path.join(HERE, 'animation', f'actions_{cid}.mp4')
RD.EXPR.setdefault('blink_half', dict(RD.EXPR['deadpan'], eyes='sleepy')); RD.EXPR.setdefault('blink_shut', dict(RD.EXPR['deadpan'], eyes='closed'))
cache = {}
def rig(ang, P, expr, key):
    k = (round(ang % 360, 1), expr, key)
    if k not in cache:
        cache[k] = RR.draw_rig(sp, ang, P, expr, (RW, RH))
        if len(cache) % 20 == 0: print('draws', len(cache), 'frames', len(frames), flush=True)
    return cache[k]

def room(seed_shift=0, length=W):          # Ricks colour numbers: frame L ~47, warmth ~+3, cool shadows, many THIN set lines (STYLE.md)
    im = Image.new('RGB', (length, H)); d = ImageDraw.Draw(im); fl = int(H * 0.8)
    for y in range(H):
        f = y / H
        c = (int(40 - 14 * f), int(122 - 40 * f), int(146 - 40 * f)) if y < fl else (int(140 - 40 * (f - 0.8)), int(82 - 30 * (f - 0.8)), int(48 - 18 * (f - 0.8)))
        d.line([(0, y), (length, y)], fill=c)
    for x in range(0, length, 26): d.line([(x, 0), (x, fl)], fill=(28, 102, 132), width=2)          # thin wallpaper stripes
    for x in range(0, length, 240):                                    # wall panels + dado rail, thin lines
        d.rectangle([x + 20, int(H * 0.5), x + 220, fl - 30], fill=(26, 96, 128), outline=(26, 30, 40), width=3)
        d.rectangle([x + 34, int(H * 0.52), x + 206, fl - 44], outline=(30, 40, 52), width=2)
    d.line([(0, int(H * 0.48)), (length, int(H * 0.48))], fill=(26, 30, 40), width=3)
    d.rectangle([0, fl - 14, length, fl], fill=(92, 52, 32)); d.line([(0, fl - 14), (length, fl - 14)], fill=(30, 20, 18), width=2)
    for x in range(120, length, 720):                                  # window with warm sun, picture frame, wall lamp
        d.rectangle([x, int(H * 0.14), x + 200, int(H * 0.36)], fill=(246, 214, 160), outline=(30, 22, 20), width=3)
        d.line([(x + 100, int(H * 0.14)), (x + 100, int(H * 0.36))], fill=(30, 22, 20), width=3)
        d.line([(x, int(H * 0.25)), (x + 200, int(H * 0.25))], fill=(30, 22, 20), width=3)
        px = x + 380; d.rectangle([px, int(H * 0.2), px + 130, int(H * 0.32)], fill=(70, 96, 110), outline=(60, 40, 36), width=4)
        d.polygon([(px + 10, int(H * 0.31)), (px + 60, int(H * 0.24)), (px + 120, int(H * 0.31))], fill=(96, 120, 90))
        lx = x + 570; d.line([(lx, int(H * 0.30)), (lx, int(H * 0.36))], fill=(50, 36, 34), width=3); d.polygon([(lx - 26, int(H * 0.30)), (lx + 26, int(H * 0.30)), (lx + 16, int(H * 0.26)), (lx - 16, int(H * 0.26))], fill=(232, 200, 140), outline=(60, 40, 36))
    for x in range(0, length, 70): d.line([(x, fl), (x - 160, H)], fill=(40, 24, 18), width=2)   # floor planks, perspective
    for y in (int(H * 0.86), int(H * 0.93)): d.line([(0, y), (length, y)], fill=(40, 24, 18), width=2)
    g = Image.new('L', (length, H), 0); ImageDraw.Draw(g).ellipse([length * 0.15, int(H * 0.05), length * 0.85, H * 0.6], fill=70); g = g.filter(ImageFilter.GaussianBlur(140))
    im = Image.composite(Image.new('RGB', (length, H), (255, 226, 176)), im, g)              # warm sun pool
    v = Image.new('L', (length, H), 0); vd = ImageDraw.Draw(v); vd.rectangle([0, 0, length, H], fill=150); vd.ellipse([-length * 0.1, -H * 0.1, length * 1.1, H * 1.05], fill=0)
    v = v.filter(ImageFilter.GaussianBlur(90))
    return Image.composite(Image.new('RGB', (length, H), (22, 20, 40)), im, v)                 # cool dark corners (blue-violet shadows)

BG = room(); STRIP = room(length=W * 6)

def cam(fr, z, cy=0.5):                                                # shots every ~1.8 s: wide/close alternate, push-in inside each shot
    n = len(frames) - SEC[0]; L_ = SEC[1]; sh, k = n // L_, (n % L_) / L_
    if sh % 2: z, cy = z * 1.45, cy - 0.07
    k = max(0.0, (n % L_ - 6) / max(1, L_ - 6))                           # camera holds still 6 frames after each cut (Ricks: hold, then move)
    z *= (1.14 - 0.14 * k) if (SEC[2] + sh) % 3 == 2 else (1 + 0.14 * k)     # every 3rd shot pulls out (Ricks: push 54 %, pull 22 %)
    cw, ch = W / z, H / z; x0 = W / 2 - cw / 2; y0 = H * cy - ch * cy
    return fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)

frames = []; SEC = [0, 60, 0]
def section(nf):                                                     # split each action into equal shots of about 2.1 s
    SEC[2] += int(math.ceil((len(frames) - SEC[0]) / SEC[1])); SEC[0] = len(frames); SEC[1] = max(1, int(math.ceil(nf / max(1, round(nf / 63)))))
def put(bg, ch, z, gy=0.86, dx=0, cy=0.5):
    fr = bg.copy(); fr.paste(ch, (int(W / 2 - RW / 2 + dx), int(H * gy - RH * RR.GROUND)), ch); frames.append(cam(fr, z, cy))

# 1 full 360 turn (eased), breathing, slow push
N = 84
section(N)
def turn_ang(i):                    # DIRECTION shot 1: hold 12, then four 16-frame quarter beats (A3 X6 O3 S4), hold 8
    if i < 12: return 0.0
    q, j = divmod(i - 12, 16)
    if q >= 4: return 360.0
    return 90 * q + 90 * RR.aoxs(j, 3, 6, 3, 4, -8 / 90, 6 / 90)
for i in range(N):
    a = turn_ang(i); hat = max(-10, min(10, -1.2 * (turn_ang(max(0, i - 2)) - turn_ang(max(0, i - 3)))))   # hat reacts +2 frames
    e = 'blink_half' if i in (73, 75) else 'blink_shut' if i == 74 else 'deadpan'
    put(BG, rig(a, dict(RR.idle(i / 48), hat_tilt=hat), e, ('turn', round(a, 1), round(hat, 1), i % 12)), 1.25 + 0.15 * i / N, cy=0.55)
# 2 breathing idle with a blink (face at 3/4), close
section(60)
for i in range(60):
    e = 'blink_half' if i in (30, 32) else 'blink_shut' if i == 31 else ('smug' if i > 32 else 'deadpan')
    put(BG, rig(25, RR.idle((i % 48) / 48), e, ('idle', i % 48)), 1.6 + 0.2 * i / 60, cy=0.5)
# 3 walk / 4 run / 7 sneak: side view, camera tracks, background scrolls
def travel(name, n, cyc, speed, expr, z):
    section(n)
    for i in range(n):
        off = int(max(0, i - 4) * speed) % (W * 5)
        if i < 4: P = RR.start_f(i, None, 'sink' if name == 'sneak' else ('run' if name == 'run' else 'lean')); key = (name, 'start', i); off = 0
        else: P = RR.ACTIONS[name](((i - 4) % cyc) / cyc); key = (name, (i - 4) % cyc)
        ex = 'blink_half' if i in (0, 2) else 'blink_shut' if i == 1 else expr
        put(STRIP.crop((off, 0, off + W, H)), rig(90, P, ex, key + (ex,)), z, cy=0.52)
travel('walk', 64, 16, 9, 'deadpan', 1.15)
travel('run', 60, 12, 26, 'angry', 1.15)
# 5 jump (3/4)
section(36)
for i in range(36): put(BG, rig(30, RR.jump(i / 35), 'blink_half' if i in (14, 16) else 'blink_shut' if i == 15 else ('happy' if i > 16 else 'deadpan'), ('jump', i)), 1.05, cy=0.5)
# 6 swim: water scene, water line at the chest, ripples
sea = Image.new('RGB', (W, H)); d = ImageDraw.Draw(sea)
for y in range(H): f = y / H; d.line([(0, y), (W, y)], fill=(int(150 + 80 * f), int(200 + 30 * f), int(240 - 20 * f)) if y < H * 0.5 else (40, 120, 170))
section(60)
for i in range(60):
    fr = sea.copy(); ch = rig(30, RR.swim((i % 30) / 30), 'shocked', ('swim', i % 30))
    gy = 0.86; fr.paste(ch, (int(W / 2 - RW / 2), int(H * gy - RH * RR.GROUND)), ch)
    wl = int(H * 0.63); water = Image.new('RGBA', (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(water)
    pts = [(x, wl + 10 * math.sin(x / 50 + i / 4)) for x in range(0, W + 10, 10)] + [(W, H), (0, H)]
    wd.polygon(pts, fill=(36, 126, 186, 225)); wd.line(pts[:-2], fill=(220, 245, 255, 255), width=8)
    for r in range(3):
        rr = (i * 4 + r * 60) % 180 + 60; wd.ellipse([W / 2 - rr * 1.6, wl + 20 - rr * 0.18, W / 2 + rr * 1.6, wl + 20 + rr * 0.18], outline=(220, 245, 255, max(0, 200 - rr)), width=4)
    fr.paste(water, (0, 0), water); frames.append(cam(fr, 1.1, 0.5))
travel('sneak', 48, 24, 5, 'suspicious', 1.15)
section(45)
for i in range(45): put(BG, rig(25, RR.wave_f(i), 'blink_half' if i in (0, 2) else 'blink_shut' if i == 1 else 'happy', ('wave', i)), 1.2, cy=0.52)
section(36)
for i in range(36): put(BG, rig(60, RR.point_f(i), 'blink_half' if i in (0, 2) else 'blink_shut' if i == 1 else 'angry', ('point', i)), 1.2, cy=0.52)
section(48)
for i in range(48): put(BG, rig(15, RR.celebrate((i % 16) / 16), 'blink_half' if i in (0, 2) else 'blink_shut' if i == 1 else 'laughing', ('cele', i % 16, i < 3)), 1.1, cy=0.5)
section(36)
for i in range(36): put(BG, rig(20, RR.scared_f(i), 'deadpan' if i < 3 else ('shocked' if i < 7 else 'scared'), ('scared', i if i < 15 else 15 + (i % 12))), 1.3 + 0.2 * i / 36, cy=0.52)
tmp = os.path.join(HERE, 'animation', '_frames'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i, f in enumerate(frames): f.save(os.path.join(tmp, f'{i:04d}.png'))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', OUT], check=True)
picks = list(range(0, len(frames), max(1, len(frames) // 40)))[:40]
S = Image.new('RGB', (10 * 144, 4 * 256)); [S.paste(frames[j].resize((144, 256)), ((k % 10) * 144, (k // 10) * 256)) for k, j in enumerate(picks)]
S.save(OUT.replace('.mp4', '_sheet.jpg'), quality=85); shutil.rmtree(tmp); print(OUT, len(frames), 'frames', len(cache), 'draws')

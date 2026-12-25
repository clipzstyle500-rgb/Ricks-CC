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

def room(seed_shift=0, length=W):          # warm wall with panels + window, plank floor; long strip so it can scroll
    im = Image.new('RGB', (length, H)); d = ImageDraw.Draw(im); fl = int(H * 0.8)
    for y in range(H):
        f = y / H
        c = (int(226 - 50 * f), int(184 - 50 * f), int(136 - 36 * f)) if y < fl else (int(140 - 40 * (f - 0.8)), int(96 - 30 * (f - 0.8)), int(70 - 20 * (f - 0.8)))
        d.line([(0, y), (length, y)], fill=c)
    for x in range(0, length, 240):                                    # wall panels
        d.rectangle([x + 20, int(H * 0.42), x + 220, fl - 30], outline=(176, 128, 92), width=5)
        d.line([(x, fl - 6), (x + 240, fl - 6)], fill=(110, 70, 50), width=12)
    for x in range(120, length, 720):                                  # windows with soft glow
        d.rectangle([x, int(H * 0.16), x + 200, int(H * 0.36)], fill=(250, 232, 190), outline=(120, 80, 60), width=8)
        d.line([(x + 100, int(H * 0.16)), (x + 100, int(H * 0.36))], fill=(120, 80, 60), width=6)
    for x in range(0, length, 90): d.line([(x, fl), (x - 160, H)], fill=(118, 80, 58), width=3)   # floor planks, perspective
    g = Image.new('L', (length, H), 0); ImageDraw.Draw(g).ellipse([length * 0.0 - 200, -200, length + 200, H * 0.7], fill=40); g = g.filter(ImageFilter.GaussianBlur(120))
    return Image.composite(Image.new('RGB', (length, H), (255, 240, 205)), im, g)

BG = room(); STRIP = room(length=W * 6)

def cam(fr, z, cy=0.5):                                                # push-in crop around the character
    cw, ch = W / z, H / z; x0 = W / 2 - cw / 2; y0 = H * cy - ch * cy
    return fr.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)

frames = []
def put(bg, ch, z, gy=0.86, dx=0, cy=0.5):
    fr = bg.copy(); fr.paste(ch, (int(W / 2 - RW / 2 + dx), int(H * gy - RH * RR.GROUND)), ch); frames.append(cam(fr, z, cy))

# 1 full 360 turn (eased), breathing, slow push
N = 84
for i in range(N):
    a = 360 * RR.ease(i / (N - 1)); put(BG, rig(a, RR.idle(i / 48), 'deadpan', ('turn', round(a, 1), i % 12)), 1.25 + 0.15 * i / N, cy=0.55)
# 2 breathing idle with a blink (face at 3/4), close
for i in range(60):
    e = 'blink_half' if i in (30, 32) else 'blink_shut' if i == 31 else 'deadpan'
    put(BG, rig(25, RR.idle((i % 48) / 48), e, ('idle', i % 48)), 1.6 + 0.2 * i / 60, cy=0.5)
# 3 walk / 4 run / 7 sneak: side view, camera tracks, background scrolls
def travel(name, n, cyc, speed, expr, z):
    for i in range(n):
        ph = (i % cyc) / cyc; off = int(i * speed) % (W * 5)
        put(STRIP.crop((off, 0, off + W, H)), rig(90, RR.ACTIONS[name](ph), expr, (name, i % cyc)), z, cy=0.52)
travel('walk', 64, 16, 9, 'deadpan', 1.15)
travel('run', 60, 12, 26, 'angry', 1.15)
# 5 jump (3/4)
for i in range(36): put(BG, rig(30, RR.jump(i / 35), 'happy' if 9 < i < 28 else 'deadpan', ('jump', i)), 1.05, cy=0.5)
# 6 swim: water scene, water line at the chest, ripples
sea = Image.new('RGB', (W, H)); d = ImageDraw.Draw(sea)
for y in range(H): f = y / H; d.line([(0, y), (W, y)], fill=(int(150 + 80 * f), int(200 + 30 * f), int(240 - 20 * f)) if y < H * 0.5 else (40, 120, 170))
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
for i in range(45): put(BG, rig(25, RR.wave(i / 30), 'happy', ('wave', i % 30)), 1.2, cy=0.52)
for i in range(36): put(BG, rig(60, RR.point(min(i, 30) / 30), 'angry', ('point', min(i, 30))), 1.2, cy=0.52)
for i in range(48): put(BG, rig(15, RR.celebrate((i % 16) / 16), 'laughing', ('cele', i % 16)), 1.1, cy=0.5)
for i in range(36): put(BG, rig(20, RR.scared((i % 12) / 12), 'scared', ('scared', i % 12)), 1.3 + 0.2 * i / 36, cy=0.52)
tmp = os.path.join(HERE, 'animation', '_frames'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
for i, f in enumerate(frames): f.save(os.path.join(tmp, f'{i:04d}.png'))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', OUT], check=True)
picks = list(range(0, len(frames), max(1, len(frames) // 40)))[:40]
S = Image.new('RGB', (10 * 144, 4 * 256)); [S.paste(frames[j].resize((144, 256)), ((k % 10) * 144, (k // 10) * 256)) for k, j in enumerate(picks)]
S.save(OUT.replace('.mp4', '_sheet.jpg'), quality=85); shutil.rmtree(tmp); print(OUT, len(frames), 'frames', len(cache), 'draws')

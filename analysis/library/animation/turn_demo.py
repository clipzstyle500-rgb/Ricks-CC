"""Ricks-style head/body turn test: eased 6-frame turn, hat tilt, blink hides the expression swap, idle sway, slow camera push.
Usage: python animation/turn_demo.py <character_id> [out.mp4]"""
import os, sys, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import ricks_draw as RD, ricks_specs as RS
cid = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'animation', f'turn_{cid}.mp4')
sp = RS.S[cid]; FPS = 30; W, H = 720, 1280
CW = 860; CH = int(CW * 1000 / 600)          # close shot: head = 0.42*CW = 0.50 of frame width (USER_RULES: 0.50-0.65)
ease = lambda x: 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, x)))
# timeline: one entry per frame -> (turn 0..1, expr, pose, hat_tilt_extra, lift_px)
F = []
F += [(0, 'deadpan', None, 0, 0)] * 24                                   # hold, idle sway only
for i in range(1, 7): F.append((ease(i / 6), 'deadpan', None, -9 * math.sin(math.pi * i / 6), 0))   # 6-frame eased turn, hat swings
F += [(1, 'eye_sleepy', None, 0, 0), (1, 'eye_closed', None, 0, 0), (1, 'eye_sleepy', None, 0, 0)]       # blink hides the swap
F += [(1, 'shocked', 'shocked', 0, -18), (1, 'shocked', 'shocked', 0, -10), (1, 'shocked', 'shocked', 0, -4)]  # shock pop: body lifts
F += [(1, 'shocked', 'shocked', 0, 0)] * 30                              # hold while the camera pushes
for i in range(1, 7): F.append((1 - ease(i / 6), 'shocked', 'shocked', 9 * math.sin(math.pi * i / 6), 0))
F += [(0, 'blink_o_sleepy', None, 0, 0), (0, 'blink_o_closed', None, 0, 0), (0, 'blink_o_sleepy', None, 0, 0)]
F += [(0, 'smug', 'smug', 0, 0)] * 36
cache = {}
RD.EXPR['blink_o_sleepy'] = dict(RD.EXPR['shocked'], eyes='sleepy'); RD.EXPR['blink_o_closed'] = dict(RD.EXPR['shocked'], eyes='closed')   # blink keeps the old mouth
def pose_img(t, e, p, ht):
    k = (round(t, 3), e, p, round(ht, 1))
    if k not in cache:
        cache[k] = RD.draw_uncropped(dict(sp, hat_tilt=sp.get('hat_tilt', 0) + ht), t, e, (CW, CH), pose=p, vol=True); print('draw', len(cache), k, flush=True)
    return cache[k]
# background: warm wall, darker floor, soft light patch behind head (Ricks: calm wall, one bright patch, one dark corner)
bg = Image.new('RGB', (W, H), (214, 170, 120)); d = ImageDraw.Draw(bg)
for y in range(H):
    f = y / H; c = (int(222 - 40 * f), int(178 - 40 * f), int(128 - 30 * f)) if y < H * 0.68 else (int(150 - 30 * (f - 0.68)), int(104 - 20 * (f - 0.68)), int(78 - 10 * (f - 0.68)))
    d.line([(0, y), (W, y)], fill=c)
glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse([W * 0.18, H * 0.12, W * 0.82, H * 0.5], fill=90); glow = glow.filter(ImageFilter.GaussianBlur(90))
bg = Image.composite(Image.new('RGB', (W, H), (255, 236, 200)), bg, glow)
corner = Image.new('L', (W, H), 0); ImageDraw.Draw(corner).ellipse([-W * 0.5, H * 0.55, W * 0.4, H * 1.4], fill=110); corner = corner.filter(ImageFilter.GaussianBlur(120))
bg = Image.composite(Image.new('RGB', (W, H), (60, 36, 40)), bg, corner)
tmp = os.path.join(HERE, 'animation', '_frames'); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
N = len(F)
for i, (t, e, p, ht, lift) in enumerate(F):
    ch = pose_img(t, e, p, ht)
    sway = 4 * math.sin(i / FPS * 2 * math.pi * 0.6); bob = 3 * math.sin(i / FPS * 2 * math.pi * 1.2)
    fr = bg.copy(); x = int(W / 2 - CW / 2 + sway); y = int(H * 0.42 - CH * 0.26 + bob + lift)   # head centre near 0.42 H
    fr.paste(ch, (x, y), ch)
    z = 1.0 + 0.17 * (i / (N - 1))                                         # slow push-in through the shot (+17%)
    cw, chh = W / z, H / z; cx, cy = W / 2, H * 0.44
    fr = fr.crop((int(cx - cw / 2), int(cy - chh * 0.44), int(cx + cw / 2), int(cy - chh * 0.44 + chh))).resize((W, H), Image.LANCZOS)
    fr.save(os.path.join(tmp, f'{i:04d}.png'))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', OUT], check=True)
strip = [Image.open(os.path.join(tmp, f'{i:04d}.png')).resize((180, 320)) for i in range(22, 40)]
S = Image.new('RGB', (180 * 9, 640)); [S.paste(im, ((k % 9) * 180, (k // 9) * 320)) for k, im in enumerate(strip)]
S.save(OUT.replace('.mp4', '_strip.jpg'), quality=85); shutil.rmtree(tmp); print(OUT, N, 'frames')

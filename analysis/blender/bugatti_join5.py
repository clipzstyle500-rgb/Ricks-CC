"""Join the Bugatti v5 test frames: one mp4 per shot + the joined test with the voice, 8-frame dissolves at 2->3 and 3->4
(last frames blended with the next shot's held first frame), and contact sheets of EVERY frame (10 per row) for the frame-by-frame check.
Usage: python bugatti_join5.py [FRAMES_DIR] [OUT_DIR]"""
import os, sys, subprocess, glob
from PIL import Image, ImageDraw
FR = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/543218172822/scratchpad/bug5'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rio_clips', 'bugatti_scene', 'video', 'v5_shots')
VOICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rio_clips', 'voice', 'bugatti_rio_fast.mp3')
FC = [0, 88, 149, 225, 292, 352, 418]; NAMES = ['shot01_steal', 'shot02_times', 'shot03_gas', 'shot04_police', 'shot05_back', 'shot06_fresh']
DISS = 8
os.makedirs(OUT, exist_ok=True); tmp = os.path.join(FR, 'joined'); os.makedirs(tmp, exist_ok=True)

missing = [f for f in range(FC[-1]) if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
if missing: sys.exit(f'missing frames: {missing[:20]} ... ({len(missing)})')
for f in range(FC[-1]):                                    # final frames (dissolve blended in), as 1080x1920 jpg
    im = Image.open(os.path.join(FR, f'{f:04d}.png')).convert('RGB')
    for cut, sub in ((FC[2], 'pre2'), (FC[3], 'pre')):          # dissolves: night -> next night (2->3), night -> day (3->4)
        if cut - DISS <= f < cut:
            pre = Image.open(os.path.join(FR, sub, f'{f:04d}.png')).convert('RGB'); k = (f - (cut - DISS) + 1) / (DISS + 1)
            im = Image.blend(im, pre, k)
    im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(tmp, f'{f:04d}.jpg'), quality=95)


def enc(start, n, out, audio=None, a0=0.0):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', str(start), '-i', os.path.join(tmp, '%04d.jpg')]
    if audio: cmd += ['-ss', f'{a0:.3f}', '-t', f'{n / 30.0:.3f}', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad']
    cmd += ['-frames:v', str(n), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', str(os.cpu_count()), out]
    subprocess.run(cmd, check=True)


for i, nm in enumerate(NAMES):                              # each shot its own file (with its slice of the voice)
    enc(FC[i], FC[i + 1] - FC[i], os.path.join(OUT, f'{nm}.mp4'), VOICE, FC[i] / 30.0)
enc(0, FC[-1], os.path.join(OUT, 'bugatti_v5_test.mp4'), VOICE, 0.0)

for i, nm in enumerate(NAMES):                              # contact sheet of every frame, per shot
    fs = list(range(FC[i], FC[i + 1])); cols = 10; rows = (len(fs) + cols - 1) // cols; w, h = 162, 288
    sh = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
    for j, f in enumerate(fs):
        im = Image.open(os.path.join(tmp, f'{f:04d}.jpg')).resize((w, h)); ImageDraw.Draw(im).text((4, 4), str(f), fill=(255, 255, 0))
        sh.paste(im, ((j % cols) * w, (j // cols) * h))
    sh.save(os.path.join(FR, f'sheet_{nm}.jpg'), quality=88)
print('ok', OUT)

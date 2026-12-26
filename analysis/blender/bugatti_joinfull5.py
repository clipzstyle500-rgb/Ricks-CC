"""Join the Bugatti v5 FULL video frames rendered so far (test shots 1-6 + new shots from bugatti_full5.py):
one mp4 per new shot, the new part on its own, and everything so far joined, all with the approved sound
(untouched voice + under-track from bugatti_sound5, new SFX events added), plus contact sheets of every new frame.
Usage: python bugatti_joinfull5.py END_FRAME [PART_START]      e.g. 741 418  (part 1 = shots 7-11)"""
import os, sys, subprocess
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bugatti_sound5 as S5
FR = '/tmp/claude-0/s/543218172822/scratchpad/bug5'
OUT = os.path.join(HERE, '..', 'rio_clips', 'bugatti_scene', 'video', 'v5_full')
FC = [0, 88, 149, 225, 292, 352, 418, 489, 548, 632, 681, 741, 836, 933, 1023]
NAMES = ['shot01_steal', 'shot02_times', 'shot03_gas', 'shot04_police', 'shot05_back', 'shot06_fresh',
         'shot07_vanish', 'shot08_back8', 'shot09_gate', 'shot10_remote', 'shot11_gps', 'shot12_montage', 'shot13_dentist', 'shot14_guards']
DISSOLVES = [(149, 'pre2'), (225, 'pre'), (418, 'pre07'), (489, 'pre08'), (548, 'pre09'), (632, 'pre10'), (681, 'pre11'), (741, 'pre12'), (933, 'pre14')]
WHIPS = []   # NO whip smear (rules: no motion blur, no slide transitions) - montage uses camera travels (bugatti_full5 'fly')                                   # montage cuts: horizontal whip smear on 2 frames each side (Ricks fast montage)   # cut frame, held-first-frame pre-roll folder
DISS = 8
def F(fr): return fr / 30.0
NEW_EVENTS = [  # shots 7-11 (frame -> on-screen action)
    # 7: steps out, sip, the clock clicks 7, POOF the car is gone, gasp
    (F(425), 'step', 0.4, 0.25), (F(439), 'step', 0.4, 0.25), (F(450), 'slurp', 0.8, 0.6), (F(455), 'click', 0.75, 0.3),
    (F(470), 'popup', 0.86, 0.3), (F(471), 'whoosh', 0.55, 0.6), (F(474), 'gasp', 0.79, 0.8),
    # 8: clock snaps onto 8, the car rolls in, door up, wink
    (F(505), 'click', 0.8, 0.3), (F(509), 'car_arrive', 0.72, 1.6), (F(531), 'swing', 0.84, 0.6), (F(539), 'wink', 0.66, 0.4),
    # 9: steps to the gate, ta-da sparkle, the gate slides shut, clang
    (F(552), 'step', 0.42, 0.25), (F(559), 'step', 0.42, 0.25), (F(566), 'step', 0.42, 0.25), (F(583), 'sparkle', 0.6, 0.7),
    (F(600), 'tray_slide', 0.85, 0.7), (F(620), 'clang', 0.76, 0.5),
    # 10: remote click, gate motor
    (F(663), 'click', 0.87, 0.3), (F(665), 'remote_gate', 0.75, 1.0),
    # 11: tucks the tracker (rustle), LED beeps, sly wink
    (F(700), 'tray_slide', 0.45, 0.4), (F(704), 'click', 0.5, 0.2), (F(720), 'click', 0.5, 0.2), (F(728), 'wink', 0.66, 0.4),
    # 12: montage whips, hotel wave (wink), croissant bite, plane roar at the airport
    (F(750), 'car_arrive', 0.55, 1.0), (F(776), 'step', 0.4, 0.2), (F(782), 'step', 0.4, 0.2), (F(788), 'step', 0.4, 0.2),
    (F(794), 'wink', 0.6, 0.4), (F(809), 'bite', 0.8, 0.4), (F(822), 'airport', 0.7, 1.4), (F(886), 'step', 0.4, 0.2), (F(894), 'step', 0.4, 0.2),   # SFX on actions only, no whoosh on cuts (rule)
    # 13: bored watch checks, then the grin + tooth sparkle ding
    (F(866), 'click', 0.45, 0.2), (F(890), 'click', 0.45, 0.2), (F(910), 'ding', 0.87, 0.6), (F(911), 'sparkle', 0.6, 0.8),
    # 14: guards march in (boots), arms fold, she points, dusk
    (F(950), 'boots', 0.6, 1.2), (F(986), 'swing', 0.5, 0.3),
]


def main():
    END = int(sys.argv[1]); P0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    fc = [c for c in FC if c <= END]; names = NAMES[:len(fc) - 1]
    os.makedirs(OUT, exist_ok=True); tmp = os.path.join(FR, 'joined'); os.makedirs(tmp, exist_ok=True)
    missing = [f for f in range(END) if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
    for cut, sub in DISSOLVES:
        if cut < END: missing += [f'{sub}/{f}' for f in range(cut - DISS, cut) if not os.path.exists(os.path.join(FR, sub, f'{f:04d}.png'))]
    if missing: sys.exit(f'missing frames: {missing[:20]} ... ({len(missing)})')
    for f in range(END):
        im = Image.open(os.path.join(FR, f'{f:04d}.png')).convert('RGB')
        for cut, sub in DISSOLVES:
            if cut - DISS <= f < cut:
                pre = Image.open(os.path.join(FR, sub, f'{f:04d}.png')).convert('RGB'); im = Image.blend(im, pre, (f - (cut - DISS) + 1) / (DISS + 1))
        for cut in WHIPS:
            if cut - 2 <= f < cut + 2 and cut < END:
                import numpy as np
                a = np.asarray(im).astype(np.float32); n = (14, 28, 28, 14)[f - (cut - 2)]; acc = np.zeros_like(a)
                for d in range(-n, n + 1, 2): acc += np.roll(a, d * 2, axis=1)
                im = Image.fromarray((acc / len(range(-n, n + 1, 2))).astype(np.uint8))
        im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(tmp, f'{f:04d}.jpg'), quality=95)

    def enc(start, n, out):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-start_number', str(start), '-i', os.path.join(tmp, '%04d.jpg'),
                        '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', str(os.cpu_count()), out], check=True)
    for i, nm in enumerate(names):
        enc(fc[i], fc[i + 1] - fc[i], os.path.join(OUT, f'{nm}.mp4'))
    enc(0, END, os.path.join(OUT, 'bugatti_v5_sofar.mp4'))
    # sound: the approved mixer, over the whole length so far
    S5.FC = fc; S5.NAMES = names; S5.OUT = OUT; S5.JOINED = 'bugatti_v5_sofar'; S5.SCR = '/tmp/claude-0/s/543218172822/scratchpad/full5_sound'
    S5.EVENTS = S5.EVENTS + [e for e in NEW_EVENTS if e[0] < F(END)]
    S5.main()
    if P0:                                                        # the new part on its own (cut from the joined video, sound included)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{F(P0):.3f}', '-i', os.path.join(OUT, 'bugatti_v5_sofar.mp4'), '-t', f'{F(END - P0):.3f}',
                        '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k',
                        os.path.join(OUT, f'bugatti_v5_part_{P0:04d}_{END:04d}.mp4')], check=True)
    for i, nm in enumerate(names):                                # contact sheet of every frame of the new shots
        if fc[i] < P0: continue
        fs = list(range(fc[i], fc[i + 1])); cols = 10; rows = (len(fs) + cols - 1) // cols; w, h = 162, 288
        sh = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
        for j, f in enumerate(fs):
            im = Image.open(os.path.join(tmp, f'{f:04d}.jpg')).resize((w, h)); ImageDraw.Draw(im).text((4, 4), str(f), fill=(255, 255, 0))
            sh.paste(im, ((j % cols) * w, (j // cols) * h))
        sh.save(os.path.join(FR, f'sheet_{nm}.jpg'), quality=88)
    print('ok', OUT)


if __name__ == '__main__':
    main()

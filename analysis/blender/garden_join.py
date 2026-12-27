#!/usr/bin/env python3
"""Join the garden test: 4 shot files + the whole test, with music and sounds on on-screen actions only (no voice). After garden_test.py."""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts'))
FR = os.environ.get('GTFR', '/tmp/claude-0/s/543218172822/scratchpad/garden'); OUT = os.path.join(A, 'rio_clips/garden_test/video'); SCR = FR + '_snd'; os.makedirs(OUT, exist_ok=True); os.makedirs(SCR, exist_ok=True)
FC = [0, 75, 140, 200, 275]; NAMES = ['shot01_pull', 'shot02_laugh', 'shot03_kick', 'shot04_fly']; F = lambda f: f / 30
EV = [  # frame time, sound, gain, max length
    (F(0), 'creak', .55, .6), (F(27), 'creak', .8, .9), (F(54), 'popup', .8, .3), (F(55), 'gasp', .55, .7), (F(62), 'step', .6, .25), (F(70), 'step', .6, .25),
    (F(86), 'step', .3, .2), (F(94), 'step', .35, .2), (F(102), 'step', .4, .2), (F(110), 'step', .5, .2), (F(118), 'step', .55, .25), (F(107), 'laugh', .6, 1.1),
    (F(163), 'ding', .4, .5), (F(186), 'creak', .5, .35), (F(195), 'swing', .7, .3), (F(198), 'bolt_snap', .9, .4), (F(199), 'boom', .8, .9),
    (F(202), 'popup', .95, .35), (F(206), 'gasp', .75, .8), (F(228), 'boom', 1.0, 1.2), (F(228), 'clang', .15, .3), (F(222), 'tray_clack', .25, .2), (F(230), 'tray_clack', .3, .2), (F(241), 'popup', .5, .25), (F(243), 'sparkle', .6, 1.0)]
def run(*a): subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *map(str, a)], check=True)
def main():
    import bugatti_edit as BE, pilots_video as PV; from scipy.io import wavfile
    BE.SCR = SCR; BE.SR = SR = 48000; BE.G.clear(); T = FC[-1] / 30; n = int(T * SR); [os.remove(os.path.join(SCR, f)) for f in os.listdir(SCR) if f.startswith('_')]
    bed = PV.music(T); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed = bed / (np.abs(bed).max() + 1e-9) * 0.10; fx = np.zeros(n)
    for at, nm, g, ln in EV:
        x = BE.load(nm)[:int(ln * SR)].copy(); fd = min(len(x), int(.05 * SR)); x[-fd:] *= np.linspace(1, 0, fd); s = int(at * SR); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g * .5
    m = bed + fx; fo = int(.12 * SR); m[-fo:] *= np.linspace(1, 0, fo); w = os.path.join(SCR, 'raw.wav'); wavfile.write(w, SR, (np.clip(m, -1, 1) * 32767).astype(np.int16)); mix = os.path.join(SCR, 'mix.wav')
    run('-i', w, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', SR, '-ac', 2, mix)
    for i, nm in list(enumerate(NAMES)) + [(-1, 'garden_test')]:
        a, b = (0, FC[-1]) if i < 0 else (FC[i], FC[i + 1])
        run('-framerate', 30, '-start_number', a, '-i', FR + '/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', mix, '-frames:v', b - a, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', 16, '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

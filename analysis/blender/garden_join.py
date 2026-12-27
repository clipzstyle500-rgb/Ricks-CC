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
def grade(f):
    """Split tone: light parts a little warmer, dark parts cooler; near-black outlines and white faces keep their colour."""
    import cv2; cv2.setNumThreads(1); a = cv2.imread(f).astype(np.float32) / 255; l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); L = l[..., 0]
    d = np.interp(L, [0, 10, 25, 42, 60, 78, 92, 100], [0, -6, -8.5, -4, 0.5, 3.5, 2.5, 1.0]).astype(np.float32); l[..., 2] += d; o = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    p = os.path.join(SCR, 'g', os.path.basename(f)); cv2.imwrite(p, (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return p
def loud(p):
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; import re; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
def run(*a): subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *map(str, a)], check=True)
def main():
    import bugatti_edit as BE, pilots_video as PV; from scipy.io import wavfile
    BE.SCR = SCR; BE.SR = SR = 48000; BE.G.clear(); T = FC[-1] / 30; n = int(T * SR); [os.remove(os.path.join(SCR, f)) for f in os.listdir(SCR) if f.startswith('_')]
    bed = PV.music(T); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed = bed / (np.abs(bed).max() + 1e-9) * 0.10; fx = np.zeros(n)
    for at, nm, g, ln in EV:
        x = BE.load(nm)[:int(ln * SR)].copy(); fd = min(len(x), int(.05 * SR)); x[-fd:] *= np.linspace(1, 0, fd); s = int(at * SR); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g * .5
    m = bed + fx; fo = int(.12 * SR); m[-fo:] *= np.linspace(1, 0, fo); w = os.path.join(SCR, 'raw.wav'); wavfile.write(w, SR, (np.clip(m, -1, 1) * 32767).astype(np.int16)); mix = os.path.join(SCR, 'mix.wav')
    g = 0.0                                                                         # plain gain + soft limiter, measured until it sits at -14 LUFS
    for _ in range(5): run('-i', w, '-af', f'volume={g:.2f}dB,alimiter=limit=0.8:attack=2:release=60:level=false', '-ar', SR, '-ac', 2, mix); L = loud(mix); g += -14 - L
    print('loudness', L)
    from concurrent.futures import ProcessPoolExecutor; os.makedirs(os.path.join(SCR, 'g'), exist_ok=True)
    with ProcessPoolExecutor(4) as ex: list(ex.map(grade, [FR + '/%04d.png' % f for f in range(FC[-1])], chunksize=8))
    for i, nm in list(enumerate(NAMES)) + [(-1, 'garden_test')]:
        a, b = (0, FC[-1]) if i < 0 else (FC[i], FC[i + 1])
        run('-framerate', 30, '-start_number', a, '-i', SCR + '/g/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', mix, '-frames:v', b - a, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', 16, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

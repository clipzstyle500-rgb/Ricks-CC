#!/usr/bin/env python3
"""Join the garden test: 4 shot files + the whole test, with music and sounds on on-screen actions only (no voice). After garden_test.py."""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts'))
FR = os.environ.get('GTFR', '/tmp/claude-0/s/543218172822/scratchpad/garden'); OUT = os.path.join(A, 'rio_clips/garden_test/video'); SCR = FR + '_snd'; os.makedirs(OUT, exist_ok=True); os.makedirs(SCR, exist_ok=True)
FC = [0, 75, 140, 200, 275]; NAMES = ['shot01_pull', 'shot02_laugh', 'shot03_kick', 'shot04_fly']; F = lambda f: f / 30
# frame, sound (g/ = made for this scene), gain, start inside the sound (s), length (s)
EV = [
    # 1: grips the leaves, short grunt, then one long grunt that peaks exactly when the hands slip (54)
    (0, 'g/leaves_pull', .55, .3, .75), (4, 'g/man_strain', .45, 1.0, .45), (27, 'g/leaves_pull', .8, .3, .9), (9, 'g/man_strain', .8, 0, 1.50),
    (54, 'g/hands_slip', 1.0, 0, .6), (55, 'g/man_yelp', .8, 0, .7), (60, 'g/boot_soil', .8, 0, .4), (70, 'g/boot_soil', .95, 0, .4),
    # 2: phew + wipe, granny's small steps come closer, belly laugh
    (78, 'g/man_phew', .55, .1, 1.0), (94, 'g/shoe_soil', .30, 0, .3), (102, 'g/shoe_soil', .42, 0, .3), (110, 'g/shoe_soil', .52, 0, .3), (118, 'g/shoe_soil', .60, 0, .3), (107, 'g/belly_laugh', .85, 0, 1.1),
    # 3: he still laughs behind the camera, glasses click, hmph, leg winds up, swing, KICK
    (141, 'g/belly_laugh', .22, .55, 1.0), (165, 'click', .35, 0, .12), (173, 'g/granny_hmph', .85, 0, .5), (186, 'g/rubber_windup', .60, 0, .36), (195, 'swing', .55, 0, .25), (198, 'g/kick_carrot', 1.15, 0, .7), (198, 'boom', .45, 0, .6),
    # 4: root rips out, shock, the carrot turns over them, dirt rains, claps, THUD, both hop, hat lands, happy sparkle
    (202, 'g/root_rip', 1.1, 0, .7), (206, 'g/two_gasps', .75, 0, .75), (208, 'g/carrot_spin', .55, 0, .66), (210, 'g/dirt_rain', .60, 0, 1.1), (219, 'g/dust_hands', .45, .05, 1.2),
    (228, 'g/carrot_land', 1.2, 0, 1.0), (228, 'boom', .5, 0, .45), (238, 'g/boot_soil', .55, 0, .3), (240, 'g/hat_land', .42, 0, .4), (247, 'sparkle', .35, 0, .9)]
def snd(nm, SR=48000, _c={}):
    if nm not in _c:
        import librosa; y, _ = librosa.load(os.path.join(A, 'rio_clips/sfx', nm.replace('g/', 'garden/') + '.mp3'), sr=SR); y = y / (np.abs(y).max() + 1e-9); _c[nm] = y[max(0, int(np.argmax(np.abs(y) > .05)) - 190):]
    return _c[nm]
def grade(f):
    """Split tone: light parts a little warmer, dark parts cooler; near-black outlines and white faces keep their colour."""
    import cv2; cv2.setNumThreads(1); a = cv2.imread(f).astype(np.float32) / 255; l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); L = l[..., 0]
    d = np.interp(L, [0, 10, 25, 42, 60, 78, 92, 100], [0, -6, -8.5, -4, 0.5, 3.5, 2.5, 1.0]).astype(np.float32); l[..., 2] += d; o = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    p = os.path.join(SCR, 'g', os.path.basename(f)); cv2.imwrite(p, (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); return p
def loud(p):
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; import re; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
def run(*a): subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *map(str, a)], check=True)
def main():
    import pilots_video as PV; from scipy.io import wavfile
    SR = 48000; T = FC[-1] / 30; n = int(T * SR); [os.remove(os.path.join(SCR, f)) for f in os.listdir(SCR) if f.startswith('_')]
    bed = PV.music(T + 3); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed = bed / (np.abs(bed).max() + 1e-9) * 0.10; fx = np.zeros(n)
    for f, nm, g, a0, ln in EV:
        x = snd(nm)[int(a0 * SR):int((a0 + ln) * SR)].copy(); k = min(len(x), int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k)
        if a0: k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k)
        s = int(f / 30 * SR); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g * .5
    env = np.convolve(np.abs(fx), np.ones(4800) / 4800, 'same'); bed *= 1 - .55 * np.clip(env / .05, 0, 1)          # music steps back under every sound
    m = bed + fx; fo = int(.12 * SR); m[-fo:] *= np.linspace(1, 0, fo); w = os.path.join(SCR, 'raw.wav'); wavfile.write(w, SR, (np.clip(m, -1, 1) * 32767).astype(np.int16)); mix = os.path.join(SCR, 'mix.wav')
    g = 0.0                                                                         # plain gain + soft limiter, measured until it sits at -14 LUFS
    for _ in range(5): run('-i', w, '-af', f'volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false', '-ar', SR, '-ac', 2, mix); L = loud(mix); g += -14 - L
    print('loudness', L)
    from concurrent.futures import ProcessPoolExecutor; os.makedirs(os.path.join(SCR, 'g'), exist_ok=True); done = os.path.exists(os.path.join(SCR, 'g/0274.png')) and '--sound' in sys.argv
    if not done:
      with ProcessPoolExecutor(4) as ex: list(ex.map(grade, [FR + '/%04d.png' % f for f in range(FC[-1])], chunksize=8))
    for i, nm in list(enumerate(NAMES)) + [(-1, 'garden_test')]:
        a, b = (0, FC[-1]) if i < 0 else (FC[i], FC[i + 1])
        run('-framerate', 30, '-start_number', a, '-i', SCR + '/g/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', mix, '-frames:v', b - a, '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', 16, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

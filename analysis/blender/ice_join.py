#!/usr/bin/env python3
"""Join the ice road hook test (0-4.7 s): frames K from ice_hook.py, untouched voice at one fixed gain + separate music and action sounds.   python ice_join.py [--sound]"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts')); sys.path.insert(0, HERE)
SP = '/tmp/claude-0/s/543218172822/scratchpad'; os.environ.setdefault('GTFR', SP + '/ice_full2')
import wifi_join as J
SR, FR = J.SR, J.FR; SCR = SP + '/ice_join'; OUT = os.path.join(A, 'rio_clips/ice_road/video'); [os.makedirs(d, exist_ok=True) for d in (OUT, SCR + '/g')]
N = 141
# loudest point on this frame: (frame, sound, gain, seconds before, seconds after)
PK = [(9, 'ice/snip', 1.6, .06, .25), (15, 'ice/slap', .95, .05, .22), (26, 'ice/crack', .9, .02, .30), (38, 'ice/crack', 1.0, .02, .30), (52, 'ice/crack', 1.15, .02, .55), (68, 'ice/icebreak', .95, .02, 1.0), (77, 'ice/seat', .75, .05, .30), (83, 'clang', .30, .02, .35), (90, 'ice/icebreak', 1.15, .02, 1.6)]
# start: (frame, sound, gain, start inside the sound, length)
ST = [(0, 'ice/icebreak', .45, .45, .45), (92, 'ice/engine', 1.0, .20, 1.45)]
def pic(f):
    import cv2; cv2.setNumThreads(1); a = cv2.imread('%s/K%04d.png' % (FR, f)).astype(np.float32) / 255; o = cv2.resize(a, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(o, (0, 0), 1.2); o = o + .35 * (o - b)
    cv2.imwrite(SCR + '/g/%04d.png' % f, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def sound():
    import librosa, pilots_video as PV; from scipy.io import wavfile; from scipy.ndimage import uniform_filter1d
    n = int(N / 30 * SR); v, _ = librosa.load(os.path.join(A, 'rio_clips/voice/ice_uk_dialogue.mp3'), sr=SR); vr = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); v = np.pad(v[:n], (0, max(0, n - len(v)))); fx = np.zeros(n)
    def put(x, t, g, nm):
        x = x.copy(); k = min(len(x) // 3, int(.08 * SR)); x[-k:] *= np.linspace(1, 0, k); q = min(len(x) // 6, int(.01 * SR)); x[:q] *= np.linspace(0, 1, q); s = max(0, int(t * SR)); x = x[max(0, -int(t * SR)):]; e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g; w = x[:e - s] * g * vr * 2.6; print('  %-16s %5.2f s  %.1f dB (voice %.1f)' % (nm, t, 20 * np.log10(max(np.sqrt((w[i:i + 4800] ** 2).mean()) for i in range(0, max(1, len(w) - 4800), 2400))), 20 * np.log10(vr)))
    for f, nm, g, b, a in PK: x = J.snd(nm); p = int(np.argmax(np.convolve(np.abs(x), np.ones(960), 'same'))); i = max(0, p - int(b * SR)); put(x[i:p + int(a * SR)], f / 30 - (p - i) / SR, g, nm)
    for f, nm, g, a, l in ST: x = J.snd(nm)[int(a * SR):int((a + l) * SR)]; x = x * (.12 / np.sqrt((x ** 2).mean())); put(x, f / 30, g, nm)
    fx *= vr * 2.6; bed = PV.music((N / 30 + 3) * SR / PV.SR); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed *= vr * 10 ** (-20 / 20) / np.sqrt((bed ** 2).mean()); env = np.convolve(np.abs(fx), np.ones(4800) / 4800, 'same'); bed *= 1 - .6 * np.clip(env / (vr * .3), 0, 1)
    talk_ = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same') > vr * .2; m = v + bed + fx * uniform_filter1d(np.where(talk_, .72, 1.0), 4800); g = 1.; p = SCR + '/mix.wav'
    for _ in range(4): wavfile.write(p, SR, np.stack([m, m], 1).astype(np.float32) * float(g)); L, pk = J.loud(p); g *= 10 ** ((-14 - L) / 20)
    J.run('-i', p, '-af', 'alimiter=limit=0.89:attack=2:release=60:level=false', '-ar', SR, SCR + '/final.wav'); print('final LUFS, peak', J.loud(SCR + '/final.wav'))
def main():
    sound()
    if '--sound' in sys.argv: return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(pic, range(N), chunksize=8))
    J.run('-framerate', 30, '-i', SCR + '/g/%04d.png', '-i', SCR + '/final.wav', '-frames:v', N, '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT + '/ice_hook_test.mp4'); print('ok', OUT)
if __name__ == '__main__': main()

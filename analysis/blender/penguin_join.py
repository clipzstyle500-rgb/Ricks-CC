#!/usr/bin/env python3
"""Join the penguin general video (shots 1-18 so far): live dissolves between takes, untouched voice at one fixed gain + separate music and action sounds.
After penguin_anim.py (A, B) , penguin_zoo.py (C) , penguin_up.py (D) and penguin_bed.py (E), all frames in one folder $GTFR.   python penguin_join.py [--draft] [--sound]"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts')); sys.path.insert(0, HERE)
SP = '/tmp/claude-0/s/543218172822/scratchpad'; os.environ.setdefault('GTFR', SP + '/pen_full')
import wifi_join as J
DR = J.DR; FR = J.FR; SCR = J.SCR; OUT = SCR if DR else os.path.join(A, 'rio_clips/penguin_general/video'); [os.makedirs(d, exist_ok=True) for d in (OUT, SCR + '/g')]
N = 986; FC = [0, 88, 137, 173, 241, 279, 334, 381, 453, 511, 562, 648, 707, 746, 782, 820, 865, 930, 986]; NAMES = ['shot01_one_medal', 'shot02_penguin_gets_his', 'shot03_promoted', 'shot04_penguin_is_real', 'shot05_zoo_slide', 'shot06_kings_guard', 'shot07_years_ago', 'shot08_officer_stares', 'shot09_penguin_line', 'shot10_clean_uniform', 'shot11_tiny_hat', 'shot12_up_the_steps', 'shot13_knight', 'shot14_general', 'shot15_promoted_loud', 'shot16_boots', 'shot17_sad_mirror', 'shot18_plan']; SR = J.SR
TK = [('A', 0, 0), ('B', 236, 247), ('C', 334, 345), ('D', 562, 573), ('E', 820, 831)]                       # take, dissolve start, dissolve end
# loudest point on this frame: (frame, sound, gain, seconds before, seconds after)
PK = [(3, 'penguin/medal_ring', .75, .04, 1.3), (47, 'penguin/medal_ring', .80, .04, 1.2), (112, 'penguin/pin_click', 1.4, .05, .3), (139, 'penguin/boot_stamp', 1.0, .06, .45), (168, 'penguin/wind_hats', 1.1, .20, .85), (195, 'penguin/feather_shake', 1.25, .32, .75),
      (268, 'penguin/splash', 1.15, .10, .85), (300, 'penguin/heels', 1.7, .05, .3), (317, 'penguin/heels', 1.8, .05, .3),
      (352, 'penguin/lick', 1.6, .15, .4), (485, 'penguin/gull_land', 1.3, 1.0, .5), (546, 'penguin/shine', .62, .03, 1.0),
      (582, 'garden/hat_land', 1.2, .05, .4), (601, 'wifi/blanket_pat', .9, .06, .4)] + [(f, 'penguin/carpet_hop', 1.1, .04, .3) for f in (642, 657, 675, 691)] + [(f + 2, 'penguin/medal_land', 1.25, .04, .6) for f in (657, 675, 691)] + [(715, 'penguin/sword_ring', 1.0, .02, .9), (733, 'penguin/sword_ring', 1.0, .02, 1.1),
      (752, 'penguin/cape_fall', 1.2, .22, .35), (763, 'penguin/drum_hit', 1.3, .03, 1.2), (785, 'penguin/boot_stamp', 1.0, .06, .45), (797, 'penguin/wind_hats', .9, .20, .8),
      (963, 'penguin/beak_snap', 1.2, .05, .5)]
# start: (frame, sound, gain, start inside the sound, length)
ST = [(7, 'wifi/cloth', .55, 1.35, .60), (253, 'penguin/belly_slide', 1.0, .0, .72), (277, 'penguin/splash', 1.6, .52, .5), (285, 'zebra/milk_splash', .8, .35, .6), (295, 'penguin/splash', 1.3, .52, .5),
      (302, 'penguin/wet_steps', 1.6, .46, .16), (309, 'penguin/wet_steps', 2.8, .71, .16), (317, 'penguin/wet_steps', 1.6, .46, .16), (324, 'penguin/wet_steps', 2.6, .71, .16), (331, 'penguin/wet_steps', 1.6, .46, .10),
      (342, 'penguin/stone_steps', 2.0, .03, .30), (353, 'penguin/stone_steps', 1.5, .93, .30), (364, 'penguin/stone_steps', 2.0, .03, .30), (375, 'penguin/stone_steps', 1.5, .93, .35),
      (412, 'penguin/ice_drops', 1.0, .93, .25), (430, 'penguin/ice_drops', 1.3, .93, .25), (441, 'penguin/ice_drops', 1.1, .93, .25), (453, 'penguin/ice_drops', 1.3, .93, .25), (486, 'penguin/ice_drops', .9, .93, .25), (496, 'penguin/gull_call', .6, .0, .7), (766, 'wifi/crowd_whoa', .85, .0, .7), (791, 'wifi/doves', 1.7, .35, .95),
      (821, 'penguin/boot_brush', 1.0, .48, 1.16), (852, 'penguin/boot_brush', 1.0, .85, .72), (905, 'penguin/sad_sigh', 1.2, .18, .95), (943, 'penguin/wet_steps', 1.8, .46, .16), (957, 'penguin/wet_steps', 2.6, .71, .16), (970, 'penguin/wet_steps', 1.8, .46, .16), (985, 'penguin/wet_steps', 1.8, .71, .05)]
def pic(f):
    import cv2; cv2.setNumThreads(1); rd = lambda S: cv2.imread('%s/%s%04d.png' % (FR, S, f)).astype(np.float32) / 255; k = max(i for i, t in enumerate(TK) if f >= t[1]); S, x0, x1 = TK[k]; a = rd(S)
    if f < x1: t = (f - x0 + 1) / (x1 - x0 + 1); t = t * t * (3 - 2 * t); a = rd(TK[k - 1][0]) * (1 - t) + a * t
    l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); l[..., 2] += np.interp(l[..., 0], [0, 10, 25, 42, 60, 78, 92, 100], [0, -4, -5, -2, 0.5, 2.5, 1.5, 0]).astype(np.float32); o = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    if not DR: o = cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(o, (0, 0), 1.2); o = o + .35 * (o - b)
    cv2.imwrite(SCR + '/g/%04d.png' % f, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def sound():
    import librosa, pilots_video as PV; from scipy.io import wavfile; from scipy.ndimage import uniform_filter1d
    n = int(N / 30 * SR); v, _ = librosa.load(os.path.join(A, 'rio_clips/voice/penguin_general_dialogue.mp3'), sr=SR); vr = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); v = v[:n].copy(); v = np.pad(v, (0, n - len(v))); k = int(.02 * SR); v[-k:] *= np.linspace(1, 0, k); fx = np.zeros(n)
    def put(x, t, g, nm):
        x = x.copy(); k = min(len(x) // 3, int(.08 * SR)); x[-k:] *= np.linspace(1, 0, k); q = min(len(x) // 6, int(.01 * SR)); x[:q] *= np.linspace(0, 1, q); s = max(0, int(t * SR)); x = x[max(0, -int(t * SR)):]; e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g; w = x[:e - s] * g * vr * 2.6; print('  %-22s %5.2f s  %.1f dB (voice %.1f)' % (nm, t, 20 * np.log10(max(np.sqrt((w[i:i + 4800] ** 2).mean()) for i in range(0, max(1, len(w) - 4800), 2400))), 20 * np.log10(vr)))
    for f, nm, g, b, a in PK: x = J.snd(nm); p = int(np.argmax(np.convolve(np.abs(x), np.ones(960), 'same'))); i = max(0, p - int(b * SR)); put(x[i:p + int(a * SR)], f / 30 - (p - i) / SR, g, nm)
    for f, nm, g, a, l in ST: x = J.snd(nm); put(x[int(a * SR):int((a + l) * SR)], f / 30, g, nm)
    fx *= vr * 2.6; bed = PV.music((N / 30 + 3) * SR / PV.SR); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed *= vr * 10 ** (-20 / 20) / np.sqrt((bed ** 2).mean()); env = np.convolve(np.abs(fx), np.ones(4800) / 4800, 'same'); bed *= 1 - .6 * np.clip(env / (vr * .3), 0, 1)
    talk_ = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same') > vr * .2; m = v + bed + fx * uniform_filter1d(np.where(talk_, .72, 1.0), 4800); g = 1.; p = SCR + '/mix.wav'
    for _ in range(4): wavfile.write(p, SR, np.stack([m, m], 1).astype(np.float32) * float(g)); L, pk = J.loud(p); g *= 10 ** ((-14 - L) / 20)
    J.run('-i', p, '-af', 'alimiter=limit=0.89:attack=2:release=60:level=false', '-ar', SR, SCR + '/final.wav'); print('final LUFS, peak', J.loud(SCR + '/final.wav'))
def main():
    sound()
    if '--sound' in sys.argv: return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(pic, range(N), chunksize=8))
    for i, nm in [(-1, 'penguin_test_33s')] + ([] if DR else list(enumerate(NAMES))):
        a, b = (0, N) if i < 0 else (FC[i], FC[i + 1]); J.run('-framerate', 30, '-start_number', a, '-i', SCR + '/g/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', SCR + '/final.wav', '-frames:v', b - a, '-c:v', 'libx264', "-crf", 19 if i < 0 else 20, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

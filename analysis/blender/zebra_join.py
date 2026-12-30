#!/usr/bin/env python3
"""Join the zebra cows video (shots 1-30, the whole Short): live dissolves between takes, untouched voice at one fixed gain + separate music and action sounds.
After zebra_anim.py (A frames) and zebra_anim2.py (C frames), all in one folder $GTFR.   python zebra_join.py [--draft] [--sound]"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts')); sys.path.insert(0, HERE)
SP = '/tmp/claude-0/s/543218172822/scratchpad'; os.environ.setdefault('GTFR', SP + '/zebra2')
import wifi_join as J
DR = J.DR; FR = J.FR; SCR = J.SCR; OUT = SCR if DR else os.path.join(A, 'rio_clips/zebra_cows/video'); [os.makedirs(d, exist_ok=True) for d in (OUT, SCR + '/g')]
N = 1926; FC = [0, 61, 111, 177, 245, 322, 372, 455, 541, 600, 679, 733, 789, 838, 880, 981, 1052, 1109, 1157, 1224, 1322, 1378, 1442, 1503, 1549, 1643, 1681, 1764, 1801, 1837, 1926]; NAMES = ['shot01_brush', 'shot02_village_laughs', 'shot03_best_cow', 'shot04_into_the_milk', 'shot05_nice_zebras', 'shot06_zoo_truck', 'shot07_flies', 'shot08_cows_run', 'shot09_one_drop', 'shot10_chewing', 'shot11_giant_fan', 'shot12_hat_and_chickens', 'shot13_hundred_frogs', 'shot14_bathtub', 'shot15_nice_zebras_again', 'shot16_night_fence', 'shot17_looking_in_barn', 'shot18_bucket_of_paint', 'shot19_fly_bonk', 'shot20_scientists', 'shot21_sunrise', 'shot22_cow_dog_pyjamas', 'shot23_striped_valley', 'shot24_tug_of_war', 'shot25_counting', 'shot26_eleven', 'shot27_washing', 'shot28_the_last_one', 'shot29_over_the_fence', 'shot30_nice_zebra']; SR = J.SR
TK = [('A', 0, 0), ('C', 367, 378), ('D', 676, 688), ('E', 783, 795), ('F', 874, 886), ('G', 980, 991), ('H', 1146, 1157), ('I', 1322, 1333), ('L', 1498, 1509), ('J', 1540, 1551), ('K', 1678, 1689)]                                                          # take, dissolve start, dissolve end
# loudest point on this frame: (frame, sound, gain, seconds before, seconds after)
PK = [(142, 'zebra/kiss', 1.2, .12, .35), (221, 'zebra/milk_splash', 1.9, .10, 1.3), (234, 'zebra/cup_drop', 1.35, .05, .9), (362, 'zebra/zebra_snort', .65, .12, .55), (205, 'garden/hands_slip', .80, .05, .4),
      (468, 'zebra/cow_kick', .55, .25, .5), (493, 'zebra/cow_kick', .95, .30, .6), (517, 'zebra/cow_land', 1.1, .12, .5), (567, 'zebra/bucket_up', 1.15, .35, .35), (596, 'zebra/one_drop', 1.25, .06, .4),
      (701, 'zebra/lever_clunk', 1.0, .12, .5), (742, 'zebra/dress_flap', 1.0, .20, .9), (756, 'zebra/hat_pop', .9, .10, .8), (800, 'zebra/crate_open', 1.0, .45, .8), (976, 'zebra/one_ribbit', 1.2, .30, .30),
      (997, 'zebra/lantern', .55, .20, .5), (1012, 'zebra/cloth_rip', 1.45, .08, .35), (1023, 'zebra/grass_land', .95, .04, .35), (1098, 'zebra/rummage', 1.1, .06, .40), (1109, 'zebra/gnome', 1.05, .06, .35), (1127, 'zebra/lantern', .55, .20, .6), (1141, 'zebra/paint_drop', 1.1, .06, .35),
      (1197, 'zebra/bonk', 1.5, .06, .6), (1341, 'zebra/one_drop', 1.25, .06, .4), (1427, 'zebra/dress_flap', .9, .20, .7), (1564, 'zebra/cow_pat', 1.71, .04, .25), (1581, 'zebra/cow_pat', 1.71, .04, .25), (1598, 'zebra/cow_pat', 1.90, .04, .25), (1614, 'zebra/cow_pat', 1.90, .04, .25), (1633, 'zebra/cow_pat', 2.18, .04, .25),
      (1792, 'zebra/sponge_drop', 1.6, .05, .5), (1806, 'zebra/zebra_snort', .55, .12, .5)]
# start: (frame, sound, gain, start inside the sound, length)
ST = [(0, 'zebra/wet_brush', .80, .15, 1.35), (40, 'zebra/moo_bell', .42, .45, 1.0), (52, 'zebra/village_laugh', .75, .10, 2.1), (177, 'zebra/lady_laugh', .95, .0, .95), (208, 'gasp', .48, 0, .45), (238, 'zebra/milk_drips', .60, .55, 1.6), (312, 'zebra/old_truck', 1.15, .35, 2.0),
      (366, 'zebra/flies_come', .62, .25, 4.0), (427, 'gasp', .42, 0, .5), (510, 'zebra/cows_run', .85, .90, 1.0), (536, 'zebra/cows_run', .75, .95, .95), (519, 'zebra/rope_wind', 1.60, .30, 1.4), (624, 'zebra/cow_chew', 1.0, .08, 2.2),
      (681, 'zebra/lady_chuckle', .45, 0, 1.1), (704, 'zebra/fan_start', .60, .30, 3.6), (757, 'zebra/hens_fly', 1.1, .40, 1.2), (777, 'zebra/hens_fly', 1.0, .50, .9),
      (808, 'zebra/frogs_hop', 1.2, .25, 2.2), (822, 'zebra/frogs_ribbit', 1.1, .25, 2.1), (845, 'zebra/frogs_bath', 1.4, .30, 1.3), (866, 'zebra/frogs_bath', 1.1, .30, .9),
      (1032, 'zebra/tiptoe', 2.0, .03, .42), (1045, 'zebra/tiptoe', 2.0, .03, .42), (1064, 'zebra/rummage', 4.0, .45, .65), (1086, 'zebra/rummage', 5.5, 1.45, .28), (1113, 'gasp', .5, 0, .45),
      (1149, 'zebra/fly_plane', .9, .75, 1.55), (1236, 'zebra/wet_brush', .75, .15, .9), (1263, 'zebra/pen', 2.2, .15, 1.35), (1287, 'zebra/flies_leave', .9, .85, 1.35), (1320, 'zebra/rooster', .55, .10, 2.3), (1386, 'zebra/moo_bell', .60, .45, 1.0), (1399, 'zebra/dog_shake', 1.2, .35, 1.2), (1443, 'zebra/valley_paint', .95, .50, 2.0),
      (1501, 'zebra/tug', 1.0, .30, 1.5), (1529, 'zebra/moo_bored', .8, .50, 1.1), (1546, 'wifi/grass_steps', 1.0, .10, 2.7), (1650, 'wifi/grumble', .45, .05, .8), (1673, 'gasp', .5, 0, .45), (1683, 'zebra/sponge', 1.0, .85, 2.7), (1764, 'zebra/squeaky', 1.0, .85, .75), (1806, 'zebra/fence_creak', .75, .25, .85), (1866, 'gasp', .50, 0, .45), (1900, 'zebra/carrot', 2.2, .0, .85)]
def pic(f):
    import cv2; cv2.setNumThreads(1); rd = lambda S: cv2.imread('%s/%s%04d.png' % (FR, S, f)).astype(np.float32) / 255; k = max(i for i, t in enumerate(TK) if f >= t[1]); S, x0, x1 = TK[k]; a = rd(S)
    if f < x1: t = (f - x0 + 1) / (x1 - x0 + 1); t = t * t * (3 - 2 * t); a = rd(TK[k - 1][0]) * (1 - t) + a * t
    l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); l[..., 2] += np.interp(l[..., 0], [0, 10, 25, 42, 60, 78, 92, 100], [0, -4, -5, -2, 0.5, 2.5, 1.5, 0]).astype(np.float32); o = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    if not DR: o = cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(o, (0, 0), 1.2); o = o + .35 * (o - b)
    cv2.imwrite(SCR + '/g/%04d.png' % f, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def sound():
    import librosa, pilots_video as PV; from scipy.io import wavfile; from scipy.ndimage import uniform_filter1d
    n = int(N / 30 * SR); v, _ = librosa.load(os.path.join(A, 'rio_clips/voice/zebra_cows_dialogue.mp3'), sr=SR); vr = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); v = v[:n].copy(); v = np.pad(v, (0, n - len(v))); k = int(.02 * SR); v[-k:] *= np.linspace(1, 0, k); fx = np.zeros(n)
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
    for i, nm in [(-1, 'zebra_cows_full')] + ([] if DR else list(enumerate(NAMES))):
        a, b = (0, N) if i < 0 else (FC[i], FC[i + 1]); J.run('-framerate', 30, '-start_number', a, '-i', SCR + '/g/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', SCR + '/final.wav', '-frames:v', b - a, '-c:v', 'libx264', "-crf", 31 if i < 0 else 25, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

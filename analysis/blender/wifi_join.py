#!/usr/bin/env python3
"""Join the Wi-Fi road test (shots 1-32): short dissolves, untouched voice at one fixed gain + separate music and action sounds. After wifi_anim.py.
python wifi_join.py [--draft] [--sound] [--from FRAME = keep the finished pictures before it]   frames from $GTFR"""
import os, sys, re, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE); sys.path.insert(0, os.path.join(A, 'scripts')); sys.path.insert(0, HERE)
DR = '--draft' in sys.argv; SP = '/tmp/claude-0/s/543218172822/scratchpad'; FR = os.environ.get('GTFR', SP + '/wifi'); SCR = FR + '_join'; OUT = SCR if DR else os.path.join(A, 'rio_clips/wifi_road/video'); [os.makedirs(d, exist_ok=True) for d in (OUT, SCR + '/g')]
N = 2010; FC = [0, 63, 158, 250, 316, 379, 453, 540, 564, 592, 642, 701, 761, 796, 887, 960, 1040, 1069, 1134, 1172, 1252, 1314, 1374, 1441, 1485, 1574, 1641, 1686, 1759, 1849, 1915, 1947, 2010]; NAMES = ['shot01_paint', 'shot02_words', 'shot03_cars', 'shot04_laugh', 'shot05_icecream', 'shot06_speaks', 'shot07_first_car', 'shot08_slows', 'shot09_bus', 'shot10_second_bus', 'shot11_race_car', 'shot12_horn', 'shot13_jet_car', 'shot14_monster_truck', 'shot15_on_the_roof', 'shot16_lettuce', 'shot17_watch', 'shot18_floors_it', 'shot19_faster', 'shot20_peek', 'shot21_reads', 'shot22_giant_wheel', 'shot23_turtle', 'shot24_very_slowly', 'shot25_red_sign', 'shot26_happy_queue', 'shot27_never_worked', 'shot28_tiny_bed', 'shot29_all_alone', 'shot30_real_drivers', 'shot31_under_the_fence', 'shot32_his_strawberries']
TK = [('A', 0, 0), ('B', 245, 255), ('C', 443, 453), ('D', 588, 598), ('E', 701, 711), ('F', 756, 766), ('G', 790, 800), ('H', 955, 965), ('I', 1064, 1074), ('J', 1172, 1182), ('K', 1485, 1495), ('L', 1574, 1584), ('M', 1686, 1696), ('N', 1759, 1769), ('O', 1915, 1925)]                       # take, dissolve start, dissolve end
# frame where the LOUDEST point must land, sound, gain, seconds before / after that point that are used
PK = [(9, 'wifi/roller', .55, .25, .30, 1.7), (24, 'wifi/roller', .55, .22, .35, 1.7), (41, 'wifi/roller', .60, .25, .45, 1.7), (58, 'clang', .22, .0, .35, None),
      (178, 'wifi/pass_sport', 1.0, .85, .65, None), (198, 'wifi/pass_old', .9, .55, .45, None), (219, 'wifi/pass_old', .8, .55, .45, None), (183, 'wifi/hat_flap', .75, .10, 1.7, None), (237, 'garden/hat_land', .6, 0, .4, None),
      (350, 'wifi/splat', 1.1, 0, .7, None), (376, 'wifi/cone_drop', .7, .03, .4, None), (501, 'wifi/car_brake', .80, 1.15, .45, None), (587, 'wifi/bus_stop', .62, .30, .75, None), (614, 'wifi/bus_stop', .42, .25, .70, None), (634, 'wifi/pass_sport', .50, .70, .50, None),
      (778, 'wifi/jet_car', .85, .72, .60, None), (812, 'wifi/truck_land', .62, .05, .7, None), (812, 'boom', .48, .05, .8, None),
      (1001, 'wifi/lettuce', .50, .05, .25, None), (1023, 'wifi/lettuce', .50, .05, .25, None), (1145, 'wifi/truck_land', .45, .05, .5, None),
      (1515, 'wifi/pass_sport', .62, .75, .7, None), (1536, 'wifi/jet_car', .60, .5, .5, None), (1556, 'wifi/pass_old', .55, .45, .6, None), (1757, 'wifi/blanket_pat', .55, .12, .7, None), (1957, 'wifi/berry_bite', .62, .12, 1.1, None), (1987, 'wifi/can_drop', .55, .03, 1.2, None)]
# frame where the sound starts, sound, gain, start inside the sound, length
ST = [(250, 'wifi/rich_laugh', .70, .25, 2.45), (326, 'swing', .50, 0, .25), (331, 'gasp', .40, 0, .6), (334, 'wifi/steps', .55, .15, .55), (379, 'wifi/cloth', .55, 1.35, .75), (14, 'wifi/paint_drops', .32, .27, .5), (32, 'wifi/paint_drops', .24, .27, .4), (164, 'wifi/doves', .60, .33, 1.1), (180, 'wifi/crowd_whoa', .42, .1, 1.4)] + [(f, 'step', .28, 0, .22) for f in (75, 84, 93, 102, 111, 120, 129, 138)] + [(190, 'wifi/steps', .35, .15, .9)] + [(491, 'wifi/cloth', .60, 1.35, .60), (594, 'wifi/bus_people', .34, .1, 1.7), (683, 'wifi/grumble', .55, .42, .60), (690, 'wifi/bus_people', .20, .4, .35)] + [(f, 'step', .30, 0, .22) for f in (664, 671, 679)] + [(1104, 'wifi/truck_floor', .85, .05, 2.25), (1042, 'wifi/watch', .45, 0, 1.0), (1147, 'car_rev', .45, .3, .9)] + [(1171, 'wifi/truck_floor', .42, .6, 1.35), (1210, 'wifi/truck_floor', .60, 1.75, 1.7), (1203, 'ding', .22, 0, .7), (1264, 'wifi/cloth', .50, 1.35, .6), (1284, 'wifi/truck_stop', .70, 0, 2.9), (1301, 'creak', .22, 0, .6), (1338, 'wifi/turtle_steps', .60, 0, 3.4), (1445, 'gasp', .28, 0, .5), (1462, 'wifi/turtle_steps', .60, .55, .75), (1510, 'wifi/doves', .50, .33, 1.0), (1516, 'wifi/sign_spin', .55, .35, 1.0), (1538, 'wifi/sign_spin', .60, .35, .8), (1558, 'wifi/sign_spin', .60, .35, 1.4), (1586, 'wifi/truck_floor', .16, .6, 1.4), (1594, 'wifi/bus_people', .40, .1, 1.6), (1666, 'wifi/phone_sad', .45, 0, .45), (1670, 'wifi/phone_sad', .32, 0, .45), (1674, 'wifi/phone_sad', .40, 0, .5), (1736, 'wifi/blanket_pat', 2.2, .28, .95), (1845, 'wifi/cloth', .30, 1.35, .35), (1850, 'wifi/turtle_steps', .55, .55, 2.2), (1916, 'wifi/grass_steps', .55, .05, 1.2), (1971, 'gasp', .42, 0, .7)] + [(703, 'wifi/ratchet', .45, 0, .28), (717, 'wifi/ratchet', .45, .82, .36), (740, 'wifi/big_horn', .95, 0, .60), (742, 'gasp', .30, 0, .5), (827, 'wifi/ladder', .55, .38, .5), (837, 'wifi/ladder', 7.0, .95, .95), (860, 'wifi/ladder', 6.5, .95, .60)] + [(f, 'step', .60, 0, .22) for f in (822, 828, 834, 879, 884)]
SR = 48000
def snd(nm, _c={}):
    if nm not in _c:
        import librosa; y, _ = librosa.load(os.path.join(A, 'rio_clips/sfx', nm + '.mp3'), sr=SR); _c[nm] = y / (np.abs(y).max() + 1e-9)
    return _c[nm]
def pic(f):
    import cv2; cv2.setNumThreads(1); rd = lambda S: cv2.imread('%s/%s%04d.png' % (FR, S, f)).astype(np.float32) / 255
    k = max(i for i, q in enumerate(TK) if f >= q[1]); S, x0, x1 = TK[k]; a = rd(S)
    if f < x1: t = (f - x0 + 1) / (x1 - x0 + 1); t = t * t * (3 - 2 * t); a = rd(TK[k - 1][0]) * (1 - t) + a * t
    l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB); l[..., 2] += np.interp(l[..., 0], [0, 10, 25, 42, 60, 78, 92, 100], [0, -4, -5, -2, 0.5, 2.5, 1.5, 0]).astype(np.float32); o = cv2.cvtColor(l, cv2.COLOR_LAB2BGR)
    if not DR: o = cv2.resize(o, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(o, (0, 0), 1.2); o = o + .35 * (o - b)
    cv2.imwrite(SCR + '/g/%04d.png' % f, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def loud(p): e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
def run(*a): subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', *map(str, a)], check=True)
def sound():
    import librosa, pilots_video as PV; from scipy.io import wavfile
    n = int(N / 30 * SR); v, _ = librosa.load(os.path.join(A, 'rio_clips/voice/wifi_road_dialogue.mp3'), sr=SR); v = np.pad(v, (0, max(0, n - len(v))))[:n].copy(); k = int(.02 * SR); v[-k:] *= np.linspace(1, 0, k); vr = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); fx = np.zeros(n)
    def put(x, t, g):
        x = x.copy(); k = min(len(x) // 3, int(.04 * SR)); x[-k:] *= np.linspace(1, 0, k); q = min(len(x) // 6, int(.01 * SR)); x[:q] *= np.linspace(0, 1, q); s = int(t * SR); x = x[max(0, -s):]; s = max(0, s); e = min(n, s + len(x)); fx[s:e] += x[:e - s] * g
    for f, nm, g, b, a, near in PK:
        x = snd(nm); w = x if near is None else x[int((near - .35) * SR):int((near + .35) * SR)]; o = 0 if near is None else int((near - .35) * SR); p = o + int(np.argmax(np.convolve(np.abs(w), np.ones(960), 'same'))); i = max(0, p - int(b * SR)); put(x[i:p + int(a * SR)], f / 30 - (p - i) / SR, g)
    for f, nm, g, a, l in ST: x = snd(nm); put(x[int(a * SR):int((a + l) * SR)], f / 30, g)
    fx *= vr * 2.6; bed = PV.music((N / 30 + 3) * SR / PV.SR); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; bed *= vr * 10 ** (-20 / 20) / np.sqrt((bed ** 2).mean()); env = np.convolve(np.abs(fx), np.ones(4800) / 4800, 'same'); bed *= 1 - .6 * np.clip(env / (vr * .3), 0, 1)
    talk_ = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same') > vr * .2; m = v + bed + fx * np.where(talk_, .75, 1.0)
    from scipy.ndimage import uniform_filter1d
    m = v + bed + fx * uniform_filter1d(np.where(talk_, .72, 1.0), 4800); g = 1.0; p = SCR + '/mix.wav'
    for _ in range(4): wavfile.write(p, SR, (np.clip(np.stack([m, m], 1) * g, -1, 1) * 32767).astype(np.int16)); L, pk = loud(p); g *= 10 ** ((-14 - L) / 20)
    pkv = np.abs(m * g).max(); print('LUFS %.1f peak %.1f' % (L, pk), 'over', round(float(pkv), 2))
    run('-i', p, '-af', 'alimiter=limit=0.89:attack=2:release=60:level=false', '-ar', SR, SCR + '/final.wav') if pkv <= 1 else (wavfile.write(p, SR, np.stack([m, m], 1).astype(np.float32) * float(g)), run('-i', p, '-af', 'alimiter=limit=0.89:attack=2:release=60:level=false', '-ar', SR, SCR + '/final.wav')); print('final', loud(SCR + '/final.wav'))
def main():
    sound()
    if '--sound' not in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(4) as ex: list(ex.map(pic, range(int(sys.argv[sys.argv.index('--from') + 1]) if '--from' in sys.argv else 0, N), chunksize=8))
    for i, nm in [(-1, 'wifi_full_67s')] + ([] if DR else list(enumerate(NAMES))):
        a, b = (0, N) if i < 0 else (FC[i], FC[i + 1]); run('-framerate', 30, '-start_number', a, '-i', SCR + '/g/%04d.png', '-ss', a / 30, '-t', (b - a) / 30, '-i', SCR + '/final.wav', '-frames:v', b - a, '-c:v', 'libx264', '-crf', 22 if i < 0 else 17, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', f'{OUT}/{nm}.mp4')
    print('ok', OUT)
if __name__ == '__main__': main()

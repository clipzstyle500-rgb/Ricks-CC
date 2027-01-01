#!/usr/bin/env python3
"""Join the whole ice road video 0-46 s: takes K, L, M, N (ice_slow.py), O (ice_wave.py), P (ice_shore.py) + untouched voice + own action sounds.
python ice_join4.py [--sound] [--small DIR_N DIR_O DIR_P]  -> rio_clips/ice_road/video/ice_full_46s.mp4"""
import os, sys, numpy as np
import ice_join as I
from ice_join import *
SP = I.SP; small = '--small' in sys.argv; i = sys.argv.index('--small') if small else 0
DIRS = {'K': SP + '/ice_full2', 'L': SP + '/ice_full_L', 'M': SP + '/ice_M_keep', 'N': sys.argv[i + 1] if small else SP + '/ice_full_N', 'O': sys.argv[i + 2] if small else SP + '/ice_full_O', 'P': sys.argv[i + 3] if small else SP + '/ice_full_P'}
TK = [('K', 0, 141), ('L', 133, 342), ('M', 328, 621), ('N', 613, 815), ('O', 807, 1139), ('P', 1131, 1379)]                    # overlap = live dissolve
I.N = N = 1379; I.SCR = SCR = SP + ('/ice_join4s' if small else '/ice_join4'); [os.makedirs(SCR + '/g', exist_ok=True)]
I.PK = I.PK + [(214, 'ice/slap', 1.3, .05, .25), (272, 'ice/mallet', 1.1, .02, .45), (283, 'ice/mallet', 1.15, .02, .45), (294, 'ice/mallet', 1.25, .02, .6), (318, 'ice/icebreak', .45, .02, .5), (475, 'ice/seat', .7, .05, .3), (480, 'splash', .5, .03, .35), (487, 'ice/seat', .4, .05, .25), (532, 'ice/seat', .55, .05, .3), (541, 'clink', .8, .02, .4), (573, 'ice/big_crack', 3.6, .06, 1.5), (572, 'ice/crack', 1.7, .01, .4), (606, 'step', 1.0, .04, .3)]
I.ST = [(0, 'ice/icebreak', .45, .45, .45), (92, 'ice/engine', 1.0, .20, 1.65), (143, 'ice/skid_ice', .85, .25, .95), (179, 'ice/seal_pop', 1.0, 0., 1.3), (228, 'ice/freeze', .8, .95, 1.0), (292, 'ice/putt', .6, .2, 1.3), (332, 'ice/putt', .42, .1, 3.7), (442, 'ice/putt', .38, .1, 3.5), (549, 'ice/cup_rattle', .7, .25, .75), (606, 'ice/car_go', 1.1, .1, .75)]
I.PK += [(614, 'ice/snow_burst', 1.3, .08, .8), (628, 'step', .9, .03, .25), (690, 'clink', .8, .02, .35), (716, 'ice/gauge_pop', 1.1, .03, .9), (740, 'click', .9, .02, .15), (763, 'ice/slap', 1.3, .05, .25), (789, 'ice/seal_pop', .55, .05, .6), (884, 'splash', .55, .05, .6), (889, 'ice/seat', .5, .05, .25), (896, 'ice/stick_tap', 1.5, .02, .12), (903, 'ice/stick_tap', 1.5, .02, .12), (910, 'ice/stick_tap', 1.5, .02, .12), (1048, 'ice/crack', .8, .02, .3), (1066, 'ice/crack', 1.0, .02, .3), (1086, 'ice/crack', 1.1, .02, .3), (1100, 'ice/crack', 1.2, .02, .3), (1114, 'ice/huge_snap', 2.6, .04, 1.3), (1126, 'clink', .7, .02, .3)]
I.ST += [(626, 'ice/skid_ice', 1.05, .25, .6), (642, 'boots', .55, .2, 1.2), (652, 'ice/putt', .32, .1, 3.6), (760, 'ice/cup_rattle', .6, .25, .8), (822, 'ice/wave_roll', .75, .3, 2.0), (938, 'ice/car_go', 1.0, .1, 1.1), (984, 'ice/wave_roll', .8, .6, 2.6), (1036, 'ice/ice_groan', .5, .1, 1.2), (1074, 'ice/ice_groan', .7, .1, 1.3), (1115, 'ice/icebreak', 1.0, .1, .8)]
I.PK += [(1143, 'ice/car_land', 2.2, .05, 1.1), (1156, 'ice/seal_land', 1.5, .05, .7), (1167, 'ice/slap', .9, .04, .25), (1262, 'ice/gulp', 1.2, .10, .30), (1322, 'ice/big_crack', 2.2, .05, 1.1), (1361, 'ice/cap_land', 1.3, .05, .3), (1364, 'ice/icebreak', 1.5, .03, .6)]
I.ST += [(1153, 'boots', .5, .2, .75), (1313, 'ice/pages', .9, .0, 1.2), (1341, 'ice/run_snow', 1.0, .0, 1.25)]
def rd(S, f):
    import cv2; cv2.setNumThreads(1); a = cv2.imread('%s/%s%04d.png' % (DIRS[S], S, f)).astype(np.float32) / 255; return cv2.resize(a, (360, 640) if small else (1080, 1920), interpolation=cv2.INTER_AREA if small else cv2.INTER_LANCZOS4)
def pic(f):
    import cv2; h = [t for t in TK if t[1] <= f < t[2]]; o = rd(h[0][0], f)
    if len(h) == 2: k = (f - h[1][1] + 1) / (h[0][2] - h[1][1] + 1); k = k * k * (3 - 2 * k); o = o * (1 - k) + rd(h[1][0], f) * k
    if not small: o = o + .35 * (o - cv2.GaussianBlur(o, (0, 0), 1.2))
    return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
def main():
    I.sound()
    if '--sound' in sys.argv: return
    # frames go straight into the encoder: no big temporary pictures on the disk
    import subprocess; from multiprocessing import Pool
    out = SCR + '/small.mp4' if small else OUT + '/ice_full_46s.mp4'; sz = '360x640' if small else '1080x1920'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', sz, '-r', '30', '-i', '-', '-i', SCR + '/final.wav', '-frames:v', str(N), '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    with Pool(2) as po:
        for b in po.imap(pic, range(N), chunksize=4): p.stdin.write(b)
    p.stdin.close(); p.wait(); print('ok', out, p.returncode)
if __name__ == '__main__': main()

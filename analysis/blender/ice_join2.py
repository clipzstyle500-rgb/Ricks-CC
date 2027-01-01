#!/usr/bin/env python3
"""Join the ice road video 0-20.7 s: takes K (ice_hook.py), L (ice_sea.py), M (ice_drive.py) + untouched voice + own action sounds.
python ice_join2.py [--sound] [--small DIR_L DIR_M]  -> rio_clips/ice_road/video/ice_part1_20s.mp4"""
import os, sys, numpy as np
import ice_join as I
from ice_join import *
SP = I.SP; small = '--small' in sys.argv; i = sys.argv.index('--small') if small else 0
DIRS = {'K': SP + '/ice_full2', 'L': sys.argv[i + 1] if small else SP + '/ice_full_L', 'M': sys.argv[i + 2] if small else SP + '/ice_M_keep'}
TK = [('K', 0, 141), ('L', 133, 342), ('M', 328, 621)]                    # overlap = live dissolve
I.N = N = 621; I.SCR = SCR = SP + ('/ice_join2s' if small else '/ice_join2'); [os.makedirs(SCR + '/g', exist_ok=True)]
I.PK = I.PK + [(214, 'ice/slap', 1.3, .05, .25), (272, 'ice/mallet', 1.1, .02, .45), (283, 'ice/mallet', 1.15, .02, .45), (294, 'ice/mallet', 1.25, .02, .6), (318, 'ice/icebreak', .45, .02, .5), (475, 'ice/seat', .7, .05, .3), (480, 'splash', .5, .03, .35), (487, 'ice/seat', .4, .05, .25), (532, 'ice/seat', .55, .05, .3), (541, 'clink', .8, .02, .4), (573, 'ice/big_crack', 3.6, .06, 1.5), (572, 'ice/crack', 1.7, .01, .4), (606, 'step', 1.0, .04, .3)]
I.ST = [(0, 'ice/icebreak', .45, .45, .45), (92, 'ice/engine', 1.0, .20, 1.65), (143, 'ice/skid_ice', .85, .25, .95), (179, 'ice/seal_pop', 1.0, 0., 1.3), (228, 'ice/freeze', .8, .95, 1.0), (292, 'ice/putt', .6, .2, 1.3), (332, 'ice/putt', .42, .1, 3.7), (442, 'ice/putt', .38, .1, 3.5), (549, 'ice/cup_rattle', .7, .25, .75), (606, 'ice/car_go', 1.1, .1, .75)]
def rd(S, f):
    import cv2; cv2.setNumThreads(1); a = cv2.imread('%s/%s%04d.png' % (DIRS[S], S, f)).astype(np.float32) / 255; return cv2.resize(a, (360, 640) if small else (1080, 1920), interpolation=cv2.INTER_AREA if small else cv2.INTER_LANCZOS4)
def pic(f):
    import cv2; h = [t for t in TK if t[1] <= f < t[2]]; o = rd(h[0][0], f)
    if len(h) == 2: k = (f - h[1][1] + 1) / (h[0][2] - h[1][1] + 1); k = k * k * (3 - 2 * k); o = o * (1 - k) + rd(h[1][0], f) * k
    if not small: o = o + .35 * (o - cv2.GaussianBlur(o, (0, 0), 1.2))
    cv2.imwrite(SCR + '/g/%04d.png' % f, (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
def main():
    I.sound()
    if '--sound' in sys.argv: return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(pic, range(N), chunksize=8))
    out = SCR + '/small.mp4' if small else OUT + '/ice_part1_20s.mp4'
    I.J.run('-framerate', 30, '-i', SCR + '/g/%04d.png', '-i', SCR + '/final.wav', '-frames:v', N, '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out); print('ok', out)
if __name__ == '__main__': main()

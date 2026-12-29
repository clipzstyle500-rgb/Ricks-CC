"""Bugatti v3 look test (after 'still bad': camera too far, toy background, character look, story):
real textures + Ricks close-low framing + new body proportions. python bugatti_v3_still.py SHOT OUT.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bugatti_set as BS, bugatti_real as BR
from bugatti_set import CAR, camera, render, postgrade, bloom


def setup(tod='day'):
    sc, M = BS.hero(tod); BR.realify(M, tod); return sc


def s_girl():        # Ricks ref 9.5 s: owner big in frame, camera chest-high a little low, car at the frame edge, villa behind
    sc = setup(); P = (-1.9, -8.8, 0.0)
    cam = (P[0] + 0.35, P[1] - 1.3, 1.1); tgt = (P[0], P[1], 1.25)
    BS.actor('girl', P, cam, h=1.75, eyes='open', mouth='open', brow=0.04, arm_r=(35, 0.6), hold='phone', arm_l=(-100, 0.6))
    camera(sc, cam, tgt, 22, focus=(P[0], P[1], 1.4), fstop=2.8); return sc


def s_thief():       # Ricks ref 95 s: thief grinning by the car, low camera, car big on one side
    sc = setup(); P = (1.75, -11.4, 0.0)
    cam = (P[0] - 0.55, P[1] - 1.2, 0.95); tgt = (P[0] - 0.1, P[1], 1.38)
    BS.actor('thief', P, cam, h=1.75, eyes='happy', mouth='grin', arm_l=(60, 0.6), hold='thumb')
    camera(sc, cam, tgt, 22, focus=(P[0], P[1], 1.4), fstop=2.8); return sc


def s_wide():
    sc = setup(); camera(sc, (0.0, -19.6, 1.5), (0.0, -3.0, 3.4), 24); return sc


if __name__ == '__main__':
    shot, out = sys.argv[1], sys.argv[2]
    sc = dict(girl=s_girl, thief=s_thief, wide=s_wide)[shot]()
    render(sc, out, (540, 960), 32, -0.6); postgrade(out); bloom(out); print('done', out)

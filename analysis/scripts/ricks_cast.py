"""Ricks-style cast (2026-12-25, user: "build ricks clips every character"): our own characters drawn the way the 14 hits draw people
(checked on 84 frames): white ball head with soft light tint, small black oval eyes (often half-lidded), thick short brows,
natural hair as a smooth cap with a fringe (brown / black / grey / ginger) or a hat, one bold colour top with simple details,
thin black limbs with ball hands. No main character. Not a copy of any one hit character.
Usage: python ricks_cast.py  -> rio_clips/characters/ricks_cast_front_34.png, ricks_cast_expressions.png
"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import milo_3d_sets as S, milo_animation as ma, rio_face_kit as FK

ma.RICKS_EYES = True; ma.EYE_K = 0.82; S.LILAC_K = 0.55
OUT = FK.OUT
BROWN, BLACK, GREY, GINGER, DARKB = (112, 72, 44), (42, 34, 32), (176, 176, 172), (214, 118, 52), (70, 46, 34)
CAST = [
    ('Office guy', dict(name='rc_office', main=(40, 140, 140), sec=(244, 244, 240), tie=(150, 40, 46), trousers=(52, 56, 66), detail='tie', hat='sidepart', hair_col=BROWN)),
    ('Worker', dict(name='rc_worker', main=(214, 160, 52), sec=(236, 230, 214), tie=(110, 40, 40), trousers=(70, 64, 60), detail='jacket', hat='flatcap', hat_col=(70, 92, 122), hair_col=DARKB)),
    ('Woman', dict(name='rc_woman', main=(120, 70, 150), sec=(244, 240, 236), bottom=(40, 52, 90), detail='plaintop', hat='capbun', hair=(52, 36, 30), accent=(214, 166, 60))),
    ('Grandpa', dict(name='rc_grandpa', main=(110, 130, 96), sec=(236, 230, 214), trousers=(80, 72, 64), detail='pullover', hat='sidepart', hair_col=GREY, glasses='round')),
    ('Kid', dict(name='rc_kid', main=(226, 120, 50), sec=(250, 240, 220), trousers=(60, 80, 130), detail='stripes', hat='curly', hair_col=GINGER)),
    ('Cowboy', dict(name='rc_cowboy', main=(200, 58, 52), sec=(236, 230, 214), yoke=(244, 236, 214), trousers=(52, 48, 58), detail='cowboy', hat='cowboyhat', hat_col=(40, 36, 48), band=(214, 172, 70), hair_col=BLACK)),
    ('Cop', dict(name='rc_cop', main=(30, 48, 96), sec=(200, 210, 230), tie=(20, 24, 40), trousers=(26, 32, 58), detail='jacket', hat='h_cap', hat_col=(24, 34, 70), hair_col=BLACK)),
    ('Young guy', dict(name='rc_young', main=(70, 104, 160), sec=(236, 232, 220), trousers=(40, 40, 46), detail='hoodie', hat='messy', hair_col=BLACK)),
]


def main():
    W, H = len(CAST) * 280, 2 * 600; out = Image.new('RGB', (W, H), (226, 216, 202))
    for i, (n, c) in enumerate(CAST):
        for r, pose in enumerate((dict(eyes='half', mouth='line'), dict(eyes='look_r', mouth='smirk', slide=0.16, tilt=-6.0))):
            im = FK.body(c, **pose); im.thumbnail((262, 570)); out.paste(im, (i * 280 + (280 - im.width) // 2, r * 600 + 585 - im.height), im)
    p1 = os.path.join(OUT, 'ricks_cast_front_34.png'); out.save(p1)
    tw = 190; rows = []
    for n, c in CAST:
        row = []
        for _, pose in FK.EXPR:
            L = FK.head(pose, D=300, c=c); L = L.crop(L.getbbox()); L.thumbnail((tw, tw)); row.append(L)
        rows.append(row)
    out = Image.new('RGB', (6 * (tw + 14) + 14, len(rows) * (tw + 14) + 14), (232, 226, 216))
    for r, row in enumerate(rows):
        for k, L in enumerate(row): out.paste(L, (14 + k * (tw + 14) + (tw - L.width) // 2, 14 + r * (tw + 14) + (tw - L.height)), L)
    p2 = os.path.join(OUT, 'ricks_cast_expressions.png'); out.save(p2); return p1, p2


if __name__ == '__main__':
    print(main())

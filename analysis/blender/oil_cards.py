"""Flat 2D character cards (PNG, transparent) for the oil-bag lifeboat Short, drawn with the same Rio kit as the main chat.
    python oil_cards.py  -> analysis/blender/oil/*.png"""
import os, sys, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from PIL import ImageDraw; ImageDraw.ImageDraw.text = lambda *a, **k: None
import milo_3d_sets as S, wardrobe as wd
OUT = os.path.join(HERE, 'oil'); os.makedirs(OUT, exist_ok=True)
GREEN = (96, 168, 92)
C = {
 'Lifeboat': dict(main=(252, 210, 48), sec=(226, 178, 40), trousers=(52, 60, 84), detail='plain', hat='h_felt', hat_col=(252, 210, 48), ball=(214, 170, 36), hat_sx=1.25, hat_sy=1.0, hat_bot=0.2, hair_col=GREEN),
 'Rower':    dict(main=(40, 132, 150), sec=(30, 104, 120), trousers=(40, 44, 60), detail='plain', hat='beanie', hat_col=(36, 52, 96)),
 'Rower2':   dict(main=(232, 222, 196), sec=(200, 188, 160), trousers=(50, 56, 72), detail='stripes', hat='flatcap', hat_col=(70, 60, 52)),
 'Skipper':  dict(main=(30, 40, 78), sec=(230, 226, 214), trousers=(30, 34, 48), detail='pilot', stripes=2, hat='pilotcap', hat_col=(30, 40, 78)),
 'Yacht':    dict(main=(244, 244, 238), sec=(170, 200, 230), tie=(30, 50, 100), trousers=(240, 240, 234), detail='pilot', stripes=3, hat='pilotcap', hat_col=(244, 244, 238)),
 'Fisher1':  dict(main=(170, 70, 50), sec=(230, 220, 200), trousers=(60, 60, 70), detail='plaid', hat='beanie', hat_col=(60, 80, 120)),
 'Fisher2':  dict(main=(60, 110, 90), sec=(220, 220, 210), trousers=(70, 60, 50), detail='overalls', hat='flatcap', hat_col=(90, 80, 70)),
 'Fisher3':  dict(main=(90, 90, 110), sec=(240, 240, 236), trousers=(50, 50, 60), detail='stripes', hat='beanie', hat_col=(170, 60, 50)),
}
for n, c in C.items():
    c = dict(c, name=n, story='oil lifeboat'); wd.COSTUMES.append(c); S.COST[n] = c

CARDS = {
 'rio_calm':     ('Lifeboat', dict(eyes='half', mouth='line', arm_l=(-110, 0.75), arm_r=(-70, 0.75))),
 'rio_tie':      ('Lifeboat', dict(eyes='half', mouth='line', look=0.4, arm_l=(-150, 0.8), arm_r=(-25, 0.85))),
 'rio_knife':    ('Lifeboat', dict(eyes='half', mouth='line', arm_r=(30, 0.85), arm_l=(-120, 0.75))),
 'rio_pull':     ('Lifeboat', dict(eyes='open', mouth='smile', arm_r=(-10, 0.9), arm_l=(-165, 0.85))),
 'rio_ear':      ('Lifeboat', dict(eyes='open', mouth='line', look=-0.5, slide=-0.1, arm_r=(150, 0.6), arm_l=(-110, 0.75))),
 'rio_spoon':    ('Lifeboat', dict(eyes='half', mouth='line', look=0.3, arm_r=(-10, 0.9), arm_l=(-110, 0.75))),
 'rio_point':    ('Lifeboat', dict(eyes='half', mouth='smirk', arm_r=(20, 0.85), arm_l=(-110, 0.75))),
 'skipper_shout':('Skipper',  dict(eyes='wide', mouth='big', brow=0.12, arm_r=(10, 0.9), arm_l=(-130, 0.7))),
 'rower_row':    ('Rower',    dict(eyes='half', mouth='line', arm_l=(-165, 0.8), arm_r=(-15, 0.8))),
 'rower_row2':   ('Rower2',    dict(eyes='open', mouth='flat', arm_l=(-155, 0.8), arm_r=(-25, 0.8))),
 'rower_scared': ('Rower2',    dict(eyes='wide', mouth='O', arm_l=(160, 0.8), arm_r=(20, 0.8))),
 'rower_cheer':  ('Rower',    dict(eyes='happy', mouth='grin', arm_l=(150, 0.8), arm_r=(30, 0.8))),
 'yacht_laugh':  ('Yacht',    dict(eyes='half', mouth='grin', brows='one_up', arm_r=(40, 0.85), arm_l=(-110, 0.75))),
 'yacht_wave':   ('Yacht',    dict(eyes='wide', mouth='O', brow=0.1, arm_l=(160, 0.8), arm_r=(120, 0.7))),
 'yacht_ask':    ('Yacht',    dict(eyes='open', mouth='small', brow=0.08, arm_l=(-145, 0.8), arm_r=(-35, 0.8))),
 'fisher1':      ('Fisher1',  dict(eyes='wide', mouth='O', arm_l=(150, 0.8), arm_r=(30, 0.8))),
 'fisher2':      ('Fisher2',  dict(eyes='wide', mouth='O', arm_l=(160, 0.8), arm_r=(10, 0.8))),
 'fisher3':      ('Fisher3',  dict(eyes='wide', mouth='teeth', arm_l=(140, 0.8), arm_r=(40, 0.8))),
}


def save(tex, path):
    pm = tex.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255
    rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
    Image.fromarray(np.concatenate([rgb, pm[..., 3:4]], 2).clip(0, 255).astype(np.uint8)).save(path)


if __name__ == '__main__':
    for name, (cost, pose) in CARDS.items():
        t, anc = S.milo_sprite(S.COST[cost], **pose); save(t, os.path.join(OUT, name + '.png')); print(name, t.w, t.h)
    ims = [Image.open(os.path.join(OUT, n + '.png')) for n in CARDS]
    h = 500; ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
    sheet = Image.new('RGB', (sum(i.width for i in ims), h), (200, 205, 215)); x = 0
    for i in ims: sheet.paste(i, (x, 0), i); x += i.width
    sheet.save(os.path.join(OUT, 'cards_sheet.jpg'))

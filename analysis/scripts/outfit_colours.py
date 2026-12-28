#!/usr/bin/env python3
"""Milo with the tall-dome head (shape 6) in 6 outfit colours.
Stand-out score = % of the 380 hit shots where the colour is clearly different (Lab dE > 30) from all 3 main colours of the shot.
    python outfit_colours.py OUTDIR -> outfit_colours.png"""
import os, sys, numpy as np, pandas as pd, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck, head_shapes as hs
K = ck.K; FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
DOME = hs.SHAPES[5][3]

OUTFITS = [  # name, main colour, darker detail colour, note
    ('A. Teal', (46, 150, 140), (30, 108, 100), 'fresh, calm; used by 2 hit leads'),
    ('B. Red', (205, 58, 58), (150, 36, 40), 'the most used lead colour in the hits (3/14)'),
    ('C. Mustard', (222, 168, 48), (170, 122, 28), 'warm and friendly; only 1 hit lead'),
    ('D. Sky blue', (104, 168, 222), (66, 120, 176), 'soft and clean; reads as "nice guy"'),
    ('E. Green', (88, 166, 84), (58, 120, 56), 'almost never used in the hits = your own colour'),
    ('F. White + red tie', (240, 240, 236), (205, 58, 58), 'smart "explainer" look, like the scientist'),
]


def lab(rgb):
    return cv2.cvtColor(np.uint8([[rgb]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float) * [100 / 255, 1, 1] - [0, 128, 128]


def standout(rgb, shots):
    c = lab(rgb); ok = 0
    for hexes in shots:
        cols = [lab(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))) for h in hexes.split()]
        ok += min(np.linalg.norm(c - x) for x in cols) > 30
    return 100 * ok / len(shots)


def render(out):
    shots = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'per_shot_from_frames.csv')).main_colours.dropna().tolist()
    W, H = 2400, 1500; im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((40, 24), 'Milo (tall dome head): pick an outfit colour', font=f(50), fill=K)
    d.text((40, 90), 'Stand-out = % of the 380 hit shots where this colour is clearly different from the scene colours', font=f(26), fill=K)
    res = []
    for i, (name, c, cd, note) in enumerate(OUTFITS):
        x = 210 + i * 395; Fy = 1000
        bg = [(120, 170, 220), (60, 50, 90), (236, 190, 120)]          # day sky / night / warm interior strips
        for k, b in enumerate(bg): d.rectangle([x - 180, 180 + k * 300, x + 180, 180 + (k + 1) * 300], fill=b)
        spec = dict(ck.LEAD, top=c, top_dark=cd, head_shape=DOME)
        ck.character(d, x, Fy, 190, spec=spec, expr='deadpan')
        if name.startswith('F'):                                       # tie instead of the pocket
            hb = Fy - 190 * 0.9 - 190 * 0.95
            d.polygon([(x - 14, hb + 10), (x + 14, hb + 10), (x + 20, hb + 120), (x, hb + 150), (x - 20, hb + 120)], fill=cd, outline=K)
        sc = standout(c, shots); res.append((name, sc))
        d.text((x - 175, 1110), name, font=f(38), fill=(200, 40, 60))
        d.text((x - 175, 1165), f'stand-out {sc:.0f}%', font=f(30), fill=K)
        words, line, y = note.split(), '', 1215
        for w_ in words:
            if d.textlength(line + w_, font=f(24)) > 350: d.text((x - 175, y), line, font=f(24), fill=K); line, y = '', y + 30
            line += w_ + ' '
        d.text((x - 175, y), line, font=f(24), fill=K)
    im.save(os.path.join(out, 'outfit_colours.png')); print(res)


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else '.')

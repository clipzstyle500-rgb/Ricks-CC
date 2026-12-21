#!/usr/bin/env python3
"""6 head SHAPES for Milo (same face, same body, no hat), with a black silhouette to judge phone readability.
    python head_shapes.py OUTDIR  -> head_shapes.png
Shape = smooth outline: width can differ top vs bottom, height top vs bottom, n = squareness (2 = oval, 4 = rounded square)."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck
K = ck.K; FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'

SHAPES = [  # letter, name, note, (top half-width, bottom half-width, top height, bottom height, n) in head widths D
    ('1', 'Round', 'the hits\' shape: a circle', (0.5, 0.5, 0.5, 0.5, 2)),
    ('2', 'Egg', 'taller, narrow top: looks younger, smarter', (0.4, 0.47, 0.62, 0.5, 2)),
    ('3', 'Wide bean', 'wider than tall: funny, chubby, friendly', (0.62, 0.62, 0.42, 0.44, 2.2)),
    ('4', 'Pear', 'narrow top, big cheeks: goofy, lovable', (0.38, 0.6, 0.48, 0.5, 2.2)),
    ('5', 'Rounded square', 'boxy with soft corners: solid, unique, toy-like', (0.5, 0.5, 0.47, 0.47, 4)),
    ('6', 'Tall dome', 'tall bullet with a flat jaw: odd, very recognisable', (0.42, 0.46, 0.72, 0.42, 3)),
]


def outline(X, cy, D, p):
    tw, bw, th, bh, n = p; pts = []
    for a in range(0, 360, 3):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        rx = (tw + (bw - tw) * (1 + s) / 2) * D; ry = (th if s < 0 else bh) * D
        pts.append((X + rx * math.copysign(abs(c) ** (2 / n), c), cy + ry * math.copysign(abs(s) ** (2 / n), s)))
    return pts


def draw_head(d, X, cy, D, p, fill=ck.HEAD, face=True, expr='deadpan'):
    ol = max(3, int(D * ck.OUTLINE)); pts = outline(X, cy, D, p)
    d.polygon(pts, fill=fill); d.line(pts + [pts[0]], fill=K, width=ol, joint='curve')
    if face: ck.face(d, X, cy + D * 0.03, D * 0.95, expr)


BG = (238, 235, 228)


def render(out):
    W, H = 2400, 1600; im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((40, 24), 'Pick a head SHAPE for Milo (same face, same body)', font=f(50), fill=K)
    for i, (num, name, note, p) in enumerate(SHAPES):
        x0 = 60 + (i % 3) * 790; y0 = 130 + (i // 3) * 730
        d.rounded_rectangle([x0, y0, x0 + 740, y0 + 690], 28, fill=(226, 232, 238))
        draw_head(d, x0 + 230, y0 + 280, 300, p)                              # big face
        draw_head(d, x0 + 560, y0 + 200, 110, p, fill=K, face=False)          # silhouette (phone size)
        d.text((x0 + 500, y0 + 290), 'silhouette', font=f(22), fill=K)
        draw_head(d, x0 + 560, y0 + 420, 60, p)                               # tiny, as in a wide shot
        d.text((x0 + 500, y0 + 470), 'wide shot', font=f(22), fill=K)
        d.text((x0 + 30, y0 + 560), f'{num}. {name}', font=f(42), fill=(200, 40, 60))
        d.text((x0 + 30, y0 + 618), note, font=f(26), fill=K)
    im.save(os.path.join(out, 'head_shapes.png'))


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else '.'); print('ok')

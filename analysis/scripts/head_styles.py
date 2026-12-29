#!/usr/bin/env python3
"""6 head designs for Milo on the same measured body, to pick from.
    python head_styles.py OUTDIR   -> head_styles.png (+ one big face crop per style)
A = closest to the hits' base head; B-F change the head so the character looks more like its own brand."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character_kit as ck

K = ck.K
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'


def _hat_bucket(d, X, hy, rx, ry, ol, c, cd):
    d.chord([X - rx * 0.92, hy - ry * 1.25, X + rx * 0.92, hy - ry * 0.05], 180, 360, fill=c, outline=K, width=ol)
    d.polygon([(X - rx * 1.22, hy - ry * 0.42), (X + rx * 1.22, hy - ry * 0.42), (X + rx * 0.94, hy - ry * 0.64), (X - rx * 0.94, hy - ry * 0.64)], fill=cd, outline=K)
    d.line([(X - rx * 1.22, hy - ry * 0.42), (X + rx * 1.22, hy - ry * 0.42)], fill=K, width=ol)


def _eyes_big(d, X, ey, D, ol, gap=0.16, size=0.2, look=(0.02, 0.01)):
    for s in (-1, 1):
        ex = X + s * D * gap; r = D * size / 2
        d.ellipse([ex - r, ey - r * 1.1, ex + r, ey + r * 1.1], fill=(255, 255, 255), outline=K, width=max(3, ol // 2 + 1))
        pr = r * 0.55; px, py = ex + look[0] * D, ey + look[1] * D
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(30, 24, 30))
        hr = pr * 0.35; d.ellipse([px - pr * 0.35 - hr, py - pr * 0.4 - hr, px - pr * 0.35 + hr, py - pr * 0.4 + hr], fill=(255, 255, 255))


def head(d, X, hy, D, spec, expr):
    st = spec['head_style']; ol = max(3, int(D * 0.05)); r = D / 2
    skin = st.get('skin', ck.HEAD); rx, ry = r * st.get('w', 1.0), r * st.get('h', 1.0)
    if st.get('ears'):
        for s in (-1, 1):
            d.ellipse([X + s * rx - D * 0.08, hy - D * 0.06, X + s * rx + D * 0.08, hy + D * 0.12], fill=skin, outline=K, width=ol)
    d.ellipse([X - rx, hy - ry, X + rx, hy + ry], fill=skin, outline=K, width=ol)
    if st.get('quiff'):                                       # hair cap + a big curled swoosh (the logo shape)
        hc = st['quiff']
        d.chord([X - rx, hy - ry, X + rx, hy + ry * 0.1], 180, 360, fill=hc, outline=K, width=ol)
        cx0, cy0, R = X + rx * 0.15, hy - ry * 0.95, D * 0.3
        outer = [(cx0 + R * math.cos(math.radians(t)), cy0 + R * 0.95 * math.sin(math.radians(t))) for t in range(160, 400, 8)]
        inner = [(cx0 + D * 0.08 + R * 0.55 * math.cos(math.radians(t)), cy0 + D * 0.06 + R * 0.5 * math.sin(math.radians(t))) for t in range(390, 170, -8)]
        pts = [(X - rx * 0.55, hy - ry * 0.55)] + outer + inner
        d.polygon(pts, fill=hc); d.line(pts + [pts[0]], fill=K, width=ol, joint='curve')
        d.arc([X - rx * 0.7, hy - ry * 0.9, X + rx * 0.2, hy - ry * 0.1], 200, 300, fill=ck._dk(hc, 0.65), width=max(2, ol // 2))
    ey = hy + ry * 0.02
    eyes = st.get('eyes', 'lid')
    if eyes == 'lid':
        ck.face(d, X, hy, D, expr)
    else:
        if eyes == 'big': _eyes_big(d, X, ey, D, ol)
        if eyes == 'dot':
            for s in (-1, 1):
                ex = X + s * D * 0.15; d.ellipse([ex - D * 0.045, ey - D * 0.06, ex + D * 0.045, ey + D * 0.06], fill=(30, 24, 30))
        for s in (-1, 1):                                     # brows
            ex = X + s * D * 0.16; by = ey - D * (0.2 if eyes == 'big' else 0.15)
            d.line([(ex - D * 0.08, by + s * D * 0.0), (ex + D * 0.08, by - D * 0.01)], fill=K, width=max(4, int(D * 0.045)))
        my = hy + ry * 0.5
        d.arc([X - D * 0.09, my - D * 0.08, X + D * 0.09, my + D * 0.04], 20, 160, fill=K, width=max(3, ol // 2 + 1))
    if st.get('nose'):
        d.ellipse([X - D * 0.04, ey + D * 0.08, X + D * 0.04, ey + D * 0.14], fill=ck._dk(skin, 0.85), outline=K, width=max(2, ol // 3))
    if st.get('freckles'):
        for s in (-1, 1):
            for dx, dy in ((0.0, 0.0), (0.05, 0.02), (0.025, 0.05)):
                x, y = X + s * D * (0.22 + dx), ey + D * (0.12 + dy); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(196, 120, 80))
    if st.get('cheeks'):
        for s in (-1, 1):
            d.ellipse([X + s * D * 0.27 - D * 0.06, ey + D * 0.09, X + s * D * 0.27 + D * 0.06, ey + D * 0.15], fill=(246, 170, 160))
    if st.get('glasses'):
        for s in (-1, 1):
            ex = X + s * D * 0.16; g = D * 0.13
            d.ellipse([ex - g, ey - g, ex + g, ey + g], outline=K, width=max(4, int(D * 0.035)))
        d.line([(X - D * 0.03, ey), (X + D * 0.03, ey)], fill=K, width=max(4, int(D * 0.03)))
    if st.get('plaster'):
        x, y = X + D * 0.28, ey + D * 0.17
        d.rounded_rectangle([x - D * 0.08, y - D * 0.03, x + D * 0.08, y + D * 0.03], D * 0.02, fill=(236, 196, 150), outline=K, width=max(2, ol // 3))
    hat = st.get('hat')
    if hat == 'bucket': _hat_bucket(d, X, hy, rx, ry, ol, spec['hat'], spec['hat_dark'])
    if hat == 'beanie':
        c = st['hat_colour']; d.chord([X - rx * 1.0, hy - ry * 1.15, X + rx * 1.0, hy + ry * 0.05], 180, 360, fill=c, outline=K, width=ol)
        d.rounded_rectangle([X - rx * 1.02, hy - ry * 0.58, X + rx * 1.02, hy - ry * 0.32], D * 0.05, fill=ck._dk(c, 0.82), outline=K, width=ol)
        d.ellipse([X - D * 0.1, hy - ry * 1.3 - D * 0.08, X + D * 0.1, hy - ry * 1.3 + D * 0.12], fill=(250, 246, 236), outline=K, width=ol)
    if hat == 'cap_back':
        c = st['hat_colour']; d.chord([X - rx * 0.98, hy - ry * 1.12, X + rx * 0.98, hy + ry * 0.05], 180, 360, fill=c, outline=K, width=ol)
        d.polygon([(X - rx * 0.6, hy - ry * 0.55), (X - rx * 1.45, hy - ry * 0.75), (X - rx * 1.4, hy - ry * 0.45), (X - rx * 0.6, hy - ry * 0.4)], fill=ck._dk(c, 0.8), outline=K)
        d.line([(X - rx * 0.6, hy - ry * 0.55), (X - rx * 1.45, hy - ry * 0.75), (X - rx * 1.4, hy - ry * 0.45), (X - rx * 0.6, hy - ry * 0.4)], fill=K, width=ol)


STYLES = [
    ('A', 'Classic', 'Closest to the hits: white round head, sleepy half-lid eyes, bucket hat', dict(hat='bucket')),
    ('B', 'Big eyes', 'Egg head, warm skin, big shiny eyes, tiny nose: more cute and expressive', dict(w=0.94, h=1.08, skin=(255, 236, 214), eyes='big', nose=True, hat='bucket')),
    ('C', 'Hair quiff', 'No hat: a big orange swoosh of hair is the logo shape; ears; dot eyes', dict(quiff=(214, 110, 52), ears=True, eyes='dot', cheeks=True)),
    ('D', 'Glasses', 'Round glasses + freckles: the "clever one" look; bucket hat', dict(eyes='dot', glasses=True, freckles=True, hat='bucket')),
    ('E', 'Beanie', 'Wide head, warm skin, ears, pompom beanie, sleepy eyes: cosy and odd', dict(w=1.12, h=0.95, skin=(250, 222, 190), ears=True, nose=True, hat='beanie', hat_colour=(52, 120, 108))),
    ('F', 'Backwards cap', 'White head, backwards cap, plaster on the cheek: cheeky troublemaker', dict(eyes='big', plaster=True, hat='cap_back', hat_colour=(200, 50, 50))),
]


def render(out):
    os.makedirs(out, exist_ok=True)
    W, H = 2400, 1780
    im = Image.new('RGB', (W, H), (238, 235, 228)); d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n)
    d.text((40, 24), 'Pick a head style for Milo (same measured body)', font=f(50), fill=K)
    for i, (letter, name, why, st) in enumerate(STYLES):
        cx = 200 + (i % 3) * 790; top = 150 + (i // 3) * 820
        spec = dict(ck.LEAD, head_style=st)
        ck.character(d, cx, top + 600, 165, spec=spec, expr='deadpan')
        # big face
        fx, fy = cx + 360, top + 300
        d.rounded_rectangle([fx - 170, fy - 190, fx + 170, fy + 170], 24, fill=(214, 228, 238))
        head(d, fx, fy, 240, spec, 'deadpan')
        d.text((cx - 150, top + 630), f'{letter}. {name}', font=f(40), fill=(200, 40, 60))
        words, line, y = why.split(), '', top + 680
        for w_ in words:
            if d.textlength(line + w_, font=f(24)) > 640: d.text((cx - 150, y), line, font=f(24), fill=K); line, y = '', y + 30
            line += w_ + ' '
        d.text((cx - 150, y), line, font=f(24), fill=K)
    im.save(os.path.join(out, 'head_styles.png'))


if __name__ == '__main__':
    render(sys.argv[1] if len(sys.argv) > 1 else '.')
    print('ok')

"""Rio Clips still: Rio's panic quick-draw close-up in a western street (own outfit, own town; Ricks techniques only).
3D plate (blurred street, low camera) + 2D Rio card with a golden power aura, speed streaks, sweat drops and flying pebbles.
Usage: python western_draw.py OUT.png [--res 1080x1920] [--samples 48]
"""
import os, sys, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))

R = random.Random(3)
K = (26, 16, 24)


def rio_card():
    import milo_3d_sets as S, wardrobe as wd
    c = [c for c in wd.COSTUMES if c['name'] == 'Rio cowboy'][0]
    t, _ = S.milo_sprite(c, eyes='wide', mouth='teeth', brows='angry', arm_l=(-140, 0.6), arm_r=(-78, 0.5), hold='holster', side=-1)
    pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
    im = Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8), 'RGBA'); return im.crop(im.getbbox())


def aura(alpha, W, H, s):
    """Golden flame aura from the card's silhouette: dilated, licked upward by noise tongues, hot core, soft glow."""
    m = (alpha > 40).astype(np.uint8) * 255
    big = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(26 * s) | 1,) * 2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(4)
    n = cv2.resize(rng.random((H // 90 + 2, W // 9 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    lick = np.zeros((H, W), np.float32)
    edge = cv2.morphologyEx(big, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32) / 255
    for k in range(1, 14):                                                   # thin tongues licking up from the outline
        sh = np.roll(edge, -int(k * 9 * s), axis=0)
        lick = np.maximum(lick, sh * (n > 0.42 + 0.035 * k) * (1 - k / 15))
    f = np.clip(np.maximum(big / 255.0, lick), 0, 1)
    f = cv2.GaussianBlur(f, (0, 0), 2.5 * s)
    core = cv2.GaussianBlur((big > 0).astype(np.float32), (0, 0), 3 * s)
    col = np.zeros((H, W, 4), np.float32)
    gold, hot = np.array([255, 196, 60]), np.array([255, 246, 200])
    col[..., :3] = gold * (1 - core[..., None] * 0.6) + hot * core[..., None] * 0.6
    col[..., 3] = np.clip(f * 235, 0, 255)
    glow = cv2.GaussianBlur(f, (0, 0), 40 * s) * 0.45
    return Image.fromarray(col.astype(np.uint8), 'RGBA'), glow


def compose(plate_path, out):
    bg = Image.open(plate_path).convert('RGBA'); W, H = bg.size; s = W / 1080
    card = rio_card(); hgt = int(H * 0.86); card = card.resize((int(card.width * hgt / card.height), hgt), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H)); x0 = int(W * 0.47 - card.width * 0.5); y0 = int(H * 0.2)
    layer.paste(card, (x0, y0), card)                                         # legs run off the bottom (medium close-up)
    al = np.asarray(layer)[..., 3]
    au, glow = aura(al, W, H, s)
    b = np.asarray(bg).astype(np.float32)
    b[..., :3] = np.clip(b[..., :3] + glow[..., None] * np.array([120, 80, 10]), 0, 255)      # warm light spill on the street
    bg = Image.fromarray(b.astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(bg)
    for _ in range(26):                                                       # speed streaks: thin light rain of energy, diagonal
        x, y = R.uniform(0, W), R.uniform(0, H * 0.75); L = R.uniform(120, 340) * s
        d.line([(x, y), (x + L * 0.25, y + L)], fill=(255, 250, 235, 120), width=max(1, int(2 * s)))
    bg.alpha_composite(au); bg.alpha_composite(layer)
    d = ImageDraw.Draw(bg)
    hx, hy = x0 + card.width * 0.5, y0 + card.width * 0.55                   # head centre (card top part is the head)
    for ang, dist, sz in ((160, 0.4, 1.0), (195, 0.38, 0.8), (345, 0.4, 0.9), (20, 0.42, 0.75)):      # sweat drops flying off the head
        a = math.radians(ang); cx, cy = hx + math.cos(a) * card.width * dist, hy - math.sin(a) * card.width * dist
        r = 34 * s * sz
        d.polygon([(cx, cy - r * 1.9), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(150, 205, 245), outline=K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 205, 245), outline=K, width=max(2, int(4 * s)))
        d.ellipse([cx - r * 0.4, cy - r * 0.5, cx - r * 0.05, cy - r * 0.1], fill=(235, 248, 255))
    for _ in range(14):                                                       # pebbles kicked up by the power-up
        while True:
            cx, cy = R.uniform(0.05, 0.95) * W, R.uniform(0.55, 0.97) * H
            if al[min(H - 1, int(cy)), min(W - 1, int(cx))] < 10: break
        r = R.uniform(16, 36) * s
        d.ellipse([cx - r, cy - r * 0.75, cx + r, cy + r * 0.75], fill=(214, 186, 140), outline=K, width=max(2, int(4 * s)))
        d.ellipse([cx - r * 0.5, cy - r * 0.5, cx, cy - r * 0.1], fill=(240, 222, 186))
    bg.convert('RGB').save(out)


if __name__ == '__main__':
    a = sys.argv[1:]; out = a[0]
    res = a[a.index('--res') + 1] if '--res' in a else '540x960'; smp = a[a.index('--samples') + 1] if '--samples' in a else '32'
    plate = out.replace('.png', '_plate.png')
    if '--keep-plate' not in a or not os.path.exists(plate):
        import subprocess
        code = ("import sys; sys.argv=['x']; sys.path.insert(0, %r); import western_still as WS, bugatti_set as BS; from ship3d import postgrade; "
                "sc = WS.build('draw'); BS.render(sc, %r, tuple(int(v) for v in %r.split('x')), %s, -0.85); postgrade(%r)") % (HERE, plate, res, smp, plate)
        subprocess.run([sys.executable, '-c', code], check=True, cwd=HERE)
    compose(plate, out); print('saved', out)

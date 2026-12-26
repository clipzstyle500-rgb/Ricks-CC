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
    t, _ = S.milo_sprite(c, eyes='wide', mouth='teeth', brows='angry', arm_l=(-100, 0.05), arm_r=(-78, 0.5), hold='holster', side=-1)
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


def bez(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


def compose(plate_path, out):
    """v2 (user: "not match"): very close camera, head ~70 % of the frame width cut at the chest, body tilted, a bendy rubber arm
    reaching a big revolver in the foreground, tall painted aura behind, background blurred and painted."""
    bg = Image.open(plate_path).convert('RGB'); W, H = bg.size; s = W / 1080
    b = cv2.edgePreservingFilter(cv2.GaussianBlur(np.asarray(bg), (0, 0), 7 * s), flags=1, sigma_s=40, sigma_r=0.3)   # soft painted plate
    bg = Image.fromarray(b).convert('RGBA')
    card = rio_card(); cw = card.width
    head_w = W * 0.66; k = head_w / (cw * 0.62)                               # head is ~62 % of the card width
    card = card.resize((int(cw * k), int(card.height * k)), Image.LANCZOS).rotate(9, resample=Image.BICUBIC, expand=True)
    layer = Image.new('RGBA', (W, H)); x0 = int(W * 0.52 - card.width * 0.5); y0 = int(H * 0.1)
    layer.paste(card, (x0, y0), card)
    al = np.asarray(layer)[..., 3]
    au, glow = aura(al, W, H, s * 1.5)
    bb = np.asarray(bg).astype(np.float32)
    bb[..., :3] = np.clip(bb[..., :3] * 0.92 + glow[..., None] * np.array([150, 105, 20]), 0, 255)
    bg = Image.fromarray(bb.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(bg)
    for _ in range(30):
        x, y = R.uniform(0, W), R.uniform(0, H * 0.8); L = R.uniform(160, 420) * s
        d.line([(x, y), (x + L * 0.12, y + L)], fill=(255, 250, 235, 140), width=max(1, int(3 * s)))
    bg.alpha_composite(au); bg.alpha_composite(layer)
    d = ImageDraw.Draw(bg); lw = int(26 * s)
    # bendy rubber arm from the body's left edge down to a big revolver in the foreground (bottom left)
    sx, sy = W * 0.3, H * 0.745; hx, hy = W * 0.3, H * 0.84
    arm = bez((sx, sy), (W * 0.08, H * 0.8), (hx, hy))
    d.line(arm, fill=K, width=lw, joint='curve')
    gx, gy = hx, hy                                                              # revolver held low, barrel pointing down-right (plain, no marks)
    def P(pts): return [(gx + x * s, gy + y * s) for x, y in pts]
    def shape(pts, col): d.polygon(P(pts), fill=col); d.line(P(pts) + [P(pts)[0]], fill=K, width=int(8 * s), joint='curve')
    shape([(10, -40), (300, 60), (290, 95), (0, 0)], (88, 92, 104))              # barrel
    shape([(-10, -70), (90, -40), (80, 40), (-30, 20)], (70, 74, 86))             # frame
    d.ellipse(P([(15, -60), (105, 20)])[0] + P([(15, -60), (105, 20)])[1], fill=(110, 114, 126), outline=K, width=int(8 * s))   # cylinder
    shape([(-20, -80), (-60, -110), (-40, -60)], (60, 62, 72))                    # hammer
    shape([(-40, -10), (20, 20), (-30, 170), (-120, 140)], (132, 82, 44))         # wooden grip
    r = 62 * s; d.ellipse([gx - 40 * s - r, gy + 40 * s - r, gx - 40 * s + r, gy + 40 * s + r], fill=K)                 # fist
    hx2, hy2 = x0 + card.width * 0.5, y0 + card.width * 0.56
    for ang, dist, sz in ((140, 0.36, 1.1), (200, 0.34, 0.85), (35, 0.36, 1.0), (340, 0.34, 0.8)):
        a = math.radians(ang); cx, cy = hx2 + math.cos(a) * card.width * dist, hy2 - math.sin(a) * card.width * dist; r = 40 * s * sz
        d.polygon([(cx, cy - r * 1.9), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(140, 200, 245), outline=K)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(140, 200, 245), outline=K, width=max(2, int(5 * s)))
        d.ellipse([cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.15], fill=(235, 248, 255))
    for _ in range(12):
        while True:
            cx, cy = R.uniform(0.04, 0.96) * W, R.uniform(0.5, 0.98) * H
            if al[min(H - 1, int(cy)), min(W - 1, int(cx))] < 10 and not (cx < W * 0.4 and cy > H * 0.66): break
        r = R.uniform(18, 42) * s
        d.ellipse([cx - r, cy - r * 0.75, cx + r, cy + r * 0.75], fill=(214, 186, 140), outline=K, width=max(2, int(5 * s)))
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

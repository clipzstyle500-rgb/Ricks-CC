import sys; sys.path.insert(0, '/home/user/Ricks-CC/analysis/scripts')
import milo_3d_sets as S, wardrobe as wd, numpy as np
from PIL import Image, ImageDraw, ImageFont
W = [c for c in wd.COSTUMES if c['name'] == 'Wanderer'][0]
G = (96, 168, 92)
hair = [('A  now (spiky)', dict(W, name='hA', hat='spiky')), ('B  side part', dict(W, name='hB', hat='sidepart')), ('C  quiff', dict(W, name='hC', hat='quiff')),
        ('D  curly', dict(W, name='hD', hat='curly')), ('E  messy', dict(W, name='hE', hat='messy'))]
dress = [('1  now (wrap)', W),
         ('2  hoodie', dict(name='r2', main=(92, 110, 78), sec=(236, 230, 214), trousers=(52, 56, 70), detail='hoodie', hat='spiky', hair_col=G)),
         ('3  jacket + shirt', dict(name='r3', main=(64, 86, 120), sec=(236, 232, 220), tie=(150, 46, 52), trousers=(70, 64, 60), detail='jacket', hat='spiky', hair_col=G)),
         ('4  trench coat', dict(name='r4', main=(176, 146, 100), sec=(110, 80, 56), trousers=(60, 56, 60), detail='trench', hat='spiky', hair_col=G)),
         ('5  trendy', dict(name='r5', main=(150, 62, 58), sec=(236, 230, 214), trousers=(46, 50, 66), detail='trendy', hat='spiky', hair_col=G))]
def spr(c):
    t, _ = S.milo_sprite(c, eyes='open', mouth='smile')
    pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255; rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0)
    im = Image.fromarray(np.concatenate([rgb.clip(0, 255), pm[..., 3:4]], 2).astype(np.uint8)); return im.crop(im.getbbox())
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
out = Image.new('RGB', (1500, 1500), (228, 218, 204)); d = ImageDraw.Draw(out)
for row, items in enumerate((hair, dress)):
    for i, (lab, c) in enumerate(items):
        im = spr(c); im.thumbnail((280, 640)); x = i * 300 + 10; y = row * 750 + 60
        out.paste(im, (x + (280 - im.width) // 2, y + 640 - im.height), im); d.text((x + 10, y - 50), lab, font=F, fill=(30, 26, 30))
out.save(sys.argv[1], quality=90)

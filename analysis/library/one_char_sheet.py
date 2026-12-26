"""One character: full body, front and 3/4, in 6 expressions. Usage: python one_char_sheet.py <id>"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ricks_draw as RD, ricks_specs as RS
cid = sys.argv[1]; sp = RS.S[cid]; VOL = '--3d' in sys.argv
EMO = ['deadpan', 'happy', 'smug', 'angry', 'shocked', 'closed']
ims = {(e, v): RD.draw(sp, v, e, (600, 1000), pose=e, vol=VOL) for e in EMO for v in ('front', '34')}
H = max(i.height for i in ims.values()); cw = max(i.width for i in ims.values()) + 30
S = Image.new('RGB', (cw * 6 + 40, 2 * (H + 50) + 40), (232, 226, 216)); dr = ImageDraw.Draw(S)
for r, v in enumerate(('front', '34')):
    for c, e in enumerate(EMO):
        im = ims[(e, v)]; x = 20 + c * cw + (cw - im.width) // 2; y = 30 + r * (H + 50) + (H - im.height)
        S.paste(im, (x, y), im); dr.text((20 + c * cw + cw // 2 - 30, y + im.height + 8), f"{e} - {'front' if v == 'front' else '3/4'}", fill=(30, 30, 30))
os.makedirs(os.path.join(HERE, 'characters', cid), exist_ok=True)
out = os.path.join(HERE, 'characters', cid, 'body_6_expressions_3d.png' if VOL else 'body_6_expressions.png'); S.save(out); print(out, S.size)

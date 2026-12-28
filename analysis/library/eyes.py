"""Every eye type (EYE_SET, 17) for every character: eyes piece, eyes + brows piece. Out: characters/<id>/eyes/<type>_{eyes,eyes_brows}.png + eyes_sheet.png"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ricks_draw as RD, ricks_specs as RS
BG = (232, 226, 216)


def crop_eyes(im):            # eyes sit in the upper-middle band of the head box
    w, h = im.size; return im.crop((int(w * 0.12), int(h * 0.18), int(w * 0.88), int(h * 0.62)))


def one(cid):
    sp = RS.S.get(cid)
    if not sp: return
    spf = dict(sp, sunglasses=False)   # pieces show the eyes under any shades
    d = os.path.join(HERE, 'characters', cid, 'eyes'); os.makedirs(d, exist_ok=True)
    kinds = list(RD.EYE_SET); cols = 6; cw, chh = 210, 150
    S = Image.new('RGB', (cols * cw, ((len(kinds) + cols - 1) // cols) * (chh + 24) + 10), BG); dr = ImageDraw.Draw(S)
    for i, k in enumerate(kinds):
        e = 'eye_' + k
        RD.face_piece(spf, e, ('eyes',), (300, 600)).save(os.path.join(d, f'{k}_eyes.png'))
        im = RD.face_piece(spf, e, ('eyes', 'brows'), (300, 600)); im.save(os.path.join(d, f'{k}_eyes_brows.png'))
        t = crop_eyes(im); t = t.resize((cw - 20, int(t.height * (cw - 20) / t.width)))
        x, y = (i % cols) * cw + 10, (i // cols) * (chh + 24) + 6
        dr.rounded_rectangle([x, y, x + cw - 20, y + chh - 10], 20, fill=(250, 248, 246), outline=(200, 194, 210), width=2)
        S.paste(t, (x, y + (chh - 10 - t.height) // 2), t); dr.text((x + 8, y + chh - 4), k.replace('_', ' '), fill=(40, 40, 40))
    S.save(os.path.join(HERE, 'characters', cid, 'eyes_sheet.png'))


if __name__ == '__main__':
    for c in (sys.argv[1:] or [c for c in RS.S if RS.S[c]]): one(c); print(c, flush=True)

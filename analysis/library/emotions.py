"""Per character: 6 emotions as full head + separate eyes, brows, mouth pieces (transparent PNGs that line up when stacked).
Out: characters/<id>/emotions/<emotion>_{head,eyes,brows,mouth}.png and characters/<id>/emotions_sheet.png
Usage: python emotions.py [id ...]"""
import os, sys, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ricks_draw as RD, ricks_specs as RS
EMO = ['deadpan', 'happy', 'smug', 'angry', 'shocked', 'closed']
NAME = dict(deadpan='deadpan', happy='happy', smug='smug', angry='angry', shocked='shocked', closed='eyes closed')
ROWS = [('head', None), ('eyes', ('eyes',)), ('brows', ('brows',)), ('mouth', ('mouth',)), ('eyes + brows + mouth', ('eyes', 'brows', 'mouth'))]
BG = (232, 226, 216)


def one(cid):
    sp = RS.S.get(cid)
    if not sp: return
    spf = dict(sp, sunglasses=False)   # pieces show the eyes under any shades
    d = os.path.join(HERE, 'characters', cid, 'emotions'); os.makedirs(d, exist_ok=True)
    cell = 200; S = Image.new('RGB', (150 + 6 * cell, 40 + len(ROWS) * cell), BG); dr = ImageDraw.Draw(S)
    for k, e in enumerate(EMO):
        dr.text((150 + k * cell + 70, 14), NAME[e], fill=(40, 40, 40))
        for r, (rn, parts) in enumerate(ROWS):
            if parts is None:
                im = RD.head_only(sp, e, (300, 600)); fn = f'{e}_head.png'
            else:
                im = RD.face_piece(spf, e, parts, (300, 600)); fn = f"{e}_{'face' if len(parts) == 3 else parts[0]}.png"
            im.save(os.path.join(d, fn))
            t = im.copy(); t.thumbnail((cell - 16, cell - 16)); x, y = 150 + k * cell + (cell - t.width) // 2, 40 + r * cell + (cell - t.height) // 2
            if parts is not None:                                     # show pieces on a pale head disc so they read
                c = (150 + k * cell + cell // 2, 40 + r * cell + cell // 2); rr = cell // 2 - 12
                dr.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(250, 248, 246), outline=(200, 194, 210), width=2)
            S.paste(t, (x, y), t)
            if k == 0: dr.text((12, 40 + r * cell + cell // 2 - 6), rn, fill=(40, 40, 40))
    S.save(os.path.join(HERE, 'characters', cid, 'emotions_sheet.png'))


if __name__ == '__main__':
    ids = sys.argv[1:] or [c for c in RS.S if RS.S[c]]
    for c in ids: one(c); print(c, flush=True)

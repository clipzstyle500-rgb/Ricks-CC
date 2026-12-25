"""Our drawn version of every style type, on one plain head. Out: styles/drawn_<cat>.png"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ricks_draw as RD
BASE = dict(main=(60, 120, 190), top='plain', hair=None, hat=None)
HAIR = [('bald', None, None), ('cap', 'cap', (110, 72, 44)), ('cowlick (onion)', 'cowlick', (130, 80, 46)), ('side swoop', 'side', (110, 72, 44)), ('quiff / pompadour', 'quiff', (40, 34, 36)),
        ('bun', 'bun', (40, 34, 36)), ('bowl', 'bowl', (30, 28, 34)), ('tufts / combover', 'tufts', (150, 150, 156)), ('curly / afro', 'curly', (190, 90, 40)), ('spiky messy', 'spiky', (110, 72, 44))]
HATS = ['peaked', 'ballcap', 'trucker', 'beanie', 'cowboy', 'ranger', 'bucket', 'chef', 'bicorne', 'bandana', 'engineer', 'bowler', 'tophat', 'flatcap', 'visor', 'nightcap', 'helmet', 'hardhat', 'headband']
HATCOL = dict(peaked=(36, 52, 120), ballcap=(200, 50, 46), trucker=(200, 60, 50), beanie=(110, 110, 116), cowboy=(196, 160, 104), ranger=(110, 76, 44), bucket=(100, 120, 60), chef=(250, 250, 250),
              bicorne=(36, 40, 90), bandana=(40, 90, 200), engineer=(60, 90, 170), bowler=(40, 40, 46), tophat=(30, 30, 36), flatcap=(40, 40, 46), visor=(40, 150, 80), nightcap=(200, 50, 60), helmet=(170, 176, 186), hardhat=(240, 200, 40), headband=(240, 240, 240))


def board(name, items, cols=6, cell=210):
    S = Image.new('RGB', (cols * cell, ((len(items) + cols - 1) // cols) * (cell + 22)), (232, 226, 216)); dr = ImageDraw.Draw(S)
    for i, (lab, im) in enumerate(items):
        bb = im.getbbox(); t = im.crop((max(0, bb[0] - 12), max(0, bb[1] - 12), bb[2] + 12, bb[3] + 12)) if bb else im
        k = min((cell - 14) / t.width, (cell - 14) / t.height, 3.0); t = t.resize((max(1, int(t.width * k)), max(1, int(t.height * k))), Image.LANCZOS); x, y = (i % cols) * cell, (i // cols) * (cell + 22)
        S.paste(t, (x + (cell - t.width) // 2, y + (cell - t.height) // 2), t); dr.text((x + 10, y + cell + 2), lab, fill=(30, 30, 30))
    S.save(os.path.join(HERE, 'styles', f'drawn_{name}.png')); print(name, len(items), flush=True)


if __name__ == '__main__':
    sp = dict(BASE, hair='cap', hair_col=(110, 72, 44))
    board('eyes', [(k.replace('_', ' '), RD.face_piece(sp, 'eye_' + k, ('eyes', 'brows'), (300, 600))) for k in RD.EYE_SET])
    board('mouths', [(m.replace('_', ' '), RD.face_piece(sp, 'mouth_' + m, ('mouth',), (300, 600))) for m in RD.MOUTH_SET])
    board('emotions_extra', [(e, RD.head_only(sp, e, (300, 600))) for e in ['deadpan', 'happy', 'smug', 'angry', 'shocked', 'closed', 'scared', 'crazy', 'pain', 'laughing', 'villain', 'suspicious']])
    board('hair', [(lab, RD.head_only(dict(BASE, hair=k, hair_col=c), 'deadpan', (300, 600))) for lab, k, c in HAIR], cols=5)
    board('hats', [(h, RD.head_only(dict(BASE, hat=h, hat_col=HATCOL[h], hair='cap', hair_col=(110, 72, 44)), 'deadpan', (300, 600))) for h in HATS])

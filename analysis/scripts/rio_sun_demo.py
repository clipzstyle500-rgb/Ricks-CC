"""Pass 35: sun moves -> sun glow, shadow direction/length and the character's lit side all move with it (one sun)."""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import rio_3d_tsunami as TS

SUNS = {'sun_left': (-1.0, 0.45, 0.45), 'sun_ahead_high': (0.0, 0.9, 1.0), 'sun_right': (1.0, 0.45, 0.45), 'sun_behind_low': (0.35, 0.3, -1.0)}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); TS.build(); rows = []
    for shot in ('E2_sea_pulled_back', 'E1_hook_wave_behind'):
        sh = TS.SHOTS[shot]; ims = []
        for name, sd in SUNS.items():
            a = {k: v for k, v in sh.items() if k not in ('cam', 'rio')}
            img = TS.render(sh['cam'], sh['rio'], sun_dir=sd, **a); ims.append(img); print(shot, name, flush=True)
            cv2.imwrite(os.path.join(out, f'{shot[:2]}_{name}.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        rows.append(np.hstack([cv2.resize(i, (405, 720), interpolation=cv2.INTER_AREA) for i in ims]))
    cv2.imwrite(os.path.join(out, 'sun_moves_sheet.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

#!/usr/bin/env python3
"""Pilots' Short: storyboard of every still in order + frame_check numbers vs the 14 Ricks hits."""
import os, sys, json
import numpy as np, cv2, pandas as pd
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(A, 'tool')); import frame_check as fc
T = json.load(open(os.path.join(A, 'tool/frame_targets.json')))['targets']
C, G = 'rio_clips/cockpit_scene/', 'rio_clips/galley_scene/'
ORDER = [(1, C + 'E1_hook_both_eat_chicken'), (2, G + 'F2_plane_nose_down'), (3, C + 'E2_two_pilots_cockpit'), (4, C + 'E13_trays_apart'),
         (5, G + 'F1_plane_past_sun'), (6, G + 'G1_galley_attendant'), (7, G + 'G2_same_trays_top'), (8, C + 'E3_captain_chicken_tray'),
         (9, C + 'E11_copilot_pasta_tray'), (10, C + 'E4_rio_shrug_closeup'), (11, C + 'E6_bad_chicken'), (12, C + 'E7_rio_sick'),
         (13, C + 'E8_copilot_thumbs_up'), (14, C + 'E9_both_sick_alarm'), (15, G + 'E5_attendant_brings_tray'), ('16a', C + 'E12_copilot_eats_pasta'),
         ('16b', C + 'E10_wink_ending')]
EXTRA = [l.split('=', 1) for l in sys.argv[2:]]              # name=path extra stills (new scenes)
if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'v2'; out = os.path.join(A, 'rio_clips/pilots_scene/compare'); os.makedirs(out, exist_ok=True)
    order = ORDER + [(n, p) for n, p in EXTRA]
    rows = []
    for n, p in order:
        m = dict(fc.measure(cv2.imread(os.path.join(A, p + '.jpg')))); m['shot'] = n; m['file'] = os.path.basename(p); rows.append(m)
    D = pd.DataFrame(rows).set_index('shot'); D.to_csv(os.path.join(out, f'pilots_stills_measure_{tag}.csv'))
    for k in T:
        lo, hi = T[k]; v = D[k]; print(f'{k:32s} ours median {v.median():7.2f}  inside {((v >= lo) & (v <= hi)).sum()}/{len(v)}')
    tl = lambda im, w=270: cv2.resize(im, (w, int(w * 16 / 9)))
    ims = [tl(cv2.imread(os.path.join(A, p + '.jpg'))) for _, p in order]
    per = (len(ims) + 1) // 2; ims += [np.full_like(ims[0], 255)] * (2 * per - len(ims))
    cv2.imwrite(os.path.join(out, f'pilots_storyboard_{tag}.jpg'), np.vstack([np.hstack(ims[:per]), np.hstack(ims[per:])]), [cv2.IMWRITE_JPEG_QUALITY, 88])

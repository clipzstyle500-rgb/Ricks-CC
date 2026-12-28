"""Pass 40: Rio pose library (front view) vs the hits' poses. python pose_sheet.py OUT.jpg"""
import sys; OUT = sys.argv[1]; sys.argv = ['x']
import rio_3d_tsunami as _T, milo_3d_sets as S, numpy as np, cv2
POSES = {
    'stand': dict(),
    'walk 1': dict(legs=((0.0, 0.0), (0.03, 0.15)), arm_l=(-135, 0.72, 0.2), arm_r=(-78, 0.72, 0.15), mouth='smile'),
    'walk 2': dict(legs=((-0.03, 0.15), (0.0, 0.0)), arm_l=(-102, 0.72, 0.15), arm_r=(-45, 0.72, 0.2), mouth='smile'),
    'hips': dict(eyes='half', arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1)),
    'wave': dict(mouth='grin', arm_l=(-110, 0.72), arm_r=(70, 0.75, 0.25)),
    'point': dict(arm_r=(10, 0.85, 0.05), eyes='half', mouth='smirk'),
    'shrug': dict(arm_l=(170, 0.5, 0.6), arm_r=(10, 0.5, 0.6), mouth='flat', brows='one_up'),
    'sit': dict(legs='sit', arm_l=(-112, 0.72, 0.22), arm_r=(-68, 0.72, 0.22), eyes='half', mouth='line'),
    'crouch': dict(legs='crouch', arm_l=(-130, 0.55, 0.3), arm_r=(-50, 0.55, 0.3), mouth='flat', brows='one_up'),
    'run': dict(legs=((-0.12, 0.05), (0.1, 0.2)), arm_l=(150, 0.7, 0.3), arm_r=(-40, 0.7, 0.35), eyes='wide', mouth='O'),
}
if __name__ == '__main__':
    BG = (214, 226, 232); TW, TH = 300, 560; tiles = []
    for name, kw in POSES.items():
        t, _ = S.milo_sprite(S.COST['Everyday'], **kw); p = t.pyr[0].astype(np.float32); a = p[..., 3:] / 255
        rgb = (p[..., :3] + (1 - a) * np.array(BG[::-1])).clip(0, 255).astype(np.uint8)[..., ::-1]
        ys, xs = np.nonzero(a[..., 0] > 0.05); rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = min((TW - 20) / rgb.shape[1], (TH - 60) / rgb.shape[0]); im = cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        tile = np.full((TH, TW, 3), BG, np.uint8); y0 = TH - im.shape[0] - 5; x0 = (TW - im.shape[1]) // 2; tile[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = im
        cv2.putText(tile, name, (10, 35), cv2.FONT_HERSHEY_DUPLEX, 1.0, (30, 30, 30), 2); tiles.append(tile)
    cv2.imwrite(OUT, np.vstack([np.hstack(tiles[:5]), np.hstack(tiles[5:])]), [cv2.IMWRITE_JPEG_QUALITY, 90])

"""Final colour grade for the bridge Short (v3): richer, deeper, warmer, like the hits' frames.
Measured v2 vs Ricks: mid lightness 58 vs 45, chroma p90 45 vs 65, colour cast cool (b -8) vs warm-neutral (a +8, b -1).
White faces and black outlines are protected."""
import numpy as np, cv2


def grade(rgb8, depth=1.28, chroma=1.45, warm=(5.0, 6.0), strength=1.0, vig=0.16, sun=0.12):
    lab = cv2.cvtColor(rgb8, cv2.COLOR_RGB2LAB).astype(np.float32)
    L = lab[..., 0] / 2.55; a = lab[..., 1] - 128; b = lab[..., 2] - 128; C = np.hypot(a, b)
    keep = ((C < 9) & (L > 80)) | (L < 10)                                            # white faces / plates, black lines
    keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2)
    # 1. deeper mids, keep highlights: S-curve that pulls the median down
    Ln = 100 * (L / 100) ** depth; Ln = Ln + 6 * np.sin(np.pi * Ln / 100) * (Ln / 100 - 0.45)   # a little extra contrast
    # 2. vibrance: dull colours get more boost than strong ones
    boost = 1 + (chroma - 1) * np.clip(1.2 - C / 60, 0.35, 1.2)
    an, bn = a * boost, b * boost
    # 3. hue clean-up: muddy olive greens -> fresh yellow-green, cyan water -> deeper blue
    h = np.degrees(np.arctan2(bn, an)) % 360; Cn = np.hypot(an, bn)
    g = np.clip(1 - np.abs(h - 105) / 25, 0, 1); h = h + g * 12                         # olive (95-130) -> greener
    w = np.clip(1 - np.abs(h - 225) / 30, 0, 1); h = h + w * 22                        # cyan (200-255) -> blue
    an, bn = Cn * np.cos(np.radians(h)), Cn * np.sin(np.radians(h))
    # 4. warm-neutral balance (remove the cool blue-grey cast), mostly in mids
    mid = np.clip(1 - np.abs(Ln - 50) / 50, 0, 1)
    an += warm[0] * mid; bn += warm[1] * mid
    k = strength * (1 - keep)
    out = np.stack([(L + k * (Ln - L)) * 2.55, 128 + a + k * (an - a), 128 + b + k * (bn - b)], -1)
    y = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32) / 255
    Hh, Ww = y.shape[:2]; yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    g = np.exp(-np.hypot(xx + 0.1 * Ww, yy + 0.05 * Hh) / (0.6 * Hh))[..., None] * np.asarray((1.0, 0.86, 0.62), np.float32)   # soft warm light, top-left
    y = 1 - (1 - y) * (1 - sun * g)
    r = np.hypot((xx - Ww / 2) / Ww, (yy - Hh / 2) / Hh); y = y * (1 - vig * np.clip((r - 0.35) / 0.45, 0, 1) ** 1.5)[..., None]
    return (np.clip(y, 0, 1) * 255).astype(np.uint8)

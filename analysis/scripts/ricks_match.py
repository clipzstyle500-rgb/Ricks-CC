#!/usr/bin/env python3
"""Ricks Clips colour match: last step on every still.

Measured on the middle frame of all 295 shots of the 14 hits vs our pilots' stills:
  - Ricks is darker (L median 46 vs 60) with deep navy / near-black shadows (L p10 7 vs 19)
  - Ricks shadows lean blue-purple: purple+magenta = 17 % of the colour vs 2 % in ours
  - fewer greys (21 % vs 35 % of pixels with chroma < 8), stronger colours (chroma p75 45 vs 35)
  - almost no teal (0.6 % vs 8 %), less yellow-orange (12 % vs 22 %)
Steps (all in LAB, white faces + black lines protected):
  1. lightness CDF matched to Ricks (partly)       2. teal -> blue, yellow-orange -> orange (hue pulls)
  3. shadows tinted blue-purple                    4. greys tinted cool lavender
  5. chroma CDF of coloured pixels matched to Ricks
    python ricks_match.py --build        (reference from the hits -> tool/ricks_palette.json)
    python ricks_match.py IN.jpg OUT.jpg
"""
import os, sys, json, glob, re
import numpy as np, cv2

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(A, 'tool', 'ricks_palette.json')
_R = None


def _lab(rgb8):
    return cv2.cvtColor(rgb8.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def _q(frames_bgr):
    L = np.concatenate([_lab(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).reshape(-1, 3) for f in frames_bgr])
    c = np.hypot(L[:, 1], L[:, 2]); q = np.linspace(0, 100, 101)
    return np.percentile(L[:, 0], q).tolist(), np.percentile(c[c > 8], q).tolist()


def build(frames_bgr, ours_bgr):
    """One smooth tone curve + one chroma curve for ALL our stills (our pooled quantiles -> Ricks pooled quantiles).
    Matching each picture on its own blew up texture noise on flat walls (pass 1 of this tool)."""
    rl, rc = _q(frames_bgr); ol, oc = _q(ours_bgr)
    ref = dict(L_q=rl, C_q=rc, ours_L_q=ol, ours_C_q=oc)
    json.dump(ref, open(REF, 'w'), indent=0); return ref


def _cdf_map(x, src_q, dst_q):
    """Map values by quantiles: src quantiles -> dst quantiles."""
    return np.interp(x, src_q, dst_q)


def apply(rgb8, k_L=0.75, k_C=0.85, protect=None):
    """rgb8: HxWx3 uint8 RGB. Returns uint8 RGB."""
    global _R
    if _R is None: _R = json.load(open(REF))
    lab = _lab(rgb8); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b); h = np.arctan2(b, a)
    q = np.linspace(0, 100, 101)
    face = ((C < 9) & (L > 80)).astype(np.float32)                                   # white faces / plates: keep
    line = (L < 12).astype(np.float32)                                                # black outlines: keep
    keep = np.clip(cv2.GaussianBlur(np.maximum(face, line), (0, 0), 1.2), 0, 1)
    if protect is not None: keep = np.maximum(keep, protect)
    # 1. lightness distribution toward Ricks (darker mids, deep shadows)
    Ln = _cdf_map(L, np.asarray(_R['ours_L_q']), np.asarray(_R['L_q'])); Ln = L + k_L * (Ln - L)
    # 2. hue pulls: teal (150-215 deg in LAB) -> blue (~250 deg), yellow-orange (60-85) -> orange (~55)
    hd = np.degrees(h) % 360
    pull = np.zeros_like(hd)
    t = np.clip(1 - np.abs(hd - 190) / 45, 0, 1) ** 0.6; pull += t * (285 - hd) * 0.9       # teal -> blue
    t = np.clip(1 - np.abs(hd - 75) / 16, 0, 1); pull += t * (58 - hd) * 0.5              # yellow-orange -> orange
    hd = hd + pull
    # 4. greys pick up a cool lavender tint (Ricks greys are blue-purple, never neutral)
    grey = np.clip((10 - C) / 6, 0, 1) * np.clip((Ln - 18) / 10, 0, 1) * np.clip((78 - Ln) / 10, 0, 1)
    hr = np.radians(hd); an, bn = C * np.cos(hr), C * np.sin(hr)
    an = an + grey * 7.0; bn = bn - grey * 14.0
    # 3. shadows lean blue-purple
    sh = np.clip((40 - Ln) / 25, 0, 1) * (1 - line)
    an = an + sh * 10.0; bn = bn - sh * 16.0
    # 5. chroma of coloured pixels toward Ricks' distribution
    Cn = np.hypot(an, bn); col = Cn > 8
    if True:
        Cm = _cdf_map(Cn, np.asarray(_R['ours_C_q']), np.asarray(_R['C_q']))
        w = np.clip((Cn - 8) / 8, 0, 1) * k_C; Cn2 = Cn + w * (Cm - Cn)
        s = np.where(Cn > 1e-3, Cn2 / np.maximum(Cn, 1e-3), 1); an, bn = an * s, bn * s
    out = np.stack([Ln, an, bn], -1)
    out = lab * keep[..., None] + out * (1 - keep[..., None])
    rgb = cv2.cvtColor(out.astype(np.float32), cv2.COLOR_LAB2RGB)
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)


def apply_bgr_file(src, dst):
    im = cv2.imread(src); out = apply(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); cv2.imwrite(dst, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == '__main__':
    if sys.argv[1] == '--build':
        fr = np.load(sys.argv[2]); ours = [cv2.resize(cv2.imread(p), (180, 320), interpolation=cv2.INTER_AREA) for p in sys.argv[3:]]
        r = build(list(fr), ours); print('L median ricks', r['L_q'][50], 'ours', r['ours_L_q'][50])
    else:
        apply_bgr_file(sys.argv[1], sys.argv[2])


def u8(img):
    """Last step of every scene script: any float/uint8 RGB frame -> Ricks colour-matched uint8 RGB."""
    img = np.asarray(img)
    if img.dtype != np.uint8: img = (np.clip(img, 0, 1) * 255).astype(np.uint8) if img.max() <= 1.5 else np.clip(img, 0, 255).astype(np.uint8)
    import ricks_light
    return ricks_light.apply(apply(img))

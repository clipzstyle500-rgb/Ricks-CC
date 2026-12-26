#!/usr/bin/env python3
"""Ricks Clips style lighting pass (after the colour match, last step of every scene).

The hits light every scene like a sunny afternoon: one warm sun off-frame top-left, a soft glow + light shafts
coming from it, characters casting a soft shadow onto the wall/floor behind them, a warm rim on their sun side.
    CHARS: (Tex, anchor, P, height, cam) of every character billboard in the frame (filled by person()).
    OFF = True turns the sun off for one frame (red alarm shots).
"""
import numpy as np, cv2
from cam3d import Frame, Tex, W, H

CHARS = []
OFF = [False]
SUN = [(-0.08, -0.06)]                     # sun position in frame units (x, y), off-frame top-left
_mask_cache = {}


def add_char(tex, anc, P, h, cam):
    k = id(tex)
    if k not in _mask_cache:
        a = tex.pyr[0][..., 3]; _mask_cache[k] = Tex(np.dstack([np.full(a.shape + (3,), 255, np.uint8), a]))
        if len(_mask_cache) > 400: _mask_cache.pop(next(iter(_mask_cache)))
    CHARS.append((_mask_cache[k], anc, list(P), h, cam))


def char_mask():
    if not CHARS: return np.zeros((H, W), np.float32)
    M = Frame(CHARS[0][4])
    for t, anc, P, h, _ in sorted(CHARS, key=lambda c: -np.linalg.norm(np.asarray(c[2], float) - c[4].C)): M.billboard(t, anc, P, h)
    return np.clip(M.img.mean(2), 0, 1).astype(np.float32)


def apply(rgb8, glow=0.16, beams=0.3, shadow=0.5, rim=0.35, lift=0.88):
    x = rgb8.astype(np.float32) / 255; x0 = x.copy()
    c8 = rgb8.astype(np.int16); white = ((c8.min(2) > 205) & ((c8.max(2) - c8.min(2)) < 26)).astype(np.float32)
    white = cv2.GaussianBlur(cv2.dilate(white, np.ones((3, 3), np.uint8)), (0, 0), 1.2)   # white faces / plates stay pure white (user rule)
    m = char_mask(); CHARS.clear()
    if OFF[0]:
        OFF[0] = False; return rgb8
    sx, sy = SUN[0][0] * W, SUN[0][1] * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - sx, yy - sy) / H
    warm = np.asarray((1.0, 0.86, 0.62), np.float32); cool = np.asarray((0.9, 0.92, 1.04), np.float32)
    # 1. sun beams: a few wide soft shafts (lit = warm + brighter, between = cooler + darker)
    ang = np.arctan2(yy - sy, xx - sx)
    b = 0.5 + 0.5 * np.cos(ang * 7.0 + 0.6) * (0.75 + 0.25 * np.cos(ang * 3.0 + 2.0))
    b = np.clip((b - 0.35) / 0.4, 0, 1); b = b * b * (3 - 2 * b)
    b = cv2.GaussianBlur(b, (0, 0), 18) * np.clip(1.25 - d * 0.6, 0.3, 1.0)
    lit = 0.9 + beams * b
    tint = cool[None, None] * (1 - b[..., None]) + warm[None, None] * b[..., None]
    tint = 1 + (tint - 1) * 0.5
    x = x * lit[..., None] * tint
    # 2. cast shadow: character silhouette pushed away from the sun onto what is behind it
    if m.max() > 0:
        vx, vy = (W / 2 - sx), (H / 2 - sy); n = np.hypot(vx, vy); off = 0.06 * H
        Mt = np.float32([[1, 0, vx / n * off], [0, 1, vy / n * off]])
        sh = cv2.warpAffine(m, Mt, (W, H)); sh = cv2.GaussianBlur(sh, (0, 0), 8) * (1 - m)
        x = x * (1 - shadow * sh)[..., None] + (shadow * sh)[..., None] * np.asarray((0.02, 0.0, 0.07), np.float32)   # cool-purple shadow
        # 3. warm rim on the sun side of each character
        Mr = np.float32([[1, 0, -vx / n * 8], [0, 1, -vy / n * 8]])
        edge = np.clip(m - cv2.warpAffine(m, Mr, (W, H)), 0, 1); edge = cv2.GaussianBlur(edge, (0, 0), 2.0)
        x = x + rim * edge[..., None] * warm
    # 4. sun glow near the sun only (screen blend)
    g = np.exp(-d / 0.32)[..., None] * warm
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - glow * g)
    # 5. a little brighter overall (lift mids, keep blacks)
    x = np.clip(x, 0, 1) ** lift
    wf = np.clip(np.minimum(x0 ** lift * 1.02, 1.0), 0, 1)                                   # faces: only the lift, no tint / beam
    x = x * (1 - white[..., None]) + wf * white[..., None]
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)

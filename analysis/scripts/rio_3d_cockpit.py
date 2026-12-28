#!/usr/bin/env python3
"""Set E 'airliner cockpit' for the pilots' meal story. Stills only (no video).

Rio = captain (left seat), Co-pilot = right seat. Both in the new 'Captain' / 'Co-pilot' uniforms (wardrobe.py).
Look rules kept from the hits: bright day outside (cloud sea + sun), interior a little darker, few colour families
(navy uniforms, warm-grey cockpit, sky blue), soft rounded shading, white faces, no words / logos anywhere.
    python rio_3d_cockpit.py OUTDIR   -> E1..E4 stills + cockpit_sheet.jpg + uniform_sheet.jpg
"""
import math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ImageDraw.ImageDraw.text = lambda *a, **k: None          # no words on anything
from cam3d import Cam, Frame, Tex, W, H
import milo_3d_sets as S
import scene_builder as sb
import ricks_tone
from milo_3d_sets import K, rgba, crop_sprite, pool, to_rgba, grit, noise
SITUATION = 'day'

GREY = (92, 138, 166); GREY_D = (58, 96, 122); PANEL = (48, 56, 68); PANEL_D = (34, 38, 48); SEAT = (150, 88, 56)   # pass 2: Ricks-level colour (teal walls, tan leather)
CEIL = (150, 178, 198); DOOR = (170, 108, 58); CARPET = (0.16, 0.22, 0.4)
X0, X1, Z0, ZW, YC = -1.5, 1.5, -1.5, 1.1, 1.95          # cabin box: walls x=X0/X1, back z=Z0, windscreen z=ZW, ceiling y=YC
PANEL_Z, PANEL_TOP = 0.78, 0.8
SEAT_X = 0.48                                               # captain at -x (left seat), co-pilot at +x
WIN_Y0, WIN_Y1 = 0.86, 1.62


# ---------------------------------------------------------------- sky: cruising above a sea of clouds
def pano_cruise(pw=4096, ph=2048, sun_az=-20, sun_el=28):
    r = np.random.default_rng(12); el = (0.5 - (np.arange(ph) + 0.5) / ph) * 180
    t = np.clip(el / 60, 0, 1)[:, None, None]
    sky = (np.asarray((0.56, 0.76, 0.98)) * (1 - t) + np.asarray((0.1, 0.32, 0.84)) * t).astype(np.float32) * np.ones((ph, pw, 3), np.float32)
    hz = ph // 2
    sea = np.zeros((ph - hz, pw, 3), np.float32); sea[:] = (0.78, 0.85, 0.96)                    # cloud sea below the horizon
    for k in range(260):
        cx, cy = r.uniform(0, pw), r.uniform(0, ph - hz) ** 1.15 / (ph - hz) ** 0.15; rr = 12 + cy * 0.5
        cv2.circle(sea, (int(cx), int(cy)), int(rr), (0.62, 0.7, 0.88), -1, cv2.LINE_AA)
        cv2.circle(sea, (int(cx), int(cy - rr * 0.35)), int(rr * 0.92), (0.86, 0.9, 0.98), -1, cv2.LINE_AA)
    sea = cv2.GaussianBlur(sea, (0, 0), 1.2)
    sea[:24] = sea[:24] * 0.5 + np.asarray((0.8, 0.86, 0.96), np.float32) * 0.5                  # hazy horizon line
    sky[hz:] = sea
    sx, sy = (sun_az / 360 + 0.5) * pw, (0.5 - sun_el / 180) * ph
    pool(sky, sx, sy, 220, (1.0, 0.96, 0.78), 0.7); cv2.circle(sky, (int(sx), int(sy)), 42, (1.0, 1.0, 0.94), -1, cv2.LINE_AA)
    for k in range(10):                                                                          # a few puffy clouds above
        cx = r.uniform(0, pw); cy = (0.5 - r.uniform(4, 18) / 180) * ph; cl = np.zeros((ph, pw), np.uint8)
        for j in range(7):
            rr = int(r.uniform(26, 60)); cv2.circle(cl, (int(cx + r.normal(0, 80)), int(cy + r.normal(0, 10) - rr * 0.3)), rr, 255, -1, cv2.LINE_AA)
        cv2.rectangle(cl, (int(cx - 150), int(cy + 8)), (int(cx + 150), int(cy + 60)), 0, -1)
        m = cl.astype(np.float32)[..., None] / 255
        sky = sky * (1 - m) + np.asarray((0.99, 0.99, 1.0), np.float32) * m
        rim = cv2.morphologyEx(cl, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        sky = sky * (1 - rim * 0.5) + rim * 0.5 * np.asarray((0.55, 0.66, 0.86), np.float32)
    b = 48; t = np.linspace(0, 1, 2 * b)[None, :, None]                                          # hide the wrap seam
    seam = np.concatenate([sky[:, -b:], sky[:, :b]], 1); sm = cv2.GaussianBlur(seam, (0, 0), 12)
    sky[:, -b:] = sm[:, :b]; sky[:, :b] = sm[:, b:]
    return np.clip(sky, 0, 1.25).astype(np.float32)


# ---------------------------------------------------------------- textures (s = metres per texel)
def _tex(im, gr=0.035, seed=1, shade=None):
    a = np.asarray(im).astype(np.float32); al = a[..., 3].copy(); rgb = a[..., :3] / 255
    if shade is not None: rgb = rgb * shade
    return Tex(to_rgba(np.clip(grit(rgb, gr, seed), 0, 1.2), al))


def panel_tex(s=0.002):
    """Instrument panel seen by the pilots: two screens per pilot, round gauges, switch rows, glareshield lip on top."""
    w, h = int((X1 - X0) / s), int((PANEL_TOP + 0.08 - 0.35) / s)
    im = rgba(w, h, PANEL + (255,)); d = ImageDraw.Draw(im); px = lambda x: int((x - X0) / s); py = lambda y: int((PANEL_TOP + 0.08 - y) / s)
    d.rectangle([0, 0, w, py(PANEL_TOP)], fill=(34, 34, 40))                                          # glareshield lip
    d.line([(0, py(PANEL_TOP)), (w, py(PANEL_TOP))], fill=(90, 92, 100), width=4)
    for k, x in enumerate(np.linspace(-0.7, 0.7, 12)):                                                # autopilot buttons on the lip
        d.rounded_rectangle([px(x) - 12, py(PANEL_TOP + 0.05), px(x) + 12, py(PANEL_TOP + 0.02)], 4, fill=(70, 72, 80), outline=K, width=2)
        if k % 4 == 1: d.ellipse([px(x) - 5, py(PANEL_TOP + 0.045), px(x) + 5, py(PANEL_TOP + 0.035)], fill=(120, 230, 120))
    for side in (-1, 1):
        for j, cx in enumerate((side * 0.95, side * 0.6)):                                            # 2 screens per pilot
            x0, x1, y0, y1 = px(cx - 0.15), px(cx + 0.15), py(0.88), py(0.6)
            d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], 12, fill=PANEL_D, outline=K, width=4)
            d.rectangle([x0, y0, x1, y1], fill=(14, 18, 30))
            if j == 0:                                                                                # attitude screen: blue over brown, plane mark
                ym = (y0 + y1) // 2 + 6
                d.rectangle([x0 + 6, y0 + 6, x1 - 6, ym], fill=(60, 140, 230)); d.rectangle([x0 + 6, ym, x1 - 6, y1 - 6], fill=(150, 96, 50))
                d.line([(x0 + 6, ym), (x1 - 6, ym)], fill=(250, 250, 250), width=3)
                cx_ = (x0 + x1) // 2; d.line([(cx_ - 40, ym), (cx_ - 12, ym)], fill=(250, 220, 40), width=7); d.line([(cx_ + 12, ym), (cx_ + 40, ym)], fill=(250, 220, 40), width=7)
                d.rectangle([x0 + 8, y0 + 8, x0 + 26, y1 - 8], fill=(40, 44, 60)); d.rectangle([x1 - 26, y0 + 8, x1 - 8, y1 - 8], fill=(40, 44, 60))
            else:                                                                                     # map screen: magenta route, green arc
                cxm, cym = (x0 + x1) // 2, y1 - 20
                d.arc([cxm - 110, cym - 110, cxm + 110, cym + 110], 200, 340, fill=(240, 240, 240), width=3)
                d.line([(cxm, cym), (cxm + 30, y0 + 20)], fill=(230, 80, 220), width=4)
                d.polygon([(cxm, cym - 22), (cxm - 12, cym + 6), (cxm + 12, cym + 6)], fill=(250, 250, 250))
                for q in range(4): d.ellipse([cxm - 60 + q * 40, y0 + 30 + q * 12, cxm - 52 + q * 40, y0 + 38 + q * 12], fill=(80, 220, 230))
    for cx in (-0.16, 0.0, 0.16):                                                                     # centre engine screens + gauges
        x0, x1, y0, y1 = px(cx - 0.07), px(cx + 0.07), py(0.88), py(0.64)
        d.rectangle([x0, y0, x1, y1], fill=(14, 18, 30), outline=K, width=4)
        for g in (0, 1):
            gx, gy, gr = (x0 + x1) // 2, y0 + 30 + g * 56, 22
            d.arc([gx - gr, gy - gr, gx + gr, gy + gr], 140, 400, fill=(240, 240, 240), width=3)
            a = math.radians(140 + 180 * (0.55 + 0.1 * g)); d.line([(gx, gy), (gx + gr * math.cos(a), gy + gr * math.sin(a))], fill=(80, 230, 120), width=3)
    for row_y in (0.52, 0.45):                                                                        # switch rows
        for x in np.arange(-1.35, 1.36, 0.06):
            if abs(x) < 0.25 and row_y > 0.5: continue
            d.rounded_rectangle([px(x) - 9, py(row_y + 0.02), px(x) + 9, py(row_y - 0.02)], 3, fill=(90, 94, 102), outline=K, width=2)
            d.line([(px(x), py(row_y)), (px(x), py(row_y + 0.03))], fill=(220, 220, 226), width=4)
    for x in (-1.25, 1.25):                                                                           # round standby gauges
        d.ellipse([px(x) - 34, py(0.8) - 34, px(x) + 34, py(0.8) + 34], fill=(20, 20, 26), outline=(160, 160, 170), width=4)
        d.line([(px(x), py(0.8)), (px(x) + 20, py(0.8) - 18)], fill=(250, 250, 250), width=4)
    shade = (0.85 + 0.15 * np.linspace(1, 0, h))[:, None, None]
    return _tex(im, 0.03, 3, shade), s


def glare_top_tex(s=0.004):
    w, h = int((X1 - X0) / s), int((ZW - PANEL_Z) / s)
    im = rgba(w, h, (40, 40, 46, 255)); return _tex(im, 0.05, 4), s


def windscreen_tex(s=0.003, inside=True, m=0.0):
    """Wall at the nose with the two front panes cut out (alpha 0). Inside = warm grey trim, outside = white nose paint."""
    w, h = int((X1 - X0 + 2 * m) / s), int((YC + 2 * m) / s); col = (110, 150, 176) if inside else (236, 238, 242)
    im = rgba(w, h, col + (255,)); d = ImageDraw.Draw(im); px = lambda x: int((x - X0 + m) / s); py = lambda y: int((YC + m - y) / s)
    for sd in (-1, 1):
        xa, xb = sorted((sd * 0.08, sd * 1.32))
        pts = [(px(xa), py(WIN_Y0)), (px(xb), py(WIN_Y0)), (px(xb - sd * 0.08 if sd > 0 else xb), py(WIN_Y1 - 0.1 if sd * xb > 0 else WIN_Y1)),
               (px(xa), py(WIN_Y1))]
        pts = [(px(xa), py(WIN_Y0)), (px(xb), py(WIN_Y0)), (px(xb), py(WIN_Y1 - (0.12 if sd > 0 else 0.0))), (px(xa), py(WIN_Y1 - (0.0 if sd > 0 else 0.12)))]
        d.polygon(pts, fill=(0, 0, 0, 0)); d.line(pts + [pts[0]], fill=K, width=10)
        inner = [(x + (12 if i in (0, 3) else -12), y + (-12 if i in (0, 1) else 12)) for i, (x, y) in enumerate(pts)]
        d.line(inner + [inner[0]], fill=(150, 150, 150) if inside else (60, 64, 72), width=8)           # rubber seal
    if not inside:                                                                                    # nose: no logo, just a soft stripe low down
        d.rectangle([0, py(0.5), w, py(0.36)], fill=(46, 70, 130)); d.rectangle([0, py(0.33), w, py(0.28)], fill=(232, 190, 84))
        for sd in (-1, 1): d.ellipse([px(sd * 1.0) - 22, py(0.1) - 10, px(sd * 1.0) + 22, py(0.1) + 10], fill=(60, 64, 72))   # small vents
    a = np.asarray(im).astype(np.float32); al = a[..., 3].copy(); rgb = a[..., :3] / 255
    if not inside:                                                                                    # round fuselage seen nose-on: sky shows around it
        gx = X0 - m + (np.arange(w) + 0.5) * s; gy = YC + m - (np.arange(h) + 0.5) * s
        rr = np.hypot(gx[None, :], gy[:, None] - 0.2); al = al * np.clip((2.35 - rr) / 0.01, 0, 1)
        edge = np.clip(1 - np.abs(rr - 2.35) / 0.03, 0, 1); rgb = rgb * (1 - edge[..., None]) + edge[..., None] * np.asarray(K, np.float32) / 255
        rgb = rgb * np.clip(1.02 - 0.16 * (rr / 2.35) ** 4, 0.8, 1.02)[..., None] * np.asarray((0.97, 0.99, 1.03), np.float32)   # light round shading, cool white
    yy = np.linspace(0, 1, h)[:, None]; xx = np.linspace(-1, 1, w)[None, :]
    if inside: rgb *= (1 - 0.18 * xx ** 2 - 0.1 * yy)[..., None]
    return Tex(to_rgba(np.clip(grit(rgb, 0.025, 5) if inside else rgb, 0, 1.2), al)), s


def side_wall_tex(s=0.004):
    w, h = int((ZW - Z0) / s), int(YC / s)
    im = rgba(w, h, GREY + (255,)); d = ImageDraw.Draw(im); pz = lambda z: int((z - Z0) / s); py = lambda y: int((YC - y) / s)
    pts = [(pz(0.25), py(WIN_Y0 + 0.08)), (pz(1.0), py(WIN_Y0 + 0.08)), (pz(1.0), py(WIN_Y1 - 0.12)), (pz(0.35), py(WIN_Y1 - 0.2))]
    d.polygon(pts, fill=(0, 0, 0, 0)); d.line(pts + [pts[0]], fill=K, width=8)
    d.rectangle([0, py(0.9), w, py(0.75)], fill=GREY_D)                                               # side console + map pocket
    d.rounded_rectangle([pz(-0.4), py(0.7), pz(0.3), py(0.45)], 16, fill=(90, 90, 96), outline=K, width=5)
    d.ellipse([pz(-0.9), py(1.6), pz(-0.7), py(1.4)], fill=(240, 220, 150), outline=K, width=4)       # reading light
    d.line([(0, py(1.95)), (w, py(1.95))], fill=GREY_D, width=6)
    shade = (0.82 + 0.18 * np.linspace(1, 0, h))[:, None, None]
    return _tex(im, 0.04, 6, shade), s


def ceiling_tex(s=0.004):
    """Overhead panel: rows of switches and small lights over the pilots."""
    w, h = int((X1 - X0) / s), int((ZW - Z0) / s)
    im = rgba(w, h, CEIL + (255,)); d = ImageDraw.Draw(im); px = lambda x: int((x - X0) / s); pz = lambda z: int((z - Z0) / s)
    d.rectangle([px(-0.7), pz(0.0), px(0.7), pz(1.05)], fill=PANEL, outline=K, width=6)
    r = np.random.default_rng(4)
    for zz in np.arange(0.08, 1.0, 0.11):
        for xx in np.arange(-0.62, 0.63, 0.09):
            if r.random() < 0.75:
                d.rounded_rectangle([px(xx) - 8, pz(zz) - 10, px(xx) + 8, pz(zz) + 10], 3, fill=(96, 98, 106), outline=K, width=2)
            if r.random() < 0.15: d.ellipse([px(xx) - 6, pz(zz) - 6, px(xx) + 6, pz(zz) + 6], fill=(250, 200, 80) if r.random() < 0.5 else (120, 230, 120))
    return _tex(im, 0.04, 7), s


def back_wall_tex(s=0.004):
    w, h = int((X1 - X0) / s), int(YC / s)
    im = rgba(w, h, GREY + (255,)); d = ImageDraw.Draw(im); px = lambda x: int((x - X0) / s); py = lambda y: int((YC - y) / s)
    d.rounded_rectangle([px(-0.45), py(1.95), px(0.45), py(0.0)], 20, fill=DOOR, outline=K, width=8)              # cockpit door (warm wood)
    for yy in (1.6, 0.9): d.rounded_rectangle([px(-0.34), py(yy), px(0.34), py(yy - 0.55)], 14, outline=(130, 80, 40), width=8)   # door panels
    d.rounded_rectangle([px(0.28), py(1.05), px(0.38), py(0.95)], 6, fill=(232, 190, 84), outline=K, width=4)     # brass handle
    d.rectangle([px(-1.4), py(1.75), px(-0.7), py(1.05)], fill=(40, 60, 76), outline=K, width=6)                  # circuit breaker panel, coloured lights
    rr = np.random.default_rng(9); LCOL = [(230, 60, 50), (90, 220, 110), (250, 190, 60), (60, 200, 230), (40, 44, 52)]
    for yy in np.arange(1.12, 1.7, 0.07):
        for xx in np.arange(-1.35, -0.74, 0.06):
            c = LCOL[rr.integers(0, 5)] if rr.random() < 0.45 else (24, 28, 34); d.ellipse([px(xx) - 8, py(yy) - 8, px(xx) + 8, py(yy) + 8], fill=c, outline=K, width=2)
    d.rounded_rectangle([px(0.72), py(1.3), px(1.38), py(0.62)], 14, fill=(214, 156, 46), outline=K, width=6)      # mustard coat locker
    d.line([(px(1.05), py(1.25)), (px(1.05), py(0.67))], fill=K, width=5)
    for xx in (0.98, 1.12): d.rounded_rectangle([px(xx) - 8, py(1.0), px(xx) + 8, py(0.9)], 4, fill=(60, 50, 40))
    d.rounded_rectangle([px(-1.38), py(0.75), px(-1.18), py(0.2)], 40, fill=(214, 40, 40), outline=K, width=6)      # red fire extinguisher (no text)
    d.rectangle([px(-1.33), py(0.82), px(-1.23), py(0.74)], fill=K); d.line([(px(-1.28), py(0.82)), (px(-1.16), py(0.9))], fill=K, width=8)
    d.rounded_rectangle([px(-0.65), py(1.95), px(0.65), py(1.98) if False else py(1.85)], 6, fill=(250, 214, 80), outline=K, width=5)   # yellow oxygen box over the door
    hx = px(0.6); hy = py(1.45)                                                                                     # headset on a hook
    d.ellipse([hx - 10, hy - 10, hx + 10, hy + 10], fill=(232, 190, 84), outline=K, width=3)
    d.arc([hx - 70, hy, hx + 70, hy + 150], 180, 360, fill=K, width=14)
    for sx in (-1, 1): d.rounded_rectangle([hx + sx * 70 - 26, hy + 60, hx + sx * 70 + 26, hy + 150], 18, fill=(40, 44, 52), outline=K, width=5)
    # warm sunlight patch from the side window falling across the wall
    sun = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sun)
    ds.polygon([(px(-1.5), py(1.8)), (px(-0.9), py(1.85)), (px(-0.1), py(0.6)), (px(-0.9), py(0.5))], fill=110)
    sun = np.asarray(sun.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(30)), np.float32) / 255
    a = np.asarray(im).astype(np.float32); a[..., :3] = a[..., :3] * (1 + 0.45 * sun[..., None] * np.array((1.0, 0.86, 0.6))); im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    shade = (0.78 + 0.22 * np.linspace(1, 0, h))[:, None, None]
    return _tex(im, 0.04, 8, shade), s


def floor_tex(s=0.004):
    w, h = int((X1 - X0) / s), int((ZW - Z0) / s)
    img = np.zeros((h, w, 3), np.float32); img[:] = CARPET; img *= 0.9 + 0.2 * noise(h, w, 30, 2)[..., None]
    return Tex(to_rgba(img)), s


# ---------------------------------------------------------------- sprites
def seat_sprite():
    im = rgba(900, 1500); d = ImageDraw.Draw(im)
    d.rounded_rectangle([140, 60, 760, 1060], 120, fill=SEAT, outline=K, width=16)                    # high back
    d.rounded_rectangle([300, 0, 600, 200], 60, fill=SEAT, outline=K, width=14)                       # head rest
    for x in (250, 450, 650): d.line([(x, 260), (x, 980)], fill=(140, 72, 34), width=10)               # seams
    d.rounded_rectangle([60, 900, 840, 1120], 60, fill=(160, 86, 42), outline=K, width=14)             # cushion
    for x in (40, 760): d.rounded_rectangle([x, 620, x + 100, 1000], 40, fill=(70, 74, 86), outline=K, width=12)   # arm rests
    d.rectangle([400, 1110, 500, 1500], fill=(46, 46, 52), outline=K, width=10); d.rectangle([180, 1440, 720, 1500], fill=(46, 46, 52), outline=K, width=10)
    return crop_sprite(im)[0], (450, 1500)


def yoke_sprite():
    im = rgba(700, 900); d = ImageDraw.Draw(im)
    d.rectangle([310, 300, 390, 900], fill=(60, 60, 66), outline=K, width=10)                         # column
    d.rounded_rectangle([60, 140, 640, 300], 50, fill=(36, 36, 42), outline=K, width=14)              # ram's-horn wheel
    for x in (60, 560): d.rounded_rectangle([x, 20, x + 80, 300], 40, fill=(36, 36, 42), outline=K, width=14)
    d.ellipse([300, 180, 400, 260], fill=(150, 150, 160), outline=K, width=6)
    return crop_sprite(im)[0], (350, 900)


def stick_sprite():
    im = rgba(300, 600); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 420, 260, 600], 30, fill=(54, 56, 64), outline=K, width=10)
    d.rounded_rectangle([110, 80, 200, 460], 40, fill=(36, 36, 42), outline=K, width=10)
    d.ellipse([90, 40, 210, 160], fill=(36, 36, 42), outline=K, width=10); d.ellipse([130, 60, 170, 100], fill=(200, 60, 50))
    return crop_sprite(im)[0], (150, 600)


def pedestal_sprite():
    im = rgba(700, 900); d = ImageDraw.Draw(im)
    d.rectangle([60, 300, 640, 900], fill=(54, 56, 64), outline=K, width=12)
    for k, x in enumerate((200, 300, 400, 500)):                                                      # throttle levers
        d.line([(x, 320), (x + 20, 80)], fill=(30, 30, 34), width=26)
        d.rounded_rectangle([x - 30, 40, x + 70, 110], 20, fill=(230, 230, 230) if k in (1, 2) else (60, 60, 66), outline=K, width=8)
    for y in (500, 620, 740):
        for x in range(120, 600, 70): d.rounded_rectangle([x, y, x + 44, y + 50], 6, fill=(96, 98, 106), outline=K, width=4)
    return crop_sprite(im)[0], (350, 900)


def cup_sprite():
    im = rgba(260, 300); d = ImageDraw.Draw(im)
    d.polygon([(30, 40), (230, 40), (200, 290), (60, 290)], fill=(250, 250, 246), outline=K)
    d.ellipse([30, 20, 230, 70], fill=(110, 70, 40), outline=K, width=8)
    return crop_sprite(im)[0], (130, 300)


# ---------------------------------------------------------------- scene
T_ = {}


def build():
    T_['pano'] = pano_cruise(); T_['pano_r'] = np.roll(T_['pano'], T_['pano'].shape[1] // 2, axis=1); T_['panel'] = panel_tex(); T_['glare'] = glare_top_tex()
    T_['wsc_in'] = windscreen_tex(inside=True); T_['wsc_out'] = windscreen_tex(s=0.004, inside=False, m=2.5)
    T_['side'] = side_wall_tex(); T_['ceil'] = ceiling_tex(); T_['back'] = back_wall_tex(); T_['floor'] = floor_tex()
    T_['seat'] = seat_sprite(); T_['stick'] = stick_sprite(); T_['ped'] = pedestal_sprite(); T_['cup'] = cup_sprite()


STAND_H = 1.4
SEAT_Y = 0.3                                              # feet on a foot rest


def person(F, costume, pose, P, cam, light=(1, 1, 1)):
    """Pilot on a seat. Sprite height is scaled from the standing one so sitting keeps the same body size."""
    spr, anc = S.milo_sprite(S.COST[costume], light=light, **pose); key = S.LAST_KEY[0]
    ref, _ = S.milo_sprite(S.COST[costume], light=light)
    F.billboard(spr, anc, list(P), STAND_H * spr.h / ref.h); __import__('ricks_light').add_char(spr, anc, P, STAND_H * spr.h / ref.h, cam)
    if key in S.PROP_MASK: PROPS.append((S.PROP_MASK[key], anc, list(P), STAND_H * spr.h / ref.h))


PROPS = []


def render(cam, rio, cop, view='inside', focus=2.0, ap=1.2, glow=1.0, tilt=0.0, extra=None):
    PROPS.clear(); F = Frame(cam); F.sky(T_['pano_r'] if view == 'front' else T_['pano'], gain=0.88)   # front views look back (-z): seam turned away
    # cabin box (drawn far -> near is handled by painter order below)
    planes = []
    def pl(name, O, U, V, gain=1.0):
        t, s = T_[name]; O = np.asarray(O, float); U = np.asarray(U, float) * s; V = np.asarray(V, float) * s
        ctr = O + U * t.w / 2 + V * t.h / 2; planes.append((np.linalg.norm(ctr - cam.C), lambda: F.plane(t, O, U, V, gain=gain)))
    pl('floor', [X0, 0, Z0], [1, 0, 0], [0, 0, 1], 0.9)
    pl('ceil', [X0, YC, Z0], [1, 0, 0], [0, 0, 1], 0.85)
    pl('back', [X0, YC, Z0], [1, 0, 0], [0, -1, 0], 0.85)
    pl('side', [X0, YC, Z0], [0, 0, 1], [0, -1, 0], 0.9); pl('side', [X1, YC, ZW], [0, 0, -1], [0, -1, 0], 0.9)
    if view == 'reverse' and cam.C[2] > ZW - 0.2:                                                    # wide reverse: room continues behind the camera
        pl('floor', [X0, 0, ZW], [1, 0, 0], [0, 0, 1], 0.9); pl('ceil', [X0, YC, ZW], [1, 0, 0], [0, 0, 1], 0.85)
        pl('side', [X0, YC, ZW], [0, 0, 1], [0, -1, 0], 0.9); pl('side', [X1, YC, ZW + 2.6], [0, 0, -1], [0, -1, 0], 0.9)
    if view != 'reverse':                                                                             # reverse = camera sits where the panel is, looking back at the pilots
        pl('wsc_in', [X0, YC, ZW], [1, 0, 0], [0, -1, 0], 1.0)
        pl('glare', [X0, PANEL_TOP, PANEL_Z], [1, 0, 0], [0, 0, 1], 0.9)
    for _, fn in sorted(planes, key=lambda p: -p[0]): fn()
    if view != 'reverse':
        pt, ps = T_['panel']; F.plane(pt, [X0, PANEL_TOP + 0.08, PANEL_Z], [ps, 0, 0], [0, -ps, 0], gain=1.0)
    items = []
    def add(P, fn): items.append((np.asarray(P, float), fn))
    seat_off = lambda P: np.asarray(P, float) + 0.14 * (np.asarray(P, float) - cam.C) * np.array([1, 0, 1]) / (np.linalg.norm((np.asarray(P, float) - cam.C)[[0, 2]]) + 1e-6)
    light_in = (0.96, 0.96, 0.98)
    for sx, cost, pose in ((-SEAT_X, 'Captain', rio), (SEAT_X, 'Co-pilot', cop)):
        P = np.array([sx, SEAT_Y, 0.0]); Ps = seat_off(P) * [1, 0, 1]
        add(Ps, lambda F, Ps=Ps: F.billboard(T_['seat'][0], T_['seat'][1], list(Ps), 1.3))
        if pose is not None: add(P, lambda F, P=P, cost=cost, pose=pose: person(F, cost, pose, P, cam, light_in))
        Pk = np.array([sx + np.sign(sx) * 0.42, 0.55, 0.15]); add(Pk, lambda F, Pk=Pk: F.billboard(T_['stick'][0], T_['stick'][1], list(Pk), 0.22))   # side-stick by the outer arm rest
    if extra:                                                                                         # someone standing in the cockpit (flight attendant)
        ec, ep, eP = extra; add(eP, lambda F: person(F, ec, ep, np.asarray(eP, float), cam, light_in))
    add([0, 0, 0.45], lambda F: F.billboard(T_['ped'][0], T_['ped'][1], [0, 0, 0.45], 0.62))
    add([0.12, 0.6, 0.3], lambda F: F.billboard(T_['cup'][0], T_['cup'][1], [0.12, 0.6, 0.3], 0.12))
    for P, fn in sorted(items, key=lambda it: -np.linalg.norm(it[0] - cam.C)): fn(F)
    if view == 'front':                                                                               # outside the nose looking in
        t, s = T_['wsc_out']; F.plane(t, [X1 + 2.5, YC + 2.5, ZW + 0.05], [-s, 0, 0], [0, -s, 0])
    x = F.post(focus, ap, fog_col=(0.85, 0.9, 1.0), fog_d=400, fog_max=0.0); x_pre = np.clip(x, 0, 1).copy()
    if glow:                                                                                          # sunlight spilling through the windscreen
        p, z = cam.proj(np.array([-0.6, 1.6, ZW + 0.3]))
        if z > 0:
            ov = np.zeros((H, W), np.float32); cv2.circle(ov, (int(p[0]), int(p[1])), 160, 1.0, -1); ov = cv2.GaussianBlur(ov, (0, 0), 180)
            x = x + glow * 0.35 * ov[..., None] * np.asarray((1.0, 0.95, 0.82), np.float32)
    if tilt:                                                                                          # plane tipping (alarm shots)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), tilt, 1.12); x = cv2.warpAffine(x, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        x_pre = cv2.warpAffine(x_pre, M, (W, H), borderMode=cv2.BORDER_REFLECT)                    # colour keeps follow the tilt (no ghost hats)
    x = ricks_tone.grade(np.clip(x, 0, 1), SITUATION)
    y = ricks_tone.match_final(sb.finish(x, bloom=0.3, vig=0.16, warm=0.04, cool=0.0, grain=0.7), SITUATION)
    return keep_props(cam, x_pre, keep_navy(x_pre, y), tilt)


def keep_props(cam, pre, y, tilt=0.0):
    """Held food keeps its own (pre-grade) colours: the day grade turns roast brown into neon orange."""
    if not PROPS: return y
    M = Frame(cam)
    for t, anc, P, h in PROPS: M.billboard(t, anc, P, h)
    m = np.clip(M.img.mean(2), 0, 1).astype(np.float32)
    if tilt: m = cv2.warpAffine(m, cv2.getRotationMatrix2D((W / 2, H / 2), tilt, 1.12), (W, H))
    m = m[..., None]
    scale = 1.0 if y.max() <= 1.5 else 255.0
    return (y * (1 - m) + np.clip(pre * 1.06, 0, 1) * scale * m).astype(y.dtype)


def keep_navy(pre, y):
    """The day grade lifts dark blue to lavender. Uniform navy keeps its own colour (same trick as the hair keep-colour)."""
    r, g, b = pre[..., 0], pre[..., 1], pre[..., 2]
    m = ((b > 0.04) & (b > r * 1.8) & (b > g * 1.3) & (pre.mean(2) < 0.4)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
    scale = 1.0 if y.max() <= 1.5 else 255.0
    navy = np.clip(pre * 1.18 + np.asarray((0.0, 0.01, 0.03), np.float32), 0, 1) * scale
    return (y * (1 - m) + navy * m).astype(y.dtype)


SIT_ARMS = dict(arm_l=(-112, 0.72, 0.22), arm_r=(-68, 0.72, 0.22))
SHOTS = {
    # shot 1 hook: through the windscreen, both pilots bite their chicken at the same time
    'E1_hook_both_eat_chicken': dict(cam=Cam([0.0, 1.4, 2.2], [0.0, 1.1, 0.0], 0, 60), view='reverse', focus=2.0, ap=0.8,
                                     rio=dict(legs='sit', eyes='half', mouth='O', hold='drumstick', arm_l=(-112, 0.72, 0.22), arm_r=(40, 0.5, 0.2)),
                                     cop=dict(legs='sit', eyes='half', mouth='O', hold='drumstick', arm_l=(-112, 0.72, 0.22), arm_r=(40, 0.5, 0.2))),
    # shot 3: two-shot from outside, whole nose + sky around it (a portrait frame can't hold both seats from inside)
    'E2_two_pilots_cockpit': dict(cam=Cam([0.0, 1.45, 2.4], [0.0, 1.0, 0.0], 0, 62), view='reverse', focus=2.2, ap=0.6,
                                  rio=dict(legs='sit', eyes='open', mouth='smile', look=-0.3, **SIT_ARMS), cop=dict(legs='sit', eyes='open', mouth='smile', look=0.3, **SIT_ARMS)),
    # shot 8: captain gets the chicken (camera where the panel is, looking back: seat + door behind him)
    'E3_captain_chicken_tray': dict(cam=Cam([-0.28, 1.42, 1.85], [-0.42, 1.05, 0.0], 0, 56), view='reverse', focus=1.85, ap=1.2,
                                    rio=dict(legs='sit', eyes='open', mouth='grin', brow=0.1, hold='tray_chicken', arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3)),
                                    cop=dict(legs='sit', eyes='open', mouth='line', look=-0.6, **SIT_ARMS)),
    # shot 10: 'weird rule, right?' shrug to camera
    'E4_rio_shrug_closeup': dict(cam=Cam([-0.44, 1.26, 1.3], [-0.48, 1.12, 0.0], 0, 56), view='reverse', focus=1.3, ap=2.0,
                                 rio=dict(legs='sit', eyes='half', mouth='flat', brows='one_up', arm_l=(150, 0.6, 0.45), arm_r=(30, 0.6, 0.45)),
                                 cop=dict(legs='sit', eyes='open', mouth='line', **SIT_ARMS)),
}


def uniform_sheet(out):
    BG = (226, 232, 240); TW, TH = 360, 640; tiles = []
    poses = [('Captain', dict(mouth='grin')), ('Captain', dict(arm_l=(-70, 0.45, 1.1), arm_r=(-110, 0.45, 1.1), eyes='half', mouth='smirk')),
             ('Captain', dict(arm_r=(70, 0.75, 0.25), mouth='grin', arm_l=(-110, 0.72))), ('Captain', dict(hold='tray_chicken', arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3), mouth='smile')),
             ('Co-pilot', dict(mouth='smile')), ('Co-pilot', dict(hold='tray_pasta', arm_l=(-30, 0.55, 0.3), arm_r=(-150, 0.55, 0.3), mouth='smile'))]
    for c, kw in poses:
        t, _ = S.milo_sprite(S.COST[c], **kw); p = t.pyr[0].astype(np.float32); a = p[..., 3:] / 255
        rgb = (p[..., :3] + (1 - a) * np.array(BG)).clip(0, 255).astype(np.uint8)
        ys, xs = np.nonzero(a[..., 0] > 0.05); rgb = rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = min((TW - 20) / rgb.shape[1], (TH - 30) / rgb.shape[0]); im = cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        tile = np.full((TH, TW, 3), BG, np.uint8); y0 = TH - im.shape[0] - 10; x0 = (TW - im.shape[1]) // 2; tile[y0:y0 + im.shape[0], x0:x0 + im.shape[1]] = im
        tiles.append(tile)
    cv2.imwrite(os.path.join(out, 'uniform_sheet.jpg'), cv2.cvtColor(np.hstack(tiles), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True)
    uniform_sheet(out); build(); ims = []
    only = sys.argv[2:] or list(SHOTS)
    for name in only:
        sh = SHOTS[name]
        img = render(sh['cam'], sh['rio'], sh['cop'], sh['view'], sh['focus'], sh['ap'], sh.get('glow', 1.0), sh.get('tilt', 0.0))
        img = __import__('ricks_match').u8(img); cv2.imwrite(os.path.join(out, name + '.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92]); ims.append(img); print(name, flush=True)
    if len(ims) > 1:
        sheet = np.hstack([cv2.resize(i, (540, 960), interpolation=cv2.INTER_AREA) for i in ims])
        cv2.imwrite(os.path.join(out, 'cockpit_sheet.jpg'), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])

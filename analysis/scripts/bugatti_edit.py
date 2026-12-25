#!/usr/bin/env python3
"""Bugatti thief Short edit: joins the Blender frames (blender/bugatti_anim.py), grades them like the approved stills
(postgrade S-curve + colour + vignette, bloom), upscales to 1080x1920, short dissolves / whips between sets, then mixes
the voice + music bed ~20 dB under + SFX on on-screen actions only. Loudness -14 LUFS. Captions OFF.
    python bugatti_edit.py            -> rio_clips/bugatti_scene/video/bugatti_rio_v1.mp4
    python bugatti_edit.py --audio    rebuild the sound only
"""
import os, sys, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = '/tmp/claude-0/s/543218172822/scratchpad/bug_anim'; SCR = '/tmp/claude-0/s/543218172822/scratchpad/bug_edit'
OUT = os.path.join(A, 'rio_clips/bugatti_scene/video/bugatti_rio_v1.mp4')
VOICE = os.path.join(A, 'rio_clips/voice/bugatti_rio_v2_fast.mp3')   # user: 'Voice need previous': new Rio take, no pitch change, fitted to the old timings
SFXD = os.path.join(A, 'rio_clips/sfx'); FPS, SR, W, H = 30, 44100, 1080, 1920
DISS = 8; G = {}

# same list as bugatti_anim.SHOTS (name, set, t0, t1, transition-out)
SHOTS = [('hook', 'night', 0.0, 2.9, 'cut'), ('times', 'garage', 2.9, 4.1, 'cut'), ('back', 'night', 4.1, 6.9, 'cut'), ('police', 'living', 6.9, 9.1, 'cut'),
         ('report', 'day', 9.1, 10.4, 'move'), ('washed', 'day', 10.4, 13.0, 'cut'), ('fresh', 'fresh', 13.0, 14.0, 'cut'), ('vanish', 'morning', 14.0, 16.4, 'dissolve'),
         ('nightback', 'night', 16.4, 18.3, 'cut'), ('gate', 'day', 18.3, 21.1, 'move'), ('remote', 'day', 21.1, 22.8, 'cut'), ('gps', 'gps', 22.8, 24.8, 'cut'),
         ('hotel', 'bed', 24.8, 26.5, 'whip'), ('cafe', 'fork', 26.5, 27.3, 'whip'), ('airport', 'plane', 27.3, 27.8, 'dissolve'), ('dentist', 'tooth', 27.8, 31.2, 'cut'),
         ('guards', 'day', 31.2, 34.2, 'dissolve'), ('gone', 'morning', 34.2, 35.6, 'move'), ('coffee', 'morning', 35.6, 38.5, 'cut'), ('driver', 'day', 38.5, 42.0, 'cut'),
         ('service', 'garage', 42.0, 44.8, 'dissolve'), ('day365', 'morning', 44.8, 48.0, 'cut'), ('envelope', 'env', 48.0, 53.5, 'move'), ('card', 'env', 53.5, 55.5, 'cut'),
         ('laptop', 'living', 55.5, 59.8, 'move'), ('photo', 'living', 59.8, 62.0, 'cut'), ('shock', 'living', 62.0, 63.1, 'end')]
N = int(63.1 * FPS)
V2 = '--v2' in sys.argv
if V2:                                                   # v2: face-tracking camera test (blender/bugatti_anim2.py)
    END = float(sys.argv[sys.argv.index('--v2') + 1])
    FR = '/tmp/claude-0/s/543218172822/scratchpad/bug2'; SCR = '/tmp/claude-0/s/543218172822/scratchpad/bug2_edit'
    OUT = os.path.join(A, 'rio_clips/bugatti_scene/video/bugatti_rio_v2_test.mp4')
    SHOTS = [('wheel', 'day', 0.0, 1.4, 'cut'), ('driver', 'day', 1.4, 2.9, 'cut'), ('counter', 'day', 2.9, 4.1, 'dissolve'),
             ('nightthief', 'night', 4.1, 5.6, 'cut'), ('gauge', 'gauge', 5.6, 6.9, 'cut'), ('police', 'day', 6.9, 9.1, 'cut')]
    N = int(END * FPS)
V3 = '--v3' in sys.argv
if V3:                                                   # v3: camera travels, real nozzle and phone, loud SFX (blender/bugatti_anim3.py)
    END = float(sys.argv[sys.argv.index('--v3') + 1])
    FR = '/tmp/claude-0/s/543218172822/scratchpad/bug3'; SCR = '/tmp/claude-0/s/543218172822/scratchpad/bug3_edit'
    OUT = os.path.join(A, 'rio_clips/bugatti_scene/video/bugatti_rio_v4_test.mp4')
    SHOTS = [('hook', 'night', 0.0, 1.25, 'travel'), ('driver', 'night', 1.25, 2.9, 'travel'), ('counter', 'night', 2.9, 4.1, 'travel'),
             ('back', 'night', 4.1, 5.6, 'dissolve'), ('fuel', 'night', 5.6, 6.9, 'dissolve'), ('police', 'day', 6.9, 9.1, 'end')]
    N = int(END * FPS)
FULL = '--full' in sys.argv
if FULL:                                                 # full 63 s in the approved v4 style (blender/bugatti_anim4.py); same frame folder as the test
    V3 = True
    FR = '/tmp/claude-0/s/543218172822/scratchpad/bug3'; SCR = '/tmp/claude-0/s/543218172822/scratchpad/bug4_edit'
    OUT = os.path.join(A, 'rio_clips/bugatti_scene/video/bugatti_rio_full.mp4')
    _IN = [('hook', 'night', 0.0, 1.25, None), ('driver', 'night', 1.25, 2.9, 'travel'), ('counter', 'night', 2.9, 4.1, 'travel'), ('back', 'night', 4.1, 5.6, 'travel'),
           ('fuel', 'night', 5.6, 6.9, 'dissolve'), ('police', 'day', 6.9, 9.1, 'dissolve'), ('report', 'day', 9.1, 10.4, 'travel'), ('washed', 'day', 10.4, 12.85, 'travel'),
           ('fresh', 'day', 12.85, 13.95, 'travel'), ('vanish', 'morning', 13.95, 16.3, 'dissolve'), ('nightback', 'night', 16.3, 18.25, 'dissolve'),
           ('gate', 'day', 18.25, 21.1, 'dissolve'), ('remote', 'morning', 21.1, 22.75, 'dissolve'), ('gps', 'day', 22.75, 24.75, 'dissolve'),
           ('warehouse', 'places', 24.75, 25.8, 'dissolve'), ('hotel', 'places', 25.8, 26.8, 'dissolve'), ('cafe', 'places', 26.8, 27.5, 'dissolve'),
           ('airport', 'places', 27.5, 28.3, 'dissolve'), ('dentist', 'places', 28.3, 31.2, 'dissolve'), ('guards', 'day', 31.2, 34.1, 'dissolve'),
           ('gone', 'morning', 34.1, 35.55, 'dissolve'), ('coffee', 'morning', 35.55, 38.6, 'travel'), ('suit', 'morning', 38.6, 41.95, 'travel'),
           ('service', 'garage', 41.95, 44.75, 'dissolve'), ('day365', 'morning', 44.75, 47.95, 'dissolve'), ('envelope', 'day', 47.95, 53.45, 'dissolve'),
           ('card', 'day', 53.45, 55.45, 'travel'), ('laptop', 'living', 55.45, 59.8, 'dissolve'), ('photo', 'living', 59.8, 62.2, 'travel'), ('shock', 'living', 62.2, 63.1, 'travel')]
    SHOTS = [(n, st, a, b, (_IN[k + 1][4] if k + 1 < len(_IN) else 'end')) for k, (n, st, a, b, _) in enumerate(_IN)]
    N = int(63.1 * FPS)
def f_(t): return int(round(t * FPS))


def grade(x):
    """Same look as the approved stills: ship3d.postgrade + scenes5.bloom."""
    x = x.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.14 + 0.5, 0, 1); x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.05, 0, 1)
    if 'vig' not in G:
        h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / w, (yy - h / 2) / h); G['vig'] = (1 - 0.35 * np.clip(r - 0.3, 0, 1))[..., None]
    x *= G['vig']
    br = np.clip((x.max(2, keepdims=True) - 0.78) / 0.22, 0, 1) * x
    b1 = cv2.GaussianBlur(br, (0, 0), 0.035 * x.shape[0]); b2 = cv2.GaussianBlur(br, (0, 0), 0.009 * x.shape[0] + 1)
    return 1 - (1 - x) * (1 - np.clip(0.55 * (b1 * 1.6 + b2 * 0.8), 0, 1))


def frame(f):
    c = G.setdefault('cache', {})
    if f in c: return c[f]
    im = cv2.imread(os.path.join(FR, f'{f:04d}.png'))
    if im is None: im = cv2.imread(os.path.join(FR, f'{f:04d}.jpg'))                 # frames from helper sessions
    if im is None: im = np.zeros((960, 540, 3), np.uint8)
    if FULL and f >= 1663: im = (im.astype(np.float32) * 0.78).astype(np.uint8)        # living room: bright warm room, keep it from washing out white
    if FULL and 1258 <= f < 1343: im = (im.astype(np.float32) * 0.8).astype(np.uint8)        # new bright workshop: match the other sets, no white floor
    y = cv2.resize(grade(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)), (W, H), interpolation=cv2.INTER_CUBIC)
    y = np.clip(y * 1.3 - cv2.GaussianBlur(y, (0, 0), 1.6) * 0.3, 0, 1)
    c[f] = y
    if len(c) > 12: c.pop(next(iter(c)))
    return y


# number pop-ups (user: numbers OK, still no words/names): (text, t_in, t_out, y as fraction of height, colour)
POPS = [('365', 1.9, 2.9, 0.18, (255, 255, 255)), ('7:00', 14.6, 16.0, 0.16, (255, 255, 255)), ('8:00', 16.5, 17.9, 0.16, (255, 214, 90)),
        ('$50,000', 19.3, 20.8, 0.16, (255, 214, 90)), ('45', 29.1, 30.6, 0.16, (255, 255, 255)), ('365', 45.3, 46.7, 0.18, (255, 255, 255)),
        ('$10,000', 52.2, 53.4, 0.18, (120, 230, 140)), ('4,000 ★★★★★', 57.9, 59.6, 0.16, (255, 214, 90))]
if V2:
    POPS = [('1', 2.95, 3.2, 0.16, (255, 255, 255)), ('30', 3.2, 3.45, 0.16, (255, 255, 255)), ('100', 3.45, 3.7, 0.16, (255, 255, 255)),
            ('200', 3.7, 3.9, 0.16, (255, 255, 255)), ('365', 3.9, 4.1, 0.16, (255, 214, 90))]
POPS = []  # user 2026-12-24: "Don't add number in scene"
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'


def pop_img(text, col):
    key = ('pop', text)
    if key in G: return G[key]
    from PIL import Image, ImageDraw, ImageFont
    fs = 300 if len(text) <= 4 else 210
    ft = ImageFont.truetype(FONT, fs); star = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(fs * 0.8))
    parts = text.split(' ', 1); im = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    widths = [d.textlength(parts[0], font=ft)] + ([d.textlength(' ' + parts[1], font=star)] if len(parts) > 1 else [])
    x = (W - sum(widths)) / 2; y = 260
    for k, (txt, fnt) in enumerate(((parts[0], ft),) + (((' ' + parts[1], star),) if len(parts) > 1 else ())):
        d.text((x + 8, y + 10), txt, font=fnt, fill=(0, 0, 0, 120), anchor='lm')                       # soft drop shadow
        d.text((x, y), txt, font=fnt, fill=col + (255,), anchor='lm', stroke_width=20, stroke_fill=(20, 20, 24, 255))
        x += widths[k]
    a = np.asarray(im).astype(np.float32) / 255; G[key] = a; return a


def add_pops(y, f):
    t = f / FPS
    for text, t0, t1, yy, col in POPS:
        if not (t0 <= t < t1): continue
        a = pop_img(text, col); k = (t - t0) * FPS; ko = (t1 - t) * FPS
        sc = 1.0 + 0.35 * np.exp(-k / 2.5) * np.cos(k * 0.9) if k < 10 else 1.0                         # pop in with a small overshoot
        if ko < 4 and t1 - t0 > 0.5: sc *= ko / 4                                                                          # shrink out
        if sc <= 0.05: continue
        h0, w0 = a.shape[:2]; img = cv2.resize(a, (max(1, int(w0 * sc)), max(1, int(h0 * sc))), interpolation=cv2.INTER_LINEAR)
        h1, w1 = img.shape[:2]; cx, cy = W // 2, int(yy * H)
        x0, y0 = cx - w1 // 2, cy - h1 // 2; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w1), min(H, y0 + h1)
        if xb <= xa or yb <= ya: continue
        src = img[ya - y0:yb - y0, xa - x0:xb - x0]; al = src[..., 3:4]
        y[ya:yb, xa:xb] = y[ya:yb, xa:xb] * (1 - al) + src[..., :3] * al
    return y


def compose(f):
    y = frame(f); i = max(j for j, s in enumerate(SHOTS) if f_(s[2]) <= f)
    if i > 0:
        pn, pst, p0, p1, ptr = SHOTS[i - 1]; k = f - f_(SHOTS[i][2])
        if ptr in ('dissolve', 'whip') and k < DISS:
            a = frame(f_(p1) - 1); w = (k + 1) / (DISS + 1); w = w * w * (3 - 2 * w)
            if ptr == 'whip':
                kk = int(60 * (1 - w)) * 2 + 1; a = cv2.blur(a, (kk, 1)); y = cv2.blur(y, (int(60 * (1 - w)) + 1, 1))
            y = a * (1 - w) + y * w
        if ptr == 'travel' and abs(k + 0.5) < 4:                 # smear at peak travel speed (Ricks: blurred in-between frames)
            nb = [frame(g) for g in (f - 1, f + 1) if 0 <= g < N]; y = (y * 2 + sum(nb)) / (2 + len(nb))
    if i + 1 < len(SHOTS) and SHOTS[i][4] == 'travel' and 0 < f_(SHOTS[i + 1][2]) - f <= 3:
        nb = [frame(g) for g in (f - 1, f + 1) if 0 <= g < N]; y = (y * 2 + sum(nb)) / (2 + len(nb))
    if V3: y = np.where(y > 0.86, 0.86 + (y - 0.86) * 0.45, y)         # soft highlight knee: no clipped windows (<2%)
    y = add_pops(np.array(y, copy=True), f)
    return (np.clip(y, 0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ sound: on-screen actions only
def load(name):
    if name in G.setdefault('snd', {}): return G['snd'][name]
    from scipy.io import wavfile
    os.makedirs(SCR, exist_ok=True); wv = os.path.join(SCR, f'_{name}.wav')
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(SFXD, name + '.mp3'), '-ac', '1', '-ar', str(SR), wv], check=True)
    _, x = wavfile.read(wv); x = x.astype(np.float64) / 32767; x /= np.abs(x).max() + 1e-9
    on = np.argmax(np.abs(x) > 0.05); x = x[max(0, on - int(0.004 * SR)):]
    G['snd'][name] = x; return x


def events():
    return [  # time s, sound, gain, max length s
        (0.3, 'car_in', 0.45, 2.4), (1.4, 'wink', 0.5, 0.5),                          # hook: engine idle, thief waves
        (4.2, 'car_in', 0.8, 2.6),                                                    # car drives back in
        (7.0, 'phone_ring', 0.6, 1.4),                                                # she calls the police
        (9.4, 'car_in', 0.7, 1.4), (10.1, 'gasp', 0.45, 1.0),                         # car rolls in behind the officer
        (11.0, 'sparkle', 0.6, 1.5), (12.4, 'sparkle', 0.45, 1.2), (13.1, 'ding', 0.35, 0.8),
        (15.6, 'car_out', 0.9, 1.5),                                                  # vanished
        (16.6, 'car_in', 0.75, 2.0),                                                  # back at eight
        (18.7, 'clang', 0.55, 1.2), (20.3, 'ding', 0.35, 0.8),                        # new gate shuts
        (21.85, 'remote_gate', 0.85, 1.5), (22.1, 'gasp', 0.55, 1.2),                 # thief's own remote
        (23.0, 'ding', 0.25, 0.6),                                                    # tracker LED
        (24.8, 'car_in', 0.35, 1.6), (27.3, 'airport', 0.5, 0.6),
        (29.8, 'ding', 0.4, 0.8),                                                     # dentist grin
        (34.25, 'popup', 0.4, 0.8), (36.8, 'slurp', 0.6, 0.9), (37.9, 'bite', 0.6, 0.7),
        (41.2, 'wink', 0.5, 0.5), (42.9, 'clang', 0.35, 0.6), (43.6, 'tray_clack', 0.4, 0.5),
        (46.9, 'gasp', 0.5, 1.2), (48.9, 'envelope', 0.6, 1.2), (50.2, 'sparkle', 0.45, 1.2),
        (54.0, 'sparkle', 0.4, 1.0), (60.4, 'click', 0.8, 0.6), (61.6, 'popup', 0.45, 0.8), (62.1, 'gasp', 0.7, 1.0),
    ]


def events_v2():
    return [(0.05, 'car_in', 0.7, 1.4), (1.5, 'wink', 0.45, 0.5), (2.95, 'popup', 0.35, 0.3), (3.45, 'popup', 0.35, 0.3), (3.9, 'ding', 0.4, 0.6),
            (4.2, 'car_in', 0.6, 1.4), (5.0, 'wink', 0.5, 0.5), (5.9, 'click', 0.5, 0.4), (6.3, 'ding', 0.4, 0.6), (7.0, 'phone_ring', 0.6, 1.4)]
if V2: events = events_v2
def events_v3():                                         # user: "sound effects add" -> every key action audible
    return [(0.0, 'boom', 1.0, 1.5), (0.05, 'car_launch', 1.0, 3.0), (1.0, 'whoosh', 0.6, 0.8), (2.75, 'whoosh', 0.55, 0.8),
            (2.95, 'popup', 0.8, 0.3), (3.35, 'popup', 0.8, 0.3), (3.75, 'popup', 0.8, 0.3),
            (4.1, 'car_arrive', 1.0, 2.0), (5.15, 'wink', 0.7, 0.5), (5.6, 'fuel_fill', 1.0, 1.3), (6.7, 'ding', 0.6, 0.6),
            (7.0, 'phone_ring', 0.9, 1.6)]
if V3: events = events_v3
def events_full():                                       # every key action audible, sparse (Ricks): v3 hook block + one sound per story beat
    return events_v3() + [
        (10.3, 'car_arrive', 0.9, 1.6), (11.2, 'sparkle', 0.8, 1.2), (11.75, 'whoosh', 0.45, 0.6), (13.0, 'sparkle', 0.6, 1.0),
        (13.95, 'whoosh', 0.4, 0.6), (15.6, 'car_launch', 1.0, 1.6), (15.75, 'gasp', 0.6, 1.0),
        (16.35, 'car_arrive', 1.0, 1.8), (17.45, 'wink', 0.6, 0.5),
        (18.4, 'clang', 0.7, 1.2), (19.7, 'ding', 0.5, 0.7),
        (21.95, 'click', 0.9, 0.4), (22.05, 'remote_gate', 0.9, 1.4),
        (23.0, 'ding', 0.35, 0.5), (23.5, 'ding', 0.3, 0.5),
        (24.75, 'whoosh', 0.6, 0.7), (25.8, 'whoosh', 0.6, 0.6), (26.8, 'whoosh', 0.6, 0.6), (27.5, 'airport', 0.7, 0.8), (28.3, 'whoosh', 0.6, 0.6),
        (29.6, 'ding', 0.4, 0.6),
        (32.3, 'boots', 0.7, 0.8), (34.1, 'whoosh', 0.5, 0.7), (35.0, 'popup', 0.6, 0.5),
        (36.8, 'slurp', 0.8, 0.9), (37.9, 'bite', 0.8, 0.7),
        (40.3, 'wink', 0.6, 0.5), (41.1, 'click', 0.7, 0.4),
        (42.0, 'whoosh', 0.45, 0.6), (42.9, 'clang', 0.5, 0.6), (43.6, 'tray_clack', 0.5, 0.5), (44.2, 'drip', 0.6, 0.6),
        (47.0, 'gasp', 0.8, 1.2),
        (48.9, 'envelope', 0.8, 1.2), (50.0, 'popup', 0.5, 0.4), (50.7, 'popup', 0.5, 0.4), (51.6, 'popup', 0.5, 0.4), (52.3, 'sparkle', 0.6, 1.0),
        (54.0, 'sparkle', 0.5, 1.0),
        (57.0, 'click', 0.5, 0.3), (58.8, 'ding', 0.45, 0.6), (60.4, 'click', 0.9, 0.4), (61.4, 'popup', 0.6, 0.5), (62.2, 'boom', 0.7, 1.2), (62.25, 'gasp', 0.9, 1.0)]
if FULL: events = lambda: [e for e in events_full() if e[1] != 'whoosh']   # tips video: Ricks has no whoosh on cuts or camera moves


def audio(total):
    import pilots_video as PVa
    from scipy.io import wavfile
    n = int(total * SR); os.makedirs(SCR, exist_ok=True); vw = os.path.join(SCR, '_voice.wav')
    if not os.path.exists(vw): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), vw], check=True)
    _, v = wavfile.read(vw); v = v.astype(np.float64) / 32767; v = np.pad(v, (0, max(0, n - len(v))))[:n]
    bed = PVa.music(total) * 0.045; fx = np.zeros(n)                               # music ~20 dB under the voice
    for at, nm, g, ln in events():
        x = load(nm)[:int(ln * SR)].copy(); fd = min(len(x), int(0.06 * SR)); x[-fd:] *= np.linspace(1, 0, fd)
        s0 = int(at * SR); e = min(n, s0 + len(x))
        if s0 < n: fx[s0:e] += x[:e - s0] * g * (0.85 if V3 else 0.42)
    duck = np.convolve(np.abs(v), np.ones(2205) / 2205, 'same'); duck = 1 - 0.45 * np.clip(duck / 0.08, 0, 1)
    mix = v + bed * duck + fx * (np.sqrt(duck) if V3 else duck); mix /= np.abs(mix).max() * 1.05
    wav = os.path.join(SCR, '_audio.wav')
    wavfile.write(wav, SR, (np.stack([mix, np.roll(mix, int(0.008 * SR))], 1) * 32767).astype(np.int16)); return wav


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True); os.makedirs(SCR, exist_ok=True)
    miss = [f for f in range(N) if not any(os.path.exists(os.path.join(FR, f'{f:04d}.{e}')) for e in ('png', 'jpg'))]
    if miss: print('missing frames:', len(miss), miss[:10])
    wav = audio(N / FPS); tmp = os.path.join(SCR, 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                          '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(compose(f).tobytes())
        if f % 300 == 0: print('frame', f, flush=True)
    p.stdin.close(); p.wait(); os.replace(tmp, OUT); print(OUT)


def remux():
    wav = audio(N / FPS); tmp = os.path.join(SCR, 'remux.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', OUT, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT); print(OUT)


if __name__ == '__main__':
    remux() if '--audio' in sys.argv else main()

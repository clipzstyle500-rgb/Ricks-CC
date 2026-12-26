#!/usr/bin/env python3
"""Bridge Short v5 edit: joins the Blender frames (bridge_anim.py, real 3D camera travel in every shot), grades them like
the plates (S-curve, colour, vignette, bloom), upscales to 1080x1920, adds short dissolves between sets/time jumps and
whips, then mixes voice + music bed + ambience + SFX ON ACTIONS (each boot step, snap, crash, splash, heads popping up,
drips, swing creak, whistle, horse, gasps, laughs). No sound on transitions. Captions OFF.
    python bridge_edit_v5.py            -> rio_clips/bridge_scene/video/bridge_rio_v5_travel.mp4
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = '/tmp/claude-0/s/543218172822/scratchpad/anim'; SCR = '/tmp/claude-0/s/543218172822/scratchpad/edit_v5'
OUT = os.path.join(A, 'rio_clips/bridge_scene/video/bridge_rio_v6.mp4')
VOICE = os.path.join(A, 'rio_clips/voice/bridge_rio_fast.mp3')   # user: 'voice bad, replace my previous voice' -> back to the original fast Rio voice, no pitch shift
SFXD = os.path.join(A, 'rio_clips/sfx'); FPS, SR, W, H = 30, 44100, 1080, 1920
DISS = 6


def shots():
    import csv
    rows = list(csv.DictReader(open(os.path.join(A, 'rio_clips/bridge_scene/shot_list_v3.csv'))))
    return [(r['fn'], int(round(float(r['start_s']) * FPS)), int(round(float(r['end_s']) * FPS)), r['transition_out']) for r in rows]


SETS = {'14': 'bolt', '20': 'dusk', '29': 'london'}


def grade(x):
    """v6 (comparison pass 2026-12-22): softer contrast, lifted blacks, rolled-off highlights so the sky is not burnt
    (hits: black level L 1-16, clipped white < 3 %), less saturation (one colour was filling 64-79 % of the frame)."""
    x = x.astype(np.float32) / 255
    x = np.clip((x - 0.5) * 1.05 + 0.5, 0, 1); x = x * x * (3 - 2 * x) * 0.18 + x * 0.82
    g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.10, 0, 1)
    if 'vig' not in G:
        h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / w, (yy - h / 2) / h); G['vig'] = (1 - 0.30 * np.clip(r - 0.3, 0, 1))[..., None]
    x *= G['vig']
    br = np.clip((x.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * x
    b1 = cv2.GaussianBlur(br, (0, 0), 0.035 * x.shape[0]); b2 = cv2.GaussianBlur(br, (0, 0), 0.009 * x.shape[0] + 1)
    x = 1 - (1 - x) * (1 - np.clip(0.35 * (b1 * 1.6 + b2 * 0.8), 0, 1))
    k = 0.80; x = np.where(x > k, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k) * 1.6)) / (1 - np.exp(-1.6)) * 0.97, x)   # highlight roll-off
    x = 0.035 + x * 0.955                                                                                          # lift blacks
    return x


G = {}


def frame(f):
    if f in G.get('cache', {}): return G['cache'][f]
    p = os.path.join(FR, f'{f:04d}.png'); im = cv2.imread(p)
    if im is None: im = np.zeros((960, 540, 3), np.uint8)
    x = grade(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)); meta = {}
    if os.path.exists(p[:-4] + '.json'): meta = json.load(open(p[:-4] + '.json')).get('post', {})
    if meta.get('red'): x = np.clip(x + np.array([meta['red'], -meta['red'] * 0.3, -meta['red'] * 0.3]), 0, 1)
    y = cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC)
    y = np.clip(y * 1.35 - cv2.GaussianBlur(y, (0, 0), 1.6) * 0.35, 0, 1)                 # light sharpen after the upscale
    c = G.setdefault('cache', {}); c[f] = (y, meta)
    if len(c) > 12: c.pop(next(iter(c)))
    return c[f]


def compose(sh, f):
    """Frame f with transitions: move-cuts inside one set are already one continuous 3D camera move."""
    y, meta = frame(f); i = max(j for j, s in enumerate(sh) if s[1] <= f); name, f0, f1, tr = sh[i]
    if False and meta.get('moveblur', 0) > 0.05:                             # Ricks rule: no motion blur on travels                                       # travel between shots: camera motion blur
        p, _ = frame(max(f - 1, 0)); y = y * (1 - 0.45 * meta['moveblur']) + p * 0.45 * meta['moveblur']
    if i > 0:
        pn, p0, p1, ptr = sh[i - 1]; k = f - f0
        cross = ptr in ('dissolve', 'whip') or SETS.get(pn, 'day') != SETS.get(name, 'day')
        if cross and k < DISS:
            a, _ = frame(p1 - 1); w = (k + 1) / (DISS + 1); w = w * w * (3 - 2 * w)
            if ptr == 'whip':
                kk = int(60 * (1 - w)) * 2 + 1; a = cv2.blur(a, (kk, 1)); y = cv2.blur(y, (int(60 * (1 - w)) + 1, 1))
            y = a * (1 - w) + y * w
    return (np.clip(y, 0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ sound: everything sits on an on-screen action
def load(name):
    if name in G.setdefault('snd', {}): return G['snd'][name]
    from scipy.io import wavfile
    os.makedirs(SCR, exist_ok=True); wv = os.path.join(SCR, f'_{name}.wav')
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(SFXD, name + '.mp3'), '-ac', '1', '-ar', str(SR), wv], check=True)
    _, x = wavfile.read(wv); x = x.astype(np.float64) / 32767; x /= np.abs(x).max() + 1e-9
    if name not in ('river', 'town', 'dusk_amb'):                      # start exactly on the hit
        on = np.argmax(np.abs(x) > 0.08); x = x[max(0, on - int(0.004 * SR)):]
    G['snd'][name] = x; return x


def steps(t0, t1, per, g, rr, crowd=True, loose=False):
    ev, t = [], t0
    while t < t1:
        tt = t + (rr.uniform(-0.12, 0.12) if loose else 0)
        ev.append((tt, 'step', g * rr.uniform(0.85, 1.0), 0.5))
        if crowd: ev += [(tt + rr.uniform(0.008, 0.03), 'step', g * 0.55, 0.5), (tt + rr.uniform(0.03, 0.06), 'step', g * 0.35, 0.5)]
        t += per if not loose else per * rr.uniform(0.4, 0.8)
    return ev


def events():
    rr = np.random.default_rng(4); E = []
    # hook: marching -> creak -> snap + crash -> gasp -> big splash
    E += steps(0.0, 0.62, 0.41, 0.8, rr) + [(0.45, 'creak', 0.6, 1.0), (0.6, 'bolt_snap', 0.6, 0.8), (0.62, 'crash', 0.9, 2.0),
                                           (0.78, 'gasp', 0.6, 1.4), (1.45, 'splash', 1.0, 2.6)]
    E += [(2.6, 'popup', 0.7, 2.5)]
    E += steps(4.0, 8.45, 0.41, 0.4, rr)                                  # column on the bank / tower
    E += [(8.5, 'horse', 0.8, 2.8)]
    E += steps(11.23, 13.3, 0.41, 0.7, rr)
    E += [(b, 'step', 1.0, 0.5) for b in (13.32, 13.72, 14.10, 14.56)] + [(b + 0.02, 'step', 0.7, 0.5) for b in (13.32, 13.72, 14.10, 14.56)]
    E += steps(14.97, 19.55, 0.41, 0.6, rr) + [(18.2 + 0.82 * k, 'creak', 0.35 + 0.05 * k, 0.9) for k in range(2)]
    E += steps(19.6, 22.4, 0.41, 0.55, rr) + [(19.75, 'laugh', 0.55, 1.8), (20.9, 'whistle', 0.55, 1.6)]
    E += steps(22.43, 24.85, 0.36, 0.95, rr) + [(22.7 + 0.82 * k, 'creak', 0.5 + 0.06 * k, 0.9) for k in range(3)] + [(23.0, 'laugh', 0.45, 1.6)]
    E += [(24.95, 'creak', 0.55, 0.8), (25.72, 'bolt_snap', 0.9, 0.9), (25.75, 'clang', 0.8, 1.6)]
    E += steps(26.03, 26.3, 0.41, 0.6, rr) + [(26.3, 'crash', 1.0, 2.0), (26.35, 'gasp', 0.7, 1.4), (27.7, 'splash', 1.0, 2.8)]
    E += [(28.5, 'popup', 0.75, 2.5), (30.05, 'popup', 0.6, 1.2)]
    E += [(31.9, 'drip', 0.7, 3.0), (34.3, 'drip', 0.5, 2.0)]
    E += [(36.6 + 1.6 * k, 'creak', 0.3, 1.2) for k in range(2)]
    E += [(39.98 + 1.1 * k, 'swing', 0.35 + 0.03 * k, 1.0) for k in range(3)]
    E += steps(43.12, 44.8, 0.41, 0.85, rr)
    E += steps(44.82, 46.95, 0.41, 0.8, rr) + [(45.2 + 0.82 * k, 'creak', 0.45 + 0.05 * k, 0.9) for k in range(2)]
    E += steps(46.97, 49.3, 0.41, 0.95, rr) + [(47.3 + 0.82 * k, 'creak', 0.6 + 0.05 * k, 0.9) for k in range(3)] + [(47.8, 'gasp', 0.55, 1.4)]
    E += [(51.0, 'officer_whistle', 0.7, 0.8)] + steps(51.8, 55.35, 0.5, 0.35, rr, crowd=True, loose=True)
    E += steps(55.4, 59.9, 0.5, 0.25, rr, crowd=True, loose=True)
    E += steps(59.98, 62.55, 0.4, 0.6, rr, crowd=False) + [(61.7, 'creak', 0.55, 1.2), (62.95, 'wink', 0.55, 0.5)]
    return E


# Ambience beds (river/dusk/town hiss) removed on review: "Background noise clear". Only voice, music and action SFX stay.
BEDS = []


def audio(total):
    import bridge_video_3d as BV, pilots_video as PVa
    from scipy.io import wavfile
    n = int(total * SR); vw = os.path.join(SCR, '_voice_fast.wav'); os.makedirs(SCR, exist_ok=True)
    if not os.path.exists(vw):   # v6: voice raised 2 semitones (165 -> ~196 Hz, the picked Rio voice 2 / Ricks ~200 Hz), formants kept, a bit brighter
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), vw], check=True)
    _, v = wavfile.read(vw)
    v = v.astype(np.float64) / 32767; v = np.pad(v, (0, max(0, n - len(v))))[:n]
    bed = PVa.music(total) * 0.045; fx = np.zeros(n); amb = np.zeros(n)   # v6: music ~20 dB under the voice (hits 17-25 dB; was 16 dB)
    for t0, t1, nm, g in BEDS:
        x = load(nm); s0, s1 = int(t0 * SR), min(n, int(t1 * SR)); L = s1 - s0; seg = np.resize(x, L).copy()
        fd = min(L // 2, int(0.25 * SR)); seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd); amb[s0:s1] += seg * g
    for at, nm, g, ln in events():
        x = load(nm)[:int(ln * SR)].copy(); fd = min(len(x), int(0.06 * SR)); x[-fd:] *= np.linspace(1, 0, fd)
        s0 = int(at * SR); e = min(n, s0 + len(x))
        if s0 < n: fx[s0:e] += x[:e - s0] * g * 0.42
    duck = np.convolve(np.abs(v), np.ones(2205) / 2205, 'same'); duck = 1 - 0.45 * np.clip(duck / 0.08, 0, 1)   # SFX dip under the words
    mix = v + bed * duck + (fx + amb) * duck; mix /= np.abs(mix).max() * 1.05
    wav = os.path.join(SCR, '_audio.wav'); os.makedirs(SCR, exist_ok=True)
    wavfile.write(wav, SR, (np.stack([mix, np.roll(mix, int(0.008 * SR))], 1) * 32767).astype(np.int16)); return wav


def main():
    sh = shots(); N = sh[-1][2]; total = N / FPS; os.makedirs(SCR, exist_ok=True)
    miss = [f for f in range(N) if not os.path.exists(os.path.join(FR, f'{f:04d}.png'))]
    if miss: print('missing frames:', len(miss), miss[:10])
    wav = audio(total); tmp = os.path.join(SCR, 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(compose(sh, f).tobytes())
        if f % 300 == 0: print('frame', f, flush=True)
    p.stdin.close(); p.wait(); print(OUT)


def remux():
    """Rebuild only the sound and put it on the existing video (no frame re-render)."""
    sh = shots(); total = sh[-1][2] / FPS; wav = audio(total); tmp = os.path.join(SCR, 'remux.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', OUT, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT); print(OUT)


if __name__ == '__main__':
    remux() if '--audio' in sys.argv else main()

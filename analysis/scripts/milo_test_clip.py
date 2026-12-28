#!/usr/bin/env python3
"""10-second Milo test clip built from the reverse-video teardown rules (pass 25) + pass 23/24 rules.

  5 shots of 2 s (hits: a scene change every ~2 s); the camera is never locked (push / pull / drift, eased).
  Scene changes: hard cut, or a 3-frame cross-dissolve followed by a fast pull-back (seen in the hits' strips).
  Shot grammar (pass 23): open on a medium shot, close-up after the object insert, end on a medium shot.
  Milo blinks (3 frames). Rain is animated. No captions (user rule). No voice yet (needs the user's OK for credits).
  Sound: a synthesised "tense / dreamy" music bed + 2 sparse cartoon SFX (coin, chime).
    The hits put the bed ~20 dB under a -14 LUFS voice. With no voice the preview is mastered to -20 LUFS;
    when a voice is added, set the bed to -34 LUFS (20 dB under the voice).

    python milo_test_clip.py OUTDIR  -> milo_test_clip.mp4, milo_test_clip_strip.jpg
"""
import os, sys, math, subprocess, tempfile
import numpy as np, cv2
from PIL import Image
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import costume_scenes_v2 as v2
from scene_builder import W, H

FPS = 30
rng = np.random.default_rng(11)
ROLL = {'sailor_storm': -4, 'detective_street': 3, 'builder_site': 2, 'farmer_barn': -2}

# ---------- render every scene twice (eyes open / blink) and remember where Milo's face is ----------
_milo = v2.milo
STATE = {'blink': False, 'head': None, 'hands': None}


def milo_rec(img, X, Fy, D, costume, light, expr='deadpan', **kw):
    m = _milo(img, X, Fy, D, costume, light, expr=expr + ('+blink' if STATE['blink'] else ''), **kw)
    STATE['head'], STATE['hands'] = m['head'], m['hands']; return m


v2.milo = milo_rec
v2.rain = lambda *a, **k: None            # rain is animated per frame instead


def render(fn):
    out = {}
    for b in (False, True):
        STATE['blink'] = b; rgb, name = fn(); out[b] = rgb.astype(np.float32) / 255
    M = cv2.getRotationMatrix2D((W / 2, H / 2), ROLL[name], 1.07)          # same roll as the scene's finish
    X, cy, D = STATE['head']; hx, hy = STATE['hands'][1]
    face = M @ np.array([X, cy, 1.0]); hand = M @ np.array([hx, hy, 1.0])
    return name, out, face, hand


def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)
def ease_out(t): t = min(max(t, 0.0), 1.0); return 1 - (1 - t) ** 3


def camera(img, cx, cy, zoom):
    """Virtual camera: scale about (cx, cy) and keep (cx, cy) near the frame centre, never showing outside the image."""
    s = zoom; tx = W / 2 - s * cx; ty = H * 0.46 - s * cy
    tx = min(0, max(W - s * W, tx)); ty = min(0, max(H - s * H, ty))
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


DROPS = rng.uniform([-200, 0, 0.6], [W + 200, H, 1.3], (380, 3))


def rain(img, f, col=(0.8, 0.82, 1.0), k=0.22):
    L = np.zeros((H, W), np.float32); a = math.radians(105)
    for x, y, l in DROPS:
        y = (y + f * 70 * l) % (H + 100) - 50; x = x - f * 18 * l
        cv2.line(L, (int(x), int(y)), (int(x + math.cos(a) * 80 * l), int(y + math.sin(a) * 80 * l)), 1.0, 2, cv2.LINE_AA)
    return np.clip(img + k * L[..., None] * np.array(col, np.float32), 0, 1)


def build(out):
    sc = {n: (im, face, hand) for n, im, face, hand in (render(f) for f in v2.SCENES)}
    # shot list: (scene, frames, start centre/zoom, end centre/zoom, transition in, blink frame, rain)
    def F(n): return sc[n][1]
    def Hd(n): return sc[n][2]
    shots = [
        ('builder_site', 60, (F('builder_site'), 1.00), (F('builder_site'), 1.10), 'start', 34, False),     # medium, slow push in
        ('detective_street', 60, (Hd('detective_street') + [0, 60], 1.75), (Hd('detective_street') + [0, 60], 1.6), 'cut', 40, True),  # insert: the magnifier on the prints
        ('detective_street', 60, (F('detective_street'), 1.55), (F('detective_street'), 1.45), 'cut', 22, True),  # object -> face close-up
        ('sailor_storm', 60, (F('sailor_storm'), 1.30), (F('sailor_storm'), 1.04), 'dissolve', 45, True),  # dissolve + fast pull-back
        ('farmer_barn', 60, (F('farmer_barn'), 1.00), (F('farmer_barn'), 1.07), 'dissolve', 30, False),  # end medium, gentle push
    ]
    frames = []; prev_last = None
    for i, (n, nf, (c0, z0), (c1, z1), tr, bf, wet) in enumerate(shots):
        ims = sc[n][0]; c0, c1 = np.array(c0, float), np.array(c1, float)
        for f in range(nf):
            t = f / (nf - 1)
            k = ease_out(f / 12) * 0.6 + ease(t) * 0.4 if tr == 'dissolve' else ease(t)   # fast pull-back after a dissolve
            c = c0 + (c1 - c0) * k; z = z0 + (z1 - z0) * k
            img = ims[bf <= f < bf + 3]
            fr = camera(img, c[0], c[1], z)
            if wet: fr = rain(fr, len(frames))
            if tr == 'dissolve' and f < 3 and prev_last is not None:
                a = (f + 1) / 4; fr = prev_last * (1 - a) + fr * a                     # 3-frame cross-dissolve
            frames.append(fr)
        prev_last = frames[-1]
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp()
    for j, fr in enumerate(frames):
        cv2.imwrite(os.path.join(tmp, f'{j:04d}.png'), cv2.cvtColor((fr * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    wav = os.path.join(tmp, 'audio.wav'); audio(wav, len(frames) / FPS, sfx=[(2.55, 'coin'), (8.6, 'chime')])
    mp4 = os.path.join(out, 'milo_test_clip.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'), '-i', wav,
                    '-af', 'loudnorm=I=-20:TP=-2:LRA=7', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', mp4], check=True)
    strip = [Image.fromarray((frames[j] * 255).astype(np.uint8)).resize((216, 384)) for j in range(15, len(frames), 30)]
    s = Image.new('RGB', (216 * len(strip), 384))
    for j, im in enumerate(strip): s.paste(im, (j * 216, 0))
    s.save(os.path.join(out, 'milo_test_clip_strip.jpg'), quality=88); print(mp4, len(frames), 'frames')


# ---------- sound: synthesised music bed (tense / dreamy, A minor, ~100 BPM) + 2 SFX ----------
SR = 44100


def tone(f, dur, amp, attack=0.01, decay=1.0, kind='sine'):
    t = np.arange(int(dur * SR)) / SR
    w = np.sin(2 * np.pi * f * t) if kind == 'sine' else (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t))
    env = np.minimum(t / attack, 1) * np.exp(-t / decay)
    return amp * w * env


def audio(path, dur, sfx):
    n = int(dur * SR); t = np.arange(n) / SR; mix = np.zeros(n)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t)
    for f in (55.0, 82.41, 110.0, 130.81):                                         # A minor drone pad
        mix += 0.08 * lfo * (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(2 * np.pi * 2.01 * f * t))
    beat = 60 / 100
    for k in range(int(dur / beat)):                                               # soft low pulse (the "tense" heartbeat)
        s = int(k * beat * SR); p = tone(55, 0.4, 0.25, 0.005, 0.12); mix[s:s + len(p)] += p[:n - s]
    notes = [440, 523.25, 659.25, 587.33, 523.25, 493.88, 440, 392]               # dreamy pluck arpeggio
    for k in range(int(dur / (beat / 2))):
        s = int(k * beat / 2 * SR); p = tone(notes[k % len(notes)], 0.9, 0.05, 0.004, 0.35, 'pluck'); mix[s:s + len(p)] += p[:n - s]
    for at, kind in sfx:                                                           # sparse accents only
        s = int(at * SR)
        p = np.concatenate([tone(987.8, 0.07, 0.35, 0.002, 0.05), tone(1318.5, 0.35, 0.35, 0.002, 0.12)]) if kind == 'coin' else \
            sum(tone(f, 1.2, 0.18, 0.003, 0.5) for f in (1568, 2093, 2637))
        mix[s:s + len(p)] += p[:n - s]
    mix = np.convolve(mix, np.exp(-np.arange(int(0.12 * SR)) / (0.03 * SR)) * 0.002, 'same') + mix   # a little room
    mix /= np.abs(mix).max() * 1.1
    st = np.stack([mix, np.roll(mix, int(0.012 * SR))], 1)                         # slight stereo width
    wavfile.write(path, SR, (st * 32767).astype(np.int16))


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else '.')

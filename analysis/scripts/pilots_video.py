#!/usr/bin/env python3
"""Pilots' Short: video from the finished stills, timed to the Rio Narrator voice (shot_list_v2.csv).

Ricks rules used (PLAYBOOK sec. 5): camera always moving (push-ins ~15 %/s eased, pull-outs for reveals),
transitions = eased camera travel between sets (~60 %), short dissolves inside a set (~30 %), few hard cuts,
travel at peak speed on the switch, whoosh on travels, music bed under the voice, loudness -14 LUFS.
Captions stay OFF (user rule). No names / words anywhere.
    python pilots_video.py OUTDIR
"""
import os, sys, subprocess, math
import numpy as np, cv2, pandas as pd
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, SR = 1080, 1920, 30, 44100
VOICE = os.path.join(A, 'rio_clips/voice/pilots_hook_rio_fast.mp3')

# per shot: move (push / pull / pan_l / pan_r / tilt_up / roll), transition INTO the next shot (travel_l/r/u/d, dissolve, cut)
PLAN = {
    '1': ('push', 'travel_d'), '2': ('push_roll', 'travel_u'), '3': ('pull', 'dissolve'), '4': ('push', 'travel_l'),
    '5': ('pan_l', 'travel_l'), '6': ('push', 'dissolve'), '7': ('push', 'travel_r'), '8': ('push', 'travel_l'),
    '9': ('push', 'dissolve'), '10': ('push', 'dissolve'), '11': ('push', 'dissolve'), '12': ('push', 'travel_r'),
    '13': ('pull', 'travel_d'), '14': ('push_roll', 'travel_u'), '15a': ('push', 'travel_l'), '15b': ('pull', 'dissolve'),
    '16a': ('push', 'dissolve'), '16b': ('push', None),
}
TRAVEL_F = 12            # frames each side of a travel (eased: speeding up, switch at peak, slowing down)
DISS_F = 12


def ease(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def load(path):
    im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)


def view(img, s, dx=0.0, dy=0.0, rot=0.0):
    """Camera on a still: scale s (>=1), offset in frame units, roll in degrees."""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, s); M[0, 2] += dx * W; M[1, 2] += dy * H
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def shot_frame(img, move, t, dur):
    """t = seconds into the shot (may run a little past dur for the outgoing travel)."""
    u = t / max(dur, 1e-3)
    if move.startswith('push'):
        s = 1.04 + 0.15 * min(t, 2.5) / 2.5 * (0.6 + 0.4 * u)                  # ~15 %/s at the start, eases off
        rot = 0.0; dx = dy = 0.0
        if move == 'push_roll': rot = 4.0 * math.sin(min(u, 1.2) * math.pi * 0.5)
        if move == 'push_shake': dx = 0.004 * math.sin(t * 37); dy = 0.003 * math.sin(t * 29 + 1)
        return view(img, s, dx, dy, rot)
    if move == 'pull': return view(img, 1.22 - 0.18 * ease(u), 0, 0)
    if move == 'pan_l': return view(img, 1.16, 0.05 - 0.1 * u, 0)
    if move == 'pan_r': return view(img, 1.16, -0.05 + 0.1 * u, 0)
    return view(img, 1.05)


def travel(a_img, b_img, kind, k, n):
    """Frame k of 2n: camera whips from shot A to shot B (B enters from the side the camera moves to)."""
    p = ease((k + 0.5) / (2 * n))                                                 # 0..1, fastest in the middle
    d = {'travel_l': (1, 0), 'travel_r': (-1, 0), 'travel_u': (0, 1), 'travel_d': (0, -1)}[kind]
    off = p * (W if d[0] else H)
    M1 = np.float32([[1, 0, d[0] * off], [0, 1, d[1] * off]]); M2 = np.float32([[1, 0, d[0] * (off - W)], [0, 1, d[1] * (off - H)]])
    fa = cv2.warpAffine(a_img, M1, (W, H)); fb = cv2.warpAffine(b_img, M2, (W, H))
    m = np.zeros((H, W), np.uint8); cv2.warpAffine(np.full((H, W), 255, np.uint8), M2, (W, H), dst=m)
    return np.where(m[..., None] > 127, fb, fa)


def music(dur):
    """Light, curious bed: C major pluck arpeggio + soft bass at 112 bpm (original, simple)."""
    import milo_test_clip as v1
    n = int(dur * SR); mix = np.zeros(n); beat = 60 / 112
    chords = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    for k in range(int(dur / (beat / 2)) + 1):
        ch = chords[(k // 8) % 4]; f = ch[k % 3] * (2 if k % 4 == 3 else 1)
        s = int(k * beat / 2 * SR); p = v1.tone(f, 0.5, 0.06, 0.004, 0.22, 'pluck'); mix[s:s + len(p)] += p[:max(0, n - s)]
    for k in range(int(dur / (beat * 2)) + 1):
        s = int(k * beat * 2 * SR); p = v1.tone(chords[(k // 2) % 4][0] / 2, 0.9, 0.12, 0.01, 0.5); mix[s:s + len(p)] += p[:max(0, n - s)]
    return mix / (np.abs(mix).max() + 1e-9)


def whoosh(n_samp, r):
    x = r.normal(0, 1, n_samp); t = np.linspace(0, 1, n_samp)
    k = np.exp(-((t - 0.55) / 0.22) ** 2); out = np.zeros(n_samp); lp = 0.0
    a = 0.02 + 0.25 * t                                                           # rising brightness
    for i in range(n_samp): lp += a[i] * (x[i] - lp); out[i] = lp
    return out * k / (np.abs(out * k).max() + 1e-9)


def main(out):
    os.makedirs(out, exist_ok=True)
    O = pd.read_csv(os.path.join(A, 'rio_clips/pilots_scene/shot_list_v2.csv'), dtype={'shot': str})
    fr = lambda x: round(float(x) * FPS) / FPS
    shots = [(r.shot, fr(r.start_s), fr(r.end_s), load(os.path.join(A, 'rio_clips', r.still + '.jpg'))) for r in O.itertuples()]
    total = shots[-1][2] + 0.1; N = int(round(total * FPS))
    vid = os.path.join(out, '_silent.mp4')
    pr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', vid], stdin=subprocess.PIPE)
    travels = []; thumbs = []
    for f in range(N):
        t = f / FPS
        i = max(j for j, s in enumerate(shots) if s[1] <= t + 1e-6) if t < shots[-1][2] else len(shots) - 1
        name, t0, t1, img = shots[i]; move, tr = PLAN[name]
        frame = shot_frame(img, move, t - t0, t1 - t0)
        # incoming transition from the previous shot (centred on the cut time t0)
        if i > 0:
            pname, p0, p1, pimg = shots[i - 1]; pmove, ptr = PLAN[pname]
            k = int(round((t - t0) * FPS))
            if ptr and ptr.startswith('travel') and k < TRAVEL_F:
                fa = shot_frame(pimg, pmove, t - p0, p1 - p0); frame = travel(fa, frame, ptr, TRAVEL_F + k, TRAVEL_F)
            if ptr == 'dissolve' and k < DISS_F // 2:
                fa = shot_frame(pimg, pmove, t - p0, p1 - p0); a = 0.5 + 0.5 * (k + 0.5) / (DISS_F / 2)
                frame = (frame * a + fa * (1 - a)).astype(np.uint8)
        # outgoing transition into the next shot
        if i + 1 < len(shots) and tr:
            nname, n0, n1, nimg = shots[i + 1]; nmove, _ = PLAN[nname]
            k = int(round((n0 - t) * FPS))                                        # frames left before the cut
            if tr.startswith('travel') and 0 < k <= TRAVEL_F:
                fb = shot_frame(nimg, nmove, 0.0, n1 - n0); frame = travel(frame, fb, tr, TRAVEL_F - k, TRAVEL_F)
                if k == TRAVEL_F: travels.append(n0)
            if tr == 'dissolve' and 0 < k <= DISS_F // 2:
                fb = shot_frame(nimg, nmove, 0.0, n1 - n0); a = 0.5 - 0.5 * (k - 0.5) / (DISS_F / 2)
                frame = (frame * (1 - a) + fb * a).astype(np.uint8)
        pr.stdin.write(np.ascontiguousarray(frame).tobytes())
        if f % 15 == 0: thumbs.append(cv2.resize(frame, (135, 240), interpolation=cv2.INTER_AREA))
    pr.stdin.close(); pr.wait()
    # sound: voice + music bed (about -20 dB under) + whooshes on travels
    wv = os.path.join(out, '_voice.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', str(SR), wv], check=True)
    sr, v = wavfile.read(wv); v = v.astype(np.float64) / 32767; n = int(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    bed = music(total) * 0.1
    fx = np.zeros(n); r = np.random.default_rng(3)
    for at in travels:
        L = int(0.5 * SR); s = int((at - 0.3) * SR); w = whoosh(L, r) * 0.22; e = min(n, s + L); fx[max(0, s):e] += w[max(0, -s):e - s]
    mix = v + bed + fx; mix /= np.abs(mix).max() * 1.05
    st = np.stack([mix, np.roll(mix, int(0.008 * SR))], 1)
    wav = os.path.join(out, '_audio.wav'); wavfile.write(wav, SR, (st * 32767).astype(np.int16))
    mp4 = os.path.join(out, 'pilots_meal_rio_v3.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', mp4], check=True)
    for p in (vid, wav, wv): os.remove(p)
    rows = [np.hstack(thumbs[i:i + 12]) for i in range(0, len(thumbs) - 11, 12)]
    cv2.imwrite(os.path.join(out, 'pilots_meal_rio_v3_strip.jpg'), cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(mp4, N, 'frames', len(travels), 'travels')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, 'rio_clips/pilots_scene/video'))

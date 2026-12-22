"""Character animation for the oil Short, the main chat's way (pilots_video_3d): lip-sync from the voice loudness
(3 mouth sizes, Ricks shapes), 3-frame blinks, one-smear-frame head turns, moving arms (rowing, waving, stabbing,
pointing, cheering, trembling). Every pose is drawn with the same Rio kit (milo_sprite) on ONE fixed canvas so a
pose swap never makes the card jump; poses are cached as PNGs.
"""
import os, sys, math, json, hashlib, subprocess
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
import oil_cards as OC                      # registers the costumes + base poses
import milo_3d_sets as S
CACHE = os.path.join('/tmp', 'oil_pose_cache'); os.makedirs(CACHE, exist_ok=True)
HC = 2000                                   # full canvas height (feet at the bottom); width stays 1904
HALF = 2                                    # cards saved at half size (plenty for 540x960 / 1080x1920 shots)
VOICE = os.path.join(HERE, '..', 'rio_clips', 'voice', 'oil_rio_fast.mp3')
SHAPES = (('small', 'flat', 'line'), ('teeth', 'open', 'small'), ('big', 'open', 'teeth'))
_rms = {}


def rms(fps):
    if fps in _rms: return _rms[fps]
    wv = os.path.join(CACHE, 'voice.wav')
    if not os.path.exists(wv): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', VOICE, '-ac', '1', '-ar', '44100', wv], check=True)
    from scipy.io import wavfile
    sr, v = wavfile.read(wv); v = v.astype(np.float64) / 32767; hop = sr // fps
    r = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) for i in range(len(v) // hop + 1)])
    _rms[fps] = r / (np.percentile(r, 95) + 1e-9); return _rms[fps]


def base(name):
    c, p = OC.CARDS[name]; return c, dict(p)


def png(cost, pose, hb):
    """Pose -> cached PNG, bottom-aligned on the base card's own frame (same width, height hb) so swaps never jump."""
    key = json.dumps([cost, hb, sorted((k, v if not isinstance(v, tuple) else list(v)) for k, v in pose.items())], default=str)
    h = hashlib.md5(key.encode()).hexdigest()[:16]; p = os.path.join(CACHE, h + '.png')
    if os.path.exists(p): return p
    t, anc = S.milo_sprite(S.COST[cost], **pose); pm = t.pyr[0].astype(np.float32); a = pm[..., 3:4] / 255
    rgb = np.where(a > 0, pm[..., :3] / np.maximum(a, 1e-3), 0); arr = np.concatenate([rgb, pm[..., 3:4]], 2).clip(0, 255).astype(np.uint8)
    H = arr.shape[0]; can = np.zeros((hb, arr.shape[1], 4), np.uint8); can[max(0, hb - H):] = arr[max(0, H - hb):]
    im = Image.fromarray(can); im = im.resize((im.width // HALF, im.height // HALF), Image.LANCZOS)
    im.save(p + '.tmp.png'); os.replace(p + '.tmp.png', p)
    return p


_hb = {}


def base_h(name):
    if name not in _hb: _hb[name] = Image.open(os.path.join(OC.OUT, name + '.png')).height
    return _hb[name]


# Emotion presets (Ricks faces: deadpan default, big readable swaps hidden behind a blink)
EMO = {
    'deadpan':   dict(eyes='half', mouth='line', brow=0.0, brows='flat'),
    'bored':     dict(eyes='half', mouth='flat', brow=-0.02, brows='flat'),
    'smug':      dict(eyes='half', mouth='smirk', brow=0.0, brows='one_up'),
    'unimpressed': dict(eyes='half', mouth='flat', brow=0.0, brows='one_up'),
    'focus':     dict(eyes='squint', mouth='flat', brow=-0.02, brow_tilt=-0.6, brows='flat'),
    'strain':    dict(eyes='squint', mouth='teeth', brow=-0.02, brow_tilt=-1.0, brows='flat'),
    'angry':     dict(eyes='open', mouth='big', brow=-0.03, brow_tilt=-1.4, brows='flat'),
    'scared':    dict(eyes='wide', mouth='O', brow=0.12, brows='flat'),
    'panic':     dict(eyes='wide', mouth='big', brow=0.14, brows='flat'),
    'terror':    dict(eyes='wide', mouth='teeth', brow=0.14, brows='flat'),
    'shock':     dict(eyes='wide', mouth='small', brow=0.12, brows='flat'),
    'worried':   dict(eyes='open', mouth='flat', brow=0.08, brow_tilt=0.8, brows='flat'),
    'plead':     dict(eyes='open', mouth='small', brow=0.1, brow_tilt=1.0, brows='flat'),
    'laugh':     dict(eyes='happy', mouth='grin', brow=0.04, brows='flat'),
    'happy':     dict(eyes='happy', mouth='smile', brow=0.04, brows='flat'),
    'cheer':     dict(eyes='happy', mouth='grin', brow=0.06, brows='flat'),
    'relief':    dict(eyes='closed', mouth='smile', brow=0.02, brows='flat'),
    'explain':   dict(eyes='open', mouth='line', brow=0.04, brows='one_up'),
}
REST = {'line': 'line', 'flat': 'flat', 'smirk': 'smirk', 'smile': 'smile', 'grin': 'grin', 'O': 'O', 'big': 'big', 'teeth': 'teeth', 'small': 'small'}


def pose(name, act, k, fps, tg, speaker=False, seed=0, turn=None, rest_mouth=None, emo=None, nf=None, look_at=None):
    """Per-frame pose for a card. act: '', 'row', 'wave', 'stab', 'point', 'shout', 'cheer', 'scared', 'pull', 'laugh'."""
    cost, p = base(name); r = (seed * 7919) % 97
    swap = False
    if emo:                                                                 # mood timeline [(fraction_of_shot, preset), ...]
        cur = emo[0][1]; nf_ = nf or 1
        for fr, e in emo:
            if k >= int(fr * nf_): cur = e
            if fr > 0 and 0 <= k - int(fr * nf_) < 2: swap = True        # swap happens inside a forced blink
        p.update(EMO[cur])
    # blink: 3 frames (at 30 fps) every ~2.6-3.8 s, staggered per character
    per = int(fps * (2.6 + (r % 12) / 10)); ph = (k + r * 5) % per; nb = max(1, round(3 * fps / 30))
    if swap and p.get('eyes') not in ('closed', 'happy'): p['eyes'] = 'closed'
    elif p.get('eyes') not in ('closed', 'happy') and ph < nb: p['eyes'] = 'closed' if ph == nb // 2 else 'half'
    # mouth: lip-sync when this card speaks, else its rest mouth
    if rest_mouth: p['mouth'] = rest_mouth
    if speaker:
        R = rms(fps); f = int(round(tg * fps)); v = R[f] if 0 <= f < len(R) else 0
        if v >= 0.12:
            b = 0 if v < 0.4 else 1 if v < 0.75 else 2; p['mouth'] = SHAPES[b][(f * 7 + b) % 3]
    w = 2 * math.pi * tg
    def arm(side, da, dl=0.0):
        a0, l0 = p[side][:2]; p[side] = (int(round(a0 + da)), round(l0 + dl, 2))
    q = lambda v, s=5: s * round(v / s)                                     # quantise so the pose cache repeats
    if act == 'row':                                                        # both arms pull the oar back and forth
        s = math.sin(w / 1.3 + seed); arm('arm_l', q(-28 * s)); arm('arm_r', q(28 * s))
    elif act == 'wave':                                                     # big frantic waving
        s = math.sin(w * 2.2 + seed); arm('arm_l', q(25 * s)); arm('arm_r', q(-20 * s))
    elif act == 'stab':
        s = abs(math.sin(math.pi * 3 * tg * 1.0 + seed)) ** 2; arm('arm_r', q(-40 * s))
    elif act in ('point', 'shout'):                                         # jabbing point
        s = math.sin(w * 1.8 + seed); arm('arm_r', q(12 * s))
    elif act == 'cheer':
        s = math.sin(w * 2.0 + seed); arm('arm_l', q(18 * s)); arm('arm_r', q(-18 * s))
    elif act == 'scared':                                                   # tremble
        s = math.sin(w * 6.0 + seed); arm('arm_l', q(6 * s, 3)); arm('arm_r', q(-6 * s, 3))
    elif act == 'pull':                                                     # hauling a fisherman up
        s = math.sin(w / 1.1 + seed); arm('arm_r', q(30 * s)); arm('arm_l', q(-30 * s))
    elif act == 'laugh':                                                    # shoulders bounce
        s = math.sin(w * 3.0 + seed); arm('arm_r', q(10 * s)); arm('arm_l', q(-6 * s))
    for side, sg in (() if name == 'rio_ear' else (('arm_l', -1), ('arm_r', 1))):                          # never let an arm swing behind the body (one-armed look)
        a0, l0 = p[side][:2]
        if sg * math.cos(math.radians(a0)) < 0.15: p[side] = (int(round(180 - a0)) if a0 >= 0 else int(round(-180 - a0)), l0)
    if act == 'shout' and not speaker:
        p['mouth'] = ('big', 'open', 'big', 'teeth')[(k // max(1, fps // 8)) % 4]
    if act == 'laugh' and not speaker:
        p['mouth'] = ('grin', 'teeth', 'grin', 'big')[(k // max(1, fps // 8)) % 4]
    if turn:                                                                # head turn (pass 42): ~6 frames at 30 fps, eased, blink at the swap, hat turns with the head
        kt, a, b = turn; sg = 1 if b > a else -1
        U = {kt - 1: 0.2, kt: 0.5, kt + 1: 0.85}
        if k in U:
            u = U[k]; lk = a + (b - a) * u
            p['look'], p['slide'], p['tilt'] = round(lk, 2), round(0.15 * lk, 2), 6.0 * sg * (1 - abs(2 * u - 1)) + 2.0 * sg
            if k == kt and p.get('eyes') not in ('happy',): p['eyes'] = 'closed'
        elif k < kt: p['look'], p['slide'] = a, round(0.15 * a, 2)
        else: p['look'], p['slide'] = b, round(0.15 * b, 2)
    elif look_at is not None:                                               # watch the speaker / the action (eyes + face slide on the head)
        p['look'], p['slide'] = round(look_at, 2), round(0.15 * look_at, 2)
    return png(cost, p, base_h(name))

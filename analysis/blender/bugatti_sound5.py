#!/usr/bin/env python3
"""Bugatti v5 test sound (Ricks style): voice + music bed ~20 dB under + SFX on ON-SCREEN ACTIONS only
(no whoosh on cuts or camera travels, no ambience), mastered to -14 LUFS, then muxed onto the v5 shot videos.
    python bugatti_sound5.py        (after bugatti_join5.py)
Event times come from the frame numbers in bugatti_anim5.py (30 fps)."""
import os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(A, 'scripts'))
OUT = os.path.join(A, 'rio_clips/bugatti_scene/video/v5_shots')
SCR = '/tmp/claude-0/s/543218172822/scratchpad/bug5_sound'
FC = [0, 88, 149, 225, 292, 352, 418]
NAMES = ['shot01_steal', 'shot02_times', 'shot03_gas', 'shot04_police', 'shot05_back', 'shot06_fresh']
def F(fr): return fr / 30.0

EVENTS = [  # time s, sound, gain, max length s     (frame -> action)
    # shot 1: tiptoe, yank the door, door rises, slam, launch
    (F(2), 'step', 0.58, 0.25), (F(9), 'step', 0.49, 0.25),
    (F(16), 'click', 0.87, 0.4), (F(18), 'swing', 0.93, 0.7),
    (F(52), 'clang', 0.76, 0.5), (F(58), 'car_launch', 0.68, 1.9),
    # shot 2: car pops on/off every 6 frames, door up, finger gun, thumbs up, next night's car rolls in
    (F(88), 'popup', 0.86, 0.25), (F(94), 'popup', 0.7, 0.25), (F(100), 'popup', 0.86, 0.25), (F(106), 'popup', 0.86, 0.25), (F(112), 'popup', 0.86, 0.25),
    (F(115), 'swing', 0.84, 0.6), (F(118), 'wink', 0.66, 0.4), (F(139), 'ding', 0.87, 0.6), (F(143), 'car_arrive', 0.69, 1.6),
    # shot 3: hops out, grabs the nozzle, fuel squeeze on "tank", spin, blow, hangs it back, sneaks off
    (F(168), 'step', 0.43, 0.35), (F(184), 'click', 0.77, 0.35), (F(186), 'fuel_fill', 1.43, 0.75),
    (F(194), 'swing', 0.69, 0.45), (F(201), 'wink', 0.74, 0.4), (F(208), 'tray_clack', 0.87, 0.4), (F(217), 'step', 0.58, 0.25),
    # shot 4: sip, double take, cup hits the floor, phone up, distant engine (she freezes)
    (F(229), 'slurp', 0.87, 0.6), (F(242), 'gasp', 0.79, 0.8), (F(250), 'crash', 0.66, 0.6), (F(250), 'click', 0.81, 0.3),
    (F(263), 'car_in', 0.79, 1.0),
    # shot 5: car drives in behind them, the cop gasps, clipboard drops, sparkles on the clean paint
    (F(293), 'car_arrive', 0.75, 1.6), (F(318), 'gasp', 0.66, 0.8), (F(328), 'tray_clack', 0.77, 0.4), (F(337), 'sparkle', 0.87, 1.3),
    # shot 6: finger comes up clean, flicks the freshener, angry
    (F(367), 'ding', 0.86, 0.6), (F(404), 'swing', 0.46, 0.4), (F(405), 'popup', 0.57, 0.3),
]


def main():
    import bugatti_edit as BE
    BE.SCR = SCR; BE.V3 = True; BE.VOICE = os.path.join(A, 'rio_clips/voice/bugatti_rio_fast.mp3'); BE.G.clear()
    BE.events = lambda: EVENTS
    os.makedirs(SCR, exist_ok=True)
    for f in os.listdir(SCR):
        if f in ('_voice.wav', '_audio.wav'): os.remove(os.path.join(SCR, f))
    total = FC[-1] / 30.0; raw = BE.audio(total)
    mix = os.path.join(SCR, 'mix_-14.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', mix], check=True)
    jobs = [(nm, F(FC[i]), F(FC[i + 1] - FC[i])) for i, nm in enumerate(NAMES)] + [('bugatti_v5_test', 0.0, total)]
    for nm, a0, ln in jobs:
        src = os.path.join(OUT, nm + '.mp4'); tmp = os.path.join(SCR, nm + '.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ss', f'{a0:.3f}', '-t', f'{ln:.3f}', '-i', mix, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, src)
    print('ok', OUT)


if __name__ == '__main__':
    main()

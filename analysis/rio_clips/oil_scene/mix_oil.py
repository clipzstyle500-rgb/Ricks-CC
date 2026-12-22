"""Mix the oil Short audio: Rio voice + ambience beds per location + sound effects on ACTIONS (never on cuts).
    python mix_oil.py OUT.wav
Times are seconds on the voice timeline (shot_list_v3). Loudness -14 LUFS, hard stop 0.3 s after the last word.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SFX = os.path.join(HERE, 'sfx')
VOICE = os.path.join(HERE, '..', 'voice', 'oil_rio_fast.mp3')     # user: 'Previous voice great' (keep the original oil voice, not the +2 st one)
END = json.load(open(os.path.join(HERE, '..', 'voice', 'oil_rio_fast_words.json')))[-1]['e'] + 0.3

# (file, start, length or None, gain dB, extra filter)
BEDS = []     # USER_RULES: no ambience beds under the voice (clean background: voice + action SFX)
OLD_BEDS = [('storm', 0.0, 36.86, -17, 'aloop=loop=-1:size=2e6'), ('birds', 40.0, 5.82, -19, ''),
        ('storm', 45.82, 7.16, -17, 'aloop=loop=-1:size=2e6'), ('calm', 52.98, END - 52.98, -18, '')]
HITS = [('thunder', 0.0, 3.0, -9, ''),        # lightning on the hook frame
        ('stab', 0.58, 1.1, -8, ''),          # knife pokes the bag
        ('rope', 1.75, 1.3, -11, ''),         # ties the bag on
        ('slap', 2.45, 1.4, -10, ''),         # wave hits the boat
        ('crash', 5.4, 2.6, -7, ''),          # breaker smashes the wreck
        ('thunder', 8.45, 2.2, -10, ''),      # flash on "Row!"
        ('rope', 9.95, 1.4, -12, ''),         # second knot
        ('whistle', 12.1, 2.6, -11, ''),      # yacht roars past
        ('laugh', 14.6, 1.0, -10, ''),        # yacht captain laughs
        ('whistle', 16.75, 1.6, -13, ''),     # yacht charges
        ('slam', 18.45, 1.5, -8, ''),         # wave spins it
        ('gush', 19.8, 1.5, -11, ''),         # it floods
        ('gust', 21.3, 1.6, -15, ''),         # wind past the wrecks
        ('thunder', 24.0, 1.5, -12, ''),      # flash while he screams
        ('oars', 24.8, 2.4, -11, ''),         # turn into the waves
        ('crash', 27.15, 1.6, -9, 'asetrate=44100*0.62,aresample=44100'),   # the giant wave: deep rumble
        ('thunder', 30.5, 0.9, -12, ''),      # rowers drop oars
        ('drip', 31.45, 1.3, -6, ''),         # drip macro
        ('plop', 32.85, 0.9, -7, ''),         # drop hits the water
        ('spread', 33.0, 1.6, -13, ''),       # rainbow spreads
        ('plop', 40.55, 0.9, -7, ''),         # one spoon into the pond
        ('spread', 41.1, 1.7, -11, ''),       # patch races across
        ('gust', 43.98, 1.8, -13, ''),        # wind slides over the patch
        ('slap', 46.6, 1.3, -14, ''),         # wave rolls but can't break
        ('oars', 49.0, 2.4, -11, ''),         # row up the trail
        ('cheer', 53.3, 1.5, -12, ''),        # pull the fishermen in
        # pass 2: more action sounds (main chat kit) - boat creaks, oar splashes, gasps, flooding, the yacht passing, head-turn ticks
        ('creak', 2.9, 1.6, -13, ''), ('creak', 25.4, 1.8, -11, ''), ('creak', 27.9, 1.8, -10, ''), ('creak', 50.3, 1.6, -14, ''),
        ('flyby', 12.5, 1.0, -12, ''), ('splash', 13.4, 1.4, -14, ''), ('gurgle', 20.4, 1.0, -10, ''),
        ('gasp', 29.9, 1.4, -11, ''), ('step', 30.55, 0.5, -9, ''), ('step', 30.8, 0.5, -10, ''),
        ('splash', 17.3, 1.2, -15, ''), ('splash', 47.0, 1.2, -15, ''), ('splash', 51.6, 1.2, -14, ''),
        ('splash', 53.5, 1.6, -9, ''), ('gasp', 54.0, 1.3, -11, ''), ('splash', 54.2, 1.4, -11, ''),
        ('wink', 0.35, 0.5, -16, ''), ('wink', 7.83, 0.5, -15, ''), ('wink', 22.1, 0.5, -16, ''), ('wink', 32.06, 0.5, -16, ''),
        ('wink', 38.43, 0.5, -14, ''), ('wink', 40.64, 0.5, -16, ''), ('wink', 55.22, 0.5, -13, ''), ('wink', 57.46, 0.5, -14, ''),
        # pass 4 (user: "Sound effect add"): sounds on every on-screen action and face reaction
        ('stab', 0.95, 0.9, -10, ''), ('stab', 1.3, 0.9, -11, ''),                    # knife stabs x3
        ('gasp', 3.6, 1.2, -12, ''), ('gasp', 5.9, 1.2, -12, ''),                       # fishermen scream on the wreck
        ('popup', 0.75, 0.5, -17, ''), ('popup', 2.32, 0.5, -16, ''), ('popup', 10.94, 0.5, -16, ''),   # rowers' shocked faces
        ('clang', 11.5, 0.8, -17, ''),                                                  # second bag bumps the hull
        ('laugh', 16.9, 1.2, -12, ''),                                                  # yacht captain laughs again
        ('popup', 18.97, 0.5, -14, ''), ('gasp', 19.0, 1.2, -12, ''),                   # yacht captain panics
        ('gasp', 21.4, 1.0, -14, ''), ('gasp', 23.0, 1.2, -12, ''), ('gasp', 27.3, 1.2, -12, ''),   # skipper shock, help cries, rower terror
        ('splash', 25.1, 1.0, -16, ''), ('splash', 26.4, 1.0, -16, ''), ('splash', 46.2, 1.0, -16, ''),
        ('splash', 48.6, 1.0, -16, ''), ('splash', 49.5, 1.0, -16, ''), ('splash', 50.8, 1.0, -16, ''), ('splash', 52.0, 1.0, -16, ''),   # oar strokes
        ('sparkle', 34.6, 1.4, -14, ''), ('sparkle', 41.5, 1.2, -15, ''), ('sparkle', 43.0, 1.2, -15, ''), ('sparkle', 49.2, 1.2, -16, ''),   # oil sheen glints
        ('popup', 34.1, 0.5, -15, ''),                                                  # rowers see the trail
        ('cheer', 50.0, 1.4, -13, ''),                                                  # rowers cheer on the trail
        ('rope', 53.0, 1.2, -12, ''),                                                   # Rio hauls the fisherman
        ('popup', 55.22, 0.5, -13, ''),                                                 # Rio's shocked turn
        ('ding', 58.05, 0.8, -17, '')]                                                  # Rio's deadpan look at the end        # pull the fishermen in


def main(out):
    ins = ['-i', VOICE]; fl = []; labs = []
    for k, (f, s, ln, g, ex) in enumerate(BEDS + HITS):
        ins += ['-i', os.path.join(SFX, f + '.mp3')]; i = k + 1
        chain = (ex + ',' if ex else '') + 'atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=%.3f:d=%.3f,volume=%ddB,adelay=%d:all=1' % (
            ln, max(0, ln - min(0.6, ln * 0.4)), min(0.6, ln * 0.4), g, int(s * 1000))
        fl.append('[%d:a]aresample=44100,aformat=channel_layouts=stereo,%s[s%d]' % (i, chain, i)); labs.append('[s%d]' % i)
    fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,volume=0dB,asplit=2[v][v2]')
    fl.append('%samix=inputs=%d:normalize=0:duration=longest[sx]' % (''.join(labs), len(labs)))
    fl.append('[sx][v]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=250[sd]')       # duck effects under the voice
    fl.append('[sd][v2]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.08,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.88:level=0[o]' % (END, END - 0.08))
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[o]', '-ar', '48000', out], check=True)
    print('mixed', out, round(END, 2), 's')


if __name__ == '__main__':
    main(sys.argv[1])

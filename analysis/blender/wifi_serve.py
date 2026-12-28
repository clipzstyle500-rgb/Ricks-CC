#!/usr/bin/env python3
"""Keeps the built street open, so test frames take seconds. python wifi_serve.py ID [--scale S --samples N]
Job: write 'A0,B300' to $GTFR/job_ID.txt -> frames, then $GTFR/done_ID.txt. Reloads the acting code from wifi_anim.py for every job."""
import sys, os, time, traceback
ID = sys.argv[1]; sys.argv = ['x'] + sys.argv[2:]
import wifi_anim as A
sc = A.build(); D = A.OUT; print('ready', flush=True); open(D + '/ready_' + ID, 'w').write('1'); J, DN = D + '/job_%s.txt' % ID, D + '/done_%s.txt' % ID
src_ = lambda: open(A.__file__).read().split("if __name__ == '__main__':")[0]
while True:
    if not os.path.exists(J): time.sleep(.3); continue
    time.sleep(.1); q = open(J).read().strip(); os.remove(J)
    if q == 'quit': break
    try:
        s = src_(); i = s.index('# ------------------------------------------------------------------ acting: painter'); exec(compile(s[i:], 'wifi_anim_live', 'exec'), A.__dict__); t_ = open(A.TW.__file__).read(); exec(compile(t_[t_.index('CAST = ['):t_.index('for n, h, *_ in CAST')], 'cast', 'exec'), A.TW.__dict__); exec(compile(t_[t_.index('# ------------------------------------------------------------------ acting'):], 'town', 'exec'), A.TW.__dict__); A.G.pop('p0t', None); A.G.pop('p0', None)
        for v in q.split(','): v, _, k = v.partition('@'); S, f = v[0], int(v[1:]); k = float(k or 25) / 100; sc.render.resolution_x, sc.render.resolution_y = round(1080 * k), round(1920 * k); sc.cycles.samples = 12 if k > .4 else 6; A.apply(sc, S, f); sc.render.filepath = D + '/%s%04d.png' % (S, f); A.bpy.ops.render.render(write_still=True)
        open(DN, 'w').write('ok')
    except Exception: open(DN, 'w').write(traceback.format_exc()[-900:])

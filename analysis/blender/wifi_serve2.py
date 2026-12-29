#!/usr/bin/env python3
"""Like wifi_serve.py, for wifi_anim2.py: python wifi_serve2.py ID ; job 'C500@33,D640@33' (@ = scale in %). Reloads everything from the lane code on, except build()."""
import sys, os, time, traceback
ID = sys.argv[1]; sys.argv = ['x'] + sys.argv[2:]
import wifi_anim2 as Z
sc = Z.build(); D = Z.OUT; open(D + '/ready_' + ID, 'w').write('1'); J, DN = D + '/job_%s.txt' % ID, D + '/done_%s.txt' % ID
def part(): s = open(Z.__file__).read().split("if __name__ == '__main__':")[0]; i = s.index('SB = .92'); a, b = s.index('def build():'), s.index('def headz'); s = s[i:a] + s[b:]; k = s.index('_painter, _people'); return s[:k] + s[s.index('def rich2'):]
while True:
    if not os.path.exists(J): time.sleep(.3); continue
    time.sleep(.1); q = open(J).read().strip(); os.remove(J)
    if q == 'quit': break
    try:
        exec(compile(part(), 'live', 'exec'), Z.__dict__)
        for v in q.split(','): v, _, k = v.partition('@'); S, f = v[0], int(v[1:]); k = float(k or 33) / 100; sc.render.resolution_x, sc.render.resolution_y = round(1080 * k), round(1920 * k); Z.apply(sc, S, f); sc.render.filepath = D + '/%s%04d.png' % (S, f); Z.bpy.ops.render.render(write_still=True)
        open(DN, 'w').write('ok')
    except Exception: open(DN, 'w').write(traceback.format_exc()[-900:])

#!/usr/bin/env python3
"""Like wifi_serve.py, for wifi_anim6.py: python wifi_serve6.py ID ; job 'C500@33,D640@33' (@ = scale in %). Reloads everything from the lane code on, except build()."""
import sys, os, time, traceback
ID = sys.argv[1]; sys.argv = ['x'] + sys.argv[2:]
import wifi_anim6 as Z
sc = Z.build6(); D = Z.OUT; open(D + '/ready_' + ID, 'w').write('1'); J, DN = D + '/job_%s.txt' % ID, D + '/done_%s.txt' % ID
def part(): s = open(Z.__file__).read().split("if __name__ == '__main__':")[0]; a = s.index('# ------------------------------------------------------------------ acting'); s = s[a:]; k = s.index('_pp6, _app6, _apl6'); return s[:k] + s[s.index("def people6"):]
while True:
    if not os.path.exists(J): time.sleep(.3); continue
    time.sleep(.1); q = open(J).read().strip(); os.remove(J)
    if q == 'quit': break
    try:
        exec(compile(part(), 'live', 'exec'), Z.__dict__); PT = D + '/patch_%s.py' % ID
        if os.path.exists(PT): exec(compile(open(PT).read(), 'patch', 'exec'), Z.__dict__); os.remove(PT)   # one-time change of a model
        for v in q.split(','): v, _, k = v.partition('@'); S, f = v[0], int(v[1:]); k = float(k or 33) / 100; sc.render.resolution_x, sc.render.resolution_y = round(1080 * k), round(1920 * k); Z.apply(sc, S, f); sc.render.filepath = D + '/%s%04d.png' % (S, f); Z.bpy.ops.render.render(write_still=True)
        open(DN, 'w').write('ok')
    except Exception: open(DN, 'w').write(traceback.format_exc()[-900:])

"""People of the penguin video: own invented parade uniforms (teal and cream guards, dark green Commander), 8 different guards."""
import ricks_specs as RS, ricks_draw as RD
B_ = dict(bendy=True); TEAL, CREAM, GOLD = (22, 116, 128), (246, 238, 216), (244, 190, 64); COAT = dict(B_, main=TEAL, sec=CREAM, accent=GOLD, top='guardcoat', hat='brushhat', hat_col=(40, 36, 46), shoe_col=(30, 26, 32))
RS.S['pg_soldier'] = dict(COAT, hook=True, shape='tube', build=.86, tall=1.14, legs_k=1.04, hair='tufts', hair_col=(150, 146, 152), mustache=True, must_col=(150, 146, 152), brow_col=(96, 90, 98))
RS.S['pg_boss'] = dict(B_, main=(34, 92, 58), sec=(204, 40, 44), accent=GOLD, top='marshal', shape='egg', build=1.62, tall=1.06, legs_k=.66, shoe_col=(30, 26, 32), hat='peaked', hat_col=(34, 92, 58), band=(204, 40, 44), hat_star=False, hair='tufts', hair_col=(240, 238, 234), mustache='giant', must_col=(226, 224, 230), brow_col=(170, 166, 172), blush=True)
G_ = [dict(shape='egg', build=1.5, tall=.94, legs_k=.7, hair='tufts', hair_col=(150, 76, 36)), dict(shape='tube', build=.72, tall=1.2, legs_k=1.15, hair='tufts', hair_col=(48, 36, 34), mustache=True, must_col=(48, 36, 34)), dict(shape='bell', build=1.1, tall=.86, legs_k=.8, hair='tufts', hair_col=(236, 180, 80), glasses=True), dict(shape='pear', build=1.26, tall=1.04, legs_k=.85, hair='tufts', hair_col=(232, 230, 236), mustache='curly', must_col=(150, 146, 152), brow_col=(120, 114, 122)), dict(shape='tube', build=.84, tall=1.06, legs_k=1.0, hair='tufts', hair_col=(200, 84, 40), blush=True), dict(shape='egg', build=1.24, tall=1.0, legs_k=.8, hair='tufts', hair_col=(60, 42, 34), mustache='curly', must_col=(60, 42, 34)), dict(shape='bell', build=.96, tall=1.12, legs_k=1.0, hair='tufts', hair_col=(120, 72, 40), blush=True), dict(shape='pear', build=1.4, tall=.9, legs_k=.72, hair='tufts', hair_col=(40, 34, 38), glasses=True)]
for i, g in enumerate(G_): RS.S['pg_g%d' % i] = dict(COAT, medal1=True, **g)
RS.S['pg_kid'] = dict(B_, main=(250, 196, 62), sec=(236, 120, 60), accent=(236, 120, 60), top='raincoat', shape='bell', build=1.0, tall=.92, legs_k=.86, shoe_col=(214, 70, 60), hair='cowlick', hair_col=(150, 76, 36), blush=True)
E = RD.EXPR
E['pg_stun'] = dict(E['shocked'], brow=.07, tilt=-1.0, pupil=(-.75, .85), mouth='o')
E['pg_moved'] = dict(E['happy'], brow=.06, tilt=-1.6, mouth='laugh', tears=True)
E['pg_puff'] = dict(eyes='wide', brow=.05, tilt=-.6, mouth='none', cheeks=True)
E['pg_shout'] = dict(E['happy'], brow=.05, tilt=.2, mouth='laugh')
# ---- "years ago": the officer who loves penguins and our soldier when he was young (brown hair, no moustache, empty hook)
RS.S['pz_off'] = dict(COAT, shape='tube', build=.78, tall=1.08, legs_k=1.06, hair='tufts', hair_col=(176, 104, 50), glasses=True, blush=True)
RS.S['pz_sol2'] = dict(COAT, shape='tube', build=.86, tall=1.14, legs_k=1.04, hair='tufts', hair_col=(104, 66, 38), brow_col=(80, 50, 30))

"""Ricks-look draw specs for the 46 library roles (ricks_draw.py). Role look from the hits, drawn as our own characters."""
BR, DB, BK, GR, GI = (112, 72, 44), (70, 46, 34), (36, 30, 30), (168, 168, 164), (210, 120, 56)
S = {
 'brain_sleeper': dict(main=(47, 79, 160), top='pyjama', hair='side', hair_col=BR),
 'brain_inventor': dict(main=(30, 30, 36), sec=(240, 240, 236), top='suit', tie='bow', hair='side', hair_col=GR),
 'burglar_night': dict(main=(30, 30, 42), top='blackops', balaclava=True),
 'burglar_buyer': dict(main=(217, 166, 55), sec=(42, 42, 42), top='stripes', hat='beanie', hat_col=(124, 124, 128)),
 'burglar_dad': dict(main=(42, 154, 138), top='sweater', collar=(240, 240, 236), hair='tufts', hair_col=BR, glasses=True),
 'burglar_mom': dict(main=(233, 138, 168), top='blouse', hair='bun', hair_col=GI),
 'burglar_cop': dict(main=(36, 64, 170), top='uniform', badge=True, accent=(240, 196, 48), hat='peaked', hat_col=(36, 64, 170)),
 'burglar_cat': None,
 'cart_soldier': dict(main=(181, 40, 60), top='diamond', belt_plain=True, hair='cap', hair_col=BR, hat='headband', hat_col=(240, 236, 228)),
 'cart_general': dict(main=(30, 30, 34), accent=(200, 40, 40), top='scales', hat='helmet', hat_col=(40, 40, 46), horns=True, mustache=True, must_col=BK),
 'cart_officer': dict(main=(42, 58, 106), accent=(220, 190, 80), top='scales', hat='helmet', hat_col=(170, 174, 180), plume=(200, 40, 48), beard=True, must_col=BK),
 'cart_enemy': dict(main=(232, 184, 40), sec=(30, 30, 30), top='stripes', hat='helmet', hat_col=(160, 164, 170), spike=True, face=dict(deadpan=dict(mouth='teeth'))),
 'cart_chainmail': dict(main=(58, 90, 154), top='plain', hat='helmet', hat_col=(150, 150, 156), mustache=True, must_col=GI),
 'cash_kyle': dict(main=(210, 42, 42), top='polo', hair='cowlick', hair_col=(122, 82, 50)),
 'cash_customer': dict(main=(232, 192, 32), top='raincoat', hat='bucket', hat_col=(96, 110, 52), mustache=True, must_col=(106, 74, 48)),
 'cash_clerk': dict(main=(42, 160, 160), top='blouse', hair='curly', hair_col=GI, glasses=True),
 'grave_buried': dict(main=(30, 30, 34), sec=(240, 240, 236), top='suit', tie=(30, 30, 34), hair='cap', hair_col=GI, mustache='curly', must_col=GI, brow_col=(150, 80, 40)),
 'grave_neighbour': dict(main=(240, 236, 228), sec=(200, 60, 64), top='stripes', hat='nightcap', hat_col=(200, 50, 58)),
 'grave_wife': dict(main=(106, 42, 74), top='dress', hair='bun', hair_col=(58, 42, 36)),
 'grave_undertaker': dict(main=(200, 50, 58), top='plain', hat='bowler', hat_col=(40, 36, 34), mustache=True, must_col=BK),
 'inst_planter': dict(main=(42, 160, 138), top='uniform', accent=(230, 230, 224), hat='trucker', hat_col=(208, 42, 42)),
 'inst_sheriff': dict(main=(150, 132, 80), top='khaki', badge=True, accent=(230, 190, 60), hat='ranger', hat_col=(110, 76, 42), band=(70, 46, 26), shades_on_brim=True, glasses=True, mustache=True, must_col=BK,
                      face=dict(angry=dict(eyes='glow'))),
 'inst_worker': dict(main=(58, 122, 74), sec=(200, 224, 64), top='hivis', hat='hardhat', hat_col=(242, 242, 238)),
 'job_worker': dict(main=(122, 176, 224), top='shirt_tie', sec=(240, 240, 236), tie=(40, 60, 120), hair='cap', hair_col=BK),
 'job_boss': dict(main=(30, 42, 74), sec=(240, 240, 236), top='suit', tie=(200, 42, 42), hair='side', hair_col=GR, blush=True,
                  face=dict(deadpan=dict(eyes='happy', mouth='teeth'), smug=dict(eyes='happy', mouth='teeth'))),
 'job_colleague': dict(main=(122, 74, 176), top='polo', hair='cap', hair_col=BK, glasses=True),
 'pink_scientist': dict(main=(240, 240, 236), sec=(240, 240, 236), top='shirt_tie', tie=(154, 106, 48), hair='side', hair_col=BR),
 'pink_guard': dict(main=(36, 48, 90), top='uniform', badge=True, accent=(232, 196, 64), hat='peaked', hat_col=(30, 40, 76)),
 'pink_big': dict(main=(240, 240, 236), top='tank', bottom=(58, 74, 138), tattoo=True, build=1.25, face=dict(angry=dict(eyes='glow'))),
 'pink_curly': dict(main=(90, 122, 176), top='prison', hair='curly', hair_col=GI, build=0.9),
 'rail_engineer': dict(main=(240, 240, 236), sec=(42, 138, 138), top='vest', vest_mode='buttons', accent=(220, 200, 120), neck=(200, 42, 42), hair='tufts', hair_col=BR, hat='engineer', hat_col=(58, 74, 122)),
 'rail_boss': dict(main=(208, 160, 48), sec=(30, 30, 34), top='vest', chain=True, tie='bow', accent=(232, 200, 90), hat='bowler', hat_col=(34, 34, 38), hair='tufts', hair_col=BK,
                   face=dict(angry=dict(eyes='angry', mouth='teeth'))),
 'rail_tophat': dict(main=(30, 30, 34), sec=(240, 240, 236), top='suit', tie='bow', hat='tophat', hat_col=(24, 24, 28)),
 'rail_reader': dict(main=(106, 74, 48), top='coat', accent=(200, 170, 90), hat='bowler', hat_col=(110, 110, 112), glasses=True, mustache=True, must_col=DB),
 'coaster_engineer': dict(main=(232, 192, 64), sec=(58, 106, 176), top='overalls', patch=(200, 40, 40), accent=(230, 200, 90), hat='ballcap', bill='front', hat_col=(208, 42, 42), hair='tufts', hair_col=BR),
 'coaster_rival': dict(main=(216, 200, 160), sec=(240, 240, 236), top='suit', tie='bow', hair='quiff', hair_col=BK, cigar=True),
 'draw_gunslinger': dict(main=(200, 42, 42), top='fringe', belt=True, hat='cowboy', hat_col=(32, 32, 36), band=(120, 90, 50), face=dict(deadpan=dict(mouth='teeth'))),
 'draw_cowboy': dict(main=(122, 82, 50), shirt=(42, 160, 160), sec=(42, 160, 160), top='vest', vest_mode='open', belt=True, hat='cowboy', hat_col=(232, 220, 192), band=(122, 82, 50), mustache=True, must_col=BK, straw=True, tall=1.1),
 'draw_operator': dict(main=(200, 42, 42), top='fringe', hat='visor', hat_col=(58, 160, 80), mustache='curly', must_col=BK),
 'draw_players': dict(main=(122, 74, 176), top='plain', hat='cowboy', hat_col=(122, 82, 50), band=(60, 40, 24)),
 'oil_cook': dict(main=(244, 244, 240), top='chef', hat='chef', hat_col=(250, 250, 248)),
 'oil_captain': dict(main=(42, 74, 160), top='coat', accent=(232, 192, 64), trim=(200, 40, 40), hat='bicorne', hat_col=(36, 60, 140), mustache=True, must_col=(106, 74, 48), build=0.95, tall=0.9,
                     face=dict(deadpan=dict(eyes='angry', mouth='teeth', tilt=1.0))),
 'oil_pirates': dict(main=(232, 120, 58), sec=(240, 236, 220), top='stripes', hat='bandana', hat_col=(58, 90, 200)),
 'win_player': dict(main=(232, 136, 58), top='tshirt', strap=True, hair='bowl', hair_col=(122, 82, 50)),
 'win_shady': dict(main=(90, 58, 154), top='jacket_zip', hat='ballcap', hat_col=(30, 30, 34), sunglasses=True),
 'win_police': dict(main=(42, 74, 154), top='uniform', badge=True, accent=(232, 196, 64), hat='peaked', hat_col=(42, 64, 140)),
}

# ---- Bugatti thief Short cast (approved looks redrawn in the Ricks rig style, 2026-12-25)
S['bug_girl'] = dict(main=(176, 28, 40), top='qipao', skirt=0.86, hair='bun', hair_col=(30, 24, 26), accent=(222, 176, 70))        # "Girl one ok": red silk qipao, flower print, black bun + gold stick
S['bug_thief'] = dict(main=(240, 240, 236), sec=(30, 30, 36), top='stripes', hat='beanie', hat_col=(30, 30, 34), hair='tufts', hair_col=(52, 36, 30), eye_mask=True)   # "Theif one ok": striped shirt, black beanie, eye mask
S['bug_cop'] = dict(main=(34, 52, 104), top='uniform', hat='peaked', hat_col=(26, 36, 76), accent=(222, 186, 80))
S['bug_guard'] = dict(main=(58, 62, 72), sec=(222, 224, 228), top='suit', hat='ballcap', hat_col=(36, 38, 44), sunglasses=True)
# garden test (2026-12-27): own characters, one body shape each (pass 45). Limbs stay the user's "2B" thickness.
S['gt_farmer'] = dict(main=(214, 74, 48), sec=(46, 92, 150), top='overalls', accent=(240, 200, 90), shape='egg', build=1.42, tall=1.16, legs_k=0.78, bendy=True, shoe_col=(120, 74, 44), hat='strawflat', hat_col=(232, 190, 96), band=(150, 44, 40), hair='tufts', hair_col=(128, 70, 38), mustache=True, must_col=(128, 70, 38))
S['gt_farmer_nohat'] = dict(S['gt_farmer'], hat=None)
S['gt_granny'] = dict(main=(122, 58, 142), sec=(244, 232, 206), accent=(214, 172, 226), top='apron', shoe_col=(236, 176, 48), shape='bell', build=1.12, tall=1.0, legs_k=0.74, bendy=True, hair='curly', hair_col=(226, 222, 232), glasses=True, brow_col=(150, 146, 156))
S['gt_tube'] = dict(main=(56, 158, 122), top='sweater', collar=(240, 240, 232), shape='tube', build=0.66, tall=1.12, legs_k=1.36, bendy=True, shoe_col=(206, 60, 52), hair='quiff', hair_col=(48, 38, 40))
# night soup stand (2026-12-28): own characters, one body shape each
S['ns_cook'] = dict(main=(244, 240, 230), sec=(176, 40, 44), accent=(176, 40, 44), top='apron', shape='egg', build=1.46, tall=1.10, legs_k=0.74, bendy=True, shoe_col=(60, 44, 40), hat='bandana', hat_col=(196, 44, 48), mustache='curly', must_col=(44, 32, 34), hair='tufts', hair_col=(44, 32, 34))
S['ns_kid'] = dict(main=(244, 186, 44), top='raincoat', shape='bell', build=1.02, tall=0.80, legs_k=0.46, bendy=True, shoe_col=(206, 56, 52), hair='cowlick', hair_col=(150, 84, 46), blush=True)
S['ns_tall'] = dict(main=(54, 74, 128), accent=(224, 188, 92), top='coat', shape='tube', build=0.70, tall=1.18, legs_k=1.30, bendy=True, shoe_col=(120, 78, 50), hat='bowler', hat_col=(74, 60, 92), glasses=True)
# three idea pictures (2026-12-28): desert snowman, sea plug, house sweater
S['ds_man'] = dict(main=(186, 150, 92), accent=(120, 78, 40), top='khaki', shape='tube', build=0.70, tall=1.10, legs_k=1.22, bendy=True, shoe_col=(110, 66, 38), hat='ranger', hat_col=(150, 104, 58), band=(86, 50, 30), mustache=True, must_col=(92, 54, 32), hair='tufts', hair_col=(92, 54, 32))
S['ds_hot'] = dict(main=(236, 232, 220), sec=(34, 140, 150), top='stripes', shape='egg', build=1.42, tall=1.06, legs_k=0.72, bendy=True, shoe_col=(206, 70, 52), hair='cowlick', hair_col=(60, 42, 36), blush=True)
S['sp_fisher'] = dict(main=(38, 62, 112), collar=(226, 216, 196), top='sweater', shape='egg', build=1.40, tall=1.12, legs_k=0.80, bendy=True, shoe_col=(230, 176, 50), hat='beanie', hat_col=(198, 52, 46), mustache=True, must_col=(150, 142, 146), hair='tufts', hair_col=(222, 218, 212))
S['sp_kid'] = dict(main=(240, 134, 44), top='vest', sec=(244, 240, 228), vest_mode='buttons', accent=(250, 230, 160), shape='tube', build=0.74, tall=0.82, legs_k=0.62, bendy=True, shoe_col=(60, 90, 150), hat='bucket', hat_col=(244, 206, 84), hair='tufts', hair_col=(120, 66, 40))
S['sw_granny'] = dict(main=(40, 122, 126), sec=(246, 232, 204), accent=(180, 226, 220), top='apron', shape='bell', build=1.14, tall=1.0, legs_k=0.72, bendy=True, shoe_col=(196, 52, 56), hair='bun', hair_col=(226, 222, 232), glasses=True, brow_col=(150, 146, 156), blush=True)
S['sw_cold'] = dict(main=(150, 182, 224), top='pyjama', shape='tube', build=0.68, tall=1.14, legs_k=1.30, bendy=True, shoe_col=(222, 140, 160), hat='nightcap', hat_col=(94, 120, 186), hair='tufts', hair_col=(150, 90, 50))
# Wi-Fi password on the road (2026-12-28)
S['wr_quiet'] = dict(main=(232, 226, 210), sec=(62, 116, 98), top='overalls', accent=(240, 200, 90), shape='tube', build=0.70, tall=1.08, legs_k=1.12, bendy=True, shoe_col=(196, 92, 48), hat='bucket', hat_col=(226, 196, 128), hair='tufts', hair_col=(74, 48, 38))
S['wr_rich'] = dict(main=(126, 50, 132), sec=(250, 214, 120), accent=(244, 200, 80), top='suit', tie=(244, 200, 80), shape='egg', build=1.46, tall=1.12, legs_k=0.76, bendy=True, shoe_col=(40, 32, 44), hair='quiff', hair_col=(226, 170, 64), mustache=True, must_col=(200, 140, 44))

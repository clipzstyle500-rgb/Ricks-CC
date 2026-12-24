"""Bugatti thief Short: approved cast (user picks, 2026-12-23)."""
import milo_3d_sets as S
W = (250, 250, 248)
# v3 (user: 'Character look' bad vs Ricks): bigger head, narrower torso, longer legs like the Ferrari ref
S.HEAD_SCALE, S.TOR_SCALE, S.LEG_LEN = 1.3, 0.8, 1.05
# "Girl one ok": long red silk dress like the user's photo, black hair bun with a white pin
GIRL = dict(name='BugattiGirl', main=(170, 30, 40), sec=W, detail='qipao', coat_len=0.62, flare=0.92, hat='capbun', hair=(34, 26, 26), accent=(214, 166, 60))   # gold hair stick (white one looked like a floating bar)
# "Theif one ok": Rio as the thief: striped shirt, black beanie, black eye mask, green hair showing
THIEF = dict(S.COST['Sailor'], name='Thief', main=(30, 30, 34), sec=(240, 240, 236), hat='beanie', hat_col=(30, 30, 34), hair_col=(96, 168, 92), glasses='mask')
THIEF_SUIT = dict(THIEF, name='ThiefSuit', main=(26, 26, 30), sec=(240, 240, 236), tie=(150, 20, 30), detail='jacket', trousers=(26, 26, 30))   # 'He wore a suit': same mask, beanie and green hair
GUARD = dict(S.COST['Office worker'], name='Guard', main=(62, 66, 74), sec=(220, 222, 226), tie=(30, 30, 34), detail='jacket', trousers=(48, 50, 56), hat='h_cap', hat_col=(40, 42, 48))
COP = dict(S.COST['Office worker'], name='Cop', main=(30, 48, 96), sec=(200, 210, 230), tie=(20, 24, 40), detail='jacket', trousers=(26, 32, 58), hat='h_cap', hat_col=(24, 34, 70))

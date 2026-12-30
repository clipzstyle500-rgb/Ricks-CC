#!/usr/bin/env python3
"""Download Sketchfab models into analysis/blender/sf/<uid>/model.glb (git-ignored). Only CC Attribution and CC0 are allowed.
python analysis/scripts/fetch_models.py UID [UID ...]
Login: the network adds the Sketchfab token (network secret for api.sketchfab.com). Never write a token here."""
import sys, os, json, urllib.request as U
SF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'blender', 'sf')
get = lambda u: json.load(U.urlopen(U.Request(u, headers={'User-Agent': 'curl/8'}), timeout=60))
for uid in sys.argv[1:]:
    d = get('https://api.sketchfab.com/v3/models/' + uid); lic = (d.get('license') or {}).get('label', '?'); print(d['name'], '|', d['user']['displayName'], '|', lic)
    if lic not in ('CC Attribution', 'CC0 Public Domain'): print('  NOT allowed, skipped'); continue
    p = os.path.join(SF, uid, 'model.glb')
    if os.path.exists(p): print('  already here'); continue
    g = get('https://api.sketchfab.com/v3/models/%s/download' % uid)
    if 'glb' not in g: print('  no glb file, only', list(g)); continue
    os.makedirs(os.path.dirname(p), exist_ok=True); U.urlretrieve(g['glb']['url'], p); print('  saved', os.path.getsize(p) // 1024, 'KB')

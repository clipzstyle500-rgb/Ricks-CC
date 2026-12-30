#!/usr/bin/env python3
"""Download Poly Haven textures (CC0) into analysis/blender/ph/<name>/{diff,nor,rough}.jpg (git-ignored).
python analysis/scripts/fetch_textures.py wood_planks rock_face_03 ..."""
import sys, os, json, urllib.request as U
from concurrent.futures import ThreadPoolExecutor
PH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'blender', 'ph')
get = lambda u: U.urlopen(U.Request(u, headers={'User-Agent': 'curl/8'}), timeout=60).read()
def one(n):
    d = os.path.join(PH, n); os.makedirs(d, exist_ok=True); j = json.loads(get('https://api.polyhaven.com/files/' + n)); r = []
    for k, f in (('Diffuse', 'diff.jpg'), ('nor_gl', 'nor.jpg'), ('Rough', 'rough.jpg')):
        p = os.path.join(d, f)
        if k in j and not os.path.exists(p): open(p, 'wb').write(get(j[k]['1k']['jpg']['url'])); r.append(f)
    return n, r
with ThreadPoolExecutor(6) as ex:
    for x in ex.map(one, sys.argv[1:]): print(*x)

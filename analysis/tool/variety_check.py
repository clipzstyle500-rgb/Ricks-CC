#!/usr/bin/env python3
"""Check a new script for sameness against the 14 hit scripts (and any earlier scripts you add).
    python variety_check.py new_script.txt [--family A] [--recent B,A,C,D]
Families: A mocked inventor's trick beats rival | B cheater caught | C hidden motive reveal |
          D system/loophole explained | E body/brain phenomenon | F other
"""
import sys, json, os, argparse, re
from sklearn.feature_extraction.text import TfidfVectorizer
H = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--family'); ap.add_argument('--recent', default='')
a = ap.parse_args()
hits = json.load(open(os.path.join(H, 'hit_scripts.json'))); new = open(a.script).read()
names = list(hits); X = TfidfVectorizer(stop_words='english').fit_transform(list(hits.values()) + [new])
sims = (X[:-1] @ X[-1].T).toarray().ravel()
print('Most similar hit scripts (cosine; hits vs each other: median 0.03, max 0.10):')
for s, n in sorted(zip(sims, names), reverse=True)[:3]: print(f'  {n:16s} {s:.3f}' + ('  <-- TOO CLOSE' if s > 0.12 else ''))
if a.family:
    rec = [x.strip() for x in a.recent.split(',') if x.strip()]
    k = rec[:5].count(a.family)
    print(f'Family {a.family}: used {k} times in the last {min(5,len(rec))} uploads ->', 'OK' if k == 0 else 'ROTATE (same outcome again)')

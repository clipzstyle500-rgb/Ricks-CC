import json,glob,numpy as np
from scenedetect import detect, AdaptiveDetector, ContentDetector
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
files=sorted(glob.glob(U+'*.mp4'))
R={r['name']:r for r in json.load(open('../work/results.json'))}
R.update({r['name']:r for r in json.load(open('../work2/results.json'))})
out={}
for f in files:
    pre=f.split('/')[-1][:8]
    name=next(k for k in R if k.startswith(pre))
    sc=detect(f, ContentDetector(threshold=12, min_scene_len=8))
    psd=[s[0].get_seconds() for s in sc[1:]]
    ours=[t['t'] for t in R[name]['transitions']]
    m_o=[min([abs(o-p) for p in psd]+[9])<=0.5 for o in ours]
    m_p=[min([abs(o-p) for o in ours]+[9])<=0.5 for p in psd]
    out[name]=dict(psd=psd,ours=ours,kinds=[t['kind'] for t in R[name]['transitions']],m_o=m_o,m_p=m_p)
    print(name[:30],len(ours),len(psd),'ours_confirmed',sum(m_o),'psd_confirmed',sum(m_p),flush=True)
json.dump(out,open('xcheck.json','w'))

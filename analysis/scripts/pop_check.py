#!/usr/bin/env python3
"""Finds things that appear, vanish or flip in ONE frame (local block change much bigger than in the frames around it).
python analysis/scripts/pop_check.py FRAMES_DIR K:1675:1927 I:1318:1512 ...     (TAKE:FIRST:LAST+1)
Prints (strength, frame, place in a 360x640 picture). Most hits are normal movement: look at frames f-2..f+1 of the strongest ones."""
import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1].rstrip('/')+'/'   # folder with the full-size frames
for T,a,b in[(x.split(':')[0],*map(int,x.split(':')[1:])) for x in sys.argv[2:]]:
    rd=lambda f:cv2.resize(cv2.imread(D+'%s%04d.png'%(T,f)),(360,640),interpolation=cv2.INTER_AREA).astype(np.float32)
    with ThreadPoolExecutor(4) as ex: I=list(ex.map(rd,range(a,b)))
    c=np.array([cv2.resize(np.abs(I[i]-I[i-1]).mean(2),(18,32),interpolation=cv2.INTER_AREA) for i in range(1,len(I))]); hits=[]
    for i in range(2,len(c)-2):
        o=np.max([c[i-2],c[i-1],c[i+1],c[i+2]],0); e=c[i]-1.5*o; y,x=np.unravel_index(e.argmax(),e.shape)
        if e[y,x]>12: hits.append((round(float(e[y,x])),a+1+i,'x%d y%d'%(x*20,y*20)))
    print(T,sorted(hits,reverse=True)[:14])

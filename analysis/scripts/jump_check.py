#!/usr/bin/env python3
"""Whole-frame check of one take: sudden jumps, still frames, dark frames.
python analysis/scripts/jump_check.py FRAMES_DIR TAKE_LETTER FIRST LAST+1      (files are named K1700.png)"""
import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
d,T,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
rd=lambda f:cv2.resize(cv2.imread('%s/%s%04d.png'%(d,T,f)),(180,320),interpolation=cv2.INTER_AREA).astype(np.float32)
with ThreadPoolExecutor(4) as ex: I=list(ex.map(rd,range(a,b)))
c=np.array([np.abs(I[i]-I[i-1]).mean() for i in range(1,len(I))]);m=np.array([np.median(c[max(0,i-5):i+6]) for i in range(len(c))])
print(T,len(I),'min change %.1f max %.1f'%(c.min(),c.max()),'jumps',[(a+1+i,round(float(c[i]/m[i]),2)) for i in np.where(c>1.6*m)[0]],'dark',[a+i for i,x in enumerate(I) if x.mean()<40])

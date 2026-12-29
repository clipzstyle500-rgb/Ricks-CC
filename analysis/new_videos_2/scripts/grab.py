import cv2,glob,sys
P=dict(gold='fae7740b',thief='c773a0ac',rust='af0f12d9',wifi='1f8069f9',sheriff='7d416d73',chopsticks='d37021f7',bridge='f2e39c95')
def path(n): return glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'+P[n]+'-*.mp4')[0]
def frames(n,idx):
    c=cv2.VideoCapture(path(n)); w=set(idx); o={}; i=0; m=max(idx)
    c.set(cv2.CAP_PROP_POS_FRAMES,0)
    while i<=m:
        if not c.grab(): break
        if i in w: o[i]=c.retrieve()[1]
        i+=1
    return [o[k] for k in idx if k in o]
def sheet(rows,out,w):
    import numpy as np
    L=[]
    for lab,fs in rows:
        r=[cv2.resize(f,(w,int(f.shape[0]*w/f.shape[1])),interpolation=cv2.INTER_AREA) for f in fs]; r=np.hstack(r).copy(); cv2.putText(r,lab,(6,22),0,.6,(0,0,0),4); cv2.putText(r,lab,(6,22),0,.6,(255,255,255),1); L.append(r)
    W=max(r.shape[1] for r in L); L=[np.pad(r,((0,0),(0,W-r.shape[1]),(0,0))) for r in L]; cv2.imwrite(out,np.vstack(L),[1,88])

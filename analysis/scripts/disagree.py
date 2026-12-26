import json,glob,cv2,numpy as np,sys
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
X=json.load(open('xcheck.json'))
pre=sys.argv[1]
name=next(k for k in X if k.startswith(pre)); d=X[name]
f=next(g for g in glob.glob(U+'*.mp4') if pre in g)
items=[('O',t,k) for t,k,m in zip(d['ours'],d['kinds'],d['m_o']) if not m]+[('P',t,'') for t,m in zip(d['psd'],d['m_p']) if not m]
items.sort(key=lambda x:x[1])
cap=cv2.VideoCapture(f)
def fr(t):
    cap.set(cv2.CAP_PROP_POS_MSEC,max(0,t)*1000); ok,im=cap.read(); return cv2.resize(im,(135,240))
rows=[]
for i,(src,t,k) in enumerate(items):
    ims=[fr(t+dt) for dt in (-0.6,-0.2,0.2,0.6)]
    r=np.hstack(ims); cv2.putText(r,f'{i} {src} {t:.2f} {k[:6]}',(3,15),0,0.45,(0,0,255),2); rows.append(r)
json.dump(items,open(f'dis_{pre}.json','w'))
for j in range(0,len(rows),6):
    cv2.imwrite(f'dis_{pre}_{j//6}.jpg',np.vstack(rows[j:j+6]))
print(len(items))

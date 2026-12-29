import cv2,numpy as np,sys,json
n=sys.argv[1]; W='/tmp/claude-0/s/543218172822/scratchpad/v3/'; c=cv2.VideoCapture(W+n+'.mp4'); fps=c.get(5); G=[];F=[];i=0
while True:
    ok,f=c.read()
    if not ok: break
    h,w=f.shape[:2]; s=cv2.resize(f,(180,int(180*h/w))); G.append(s); i+=1
G=np.array(G); T=len(G); H=[cv2.calcHist([cv2.cvtColor(g,cv2.COLOR_BGR2HSV)],[0,1,2],None,[12,6,6],[0,180,0,256,0,256]).flatten() for g in G]; H=[h/h.sum() for h in H]
gr=[cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(float) for g in G]
d=np.array([0]+[np.abs(gr[k]-gr[k-1]).mean() for k in range(1,T)]); hd=np.array([0]+[np.abs(H[k]-H[k-1]).sum() for k in range(1,T)])
cuts=[0]
def sig(k):
    g=G[k].copy(); hh=g.shape[0]; g=np.vstack([g[:int(.58*hh)],g[int(.80*hh):]]); hv=cv2.cvtColor(g,cv2.COLOR_BGR2LAB); o=[]
    for y in range(3):
        for x in range(2): q=hv[y*g.shape[0]//3:(y+1)*g.shape[0]//3,x*90:(x+1)*90]; h=np.concatenate([cv2.calcHist([q],[c_],None,[16],[0,256]).flatten() for c_ in range(3)]); o.append(cv2.GaussianBlur(h.reshape(3,16),(3,1),0).flatten()/q.shape[0]/q.shape[1])
    return np.array(o)
S_=[sig(k) for k in range(T)]; r_=5; D=np.zeros(T)
for k in range(r_,T-r_): D[k]=np.abs(S_[k+r_]-S_[k-r_]).sum()/12/3*2
th=max(.42,np.median(D)*2.2)
for k in range(r_,T-r_):
    if D[k]>th and D[k]==D[max(0,k-9):k+10].max() and k-cuts[-1]>=12: cuts.append(k)
print(n,'D pct',[round(float(np.percentile(D,q)),2) for q in (50,80,90,95,99)],'th %.2f'%th)
b=cuts+[T]; sh=[]
for a,e in zip(b,b[1:]):
    m=G[(a+e)//2]; hs=cv2.cvtColor(m,cv2.COLOR_BGR2HSV); lab=cv2.cvtColor(m,cv2.COLOR_BGR2LAB)
    A=gr[min(a+4,T-1)].astype(np.uint8); z=dx=dy=None
    p=cv2.goodFeaturesToTrack(A,200,.01,5)
    if p is not None:
        acc=np.eye(3); prev=A
        for q in range(a+6,e-5,2):
            cur=gr[q].astype(np.uint8); p=cv2.goodFeaturesToTrack(prev,200,.01,5)
            if p is None: continue
            t,st,_=cv2.calcOpticalFlowPyrLK(prev,cur,p,None); ok=st[:,0]==1
            if ok.sum()>12:
                M,_=cv2.estimateAffinePartial2D(p[ok],t[ok])
                if M is not None: acc=np.vstack([M,[0,0,1]])@acc
            prev=cur
        ctr=acc@np.array([90,m.shape[0]/2,1]); z=float(np.hypot(acc[0,0],acc[1,0])); dx=float((ctr[0]-90)/180); dy=float((ctr[1]-m.shape[0]/2)/m.shape[0])
    sh.append(dict(t=round(a/fps,2),s=round((e-a)/fps,2),sat=round(float(hs[...,1].mean()/2.55)),L=round(float(lab[...,0].mean()/2.55)),zoom=z and round(z,2),dx=dx and round(dx,2),dy=dy and round(dy,2)))
json.dump(sh,open(W+n+'.json','w')); L=[x['s'] for x in sh]
print(n,'fps %.0f dur %.1f shots %d mean %.2f med %.2f | sat %.0f L %.0f | moving(zoom>4%% or pan>4%%) %.0f%% push-in %.0f%% pull-out %.0f%%'%(fps,T/fps,len(sh),np.mean(L),np.median(L),np.mean([x['sat'] for x in sh]),np.mean([x['L'] for x in sh]),100*np.mean([(abs((x['zoom'] or 1)-1)>.04 or abs(x['dx'] or 0)>.04 or abs(x['dy'] or 0)>.04) for x in sh]),100*np.mean([(x['zoom'] or 1)>1.04 for x in sh]),100*np.mean([(x['zoom'] or 1)<.96 for x in sh])))
c=cv2.VideoCapture(W+n+'.mp4'); im=[]
for a,e in zip(b,b[1:]):
    c.set(1,(a+e)//2); ok,f=c.read(); f=cv2.resize(f,(200,356)); cv2.putText(f,'%d  %.1fs'%(len(im)+1,a/fps),(4,16),0,.5,(0,0,255),2); im.append(f)
co=9
for pg in range(0,len(im),27):
    q=im[pg:pg+27]; q+=[np.zeros((356,200,3),np.uint8)]*(-len(q)%co); cv2.imwrite(W+f'{n}_{pg//27}.jpg',np.vstack([np.hstack(q[r:r+co]) for r in range(0,len(q),co)]))

# one pass per video at 180x320: colour, light, camera speed, character/prop motion left after removing the camera
import sys,json,cv2,numpy as np; cv2.setNumThreads(1)
f,out=sys.argv[1:3]; c=cv2.VideoCapture(f); P=None; R=[]; pal=[]; i=0
m=np.ones((320,180),bool); m[190:256]=False
while True:
    ok,fr=c.read()
    if not ok: break
    s=cv2.resize(fr,(180,320),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY); r={}
    if i%3==0:
        hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)[m]; lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(float)[m]; L=lab[:,0]/2.55
        r=dict(L=L.mean(),Lsd=L.std(),p1=np.percentile(L,1),p99=np.percentile(L,99),S=hsv[:,1].mean()/2.55,warm=(lab[:,2]-128).mean(),gr=(lab[:,1]-128).mean(),hues=int((np.bincount(hsv[(hsv[:,1]>90)&(hsv[:,2]>60)][:,0]//15,minlength=12)>0.05*len(hsv)).sum()))
        G=cv2.cvtColor(cv2.resize(fr,(360,640),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); lp=cv2.Laplacian(G.astype(np.float32),cv2.CV_32F); lp[380:515]=0; r['sharp']=float(lp.var())
        if i%15==0: pal.append(s[m][::37])
    if P is not None:
        p=cv2.goodFeaturesToTrack(P,150,.01,6); d=np.nan; zz=1.; ex=0.; il=0.
        if p is not None and len(p)>12:
            q,st,_=cv2.calcOpticalFlowPyrLK(P,g,p,None); k=st[:,0]==1
            if k.sum()>10:
                A,inl=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=1.0)
                if A is not None:
                    il=float(inl.mean()); zz=float(np.hypot(A[0,0],A[1,0])); ctr=A[:,:2]@np.array([90,160.])+A[:,2]-np.array([90,160.]); d=float(np.hypot(*ctr))
                    w=cv2.warpAffine(P,A,(180,320),borderMode=cv2.BORDER_REPLICATE); df=cv2.GaussianBlur(cv2.absdiff(w,g),(3,3),0); ex=float((df[m]>18).mean()*100)
        r.update(pan=None if d!=d else d/180*100,zoom=zz,inl=il,act=ex)
    R.append(r); P=g; i+=1
X=np.vstack(pal).astype(np.float32); X=X[np.random.RandomState(0).choice(len(X),min(20000,len(X)),False)]
_,lb,ce=cv2.kmeans(cv2.cvtColor(X[None].astype(np.uint8),cv2.COLOR_BGR2LAB)[0].astype(np.float32),8,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS)
sh=np.bincount(lb[:,0],minlength=8)/len(lb); rgb=cv2.cvtColor(ce[None].astype(np.uint8),cv2.COLOR_LAB2RGB)[0]
o=np.argsort(-sh); json.dump(dict(rows=R,pal=[['#%02x%02x%02x'%tuple(int(v) for v in rgb[k]),round(float(sh[k])*100,1)] for k in o]),open(out,'w'))

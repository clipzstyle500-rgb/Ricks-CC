import sys; sys.path.insert(0,sys.path[0]); from hook_hide_find import *
from scipy.ndimage import gaussian_filter1d
def one(a):
    f,X,Y,W=a; im=cv2.imread(f'{D}F{f:04d}.png'); H=int
    x0,x1=H(X+.55*W),min(719,H(X+1.32*W)); y0,y1=H(Y-.62*W),min(1279,H(Y+.22*W)); b=im[y0:y1,x0:x1].copy(); h,w=b.shape[:2]; c=b.astype(int); v=c.max(2); mn=c.min(2); R=c[...,2]; B=c[...,0]
    yy,xx=np.mgrid[y0:y1,x0:x1]; ry=(yy-Y)/W; rx=(xx-X)/W
    g=gold(b).astype(bool); g&=~((ry>-.05)&(rx<1.035)); g&=(ry<.13); g&=~((ry>-.05)&(ry<.0)&(rx<1.06)&False)
    white=(mn>105)&(v-mn<70)&~g; pts=[]
    for r in range(h):
        k=np.where(white[r]&(rx[r]<1.22))[0]
        if len(k) and k[-1]+2<w and v[r,min(w-1,k[-1]+3)]<95: pts.append((r,k[-1]))
    # strap edge: robust line x = p*r + q
    best=(0,None); rng=np.random.default_rng(0); P=np.array(pts,float) if pts else np.zeros((0,2))
    for _ in range(200):
        if len(P)<8: break
        p,q=P[rng.choice(len(P),2,replace=False)]
        if abs(p[0]-q[0])<4: continue
        m=(q[1]-p[1])/(q[0]-p[0])
        if not .35<m<.95: continue
        n=(abs(P[:,1]-(p[1]+m*(P[:,0]-p[0])))<1.2).sum()
        if n>best[0]: best=(n,(m,p[1]-m*p[0]))
    if best[1] is None or best[0]<8: return f,0
    m,q=best[1]; th=max(2,.052*W); rr=np.arange(h)[:,None]; L=m*rr+q; cc=np.arange(w)[None]; strap=cc<=L; edge=(cc>L)&(cc<=L+th)
    fin=(R>42)&(B>R+22)&~g; 
    if not g.any(): return f,1
    t=max(3,np.where(g.any(1))[0][0]-H(.05*W)-1); ref=np.median(b[t-3:t].astype(np.float32),0)
    teal=lambda z:(z[...,0]>z[...,2]+28)&(z[...,2]<45)&(z[...,0]>60)
    ok=teal(ref); lt=np.where(ok)[0]
    if len(lt)<3: return f,2
    ref=np.stack([np.interp(np.arange(w),lt,ref[lt,i]) for i in range(3)],1)
    def left_edge(rs):
        out=[]
        for r in rs:
            k=np.where(teal(c[r]))[0]
            if len(k): out.append(k[-1]+1)
        return np.median(out) if out else None
    e0=left_edge(range(t-3,t)); bt=min(h-1,H((.17+.62)*W)); e1=left_edge(range(bt-3,bt)); e1=e0 if e1 is None or abs(e1-e0)>.12*W else e1
    E=e0+(e1-e0)*(rr-t)/max(1,bt-t); body=cc>=E
    rad=H(round(.055*W))+1; near=cv2.dilate(g.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*rad+1,2*rad+1))).astype(bool)&(~fin)&~((ry>-.05)&(rx<1.03))
    ink=np.array([33,24,34],np.float32); fill=np.repeat(ref[None],h,0); fill=np.where((edge|body)[...,None],ink,fill)
    M=near&~strap&~(body&~g); M|=g&~strap; warm=(R>B+10)&~((mn>105)&(v-mn<70))&(ry<-.015)&(ry>-.6)&(cc>L+1); M|=warm&cv2.dilate(near.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    lay=b.astype(np.float32).copy(); lay[M]=fill[M]; bl=cv2.GaussianBlur(lay,(3,3),0); lay[M]=bl[M]
    im[y0:y1,x0:x1]=np.clip(lay,0,255).astype(np.uint8); cv2.imwrite(f'{O}F{f:04d}.png',im); return f,3
if __name__=='__main__':
    with Pool(4) as p: r=p.map(rims,range(1033,1212))
    d={}
    for f,o in r:
        o=[q for q in o if q[2]>65 and (f<1060 or q[2]>70)]
        if f==1052: o=[q for q in o if q[0]<300]
        if o and f!=1110: d[f]=o[0]
    F=np.arange(1033,1212); K=sorted(d); T=[np.interp(F,K,[d[k][i] for k in K]) for i in (0,1,2)]
    with Pool(4) as p: [print(z,end=' ') for z in p.map(one,[(int(f),T[0][i],T[1][i],T[2][i]) for i,f in enumerate(F)]) if z[1]!=3]
    fs=[1034,1038,1044,1052,1060,1068,1076,1082,1088,1094,1098,1103,1108,1112,1120,1126,1184,1190,1200,1211]; sh=np.zeros((4*400,10*200,3),np.uint8)
    for j,f in enumerate(fs):
        i=f-1033; X,Y,W=(T[k][i] for k in range(3))
        for q,dd in enumerate((D,O)):
            a=cv2.imread(f'{dd}F{f:04d}.png'); a=cv2.copyMakeBorder(a,0,0,0,200,cv2.BORDER_CONSTANT); c=a[int(Y-1.4*W):int(Y+.6*W),int(X+.5*W):int(X+1.5*W)]; sh[(j//10*2+q)*400:(j//10*2+q+1)*400,j%10*200:j%10*200+200]=cv2.resize(c,(200,400))
    cv2.imwrite(S+'b5.png',sh)

import cv2,numpy as np,glob,csv
from concurrent.futures import ProcessPoolExecutor
def m(p):
    f=cv2.resize(cv2.imread(p),(360,640),interpolation=cv2.INTER_AREA); L=cv2.cvtColor(f.astype(np.float32)/255,cv2.COLOR_BGR2LAB); l,a,b=cv2.split(L); C=np.hypot(a,b)
    g=l.astype(np.float32); e=np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1)); th=[slice(0,213),slice(213,427),slice(427,640)]
    s=cv2.GaussianBlur(l,(0,0),20); hp=np.abs(l-cv2.GaussianBlur(l,(0,0),1.5))
    q=(f//32).reshape(-1,3); q=q[:,0]*64+q[:,1]*8+q[:,2]
    lo,hi=l<np.percentile(l,25),l>np.percentile(l,75)
    blk=e[:640,:360].reshape(16,40,9,40).mean((1,3))
    return [p[:-4],l.mean(),C.mean(),np.percentile(l,95)-np.percentile(l,5),*[e[t].mean() for t in th],*[l[t].mean() for t in th],s.max()-s.min(),hp.mean(),(np.bincount(q,minlength=512)>230).sum(),b[hi].mean()-b[lo].mean(),(l<15).mean()*100,(l>97).mean()*100,(blk<6).mean()*100]
H='name L chroma contrast edge_top edge_mid edge_low L_top L_mid L_low light_range fine colours warm_minus black white empty'.split()
if __name__=='__main__':
    cv2.setNumThreads(1); P=sorted(glob.glob('[RO]_*_??.png'))
    S='/home/user/Ricks-CC/analysis/rio_clips/stills/'; import os
    M=[x for x in ('tree_house.png','train_breakfast.png','airport_home.png') if os.path.exists(S+x)]
    for x in M: cv2.imwrite('M_'+x,cv2.imread(S+x))
    with ProcessPoolExecutor(4) as e: R=list(e.map(m,P+['M_'+x for x in M],chunksize=8))
    w=csv.writer(open('bg.csv','w')); w.writerow(H); w.writerows([[r[0]]+[round(float(v),2) for v in r[1:]] for r in R])
    A=np.array([r[1:] for r in R],float); n=np.array([r[0] for r in R]); g=np.array([x[0] for x in n])
    print(f"{'':13}{'Ricks med (p10-p90)':>26}{'Other med (p10-p90)':>26}  "+' '.join(x[:-4][:9].rjust(10) for x in M))
    for j,h in enumerate(H[1:]):
        t=lambda v:f"{np.median(v):.1f} ({np.percentile(v,10):.1f}-{np.percentile(v,90):.1f})"
        print(f"{h:13}{t(A[g=='R',j]):>26}{t(A[g=='O',j]):>26}  "+' '.join(f"{v:10.1f}" for v in A[g=='M',j]))

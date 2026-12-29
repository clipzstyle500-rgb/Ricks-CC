# painted day sky from a CC0 sky photo (Poly Haven kloofendal_48d_partly_cloudy_puresky): own blue, warm white clouds with blue-grey undersides, brush look
import cv2,numpy as np,sys
i=cv2.imread(sys.argv[1]); i=cv2.resize(i,(6144,3072),interpolation=cv2.INTER_AREA); H,W=i.shape[:2]
f=i.astype(np.float32)/255; mx,mn=f.max(2),f.min(2); sat=(mx-mn)/(mx+1e-3)
a=np.clip((.46-sat)/.24,0,1); a=cv2.GaussianBlur(a,(0,0),2.2); a=np.clip((a-.30)/.32,0,1); a=a*a*(3-2*a)                      # cloud cover with clean painted edges
l=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); l=cv2.bilateralFilter(l,0,28,9); l=cv2.medianBlur(l,13).astype(np.float32)/255
lo,hi=np.percentile(l[(a>.8)&(np.arange(H)[:,None]<H*.48)],(6,90)); t=np.clip((l-lo)/(hi-lo),0,1); t=t*t*(3-2*t); t=.5*t+.5*cv2.GaussianBlur(np.round(t*5)/5,(0,0),3)
K=lambda *c:np.array(c,np.float32)
c0,c1,c2=K(.50,.58,.74),K(.80,.83,.89),K(1.,.975,.92); T=t[...,None]; col=np.where(T<.5,c0+(c1-c0)*T*2,c1+(c2-c1)*(T*2-1))
el=90-np.arange(H,dtype=np.float32)/H*180; P=[-90,0,4,12,28,55,90];C=K((.78,.86,.90),(.80,.89,.94),(.60,.81,.94),(.33,.66,.91),(.14,.47,.83),(.06,.33,.72),(.04,.26,.64)); sky=np.stack([np.interp(el,P,C[:,k]) for k in range(3)],-1)[:,None].astype(np.float32)
hz=(np.clip(1-el/11,0,1)**1.3*.75)[:,None,None]; col=col*(1-hz)+K(.84,.91,.95)*hz; a=a*np.where(el<0,0,1)[:,None]
o=sky*(1-a[...,None])+col*a[...,None]; o=(np.clip(o,0,1)[...,::-1]*255).astype(np.uint8); cv2.imwrite('sky8.png',np.roll(o,int(W*.41),1)); cv2.imwrite('sky8_v.jpg',cv2.resize(o[:H//2+60],(1800,470),interpolation=cv2.INTER_AREA))

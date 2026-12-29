import cv2,glob,json,numpy as np,pandas as pd
from scipy.stats import spearmanr
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
P=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df','95f47065','a5e46eac','dc1c5a3c']
S=pd.read_csv('/home/user/Ricks-CC/analysis/per_shot_from_frames.csv')
N=['Instinct','Storm Oil','Window','Pink Prison','Railroads','Grave Bell','Roller Coasters','Cashiers','Burglar','Brain','Job Japan','Cart','Second Draw','Random Numbers']
res={k:[] for k in ['vign','grain','flat','smooth','edge','shadow_hue','high_hue','shadow_b','high_b','haze_sat','haze_con','bloom','levels']}
avg=np.zeros((320,180,3));cnt=0
for p,n in zip(P,N):
  cap=cv2.VideoCapture(next(x for x in glob.glob(U+'*.mp4') if p in x))
  for _,s in S[S.video==n.replace(' ','_')].iterrows():
    cap.set(0,(s.start_s+s.dur_s/2)*1000);ok,im=cap.read()
    if not ok: continue
    im=im.astype(np.float32);lab=cv2.cvtColor(im/255,cv2.COLOR_BGR2LAB);L=lab[...,0];A=lab[...,1];B=lab[...,2]
    m=np.ones(L.shape,bool);m[860:945]=False  # caption band
    avg+=cv2.resize(L,(180,320))[...,None];cnt+=1
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    # grain: residual after 3x3 median in flat areas
    med=cv2.medianBlur(g.astype(np.uint8),3).astype(np.float32);gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1);gm=np.hypot(gx,gy)
    flat=(gm<8)&m;res['grain'].append(float(np.std((g-med)[flat])) if flat.sum()>1000 else np.nan)
    # gradient classes
    res['flat'].append(float(np.mean(gm[m]<2)));res['smooth'].append(float(np.mean((gm[m]>=2)&(gm[m]<30))));res['edge'].append(float(np.mean(gm[m]>=120)))
    # split toning
    sh=m&(L<25);hi=m&(L>75)
    if sh.sum()>500: res['shadow_hue'].append(float(np.degrees(np.arctan2(B[sh].mean(),A[sh].mean()))%360));res['shadow_b'].append(float(B[sh].mean()))
    if hi.sum()>500: res['high_hue'].append(float(np.degrees(np.arctan2(B[hi].mean(),A[hi].mean()))%360));res['high_b'].append(float(B[hi].mean()))
    # haze: top third (usually far) vs bottom-middle (near) saturation/contrast
    hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
    top=hsv[:400,...];bot=hsv[500:850,...]
    res['haze_sat'].append(float(top[...,1].mean()-bot[...,1].mean()));res['haze_con'].append(float(L[:400].std()-L[500:850].std()))
    # bloom: brightness falloff around clipped highlights
    hb=(g>245).astype(np.uint8)
    if 50<hb.sum()<20000:
      ring1=cv2.dilate(hb,np.ones((9,9)))-hb;ring2=cv2.dilate(hb,np.ones((41,41)))-cv2.dilate(hb,np.ones((25,25)))
      res['bloom'].append(float(g[ring1>0].mean()-g[ring2>0].mean()))
    # tonal levels: count peaks in luminance histogram of the largest flat-shaded region
    hist=np.histogram(L[m],bins=100,range=(0,100))[0];res['levels'].append(int(((hist[1:-1]>hist[:-2])&(hist[1:-1]>hist[2:])&(hist[1:-1]>0.01*hist.sum())).sum()))
  print(n,flush=True)
avg/=cnt;a=avg[...,0];yy,xx=np.mgrid[0:320,0:180];r=np.hypot((xx-90)/90,(yy-160)/160)
prof=[float(a[(r>=k/10)&(r<(k+1)/10)].mean()) for k in range(0,14)]
out={k:float(np.nanmedian(v)) for k,v in res.items()};out['radial_profile']=prof;out['n_frames']=cnt
out['corner_vs_centre']=float(a[r>1.2].mean()-a[r<0.3].mean())
json.dump(out,open('forensics.json','w'),indent=1);print(json.dumps(out,indent=1))
cv2.imwrite('avg_all.png',cv2.normalize(a,None,0,255,cv2.NORM_MINMAX).astype(np.uint8))
# outline width vs head size
H=json.load(open('../work/heads_valid.json'));d=np.array([h['diam_pct'] for h in H]);o=np.array([h['outline_px'] for h in H])
print('outline vs head diam spearman',spearmanr(d,o),'outline/diam ratio median',np.median(o/(d/100*720)))
print('head L_std median',np.median([h['L_std'] for h in H]),'shade top-bottom median',np.median([h['shade_top_minus_bottom'] for h in H]))

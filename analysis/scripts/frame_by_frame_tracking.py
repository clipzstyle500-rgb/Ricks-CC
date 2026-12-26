import glob,json,cv2,numpy as np,csv,os,sys
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
P=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df','95f47065','a5e46eac','dc1c5a3c']
N=['Instinct','Storm Oil','Window','Pink Prison','Railroads','Grave Bell','Roller Coasters','Cashiers','Burglar','Brain','Job Japan','Cart','Second Draw','Random Numbers']
OUT='/home/user/Ricks-CC/analysis/frame_timeline';os.makedirs(OUT,exist_ok=True)
RES={}
for d in ('../work','../work2'):
  for r in json.load(open(d+'/results.json')): RES[r['name'][:8]]=r
def g(p,pat): return (glob.glob(f'../work/{pat}{p}*')+glob.glob(f'../work2/{pat}{p}*'))[0]
capb=np.ones((160,90),bool);capb[96:128]=False
yy,xx=np.mgrid[0:160,0:90]
for p,n in zip(P,N):
  S=json.load(open(g(p,'sig_')));fps=S['fps'];R=S['rows'];W=json.load(open(g(p,'words_')))
  res=RES[p];tr=res['transitions'];bounds=[0]+[t['t'] for t in tr]+[res['dur']]
  trf={int(round(t['t']*fps)):t['kind'] for t in tr}
  cap=cv2.VideoCapture(next(x for x in glob.glob(U+'*.mp4') if p in x));rows=[];i=0;bar=[]
  while True:
    o,im=cap.read()
    if not o:break
    r=R[i] if i<len(R) else {};t=i/fps
    sm=cv2.resize(im,(90,160),interpolation=cv2.INTER_AREA)
    lab=cv2.cvtColor(sm,cv2.COLOR_BGR2LAB).astype(np.float32);L=lab[...,0]/2.55;A=lab[...,1]-128;B=lab[...,2]-128
    hsv=cv2.cvtColor(sm,cv2.COLOR_BGR2HSV)
    px=sm[capb].reshape(-1,3).astype(np.float32)
    _,lb,cen=cv2.kmeans(px,3,None,(3,8,1.0),1,cv2.KMEANS_PP_CENTERS);cnt=np.bincount(lb.flatten(),minlength=3);od=np.argsort(-cnt)
    hexs=['#%02x%02x%02x'%tuple(int(c) for c in cen[k][::-1]) for k in od]
    sal=np.sqrt((L-L.mean())**2+(A-A.mean())**2+(B-B.mean())**2);sal=cv2.GaussianBlur(sal,(0,0),3);sal[~capb]=0;wg=sal**2+1e-6
    gr=cv2.cvtColor(cv2.resize(im,(180,320)),cv2.COLOR_BGR2GRAY);lap=cv2.Laplacian(gr,cv2.CV_32F);lap[192:256]=0
    edge=cv2.Canny(cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY),80,160)[capb].mean()/2.55
    shot=int(np.searchsorted(bounds,t,side='right'))
    wd=next((x['w'] for x in W if x['s']<=t<x['e']),'')
    am,bm=float(A[capb].mean()),float(B[capb].mean())
    rows.append(dict(frame=i,t_ms=round(1000*t,1),pct=round(100*t/res['dur'],2),shot=shot,transition=trf.get(i,''),
      pan_x=round(r.get('tx',0),2),pan_y=round(r.get('ty',0),2),zoom_pct=round(100*(r.get('scale',1)-1),3),rot_deg=round(r.get('rot',0),3),
      track_conf=round(r.get('inl',0),2),content_motion=round(r.get('comp',0),2),frame_change=round(r.get('diff',0),2),
      L=round(float(L[capb].mean()),1),contrast=round(float(L[capb].std()),1),sat=round(float(hsv[...,1][capb].mean()/2.55),1),
      warmth=round(bm+0.5*am,1),hue_deg=int(np.degrees(np.arctan2(bm,am))%360),
      colourful=round(float(np.hypot(A[capb].std(),B[capb].std())+0.3*np.hypot(am,bm)),1),
      col1=hexs[0],col2=hexs[1],col3=hexs[2],col1_share=round(cnt[od[0]]/cnt.sum(),2),
      sharp=int(lap.var()),detail=round(float(edge),1),subj_x=round(float((xx*wg).sum()/wg.sum()/90),3),subj_y=round(float((yy*wg).sum()/wg.sum()/160),3),word=wd))
    bar.append(sm[:96].reshape(-1,3).mean(0))
    i+=1
  with open(f'{OUT}/{n.replace(" ","_")}.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  np.save(f'bar_{p}.npy',np.array(bar));print(n,i,flush=True)

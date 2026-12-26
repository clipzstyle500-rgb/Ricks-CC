import json,glob,cv2,numpy as np,csv,os
files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'))
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
rows=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/full_shot_list.csv')))
vids=[];[vids.append(r['video']) for r in rows if r['video'] not in vids]
R={}
for vi,f in enumerate(files):
  sig=json.load(open('sig_'+os.path.basename(f).replace('_-_Ricks_Clips_720p__h264.mp4','')+'.json'))['rows']
  shots=[(float(r['start']),float(r['end'])) for r in rows if r['video']==vids[vi]]
  cap=cv2.VideoCapture(f);i=0;acc=None;n=0;sh=[];sp=[];shotid=[];perframe=[]
  mids={int((a+b)/2*30):k for k,(a,b) in enumerate(shots)};midstats={}
  while True:
    ok,fr=cap.read()
    if not ok: break
    if i%2==0:
      s=cv2.resize(fr,(360,640),interpolation=cv2.INTER_AREA);g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY).astype(np.float32)
      acc=g if acc is None else acc+g;n+=1
      gm=g.copy();gm[384:512]=np.nan  # caption band out
      lap=cv2.Laplacian(g,cv2.CV_32F);lap[384:512]=0
      sh.append(float(lap.var()))
      r=sig[min(i,len(sig)-1)];sp.append(np.hypot(r.get('tx',0),r.get('ty',0))+abs(r.get('scale',1)-1)*90)
      shotid.append(next((k for k,(a,b) in enumerate(shots) if a<=i/30<b),len(shots)-1))
    if i in mids:
      k=mids[i];hsv=cv2.cvtColor(fr,cv2.COLOR_BGR2HSV);lab=cv2.cvtColor(fr,cv2.COLOR_BGR2LAB).astype(np.float32)
      g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY);band=np.r_[0:768,1024:1280]
      gg=g[band].astype(np.float32);hp=gg-cv2.GaussianBlur(gg,(0,0),1.5);grad=cv2.Sobel(gg,cv2.CV_32F,1,0)**2+cv2.Sobel(gg,cv2.CV_32F,0,1)**2
      flat=grad<np.percentile(grad,30)
      top=lab[:256];bot=lab[1024:]
      midstats[k]=dict(L=float(lab[...,0].mean()/2.55),b=float(lab[...,2].mean()-128),a=float(lab[...,1].mean()-128),
        p1=float(np.percentile(g,1)),p99=float(np.percentile(g,99)),clip=float((g>=250).mean()*100),crush=float((g<=5).mean()*100),
        sat=float(hsv[...,1].mean()),noise=float(hp[flat].std()),
        top_contrast=float(top[...,0].std()),bot_contrast=float(bot[...,0].std()))
    i+=1
  avg=acc/n;h,w=avg.shape
  corner=np.mean([avg[:64,:36].mean(),avg[:64,-36:].mean(),avg[-64:,:36].mean(),avg[-64:,-36:].mean()]);center=avg[256:384,126:234].mean()
  edgeLR=np.mean([avg[200:440,:18].mean(),avg[200:440,-18:].mean()]);midLR=avg[200:440,162:198].mean()
  sh=np.array(sh);sp=np.array(sp);sid=np.array(shotid)
  rel=np.array([sh[j]/np.median(sh[sid==sid[j]]) for j in range(len(sh))])
  fast=sp>6;slow=sp<1
  R[names[vi]]=dict(vignette_corner_over_center=float(corner/center),edge_over_mid=float(edgeLR/midLR),
     sharp_fast_over_slow=float(np.median(rel[fast])/np.median(rel[slow])) if fast.sum()>5 else None,n_fast=int(fast.sum()),
     corr_speed_sharp=float(np.corrcoef(np.log(sp+0.1),np.log(rel+1e-3))[0,1]),shots=midstats)
  cv2.imwrite(f'avgframe_{vi}.png',avg.astype(np.uint8))
  print(names[vi],round(corner/center,2),round(edgeLR/midLR,2),R[names[vi]]['sharp_fast_over_slow'],int(fast.sum()),round(R[names[vi]]['corr_speed_sharp'],2),flush=True)
json.dump(R,open('post.json','w'))

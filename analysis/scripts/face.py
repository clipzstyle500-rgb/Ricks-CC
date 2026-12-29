import json,glob,cv2,numpy as np
H=json.load(open('heads_valid.json'))
files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'))
orig=[f for f in files if any(k in f for k in ['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df'])]
out=[];crops=[]
for h in H:
  cap=cv2.VideoCapture(orig[h['v']]);cap.set(cv2.CAP_PROP_POS_MSEC,h['t']*1000);ok,f=cap.read()
  if not ok: continue
  Hh,W=f.shape[:2];d=h['diam_pct']/100*W;r=d/2;cx,cy=h['cx']*W,h['cy']*Hh
  if d<90: continue
  x0,y0=int(cx-r),int(cy-r);x1,y1=int(cx+r),int(cy+r)
  if x0<0 or y0<0 or x1>W or y1>Hh: continue
  c=f[y0:y1,x0:x1];g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);n=c.shape[0]
  yy,xx=np.mgrid[:n,:c.shape[1]];inside=((xx-n/2)**2+(yy-n/2)**2)<(0.40*n)**2
  dark=((g<70)&inside).astype(np.uint8)
  k,lab,st,cen=cv2.connectedComponentsWithStats(dark)
  bl=[]
  for i in range(1,k):
    x,y,w,hh,a=st[i];fill=a/(w*hh)
    if 0.03*n<w<0.30*n and 0.03*n<hh<0.30*n and 0.5<w/hh<2.0 and fill>0.45 and cen[i][1]<0.75*n: bl.append((cen[i],w,hh,a))
  best=None
  for i in range(len(bl)):
    for j in range(i+1,len(bl)):
      (a,wa,ha,aa),(b,wb,hb,ab)=bl[i],bl[j]
      if abs(a[1]-b[1])<0.08*n and 0.15*n<abs(a[0]-b[0])<0.6*n and 0.5<aa/ab<2:
        sc=abs(a[1]-b[1])+abs(np.log(aa/ab))*10
        if best is None or sc<best[0]: best=(sc,a,b,(wa+wb)/2,(ha+hb)/2)
  if best is None: continue
  _,a,b,ew,eh=best
  out.append(dict(v=h['v'],shot=h['shot'],diam_px=round(d),eye_spacing=abs(a[0]-b[0])/n,eye_height=((a[1]+b[1])/2)/n,eye_w=ew/n,eye_h=eh/n,eye_center_x=((a[0]+b[0])/2)/n))
  cc=c.copy()
  for p in (a,b): cv2.circle(cc,(int(p[0]),int(p[1])),max(3,int(ew/2)),(0,0,255),2)
  crops.append(cv2.resize(cc,(120,120)))
json.dump(out,open('face.json','w'))
A=np.array([[o['eye_spacing'],o['eye_height'],o['eye_w'],o['eye_h'],o['eye_center_x']] for o in out])
print('n',len(out));print('median spacing,height,w,h,cx',np.round(np.median(A,0),3));print('IQR',np.round(np.percentile(A,25,0),3),np.round(np.percentile(A,75,0),3))
rows=[np.hstack(crops[i:i+10]+[np.zeros((120,120,3),np.uint8)]*(10-len(crops[i:i+10]))) for i in range(0,len(crops),10)]
cv2.imwrite('face_check.jpg',np.vstack(rows))

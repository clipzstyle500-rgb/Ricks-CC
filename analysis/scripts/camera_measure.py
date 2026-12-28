"""Pass 26: one camera measure for Ricks hits AND our clips (like-for-like).
Per frame pair at 180x320: global similarity fit (LK features) -> pan px, zoom %, rot;
dense flow residual after the global fit -> 'parallax / local motion' (px/frame).
Usage: python camera_measure.py video.mp4 [name] [shot_csv]  -> camera_measure/<name>.csv"""
import cv2,numpy as np,sys,os,csv
OUT='/home/user/Ricks-CC/analysis/camera_measure';os.makedirs(OUT,exist_ok=True)
def run(path,name):
  cap=cv2.VideoCapture(path);fps=cap.get(5) or 30;prev=None;rows=[];i=0
  yy,xx=np.mgrid[0:320:4,0:180:4]
  while True:
    ok,im=cap.read()
    if not ok:break
    g=cv2.cvtColor(cv2.resize(im,(180,320),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    r=dict(frame=i,t=round(i/fps,3),tx=0,ty=0,zoom=0,rot=0,inl=0,resid=0,resid_p90=0,diff=0,flow_mag=0)
    if prev is not None:
      r['diff']=round(float(np.abs(g.astype(float)-prev).mean()),2)
      fl=cv2.calcOpticalFlowFarneback(prev.astype(np.uint8),g,None,0.5,3,15,3,5,1.2,0)
      f=fl[::4,::4];src=np.stack([xx.ravel(),yy.ravel()],1).astype(np.float32);dst=src+f.reshape(-1,2)
      M,inl=cv2.estimateAffinePartial2D(src,dst,method=cv2.RANSAC,ransacReprojThreshold=1.0)
      if M is not None:
        s=np.hypot(M[0,0],M[1,0]);c=np.array([90,160]);
        cc=M[:,:2]@c+M[:,2]-c   # motion of frame centre
        pred=src@M[:,:2].T+M[:,2];res=np.linalg.norm(dst-pred,axis=1)
        r.update(tx=round(float(cc[0]),3),ty=round(float(cc[1]),3),zoom=round(100*(s-1),3),rot=round(float(np.degrees(np.arctan2(M[1,0],M[0,0]))),3),
                 inl=round(float(inl.mean()),2),resid=round(float(np.median(res)),3),resid_p90=round(float(np.percentile(res,90)),3),
                 flow_mag=round(float(np.linalg.norm(f.reshape(-1,2),axis=1).mean()),3))
    rows.append(r);prev=g.astype(float);i+=1
  with open(f'{OUT}/{name}.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  return rows
if __name__=='__main__':
  p=sys.argv[1];n=sys.argv[2] if len(sys.argv)>2 else os.path.basename(p)[:-4];run(p,n);print(n,'done')

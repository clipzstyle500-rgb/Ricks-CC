import json,glob,cv2,numpy as np
H=json.load(open('heads_valid.json'));files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'))
out=[]
for h in H:
  cap=cv2.VideoCapture(files[h['v']]);cap.set(cv2.CAP_PROP_POS_MSEC,max(0,h['t']-0.6)*1000)
  fr=[];
  for i in range(36):
    ok,f=cap.read()
    if not ok: break
    fr.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
  if len(fr)<20: continue
  Hh,W=fr[0].shape;d=h['diam_pct']/100*W;cx,cy=h['cx']*W,h['cy']*Hh;r=int(0.55*d)
  mid=18;x0,y0=int(max(0,cx-r)),int(max(0,cy-r));x1,y1=int(min(W,cx+r)),int(min(Hh,cy+r))
  tpl=fr[mid][y0:y1,x0:x1]
  if tpl.size<400: continue
  mask=np.ones_like(fr[0]);mask[max(0,y0-r):y1+r,max(0,x0-r):x1+r]=0
  pos=[];cam=[];shape=[]
  for f in fr:
    sx0,sy0=max(0,x0-2*r),max(0,y0-2*r);s=f[sy0:min(Hh,y1+2*r),sx0:min(W,x1+2*r)]
    m=cv2.matchTemplate(s,tpl,cv2.TM_CCOEFF_NORMED);_,mv,_,ml=cv2.minMaxLoc(m)
    pos.append((ml[0]+sx0,ml[1]+sy0,mv))
  pos=np.array(pos)
  for i in range(1,len(fr)):
    p=cv2.goodFeaturesToTrack(fr[i-1],200,0.01,8,mask=mask)
    if p is None: cam.append((0,0));continue
    q,st,_=cv2.calcOpticalFlowPyrLK(fr[i-1],fr[i],p,None);g=st.ravel()==1
    A,_=cv2.estimateAffinePartial2D(p[g],q[g]) if g.sum()>6 else (None,None)
    if A is None: cam.append((0,0));continue
    c=np.array([pos[i-1,0]+tpl.shape[1]/2,pos[i-1,1]+tpl.shape[0]/2]);nc=A[:,:2]@c+A[:,2];cam.append(tuple(nc-c))
    # shape change: aligned crop diff
    a=fr[i-1][int(pos[i-1,1]):int(pos[i-1,1])+tpl.shape[0],int(pos[i-1,0]):int(pos[i-1,0])+tpl.shape[1]]
    b=fr[i][int(pos[i,1]):int(pos[i,1])+tpl.shape[0],int(pos[i,0]):int(pos[i,0])+tpl.shape[1]]
    if a.shape==b.shape and a.size: shape.append(float(np.mean(cv2.absdiff(a,b))))
  cam=np.array(cam);dp=np.diff(pos[:,:2],axis=0);rel=np.linalg.norm(dp-cam,axis=1)
  if np.median(pos[:,2])<0.5: continue
  rel_n=rel/d*100  # % of head diameter per frame
  mov=rel_n>1.0
  # hold pattern: runs of still frames between moves
  runs=[];c=0
  for m in mov:
    if m: runs.append(c);c=0
    else: c+=1
  out.append(dict(v=h['v'],shot=h['shot'],rel_med=float(np.median(rel_n)),rel_p90=float(np.percentile(rel_n,90)),moving_frac=float(mov.mean()),
     cam_med=float(np.median(np.linalg.norm(cam,axis=1))/d*100),shape_med=float(np.median(shape)) if shape else None,shape_p90=float(np.percentile(shape,90)) if shape else None,
     alt=float(np.mean(mov[1:]!=mov[:-1])),series=[round(x,2) for x in rel_n]))
json.dump(out,open('anim.json','w'))
mf=np.array([o['moving_frac'] for o in out]);print(len(out),'moving_frac median',np.median(mf),'mean',mf.mean())
print('share heads fully still (<10% frames move):',np.mean(mf<0.1),' heads moving >50%:',np.mean(mf>0.5))
print('alternation median',np.median([o['alt'] for o in out]))
print('cam speed med %head/frame',np.median([o['cam_med'] for o in out]),'rel med',np.median([o['rel_med'] for o in out]))
sh=[o['shape_med'] for o in out if o['shape_med'] is not None];print('shape diff med',np.median(sh))
for o in out[:6]: print(o['v'],o['shot'],o['series'][:30])

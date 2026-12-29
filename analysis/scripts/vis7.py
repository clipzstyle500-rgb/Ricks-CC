import json,glob,cv2,numpy as np,csv,collections as C
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'))
orig=[next(f for f in files if k in f) for k in ['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df']]
H=json.load(open('heads_valid.json'))
rows=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/full_shot_list.csv')))
vids=[];[vids.append(r['video']) for r in rows if r['video'] not in vids]
sz={(vids.index(r['video']),int(r['shot'])):r['size'] for r in rows}
# 1 headroom
hr=C.defaultdict(list)
for h in H:
  d=h['diam_pct']/100*720;top=(h['cy']*1280-d/2)/1280*100
  hr[sz.get((h['v'],h['shot']),'?')].append(top)
for k,v in hr.items(): print('headroom',k,len(v),'median head-top %',round(np.median(v),1),'IQR',round(np.percentile(v,25),1),round(np.percentile(v,75),1),'cropped(top<0)',sum(x<0 for x in v))
# 2 character colour vs background
cl=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/character_clothing_colors.csv')))
res=[]
for h,c in zip(H,cl):
  cap=cv2.VideoCapture(orig[h['v']]);cap.set(cv2.CAP_PROP_POS_MSEC,h['t']*1000);ok,f=cap.read()
  if not ok: continue
  d=h['diam_pct']/100*720;cx,cy=h['cx']*720,h['cy']*1280
  m=np.ones(f.shape[:2],bool);m[int(max(0,cy-d)):int(min(1280,cy+2.2*d)),int(max(0,cx-0.9*d)):int(min(720,cx+0.9*d))]=False;m[768:1024]=False
  lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(float);hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(float)
  bgL,bga,bgb=[lab[...,i][m].mean() for i in range(3)]
  hx=c['torso_hex'];rgb=np.uint8([[[int(hx[5:7],16),int(hx[3:5],16),int(hx[1:3],16)]]]);tl=cv2.cvtColor(rgb,cv2.COLOR_BGR2LAB)[0,0].astype(float)
  # background dominant hue (saturated pixels)
  sat=m&(hsv[...,1]>60);bh=None
  if sat.sum()>500:
    hh=hsv[...,0][sat]*2*np.pi/180;bh=(np.degrees(np.arctan2(np.sin(hh).mean(),np.cos(hh).mean()))%360)
  th=int(c['hue']);ts=int(c['sat'])
  dh=None if (bh is None or ts<45) else min(abs(th-bh),360-abs(th-bh))
  dE=np.sqrt(((tl-np.array([bgL,bga,bgb]))**2).sum())*1.0
  res.append(dict(v=h['v'],dE=dE,dhue=dh,dL=(tl[0]-bgL)/2.55))
dE=[r['dE'] for r in res];dh=[r['dhue'] for r in res if r['dhue'] is not None]
print('torso vs background: n',len(res),'dE median',round(np.median(dE),1),'share dE>30',np.mean(np.array(dE)>30))
print('hue diff (colored torsos) n',len(dh),'median',round(np.median(dh)),'share >90',round(np.mean(np.array(dh)>90),2),'share >120 (near complementary)',round(np.mean(np.array(dh)>120),2),'share <30 (same hue)',round(np.mean(np.array(dh)<30),2))
json.dump(res,open('charbg.json','w'))
# 3 set line density in no-character shots vs all
L=[l.strip().split('|') for l in open('charlabels.txt') if l.strip() and not l.startswith('#')]
out={}
for vi in range(11):
  sh=[r for r in rows if r['video']==vids[vi]];cap=cv2.VideoCapture(orig[vi]);dens=[];thick=[]
  for x in L:
    if int(x[0])!=vi or x[3]!='0': continue
    r=sh[int(x[1])-1];cap.set(cv2.CAP_PROP_POS_MSEC,(float(r['start'])+float(r['end']))/2*1000);ok,f=cap.read()
    if not ok: continue
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);g=np.vstack([g[:768],g[1024:]])
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
    line=(bh>40)&(g<90);dens.append(line.mean()*100)
    if line.sum()>200:
      dt=cv2.distanceTransform(line.astype(np.uint8),cv2.DIST_L2,3);sk=dt[dt>0];thick.append(2*np.median(sk))
  out[names[vi]]=(len(dens),round(float(np.median(dens)),2) if dens else None,round(float(np.median(thick)),1) if thick else None)
  print('sets',names[vi],out[names[vi]])
json.dump(out,open('setlines.json','w'))

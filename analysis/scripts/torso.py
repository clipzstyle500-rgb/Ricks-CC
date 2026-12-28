import json,glob,cv2,numpy as np,csv
from sklearn.cluster import KMeans
H=json.load(open('heads_valid.json'));files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'))
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
res=[];crops=[]
for h in H:
  cap=cv2.VideoCapture(files[h['v']]);cap.set(cv2.CAP_PROP_POS_MSEC,h['t']*1000);ok,f=cap.read()
  if not ok: continue
  Hh,W=f.shape[:2];d=h['diam_pct']/100*W;cx=h['cx']*W;cy=h['cy']*Hh
  y0,y1=int(cy+0.65*d),int(cy+1.5*d);x0,x1=int(cx-0.35*d),int(cx+0.35*d)
  y0,y1=max(0,y0),min(Hh,y1);x0,x1=max(0,x0),min(W,x1)
  if y1-y0<8 or x1-x0<8: continue
  roi=f[y0:y1,x0:x1].reshape(-1,3).astype(np.float32)
  lab=cv2.cvtColor(roi.reshape(-1,1,3).astype(np.uint8),cv2.COLOR_BGR2LAB).reshape(-1,3)
  keep=roi[lab[:,0]>45]  # drop outline/black
  if len(keep)<30: continue
  km=KMeans(2,n_init=3,random_state=0).fit(keep);c=km.cluster_centers_[np.bincount(km.labels_).argmax()]
  b,g,r=[int(x) for x in c];hsv=cv2.cvtColor(np.uint8([[[b,g,r]]]),cv2.COLOR_BGR2HSV)[0,0]
  res.append(dict(video=names[h['v']],shot=h['shot'],t=h['t'],torso_hex='#%02x%02x%02x'%(r,g,b),hue=int(hsv[0])*2,sat=int(hsv[1]),val=int(hsv[2]),head_L=h['L']))
  c2=cv2.resize(f[max(0,int(cy-0.7*d)):y1,x0:x1],(60,110));cv2.rectangle(c2,(0,95),(60,110),(int(b),int(g),int(r)),-1);crops.append(c2)
w=csv.DictWriter(open('/home/user/Ricks-CC/analysis/character_clothing_colors.csv','w'),fieldnames=list(res[0]));w.writeheader();w.writerows(res)
def fam(x):
  if x['sat']<45: return 'white/grey' if x['val']>150 else 'dark/black'
  hu=x['hue']
  return 'red' if hu<15 or hu>=345 else 'orange/brown' if hu<45 else 'yellow' if hu<70 else 'green' if hu<165 else 'teal/cyan' if hu<200 else 'blue' if hu<255 else 'purple' if hu<300 else 'pink/magenta'
import collections;fc=collections.Counter(fam(x) for x in res)
print(len(res),fc.most_common());print('median sat',np.median([x['sat'] for x in res]),'val',np.median([x['val'] for x in res]))
rows=[np.hstack(crops[i:i+14]+[np.zeros((110,60,3),np.uint8)]*(14-len(crops[i:i+14]))) for i in range(0,len(crops),14)]
cv2.imwrite('/home/user/Ricks-CC/analysis/character_clothing_swatches.jpg',cv2.resize(np.vstack(rows),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
json.dump(dict(fam=fc,n=len(res)),open('torso.json','w'))

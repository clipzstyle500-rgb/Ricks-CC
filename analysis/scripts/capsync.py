import json,glob,cv2,numpy as np
files=sorted(glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/*.mp4'));wf=sorted(glob.glob('words_*.json'))
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
res={};alllag=[];allon=[];allcnt=[];growth=[]
for vi,f in enumerate(files):
  cap=cv2.VideoCapture(f);masks=[];widths=[]
  while True:
    ok,fr=cap.read()
    if not ok: break
    b=fr[860:945,40:680];g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    white=(g>225).astype(np.uint8);dark=cv2.dilate((g<50).astype(np.uint8),np.ones((5,5)))
    m=white&dark  # white text with black outline nearby
    masks.append(m);xs=np.where(m.any(0))[0];widths.append((xs[-1]-xs[0]) if len(xs)>5 and m.sum()>60 else 0)
  W=json.load(open(wf[vi]));ws=np.array([w['s'] for w in W])
  ch=[];
  for i in range(1,len(masks)):
    a,b=masks[i-1],masks[i];u=(a|b).sum()
    if u>80 and (a^b).sum()/u>0.5 and b.sum()>60: ch.append(i)
  # merge changes within 3 frames (pop animation)
  ev=[];
  for c in ch:
    if not ev or c-ev[-1]>3: ev.append(c)
  t=np.array(ev)/30
  lag=[ti-ws[np.argmin(abs(ws-ti))] for ti in t]
  # pop-in: width growth over first 4 frames after event
  for c in ev:
    w0=widths[c:c+6]
    if len(w0)==6 and w0[-1]>0: growth.append(w0[0]/w0[-1])
  on=np.mean(np.array(widths)>0)
  res[names[vi]]=dict(caption_changes=len(ev),words=len(W),words_per_caption=round(len(W)/max(1,len(ev)),2),lag_median_ms=round(1000*float(np.median(lag)),0),
     within_1frame=round(float(np.mean(np.abs(lag)<=0.034)),2),within_3frames=round(float(np.mean(np.abs(lag)<=0.1)),2),caption_on_screen=round(float(on),3))
  alllag+=lag;allon.append(on)
  print(names[vi],res[names[vi]],flush=True)
L=np.array(alllag);print('ALL lag median ms',1000*np.median(L),'IQR',1000*np.percentile(L,25),1000*np.percentile(L,75),'|lag|<=1f',np.mean(abs(L)<=0.034),'<=3f',np.mean(abs(L)<=0.1),'early share',np.mean(L<-0.034),'late share',np.mean(L>0.034))
g=np.array(growth);print('first-frame width / final width median',np.median(g),'share instant (>0.95)',np.mean(g>0.95))
json.dump(dict(per=res,lag_ms=[float(x*1000) for x in L],growth=[float(x) for x in g]),open('capsync.json','w'))

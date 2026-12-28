import glob,cv2,numpy as np,json
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
P=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df','95f47065','a5e46eac','dc1c5a3c']
N=['Instinct','Storm Oil','Window','Pink Prison','Railroads','Grave Bell','Roller Coasters','Cashiers','Burglar','Brain','Job Japan','Cart','Second Draw','Random Numbers']
out={}
for p,n in zip(P,N):
  f=next(g for g in glob.glob(U+'*.mp4') if p in g);cap=cv2.VideoCapture(f);fps=cap.get(5)
  fr=[];i=0;edge=[];colf=[];sat=[];L=[]
  while True:
    ok,im=cap.read()
    if not ok:break
    if i%3==0:
      s=cv2.resize(im,(180,320));s[192:256]=0  # drop caption band
      g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY);e=cv2.Canny(g,80,160);edge.append(e[:192].mean()/2.55*0.5+e[256:].mean()/2.55*0.5)
      b,gg,r=[s[...,k].astype(float) for k in range(3)];rg=r-gg;yb=0.5*(r+gg)-b
      colf.append(np.hypot(rg.std(),yb.std())+0.3*np.hypot(rg.mean(),yb.mean()))
      hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV);sat.append(hsv[...,1].mean()/2.55);L.append(hsv[...,2].mean()/2.55)
      fr.append(s)
    i+=1
  dur=i/fps
  first=fr[0];last=fr[-1]
  def sim(a,b):
    ha=[cv2.calcHist([cv2.cvtColor(x,cv2.COLOR_BGR2HSV)],[0,1],None,[16,8],[0,180,0,256]) for x in (a,b)]
    for h in ha: cv2.normalize(h,h)
    return 1-cv2.compareHist(ha[0],ha[1],cv2.HISTCMP_BHATTACHARYYA)
  # random-pair baseline within video
  rng=np.random.default_rng(0);rnd=[sim(fr[a],fr[b]) for a,b in rng.integers(0,len(fr),(40,2)) if abs(a-b)>30]
  cv2.imwrite(f'fl_{p}.jpg',np.hstack([first,last]))
  T=np.linspace(0,1,len(edge));bins=np.linspace(0,1,11)
  prof=lambda x:[round(float(np.mean(np.array(x)[(T>=bins[k])&(T<bins[k+1]+1e-9)])),1) for k in range(10)]
  out[n]=dict(dur=dur,loop_sim=round(sim(first,last),2),random_sim=round(float(np.median(rnd)),2),
     edge=prof(edge),colour=prof(colf),sat=prof(sat),val=prof(L),
     first_sec_edge=round(float(np.mean(edge[:10])),1),edge_mean=round(float(np.mean(edge)),1))
  print(n,out[n]['loop_sim'],out[n]['random_sim'],out[n]['edge'],out[n]['colour'],flush=True)
json.dump(out,open('vis.json','w'))

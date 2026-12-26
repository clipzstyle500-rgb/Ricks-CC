import json,glob,cv2,numpy as np,re,collections as C,librosa
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
R=json.load(open('results.json'));short={'How_One_':'Cart','Why_the_':'Second Draw','Why_Huma':'Random Numbers'}
out={}
for r in R:
  n=short[r['name'][9:17]];f=glob.glob(U+r['name']+'*')[0];W=json.load(open('words_'+r['name']+'.json'))
  t=C.Counter(x['kind'] for x in r['transitions']);nt=sum(t.values());sl=np.array(r['shot_lengths'])
  b=[0]+[x['t'] for x in r['transitions']]+[r['dur']]
  # per-shot mid frame L, motion blur, caption sync
  cap=cv2.VideoCapture(f);Ls=[];sh=[];masks=[];i=0;sig=json.load(open('sig_'+r['name']+'.json'))['rows'];sp=[];sid=[]
  mids=[int((b[k]+b[k+1])/2*30) for k in range(len(b)-1)]
  while True:
    ok,fr=cap.read()
    if not ok: break
    if i in mids: Ls.append(cv2.cvtColor(fr,cv2.COLOR_BGR2LAB)[...,0].mean()/2.55)
    bnd=cv2.cvtColor(fr[860:945,40:680],cv2.COLOR_BGR2GRAY);masks.append((bnd>225).astype(np.uint8)&cv2.dilate((bnd<50).astype(np.uint8),np.ones((5,5))))
    if i%2==0:
      s=cv2.cvtColor(cv2.resize(fr,(360,640)),cv2.COLOR_BGR2GRAY).astype(np.float32);lap=cv2.Laplacian(s,cv2.CV_32F);lap[384:512]=0;sh.append(lap.var())
      rr=sig[min(i,len(sig)-1)];sp.append(np.hypot(rr.get('tx',0),rr.get('ty',0))+abs(rr.get('scale',1)-1)*90);sid.append(np.searchsorted(b,i/30)-1)
    i+=1
  sh=np.array(sh);sp=np.array(sp);sid=np.array(sid);rel=np.array([sh[j]/np.median(sh[sid==sid[j]]) for j in range(len(sh))])
  blur=float(np.median(rel[sp>6])/np.median(rel[sp<1])) if (sp>6).sum()>5 else None
  ws=np.array([w['s'] for w in W]);ev=[]
  for k in range(1,len(masks)):
    a,c=masks[k-1],masks[k];u=(a|c).sum()
    if u>80 and (a^c).sum()/u>0.5 and c.sum()>60 and (not ev or k-ev[-1]>3): ev.append(k)
  lag=np.array([e/30-ws[np.argmin(abs(ws-e/30))] for e in ev])
  T=W[-1]['e'];g=np.array([W[k+1]['s']-W[k]['e'] for k in range(len(W)-1)])
  q=[len([w for w in W if k*T/4<=w['s']<(k+1)*T/4])/(T/4) for k in range(4)]
  toks=re.findall(r"[a-z']+",' '.join(w['w'] for w in W).lower())
  y,sr=librosa.load(glob.glob('au_'+r['name']+'*')[0],sr=16000);f0=librosa.yin(y,fmin=70,fmax=400,sr=sr);
  ev2=sorted([x['t'] for x in r['transitions']]+[m['t0'] for m in r['moves']]);gg=np.diff([0]+ev2+[r['dur']])
  out[n]=dict(dur=r['dur'],shots=len(sl),avg_shot=round(sl.mean(),2),median_shot=round(float(np.median(sl)),2),
    travel=round(100*t['camera_travel']/nt),dissolve=round(100*t['dissolve']/nt),cut=round(100*t['hard_cut']/nt),moving=r['moving_pct'],
    moves=len(r['moves']),zoom_in_share=round(100*sum(m['type']=='zoom_in' for m in r['moves'])/max(1,len(r['moves']))),
    wps=round(len(W)/T,2),words=len(W),rate_q=[round(x,2) for x in q],gap_over_03=round(float((g>0.3).mean()*100),1),longest_pause=round(float(g.max()),2),
    tail=round(r['dur']-T,2),so=toks.count('so'),but=toks.count('but'),you=toks.count('you')+toks.count('your'),
    dark_pct=round(100*np.mean(np.array(Ls)<35)),daynight=''.join('N' if l<35 else 'd' if l<50 else 'D' for l in Ls),
    blur_fast_over_slow=None if blur is None else round(blur,2),cap_words_per=round(len(W)/len(ev),2),cap_lag_ms=round(1000*float(np.median(lag))),cap_within3=round(float(np.mean(abs(lag)<=0.1)),2),
    events_per_s=round(len(ev2)/r['dur'],2),longest_event_gap=round(float(gg.max()),2),longest_gap_at=round(float(([0]+ev2)[int(np.argmax(gg))]),1),
    pitch_median=round(float(np.median(f0[(f0>80)&(f0<350)])),0))
  print(n,out[n],flush=True)
json.dump(out,open('newm.json','w'),indent=1)

import pandas as pd,numpy as np,glob,json
D={f.split('/')[-1][:-4].replace('_',' '):pd.read_csv(f) for f in sorted(glob.glob('/home/user/Ricks-CC/analysis/frame_timeline/*.csv'))}
for d in D.values(): d['transition']=d.transition.fillna('')
allf=pd.concat([d.assign(video=k) for k,d in D.items()])
print('frames',len(allf))
# 1 camera speed: combine pan & zoom (zoom % * 1.6 ~ px at edge of 180px frame)
for d in D.values():
  d['spd']=np.hypot(d.pan_x,d.pan_y)+np.abs(d.zoom_pct)*0.9
  d['ok']=d.track_conf>0.3
# 1. travel easing aligned on transition frame
prof={k:[] for k in ['camera_travel','dissolve','hard_cut']}
for d in D.values():
  for i in d.index[d.transition!='']:
    if 20<=i<len(d)-20:
      seg=d.spd.values[i-20:i+21].copy();seg[~d.ok.values[i-20:i+21]]=np.nan;prof[d.transition[i]].append(seg)
for k,v in prof.items():
  a=np.nanmedian(np.array(v),0);print('EASE',k,len(v),' '.join(f'{x:.1f}' for x in a[::2]))
# 2. in-shot moves: zoom per frame distribution and easing within a move
mv=[]
for d in D.values():
  z=d.zoom_pct.values;ok=d.ok.values;tr=(d.transition!='').values
  near=np.convolve(tr,np.ones(15),'same')>0
  m=ok&~near&(np.abs(z)>0.05)
  # segments
  i=0
  while i<len(z):
    if m[i]:
      j=i
      while j<len(z) and m[j] and np.sign(z[j])==np.sign(z[i]): j+=1
      if j-i>=15: mv.append(z[i:j])
      i=j
    else:i+=1
print('push/pull segments',len(mv),'median len frames',np.median([len(x) for x in mv]))
zi=[x for x in mv if x.mean()>0];zo=[x for x in mv if x.mean()<0]
print('push-in rate %/frame median',np.median([np.median(x) for x in zi]).round(3),'pull-out',np.median([np.median(x) for x in zo]).round(3))
print('push-in total zoom % per move median',np.median([np.prod(1+x/100)*100-100 for x in zi]).round(1))
# easing: first 20%, middle, last 20%
def thirds(x):n=len(x);k=max(2,n//5);return abs(x[:k].mean()),abs(x[k:-k].mean()),abs(x[-k:].mean())
T=np.array([thirds(x) for x in mv]);print('move speed start/mid/end',T.mean(0).round(3),'share constant-ish (end/mid 0.8-1.25)',np.mean((T[:,2]/T[:,1]>0.8)&(T[:,2]/T[:,1]<1.25)).round(2),'share ease-in (start<0.7mid)',np.mean(T[:,0]<0.7*T[:,1]).round(2))
# 3. jitter: high-pass of pan during tracked moves
jit=[];
for d in D.values():
  px=d.pan_x.values;ok=d.ok.values
  hp=px[1:-1]-0.5*(px[:-2]+px[2:]);hp=hp[ok[1:-1]&ok[:-2]&ok[2:]]
  jit.append(np.median(np.abs(hp)))
print('frame jitter median px',np.round(np.median(jit),3))
# 4. static frames (no change at all)
fc=allf.frame_change.values;print('frames with frame_change<0.3 (frozen):',round(100*np.mean(fc<0.3),2),'%')
# 5. rotation / dutch
print('rotation |deg/frame|>0.05 share',round(100*np.mean(np.abs(allf.rot_deg)>0.05),2),'max rot',allf.rot_deg.abs().max())
# 6. colour across transitions: frames for warmth/L to settle, warmth jump
jumps=[];settle=[]
for d in D.values():
  w=d.warmth.values;L=d.L.values
  for i in d.index[d.transition!='']:
    if 30<=i<len(d)-30:
      jumps.append((d.transition[i],w[i+15]-w[i-15],L[i+15]-L[i-15]))
J=pd.DataFrame(jumps,columns=['k','dwarm','dL']);print('abs warmth jump by kind',J.groupby('k').dwarm.apply(lambda x:x.abs().median()).round(1).to_dict(),'abs L jump',J.groupby('k').dL.apply(lambda x:x.abs().median()).round(1).to_dict())
print('warm->cooler share',np.mean(J.dwarm<0).round(2))
# 7. subject position
sx,sy=allf.subj_x,allf.subj_y
print('subject x pct',np.percentile(sx,[10,25,50,75,90]).round(2),'y',np.percentile(sy,[10,25,50,75,90]).round(2))
H,_,_=np.histogram2d(sy,sx,bins=3,range=[[0,1],[0,1]]);print('3x3 grid share (rows top->bottom)\n',(100*H/H.sum()).round(1))
# subject continuity across cuts
cont=[]
for d in D.values():
  for i in d.index[d.transition!='']:
    if 15<=i<len(d)-15: cont.append(np.hypot(d.subj_x[i+12]-d.subj_x[i-12],d.subj_y[i+12]-d.subj_y[i-12]))
rnd=[]
rng=np.random.default_rng(1)
for d in D.values():
  for _ in range(40):
    a,b=rng.integers(0,len(d),2);rnd.append(np.hypot(d.subj_x[a]-d.subj_x[b],d.subj_y[a]-d.subj_y[b]))
print('subject jump across transitions median',np.median(cont).round(3),'random pairs',np.median(rnd).round(3))
# 8. dominant colour share & palette size per video
print('col1 share median',allf.col1_share.median(),'sat median',allf.sat.median(),'contrast median',allf.contrast.median())
# per shot summary
S=[]
for k,d in D.items():
  for s,g in d.groupby('shot'):
    S.append(dict(video=k,shot=s,start_s=round(g.t_ms.min()/1000,2),dur_s=round(len(g)/30,2),frames=len(g),
      cam_pan_x=round(g.pan_x[g.ok].sum(),1),cam_pan_y=round(g.pan_y[g.ok].sum(),1),cam_zoom_pct=round((np.prod(1+g.zoom_pct[g.ok]/100)-1)*100,1),
      cam_speed=round(g.spd[g.ok].mean(),2) if g.ok.any() else 0,L=round(g.L.mean(),1),contrast=round(g.contrast.mean(),1),sat=round(g.sat.mean(),1),
      warmth=round(g.warmth.mean(),1),colourful=round(g.colourful.mean(),1),main_colours=g.col1.mode()[0]+' '+g.col2.mode()[0]+' '+g.col3.mode()[0],
      subj_x=round(g.subj_x.mean(),2),subj_y=round(g.subj_y.mean(),2),detail=round(g.detail.mean(),1),sharp=int(g.sharp.mean()),
      words=' '.join(g.word.dropna().drop_duplicates().astype(str))))
S=pd.DataFrame(S);S.to_csv('/home/user/Ricks-CC/analysis/per_shot_from_frames.csv',index=False);print('shots',len(S))
print(S[['dur_s','cam_speed','cam_zoom_pct','L','sat','warmth']].describe().round(2).to_string())
# warmth vs beat pct
allf2=pd.concat([d.assign(video=k) for k,d in D.items()])
allf2['dec']=(allf2.pct//10).clip(0,9)
print('warmth by decile',allf2.groupby('dec').warmth.median().round(1).tolist())
print('L by decile',allf2.groupby('dec').L.median().round(1).tolist())
print('contrast by decile',allf2.groupby('dec').contrast.median().round(1).tolist())
print('subj_y by decile',allf2.groupby('dec').subj_y.median().round(2).tolist())
print('cam spd by decile',allf2[allf2.ok].groupby('dec').spd.median().round(2).tolist())

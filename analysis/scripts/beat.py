import json,glob,numpy as np,librosa
P=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df','95f47065','a5e46eac','dc1c5a3c']
RES={}
for d in ('../work','../work2'):
  for r in json.load(open(d+'/results.json')): RES[r['name'][:8]]=r
rng=np.random.default_rng(0);obs=[];null=[];tempos=[];conf=[]
for p in P:
  y,sr=librosa.load((glob.glob(f'../work/au_{p}*')+glob.glob(f'../work2/au_{p}*'))[0],sr=22050)
  h,pc=librosa.effects.hpss(y,margin=3.0)
  # music low band: drums/bass below 150 Hz mostly not voice
  oenv=librosa.onset.onset_strength(y=pc,sr=sr)
  tempo,beats=librosa.beat.beat_track(onset_envelope=oenv,sr=sr);bt=librosa.frames_to_time(beats,sr=sr)
  ac=librosa.autocorrelate(oenv,max_size=200);ac=ac/ac[0];conf.append(float(np.max(ac[20:120])))
  tempos.append(float(np.atleast_1d(tempo)[0]))
  ibi=np.median(np.diff(bt))
  ts=np.array([t['t'] for t in RES[p]['transitions']])
  def phase(t): k=np.searchsorted(bt,t);k=np.clip(k,1,len(bt)-1);d=np.minimum(abs(t-bt[k-1]),abs(t-bt[k]));return d/ibi
  obs+=list(phase(ts))
  for _ in range(50): null+=list(phase(rng.uniform(1,bt[-1]-1,len(ts))))
  print(p,round(tempos[-1]),'beat strength',round(conf[-1],2),'cuts',len(ts),'median phase',np.median(phase(ts)).round(2),flush=True)
obs=np.array(obs);null=np.array(null)
print('all: on-beat (<0.15 of beat) share',np.mean(obs<0.15).round(3),'random',np.mean(null<0.15).round(3),'median phase',np.median(obs).round(3),'vs',np.median(null).round(3))
from scipy.stats import mannwhitneyu;print(mannwhitneyu(obs,null))

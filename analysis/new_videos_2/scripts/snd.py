import json,numpy as np
from scipy.io import wavfile
S='/tmp/claude-0/s/543218172822/scratchpad/new7/'; out={}
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for n in 'gold thief rust wifi sheriff chopsticks bridge'.split():
    sr,b=wavfile.read(S+n+'_bed.wav'); _,v=wavfile.read(S+n+'_voc.wav'); b=b.mean(1);v=v.mean(1); h=int(sr*.02); N=len(b)//h
    E=np.array([db(b[i*h:(i+1)*h]) for i in range(N)]); V=np.array([db(v[i*h:(i+1)*h]) for i in range(N)]); talk=V>np.percentile(V,40)
    med=np.array([np.median(E[max(0,i-75):i+75]) for i in range(N)]); hit=[]
    for i in range(3,N-1):
        if E[i]-med[i]>8 and E[i]-E[i-3:i].min()>8 and E[i]>=E[i-1] and (not hit or i-hit[-1]>8): hit.append(i)
    t=np.array(hit)*.02; d=json.load(open(S+n+'.json')); tr=np.array([x['t'] for x in d['edit']['trans']]); dur=d['metrics']['duration_s']
    near=np.mean([np.min(abs(tr-x))<.2 for x in t]) if len(t) else 0; ch=min(1,len(tr)*.4/dur)
    out[n]=dict(voice_minus_bed_db=round(float(np.median(V[talk])-np.median(E)),1),bed_silent_pct=round(100*float(np.mean(E<-60)),1),effect_hits=len(hit),hits_per_10s=round(len(hit)/dur*10,1),hits_near_scene_change_pct=round(100*float(near)),chance_pct=round(100*ch)); print(n,out[n],[round(float(x),1) for x in t][:40])
json.dump(out,open('/home/user/Ricks-CC/analysis/new_videos_2/sound.json','w'),indent=1)

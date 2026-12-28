import json, numpy as np, librosa, cv2, subprocess, glob
from scipy.ndimage import median_filter, uniform_filter1d
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); NB=20
curves={k:[] for k in ['shot_rate','camera_speed','char_anim','brightness','saturation','speech_rate','voice_db','pitch_hz']}
voice={}; tempo={}
for r in res:
    D=json.load(open(f"sig_{r['name']}.json"))['rows']; fps=30; N=len(D); dur=r['dur']
    tx=np.array([x.get('tx',0) for x in D]); ty=np.array([x.get('ty',0) for x in D]); sc=np.array([x.get('scale',1) for x in D]); comp=np.array([x.get('comp',0) for x in D])
    spd=median_filter(np.hypot(np.hypot(tx,ty)*4/10,np.abs(sc-1)*100/0.4),5)
    intr=np.zeros(N,bool)
    for t in r['transitions']: p=int(t['t']*fps); intr[max(0,p-8):p+9]=True
    anim=np.where(intr,np.nan,median_filter(comp,5))
    edges=np.linspace(0,N,NB+1).astype(int); tb=np.linspace(0,dur,NB+1)
    T=np.array([t['t'] for t in r['transitions']])
    curves['shot_rate'].append([((T>=tb[k])&(T<tb[k+1])).sum()/(tb[k+1]-tb[k]) for k in range(NB)])
    curves['camera_speed'].append([np.mean(spd[edges[k]:edges[k+1]]) for k in range(NB)])
    curves['char_anim'].append([np.nanmean(anim[edges[k]:edges[k+1]]) for k in range(NB)])
    c=json.load(open('color.json'))[r['name']]
    # brightness/sat curve from thumbs
    z=np.load(f"th_{r['name']}.npz"); g=z['g'].astype(float)
    curves['brightness'].append([g[edges[k]:edges[k+1]].mean()/255 for k in range(NB)])
    words=json.load(open(f"words_{r['name']}.json")); ws=np.array([w['s'] for w in words])
    curves['speech_rate'].append([((ws>=tb[k])&(ws<tb[k+1])).sum()/(tb[k+1]-tb[k]) for k in range(NB)])
    y,sr=librosa.load(f"au_{r['name']}.wav",sr=16000)
    rms=librosa.feature.rms(y=y,frame_length=1024,hop_length=160)[0]; db=20*np.log10(rms+1e-9)
    f0,vf,_=librosa.pyin(y,fmin=60,fmax=400,sr=sr,frame_length=1024,hop_length=160)
    ti=np.arange(len(db))/100
    curves['voice_db'].append([np.percentile(db[(ti>=tb[k])&(ti<tb[k+1])],90) for k in range(NB)])
    curves['pitch_hz'].append([np.nanmedian(f0[(ti>=tb[k])&(ti<tb[k+1])]) for k in range(NB)])
    f=f0[~np.isnan(f0)]
    semis=12*np.log2(f/np.median(f))
    voice[r['name']]=dict(f0_median=round(float(np.median(f)),1), f0_p10=round(float(np.percentile(f,10)),1), f0_p90=round(float(np.percentile(f,90)),1), range_semitones=round(float(np.percentile(semis,95)-np.percentile(semis,5)),1), voiced_pct=round(float(np.mean(~np.isnan(f0))*100)))
    # music tempo on percussive part of the gaps-independent mix
    yh,yp=librosa.effects.hpss(y)
    bpm=librosa.feature.tempo(y=yp,sr=sr,aggregate=np.median)[0]
    oenv=librosa.onset.onset_strength(y=yp,sr=sr); ac=librosa.autocorrelate(oenv,max_size=400); 
    tempo[r['name']]=round(float(bpm),1)
    print(r['name'][9:40], voice[r['name']], 'tempo est', tempo[r['name']], flush=True)
out={k:np.nanmean(np.array(v,float),0).round(3).tolist() for k,v in curves.items()}
json.dump(dict(curves=out,raw={k:np.array(v,float).round(3).tolist() for k,v in curves.items()},voice=voice,tempo=tempo),open('curves.json','w'))
for k,v in out.items(): print(k, v)

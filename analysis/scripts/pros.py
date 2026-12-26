import json,glob,re,numpy as np,librosa,pandas as pd
P=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df','95f47065','a5e46eac','dc1c5a3c']
N=['Instinct','Storm Oil','Window','Pink Prison','Railroads','Grave Bell','Roller Coasters','Cashiers','Burglar','Brain','Job Japan','Cart','Second Draw','Random Numbers']
rows=[]
for p,n in zip(P,N):
  g=lambda pat:(glob.glob(f'../work/{pat}{p}*')+glob.glob(f'../work2/{pat}{p}*'))[0]
  W=json.load(open(g('words_')));y,sr=librosa.load(g('au_'),sr=16000)
  hop=160;f0,vf,_=librosa.pyin(y,fmin=80,fmax=400,sr=sr,hop_length=hop,frame_length=1024)
  rms=librosa.feature.rms(y=y,hop_length=hop,frame_length=1024)[0];db=20*np.log10(rms+1e-6)
  T=W[-1]['e']
  sent_end=set();
  for i,w in enumerate(W):
    if re.search(r'[.!?]$',w['w']): sent_end.add(i)
  for i,w in enumerate(W):
    a,b=int(w['s']*sr/hop),max(int(w['s']*sr/hop)+1,int(w['e']*sr/hop))
    ff=f0[a:b];ff=ff[~np.isnan(ff)]
    tok=re.sub(r"[^a-z0-9']",'',w['w'].lower())
    rows.append(dict(video=n,i=i,word=tok,raw=w['w'],s=w['s'],pct=100*w['s']/T,dur=w['e']-w['s'],
      syl=max(1,len(re.findall(r'[aeiouy]+',tok))),f0=np.median(ff) if len(ff) else np.nan,f0max=np.max(ff) if len(ff) else np.nan,
      db=np.percentile(db[a:b],90) if b>a else np.nan,end=i in sent_end,first=(i==0 or (i-1) in sent_end)))
D=pd.DataFrame(rows);D.to_csv('words_prosody.csv',index=False);print(len(D))

import json,glob,numpy as np,re,collections as C
R=json.load(open('post.json'));out={}
allS=[s for v in R.values() for s in v['shots'].values()]
def night(s): return s['L']<35
def cls(s): return 'night/dark' if s['L']<35 else ('dim' if s['L']<50 else 'day/bright')
print('shots',len(allS))
cc=C.Counter(cls(s) for s in allS);print(cc)
for k in ['L','b','sat','p1','p99','clip','crush','noise','top_contrast','bot_contrast']:
  print(k,round(float(np.median([s[k] for s in allS])),2),'p10/p90',round(float(np.percentile([s[k] for s in allS],10)),2),round(float(np.percentile([s[k] for s in allS],90)),2))
print('blue cast in dark shots: b median dark',np.median([s['b'] for s in allS if s['L']<35]),'bright',np.median([s['b'] for s in allS if s['L']>=50]))
print('haze: share shots top contrast < bottom',np.mean([s['top_contrast']<s['bot_contrast'] for s in allS]))
for n,v in R.items():
  ss=[v['shots'][k] for k in sorted(v['shots'],key=int)]
  seq=''.join('N' if s['L']<35 else ('d' if s['L']<50 else 'D') for s in ss)
  out[n]=dict(seq=seq,dark_pct=round(100*np.mean([s['L']<35 for s in ss]),0),first_dark=seq.find('N'))
  print(f'{n:16s}',seq)
json.dump(out,open('daynight.json','w'))

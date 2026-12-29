import json,glob,csv,numpy as np,re,librosa,collections as C
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
# beat starts (s), hand-labelled from transcripts: hook, setup, first turn, climax/twist, explanation, payoff line
B={"Instinct":dict(setup=4.2,turn=9.3,climax=21.9,twist=35.7,explain=42.1,payoff=57.8),
"Storm Oil":dict(setup=1.9,turn=9.9,climax=36.7,twist=38.6,explain=42.9,payoff=56.0),
"Window":dict(setup=4.8,turn=13.8,climax=26.8,twist=26.8,explain=30.4,payoff=40.7),
"Pink Prison":dict(setup=3.3,turn=14.3,climax=28.1,twist=42.7,explain=52.7,payoff=60.1),
"Railroads":dict(setup=3.4,turn=11.7,climax=54.4,twist=36.0,explain=None,payoff=59.4),
"Grave Bell":dict(setup=3.2,turn=10.1,climax=27.1,twist=37.0,explain=38.5,payoff=54.0),
"Roller Coasters":dict(setup=2.5,turn=9.6,climax=28.2,twist=39.9,explain=41.1,payoff=57.4),
"Cashiers":dict(setup=5.8,turn=9.3,climax=33.6,twist=37.6,explain=43.7,payoff=51.2),
"Burglar":dict(setup=5.4,turn=8.7,climax=39.0,twist=47.9,explain=51.0,payoff=54.2),
"Brain":dict(setup=3.9,turn=11.8,climax=13.3,twist=20.7,explain=23.1,payoff=31.5),
"Job Japan":dict(setup=4.6,turn=21.7,climax=33.3,twist=42.4,explain=49.2,payoff=55.0)}
rows=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/full_shot_list.csv')))
vids=[];[vids.append(r['video']) for r in rows if r['video'] not in vids]
wf=sorted(glob.glob('words_*.json'));af=sorted(glob.glob('au_*.wav'))
out={};seg=C.defaultdict(list)
stop=set('the a an and of to in it is his her he she they you your on at with for that this was be by as but so its just into from then all'.split())
for vi,n in enumerate(names):
  W=json.load(open(wf[vi]));sh=[r for r in rows if r['video']==vids[vi]];T=float(sh[-1]['end'])
  b=B[n];ex=b['explain'] or b['climax']
  def sec(t):
    if t<b['setup']: return 'hook'
    if t<ex: return 'story'
    return 'explain+payoff'
  for r in sh: seg[sec((float(r['start'])+float(r['end']))/2)].append(float(r['dur']))
  last5=[float(r['dur']) for r in sh if float(r['start'])>=T*0.9]
  seg['last10%'].extend(last5)
  txt=' '.join(w['w'] for w in W)
  sents=re.split(r'(?<=[.?!])\s+',txt.strip())
  first=set(re.findall(r"[a-z]+",sents[0].lower()))-stop;last=set(re.findall(r"[a-z]+",(sents[-1]+' '+sents[-2]).lower()))-stop
  y,sr=librosa.load(af[vi],sr=16000);rms=librosa.feature.rms(y=y,frame_length=1600,hop_length=800)[0];tt=np.arange(len(rms))*0.05
  lastw=W[-1]['e'];tail=T-lastw
  db=lambda a,b_: 20*np.log10(np.mean(rms[(tt>=a)&(tt<b_)])+1e-9)
  out[n]=dict(T=round(T,1),**{k+'_pct':(round(100*v/T) if v else None) for k,v in b.items()},
     callback_words=sorted(first&last),tail_after_last_word=round(tail,2),
     end_level_db=round(db(T-1,T)-db(T-6,T-2),1),hook_level_db=round(db(0,4)-db(4,T-6),1))
  print(n,out[n])
print({k:(round(np.mean(v),2),len(v)) for k,v in seg.items()})
for k in ['turn','climax','twist','explain','payoff']:
  print(k,'median %',np.median([o[k+'_pct'] for o in out.values() if o[k+'_pct']]))
json.dump(dict(per=out,seg={k:float(np.mean(v)) for k,v in seg.items()}),open('story.json','w'))

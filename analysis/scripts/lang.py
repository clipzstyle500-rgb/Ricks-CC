import json,glob,re,numpy as np,collections as C,csv
wf=sorted(glob.glob('../work/words_*.json'))+sorted(glob.glob('../work2/words_*.json'))
views={}
for r in csv.DictReader(open('/home/user/Ricks-CC/analysis/channel_compare/story_shorts.csv')): views[re.sub(r"[^a-z ]","",r['title'].lower())[:25]]=float(r['views'])
NUM=set('one two three four five six seven eight nine ten eleven twelve twenty thirty forty fifty hundred thousand million billion half'.split())
CON={'but','instead','actually','except','however','yet','until'}
TIME={'then','later','now','today','years','year','day','night','minutes','seconds','hours','weeks','months','century'}
rows=[];starts=C.Counter();allsl=[]
for f in wf:
  W=json.load(open(f));text=' '.join(w['w'] for w in W)
  name=re.sub(r'^.*words_\w{8}-','',f)[:-5].replace('_',' ')
  sents=[s for s in re.split(r'(?<=[.!?])\s+',text) if s.strip()]
  sl=[len(s.split()) for s in sents];allsl+=sl
  toks=re.findall(r"[A-Za-z']+|\d[\d,.]*",text);low=[t.lower() for t in toks]
  syl=lambda w:max(1,len(re.findall(r'[aeiouy]+',w.lower())))
  nums=sum(1 for t in low if t[0].isdigit() or t in NUM)
  # proper nouns: capitalised not at sentence start, not I
  prop=0
  for s in sents:
    ws=s.split()
    prop+=sum(1 for w in ws[1:] if w[:1].isupper() and w.strip('.,!?')!='I')
  for s in sents: starts[re.sub(r'[^a-z]','',s.split()[0].lower())]+=1
  key=[w for w in re.findall(r'[a-z]+',name.lower()) if len(w)>3 and w not in {'that','what','why','your','this','they','with','only','really','makes','always','cant','dont','breaks','nobody','wants','perfect','saved','keep','carried','stopped','entire','meant','moved','secret','pick'}]
  keyrep=sum(low.count(k) for k in key)
  v=next((views[k] for k in views if k[:18]==re.sub(r'[^a-z ]','',name.lower())[:18]),None)
  rows.append(dict(video=name,views_M=None if v is None else round(v/1e6,1),sentences=len(sents),avg_sent=round(np.mean(sl),1),max_sent=max(sl),
    short_sent_pct=round(100*np.mean(np.array(sl)<=5)),grade=round(0.39*len(low)/len(sents)+11.8*np.mean([syl(t) for t in low if t[0].isalpha()])-15.59,1),
    mono_pct=round(100*np.mean([syl(t)==1 for t in low if t[0].isalpha()])),numbers=nums,proper=prop,questions=text.count('?'),
    contrast=sum(low.count(c) for c in CON),time=sum(low.count(c) for c in TIME),key_words='/'.join(key),key_repeats=keyrep,
    you=low.count('you')+low.count('your'),excl=text.count('!')))
for r in rows: print(r)
import pandas as pd
d=pd.DataFrame(rows);print(d.drop(columns=['video','key_words']).describe().round(1).to_string())
print('sentence length pct',np.percentile(allsl,[10,25,50,75,90]))
print('starts',starts.most_common(15))
num=d.drop(columns=['video','key_words']).dropna()
print(num.corr(method='spearman')['views_M'].round(2).sort_values().to_string())
d.to_csv('/home/user/Ricks-CC/analysis/script_language.csv',index=False)

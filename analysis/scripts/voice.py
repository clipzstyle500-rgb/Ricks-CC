import json,glob,numpy as np,re,collections as C
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
allgap=[];sentgap=[];commagap=[];per=[];out={}
conn=['but','so','because','which','until','then','instead','except','now','turns','actually','even','only','never','every','nobody','everyone']
CN=C.Counter();totw=0
for vi,f in enumerate(sorted(glob.glob('words_*.json'))):
  W=json.load(open(f));T=W[-1]['e']
  g=[(W[i+1]['s']-W[i]['e'],W[i]['w']) for i in range(len(W)-1)]
  for gap,w in g:
    allgap.append(gap)
    if w.rstrip()[-1:] in '.!?': sentgap.append(gap)
    elif w.rstrip()[-1:] in ',;:': commagap.append(gap)
  long=[x for x,_ in g if x>0.35]
  q=[[w for w in W if k*T/4<=w['s']<(k+1)*T/4] for k in range(4)]
  rate=[len(x)/(T/4) for x in q]
  wd=[w['e']-w['s'] for w in W]
  txt=' '.join(w['w'] for w in W).lower();toks=re.findall(r"[a-z']+",txt);totw+=len(toks)
  for c in conn: CN[c]+=toks.count(c)
  nums=len(re.findall(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|percent)\b",txt))
  last=W[-12:];lr=len(last)/(last[-1]['e']-last[0]['s'])
  out[names[vi]]=dict(rate_quarters=[round(r,2) for r in rate],pauses_over_035=len(long),longest_pause=round(max(x for x,_ in g),2),
     talk_ratio=round(sum(wd)/T,2),numbers=nums,end_rate=round(lr,2),buts=toks.count('but'),sos=toks.count('so'))
  print(f'{names[vi]:16s}',out[names[vi]])
a=np.array(allgap);print('gap median',np.median(a),'p90',np.percentile(a,90),'share gaps <0.05s',np.mean(a<0.05),'>0.3',np.mean(a>0.3))
print('sentence-end gap median',np.median(sentgap),'comma gap median',np.median(commagap))
rq=np.array([o['rate_quarters'] for o in out.values()]);print('rate by quarter mean',rq.mean(0))
print('talk ratio mean',np.mean([o['talk_ratio'] for o in out.values()]))
print('connectors per 100 words',{k:round(100*v/totw,2) for k,v in CN.most_common()})
json.dump(dict(per=out,gap_median=float(np.median(a)),sent_gap=float(np.median(sentgap)),comma_gap=float(np.median(commagap)),conn={k:v for k,v in CN.items()},totw=totw),open('voice.json','w'))

import csv,json,collections as C,glob,cv2,numpy as np
from sklearn.cluster import KMeans
names=["Instinct","Storm Oil","Window","Pink Prison","Railroads","Grave Bell","Roller Coasters","Cashiers","Burglar","Brain","Job Japan"]
roles={0:dict(P="planter",T="tow guy",S="sheriff",D="driver"),1:dict(C="cook",K="captain",R="pirates/crew"),
2:dict(Y="you (player)",U="purple customer",W="shop worker",O="police"),3:dict(S="scientist",G="guards",I="big inmate",P="pink-cell prisoner"),
4:dict(E="engineer",B="boss",R="rival tycoon",W="workers/passengers",N="newspaper man",X="other"),5:dict(M="buried man",W="wife",N="neighbours",D="doctor"),
6:dict(I="inventor",R="rival",C="crowd",X="driver"),7:dict(K="Kyle (cashier)",A="customer",L="lottery lady"),
8:dict(B="burglar",D="dad",M="mom",G="daughter",C="cat",O="officer"),9:dict(S="sleeper",E="Edison"),10:dict(Y="you (worker)",B="boss",G="corner guy",W="coworkers")}
rows=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/full_shot_list.csv')))
vids=[];[vids.append(r['video']) for r in rows if r['video'] not in vids]
dur={(vids.index(r['video']),int(r['shot'])):(float(r['start']),float(r['end'])) for r in rows}
L=[l.strip().split('|') for l in open('charlabels.txt') if l.strip() and not l.startswith('#')]
out=[];stats={}
EX=dict(N="neutral/deadpan",H="happy/grin",A="angry/determined",S="shocked/worried",Z="eyes closed",M="smug/side-eye")
tot=C.Counter();totT=C.Counter();gz=C.Counter();gzT=C.Counter();cnt=C.Counter();cntT=C.Counter()
for v,s,cast,n,ex,g,lr in L:
  v=int(v);s=int(s);n=int(n);a,b=dur[(v,s)];d=b-a
  castl=[] if cast=='-' else cast.split(',')
  out.append(dict(video=names[v],shot=s,start=a,end=b,dur=round(d,2),characters=';'.join(roles[v][c] for c in castl),count=n,
     main_expression=EX.get(ex,'-'),gaze={'C':'camera','L':'side','R':'side','0':'no face / back / too small'}[g],left_right=lr))
  st=stats.setdefault(v,dict(screen=C.Counter(),shots=C.Counter(),ex=[],dur=0,empty=0,emptyT=0))
  st['dur']+=d
  for c in castl: st['screen'][c]+=d; st['shots'][c]+=1
  if n==0: st['empty']+=1; st['emptyT']+=d
  else: st['ex'].append(ex); tot[ex]+=1; totT[ex]+=d; gz[g in 'LR' and 'side' or g]+=1; gzT[g in 'LR' and 'side' or g]+=d
  k=min(n,3) if n<10 else 3; cnt[k]+=1; cntT[k]+=d
w=csv.DictWriter(open('/home/user/Ricks-CC/analysis/character_shot_labels.csv','w'),fieldnames=list(out[0]));w.writeheader();w.writerows(out)
R=dict(per_video={},expr_shots=tot,expr_time={k:round(x,1) for k,x in totT.items()},gaze_shots=gz,gaze_time={k:round(x,1) for k,x in gzT.items()},count_shots=cnt,count_time={k:round(x,1) for k,x in cntT.items()})
for v,st in stats.items():
  ex=st['ex'];chg=sum(1 for i in range(1,len(ex)) if ex[i]!=ex[i-1])
  R['per_video'][names[v]]=dict(runtime=round(st['dur'],1),char_pct=round(100*(1-st['emptyT']/st['dur']),1),empty_shots=st['empty'],
    cast={roles[v][c]:dict(sec=round(t,1),pct=round(100*t/st['dur'],1),shots=st['shots'][c]) for c,t in st['screen'].most_common()},
    expr=dict(C.Counter(ex)),expr_change_rate=round(chg/max(1,len(ex)-1),2))
# screen-direction check: pairs seen in consecutive-ish shots
flips=[]
for v in range(11):
  seen={}
  for l in L:
    if int(l[0])!=v or not l[6]: continue
    sides=dict(p.split(':') for p in l[6].split(','))
    for a in sides:
      for b in sides:
        if a<b:
          key=(a,b);cur=sides[a]
          if key in seen and seen[key][1]!=cur: flips.append((names[v],roles[v][a],roles[v][b],seen[key][0],int(l[1])))
          seen[key]=(int(l[1]),cur)
R['screen_direction_flips']=flips
pairs=sum(1 for l in L if l[6])
R['two_shots_with_LR']=pairs
json.dump(R,open('chardeep.json','w'),indent=1,default=dict)
print(json.dumps({k:R[k] for k in R if k!='per_video'},default=dict))
for k,x in R['per_video'].items(): print(k,x['char_pct'],x['expr_change_rate'],list(x['cast'].items())[:3])

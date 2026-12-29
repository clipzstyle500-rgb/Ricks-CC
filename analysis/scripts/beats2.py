import json,csv,numpy as np,collections as C,glob,os
exec(open('story.py').read().split("rows=list")[0])
rows=list(csv.DictReader(open('/home/user/Ricks-CC/analysis/full_shot_list.csv')))
vids=[];[vids.append(r['video']) for r in rows if r['video'] not in vids]
L={(int(l.split('|')[0]),int(l.split('|')[1])):l.strip().split('|') for l in open('charlabels.txt') if l.strip() and not l.startswith('#')}
T={"Instinct":59.4,"Storm Oil":64.6,"Window":45.0,"Pink Prison":65.2,"Railroads":65.2,"Grave Bell":59.5,"Roller Coasters":63.2,"Cashiers":57.7,"Burglar":58.4,"Brain":39.1,"Job Japan":60.5}
order=['hook','setup','story','twist±3s','explain','payoff']
S={k:C.Counter() for k in order};A={k:C.Counter() for k in order};E={k:C.Counter() for k in order};N={k:0 for k in order};D={k:[] for k in order}
sig={}
for f in glob.glob('sig_*.json'): sig[f[4:12]]=json.load(open(f))['rows']
keys=['089c80d1','12f3ec2f','215bc651','2787ed52','396e126c','3d7c5dfc','87b20a34','8c047806','af379a47','bd1966d2','e38d13df']
energy={k:[] for k in order};diffe={k:[] for k in order}
for vi,n in enumerate(names):
  b=B[n];ex=b['explain'] or b['payoff']
  def sec(t):
    if abs(t-b['twist'])<=3: return 'twist±3s'
    if t<b['setup']: return 'hook'
    if t<b['turn']: return 'setup'
    if t<ex: return 'story'
    if t<b['payoff']: return 'explain'
    return 'payoff'
  for i,r in enumerate([r for r in rows if r['video']==vids[vi]]):
    m=(float(r['start'])+float(r['end']))/2;k=sec(m);N[k]+=1;S[k][r['size']]+=1;A[k][r['angle']]+=1;D[k].append(float(r['dur']))
    lab=L[(vi,i+1)]
    if lab[3]!='0': E[k][lab[4]]+=1
  rw=sig[keys[vi]]
  for j,x in enumerate(rw):
    k=sec(j/30);energy[k].append(np.hypot(x.get('tx',0),x.get('ty',0))+abs(x.get('scale',1)-1)*90);diffe[k].append(x.get('diff',0))
for k in order:
  tot=N[k];print(f"{k:10s} shots {tot:3d} avgdur {np.mean(D[k]):.2f} | size",{s:round(100*c/tot) for s,c in S[k].most_common()}," | angle",{s:round(100*c/tot) for s,c in A[k].most_common(4)})
  te=sum(E[k].values());print(' '*12,'faces',{s:round(100*c/te) for s,c in E[k].most_common()},f'| cam speed {np.mean(energy[k]):.2f} px/f  frame diff {np.mean(diffe[k]):.2f}')

import json, csv, numpy as np, collections
res=json.load(open('results.json')); md={o['name']:o for o in json.load(open('motion_detail.json'))}
A={};F={}
for line in open('labels.txt'):
    i,v=line.strip().split('|'); A[int(i)]=[x.split() for x in v.split(',')]
for line in open('focus_labels.txt'):
    i,v=line.strip().split('|'); F[int(i)]=[x.split() for x in v.split(',')]
names={'F':'character','G':'group','O':'prop/vehicle','P':'place','T':'sign/text'}
sizes={'EWS':'establishing','WS':'wide','MS':'medium','CU':'close-up','INS':'insert'}
rows=[]
for i,r in enumerate(res):
    words=json.load(open(f"words_{r['name']}.json"))
    b=[0]+[t['t'] for t in r['transitions']]+[r['dur']]
    trav={t['t']:t['kind'] for t in md[r['name']]['travels']}
    for k in range(len(b)-1):
        t0,t1=b[k],b[k+1]
        tin='start' if k==0 else r['transitions'][k-1]['kind']
        if tin=='camera_travel': tin='travel: '+trav.get(b[k],'?')
        mv=[m for m in md[r['name']]['moves'] if m['t0']<t1 and m['t1']>t0]
        mvs=max(mv,key=lambda m:min(m['t1'],t1)-max(m['t0'],t0))['type'].replace('_',' ') if mv else 'hold/drift'
        said=' '.join(w['w'] for w in words if t0<=w['s']<t1)
        sz,an=A[i][k]; cell,typ,bl=F[i][k]
        rows.append(dict(video=r['name'][9:].replace('_',' '), shot=k+1, start=round(t0,2), end=round(t1,2), dur=round(t1-t0,2),
            transition_in=tin.replace('_',' '), size=sizes[sz], angle=an.lower(), subject=names[typ], position=cell,
            background='blurred' if bl=='b' else 'sharp', camera_move=mvs, narration=said))
with open('/home/user/Ricks-CC/analysis/full_shot_list.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
L=['# Full shot list – every shot in all 11 Shorts (295 shots)\n','Columns: start/end in seconds · transition into the shot · size · angle · main subject · 3×3 grid position (T/M/B + L/C/R) · background · dominant camera move · words spoken during the shot.\n']
cur=None
for x in rows:
    if x['video']!=cur:
        cur=x['video']; L+=[f'\n## {cur}\n','| # | Time | Dur | In | Size | Angle | Subject | Pos | BG | Camera | Narration |','|---|---|---|---|---|---|---|---|---|---|---|']
    L.append(f"| {x['shot']} | {x['start']:.2f}–{x['end']:.2f} | {x['dur']:.2f} | {x['transition_in']} | {x['size']} | {x['angle']} | {x['subject']} | {x['position']} | {x['background']} | {x['camera_move']} | {x['narration']} |")
open('/home/user/Ricks-CC/analysis/full_shot_list.md','w').write('\n'.join(L)+'\n')
# words per shot
wps=[len(x['narration'].split()) for x in rows]; print('rows',len(rows),'words per shot median',np.median(wps),'mean',np.mean(wps))
print(collections.Counter(x['transition_in'] for x in rows).most_common())

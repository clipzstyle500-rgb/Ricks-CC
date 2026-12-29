import json, glob, cv2, numpy as np, sys
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); md={o['name']:o for o in json.load(open('motion_detail.json'))}
S='/tmp/claude-0/s/543218172822/scratchpad/frames/'
for vi,r in enumerate(res):
    cap=cv2.VideoCapture(glob.glob(U+r['name']+'*')[0]); fps=30
    b=[0]+[t['t'] for t in r['transitions']]+[r['dur']]
    tiles=[]
    for i in range(len(b)-1):
        t=(b[i]+b[i+1])/2; cap.set(cv2.CAP_PROP_POS_FRAMES,int(t*fps)); ok,f=cap.read()
        f=cv2.resize(f,(160,284))
        for m in md[r['name']]['moves']:
            if m['focus'] and m['t0']<b[i+1] and m['t1']>b[i] and 0<m['focus'][0]<1 and 0<m['focus'][1]<1:
                cv2.circle(f,(int(m['focus'][0]*160),int(m['focus'][1]*284)),6,(0,0,255),2)
        cv2.rectangle(f,(0,0),(70,22),(0,0,0),-1); cv2.putText(f,f'{i+1} {b[i]:.1f}',(2,16),0,0.5,(0,255,255),1)
        tiles.append(f)
    while len(tiles)%10: tiles.append(np.zeros_like(tiles[0]))
    rows=[np.hstack(tiles[k:k+10]) for k in range(0,len(tiles),10)]
    cv2.imwrite(S+f'shots_{vi:02d}.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85]); print(vi,r['name'],len(b)-1)

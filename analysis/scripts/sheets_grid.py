import json, glob, cv2, numpy as np
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); S='/tmp/claude-0/s/543218172822/scratchpad/frames/'
W,H=200,356
for vi,r in enumerate(res):
    cap=cv2.VideoCapture(glob.glob(U+r['name']+'*')[0])
    b=[0]+[t['t'] for t in r['transitions']]+[r['dur']]; tiles=[]
    for i in range(len(b)-1):
        cap.set(cv2.CAP_PROP_POS_FRAMES,int((b[i]+b[i+1])/2*30)); ok,f=cap.read(); f=cv2.resize(f,(W,H))
        for k in (1,2):
            cv2.line(f,(W*k//3,0),(W*k//3,H),(255,255,255),1); cv2.line(f,(0,H*k//3),(W,H*k//3),(255,255,255),1)
        cv2.rectangle(f,(0,0),(34,20),(0,0,0),-1); cv2.putText(f,str(i+1),(2,16),0,0.55,(0,255,255),1)
        tiles.append(f)
    while len(tiles)%8: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(S+f'grid_{vi:02d}.jpg',np.vstack([np.hstack(tiles[k:k+8]) for k in range(0,len(tiles),8)]),[cv2.IMWRITE_JPEG_QUALITY,82])

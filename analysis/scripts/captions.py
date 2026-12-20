import json, glob, cv2, numpy as np, subprocess, re
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); out={}
for r in res:
    f=glob.glob(U+r['name']+'*')[0]
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=15,crop=720:320:0:740,scale=360:160','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,160,360,3)
    hsv=np.array([cv2.cvtColor(x,cv2.COLOR_BGR2HSV) for x in fr])
    white=(hsv[...,2]>235)&(hsv[...,1]<30)
    dark=(hsv[...,2]<40)
    # caption text = white pixels with dark neighbour (outline)
    k=np.ones((5,5),np.uint8)
    masks=[]; boxes=[]
    for w,d in zip(white,dark):
        dn=cv2.dilate(d.astype(np.uint8),k)>0
        t=(w&dn).astype(np.uint8)
        t=cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((3,9),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(t)
        best=None
        for j in range(1,n):
            x,y,ww,hh,a=st[j]
            if a>40 and 8<hh<60 and ww>15:
                if best is None or a>best[4]: best=(x,y,ww,hh,a)
        boxes.append(best); masks.append(t)
    ok=[b for b in boxes if b]
    hs=np.array([b[3] for b in ok])*2; ys=np.array([b[1]+b[3]/2 for b in ok])*2+740; xs=np.array([b[0]+b[2]/2 for b in ok])*2; ws=np.array([b[2] for b in ok])*2
    # caption changes: mask change between frames
    ch=0; prev=None
    for t in masks:
        if prev is not None:
            inter=(t&prev).sum(); uni=(t|prev).sum()
            if uni>80 and inter/uni<0.5: ch+=1
        prev=t
    words=json.load(open(f"words_{r['name']}.json"))
    out[r['name']]=dict(text_height_px=int(np.median(hs)), centre_y_px=int(np.median(ys)), centre_y_pct=round(float(np.median(ys)/1280*100),1),
        centre_x_px=int(np.median(xs)), width_px_median=int(np.median(ws)), visible_pct=round(100*len(ok)/len(boxes)), caption_changes=ch,
        words=len(words), words_per_caption=round(len(words)/max(ch,1),2))
    print(r['name'][9:40], out[r['name']])
json.dump(out,open('captions.json','w'),indent=1)

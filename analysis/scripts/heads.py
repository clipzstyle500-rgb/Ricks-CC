import json, glob, cv2, numpy as np
from scipy import ndimage as ndi
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); S='/tmp/claude-0/s/543218172822/scratchpad/frames/'
out=[]
for vi,r in enumerate(res):
    cap=cv2.VideoCapture(glob.glob(U+r['name']+'*')[0])
    b=[0]+[t['t'] for t in r['transitions']]+[r['dur']]
    vis=[]
    for k in range(len(b)-1):
        for q in (0.3,0.7):
            t=b[k]+(b[k+1]-b[k])*q; cap.set(cv2.CAP_PROP_POS_FRAMES,int(t*30)); ok,f=cap.read()
            if not ok: continue
            hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV); lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB)
            dark=(hsv[...,2]<70).astype(np.uint8)
            dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
            filled=ndi.binary_fill_holes(dark)
            holes=(filled & ~dark.astype(bool))
            lbl,n=ndi.label(holes)
            frame_bg_L=float(lab[...,0].mean())
            for j,sl in enumerate(ndi.find_objects(lbl),1):
                m=(lbl[sl]==j); area=m.sum()
                if area<0.002*f.shape[0]*f.shape[1] or area>0.25*f.shape[0]*f.shape[1]: continue
                cnts,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
                c=max(cnts,key=cv2.contourArea); per=cv2.arcLength(c,True)
                circ=4*np.pi*cv2.contourArea(c)/(per*per+1e-6)
                if circ<0.72: continue
                px=lab[sl][m].astype(float); hv=hsv[sl][m].astype(float)
                L=px[:,0]*100/255; A=px[:,1]-128; B=px[:,2]-128
                chroma=np.hypot(A,B)
                if L.mean()<45 or np.median(chroma)>30: continue   # head = light, low-chroma fill
                # outline thickness: dark band width around the hole
                dt=ndi.distance_transform_edt(dark[sl[0].start-30 if sl[0].start>=30 else 0: sl[0].stop+30, max(0,sl[1].start-30): sl[1].stop+30])
                ring=cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))-m.astype(np.uint8)
                # thickness: measure along rays from centre
                ys,xs=np.nonzero(m); cy,cx=ys.mean()+sl[0].start, xs.mean()+sl[1].start
                rad=np.sqrt(area/np.pi); th=[]
                for ang in np.linspace(0,2*np.pi,24,endpoint=False):
                    dx,dy=np.cos(ang),np.sin(ang); inside=True; cnt=0; started=False
                    for s in range(int(rad*0.6),int(rad*1.8)):
                        x,y=int(cx+dx*s),int(cy+dy*s)
                        if not(0<=x<f.shape[1] and 0<=y<f.shape[0]): break
                        dk=dark[y,x]
                        if dk and not started: started=True
                        if started:
                            if dk: cnt+=1
                            else: break
                    if started and cnt>0: th.append(cnt)
                ell=cv2.fitEllipse(c) if len(c)>=5 else ((0,0),(1,1),0)
                ol_px=f[ (dark>0) & (cv2.dilate(m.astype(np.uint8)*0+0,np.ones((1,1)))==0)] if False else None
                # outline colour: pixels in a 4px ring outside the hole that are dark
                full=np.zeros(dark.shape,np.uint8); full[sl][m]=1
                ringm=(cv2.dilate(full,np.ones((9,9),np.uint8))>0)&(full==0)&(dark>0)
                oc=f[ringm].mean(0) if ringm.any() else np.zeros(3)
                # shading: brightness gradient top->bottom inside head
                top=L[ys<np.percentile(ys,33)].mean(); bot=L[ys>np.percentile(ys,66)].mean()
                out.append(dict(v=vi,shot=k+1,t=round(t,2),cx=round(cx/f.shape[1],3),cy=round(cy/f.shape[0],3),
                    diam_pct=round(2*rad/f.shape[1]*100,1),circ=round(circ,3),aspect=round(min(ell[1])/max(ell[1]),3) if max(ell[1])>0 else 0,
                    L=round(float(L.mean()),1),L_std=round(float(L.std()),1),a=round(float(A.mean()),1),b=round(float(B.mean()),1),
                    shade_top_minus_bottom=round(float(top-bot),1),outline_px=float(np.median(th)) if th else None,
                    outline_bgr=[int(x) for x in oc],scene_L=round(frame_bg_L*100/255,1)))
                if len(vis)<40:
                    g=f.copy(); cv2.drawContours(g[sl],[c],-1,(0,0,255),3); vis.append(cv2.resize(g,(120,213)))
    if vis:
        while len(vis)%10: vis.append(np.zeros_like(vis[0]))
        cv2.imwrite(S+f'heads_{vi:02d}.jpg',np.vstack([np.hstack(vis[i:i+10]) for i in range(0,len(vis),10)]))
    print(vi, sum(1 for o in out if o['v']==vi), flush=True)
json.dump(out,open('heads.json','w'))

import json, glob, cv2, numpy as np, subprocess
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); W,H=72,128
out={}; strips=[]
def name_color(bgr):
    hsv=cv2.cvtColor(np.uint8([[bgr]]),cv2.COLOR_BGR2HSV)[0,0]; h,s,v=int(hsv[0])*2,int(hsv[1]),int(hsv[2])
    if v<45: return 'near-black'
    if s<35: return 'white' if v>200 else ('light grey' if v>140 else 'grey')
    names=[(15,'red'),(40,'orange'),(65,'yellow'),(160,'green'),(195,'teal/cyan'),(250,'blue'),(290,'purple'),(335,'pink/magenta'),(360,'red')]
    n=next(nm for lim,nm in names if h<lim)
    if v<110: n='dark '+n
    elif s<110 and v>170: n='pale '+n
    return n
for r in res:
    f=glob.glob(U+r['name']+'*')[0]
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'fps=4,scale={W}:{H}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    m=np.ones((H,W),bool); m[int(H*.6):int(H*.8)]=False
    hsv=np.array([cv2.cvtColor(x,cv2.COLOR_BGR2HSV) for x in fr]); lab=np.array([cv2.cvtColor(x,cv2.COLOR_BGR2LAB) for x in fr])
    V=hsv[...,2][:,m].astype(float); S=hsv[...,1][:,m].astype(float); Hh=hsv[...,0][:,m].astype(float)*2
    L=lab[...,0][:,m].astype(float)*100/255; A=lab[...,1][:,m].astype(float)-128; B=lab[...,2][:,m].astype(float)-128
    bright=V.mean(1)/255; sat=S.mean(1)/255; contrast=L.std(1); warm=(B.mean(1))  # +yellow / -blue
    night=(bright<0.42)&(B.mean(1)<-3)
    # palette via kmeans on subsample
    px=fr[:, m][::3].reshape(-1,3).astype(np.float32)
    px=px[np.random.default_rng(0).choice(len(px),min(60000,len(px)),replace=False)]
    _,lbl,cent=cv2.kmeans(px,8,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,0.5),3,cv2.KMEANS_PP_CENTERS)
    cnt=np.bincount(lbl.flatten(),minlength=8); order=np.argsort(-cnt)
    pal=[dict(hex='#%02x%02x%02x'%tuple(int(c) for c in cent[k][::-1]),share=round(float(cnt[k]/cnt.sum()*100),1),name=name_color(cent[k])) for k in order]
    # hue wheel shares (saturated pixels)
    sel=S>60; hh=Hh[sel]
    bins={'red/pink':((hh<20)|(hh>=330)),'orange/brown':(hh>=20)&(hh<45),'yellow':(hh>=45)&(hh<70),'green':(hh>=70)&(hh<160),'cyan/teal':(hh>=160)&(hh<200),'blue':(hh>=200)&(hh<255),'purple/magenta':(hh>=255)&(hh<330)}
    hue={k:round(float(v.mean()*100),1) for k,v in bins.items()}
    # colour script: average colour per second
    n4=len(fr)//4*4; per=fr[:n4].reshape(-1,4,H,W,3).mean((1,2,3))
    strips.append((r['name'],per,pal))
    # skin of characters? count near-white pixels (character heads are white)
    white=((V>225)&(S<25)).mean()*100
    out[r['name']]=dict(brightness=round(float(bright.mean()),3),saturation=round(float(sat.mean()),3),contrast=round(float(contrast.mean()),1),
        warmth_b=round(float(warm.mean()),1),night_pct=round(float(night.mean()*100)),palette=pal,hue_share=hue,white_px_pct=round(float(white),1),
        bright_range=[round(float(np.percentile(bright,5)),2),round(float(np.percentile(bright,95)),2)],
        sat_pixels_pct=round(float((S>60).mean()*100)))
json.dump(out,open('color.json','w'),indent=1)
# draw colour-script image
rows=[]
for nm,per,pal in strips:
    w=900; strip=cv2.resize(per[None].astype(np.uint8),(w,40),interpolation=cv2.INTER_NEAREST)
    sw=np.zeros((40,300,3),np.uint8); x=0
    for p in pal:
        c=tuple(int(p['hex'][i:i+2],16) for i in (5,3,1)); ww=int(round(p['share']*3)); sw[:,x:x+ww]=c; x+=ww
    lab=np.full((22,1200,3),255,np.uint8); cv2.putText(lab,nm[9:].replace('_',' '),(4,16),0,0.5,(0,0,0),1)
    rows+= [lab, np.hstack([strip,sw])]
cv2.imwrite('/home/user/Ricks-CC/analysis/color_script.png',np.vstack(rows))
for k,v in out.items(): print(k[9:40], {a:b for a,b in v.items() if a!='palette'}, [p['name']+' '+str(p['share']) for p in v['palette']])

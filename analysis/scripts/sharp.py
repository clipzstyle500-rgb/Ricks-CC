import json, glob, cv2, numpy as np
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
res=json.load(open('results.json')); GX,GY=6,10
out=[]; heat=np.zeros((GY,GX))
for r in res:
    cap=cv2.VideoCapture(glob.glob(U+r['name']+'*')[0])
    b=[0]+[t['t'] for t in r['transitions']]+[r['dur']]; shots=[]
    for i in range(len(b)-1):
        maps=[]
        for q in (0.25,0.5,0.75):
            cap.set(cv2.CAP_PROP_POS_FRAMES,int((b[i]+(b[i+1]-b[i])*q)*30)); ok,f=cap.read()
            g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)
            lap=np.abs(cv2.Laplacian(g,cv2.CV_32F,ksize=3))
            m=np.zeros((GY,GX))
            for y in range(GY):
                for x in range(GX):
                    m[y,x]=np.percentile(lap[y*128:(y+1)*128,x*120:(x+1)*120],90)
            m[6:8,:]=np.nan  # caption band rows (60-80%)
            maps.append(m)
        mid=maps[1]; v=mid[~np.isnan(mid)]
        sy,sx=np.unravel_index(np.nanargmax(mid),mid.shape)
        dof=float(np.nanpercentile(mid,90)/max(np.nanpercentile(mid,20),1e-3))
        peaks=[np.unravel_index(np.nanargmax(m),m.shape) for m in maps]
        moved=max(abs(peaks[0][0]-peaks[2][0]),abs(peaks[0][1]-peaks[2][1]))
        # rack focus: sharpness balance between top & bottom halves flips
        tb=[np.nanmean(m[:5])/np.nanmean(np.vstack([m[5:6],m[8:]])) for m in maps]
        heat+=np.nan_to_num(mid/np.nanmax(mid))
        shots.append(dict(sharp_x=(sx+.5)/GX, sharp_y=(sy+.5)/GY, dof_ratio=round(dof,2), peak_moved=int(moved), tb=[round(x,2) for x in tb]))
    out.append(dict(name=r['name'],shots=shots))
json.dump(out,open('sharp.json','w'))
A=[s for o in out for s in o['shots']]
d=np.array([s['dof_ratio'] for s in A]); print('dof ratio median',np.median(d),'p25',np.percentile(d,25),'p75',np.percentile(d,75))
print('strong bg blur (ratio>8):',round(100*np.mean(d>8)),'%  mild(4-8):',round(100*np.mean((d>4)&(d<=8))),'%  deep focus(<4):',round(100*np.mean(d<=4)),'%')
tb=np.array([s['tb'] for s in A]); flip=np.mean([(t[0]>1.5 and t[2]<0.67) or (t[0]<0.67 and t[2]>1.5) for t in tb]); print('rack-focus-like flips',round(100*flip,1),'%')
x=np.array([s['sharp_x'] for s in A]); y=np.array([s['sharp_y'] for s in A])
print('sharpest region x thirds',[round(100*np.mean(c)) for c in [x<1/3,(x>=1/3)&(x<=2/3),x>2/3]],'y thirds',[round(100*np.mean(c)) for c in [y<1/3,(y>=1/3)&(y<=2/3),y>2/3]])
np.save('sharp_heat.npy',heat)

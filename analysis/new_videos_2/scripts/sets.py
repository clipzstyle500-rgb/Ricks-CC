import sys,json; sys.path.insert(0,'/tmp/claude-0/s/543218172822/scratchpad/new7'); from grab import *
import numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/home/user/Ricks-CC/analysis/new_videos_2/'
T=dict(gold=[('garden_day',6.6),('pool_day',14.0),('street_sunrise',30.7),('roof_sunrise',49.6)],thief=[('atm_wall_day',1.4),('market_day',12.9),('garage_dark',28.4),('fee_machine_day',47.0)],rust=[('two_houses_night',1.9),('moon_snow_night',24.0),('lift_garage',57.2),('snow_morning',72.0)],
 wifi=[('painted_house_day',2.5),('rich_yard_day',9.8),('lawn_night',59.5),('door_orange',69.0)],sheriff=[('campfire_night',4.0),('orchard_sunset',19.5),('court',28.0),('cellar_fire',57.0),('parliament_fire',62.0)],chopsticks=[('throne_hall_day',5.2),('emperor_room_night',20.5),('kitchen_day',26.2),('lab_table',50.3)],
 bridge=[('town_day',19.0),('gap_from_above',6.4),('bridge_night',25.5),('sunrise',28.0)])
def pal(f):
    s=cv2.resize(f,(120,213),interpolation=cv2.INTER_AREA); s=np.vstack([s[:125],s[172:]]); lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32); cv2.setRNGSeed(0)
    _,l,c=cv2.kmeans(lab,6,None,(3,30,.5),3,cv2.KMEANS_PP_CENTERS); sh=np.bincount(l[:,0],minlength=6)/len(l); o=np.argsort(-sh); bgr=cv2.cvtColor(c[None].clip(0,255).astype(np.uint8),cv2.COLOR_LAB2BGR)[0]
    L=lab[:,0]/2.55; return [(bgr[k],sh[k]) for k in o],float(L.mean()),float(L.std())
def one(n):
    o=[]
    for (l,t),f in zip(T[n],frames(n,[int(t*30) for _,t in T[n]])): p,m,sd=pal(f); o.append((n,l,t,f,p,m,sd))
    return o
with ThreadPoolExecutor(4) as ex: R=[x for r in ex.map(one,T) for x in r]
C=[];J=[]
for n,l,t,f,p,m,sd in R:
    im=cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA); bar=np.zeros((96,216,3),np.uint8); x=0
    for c,s in p: w=int(round(s*216)); bar[34:96,x:x+w]=c; x+=w
    bar[34:96,x:]=p[-1][0]; cv2.putText(bar,n,(4,13),0,.42,(0,255,255),1); cv2.putText(bar,f'{l} L{m:.0f}',(4,28),0,.4,(255,255,255),1); C.append(np.vstack([im,bar]))
    J.append(dict(video=n,set=l,time_s=t,mean_light=round(m,1),contrast=round(sd,1),colours=[dict(hex='#%02x%02x%02x'%(int(c[2]),int(c[1]),int(c[0])),share_pct=round(100*float(s))) for c,s in p]))
while len(C)%10: C.append(np.zeros_like(C[0]))
cv2.imwrite(D+'backgrounds_colour_board.jpg',np.vstack([np.hstack(C[i:i+10]) for i in range(0,len(C),10)]),[1,85]); json.dump(J,open(D+'backgrounds.json','w'),indent=1); print(len(J),'sets')

import sys; sys.path.insert(0,'/tmp/claude-0/s/543218172822/scratchpad/new7'); from grab import *
import numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/home/user/Ricks-CC/analysis/new_videos_2/'
T=dict(gold=[('neighbour',9),('quiet man',26),('burglars',36.4)],thief=[('Ray',14),('thief',21.3),('guard',19.3)],rust=[('neighbour',11.5),('quiet man',56),('Santa',30.2),('reindeer driver',40.2),('camel',50.8)],wifi=[('quiet man',.3),('neighbour',50.6),('granny',20),('woman',5.2)],
 sheriff=[('farmer',10),('sheriff',30.6),('judge',31.6),('old clerk',54)],chopsticks=[('cook',15.6),('minister',8.7),('emperor',29.5)],bridge=[('girl',59),('mayor',16.9),('champion',49.6),('baker',11)])
def one(n): return [(n,l,f) for (l,_),f in zip(T[n],frames(n,sorted(int(t*30) for _,t in T[n])) if False else [frames(n,[int(t*30)])[0] for _,t in T[n]])]
with ThreadPoolExecutor(4) as ex: R=[x for r in ex.map(one,T) for x in r]
C=[]
for n,l,f in R:
    f=cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA); f=np.vstack([np.zeros((22,216,3),np.uint8),f]); cv2.putText(f,f'{n}: {l}',(4,15),0,.42,(0,255,255),1); C.append(f)
while len(C)%9: C.append(np.zeros_like(C[0]))
cv2.imwrite(D+'characters_board.jpg',np.vstack([np.hstack(C[i:i+9]) for i in range(0,len(C),9)]),[1,86]); print(len(R))

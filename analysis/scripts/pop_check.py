# things that appear/vanish in one frame: local block change much bigger than in the frames around it
import sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D=sys.argv[1].rstrip('/')+'/'   # folder with the full-size frames
for T,a,b in(('H',1146,1335),('I',1318,1512),('L',1496,1552),('J',1538,1691),('K',1675,1927)):
    rd=lambda f:cv2.resize(cv2.imread(D+'%s%04d.png'%(T,f)),(360,640),interpolation=cv2.INTER_AREA).astype(np.float32)
    with ThreadPoolExecutor(4) as ex: I=list(ex.map(rd,range(a,b)))
    c=np.array([cv2.resize(np.abs(I[i]-I[i-1]).mean(2),(18,32),interpolation=cv2.INTER_AREA) for i in range(1,len(I))]); hits=[]
    for i in range(2,len(c)-2):
        o=np.max([c[i-2],c[i-1],c[i+1],c[i+2]],0); e=c[i]-1.5*o; y,x=np.unravel_index(e.argmax(),e.shape)
        if e[y,x]>12: hits.append((round(float(e[y,x])),a+1+i,'x%d y%d'%(x*20,y*20)))
    print(T,sorted(hits,reverse=True)[:14])

import cv2,numpy as np,glob,sys
from concurrent.futures import ProcessPoolExecutor
U='/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'
R=dict(instinct='089c80d1',oil='12f3ec2f',rail='203b0ec0',window='215bc651',pink='2787ed52',grave='3d7c5dfc',job='72a5b58a',coaster='87b20a34',cash='8c047806',brain='a0dd907c',burglar='af379a47',draw='0f4d5a4b',cart='3120503e',sheriff='7d416d73')
O=dict(wifihouse='1f8069f9',shield='1fd1661e',engineer='2baa4ee4',mayor='3b9c5a16',train='8ba3ee9b',rust='af0f12d9',ferrari='b490ffff',thief='c773a0ac',chop='d37021f7',random='dc1c5a3c',bridge='f2e39c95',gold='fae7740b')
def go(a):
    k,p=a; c=cv2.VideoCapture(glob.glob(U+p+'*')[0]); n=int(c.get(7)); I=[]
    for i in range(12):
        c.set(1,int(n*(i+.45)/12)); ok,f=c.read()
        if ok: cv2.imwrite(f'{k}_{i:02d}.png',f); I.append(cv2.resize(f,(330,586)))
    cv2.imwrite(f's_{k}.jpg',np.vstack([np.hstack(I[:6]),np.hstack(I[6:12])])); return k,n,c.get(5),f.shape
if __name__=='__main__':
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(go,[('R_'+k,v) for k,v in R.items()]+[('O_'+k,v) for k,v in O.items()]): print(r)

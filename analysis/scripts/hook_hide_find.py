import cv2, numpy as np, sys, os
from multiprocessing import Pool
S='/tmp/claude-0/s/543218172822/scratchpad/'; D=S+'pen_full8/'; O=S+'badge/'; os.makedirs(O,exist_ok=True)
def gold(a):
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); return ((h[...,0]>14)&(h[...,0]<30)&(h[...,1]>110)&(h[...,2]>105)).astype(np.uint8)
def rims(f):
    a=cv2.imread(f'{D}F{f:04d}.png'); g=gold(a); n,l,st,c=cv2.connectedComponentsWithStats(g)
    out=[]
    for x,y,w,h,ar in st[1:]:
        # pocket below the rim is teal, a gold button under its middle
        if 25<w<150 and h<w*.34 and 420<y<1050 and x<520:
            by=g[y+int(w*.25):y+int(w*.62), x+int(w*.38):x+int(w*.66)]; tl=a[min(1279,y+int(w*.75)),min(719,x+w//2)].astype(int)
            if by.size and by.mean()>.10 and tl[0]>tl[2]+25: out.append((int(x),int(y),int(w),int(h)))
    return f,out
if __name__=='__main__':
    with Pool(4) as p: r=p.map(rims,range(1026,1212))
    for f,o in r: print(f,o,end='; ' if f%4 else '\n')

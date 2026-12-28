import sys, cv2, numpy as np
path, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(path); G=[]; Hs=[]
W,H=90,160
mask=np.ones((H,W),np.uint8); mask[int(H*.6):int(H*.8)]=0
while True:
    ok,f=cap.read()
    if not ok: break
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA)
    G.append(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY))
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1,2],mask,[16,8,8],[0,180,0,256,0,256]); Hs.append(cv2.normalize(h,h).flatten())
np.savez_compressed(out,g=np.array(G),h=np.array(Hs,np.float32))

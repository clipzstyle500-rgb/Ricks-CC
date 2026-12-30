#!/usr/bin/env python3
"""Sheet of chosen frames with their names, for looking by eye.
python analysis/scripts/contact_sheet.py FRAMES_DIR OUT.png COLUMNS WIDTH K1700 K1710 ..."""
import sys,cv2,numpy as np
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);t=[]
for f in sys.argv[5:]:
    i=cv2.imread('%s/%s.png'%(d,f));i=cv2.resize(i,(w,w*16//9),interpolation=cv2.INTER_AREA) if i is not None else np.zeros((w*16//9,w,3),np.uint8);cv2.putText(i,f,(8,26),0,.8,(0,0,255),2);t.append(i)
while len(t)%cols:t.append(np.zeros_like(t[0]))
cv2.imwrite(out,np.vstack([np.hstack(t[i:i+cols]) for i in range(0,len(t),cols)]))

import cv2,numpy as np
im=cv2.imread('../p.jpg');S=1.152;H,W=im.shape[:2]
def poly(pts,ox,oy=240,blur=1.2):
    m=np.zeros((H,W),np.uint8);p=(np.array(pts,float)+[ox,oy])*S
    cv2.fillPoly(m,[np.round(p*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),blur).astype(float)/255
def save(n,a,img=im):
    ys,xs=np.where(a>.02);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    o=np.dstack([img,(a*255).astype(np.uint8)])[y0:y1,x0:x1];cv2.imwrite(n,o);print(n,o.shape,(x0/S,y0/S));return o
tube=[(33,40),(37,33),(50,30),(130,29),(210,30),(224,33),(228,42),(233,634),(236,640),(241,1515),(236,1524),(215,1530),(143,1533),(70,1530),(50,1525),(45,1515),(37,640),(35,634)]
save('tube.png',poly(tube,430))
R=660-280
cap=[(424,858),(432,856),(520,872),(600,892),(627,905),(626,915),(470,1518),(462,1526),(430,1528),(340,1508),(300,1494),(295,1484)]
stem=[(643,349),(650,344),(668,343),(682,346),(686,352),(551,884),(500,874)]
ball=np.zeros((H,W),np.uint8);cv2.ellipse(ball,(int((764+R)*S),int((65+240)*S)),(int(32*S),int(33*S)),0,0,360,255,-1,cv2.LINE_AA)
ball=cv2.GaussianBlur(ball,(0,0),1.2)/255.
br=poly([(738,72),(776,92),(757,150),(727,215),(714,280),(703,350),(633,346),(632,290),(650,255),(664,215),(676,170),(700,118)],R,blur=3)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float)
bg=cv2.GaussianBlur(g,(0,0),45)
al=np.clip((g-172)/45,0,1)
core=np.zeros((H,W),np.uint8);c=np.array([(750,90),(722,135),(700,185),(686,240),(676,290),(667,345)],float)
cv2.polylines(core,[np.round((c+[R,240])*S).astype(np.int32)],False,255,10,cv2.LINE_AA)
al=np.maximum(al,cv2.GaussianBlur(core,(0,0),2)/255.)*br
a=np.clip(np.maximum.reduce([poly(cap,R),poly(stem,R),ball,al]),0,1)
img=im.copy();b=(al>0.02)&(poly(stem,R)<.1)&(ball<.1)
img[b]=np.clip(img[b].astype(float)*1.08+8,0,255)
save('wand.png',a,img)
# applicator only, no cap
a2=np.clip(np.maximum.reduce([poly(stem,R),ball,al]),0,1);save('app.png',a2,img)
def comp(n,c):
    i=cv2.imread(n,-1).astype(float);A=i[...,3:]/255;return i[...,:3]*A+np.array(c)*(1-A)
A=[comp('tube.png',(200,120,30)),comp('wand.png',(200,60,140)),comp('app.png',(60,140,240))]
h=max(x.shape[0] for x in A);A=[cv2.copyMakeBorder(x,0,h-x.shape[0],0,20,cv2.BORDER_CONSTANT) for x in A];cv2.imwrite('chk.png',np.hstack(A))

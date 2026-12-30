#!/usr/bin/env python3
"""Old / new background pictures side by side, with a light vignette on the new one: python wifi_real_cmp.py OLD_DIR NEW_DIR"""
import cv2,numpy as np,sys,os
O,N=sys.argv[1:3];D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/wifi_road/')
def grade(i):
    h,w=i.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); r=np.hypot((x-w/2)/(w*.62),(y-h/2)/(h*.62)); return (i*(1-.20*np.clip(r-.55,0,1)**1.4)[...,None]).clip(0,255).astype(np.uint8)
for k,(n,m) in enumerate((('A0030','1_paint'),('B0360','2_house')),1):
    a=cv2.resize(cv2.imread(f'{O}/{n}.png'),(1080,1920),interpolation=cv2.INTER_CUBIC); b=grade(cv2.imread(f'{N}/{n}.png')); assert b.shape==(1920,1080,3)
    cv2.imwrite(D+f'background_new_{m}.png',b); c=np.hstack([a,np.full((1920,24,3),255,np.uint8),b])
    for t,x in (('OLD',30),('NEW',1134)): cv2.putText(c,t,(x,90),0,2.6,(0,0,0),18,cv2.LINE_AA); cv2.putText(c,t,(x,90),0,2.6,(255,255,255),6,cv2.LINE_AA)
    cv2.imwrite(D+f'background_old_new_{k}.jpg',c,[1,90])

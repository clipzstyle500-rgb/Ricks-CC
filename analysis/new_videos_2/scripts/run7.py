import sys,json,os,re,glob
sys.path.insert(0,'/home/user/Ricks-CC/analysis/tool')
import cv2,numpy as np; cv2.setNumThreads(1)
import ricks_scorecard as K
n,p,title=sys.argv[1:4]; O='/tmp/claude-0/s/543218172822/scratchpad/new7/'
f=glob.glob('/root/.claude/uploads/3b28658a-c803-59e7-a1c2-4a7a9600865b/'+p+'*')[0]
keep={}
rf,ed,au=K.read_frames,K.edit,K.audio
def rf2(path): r=rf(path); keep['R']=r[3]; keep['L']=r[5]; return r
def ed2(*a): r=ed(*a); keep['E']=r; return r
def au2(*a): r=au(*a); keep['W']=r[1]; return r
K.read_frames,K.edit,K.audio=rf2,ed2,au2
M,text=K.metrics(f,title)
E=dict(keep['E']); E['shots']=[float(x) for x in E['shots']]; E['bounds']=[float(x) for x in E['bounds']]
c=lambda o: float(o)
json.dump(dict(name=n,title=title,file=f,metrics=M,edit=E,words=keep['W'],text=text,rows=keep['R'],L=[float(x) for x in keep['L']]),open(O+n+'.json','w'),default=c)
print(n,'done',len(E['shots']),'shots',len(keep['W']),'words')

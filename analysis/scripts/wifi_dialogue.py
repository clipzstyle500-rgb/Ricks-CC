"""Full voice of the Wi-Fi road video: approved narrator take (only cut, never processed) + rich man 1 + driver, with new word times."""
import json,os,re,numpy as np,librosa,soundfile as sf,subprocess
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/voice/'); SR=44100; H=220; L=lambda f: librosa.load(f,sr=SR)[0]
N=L(O+'wifi_road_fast.mp3'); W=json.load(open(O+'wifi_road_fast_words.json')); R1=L(O+'characters/rich1_proud.mp3')
def valley(y,a,b): e=np.array([np.sqrt((y[i:i+4*H]**2).mean()) for i in range(int(a*SR),int(b*SR),H)]); return a+(int(np.argmin(e))*H+2*H)/SR
def trim(y): i=np.where(np.abs(y)>.012)[0]; y=y[max(0,i[0]-600):i[-1]+1800].copy(); y[:200]*=np.linspace(0,1,200); y[-1200:]*=np.linspace(1,0,1200); return y
rms=lambda y: np.sqrt((y[np.abs(y)>.02]**2).mean()); T=rms(N)
def nar(a,b): y=N[int(a*SR):int(b*SR)].copy(); y[:220]*=np.linspace(0,1,220); y[-220:]*=np.linspace(1,0,220); return y
va,vb=valley(R1,2.6,3.0),valley(R1,5.0,5.36); r1,r2,r3=trim(R1[:int(va*SR)]),trim(R1[int(va*SR):int(vb*SR)]),trim(R1[int(vb*SR):]); d=trim(L(O+'characters/driver_a.mp3')); r1,r2,r3,d=r1*T/rms(r1),r2*T/rms(r2),r3*T/rms(r3)*.95,d*T/rms(d)
c=[valley(N,12.45,12.85),valley(N,14.25,14.55),valley(N,15.75,16.14),valley(N,16.55,16.97),valley(N,28.1,28.5),valley(N,30.2,30.5),valley(N,59.9,60.38),valley(N,61.98,62.42)]
Q=[('n',0,c[0]),('g',.05),('RICH',r1,"Real drivers don't slow down!"),('g',.10),('n',c[1],c[2]),('g',.03),('DRIVER',d,'Free Wi-Fi?!'),('g',.05),('n',c[3],c[4]),('g',.05),('RICH',r2,"Real drivers don't slow down!"),('g',.12),('n',c[5],c[6]),('g',.05),('RICH',r3,'Real drivers slow down for turtles.'),('g',.12),('n',c[7],len(N)/SR)]
out=[];t=0.;words=[]
for q in Q:
    if q[0]=='g': y=np.zeros(int(q[1]*SR))
    elif q[0]=='n': y=nar(q[1],q[2]); words+=[dict(w=w[0],s=round(w[1]-q[1]+t,2),e=round(w[2]-q[1]+t,2),who='narrator') for w in W if q[1]-.06<=(w[1]+w[2])/2<q[2]]
    else:
        y=q[1]; ws=q[2].split(); n=np.array([len(x) for x in ws],float); a=t+(len(y)/SR)*(.02); k=np.cumsum(np.r_[0,n/n.sum()])*(len(y)/SR*.95); words+=[dict(w=x,s=round(a+k[i],2),e=round(a+k[i+1],2),who=q[0].lower()) for i,x in enumerate(ws)]; print(q[0],'%.2f-%.2f'%(t,t+len(y)/SR),q[2])
    out.append(y); t+=len(y)/SR
y=np.concatenate(out); sf.write('/tmp/wd.wav',np.clip(y,-1,1),SR); subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-i','/tmp/wd.wav','-b:a','192k',O+'wifi_road_dialogue.mp3']); os.remove('/tmp/wd.wav'); json.dump(words,open(O+'wifi_road_dialogue_words.json','w')); print('total %.2f'%t,len(words),'words')
line=[]
for i,w in enumerate(words):
    line.append(w)
    if re.search(r'[.!?]$',w['w']) or i==len(words)-1: print('%6.2f-%6.2f %-8s %s'%(line[0]['s'],line[-1]['e'],line[0]['who'],' '.join(x['w'] for x in line))); line=[]

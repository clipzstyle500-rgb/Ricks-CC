"""Full voice of the zebra-cows video: one narrator take (tempo x1.24 and cuts only) + lady 1 (tempo x1.10), with word times.
usage: python zebra_dialogue.py RAW_WORDS.json   ([[word,start,end],...] of voice/zebra_cows_raw.mp3)"""
import sys,os,re,json,subprocess,tempfile,numpy as np,soundfile as sf
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/voice/'); SR=44100; T=1.24; TL=1.10; D=tempfile.mkdtemp()
def load(f,t): subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',V+f,'-af',f'atempo={t}','-ar',str(SR),'-ac','1',D+'/a.wav'],check=True); return sf.read(D+'/a.wav')[0]
N=load('zebra_cows_raw.mp3',T); Y=load('characters/zebra_lady1.mp3',TL); W=[(w,a/T,b/T) for w,a,b in json.load(open(sys.argv[1]))]
def valley(a,b):                                                          # quietest 20 ms between two words
    h=int(.005*SR); e=[np.sqrt((N[i:i+4*h]**2).mean()) for i in range(int(a*SR),int(b*SR),h)]; return a+(int(np.argmin(e))*h+2*h)/SR
def cut(y,a,b): y=y[int(a*SR):int(b*SR)].copy(); f=300; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y
rms=lambda y: np.sqrt((y[np.abs(y)>.02]**2).mean())
def after(word):
    i=next(i for i,w in enumerate(W) if re.sub(r'\W','',w[0].lower())==word); return valley(W[i][2]-.12,W[i+1][1]+.12)
c1,c2=after('milk'),after('bathtub'); L=[cut(Y,a/TL,b/TL) for a,b in ((.03,2.68),(3.82,5.24),(5.8,8.0))]; L=[x*rms(N)/rms(x)*g for x,g in zip(L,(1,.8,1))]
Q=[('n',0,c1),('g',.05),('l',L[0],'Nice zebras!'),('g',.08),('n',c1,c2),('g',.06),('l',L[1],'Nice zebras.'),('g',.05),('n',c2,len(N)/SR),('g',.08),('l',L[2],'Nice... zebra.'),('g',.25)]
out=[];t=0.;words=[]
for q in Q:
    if q[0]=='g': y=np.zeros(int(q[1]*SR))
    elif q[0]=='n': y=cut(N,q[1],q[2]); words+=[dict(w=w,s=round(a-q[1]+t,2),e=round(b-q[1]+t,2),who='narrator') for w,a,b in W if q[1]<=(a+b)/2<q[2]]
    else: y=q[1]; print('lady %.2f-%.2f'%(t,t+len(y)/SR),q[2]); words.append(dict(w=q[2],s=round(t,2),e=round(t+len(y)/SR,2),who='lady'))
    out.append(y); t+=len(y)/SR
z=np.concatenate(out); sf.write(D+'/z.wav',z*min(1,.95/np.abs(z).max()),SR)
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',D+'/z.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-b:a','192k',V+'zebra_cows_dialogue.mp3'],check=True)
json.dump(words,open(V+'zebra_cows_dialogue_words.json','w')); print('total %.2f'%t,'cuts',round(c1,2),round(c2,2))

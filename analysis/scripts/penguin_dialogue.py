"""Full voice of the penguin video: one narrator take (tempo x1.24 and cuts only) + Commander 3 (tempo x1.10), with word times.
usage: python penguin_dialogue.py RAW_WORDS.json   ([[word,start,end],...] of voice/penguin_general_raw.mp3)"""
import sys,os,re,json,subprocess,tempfile,numpy as np,soundfile as sf
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/voice/'); SR=44100; T=1.24; TC=1.10; D=tempfile.mkdtemp()
def load(f,t): subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',V+f,'-af',f'atempo={t}','-ar',str(SR),'-ac','1',D+'/a.wav'],check=True); return sf.read(D+'/a.wav')[0]
N=load('penguin_general_raw.mp3',T); Y=load('characters/commander3.mp3',TC); W=[(w,a/T,b/T) for w,a,b in json.load(open(sys.argv[1]))]
def valley(a,b):                                                          # quietest 20 ms between two words
    h=int(.005*SR); e=[np.sqrt((N[i:i+4*h]**2).mean()) for i in range(int(a*SR),int(b*SR),h)]; return a+(int(np.argmin(e))*h+2*h)/SR
def cut(y,a,b): y=y[int(a*SR):int(b*SR)].copy(); f=300; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y
rms=lambda y: np.sqrt((y[np.abs(y)>.02]**2).mean())
def after(a,b):                                                           # cut between two neighbouring words
    c=lambda s: re.sub(r'\W','',s.lower()); i=next(i for i in range(len(W)-1) if c(W[i][0])==a and c(W[i+1][0])==b); return valley(W[i][2]-.08,W[i+1][1]+.12)
c=[0,after('day','it'),after('general','our'),after('anyone','finally'),len(N)/SR]
L=[cut(Y,a/TC,b/TC) for a,b in ((.05,1.0),(2.29,3.45),(4.4,5.45))]; L=[x*rms(N)*1.12/rms(x) for x in L]
Q=[]
for i in range(4):
    Q.append(('n',c[i],c[i+1]))
    if i<3: Q+=[('g',.04),('c',L[i]),('g',.16)]
Q.append(('g',.25)); out=[];t=0.;words=[]
for q in Q:
    if q[0]=='g': y=np.zeros(int(q[1]*SR))
    elif q[0]=='n': y=cut(N,q[1],q[2]); words+=[dict(w=w,s=round(a-q[1]+t,2),e=round(b-q[1]+t,2),who='narrator') for w,a,b in W if q[1]<=(a+b)/2<q[2]]
    else: y=q[1]; print('commander %.2f-%.2f'%(t,t+len(y)/SR)); words.append(dict(w='Promoted!',s=round(t,2),e=round(t+len(y)/SR,2),who='commander'))
    out.append(y); t+=len(y)/SR
z=np.concatenate(out); sf.write(D+'/z.wav',z*min(1,.95/np.abs(z).max()),SR)
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',D+'/z.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-b:a','192k',V+'penguin_general_dialogue.mp3'],check=True)
json.dump(words,open(V+'penguin_general_dialogue_words.json','w')); print('total %.2f'%t,'cuts',[round(x,2) for x in c])

"""Voice test of the zebra-cows script: one narrator take (cut + tempo only, no pitch change) with 3 lady voices.
usage: python zebra_voice_test.py FOLDER_WITH_RAW_TAKES   (n9.mp3 narrator, l1/l2/l3.mp3 lady)
T = narrator tempo (first test 1.12, user asked a little faster: 1.24), TL = lady tempo"""
import sys,os,subprocess,numpy as np,librosa,soundfile as sf
D=sys.argv[1]; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/voice/check/'); SR=44100; T=1.24; TL=1.10
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',D+'/n9.mp3','-af',f'atempo={T}','-ar',str(SR),'-ac','1',D+'/nf.wav'],check=True)
N=sf.read(D+'/nf.wav')[0]; rms=lambda y: np.sqrt((y[np.abs(y)>.02]**2).mean())
def cut(y,a,b): y=y[int(a*SR):int(b*SR)].copy(); f=300; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y
n=[cut(N,a/T,b/T) for a,b in ((0,10.2),(10.34,12.42),(12.6,13.95))]; g=lambda s: np.zeros(int(s*SR))
L={'1_spoiled':('l1',(.03,2.68),(5.8,8.0)),'2_posh':('l2',(0,2.88),(5.34,7.38)),'3_sassy':('l3',(0,2.72),(5.69,7.74))}
for k,(f,a,b) in L.items():
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',f'{D}/{f}.mp3','-af',f'atempo={TL}','-ar',str(SR),'-ac','1',D+'/lf.wav'],check=True)
    y=sf.read(D+'/lf.wav')[0]; v=[cut(y,q[0]/TL,q[1]/TL) for q in (a,b)]; v=[x*rms(N)/rms(x) for x in v]
    z=np.concatenate([n[0],g(.05),v[0],g(.1),n[1],g(.28),n[2],g(.12),v[1],g(.2)]); w=D+'/z.wav'; sf.write(w,z*min(1,.95/np.abs(z).max()),SR)
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',w,'-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-b:a','192k',O+f'zebra_fast_lady{k}.mp3'],check=True); print(k,round(len(z)/SR,1),'s peak',round(float(np.abs(z).max()),2))

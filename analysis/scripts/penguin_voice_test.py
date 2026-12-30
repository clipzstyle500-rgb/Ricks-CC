"""Voice test of the penguin script: one narrator take (cut + tempo only, no pitch change) with 3 Commander voices.
usage: python penguin_voice_test.py FOLDER_WITH_RAW_TAKES   (n1.mp3 narrator, c1a/c2b/c3b.mp3 Commander)"""
import sys,os,subprocess,numpy as np,soundfile as sf
D=sys.argv[1]; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rio_clips/voice/check/'); SR=44100; T=1.24; TC=1.10
def load(f,t):
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',f'{D}/{f}.mp3','-af',f'atempo={t}','-ar',str(SR),'-ac','1',D+'/tmp_f.wav'],check=True); return sf.read(D+'/tmp_f.wav')[0]
rms=lambda y: np.sqrt((y[np.abs(y)>.02]**2).mean())
def cut(y,a,b): y=y[int(a*SR):int(b*SR)].copy(); f=300; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y
g=lambda s: np.zeros(int(s*SR)); N=load('n1',T)
n=[cut(N,a/T,b/T) for a,b in ((0,5.62),(5.82,16.95),(17.1,22.64))]
C={'1_tough_sergeant':('c1a',(.06,.95),(4.65,5.7)),'2_posh_british':('c2b',(.19,1.1),(4.97,5.95)),'3_theatre_big':('c3b',(.05,1.0),(4.4,5.45))}
for k,(f,a,b) in C.items():
    y=load(f,TC); v=[cut(y,q[0]/TC,q[1]/TC) for q in (a,b)]; v=[x*rms(N)*1.12/rms(x) for x in v]   # a shout sits 1 dB over the narrator
    z=np.concatenate([n[0],g(.05),v[0],g(.18),n[1],g(.12),v[1],g(.18),n[2],g(.2)]); w=D+'/z.wav'; sf.write(w,z*min(1,.95/np.abs(z).max()),SR)
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',w,'-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar',str(SR),'-b:a','192k',O+f'penguin_commander{k}.mp3'],check=True); print(k,round(len(z)/SR,1),'s')

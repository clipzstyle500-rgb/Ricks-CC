# Original slowed-phonk style beat + sound effects, synced to the shot list in scene.js
import numpy as np, wave
SR=44100;B=60/129.2;N=int(28*B*SR)+1;mus=np.zeros(N);fx=np.zeros(N);rg=np.random.default_rng(3)
def add(buf,s,b,g=1.):
    i=int(b*B*SR);s=s[:max(0,N-i)];buf[i:i+len(s)]+=s*g
T=lambda d:np.arange(int(d*SR))/SR
def filt(n,lo,hi):
    F=np.fft.rfft(n);f=np.fft.rfftfreq(len(n),1/SR);F*=(f>lo)&(f<hi);return np.fft.irfft(F,len(n))
def kick():t=T(.32);return np.tanh(3*np.sin(2*np.pi*(46*t+110*.035*(1-np.exp(-t/.035))))*np.exp(-t*9))
def b808(m,d):t=T(d);f=440*2**((m-69)/12);return np.tanh(3.2*np.sin(2*np.pi*f*t+.6*np.exp(-t*20)))*np.exp(-t*1.6)*np.minimum(1,(d-t)/.02)
def bell(m,d=.34):
    t=T(d);f=440*2**((m-69)/12);s=sum(np.sign(np.sin(2*np.pi*f*k*t))*a for k,a in((1,.6),(1.504,.5)));return filt(np.tanh(1.5*s)*np.exp(-t*11),300,6500)
def clap():t=T(.2);e=sum(np.exp(-np.clip(t-d,0,9)*a)*(t>=d) for d,a in((0,120),(.011,120),(.022,22)));return filt(rg.normal(size=len(t))*e,900,7000)
def hat(d=.05):t=T(d);return filt(rg.normal(size=len(t))*np.exp(-t*70),6500,16000)
def whoosh(d=.4):t=T(d);return filt(rg.normal(size=len(t)),500,7000)*np.sin(np.pi*(t/d))**3
def boom():t=T(1.3);return np.tanh(2.5*np.sin(2*np.pi*(38*t+5*(1-np.exp(-t/.06))))*np.exp(-t*3))+.25*filt(rg.normal(size=len(t)),100,2500)*np.exp(-t*9)
def riser(d):t=T(d);k=t/d;return (.35*np.sin(2*np.pi*np.cumsum(300+1500*k**2)/SR)+.5*filt(rg.normal(size=len(t)),1500,9000))*k**2
def tick(f=1900):t=T(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*80)
def ding(f):t=T(.9);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*5)
root=[29,29,32,27];mel=[65,None,65,68,None,65,63,None,60,None,63,65,None,68,70,68]
for b in range(28):
    if 22<=b<23.5: continue   # silence before the final rep
    r=root[(b//4)%4];add(mus,kick(),b,.9)
    add(mus,b808(r+12,B*.72),b,.42);add(mus,b808(r+12,B*.3),b+.75,.34)
    if b%2:add(mus,clap(),b,.75)
    if b%4==3:add(mus,kick(),b+.5,.7)
    for h in range(4):add(mus,hat(),b+h/4,.34 if h%2 else .2)
    for h in range(2):
        m=mel[(b*2+h)%16]
        if m:add(mus,bell(m),b+h/2,.24)
for c in(4,7,9,12,13,16,17.5,18.5,19.5,20.5,21.5,25.5):add(fx,whoosh(),c-.43,.6)
add(fx,boom(),0,.55);add(fx,boom(),7,.6);add(fx,boom(),23.5,1.15);add(fx,riser(B*1.9),21.6,.6)
add(fx,whoosh(B*1.9),23.6,.5)                                        # camera flying round him
t=T(B*2.4);add(fx,np.sin(2*np.pi*(700*t+700*t**2))*np.exp(-t*3)*.5+np.sin(2*np.pi*88*t)*.25*np.exp(-t),9,.35)  # x-ray scan
t=T(.3);add(fx,filt(rg.normal(size=len(t))*np.exp(-t*12)*(rg.random(len(t))>.6),400,5000),12.05,1.)         # fibre tear
def bonk(f):t=T(.16);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.3*t)+.3*rg.normal(size=len(t)))*np.exp(-t*32)
for k,(b,f) in enumerate(((14.15,210),(14.25,240),(14.9,260),(15.0,290))):add(fx,bonk(f),b,.55 if k<2 else .25)  # bottles land
for p in np.arange(.55,1.35,.42):t=T(.22);add(fx,filt(rg.normal(size=len(t))*np.sin(np.pi*t/.22)**2,500,2600),13+p/B,.3)  # panting
for b in(16.35,16.63):t=T(.1);add(fx,filt(rg.normal(size=len(t))*np.sin(np.pi*t/.1),2000,8000),b,.5)           # marker strokes
for i,f in enumerate((1047,1319,1568)):add(fx,ding(f),20.5+i*.16,.14)
for b in np.arange(4.2,9,.5):add(fx,tick(),b,.16)
for f in(784,1175,1568):add(fx,ding(f),23.52,.16)
for i,f in enumerate((523,659,784,1047)):add(fx,ding(f),26.3+i*.12,.15)                                        # flex
duck=np.ones(N)
for b in(7,23.5):
    i=int(b*B*SR);k=np.arange(min(N-i,int(.35*SR)));duck[i:i+len(k)]=.45+.55*k/len(k)
m=np.tanh((mus*duck*.62+fx*.7)*1.15);f=int(.25*SR);m[-f:]*=np.linspace(1,0,f);m*=.89/abs(m).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()

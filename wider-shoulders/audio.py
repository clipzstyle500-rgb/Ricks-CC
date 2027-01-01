# Sound effects only: no music, no transition sounds. All synthesised here; times are beats of the shot list in scene.js.
import numpy as np, wave
SR=44100;B=60/129.2;N=int(44*B*SR)+1;fx=np.zeros(N);rg=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
def add(s,b,g=1.,sec=0.):
    i=int((b*B+sec)*SR);s=s[:max(0,N-i)];fx[i:i+len(s)]+=s*g
def filt(n,lo,hi):
    F=np.fft.rfft(n);f=np.fft.rfftfreq(len(n),1/SR);F*=1/(1+(lo/np.maximum(f,1))**6)*1/(1+(f/hi)**6);return np.fft.irfft(F,len(n))
noise=lambda d:rg.normal(size=int(d*SR))
def ding(n=0):                                            # one per rep, a step higher each time
    t=T(.42);f=1568*(1.05+.05*n);return (np.sin(2*np.pi*f*t)+.38*np.sin(2*np.pi*1.5*f*t))*np.minimum(1,t/.008)*np.exp(-(t/.17)**2)
def chime(root=1046.5,gap=.08,hold=.55):                  # do-mi-so-do
    o=np.zeros(int((gap*3+hold*2.2)*SR))
    for i,k in enumerate((1,1.26,1.498,2)):
        t=T(hold*2);s=np.sin(2*np.pi*root*k*t)*np.minimum(1,t/.006)*np.exp(-(t/hold)**2);a=int(i*gap*SR);o[a:a+len(s)]+=s*.5
    return o
def groan(d=.65,top=430,amp=1.):                          # wobbling strain that climbs
    t=T(d);u=t/d;f=150+(70+(top-220)*u)*(.5-.5*np.cos(2*np.pi*7.2*t));p=2*np.pi*np.cumsum(f)/SR
    return (np.sin(p)+.28*np.sin(2*p)+.12*np.sin(3*p))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.06)*(.55+.45*u)*amp
def boing(a,b,d=.24):                                     # cartoon wobble up and down
    t=T(d);f=a+(b-a)*np.sin(np.pi*t/d);p=2*np.pi*np.cumsum(f)/SR;return (np.sin(p)+.2*np.sin(2*p))*np.sin(np.pi*t/d)**.5
def hit():                                                # soft punch at the top of a big rep
    t=T(.5);return np.tanh(2.4*np.sin(2*np.pi*(44*t+3.6*(1-np.exp(-t/.035))))*np.exp(-t*9))+.5*filt(noise(.5),900,2600)*np.exp(-t*26)
def sizzle(d):
    t=T(d);n=filt(noise(d),1100,10500);k=np.interp(t,np.arange(0,d+.03,.03),.65+.35*rg.random(len(np.arange(0,d+.03,.03))));return n*k*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.12)
def crackle(d):                                           # fibres ripping
    o=.18*filt(noise(d),900,9000);i=0
    while i<len(o)-2000:
        L=int(rg.uniform(.004,.016)*SR);o[i:i+L]+=filt(rg.normal(size=L),700,9500)*np.exp(-np.arange(L)/L*4)*rg.uniform(.5,1.4);i+=int(rg.uniform(.012,.042)*SR)
    t=T(d)[:len(o)];return (o+.35*np.sin(2*np.pi*(150*t-22*t*t)))*np.minimum(1,(d-t)/.08)
def breath(d,lo=450,hi=2300):
    t=T(d);return filt(noise(d),lo,hi)*np.sin(np.pi*np.minimum(1,t/d))**.8
def glide(a,b,d):
    t=T(d);p=2*np.pi*np.cumsum(a+(b-a)*t/d)/SR;return (np.sin(p)+.35*np.sin(1.5*p))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.1)
def pop(f=950):t=T(.05);return np.sin(2*np.pi*(f*t+1200*t*t))*np.exp(-t*70)
def stroke(d=.12):return filt(noise(d),1800,10000)*np.sin(np.pi*T(d)/d)**.6*(.6+.4*np.sign(np.sin(2*np.pi*70*T(d))))
def bonk(f):t=T(.18);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.3*t))*np.exp(-t*30)+.25*filt(noise(.18),500,5000)*np.exp(-t*60)
def zap(d=.09):t=T(d);return filt(np.sign(np.sin(2*np.pi*110*t))*noise(d),1500,9000)*np.exp(-t*22)
# 1 hook: rep tops at beats .3 and 1.8
add(hit(),.45,.75);add(ding(0),.5,.34);add(groan(.55),1.0,.30);add(ding(1),1.9,.34)
# 2 reps: tops at 3+1.5*(.42-.06)
for k in(0,1):add(groan(.52,430+60*k),3.05+1.5*k,.32);add(ding(2+k),3.58+1.5*k,.34)
# 3 burn
add(sizzle(B*2.45),6,.34);add(groan(1.0,540),6.1,.30);add(ding(4),6.6,.30)
# 4 x-ray: label pops, low hum pulse
t=T(B*2.4);add(np.sin(2*np.pi*88*t)*(.6+.4*np.sin(13*t))*np.minimum(1,t/.1)*np.minimum(1,(B*2.4-t)/.15),8.5,.20);add(pop(),8.5,.5,.32);add(ding(0),9.45,.30)
# 5-6 muscle then tears
add(groan(.6,500),11.05,.26);add(ding(1),11.9,.28);add(crackle(B*1.2),12.52,.70)
# 7 last one
add(groan(1.0,484),13.8,.36);add(groan(.95,560),13.8,.0);add(filt(noise(B*2.1),300,1800)*np.linspace(.1,1,int(B*2.1*SR)),13.85,.10)
# 8 done
add(hit(),16,.95);add(ding(2),16,.28);add(chime(),16,.50)
# 9 collapse: bottles land, panting
for s,f,g in((.53,215,.6),(.57,250,.5),(.86,270,.28),(.90,300,.24)):add(bonk(f),17.75,g,s)
add(boing(420,130,.3),17.75,.24)
for k in range(2):add(breath(.20),17.75,.42,.50+k*.515-.13);add(breath(.18,350,1500),17.75,.30,.50+k*.515+.13)
# 10 marker
add(stroke(),20.5,.42,.16);add(stroke(),20.5,.46,.30);add(ding(0),20.5,.24,.44)
# 11 noodle arms: comic wobbles with the swing + tingles
for k,(a,b) in enumerate(((180,530),(300,1330),(180,610),(300,1500),(160,680))):add(boing(a,b),22,.30,.07+k*.275)
for k,f in enumerate((1979,2250,2520)):add(np.sin(2*np.pi*f*T(.3))*np.exp(-(T(.3)/.13)**2),22,.20,.25+k*.36)
for s in np.arange(.1,1.35,.11):add(zap(),22,.15,s+.03*rg.random())
# 12 heal, 13 sleep
add(chime(941,.10,.4),25.1,.30)
for k in range(1):add(breath(.45,200,900),26.3,.34,.02);add(breath(.42,300,1500),26.3,.26,.55)
add(glide(500,300,.42),26.3,.13,.5)
for i in range(3):add(pop(700+130*i),26.25,.30,.06+.28*i)
# 14-17 montage: same chime, a step higher each time
for k,b in enumerate((28.5,29.75,31,32.25)):add(chime(941*(1+.1*k)/1.0,.07,.26),b+.38,.34);add(hit(),b+.38,.18)
# 18 growth
add(chime(1046.5,.09,.5),33.55,.40);add(glide(220,440,.6),33.5,.16)
# 19 bottle grabbed, water sloshes
add(bonk(180),35,.55,.17);add(filt(noise(.3),500,3000)*np.sin(2*np.pi*9*T(.3))**2*np.exp(-T(.3)*7),35,.25,.24)
# 20 breathe, nothing else
add(breath(.36),36.3,.50);add(breath(.40,350,1700),37.12,.50)
# 21 freeze
add(hit(),38,1.1);add(ding(2),38,.26);add(chime(),38,.44);add(glide(1550,2310,.62),39.05,.20);add(chime(1151,.07,.3),40.35-.55,.16)
# 22 before/after: flex squeeze, giggle-like boings
add(boing(150,330,.34),41.1,.34);add(chime(1046.5,.07,.4),41.35,.36)
m=np.tanh(fx*1.25);f=int(.12*SR);m[-f:]*=np.linspace(1,0,f);m*=.89/abs(m).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()

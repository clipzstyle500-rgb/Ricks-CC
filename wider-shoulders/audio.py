# Sound effects only: no music, no transition sounds. All synthesised here; 128 BPM grid; times are beats of the shot list in scene.js.
import numpy as np, wave
SR=44100;B=60/128;N=int(44*B*SR)+1;fx=np.zeros(N);rg=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
def add(s,b,g=1.,sec=0.):
    i=int((b*B+sec)*SR);s=s[:max(0,N-i)];fx[i:i+len(s)]+=s*g
def filt(n,lo,hi):
    F=np.fft.rfft(n);f=np.fft.rfftfreq(len(n),1/SR);F*=1/(1+(lo/np.maximum(f,1))**6)*1/(1+(f/hi)**6);return np.fft.irfft(F,len(n))
noise=lambda d:rg.normal(size=int(d*SR))
def ding(n=0):                                            # one per rep, a step higher each time
    t=T(.42);f=1568*(1.05+.05*n);return (np.sin(2*np.pi*f*t)+.38*np.sin(2*np.pi*1.5*f*t))*np.minimum(1,t/.008)*np.exp(-(t/.17)**2)
TIN=.40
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
# 1 hook: top of the rep on beat 1, then 3 and 5
add(groan(.42),.1,.30);add(hit(),1,.75);add(groan(.45),2,.28)
# 2 reps
add(groan(.45,460),4,.32);add(groan(.4,500),5.1,.24)
# 3 burn
add(sizzle(B*1.95),6,.36);add(groan(.85,540),6.1,.30)
# 4 x-ray
t=T(B*2.9);add(np.sin(2*np.pi*88*t)*(.6+.4*np.sin(13*t))*np.minimum(1,t/.1)*np.minimum(1,(B*2.9-t)/.15),8,.20);add(pop(),8,.5,.32);add(pop(1100),9.5,.35)
# 5-6 muscle, tear
add(groan(.42,500),11,.28);add(crackle(B*.98),12,.72)
# 7 last one
add(groan(1.3,560),13.05,.36);add(filt(noise(B*2.9),300,1800)*np.linspace(.1,1,len(noise(B*2.9))),13.05,.10)
# 8 done = the drop
add(hit(),16,.95);add(chime(),16,.50)
# 9 collapse: bottles land, panting
for s,f,g in((.53,215,.6),(.57,250,.5),(.86,270,.28),(.90,300,.24)):add(bonk(f),18,g,s)
add(boing(420,130,.3),18,.24)
for k in range(2):add(breath(.20),18,.42,.50+k*.469-.05);add(breath(.18,350,1500),18,.30,.50+k*.469+.18)
# 10 marker
add(stroke(),21,.42,.16);add(stroke(),21,.46,.30)
# 11 noodle arms: one comic wobble per swing + tingles
for k,(p,q) in enumerate(((180,560),(300,1330),(200,680))):add(boing(p,q,.40),22+k,.34);add(np.sin(2*np.pi*(1979+270*k)*T(.3))*np.exp(-(T(.3)/.13)**2),22.5+k,.18)
for s in np.arange(.1,1.32,.117):add(zap(),22,.15,s)
# 12 heal, 13 sleep
add(chime(941,.07,.3),25,.32);add(breath(.42,200,900),26,.36,.02);add(breath(.40,300,1500),27,.28)
add(glide(500,300,.38),27,.13);add(pop(700),26,.30,.06);add(pop(830),26,.30,.34);add(pop(960),27,.30,.15)
# 14-17 one day per beat, same chime a step higher each time
for k in range(4):add(chime(941*(1+.1*k),.055,.20),28+k,.36)
# 18 growth
add(chime(1046.5,.09,.45),32,.42);add(glide(220,440,.8),32,.16)
# 19 bottle grabbed, water sloshes
add(bonk(180),34,.55,.17);add(filt(noise(.3),500,3000)*np.sin(2*np.pi*9*T(.3))**2*np.exp(-T(.3)*7),34,.25,.22)
# 20 final set: strain climbs, one thump per rep
add(groan(.44,520),35,.32);add(hit(),35,.45);add(groan(.45,640),36,.38);add(hit(),36,.6)
# 21 freeze
add(hit(),37,1.1);add(chime(),37,.44);add(glide(1550,2310,.75),38,.18)
# 22 before/after
add(boing(150,330,.30),40,.34);add(chime(1046.5,.07,.35),40.3,.34);add(boing(330,170,.34),41,.28);add(chime(1318,.06,.4),42,.30)
# the 'tin': on every beat, a step higher with each beat of a scene, back to the bottom at the next scene
for s0,s1 in((0,3),(3,6),(6,8),(8,11),(11,13),(13,16),(16,18),(18,21),(21,22),(22,25),(25,26),(26,28),(28,32),(32,34),(34,37),(37,40),(40,44)):
    for n,b in enumerate(range(s0,s1)):add(ding(n),b,TIN*(1.15 if n==0 else 1))
# extra tins on the action: muscle lights up, fibres snap, bottles land, red X, one per half beat while the days and the last reps race by
for b,n in((1.5,3),(8.68,3),(12.25,2),(12.5,3),(12.75,4),(18+.53/B,3),(18+.86/B,4),(21+.30/B,3),(32.5,2),(33.5,3)):add(ding(n),b,TIN*.7)
for b in range(28,32):add(ding(b-28+2),b+.5,TIN*.7)
for n,b in enumerate((35.5,36.25,36.5,36.75)):add(ding(3+n),b,TIN*.75)
m=np.tanh(fx*1.25);f=int(.12*SR);m[-f:]*=np.linspace(1,0,f);m*=.89/abs(m).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()

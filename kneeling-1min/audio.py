# One-minute video: our own 128 BPM track + sound effects, all synthesised here. Beat positions come from beats.json.
import numpy as np, wave, json
BT=json.load(open('beats.json'));SR=44100;B=60/128;N=int(round(BT['end']*B*SR));fx=np.zeros(N);rg=np.random.default_rng(3)
T=lambda d:np.arange(int(d*SR))/SR
OFF=0
def add(s,b,g=1.,sec=0.):
    i=int(((b+OFF)*B+sec)*SR);s=s[:max(0,N-i)];fx[i:i+len(s)]+=s*g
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
def slosh(g=.25):return filt(noise(.3),500,3000)*np.sin(2*np.pi*9*T(.3))**2*np.exp(-T(.3)*7)*g
def jumpfx(b0,air,land):                                  # crouch creak, spring up, hang, landing punch
    add(boing(180,110,.34),b0,.30);add(boing(220,760,.42),b0+1,.40);add(glide(620,1180,air*B),b0+1.4,.13)
    add(hit(),land,1.05);add(bonk(120),land,.5);add(ding(4),land,.34);add(chime(1046.5,.07,.5),land,.46)
OFF=BT['hook1']-0
# 1 hook: full volume from the first frame; thump and ding on the top of each rep
add(hit(),0,1.0);add(groan(.42,470),0,.42)
for b,n in((1,0),(3,1),(5,2)):add(hit(),b,1.05);add(ding(n),b,.40)
add(chime(1046.5,.05,.25),1,.22);add(groan(.45,520),2,.42);add(groan(.45,560),4,.44);add(hit(),2,.5);add(hit(),4,.5)
OFF=BT['burn']-6
# 3 knees burn
add(sizzle(B*1.95),6,.50);add(groan(.85,580),6.05,.40);add(hit(),6,.6);add(ding(3),7,.32);add(hit(),7,.5)
OFF=BT['scan']-8
# 4 scan, x-ray
add(glide(420,1500,B*.9),8,.20);add(np.sin(2*np.pi*88*T(B*1.9))*(.6+.4*np.sin(13*T(B*1.9)))*np.minimum(1,(B*1.9-T(B*1.9))/.15),8,.20);add(hit(),9,.7);add(chime(941,.05,.25),9,.28);add(pop(),9,.45,.05);add(pop(1100),9,.35,.14)
OFF=BT['zoom']-10
# 5-6 muscle, tear
add(groan(.42,520),10,.34);add(hit(),11,.6);add(crackle(B*.98),11,.80)
OFF=BT['last']-12
# 7 last one
add(groan(1.3,600),12.03,.44);add(filt(noise(B*2.9),300,1800)*np.linspace(.1,1,len(noise(B*2.9))),12.05,.12);add(hit(),12,.45);add(hit(),13,.5);add(hit(),14,.55)
OFF=BT['done']-16
# 8 done = the drop
add(hit(),16,.95);add(ding(2),16,.28);add(chime(),16,.50)
OFF=BT['asleep']-18
# 9 pins and needles, wobble, falls on his backside
for s in np.arange(.05,1.75,.117):add(zap(),18,.15,s)
add(groan(.4,420),18,.28);add(boing(180,560,.40),19,.34);add(boing(300,1330,.40),20,.32);add(boing(520,130,.20),21,.30);add(bonk(150),21,.75,.16);add(bonk(210),21,.25,.34)
OFF=BT['cal1']-22
# 10 marker
add(stroke(),22,.42,.10);add(stroke(),22,.46,.24)
OFF=BT['day2']-23
# 11 day 2
add(groan(.44,470),23,.34);add(sizzle(B*.9),24,.28);add(boing(330,170,.3),24,.22)
OFF=BT['close']-25
# 12 heal, sleep
add(chime(941,.07,.3),25,.32);add(breath(.42,200,900),26,.36,.02);add(breath(.40,300,1500),27,.28);add(glide(500,300,.38),27,.13);add(pop(700),26,.30,.06);add(pop(830),26,.30,.34);add(pop(960),27,.30,.15)
OFF=BT['grow']-32
# 14 thighs grow, 15 brain sparkles
add(chime(1046.5,.09,.45),32,.42);add(glide(220,440,.8),32,.16)
for k,f in enumerate((1568,1976,2349,1976,2637,2349,3136)):add(pop(f*.9),34,.20,k*.13)
add(np.sin(2*np.pi*132*T(B*1.9))*(.6+.4*np.sin(13*T(B*1.9)))*np.minimum(1,(B*1.9-T(B*1.9))/.15),34,.15);add(ding(2),35,.28)
OFF=BT['half']-36
# 16 halfway
add(ding(3),36,.30);add(stroke(),36,.30,.05)
OFF=BT['tired']-37
# 17 so tired, snore, snaps up
add(boing(420,140,.5),37,.28);add(breath(.42,200,900),38,.40,.02);add(breath(.40,300,1500),39,.32);add(pop(700),38,.28,.1);add(pop(830),39,.28,.1)
add(hit(),40,.8);add(groan(.44,600),40,.34);add(ding(1),40,.30)
OFF=BT['watch']-41
# 18 now watch, faster, no shaking: one ding per rep
add(bonk(180),41,.5,.12)
for k in range(4):add(ding(k),42+k,.34);add(hit(),42+k,.28)
OFF=BT['strong']-46
# 19 stronger
add(glide(330,520,.4),46,.16);add(chime(1046.5,.07,.35),47,.40)
OFF=BT['jump']-48
# 20 knees to feet
jumpfx(48,1.5,51)
OFF=BT['left']-52
# 21 one day left
add(stroke(),52,.42,.06);add(stroke(),52,.46,.20)
OFF=BT['d365']-53
# 22 day 365
for k in range(3):add(ding(k+1),53+k,.34);add(hit(),53+k,.30)
OFF=BT['final']-56
# 23 final set
add(groan(.44,520),56,.32);add(hit(),56,.45);add(ding(1),56,.30);add(groan(.45,640),57,.38);add(hit(),57,.6);add(ding(2),57,.30)
OFF=BT['freeze']-58
# 24 freeze
add(hit(),58,1.1);add(ding(2),58,.26);add(chime(),58,.44);add(glide(1550,2310,.75),59,.18)
OFF=BT['reveal']-61
# 25 before / after
add(boing(330,170,.34),61,.30);add(chime(1046.5,.07,.35),62,.34);add(ding(3),63,.28)
OFF=BT['dare']-64
# 26 your turn
jumpfx(64,.4,66);add(boing(150,330,.30),67,.34);add(ding(4),67,.28)
OFF=0
def coin():return np.concatenate([ding(1)[:int(.07*SR)]*.8,ding(6)])
def quack():
    t=T(.16);f=520-900*t;p=2*np.pi*np.cumsum(f)/SR;return np.tanh(3*np.sin(p)+2*np.sin(2.01*p)+1.5*np.sin(5*p))*np.minimum(1,t/.01)*np.minimum(1,(.16-t)/.04)
def reps(id,n,k0=0,g=.34):
    for k in range(n):add(ding((k0+k)%6),BT[id]+k,g);add(hit(),BT[id]+k,.32)
def what(b):add(boing(300,760,.30),b,.34)
add(boing(150,90,.6),BT['mystery'],.34);add(hit(),BT['mystery'],.7);add(hit(),BT['mystery']+1,.7);add(groan(.4,380),BT['mystery']+1,.24)
for k in range(3):add(pop(700+150*k),BT['pain']+k,.5);add(hit(),BT['pain']+k,.4)
add(groan(.4,560),BT['pain'],.3);add(chime(1046.5,.05,.3),BT['pain']+1,.34);what(BT['pain']+2)
add(bonk(300),BT['pillow'],.4);add(breath(.3,300,1500),BT['pillow'],.3);add(ding(1),BT['pillow']+1,.3)
for k in range(4):
    b=BT['how']+2*k;add(pop(800+120*k),b,.5);add(ding(k),b,.32);add(hit(),b+1,.32);add(ding(k+1),b+1,.26)
add(bonk(140),BT['bro']+1,.7);add(bonk(140),BT['bro']+1,.5,.14);add(boing(520,130,.3),BT['bro']+1,.34,.2);what(BT['bro']+2)
for id,k in(('d30',0),('d60',1),('d90',2),('d120',3),('d150',2),('d220',1),('d250',3),('d300',4)):
    reps(id,2,k);add(chime(941*(1+.05*k),.055,.20),BT[id],.24)
add(ding(2),BT['friend'],.3);add(groan(.42,520),BT['friend'],.3);add(hit(),BT['friend']+1,.4);add(groan(.44,640),BT['friend']+1,.4);add(boing(420,120,.4),BT['friend']+2,.36);add(bonk(150),BT['friend']+2,.7,.3)
for k in(0,.5,1,1.5):add(quack(),BT['ducks']+k,.34)
for k in range(12):add(coin(),BT['money']+k*.25,.20 if k%4 else .36)
for k in range(3):add(hit(),BT['quit']+k,.55)
what(BT['quit']);add(groan(.42,620),BT['quit']+1,.36);add(ding(3),BT['quit']+2,.32)
b=BT['dunk'];add(bonk(110),b,.6);add(bonk(110),b,.6,.23);add(boing(220,760,.42),b+1,.40);add(bonk(480),b+1,.5,.3);add(bonk(100),b+2,.8,.1);add(boing(420,120,.34),b+2,.34)
add(hit(),BT['fake'],.9);add(boing(150,90,.6),BT['fake'],.34);add(hit(),BT['fake']+1,.9);what(BT['fake']+1)
for k in range(3):add(pop(700+150*k),BT['rest']+k,.5);add(hit(),BT['rest']+k,.5)
what(BT['rest']+1)
for k in range(4):add(hit(),BT['rank']+k,.5+.1*k);add(ding(k+1),BT['rank']+k,.40);add(pop(700+120*k),BT['rank']+k,.4)
add(chime(),BT['rank']+3,.4);add(ding(2),BT['rank']+4,.34);what(BT['rank']+5)
for k in range(7):add(hit(),BT['count']+k,.7);add(ding(k),BT['count']+k,.46)
add(quack(),BT['count']+7,.4);add(quack(),BT['count']+7.5,.4)
for id in('hook2',):add(quack(),BT[id]+1.5,.07)
# ---------------- music: ours. A minor, four-on-the-floor, cowbell lead ----------------
mu=np.zeros(N);dr=np.zeros(N);E=BT['end']
def put(a,s,b,g):
    i=int(b*B*SR);s=s[:max(0,N-i)];a[i:i+len(s)]+=s*g
t=T(.34);kick=np.tanh(3*np.sin(2*np.pi*(47*t+5.2*(1-np.exp(-t/.022))))*np.exp(-t*8.5));kick[:220]+=filt(noise(220/SR),1500,7000)*.3
t=T(.22);clap=filt(noise(.22),900,6500)*(np.exp(-t*24)+.6*np.exp(-((t-.014)/.005)**2)+.6*np.exp(-((t-.028)/.005)**2))
t=T(.05);hat=filt(noise(.05),7000,15000)*np.exp(-t*80);t=T(.16);oh=filt(noise(.16),6000,14000)*np.exp(-t*20)
n2f=lambda n:440*2**((n-69)/12)
def bass(n,d):
    t=T(d);p=2*np.pi*n2f(n)*t;return np.tanh(2.6*(np.sin(p)+.45*np.sin(2*p)+.2*np.sin(3*p)))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)*np.exp(-t*2.2)
def bell(n,d=.26):
    t=T(d);f=n2f(n);s=np.sign(np.sin(2*np.pi*f*t))*.5+np.sign(np.sin(2*np.pi*f*1.504*t))*.38;return filt(s,f*.8,6500)*(np.exp(-t*13)*.8+np.exp(-t*60)*.5)
def stab(ns,d=.20):
    t=T(d);s=sum(((n2f(n)*k*t)%1)*2-1 for n in ns for k in(1,1.006));return filt(s,250,3800)*np.exp(-t*15)*.3
def arp(n,d=.13):
    t=T(d);f=n2f(n);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*24)*np.minimum(1,t/.003)
ROOT=[33,29,36,31];CH=[(57,60,64),(53,57,60),(55,60,64),(55,59,62)]
L1={0:69,.75:72,1.5:69,2:76,2.75:74,3.5:72};L2={0:69,.5:69,1.25:72,2:74,2.5:72,3.25:67}
drop=(BT['done'],BT['reveal'])
for q in range(int(E*4)):
    b=q/4;bar=int(b//4);i=bar%4;c=b%4;first=b<BT['done'];hot=BT['done']<=b<BT['cal1'] or b>=BT['reveal'] or BT['jump']<=b<BT['dunk'] or b<4
    if c%1==0:put(dr,kick,b,1.0)
    if c in(1,3):put(dr,clap,b,.62)
    if c%1==.5:put(dr,oh,b,.20)
    put(dr,hat,b,.13 if q%2 else .08)
    if c%1!=0:put(mu,bass(ROOT[i],.105),b,.46)
    else:put(mu,bass(ROOT[i]-0,.10),b,.30)
    if c in(.75,1.5,2.75,3.5) :put(mu,stab(CH[i]),b,.34)
    L=L1 if bar%2==0 else L2
    if c in L:put(mu,bell(L[c]+(0 if i!=3 else -2)),b,.34 if hot else .22)
    put(mu,arp(CH[i][q%3]+(24 if q%8>3 else 12)),b,.10 if hot else .06)
for d in drop:                                            # climb into both drops, crash on them
    r=noise(B*4);r=filt(r,2500,12000)*np.linspace(0,1,len(r))**2;put(mu,r,d-4,.20)
    for k in range(8):put(dr,clap,d-2+k*.25,.12+.05*k)
    t=T(1.5);put(mu,filt(noise(1.5),3000,14000)*np.exp(-t*2.6),d,.30)
pos=np.arange(N)/SR/B%1;duck=.35+.65*np.clip(pos/.38,0,1)**.8
mu*=duck;music=mu*.8+dr*.55;music/=np.percentile(np.abs(music),99.8);f2=np.tanh(fx*1.25);f2/=np.abs(f2).max()
env=np.abs(f2);k=int(.03*SR);env=np.convolve(env,np.ones(k)/k,'same');music*=1-.38*np.clip(env*3,0,1)
import sys
def out(x,fn,drive):
    m=np.tanh(x*drive);f=int(.02*SR);m[-f:]*=np.linspace(1,0,f);m*=.80/np.abs(m).max();w=wave.open(fn,'wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()
def level(x):                                             # keep every bar equally loud
    k=int(B*4*SR);P=np.pad(x*x,(k//2,k-k//2-1),mode='reflect');c=np.cumsum(np.insert(P,0,0));r=np.sqrt((c[k:]-c[:-k])/k)[:N];return x/np.maximum(r,1e-4)**.75
mix=level(music*.46+f2*.80);mix/=np.percentile(np.abs(mix),99.9);e=level(f2);e/=np.percentile(np.abs(e),99.9)
out(mix,'audio.wav',1.45);out(e,'effects.wav',1.3)

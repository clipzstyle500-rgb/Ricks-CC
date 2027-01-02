# Sound effects only: no music, no transition sounds. All synthesised here; 128 BPM grid; times are beats of the shot list in scene.js.
import numpy as np, wave
SR=44100;B=60/128;N=int(67*B*SR)+1;fx=np.zeros(N);rg=np.random.default_rng(3)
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
# 1 hook: full volume from the first frame; thump and ding on the top of each rep
add(hit(),0,1.0);add(groan(.42,470),0,.42)
for b,n in((1,0),(3,1),(5,2)):add(hit(),b,1.05);add(ding(n),b,.40)
add(chime(1046.5,.05,.25),1,.22);add(groan(.45,520),2,.42);add(groan(.45,560),4,.44);add(hit(),2,.5);add(hit(),4,.5)
# 3 knees burn
add(sizzle(B*1.95),6,.50);add(groan(.85,580),6.05,.40);add(hit(),6,.6);add(ding(3),7,.32);add(hit(),7,.5)
# 4 scan, x-ray
add(glide(420,1500,B*.9),8,.20);add(np.sin(2*np.pi*88*T(B*1.9))*(.6+.4*np.sin(13*T(B*1.9)))*np.minimum(1,(B*1.9-T(B*1.9))/.15),8,.20);add(hit(),9,.7);add(chime(941,.05,.25),9,.28);add(pop(),9,.45,.05);add(pop(1100),9,.35,.14)
# 5-6 muscle, tear
add(groan(.42,520),10,.34);add(hit(),11,.6);add(crackle(B*.98),11,.80)
# 7 last one
add(groan(1.3,600),12.03,.44);add(filt(noise(B*2.9),300,1800)*np.linspace(.1,1,len(noise(B*2.9))),12.05,.12);add(hit(),12,.45);add(hit(),13,.5);add(hit(),14,.55)
OFF=-1   # from here on the numbers are one beat later than in scene.js
# 8 done = the drop
add(hit(),16,.95);add(ding(2),16,.28);add(chime(),16,.50)
# 9 pins and needles, wobble, falls on his backside
for s in np.arange(.05,1.75,.117):add(zap(),18,.15,s)
add(groan(.4,420),18,.28);add(boing(180,560,.40),19,.34);add(boing(300,1330,.40),20,.32);add(boing(520,130,.20),21,.30);add(bonk(150),21,.75,.16);add(bonk(210),21,.25,.34)
# 10 marker
add(stroke(),22,.42,.10);add(stroke(),22,.46,.24)
# 11 day 2
add(groan(.44,470),23,.34);add(sizzle(B*.9),24,.28);add(boing(330,170,.3),24,.22)
# 12 heal, sleep
add(chime(941,.07,.3),25,.32);add(breath(.42,200,900),26,.36,.02);add(breath(.40,300,1500),27,.28);add(glide(500,300,.38),27,.13);add(pop(700),26,.30,.06);add(pop(830),26,.30,.34);add(pop(960),27,.30,.15)
# 13 days fly by
for k in range(4):add(chime(941*(1+.1*k),.055,.20),28+k,.36)
# 14 thighs grow, 15 brain sparkles
add(chime(1046.5,.09,.45),32,.42);add(glide(220,440,.8),32,.16)
for k,f in enumerate((1568,1976,2349,1976,2637,2349,3136)):add(pop(f*.9),34,.20,k*.13)
add(np.sin(2*np.pi*132*T(B*1.9))*(.6+.4*np.sin(13*T(B*1.9)))*np.minimum(1,(B*1.9-T(B*1.9))/.15),34,.15);add(ding(2),35,.28)
# 16 halfway
add(ding(3),36,.30);add(stroke(),36,.30,.05)
# 17 so tired, snore, snaps up
add(boing(420,140,.5),37,.28);add(breath(.42,200,900),38,.40,.02);add(breath(.40,300,1500),39,.32);add(pop(700),38,.28,.1);add(pop(830),39,.28,.1)
add(hit(),40,.8);add(groan(.44,600),40,.34);add(ding(1),40,.30)
# 18 now watch, faster, no shaking: one ding per rep
add(bonk(180),41,.5,.12)
for k in range(4):add(ding(k),42+k,.34);add(hit(),42+k,.28)
# 19 stronger
add(glide(330,520,.4),46,.16);add(chime(1046.5,.07,.35),47,.40)
# 20 knees to feet
jumpfx(48,1.5,51)
# 21 one day left
add(stroke(),52,.42,.06);add(stroke(),52,.46,.20)
# 22 day 365
for k in range(3):add(ding(k+1),53+k,.34);add(hit(),53+k,.30)
# 23 final set
add(groan(.44,520),56,.32);add(hit(),56,.45);add(ding(1),56,.30);add(groan(.45,640),57,.38);add(hit(),57,.6);add(ding(2),57,.30)
# 24 freeze
add(hit(),58,1.1);add(ding(2),58,.26);add(chime(),58,.44);add(glide(1550,2310,.75),59,.18)
# 25 before / after
add(boing(330,170,.34),61,.30);add(chime(1046.5,.07,.35),62,.34);add(ding(3),63,.28)
# 26 your turn
jumpfx(64,.4,66);add(boing(150,330,.30),67,.34);add(ding(4),67,.28)
m=np.tanh(fx*1.25);f=int(.12*SR);m[-f:]*=np.linspace(1,0,f);m*=.89/abs(m).max()
w=wave.open('audio.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes());w.close()

import * as T from 'three';
import {drawChar,pose} from './character.js';
await document.fonts.load('40px Anton');
const W=1080,H=1920,BEAT=60/129.2,TAU=Math.PI*2;export const DUR=22*BEAT;
const cv=document.getElementById('c'),x=cv.getContext('2d');
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')];};
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=t=>{t=clamp(t);return t*t*(3-2*t);},out=t=>1-Math.pow(1-clamp(t),3);
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
// ---------- room ----------
const gl=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H,false);gl.shadowMap.enabled=true;gl.shadowMap.type=T.PCFSoftShadowMap;gl.toneMapping=T.ACESFilmicToneMapping;gl.toneMappingExposure=1.15;
const sc=new T.Scene();sc.background=new T.Color('#0d1420');const cam=new T.PerspectiveCamera(42,W/H,.05,40);
const tex=c=>{const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t;};
function floorTex(){const[c,g]=mk(2048,2048);for(let i=0;i<16;i++){let y=rnd()*-600;while(y<2048){const h=500+rnd()*500,l=25+rnd()*9;g.fillStyle=`hsl(${22+rnd()*6},${46+rnd()*8}%,${l}%)`;g.fillRect(i*128,y,128,h);for(let k=0;k<26;k++){g.strokeStyle=`rgba(${rnd()>.5?'30,12,5':'255,190,120'},${.05+rnd()*.09})`;g.lineWidth=1+rnd()*2;const X=i*128+rnd()*128;g.beginPath();g.moveTo(X,y);g.bezierCurveTo(X+6,y+h*.3,X-6,y+h*.6,X+3,y+h);g.stroke();}g.fillStyle='rgba(20,8,5,.8)';g.fillRect(i*128,y,128,5);y+=h;}g.fillStyle='rgba(20,8,5,.85)';g.fillRect(i*128,0,5,2048);}return tex(c);}
function wallTex(a,b){const[c,g]=mk(1024,1024);const q=g.createLinearGradient(0,0,0,1024);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(0,0,1024,1024);for(let i=0;i<260;i++){g.fillStyle=`rgba(${rnd()>.5?'255,255,255':'0,0,0'},.018)`;g.beginPath();g.ellipse(rnd()*1024,rnd()*1024,40+rnd()*120,10+rnd()*40,rnd(),0,TAU);g.fill();}return tex(c);}
const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.85,...o});
function box(w,h,d,m,X,Y,Z,ry=0){const b=new T.Mesh(new T.BoxGeometry(w,h,d),m.isMaterial?m:mat(m));b.position.set(X,Y,Z);b.rotation.y=ry;b.castShadow=b.receiveShadow=true;sc.add(b);return b;}
const plane=(w,h,m)=>{const p=new T.Mesh(new T.PlaneGeometry(w,h),m);p.receiveShadow=true;sc.add(p);return p;};
const fl=plane(8,8,mat('#fff',{map:floorTex(),roughness:.6}));fl.rotation.x=-Math.PI/2;fl.position.z=1.4;
const wm=mat('#fff',{map:wallTex('#2c4c55','#3c6466')});const bw=plane(6.4,3.2,wm);bw.position.set(0,1.6,-2.2);
for(const s of[-1,1]){const w=plane(7,3.2,mat('#fff',{map:wallTex('#4b3f5a','#6a5670')}));w.rotation.y=-s*Math.PI/2;w.position.set(s*2.9,1.6,1.3);}
const ce=plane(8,8,mat('#4a4650'));ce.rotation.x=Math.PI/2;ce.position.y=3.2;
box(6.4,.14,.04,'#d8cdbb',0,.07,-2.18);for(const s of[-1,1])box(.04,.14,7,'#d8cdbb',s*2.88,.07,1.3);
{const[c,g]=mk(1024,640);g.fillStyle='#2b2f5c';g.fillRect(0,0,1024,640);g.strokeStyle='#e9d9b8';g.lineWidth=14;g.strokeRect(36,36,952,568);g.lineWidth=5;g.strokeRect(64,64,896,512);const r=plane(2.7,1.7,mat('#fff',{map:tex(c),roughness:1}));r.rotation.x=-Math.PI/2;r.position.set(0,.012,.05);}
// bed
box(1.25,.3,2.1,'#6b3a22',-2.15,.2,-1.05);box(1.2,.22,2.02,'#e9e3dc',-2.15,.42,-1.05);box(1.26,.16,1.35,'#7c3157',-2.15,.5,-.7);box(1.3,.95,.09,'#5a2f1c',-2.15,.5,-2.13);box(.85,.16,.42,'#f6f1ea',-2.15,.6,-1.78);
// desk + monitor
box(1.3,.06,.6,'#8b5230',.55,.78,-1.86);for(const X of[-.04,1.14])for(const Z of[-2.1,-1.62])box(.05,.76,.05,'#3a2a2a',X,.38,Z);
const screen=new T.MeshBasicMaterial({color:'#5b8de0'});box(.5,.32,.03,'#1b1b24',.35,1.03,-1.95);{const s=plane(.45,.27,screen);s.position.set(.35,1.03,-1.93);}box(.08,.12,.05,'#1b1b24',.35,.85,-1.95);
['#d8902a','#e4573d','#4f9aa8'].forEach((c,i)=>box(.3,.05,.2,c,.95,.835+i*.05,-1.85,i*.15));
// nightstand, lamp
box(.42,.5,.4,'#d9cfc2',-1.25,.25,-1.95);box(.3,.02,.02,'#333',-1.25,.34,-1.74);
{const b=new T.Mesh(new T.CylinderGeometry(.03,.07,.22,20),mat('#40303a'));b.position.set(-1.25,.61,-1.95);sc.add(b);const s=new T.Mesh(new T.CylinderGeometry(.1,.17,.2,28,1,true),new T.MeshBasicMaterial({color:'#ffdc9a',side:T.DoubleSide}));s.position.set(-1.25,.81,-1.95);sc.add(s);}
// shelf
for(const Y of[.03,.48,.93,1.38,1.8])box(.34,.04,1.05,'#5a2f1c',2.68,Y,-1.5);for(const Z of[-2.02,-.98])box(.34,1.8,.04,'#4d2717',2.68,.9,Z);
for(const Y of[.05,.5,.95,1.4]){let z=-1.97;while(z<-1.12){const t=.05+rnd()*.05,h=.22+rnd()*.13;box(.22,h,t*.92,['#a83a3a','#d8902a','#3f6c8c','#4c7a55','#7c3157','#d9cfc2'][rnd()*6|0],2.64,Y+h/2,z+t/2);z+=t;if(rnd()>.9)z+=.1;}}
// plant
{const p=new T.Mesh(new T.CylinderGeometry(.16,.11,.28,24),mat('#c2683f'));p.position.set(1.72,.14,-1.85);p.castShadow=true;sc.add(p);for(let i=0;i<15;i++){const l=new T.Mesh(new T.ConeGeometry(.045,.62+rnd()*.3,4),mat(i%2?'#3f7d4d':'#2f6340'));l.position.set(1.72,.56,-1.85);l.rotation.set((rnd()-.5)*1.3,rnd()*6,(rnd()-.5)*1.3);l.translateY(.06);l.castShadow=true;sc.add(l);}}
// shoes & ball
for(const d of[0,.17]){box(.11,.09,.27,'#2f8f8a',-1.3+d,.065,-.95,.35);box(.12,.03,.29,'#f2eee6',-1.3+d,.015,-.95,.35);}
// poster
{const[c,g]=mk(400,560);g.fillStyle='#e9d9b8';g.fillRect(0,0,400,560);g.fillStyle='#e4573d';g.beginPath();g.arc(200,230,125,0,TAU);g.fill();g.fillStyle='#2b2f5c';g.beginPath();g.moveTo(20,430);g.lineTo(150,210);g.lineTo(225,320);g.lineTo(285,240);g.lineTo(380,430);g.fill();g.font='62px Anton';g.textAlign='center';g.fillText('ONE MORE',200,520);const p=plane(.62,.86,mat('#fff',{map:tex(c)}));p.position.set(-1.95,1.85,-2.19);}
// window with seasons
const winC={};function season(n){if(winC[n])return winC[n];const[c,g]=mk(900,900);const S={night:['#101a3c','#3b4377','#1b2440',null],spring:['#8ec9e8','#e8f1d8','#5b8f63','#f0a3bd'],summer:['#4aa7dd','#d5efe9','#3c7d4c','#3f9150'],autumn:['#f0a05c','#ffe1ad','#7a5548','#d2602b'],snow:['#8fa6c8','#e3e9f2','#dfe7f0',null],gold:['#ff9d5c','#ffe7a8','#4a6a5a','#4f9150']}[n];
 const q=g.createLinearGradient(0,0,0,700);q.addColorStop(0,S[0]);q.addColorStop(1,S[1]);g.fillStyle=q;g.fillRect(0,0,900,900);seed=11;if(n==='night'){g.fillStyle='#fff';for(let i=0;i<60;i++)g.fillRect(rnd()*900,rnd()*500,3,3);g.beginPath();g.arc(660,190,52,0,TAU);g.fillStyle='#fdf3cf';g.fill();}
 if(n==='gold'){g.fillStyle='#fff3c4';g.beginPath();g.arc(600,430,80,0,TAU);g.fill();}
 g.fillStyle=S[2];g.beginPath();g.moveTo(0,640);g.quadraticCurveTo(250,540,500,630);g.quadraticCurveTo(720,700,900,600);g.lineTo(900,900);g.lineTo(0,900);g.fill();
 g.strokeStyle='#33231f';g.lineCap='round';const br=(X,Y,a,l,w)=>{if(l<22)return;const X2=X+Math.cos(a)*l,Y2=Y+Math.sin(a)*l;g.lineWidth=w;g.beginPath();g.moveTo(X,Y);g.lineTo(X2,Y2);g.stroke();br(X2,Y2,a-.45-rnd()*.2,l*.74,w*.66);br(X2,Y2,a+.4+rnd()*.2,l*.72,w*.66);};br(280,800,-1.5,190,30);
 if(S[3])for(let i=0;i<150;i++){const a=rnd()*TAU,r=Math.sqrt(rnd())*240;g.globalAlpha=.85;g.fillStyle=S[3];g.beginPath();g.arc(285+Math.cos(a)*r*1.1,350+Math.sin(a)*r*.8,16+rnd()*24,0,TAU);g.fill();}g.globalAlpha=1;
 if(n==='snow'){g.fillStyle='#fff';for(let i=0;i<130;i++){g.beginPath();g.arc(rnd()*900,rnd()*900,3+rnd()*6,0,TAU);g.fill();}}
 return winC[n]=tex(c);}
const winM=new T.MeshBasicMaterial({map:season('night'),toneMapped:false});{const w=plane(1.25,1.25,winM);w.position.set(.62,1.98,-2.185);w.receiveShadow=false;}
for(const[a,b,X,Y]of[[1.4,.07,.62,2.63],[1.4,.07,.62,1.33],[.07,1.3,-.03,1.98],[.07,1.3,1.27,1.98],[.045,1.25,.62,1.98],[1.25,.045,.62,1.98]])box(a,b,.07,'#efe6d8',X,Y,-2.16);
for(const X of[-.24,1.48])for(let i=0;i<5;i++){const c=new T.Mesh(new T.CylinderGeometry(.045,.05,1.75,10),mat('#b98f6a'));c.position.set(X-.13+i*.065,1.88,-2.1);c.castShadow=true;sc.add(c);}box(2.2,.035,.035,'#2a2024',.62,2.77,-2.08);
// string lights
for(let i=0;i<22;i++){const u=i/21,X=-2.8+u*5.6,Y=2.95-Math.abs(Math.sin(u*Math.PI*4))*.15;const b=new T.Mesh(new T.SphereGeometry(.022,10,8),new T.MeshBasicMaterial({color:'#ffe2a0'}));b.position.set(X,Y,-2.13);sc.add(b);}
// lights
const hemi=new T.HemisphereLight('#90a8e0','#7a4a34',1.9);sc.add(hemi);
const key=new T.SpotLight('#ffd7a0',42,9,.62,.75,1.6);key.position.set(1.3,3.1,2.3);key.target.position.set(-.1,0,-.1);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.radius=5;key.shadow.bias=-.0006;sc.add(key,key.target);
const lamp=new T.PointLight('#ffad5a',5,4,1.7);lamp.position.set(-1.2,.95,-1.7);sc.add(lamp);
// character shadow caster
const[sC,sg]=mk(512,280),sT=new T.CanvasTexture(sC);const sh=new T.Mesh(new T.PlaneGeometry(3.5,1.914),new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,transparent:true}));sh.customDepthMaterial=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:sT,alphaTest:.5,side:T.DoubleSide});sh.position.y=.957;sh.castShadow=true;sc.add(sh);
const U=1.75/100;
function room(s,t,u,chars){winM.map=season(s.win||'night');key.intensity=s.key||42;hemi.intensity=(s.hemi||1.25)*1.55;
 const k=ease(u),L=(a,b)=>a.map((v,i)=>v+(b[i]-v)*k),p=L(s.cam[0],s.cam2?s.cam2[0]:s.cam[0]),q=L(s.cam[1],s.cam2?s.cam2[1]:s.cam[1]);
 cam.position.set(...p);cam.up.set(s.roll||0,1,0);cam.lookAt(...q);cam.updateMatrixWorld();
 sg.clearRect(0,0,512,280);for(const ch of chars){sg.save();sg.translate(256+(ch.X||0)/U*2.56,280);sg.scale(2.56,2.56);drawChar(sg,ch);sg.restore();}sT.needsUpdate=true;sh.rotation.y=Math.atan2(cam.position.x,cam.position.z)*.3;
 gl.render(sc,cam);x.drawImage(gl.domElement,0,0);}
const pr=(X,Y,Z=0)=>{const v=new T.Vector3(X,Y,Z).project(cam);return[(v.x+1)*W/2,(1-v.y)*H/2];};
const at=(ch,f)=>{const a=pr(ch.X||0,0),b=pr(ch.X||0,1.75),s=Math.hypot(b[0]-a[0],b[1]-a[1])/100;x.save();x.translate(a[0]+(ch.jx||0),a[1]);x.rotate(Math.atan2(b[0]-a[0],a[1]-b[1]));x.scale(s,s);f(x);x.restore();return{a,s};};
// ---------- overlays ----------
function txt(l1,l2,o={}){const t=o.t??1,pop=1+.22*(1-out(t/.13));x.save();x.translate(W/2,o.y||250);x.scale(pop,pop);x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';
 const ln=(s,y,sz,c)=>{x.font=`${sz}px Anton`;let w=x.measureText(s).width;if(w>930){sz*=930/w;x.font=`${sz}px Anton`;}x.shadowColor='rgba(0,0,0,.65)';x.shadowBlur=22;x.shadowOffsetY=8;x.lineWidth=sz*.17;x.strokeStyle='#0c0a12';x.strokeText(s,0,y);x.shadowColor='transparent';x.fillStyle=c;x.fillText(s,0,y);};
 if(l2){ln(l1,0,o.s1||122,o.c1||'#fff');ln(l2,(o.s1||122)*.58+(o.s2||138)*.62,o.s2||138,o.c2||'#ffc94d');}else ln(l1,20,o.s1||140,o.c1||'#fff');x.restore();}
function hud(day,n,tot='/ 150',gold){x.save();x.translate(36,1500);x.fillStyle='rgba(20,18,30,.78)';x.beginPath();x.roundRect(0,0,318,172,24);x.fill();x.textBaseline='alphabetic';x.fillStyle='#e8e4ee';x.font='30px Anton';x.letterSpacing='2px';x.fillText(day,28,48);x.letterSpacing='0px';x.fillStyle=gold?'#ffc94d':'#fff';x.font='74px Anton';x.fillText(n,28,126);const w=x.measureText(n).width;if(tot){x.fillStyle='#b9b3c6';x.font='34px Anton';x.fillText(tot,46+w,124);}
 x.fillStyle='rgba(255,255,255,.2)';x.fillRect(28,146,262,7);x.fillStyle=gold?'#ffc94d':'#f08a3c';x.fillRect(28,146,262*clamp((+String(n).replace(',',''))/(tot?150:54750)),7);x.restore();}
function vig(k=.72){const g=x.createRadialGradient(W/2,H*.5,H*.24,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(8,4,18,0)');g.addColorStop(1,`rgba(8,4,18,${k})`);x.fillStyle=g;x.fillRect(0,0,W,H);const d=x.createLinearGradient(0,0,0,560);d.addColorStop(0,'rgba(8,6,20,.6)');d.addColorStop(1,'rgba(8,6,20,0)');x.fillStyle=d;x.fillRect(0,0,W,560);}
const tint=(c,a,m='source-over')=>{x.save();x.globalCompositeOperation=m;x.globalAlpha=a;x.fillStyle=c;x.fillRect(0,0,W,H);x.restore();};
function rays(cx,cy,a,t){x.save();x.globalCompositeOperation='screen';x.translate(cx,cy);x.rotate(t*.25);for(let i=0;i<14;i++){x.rotate(TAU/14);const g=x.createLinearGradient(0,0,0,-1500);g.addColorStop(0,`rgba(255,214,130,${a})`);g.addColorStop(1,'rgba(255,214,130,0)');x.fillStyle=g;x.beginPath();x.moveTo(-10,0);x.lineTo(-130,-1500);x.lineTo(130,-1500);x.lineTo(10,0);x.fill();}x.restore();}
function anger(X,Y,s,t){x.save();x.translate(X,Y);x.scale(s*(1+.12*Math.sin(t*22)),s*(1+.12*Math.sin(t*22)));x.strokeStyle='#f0323c';x.lineWidth=11;x.lineCap='round';for(let i=0;i<4;i++){x.rotate(Math.PI/2);x.beginPath();x.moveTo(12,40);x.quadraticCurveTo(14,14,40,12);x.stroke();}x.restore();}
const[oC,og]=mk(W,H);
function ghost(ch,col,a){const A=pr(ch.X||0,0),b=pr(ch.X||0,1.75),s=Math.hypot(b[0]-A[0],b[1]-A[1])/100;og.clearRect(0,0,W,H);og.save();og.translate(A[0],A[1]);og.scale(s,s);drawChar(og,ch);og.restore();og.globalCompositeOperation='source-in';og.fillStyle=col;og.fillRect(0,0,W,H);og.globalCompositeOperation='source-over';x.save();x.globalAlpha=a;x.shadowColor=col;x.shadowBlur=45;x.drawImage(oC,0,0);x.restore();}
// rep curve: fast up, slow down
const rep=(p,lo=.2,hi=1.5)=>{p=((p%1)+1)%1;const k=p<.45?ease(p/.45):1-ease((p-.45)/.55);return lo+(hi-lo)*k;};
const sk=(t,a)=>a*Math.sin(t*95)+a*.6*Math.sin(t*61+1);
function fibreShot(t,u,grow){const g=x.createLinearGradient(0,0,W,H);g.addColorStop(0,'#2a0410');g.addColorStop(1,'#4b0a14');x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(W/2,H/2);x.rotate(.2);x.scale(1.25+u*.1,1.25+u*.1);seed=5;const th=grow?150+50*out(u*1.6):150;
 for(let i=-7;i<8;i++){const y=i*172,z=Math.sin(t*9+i)*3;const q=x.createLinearGradient(0,y-th/2,0,y+th/2);const C=grow?['#7a2a12','#ffb04a','#fff0b0','#f58a2c','#6a1a10']:['#4a0712','#e0473f','#ff9c84','#b5222c','#3d0510'];C.forEach((c,k)=>q.addColorStop(k/4,c));x.fillStyle=q;x.beginPath();x.roundRect(-1000,y-th/2+z,2000,th,70);x.fill();
  for(let k=0;k<62;k++){const X=-1000+k*33+((t*(grow?40:90))%33);x.strokeStyle=grow?'rgba(140,50,10,.28)':'rgba(70,0,12,.3)';x.lineWidth=8;x.beginPath();x.moveTo(X,y-th*.46+z);x.quadraticCurveTo(X+12,y+z,X,y+th*.46+z);x.stroke();}
  for(let k=0;k<5;k++){x.strokeStyle='rgba(255,225,190,.28)';x.lineWidth=3;const yy=y-th*.3+k*th*.15+z;x.beginPath();x.moveTo(-1000,yy);x.lineTo(1000,yy);x.stroke();}
  if(!grow&&i%2===0){const X=-260+rnd()*520,w=70*out(u*2)+10;x.fillStyle='#2a0410';x.beginPath();x.moveTo(X-w,y-th/2);for(let k=0;k<=8;k++)x.lineTo(X-w*(k%2?.2:1)-10,y-th/2+k*th/8+z);for(let k=8;k>=0;k--)x.lineTo(X+w*(k%2?.2:1)+10,y-th/2+k*th/8+z);x.fill();}}
 x.restore();x.save();x.globalCompositeOperation='screen';for(let i=0;i<34;i++){const X=rnd()*W,Y=(rnd()*H-t*260*(.4+rnd())+H*9)%H;x.fillStyle=grow?'rgba(255,225,130,.9)':'rgba(255,120,70,.75)';x.beginPath();x.arc(X,Y,2+rnd()*6,0,TAU);x.fill();}x.restore();vig(.8);
 // inset
 x.save();x.translate(810,1330);x.beginPath();x.arc(0,0,190,0,TAU);x.fillStyle='#2c4c55';x.fill();x.clip();x.translate(0,345);x.scale(4.9,4.9);drawChar(x,{g:grow?.6:0,a:rep(t/BEAT/1),face:grow?'flat':'scream',heat:1,sweat:grow?0:t*2});x.restore();x.strokeStyle='#fff';x.lineWidth=9;x.beginPath();x.arc(810,1330,190,0,TAU);x.stroke();}
// ---------- shots (beats) ----------
const front=[[0,1.25,4.5],[0,1.05,0]],B=b=>b*BEAT;
const shots=[
{b:0,e:4,win:'night',cam:[[.35,1.15,4.55],[0,1.13,0]],cam2:[[.1,1.15,4.0],[0,1.13,0]],draw(t,u){const a=rep(t/B(2)+.1,.16,.34),c={g:0,a,face:'flat',bottles:false,look:.3};const w={g:1,a:a+.12,face:'flat',bottles:false,look:.3};room(this,t,u,[c]);ghost({...w,g:clamp(.55+.45*out(u*2.4))},'#ffc94d',.5+.12*Math.sin(t*9));at(c,g=>drawChar(g,c));vig();
  const J=pose({g:1}),L=pr(-.33,1.13),R=pr(.33,1.13),k=12*Math.sin(t*12);x.save();x.strokeStyle='#ffc94d';x.lineWidth=17;x.lineCap='round';x.lineJoin='round';x.shadowColor='#0c0a12';x.shadowBlur=14;for(const[P,s]of[[L,-1],[R,1]]){const X=P[0]+s*(42+k);x.beginPath();x.moveTo(X,P[1]);x.lineTo(X+s*105,P[1]);x.moveTo(X+s*66,P[1]-38);x.lineTo(X+s*105,P[1]);x.lineTo(X+s*66,P[1]+38);x.stroke();}x.restore();txt('HOW TO GET','WIDER SHOULDERS',{s1:118,s2:158,y:215});}},
{b:4,e:7,win:'autumn',cam:[[-1.25,.75,4.5],[.05,1.13,0]],cam2:[[-1.0,.75,4.25],[.05,1.13,0]],draw(t,u){const l=t-B(4),c={g:0,a:rep(l/B(1.5),.2,1.48),face:'grit',look:-.5,heat:.9,sweat:l*1.3,shakeLines:1,tilt:sk(t,.03),jx:sk(t,3)};room(this,t,u,[c]);at(c,g=>drawChar(g,c));vig();anger(830,610,1,t);txt('BOTTLE RAISES','5 X 30. EVERY DAY.',{t:l,s1:130,s2:108});hud('DAY 1 / 365',1+Math.floor(l/B(1.5)));}},
{b:7,e:9,win:'autumn',cam:[[.45,1.2,1.9],[.17,1.24,0]],cam2:[[.4,1.2,1.65],[.17,1.22,0]],draw(t,u){const l=t-B(7),c={g:0,a:rep(l/B(2)+.12,.5,1.45),face:'scream',heat:1,sweat:l*2,tilt:sk(t,.035),jx:sk(t,7)};room(this,t,u,[c]);const q=at(c,g=>drawChar(g,c));tint('#ff2a1c',.3,'multiply');tint('#ff3a20',.16+.08*Math.sin(t*16));vig(.6);const J=pose(c)[1],X=q.a[0]+(J.sx+3)*q.s,Y=q.a[1]+(J.sy+2)*q.s;for(const k of[0,.5]){const p=(l*1.7+k)%1;x.strokeStyle=`rgba(255,70,50,${1-p})`;x.lineWidth=13*(1-p)+3;x.beginPath();x.arc(X,Y,90+230*p,0,TAU);x.stroke();}txt('SHOULDERS','ON FIRE.',{t:l,s1:140,s2:140,c1:'#ff6350',c2:'#ff6350'});hud('DAY 1 / 365',74+Math.floor(u*3));}},
{b:9,e:11,win:'night',key:12,hemi:.5,cam:[[0,1.15,2.75],[0,1.16,0]],cam2:[[0,1.15,2.3],[0,1.14,0]],draw(t,u){const l=t-B(9),c={g:.25,a:rep(l/B(2)+.05,.35,1.35),mode:'xray',pulse:Math.sin(t*14)};room(this,t,u,[c]);tint('#0a1c4a',.5);const q=at(c,g=>drawChar(g,c));const X=(l/B(2))*1500-200;x.save();x.globalCompositeOperation='screen';const g=x.createLinearGradient(X-130,0,X+10,0);g.addColorStop(0,'rgba(90,220,255,0)');g.addColorStop(1,'rgba(190,245,255,.75)');x.fillStyle=g;x.fillRect(X-130,0,140,H);x.restore();vig(.6);txt('SIDE DELTS','= YOUR WIDTH.',{t:l,s1:140,s2:130,c1:'#7fdcff',c2:'#fff'});}},
{b:11,e:12,draw(t,u){fibreShot(t,u,false);txt('EVERY REP ...',null,{t:t-B(11),c1:'#ff6350',s1:150});}},
{b:12,e:13,draw(t,u){fibreShot(t,u,true);txt('GROWS BACK','THICKER.',{t:t-B(12),s1:140,s2:160});}},
...[['30',.22,'snow',88,[[1.3,1.2,4.4],[0,1.13,0]],'grit'],['90',.45,'spring',119,[[-1.2,1.5,4.4],[0,1.13,0]],'flat'],['180',.7,'summer',138,[[.9,.55,4.4],[0,1.15,0]],'flat']].map(([d,g,win,n,cm,face],i)=>({b:13+i,e:14+i,win,cam:cm,key:46,hemi:1.25+i*.25,draw(t,u){const l=t-B(13+i),c={g,a:rep(l/B(1)+.1,.3,1.5),face,look:cm[0][0]>0?.5:-.5,heat:.75,sweat:i<1?l*2:0,tilt:i<1?sk(t,.02):0};room(this,t,u,[c]);at(c,G=>drawChar(G,c));vig(.65);txt('DAY '+d,['STILL SHAKING.','WIDER.','EVEN WIDER.'][i],{t:l,s1:165,s2:112});hud(`DAY ${d} / 365`,n+Math.floor(u*3));}})),
{b:16,e:18,win:'gold',key:55,hemi:1.7,cam:[[0,.6,5],[0,1.17,0]],cam2:[[0,.7,4.5],[0,1.17,0]],draw(t,u){const l=t-B(16),c={g:1,a:.25+1.25*ease(u*1.05),face:'flat',heat:.55};room(this,t,u,[c]);rays(W/2,800,.2*u,t);at(c,G=>drawChar(G,c));tint('#ffb04a',.07);vig(.6);txt('DAY 365.','LAST REP ...',{t:l,s1:165,s2:118,c1:'#ffc94d',c2:'#fff'});hud('DAY 365 / 365',149);}},
{b:18,e:19.5,win:'gold',key:50,hemi:1.5,cam:[[0,.7,4.5],[0,1.17,0]],cam2:[[0,.7,4.35],[0,1.17,0]],draw(t,u){const l=t-B(18),c={g:1,a:1.5,face:'flat',gold:true,glow:20};room(this,0,u,[c]);x.save();x.globalCompositeOperation='saturation';x.fillStyle='#777';x.fillRect(0,0,W,H);x.restore();tint('#0a0812',.5);rays(W/2,830,.3,t);ghost(c,'#ffc94d',.9);at(c,G=>drawChar(G,c));vig(.5);x.strokeStyle='#fff';x.lineWidth=12;x.strokeRect(26,26,W-52,H-52);txt('REP #54,750.',null,{t:l,s1:165,c1:'#ffc94d'});hud('TOTAL REPS','54,750','',true);tint('#fff',.9*(1-out(l/.22)));}},
{b:19.5,e:22.01,win:'gold',key:50,hemi:1.6,cam:[[0,1.1,4.7],[0,1.1,0]],cam2:[[0,1.1,4.35],[0,1.1,0]],draw(t,u){const l=t-B(19.5),b=.02*Math.sin(t*6),a={X:-.47,g:0,a:.17+b,face:'grit',bottles:false,look:.4},c={X:.45,g:1,a:.32+b,face:'smile',bottles:false,look:-.4};room(this,t,u,[a,c]);ghost(a,'#5fd6ff',.8);at(a,G=>drawChar(G,a));at(c,G=>drawChar(G,c));vig(.6);for(const[q,s,col]of[[a,'DAY 1','#7fdcff'],[c,'DAY 365','#ffc94d']]){const p=pr(q.X,-.13);x.font='64px Anton';x.textAlign='center';x.lineWidth=14;x.strokeStyle='#0c0a12';x.lineJoin='round';x.strokeText(s,p[0],p[1]+30);x.fillStyle=col;x.fillText(s,p[0],p[1]+30);}x.textAlign='left';txt('HOW WIDE','CAN YOU GET?',{t:l,s1:140,s2:140});}}];
window.DUR=DUR;window.renderAt=t=>{x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;const s=shots.find(s=>t>=B(s.b)-1e-6&&t<B(s.e)-1e-6)||shots.at(-1),l=t-B(s.b),u=clamp(l/B(s.e-s.b));
 x.save();if(l<.1&&s.b){const k=1+.07*(1-l/.1);x.translate(W/2,H/2);x.scale(k,k);x.translate(-W/2,-H/2);}s.draw(t,u);x.restore();if(l<.07&&s.b)tint('#fff',.28*(1-l/.07));};
document.fonts.load('40px Anton').then(()=>{window.ready=true;});

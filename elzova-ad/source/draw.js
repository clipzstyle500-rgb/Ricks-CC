const W=1080,H=1920,OUT='#2a1140';let c,IM={},T=0;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k;
const eo=x=>1-Math.pow(1-cl(x),3),eio=x=>{x=cl(x);return x*x*(3-2*x)};
const pop=(t,d=0,k=.38)=>{let x=cl((t-d)/k);if(x<=0)return 0;const s=1.9;x-=1;return x*x*((s+1)*x+s)+1};
const S=Math.sin,C=Math.cos,PI=Math.PI,rad=d=>d*PI/180;
const rnd=i=>{const x=S(i*127.1+3.7)*43758.5;return x-Math.floor(x)};
function at(x,y,r,s,f){if(s===0)return;c.save();c.translate(x,y);c.rotate(rad(r||0));if(Array.isArray(s))c.scale(s[0],s[1]);else c.scale(s,s);f();c.restore()}
function lg(x0,y0,x1,y1,...st){const g=c.createLinearGradient(x0,y0,x1,y1);st.forEach((q,i)=>Array.isArray(q)?g.addColorStop(q[0],q[1]):g.addColorStop(i/(st.length-1),q));return g}
function rg(x,y,r,...st){const g=c.createRadialGradient(x,y,0,x,y,r);st.forEach((q,i)=>g.addColorStop(i/(st.length-1),q));return g}
function fs(f,lw=7,st=OUT){if(f){c.fillStyle=f;c.fill()}if(lw){c.lineWidth=lw;c.strokeStyle=st;c.lineJoin='round';c.lineCap='round';c.stroke()}}
function rr(x,y,w,h,r,f,lw=7,st=OUT){c.beginPath();c.roundRect(x,y,w,h,r);fs(f,lw,st)}
function circ(x,y,r,f,lw=0,st=OUT,ry){c.beginPath();c.ellipse(x,y,r,ry||r,0,0,7);fs(f,lw,st)}
function line(pts,w,col){c.beginPath();pts.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));fs(null,w,col)}
function sh(on,b=40,y=24,a=.35){c.shadowColor=on?`rgba(30,5,60,${a})`:'transparent';c.shadowBlur=on?b:0;c.shadowOffsetY=on?y:0}
function txt(s,x,y,sz,f='#fff',st,lw=0,al='center'){c.font=`700 ${sz}px Fredoka`;c.textAlign=al;c.textBaseline='middle';c.lineJoin='round';if(st){c.lineWidth=lw;c.strokeStyle=st;c.strokeText(s,x,y)}c.fillStyle=f;c.fillText(s,x,y)}
// ---------- backgrounds
function bg(a,b,kind,col='rgba(255,255,255,.13)'){c.fillStyle=lg(0,-300,0,H+300,a,b);c.fillRect(-400,-400,W+800,H+800);c.fillStyle=col;c.strokeStyle=col;
 if(kind=='stripe')for(let i=-3;i<9;i++)c.fillRect(i*240+((T*20)%240),-400,120,H+800);
 if(kind=='ray')at(540,960,T*7,1,()=>{for(let i=0;i<14;i++){c.beginPath();c.moveTo(0,0);c.arc(0,0,1700,i*PI/7,i*PI/7+PI/14);c.fill()}});
 if(kind=='ring')for(let i=0;i<7;i++){c.lineWidth=44;c.beginPath();c.arc(540,960,(i*210+T*70)%1470,0,7);c.stroke()}
 if(kind=='dot')for(let i=-1;i<8;i++)for(let j=-2;j<14;j++)circ(i*180+(j%2?90:0),j*160+(T*24)%320,34,col);
 if(kind=='diag')at(540,960,-24,1,()=>{for(let i=-8;i<9;i++)c.fillRect(-1700,i*260+(T*30)%260,3400,120)});
 if(kind=='tile'){c.lineWidth=7;for(let i=-2;i<9;i++)line([[i*160,-400],[i*160,H+400]],7,col);for(let j=-2;j<16;j++)line([[-400,j*160],[W+400,j*160]],7,col)}
 if(kind=='star')for(let i=0;i<34;i++)star(rnd(i)*W,rnd(i+50)*1300,(8+rnd(i+9)*20)*(.6+.4*S(T*4+i)),'#fff');
 c.fillStyle=rg(540,1000,1100,'rgba(255,255,255,.28)','rgba(255,255,255,0)');c.fillRect(-400,-400,W+800,H+800)}
function star(x,y,r,f='#fff'){if(r<=0)return;c.beginPath();for(let i=0;i<8;i++){const q=i%2?r*.2:r,a=i*PI/4-PI/2;c.lineTo(x+C(a)*q,y+S(a)*q)}c.closePath();c.fillStyle=f;c.fill()}
function sparks(x,y,w,h,n,t,sd=0){for(let i=0;i<n;i++){const p=(t*1.1+rnd(i+sd))%1;star(x+(rnd(i+sd+7)-.5)*w,y+(rnd(i+sd+19)-.5)*h,46*S(p*PI)*(.5+rnd(i+3)),i%3?'#fff':'#ffe98a')}}
function heart(x,y,s,f='#ff4f86',lw=6,st='#fff',r=0){at(x,y,r,s,()=>{c.beginPath();c.moveTo(0,34);c.bezierCurveTo(-64,-10,-40,-52,-14,-44);c.bezierCurveTo(-4,-41,0,-32,0,-26);c.bezierCurveTo(0,-32,4,-41,14,-44);c.bezierCurveTo(40,-52,64,-10,0,34);fs(f,lw,st)})}
// ---------- props
const COL=[['#ff8a5c','#e2471f'],['#ffd34d','#e99b0b'],['#37d6b5','#0f9a83'],['#5aa8ff','#2061d6'],['#b07bff','#6b34d4']];
function mas(x,y,s,r,i){const[a,b]=COL[i%5];at(x,y,r,s,()=>{sh(1,24,12,.3);rr(-46,-250,92,240,[40,40,8,8],lg(-46,0,46,0,a,'#fff8',a,b));sh(0);
 rr(-46,0,92,270,[8,8,26,26],lg(-46,0,46,0,b,a,b,b));rr(-52,-22,104,34,8,lg(-52,0,52,0,'#ffe7a0','#fff6d6','#d99a2b'));
 c.fillStyle='rgba(255,255,255,.5)';c.beginPath();c.roundRect(-30,30,12,170,6);c.fill();
 if(i%2)for(let k=0;k<4;k++)circ(12,-205+k*48,9,'rgba(255,255,255,.7)');else{c.save();c.beginPath();c.roundRect(-42,-246,84,220,36);c.clip();for(let k=0;k<5;k++)line([[-60,-190+k*60],[60,-240+k*60]],11,'rgba(255,255,255,.45)');c.restore()}})}
function masWand(x,y,s,dir,i=0){at(x,y,dir,s,()=>{// tip at origin, handle along +x
 rr(330,-14,130,28,6,'#b9b6c9',6);rr(450,-44,330,88,[10,40,40,10],lg(0,-44,0,44,COL[i][0],COL[i][1]));rr(440,-50,34,100,8,'#ffdf8a',6);
 for(let k=0;k<46;k++){const q=k*7.4,h=30+18*S(q/330*PI)+5*S(k*2.3);line([[q,-h],[q+9,h]],7,k%2?'#17101f':'#352a45')}})}
function pimg(n,x,y,h,r=0,s=1){const i=IM[n],w=h*i.width/i.height;at(x,y,r,s,()=>{sh(1,46,30,.42);c.drawImage(i,-w/2,-h/2,w,h);sh(0)})}
const tube=(x,y,h,r=0,s=1)=>pimg('tube',x,y,h,r,s);
function shine(x,y,h,r,k){if(k<=0||k>=1)return;const w=h*.1414;at(x,y,r,1,()=>{c.beginPath();c.roundRect(-w*.47,-h*.497,w*.94,h*.994,w*.1);c.clip();c.globalAlpha=.75;at(0,mix(-h*.7,h*.7,k),-30,1,()=>{c.fillStyle=lg(0,-70,0,70,'rgba(255,255,255,0)','#fff','rgba(255,255,255,0)');c.fillRect(-h,-70,2*h,140)});c.globalAlpha=1})}
function wand(x,y,s,dir){const i=IM.wand;at(x,y,dir-106.4,s,()=>{sh(1,30,18,.35);c.drawImage(i,-543,-41);sh(0)})}
function pill(s,x,y,sz=54,f='#fff',tc='#4a1c8c',k=1){at(x,y,0,k,()=>{c.font=`700 ${sz}px Fredoka`;const w=c.measureText(s).width+sz*1.1;sh(1,20,10,.25);rr(-w/2,-sz*.8,w,sz*1.6,sz*.8,f,0);sh(0);txt(s,0,3,sz,tc)})}
function badge(n,x,y,s,i){at(x,y,0,s,()=>{sh(1,40,24,.35);circ(0,0,200,'#fff');sh(0);circ(0,0,178,rg(-60,-70,330,COL[i][0],COL[i][1]));circ(-80,-100,44,'rgba(255,255,255,.45)',0,0,26);txt(n,0,12,250,'#fff',COL[i][1],22)})}
function X(x,y,s){at(x,y,0,s,()=>{for(const[w,f]of[[74,'#fff'],[48,'#ee1f4b']]){line([[-80,-80],[80,80]],w,f);line([[80,-80],[-80,80]],w,f)}})}
function chk(x,y,s){at(x,y,0,s,()=>{circ(0,0,62,'#20c987',9,'#fff');line([[-27,2],[-6,24],[30,-20]],15,'#fff')})}
function arrow(x,y,s,r=0){at(x,y,r,s,()=>{sh(1,30,16,.35);c.beginPath();[[-55,-150],[55,-150],[55,10],[125,10],[0,150],[-125,10],[-55,10]].forEach(p=>c.lineTo(...p));c.closePath();fs(lg(0,-150,0,150,'#ffe25c','#ff8a1f'),20,'#fff');sh(0)})}
function bottle(x,y,s,r,label,f1,f2,cap='#fff'){at(x,y,r,s,()=>{sh(1,30,16,.3);rr(-60,-250,120,90,18,cap);sh(0);rr(-130,-170,260,430,[80,80,34,34],lg(-130,0,130,0,f1,'#ffffffcc',f1,f2));rr(-130,-40,260,180,0,'#fff',5);txt(label,0,52,label.length>8?42:58,f2)})}
function jar(x,y,s,label,f1,f2){at(x,y,0,s,()=>{sh(1,30,16,.3);rr(-150,-60,300,210,[20,20,60,60],lg(-150,0,150,0,f1,'#ffffffbb',f1,f2));sh(0);rr(-165,-120,330,76,20,'#fff');txt(label,0,50,58,f2)})}
// ---------- eye & face
const SK=['#c98a5e','#b06f46','#8c4f2f'];
const bz=(p,u)=>{const v=1-u;return[0,1].map(i=>v*v*v*p[0][i]+3*v*v*u*p[1][i]+3*v*u*u*p[2][i]+u*u*u*p[3][i])};
function eye(x,y,s,o={}){const op=cl(o.open??1),len=o.len??44,n=o.n??17,th=o.th??7,lc=o.lc||'#20121f';
 const L=[-300,30],R=[300,0],up=[L,[-190,mix(120,-205,op)],[150,mix(130,-215,op)],R],lo=[L,[-150,150],[170,140],R];
 at(x,y,0,[s*(o.flip?-1:1),s],()=>{
 c.beginPath();c.moveTo(-310,-70);c.bezierCurveTo(-180,-265,160,-275,318,-90);fs(null,9,SK[2]);
 if(op>.04){c.save();c.beginPath();c.moveTo(...L);c.bezierCurveTo(...up[1],...up[2],...R);c.bezierCurveTo(...lo[2],...lo[1],...L);c.closePath();c.fillStyle='#fff';c.fill();c.clip();
  const lx=(o.look||0)*70,ly=(o.lookY||0)*50-8;circ(lx,ly,128,rg(lx,ly,130,'#ffc56b','#a85a1e','#4b220c'),8,'#2d1408');for(let k=0;k<30;k++){const a=k*PI/15;line([[lx+C(a)*66,ly+S(a)*66],[lx+C(a)*116,ly+S(a)*116]],4,'rgba(255,214,140,.35)')}
  circ(lx,ly,60,'#120807');circ(lx-46,ly-52,34,'#fff');circ(lx+44,ly+42,14,'#fff');c.fillStyle=lg(0,-150,0,-20,'rgba(60,20,60,.45)','rgba(60,20,60,0)');c.fillRect(-310,-200,620,190);c.restore()}
 c.beginPath();c.moveTo(...L);c.bezierCurveTo(...lo[1],...lo[2],...R);fs(null,op>.04?6:0.01,'#7a3d2a');
 c.beginPath();c.moveTo(...L);c.bezierCurveTo(...up[1],...up[2],...R);fs(null,o.liner??14,lc);
 const dn=op<.35;for(let i=0;i<n;i++){const u=.05+.92*i/(n-1),[px,py]=bz(up,u),l=len*(.8+.4*rnd(i+4)),a=dn?mix(PI*.68,PI*.32,u):mix(-PI*.72,-PI*.2,u),ex=px+C(a)*l,ey=py+S(a)*l;
  c.beginPath();c.moveTo(px-th*.6,py);c.quadraticCurveTo(px+C(a)*l*.6,py+S(a)*l*.45+(dn?8:0),ex+(u-.4)*l*.35,ey);c.quadraticCurveTo(px+C(a)*l*.6+th,py+S(a)*l*.4,px+th*.6,py);c.fillStyle=lc;c.fill()}
 if(!o.nobrow){c.beginPath();c.moveTo(-320,-265);c.bezierCurveTo(-180,-375,120,-405,345,-285);c.bezierCurveTo(120,-345,-160,-300,-300,-225);c.closePath();fs('#3a1d17',5,'#2a130f')}})}
function skin(){c.fillStyle=lg(0,0,W,H,'#e0a478','#c4835a');c.fillRect(-400,-400,W+800,H+800);circ(850,1500,420,rg(850,1500,420,'rgba(236,72,92,.45)','rgba(236,72,92,0)'));at(930,1370,-25,1,()=>circ(0,0,130,'rgba(255,255,255,.35)',0,0,30))}
const blink=t=>{const p=(t+.6)%2.2;return p<.16?Math.abs(p-.08)/.08:1};
function girl(x,y,s,t,o={}){at(x,y+S(t*2.5)*6,o.r||0,s,()=>{const hair=lg(0,-420,0,420,'#5a2b45','#2b1230');
 for(let i=0;i<16;i++){const a=PI*.86+i/15*PI*1.28;circ(C(a)*300,S(a)*320-40,120+12*S(i*2),hair,9)}circ(0,-60,310,hair);
 rr(-70,200,140,260,30,SK[1],8);c.beginPath();c.moveTo(-420,900);c.bezierCurveTo(-420,480,-260,430,-90,410);c.quadraticCurveTo(0,500,90,410);c.bezierCurveTo(260,430,420,480,420,900);c.closePath();fs(lg(0,400,0,900,'#ffd34d','#f59d17'),9);
 circ(-252,30,46,SK[0],8);circ(252,30,46,SK[0],8);circ(-262,95,20,'#ffe28a',5);circ(262,95,20,'#ffe28a',5);
 c.beginPath();c.moveTo(-250,-60);c.bezierCurveTo(-250,190,-130,300,0,300);c.bezierCurveTo(130,300,250,190,250,-60);c.bezierCurveTo(250,-260,-250,-260,-250,-60);fs(lg(-200,-200,200,300,'#e2a87d','#c4835a'),9);
 for(const q of[-1,1])circ(q*160,110,70,rg(q*160,110,70,'rgba(236,72,92,.6)','rgba(236,72,92,0)'));
 const b=o.closed?0:blink(t);for(const q of[-1,1])eye(q*115,0,.27,{open:b*(o.op??1),len:o.len??40,n:11,th:9,look:(o.look||0)*q,flip:q<0,nobrow:1});
 for(const q of[-1,1])at(q*115,-92,q*(o.mood=='sad'?14:o.mood=='happy'?-3:4),1,()=>{c.beginPath();c.moveTo(-68,8);c.quadraticCurveTo(0,-26,68,6);fs(null,17,'#3a1d17')});
 c.beginPath();c.moveTo(-20,95);c.quadraticCurveTo(0,112,20,95);fs(null,8,SK[2]);
 if(o.mood=='happy'){c.beginPath();c.moveTo(-78,165);c.quadraticCurveTo(0,180,78,165);c.quadraticCurveTo(0,275,-78,165);fs('#fff',9,'#8d2440')}else{c.beginPath();c.moveTo(-52,200);c.quadraticCurveTo(0,o.mood=='sad'?165:192,52,200);fs(null,13,'#8d2440')}
 for(let i=0;i<7;i++){const a=PI*1.16+i/6*PI*.68;circ(C(a)*245,S(a)*215-15,72,hair,7)}for(let i=1;i<6;i++){const a=PI*1.16+i/6*PI*.68;circ(C(a)*238,S(a)*228-32,58,hair)}
 at(-200,-230,-15,1,()=>{heart(0,0,1.5,'#ff5a8f',7,OUT)})})}
// lid with upright lashes. returns fn(u)->point on lash line
function lid(x,y,w,o={}){const h=o.h??120,p=[[x-w/2,y+h],[x-w*.25,y-h*.35],[x+w*.25,y-h*.35],[x+w/2,y+h]];
 c.beginPath();c.moveTo(...p[0]);c.bezierCurveTo(...p[1],...p[2],...p[3]);c.lineTo(x+w/2,H+500);c.lineTo(x-w/2,H+500);c.closePath();fs(lg(0,y,0,y+700,'#dc9d70','#b56f47'),0);
 c.beginPath();c.moveTo(x-w*.42,y+h+190);c.quadraticCurveTo(x,y+130,x+w*.42,y+h+190);fs(null,9,'rgba(140,79,47,.5)');
 const n=o.n??30,L=o.len??260;for(let i=0;i<n;i++){const u=.08+.84*i/(n-1),[px,py]=bz(p,u),l=L*(.72+.4*rnd(i+2)),sway=o.sway?o.sway(px):0,a=-PI/2+(u-.5)*1.1+(rnd(i+31)-.5)*(o.mess??.25)+sway,ex=px+C(a)*l,ey=py+S(a)*l,th=o.th??10;
  c.beginPath();c.moveTo(px-th,py+6);c.quadraticCurveTo(px+C(a)*l*.5-th*.6-(u-.5)*40,py+S(a)*l*.55,ex,ey);c.quadraticCurveTo(px+C(a)*l*.5+th*.6-(u-.5)*40,py+S(a)*l*.5,px+th,py+6);c.fillStyle='#21121f';c.fill()}
 c.beginPath();c.moveTo(...p[0]);c.bezierCurveTo(...p[1],...p[2],...p[3]);fs(null,20,'#2b1722');return u=>bz(p,u)}
function gel(P,u0,u1){if(u1<=u0)return;for(const[w,col,dy]of[[46,'rgba(190,236,255,.72)',0],[10,'#fff',-9]]){c.beginPath();for(let k=0;k<=24;k++){const q=P(mix(u0,u1,k/24));c.lineTo(q[0],q[1]+dy+S(k*1.7)*3)}fs(null,w,col)}}
function hairBack(x,y,s,t,o={}){at(x,y,0,s,()=>{rr(-330,420,660,900,140,'#ffd34d',8);const g=lg(0,-400,0,600,o.c1||'#6b3554',o.c2||'#3a1838'),f=o.fr||0;
 c.beginPath();c.moveTo(-290,560);c.bezierCurveTo(-370,-120,-300,-420,0,-420);c.bezierCurveTo(300,-420,370,-120,290,560);for(let i=0;i<=16;i++)c.lineTo(290-i*36.2,(i%2?620:560)+f*60*S(i*3+t*3));c.closePath();fs(g,9);
 for(let i=-7;i<8;i++){c.beginPath();c.moveTo(i*8,-405);for(let k=1;k<=12;k++){const v=k/12;c.lineTo(i*38*Math.pow(v,.45)+f*16*v*S(k*2.4+i),-405+v*960)}fs(null,i%3?5:9,i%3?'rgba(20,0,25,.35)':'rgba(255,255,255,.17)')}
 if(f)for(let i=0;i<14*f;i++){const q=rnd(i)>.5?1:-1,yy=-250+i*58;c.beginPath();c.moveTo(q*300,yy);c.quadraticCurveTo(q*(370+30*rnd(i)),yy-30,q*(350+60*rnd(i+3)),yy+40);fs(null,6,o.c2||'#3a1838')}})}
function bill(x,y,s,r){at(x,y,r,s,()=>{rr(-150,-74,300,148,14,lg(0,-74,0,74,'#7be08c','#2fa85a'));rr(-126,-52,252,104,10,null,5,'#c9f7cf');circ(0,0,42,'#d8fadd');txt('$',0,4,66,'#23894a')})}
function sun(x,y,s){at(x,y,T*20,s,()=>{for(let i=0;i<12;i++)at(0,0,i*30,1,()=>{c.beginPath();c.moveTo(-24,-150);c.lineTo(0,-205);c.lineTo(24,-150);fs('#ffe25c',0)});circ(0,0,130,rg(-30,-30,170,'#fff2a0','#ffb21f'),7,'#e78a0c')})}
function moon(x,y,s){at(x,y,0,s,()=>{circ(0,0,130,rg(-30,-30,170,'#fffbe0','#e9d79a'),7,'#b9a464');circ(-40,20,28,'#d9c583');circ(45,-40,18,'#d9c583');circ(40,55,14,'#d9c583')})}

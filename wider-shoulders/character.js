// Original front-view puppet. Units: feet at y=0, head top near y=-100.
const INK='#15121c', TAU=Math.PI*2;
const lerp=(a,b,t)=>a+(b-a)*t;
function capsule(x1,y1,r1,x2,y2,r2){ // tapered limb
  const p=new Path2D(),a=Math.atan2(y2-y1,x2-x1),d=Math.hypot(x2-x1,y2-y1)||1,b=Math.acos(Math.max(-1,Math.min(1,(r1-r2)/d)));
  p.arc(x1,y1,r1,a+b,a-b+TAU);p.arc(x2,y2,r2,a-b,a+b);p.closePath();return p;}
function ell(x,y,rx,ry,rot=0){const p=new Path2D();p.ellipse(x,y,rx,ry,rot,0,TAU);return p;}
function poly(pts){const p=new Path2D();const n=pts.length;for(let i=0;i<n;i++){const a=pts[i],b=pts[(i+1)%n],m=[(a[0]+b[0])/2,(a[1]+b[1])/2];i?p.quadraticCurveTo(a[0],a[1],m[0],m[1]):p.moveTo(m[0],m[1]);}
  p.quadraticCurveTo(pts[0][0],pts[0][1],(pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2);p.closePath();return p;}
function sharp(pts){const p=new Path2D();pts.forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();return p;}
function group(c,paths,fill,lw=1.5,ink=INK){c.lineJoin='round';c.strokeStyle=ink;c.lineWidth=lw*2;paths.forEach(p=>c.stroke(p));c.fillStyle=fill;paths.forEach(p=>c.fill(p));}
function fibres(c,x1,y1,x2,y2,w,base,line,n=9){ // spindle muscle with striations
  const a=Math.atan2(y2-y1,x2-x1),L=Math.hypot(x2-x1,y2-y1);c.save();c.translate(x1,y1);c.rotate(a);
  const q=new Path2D();q.moveTo(0,0);q.bezierCurveTo(L*.25,-w*1.3,L*.7,-w*1.2,L,0);q.bezierCurveTo(L*.7,w*1.2,L*.25,w*1.3,0,0);
  const g=c.createLinearGradient(0,-w,0,w);g.addColorStop(0,base[0]);g.addColorStop(.45,base[1]);g.addColorStop(1,base[2]);
  c.fillStyle=g;c.fill(q);c.clip(q);c.lineWidth=.22;
  for(let i=0;i<n;i++){const k=(i+.5)/n*2-1;c.strokeStyle=i%2?line:'rgba(60,0,10,.55)';c.beginPath();c.moveTo(0,0);c.bezierCurveTo(L*.25,k*w*1.3,L*.7,k*w*1.2,L,0);c.stroke();}
  c.restore();}
export function pose(o){const {g=0,a=.2,look=0}=o,sx=9.5+4.6*g,sy=-63.5+(o.shrug||0)*-2,J={};
  for(const s of[-1,1]){const A=a+(s>0?(o.tilt||0):-(o.tilt||0)),ex=s*(sx+Math.sin(A)*14.5),ey=sy+Math.cos(A)*14.5,B=A-.16,hx=ex+s*Math.sin(B)*13.5,hy=ey+Math.cos(B)*13.5;J[s]={sx:s*sx,sy,ex,ey,hx,hy,A};}return J;}
export function drawChar(c,o){
  const {g=0,look=0,face='grit',mode='skin',heat=0,bottles=true}=o,J=pose(o),x=mode==='xray',gold=o.gold;
  const skin=x?'rgba(16,34,66,.93)':(()=>{const q=c.createLinearGradient(-18,0,20,0);q.addColorStop(0,'#f3ebe4');q.addColorStop(.55,'#ddd5d6');q.addColorStop(1,'#a9a4bd');return q;})();
  const ink=x?'#55e4ff':INK,lw=x?.55:1.35;
  c.save();if(x){c.shadowColor='#27c8ff';c.shadowBlur=o.glow||38;}
  const ur=lerp(2.9,4.3,g),dr=lerp(3.5,6.5,g),fr=lerp(2.6,3.5,g),tr=lerp(4.3,5.8,g);
  // legs
  for(const s of[-1,1])group(c,[capsule(s*4.4,-33,tr,s*5.4,-17,3.6),capsule(s*5.4,-17,3.7,s*5.8,-4,2.6),ell(s*7.2,-2.4,4.6,2.4)],skin,lw,ink);
  if(!x){c.strokeStyle='rgba(60,45,80,.35)';c.lineWidth=.5;for(const s of[-1,1]){c.beginPath();c.arc(s*5.4,-16.5,2,.4,2.6);c.stroke();}}
  // torso
  const sw=lerp(9.5,14.3,g),lat=lerp(8.2,12.6,g),top=J[1].sy;
  const torso=poly([[-sw,top-2.5],[-3,top-4],[3,top-4],[sw,top-2.5],[lat+.6,top+10],[7.6,-42],[7.6,-34],[-7.6,-34],[-7.6,-42],[-lat-.6,top+10]]);
  const neck=capsule(0,-74,lerp(3,4,g),0,-63,lerp(3.4,5.2,g));
  group(c,[neck,torso],skin,lw,ink);
  if(!x){ // tank top
    c.save();c.clip(torso);const q=c.createLinearGradient(-12,0,14,0);q.addColorStop(0,'#f0ab35');q.addColorStop(.6,'#d8902a');q.addColorStop(1,'#9c5b2c');
    const tk=new Path2D();const k=sw*.62;tk.moveTo(-k,top-6);tk.lineTo(-k*.52,top-6);tk.quadraticCurveTo(0,top+7,k*.52,top-6);tk.lineTo(k,top-6);tk.quadraticCurveTo(k*.92,top+6,sw+2,top+10);tk.lineTo(20,-30);tk.lineTo(-20,-30);tk.lineTo(-sw-2,top+10);tk.quadraticCurveTo(-k*.92,top+6,-k,top-6);
    c.fillStyle=q;c.fill(tk);c.strokeStyle=INK;c.lineWidth=1;c.stroke(tk);
    c.strokeStyle='rgba(90,40,20,.55)';c.lineWidth=.6;c.lineCap='round';
    if(g>.25){c.globalAlpha=Math.min(1,g);c.beginPath();c.moveTo(-lat*.72,top+9);c.quadraticCurveTo(-3,top+13,0,top+10);c.quadraticCurveTo(3,top+13,lat*.72,top+9);c.stroke();}
    c.beginPath();c.moveTo(-5,-45);c.lineTo(-2,-43);c.moveTo(5.5,-47);c.lineTo(2.5,-44);c.stroke();c.restore();
  }
  // shorts
  const shorts=sharp([[-7.9,-40],[7.9,-40],[10,-25.5],[1,-25],[0,-30],[-1,-25],[-10,-25.5]]);
  group(c,[shorts],x?'rgba(10,26,54,.9)':'#2b2a3a',lw,ink);
  if(!x){c.strokeStyle='#d8902a';c.lineWidth=.9;c.beginPath();c.moveTo(-8.4,-36);c.lineTo(-9.6,-27);c.moveTo(8.4,-36);c.lineTo(9.6,-27);c.stroke();}
  // arms
  for(const s of[-1,1]){const j=J[s];
    if(bottles){c.save();if(x)c.globalAlpha=.55;c.translate(j.hx,j.hy);const b=new Path2D();b.roundRect(-2.7,-7.2,5.4,14,1.6);const cap=new Path2D();cap.roundRect(-1.3,-10,2.6,3.2,.5);
      group(c,[cap],'#e4573d',1,ink);group(c,[b],'#7cc7dc',1,ink);c.fillStyle='rgba(255,255,255,.55)';c.fillRect(-1.7,-5.4,1,10);c.fillStyle='#f4f1e6';c.fillRect(-2.7,-2.6,5.4,5);c.restore();}
    const parts=[ell(j.sx+s*.3,j.sy+1.6,dr,dr*1.02),capsule(j.sx,j.sy+1.4,ur*1.08,j.ex,j.ey,ur*.86),capsule(j.ex,j.ey,fr,j.hx,j.hy,fr*.72),ell(j.hx,j.hy,3.1,2.9)];
    group(c,parts,skin,lw,ink);
    if(!x){c.strokeStyle='rgba(50,35,70,.55)';c.lineWidth=.45;c.lineCap='round';for(const d of[-1,0,1]){c.beginPath();c.moveTo(j.hx-1.3,j.hy+d*1.3);c.lineTo(j.hx+1.3,j.hy+d*1.3);c.stroke();}
      const mx=j.sx+Math.sin(j.A)*s*7.4,my=j.sy+1.4+Math.cos(j.A)*7.4;
      if(heat||gold){c.globalAlpha=gold?1:heat;const B=gold?['#ffe9a0','#ffc23d','#c67812']:['#ff8a70','#ef2f2f','#a50d1d'];fibres(c,j.sx-s*dr*.55,j.sy-1,mx+s*.6,my+.3,dr*.62,B,gold?'rgba(255,250,210,.9)':'rgba(255,190,170,.8)');c.globalAlpha=1;}
      if(g>.3&&!heat){c.globalAlpha=(g-.2)*.7;c.beginPath();c.arc(j.sx,j.sy+1.6,dr*.95,s>0?.5:Math.PI-1.5,s>0?1.5:Math.PI-.5);c.stroke();c.globalAlpha=1;}}
  }
  if(x){ // anatomy
    c.shadowBlur=12;const bone='#d8f6ff';
    const B=(x1,y1,x2,y2,r)=>{c.strokeStyle=bone;c.lineCap='round';c.lineWidth=r;c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();c.fillStyle=bone;for(const q of[[x1,y1],[x2,y2]]){c.beginPath();c.arc(q[0],q[1],r*.82,0,TAU);c.fill();}};
    for(let y=-70;y<-37;y+=2.5){c.fillStyle=bone;c.beginPath();c.roundRect(-1.2,y,2.4,1.7,.4);c.fill();}
    c.strokeStyle=bone;c.lineWidth=.75;for(let i=0;i<6;i++){const w=(lat-.8)*(1-Math.abs(i-2.2)*.09);for(const s of[-1,1]){c.beginPath();c.moveTo(0,top+1+i*2.6);c.bezierCurveTo(s*w,top-1+i*2.6,s*w,top+3+i*2.6,s*w*.35,top+4.6+i*2.6);c.stroke();}}
    B(-1,top-1,-sw+1,top-1.4,.8);B(1,top-1,sw-1,top-1.4,.8);
    c.beginPath();c.ellipse(-3,-37,3.6,2.6,.5,0,TAU);c.moveTo(6.6,-37);c.ellipse(3,-37,3.6,2.6,-.5,0,TAU);c.stroke();
    const red=['#ff9a80','#cf2f38','#6d0c1e'],hot=['#fff0a8','#ff8a1f','#d4260f'],wl='rgba(255,215,190,.75)';
    for(const s of[-1,1]){const j=J[s];B(s*4.3,-34,s*5.4,-17,1.3);B(s*5.4,-16.4,s*5.8,-4,1);
      fibres(c,s*4.2,-34,s*5.3,-18,3.3,red,wl);fibres(c,s*5.8,-15,s*5.8,-5,1.8,red,wl,6);
      B(j.sx,j.sy+1.2,j.ex,j.ey,1.2);B(j.ex,j.ey,j.hx,j.hy,.9);
      fibres(c,s*1,top+5,j.sx+Math.sin(j.A)*s*3,j.sy+3,lerp(3.4,5,g),red,wl,12);
      fibres(c,j.sx+Math.sin(j.A)*s*3,j.sy+1+Math.cos(j.A)*3,j.ex,j.ey,ur*.72,red,wl);fibres(c,j.ex,j.ey,j.hx,j.hy,fr*.66,red,wl,7);
      c.save();c.shadowColor='#ff7a1a';c.shadowBlur=60*(.6+.4*(o.pulse||0));const ux=Math.sin(j.A)*s,uy=Math.cos(j.A);
      fibres(c,j.sx-s*dr*.9,j.sy-1.2,j.sx+ux*9.5,j.sy+1.4+uy*9.5,dr*.86,hot,'rgba(255,250,200,.95)',15);c.restore();}
  }
  c.restore();
  // head
  c.save();c.translate(look*1.2,o.headDy||0);c.rotate(o.headRot||0);
  const hy=-84;if(x){c.shadowColor='#27c8ff';c.shadowBlur=30;}
  group(c,[ell(0,hy,12.6,12)],skin,lw,ink);
  if(!x){c.save();c.clip(ell(0,hy,12.6,12));c.fillStyle='rgba(95,75,120,.22)';c.beginPath();c.ellipse(-4,hy-4,14.5,13.5,0,0,TAU);c.rect(40,hy-40,-80,80);c.fill('evenodd');c.restore();}
  const H=[];const spikes=[[-14.5,-79],[-17.6,-83],[-14.8,-87],[-18,-92.5],[-12.6,-94.5],[-13,-101],[-6.5,-99],[-3,-105],[1.5,-99.6],[8,-103.5],[8.6,-97.5],[15.4,-98.5],[13.9,-92],[18.2,-88.5],[14.8,-85],[16.4,-79.5],[12.6,-82.5],[10.4+look,-77.6],[7+look,-84],[3.4+look,-78.8],[.2+look,-84.6],[-4+look,-78],[-7+look,-84],[-10.6+look,-77.8]];
  const hair=sharp(spikes);const hg=c.createLinearGradient(-12,-104,12,-78);hg.addColorStop(0,'#a3283a');hg.addColorStop(.5,'#6f1a2d');hg.addColorStop(1,'#3b0f24');
  group(c,[hair],x?'rgba(20,70,110,.95)':hg,lw,ink);
  if(x){c.shadowBlur=14;c.fillStyle='#d8f6ff';c.beginPath();c.ellipse(0,-87,8.6,8,0,0,TAU);c.fill();c.beginPath();c.roundRect(-4.8,-82,9.6,7.4,2);c.fill();c.shadowBlur=0;c.fillStyle='#123055';for(const s of[-1,1]){c.beginPath();c.ellipse(s*3.5,-86,2.4,2.7,0,0,TAU);c.fill();}c.beginPath();c.moveTo(0,-83);c.lineTo(-1,-81);c.lineTo(1,-81);c.fill();c.strokeStyle='#123055';c.lineWidth=.5;c.beginPath();c.moveTo(-4,-77.8);c.lineTo(4,-77.8);for(let i=-2;i<=2;i++){c.moveTo(i*1.5,-79.4);c.lineTo(i*1.5,-76.2);}c.stroke();}
  if(!x){c.strokeStyle='rgba(255,150,140,.5)';c.lineWidth=.8;c.lineCap='round';for(const q of[[-9,-96,-7,-90],[-1,-100,0,-93],[8,-97,7,-91]]){c.beginPath();c.moveTo(q[0],q[1]);c.quadraticCurveTo(q[0]-1,(q[1]+q[3])/2,q[2],q[3]);c.stroke();}
    const m=look*3.2;c.strokeStyle=INK;c.fillStyle=INK;
    if(face==='grit'){const p=new Path2D();p.roundRect(m-4.2,-78.4,8.4,4.3,1.2);c.fillStyle='#fff';c.fill(p);c.lineWidth=1;c.stroke(p);c.lineWidth=.45;c.beginPath();c.moveTo(m-4.2,-76.2);c.lineTo(m+4.2,-76.2);for(let i=-2;i<=2;i++){c.moveTo(m+i*1.45,-78.4);c.lineTo(m+i*1.45,-74.1);}c.stroke();}
    else if(face==='scream'){const p=ell(m,-76.2,3.3,3.6);c.fillStyle='#4a0e1c';c.fill(p);c.save();c.clip(p);c.fillStyle='#e2596a';c.beginPath();c.ellipse(m,-73.2,2.6,1.9,0,0,TAU);c.fill();c.fillStyle='#fff';c.fillRect(m-3,-80.2,6,1.5);c.restore();c.lineWidth=1;c.stroke(p);}
    else if(face==='smile'){c.lineWidth=1;c.lineCap='round';c.beginPath();c.arc(m,-77.4,2.9,.25,2.9);c.stroke();c.fillStyle='rgba(240,110,110,.45)';for(const s of[-1,1]){c.beginPath();c.ellipse(m*.6+s*7.6,-77,1.9,1.1,0,0,TAU);c.fill();}}
    else {c.lineWidth=1;c.lineCap='round';c.beginPath();c.moveTo(m-2.4,-76);c.lineTo(m+2.4,-76);c.stroke();}
    if(o.sweat){for(const [dx,dy,ph] of[[-15,-80,0],[15.5,-84,.45],[17,-74,.75]]){const k=((o.sweat+ph)%1),yy=dy+k*9;c.globalAlpha=1-k*.8;const d=new Path2D();d.moveTo(dx,yy-3);d.quadraticCurveTo(dx+2.2,yy+.6,dx,yy+1.3);d.quadraticCurveTo(dx-2.2,yy+.6,dx,yy-3);c.fillStyle='#74cdf6';c.fill(d);c.lineWidth=.45;c.strokeStyle='#1d5f8a';c.stroke(d);}c.globalAlpha=1;}
  }
  c.restore();
  if(o.shakeLines){c.strokeStyle='rgba(255,255,255,.85)';c.lineWidth=.8;c.lineCap='round';for(const s of[-1,1]){const j=J[s];for(const k of[0,1]){c.beginPath();c.arc(j.ex,j.ey,8+k*2.4,s>0?-1.5:Math.PI+.9,s>0?-.9:Math.PI+1.5);c.stroke();}}}
  return J;
}

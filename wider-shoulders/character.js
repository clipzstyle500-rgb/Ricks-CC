// Original 3D cartoon character: ink outline, toon shading, two-bone IK arms/legs, individually modelled fingers.
import * as T from 'three';
import {mesh} from './sdf.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),mix=(a,b,t)=>a+(b-a)*t,TAU=Math.PI*2,PIH=Math.PI/2;
const VS=`varying vec3 vN,vP,vW,vNo;void main(){vP=position;vNo=normal;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const COMMON=`varying vec3 vN,vP,vW,vNo;uniform vec3 base,shade,tint;uniform float fade;
vec3 toon(vec3 b,vec3 s){vec3 n=normalize(vN);vec3 v=normalize(cameraPosition-vW);float d=dot(n,normalize(vec3(.45,.72,.55)))*.5+.5;vec3 c=mix(s,b,smoothstep(.44,.80,d));c=mix(c*.80,c,smoothstep(.05,.45,d));c+=vec3(1.,.72,.42)*pow(1.-max(dot(n,v),0.),3.)*.16*smoothstep(.4,.9,d);return c*tint;}
vec4 out4(vec3 c){return vec4(pow(c,vec3(2.2)),1.);}`;
const mk=(base,shade,body='vec3 c=toon(base,shade);',un={},ex='')=>new T.ShaderMaterial({vertexShader:VS,fragmentShader:COMMON+ex+`void main(){${body} gl_FragColor=vec4(c,1.);}`,uniforms:{base:{value:new T.Color().setStyle(base,T.LinearSRGBColorSpace)},shade:{value:new T.Color().setStyle(shade,T.LinearSRGBColorSpace)},tint:{value:V(1,1,1)},fade:{value:1},...un}});
const SK=['#f6eee6','#a79cc0'];
const ink=new T.ShaderMaterial({side:T.BackSide,vertexShader:`uniform float w;void main(){vec4 p=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);p.xyz+=n*w*(.45+.14*-p.z);gl_Position=projectionMatrix*p;}`,fragmentShader:`uniform vec3 col;void main(){gl_FragColor=vec4(col,1.);}`,uniforms:{w:{value:.0135},col:{value:V(.065,.05,.10)}}});
const FIB=`uniform vec3 S,E;uniform float side,heat,gold;
vec4 muscle(vec3 p){vec3 ax=E-S;float L=length(ax);vec3 d=ax/L;float h=dot(p-S,d);vec3 r=p-S-d*h;vec3 o=vec3(side,1.,0.);o=normalize(o-d*dot(o,d));vec3 q=cross(d,o);float t=(h/L+.3)/1.0;float a=atan(dot(r,q)*side,dot(r,o))-.5;if(t<0.||t>1.)return vec4(0.);float w=1.6*pow(sin(3.1416*pow(t,.8)),.62);float k=abs(a)/max(w,.001);float m=1.-smoothstep(.86,.97,k);float ln=.5+.5*cos(a/max(w,.05)*34.);
 vec3 lo=mix(vec3(.58,.04,.07),vec3(.75,.36,.03),gold),hi=mix(vec3(1.,.33,.27),vec3(1.,.83,.32),gold);vec3 c=mix(lo,hi,.35+.65*ln);c=mix(c,hi*1.15,.35*pow(sin(3.1416*t),2.)*(1.-k));c*=mix(.62,1.,1.-smoothstep(.7,.95,k));return vec4(c,m);}`;
const armMat=s=>mk(...SK,`vec3 c=toon(base,shade);vec4 m=muscle(vP);vec3 mc=m.rgb*(.72+.28*toon(vec3(1.),vec3(.6)));c=mix(c,mc,m.a*heat);`,{S:{value:V(0,0,0)},E:{value:V(0,1,0)},side:{value:s},heat:{value:0},gold:{value:0}},FIB);
const torsoMat=()=>mk('#f2ab32','#a4562c',`vec3 sk=toon(vec3(.965,.933,.902),vec3(.655,.612,.753)),tk=toon(base,shade);
 float nk=length(vec2(vP.x/(.082+.02*g),(vP.y-.535)/(vP.z>0.?.135:.075)))-1.;float ah=(abs(vP.x)-(.135+.05*g));float sk1=min(nk*.09,-min(ah,vP.y-.475));float e=sk1;vec3 c=e<0.?sk:tk;c=mix(vec3(.10,.07,.12),c,smoothstep(.0035,.0075,abs(e)));
 if(e>0.){float wr=(1.-smoothstep(.0015,.005,abs(vP.y-.10-abs(vP.x)*.45)))*step(.05,abs(vP.x))*step(0.,vP.z);float w2=(1.-smoothstep(.0015,.0045,abs(vP.y-.30+abs(vP.x)*.5)))*step(.075,abs(vP.x))*step(0.,vP.z);c=mix(c,c*.68,max(wr,w2));}
 for(int i=0;i<2;i++){vec3 q=vP-(i==0?aS:bS),D=i==0?aD:bD;float h=clamp(dot(q,D),0.,.06);float d=length(q-D*h)-dr;c=mix(vec3(.10,.07,.12),c,smoothstep(.007,.0105,d));}`,{g:{value:0},dr:{value:.06},aS:{value:V(0,0,0)},bS:{value:V(0,0,0)},aD:{value:V(0,1,0)},bD:{value:V(0,1,0)}},'uniform float g,dr;uniform vec3 aS,bS,aD,bD;');
const shortMat=()=>mk('#34344a','#1c1a2e',`vec3 c=toon(base,shade);float s=smoothstep(.90,.93,abs(vNo.x));c=mix(c,toon(vec3(.95,.67,.2),vec3(.6,.33,.17)),s);`);
const fres=(col,a=1)=>new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:VS,fragmentShader:`varying vec3 vN,vP,vW,vNo;uniform vec3 col;uniform float a;void main(){float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vW)));gl_FragColor=vec4(col*(pow(f,2.4)*.85+.035)*a,1.);}`,uniforms:{col:{value:col},a:{value:a}}});
const muscMat=(lo,hi)=>new T.ShaderMaterial({vertexShader:`varying vec2 u;varying vec3 n;varying vec3 w;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,fragmentShader:`varying vec2 u;varying vec3 n,w;uniform vec3 lo,hi;uniform float glow;void main(){float s=.5+.5*cos(u.x*6.2832*17.);float f=max(dot(normalize(n),normalize(cameraPosition-w)),0.);float td=1.-smoothstep(.0,.13,min(u.y,1.-u.y));vec3 c=mix(lo,hi,(.25+.75*s)*(.35+.65*f));c=mix(c,vec3(.95,.9,.85),td*.75);c+=hi*glow*(.35+.65*f);gl_FragColor=vec4(c,1.);}`,uniforms:{lo:{value:lo},hi:{value:hi},glow:{value:0}}});
// ---- hands: fingers are separate shapes so the ink line separates them ----
const hands={};
function hand(type,s){const key=type+s;if(hands[key])return hands[key];const X=s,parts=[],r=.0128;
 parts.push([[-.024*X,.012,0,-.034*X,.078,0,.02,.0185,.02],[.022*X,.012,0,.035*X,.080,0,.02,.0185,.02],[0,-.02,0,0,.05,0,.030,.026,.03]]);
 const F={grip:[[.090,.006],[.128,-.026],[.117,-.074],[.080,-.088]],fist:[[.090,.006],[.122,-.020],[.108,-.056],[.070,-.052]],relax:[[.090,.002],[.128,-.008],[.156,-.030],[.168,-.050]],open:[[.090,.002],[.132,.004],[.164,.002],[.186,-.004]]}[type];
 [.0405,.0138,-.0130,-.0385].forEach((x,i)=>{const L=[.94,1.05,1,.84][i],sp=type==='open'?(x*.5):0,p=F.map(([y,z],k)=>[(x+sp*k*.35)*X,.088+(y-.088)*L,z*(i===3?.95:1)]);parts.push([0,1,2].map(k=>[...p[k],...p[k+1],r*(1-.05*k)*(i===3?.9:1),r*(.95-.05*k)*(i===3?.9:1),.006]));});
 const t={grip:[[.030,.020,-.006],[.056,.052,-.040],[.046,.078,-.078]],fist:[[.030,.020,-.006],[.054,.056,-.036],[.018,.086,-.068]],relax:[[.030,.018,0],[.060,.056,-.018],[.066,.092,-.030]],open:[[.030,.018,0],[.072,.050,-.004],[.096,.082,-.006]]}[type];
 parts.push([0,1].map(k=>[t[k][0]*X,t[k][1],t[k][2],t[k+1][0]*X,t[k+1][1],t[k+1][2],.0185-.0015*k,.017-.0015*k,.006]));
 return hands[key]=parts.map(p=>mesh(p,.0042));}
// ---- head ----
const headG=mesh([[0,-.012,0,0,.02,0,.205,.212,.02],[0,-.06,.03,0,-.06,.03,.155,.155,.08]],.016);
const hairG=(()=>{const p=[[0,.045,-.022,0,.045,-.022,.226,.226,.0],[0,-.05,-.075,0,0,-.07,.165,.19,.03]];
 const sp=(d,l,w,bend=[0,0,0])=>{const v=V(...d).normalize(),a=v.clone().multiplyScalar(.13),m=v.clone().multiplyScalar(.13+l*.55),b=v.clone().multiplyScalar(.13+l).add(V(...bend)),o=[0,.045,-.02];p.push([a.x,a.y+o[1],a.z+o[2],m.x,m.y+o[1],m.z+o[2],w,w*.62,.03],[m.x,m.y+o[1],m.z+o[2],b.x,b.y+o[1],b.z+o[2],w*.62,.004,.012]);};
 // crown sweeps to one side, like wind-blown locks
 for(const[x,y,z,l,w]of[[-.15,1,.35,.21,.10],[.45,1,.25,.20,.095],[-.7,.8,.2,.19,.095],[.95,.62,.15,.19,.09],[-.3,1,-.35,.21,.10],[.4,.95,-.45,.20,.10],[-.85,.55,-.45,.18,.09],[.85,.45,-.5,.18,.09],[0,.6,-1,.19,.10],[-1,.15,.05,.155,.085],[1,.1,.0,.155,.085],[-.8,-.1,-.6,.16,.085],[.8,-.15,-.6,.16,.085],[-.35,-.1,-1,.16,.09],[.35,-.15,-1,.16,.09],[0,-.55,-.9,.15,.08],[-.55,-.6,-.7,.15,.07],[.55,-.6,-.7,.15,.07]])sp([x,y,z],l,w,[.035,-.012,0]);
 p.push([0,-.16,.25,0,-.04,.27,.13,.118,-1],[.13,-.2,.2,.1,-.08,.24,.09,.092,-1],[-.13,-.2,.2,-.1,-.08,.24,.09,.092,-1]);
 // chunky fringe locks that cover the eyes
 for(const[x,l,w]of[[-.175,.165,.062],[-.092,.185,.066],[-.005,.165,.064],[.082,.195,.066],[.168,.165,.062]]){const z=Math.sqrt(.236**2-x*x);p.push([x*.5,.20,z*.45,x*.93,.085,z*.90,.04,w,.05],[x*.93,.085,z*.90,x+.022,.128-l,z*1.03,w*.95,.004,.014]);}
 return mesh(p,.0085);})();
const hairMat=()=>mk('#9c2338','#4a1230',`vec3 c=toon(base,shade);vec3 h=normalize(vec3(.3,.8,.5));float a=atan(vP.x,vP.z);float band=vP.y-.165-.018*sin(a*9.);float s=(1.-smoothstep(.006,.016,abs(band)))*step(.0,vNo.y+.2)*smoothstep(.1,.5,vN.y*.6+vN.z*.5+.2);c=mix(c,vec3(.86,.36,.38),s*.55);`);
const faces={};function face(n){if(faces[n])return faces[n];const c=document.createElement('canvas');c.width=768;c.height=480;const g=c.getContext('2d');g.translate(384,250);g.scale(1.45,1.45);g.lineCap=g.lineJoin='round';g.strokeStyle='#14101c';g.lineWidth=15;const E=(x,y,a,b)=>{g.beginPath();g.ellipse(x,y,a,b,0,0,TAU);};
 if(n==='grit'){g.beginPath();g.moveTo(-88,-40);g.quadraticCurveTo(0,-58,88,-40);g.quadraticCurveTo(104,4,84,40);g.quadraticCurveTo(0,56,-84,40);g.quadraticCurveTo(-104,4,-88,-40);g.fillStyle='#fff';g.fill();g.save();g.clip();g.lineWidth=7;g.beginPath();g.moveTo(-100,0);g.lineTo(100,0);for(let i=-3;i<=3;i++){g.moveTo(i*27,-60);g.lineTo(i*27,60);}g.stroke();g.restore();g.stroke;g.lineWidth=15;g.beginPath();g.moveTo(-88,-40);g.quadraticCurveTo(0,-58,88,-40);g.quadraticCurveTo(104,4,84,40);g.quadraticCurveTo(0,56,-84,40);g.quadraticCurveTo(-104,4,-88,-40);g.stroke();}
 if(n==='scream'||n==='pant'){const a=n==='pant'?48:72,b=n==='pant'?40:80;E(0,8,a,b);g.fillStyle='#4b0d1d';g.fill();g.save();g.clip();E(0,b*.85,a*.8,b*.5);g.fillStyle='#e8637a';g.fill();g.fillStyle='#fff';g.fillRect(-a,-b,2*a,b*.45);g.restore();E(0,8,a,b);g.stroke();}
 if(n==='laugh'){const P=()=>{g.beginPath();g.moveTo(-92,-34);g.quadraticCurveTo(0,-14,92,-34);g.quadraticCurveTo(80,78,0,78);g.quadraticCurveTo(-80,78,-92,-34);g.closePath();};P();g.fillStyle='#4b0d1d';g.fill();g.save();g.clip();E(0,76,56,36);g.fillStyle='#e8637a';g.fill();g.fillStyle='#fff';g.fillRect(-100,-40,200,30);g.restore();P();g.stroke();}
 if(n==='smile'){g.beginPath();g.moveTo(-70,-12);g.quadraticCurveTo(0,58,74,-18);g.stroke();}
 if(n==='flat'){g.beginPath();g.moveTo(-44,6);g.quadraticCurveTo(0,-2,46,8);g.stroke();}
 if(n==='wob'){g.beginPath();g.moveTo(-70,16);g.quadraticCurveTo(-46,-22,-22,6);g.quadraticCurveTo(0,34,24,4);g.quadraticCurveTo(48,-22,70,14);g.stroke();}
 if(n==='smile'||n==='laugh'){g.fillStyle='rgba(244,106,110,.5)';for(const s of[-1,1]){E(s*150,-44,34,19);g.fill();}}
 const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return faces[n]=t;}
const skullG=mesh([[0,.04,-.01,0,.04,-.01,.165,.165,.02],[0,-.07,.06,0,-.1,.07,.085,.07,.06],[.062,.01,.16,.062,.01,.2,.048,.055,-1],[-.062,.01,.16,-.062,.01,.2,.048,.055,-1],[0,-.045,.16,0,-.035,.2,.02,.012,-1]],.01);
function spindle(){const P=[];for(let i=0;i<=28;i++){const t=i/28;P.push(new T.Vector2(Math.max(.012,Math.pow(Math.sin(Math.PI*Math.pow(t,.9)),.85)),t));}return new T.LatheGeometry(P,40);}
const spG=spindle(),boneG=new T.CylinderGeometry(1,1,1,12),ballG=new T.SphereGeometry(1,16,12),UP=V(0,1,0);
const span=(m,a,b,w,w2=w)=>{const d=b.clone().sub(a),l=d.length();m.quaternion.setFromUnitVectors(UP,d.divideScalar(l));m.scale.set(w,l,w2);m.position.copy(m.userData.mid?a.clone().add(b).multiplyScalar(.5):a);};
export function bottleMesh(){const g=new T.Group();const body=new T.LatheGeometry([[0,0],[.030,0],[.036,.008],[.036,.05],[.032,.058],[.036,.066],[.036,.15],[.030,.172],[.014,.192],[.014,.2],[0,.2]].map(p=>new T.Vector2(...p)),28),cap=new T.CylinderGeometry(.019,.019,.026,20),lab=new T.CylinderGeometry(.0368,.0368,.05,28,1,true);
 for(const[G,b,s,y]of[[body,'#8fdcf0','#3d86b4',0],[cap,'#f2603f','#99283a',.21],[lab,'#fff6e2','#b9a9c0',.11]]){const m=new T.Mesh(G,mk(b,s));m.position.y=y;m.castShadow=true;g.add(m);if(G!==lab){const o=new T.Mesh(G,ink);o.position.y=y;g.add(o);}}{const q=new T.Mesh(new T.RingGeometry(.017,.022,28),new T.MeshBasicMaterial({color:'#2f6c98'}));q.rotation.x=PIH;q.position.y=-.0012;g.add(q);}g.children.forEach(c=>c.position.y-=.1);return g;}
function ik(a,t,l1,l2,pole){const d=t.clone().sub(a);let L=d.length();const m=(l1+l2)*.9985;if(L>m){d.multiplyScalar(m/L);L=m;}const u=d.clone().divideScalar(L),x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));const p=pole.clone().addScaledVector(u,-pole.dot(u)).normalize();return[a.clone().addScaledVector(u,x).addScaledVector(p,h),a.clone().add(d)];}
const ghostMat=()=>new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:VS,fragmentShader:`varying vec3 vN,vP,vW,vNo;uniform float a;void main(){float f=1.-abs(dot(normalize(vN),normalize(cameraPosition-vW)));gl_FragColor=vec4(mix(vec3(1.,.74,.16),vec3(1.,.93,.55),f),clamp(.34+.75*pow(f,1.6),0.,1.)*a);}`,uniforms:{a:{value:1}}});
export class Char{
 constructor(scene,mode='toon'){this.mode=mode;this.g=new T.Group();scene.add(this.g);this.parts={};this.cache={};this.extra=[];
  const X=mode==='xray',G=mode==='ghost';this.shell=X?fres(V(.10,.62,.95)):G?ghostMat():null;
  const add=(n,mat,geo,parent=this.g)=>{const m=new T.Mesh(geo||new T.BufferGeometry(),this.shell||mat);m.castShadow=!this.shell;parent.add(m);let o=null;{o=new T.Mesh(m.geometry,G?this.yl||(this.yl=(()=>{const c=ink.clone();c.uniforms={w:{value:.017},col:{value:V(1.,.78,.2)}};return c;})()):X?this.cy||(this.cy=(()=>{const c=ink.clone();c.uniforms={w:{value:.007},col:{value:V(.25,.85,1.)}};return c;})()):ink);parent.add(o);}return this.parts[n]={m,o,mat};};
  this.torso=new T.Group();this.head=new T.Group();this.g.add(this.torso,this.head);
  add('torso',torsoMat(),null,this.torso);add('shorts',shortMat());
  for(const s of[-1,1]){add('arm'+s,armMat(s));add('leg'+s,mk(...SK));const h=new T.Group();this.g.add(h);this['hand'+s]=h;const b=bottleMesh();b.rotation.z=Math.PI/2;b.position.set(0,.088,-.041);h.add(b);this['bot'+s]=b;if(this.shell)b.visible=false;}
  add('head',mk(...SK),headG,this.head);add('hair',hairMat(),hairG,this.head);
  if(X){this.parts.hair.m.material=fres(V(.05,.35,.6),.35);}
  if(!this.shell){const f=new T.Mesh(new T.SphereGeometry(.2205,48,32,Math.PI/2-.95,1.9,1.42,1.05),new T.MeshBasicMaterial({transparent:true,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-2}));f.scale.set(1,1,1);f.position.set(0,-.005,.012);this.head.add(f);this.face=f;}
  if(X){const red=muscMat(V(.35,.02,.05),V(.86,.2,.2)),hot=this.hot=muscMat(V(.85,.16,.02),V(1.,.62,.14)),bone=mk('#eafaff','#7fb4d8');this.mus=[...Array(18)].map((_,i)=>{const m=new T.Mesh(spG,i<2?hot:red);this.g.add(m);return m;});this.bones=[...Array(40)].map(()=>{const m=new T.Mesh(boneG,bone);m.userData.mid=1;this.g.add(m);return m;});this.balls=[...Array(20)].map(()=>{const m=new T.Mesh(ballG,bone);this.g.add(m);return m;});
   const sk=new T.Mesh(skullG,bone);this.head.add(sk);this.parts.hair.m.visible=false;this.parts.hair.o.position.z=-.13;{const dk=new T.MeshBasicMaterial({color:'#0b2a4a'});for(const q of[-1,1]){const e=new T.Mesh(ballG,dk);e.scale.set(.046,.052,.03);e.position.set(q*.062,.012,.142);this.head.add(e);}const n=new T.Mesh(new T.ConeGeometry(.018,.036,3),dk);n.position.set(0,-.048,.152);this.head.add(n);for(let i=-2;i<=2;i++){const b=new T.Mesh(new T.BoxGeometry(.005,.036,.012),dk);b.position.set(i*.019,-.100,.140-Math.abs(i)*.005);this.head.add(b);}const l=new T.Mesh(new T.BoxGeometry(.092,.005,.012),dk);l.position.set(0,-.100,.138);this.head.add(l);}for(let i=0;i<7;i++)for(const s of[-1,1]){const w=(.115+.02*Math.sin(i/6*Math.PI))*(i>5?.9:1),y=.43-i*.036;const c=new T.CatmullRomCurve3([V(0,y+.01,-.06),V(s*w*.75,y+.012,-.055),V(s*w,y-.012,.0),V(s*w*.72,y-.036,.062),V(s*.02,y-.03-(i>4?.02:0),.078)]);this.torso.add(new T.Mesh(new T.TubeGeometry(c,24,.0068,8),bone));}
   for(let i=0;i<15;i++){const v=new T.Mesh(new T.BoxGeometry(.034,.02,.036),bone);v.position.set(0,.03+i*.034,-.045);this.torso.add(v);}for(const s of[-1,1]){const p=new T.Mesh(new T.TorusGeometry(.046,.013,10,24),bone);p.position.set(s*.05,.0,0);p.rotation.y=s*.5;this.torso.add(p);}}
 }
 geo(n,key,f){const p=this.parts[n];if(this.cache[n]===key)return;this.cache[n]=key;p.m.geometry.dispose();p.m.geometry=f();if(p.o)p.o.geometry=p.m.geometry;}
 pose(o){const{g=0,X=0,yaw=0,hipY=.755,hipX=0,hipZ=0,pitch=0,roll=0,twist=0,heat=0,gold=0,tint}=o;this.g.position.set(X,0,0);this.g.rotation.y=yaw;
  const t=this.torso;t.position.set(hipX,hipY,hipZ);t.rotation.set(pitch,twist,roll,'YXZ');t.scale.set(1,1+(o.breath||0),1);t.updateMatrix();const loc=(x,y,z)=>V(x,y,z).applyMatrix4(t.matrix);
  const G=g.toFixed(2),sw=mix(.128,.178,g),sy=.435;
  this.geo('torso',G,()=>mesh([[-sw*.72,.40,0,sw*.72,.40,0,mix(.078,.098,g),mix(.078,.098,g),.03],[0,.05,0,0,.34,0,.102,mix(.105,.125,g),.06],[-sw*.95,.37,-.01,-.06,.12,0,mix(.055,.085,g),.05,.06],[sw*.95,.37,-.01,.06,.12,0,mix(.055,.085,g),.05,.06],[-.045,-.01,0,.045,-.01,0,.092,.092,.05],[0,.42,-.005,0,.60,.0,mix(.055,.072,g),mix(.046,.058,g),.05],[-sw*.85,.445,-.01,0,.50+.03*g,-.01,mix(.045,.065,g),.045,.04],[sw*.85,.445,-.01,0,.50+.03*g,-.01,mix(.045,.065,g),.045,.04],...(g>.2?[-1,1].map(s=>[s*.045,.375,.07,s*(sw*.72),.385,.055,.045*g,.04*g,.03]):[])],.0125,.84));
  this.parts.torso.mat.uniforms.g.value=g;
  const J=this.J={};
  const LG={},pt=(a,b,u,k=0,q=V(0,0,1))=>a.clone().lerp(b,u).addScaledVector(q,k),c=(a,b,r,r2,k)=>[a.x,a.y,a.z,b.x,b.y,b.z,r,r2,k];
  for(const s of[-1,1]){// legs
   const hp=V(hipX+s*.062,hipY-.045,hipZ),ft=V(...(o['f'+s]||[s*.095,.088,0])),[K,A]=ik(hp,ft,.335,.335,V(s*.28,0,1));
   const toe=A.clone().add(V(s*.035,-.032,.085));const lr=mix(.058,.070,g);this.geo('leg'+s,[G,...hp.toArray(),...K.toArray(),...A.toArray()].map(v=>(+v).toFixed(4)).join(),()=>mesh([c(hp,K,lr*1.12,.050,.03),c(K,A,.049,.037,.03),c(pt(K,A,.14,-.012,V(0,0,1)),pt(K,A,.45,-.016,V(0,0,1)),.050+.008*g,.040,.03),c(A.clone().add(V(0,-.028,-.012)),toe,.043,.041,.03)],.0135));
   LG[s]=[hp,K,A];}
  for(const s of[-1,1]){const[hp,K,A]=LG[s];const H=o['h'+s]||{},S=loc(s*(sw+.022+.012*g),sy+(o.shrug||0),-.005);const l1=.262,l2=.235,K1=H.raise===undefined?1:(H.k??(H.t||H.knee||H.local?1:0));let tA=null,tB=null;
   if(H.raise!==undefined){const a=H.raise,f=H.fwd??.16;tA=S.clone().add(V(s*Math.sin(a)*Math.cos(f),-Math.cos(a),Math.sin(a)*Math.sin(f)+.03).normalize().multiplyScalar((l1+l2)*.985));}
   if(H.t)tB=V(...H.t);if(H.knee)tB=K.clone().add(V(s*.012,.125,.034));if(H.local)tB=loc(...H.local);
   const tg=tA&&tB?tA.lerp(tB,K1):(tA||tB),pole=V(s*.2,.25,-1).lerp(V(...(H.pole||[s*.2,.25,-1])),K1);
   const[E,W]=ik(S,tg,l1,l2,pole);const d=E.clone().sub(S).normalize(),fd=W.clone().sub(E).normalize(),dr=mix(.060,.098,g),ur=mix(.043,.064,g);
   let bk=V(s,1,0);bk=bk.addScaledVector(d,-bk.dot(d)).normalize();const fr=d.clone().cross(bk).multiplyScalar(s),pt=(a,b,u,k=0,q=fr)=>a.clone().lerp(b,u).addScaledVector(q,k);
   this.geo('arm'+s,[G,...S.toArray(),...E.toArray(),...W.toArray()].map(v=>(+v).toFixed(4)).join(),()=>mesh([c(S,S.clone().addScaledVector(d,.05+.02*g),dr,dr*.93,.0),c(S,E,ur,.041+.006*g,.05),c(pt(S,E,.42,.012+.012*g),pt(S,E,.74,.012+.01*g),ur*.86,ur*.72,.03),c(pt(S,E,.4,-.012-.01*g),pt(S,E,.78,-.01),ur*.86,ur*.66,.03),c(E,W,.041+.005*g,.030,.03),c(pt(E,W,.12),pt(E,W,.45),.046+.012*g,.040+.006*g,.03)],.0118));
   {const q=this.parts.torso.mat.uniforms,inv=t.matrix.clone().invert(),l=S.clone().applyMatrix4(inv),e=E.clone().applyMatrix4(inv).sub(l).normalize();(s>0?q.aS:q.bS).value.copy(l);(s>0?q.aD:q.bD).value.copy(e);q.dr.value=dr;}const u=this.parts['arm'+s].mat.uniforms;u.S.value.copy(S);u.E.value.copy(E);u.heat.value=H.heat??heat;u.gold.value=gold;
   // hand frame: Y along fingers, Z back of hand, X towards thumb (mirrored)
   const B=V(s,1,0);if(H.back)B.lerp(V(...H.back),K1);const Y=fd.clone();if(H.dir)Y.lerp(V(...H.dir).normalize(),K1).normalize();B.addScaledVector(Y,-B.dot(Y)).normalize();const Xx=Y.clone().cross(B);const h=this['hand'+s];h.matrixAutoUpdate=true;h.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(Xx,Y,B));h.position.copy(W);h.scale.setScalar(H.size||1.18);
   const ty=H.type||'grip';if(h.userData.ty!==ty){h.userData.ty=ty;(h.userData.m||[]).forEach(m=>h.remove(m));h.userData.m=[];hand(ty,s).forEach(q=>{const m=new T.Mesh(q,this.shell||this.parts.head.mat);m.castShadow=!this.shell;h.add(m);h.userData.m.push(m);if(this.mode!=='toon'){const k=new T.Mesh(q,this.cy||this.yl);h.add(k);h.userData.m.push(k);}else{const k=new T.Mesh(q,this.inkH||(this.inkH=(()=>{const c=ink.clone();c.uniforms.w.value=.0098;return c;})()));h.add(k);h.userData.m.push(k);}});}
   this['bot'+s].visible=!this.shell&&!!H.bottle;
   J[s]={S,E,W,hp,K,A};}
  const a=J[1],b=J[-1];this.geo('shorts',[G,a.hp.toArray(),a.K.toArray(),b.K.toArray(),pitch].flat().map(v=>(+v).toFixed(4)).join(),()=>{const P=[];const w=loc(0,.055,0);P.push([w.x-.05,w.y,w.z,w.x+.05,w.y,w.z,.108,.108,0],[hipX-.05,hipY-.05,hipZ,hipX+.05,hipY-.05,hipZ,.108,.108,.05]);for(const q of[a,b]){const e=q.hp.clone().lerp(q.K,.56);P.push([q.hp.x,q.hp.y,q.hp.z,e.x,e.y,e.z,.088,.094+.008*g,.022]);const d=q.K.clone().sub(q.hp).normalize(),c1=e.clone().addScaledVector(d,.115),c2=e.clone().addScaledVector(d,.2);}return mesh(P,.0135);});
  const nk=loc(0,.56,.0);this.head.position.copy(nk).add(V(0,.168,.012));const h=o.head||{};this.head.rotation.set((h.pitch||0)+pitch*.5,(h.yaw||0),(h.roll||0)+roll*.5,'YXZ');
  // swing head centre with pitch
  this.head.position.add(V(0,-.06*Math.abs(pitch*.5+(h.pitch||0)),.12*Math.sin(pitch*.5+(h.pitch||0))));
  if(this.face){const f=face(o.face||'flat');if(this.face.material.map!==f){this.face.material.map=f;this.face.material.needsUpdate=true;}}
  if(tint)for(const k in this.parts){const u=this.parts[k].mat.uniforms.tint;if(u)u.value.set(...tint);}
  if(this.mus){let i=0,k=0,q=0;const Mu=(a,b,w,w2)=>span(this.mus[i++],a,b,w,w2),Bo=(a,b,w)=>{span(this.bones[k++],a,b,w);for(const e of[a,b]){const m=this.balls[q++];m.position.copy(e);m.scale.setScalar(w*1.7);}};
   for(const s of[-1,1]){const j=J[s],d=j.E.clone().sub(j.S);let bk=V(s,1,0);const dn=d.clone().normalize();bk.addScaledVector(dn,-bk.dot(dn)).normalize();Mu(j.S.clone().addScaledVector(bk,.022).addScaledVector(dn,-.055),j.S.clone().addScaledVector(d,.62).addScaledVector(bk,.014),mix(.046,.07,g),mix(.05,.075,g));}
   this.hot.uniforms.glow.value=o.glow||0;
   for(const s of[-1,1]){const j=J[s];Mu(j.S.clone().lerp(j.E,.12),j.E.clone().lerp(j.W,.08),.034);Mu(j.E.clone(),j.W.clone(),.028);Mu(loc(s*.01,.36,.055),loc(s*(sw+.01),.41,.03),.045,.06);Mu(j.hp.clone(),j.K.clone(),.05);Mu(j.K.clone(),j.A.clone().lerp(j.K,.25),.034);Mu(loc(s*.028,.05,.065),loc(s*.03,.28,.07),.026);
    Bo(j.S,j.E,.0115);Bo(j.E,j.W,.009);Bo(j.hp,j.K,.014);Bo(j.K,j.A,.011);Bo(loc(0,.455,.05),loc(s*sw,.455,.0),.0075);}[[this.mus,i],[this.bones,k],[this.balls,q]].forEach(([l,n])=>l.forEach((m,a)=>m.visible=a<n));}
 }
 world(v){this.g.updateMatrixWorld();return v.clone().applyMatrix4(this.g.matrixWorld);}
 set visible(v){this.g.visible=v;}
}
export {ink};

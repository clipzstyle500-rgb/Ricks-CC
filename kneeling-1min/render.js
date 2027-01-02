// node render.js            -> full video;  node render.js 0.5 2.1 -> stills at those seconds
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),{execFileSync}=require('child_process');
const FR=process.env.FR||'frames',FPS=60,N=Math.min(4,require('os').cpus().length),stills=process.argv.slice(2).map(Number);
const types={'.html':'text/html','.js':'text/javascript','.woff2':'font/woff2'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,path.normalize(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.setHeader('content-type',types[path.extname(f)]||'application/octet-stream');fs.createReadStream(f).pipe(r);}).listen(0);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});fs.rmSync(__dirname+'/'+FR,{recursive:true,force:true});fs.mkdirSync(__dirname+'/'+FR);
 const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto(`http://localhost:${srv.address().port}/index.html`);await p.waitForFunction('window.ready');return p;};
 const shot=async(p,t,i)=>{const d=await p.evaluate(t=>{renderAt(t);return document.getElementById('c').toDataURL('image/jpeg',.94)},t);fs.writeFileSync(`${__dirname}/${FR}/${String(i).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));};
 const t0=Date.now();
 if(stills.length){const p=await open();for(let i=0;i<stills.length;i++)await shot(p,stills[i],i);console.log('ms/frame',(Date.now()-t0)/stills.length);}
 else{const dur=await(await open()).evaluate('DUR'),R=(process.env.RANGE||'').split(',').map(Number),n=R[1]||Math.round(dur*FPS);let k=R[0]||0;await Promise.all([...Array(N)].map(async()=>{const p=await open();while(k<n){const i=k++;await shot(p,i/FPS,i);}}));console.log(n,'frames',(Date.now()-t0)/1e3,'s');if(!process.env.RANGE)
  execFileSync('ffmpeg',['-v','error','-y','-framerate',FPS,'-i',FR+'/%05d.jpg','-i','audio.wav','-vf',"curves=all='0/0 0.07/0.06 0.3/0.36 0.65/0.72 1/1',eq=saturation=1.12",'-c:v','libx264','-crf','21','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart','kneeling-1min-v2.mp4'],{cwd:__dirname});}
 await b.close();srv.close();})();

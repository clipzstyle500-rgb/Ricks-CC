const{chromium}=require('playwright'),fs=require('fs');(async()=>{const[,,mode,a,b,st]=process.argv;const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('http://localhost:8123/index.html');console.log('scenes',await p.evaluate(()=>ready));
if(mode=='prev'){const L=await p.evaluate(()=>SC.map((s,i)=>{const e=SC[i+1]?SC[i+1][0]:DUR;return[s[0]+(e-s[0])*.35,s[0]+(e-s[0])*.88]}).flat());let i=0;for(const t of L)fs.writeFileSync(`prev/${String(i++).padStart(3,'0')}.jpg`,Buffer.from(await p.evaluate(t=>shot(t,.8),t),'base64'))}
else for(let f=+a;f<+b;f+=+st)fs.writeFileSync(`fr/${String(f).padStart(5,'0')}.jpg`,Buffer.from(await p.evaluate(t=>shot(t),f/30),'base64'));
await br.close()})()

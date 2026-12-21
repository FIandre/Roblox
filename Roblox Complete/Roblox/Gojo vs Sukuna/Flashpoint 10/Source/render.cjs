// Dedicated offline renderer for this sample. node source/render.cjs WIDTH START-END [pass]
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),{spawn}=require('node:child_process'),crypto=require('node:crypto')
const root=path.resolve(__dirname,'..'),lib=path.resolve(root,'..','..'),work=path.join(root,'Build'),src=__dirname
const [width='1080',frames='0-2405',pass='proof']=process.argv.slice(2)
if(!/^\w+$/.test(pass))throw Error('invalid pass')
const list=frames.split(',').flatMap(q=>{let [a,b,s]=q.split('-').map(Number);return b==null?[a]:Array.from({length:1+Math.floor((b-a)/(s||1))},(_,k)=>a+k*(s||1))})
const out=path.join(work,'renders',pass)
fs.mkdirSync(out,{recursive:true})
const publicFiles={'three.js':path.join(lib,'Campus Animation/_Packages/jr_studio/engine/vendor/three/build/three.module.js')}
for(let f of fs.readdirSync(src))if(/\.(js|json|bin|png|jpg|webp|glb|obj|mtl)$/.test(f))publicFiles[f]=path.join(src,f)
for(let f of fs.readdirSync(__dirname))if(/\.(js|png|bin|json|glb)$/.test(f))publicFiles[f]=path.join(__dirname,f)
const token=crypto.randomBytes(12).toString('hex')
const html='<!DOCTYPE html><meta charset="utf-8"><body style="margin:0;background:black"><script type="module">'+
'const log=t=>fetch("./log",{method:"POST",body:String(t)});window.addEventListener("error",e=>log(e.message));console.error=(...a)=>log(a.join(" "));try{let mod=await import("./scene.js");let cv=await mod.start('+width+',"'+pass+'");let gl=cv.getContext("webgl2");let ex=gl.getExtension("WEBGL_debug_renderer_info");log(ex?gl.getParameter(ex.UNMASKED_RENDERER_WEBGL):"WebGL");async function upload(url,opts){for(let j=1;j<=6;j++){try{let r=await fetch(url,opts);if(r.ok)return await r.text()}catch(e){if(j===6)throw e}await new Promise(ok=>setTimeout(ok,250*j))}throw Error("frame "+url)}let pending=[];for(let f of '+JSON.stringify(list)+'){let info=mod.draw(f);let b=Uint8Array.fromBase64(cv.toDataURL("image/jpeg",.969).split(",")[1]);if(!b)throw Error("encode "+f);pending.push(upload("./img/"+f,{method:"POST",body:b,headers:{"X-Motion":JSON.stringify(info||{})}}));if(pending.length>=2)await pending.shift()}await Promise.all(pending);await fetch("./end")}catch(e){await log(e.message+" "+e.stack);await fetch("./fail")}</script>'
let browser,n=0,stamp=Date.now(),motion=fs.existsSync(path.join(out,'motion.json'))?JSON.parse(fs.readFileSync(path.join(out,'motion.json'))):{}
const server=http.createServer(async(req,res)=>{if(req.url.endsWith('/'))console.log('renderer ready')
let url=req.url.slice(token.length+2)
if(!req.url.startsWith('/'+token+'/'))return res.writeHead(404).end()
if(!url)return res.writeHead(200,{'Content-Type':'text/html'}).end(html)
if(Object.hasOwn(publicFiles,url))return res.writeHead(200,{'Content-Type':url.endsWith('js')?'text/javascript':'application/octet-stream'}).end(fs.readFileSync(publicFiles[url]))
if(req.method==='POST'){let chunks=[];for await (const c of req)chunks.push(c);let body=Buffer.concat(chunks)
if(url==='log'){console.log(body.toString().slice(0,5200));if(body.toString().includes('Shader Error'))process.exitCode=1}
if(/^img\/\d+$/.test(url)){let f=url.split('/')[1];motion[f]=JSON.parse(req.headers['x-motion']);fs.writeFileSync(path.join(out,f.padStart(4,'0')+'.jpg'),body);if(++n%120===0||n===1)console.log(pass,n,'/',list.length,((Date.now()-stamp)/1000).toFixed(1),'s')}
return res.end('ok')}
if(url==='end'||url==='fail'){fs.writeFileSync(path.join(out,'motion.json'),JSON.stringify(motion));console.log(url,n,pass);res.end();browser.kill();server.close();process.exitCode=url==='fail'||n!==list.length?1:process.exitCode||0;return}
res.writeHead(404).end()
})
server.keepAliveTimeout=120000;server.listen(0,'127.0.0.1',()=>{
const chrome='C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe'
browser=spawn(chrome,['--headless=new','--disable-search-engine-choice-screen','--no-first-run','--disable-background-networking','--disable-extensions','--no-default-browser-check','--enable-gpu','--use-angle=d3d11','--disable-backgrounding-occluded-windows','--disable-features=CalculateNativeWinOcclusion,IntensiveWakeUpThrottling','--disable-background-timer-throttling','--disable-renderer-backgrounding','--user-data-dir='+path.join(work,'chromium-'+pass),'http://127.0.0.1:'+server.address().port+'/'+token+'/'],{stdio:['ignore','ignore','pipe'],windowsHide:true})
browser.stderr.on('data',b=>{if(!n||/shader/i.test(b.toString()))console.log(b.toString().slice(0,500))})
browser.on('exit',code=>{if(n!==list.length)console.log('exit',code);server.close();if(n!==list.length)process.exitCode=1})
})





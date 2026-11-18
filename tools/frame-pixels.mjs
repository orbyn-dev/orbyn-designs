// Pixel, DOM and text hash of every section's .stage in headless Chrome (fresh profile per run); compare two runs with tools/frame-compare.py.
// Hides every other section while one is shot. macOS Chrome path below.
// usage: node tools/frame-pixels.mjs <file.html> <theme> <out.json> [pngdir id1,id2,...]
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import crypto from 'node:crypto'; import os from 'node:os'; import path from 'node:path';
const [file, theme, out, pngdir, only] = process.argv.slice(2);
const port = 9300 + Math.floor(Math.random()*500);
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'chr-'));
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check',`--remote-debugging-port=${port}`,`--user-data-dir=${prof}`,'--window-size=1400,1000','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let tabs; for(let i=0;i<100;i++){try{tabs=await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if(tabs.find(t=>t.type==='page'))break}catch{} await sleep(200)}
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
let id=0; const pend=new Map(); ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pend.has(m.id)){pend.get(m.id)(m);pend.delete(m.id)}};
const send=(method,params={})=>new Promise((res,rej)=>{const i=++id; pend.set(i,m=>m.error?rej(new Error(JSON.stringify(m.error))):res(m.result)); ws.send(JSON.stringify({id:i,method,params}))});
const ev=async(expr)=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true}); if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value};
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride',{width:1400,height:1000,deviceScaleFactor:1,mobile:false});
await send('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:theme==='light'?'light':'dark'}]});
await send('Page.navigate',{url:'file://'+file}); await sleep(3000);
for(let i=0;i<50;i++){ if(await ev('document.readyState')==='complete')break; await sleep(200)}
await ev(`(()=>{const b=document.querySelector('#th button[data-v="${theme}"]'); if(b)b.click(); return !!b})()`);
await ev(`document.fonts.ready.then(()=>1)`); await sleep(500);
// disable animations for a stable pixel hash
await ev(`(()=>{const s=document.createElement('style');s.textContent='html,*,*::before,*::after{animation:none!important;scroll-behavior:auto!important;transition:none!important;caret-color:transparent!important}';document.head.appendChild(s)})()`);
await ev(`(()=>{const s=document.createElement('style');s.textContent='body.solo section[id]:not(.zsel),body.solo p.group-h,body.solo .wrap>header,body.solo p.note{display:none!important}';document.head.appendChild(s);document.body.classList.add('solo')})()`);
const ids = await ev(`[...document.querySelectorAll('section[id]')].map(s=>s.id)`);
const want = only? only.split(','):ids; const res={};
let n=0; for(const sid of want){ if(++n%50===0) console.error(path.basename(file),theme,n,'/',want.length,sid);
  const info = await ev(`(()=>{document.querySelectorAll('section.zsel').forEach(x=>x.classList.remove("zsel")); const s=document.getElementById(${JSON.stringify(sid)}); s.classList.add("zsel"); s.scrollIntoView({block:'start'}); const st=s.querySelector('.stage'); if(!st) return null; const r=st.getBoundingClientRect(); const h=st.outerHTML; return {x:r.left+scrollX,y:r.top+scrollY,w:r.width,h:r.height,txt:st.innerText,html:h.length, par:s.parentElement.className||s.parentElement.tagName, sw:s.getBoundingClientRect().width, sx:s.getBoundingClientRect().left+scrollX, th:(st.querySelector('.app')||{dataset:{}}).dataset.th||''}})()`);
  if(!info){res[sid]=null;continue}
  const shot = await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:info.x,y:info.y,width:Math.max(1,info.w),height:Math.max(1,info.h),scale:1}});
  const buf=Buffer.from(shot.data,'base64');
  const html = await ev(`document.getElementById(${JSON.stringify(sid)}).querySelector('.stage').outerHTML`);
  res[sid]={px:crypto.createHash('sha256').update(buf).digest('hex').slice(0,16),dom:crypto.createHash('sha256').update(html).digest('hex').slice(0,16),txt:crypto.createHash('sha256').update(info.txt).digest('hex').slice(0,16),box:[Math.round(info.w*100)/100,Math.round(info.h*100)/100],th:info.th,par:info.par,sw:info.sw,sx:info.sx};
  if(pngdir&&only){fs.mkdirSync(pngdir,{recursive:true});fs.writeFileSync(path.join(pngdir,`${sid}-${theme}.png`),buf)}
}
fs.writeFileSync(out,JSON.stringify(res)); ws.close(); chrome.kill(); try{fs.rmSync(prof,{recursive:true,force:true})}catch{} process.exit(0);

// Overflow, clip and overlap scan of whole frames (not only the top of the window) in headless Chrome, fresh profile per run.
// Also injects one overlapping text over real content in the first frame and reports whether the scan sees it (proof the scan works).
// usage: node tools/codemode-scan.mjs <file.html> <theme> <unused.json> <unused> id1,id2,...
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

const ids = (process.argv[6]||'').split(',');
const SCAN = `(sid, inject)=>{
 const s=document.getElementById(sid); document.querySelectorAll('section.zsel').forEach(x=>x.classList.remove('zsel')); s.classList.add('zsel');
 const app=s.querySelector('.app'); const ar=app.getBoundingClientRect();
 let injected=null;
 if(inject){ const t=[...app.querySelectorAll('.ask .apr-c, .cm-c .ct, .tcr .tlb, h3')].find(e=>e.getBoundingClientRect().width>0)||app.querySelector('.say'); const r=t.getBoundingClientRect(); const sp=document.createElement('span'); sp.textContent='INJECTED OVERLAP TEXT'; sp.style.cssText='position:fixed;left:'+(r.left+6)+'px;top:'+(r.top+2)+'px;font-size:12px;z-index:9;background:transparent;color:inherit'; document.body.appendChild(sp); injected=sp; }
 const out={ellipsis:[],hclip:[],outside:[],vclip:[],overlap:[]};
 const all=[...app.querySelectorAll('*')];
 for(const el of all){ const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden') continue;
   const ov=cs.overflowX; if(el.scrollWidth>el.clientWidth+1 && el.clientWidth>0){ if(cs.textOverflow==='ellipsis') out.ellipsis.push((el.className||el.tagName)+':'+(el.textContent||'').slice(0,30)); else if(ov==='auto'||ov==='scroll') {} else if(ov==='hidden'||ov==='clip') out.hclip.push((el.className||el.tagName)+':'+(el.textContent||'').slice(0,30)); }
   const r=el.getBoundingClientRect(); if(r.width>0 && (r.right>ar.right+1||r.bottom>ar.bottom+1||r.left<ar.left-1)) { if(!el.closest('.cm-sb,.co.nowrap,.sn-row')) out.outside.push((el.className||el.tagName)+':'+Math.round(r.right-ar.right)+','+Math.round(r.bottom-ar.bottom)); }
 }
 for(const c of app.querySelectorAll('.tl,.pbody,.pad')){ if(c.scrollHeight>c.clientHeight+1 && getComputedStyle(c).overflowY!=='auto') out.vclip.push(c.className+':'+(c.scrollHeight-c.clientHeight)); }
 const boxes=[]; const roots=[app].concat(injected?[injected]:[]);
 for(const root of roots){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){ if(!n.nodeValue.trim()) continue; const el=n.parentElement; if(el.closest('.sn-row')) continue; const rg=document.createRange(); rg.selectNodeContents(n); for(const r of rg.getClientRects()){ if(r.width>1&&r.height>1) boxes.push({el,r}); } } }
 for(let i=0;i<boxes.length;i++) for(let j=i+1;j<boxes.length;j++){ const a=boxes[i],b=boxes[j]; if(a.el===b.el) continue; const x=Math.min(a.r.right,b.r.right)-Math.max(a.r.left,b.r.left); const y=Math.min(a.r.bottom,b.r.bottom)-Math.max(a.r.top,b.r.top); if(x>2&&y>3){ out.overlap.push((a.el.textContent||'').trim().slice(0,20)+' | '+(b.el.textContent||'').trim().slice(0,20)); } }
 if(injected) injected.remove();
 return out; }`;
const res={};
for(const sid of ids){ res[sid]=await ev(`(${SCAN})(${JSON.stringify(sid)},false)`); }
const ri=await ev(`(${SCAN})(${JSON.stringify(ids[0])},true)`);
console.log(JSON.stringify({res,injProof:{frame:ids[0],overlapFlagged:ri.overlap.length,sample:ri.overlap.slice(0,2)}}));
chrome.kill(); process.exit(0);

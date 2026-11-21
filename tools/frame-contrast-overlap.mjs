// Contrast from rendered pixels, plus overflow, clip and overlap scans of whole frames, in headless Chrome (fresh profile per run).
// Contrast: every visible text rect is measured against the pixels behind it. A second screenshot is taken with all text made transparent, so the pixels behind the text are exact
// (median of the rect); the text colour is the computed colour (with the opacity of its ancestors) composited over that background. >= 4.5, or >= 3 for large text.
// Text that is dimmed on purpose (effective opacity below .9: disabled controls) or covered by a scrim or popover (elementFromPoint says another element is on top) is skipped and counted.
// Overlap: per-line text rects of different elements that intersect (more than 2 px by 3 px). Proof the scan sees: a text span is injected over real content in the first frame and must be flagged.
// usage: node tools/frame-contrast-overlap.mjs <file.html> <theme> <out.json> id1,id2,...
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const [file, theme, out, only] = process.argv.slice(2);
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
await ev(`(()=>{const s=document.createElement('style');s.textContent='html,*,*::before,*::after{animation:none!important;scroll-behavior:auto!important;transition:none!important;caret-color:transparent!important}';document.head.appendChild(s)})()`);
await ev(`(()=>{const s=document.createElement('style');s.textContent='body.solo section[id]:not(.zsel),body.solo p.group-h,body.solo .wrap>header,body.solo p.note{display:none!important}';document.head.appendChild(s);document.body.classList.add('solo')})()`);
const ids = only.split(',');
const COLLECT = `(sid, inject)=>{
 document.querySelectorAll('section.zsel').forEach(x=>x.classList.remove('zsel')); const s=document.getElementById(sid); s.classList.add('zsel'); s.scrollIntoView({block:'start'});
 const st=s.querySelector('.stage'); const sr=st.getBoundingClientRect();
 const apps=[...s.querySelectorAll('.app,.phone')];
 let injected=null;
 if(inject){ const t=apps[0].querySelector('h3,.say,b'); const r=t.getBoundingClientRect(); const sp=document.createElement('span'); sp.textContent='INJECTED OVERLAP TEXT'; sp.style.cssText='position:fixed;left:'+(r.left+6)+'px;top:'+(r.top+2)+'px;font-size:12px;z-index:9;color:inherit'; document.body.appendChild(sp); injected=sp; }
 const parse=c=>{const m=c.match(/rgba?\\(([^)]+)\\)/); if(!m) return null; const p=m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); if(p.length<4)p.push(1); return p;};
 const rects=[]; const skip={disabled:0,covered:0};
 const roots=apps.concat(injected?[injected]:[]);
 const boxes=[];
 for(const root of roots){ const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){ const tx=n.nodeValue.replace(/\\s+/g,' ').trim(); if(!tx) continue; const el=n.parentElement; const cs=getComputedStyle(el);
   if(cs.visibility==='hidden'||cs.display==='none') continue;
   let op=1, e=el; while(e&&e!==document.body){ op*=parseFloat(getComputedStyle(e).opacity); e=e.parentElement; }
   const rg=document.createRange(); rg.selectNodeContents(n);
   for(const r of rg.getClientRects()){ if(r.width<2||r.height<2) continue;
     if(el.closest('.sn-row')) { }
     boxes.push({el,r,tx});
     const cx=r.left+r.width/2, cy=r.top+r.height/2; const top=document.elementFromPoint(cx,cy);
     if(!top||!(el.contains(top)||top.contains(el))){ skip.covered++; continue; }
     if(op<0.9){ skip.disabled++; continue; }
     const col=parse(cs.webkitTextFillColor&&cs.webkitTextFillColor.startsWith('rgb')?cs.webkitTextFillColor:cs.color);
     const fs=parseFloat(cs.fontSize), fw=parseInt(cs.fontWeight)||400;
     rects.push({x:r.left-sr.left,y:r.top-sr.top,w:r.width,h:r.height,col,op,large:(fs>=24||(fs>=18.66&&fw>=700)),tx:tx.slice(0,40),fs});
   } } }
 const ov=[]; for(let i=0;i<boxes.length;i++) for(let j=i+1;j<boxes.length;j++){ const a=boxes[i],b=boxes[j]; if(a.el===b.el||a.el.contains(b.el)||b.el.contains(a.el)) continue; const x=Math.min(a.r.right,b.r.right)-Math.max(a.r.left,b.r.left); const y=Math.min(a.r.bottom,b.r.bottom)-Math.max(a.r.top,b.r.top); if(x>2&&y>3) ov.push(a.tx.slice(0,24)+' | '+b.tx.slice(0,24)); }
 // clip and overflow of whole frames
 const clip=[]; const outside=[];
 for(const app of apps){ const ar=app.getBoundingClientRect();
  for(const el of app.querySelectorAll('*')){ const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden') continue;
   if(el.scrollWidth>el.clientWidth+1&&el.clientWidth>0){ const o=cs.overflowX; if(cs.textOverflow==='ellipsis') clip.push('ellipsis:'+(el.textContent||'').trim().slice(0,30)); else if(o==='hidden'||o==='clip') clip.push('hclip:'+(el.className||el.tagName)+':'+(el.textContent||'').trim().slice(0,30)); }
   if(el.scrollHeight>el.clientHeight+1&&el.clientHeight>0){ const o=cs.overflowY; if(o==='hidden'||o==='clip') clip.push('vclip:'+(el.className||el.tagName)+':'+(el.scrollHeight-el.clientHeight)); }
   const r=el.getBoundingClientRect(); if(r.width>0&&r.height>0&&(r.right>ar.right+1||r.bottom>ar.bottom+1||r.left<ar.left-1||r.top<ar.top-1)){ if(!el.closest('.sn-row')&&!el.closest('.scrim')) outside.push((el.className&&el.className.baseVal===undefined?el.className:el.tagName)+':'+Math.round(r.right-ar.right)+','+Math.round(r.bottom-ar.bottom)); } } }
 if(injected) injected.remove();
 return {w:sr.width,h:sr.height,x:sr.left+scrollX,y:sr.top+scrollY,rects,skip,ov,clip,outside}; }`;
const MEASURE = `async (b64, rects)=>{
 const img=new Image(); img.src='data:image/png;base64,'+b64; await img.decode();
 const cv=document.createElement('canvas'); cv.width=img.width; cv.height=img.height; const cx=cv.getContext('2d',{willReadFrequently:true}); cx.drawImage(img,0,0);
 const lum=c=>{const v=c.map(x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]};
 const res=[];
 for(const r of rects){ const x0=Math.max(0,Math.floor(r.x)), y0=Math.max(0,Math.floor(r.y)), w=Math.min(img.width-x0,Math.max(1,Math.ceil(r.w))), h=Math.min(img.height-y0,Math.max(1,Math.ceil(r.h))); if(w<1||h<1) continue;
  const d=cx.getImageData(x0,y0,w,h).data; const ch=[[],[],[]]; for(let i=0;i<d.length;i+=4){ ch[0].push(d[i]); ch[1].push(d[i+1]); ch[2].push(d[i+2]); }
  const med=a=>{a.sort((p,q)=>p-q);return a[a.length>>1]}; const bg=[med(ch[0]),med(ch[1]),med(ch[2])];
  const a=(r.col[3]??1)*r.op; const fg=[0,1,2].map(i=>r.col[i]*a+bg[i]*(1-a));
  const l1=lum(fg), l2=lum(bg); const cr=(Math.max(l1,l2)+0.05)/(Math.min(l1,l2)+0.05);
  res.push({cr,tx:r.tx,large:r.large,fs:r.fs,bg,fg:fg.map(Math.round)}); }
 return res; }`;
const BGONLY = `(()=>{let s=document.getElementById('__bgonly'); if(!s){s=document.createElement('style'); s.id='__bgonly'; document.head.appendChild(s);} s.textContent='*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;caret-color:transparent!important}'; })()`;
const BGOFF = `(()=>{const s=document.getElementById('__bgonly'); if(s) s.textContent=''; })()`;
const res={}; let tot=0, below=[]; let skippedDisabled=0, skippedCovered=0; let minCr=99, minTx='';
for(const sid of ids){
  const info = await ev(`(${COLLECT})(${JSON.stringify(sid)},false)`);
  await ev(BGONLY); await sleep(60);
  const shot = await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:info.x,y:info.y,width:Math.max(1,info.w),height:Math.max(1,info.h),scale:1}});
  await ev(BGOFF);
  const m = await ev(`(${MEASURE})(${JSON.stringify(shot.data)}, ${JSON.stringify(info.rects)})`);
  const bad = m.filter(r=>r.cr < (r.large?3:4.5));
  tot += m.length; skippedDisabled += info.skip.disabled; skippedCovered += info.skip.covered;
  for(const r of m){ if(r.cr<minCr){minCr=r.cr;minTx=sid+': '+r.tx} }
  res[sid]={n:m.length,below:bad.map(r=>({cr:Math.round(r.cr*100)/100,tx:r.tx,bg:r.bg,fg:r.fg,fs:r.fs})),overlap:info.ov,clip:info.clip,outside:info.outside,skip:info.skip};
}
const first = ids[0];
const inj = await ev(`(${COLLECT})(${JSON.stringify(first)},true)`);
const noinj = res[first].overlap.length;
const summary={theme,frames:ids.length,textRects:tot,skippedDisabled,skippedCovered,minContrast:Math.round(minCr*100)/100,minAt:minTx,injectedProof:{frame:first,withoutInjection:noinj,withInjection:inj.ov.length,sample:inj.ov.slice(0,2)}};
fs.writeFileSync(out,JSON.stringify({summary,res},null,1));
console.log(JSON.stringify(summary));
ws.close(); chrome.kill(); try{fs.rmSync(prof,{recursive:true,force:true})}catch{} process.exit(0);

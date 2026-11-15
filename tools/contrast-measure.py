#!/usr/bin/env python3
"""Usage: measure.py <html> <out.json>. Composites every text colour over its real ancestor backgrounds in headless Chrome, per theme, and summarises contrast by token."""
import sys, re, json, os, subprocess, tempfile
html, outp = sys.argv[1], sys.argv[2]
src = open(html, encoding="utf-8").read()
src = re.sub(r"<script>\s*\(function\(\)\{\s*var apps.*?</script>", "", src, flags=re.S)
JS = r"""
<script>
window.addEventListener('load', function(){
 var res={};
 function parse(c){var m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null; var p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); if(p.length<4)p.push(1); return p;}
 function over(f,b){var a=f[3]; return [f[0]*a+b[0]*(1-a), f[1]*a+b[1]*(1-a), f[2]*a+b[2]*(1-a),1];}
 function lum(c){var v=c.slice(0,3).map(function(x){x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)}); return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2];}
 function cr(a,b){var l1=lum(a),l2=lum(b); if(l1<l2){var t=l1;l1=l2;l2=t} return (l1+0.05)/(l2+0.05);}
 var themes=['light','dark','dim'];
 var apps=[].slice.call(document.querySelectorAll('.app,.phone'));
 themes.forEach(function(t){
  apps.forEach(function(a){a.dataset.th=t});
  document.documentElement.dataset.theme=(t=='dim'?'dark':t);
  var tok={};
  var root=apps[0]; var cs0=getComputedStyle(root);
  ['--t1','--t2','--t3','--t4','--amber','--red'].forEach(function(k){var d=document.createElement('i');d.style.color='var('+k+')';root.appendChild(d);tok[k]=parse(getComputedStyle(d).color);d.remove();});
  var rows=[];
  var walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null);
  var seen=new Set(), n;
  while(n=walker.nextNode()){
   var tx=n.nodeValue.replace(/\s+/g,' ').trim(); if(!tx) continue;
   var el=n.parentElement; if(!el||seen.has(el)) continue; seen.add(el);
   var app=el.closest('.app,.phone'); if(!app) continue;
   var cs=getComputedStyle(el); if(cs.visibility=='hidden'||cs.display=='none'||+cs.opacity===0) continue;
   var fg=parse(cs.color); if(!fg) continue; var op=1,oe=el; while(oe&&oe!==document.body){op*=parseFloat(getComputedStyle(oe).opacity); oe=oe.parentElement;} fg[3]=fg[3]*op;
   // background: walk up
   var layers=[], e=el, hasImg=false;
   while(e){var s=getComputedStyle(e); var bg=parse(s.backgroundColor); if(bg&&bg[3]>0) layers.push(bg); if(s.backgroundImage&&s.backgroundImage!='none') hasImg=true; if(bg&&bg[3]>=1) break; e=e.parentElement;}
   var base=[255,255,255,1]; if(layers.length==0||layers[layers.length-1][3]<1) base=(t=='light')?[255,255,255,1]:[0,0,0,1];
   var b=layers.length&&layers[layers.length-1][3]>=1? layers[layers.length-1]:base;
   for(var i=layers.length-(layers[layers.length-1]&&layers[layers.length-1][3]>=1?2:1);i>=0;i--) b=over(layers[i],b);
   var ff=fg[3]<1?over(fg,b):fg;
   var ratio=cr(ff,b);
   var fs=parseFloat(cs.fontSize);
   var name='other';
   [['--t1'],['--t2'],['--t3'],['--t4'],['--amber'],['--red']].forEach(function(k){var tk=tok[k[0]]; if(tk&&Math.abs(tk[0]-fg[0])<1.5&&Math.abs(tk[1]-fg[1])<1.5&&Math.abs(tk[2]-fg[2])<1.5&&Math.abs(tk[3]-fg[3]/op)<0.011) name=k[0]+(op<0.999?'*':'');});
   var sec=el.closest('section'); 
   rows.push([name,Math.round(ratio*100)/100,sec?sec.id:'',tx.slice(0,40),fs,hasImg?1:0,Math.round(b[0])+','+Math.round(b[1])+','+Math.round(b[2]),cs.color,(el.className&&el.className.baseVal===undefined?el.className:'')+'<'+(el.parentElement&&el.parentElement.className&&el.parentElement.className.baseVal===undefined?el.parentElement.className:''), cs.fontWeight]);
  }
  res[t]={tok:tok,rows:rows};
 });
 var pre=document.createElement('pre'); pre.id='ctout'; pre.textContent=JSON.stringify(res); document.body.appendChild(pre);
});
</script>"""
out = src.replace('</body>', JS + '</body>') if '</body>' in src else src + JS
f = os.path.join(tempfile.mkdtemp(prefix="ctm_"), "m.html")
open(f, "w", encoding="utf-8").write(out)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--user-data-dir="+tempfile.mkdtemp(prefix="chp_"), "--virtual-time-budget=60000", "--window-size=1300,900", "--dump-dom", "file://"+f], capture_output=True, text=True, timeout=500)
m = re.search(r'<pre id="ctout">(.*?)</pre>', r.stdout, re.S)
import html as H
data = json.loads(H.unescape(m.group(1)))
json.dump(data, open(outp, "w"))
for t, d in data.items():
    print(t, {k: [round(x*1000)/1000 if i<3 else x for i, x in enumerate(v)] for k, v in d['tok'].items() if v}, len(d['rows']))

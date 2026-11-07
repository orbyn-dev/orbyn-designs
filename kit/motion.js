(function(){
  var H=document.documentElement;
  var mq=window.matchMedia('(prefers-reduced-motion: reduce)');
  function K(){return H.classList.contains('slow')?4:1}
  function qa(root,sel){return sel?[].slice.call(root.querySelectorAll(sel)):[]}
  function reduced(d){return H.classList.contains('rm')||d.el.classList.contains('rmd')||mq.matches}
  var demos=[];
  function reflow(n){void n.offsetWidth}

  function place(d){
    qa(d.app,'.ind[data-t]').forEach(function(ind){
      var t=d.app.querySelector(ind.getAttribute('data-t'));if(!t)return;
      ind.classList.add('nt');ind.style.transform='';ind.style.width='';
      var w=t.offsetWidth;ind.style.width=w+'px';
      ind.style.transform='translateX('+(t.offsetLeft-ind.offsetLeft)+'px)';
      reflow(ind);ind.classList.remove('nt');
    });
  }
  function fmt(s){var m=Math.floor(s/60),r=s-m*60;return m+':'+(r<10?'0':'')+r.toFixed(1)}
  function setP(d,el,f){
    f=Math.max(0,Math.min(1,f));
    var w=(el.parentElement.clientWidth||1);
    el.style.transform='translateX('+(f*w)+'px)';
    var tot=parseFloat(d.el.getAttribute('data-total')||'24');
    var tc=d.app.querySelector('.tc');if(tc)tc.textContent=fmt(f*tot);
  }
  function filter(d,sel,q){
    q=q.toLowerCase();var n=0;
    qa(d.app,sel).forEach(function(it){
      var m=!q||(it.getAttribute('data-k')||'').indexOf(q)>-1;
      it.classList.toggle('out',!m);
      if(m){it.style.setProperty('--i',n);n++}
    });
    var c=d.app.querySelector('.cnt');if(c)c.textContent=n+(n===1?' result':' results');
  }
  function run(d,s){
    var op=s[1],els=qa(d.app,s[2]),a=s[3],b=s[4];
    if(op==='a')els.forEach(function(e){a.split(' ').forEach(function(c){e.classList.add(c)})});
    else if(op==='r')els.forEach(function(e){a.split(' ').forEach(function(c){e.classList.remove(c)})});
    else if(op==='t')els.forEach(function(e){e.classList.toggle(a)});
    else if(op==='x')els.forEach(function(e){e.textContent=a});
    else if(op==='h')els.forEach(function(e){e.innerHTML=a});
    else if(op==='v')els.forEach(function(e){e.style.setProperty(a,b)});
    else if(op==='s')els.forEach(function(e){e.style.setProperty(a,b)});
    else if(op==='ap')els.forEach(function(e){e.insertAdjacentHTML('beforeend',a)});
    else if(op==='o'){var rf=d.app.querySelector(a);if(rf&&els[0])rf.parentNode.insertBefore(els[0],rf.nextSibling)}
    else if(op==='th'){d.app.dataset.th=a;qa(d.el,'.thb span').forEach(function(x){x.classList.toggle('cur',x.getAttribute('data-th-set')===a)})}
    else if(op==='f')filter(d,s[2],a);
    else if(op==='p')els.forEach(function(e){setP(d,e,parseFloat(a))});
    else if(op==='i')els.forEach(function(ind){
      var t=d.app.querySelector(a);if(!t)return;
      ind.style.transform='translateX('+(t.offsetLeft-ind.offsetLeft)+'px) scaleX('+(t.offsetWidth/ind.offsetWidth)+')';
    });
    else if(op==='k'||op==='type'){
      var el=els[0];if(!el)return;
      var gap=b||60;
      if(op==='k'){
        if(reduced(d)){el.textContent=a;return}
        for(var i=1;i<=a.length;i++)(function(i){later(d,i*gap,function(){el.textContent=a.slice(0,i)})})(i);
      }else{
        var words=a.split(' ');
        if(reduced(d)){el.innerHTML='<span class="w">'+a+'</span>';return}
        el.textContent='';
        words.forEach(function(w,i){later(d,i*gap,function(){
          var sp=document.createElement('span');sp.className='w';sp.textContent=w+(i<words.length-1?' ':'');el.appendChild(sp)})});
      }
    }
  }
  function later(d,ms,fn){
    var g=d.gen;
    d.timers.push(setTimeout(function(){if(g===d.gen)fn()},ms*K()));
  }
  function stop(d){d.gen++;d.timers.forEach(clearTimeout);d.timers=[]}
  function play(d){
    stop(d);
    d.app.innerHTML=d.init;
    qa(d.app,'.ind[data-t]').forEach(function(i){i.classList.add('nt')});
    reflow(d.app);place(d);reflow(d.app);
    var seq=d.seq||[];
    seq.forEach(function(s){later(d,s[0]+40,function(){run(d,s)})});
  }

  function boot(){
    qa(document,'.mdemo').forEach(function(el){
      var app=el.querySelector('.app,.phone');
      var d={el:el,app:app,init:'',seq:null,timers:[],gen:0};
      try{d.seq=JSON.parse(el.getAttribute('data-seq')||'null')}catch(e){}
      demos.push(d);el._d=d;
      el.querySelector('.mrep').addEventListener('click',function(){play(d)});
    });
    function snap(){demos.forEach(function(d){stop(d);place(d);d.init=d.app.innerHTML})}
    snap();
    if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){
      demos.forEach(function(d){if(d.timers.length===0){place(d);d.init=d.app.innerHTML}});
    });
    var vis=new Set();
    if('IntersectionObserver' in window){
      var seen=new WeakSet();
      var io=new IntersectionObserver(function(es){
        es.forEach(function(en){
          var d=en.target._d;
          if(en.isIntersecting){vis.add(d);if(!seen.has(d)){seen.add(d);play(d)}}else vis.delete(d);
        });
      },{threshold:.45});
      demos.forEach(function(d){io.observe(d.el)});
    }
    var bs=document.getElementById('mslow'),br=document.getElementById('mrm'),ba=document.getElementById('mall');
    function pr(b,v){b.setAttribute('aria-pressed',String(v))}
    bs.addEventListener('click',function(){var v=!H.classList.contains('slow');H.classList.toggle('slow',v);pr(bs,v)});
    br.addEventListener('click',function(){var v=!H.classList.contains('rm');H.classList.toggle('rm',v);pr(br,v)});
    ba.addEventListener('click',function(){vis.forEach(function(d){play(d)})});
    pr(bs,false);pr(br,mq.matches);if(mq.matches)H.classList.add('rm');
    mq.addEventListener&&mq.addEventListener('change',function(){H.classList.toggle('rm',mq.matches);pr(br,mq.matches)});
  }

  /* real interaction, delegated so it survives a replay */
  document.addEventListener('click',function(ev){
    var t=ev.target,box=t.closest&&t.closest('.mdemo');if(!box)return;
    var d=box._d;if(!d)return;
    var th=t.closest('[data-th-set]');if(th){run(d,[0,'th','',th.getAttribute('data-th-set')]);return}
    var seg=t.closest('[data-x]');
    if(seg){
      var g=seg.parentElement;qa(g,'[data-x]').forEach(function(x){x.classList.remove('cur')});seg.classList.add('cur');
      g.style.setProperty('--x',seg.getAttribute('data-x'));
      return;
    }
    var pk=t.closest('[data-pick]');
    if(pk){qa(pk.parentElement,'[data-pick]').forEach(function(x){x.classList.remove('on')});pk.classList.add('on');return}
    var tg=t.closest('[data-tog]');
    if(tg){
      var v=tg.getAttribute('data-tog');
      if(v==='this'){tg.classList.toggle('on');return}
      var parts=v.split('|'),cls=parts[1]||'in';
      qa(d.app,parts[0]).forEach(function(e){e.classList.toggle(cls)});
    }
  });

  /* pointer drag: sheet dismiss (y) and playhead scrub (x), one pointer, capture released on up or cancel */
  document.addEventListener('pointerdown',function(ev){
    var el=ev.target.closest&&ev.target.closest('[data-drag]');if(!el)return;
    var box=el.closest('.mdemo');if(!box||!box._d)return;
    var d=box._d,axis=el.getAttribute('data-drag'),x0=ev.clientX,y0=ev.clientY,id=ev.pointerId,moved=0;
    try{el.setPointerCapture(id)}catch(e){}
    el.classList.add('drag');
    var base=0;
    if(axis==='x'){var m=/translateX\(([-\d.]+)px\)/.exec(el.style.transform||'');base=m?parseFloat(m[1]):0}
    function mv(e){
      if(e.pointerId!==id)return;
      if(axis==='y'){moved=Math.max(0,e.clientY-y0);el.style.transform='translateY('+moved+'px)'}
      else{var w=el.parentElement.clientWidth||1;setP(d,el,(base+e.clientX-x0)/w)}
    }
    function up(e){
      if(e.pointerId!==id)return;
      el.removeEventListener('pointermove',mv);el.removeEventListener('pointerup',up);el.removeEventListener('pointercancel',up);
      try{el.releasePointerCapture(id)}catch(x){}
      el.classList.remove('drag');
      if(axis==='y'){
        var cancel=e.type==='pointercancel';
        el.style.transform='';
        if(!cancel&&moved>el.offsetHeight*.25){el.classList.remove('in');qa(d.app,'.scr').forEach(function(s){s.classList.remove('in')})}
      }
    }
    el.addEventListener('pointermove',mv);el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  });

  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();

/* Crew Motion: custom ops and the real interaction for the replay scrubber. */
(function(){
  var EV=[["Brief",.02],["Route",.12],["Build",.24],["Checks failed",.38],["Fix brief",.48],["Build again",.58],["Checks passed",.68],["Reviews",.78],["Merge queue",.88],["Main",.98]];
  var KIND=["neutral","neutral","info","err","neutral","info","ok","info","info","ok"];
  function mmss(f){var s=Math.round(f*254),m=Math.floor(s/60);s=s-m*60;return (m<10?'0':'')+m+':'+(s<10?'0':'')+s}
  window.CMOPS=window.CMOPS||{};
  window.scrubTo=function(root,f){
    f=Math.max(0,Math.min(1,f));
    var sc=root.querySelector('.cmscr');if(!sc)return;
    sc.style.setProperty('--f',f);
    var idx=-1;
    [].forEach.call(sc.querySelectorAll('.cmtick'),function(t,i){
      var tf=parseFloat(t.getAttribute('data-f'));
      t.classList.toggle('done',tf<=f+.001);
      if(tf<=f+.001)idx=i;
    });
    [].forEach.call(sc.querySelectorAll('.cmtick'),function(t,i){t.classList.toggle('cur',i===idx)});
    var rt=sc.querySelector('.rt');if(rt)rt.textContent=mmss(f)+' · '+(idx<0?'Start':EV[idx][0]);
    var st=sc.querySelector('.ss>span');
    if(st&&idx>=0){
      var k=KIND[idx],lab=EV[idx][0];
      var label={"Brief":"Briefing","Route":"Routing","Build":"Building","Checks failed":"Checks failed","Fix brief":"Fix brief sent","Build again":"Building","Checks passed":"Checks passed","Reviews":"In review","Merge queue":"Merge queue","Main":"On main"}[lab];
      st.innerHTML='<span class="st '+k+'"><i class="sd"></i>'+label+'</span>';
    }
  };
  window.CMOPS.scrub=function(d,els,b){window.scrubTo(d.app,parseFloat(b))};
  /* real drag on the playhead, and arrow keys */
  document.addEventListener('pointerdown',function(ev){
    var ph=ev.target.closest&&ev.target.closest('.cmph');if(!ph)return;
    var box=ph.closest('.mdemo');if(!box||!box._d)return;
    var d=box._d,trk=ph.parentElement,id=ev.pointerId;
    try{ph.setPointerCapture(id)}catch(e){}
    ph.classList.add('drag');
    function at(e){var r=trk.getBoundingClientRect();window.scrubTo(d.app,(e.clientX-r.left)/(r.width||600))}
    function mv(e){if(e.pointerId===id)at(e)}
    function up(e){if(e.pointerId!==id)return;ph.classList.remove('drag');ph.removeEventListener('pointermove',mv);ph.removeEventListener('pointerup',up);ph.removeEventListener('pointercancel',up);try{ph.releasePointerCapture(id)}catch(x){}}
    ph.addEventListener('pointermove',mv);ph.addEventListener('pointerup',up);ph.addEventListener('pointercancel',up);
    at(ev);
  });
  document.addEventListener('keydown',function(ev){
    var ph=ev.target.closest&&ev.target.closest('.cmph');if(!ph)return;
    var box=ph.closest('.mdemo');if(!box||!box._d)return;
    var cur=parseFloat(getComputedStyle(ph.closest('.cmscr')).getPropertyValue('--f'))||0;
    if(ev.key==='ArrowRight'){window.scrubTo(box._d.app,cur+.05);ev.preventDefault()}
    if(ev.key==='ArrowLeft'){window.scrubTo(box._d.app,cur-.05);ev.preventDefault()}
  });
})();

"""CSS for eng_tools.py: the tool-call trail, rows and blocks."""
TOOLCSS = """
.steps.tc{margin-left:6px;gap:0;min-width:0}
.tg{display:flex;flex-direction:column;min-width:0;position:relative}
.tk{display:flex;flex-direction:column;min-width:0;padding-left:22px}
.tcr{display:grid;grid-template-columns:13px minmax(0,1fr) auto 14px;align-items:center;column-gap:9px;height:26px;margin-left:-8px;padding:0 4px 0 8px;border-radius:7px;color:var(--t3);font-size:12.5px;min-width:0;flex:none;position:relative}
.tcr:hover,.tcr.is-hov{background:var(--raise)}
.tcr.is-foc{outline:2px solid var(--t1);outline-offset:1px}
.tcr .tic{display:grid;place-items:center;color:var(--t3)}
.tcr .lb{display:flex;align-items:center;gap:6px;min-width:0;white-space:nowrap}
.tcr .tla{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;color:var(--t3)}
.tcr .tlb{font-family:var(--mono);font-size:11.5px;color:var(--t2);min-width:0;overflow:hidden;text-overflow:ellipsis;flex:0 1 auto}
.tcr .tlb.tlfill{flex:1 1 auto}
.tcr .tln{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;font-family:var(--mono);font-size:11px;color:var(--t3)}
.tcr .tln a{font-family:var(--sans);font-size:12.5px;color:var(--t2);text-decoration:underline;text-decoration-color:var(--line2);text-underline-offset:3px}
.tcr .du{font-family:var(--mono);font-size:11px;color:var(--t3);text-align:right;white-space:nowrap}
.tcr .chev{display:grid;place-items:center;color:var(--t4)}
.tcr.is-open .chev svg{transform:rotate(90deg)}
.tcr.is-open .tla{color:var(--t2)}
.tcr.s-run .tlb{color:var(--t1)}
.tcr.s-fail .tic,.tcr.s-fail .tlb,.tcr.s-fail .tln{color:var(--red)}
.tcr .du .er,.cf .er{color:var(--red)}
.tcr.s-warn .tic,.tcr.s-warn .tlb{color:var(--amber)}
.tcr .du .am{color:var(--amber)}
.tcr.s-stop .tic,.tcr.s-stop .tlb,.tcr.s-wait .tic,.tcr.s-wait .tlb,.tcr.s-wait .tla{color:var(--t3)}
.tctip{position:absolute;left:22px;right:4px;top:30px;z-index:3;background:var(--main);border-radius:10px;padding:8px 10px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);font:11.5px/1.6 var(--mono);color:var(--t1);white-space:pre-wrap;overflow-wrap:anywhere}
.app[data-th="dark"] .tctip,.app[data-th="dim"] .tctip{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.cb{margin:2px 4px 8px 22px;background:var(--raise);border:1px solid var(--line);border-radius:10px;overflow:hidden;min-width:0;display:flex;flex-direction:column;flex:none}
.cb>*{min-width:0}
.cb>*+*{border-top:1px solid var(--line)}
.cb.warn{background:var(--amber-bg);border-color:var(--amber-line)}
.cb.warn>*+*{border-top-color:var(--amber-line)}
.cm{display:flex;align-items:flex-start;gap:8px;padding:7px 5px 7px 12px;font:11.5px/1.65 var(--mono);color:var(--t1)}
.cm .pr{color:var(--t4);flex:none;display:inline-flex;align-items:center;height:19px}
.cm .cx{flex:1;min-width:0;white-space:pre-wrap;overflow-wrap:anywhere}
.cm .cx.sans{font-family:var(--sans);font-size:12.5px;line-height:1.5;padding-top:1px}
.cm .icb{width:24px;height:24px;margin-top:-2px}
.cm .ex{font-family:var(--sans);font-size:11.5px;color:var(--t3);align-self:center;flex:none}
.co{padding:8px 12px;font:11.5px/1.65 var(--mono);color:var(--t2);white-space:pre-wrap;overflow-wrap:anywhere}
.co .p{color:var(--t3)}.co .ok{color:var(--t1)}.co .er{color:var(--red)}.co .wa{color:var(--amber)}
.co.cap{max-height:244px;overflow:hidden;-webkit-mask-image:linear-gradient(#000 calc(100% - 44px),transparent);mask-image:linear-gradient(#000 calc(100% - 44px),transparent)}
.co.scr{max-height:260px;overflow:auto}
.co.nowrap{white-space:pre;overflow-wrap:normal;overflow-x:auto}
.co.mute{font-family:var(--sans);font-size:12px;color:var(--t3)}
.co.tail{padding-top:6px;padding-bottom:6px}
.mo{display:flex;align-items:center;gap:6px;height:28px;padding:0 12px;font-size:12px;color:var(--t2)}
.mo .sp{flex:1}.mo .t4{font-size:11.5px}
.cf{display:flex;align-items:center;gap:8px;min-height:30px;padding:3px 5px 3px 12px;font-size:11.5px;color:var(--t3)}
.cf .tfm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cf .bt{display:inline-flex;align-items:center;gap:5px;height:24px;padding:0 7px;border-radius:7px;color:var(--t3);flex:none;white-space:nowrap}
.cf .bt:hover,.cf .bt.on{background:var(--sel);color:var(--t1)}
.wn{padding:10px 12px;display:flex;flex-direction:column;gap:8px;font-size:12.5px;color:var(--t2)}
.wn .lab{display:inline-flex;align-items:center;gap:7px;color:var(--amber);font-weight:500;font-size:12px}
.wn .ac{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.wn .ac .sp{flex:1}
.kvs{display:grid;grid-template-columns:auto minmax(0,1fr);gap:3px 14px;padding:8px 12px;font:11.5px/1.65 var(--mono)}
.kvs b{font-weight:400;color:var(--t3)}.kvs span{color:var(--t1);min-width:0;overflow-wrap:anywhere}
.cb .src{overflow:hidden;padding:6px 0}
.cb .hunk{margin:0;border:0;border-radius:0}
.cb .hunk .hh{background:transparent}
.rs{display:flex;flex-direction:column;padding:4px 0}
.rs .r1{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:12px;height:24px;align-items:center;padding:0 12px;font:11.5px var(--mono);color:var(--t1)}
.rs .r1 span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rs .r1 span+span{color:var(--t3)}
.rs .r1.one{grid-template-columns:14px minmax(0,1fr) auto}
.td{display:flex;flex-direction:column;padding:4px 0}
.td .t1r{display:flex;align-items:center;gap:9px;min-height:26px;padding:0 12px;font-size:12.5px;color:var(--t2)}
.td .t1r.tdone{color:var(--t3)}
.td .t1r.tnow{color:var(--t1)}
.td .bx{width:13px;height:13px;border-radius:50%;border:1.5px solid var(--line2);flex:none;display:grid;place-items:center}
.td .tdone .bx{border:0;color:var(--t3)}
.thumb2{width:120px;height:80px;border-radius:8px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);display:grid;place-items:center;color:var(--t4);flex:none}
.imgrow{display:flex;gap:12px;align-items:center;padding:10px 12px}
.imgrow .mt{display:flex;flex-direction:column;gap:2px;min-width:0;font-size:12.5px;color:var(--t1)}
.tchint{display:flex;align-items:center;gap:14px;flex-wrap:wrap;color:var(--t3);font-size:11.5px}
.tchint kbd{font-family:var(--mono);font-size:10.5px;color:var(--t2);background:var(--raise);border-radius:5px;padding:1px 5px;margin-right:4px}
.tcmini{display:flex;align-items:center;gap:6px;justify-content:flex-end;margin:0 0 4px;color:var(--t3);font-size:12px}
.tcmini .sep{width:1px;height:12px;background:var(--line2)}
.tcmini .lk{color:var(--t2);height:24px;padding:0 8px;border-radius:7px;display:inline-flex;align-items:center}
.tcmini .lk:hover{background:var(--raise)}
.tcmini .cnt{margin-right:auto;color:var(--t3)}
.pscrim{position:absolute;inset:0;background:rgba(0,0,0,.16);z-index:3}
.psheet{position:absolute;left:0;right:0;bottom:0;z-index:4;background:var(--main);border-radius:20px 20px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);padding:8px 16px 26px;display:flex;flex-direction:column;gap:10px;max-height:78%}
.app[data-th="dark"] .psheet,.app[data-th="dim"] .psheet{box-shadow:0 -10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.psheet .grab{width:36px;height:4px;border-radius:2px;background:var(--line2);align-self:center;flex:none}
.psheet .sh1{display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12.5px}
.psheet .sh1 b{font-weight:500;color:var(--t1);font-size:14px}
.psheet .cb{margin:0}
.phone .tcr{height:44px;column-gap:10px;font-size:13.5px}
.phone .tcr .tlb{font-size:12px}
.phone .steps.tc{margin-left:4px}
.phone .cb{margin-right:0}
.phone .tg{min-width:0}
.pbar{display:flex;gap:8px}
.pbar .btn,.pbar .ghost{flex:1;justify-content:center;height:44px;border-radius:12px;font-size:14px}
.panel .steps.tc{margin-left:2px}
"""

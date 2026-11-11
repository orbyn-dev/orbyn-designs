CSS = r"""
/* x2-css: workspace shell redesign (explorer, launcher, Changes, line comments) */
.x2side{overflow:hidden}
.x2side>*{flex:none}
.x2side>.x2tree{display:flex;flex-direction:column;flex:1 1 0;min-height:0;overflow:hidden;gap:1px;-webkit-mask-image:linear-gradient(#000 calc(100% - 30px),transparent);mask-image:linear-gradient(#000 calc(100% - 30px),transparent)}
.x2tree>*{flex:none}
.x2tools{opacity:.9}.x2tools .nm{flex:1}
.x2r{display:flex;align-items:center;gap:5px;height:24px;padding:0 8px 0 calc(8px + var(--d)*13px);font-size:12.5px;color:var(--t2);border-radius:7px;white-space:nowrap;flex:none;position:relative}
.x2r .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.x2r.on{background:var(--sel);color:var(--t1)}
.x2r.cur .nm{color:var(--t1);font-weight:500}
.x2r.foc{box-shadow:inset 0 0 0 2px var(--t1)}
.x2r.hov{background:var(--raise)}
.x2r .xs{width:11px;height:11px;color:var(--t3);flex:none}
.x2r .ic.sm{color:var(--t3);flex:none}
.x2r mark{background:var(--sel);color:var(--t1);border-radius:3px}
.xm{font-family:var(--mono);font-size:10.5px;color:var(--t3);min-width:12px;text-align:center;flex:none}
.xm.m,.xm.a,.xm.r,.xm.u{color:var(--t2)}
.xdot{width:6px;height:6px;border-radius:50%;background:var(--t2);flex:none}
.x2sk{height:10px;border-radius:5px;background:var(--sel);margin:7px 8px}
.x2fade{position:absolute;left:0;right:0;bottom:0;height:46px;background:linear-gradient(transparent,var(--side,var(--main)));pointer-events:none}
.x2foot{display:flex;gap:6px;padding:8px 12px;border-top:1px solid var(--line);flex:none;flex-wrap:wrap}
.x2-pbody{padding:0;overflow:hidden;position:relative}
.x2empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:24px;text-align:center;color:var(--t3);font-size:12.5px}
.x2empty h4{margin:0;font-size:14px;font-weight:600;color:var(--t1)}
.x2empty .ic.big{width:22px;height:22px;color:var(--t3)}
.x2chips{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:4px}
.x2-drag{background:var(--raise);box-shadow:0 4px 14px rgba(0,0,0,.16)}
.x2ins{display:inline-block;width:2px;height:24px;background:var(--t1);border-radius:2px;margin:0 -1px}
.ch2{display:flex;flex-direction:column;gap:6px;padding:8px 10px;border-bottom:1px solid var(--line);flex:none}
.chrow{display:flex;align-items:center;gap:8px;min-width:0}
.scope{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 9px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12.5px;white-space:nowrap;flex:none}
.scope.on{background:var(--sel)}
.pair{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 8px;border-radius:8px;border:1px solid var(--line);color:var(--t2);font-size:11.5px;min-width:0;white-space:nowrap;overflow:hidden;flex:0 1 auto}
.pair .mono{font-size:11px;overflow:hidden;text-overflow:ellipsis}
.chrow .icb{flex:none}
.pair .xs,.scope .xs{width:11px;height:11px;color:var(--t3)}
.x2sp{flex:1 1 0;min-width:0}
.x2n{font-size:12px;flex:none}
.x2cols{display:grid;grid-template-columns:minmax(0,1fr) 210px;flex:1;min-height:0}
.x2main{display:flex;flex-direction:column;min-width:0;min-height:0;overflow:hidden}
.fl2{display:flex;flex-direction:column;gap:1px;padding:8px;min-width:0;flex:none}
.x2cols .fl2{border-left:1px solid var(--line);padding:10px 8px}
.flf{display:flex;align-items:center;gap:8px;height:28px;padding:0 10px;border-radius:8px;border:1px solid var(--line);font-size:12px;color:var(--t1);margin-bottom:6px}
.flf .ic{color:var(--t3)}
.fli{display:flex;align-items:center;gap:7px;height:28px;padding:0 8px;border-radius:7px;font-size:12.5px;color:var(--t2)}
.fli.on{background:var(--sel);color:var(--t1)}
.fli .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fh2{display:flex;align-items:center;gap:8px;height:34px;padding:0 10px 0 12px;background:var(--raise);border-bottom:1px solid var(--line);font-size:12.5px;color:var(--t1);flex:none}
.fh2 .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.x2seg span{height:22px;padding:0 8px;font-size:11.5px}
.d2{display:flex;flex-direction:column;flex:none;min-width:0}
.hh2{font-family:var(--mono);font-size:11px;color:var(--t3);padding:6px 12px 4px}
.l{display:grid;grid-template-columns:44px 14px minmax(0,1fr);font-family:var(--mono);font-size:11.5px;line-height:19px;padding-right:10px;white-space:pre-wrap;overflow-wrap:anywhere;color:var(--t2);position:relative}
.l i{font-style:normal;text-align:right;padding-right:8px;color:var(--t3);user-select:none}
.l b{font-weight:400;color:var(--t3)}
.l code{font:inherit;color:inherit}
.l.add{background:var(--raise);color:var(--t1)}
.l.del{background:var(--red-bg);color:var(--red)}
.l.hov i.plus{background:var(--btn);color:var(--btnt);border-radius:5px;width:16px;height:16px;line-height:15px;text-align:center;margin:1.5px 6px 0 auto;padding:0;font-family:var(--sans);font-size:13px}
.l.lsel{background:var(--sel);box-shadow:inset 2px 0 var(--t1)}
.l.hov{background:var(--sel)}
.cmt2{margin:4px 12px 6px 56px;border:1px solid var(--line2);border-radius:10px;background:var(--main);font-family:var(--sans);font-size:12px;color:var(--t2);padding:8px 10px;display:flex;flex-direction:column;gap:8px;white-space:normal}
.cmt2 b{font-weight:500;color:var(--t1)}
.cmt2 .ta{min-height:44px;border:1px solid var(--line2);border-radius:8px;padding:6px 8px;color:var(--t1)}
.cmt2 .row{display:flex;align-items:center;gap:6px}
.x2src{font-family:var(--mono);font-size:11.5px;line-height:19px;padding:8px 0}
.md2{padding:12px 16px;font-size:13px;line-height:1.55;color:var(--t2)}
.md2 h1,.md2 h2,.md2 h3{margin:10px 0 4px;color:var(--t1);font-weight:600}
.md2 h1{font-size:17px}.md2 h2{font-size:14.5px}.md2 h3{font-size:13.5px}
.x2note{font-size:12px;color:var(--t3);padding:8px 12px}
.x2banner{display:flex;align-items:center;gap:10px;margin:10px 12px;padding:10px 12px;border-radius:10px;background:var(--raise);color:var(--t2);font-size:12.5px}
.x2banner.err{background:var(--red-bg);color:var(--red)}
.x2banner .sp{flex:1}
.drow.sk{align-items:center;justify-content:space-between;height:36px}
.skb{display:inline-block;height:9px;border-radius:5px;background:var(--sel)}
.x2kb{display:flex;flex-wrap:wrap;gap:10px;font-size:11.5px;color:var(--t3);padding:6px 10px}
.x2kb kbd{font-family:var(--mono);font-size:10.5px;background:var(--raise);border-radius:5px;padding:1px 5px;color:var(--t2)}
.x2crumb{display:flex;align-items:center;gap:6px;padding:6px 12px;font-size:12px;color:var(--t3);border-bottom:1px solid var(--line);flex:none}
.x2code{flex:1;min-height:0;overflow:hidden}
.x2code .l{grid-template-columns:44px minmax(0,1fr)}
.x2code .l.chg{box-shadow:inset 2px 0 var(--t2)}
"""

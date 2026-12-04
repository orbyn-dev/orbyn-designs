"""Orbyn Crew designs: builds artifacts/crew-designs.html.

The page reuses the head (tokens, CSS, icons, theme switch script: kit/crew_head_pinned.html) and the shell
markup (unified title row, sidebar, thread, side panel: kit/crew_shell_pinned.html, a snapshot of the Engineer
Designs made by kit/crew_shell_snapshot.py), so Crew is drawn in the same pieces and never forks a second chat.
NOT RERUN since pass 407: artifacts/crew-designs.html is the source of truth and is changed only by the idempotent kit/fix_crew_pass_*.py scripts; a rebuild drops those passes. Before that it was idempotent. Rebuild: `python3 kit/crew.py` from the repository root (no environment variable, no other input than kit/).
Resync with a newer Engineer shell: `python3 kit/crew_shell_snapshot.py [--ref <ref>]`, then rebuild and look at the frames that moved.
Part 1: decisions, placement, Crew map, Taskboard. Part 2: Flow (crew_flow.py). Part 3: levels, join, leases, lanes, route, Needs you (crew_part3.py).
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "artifacts")
ENG = open(os.path.join(HERE, "crew_shell_pinned.html"), encoding="utf-8").read()   # the Engineer shell, snapshotted by kit/crew_shell_snapshot.py (no moving source)
OUT = os.path.join(ART, "crew-designs.html")


# ---------------------------------------------------------------- pieces
def sec_of(i):
    return re.search(r'<section id="%s">.*?</section>' % re.escape(i), ENG, re.S).group(0)


SHELL = sec_of("shell-console")
TB = re.search(r'<div class="tb">.*?</div></div>' if False else r'<div class="tb"><div class="lights">.*?aria-label="Forward">.*?</span></div>', SHELL, re.S).group(0)
TBC = TB.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"')
SIDE = re.search(r'<aside class="side">.*?</aside>', SHELL, re.S).group(0)
THREAD_COL = re.search(r'<main class="emain ">(.*?)<aside class="panel">', SHELL, re.S).group(1)  # the ecol, the real thread
JS = ENG[ENG.rfind("<script>"):]
HEAD = open(os.path.join(HERE, "crew_head_pinned.html"), encoding="utf-8").read()   # the pinned page head (tokens and CSS); fix_crew_final_pass.py reads the same file


def ic(n, cls="ic sm", st=""):
    s = f' style="{st}"' if st else ""
    return f'<svg class="{cls}" aria-hidden="true"{s}><use href="#i-{n}"/></svg>'


def pill(kind, label, spin=False, icon=None):
    lead = '<i class="spin" aria-label="Working"></i>' if spin else (ic(icon) if icon else '<i class="sd"></i>')
    return f'<span class="st {kind}">{lead}{label}</span>'


STATE = {
    "queued": ("neutral", "Queued", False, None),
    "routed": ("neutral", "Routed", False, None),
    "running": ("info", "Running", True, None),
    "verifying": ("info", "Verifying", True, None),
    "needs": ("warn", "Needs you", False, None),
    "passed": ("ok", "Passed", False, None),
    "failed": ("err", "Failed", False, None),
    "stale": ("neutral", "Quiet", False, "clock"),
    "stuck": ("warn", "May be stuck", False, "clock"),
    "blocked": ("neutral", "Blocked", False, "lock"),
    "cancelled": ("neutral", "Cancelled", False, None),
    "stopped": ("neutral", "Stopped", False, None),
    "idle": ("neutral", "Idle", False, None),
}


def sp(state, label=None):
    k, l, spin, icon = STATE[state]
    return pill(k, label or l, spin, icon)


def preview():
    return '<span class="cwpv">Preview</span>'


# ---------------------------------------------------------------- crew CSS
CSS = """
.app:not([data-th="dark"]):not([data-th="dim"]){--red:#c22020}
.cwbtnred{background:#b91c1c;color:#fff}
/* Orbyn Crew (Preview). Text uses t1 to t3; amber means needs you; red means failed; blue only while work runs. */
.cwpv{display:inline-flex;align-items:center;height:18px;padding:0 7px;border-radius:999px;font-size:11px;font-weight:500;color:var(--t2);box-shadow:inset 0 0 0 1px var(--line2);margin-left:6px}
.cwpg{display:flex;flex-direction:column;min-width:0;min-height:0;flex:1}
.cwtabs{display:flex;align-items:center;gap:8px;padding:8px 20px;border-bottom:1px solid var(--line);flex:none}
.cwtabs .segx{flex:none}.cwtabs .end{margin-left:auto;display:block;flex:1;color:var(--t3);font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;text-align:right}
.cwtool{display:flex;align-items:center;gap:8px;padding:8px 20px;flex:none;color:var(--t3);font-size:12px;border-bottom:1px solid var(--line)}
.cwtool .fil{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t2);font-size:12px}
.cwtool .fil.on{background:var(--sel);color:var(--t1)}
.cwtool .srch{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t3);width:200px}
.cwmap{position:relative;flex:1;min-height:0;overflow:hidden;padding:0}
.cwmap svg.cwed{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.cwed path{fill:none;stroke:var(--t4);stroke-width:1.5}
.cwed path.m{stroke:var(--t3);stroke-dasharray:4 4}
.cwed path.mn{stroke:var(--t3);stroke-dasharray:1.5 4;stroke-linecap:round}
.cwn{position:absolute;width:264px;background:var(--main);border-radius:12px;box-shadow:0 0 0 1px var(--line2);padding:10px 12px;display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--t2);min-width:0}
.cwn.klead{box-shadow:0 0 0 1px var(--t4)}

.cwn.csel{box-shadow:0 0 0 2px var(--t1)}
.cwn.cneeds{box-shadow:0 0 0 1px var(--amber-line);background:var(--amber-bg)}
.cwn.cfail{box-shadow:0 0 0 1px var(--red);background:var(--red-bg)}
.cwn.cdim{background:var(--raise)}
.cwn .h{display:flex;align-items:center;gap:8px;min-width:0}
.cwn .h b{font-weight:500;color:var(--t1);white-space:nowrap}
.cwn .mdl2{color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11.5px}
.cwn .why{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwn.klead .mdl2,.cwn.kworker .mdl2{font-size:11px}
.cwn .h .mdl{color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.cwn .h .st{margin-left:auto;flex:none}
.cwn .h .ur+.st{margin-left:0}
.cwn .stp{color:var(--t1);line-height:1.35}
.cwn .why{color:var(--t3);line-height:1.35}
.cwn .mt{display:flex;flex-wrap:wrap;gap:3px 10px;color:var(--t3);font-size:11.5px}
.cwn .mt span{display:inline-flex;gap:4px;align-items:center;white-space:nowrap}
.cwn .mt .num{color:var(--t3)}
.cwn .ur{display:inline-flex;align-items:center;gap:5px;color:var(--t2)}
.cwn .ur i{font-style:normal;min-width:16px;height:16px;border-radius:8px;background:var(--sel);color:var(--t1);font-size:11px;display:inline-grid;place-items:center;padding:0 4px}
.cwn .acts2{display:flex;gap:6px;margin-top:2px}
.cwn .acts2 .ghost,.cwn .acts2 .btn{height:26px;font-size:12px;padding:0 10px}
.cwn.ksub{width:236px;padding:7px 10px;gap:3px;background:var(--raise);box-shadow:none}
.cwn.ksub .h b{font-weight:500}
.cwn.ksub.cghost{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);border-style:dashed}
.cwn.ksub.cnr{background:transparent;box-shadow:none;border:1px dashed var(--line2);color:var(--t3)}
.cwlab{position:absolute;display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:999px;background:var(--main);box-shadow:0 0 0 1px var(--line2);font-size:11px;color:var(--t2);white-space:nowrap}
.cwlab b{font-weight:500;color:var(--t1)}
.cwlab.q{box-shadow:0 0 0 1px var(--amber-line);color:var(--amber-text);background:var(--amber-bg)}
.cwbn{display:flex;align-items:center;gap:10px;margin:10px 20px 0;padding:9px 12px;border-radius:10px;font-size:12.5px;color:var(--t1);background:var(--raise);flex:none}
.cwbn.amber{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.cwbn.red{background:var(--red-bg)}
.cwbn .acts{margin-left:auto;display:flex;gap:6px}
.cwbn .ghost,.cwbn .btn{height:26px;font-size:12px;padding:0 10px}
.cwsum{display:flex;gap:16px;padding:10px 20px;color:var(--t3);font-size:12px;flex:none}
.cwsum b{font-weight:500;color:var(--t1)}
.cwdet{width:300px;border-left:1px solid var(--line);display:flex;flex-direction:column;flex:none;min-height:0;overflow:hidden;background:var(--main)}
.cwdet .dh{padding:12px 14px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:4px}
.cwdet .dh b{font-weight:500;color:var(--t1);font-size:13px}
.cwdet .kv2{display:grid;grid-template-columns:96px minmax(0,1fr);gap:7px 10px;padding:12px 14px;font-size:12px;color:var(--t3)}
.cwdet .kv2 b{font-weight:400;color:var(--t1);min-width:0;overflow-wrap:anywhere}
.cwdet .dh2{padding:10px 14px 4px;font-size:11.5px;color:var(--t3)}
.cwdet .msg{margin:0 14px 6px;padding:7px 10px;border-radius:8px;background:var(--raise);font-size:12px;color:var(--t2);line-height:1.4}
.cwdet .msg small{display:block;color:var(--t3);font-size:11px;margin-bottom:2px}
.cwdet .da{margin-top:auto;padding:12px 14px;border-top:1px solid var(--line);display:flex;gap:6px;flex-wrap:wrap}
.cwdet .da .ghost,.cwdet .da .btn{height:28px;font-size:12px}
.cwrow{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;align-items:center;padding:8px 12px;border-radius:10px;color:var(--t2);font-size:12.5px}
.cwrow.on{background:var(--sel)}
.cwrow b{font-weight:500;color:var(--t1)}
.cwrow small{display:block;color:var(--t3);font-size:11.5px;margin-top:1px}
.cwtree{display:flex;flex-direction:column;gap:2px;padding:6px 8px;overflow:hidden;min-height:0}
.cwtree .ind{padding-left:18px;border-left:1px solid var(--line2);margin-left:14px}
.cwtree .cwrow .cwl{display:flex;gap:8px;align-items:flex-start;min-width:0}
.cwtree.d .cwrow{padding:4px 12px}
.cwtree .chv{color:var(--t4);margin-top:2px;flex:none}
.cwtree .cwrow .cwl>div{min-width:0}
.cwtree .cwrow .cwl small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwgrp{display:flex;align-items:center;gap:8px;padding:6px 12px;color:var(--t3);font-size:11.5px}
.cwgrp .st{height:18px;font-size:11px;padding:0 7px}
.cwboard{display:flex;gap:10px;padding:14px 20px;flex:1;min-height:0;overflow:hidden}
.cwcol{display:flex;flex-direction:column;gap:8px;min-width:0;flex:1 1 0;min-height:0}
.cwcol.crail{flex:0 0 40px;align-items:center;background:var(--raise);border-radius:12px;padding:10px 0;gap:6px;color:var(--t3)}
.cwcol.crail .nmv{writing-mode:vertical-rl;font-size:12px;color:var(--t2);margin-top:6px}
.cwch{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--t2);padding:0 2px;flex:none;white-space:nowrap}
.cwch b{font-weight:500;color:var(--t1)}
.cwch .n{margin-left:auto;color:var(--t3);font-family:var(--mono);font-size:11px}
.cwch.amber b,.cwch.amber{color:var(--amber-text)}
.cwcards{display:flex;flex-direction:column;gap:8px;min-height:0;overflow:hidden;flex:1;padding:2px;margin:-2px}
.cwcard{background:var(--main);border-radius:11px;box-shadow:0 0 0 1px var(--line2);padding:9px 10px;display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--t2);min-width:0}
.cwcard.cneeds{background:var(--amber-bg);box-shadow:0 0 0 1px var(--amber-line)}
.cwcard.cfail{background:var(--red-bg);box-shadow:0 0 0 1px var(--red)}
.cwcard.csel{box-shadow:0 0 0 2px var(--t1)}
.cwcard.cdrag{box-shadow:0 8px 24px rgba(0,0,0,.18),0 0 0 1px var(--t3);transform:rotate(1.2deg)}
.cwcard.cghost{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);border:1px dashed var(--line2);color:var(--t3);min-height:48px}
.cwcard .k{display:flex;align-items:center;gap:6px;color:var(--t3);font-size:11.5px}
.cwcard .k b{font-weight:500;color:var(--t2)}
.cwcard .t{color:var(--t1);line-height:1.35;font-weight:500;font-size:12.5px;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}
.cwcard .e{display:flex;flex-direction:column;align-items:flex-start;gap:0;color:var(--t2);min-width:0}
.cwcard .e .mdl{color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwcard .ck{display:flex;align-items:center;gap:7px;color:var(--t3);font-size:11.5px}
.cwcard .bar{flex:1;height:4px;border-radius:2px;background:var(--line2);overflow:hidden;display:flex}
.cwcard .bar i{display:block;height:100%;background:var(--green-solid)}
.cwcard .bar i.f{background:var(--red-solid)}
.cwcard .bar i.p{background:var(--t4)}
.cwcard .ln{color:var(--t3);font-size:11.5px;display:flex;gap:5px;align-items:center}
.cwcard .ln.amb{color:var(--amber-text)}
.cwcard .ca{display:flex;gap:5px;margin-top:2px}
.cwcard .ca .ghost,.cwcard .ca .btn{height:24px;font-size:11.5px;padding:0 9px;border-radius:7px}
.cwcard.csm{padding:7px 9px;gap:4px}
.cwcolh{position:absolute;inset:0;border-radius:12px;box-shadow:inset 0 0 0 2px var(--t3);pointer-events:none}
.cwcol.cok .cwcards,.cwcol.cdrop{box-shadow:inset 0 0 0 1.5px var(--t3);border-radius:12px;background:var(--sel)}
.cwcol.cno{opacity:.5}
.cwdrop{display:flex;align-items:center;justify-content:center;gap:6px;min-height:52px;border-radius:10px;border:1.5px dashed var(--t3);color:var(--t1);font-size:12px;text-align:center;padding:4px 8px}
.cwmenu{background:var(--main);border-radius:12px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.16);padding:6px;display:flex;flex-direction:column;gap:1px;font-size:12.5px;color:var(--t2);min-width:0}
.cwmenu .it{display:flex;align-items:flex-start;gap:9px;padding:7px 9px;border-radius:8px;min-width:0}
.cwmenu .it.on{background:var(--sel);color:var(--t1)}
.cwmenu .it.off{color:var(--t3)}
.cwmenu .it b{font-weight:500;color:var(--t1)}
.cwmenu .it.off b{color:var(--t3)}
.cwmenu .it small{display:block;color:var(--t3);font-size:11.5px;line-height:1.35}
.cwmenu .hd{padding:6px 9px 4px;color:var(--t3);font-size:11.5px}
.cwmenu .sep{height:1px;background:var(--line);margin:4px 2px}
.cwdlg{background:var(--main);border-radius:14px;box-shadow:0 0 0 1px var(--line2),0 16px 48px rgba(0,0,0,.2);padding:16px;display:flex;flex-direction:column;gap:10px;font-size:12.5px;color:var(--t2)}
.cwdlg h4{margin:0;font-size:14px;font-weight:500;color:var(--t1)}
.cwdlg p{margin:0;color:var(--t3);line-height:1.5}
.cwdlg .ra{display:flex;gap:8px;justify-content:flex-end}
.cwdlg .opt{display:flex;gap:8px;align-items:center;padding:8px 10px;border-radius:9px;background:var(--raise);color:var(--t1)}
.cwdlg .fld2{display:flex;flex-direction:column;gap:5px}
.cwdlg .fld2 .inp{white-space:nowrap;border-radius:9px;background:var(--raise);padding:8px 10px;color:var(--t1);font-family:var(--mono);font-size:12px}
.cwov{position:absolute;inset:0;background:rgba(0,0,0,.18);display:flex;align-items:center;justify-content:center;z-index:30}
.cwstate{display:flex;flex-direction:column;gap:8px;align-items:center;text-align:center;justify-content:center;padding:0 8px;flex:1;max-width:460px;margin:auto}
.cwstate b{font-weight:500;font-size:15px;color:var(--t1)}
.cwstate p{margin:0;color:var(--t3);line-height:1.5}
.cwlist{display:flex;flex-direction:column;gap:6px;padding:12px 16px;overflow:hidden;min-height:0;flex:1}
.cwacc{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:10px;background:var(--raise);color:var(--t1);font-size:12.5px}
.cwacc .n{margin-left:auto;color:var(--t3);font-family:var(--mono);font-size:11px}
.cwacc.amber{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.cwchips{display:flex;gap:6px;padding:8px 12px;flex-wrap:nowrap;overflow:hidden;flex:none}
.cwtbl{display:grid;gap:0;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden;font-size:12.5px}
.cwtbl>div{padding:9px 12px;border-top:1px solid var(--line);color:var(--t2);min-width:0}
.cwtbl>div.h{border-top:0;background:var(--raise);color:var(--t3);font-size:11.5px}
.cwtbl>div b{font-weight:500;color:var(--t1)}
.cwlegend{display:flex;flex-wrap:wrap;gap:8px 18px;color:var(--t3);font-size:12px;padding:6px 20px 12px;flex:none}
.cwlegend span{display:inline-flex;align-items:center;gap:6px}
.cwns{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;padding:6px 4px}
.cwns .cwn{position:static;width:auto}
.cwcap{color:var(--t3);font-size:12px;line-height:1.45;padding-top:2px}
.dec{display:grid;gap:14px;padding:22px 26px;grid-template-columns:repeat(2,minmax(0,1fr))}
.dec h5{margin:0 0 6px;font-size:13px;font-weight:500;color:var(--t1)}
.dec p,.dec li{margin:0;color:var(--t2);font-size:12.5px;line-height:1.5}
.dec ul{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:3px}
.dec .bx{background:var(--raise);border-radius:12px;padding:14px 16px;min-width:0}
.dec .bx.wide{grid-column:1/-1}
.cwpseg{overflow:visible}
.app.uni.collapsed .cwpg>.ph:first-child:not(.bar),.app.uni.collapsed .emain>.ecol>.ph:first-child:not(.bar){padding-top:50px}
.app.uni.collapsed .cwpg>.flcr:first-child{margin-top:46px}
.app.uni.cwbare .ebody{padding-top:44px!important}
.panel{position:relative}
.cwpseg .segx span.ovf{padding:0 6px;color:var(--t2)}
.cwpseg .segx span.ovf.hot{background:var(--sel);color:var(--t1)}
.cwpseg .segx span.ovf{display:inline-flex;align-items:center;gap:4px}
.cwpseg .segx span.ovf .ovc{font-style:normal;font-size:11px;line-height:1;color:var(--t1)}
.cwpseg .segx span.ovf .ic{stroke-width:2.4}
.cwpmenu{position:absolute;right:10px;top:118px;z-index:30;min-width:150px}
.cwpmenu .mi{height:28px}
.cwpmenu .mi.on{background:var(--sel);color:var(--t1)}
.cwpmenu .mh2{padding:5px 9px 3px;color:var(--t3);font-size:11px}
/* fixed node heights so connector coordinates always meet the nodes (overrides above) */
.cwn.kworker,.cwn.klead{height:130px;overflow:hidden}
.cwn.kworker.hasacts{height:auto;min-height:130px;overflow:visible}
.cwn.klead .stp{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.cwn.kworker .stp{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwn .mt{flex-wrap:nowrap;overflow:hidden;min-width:0}
.cwn .mt span{min-width:0;overflow:hidden;text-overflow:ellipsis}
.cwn.ksub{height:auto;min-height:56px;overflow:hidden}
.cwn.ksub .stp{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.cwn.ksub .why{white-space:normal;overflow:hidden}.cwmenu .it>span:first-child{flex:0 0 16px}
"""

# ---------------------------------------------------------------- shell builders
def sidebar(crew_on=True, crew_n=None, thread_crew=True):
    s = SIDE
    badge = f'<span class="n{" amber" if False else ""}">{crew_n}</span>' if crew_n else ""
    crew = (f'<div class="nav{" on" if crew_on else ""}">{ic("flow", "ic")}Crew{preview()}{badge}</div>')
    old = '<div class="nav"><svg class="ic"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>'
    if old in s:
        s = s.replace(old, crew, 1)
    else:
        s = s.replace('Scheduled tasks</div>', 'Scheduled tasks</div>' + crew, 1)
    if thread_crew:
        s = s.replace('<span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>',
                      f'<span class="nm">Fix login redirect</span><span class="n">{ic("flow")} <i class="spin" aria-label="Working"></i></span>', 1)
    return s


def window(main, side=True, cls="", style="", collapsed=False, crew_on=True, crew_n="4", panel=None):
    tb = TB
    if collapsed:
        tb = tb.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"')
    cols = "minmax(0,1fr)" if (collapsed or not side) else "224px minmax(0,1fr)"
    aside = sidebar(crew_on, crew_n) if (side and not collapsed) else ""
    c = f"app uni has-side{' collapsed' if collapsed else ''} {cls}".strip()
    st = f' style="{style}"' if style else ""
    return (f'<div class="{c}"{st}>{tb}<div class="ebody" style="grid-template-columns:{cols}">{aside}'
            f'<main class="emain" style="grid-template-columns:minmax(0,1fr){" auto" if panel else ""}">{main}{panel or ""}</main></div></div>')


def redaction_badge(dot=False):
    """The shared "Redaction off" badge: one component for every Crew header. dot=True is the compact form for narrow headers."""
    if dot:
        return f'<span class="t9rb t9dot" role="img" aria-label="Redaction off" title="Redaction off for this project">{ic("eye")}</span>'
    return f'<span class="t9rb">{ic("eye")}Redaction off</span>'


def ph_h3(redoff=False, dot=False):
    """The Crew page title with Preview, plus the shared redaction badge while redaction is off for the project."""
    return f'<h3>Crew{preview()}{redaction_badge(dot) if redoff else ""}</h3>'


def page_head(run="Login redirect crew", sub="Lead: Fix login redirect on Claude Code", acts=None, n_workers="3 workers", redoff=False, dot=False):
    a = acts if acts is not None else (f'<span class="ghost">{ic("pause")}Pause crew</span><span class="ghost">{ic("stop")}Stop crew</span>')
    return (f'<div class="ph">{ph_h3(redoff, dot)}<span class="sub">{run} · {sub} · {n_workers}</span>'
            f'<div class="acts">{a}</div></div>')


def tabs(active="Map", inbox=4, review=7, usage="Claude Code 412k of 1M tokens · Codex $3.20 of $10 · 2h 14m"):
    names = ["Flow", f"Review · {review}" if review else "Review", "Map", "Board", "Lanes", f"Inbox · {inbox}" if inbox else "Inbox", "Report"]
    seg = '<span class="segx">' + "".join(f'<span class="{"on" if n.split(" ")[0] == active else ""}">{n}</span>' for n in names) + '</span>'
    return f'<div class="cwtabs">{seg}<span class="end">{usage}</span></div>'


def page(active, body, inbox=4, head=None, banner="", review=7, usage="Claude Code 412k of 1M tokens · Codex $3.20 of $10 · 2h 14m", **kw):
    return (f'<div class="cwpg">{head or page_head(**kw)}{tabs(active, inbox, review, usage)}{banner}{body}</div>')


def stage(win_html, cap=""):
    c = f'<div class="cwcap">{cap}</div>' if cap else ""
    return f'<div class="stage">{win_html}</div>{c}'


# ---------------------------------------------------------------- nodes
def node(x, y, kind="worker", engine="Claude Code", model="Sonnet 5.5 · Medium", state="running", step="", why="", elapsed="4m 12s",
         usage="38k tokens", branch="crew/redirect-impl", lease="auth/redirect.ts", unread=0, cls="", w=None, label=None, acts=""):
    st = f"left:{x}px;top:{y}px" + (f";width:{w}px" if w else "")
    cl = ("cwn k" + kind + (" hasacts" if acts else "") + " " + " ".join("c" + c for c in cls.split())).strip()
    if kind == "sub":
        return (f'<div class="{cl}" style="{st}"><div class="h"><b>{engine}</b>{sp(state, label) if state else ""}</div>'
                f'<div class="mdl2">{model} · {elapsed} · {usage}</div><div class="stp">{step}</div></div>')
    meta = [f'<span>{ic("branch")}{branch}</span>' if branch else "", f'<span>{ic("lock")}{lease}</span>' if lease else ""]
    ur = f'<span class="ur">{ic("chat")}<i>{unread}</i> unread</span>' if unread else ""
    wy = f'<div class="why">{why}</div>' if why else ""
    sub2 = " · ".join(x for x in [model, elapsed, usage] if x)
    urh = f'<span class="ur" title="{unread} unread" style="white-space:nowrap;margin-left:auto;margin-right:-2px">{ic("chat")}{unread}</span>' if unread else ""
    urc = f'<span class="ur" style="white-space:nowrap;margin-left:auto">{ic("chat")}{unread} unread</span>' if unread else ""
    return (f'<div class="{cl}" style="{st}"><div class="h"><b>{engine}</b>{urh}{sp(state, label)}</div><div class="mdl2" style="display:flex;gap:8px;align-items:center"><span style="overflow:hidden;text-overflow:ellipsis">{sub2}</span></div>'
            f'<div class="stp">{step}</div>{wy}<div class="mt">{"".join(m for m in meta if m)}</div>{acts}</div>')


def lbl(x, y, text, kind="", bold=""):
    b = f"<b>{bold}</b>" if bold else ""
    return f'<span class="cwlab {kind}" style="left:{x}px;top:{y}px">{b}{text}</span>'


def edges(paths, w=900, h=540):
    return f'<svg class="cwed" width="{w}" height="{h}" aria-hidden="true">{"".join(paths)}</svg>'


def pth(d, cls=""):
    return f'<path d="{d}" class="{cls}"/>'


def elbow(x1, y1, x2, y2, cls=""):
    mx = (x1 + x2) // 2
    return pth(f"M{x1},{y1} H{mx} V{y2} H{x2}", cls)


MAP_PAD = 'style="padding:0"'


def canvas(items, ed, h=None, scale=None):
    st = f' style="height:{h}px"' if h else ""
    tr = f";transform:scale({scale});transform-origin:0 0;right:auto;width:900px" if scale else ""
    return f'<div class="cwmap"{st}><div style="position:absolute;left:20px;top:18px;right:20px;bottom:8px{tr}">{ed}{"".join(items)}</div></div>'


# standard crew used in most frames
def std_nodes(sel=None, states=("running", "verifying", "running")):
    lead = node(0, 185, "lead", "Claude Code", "Opus 5.5 · High", "running", "Waiting on 2 workers; reading the redirect tests report", elapsed="2h 14m", usage="412k tokens",
                branch="fix/login", lease="", cls="sel" if sel == "lead" else "", w=232)
    w1 = node(290, 0, "worker", "Claude Code", "Sonnet 5.5 · Medium", states[0], "Editing auth/redirect.ts", "Brief: use next inside the app", "4m 12s", "38k tokens",
              "crew/redirect-impl", "auth/redirect.ts", unread=1, cls="sel" if sel == "w1" else "")
    w2 = node(290, 160, "worker", "Codex", "GPT-5.5 · Medium", states[1], "Running check 3 of 3: npm test auth", "Brief: add tests for the redirect", "6m 40s", "52k tokens",
              "crew/redirect-tests", "auth/*.test.ts", cls="sel" if sel == "w2" else "")
    w3 = node(290, 320, "worker", "OpenCode", "DeepSeek V4 · High", states[2], "Reading auth/redirect.ts and callers", "Brief: review open redirects (read only)", "1m 58s", "19k tokens",
              "lead’s checkout", "none (read only)", unread=0, cls="sel" if sel == "w3" else "")
    s1 = node(596, 0, "sub", "Task agent · explorer", "Haiku 5.5", "running", "Reading 12 files in auth/", elapsed="0:48", usage="6k tokens")
    s2 = node(596, 90, "sub", "Task agent · test-runner", "Sonnet 5.5", "passed", "npm test auth: 48 passed", elapsed="0:21", usage="2k tokens")
    s3 = node(596, 178, "sub", "Collab agent · writer", "GPT-5.5", "running", "Writing tests for next=//evil.com", elapsed="1m 05s", usage="11k tokens")
    s4 = (f'<div class="cwn ksub cnr" style="left:596px;top:320px;width:236px"><div class="h"><b>OpenCode subagents</b></div>'
          f'<div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">Not an empty tree: not reported.</div></div>')
    return [lead, w1, w2, w3, s1, s2, s3, s4]


def std_edges(extra=(), msgs=True):
    e = [elbow(232, 250, 290, 65), elbow(232, 250, 290, 225), elbow(232, 250, 290, 385),
         elbow(554, 65, 596, 34), elbow(554, 65, 596, 125), elbow(554, 225, 596, 217),
         ] + ([pth("M300,134 V160", "m"), pth("M300,294 V320", "m")] if msgs else [])
    return edges(e + list(extra))


def std_labels():
    return [lbl(322, 136, "board fact · live", bold="Claude Code → Codex "),
            lbl(322, 296, "question · next turn", kind="", bold="Codex → OpenCode ")]


def legend():
    return ('<div class="cwlegend"><span><svg width="26" height="8" aria-hidden="true"><path d="M0 4H26" stroke="var(--t4)" stroke-width="1.5"/></svg>started by</span>'
            '<span><svg width="26" height="8" aria-hidden="true"><path d="M0 4H26" stroke="var(--t3)" stroke-width="1.5" stroke-dasharray="4 4"/></svg>talking to</span>'
            '<span>“live” means the message steered a turn in progress; “next turn” means it waits for the next turn</span></div>')


# ---------------------------------------------------------------- frames
SECTIONS = []  # (group, id, title, desc, stage_html)


def add(group, id, title, desc, st):
    SECTIONS.append((group, id, title, desc, st))


# --- decisions
dec = f"""<div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto;min-height:560px">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto"><div class="dec">
<div class="bx"><h5>What Crew answers</h5><p>Without reading a transcript, a person can see who (an engine, a crew worker, or an engine’s own subagent) is working on what, why, and whether it is proven. Code, not a model, routes the work, carries the messages and decides pass or fail.</p></div>
<div class="bx"><h5>Where it lives (no duplicate destinations)</h5><ul><li><b>Crew page</b>, one item in the sidebar after Scheduled tasks: every crew across projects, then one crew with Flow (its home), Map, Board, Lanes, Inbox and Report tabs.</li><li><b>Crew tab</b> in the thread’s side panel of a thread that leads a crew: the same views for this thread’s crew, compact. “Open in Crew” goes to the page; it is the same crew, not a copy.</li><li>The lead’s thread row in the sidebar shows a crew mark and the usual amber dot when something needs you.</li></ul></div>
<div class="bx"><h5>A node shows</h5><ul><li>Engine, then model and effort</li><li>State, in words (Running, Verifying, Needs you, Passed, Failed, Quiet, May be stuck, Blocked, Stopped, Cancelled)</li><li>What it is doing now, in plain words, and why (its brief)</li><li>Elapsed time and usage</li><li>Worktree and branch, and its file lease</li><li>Unread messages</li></ul></div>
<div class="bx"><h5>A task card shows</h5><ul><li>Kind (plan, implement, review, test, research, ui, docs) and the outcome in a line</li><li>Engine and model, and who owns it</li><li>Checks passed of total, with a bar</li><li>Last activity, and its lease</li><li>Actions: Reassign engine, Cancel, Add check, Answer, Open</li></ul></div>
<div class="bx"><h5>Honesty rules</h5><ul><li>An engine that reports no subagents says “Subagents not reported”, never an empty tree.</li><li>Nothing says “live” for an ACP engine. Its messages say “next turn”.</li><li>Everything in Crew is labelled <b>Preview</b>; Auto routing too. No claim of a pass rate until real numbers exist.</li><li>Colour: ink for the interface, amber means needs you, red means failed, and blue appears while work runs.</li></ul></div>
<div class="bx"><h5>States drawn without a cap</h5><p>Empty, one worker, many (12 and more), a deep subagent tree, failed, quiet, may be stuck, blocked, stopped for budget, cancelled, offline engine, engine not signed in, a worker that reports no subagents, a narrow panel (320) and a narrow window (640). For Flow also: 11 reviewer lanes, a long fix loop, stages skipped by a repo rule, a reviewer whose engine is offline, a review still running, a replay, and the last stage in three states. The frames are grouped by area: the Crew map and the Taskboard; Flow and the reviewer lanes; member levels, joining a crew, leases, conversation lanes, the Route card and the Needs you inbox with its attention budget; Settings › Crew, the task report as claims with their checks and evidence, contract facts, disagreement between reviewers, trying a stage on another engine, proof on the pull request and the Auto engine picker; and Autopilot: its setting, the approval log, risk tiers, the merge queue, the Review queue, watch on main, the daily digest, trust scores and background crews. A Motion page follows.</p></div>
<div class="bx wide"><h5>Reviews are separate runs, and Flow is the home of Crew</h5><ul><li>Stages per task: Brief, Route, Build, Checks, Code review, Security review, Finding check, Merge queue, Main (watched) and You (review after the merge). Flow draws all of them, for one task or the whole crew. PR review is optional by default and becomes a lane in Code review when a rule requires it.</li><li>Each review lane is its own run on a read-only checkout, given the diff, the brief’s purpose and the check results, never the author’s transcript. The router prefers a different engine from the author. A Security review is always its own run and lane with its own engine badge, so it can never be mistaken for something inside Claude or Codex.</li><li>No limit on lanes. You can add one at any time, also after a pass; repo rules add lanes (for example, auth changed adds Security) and say which rule did.</li><li>Gates are decided by code, a confirmed finding or you. Model review is advisory: only confirmed findings block, and unconfirmed ones stay visible.</li><li>You are always the last stage. With Full Autopilot, the default, you review what reached main after the merge: Looks good, Comment or Revert. With Autopilot On a High risk change waits for you before the merge; with Off every change does.</li></ul></div>
<div class="bx wide"><h5>Decisions of record (Products Research)</h5><ul>
<li><b>Scope:</b> the Crew page shows the current project’s crews by default. An “All projects” filter groups crews by project, and the choice is remembered per person.</li>
<li><b>Map or list:</b> the map switches to the grouped list by itself past 8 workers. Each crew has a Map/List toggle that is remembered; below 8 the person can still choose List.</li>
<li><b>Quiet and stuck:</b> a running task with no engine event for 5 minutes shows a neutral “Quiet for 5 min”, not amber; a running check or shell job counts as an event. At 15 minutes the task moves to Needs you as “May be stuck”, with Nudge, Cancel and Reassign.</li>
<li><b>Budget:</b> the person sets it when starting a crew, with a default in Settings. With none set, the header shows raw usage per engine, in each engine’s own unit (tokens or cost), and never one mixed percentage. When the budget runs out the task becomes Stopped with the reason “budget”, not Failed.</li>
<li><b>Cards:</b> a person can cancel or reassign a card and never move it between states by hand. Passed and Stopped collapse to rails. An engine that is offline or not signed in turns its tasks to Needs you, and Crew never falls back to another engine silently.</li>
<li><b>Before You can merge (default):</b> Checks, Code review, Security review, Finding check, and CI when the repo has CI. Security is skipped automatically for a docs-only diff, shown as “skipped: docs only”. PR review is optional by default and required when a rule says so.</li>
<li><b>Rules:</b> they live in <span class="num">.orbyn/crew.json</span> in the repo and can add stages or tighten, and never loosen. Personal defaults live in Settings. “Run it anyway” stays on every skipped stage, because a rule can require stages or forbid skipping them, but can never forbid more verification. A person, with a recorded reason, can remove a required lane, and never one a rule marks locked; security lanes added by security rules are locked by default. Agents and the lead can never remove a lane.</li>
<li><b>Replay and artifacts:</b> replay keeps the full event log for every task: the ledger is hash-chained and never truncated. Large artifacts (logs, screenshots) can be pruned after 30 days with their hash kept.</li>
<li><b>Joining:</b> an L0 member joins over MCP at a local endpoint, http://127.0.0.1:&lt;port&gt;/crew/&lt;crew-id&gt;/mcp, with the token as a Bearer header. The join sheet has a tab per harness (Claude Code, Codex, OpenCode, Other with raw MCP JSON); the commands are marked Example because Engineering checks each tool’s syntax when it builds. The token is shown once with Copy, then its last 4 characters. A token works for 1 hour (default), 24 hours or until the crew ends, once, and binds to the member that joins. Remote agents use a separate “Invite remote agent” path over A2A.</li>
<li><b>Leases, limits and interruptions:</b> the lead has 2 minutes on a lease conflict before it goes to Needs you. Three exchanges between two members before the lead is told, and 30 posts per member per run, are read-only defaults in Settings › Crew that a repo rule can lower. Low-risk questions are batched and wait up to 10 minutes; high-risk ones (irreversible, security, money, data loss) interrupt at once.</li>
<li><b>Route card and L0:</b> no pass rates until they are measured: “No verified results yet · using defaults”, with the reasons. A rate always comes with its sample size, such as “8 of 10 passed · last 30 days”; numbers in these frames are Sample data. L0 members always show “Subagents not reported” and a “Self-reported” tag.</li>
<li><b>Autopilot:</b> Full is the default. The lead answers agents’ requests inside limits set in code (a hard-denied list that applies in every mode); medium-risk requests need a second key from a different vendor, and if the keys disagree the action is denied. Verified work merges through a merge queue that re-checks the combined state, main is watched, and the person reviews what reached main (Looks good, Comment, Revert). High risk merges and goes to the top of the Review queue under Full, waits for the person before the merge under On, and every change waits under Off. Person-only requests are denied and work continues. Three denials in a row or 20 in a run stop a task (“too many denials”). Review windows: High within 4 hours (top of the queue, with an overdue alert), Medium 24 hours, Low batched with no deadline and listed in the digest. The daily digest goes out at 17:00 local time, with a notification that can be switched off and none when nothing happened. Crew opens on Review when items are waiting, otherwise on Flow. An automatic revert needs a check that fails with the merge, passes without it and reproduces twice; a flaky or one-off failure goes to Asks you. A revert that other merges depend on lists them and asks you before reverting them together, even under Full. Under Full a medium-risk request with one vendor signed in is denied rather than asked, and a non-blocking Needs you item says “Sign in to a second engine to allow X”; under On or Off it asks you. A background crew’s budget is set when it is created, with a default in Settings; reaching it means Stopped (budget), and the run lands in the Review queue with what it finished. Trust scores always show their sample, and a rate from 10 merges up.</li>
<li><b>Same engine:</b> if no engine but the author’s is signed in, Crew asks you first (“Run on the same engine once”, “Sign in to another engine”, “Wait”). A same-engine review carries a “Same engine as author” badge on the lane and in the PR proof. Settings can allow it by default, never silently.</li>
</ul></div>
<div class="bx wide"><h5>Example data</h5><p>The run is “Login redirect crew”: a lead on Claude Code (Opus 5.5) hands three tasks to Claude Code (Sonnet 5.5), Codex and OpenCode. Model names, token counts and times are examples, not measurements.</p></div>
</div></main></div></div>"""
add("0. Decisions", "crew-decisions", "Crew decisions", "What each node and card shows, where Crew lives in the navigation, the honesty rules and what parts 1 and 2 cover.", f'<div class="stage">{dec}</div>')


# --- placement: panel tab and sidebar
SEG_W = {"Flow": 35.3, "Review": 48.1, "Map": 33.1, "Board": 41.5, "Lanes": 41.8, "Inbox": 49.2, "Report": 45.4}
SEG_SLACK = 1.1                       # the app measures real widths; the split is drawn with 10% room so a wider font never clips a tab
SEG_COUNT_W = 10.0                    # a count after the name ("Inbox 4") adds this much


def seg_split(names, active, width):
    """Panel tab overflow rule: slots by measured width; tabs that don't fit go to the overflow menu; the active tab is always visible
    (a tab chosen from the menu takes the last visible slot). Returns (visible, hidden)."""
    wd = lambda n: SEG_W.get(n.split(" ")[0], 44.0) * SEG_SLACK + (SEG_COUNT_W if len(n.split(" ")) > 1 else 0.0)
    avail = width - 1 - 20 - 4          # border, 2 x 10 padding, the control's own padding
    if sum(wd(n) for n in names) + 2 * (len(names) - 1) <= avail:
        return list(names), []
    room = avail - 32                    # the ⋯ slot and its gap
    vis, used = [], 0.0
    for n in names:
        w = wd(n) + (2 if vis else 0)
        if used + w > room:
            break
        vis.append(n)
        used += w
    act = next(n for n in names if n.split(" ")[0] == active)
    if act not in vis:
        vis[-1] = act
    return vis, [n for n in names if n not in vis]


def panel_crew(body, width=380, active="Map", n_inbox=4, menu_open=False, redoff=False):
    strip = ("".join(f'<span class="ptab{" on" if t == "Crew" else ""}" role="tab" tabindex="0" aria-selected="{str(t == "Crew").lower()}" aria-label="{t}" title="{t}">{ic(i)}</span>'
                     for t, i in [("Changes", "diff"), ("Activity", "activity"), ("Side chat", "side"), ("Crew", "flow")]))
    names = ["Flow", "Review", "Map", "Board", "Lanes", f"Inbox {n_inbox}", "Report"]
    vis, hid = seg_split(names, active, width)
    seg = '<span class="segx" role="tablist" aria-label="Crew views">' + "".join(f'<span role="tab" aria-selected="{str(n.split(" ")[0] == active).lower()}" class="{"on" if n.split(" ")[0] == active else ""}">{n}</span>' for n in vis)
    if hid:
        hcount = [n.split(" ")[1] for n in hid if len(n.split(" ")) > 1]
        chip = f'<i class="ovc" aria-hidden="true">{hcount[0] if len(hcount) == 1 else "·"}</i>' if hcount else ""
        seg += f'<span class="ovf{" hot" if menu_open else ""}" role="button" aria-haspopup="menu" aria-label="More Crew views{(", " + str(len(hcount)) + " with a count") if hcount else ""}" title="More Crew views">{ic("more")}{chip}</span>'
    seg += '</span>'
    menu = ""
    if hid and menu_open:
        menu = ('<div class="menu cwpmenu" role="menu"><div class="mh2">More Crew views</div>' + "".join((f'<div class="mi" role="menuitem">{n.split(" ")[0]}<span class="k">{n.split(" ")[1]}</span></div>' if len(n.split(" ")) > 1 else f'<div class="mi" role="menuitem">{n}</div>') for n in hid) + '</div>')
    return (f'<aside class="panel" style="width:{width}px"><div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">{strip}'
            f'<span class="padd" aria-label="Open a tab">{ic("plus")}</span><span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="Maximise panel">{ic("max")}</span>'
            f'<span class="icb" role="button" aria-label="Close side panel">{ic("x")}</span></span></div>'
            f'<div class="phd2"><b>Crew</b>{preview()}{redaction_badge(True) if redoff else ""}<span class="pha"><span class="ghost" style="height:24px;font-size:12px;padding:0 9px">Open in Crew</span>'
            f'<span class="icb" role="button" aria-label="Tab menu">{ic("more")}</span></span></div>'
            f'<div class="cwpseg" style="padding:8px 10px;flex:none">{seg}</div>{menu}{body}</aside>')


def tree_row(name, model, state, step, ind=0, chev=True, extra="", on=False, unread=0, sub=False):
    ur = f' · <span class="ur">{unread} unread</span>' if unread else ""
    ch = ic("down", "ic sm chv") if chev else '<span style="width:16px"></span>'
    return (f'<div class="cwrow{" on" if on else ""}"><div class="cwl">{ch}<div><b>{name}</b> <span style="color:var(--t3)">{model}</span>'
            f'<small>{step}{ur}</small></div></div>{sp(state)}</div>')


def compact_tree(w3_state="running"):
    r = tree_row("Claude Code", "Opus 5.5 · lead", "running", "Waiting on 2 workers")
    r += '<div class="ind">' + tree_row("Claude Code", "Sonnet 5.5", "running", "Editing auth/redirect.ts", unread=1, on=True)
    r += '<div class="ind">' + tree_row("explorer", "Task agent", "running", "Reading 12 files in auth/", chev=False) + tree_row("test-runner", "Task agent", "passed", "npm test auth: 48 passed", chev=False) + '</div>'
    r += tree_row("Codex", "GPT-5.5 · Medium", "verifying", "Running check 3 of 3")
    r += '<div class="ind">' + tree_row("writer", "Collab agent", "running", "Writing tests for next=//evil.com", chev=False) + '</div>'
    r += tree_row("OpenCode", "DeepSeek V4 · High", w3_state, "Reading auth/redirect.ts and callers", chev=False)
    r += '<div class="ind"><div class="cwrow" style="color:var(--t3);padding-left:30px">Subagents not reported</div></div></div>'
    return f'<div class="cwtree">{r}</div>'


def thread_win(panel_html, w=None, collapsed=False):
    st = f"width:{w}px" if w else ""
    return (f'<div class="app uni has-side{" collapsed" if collapsed else ""}" style="{st}">{TB}'
            f'<div class="ebody" style="grid-template-columns:{"minmax(0,1fr)" if collapsed else "224px minmax(0,1fr)"}">{"" if collapsed else sidebar(False, "4")}'
            f'<main class="emain" style="grid-template-columns:minmax(0,1fr) auto">{THREAD_COL}{panel_html}</main></div></div>')


add("1. Where Crew lives", "crew-panel-map", "Side panel: Crew tab, Map",
    "In a thread that leads a crew, the side panel gets a Crew tab in its fixed icon slots, with Map, Board, Lanes, Inbox and Report as a segmented control. The row for each worker nests its engine’s own subagents. Open in Crew goes to the Crew page for the same crew. The lead’s row in the sidebar carries a crew mark.",
    stage(thread_win(panel_crew(compact_tree()))))

# board in panel
def mini_card(kind, title, eng, chk, state="", last="", cls="", lease="", extra=""):
    ck = ""
    if chk:
        a, b, f = chk
        ck = (f'<div class="ck"><div class="bar"><i style="width:{a*100//b}%"></i>{"<i class=f style=width:" + str(f*100//b) + "%></i>" if f else ""}</div>{a}/{b}</div>')
    return (f'<div class="cwcard csm {" ".join("c" + c for c in cls.split())}"><div class="k"><b>{kind}</b>{ "· " + last if last else ""}</div><div class="t">{title}</div>'
            f'<div class="e">{eng}</div>{ck}{extra}</div>')


def panel_board():
    def grp(name, kind, n, cards):
        return f'<div class="cwgrp">{sp(kind, name)}<span class="num" style="margin-left:auto">{n}</span></div><div style="padding:0 10px;display:flex;flex-direction:column;gap:6px">{cards}</div>'
    def acc(name, kind, n):
        return f'<div class="cwacc" style="margin:0 10px">{ic("right")}{sp(kind, name)}<span class="n">{n}</span></div>'
    return ('<div style="overflow:hidden;min-height:0;flex:1;display:flex;flex-direction:column;gap:6px;padding-bottom:8px">'
            + grp("Needs you", "needs", 1, mini_card("review", "Which redirect target wins: next or returnTo?", "OpenCode · DeepSeek V4", (0, 2, 0), last="1m ago", cls="needs"))
            + grp("Running", "running", 2, mini_card("implement", "Use next in the auth redirect", "Claude Code · Sonnet 5.5", (0, 3, 0), last="now") + mini_card("review", "Review the diff for open redirects", "OpenCode · DeepSeek V4", (0, 2, 0), last="12s ago"))
            + acc("Verifying", "verifying", 1) + acc("Queued", "queued", 1) + acc("Passed", "passed", 3) + acc("Stopped · Cancelled", "stopped", 2) + '</div>')


add("1. Where Crew lives", "crew-panel-board", "Side panel: Crew tab, Board",
    "The Board in the panel is a list grouped by state, because a panel is too narrow for columns: Needs you first, then Running, Verifying and Queued. Passed and Stopped groups are collapsed at the end. The full seven columns are on the Crew page.",
    stage(thread_win(panel_crew(panel_board(), active="Board"))))

add("1. Where Crew lives", "crew-panel-narrow", "Side panel at its minimum width (320)",
    "At 320 px the nesting indent shrinks, model names truncate with an ellipsis and the segmented control scrolls sideways. Nothing wraps into a second line of status.",
    stage(thread_win(panel_crew(compact_tree(), width=320))))

add("1. Where Crew lives", "crew-sidebar-row", "Sidebar: Crew page and the lead’s thread row",
    "Crew is one item after Scheduled tasks, labelled Preview, with a count only when something needs you (amber). A thread that leads a crew shows a crew mark before its status; the amber dot appears when a worker asks the person something.",
    stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend()), crew_n="4")))


exec(compile(open(os.path.join(HERE, "crew_flow.py"), encoding="utf-8").read(), "crew_flow.py", "exec"), globals())

# --- Crew page: Map
def map_page(items, ed, active="Map", banner="", extra_labels=(), h=None, **kw):
    return canvas(items + list(extra_labels), ed, h)


add("4. Crew map", "crew-map", "Crew map",
    "The live tree. The lead starts crew workers; each engine’s own subagents hang under the worker that started them. Dashed lines show who is talking to whom, and each message says whether it was delivered “live” (steered into a turn in progress) or “next turn”. Each node shows engine, model and effort, state, the step in plain words, elapsed time, usage, branch, lease and unread messages. Claude and Codex report their subagents; OpenCode doesn’t, so it says so.",
    stage(window(page("Map", canvas(std_nodes() + std_labels(), std_edges()) + legend()), crew_n="4")))

# empty
empty = (f'<div class="cwstate"><b>No workers yet</b><p>The lead hands tasks to other engines, and each worker appears here as it starts, with its subagents. Ask the lead in its thread, or start from a template.</p>'
         f'<div style="display:flex;gap:8px"><span class="btn">Open the lead thread</span><span class="ghost">How Crew works</span></div></div>')
add("4. Crew map", "crew-map-empty", "Crew map, empty",
    "A crew with a lead and no workers yet. It says what will happen and where to act, and offers no “Start” button because the lead starts workers.",
    stage(window(page("Map", empty, inbox=0, n_workers="no workers", review=0, usage="No usage yet"), crew_n=None)))

# one worker
one_items = [node(0, 120, "lead", "Claude Code", "Opus 5.5 · High", "running", "Waiting on 1 worker", elapsed="14m", usage="96k tokens", branch="fix/login", lease="", w=232),
             node(290, 120, "worker", "Codex", "GPT-5.5 · Medium", "running", "Editing auth/redirect.ts", "Brief: use next inside the app", "4m 12s", "38k tokens", "crew/redirect-impl", "auth/redirect.ts"),
             node(596, 120, "sub", "Collab agent · explorer", "GPT-5.5", "running", "Reading 12 files in auth/", elapsed="0:48", usage="6k tokens")]
add("4. Crew map", "crew-map-one", "Crew map, one worker",
    "The smallest crew: the lead, one worker and the worker’s own subagent. The canvas centres on it; it does not stretch it to fill the window.",
    stage(window(page("Map", canvas(one_items, edges([elbow(232, 186, 290, 186), elbow(554, 186, 596, 157)])) + legend(), inbox=0, n_workers="1 worker", usage="Claude Code 96k of 1M tokens · Codex $0.45 of $10 · 14m"), crew_n=None)))

# many
def row_big(name, model, state, step, ind=0, sub=False, lease="", unread=0, chev=True):
    return tree_row(name, model, state, step, ind, chev, unread=unread)


workers = [("Claude Code", "Sonnet 5.5 · Medium", "running", "Editing auth/redirect.ts"), ("Claude Code", "Sonnet 5.5 · Medium", "running", "Editing auth/session.ts"),
           ("Codex", "GPT-5.5 · Medium", "verifying", "Running check 3 of 3"), ("Codex", "GPT-5.5 · High", "running", "Writing tests for the redirect"),
           ("OpenCode", "DeepSeek V4 · High", "needs", "Asked: which target wins?"), ("OpenCode", "DeepSeek V4 · Medium", "running", "Reading callers"),
           ("Claude Code", "Haiku 5.5 · Low", "passed", "Renamed 14 test files"), ("Codex", "GPT-5.5 · Medium", "passed", "Updated 3 snapshots"),
           ("Claude Code", "Sonnet 5.5 · Medium", "failed", "Typecheck failed twice"), ("OpenCode", "DeepSeek V4 · Medium", "queued", "Waiting for a free engine"),
           ("Codex", "GPT-5.5 · Medium", "stale", "Quiet for 5 min"), ("Claude Code", "Sonnet 5.5 · Low", "cancelled", "Cancelled by you")]
many_rows = "".join(tree_row(n, m, s, st, chev=False) for n, m, s, st in workers[:9])
many_page = (f'<div class="cwtool"><span class="srch">{ic("search")}Find a worker</span><span class="fil on">All 12</span><span class="fil">{ic("alert")}Needs you 1</span>'
             f'<span class="fil">Running 4</span><span class="fil">Failed 1</span><span class="fil">Passed 2</span><span class="fil">{ic("down")}Group: Engine</span>'
             f'<span class="end" style="margin-left:auto">12 workers · 7 subagents</span></div>'
             f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 20px;padding:12px 20px;min-height:0;overflow:hidden">'
             f'<div><div class="cwgrp">Claude Code · 4 workers<span class="num" style="margin-left:auto">2 running</span></div><div class="cwtree d">'
             + tree_row("Sonnet 5.5 · Medium", "", "running", "Editing auth/redirect.ts", chev=True)
             + '<div class="ind">' + tree_row("explorer", "Task agent", "running", "Reading 12 files", chev=False) + tree_row("test-runner", "Task agent", "passed", "npm test auth", chev=False) + '</div>'
             + tree_row("Sonnet 5.5 · Medium", "", "running", "Editing auth/session.ts")
             + tree_row("Haiku 5.5 · Low", "", "passed", "Renamed 14 test files", chev=False)
             + tree_row("Sonnet 5.5 · Medium", "", "failed", "Typecheck failed twice", chev=False)
             + '</div><div class="cwgrp">Codex · 4 workers<span class="num" style="margin-left:auto">1 verifying</span></div><div class="cwtree d">'
             + tree_row("GPT-5.5 · Medium", "", "verifying", "Running check 3 of 3") + tree_row("GPT-5.5 · High", "", "running", "Writing tests for the redirect")
             + tree_row("GPT-5.5 · Medium", "", "passed", "Updated 3 snapshots", chev=False) + tree_row("GPT-5.5 · Medium", "", "stale", "Quiet for 5 min", chev=False)
             + '</div></div>'
             f'<div><div class="cwgrp">OpenCode · 3 workers<span class="num" style="margin-left:auto">1 needs you</span></div><div class="cwtree">'
             + tree_row("DeepSeek V4 · High", "", "needs", "Asked: which target wins?", chev=False, unread=1) + tree_row("DeepSeek V4 · Medium", "", "running", "Reading callers", chev=False)
             + tree_row("DeepSeek V4 · Medium", "", "queued", "Waiting for a free engine", chev=False)
             + '<div class="cwrow" style="color:var(--t3)">Subagents not reported by OpenCode</div></div>'
             f'<div class="cwgrp">Collapsed<span class="num" style="margin-left:auto">1</span></div><div class="cwtree">'
             + tree_row("Sonnet 5.5 · Low", "", "cancelled", "Cancelled by you", chev=False) + '</div>'
             f'<div class="cwcap" style="padding:8px 12px">Over about 8 workers the map becomes this grouped list. Group by engine, state or task kind; search finds a worker by engine, branch, file or step. “Map” returns to the tree for the selected group.</div></div></div>')
add("4. Crew map", "crew-map-many", "Crew map, many workers (12)",
    "Past eight workers a drawn tree stops being readable, so the map switches to a grouped, searchable list by itself, and a Map/List toggle on each crew remembers the person’s choice (below eight they can still choose List). The list groups by engine, state or kind: group by engine, state or kind; filter to Needs you, Running or Failed; search by engine, branch, file or step. Subagents stay nested and collapse under their worker.",
    stage(window(page("Map", many_page, inbox=4, n_workers="12 workers"), crew_n="4")))

# deep tree
def chain(x0, y0, depth, names):
    items, eds = [], []
    y = y0
    for i, (nm, md, stt, step) in enumerate(names):
        x = x0 + i * 40
        items.append(node(x, y, "sub", nm, md, stt, step, elapsed="1m 12s", usage="4k tokens", w=230))
        if i:
            px = x0 + (i - 1) * 40
            eds.append(pth(f"M{px + 14},{y - 82 + 74} V{y + 37} H{x}", ""))
        y += 82
    return items, eds


deep_names = [("Task agent · planner", "Sonnet 5.5", "running", "Splitting the work in 3"), ("Task agent · explorer", "Haiku 5.5", "running", "Reading auth/ (12 files)"),
              ("Task agent · searcher", "Haiku 5.5", "passed", "grep next= : 9 hits"), ("Task agent · reader", "Haiku 5.5", "running", "Reading routes/login.ts")]
di, de = chain(560, 70, 4, deep_names)
deep_items = [node(0, 120, "lead", "Claude Code", "Opus 5.5 · High", "running", "Waiting on 1 worker", elapsed="2h 14m", usage="412k tokens", branch="fix/login", lease="", w=232),
              node(290, 120, "worker", "Claude Code", "Sonnet 5.5 · Medium", "running", "Waiting on its subagents", "Brief: map every use of next", "9m 03s", "88k tokens", "crew/redirect-map", "none (read only)"),
              ] + di
deep_items.append(f'<div class="cwn ksub cghost" style="left:560px;top:{70+4*82}px;width:230px"><div class="h"><b>+3 more subagents</b></div><div class="stp" style="color:var(--t3)">Show all 7</div></div>')
add("4. Crew map", "crew-map-deep", "Crew map, deep subagent tree",
    "An engine’s own subagents can nest several levels (Claude’s Task agents start more Task agents). Each level indents 40 px; past four levels or about eight rows the rest collapse into “+N more subagents · Show all”. A collapsed subtree keeps its worst state: a failed subagent is visible at the top of a collapsed branch.",
    stage(window(page("Map", canvas(deep_items, edges([elbow(232, 186, 290, 186), pth("M554,186 H557 V107 H560")] + de)) + legend(), inbox=0, n_workers="1 worker · 7 subagents"), crew_n=None)))

# node states sheet
def ns(state, title, step, why="", cls="", engine="Codex", model="GPT-5.5 · Medium", acts="", elapsed="6m 40s", usage="52k tokens", label=None, branch="crew/redirect-tests", lease="auth/*.test.ts", unread=0):
    return node(0, 0, "worker", engine, model, state, step, why, elapsed, usage, branch, lease, unread, cls, label=label, acts=acts)


states = [
    ("Running", ns("running", "", "Editing auth/redirect.ts", "Brief: use next inside the app", engine="Claude Code", model="Sonnet 5.5 · Medium")),
    ("Verifying", ns("verifying", "", "Running check 3 of 3: npm test auth", "The worker reported; Crew is checking it")),
    ("Needs you", ns("needs", "", "Asked: which target wins, next or returnTo?", "Nothing else will happen on this task until you answer", cls="needs", unread=1,
                   acts=f'<div class="acts2"><span class="btn">Answer</span><span class="ghost">Open</span></div>')),
    ("Passed", ns("passed", "", "All 3 checks passed on 4c1e9a2", "1 of 1 reported; 2 things no check covers", elapsed="9m 14s")),
    ("Failed", ns("failed", "", "Typecheck failed twice, same error", "Stopped after one change of approach", cls="fail",
                  acts=f'<div class="acts2"><span class="btn">Open log</span><span class="ghost">Reassign engine</span></div>')),
    ("Quiet", ns("stale", "", "Quiet for 5 min, no engine event", "Nothing is asked of you yet; “May be stuck” at 15 min", cls="dim", label="Quiet · 5 min")),
    ("Blocked", ns("blocked", "", "Waiting for the lease on auth/redirect.ts", "Held by Claude Code until it is released", cls="dim", label="Blocked")),
    ("Cancelled", ns("cancelled", "", "Cancelled by you at 14:02", "Its branch and notes are kept; nothing is deleted", cls="dim", elapsed="3m 01s")),
    ("Engine offline", ns("needs", "", "Codex isn’t running", "Start it or choose another engine for this task", cls="needs", label="Needs you · Offline",
                          acts=f'<div class="acts2"><span class="btn">Reassign engine</span><span class="ghost">Retry</span></div>', elapsed="—", usage="—")),
    ("Not signed in", ns("needs", "", "Codex isn’t signed in", "No silent fallback. Sign in or choose another", cls="needs", label="Needs you · Sign-in",
                         acts=f'<div class="acts2"><span class="btn">Sign in to Codex</span><span class="ghost">Reassign engine</span></div>', elapsed="—", usage="—")),
    ("Subagents not reported", ns("running", "", "Reading auth/redirect.ts and callers", "OpenCode reports its own work, not its subagents", engine="OpenCode", model="DeepSeek V4 · High", unread=0, branch="lead’s checkout", lease="none (read only)")
                               + '<div class="cwn ksub cnr" style="position:static;width:auto;margin-top:8px"><div class="h"><b>OpenCode subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">Not an empty tree: not reported.</div></div>'),
    ("Subagent", node(0, 0, "sub", "Task agent · explorer", "Haiku 5.5", "running", "Reading 12 files in auth/", elapsed="0:48", usage="6k tokens", w=None).replace("position:absolute;", "position:static;").replace('left:0px;top:0px', '')),
]
grid = "".join(f'<div><div class="cwcap" style="padding:0 0 6px;color:var(--t2)">{t}</div>{h}</div>' for t, h in states)
add("4. Crew map", "crew-node-states", "Every node state",
    "One node in each state. Needs you is the only amber, and it always has the one action it needs. Failed is red and says what happened. Quiet (no engine event for 5 minutes) and Blocked are quiet ink, not amber, because nothing is asked of the person yet; at 15 minutes a quiet task moves to Needs you as “May be stuck”, with Nudge, Cancel and Reassign. An engine that is offline or not signed in becomes Needs you on its tasks, with Reassign engine; Crew never falls back to another engine silently.",
    f'<div class="stage"><div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto"><div class="cwns" style="padding:22px 26px">{grid}</div></main></div></div></div>')

# failed / blocked mix on map
fi = std_nodes(states=("failed", "stale", "blocked"))
fi[1] = node(290, 0, "worker", "Claude Code", "Sonnet 5.5 · Medium", "failed", "Typecheck failed twice, same error", "Stopped after one change of approach", "11m 20s", "104k tokens", "crew/redirect-impl", "auth/redirect.ts", cls="fail")
fi[2] = node(290, 160, "worker", "Codex", "GPT-5.5 · Medium", "stale", "Quiet for 5 min, no engine event", "Moves to Needs you at 15 minutes", "13m 02s", "52k tokens", "crew/redirect-tests", "auth/*.test.ts", cls="dim", label="Quiet · 5 min")
fi[3] = node(290, 320, "worker", "OpenCode", "DeepSeek V4 · High", "blocked", "Waiting for the lease on auth/redirect.ts", "Held by crew/redirect-impl, failed", "—", "0 tokens", "lead’s checkout", "auth/redirect.ts", cls="dim", label="Blocked")
ban = f'<div class="cwbn red">{ic("alert")}<span><b>One worker failed.</b> Typecheck failed twice with the same error, so Crew stopped it after one change of approach.</span><span class="acts"><span class="btn">Open log</span><span class="ghost">Reassign engine</span></span></div>'
add("4. Crew map", "crew-map-problems", "Crew map, failed, quiet and blocked",
    "A failed worker, a quiet one (no engine event for 5 minutes) and one blocked behind the failed worker’s lease. The banner says what to do about the failure; the blocked worker explains who holds what it needs. Quiet and Blocked are quiet ink, not amber. Nothing here is amber because nothing is asked of the person except the failure, which is red.",
    stage(window(page("Map", canvas(fi + [lbl(322, 136, "waiting on its lease", bold="OpenCode → Claude Code ")], std_edges([pth("M300,294 V320", "m")])) + legend(), inbox=4, banner=ban), crew_n="4")))

# offline engine
oi = std_nodes()
oi[2] = node(290, 160, "worker", "Codex", "GPT-5.5 · Medium", "needs", "Codex isn’t running", "", "—", "—", "crew/redirect-tests", "auth/*.test.ts", cls="needs", label="Needs you · Offline",
             acts=f'<div class="acts2"><span class="btn">Reassign engine</span><span class="ghost">Retry</span></div>')
oi[6] = f'<div class="cwn ksub cnr" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Unknown while Codex is offline</div></div>'
ban2 = f'<div class="cwbn amber">{ic("plug")}<span><b>Codex isn’t running.</b> Its task is paused, not failed. The other two workers carry on.</span><span class="acts"><span class="btn">Reassign engine</span><span class="ghost">Open Codex settings</span></span></div>'
add("4. Crew map", "crew-map-offline", "Crew map, an engine is offline",
    "The engine process isn’t running. Its worker is paused and says so; its subagents show as unknown, not gone. Reassign engine opens the route card with every other engine and why it can or can’t take the task.",
    stage(window(page("Map", canvas(oi, std_edges(msgs=False)) + legend(), inbox=4, banner=ban2), crew_n="4")))

# not signed in
si = std_nodes()
si[2] = node(290, 160, "worker", "Codex", "GPT-5.5 · Medium", "needs", "Codex isn’t signed in", "", "—", "—", "crew/redirect-tests", "auth/*.test.ts", cls="needs", label="Needs you · Sign-in",
             acts=f'<div class="acts2"><span class="btn">Sign in to Codex</span><span class="ghost">Reassign engine</span></div>')
si[6] = oi[6].replace("Unknown while Codex is offline", "Unknown until Codex is signed in")
ban3 = f'<div class="cwbn amber">{ic("key")}<span><b>Codex isn’t signed in.</b> The router chose it for the tests task; it won’t switch engines without you.</span><span class="acts"><span class="btn">Sign in to Codex</span><span class="ghost">Reassign engine</span></span></div>'
add("4. Crew map", "crew-map-signedout", "Crew map, an engine isn’t signed in",
    "The task stays with the engine the route picked and waits for sign-in; the fix is one button. The other workers are unaffected.",
    stage(window(page("Map", canvas(si, std_edges(msgs=False)) + legend(), inbox=4, banner=ban3), crew_n="4")))

# ACP not reported (focused)
ai = [node(0, 120, "lead", "Claude Code", "Opus 5.5 · High", "running", "Waiting on 1 worker", elapsed="2h 14m", usage="412k tokens", branch="fix/login", lease="", w=232),
      node(290, 120, "worker", "OpenCode", "DeepSeek V4 · High", "running", "Reading auth/redirect.ts and callers", "Brief: review open redirects (read only)", "1m 58s", "19k tokens", "lead’s checkout", "none (read only)"),
      f'<div class="cwn ksub cnr" style="left:596px;top:140px;width:236px"><div class="h"><b>OpenCode subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">Not an empty tree: not reported.</div></div>',
      lbl(190, 264, "question · next turn", bold="Claude Code → OpenCode ")]
add("4. Crew map", "crew-map-acp", "Crew map, an engine that reports no subagents",
    "ACP engines such as OpenCode don’t report subagents and can’t be steered mid-turn. The map says “Subagents not reported” instead of drawing nothing, and every message to this worker says “next turn”. The word “live” never appears for it.",
    stage(window(page("Map", canvas(ai, edges([elbow(232, 186, 290, 186), pth("M554,186 H596", "m"), pth("M116,250 V274 H422 V250", "m")])) + legend(), inbox=4, n_workers="1 worker", usage="Claude Code 412k of 1M tokens · OpenCode 19k tokens · 2h 14m"), crew_n="4")))

# selected node details
def det_panel():
    return (f'<aside class="cwdet"><div class="dh"><div style="display:flex;align-items:center;gap:8px"><b>Codex · tests</b>{sp("verifying")}</div>'
            f'<span style="color:var(--t3);font-size:12px">GPT-5.5 · Medium · 6m 40s · 52k tokens</span></div>'
            f'<div class="kv2"><span>Doing now</span><b>Running check 3 of 3: npm test auth</b><span>Why</span><b>Brief: add tests for the redirect, then prove them</b>'
            f'<span>Why Codex</span><b>Best pass rate for tests (example data) · <u>Route card</u></b>'
            f'<span>Branch</span><b>crew/redirect-tests</b><span>Lease</span><b>auth/*.test.ts</b>'
            f'<span>Started by</span><b>Lead (Claude Code)</b><span>Checks</span><b>2 of 3 passed</b></div>'
            f'<div class="dh2">Unread (1)</div><div class="msg"><small>Claude Code → Codex · board fact · live</small>The redirect rule is “inside the app”: use it for the cases.</div>'
            f'<div class="dh2">Subagents (1)</div><div class="msg"><small>Collab agent · writer · running</small>Writing tests for next=//evil.com</div>'
            f'<div class="da"><span class="btn">Open thread</span><span class="ghost">Add check</span><span class="ghost" role="button" aria-label="More actions: Reassign engine, Cancel" title="Reassign engine · Cancel">{ic("more")}</span></div></aside>')


# the details panel leaves about 600 px, so the selected frame draws the lead and its three workers at full size; subagents are summarised on each worker and listed in the panel
_sel_nodes = [h.replace("Brief: use next inside the app", "2 subagents: explorer, test-runner").replace("Brief: add tests for the redirect", "1 subagent: writer").replace("Brief: review open redirects (read only)", "Subagents not reported") for h in std_nodes("w2")[:4]]
sel_main = canvas(_sel_nodes + std_labels(), edges([elbow(232, 250, 290, 65), elbow(232, 250, 290, 225), elbow(232, 250, 290, 385), pth("M300,134 V160", "m"), pth("M300,294 V320", "m")]))
sel_page = f'<div class="cwpg">{page_head()}{tabs("Map")}<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;display:flex">{sel_main}</div>{det_panel()}</div></div>'
add("4. Crew map", "crew-map-selected", "Crew map, a node selected",
    "Selecting a node opens its details beside the map: what it is doing and why, why this engine, branch, worktree, lease, who started it, checks, unread messages and its subagents. The actions are the same as on a task card: Open thread, Add check, Reassign engine, Cancel.",
    stage(window(sel_page, crew_n="4")))

# narrow panel / narrow window
nrw_tree = compact_tree()
add("4. Crew map", "crew-map-narrow-panel", "Crew map in a 320 px panel",
    "In the side panel the map is always the nested list, never the drawn tree. A row is engine, model, state and one line of the current step; talking arrows become an “n unread” count; Open in Crew shows the drawn map.",
    stage(thread_win(panel_crew(nrw_tree, width=320))))


def narrow_page(redoff=False):
    rows = (tree_row("Claude Code", "Opus 5.5 · lead", "running", "Waiting on 2 workers")
            + '<div class="ind">' + tree_row("Claude Code", "Sonnet 5.5", "running", "Editing auth/redirect.ts", unread=1)
            + '<div class="ind">' + tree_row("explorer", "Task agent", "running", "Reading 12 files", chev=False) + '</div>'
            + tree_row("Codex", "GPT-5.5", "verifying", "Running check 3 of 3") + tree_row("OpenCode", "DeepSeek V4", "running", "Reading callers", chev=False)
            + '<div class="cwrow" style="color:var(--t3)">Subagents not reported</div></div>')
    return (f'<div class="cwpg"><div class="ph">{ph_h3(redoff, True)}<span class="sub">Login redirect crew · 3 workers</span></div>'
            f'<div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span>Review · 7</span><span class="on">Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
            f'<div class="cwtool" style="padding:8px 14px"><span class="srch" style="width:150px">{ic("search")}Find a worker</span><span class="fil on">All 3</span><span class="fil">Needs you 1</span></div>'
            f'<div class="cwtree" style="padding:8px 10px">{rows}</div></div>')


add("4. Crew map", "crew-map-narrow-window", "Crew map in a narrow window (640 px)",
    "Below 640 px the sidebar is hidden behind the toggle and the Crew page uses the same nested list as the panel, full width. Filters scroll sideways; the details open as a sheet over the list.",
    stage(window(narrow_page(), collapsed=True, style="width:640px")))


# --- Taskboard
def card(kind, title, eng, model, chk=None, last="", cls="", lease="", note="", amb="", acts="", owner="Lead", extra=""):
    ck = ""
    if chk:
        a, b, f = chk
        ck = (f'<div class="ck"><div class="bar"><i style="width:{a * 100 // b}%"></i>{"<i class=f style=width:" + str(f * 100 // b) + "%></i>" if f else ""}</div>{a}/{b} checks</div>')
    ls = ('<div class="ln">' + ic("lock") + lease + "</div>") if lease else ""
    nt = ('<div class="ln amb">' + note + "</div>") if note else ""
    lastp = (" · " + last) if last else ""
    cc = " ".join("c" + c for c in cls.split())
    return (f'<div class="cwcard {cc}"><div class="k"><b>{kind}</b>· {owner}{lastp}</div><div class="t">{title}</div>'
            f'<div class="e"><b style="font-weight:500;color:var(--t1)">{eng}</b><span class="mdl">{model}</span></div>{ck}'
            f'{ls}{nt}{extra}{acts}</div>')


def col(name, kind, cards, n=None, cls="", amber=False):
    n = len(cards) if n is None else n
    h = (f'<div class="cwch{" amber" if amber else ""}">{sp(kind, name) if kind else "<b>" + name + "</b>"}<span class="n">{n}</span></div>')
    return f'<div class="cwcol {" ".join("c" + c for c in cls.split())}">{h}<div class="cwcards">{"".join(cards)}</div></div>'


def rail(name, n, st):
    return f'<div class="cwcol crail"><span class="num">{n}</span>{ic("down")}<span class="nmv">{name}</span></div>'


c_q = card("docs", "Update the login docs for the new redirect rule", "Not routed yet", "", None, "1m ago", lease="docs/login.md")
c_r = card("implement", "Rename returnTo to next in the session code", "Claude Code", "Sonnet 5.5 · Low", (0, 2, 0), "now", lease="auth/session.ts")
c_run1 = card("implement", "Use next in the auth redirect when it points inside the app", "Claude Code", "Sonnet 5.5 · Medium", (1, 3, 0), "now", lease="auth/redirect.ts")
c_run2 = card("review", "Review the diff for open redirects", "OpenCode", "DeepSeek V4 · High", (0, 2, 0), "12s ago", lease="read only")
c_ver = card("test", "Add tests for the redirect, including //evil.com", "Codex", "GPT-5.5 · Medium", (2, 3, 0), "now", lease="auth/*.test.ts")
c_need = card("review", "Which target wins when both next and returnTo are set?", "OpenCode", "DeepSeek V4 · High", (0, 2, 0), "1m ago", cls="needs", lease="read only",
              note="Asked you a question", acts='<div class="ca"><span class="btn">Answer</span><span class="ghost">Open</span></div>')
c_pass = card("research", "Map every use of next in the app", "Claude Code", "Haiku 5.5 · Low", (3, 3, 0), "9m ago", lease="read only")
c_stop = card("ui", "Redirect screen copy", "Claude Code", "Sonnet 5.5", (0, 1, 0), "20m ago", cls="", lease="docs/copy.md", note="")

board_cols = (col("Queued", "queued", [c_q]) + col("Routed", "routed", [c_r]) + col("Running", "running", [c_run1, c_run2]) + col("Verifying", "verifying", [c_ver])
              + col("Needs you", "needs", [c_need], amber=True) + rail("Passed", 3, "ok") + rail("Stopped · Cancelled", 2, ""))
add("5. Taskboard", "crew-board", "Taskboard",
    "A card is a brief. Columns are the run states in the order work moves through them: Queued, Routed, Running, Verifying, Needs you, then Passed and Stopped or Cancelled, which are collapsed into narrow rails (open one to see its cards, or use the expanded view). Crew, not the person, moves cards; the person can cancel, reassign, add a check, answer or open. Needs you is the only amber.",
    stage(window(page("Board", f'<div class="cwboard">{board_cols}</div>', inbox=4), crew_n="4")))

exp_cols = (col("Queued", "queued", [c_q]) + col("Routed", "routed", [c_r]) + col("Running", "running", [c_run1, c_run2]) + col("Verifying", "verifying", [c_ver])
            + col("Needs you", "needs", [c_need], amber=True) + col("Passed", "passed", [c_pass, card("test", "Run the redirect tests on main", "Codex", "GPT-5.5 · Low", (4, 4, 0), "31m ago", lease="read only")], 3)
            + col("Stopped · Cancelled", "stopped", [c_stop], 2))
add("5. Taskboard", "crew-board-expanded", "Taskboard, all seven columns",
    "With the sidebar hidden, or in a larger window, every column is open. A column that doesn’t fit scrolls sideways; its header stays pinned.",
    stage(window(page("Board", f'<div class="cwboard" style="padding:14px 16px">{exp_cols}</div>', inbox=4), side=False, collapsed=True, crew_n="4")))

# card anatomy
big = card("implement", "Use next in the auth redirect when it points inside the app", "Claude Code", "Sonnet 5.5 · Medium", (1, 3, 1), "now", lease="auth/redirect.ts",
           acts='<div class="ca"><span class="ghost">Open</span><span class="ghost">Add check</span><span class="ghost">Reassign engine</span><span class="ghost">Cancel</span></div>')
anat = (f'<div style="display:grid;grid-template-columns:320px minmax(0,1fr);gap:26px;padding:26px;align-items:start">'
        f'<div>{big}</div><div class="cwtbl" style="grid-template-columns:130px minmax(0,1fr)">'
        f'<div class="h">Part</div><div class="h">What it says</div>'
        f'<div><b>Kind · owner · last activity</b></div><div>One of plan, implement, review, test, research, ui, docs. The owner is the lead, or a person if they started it. Last activity is the worker’s latest event.</div>'
        f'<div><b>Outcome</b></div><div>The brief’s outcome in the lead’s own words, two lines at most. The full brief opens from the card.</div>'
        f'<div><b>Engine and model</b></div><div>Who is doing it. “Not routed yet” in Queued. Why this engine is on the Route card.</div>'
        f'<div><b>Checks</b></div><div>Passed of total, as a bar: green passed, red failed, grey not run yet. 1 of 3 here, with one failed. No limit on the number.</div>'
        f'<div><b>Lease</b></div><div>The files the worker may change. “read only” when it shares the lead’s checkout.</div>'
        f'<div><b>Actions</b></div><div>Open (the worker’s thread), Add check, Reassign engine, Cancel. Answer replaces them on a card that needs you. They show on hover and keyboard focus; on touch they are in the card menu.</div>'
        f'</div></div>')
add("5. Taskboard", "crew-card", "Task card anatomy",
    "Every part of a card, and what it says. Actions appear on hover or focus and stay out of the way at rest.",
    f'<div class="stage"><div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto">{anat}</main></div></div></div>')

# card actions: reassign menu / cancel confirm / add check / answer
def ov(inner, pos="left:560px;top:150px"):
    return f'<div style="position:absolute;{pos};z-index:40;width:340px">{inner}</div>'


reassign = ('<div class="cwmenu"><div class="hd">Reassign “Update the login docs” to…</div>'
            '<div class="it on"><span style="width:16px">' + ic("ok") + '</span><div><b>Codex · GPT-5.5</b><small>Current choice · docs pass rate 88% (example data) · 62% of its 5-hour window left</small></div></div>'
            '<div class="it"><span style="width:16px"></span><div><b>Claude Code · Sonnet 5.5</b><small>Available · docs pass rate 91% (example data) · quota not reported</small></div></div>'
            '<div class="it"><span style="width:16px"></span><div><b>OpenCode · DeepSeek V4</b><small>Available · no pass rate yet · quota not reported</small></div></div>'
            '<div class="it off"><span style="width:16px">' + ic("lock") + '</span><div><b>Cursor</b><small>Can’t take it: not signed in. <u>Sign in</u></small></div></div>'
            '<div class="it off"><span style="width:16px">' + ic("lock") + '</span><div><b>Kimi CLI</b><small>Can’t take it: no write approvals in this mode</small></div></div>'
            '<div class="sep"></div><div class="it"><span style="width:16px">' + ic("brief") + '</span><div><b>Why these?</b><small>Open the route card</small></div></div></div>')
cancel = ('<div class="cwdlg"><h4>Cancel “Use next in the auth redirect”?</h4><p>Claude Code stops now. Its branch crew/redirect-impl and everything it wrote stay, so nothing is lost. Checks that already ran keep their results. The tests task waiting on it will be blocked.</p>'
          '<div class="ra"><span class="ghost">Keep running</span><span class="btn cwbtnred">Cancel task</span></div></div>')
addchk = ('<div class="cwdlg"><h4>Add a check</h4><p>Checks run in the worker’s worktree after it reports. Add as many as you like, now or after it passes.</p>'
          '<div class="fld2"><span style="color:var(--t3)">Kind</span><span class="opt">Command<span style="margin-left:auto;color:var(--t3)">' + ic("down") + '</span></span></div>'
          '<div class="fld2"><span style="color:var(--t3)">Command</span><span class="inp">cargo test -p orbyn-auth</span></div>'
          '<div class="fld2"><span style="color:var(--t3)">Expect</span><span class="inp">exit code 0</span></div>'
          '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Add and run</span></div></div>')
answer = ('<div class="cwdlg"><h4>OpenCode asks</h4><p>“Which target wins when both next and returnTo are set?” Your answer reaches OpenCode on its next turn, because OpenCode can’t be steered mid-turn.</p>'
          '<div class="opt">next wins</div><div class="opt">returnTo wins</div><div class="fld2"><span style="color:var(--t3)">Or write an answer</span><span class="inp" style="font-family:var(--sans)">Both set: reject the request.</span></div>'
          '<div class="ra"><span class="ghost">Open thread</span><span class="btn">Send answer</span></div></div>')
for id_, title, desc, pos, inner in [
    ("crew-card-reassign", "Reassign engine", "The menu lists every engine with why it can or can’t take the task, so nothing is hidden. An engine that can’t is greyed with the reason and the fix. “Why these?” opens the Route card.", "left:182px;top:150px", reassign),
    ("crew-card-cancel", "Cancel a task", "Cancel says exactly what happens: the worker stops, nothing is deleted, and what depends on it. Red only on the confirming button.", "left:501px;top:150px", cancel),
    ("crew-card-addcheck", "Add a check", "Checks are unlimited and can be added at any time, also after a pass. The form takes a kind, a command and what to expect.", "left:501px;top:150px", addchk),
    ("crew-card-answer", "Answer from the card", "A card that needs you carries its question. The answer says how it will be delivered: live for Claude and Codex, next turn for ACP engines.", "left:310px;top:150px", answer)]:
    w_ = window(page("Board", f'<div class="cwboard">{board_cols}</div>', inbox=4) + ov(inner, pos), crew_n="4")
    add("5. Taskboard", id_, title, desc, stage(w_))

# empty / one / many board
add("5. Taskboard", "crew-board-empty", "Taskboard, empty",
    "No tasks yet. Cards are briefs the lead writes; a person can ask the lead for one.",
    stage(window(page("Board", f'<div class="cwboard">{col("Queued", "queued", [])}{col("Routed", "routed", [])}{col("Running", "running", [])}{col("Verifying", "verifying", [])}{col("Needs you", "needs", [], amber=True)}{rail("Passed", 0, "ok")}{rail("Stopped · Cancelled", 0, "")}</div>'
                          f'<div class="cwcap" style="padding:0 24px 24px;max-width:520px;margin:auto auto 0;text-align:center">No tasks yet. When the lead hands work to another engine, a card appears under Queued, then moves to Routed once an engine is chosen.</div>', inbox=0, n_workers="no workers", review=0, usage="No usage yet"), crew_n=None)))
add("5. Taskboard", "crew-board-one", "Taskboard, one task",
    "One card in Running; the other columns stay as quiet headers with a zero, so the order of the work is still visible.",
    stage(window(page("Board", f'<div class="cwboard">{col("Queued", "queued", [])}{col("Routed", "routed", [])}{col("Running", "running", [c_run1])}{col("Verifying", "verifying", [])}{col("Needs you", "needs", [], amber=True)}{rail("Passed", 0, "ok")}{rail("Stopped · Cancelled", 0, "")}</div>', inbox=0, n_workers="1 worker"), crew_n=None)))

MORE = '<div class="cwcap" style="text-align:center;padding:4px">+{} more</div>'
many_run = "".join(card(k, t, e, m, ch, la, lease=ls) for k, t, e, m, ch, la, ls in [
    ("implement", "Use next in the auth redirect", "Claude Code", "Sonnet 5.5", (1, 3, 0), "now", "auth/redirect.ts"),
    ("implement", "Move session helpers to auth/session.ts", "Claude Code", "Sonnet 5.5", (0, 2, 0), "now", "auth/session.ts"),
    ("test", "Add tests for the redirect", "Codex", "GPT-5.5", (1, 2, 0), "now", "auth/*.test.ts"),
    ("research", "List every caller of redirect()", "OpenCode", "DeepSeek V4", (0, 1, 0), "now", "read only")])
add("5. Taskboard", "crew-board-many", "Taskboard, many tasks and a long column",
    "A column shows as many cards as fit and ends with “+N more”; it scrolls inside the column, and the header stays. 12 tasks here: 8 running. Filters above the board narrow it by engine, kind or state; the count in the header is always the real total.",
    stage(window(page("Board", f'<div class="cwtool"><span class="srch">{ic("search")}Find a task</span><span class="fil on">All 31</span><span class="fil">Claude Code 14</span><span class="fil">Codex 11</span><span class="fil">OpenCode 6</span><span class="fil">{ic("down")}Kind: any</span></div>'
                          f'<div class="cwboard">{col("Queued", "queued", [c_q, card("docs", "Update the CHANGELOG", "Not routed yet", "", None, "2m ago", lease="CHANGELOG.md"), card("docs", "Add the redirect rule to the docs", "Not routed yet", "", None, "3m ago", lease="docs/login.md"), MORE.format(4)], 7)}'
                          f'{col("Routed", "routed", [c_r, card("implement", "Remove the old returnTo helper", "Claude Code", "Sonnet 5.5 · Low", (0, 2, 0), "now", lease="auth/legacy.ts"), MORE.format(2)], 4)}'
                          f'{col("Running", "running", [many_run, MORE.format(4)], 8)}{col("Verifying", "verifying", [c_ver, MORE.format(2)], 3)}{col("Needs you", "needs", [c_need, MORE.format(1)], amber=True, n=2)}'
                          f'{rail("Passed", 5, "ok")}{rail("Stopped · Cancelled", 2, "")}</div>', inbox=4, n_workers="12 workers"), crew_n="4", style="height:960px")))

# drag
drag_cols = (col("Queued", "queued", [c_q.replace("cwcard", "cwcard cdrag", 1)], cls="") + col("Routed", "routed", [c_r], cls="no")
             + col("Running", "running", [c_run1], cls="no") + col("Verifying", "verifying", [c_ver], cls="no")
             + col("Needs you", "needs", [c_need], amber=True, cls="no")
             + '<div class="cwcol crail cok" style="flex:0 0 120px;background:var(--sel);box-shadow:inset 0 0 0 1.5px var(--t3)"><span class="nmv">Passed</span><span class="num">3</span></div>'
             + '<div class="cwcol crail cdrop" style="flex:0 0 150px;align-items:stretch;padding:10px"><div class="cwdrop">' + ic("stop") + 'Drop to cancel this task</div><span class="nmv" style="margin:auto">Stopped · Cancelled</span></div>')
drag_cols = drag_cols.replace('<div class="cwcol crail cok" style="flex:0 0 120px;background:var(--sel);box-shadow:inset 0 0 0 1.5px var(--t3)"><span class="nmv">Passed</span><span class="num">3</span></div>',
                              '<div class="cwcol crail cno" style="flex:0 0 40px"><span class="num">3</span><span class="nmv">Passed</span></div>')
add("5. Taskboard", "crew-board-drag", "Taskboard, dragging a card",
    "A person can drag a card in only two ways: onto Stopped · Cancelled to cancel it (a confirmation follows), or onto an engine chip to reassign. Every other column dims and says nothing can be dropped there, because Crew moves cards by what the work does, never by hand. The card follows the pointer with a shadow, and Escape drops it back.",
    stage(window(page("Board", f'<div class="cwboard">{drag_cols}</div>', inbox=4), crew_n="4")))

# card moving column (state change)
move_cols = (col("Queued", "queued", []) + col("Routed", "routed", [c_r]) + col("Running", "running", [c_run1, c_run2])
             + col("Verifying", "verifying", [c_ver.replace('class="cwcard ', 'class="cwcard csel ', 1)])
             + col("Needs you", "needs", [c_need], amber=True) + rail("Passed", 3, "ok") + rail("Stopped · Cancelled", 2, ""))
add("5. Taskboard", "crew-board-moved", "Taskboard, a card has just moved",
    "When Crew moves a card, the card is outlined for two seconds in the new column and the old column’s count changes. Here the tests task has just moved from Running to Verifying. With reduced motion the outline appears without the move. The motion is on the Motion page.",
    stage(window(page("Board", f'<div class="cwboard">{move_cols}</div>', inbox=4), crew_n="4")))

# narrow board (list mode) panel & window
def board_list(w640=False):
    def acc(name, kind, n, open_=False, cards="", amber=False):
        h = f'<div class="cwacc{" amber" if amber else ""}">{ic("down") if open_ else ic("right")}{sp(kind, name)}<span class="n">{n}</span></div>'
        return h + (f'<div style="display:flex;flex-direction:column;gap:6px;padding:0 0 6px 8px">{cards}</div>' if open_ else "")
    return (f'<div class="cwlist">'
            + acc("Needs you", "needs", 1, True, mini_card("review", "Which target wins when both are set?", "OpenCode · DeepSeek V4", (0, 2, 0), last="1m ago", cls="needs") + '<div class="cwcard csm needs" style="padding:6px 9px"><span class="btn" style="height:24px;font-size:12px;width:max-content">Answer</span></div>', True)
            + acc("Running", "running", 2, not w640, mini_card("implement", "Use next in the auth redirect", "Claude Code · Sonnet 5.5", (1, 3, 0), last="now"))
            + acc("Verifying", "verifying", 1) + acc("Routed", "routed", 1) + acc("Queued", "queued", 1) + acc("Passed", "passed", 3) + acc("Stopped · Cancelled", "stopped", 2) + '</div>')


add("5. Taskboard", "crew-board-narrow-panel", "Taskboard in a 320 px panel",
    "In a narrow panel the board is a list of state groups: Needs you opens first, then Running; the rest are collapsed with their counts. A card keeps its kind, outcome, engine, checks and last activity. Actions are in the card’s ⋯ menu.",
    stage(thread_win(panel_crew(board_list(), width=320, active="Board"))))
add("5. Taskboard", "crew-board-narrow-window", "Taskboard in a narrow window (640 px)",
    "Below 640 px the Crew page shows the same state-group list, full width, with the sidebar behind the toggle.",
    stage(window(f'<div class="cwpg"><div class="ph">{ph_h3(dot=True)}<span class="sub">Login redirect crew · 3 workers</span></div>'
                 f'<div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span>Review · 7</span><span>Map</span><span class="on">Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>{board_list(True)}</div>', collapsed=True, style="width:640px")))


exec(compile(open(os.path.join(HERE, "crew_part3.py"), encoding="utf-8").read(), "crew_part3.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part4.py"), encoding="utf-8").read(), "crew_part4.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part4b.py"), encoding="utf-8").read(), "crew_part4b.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part5.py"), encoding="utf-8").read(), "crew_part5.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part6.py"), encoding="utf-8").read(), "crew_part6.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part7.py"), encoding="utf-8").read(), "crew_part7.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part8.py"), encoding="utf-8").read(), "crew_part8.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part9.py"), encoding="utf-8").read(), "crew_part9.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part10.py"), encoding="utf-8").read(), "crew_part10.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part11.py"), encoding="utf-8").read(), "crew_part11.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part11b.py"), encoding="utf-8").read(), "crew_part11b.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part12.py"), encoding="utf-8").read(), "crew_part12.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part13.py"), encoding="utf-8").read(), "crew_part13.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part14.py"), encoding="utf-8").read(), "crew_part14.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_autopilot_pass.py"), encoding="utf-8").read(), "fix_crew_autopilot_pass.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_4k_corrections.py"), encoding="utf-8").read(), "fix_crew_4k_corrections.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part15.py"), encoding="utf-8").read(), "crew_part15.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part16.py"), encoding="utf-8").read(), "crew_part16.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part17.py"), encoding="utf-8").read(), "crew_part17.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_tabs_overflow.py"), encoding="utf-8").read(), "fix_crew_tabs_overflow.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_no_dollars.py"), encoding="utf-8").read(), "fix_crew_no_dollars.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass_rest.py"), encoding="utf-8").read(), "fix_crew_final_pass_rest.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass_2.py"), encoding="utf-8").read(), "fix_crew_final_pass_2.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass_3.py"), encoding="utf-8").read(), "fix_crew_final_pass_3.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass_4.py"), encoding="utf-8").read(), "fix_crew_final_pass_4.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass_5.py"), encoding="utf-8").read(), "fix_crew_final_pass_5.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part18.py"), encoding="utf-8").read(), "crew_part18.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part19.py"), encoding="utf-8").read(), "crew_part19.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part20.py"), encoding="utf-8").read(), "crew_part20.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part21.py"), encoding="utf-8").read(), "crew_part21.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part22.py"), encoding="utf-8").read(), "crew_part22.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part23.py"), encoding="utf-8").read(), "crew_part23.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "crew_part24.py"), encoding="utf-8").read(), "crew_part24.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_final_pass.py"), encoding="utf-8").read(), "fix_crew_final_pass.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_followup.py"), encoding="utf-8").read(), "fix_crew_followup.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_taskboard.py"), encoding="utf-8").read(), "fix_crew_taskboard.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_leftovers.py"), encoding="utf-8").read(), "fix_crew_leftovers.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_flow_live_gaps.py"), encoding="utf-8").read(), "fix_flow_live_gaps.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_flow_all_align.py"), encoding="utf-8").read(), "fix_flow_all_align.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_writes_map_lanes.py"), encoding="utf-8").read(), "fix_crew_writes_map_lanes.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_shell_sync.py"), encoding="utf-8").read(), "fix_crew_shell_sync.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_strings_resync.py"), encoding="utf-8").read(), "fix_crew_strings_resync.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_map_lanes_list.py"), encoding="utf-8").read(), "fix_crew_map_lanes_list.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_autonomy_c.py"), encoding="utf-8").read(), "fix_crew_autonomy_c.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_v47_answers.py"), encoding="utf-8").read(), "fix_crew_v47_answers.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_guard_classes_c.py"), encoding="utf-8").read(), "fix_crew_guard_classes_c.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_corrections_6.py"), encoding="utf-8").read(), "fix_crew_corrections_6.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_seeded_40_2.py"), encoding="utf-8").read(), "fix_seeded_40_2.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_sweep_7.py"), encoding="utf-8").read(), "fix_crew_sweep_7.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_approval_card.py"), encoding="utf-8").read(), "fix_crew_approval_card.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_review_controls.py"), encoding="utf-8").read(), "fix_crew_review_controls.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_merged_work.py"), encoding="utf-8").read(), "fix_crew_merged_work.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_join_tag_route.py"), encoding="utf-8").read(), "fix_crew_join_tag_route.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_person_key_checks.py"), encoding="utf-8").read(), "fix_crew_person_key_checks.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_background_route.py"), encoding="utf-8").read(), "fix_crew_background_route.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_9.py"), encoding="utf-8").read(), "fix_crew_pass_9.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_10a.py"), encoding="utf-8").read(), "fix_crew_pass_10a.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rulings_a_d.py"), encoding="utf-8").read(), "fix_crew_rulings_a_d.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_10c.py"), encoding="utf-8").read(), "fix_crew_pass_10c.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_11h.py"), encoding="utf-8").read(), "fix_crew_pass_11h.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_11f.py"), encoding="utf-8").read(), "fix_crew_pass_11f.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rulings_12.py"), encoding="utf-8").read(), "fix_crew_rulings_12.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_12a.py"), encoding="utf-8").read(), "fix_crew_pass_12a.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_background_12.py"), encoding="utf-8").read(), "fix_crew_background_12.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_13a.py"), encoding="utf-8").read(), "fix_crew_pass_13a.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rulings_13.py"), encoding="utf-8").read(), "fix_crew_rulings_13.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rulings_14.py"), encoding="utf-8").read(), "fix_crew_rulings_14.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_14a.py"), encoding="utf-8").read(), "fix_crew_pass_14a.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_composer_labels.py"), encoding="utf-8").read(), "fix_crew_composer_labels.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_worker_provider.py"), encoding="utf-8").read(), "fix_crew_worker_provider.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_built_17.py"), encoding="utf-8").read(), "fix_crew_built_17.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_capacity_gaps.py"), encoding="utf-8").read(), "fix_crew_capacity_gaps.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_tag_queue.py"), encoding="utf-8").read(), "fix_crew_tag_queue.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_escapes_20.py"), encoding="utf-8").read(), "fix_crew_escapes_20.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pinned_ref_recovery.py"), encoding="utf-8").read(), "fix_crew_pinned_ref_recovery.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rule_notes.py"), encoding="utf-8").read(), "fix_crew_rule_notes.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_rule_notes_built.py"), encoding="utf-8").read(), "fix_crew_rule_notes_built.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_capacity_built.py"), encoding="utf-8").read(), "fix_crew_capacity_built.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_group_headers.py"), encoding="utf-8").read(), "fix_crew_group_headers.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_coverage_wording.py"), encoding="utf-8").read(), "fix_crew_coverage_wording.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_entry_points.py"), encoding="utf-8").read(), "fix_crew_entry_points.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_entry_back.py"), encoding="utf-8").read(), "fix_crew_entry_back.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_escape_entries.py"), encoding="utf-8").read(), "fix_crew_escape_entries.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_claims_sweep_2.py"), encoding="utf-8").read(), "fix_crew_claims_sweep_2.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_back_links.py"), encoding="utf-8").read(), "fix_crew_back_links.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_cursor_reviewer_only.py"), encoding="utf-8").read(), "fix_crew_cursor_reviewer_only.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_copy_857_856.py"), encoding="utf-8").read(), "fix_crew_copy_857_856.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_background_daily_budget.py"), encoding="utf-8").read(), "fix_crew_background_daily_budget.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_background_range_message.py"), encoding="utf-8").read(), "fix_crew_background_range_message.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_backtest_lanes.py"), encoding="utf-8").read(), "fix_crew_backtest_lanes.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_backtest_pass.py"), encoding="utf-8").read(), "fix_crew_backtest_pass.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_backtest_narrow.py"), encoding="utf-8").read(), "fix_crew_backtest_narrow.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_cursor_reviewer_tooltip.py"), encoding="utf-8").read(), "fix_crew_cursor_reviewer_tooltip.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_after_beta_vocab.py"), encoding="utf-8").read(), "fix_crew_after_beta_vocab.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_byeye_batch1.py"), encoding="utf-8").read(), "fix_crew_byeye_batch1.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_absolutes.py"), encoding="utf-8").read(), "fix_crew_absolutes.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_byeye_batch2.py"), encoding="utf-8").read(), "fix_crew_byeye_batch2.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_sweep_3.py"), encoding="utf-8").read(), "fix_crew_sweep_3.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_byeye_batch3.py"), encoding="utf-8").read(), "fix_crew_byeye_batch3.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_sweep_4.py"), encoding="utf-8").read(), "fix_crew_sweep_4.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_secrets_masked.py"), encoding="utf-8").read(), "fix_crew_secrets_masked.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_sweep_5.py"), encoding="utf-8").read(), "fix_crew_sweep_5.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_sweep_6.py"), encoding="utf-8").read(), "fix_crew_sweep_6.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_g6_watches.py"), encoding="utf-8").read(), "fix_crew_g6_watches.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_g3_needs_you_one_source.py"), encoding="utf-8").read(), "fix_crew_g3_needs_you_one_source.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_g5_lessons.py"), encoding="utf-8").read(), "fix_crew_g5_lessons.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_139_kc5_rulings.py"), encoding="utf-8").read(), "fix_crew_pass_139_kc5_rulings.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_kc4_low_disk.py"), encoding="utf-8").read(), "fix_crew_kc4_low_disk.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_138.py"), encoding="utf-8").read(), "fix_crew_pass_138.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_kc2_close_lead.py"), encoding="utf-8").read(), "fix_crew_kc2_close_lead.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_kc8_resumed.py"), encoding="utf-8").read(), "fix_crew_kc8_resumed.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_144.py"), encoding="utf-8").read(), "fix_crew_pass_144.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_kc10_notify.py"), encoding="utf-8").read(), "fix_crew_kc10_notify.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_kc9_skill_proposal.py"), encoding="utf-8").read(), "fix_crew_kc9_skill_proposal.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_145.py"), encoding="utf-8").read(), "fix_crew_pass_145.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_146.py"), encoding="utf-8").read(), "fix_crew_pass_146.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_150.py"), encoding="utf-8").read(), "fix_crew_pass_150.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_151.py"), encoding="utf-8").read(), "fix_crew_pass_151.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_153.py"), encoding="utf-8").read(), "fix_crew_pass_153.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_156.py"), encoding="utf-8").read(), "fix_crew_pass_156.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_157.py"), encoding="utf-8").read(), "fix_crew_pass_157.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_158.py"), encoding="utf-8").read(), "fix_crew_pass_158.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_159.py"), encoding="utf-8").read(), "fix_crew_pass_159.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_160.py"), encoding="utf-8").read(), "fix_crew_pass_160.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_162.py"), encoding="utf-8").read(), "fix_crew_pass_162.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_163.py"), encoding="utf-8").read(), "fix_crew_pass_163.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_164.py"), encoding="utf-8").read(), "fix_crew_pass_164.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_165.py"), encoding="utf-8").read(), "fix_crew_pass_165.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_166.py"), encoding="utf-8").read(), "fix_crew_pass_166.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_167.py"), encoding="utf-8").read(), "fix_crew_pass_167.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_168.py"), encoding="utf-8").read(), "fix_crew_pass_168.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_169.py"), encoding="utf-8").read(), "fix_crew_pass_169.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_170.py"), encoding="utf-8").read(), "fix_crew_pass_170.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_171.py"), encoding="utf-8").read(), "fix_crew_pass_171.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_172.py"), encoding="utf-8").read(), "fix_crew_pass_172.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_173.py"), encoding="utf-8").read(), "fix_crew_pass_173.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_174.py"), encoding="utf-8").read(), "fix_crew_pass_174.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_175.py"), encoding="utf-8").read(), "fix_crew_pass_175.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_176.py"), encoding="utf-8").read(), "fix_crew_pass_176.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_177.py"), encoding="utf-8").read(), "fix_crew_pass_177.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_181.py"), encoding="utf-8").read(), "fix_crew_pass_181.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_182.py"), encoding="utf-8").read(), "fix_crew_pass_182.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_183.py"), encoding="utf-8").read(), "fix_crew_pass_183.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_185.py"), encoding="utf-8").read(), "fix_crew_pass_185.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_187.py"), encoding="utf-8").read(), "fix_crew_pass_187.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_191.py"), encoding="utf-8").read(), "fix_crew_pass_191.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_190.py"), encoding="utf-8").read(), "fix_crew_pass_190.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_192.py"), encoding="utf-8").read(), "fix_crew_pass_192.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_194.py"), encoding="utf-8").read(), "fix_crew_pass_194.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_195.py"), encoding="utf-8").read(), "fix_crew_pass_195.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_197.py"), encoding="utf-8").read(), "fix_crew_pass_197.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_198.py"), encoding="utf-8").read(), "fix_crew_pass_198.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_200.py"), encoding="utf-8").read(), "fix_crew_pass_200.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_204.py"), encoding="utf-8").read(), "fix_crew_pass_204.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_207.py"), encoding="utf-8").read(), "fix_crew_pass_207.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_209.py"), encoding="utf-8").read(), "fix_crew_pass_209.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_213.py"), encoding="utf-8").read(), "fix_crew_pass_213.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_214.py"), encoding="utf-8").read(), "fix_crew_pass_214.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_217.py"), encoding="utf-8").read(), "fix_crew_pass_217.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_219.py"), encoding="utf-8").read(), "fix_crew_pass_219.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_220.py"), encoding="utf-8").read(), "fix_crew_pass_220.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_223.py"), encoding="utf-8").read(), "fix_crew_pass_223.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_226.py"), encoding="utf-8").read(), "fix_crew_pass_226.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_228.py"), encoding="utf-8").read(), "fix_crew_pass_228.py", "exec"), globals())
exec(compile(open(os.path.join(HERE, "fix_crew_pass_230.py"), encoding="utf-8").read(), "fix_crew_pass_230.py", "exec"), globals())

# ---------------------------------------------------------------- assemble
def build():
    html = HEAD
    html = re.sub(r"<title>.*?</title>", "<title>Orbyn Crew Designs</title>", html, flags=re.S)
    html = html.replace("</style>", CSS + "</style>", 1)
    toc = "".join(f'<a href="#{i}">{t}</a>' for g, i, t, d, s in SECTIONS)
    lede = ("Orbyn Crew, in Preview: a lead thread on any engine hands tasks to other engines, the engines talk to each other, and code decides pass or fail. These are the screens that let a person see "
            "who is working on what, why, and whether it is proven, without reading a transcript. Parts 1 to 5 draw where Crew lives, the Flow view with its reviewer lanes and findings, the Crew map and the Taskboard, member levels, joining a crew, leases, conversation lanes, the Route card and the Needs you inbox, the task report, contract facts, disagreement, trying another engine, proof on the PR, the Auto picker, and Autopilot (the approval log, the merge queue, the Review queue, watch on main, the digest, trust scores and background crews) and assigning work by hand with @ tags, in every state; "
            "a Motion page follows. It reuses the Engineering chat, tool-call rows, side-panel tabs, unified title bar and the shared tokens, so nothing here is a second chat.")
    head_tail = (f'<div class="wrap">\n  <header>\n    <div>\n      <h1>Orbyn Crew Designs</h1>\n      <p class="lede">{lede}</p>\n'
                 f'      <nav class="toc" aria-label="Screens">{toc}</nav>\n    </div>\n'
                 '    <div class="seg"><span>Theme</span><div role="group" aria-label="Theme" id="th">\n'
                 '      <button type="button" data-v="light">Light</button><button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div>\n  </header>\n')
    body = ""
    last = None
    for g, i, t, d, s in SECTIONS:
        if g != last:
            body += f'  <p class="group-h">{g}</p>'
            last = g
        body += f'<section id="{i}"><h2>{t}</h2><p>{d}</p>{s}</section>\n'
    note = (f'  <p class="note">Sample data, not a real workspace. {len(SECTIONS)} screens, each drawn at 1160 by 700 unless it says otherwise, in the Orbyn house-style tokens: Geist and JetBrains Mono; Light, Dark and Dim. '
            'Engine names, model names, times and token counts are examples, not measurements. Crew is a Preview and makes no claim about pass rates.</p>\n</div>\n')
    out = html + head_tail + body + note + JS
    open(OUT, "w", encoding="utf-8").write(out)
    print("wrote", OUT, len(out), "bytes,", len(SECTIONS), "sections")


build()

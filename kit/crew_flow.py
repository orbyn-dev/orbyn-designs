"""Orbyn Crew part 2: the Flow view, reviewer lanes, findings, add reviewer, You as the last stage.

Executed by crew.py (exec in its namespace, before the Crew map block) so it reuses
window(), page(), node helpers, sp(), ic(), add(), stage(). Idempotent: crew.py rewrites the page.
Stages: Brief, Route, Build, Checks, Code review, Security review, Finding check, PR review, You.
Colour rules: ink for the interface, amber only for needs-you, red only for failed or a blocking
confirmed finding, blue only while work runs.
"""

FLOW_CSS = """
/* Crew Flow (Preview) */
.fl{position:relative;margin:0 20px;flex:none}
.fl svg.fe{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.fe path{fill:none;stroke:var(--t4);stroke-width:1.5}
.fe path.l{stroke:var(--blue-solid);stroke-width:1.75}
.fe path.p{stroke-dasharray:3 4;opacity:.7}
.fe path.x{stroke-dasharray:1.5 4;stroke-linecap:round}
.fe path.lp{stroke:var(--t3);stroke-width:1.5}
.fe path.pr{stroke:var(--t3);stroke-dasharray:5 4}
.fe path.ah{fill:var(--t3);stroke:none}
.fe path.ahb{fill:var(--blue-solid);stroke:none}
.fe path.aht{fill:var(--t4);stroke:none}
.fh{position:absolute;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:3px;font-size:11.5px;color:var(--t2);text-align:center;white-space:nowrap;line-height:1.15}
.fh svg{color:var(--t3)}
.fg{position:absolute;height:16px;border-top:1.5px solid var(--line2);font-size:11px;color:var(--t3);padding-top:2px;white-space:nowrap}
.fln{position:absolute;width:93px;background:var(--main);border-radius:10px;box-shadow:0 0 0 1px var(--line2);padding:6px 7px;display:flex;flex-direction:column;gap:2px;min-width:0;font-size:11.5px;color:var(--t2)}
.fln b{font-weight:500;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11.5px}
.fln .s{color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:11px}
.fln .st{height:18px;font-size:11px;padding:0 7px;margin-top:2px}
.fln.cneeds{box-shadow:0 0 0 1px var(--amber-line);background:var(--amber-bg)}
.fln.cfail{box-shadow:0 0 0 1px var(--red);background:var(--red-bg)}
.fln.csel{box-shadow:0 0 0 2px var(--t1)}
.fln.cpend{background:transparent;box-shadow:none;border:1px dashed var(--line2);color:var(--t3)}
.fln.cpend b{color:var(--t3)}
.fln.cskip{background:transparent;box-shadow:none;border:1px dotted var(--line2);color:var(--t3)}
.fln.cskip b{color:var(--t3)}
.fln.cpr{border:1px dashed var(--t3);box-shadow:none}
.fln.cdim{opacity:.62}
.fln.cc{padding:4px 6px;flex-direction:row;align-items:center;gap:3px}
.fln.cc b{font-size:10px}
.fln.cc b{flex:1;min-width:0}
.fln.cc .gl{flex:none;display:inline-grid;place-items:center;width:16px;height:16px}
.fln .rd{position:absolute;right:-6px;top:-8px;height:16px;padding:0 6px;border-radius:8px;background:var(--t1);color:var(--main);font-size:10.5px;display:inline-grid;place-items:center}
.fgt{position:absolute;width:20px;height:20px;border-radius:50%;display:grid;place-items:center;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t2)}
.fgt svg{width:12px;height:12px}
.fgt.done{color:var(--t1);box-shadow:0 0 0 1px var(--t4)}
.fgt.live{color:var(--blue);box-shadow:0 0 0 1.5px var(--blue-solid)}
.fgt.pend{color:var(--t4);box-shadow:none;border:1px dashed var(--line2)}
.fgt.block{color:var(--red);box-shadow:0 0 0 1.5px var(--red)}
.fgt.need{color:var(--amber-text);box-shadow:0 0 0 1.5px var(--amber-line);background:var(--amber-bg)}
.fgt.sel{box-shadow:0 0 0 2px var(--t1);color:var(--t1)}
.fgt.skip{color:var(--t4);box-shadow:none;border:1px dotted var(--line2)}
.flab{position:absolute;display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:999px;background:var(--main);box-shadow:0 0 0 1px var(--line2);font-size:11px;color:var(--t2);white-space:nowrap;transform:translateX(-50%)}
.flab b{font-weight:500;color:var(--t1)}
.flab.r{box-shadow:0 0 0 1px var(--red);color:var(--red);background:linear-gradient(var(--red-bg),var(--red-bg)),var(--main)}
.flab.a{box-shadow:0 0 0 1px var(--amber-line);color:var(--amber-text);background:linear-gradient(var(--amber-bg),var(--amber-bg)),var(--main)}
.flk{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;padding:8px 20px;color:var(--t3);font-size:11.5px;flex:none}
.flk span{display:inline-flex;align-items:center;gap:6px}
.flk .fgt{position:static}
.flcr{display:flex;align-items:center;gap:8px;padding:8px 20px;flex:none;font-size:12.5px;color:var(--t2);border-bottom:1px solid var(--line)}
.flcr b{font-weight:500;color:var(--t1)}
.flcr .end{margin-left:auto;display:flex;gap:8px;align-items:center;color:var(--t3);font-size:12px}
.flsc{display:flex;align-items:center;gap:12px;padding:10px 20px 12px;flex:none;border-top:1px solid var(--line);margin-top:auto}
.flsc .tr{position:relative;flex:1;height:30px}
.flsc .tr:before{content:"";position:absolute;left:0;right:0;top:11px;height:3px;border-radius:2px;background:var(--line2)}
.flsc .tr i{position:absolute;top:7px;width:10px;height:10px;border-radius:50%;margin-left:-5px;background:var(--t4)}
.flsc .tr i.g{background:var(--green-solid)}.flsc .tr i.r{background:var(--red-solid)}.flsc .tr i.a{background:var(--amber-text)}.flsc .tr i.b{background:var(--blue-solid)}
.flsc .tr .ph2{position:absolute;top:2px;width:2px;height:22px;margin-left:-1px;background:var(--t1)}
.flsc .tr .ph2:after{content:"";position:absolute;left:-4px;top:-4px;width:10px;height:10px;border-radius:50%;background:var(--t1)}
.flsc .tr .tl{position:absolute;top:22px;font-size:10.5px;color:var(--t3);transform:translateX(-50%);white-space:nowrap;font-family:var(--mono)}
.flsc .played{position:absolute;left:0;top:11px;height:3px;border-radius:2px;background:var(--t3)}
.flsc .nowc{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 10px;border-radius:12px;font-size:11.5px;background:var(--raise);color:var(--t2);white-space:nowrap}
.flsc .nowc.on{background:var(--blue-bg);color:var(--blue)}
.fta{display:flex;flex-direction:column;gap:0;font-size:12px;color:var(--t2);padding:0 20px;flex:none}
.fta .r{display:grid;align-items:center;gap:0 8px;padding:5px 0;border-top:1px solid var(--line);min-width:0;min-height:46px;flex:none}
.fta .r.h{border-top:0;color:var(--t3);font-size:11.5px;padding-bottom:6px}
.fta .r.sel{background:var(--sel);border-radius:8px;margin:0 -8px;padding-left:8px;padding-right:8px}
.fta b{font-weight:500;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.fta small{display:block;color:var(--t3);font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.fc{display:inline-flex;align-items:center;justify-content:center;gap:3px;height:22px;min-width:54px;border-radius:7px;font-size:11px;color:var(--t2);background:var(--raise);white-space:nowrap}
.fc.ok{background:var(--green-bg);color:var(--green)}
.fc.run{background:var(--blue-bg);color:var(--blue)}
.fc.need{background:var(--amber-bg);color:var(--amber-text);box-shadow:inset 0 0 0 1px var(--amber-line)}
.fc.fail{background:var(--red-bg);color:var(--red)}
.fc.pend{background:transparent;color:var(--t4);box-shadow:inset 0 0 0 1px var(--line2)}
.fc.skip{background:transparent;color:var(--t4)}
.fc.rev{background:transparent;color:var(--t2);box-shadow:inset 0 0 0 1px var(--t3)}
.fc .spin{margin:0}
.fpop{background:var(--main);border-radius:12px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.16);padding:12px 14px;display:flex;flex-direction:column;gap:7px;font-size:12px;color:var(--t2);min-width:0}
.fpop h6{margin:0;font-size:12.5px;font-weight:500;color:var(--t1);display:flex;gap:7px;align-items:center}
.fpop .fkv{display:grid;grid-template-columns:84px minmax(0,1fr);gap:4px 10px;color:var(--t3);font-size:11.5px}
.fpop .fkv b{font-weight:400;color:var(--t1);overflow-wrap:anywhere}
.fpop .ra{display:flex;gap:6px;margin-top:2px}
.fpop .ra .ghost,.fpop .ra .btn{height:26px;font-size:12px;padding:0 10px}
.panel .segx span{padding:0 5px;font-size:11.5px}
.fyou .fbx{padding:8px 12px}
.fyou{margin:2px 20px 0;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0 18px;padding:10px 14px;font-size:12.5px;color:var(--t2);flex:none}
.fyou h4{margin:0 0 6px;font-size:14px;font-weight:500;color:var(--t1);display:flex;gap:8px;align-items:center}
.fyou .col{display:flex;flex-direction:column;gap:8px;min-width:0}
.fyou .acts3{grid-column:1/-1;display:flex;gap:8px;margin-top:6px;padding-top:8px;border-top:1px solid var(--line)}
.fdr{position:absolute;right:0;top:0;bottom:0;width:360px;background:var(--main);border-left:1px solid var(--line);box-shadow:-14px 0 32px rgba(0,0,0,.1);z-index:30;display:flex;flex-direction:column;min-height:0;overflow:hidden}
.fdr .dh{padding:14px 16px;border-bottom:1px solid var(--line);display:flex;flex-direction:column;gap:6px}
.fdr .dh b{font-weight:500;font-size:14px;color:var(--t1)}
.fdr .db{padding:14px 16px;display:flex;flex-direction:column;gap:10px;font-size:12.5px;color:var(--t2);min-height:0;overflow:hidden}
.fdr .da{margin-top:auto;padding:12px 16px;border-top:1px solid var(--line);display:flex;gap:8px;flex-wrap:wrap}
.fdr .da .btn,.fdr .da .ghost{height:30px}
.fbx{border-radius:10px;background:var(--raise);padding:10px 12px;display:flex;flex-direction:column;gap:4px;min-width:0}
.fbx.amber{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.fbx.red{background:var(--red-bg);box-shadow:inset 0 0 0 1px var(--red)}
.fbx h6{margin:0;font-size:12px;font-weight:500;color:var(--t1)}
.fbx p{margin:0;color:var(--t3);line-height:1.45;font-size:12px}
.fbx .fkv{display:grid;grid-template-columns:96px minmax(0,1fr);gap:4px 10px;font-size:12px;color:var(--t3)}
.fbx .fkv b{font-weight:400;color:var(--t1);overflow-wrap:anywhere}
.fbadge{display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:10px;font-size:11px;color:var(--t1);background:var(--sel);white-space:nowrap}
.fbadge.sep{box-shadow:inset 0 0 0 1px var(--t3);background:transparent}
.fsev{display:inline-flex;align-items:center;height:18px;padding:0 6px;border-radius:5px;font-size:10.5px;font-family:var(--mono);color:var(--t1);background:var(--sel)}
.fsev.hi{background:var(--red-bg);color:var(--red)}
.ffd{border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);padding:9px 11px;display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--t2);min-width:0}
.ffd .t{display:flex;align-items:center;gap:7px;min-width:0}
.ffd .t b{font-weight:500;color:var(--t1);flex:1;min-width:0}
.ffd .pa{font-family:var(--mono);font-size:11px;color:var(--t3)}
.ffd.blk{box-shadow:inset 0 0 0 1px var(--red);background:var(--red-bg)}
.ffd.dim{opacity:.62}
.ffs{display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:10px;font-size:11px;white-space:nowrap;background:var(--raise);color:var(--t2)}
.ffs.c{background:var(--red-bg);color:var(--red)}
.ffs.f{background:var(--green-bg);color:var(--green)}
.ffs.o{background:transparent;color:var(--red);box-shadow:inset 0 0 0 1px var(--red)}
.ffs.rg{background:var(--red-bg);color:var(--red)}
.ffs.u{box-shadow:inset 0 0 0 1px var(--line2);background:transparent;color:var(--t2)}
.ffs.d{background:transparent;color:var(--t3);text-decoration:line-through}
.fsplit{display:grid;gap:0 20px;padding:14px 20px;min-height:0;overflow:hidden;flex:1}
.fcol{display:flex;flex-direction:column;gap:10px;min-width:0;min-height:0;overflow:hidden}
.fcol h5{margin:0;font-size:12px;font-weight:500;color:var(--t1)}
.frh{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0}
.frh b{font-size:15px;font-weight:500;color:var(--t1)}
.fnogo{display:flex;gap:8px;align-items:flex-start;padding:8px 10px;border-radius:8px;background:var(--raise);font-size:12px;color:var(--t2)}
.fnogo svg{flex:none;margin-top:2px;color:var(--t3)}
.fnogo.n{box-shadow:inset 0 0 0 1px var(--line2);background:transparent;color:var(--t3);text-decoration:none}
.fnogo.n b{color:var(--t1);font-weight:500}
.fsm{display:flex;flex-direction:column;gap:6px;padding:12px 16px;overflow:hidden;min-height:0;flex:1}
.fsm.c{gap:4px;padding-top:8px}
.fsm.c .row{padding:6px 10px}
.fsm.c .sub{gap:3px;padding-bottom:2px}
.fsm.c .sub .it{padding:3px 8px}
.fsm .row{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:10px;background:var(--raise);font-size:12.5px;color:var(--t1);min-width:0}
.fsm .row.amber{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.fsm .row .n{margin-left:auto;color:var(--t3);font-size:11.5px;white-space:nowrap}
.fsm .row b{font-weight:500}
.fsm .sub{display:flex;flex-direction:column;gap:5px;padding:0 0 4px 22px}
.fsm .sub .it{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t2);padding:5px 8px;border-radius:8px;background:var(--raise)}
.fsm .sub .it .n{margin-left:auto;color:var(--t3)}
.fhist{display:flex;gap:6px;align-items:center;flex-wrap:nowrap;overflow:hidden;font-size:11.5px;color:var(--t2)}
.fhist .rd2{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;border-radius:11px;background:var(--raise);white-space:nowrap}
.fhist .rd2.cur{background:var(--blue-bg);color:var(--blue)}
.fhist .rd2.bad{background:var(--red-bg);color:var(--red)}
"""

CSS += FLOW_CSS

STAGES = [("Brief", "brief"), ("Route", "gate"), ("Build", "wrench"), ("Checks", "check2"), ("Code review", "eye"),
          ("Security review", "shield"), ("Finding check", "scan"), ("Merge queue", "branch"), ("Main", "git"), ("You", "user")]
W, GAP, PITCH, NH = 93, 20, 113, 80
CH = 30   # compact lane height
VG = 8
WHO = {"code": "cpu", "finding": "bug", "you": "user"}


def fnode(name, sub, state="passed", label=None, cls="", rd=None, compact=False):
    return dict(name=name, sub=sub, state=state, label=label, cls=cls, rd=rd, compact=compact)


def _ndraw(n, x, y, h):
    cl = " ".join("c" + c for c in n["cls"].split())
    if n["compact"]:
        glyph = {"passed": ic("ok"), "running": '<i class="spin" aria-label="Working"></i>', "failed": ic("alert"), "needs": ic("alert"),
                 "waiting": ic("clock"), "blocked": ic("lock"), "skipped": ic("x")}.get(n["state"], ic("clock"))
        return (f'<div class="fln cc {cl}" style="left:{x}px;top:{y}px;height:{h}px" title="{n["name"]}"><b>{n["name"]}</b><span class="gl">{glyph}</span></div>')
    st = n["state"]
    if st in ("waiting", "skipped"):
        pill = ""
    else:
        pill = sp(st, n["label"])
    if st == "waiting":
        pill = '<span class="st neutral"><i class="sd"></i>' + (n["label"] or "Waiting") + '</span>'
    if st == "skipped":
        pill = '<span class="st neutral">' + (n["label"] or "Skipped") + '</span>'
    rd = f'<span class="rd">{n["rd"]}</span>' if n["rd"] else ""
    parts = n["sub"].split(" · ", 1)
    sub = "".join(f'<span class="s">{q}</span>' for q in parts)
    return (f'<div class="fln {cl}" style="left:{x}px;top:{y}px;height:{h}px"><b>{n["name"]}</b>{sub}{pill}{rd}</div>')


def _arrow(x, y, cls):
    return f'<path class="{cls}" d="M{x - 5},{y - 4} L{x},{y} L{x - 5},{y + 4} Z"/>'


def _arrow_up(x, y, cls):
    return f'<path class="{cls}" d="M{x - 4},{y + 6} L{x},{y} L{x + 4},{y + 6} Z"/>'


def _legacy10(cols, gates, loops):
    """Frames drawn for the nine-stage flow (…, Finding check, PR review, You) become the ten-stage Autopilot flow:
    PR review lanes join Code review (dashed), and Merge queue and Main (watched) sit before You (review after the merge)."""
    cols = [list(c) for c in cols]
    prn, you = cols[7], [dict(n) for n in cols[8]]
    live_pr = [n for n in prn if n["state"] not in ("waiting", "skipped")]
    if live_pr:
        cols[4] = cols[4] + live_pr
        if len(cols[4]) > 3:
            cols[4] = [dict(n, compact=True) for n in cols[4]]
    ys = you[0]["state"]
    for n in you:
        if n["name"] == "You":
            n["sub"] = "Review · after merge"
    if ys == "passed":
        mq = fnode("Merge queue", "Re-checks · combined", "passed", "Merged")
        mn = fnode("Main", "Watched", "passed", "Healthy")
        you[0]["state"], you[0]["label"] = "waiting", "In your queue"
    else:
        mq, mn = pend("Merge queue", "Re-checks · combined"), pend("Main", "Watched")
    cols = cols[:7] + [[mq], [mn], you]
    g = list(gates)
    g = g[:7] + [gate("merge", "code", "done" if ys == "passed" else "pend"), dict(g[7], art="review", st="pend")]
    g[6] = gates[6]
    lps = []
    for lp in loops:
        lp = dict(lp)
        if lp["from"] == 7:
            lp["from"] = 4
        lps.append(lp)
    return cols, g, lps


def graph(cols, gates, loops=(), M=190, height=420, labels=(), groups=True, only=None):
    """cols: 10 lists of fnode (or 9 in the legacy layout). gates: 9 dicts (art, who, st). loops: dicts. Returns the canvas html."""
    if len(cols) == 9:
        cols, gates, loops = _legacy10(cols, gates, loops)
    T = 52
    pos = []   # per column list of (x, y, h)
    for i, nodes in enumerate(cols):
        n = len(nodes)
        comp = n > 3 or (n > 0 and all(q["compact"] for q in nodes))
        h = CH if comp else NH
        tot = n * h + max(n - 1, 0) * VG
        y0 = M - tot // 2
        pos.append([(PITCH * i, y0 + k * (h + VG), h) for k in range(n)])
    svg, html = [], []
    # edges
    for b in range(9):
        g = gates[b]
        a, c = pos[b], pos[b + 1]
        if not a or not c:
            continue
        busx = PITCH * b + W + GAP // 2
        st = g.get("st", "done")
        cls = {"done": "", "live": "l", "pend": "p", "skip": "x", "block": "", "need": "p", "pr": "pr"}.get(st, "")
        ys = [p[1] + p[2] // 2 for p in a] + [p[1] + p[2] // 2 for p in c]
        for (x, y, h) in a:
            svg.append(f'<path class="{cls}" d="M{x + W},{y + h // 2} H{busx}"/>')
        for (x, y, h) in c:
            svg.append(f'<path class="{cls}" d="M{busx},{y + h // 2} H{x - 1}"/>')
            svg.append(_arrow(x - 1, y + h // 2, "ahb" if cls == "l" else "aht"))
        if len(ys) > 2 and min(ys) != max(ys):
            svg.append(f'<path class="{cls}" d="M{busx},{min(ys)} V{max(ys)}"/>')
        # chips: artifact above, decider below the middle
        mid = M
        art, who = g.get("art"), g.get("who")
        if art:
            html.append(f'<span class="fgt {"done" if st in ("done", "block") else st}{" sel" if g.get("sel") else ""}" style="left:{busx - 10}px;top:{mid - 26}px" title="Artifact: {art}">{ic(art_icon[art])}</span>')
        if who:
            kind = {"done": "done", "live": "live", "pend": "pend", "skip": "skip", "block": "block", "need": "need", "pr": "pend"}[st]
            html.append(f'<span class="fgt {kind}" style="left:{busx - 10}px;top:{mid + 6}px" title="Decided by {who}">{ic(WHO[who])}</span>')
    # loops
    for lp in loops:
        fc = lp["from"]
        tc = lp.get("to", 2)
        bot = max(p[1] + p[2] for c_ in range(tc, fc + 1) for p in pos[c_])
        bot0 = max(p[1] + p[2] for p in pos[fc])
        x1 = PITCH * fc + W // 2 + lp.get("dx", 0)
        build_bot = pos[tc][0][1] + pos[tc][0][2]
        x2 = PITCH * tc + W // 2 + lp.get("dx2", 0)
        yb = bot + lp["depth"]
        cl = "pr" if lp.get("kind") in ("pr", "after") else "lp"
        svg.append(f'<path class="{cl}" d="M{x1},{bot0} V{yb - 6} Q{x1},{yb} {x1 - 6},{yb} H{x2 + 6} Q{x2},{yb} {x2},{yb - 6} V{build_bot + 2}"/>')
        svg.append(_arrow_up(x2, build_bot + 1, "ah"))
        lx = (x1 + x2) // 2
        cls2 = {"fail": "r", "find": "r", "pr": "", "after": ""}.get(lp.get("kind"), "")
        html.append(f'<span class="flab {cls2}" style="left:{lx}px;top:{yb - 10}px">{lp["label"]}</span>')
    # nodes
    for i, nodes in enumerate(cols):
        for k, n in enumerate(nodes):
            x, y, h = pos[i][k]
            html.append(_ndraw(n, x, y, h))
    # header
    hd = []
    for i, (name, icon) in enumerate(STAGES):
        hd.append(f'<span class="fh" style="left:{PITCH * i}px;top:22px;width:{W}px">{ic(icon)}{name}</span>')
    if groups:
        hd.append(f'<span class="fg" style="left:{PITCH * 1}px;top:0;width:{PITCH * 2 - GAP}px">Build</span>')
        hd.append(f'<span class="fg" style="left:{PITCH * 3}px;top:0;width:{PITCH * 4 - GAP}px">Prove: separate runs, no limit</span>')
        hd.append(f'<span class="fg" style="left:{PITCH * 7}px;top:0;width:{PITCH * 2 - GAP}px">Land: no human wait</span>')
        hd.append(f'<span class="fg" style="left:{PITCH * 9}px;top:0;width:{PITCH - GAP}px">You</span>')
    w = PITCH * 10 - GAP
    for l in labels:
        html.append(l)
    return (f'<div class="fl" style="height:{height}px;width:{w}px">{"".join(hd)}<svg class="fe" width="{w}" height="{height}" aria-hidden="true">{"".join(svg)}</svg>{"".join(html)}</div>')


art_icon = {"brief": "brief", "diff": "diff", "checks": "check2", "findings": "bug", "pr": "pr", "route": "gate", "merge": "branch", "main": "git", "review": "eye"}


def gate(art, who, st="done", sel=False):
    return dict(art=art, who=who, st=st, sel=sel)


def key_row():
    return ('<div class="flk"><span>On the lines:</span>'
            f'<span><i class="fgt done">{ic("brief")}</i>brief</span><span><i class="fgt done">{ic("diff")}</i>diff</span><span><i class="fgt done">{ic("check2")}</i>check results</span>'
            f'<span><i class="fgt done">{ic("bug")}</i>findings</span><span><i class="fgt done">{ic("pr")}</i>PR</span><span style="margin-left:8px">Gate decided by:</span>'
            f'<span><i class="fgt done">{ic("cpu")}</i>code</span><span><i class="fgt done">{ic("bug")}</i>a confirmed finding</span><span><i class="fgt done">{ic("user")}</i>you</span>'
            '<span>Click a line to open what it carries</span></div>')


def scrub(pos, events, now=True, played=None, times=("0:00", "12:10", "24:20", "36:30", "41:06")):
    ticks = "".join(f'<i class="{c}" style="left:{p}%"></i>' for p, c in events)
    tl = "".join(f'<span class="tl" style="left:{i * 25}%">{t}</span>' for i, t in enumerate(times))
    pl = f'<span class="played" style="width:{pos}%"></span>'
    chip = ('<span class="nowc on"><i class="spin" aria-label="Live"></i>Now · following</span>' if now else f'<span class="nowc">{ic("clock")}Replaying · Back to now</span>')
    return (f'<div class="flsc"><span class="ghost" style="height:26px;padding:0 9px" aria-label="Play">{ic("play")}</span><div class="tr">{pl}{ticks}<span class="ph2" style="left:{pos}%"></span>{tl}</div>{chip}</div>')


def flow_crumb(task="Use next in the auth redirect", extra="", rnd="Round 1"):
    return (f'<div class="flcr"><span style="color:var(--t3)">All tasks</span>{ic("right")}<b>{task}</b>{extra}'
            f'<span class="end"><span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise)">{ic("plus")}Add reviewer</span>'
            f'<span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise)">{ic("down")}{rnd}</span></span></div>')


def fwin(body, collapsed=True, inbox=4, n="5 runs", task_sub="Task: Use next in the auth redirect", crew_n="4", extra="", style=""):
    return window(page("Flow", body, inbox=inbox, n_workers=n, sub=task_sub) + extra, collapsed=collapsed, crew_n=crew_n, style=style)


# ---------------------------------------------------------------- the example task
# Author: Claude Code (Sonnet 5.5). Reviewers prefer a different engine (Codex, OpenCode).
LEAD = ("Lead thread", "Claude Code · Opus 5.5")
BRIEF = fnode("Brief", "Lead · Opus 5.5", "passed", "Written")
ROUTE = fnode("Route", "Claude Code · Sonnet 5.5", "passed", "Routed")
BUILD = fnode("Build", "Claude Code · Sonnet 5.5", "passed", "Done")
CHECKS = fnode("Checks", "3 of 3 · code", "passed", "Passed")


def pend(name, sub="Not started"):
    return fnode(name, sub, "waiting", "Waiting", "pend")


CR_CORR = fnode("Correctness", "Codex · GPT-5.5", "passed", "No findings")
CR_PERF = fnode("Performance", "OpenCode · DeepSeek V4", "running", "Reviewing")
CR_DOCS = fnode("Docs", "OpenCode · DeepSeek V4", "passed", "1 unconfirmed")
SEC = fnode("Security", "Codex · GPT-5.5 · Lead", "running", "Reviewing")
FIND = fnode("Finding check", "Code repro", "waiting", "Waiting", "pend")
YOU_W = fnode("You", "approve + merge", "waiting", "Waiting", "pend")

# ---- Flow: whole crew
TASKS = [  # title, kind, author, round, cells (9: brief..you), lanes
    ("Use next in the auth redirect", "implement · Claude Code", "2", "run"),
]


def cell(kind, text="", lanes=None):
    inner = {"ok": ic("ok"), "run": '<i class="spin" aria-label="Working"></i>', "need": ic("alert"), "fail": ic("alert"), "pend": "", "skip": "–", "rev": ic("eye")}[kind]
    ln = f' ×{lanes}' if lanes else ""
    return f'<span class="fc {kind}">{inner}{text}{ln}</span>'


def tr(title, sub, cells, rnd="", sel=False, rlab=""):
    tpl = "minmax(0,230px) " + " ".join(["58px"] * 10) + " 74px"
    if len(cells) == 9:   # the old nine-stage row becomes Merge queue, Main, You (review after the merge)
        last = cells[8][0] if isinstance(cells[8], tuple) else cells[8]
        if last in ("ok", "need"):
            cells = list(cells[:7]) + [("ok", ""), ("ok", ""), ("rev", "")]
        else:
            cells = list(cells[:7]) + [("pend", ""), ("pend", ""), ("pend", "")]
    cs = "".join(cell(*c) if isinstance(c, tuple) else cell(c) for c in cells)
    rd = f'<span class="fc {rlab}" style="min-width:64px">{rnd}</span>' if rnd else '<span></span>'
    return f'<div class="r{" sel" if sel else ""}" style="grid-template-columns:{tpl}"><div><b>{title}</b><small>{sub}</small></div>{cs}{rd}</div>'


def flow_all_table(rows, head_extra=""):
    tpl = "minmax(0,230px) " + " ".join(["58px"] * 10) + " 74px"
    hd = "".join(f'<span style="text-align:center;white-space:nowrap">{n.replace(" review", "").replace(" check", "").replace("Merge queue", "Merge")}</span>' for n, _ in STAGES)
    return (f'<div class="fta"><div class="r h" style="grid-template-columns:{tpl}"><span>Task</span>{hd}<span style="text-align:center">Round</span></div>{rows}</div>')


rows_all = "".join([
    tr("Use next in the auth redirect", "implement · Claude Code · owner Lead", [("ok", ""), ("ok", ""), ("ok", ""), ("ok", "3/3"), ("run", "", 3), ("run", "", 1), ("pend", ""), ("pend", ""), ("pend", "")], "Round 1", True, "run"),
    tr("Add tests for the redirect", "test · Codex", [("ok", ""), ("ok", ""), ("ok", ""), ("run", "2/3"), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", "")], "Round 1", rlab="run"),
    tr("Review the diff for open redirects", "review · OpenCode", [("ok", ""), ("ok", ""), ("ok", ""), ("ok", "2/2"), ("ok", "", 2), ("need", "", 1), ("pend", ""), ("pend", ""), ("pend", "")], "Round 1"),
    tr("Move session helpers to auth/session.ts", "implement · Claude Code", [("ok", ""), ("ok", ""), ("ok", ""), ("ok", "4/4"), ("ok", "", 2), ("skip", ""), ("ok", ""), ("ok", "", 2), ("need", "")], "Round 1", rlab=""),
    tr("Rename the legacy returnTo helper", "implement · Claude Code", [("ok", ""), ("ok", ""), ("ok", ""), ("fail", "2/3"), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", "")], "Round 3", rlab="fail"),
    tr("Update the login docs", "docs · Codex", [("ok", ""), ("ok", ""), ("ok", ""), ("ok", "2/2"), ("ok", "", 2), ("skip", ""), ("ok", ""), ("ok", "", 1), ("ok", "")], "Round 1"),
    tr("Add rate limit to the login route", "implement · Codex", [("ok", ""), ("ok", ""), ("ok", ""), ("ok", "5/5"), ("ok", "", 3), ("fail", "", 2), ("fail", ""), ("pend", ""), ("pend", "")], "Round 2", rlab="fail"),
    tr("Move the CHANGELOG entry", "docs · Claude Code", [("ok", ""), ("ok", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", ""), ("pend", "")], "Queued"),
])
add("2. Flow", "flow-all", "Flow: the whole crew",
    "The home of Crew. Every task is one row through the same ten stages: Brief, Route, Build, Checks, Code review, Security review, Finding check, Merge queue, Main (watched) and You, who reviews what reached main. A cell shows where the task is: done, running, needs you (amber), failed (red), not reached or skipped. Review stages show how many reviewer lanes ran (×3), with no limit. The Round column counts loops back to Build. Click a row to zoom into it; the first row is the task zoomed on the next screen. Everything is Preview.",
    stage(window(page("Flow",
        f'<div class="cwtool"><span class="srch">{ic("search")}Find a task</span><span class="fil on">All 31</span><span class="fil">{ic("alert")}Needs you 2</span><span class="fil">Reviewing 5</span><span class="fil">Failed 2</span><span class="fil">Passed 14</span>'
        f'<span class="fil">{ic("down")}Engine: any</span><span class="end" style="margin-left:auto">8 of 31 shown</span></div>'
        + flow_all_table(rows_all) + '<div class="cwcap" style="padding:8px 28px">+23 more. Scroll inside the list; a row that needs you rises to the top.</div>'
        '<div class="flk" style="margin-top:auto"><span>Cell:</span>' + "".join(f'<span class="fc {k}" style="min-width:34px">{v}</span>' for k, v in [("ok", ic("ok")), ("run", '<i class="spin" aria-label="Working"></i>'), ("need", ic("alert")), ("fail", ic("alert")), ("pend", ""), ("skip", "–"), ("rev", ic("eye"))])
        + '<span>done · running · needs you · failed · not reached · skipped by a repo rule · waiting for your review after the merge</span><span style="margin-left:auto">×N: reviewer lanes that ran</span></div>',
        inbox=4, head=page_head(run="Login redirect crew", sub="Lead: Fix login redirect on Claude Code", n_workers="8 of 31 tasks")), crew_n="4")))

# ---- Flow: one task zoomed
def nowstrip(items):
    rows = "".join(f'<div style="display:flex;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var(--line)">{sp("running")}<b style="font-weight:500;color:var(--t1)">{a}</b><span style="color:var(--t3)">{b}</span><span style="color:var(--t2);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{c}</span><span class="num" style="margin-left:auto">{d}</span></div>' for a, b, c, d in items)
    return f'<div style="padding:0 20px 6px;font-size:12px;flex:none">{rows}</div>'


NOW_MID = nowstrip([("Performance", "OpenCode · DeepSeek V4", "Reading auth/redirect.ts and its 3 callers", "2m 11s"),
                    ("Security", "Codex · GPT-5.5 · lead tier", "Tracing the next parameter into the redirect response", "1m 40s")])
G_MID = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code", "done"), gate("findings", "code", "live"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
mid_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR, CR_PERF, CR_DOCS], [SEC], [FIND], [pend("PR review", "After the PR opens")], [YOU_W]]
flow_task_body = (flow_crumb() + graph(mid_cols, G_MID, M=192, height=322) + key_row() + NOW_MID
                  + scrub(88, [(5, "g"), (14, "g"), (22, "g"), (34, "g"), (44, "g"), (56, "g"), (70, "b"), (82, "b")]))
add("2. Flow", "flow-task", "Flow: one task, zoomed",
    "A CI-style graph for agents. Each stage is a column; a stage holds as many reviewer lanes as it needs (three in Code review here, one in Security review), side by side, each its own run. The author is Claude Code, so the reviewers run on Codex and OpenCode by default. The Security lane is its own run on Codex at the lead tier, never part of the author’s thread. Lines carry what moves forward (brief, diff, check results, findings, PR); the circle under each line says who decided the gate: code, a confirmed finding or you. Blue means work is running. The scrubber replays how the task got here.",
    stage(fwin(flow_task_body)))

# ---- loop back to Build: a confirmed finding
def dim(n, label=None):
    n = dict(n)
    n["cls"] = (n["cls"] + " dim").strip()
    return n


LP_FIND = dict(**{"from": 6}, depth=40, label="<b>1 confirmed finding</b> → fix brief, then Checks and the same reviewers again", kind="find")
loop_cols = [[BRIEF], [ROUTE], [fnode("Build", "Claude Code · Sonnet 5.5", "running", "Fixing", "", rd="Round 2")],
             [fnode("Checks", "Waiting · round 2", "waiting", "Round 1: passed", "pend")],
             [dim(fnode("Correctness", "Codex · GPT-5.5", "passed", "1 confirmed", "fail")), dim(fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings")), dim(fnode("Docs", "OpenCode · DeepSeek V4", "passed", "No findings"))],
             [dim(fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "No findings"))],
             [dim(fnode("Finding check", "Code repro", "failed", "1 confirmed", "fail"))], [pend("PR review", "After round 2")], [YOU_W]]
G_LOOP = [gate("brief", "code"), gate("route", "code"), gate("diff", "code", "live"), gate("checks", "code", "pend"), gate("findings", "code", "pend"), gate("findings", "finding", "pend"), gate("findings", "finding", "block"), gate("pr", "you", "pend")]
add("2. Flow", "flow-task-loop", "Flow: a confirmed finding loops back to Build",
    "Round 1 ended with a confirmed finding (the Correctness lane found that a next value starting with // still redirects off the site; the Finding check reproduced it with code). The confirmed finding is sent to Build as a fix brief, and Build is the only blue node because it is the only one running. After the fix, Checks and the same reviewers run again; round 1 results stay on screen, dimmed, so the history is visible. An unconfirmed finding never starts a loop.",
    stage(fwin(flow_crumb(extra='<span class="fbadge">Round 2</span>', rnd="Round 2") + graph(loop_cols, G_LOOP, loops=[LP_FIND], M=192, height=378)
               + scrub(62, [(5, "g"), (12, "g"), (20, "g"), (30, "g"), (38, "g"), (50, "r"), (58, "b")]))))

# ---- loop back to Build: a failed check
LP_FAIL = dict(**{"from": 3}, depth=34, label="<b>Check failed</b> → retry with the reason · round 2", kind="fail")
fail_cols = [[BRIEF], [ROUTE], [fnode("Build", "Claude Code · Sonnet 5.5", "running", "Fixing", "", rd="Round 2")],
             [fnode("Checks", "2 of 3 · code", "failed", "Failed", "fail")], [pend("Code review", "After checks pass")], [pend("Security review", "After checks pass")], [pend("Finding check")], [pend("PR review")], [YOU_W]]
G_FAIL = [gate("brief", "code"), gate("route", "code"), gate("diff", "code", "live"), gate("checks", "code", "block"), gate("findings", "code", "pend"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
fail_note = (f'<div style="padding:4px 20px 8px;flex:none"><div class="fbx red" style="max-width:640px"><h6>Check 3 of 3 failed: npm test auth</h6><div class="fkv"><span>Exit code</span><b>1</b><span>Why</span><b>auth/redirect.test.ts: expected “/” but got “//evil.com”</b>'
             f'<span>Sent to Build</span><b>The command, the output excerpt and the failing commit, as the retry reason. Nothing is reviewed until the checks pass.</b></div></div></div>')
add("2. Flow", "flow-check-failed", "Flow: a failed check loops back to Build",
    "Checks are code, so a failed check is decided by code (the circle under the line shows it) and goes back to Build with the exact reason, without any review being started. The later stages wait, drawn dashed. Red marks the failed check only.",
    stage(fwin(flow_crumb(extra='<span class="fbadge">Round 2</span>', rnd="Round 2") + graph(fail_cols, G_FAIL, loops=[LP_FAIL], M=120, height=250) + fail_note
               + scrub(38, [(5, "g"), (12, "g"), (20, "g"), (30, "r"), (36, "b")]))))


# ---- artifacts on the lines
def pop(title, icon, kv, acts, w=300, st=""):
    rows = "".join(f'<span>{k}</span><b>{v}</b>' for k, v in kv)
    a = "".join(f'<span class="{"btn" if i == 0 else "ghost"}">{t}</span>' for i, t in enumerate(acts))
    return f'<div class="fpop" style="width:{w}px;{st}"><h6>{ic(icon)}{title}</h6><div class="fkv">{rows}</div><div class="ra">{a}</div></div>'


P_BRIEF = pop("Brief", "brief", [("Written by", "Lead · Opus 5.5"), ("Purpose", "Use next when it points inside the app"), ("Scope", "auth/redirect.ts"), ("Answer key", "3 checks, no limit"), ("Route", "Claude Code · Sonnet 5.5")], ["Open the brief", "Add a check"])
P_DIFF = pop("Diff · Build → Checks", "diff", [("Commit", "a41c9e2"), ("Changed", "2 files · +18 −4"), ("Author", "Claude Code · Sonnet 5.5"), ("Branch", "crew/redirect-impl"), ("Lease", "auth/redirect.ts")], ["Open the diff", "Copy commit"])
P_CHECKS = pop("Check results · Checks → Code review", "check2", [("On commit", "a41c9e2 · current"), ("npm test auth", "exit 0 · 21 s"), ("tsc --noEmit", "exit 0 · 14 s"), ("File scope", "exit 0 · just auth/redirect.ts"), ("Proves", "The listed tests pass. Not that other callers work.")], ["Open results", "Re-run all"], w=320)
P_FIND = pop("Findings · Code review → Security review", "bug", [("Confirmed", "0 (these block)"), ("Unconfirmed", "1 · Docs · low"), ("Dropped", "0"), ("Latest", "auth/redirect.test.ts:12 · the example uses //evil.com")], ["Open findings", "Run the Finding check"], w=320)
P_PR = pop("PR · after the PR opens", "pr", [("Pull request", "#482 · draft"), ("Branch", "crew/redirect-impl → fix/login"), ("CI", "2 of 2 required checks passed"), ("PR review", "2 lanes · comments link back here")], ["Open the PR", "Copy link"])
G_ART = [gate("brief", "code"), gate("route", "code"), gate("diff", "code", "done", sel=True), gate("checks", "code", "done"), gate("findings", "code", "live"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
add("2. Flow", "flow-artifact-diff", "Flow: click a line to see what it carries",
    "Every line between stages carries an artifact: the brief, the diff, check results, findings or the PR. Clicking the circle on a line opens it. Here the diff from Build to Checks is open, with the commit it is pinned to, who wrote it and where it lives. The same popover pattern is used for all five artifacts, shown together on the next screen.",
    stage(fwin(flow_crumb() + graph(mid_cols, G_ART, M=192, height=322) + key_row() + NOW_MID + scrub(88, [(5, "g"), (14, "g"), (22, "g"), (34, "g"), (44, "g"), (56, "g"), (70, "b"), (82, "b")]),
               extra=f'<div style="position:absolute;left:280px;top:392px;z-index:40">{P_DIFF}</div>')))

add("2. Flow", "flow-artifacts", "Flow: the five artifacts on the lines",
    "What each line carries: the brief, the diff (pinned to a commit), the check results (each with what it proves and what it doesn’t), the findings (typed, with the unconfirmed ones kept apart from the confirmed ones that block) and the PR. Each popover offers the one action that opens the artifact in full.",
    stage(fwin(f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;padding:20px 28px;align-items:start;justify-items:start">{P_BRIEF}{P_DIFF}{P_CHECKS}{P_FIND}{P_PR}'
               f'<div class="fbx" style="width:300px"><h6>Rules for every artifact</h6><p>Pinned to a commit. Stale when the commit moves on, and marked so. Reviewers are given the diff, the purpose and the check results; never the author’s transcript or verdict.</p></div></div>')))

# ---- gates: who decided
def gate_card(icon, title, line, who, cls=""):
    return (f'<div class="fbx {cls}" style="width:340px;gap:8px"><div style="display:flex;gap:8px;align-items:center"><span class="fgt done" style="position:static">{ic(icon)}</span><h6>{title}</h6></div><p style="color:var(--t2)">{line}</p>'
            f'<div class="fkv"><span>Decided by</span><b>{who}</b></div></div>')


gates_body = ('<div style="padding:20px 28px;display:flex;flex-direction:column;gap:16px">'
              '<div style="display:flex;gap:16px;flex-wrap:wrap">'
              + gate_card("cpu", "Checks → Code review: passed", "3 of 3 checks ran on commit a41c9e2 and exited 0.", "Code. No model decided this gate.")
              + gate_card("bug", "Finding check → Build: blocks", "A finding was reproduced with a test that fails (exit 1) on a41c9e2.", "A confirmed finding. Nothing blocks without one.", "red")
              + gate_card("user", "Finding check → Merge queue: you approved", "With Autopilot On (a High risk change) or Off (any change), it waited for you here, and you approved it at 14:32. Under Full nothing waits here.", "You. Under Full, the queue decides by code.")
              + '</div>'
              '<div class="fbx" style="max-width:1040px"><h6>Gate states</h6><div style="display:flex;gap:22px;flex-wrap:wrap;color:var(--t2);padding-top:6px">'
              + "".join(f'<span style="display:inline-flex;align-items:center;gap:8px"><i class="fgt {k}" style="position:static">{ic("cpu")}</i>{t}</span>' for k, t in [("done", "Decided"), ("live", "Deciding now"), ("pend", "Not reached"), ("block", "Blocked: failed check or confirmed finding"), ("need", "Needs you"), ("skip", "Skipped by a repo rule")])
              + '</div></div>'
              '<div class="fbx" style="max-width:1040px"><h6>What a model can and can’t do at a gate</h6><p>A model’s review is shown as a finding. It never passes or fails a gate. A finding blocks after a separate check confirms it: a code repro, or an independent second run. Unconfirmed findings stay visible, marked “unconfirmed”.</p></div></div>')
add("2. Flow", "flow-gates", "Flow: who decided each gate",
    "Every gate says who decided it: code (a check ran), a confirmed finding, or you. The circle under a line shows it with the matching icon, and its outline says the state. Model review is advisory, so there is no “decided by a model” gate.",
    stage(fwin(gates_body)))

# ---- replay
cols_r = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [dim(fnode("Correctness", "Codex · GPT-5.5", "running", "Reviewing")), dim(pend("Performance")), dim(pend("Docs"))], [dim(pend("Security"))], [dim(FIND)], [dim(pend("PR review"))], [dim(YOU_W)]]
cols_r[4] = [fnode("Correctness", "Codex · GPT-5.5", "running", "Reviewing"), dim(fnode("Performance", "OpenCode · DeepSeek V4", "waiting", "Not started", "pend")), dim(fnode("Docs", "OpenCode · DeepSeek V4", "waiting", "Not started", "pend"))]
G_R = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code", "live"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
replay_log = ('<div style="padding:0 20px 6px;font-size:12px;flex:none">'
              + "".join(f'<div style="display:flex;gap:10px;padding:4px 0;border-top:1px solid var(--line)"><span class="num" style="width:42px">{t}</span><span style="color:var(--t1);width:90px">{a}</span><span style="color:var(--t2)">{b}</span></div>' for t, a, b in
                        [("18:12", "Checks", "3 of 3 passed on a41c9e2 · decided by code"), ("18:20", "Code review", "Lane Correctness started on Codex · GPT-5.5 · read-only checkout a41c9e2"), ("18:40", "You are here", "Correctness has read 6 of 9 changed hunks. This is a replay: nothing here can be changed.")]) + '</div>')
replay_banner = (f'<div class="cwbn" style="margin:8px 20px"><span>{ic("clock")}</span><span><b>Replaying 18:40 of 41:06.</b> The graph shows the task as it was then. Nothing here can be changed.</span><span class="acts"><span class="ghost">Back to now</span></span></div>')
add("2. Flow", "flow-replay", "Flow: replaying how the task got here",
    "The scrubber under the graph replays the task. Drag it, or press play, and the graph shows the task as it was at that moment: stages that hadn’t run are dashed, and the log lists what happened around that time. A banner says it is a replay and offers Back to now. Dots on the track are events: green passed, red failed, blue running, amber needs you.",
    stage(fwin(flow_crumb(extra='<span class="fbadge">Replay · 18:40 of 41:06</span>') + graph(cols_r, G_R, M=192, height=322) + replay_log
               + scrub(45, [(5, "g"), (14, "g"), (22, "g"), (34, "g"), (44, "b"), (56, "g"), (70, "b"), (82, "b")], now=False), inbox=4)))


# ---- drawers and a running lane
def drawer(title, head_extra, body, actions, w=360):
    return f'<div class="fdr" style="width:{w}px"><div class="dh"><b>{title}</b>{head_extra}</div><div class="db">{body}</div><div class="da">{actions}</div></div>'


def btn(t, kind="btn", dis=False):
    st = ' style="opacity:.4"' if dis else ""
    return f'<span class="{kind}"{st}>{t}</span>'


def finding(sev, path, claim, state, cls="", state_label=None, hi=False, extra=""):
    lab = {"u": "Unconfirmed", "c": "Confirmed · blocks", "d": "Dropped", "f": "Fixed", "o": "Still open", "rg": "Regressed"}[state]
    return (f'<div class="ffd {cls}"><div class="t"><span class="fsev{" hi" if hi else ""}">{sev}</span><b>{claim}</b><span class="ffs {state}">{state_label or lab}</span></div><span class="pa">{path}</span>{extra}</div>')


DR_RUN = drawer("Security", f'<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">{sp("running", "Reviewing · 1m 40s")}<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge">{ic("eye")}Different engine from the author</span></div>',
                '<div class="fbx"><div class="fkv"><span>Engine</span><b>Codex · GPT-5.5 · lead tier</b><span>Checkout</span><b>Read-only at a41c9e2</b><span>Given</span><b>The diff, the brief’s purpose, the check results</b><span>Not given</span><b>The author’s transcript or verdict</b></div></div>'
                '<div class="fcol"><h5>Findings so far</h5>' + finding("medium", "auth/redirect.ts:42", "next is accepted when it starts with //", "u") +
                '<p style="margin:0;color:var(--t3);font-size:12px">It blocks if the Finding check reproduces it. Until then it is shown, never counted.</p></div>',
                btn("Open the run") + btn("Stop this lane", "ghost"))
run_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR, CR_PERF, CR_DOCS], [dict(SEC, cls="sel")], [FIND], [pend("PR review", "After the PR opens")], [YOU_W]]
add("2. Flow", "flow-running", "Flow: a review that is still running",
    "A review that is still running while you look. The lane is selected and its run opens beside the graph: engine, model and tier, the read-only checkout, what it was given (and that it was never given the author’s transcript), and the findings so far. Findings found while it runs are shown as unconfirmed and do not move the gate. Nothing says “live” for an ACP engine; Codex steers mid-turn, OpenCode would say “next turn”.",
    stage(fwin(flow_crumb() + graph(run_cols, G_MID, M=192, height=322) + NOW_MID, extra=DR_RUN)))

# ---- many lanes
def cl(names, state="passed"):
    return [fnode(n, "", st, None, "", compact=True) for n, st in names]


many_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS],
             cl([("Correctness", "passed"), ("Performance", "passed"), ("Accessibility", "running"), ("Design match", "passed"), ("Licence", "passed"), ("Docs", "passed"), ("Types", "running"), ("Telemetry", "waiting")]),
             cl([("Security", "running"), ("Secrets", "passed"), ("Keys", "passed")]), [FIND], [pend("PR review", "Optional")], [YOU_W]]
G_MANY = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code", "live"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
add("2. Flow", "flow-lanes-many", "Flow: 11 reviewer lanes",
    "There is no cap on lanes. With more than four in a stage the lanes become compact: name and state, one line each; hovering or selecting one shows its engine, model and findings. Here Code review has 8 lanes and Security review has 3. PR review is optional; when a rule requires it, its lanes join Code review as dashed lanes. A stage with more lanes than fit scrolls inside its column, and the count in the header is the real total. A lane that is still waiting for a free engine says so.",
    stage(fwin(flow_crumb(extra=f'<span class="fbadge">11 lanes</span>') + graph(many_cols, G_MANY, M=208, height=350) + key_row()
               + scrub(76, [(5, "g"), (14, "g"), (22, "g"), (34, "g"), (44, "g"), (56, "g"), (66, "b"), (72, "b")]))))

# ---- long fix loop
hist = ('<div class="fhist" style="padding:8px 20px;flex:none"><span style="color:var(--t3)">Rounds</span><span class="rd2">1 to 5 · 4 findings fixed ▸</span><span class="rd2 bad">6 · 1 regressed</span><span class="rd2 cur"><i class="spin" aria-label="Running"></i>7 · running</span>'
        '<span style="margin-left:auto;color:var(--t3)">Click a round to see its graph</span></div>')
LP7 = dict(**{"from": 6}, depth=26, label="<b>Round 7</b> · fix brief from F5 and F6", kind="find")
long_cols = [[BRIEF], [ROUTE], [fnode("Build", "Claude Code · Sonnet 5.5", "running", "Fixing", "", rd="Round 7")], [fnode("Checks", "Waiting · round 7", "waiting", "Waiting", "pend")],
             [dim(fnode("Correctness", "Codex · GPT-5.5", "passed", "1 open", "fail")), dim(fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings"))],
             [dim(fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "1 regressed", "fail"))], [dim(fnode("Finding check", "Code repro", "failed", "2 confirmed", "fail"))], [pend("PR review")], [YOU_W]]
ledger_rows = "".join(f'<div class="r" style="grid-template-columns:48px minmax(0,1fr) 190px 150px 110px;min-height:28px;padding:3px 0"><span class="num">{i}</span><b style="font-weight:400">{c}</b><span class="pa" style="font-family:var(--mono);font-size:11px;color:var(--t3)">{pth}</span><span>{r}</span><span class="ffs {k}">{lab}</span></div>' for i, c, pth, r, k, lab in [
    ("F1–F4", "4 earlier findings, each confirmed and sent back once", "auth/redirect.ts and 1 more", "found r1–r4 · fixed r2–r5", "f", "Fixed"),
    ("F5", "next survives a failed login", "auth/login.ts:71", "found r5 · open in r6, r7", "o", "Still open"),
    ("F6", "F1 returned after the refactor", "auth/redirect.ts:42", "fixed r2 · back in r6", "rg", "Regressed")])
ledger = (f'<div class="fta" style="padding:0 20px"><div class="r h" style="grid-template-columns:48px minmax(0,1fr) 190px 150px 110px;min-height:24px"><span>Id</span><span>Finding</span><span>Where</span><span>History</span><span>Now</span></div>{ledger_rows}</div>')
add("2. Flow", "flow-long-loop", "Flow: a long fix loop (round 7)",
    "A long loop stays readable: earlier rounds collapse into one chip, the round before the current one is kept apart, and the graph shows only the current round. The table lists every finding across the rounds with its history: fixed, still open or regressed. Only confirmed findings sent the task back; the loop guard limits how often a worker retries after a failed check, never how many reviews run.",
    stage(fwin(flow_crumb(extra='<span class="fbadge">Round 7</span>') + hist + graph(long_cols, G_MID[:5] + [gate("findings", "finding", "pend"), gate("findings", "finding", "block"), gate("pr", "you", "pend")], loops=[LP7], M=156, height=262) + ledger)))


# ---- skipped by repo rules
skip_cols = [[BRIEF], [ROUTE], [BUILD], [fnode("Checks", "2 of 2 · code", "passed", "Passed")], [fnode("Docs", "OpenCode · DeepSeek V4", "passed", "No findings"), fnode("Licence", "OpenCode · DeepSeek V4", "passed", "No findings")],
             [fnode("Security", "skipped: docs only", "skipped", "Skipped", "skip")], [fnode("Finding check", "No findings", "skipped", "Skipped", "skip")], [fnode("PR review", "Optional · not required", "skipped", "Optional", "skip")], [fnode("You", "approve + merge", "needs", "Needs you")]]
G_SKIP = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code", "done"), gate("findings", "code", "skip"), gate("findings", "code", "skip"), gate("pr", "you", "need")]
skip_tbl = ('<div class="fta" style="padding:0 20px;margin-top:8px"><div class="r h" style="grid-template-columns:130px minmax(0,1fr) 230px 120px;min-height:24px"><span>Skipped stage</span><span>Why</span><span>Rule</span><span></span></div>'
            + "".join(f'<div class="r" style="grid-template-columns:130px minmax(0,1fr) 230px 120px;min-height:34px"><b>{a}</b><span>{b}</span><span class="num">{c}</span>{btn("Run it anyway", "ghost")}</div>' for a, b, c in [
                ("Security review", "skipped: docs only (no auth, key, network or dependency files changed)", "built in · for docs-only diffs"),
                ("Finding check", "Nothing to check: no review reported a finding", "built in"),
                ("PR review", "Optional by default; no rule in .orbyn/crew.json requires it here", "built in · optional")]) + '</div>')
add("2. Flow", "flow-skipped", "Flow: stages skipped by repo rules",
    "A stage a repo rule skips is drawn dotted, says “Skipped”, and the table under the graph says why and which rule did it. “Run it anyway” adds the stage on this task. Nothing is hidden: the ten stages are always there, so a skipped review never looks like a missing one. This is a docs-only change, so the Security review is skipped automatically (“skipped: docs only”, the automatic skip for Security), the Finding check has nothing to check and PR review is optional (a lane in Code review when a rule requires it), so the change goes on to the merge queue and you review it after the merge. “Run it anyway” stays on every skipped stage: a rule in .orbyn/crew.json can require stages or forbid skipping them, but can never forbid more verification.",
    stage(fwin(flow_crumb("Update the login docs") + graph(skip_cols, G_SKIP, M=150, height=270) + skip_tbl, task_sub="Task: Update the login docs")))

# ---- reviewer engine offline / not signed in
off_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR, fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings"), dict(CR_DOCS, state="passed", label="No findings")],
            [fnode("Security", "Codex · Not signed in", "needs", "Needs you", "needs")], [fnode("Finding check", "Code repro", "waiting", "Waiting", "pend")], [pend("PR review")], [YOU_W]]
G_OFF = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code", "need"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"), gate("pr", "you", "pend")]
DR_OFF = drawer("Security can’t start on a different engine", f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("needs", "Needs you")}<span class="fbadge sep">{ic("shield")}Lead tier required</span></div>',
                '<div class="fbx amber"><h6>Codex isn’t signed in, and no engine besides Claude Code is signed in at the lead tier</h6><p>Security needs a different engine at the lead tier, and none is available. Nothing started, and Crew never falls back to the author’s engine without asking you.</p></div>'
                '<div class="fcol"><h5>Your options</h5>'
                f'<div class="fbx"><h6>Run on Claude Code once</h6><p>Its own separate run, labelled “Same engine as author” on the lane and in the PR proof.</p></div>'
                f'<div class="fbx"><h6>Sign in to another engine</h6><p>Codex or OpenCode. The lane starts once you are signed in.</p></div>'
                f'<div class="fbx"><h6>Wait</h6><p>The task stays here. Stages before this one keep their results.</p></div></div>'
                '',
                btn("Run on Claude Code once", "ghost") + btn("Sign in to another engine") + btn("Wait", "ghost"))
add("2. Flow", "flow-offline", "Flow: the reviewer’s engine is offline or not signed in",
    "A reviewer engine that can’t run is a Needs you, in amber, on that lane only; the rest of the graph keeps going. The lane never falls back to the author’s engine by itself. Its run says why and asks you first, with three choices: run on the same engine once (the lane then carries a “Same engine as author” badge, also in the PR proof), sign in to another engine, or wait. Settings can allow a same-engine review by default, never silently. The same drawer works for an offline engine, with “Retry” beside “Sign in”.",
    stage(fwin(flow_crumb() + graph(off_cols, G_OFF, M=192, height=322) + key_row(), extra=DR_OFF)))

# ---- PR review (after the PR opens)
pr_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [fnode("Correctness", "Codex · GPT-5.5", "passed", "No findings"), fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings")],
           [fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "No findings")], [fnode("Finding check", "Code repro", "passed", "Nothing")],
           [fnode("Correctness", "Codex · GPT-5.5", "running", "On PR #482", "pr"), fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "2 comments", "pr")], [fnode("You", "approve + merge", "waiting", "Waiting", "pend")]]
G_PR = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code"), gate("findings", "finding"), gate("pr", "code", "live"), gate("pr", "you", "pend")]
LPPR = dict(**{"from": 7}, depth=34, label="<b>PR findings</b> → back to Build when confirmed", kind="pr")
add("2. Flow", "flow-pr-review", "Flow: PR review after the PR opens",
    "After the PR opens, the same lanes can review it on GitHub or the forge. PR review is optional by default and required when a rule says so; in this repo a rule in .orbyn/crew.json requires it, so its lanes sit in the Code review column. They are dashed because they run on the PR, not on the local checkout; their comments link back to this task, and a PR finding goes back to Build by the dashed line only after it is confirmed. Bots and agents never merge in the skills library: there, merging stays a person’s.",
    stage(fwin(flow_crumb(extra='<span class="fbadge">PR #482</span>') + graph(pr_cols, G_PR, loops=[LPPR], M=170, height=300, labels=[f'<span class="flab" style="left:{PITCH * 4 + W // 2}px;top:62px">Dashed lanes: on PR #482</span>']) + key_row() + scrub(94, [(5, "g"), (14, "g"), (22, "g"), (34, "g"), (46, "g"), (60, "g"), (72, "g"), (84, "g"), (92, "b")]))))


# ---- You: reviewing what reached main (Full Autopilot is the default). On and Off keep a "waiting for you before the merge" state.
def done10(you, mq=None, mn=None, lanes=None):
    return [[BRIEF], [ROUTE], [BUILD], [CHECKS], lanes or [fnode("Correctness", "Codex · GPT-5.5", "passed", "No findings"), fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings")],
            [fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "No findings")], [fnode("Finding check", "No findings", "passed", "Clear")],
            [mq or fnode("Merge queue", "Re-checks · combined", "passed", "Merged")], [mn or fnode("Main", "Watched", "passed", "Healthy")], [you]]


def G10(gate6=None, gate7=None, gate8=None):
    return [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code"), gate("findings", "finding"),
            gate6 or gate("findings", "finding"), gate7 or gate("merge", "code"), gate8 or gate("review", "you", "pend")]


req = lambda items: '<div style="display:grid;grid-template-columns:1fr 1fr;gap:0 18px">' + "".join(f'<div style="display:flex;gap:8px;align-items:center;padding:3px 0;border-top:1px solid var(--line)"><span style="color:{"var(--t1)" if ok == "ok" else "var(--t3)"}">{ic("ok") if ok == "ok" else ic("clock")}</span><b style="font-weight:500;color:var(--t1)">{a}</b><span style="color:var(--t3);margin-left:auto">{b}</span></div>' for a, b, ok in items) + '</div>'
REQ_OK = req([("Checks", "3 of 3 · commit a41c9e2", "ok"), ("Code review", "2 lanes · 0 confirmed", "ok"), ("Security review", "1 lane · 0 confirmed", "ok"), ("Finding check", "nothing to check", "ok"), ("CI on the PR", "2 of 2 required", "ok"), ("Merge queue", "re-checked combined", "ok")])


def yousheet(title, pill, left, right, acts):
    return f'<div class="fyou"><div class="col"><h4>{title}{pill}</h4>{left}</div><div class="col">{right}</div><div class="acts3">{acts}</div></div>'


REQ_BLK = req([("Checks", "3 of 3 · commit a41c9e2", "ok"), ("Code review", "Performance still reviewing", "no"), ("Security review", "running · 1m 40s", "no"), ("Finding check", "waiting", "no"), ("Merge queue", "not started", "no")])
YS_READY = yousheet("You: review what reached main", sp("needs", "Review by Sun 8 Nov, 14:32").replace("st warn", "st neutral"),
                    f'<div class="fbx"><h6>Merged by Crew at 14:32 on Sat 7 Nov 2026 · Medium risk</h6><div style="font-size:12px">{REQ_OK}</div></div>',
                    '<div class="fbx"><h6>Not verified</h6><p>Other callers of redirect() outside auth/. No check covers them. Model review is advisory and was not counted.</p></div>'
                    '<div class="fbx"><p>Nothing here waits on you. The merge already happened; your review can still turn it into a fix brief or a revert.</p></div>',
                    btn("Looks good") + btn("Comment", "ghost") + btn("Revert", "ghost"))
YS_RULE = yousheet("Merged under a standing rule", sp("passed", "Merged") + '<span class="fbadge">Rule: docs-direct</span>',
                   '<div class="fbx"><h6>Merged by Crew at 14:32 on Sat 7 Nov 2026</h6><p>This repo gives standing merge authority to changes to documentation alone when every required stage is green. With Autopilot On or Off this is how a change merges without waiting for you; with Full, every change that passes merges.</p></div>',
                   '<div class="fbx"><div class="fkv"><span>Rule</span><b>docs-direct</b><span>Set by</span><b>Anh, in .orbyn/crew.json</b><span>Required stages</span><b>Checks, Code review</b></div></div>'
                   '<div class="fbx"><h6>Where this does not apply</h6><p>Bots and agents never merge in the skills library; no rule can change that, so there it always waits for a person.</p></div>',
                   btn("Open the PR") + btn("Edit the rule", "ghost") + btn("Turn the rule off", "ghost"))
YS_BLK = yousheet("Nothing to review yet", sp("blocked", "Not merged"), f'<div class="fbx"><h6>4 of 5 stages before the merge are not green yet</h6><div style="font-size:12px">{REQ_BLK}</div></div>',
                  '<div class="fbx"><p>The merge queue starts when they are green, and the change reaches your Review queue after it merges. You can still read the diff, add a reviewer or send the task back.</p></div>',
                  btn("Add reviewer", "ghost") + btn("Send back to Build", "ghost"))
YS_ON = yousheet("High risk: waiting for you before the merge", sp("needs", "Needs you"),
                 '<div class="fbx amber"><h6>Autopilot is On for this repo</h6><p>Medium and Low risk changes merge by themselves. High risk waits for you here, and nothing else is blocked.</p></div>'
                 '<div class="fbx"><h6>Why High</h6><div class="fkv"><span>Paths</span><b>auth/login.ts, keys/rotate.ts</b><span>Size</span><b>2 files · +64 −12 · coverage 71%</b></div></div>',
                 f'<div class="fbx"><h6>Every stage before the merge is green</h6><div style="font-size:12px">{REQ_OK.replace("re-checked combined", "waits for you")}</div><p style="margin-top:4px">Not verified: key rotation under load.</p></div>',
                 btn("Approve and merge") + btn("Send back to Build", "ghost") + btn("Switch this repo to Full", "ghost"))
YS_OFF = yousheet("Every change waits for you before the merge", sp("needs", "Needs you"),
                  '<div class="fbx amber"><h6>Autopilot is Off for this repo</h6><p>Crew proves the work, but nothing merges until you approve it, and agents’ requests come to you, as they did before Autopilot.</p></div>'
                  '<div class="fbx"><h6>Risk · Low</h6><p>A documentation change. Shown so you can review quickly; it does not change what waits.</p></div>',
                  f'<div class="fbx"><h6>Every stage before the merge is green</h6><div style="font-size:12px">{REQ_OK.replace("re-checked combined", "waits for you")}</div></div>',
                  btn("Approve and merge") + btn("Approve, don’t merge", "ghost") + btn("Send back to Build", "ghost"))

add("2. Flow", "flow-you-ready", "Flow: you, after the merge (Full, the default)",
    "Full Autopilot is the default. The stages before the merge are Checks, Code review, Security review and the Finding check (and CI when the repo has it); then the merge queue re-checks the combined state, the change reaches main, which is watched, and you review what reached main. Nothing waits on you before the merge, so the You node is neutral, not amber, and says “In your queue”. The panel lists what the change was checked by, a “Not verified” note, and the three actions of the Review queue: Looks good, Comment (it becomes a fix brief) and Revert (the crew opens and verifies the revert). High risk changes also merge here and go to the top of the Review queue.",
    stage(fwin(flow_crumb() + graph(done10(fnode("You", "Review · after merge", "waiting", "In your queue", "")), G10(), M=146, height=226) + YS_READY)))

rule_cols = done10(fnode("You", "Review · after merge", "waiting", "In your queue", ""), lanes=[fnode("Docs", "OpenCode · DeepSeek V4", "passed", "No findings")])
add("2. Flow", "flow-you-rule", "Flow: merged under a standing rule",
    "When the repo gives standing merge authority (in .orbyn/crew.json), the merge says so: “Merged under rule docs-direct”, with the rule’s name, who set it and which stages it needed. It matters with Autopilot On or Off; with Full everything that passes merges. The person can open the rule, edit it or turn it off. It never shows as if you approved by hand.",
    stage(fwin(flow_crumb("Update the login docs") + graph(rule_cols, G10(gate7=gate("merge", "code"), gate8=gate("review", "you", "pend")), M=146, height=236) + YS_RULE, task_sub="Task: Update the login docs")))

add("2. Flow", "flow-you-blocked", "Flow: you, before the stages are green",
    "Before the stages ahead of the merge are green, the last stage says so: there is nothing to review yet because nothing has merged. The merge queue and Main are drawn dashed. The panel lists what each stage is waiting for and keeps the other actions: read the diff, add a reviewer, send the task back.",
    stage(fwin(flow_crumb() + graph([[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR, CR_PERF], [SEC], [FIND], [pend("Merge queue", "Re-checks · combined")], [pend("Main", "Watched")], [fnode("You", "Review · after merge", "waiting", "Nothing yet", "pend")]], G10(gate6=gate("findings", "finding", "pend"), gate7=gate("merge", "code", "pend"), gate8=gate("review", "you", "pend")), M=146, height=236) + YS_BLK)))

on_cols = done10(fnode("You", "Approve · and merge", "needs", "Needs you", "needs"), mq=pend("Merge queue", "Waits for you"), mn=pend("Main", "Watched"))
on_lab = [f'<span class="flab a" style="left:{PITCH * 6 + W + GAP // 2}px;top:56px">Waits for you before the merge</span>']
add("2. Flow", "flow-you-waiting-on", "Flow: waiting for you before the merge (Autopilot On)",
    "With Autopilot On, Medium and Low risk changes merge by themselves, and a High risk change waits for you before the merge queue. The gate between the Finding check and the merge queue is decided by you, in amber, with the risk reasons in the panel. Nothing else is blocked: other tasks keep going. This is the only mode in which a change waits for you before merging, other than Off. Switching the repo to Full is one button.",
    stage(fwin(flow_crumb("Rotate the signing key") + graph(on_cols, G10(gate6=gate("findings", "you", "need"), gate7=gate("merge", "code", "pend"), gate8=gate("review", "you", "pend")), M=134, height=216, labels=on_lab) + YS_ON, task_sub="Task: Rotate the signing key")))

add("2. Flow", "flow-you-off", "Flow: every merge waits for you (Autopilot Off)",
    "With Autopilot Off, Crew proves the work and then stops: every change waits for you before the merge queue, whatever its risk, and you approve and merge. Agents’ requests come to you too, ranked in Needs you, and the hard limits still apply. The risk tier is shown, to help you review, but does not change what waits.",
    stage(fwin(flow_crumb("Update the login docs") + graph(on_cols, G10(gate6=gate("findings", "you", "need"), gate7=gate("merge", "code", "pend"), gate8=gate("review", "you", "pend")), M=134, height=216, labels=on_lab) + YS_OFF, task_sub="Task: Update the login docs")))

# ---- narrow: stage list in a 320 panel and a 640 window
def srow(icon, name, state, label=None, lanes=(), open_=False, amber=False):
    h = f'<div class="row{" amber" if amber else ""}">{ic("down") if open_ else ic("right")}{ic(icon)}<b>{name}</b><span class="n">{sp(state, label)}</span></div>'
    if lanes:
        h += '<div class="sub">' + "".join(f'<div class="it"><span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{a}</span><span class="n">{b}</span></div>' for a, b in lanes) + '</div>'
    return h


def stage_list(compact=False):
    return (f'<div class="fsm{" c" if compact else ""}">'
            + srow("brief", "Brief", "passed", "Written") + srow("gate", "Route", "passed", "Routed") + srow("wrench", "Build", "passed", "Done") + srow("check2", "Checks", "passed", "3 of 3")
            + srow("eye", "Code review", "running", "2 of 3", [("Correctness · Codex", "No findings"), ("Performance · OpenCode", "Reviewing"), ("Docs · OpenCode", "1 unconfirmed")], True)
            + srow("shield", "Security review", "running", "Reviewing")
            + srow("scan", "Finding check", "waiting", "Waiting") + srow("branch", "Merge queue", "waiting", "Waiting") + srow("git", "Main", "waiting", "Watched") + srow("user", "You", "waiting", "After the merge")
            + '</div>')


STATE["waiting"] = ("neutral", "Waiting", False, None)
narrow_head = '<div style="padding:8px 14px;display:flex;gap:8px;align-items:center;flex:none"><b style="font-weight:500;color:var(--t1)">Use next in the auth redirect</b><span class="fbadge">Round 1</span><span class="end" style="margin-left:auto"><span class="ghost" style="height:24px;padding:0 9px">Replay</span></span></div>'
add("2. Flow", "flow-narrow-panel", "Flow in a 320 px panel",
    "In a panel the graph becomes a list of stages, top to bottom, in the same order. A stage with lanes opens to list them, one line each. Gates are written in words in the lane’s own view, and the loop back to Build shows as a “Round 2” badge on the task. The panel keeps the Flow tab beside Map, Board, Lanes, Inbox and Report.",
    stage(thread_win(panel_crew(narrow_head + stage_list(True), width=320, active="Flow"))))
add("2. Flow", "flow-narrow-window", "Flow in a narrow window (640 px)",
    "Below 640 px the Crew page shows the same stage list full width, with the sidebar behind the toggle. The task picker, Add reviewer and Replay stay one tap away in the header.",
    stage(window(f'<div class="cwpg"><div class="ph">{ph_h3(dot=True)}<span class="sub">Login redirect crew · 5 runs</span></div>'
                 f'<div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span class="on">Flow</span><span>Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>{narrow_head}{stage_list(True)}</div>', collapsed=True, style="width:640px")))


# ================================================================ Reviewer lanes and findings
def tick(t, ok=True, note=""):
    n = f'<span style="color:var(--t3);margin-left:auto">{note}</span>' if note else ""
    return (f'<div class="fnogo{"" if ok else " n"}">{ic("ok") if ok else ic("x")}<span><b style="font-weight:500;color:var(--t1)">{t}</b></span>{n}</div>')


def lane_page(body, crumb_last, state_html, badges, acts, sub="Task: Use next in the auth redirect", extra=""):
    crumb = (f'<div class="flcr"><span style="color:var(--t3)">All tasks</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>{crumb_last}</b>'
             f'<span class="end">{acts}</span></div>')
    head = f'<div style="padding:12px 20px 0;flex:none"><div class="frh"><b>{crumb_last}</b>{state_html}{badges}</div></div>'
    return fwin(crumb + head + body, task_sub=sub, extra=extra)


B_DIFF = lambda: f'<span class="fbadge">{ic("eye")}Different engine from the author</span>'
lane_given = ('<div class="fcol"><h5>What this lane was given</h5>' + tick("The diff", True, "2 files · +18 −4") + tick("The brief’s purpose", True, "Use next when it points inside the app") + tick("The check results", True, "3 of 3 · a41c9e2")
              + '<h5 style="margin-top:6px">What it was never given</h5>' + tick("The author’s transcript", False, "Claude Code’s thread") + tick("The author’s verdict", False, "“I think this is fine”")
              + tick("Write access: it reads and reports, never edits, posts or merges", False) + '</div>')
lane_find = ('<div class="fcol"><h5>Findings · typed: severity, path:line, claim, evidence, repro</h5>'
             + finding("high", "auth/redirect.ts:42", "A next value starting with // redirects off the site", "c", "blk", hi=True, extra='<span style="color:var(--t3);font-size:11.5px">Confirmed by a code repro: exit 1 on a41c9e2</span>')
             + finding("low", "auth/redirect.test.ts:12", "The test example uses a real-looking domain", "u")
             + finding("info", "docs/login.md:9", "Mentions returnTo, which was removed", "d", "dim")
             + '<p style="margin:0;color:var(--t3);font-size:12px">The confirmed finding blocks the gate. The unconfirmed one is shown, not counted. The dropped one was ruled out by the Finding check.</p></div>')
add("3. Reviewer lanes and findings", "lane-anatomy", "A reviewer lane",
    "A reviewer lane is its own run, opened from the graph. The header says which engine, model and tier ran it and shows the “Different engine from the author” badge when that holds. The checkout is read-only at one commit. Left: what it was given (the diff, the brief’s purpose, the check results) and what it never was given (the author’s transcript or verdict, any write access). Right: its typed findings with their states. Nothing here claims “live” for an ACP engine.",
    stage(lane_page(f'<div class="fsplit" style="grid-template-columns:minmax(0,1fr) minmax(0,1.15fr)">{lane_given}{lane_find}</div>', "Correctness",
                    sp("passed", "Done · 1 confirmed"), '<span class="fbadge">Codex · GPT-5.5 · Medium</span><span class="fbadge">Standard tier</span>' + B_DIFF() + f'<span class="fbadge sep">{ic("lock")}Read-only checkout a41c9e2</span>',
                    '<span class="ghost" style="height:26px">Open the run thread</span><span class="ghost" style="height:26px">Re-run this lane</span>')))

# security lane: its own run, never inside the author's engine
sec_cmp = ('<div style="display:grid;grid-template-columns:minmax(0,1fr) 46px minmax(0,1fr);gap:0;align-items:stretch">'
           '<div class="fbx"><h6>Author’s run</h6><div class="fkv"><span>Engine</span><b>Claude Code · Sonnet 5.5</b><span>Thread</span><b>Use next in the auth redirect</b><span>Branch</span><b>crew/redirect-impl</b></div></div>'
           f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:var(--t3);font-size:11px;text-align:center"><span style="width:2px;flex:1;background:var(--t3)"></span>{ic("lock")}<span style="width:2px;flex:1;background:var(--t3)"></span></div>'
           '<div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Security review run</h6><div class="fkv"><span>Engine</span><b>Codex · GPT-5.5 · lead tier</b><span>Thread</span><b>Security review: auth redirect</b><span>Checkout</span><b>Read-only at a41c9e2</b></div></div></div>'
           '<p style="margin:8px 0 0;color:var(--t3);font-size:12px;text-align:center">No shared transcript, no shared session: the Security review never ran inside Claude Code.</p>')
sec_route = ('<div class="fcol"><h5>Why Codex (route card)</h5><div class="fbx"><div class="fkv"><span>Required</span><b>Lead tier (security route)</b><span>Preferred</span><b>A different vendor from the author</b><span>Chosen</span><b>Codex · GPT-5.5</b></div></div>'
             '<div class="fbx"><h6>Rejected</h6><p>Claude Code · Opus 5.5: same vendor as the author. OpenCode · DeepSeek V4: not lead tier. Cursor: not signed in.</p></div>'
             f'<div class="fbx"><h6>You can change</h6><p>The engine (any different, signed-in one), or run a second Security lane on another engine.</p></div></div>')
sec_find = ('<div class="fcol"><h5>Findings</h5>' + finding("high", "auth/redirect.ts:42", "next starting with // redirects to an external site", "c", "blk", hi=True)
            + '<div class="ffd"><span class="pa">Repro</span><span style="font-family:var(--mono);font-size:11.5px;color:var(--t1)">curl -i "/login?next=//evil.com" → Location: //evil.com</span><span style="color:var(--t3);font-size:11.5px">Run by the Finding check on a41c9e2 · exit 1 · 0.8 s</span></div>'
            '<p style="margin:0;color:var(--t3);font-size:12px">The confirmed finding goes back to Build as a fix brief. Security and the Finding check run at the lead tier, never a cheaper one.</p></div>')
add("3. Reviewer lanes and findings", "lane-security", "The Security lane: its own run, never inside the author’s engine",
    "The Security review is always drawn as its own run with its own engine badge: it is a separate thread on a different engine, at the lead tier, with a read-only checkout, and nothing it does appears in the author’s thread. The comparison makes that explicit; the route card says why this engine and what the person can change. It can never be mistaken for something that happened inside Claude or Codex.",
    stage(lane_page(f'<div class="fsplit" style="grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)"><div class="fcol">{sec_cmp}{sec_find}</div>{sec_route}</div>', "Security",
                    sp("passed", "Done · 1 confirmed"), f'<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge">Codex · GPT-5.5 · lead tier</span>' + B_DIFF() + f'<span class="fbadge sep">{ic("lock")}Read-only checkout a41c9e2</span>',
                    '<span class="ghost" style="height:26px">Open the run thread</span><span class="ghost" style="height:26px">Open the route card</span>')))

# finding states
FS = [("u", "Unconfirmed", "Reported by a lane. Shown, not counted.", "No", "A reviewer reports it"), ("c", "Confirmed · blocks", "A separate check reproduced it (code repro or an independent second run).", "Yes", "The Finding check confirms it"),
      ("d", "Dropped", "The check ruled it out. Kept in the list, struck through.", "No", "The Finding check cannot reproduce it"), ("f", "Fixed", "A later round no longer shows it.", "No", "The next round clears it"),
      ("o", "Still open", "A confirmed finding that the next round still shows.", "Yes", "The fix did not work"), ("rg", "Regressed", "A fixed finding that came back.", "Yes", "A later change broke the fix")]
fs_rows = "".join(f'<div class="r" style="grid-template-columns:170px minmax(0,1fr) 70px 250px;min-height:40px"><span class="ffs {k}">{n}</span><span>{d}</span><b>{bl}</b><span style="color:var(--t3)">{how}</span></div>' for k, n, d, bl, how in FS)
fs_flow = ('<div class="fhist" style="padding:6px 0 12px"><span class="ffs u">Unconfirmed</span><span>→</span><span class="ffs c">Confirmed · blocks</span><span>→ fix brief → next round →</span><span class="ffs f">Fixed</span><span>or</span><span class="ffs o">Still open</span><span>or later</span><span class="ffs rg">Regressed</span><span style="margin-left:16px">Unconfirmed → </span><span class="ffs d">Dropped</span></div>')
add("3. Reviewer lanes and findings", "lane-finding-states", "Finding states",
    "A finding has one of six states. Only confirmed findings block, and so do the still-open and regressed ones, which were confirmed earlier. Unconfirmed findings are visible but never count; dropped ones stay in the list, struck through, so nothing a reviewer said disappears. Model review is advisory: it produces findings and never a pass or fail.",
    stage(fwin(f'<div style="padding:16px 20px 0;flex:none">{fs_flow}</div><div class="fta" style="padding:0 20px"><div class="r h" style="grid-template-columns:170px minmax(0,1fr) 70px 250px;min-height:24px"><span>State</span><span>Meaning</span><span>Blocks</span><span>How it gets there</span></div>{fs_rows}</div>'
               '<div style="padding:14px 20px"><div class="fbx" style="max-width:760px"><h6>Model review stays advisory</h6><p>An engine’s review is shown as findings. It never decides a gate. If every check passes and a reviewer has just unconfirmed findings, the stage passes and the findings stay visible, so you can still read them before you approve.</p></div></div>')))

# one finding in full
f_full = ('<div class="fsplit" style="grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)"><div class="fcol">'
          '<div class="fbx red"><div style="display:flex;gap:8px;align-items:center"><span class="fsev hi">high</span><h6>A next value starting with // redirects off the site</h6></div><span class="pa" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">auth/redirect.ts:42</span></div>'
          '<div class="fbx"><h6>Evidence</h6><div style="font-family:var(--mono);font-size:11.5px;color:var(--t1);line-height:1.5;white-space:pre-wrap">42  if (next.startsWith("/")) return next;\n    // "//evil.com" starts with "/" and is read as another site</div></div>'
          '<div class="fbx"><h6>Repro</h6><div style="font-family:var(--mono);font-size:11.5px;color:var(--t1)">npm test auth -- -t "redirect off site"</div><p>Fails on a41c9e2: expected “/” but got “//evil.com”.</p></div></div>'
          '<div class="fcol"><div class="fbx"><div class="fkv"><span>Found by</span><b>Correctness · Codex · GPT-5.5</b><span>Confirmed by</span><b>A code repro (Finding check), exit 1, 0.8 s</b><span>Commit</span><b>a41c9e2 · current</b><span>Status</span><b>Confirmed · blocks the gate</b></div></div>'
          '<div class="fbx"><h6>What happens next</h6><p>It is sent to Build as a fix brief with this evidence and repro. Checks and the same reviewers run again, and this finding then shows as fixed or still open.</p></div>'
          f'<div style="display:flex;gap:8px">{btn("Open the repro log", "ghost")}{btn("Mark as not a problem", "ghost")}</div>'
          '<p style="margin:0;color:var(--t3);font-size:12px">“Mark as not a problem” is yours to use; it drops the finding and records that you did.</p></div></div>')
add("3. Reviewer lanes and findings", "lane-finding", "One finding, in full",
    "A finding is typed: severity, path and line, claim, evidence and a repro. This one is confirmed, because the Finding check reproduced it with code, so it blocks. The page says who found it, what confirmed it, on which commit, and what happens next. A person can open the repro log or rule the finding out, and the choice is recorded with their name.",
    stage(lane_page(f_full, "Finding F1", sp("failed", "Confirmed · blocks"), f'<span class="fbadge">Found in round 1</span>', '<span class="ghost" style="height:26px">Back to the lane</span>')))


# add reviewer
def opt(t, sub="", on=False, off=False):
    return (f'<div style="display:flex;gap:8px;align-items:flex-start;padding:6px 9px;border-radius:8px;{"background:var(--sel);color:var(--t1)" if on else ("color:var(--t3)" if off else "color:var(--t2)")}">'
            f'<span style="width:14px;flex:none;margin-top:2px">{ic("ok") if on else ""}</span><div style="min-width:0"><b style="font-weight:500;color:{"var(--t3)" if off else "var(--t1)"}">{t}</b>'
            f'{"<small style=display:block;color:var(--t3);font-size:11.5px;line-height:1.35>" + sub + "</small>" if sub else ""}</div></div>')


add_dlg = ('<div class="cwdlg" style="width:660px"><h4>Add a reviewer</h4><p>A lane is its own run on a read-only checkout, and it gets the diff, the brief’s purpose and the check results, never the author’s transcript. Add as many as you like, now or after a pass.</p>'
           '<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px 18px">'
           '<div style="display:flex;flex-direction:column;gap:2px"><span style="color:var(--t3);font-size:11.5px;padding:0 9px">What to review</span>'
           + opt("Correctness") + opt("Security", "Lead tier, always its own run") + opt("Performance") + opt("Accessibility", "Keyboard, focus, contrast, labels", True) + opt("Design match", "Against the frames in orbyn-designs") + opt("Licence and attribution") + opt("Docs and copy") + opt("Custom…", "Name it and say what to look for") + '</div>'
           '<div style="display:flex;flex-direction:column;gap:2px"><span style="color:var(--t3);font-size:11.5px;padding:0 9px">Engine' + preview() + '</span>'
           + opt("Auto · a different engine from the author", "Picks Codex here, and says why on the route card", True) + opt("Codex · GPT-5.5") + opt("OpenCode · DeepSeek V4") + opt("Claude Code · Sonnet 5.5", "Same engine as the author: no “Different engine” badge")
           + '<span style="color:var(--t3);font-size:11.5px;padding:8px 9px 0">Tier</span>' + opt("Standard", "", True) + opt("Lead", "Required for Security and the Finding check") +
           '<span style="color:var(--t3);font-size:11.5px;padding:8px 9px 0">When</span>' + opt("Now", "Also after the stage passed: it re-opens", True) + opt("On the next round") + '</div></div>'
           '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Add reviewer</span></div></div>')
add("3. Reviewer lanes and findings", "lane-add", "Add a reviewer",
    "A reviewer lane can be added at any point, including after a pass. The dialog asks what to review (the kinds from the plan, or a custom one you name), which engine (Auto picks a different one from the author, in Preview, and says why on the route card; a manual choice that is the author’s own engine says it loses the badge), the tier, and when. There is no limit on lanes.",
    stage(fwin(flow_crumb() + graph(mid_cols, G_MID, M=192, height=322) + key_row(), extra=f'<div style="position:absolute;inset:0;background:rgba(0,0,0,.18);z-index:30;display:flex;align-items:center;justify-content:center"><div>{add_dlg}</div></div>')))

# after a pass
pass_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [fnode("Correctness", "Codex · GPT-5.5", "passed", "No findings"), fnode("Performance", "OpenCode · DeepSeek V4", "passed", "No findings"),
             fnode("Accessibility", "Codex · GPT-5.5", "running", "Reviewing", "sel", rd="Added by you")], [fnode("Security", "Codex · GPT-5.5 · Lead", "passed", "No findings")], [fnode("Finding check", "Code repro", "passed", "Nothing")],
             [fnode("PR review", "Waiting for Code review", "waiting", "Waiting", "pend")], [fnode("You", "approve + merge", "waiting", "Waiting", "pend")]]
G_PASS = [gate("brief", "code"), gate("route", "code"), gate("diff", "code"), gate("checks", "code"), gate("findings", "code", "live"), gate("findings", "finding", "done"), gate("pr", "code", "pend"), gate("pr", "you", "pend")]
add("3. Reviewer lanes and findings", "lane-after-pass", "Adding a reviewer after a pass",
    "Adding a lane after Code review passed re-opens that stage: the new lane runs, the gate after it goes back to “deciding”, and the last stage is waiting again, with a note saying why. The earlier lanes keep their results. This is how a person asks for another opinion after seeing a pass, without starting a new task.",
    stage(fwin(flow_crumb() + f'<div class="cwbn" style="margin:8px 20px 0"><span>{ic("plus")}</span><span><b>You added Accessibility after Code review passed.</b> Code review is open again, and “You” is waiting for it.</span><span class="acts"><span class="ghost">Cancel this lane</span></span></div>'
               + graph(pass_cols, G_PASS, M=192, height=322) + key_row())))

# rules (the repo's .orbyn/crew.json)
RULES_PATH = ".orbyn/crew.json"
RULES_JSON = ('{\n  "version": 0,\n  "required": ["checks", "code_review", "security", "finding_check", "ci"],\n  "lanes": [\n'
              '    { "name": "security", "when": { "paths": ["**/auth/**", "**/keys/**"], "deps_changed": true }, "locked": true },\n'
              '    { "name": "accessibility", "when": { "paths": ["web/**"] } }\n  ],\n'
              '  "checks": [\n    { "name": "core tests", "run": "cargo test -p orbyn-core", "when": { "paths": ["crates/**"] } }\n  ]\n}')
rl = lambda name, when, what, kind, st, lock="": (f'<div class="r" style="grid-template-columns:140px minmax(0,1fr) 150px 120px 110px;min-height:40px" title="Rule “{name}” in {RULES_PATH}">'
                                                  f'<b style="font-family:var(--mono);font-size:12px">{name}</b><span>{when}</span><span>{what}</span><span>{kind}{lock}</span><span class="ffs {st}">{"Fired here" if st == "f" else "Not triggered"}</span></div>')
LOCKB = f' <span class="fbadge sep" style="height:18px">{ic("lock")}Locked</span>'
rules_tbl = ('<div class="fta" style="padding:0 20px"><div class="r h" style="grid-template-columns:140px minmax(0,1fr) 150px 120px 110px;min-height:24px"><span>Rule name</span><span>When this changes</span><span>It adds</span><span>Kind</span><span>On this task</span></div>'
             + rl("security", "Files under **/auth/** or **/keys/**, or dependencies changed", "A Security lane", "lane", "f", LOCKB)
             + rl("accessibility", "Files under web/**", "An Accessibility lane", "lane", "u")
             + rl("core tests", "Files under crates/**", "check: cargo test -p orbyn-core", "check", "u") + '</div>')
rules_file = (f'<div class="fbx" style="width:480px"><h6>{RULES_PATH} <span style="color:var(--t3);font-weight:400">in the repo · rules can only add or tighten, never loosen</span></h6>'
              f'<div style="font-family:var(--mono);font-size:11px;color:var(--t1);line-height:1.5;white-space:pre">{RULES_JSON}</div></div>')
rule_lane = ('<div style="display:flex;gap:10px;padding:14px 20px 0;flex-wrap:wrap;align-items:flex-start"><div style="display:flex;flex-direction:column;gap:10px">'
             '<div class="fbx" style="width:300px"><h6>Correctness · Codex</h6><p>Added by the brief.</p></div>'
             f'<div class="fbx" style="width:300px;box-shadow:inset 0 0 0 1px var(--t3)" title="Rule “security” in {RULES_PATH}"><h6>Security · Codex · lead tier {sp("passed", "Done")}</h6><p>Added by rule <span class="num">security</span> because this task changed auth/redirect.ts.</p><div style="display:flex;gap:6px;padding-top:4px"><span class="fbadge sep">{ic("lock")}Locked by a rule</span></div></div>'
             '<div class="fbx" style="width:300px"><h6>Accessibility · Codex</h6><p>Added by you, after Code review passed.</p></div></div>' + rules_file + '</div>'
             '<div class="cwcap" style="padding:8px 20px 0;max-width:820px">A rule can add a lane or require a stage. Agents and the lead can never remove a lane. A person can remove one with a recorded reason, and never a locked lane; security lanes added by security rules are locked by default. Hover a lane to see which rule added it and the file path.</div>')
add("3. Reviewer lanes and findings", "lane-rules", "Lanes added by the repo’s rules (.orbyn/crew.json)",
    "Repo rules add lanes automatically: a change under **/auth/** or **/keys/**, or to dependencies, always gets a Security lane. The lane names the rule that added it (by its name field) and its tooltip shows the file path, .orbyn/crew.json. The rules file can only add or tighten, never loosen; personal defaults live in Settings. The table lists the repo’s rules and which of them fired on this task.",
    stage(fwin(flow_crumb() + rule_lane + '<div style="padding:12px 0 0;flex:none"></div>' + rules_tbl)))

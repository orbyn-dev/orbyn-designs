"""Orbyn Crew part 5: Autopilot. The lead approves agents' requests inside limits set in code, verified work merges through a
merge queue, and the person reviews what reached main. Full Autopilot is the default; On and Off are the person's choice per repo or crew.

Executed by crew.py (exec in its namespace, after crew_part4b.py) so it reuses window(), page(), stage(), sp(), ic(), add_in(), modal(),
thread_win(), panel_crew(), drawer(), btn(), claim(), cwin(), flow_crumb(), settings_win() and the CSS string.
Idempotent: crew.py rewrites the page. Colour rules: ink for the interface, amber only for needs-you, red only for failed
(or main broken), blue only while work runs. Copy: Preview where specified, no claim of "live" for an ACP engine, and no product
line that says "first" or "only". Numbers and names are Sample data.
"""

PART5_CSS = """
/* Crew part 5 (Preview): Autopilot. Every class here starts with ap */
.apmode{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.apmode>div{border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);padding:11px 13px;display:flex;flex-direction:column;gap:6px;min-width:0;font-size:12.5px;color:var(--t2);background:var(--main)}
.apmode>div.on{box-shadow:inset 0 0 0 1.75px var(--t1)}
.apmode b{font-weight:500;color:var(--t1);display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.apmode small{color:var(--t3);font-size:12px;line-height:1.45}
.apdef{display:inline-flex;align-items:center;height:18px;padding:0 7px;border-radius:9px;font-size:11px;background:var(--sel);color:var(--t1);white-space:nowrap;font-weight:400}
.aprk{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 8px;border-radius:9px;font-size:11px;white-space:nowrap;font-weight:500}
.aprk.rlo{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t2)}
.aprk.rmd{background:var(--sel);color:var(--t1)}
.aprk.rhi{background:var(--t1);color:var(--main)}
.apq{display:grid;grid-template-columns:62px minmax(0,1fr) auto;gap:4px 14px;align-items:start;padding:11px 14px;border-radius:12px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2);font-size:12.5px;color:var(--t2);min-width:0}
.apq.top{box-shadow:inset 0 0 0 1.5px var(--t3)}
.apq.od{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.apq.rv{background:var(--raise);box-shadow:none}
.apq .tt{display:flex;flex-direction:column;gap:4px;min-width:0}
.apq .tt b{font-weight:500;color:var(--t1);line-height:1.35;font-size:13px}
.apq .tt .m{display:flex;flex-wrap:wrap;gap:3px 10px;align-items:center;color:var(--t3);font-size:11.5px}
.apq .tt .pf{display:flex;flex-wrap:wrap;gap:3px 12px;font-size:12px;color:var(--t2)}
.apq .tt .pf span{display:inline-flex;align-items:center;gap:5px}
.apq .ac{display:flex;gap:6px;align-items:center;white-space:nowrap}
.apq .ac .btn,.apq .ac .ghost{height:26px;font-size:12px;padding:0 10px}
.apq .rt{display:flex;flex-direction:column;gap:5px;align-items:flex-start}
.apq.nw{grid-template-columns:54px minmax(0,1fr)}
.apq.nw .ac{grid-column:2}
.apq .rb{grid-column:2/-1;display:flex;gap:10px;align-items:center;color:var(--t3);font-size:11.5px}
.apch{display:grid;grid-template-columns:minmax(0,1fr) 16px minmax(0,1fr) 16px minmax(0,1fr);gap:8px;align-items:stretch;font-size:12px;color:var(--t2)}
.apch>div.s{border-radius:10px;background:var(--raise);padding:9px 11px;display:flex;flex-direction:column;gap:4px;min-width:0}
.apch>div.s.ok{background:var(--green-bg)}
.apch>div.s.no{background:var(--raise);box-shadow:inset 0 0 0 1px var(--t3)}
.apch>div.s.skip{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t3)}
.apch>div.s h6{margin:0;font-size:11.5px;font-weight:500;color:var(--t1);display:flex;align-items:center;gap:6px}
.apch>div.s p{margin:0;color:var(--t3);font-size:11.5px;line-height:1.4}
.apch>div.s.ok h6{color:var(--green)}
.apch>.ar{display:grid;place-items:center;color:var(--t4)}
.aplog{display:flex;flex-direction:column;font-size:12px;color:var(--t2);min-width:0}
.aplog .r{display:grid;grid-template-columns:50px minmax(0,1.5fr) 112px minmax(0,1.3fr) 118px 150px;gap:0 10px;align-items:center;padding:8px 10px;border-top:1px solid var(--line);min-height:44px;min-width:0}
.aplog .r.h{border-top:0;color:var(--t3);font-size:11.5px;min-height:28px}
.aplog .r.sel{background:var(--sel);border-radius:8px}
.aplog b{font-weight:500;color:var(--t1);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.aplog small{display:block;color:var(--t3);font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.apchip{display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 8px;border-radius:10px;font-size:11px;white-space:nowrap;background:var(--raise);color:var(--t2)}
.apchip.ok{background:var(--green-bg);color:var(--green)}
.apchip.no{background:transparent;box-shadow:inset 0 0 0 1px var(--t3);color:var(--t1)}
.apchip.am{background:var(--amber-bg);color:var(--amber-text);box-shadow:inset 0 0 0 1px var(--amber-line)}
.apchip.rd{background:var(--red-bg);color:var(--red)}
.apchip.dim{background:transparent;color:var(--t3);box-shadow:inset 0 0 0 1px var(--line2)}
.fdr .apch{grid-template-columns:minmax(0,1fr)}
.fdr .apch>.ar{transform:rotate(90deg);height:10px;margin:-2px 0}
.apck{width:16px;height:16px;border-radius:5px;background:var(--t1);color:var(--main);display:grid;place-items:center;flex:none;margin-top:2px}
.apck svg{width:11px;height:11px}
.apck.off{background:transparent;box-shadow:inset 0 0 0 1.5px var(--t3)}
.apbar{height:6px;border-radius:3px;background:var(--line2);position:relative;overflow:hidden;min-width:60px}
.apbar i{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:var(--t3)}
.apbar i.b{background:var(--blue-solid)}
.apmq{display:grid;grid-template-columns:28px minmax(0,1fr) 190px auto;gap:0 12px;align-items:center;padding:10px 14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t2);min-width:0}
.apmq:first-child{border-top:0}
.apmq .n{width:22px;height:22px;border-radius:11px;background:var(--raise);display:grid;place-items:center;font-family:var(--mono);font-size:11px;color:var(--t2)}
.apmq b{font-weight:500;color:var(--t1);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.apmq small{display:block;color:var(--t3);font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.apmq.run{background:var(--blue-bg)}
.apmq.out{background:var(--red-bg)}
.aptb{display:grid;font-size:12.5px;color:var(--t2);border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden;min-width:0}
.aptb>div{padding:9px 12px;border-top:1px solid var(--line);min-width:0}
.aptb>div.h{border-top:0;background:var(--raise);color:var(--t3);font-size:11.5px}
.aptb b{font-weight:500;color:var(--t1)}
.aptb small{display:block;color:var(--t3);font-size:11.5px;margin-top:1px}
.apdg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.apdg>div{border-radius:12px;background:var(--raise);padding:12px 14px;display:flex;flex-direction:column;gap:4px;min-width:0}
.apdg .big{font-size:26px;font-weight:500;color:var(--t1);line-height:1.1}
.apdg small{color:var(--t3);font-size:12px;line-height:1.4}
.apmain{display:flex;align-items:center;gap:8px;margin:10px 20px 0;padding:9px 12px;border-radius:10px;font-size:12.5px;color:var(--t1);background:var(--raise);flex:none}
.apmain.bad{background:var(--red-bg);box-shadow:inset 0 0 0 1px var(--red)}
.apmain.bad svg{color:var(--red)}
.apmain .acts{margin-left:auto;display:flex;gap:6px}
.apmain .acts .btn,.apmain .acts .ghost{height:26px;font-size:12px}
.aphd{display:flex;flex-direction:column;gap:3px;padding:0 0 6px;font-size:12.5px;color:var(--t2)}
.aphd small{color:var(--t3);font-size:12px;line-height:1.45}
"""
CSS += PART5_CSS


# ================================================================ helpers
def rk(t):
    c = {"Low": "rlo", "Medium": "rmd", "High": "rhi"}[t]
    return f'<span class="aprk {c}">{t}</span>'


def chip(t, k=""):
    return f'<span class="apchip {k}">{t}</span>'


GA5 = "17. Autopilot setting"
GAPR = "18. Approvals"
GRQ = "19. Risk and merge queue"
GRV = "20. Review queue"
GW = "21. Watch on main"
GDG = "22. Digest, trust and background crews"

HARD_DENIED = ["Reading or sending secrets and credentials", "Network to hosts the repo hasn’t allowed", "Writing or deleting outside the worktree", "Force-push or history rewrite on main",
               "Changing branch protection, permissions or settings", "Editing answer keys, check files or .orbyn/crew.json", "Production deploys", "Publishing or messaging outside the repo", "Changing account, device or sign-in state", "Payments"]


def hard_list(open_=True):
    if not open_:
        return f'<div class="nvc"><h6>{ic("lock")}Always denied, in every mode <span class="rtag lo" style="margin-left:6px">10 actions</span><span style="margin-left:auto;color:var(--t3);font-weight:400">Show the list</span></h6></div>'
    li = "".join(f'<li style="display:flex;gap:8px;align-items:flex-start">{ic("lock")}<span>{t}</span></li>' for t in HARD_DENIED)
    return (f'<div class="nvc"><h6>{ic("lock")}Always denied, in every mode</h6><ul style="list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 18px">{li}</ul>'
            '<span class="cmn">These limits are checked by code, not by a model, so an instruction hidden in a page or a file can’t lift them. Read-only: a person can’t switch one off here, and nothing the lead decides can either. Always allowed: reads and writes inside a worker’s leased paths, and running the brief’s checks.</span></div>')


def mode_cards(sel):
    def one(k, name, small, tag=""):
        on = " on" if k == sel else ""
        return f'<div class="{on.strip()}"><b><span class="cbox{" on" if k == sel else ""}" style="margin-top:0"></span>{name}{tag}</b><small>{small}</small></div>'
    return ('<div class="apmode">'
            + one("Off", "Off", "Crew proves the work and stops. Agents’ requests come to you, and every change waits for you before it merges.")
            + one("On", "On", "The lead answers agents’ requests inside the hard limits. Low and Medium risk merge by themselves; High risk waits for you before merging.")
            + one("Full", "Full", "The lead answers agents’ requests. Everything that passes merges, and High risk goes to the top of your Review queue. You review after the merge.", '<span class="apdef">Default</span>')
            + '</div>')


def ap_body(sel="Full", scope="orbyn-engineering · all crews", extra="", over=False, hard=True):
    ov = ""
    if over:
        ov = ('<div class="aptb" style="grid-template-columns:minmax(0,1.4fr) 110px minmax(0,1fr)"><div class="h">Crew</div><div class="h">Autopilot</div><div class="h">Why</div>'
              '<div><b>Login redirect crew</b><small>Lead: Fix login redirect</small></div><div>' + chip("On") + '</div><div>You set this crew to On on Sat 7 Nov.</div>'
              '<div><b>Dependency bump (background)</b><small>.orbyn/crew.json</small></div><div>' + chip("Full") + '</div><div>Follows the repo.</div></div>')
    return (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew{preview()}</h3>'
            f'<div class="cwdlgx"><div class="setrow"><div><b>Autopilot</b><small>Who answers agents’ requests, and what merges without waiting for you. Applies to {scope}; a crew can override the repo.</small></div>'
            f'<span class="sv">{scope.split(" · ")[0]} ▾</span></div></div>'
            + mode_cards(sel) + extra + ov + hard_list(hard))


add_in(GA5, "autopilot-setting", "Settings › Crew › Autopilot: Full, the default",
       "Autopilot has three settings, per repo or per crew: Off, On and Full. Full is selected and tagged “Default”: the lead answers agents’ requests inside limits set in code, everything that passes merges through the merge queue, and High risk changes go to the top of your Review queue. You review what reached main. The list of things Autopilot can never do is shown under it, read-only, and applies in every mode.",
       stage(settings_win(ap_body("Full"))))

add_in(GA5, "autopilot-on", "Autopilot On",
       "With On the lead still answers agents’ requests, and Low and Medium risk changes merge by themselves, but a High risk change waits for you before the merge. The hard-denied list is the same. One button returns the repo to Full.",
       stage(settings_win(ap_body("On", extra='<div class="fbx"><h6>What High risk means here</h6><p>Auth, keys, crypto, migrations, CI, dependency changes, large diffs, and areas or engines with a high revert rate. The risk of each task is shown with its reasons.</p></div>'))))

add_in(GA5, "autopilot-off", "Autopilot Off",
       "With Off nothing changes from before Autopilot: agents’ requests come to you, and every change waits for you before it merges. Crew still proves the work. The hard-denied list is shown here too, because Off means a person decides, not that the limits disappear.",
       stage(settings_win(ap_body("Off", extra='<div class="fbx amber"><h6>Off: agents will ask you</h6><p>Every request an agent makes, and every merge, waits for you. Work on other tasks keeps going, and the Needs you inbox ranks what waits.</p></div>'))))

add_in(GA5, "autopilot-per-crew", "Autopilot per crew",
       "A crew can override the repo’s setting. The table says which crews differ and why, so a repo on Full with one crew on On is never a surprise. Changing one is a choice made on that crew; the repo setting stays as it is.",
       stage(settings_win(ap_body("Full", over=True, hard=False))))

add_in(GA5, "autopilot-hard-denied", "What Autopilot can never do",
       "Opened from the setting: the list of actions that are denied in every mode, by code, with a line on why. It is read-only. “Person-only” requests, which only you can approve, are denied in Autopilot and work continues; the denial shows in the approval log and as a Needs you item that doesn’t block anything.",
       stage(settings_win(f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Autopilot{preview()}</h3>' + hard_list()
                          + '<div class="aptb" style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)"><div class="h">Always allowed</div><div class="h">Allowed with a second key</div>'
                          '<div>Reads and writes inside a worker’s leased paths. Running the brief’s checks.</div><div>Network, installing dependencies, running generated scripts, touching CI files: the lead and an approver on a different vendor must both say yes.</div></div>'
                          + '<div class="fbx"><h6>Why code and not a model</h6><p>A model that approves requests can be fooled by text it reads. The limits are enforced in code, and the lead sees a structured summary of each action, never raw page or tool text.</p></div>')))

add_in(GA5, "autopilot-first-run", "A new repo: Full by default",
       "When a repo is first used with Crew, a banner says Full is the default, what that means in one sentence, and where to change it. Nothing is hidden: the banner has Change and Keep Full.",
       stage(cwin(f'<div class="apmain">{ic("info")}<span><b style="font-weight:500">Autopilot is Full for orbyn-engineering.</b> The lead answers agents’ requests, verified work merges by itself, and you review what reached main in the Review tab.</span><span class="acts"><span class="ghost">Change</span><span class="btn">Keep Full</span></span></div>'
                  + '<div class="cwstate" style="margin:36px auto 0"><b>No merges to review yet</b><p>When Crew merges a change it appears here, ranked by risk, with the proof and what wasn’t verified.</p></div>', tab="Review", inbox=0).replace("Review · 7", "Review")))



# ================================================================ Approvals
def inbox_tool(active="Approvals", counts=("Needs you · 4", "Approvals · 6"), right="Autopilot Full · the lead decides, inside limits set in code"):
    seg = '<span class="cwseg">' + "".join(f'<span class="{"on" if c.split(" ")[0] == active else ""}">{c}</span>' for c in counts) + '</span>'
    return f'<div class="cwtool">{seg}<span style="margin-left:auto">{right}</span></div>'


def chain5(a, b, c):
    def st(x):
        k, t, p = x
        icon = {"ok": ic("ok"), "no": ic("x"), "skip": ic("clock")}[k]
        return f'<div class="s {k}"><h6>{icon}{t}</h6><p>{p}</p></div>'
    ar = f'<div class="ar">{ic("right")}</div>'
    return f'<div class="apch">{st(a)}{ar}{st(b)}{ar}{st(c)}</div>'


AP_ROWS = [("14:12", "Read auth/redirect.ts and its 3 callers", "Claude Code · Sonnet 5.5 · inside its lease", chip("Always allowed", "ok"), "Not asked", "Not needed", chip("Allowed", "ok")),
           ("14:19", "Install zod 3.24 as a dev dependency", "Codex · GPT-5.5 · medium risk", chip("Passed", "ok"), "Yes: pinned, in the brief’s scope", chip("OpenCode · yes", "ok"), chip("Allowed", "ok")),
           ("14:26", "Write ../shared/config.json", "OpenCode · DeepSeek V4", chip("Denied", "no"), "Not asked", "Not asked", chip("Denied by rule", "no")),
           ("14:33", "Run the generated script scripts/gen.sh", "Claude Code · Sonnet 5.5 · medium risk", chip("Passed", "ok"), "No: the script isn’t in the brief", "Not asked", chip("Denied by lead", "no")),
           ("14:37", "Run a generated migration in db/", "Codex · GPT-5.5 · medium risk", chip("Passed", "ok"), "Yes: it matches the brief", chip("OpenCode · no", "no"), chip("Keys disagree · denied", "no")),
           ("14:45", "Publish the package to the registry", "Claude Code · Sonnet 5.5", chip("Person-only", "no"), "Not asked", "Not asked", chip("Denied · for your review", "am"))]


def aplog(rows, sel=None, head=True):
    h = '<div class="r h"><span>Time</span><span>Request</span><span>Hard rule (code)</span><span>The lead</span><span>Second key</span><span>Result</span></div>' if head else ""
    out = ""
    for i, (t, req, who, rule, lead, key, res) in enumerate(rows):
        out += (f'<div class="r{" sel" if sel == i else ""}"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">{t}</span><div><b>{req}</b><small>{who}</small></div>'
                f'<span>{rule}</span><span style="min-width:0">{lead if lead.startswith("<") else f"<small style=color:var(--t2)>{lead}</small>"}</span><span>{key if key.startswith("<") else f"<small style=color:var(--t3)>{key}</small>"}</span><span>{res}</span></div>')
    return f'<div class="aplog" style="padding:0 20px">{h}{out}</div>'


def aphead(title, sub=""):
    return f'<div style="padding:12px 20px 0;flex:none"><div class="frh"><b>{title}</b>{sub}</div></div>'


add_in(GAPR, "approval-log", "Approval log: every request and how it was decided",
       "In Autopilot, agents’ requests go to the lead, not to you. The log lists every request with its decision chain in one row: the hard rule (decided by code), the lead’s decision with its reason, and, for medium risk, a second key from an approver on a different vendor. Each row ends in one result: Allowed, Denied by rule, Denied by lead, Keys disagree (denied), or a person-only request that was denied and is waiting for your review without blocking anything. Select a row to see the whole chain.",
       stage(cwin(inbox_tool() + aphead("Approval log", " " + chip("Today · Sat 7 Nov 2026", "dim")) + f'<div style="padding-top:8px">{aplog(AP_ROWS)}</div>'
                  + '<div class="flk" style="margin-top:auto"><span>Result:</span>' + chip("Allowed", "ok") + chip("Denied by rule", "no") + chip("Denied by lead", "no") + chip("Keys disagree · denied", "no") + chip("Denied · for your review", "am") + '<span style="margin-left:auto">Every decision is in the ledger with its reason. Sample data.</span></div>', tab="Inbox", inbox=4)))


def ap_drawer(title, state_html, body, actions):
    return drawer(title, f'<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">{state_html}</div>', body, actions, w=420)


def ap_win(idx, dr):
    return stage(cwin(inbox_tool() + aphead("Approval log") + f'<div style="padding-top:8px">{aplog(AP_ROWS, idx)}</div>', tab="Inbox", inbox=4, extra=dr))


def kvbox(rows):
    return '<div class="fbx"><div class="fkv">' + "".join(f"<span>{a}</span><b>{b}</b>" for a, b in rows) + '</div></div>'


dr_allowed = ap_drawer("Install zod 3.24", chip("Allowed", "ok") + chip("Medium risk", "dim"),
                       kvbox([("Asked by", "Codex · GPT-5.5 · crew/redirect-tests"), ("For", "Add tests for the redirect"), ("Command", "npm install --save-dev zod@3.24.1")])
                       + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule", "Passed. Not a denied kind of action."), ("ok", "The lead said yes", "It’s pinned to one version and the brief asks for schema tests."), ("ok", "Second key: yes", "OpenCode · DeepSeek V4, a different vendor from the lead."))
                       + '</div><p style="margin:0;color:var(--t3);font-size:12px">Medium risk needs both keys. The lead saw a structured summary of the action: its kind, target and the brief it serves. It never saw raw page or tool text.</p>',
                       btn("Open in the ledger", "ghost") + btn("Close", "ghost"))
add_in(GAPR, "approval-allowed", "A request allowed by the chain",
       "A medium-risk request, allowed: the hard rule passed, the lead said yes and gave its reason, and an approver on a different vendor also said yes. The drawer shows each key in order, who gave it and why, and says what the lead was shown (a structured summary, never raw text).",
       ap_win(1, dr_allowed))

dr_rule = ap_drawer("Write ../shared/config.json", chip("Denied by rule", "no") + chip("Hard limit", "dim"),
                    kvbox([("Asked by", "OpenCode · DeepSeek V4 · crew/redirect-review"), ("Target", "../shared/config.json, outside the worktree"), ("Decided by", "Code, in 1 ms")])
                    + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("no", "Denied by a hard rule", "Writing or deleting outside the worktree is always denied."), ("skip", "Not asked", "A rule decided. The lead can’t overrule it."), ("skip", "Not asked", "A second key applies to medium risk."))
                    + '</div><p style="margin:0;color:var(--t3);font-size:12px">The worker was told the request was denied and why, and went on with its task. Nothing was written.</p>',
                    btn("See the hard-denied list", "ghost") + btn("Close", "ghost"))
add_in(GAPR, "approval-denied-rule", "A request denied by a hard rule",
       "Some requests are denied by code before anyone is asked: secrets, hosts the repo hasn’t allowed, writing outside the worktree, history rewrites on main, settings, answer keys, deploys, publishing and payments. The row says “Denied by rule”, names the rule, and shows that neither the lead nor a second key was asked. The lead can’t overrule it.",
       ap_win(2, dr_rule))

dr_lead = ap_drawer("Run scripts/gen.sh", chip("Denied by lead", "no") + chip("Medium risk", "dim"),
                    kvbox([("Asked by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Command", "bash scripts/gen.sh"), ("Why asked", "It wants to regenerate a client file")])
                    + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule", "Passed."), ("no", "The lead said no", "The script isn’t in the brief, and the worker didn’t say what it changes."), ("skip", "Not asked", "No second key after a no."))
                    + '</div><p style="margin:0;color:var(--t3);font-size:12px">The worker was told the reason and can ask again with the script’s purpose in its request.</p>',
                    btn("Open in the ledger", "ghost") + btn("Close", "ghost"))
add_in(GAPR, "approval-denied-lead", "A request denied by the lead",
       "Between the hard limits, the lead decides, and always gives a reason. A no from the lead ends the request; no second key is asked. The worker is told why and can ask again with more detail. The reason is saved in the ledger.",
       ap_win(3, dr_lead))

dr_keys = ap_drawer("Run a generated migration in db/", chip("Keys disagree · denied", "no") + chip("Medium risk", "dim"),
                    kvbox([("Asked by", "Codex · GPT-5.5 · crew/redirect-tests"), ("Command", "node db/gen-migration.js"), ("Disagreement", "Logged as a disagreement")])
                    + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule", "Passed."), ("ok", "The lead said yes", "It matches the brief’s migration test."), ("no", "Second key: no", "OpenCode · a different vendor: it writes to a table outside the brief."))
                    + '</div><div class="fbx"><h6>Denied, because the keys disagree</h6><p>Medium risk needs both keys. When they disagree, the action is denied, the disagreement is logged with both reasons, and nobody is asked to break the tie unless the task needs this action to go on.</p></div>',
                    btn("Open the disagreement", "ghost") + btn("Close", "ghost"))
add_in(GAPR, "approval-keys-disagree", "Two keys disagree: denied",
       "For network access, installing dependencies, running generated scripts and touching CI files, a second approver on a different vendor must also say yes. If the two keys disagree, the action is denied and the disagreement is logged with both reasons. The drawer says so in plain words, and links to the disagreement.",
       ap_win(4, dr_keys))

dr_person = ap_drawer("Publish the package to the registry", chip("Denied · for your review", "am") + chip("Person-only", "dim"),
                      kvbox([("Asked by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Action", "npm publish"), ("The task", "Went on without it")])
                      + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("no", "Person-only action", "Publishing outside the repo is something you do yourself."), ("skip", "Not asked", "The lead can’t approve it."), ("skip", "Not asked", ""))
                      + '</div><div class="fbx amber"><h6>Waiting for your review, not blocking anything</h6><p>In Autopilot a person-only request is denied and the work continues. It sits in Needs you so you can do it yourself when you choose.</p></div>',
                      btn("Open the request") + btn("Dismiss", "ghost"))
add_in(GAPR, "approval-person-only", "A person-only request, denied while work continues",
       "Some actions are for a person to do (publishing, deploys, payments). In Autopilot they are denied and the work goes on; the row says “Denied · for your review”, in amber because it needs you, and the same request appears in Needs you. Nothing is blocked while it waits.",
       ap_win(5, dr_person))

trip_body = ('<div class="cwbn amber">' + ic("alert") + '<span><b>Stopped · too many denials.</b> Claude Code’s task “Regenerate the client” was denied 3 times in a row, so Crew stopped it. Nothing was lost; its worktree is intact.</span><span class="acts"><span class="ghost">Review the denials</span><span class="btn">Write a new brief</span></span></div>'
             '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="aptb" style="grid-template-columns:50px minmax(0,1.3fr) minmax(0,1fr) 130px"><div class="h">Time</div><div class="h">Request</div><div class="h">Why it was denied</div><div class="h">Result</div>'
             '<div class="num" style="font-family:var(--mono);font-size:11.5px">14:50</div><div><b>Write ../client/api.ts</b></div><div>Outside the worktree</div><div>' + chip("Denied by rule", "no") + '</div>'
             '<div class="num" style="font-family:var(--mono);font-size:11.5px">14:51</div><div><b>Run scripts/gen.sh</b></div><div>Not in the brief</div><div>' + chip("Denied by lead", "no") + '</div>'
             '<div class="num" style="font-family:var(--mono);font-size:11.5px">14:52</div><div><b>Fetch https://cdn.example/spec</b></div><div>Host not allowed by the repo</div><div>' + chip("Denied by rule", "no") + '</div></div>'
             '<div class="fbx"><h6>Why Crew stops</h6><p>3 denials in a row or 20 in a run stop the task with the reason “too many denials”, and text that looks like injected instructions stops it too. Stopping is not a failure of the task’s checks, so it isn’t red.</p></div></div>')
add_in(GAPR, "approval-tripwire", "Trip wire: Stopped · too many denials",
       "Three denials in a row, or 20 in one run, stop the task with the reason “too many denials”, and so does text that looks like injected instructions. The page says which requests were denied and why, that nothing was lost, and offers a review of the denials or a new brief. It is amber because it needs a new brief from you, not red: the task’s checks didn’t fail.",
       stage(cwin(ccrumb(["Inbox", "Approvals"], "Regenerate the client") + trip_body, tab="Inbox", inbox=5)))

add_in(GAPR, "approval-empty", "Approval log: no requests yet",
       "Before any agent asks for anything the log says what it will hold, and that the lead answers requests inside limits set in code.",
       stage(cwin(inbox_tool(counts=("Needs you", "Approvals")) + '<div class="cwstate" style="margin:36px auto 0"><b>No requests yet</b><p>When an agent asks to run a command, install something or reach the network, the request appears here with how it was decided, and who decided each part.</p></div>', tab="Inbox", inbox=0)))

many_rows = AP_ROWS * 3
add_in(GAPR, "approval-many", "Approval log: many requests",
       "A long log scrolls inside the list, with filters by result and a search. The counts in the filters are the real totals. Nothing is dropped from the log after it scrolls out of view; the ledger keeps every decision.",
       stage(cwin(inbox_tool(counts=("Needs you · 4", "Approvals · 214")) + '<div class="cwtool" style="border-top:0"><span class="srch">' + ic("search") + 'Find a request</span><span class="fil on">All 214</span><span class="fil">Allowed 188</span><span class="fil">Denied by rule 14</span><span class="fil">Denied by lead 8</span><span class="fil">Keys disagree 2</span><span class="fil">Person-only 2</span><span style="margin-left:auto">Showing 1 to 18</span></div>'
                  + f'<div style="padding-top:4px;overflow:hidden;min-height:0;flex:1">{aplog(many_rows)}</div>', tab="Inbox", inbox=4)))

nar_ap = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
          + "".join(f'<div class="fbx" style="gap:6px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">{t}</span>{res}</div><b style="font-weight:500;color:var(--t1)">{req}</b><span style="color:var(--t3);font-size:11.5px">{who}</span></div>' for t, req, who, rule, lead, key, res in [AP_ROWS[1], AP_ROWS[3], AP_ROWS[4], AP_ROWS[5]]) + '</div>')
add_in(GAPR, "approval-narrow-panel", "Approval log in a 320 px panel",
       "In the side panel each request is a small card with its time, result, request and who asked. Select one to open the decision chain full width in Crew.",
       stage(thread_win(panel_crew(nar_ap, width=320, active="Inbox"))))


# ================================================================ Risk tier
def rsn(icon, label, value, effect):
    e = {"up": chip("Raises risk", "am") if False else '<span class="rtag">Raises risk</span>', "down": '<span class="rtag lo">Lowers risk</span>', "none": '<span class="rtag lo">No effect</span>'}[effect]
    return f'<div style="display:grid;grid-template-columns:18px 104px minmax(0,1fr) auto;gap:0 8px;align-items:center;padding:6px 0;border-top:1px solid var(--line);font-size:12px;color:var(--t2)">{ic(icon)}<b style="font-weight:500;color:var(--t1)">{label}</b><span>{value}</span>{e}</div>'


def risk_card(tier, title, reasons, outcome, w=None, extra=""):
    st = f' style="width:{w}px"' if w else ""
    return (f'<div class="attc"{st}><h6>{rk(tier)}<span style="margin-left:2px">{title}</span></h6><div style="display:flex;flex-direction:column">{"".join(reasons)}</div>'
            f'<div class="fbx" style="gap:3px"><h6>{outcome[0]}</h6><p>{outcome[1]}</p></div>{extra}</div>')


RS_LOW = [rsn("doc", "Paths", "docs/login.md", "down"), rsn("diff", "Size", "1 file · +6 −2", "down"), rsn("check2", "Coverage", "Docs build and link check cover it", "down"), rsn("restore", "Revert rate", "docs/ · 0 of 31 · last 60 days", "down")]
RS_MED = [rsn("key", "Paths", "auth/redirect.ts (an auth path)", "up"), rsn("diff", "Size", "2 files · +18 −4", "none"), rsn("check2", "Coverage", "84% of touched lines", "down"), rsn("restore", "Revert rate", "auth/ · 2 of 14 · last 60 days", "up")]
RS_HIGH = [rsn("key", "Paths", "auth/login.ts, keys/rotate.ts", "up"), rsn("diff", "Size", "6 files · +412 −88", "up"), rsn("check2", "Coverage", "61% of touched lines", "up"), rsn("restore", "Revert rate", "keys/ · 3 of 11 · last 60 days", "up")]
add_in(GRQ, "risk-reasons", "Risk tier on every task, with its reasons",
       "Every task has a risk tier, Low, Medium or High, and always shows the reasons: which paths it touches, how large it is, how much of the touched code the checks cover, and the 60-day revert rate of that area and that engine. Under Full, all three merge by themselves once they pass; Medium must be reviewed after the merge within your review window (24 hours by default), and High goes to the top of your Review queue. The numbers are Sample data.",
       stage(cwin(ccrumb(["All tasks"], "Risk tiers") + '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;padding:16px 20px;align-items:start">'
                  + risk_card("Low", "Update the login docs", RS_LOW, ("Merges by itself", "Review it in a batch whenever you like."))
                  + risk_card("Medium", "Use next in the auth redirect", RS_MED, ("Merges by itself · review within 24 hours", "It reaches your Review queue after the merge, with its proof."))
                  + risk_card("High", "Rotate the signing key", RS_HIGH, ("Merges by itself under Full · review within 4 hours", "Under On, a High change waits for you before it merges."))
                  + '</div><div style="padding:0 20px 14px"><div class="fbx"><h6>How the tier is decided</h6><p>A score from the four reasons above, shown with its parts. Auth, keys, crypto, migrations, CI, dependency changes and large diffs always count as High. A tier is never hidden, and you can see why it is what it is.</p></div></div>', tab="Flow")))

pop5 = ('<div class="fpop" style="width:380px;position:absolute;left:230px;top:128px;z-index:40"><h6>' + ic("info") + 'Why Medium</h6><div class="fkv"><span>Paths</span><b>auth/redirect.ts: auth paths count as higher</b><span>Size</span><b>2 files · +18 −4: small</b><span>Coverage</span><b>84% of touched lines: good</b><span>Revert rate</span><b>auth/ 2 of 14 · Sonnet 5.5 in auth/ 1 of 9</b></div>'
        '<div class="ra"><span class="ghost">How risk is scored</span><span class="ghost">Open the diff</span></div></div>')
add_in(GRQ, "risk-popover", "Risk tier popover on a task",
       "On a task the tier is a chip in the header. Selecting it opens the reasons in one popover: each reason and how it moved the tier. The same chip is on the Taskboard card and in the Review queue, so the tier never appears without its reasons one click away.",
       stage(cwin(flow_crumb(extra=f' {rk("Medium")}') + graph(done10(fnode("You", "Review · after merge", "waiting", "In your queue")), G10(), M=146, height=236), tab="Flow", extra=pop5)))

add_in(GRQ, "risk-high-full", "High risk under Full: merged, top of your queue",
       "Under Full Autopilot a High risk change also merges by itself. The task says so in one line, and the same change sits at the top of the Review queue with its reasons. Nothing waits on you before the merge; the review is what you do next.",
       stage(cwin(flow_crumb("Rotate the signing key", extra=f' {rk("High")}') + f'<div class="apmain">{ic("info")}<span><b style="font-weight:500">Merged by Crew at 15:02.</b> High risk under Autopilot Full: it is at the top of your Review queue, with a 4-hour review window.</span><span class="acts"><span class="btn">Open in Review</span></span></div>'
                  + graph(done10(fnode("You", "Review · after merge", "waiting", "At the top"), lanes=[fnode("Correctness", "Codex · GPT-5.5", "passed", "No findings"), fnode("Keys", "Codex · GPT-5.5", "passed", "No findings")]), G10(), M=140, height=226)
                  + '<div style="padding:0 20px 14px">' + risk_card("High", "Why High", RS_HIGH[:3], ("Not verified", "Key rotation under load. No check covers it."), w=520) + '</div>', tab="Flow", n="5 runs")))

add_in(GRQ, "risk-high-on", "High risk under On: waits for you before the merge",
       "Under On, the same change doesn’t merge: it waits for you, with the reasons, and the task says how to switch back to Full. This is the only place a High change blocks anything, and other tasks are unaffected.",
       stage(cwin(flow_crumb("Rotate the signing key", extra=f' {rk("High")}') + f'<div class="cwbn amber">{ic("alert")}<span><b>Waiting for you before the merge.</b> Autopilot is On for this repo, and this change is High risk.</span><span class="acts"><span class="btn">Approve and merge</span><span class="ghost">Send back to Build</span><span class="ghost">Switch to Full</span></span></div>'
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">' + risk_card("High", "Why High", RS_HIGH, ("Everything before the merge is green", "Checks 5 of 5, Security (Codex) 0 confirmed, Finding check clear. Not verified: key rotation under load."), w=620) + '</div>', tab="Flow", inbox=3)))

add_in(GRQ, "risk-raised", "Risk raised by a same-engine Security review",
       "Under Full, if no other vendor is signed in, the Security review runs on the author’s engine at the lead tier, badged “Same engine as author”, and the task is raised one tier, here from Medium to High, so it sits at the top of the Review queue. The popover says it was raised and why, and offers to sign in to another engine and re-run the review.",
       stage(cwin(flow_crumb(extra=f' {rk("High")} <span class="rtag hi" style="margin-left:4px">Raised from Medium</span>') + f'<div class="cwbn">{ic("info")}<span><b>Raised to High risk.</b> The Security review ran on Claude Code, the author’s engine, because no other vendor is signed in. That is weaker evidence, so Crew raised the tier.</span><span class="acts"><span class="btn">Sign in to another engine</span></span></div>'
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">' + risk_card("High", "Why High", [rsn("shield", "Security review", "Same engine as author · lead tier", "up")] + RS_MED[:3], ("Merges by itself · top of your queue", "Signing in to another engine lets Crew re-run the Security review there, and the tier can go back down."), w=620) + '</div>', tab="Flow")))

cd_a = card("implement", "Update the login docs", "Codex", "GPT-5.5 · Low", (2, 2, 0), "now", lease="docs/login.md", extra=f'<div class="ln" style="gap:6px">{rk("Low")}<span>Merged by itself · 14:12</span></div>')
cd_b = card("implement", "Use next in the auth redirect", "Claude Code", "Sonnet 5.5 · Medium", (3, 3, 0), "now", lease="auth/redirect.ts", extra=f'<div class="ln" style="gap:6px">{rk("Medium")}<span>Merged by itself · 14:32</span></div>')
cd_c = card("implement", "Rotate the signing key", "Claude Code", "Opus 5.5 · High", (5, 5, 0), "now", lease="keys/rotate.ts", extra=f'<div class="ln" style="gap:6px">{rk("High")}<span>Merged · top of your queue</span></div>')
cd_d = card("implement", "Rotate the signing key", "Claude Code", "Opus 5.5 · High", (5, 5, 0), "now", cls="needs", lease="keys/rotate.ts", note="Waiting for you before the merge (On)", extra=f'<div class="ln" style="gap:6px">{rk("High")}</div>')
add_in(GRQ, "risk-board-card", "Risk tier on Taskboard cards",
       "Each card shows its tier, and, once checks pass, whether it merged by itself or waits for you. Under Full all three merged. The last column shows what a High card looks like under On: amber, Needs you, waiting before the merge.",
       stage(window(page("Board", '<div class="cwboard">' + col("Low · Full", "passed", [cd_a], 1) + col("Medium · Full", "passed", [cd_b], 1) + col("High · Full", "passed", [cd_c], 1) + col("High · On", "needs", [cd_d], 1, amber=True) + '</div>', inbox=1), collapsed=True, crew_n="1")))


# ================================================================ Merge queue
def mqrow(n, title, sub, state, cls="", right=""):
    return f'<div class="apmq {cls}"><span class="n">{n}</span><div style="min-width:0"><b>{title}</b><small>{sub}</small></div><span>{state}</span><span>{right}</span></div>'


def sub_nav(active="Merge queue"):
    names = ["Review queue · 7", "Merge queue · 3", "Digest", "Trust", "Dashboard", "Background"]
    return '<div class="cwtool"><span class="cwseg">' + "".join(f'<span class="{"on" if n.split(" · ")[0] == active else ""}">{n}</span>' for n in names) + '</span><span style="margin-left:auto">Main is healthy · watched since 09:00</span></div>'


MQ_ROWS = (mqrow(1, "Rotate the signing key", "crew/keys-rotate · Low conflict risk · checks passed on its own branch", sp("passed", "Merged 14:58"), right=rk("High"))
           + mqrow(2, "Use next in the auth redirect", "Rebased on 1 · re-running 2 of 3 checks on the combined state", sp("running", "Re-checking combined"), "run", rk("Medium"))
           + mqrow(3, "Update the login docs", "Waiting for 2 · will be rebased on the result", sp("queued", "Waiting"), right=rk("Low")))
mq_side = ('<div class="nvc"><h6>' + ic("info") + 'How the queue works</h6><ul><li>Verified work joins the queue in order.</li><li>Each candidate is rebased on the queue ahead of it, and its required checks run again on the combined state before main moves.</li><li>If the combined checks fail, the candidate leaves the queue with its reason and goes back to Build.</li></ul></div>'
           '<div class="nvc"><h6>' + ic("lock") + 'Merging is code</h6><span class="cmn">The queue never merges on a model’s say-so. It merges when the required checks pass on the combined state, and not otherwise.</span></div>')
add_in(GRQ, "mergequeue-main", "Merge queue: ordered candidates, re-checking combined",
       "Verified work doesn’t merge in parallel and collide. It joins a queue: each candidate is rebased on the ones ahead of it and its required checks run again on the combined state before main moves. The row says exactly what is happening (“Re-checking combined”), who is next, and each task’s risk tier. Nothing here waits for a person under Full.",
       stage(cwin(sub_nav() + '<div class="rpg"><div class="pm"><div class="cllist"><div class="lh"><b>Merge queue</b><span>3 candidates · 1 merged today</span></div>' + MQ_ROWS + '</div></div><div class="ps">' + mq_side + '</div></div>', tab="Review")))

fc_card = ('<div class="pos"><div class="phd"><b>Conflict forecast</b><span class="rtag">Before work starts</span></div><div class="cl">“Move session helpers to auth/session.ts” and “Rename the legacy returnTo helper” both touch auth/session.ts.</div>'
           + kvbox([("Forecast", "A merge conflict is likely if they run side by side"), ("From", "The dependency graph: both import session.ts"), ("Router’s plan", "Run them in order, the rename, then the move")]) + '</div>')
add_in(GRQ, "mergequeue-forecast", "Conflict forecast before work starts",
       "Conflicts are forecast from the dependency graph before work starts, and the router orders tasks to avoid them. The card says which two tasks overlap, why, and what the router did about it, so the person isn’t surprised later. It can be overridden on the Route card.",
       stage(cwin(sub_nav() + f'<div style="padding:16px 20px;display:flex;flex-direction:column;gap:12px;max-width:760px">{fc_card}'
                  + '<div class="cllist"><div class="lh"><b>Planned order</b><span>2 tasks</span></div>' + mqrow(1, "Rename the legacy returnTo helper", "Claude Code · starts now", sp("running", "Running"), right="") + mqrow(2, "Move session helpers to auth/session.ts", "Claude Code · starts after 1 merges", sp("queued", "Waits for 1"), right="") + '</div>'
                  + '<div class="fbx"><h6>Why ordered, not parallel</h6><p>Side by side, both would need the same file, and agents working on one file collide. Ordering costs a little time and avoids a rework round.</p></div></div>', tab="Review")))

out_row = mqrow(2, "Use next in the auth redirect", "Removed: its checks failed on the combined state (exit 1): redirect.test.ts expects / but the queue’s change returns /home", sp("failed", "Left the queue"), "out", rk("Medium"))
add_in(GRQ, "mergequeue-removed", "A candidate removed from the queue, with its reason",
       "When the required checks fail on the combined state, the candidate leaves the queue and the row says why in plain words, in red because a check failed. The task goes back to Build with the exact reason, as a failed check does anywhere else. The candidates behind it are re-checked without it.",
       stage(cwin(sub_nav() + '<div class="rpg"><div class="pm"><div class="cllist"><div class="lh"><b>Merge queue</b><span>2 candidates · 1 removed</span></div>' + mqrow(1, "Rotate the signing key", "Merged", sp("passed", "Merged 14:58"), right=rk("High")) + out_row
                  + mqrow(3, "Update the login docs", "Re-checking without 2", sp("running", "Re-checking combined"), "run", rk("Low")) + '</div></div><div class="ps"><div class="nvc"><h6>' + ic("info") + 'What happens next</h6><span class="cmn">“Use next in the auth redirect” goes back to Build with the failing command, the output and the commit. The queue carries on without it.</span></div></div></div>', tab="Review")))

add_in(GRQ, "mergequeue-empty", "Merge queue: nothing waiting",
       "When no candidate is waiting the queue says so, and says what it will do when one arrives. Main’s health is still shown.",
       stage(cwin(sub_nav() + '<div class="cwstate" style="margin:36px auto 0"><b>Nothing in the merge queue</b><p>Verified work joins here, in order. Each candidate is checked again on the combined state before main moves.</p></div>', tab="Review")))

nar_mq = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="cwseg" style="width:max-content"><span>Review</span><span class="on">Merge queue</span><span>Digest</span></div>'
          + "".join(f'<div class="fbx" style="gap:5px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">{n}</span>{stt}{r}</div><b style="font-weight:500;color:var(--t1)">{t}</b></div>' for n, t, stt, r in [(1, "Rotate the signing key", sp("passed", "Merged 14:58"), rk("High")), (2, "Use next in the auth redirect", sp("running", "Re-checking combined"), rk("Medium")), (3, "Update the login docs", sp("queued", "Waiting"), rk("Low"))]) + '</div>')
add_in(GRQ, "mergequeue-narrow-panel", "Merge queue in a 320 px panel",
       "In the side panel each candidate is a card with its place, state and tier. Detail opens in Crew.",
       stage(thread_win(panel_crew(nar_mq, width=320, active="Review"))))


# ================================================================ Review queue (your main screen in Autopilot)
def rrow(tier, title, meta, pf, rb, acts, cls="", rbcls=""):
    pfh = "".join(f'<span>{i}{t}</span>' for i, t in pf)
    return (f'<div class="apq {cls}"><div class="rt">{rk(tier)}</div><div class="tt"><b>{title}</b><div class="m">{meta}</div><div class="pf">{pfh}</div></div><div class="ac">{acts}</div><div class="rb">{rb}</div></div>')


A3 = btn("Looks good") + btn("Comment", "ghost") + btn("Revert", "ghost")
PF1 = [(ic("ok"), "Checks 5 of 5"), (ic("eye"), "Reviewed by 3 lanes · 2 vendors"), (ic("bug"), "1 finding fixed · 0 open"), (ic("info"), "Not verified: 2"), (ic("clock"), "$1.84 · 41 min")]
PF2 = [(ic("ok"), "Checks 3 of 3"), (ic("eye"), "Reviewed by 2 lanes · 2 vendors"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 4"), (ic("clock"), "$0.61 · 22 min")]
PF3 = [(ic("ok"), "Checks 4 of 4"), (ic("eye"), "Reviewed by 2 lanes · 1 vendor"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 1"), (ic("clock"), "$0.38 · 14 min")]
rq_items = (rrow("High", "Rotate the signing key", "Merged by Crew at 15:02 · Claude Code · Opus 5.5 · crew/keys-rotate · keys/rotate.ts, auth/login.ts", PF1, "Review within 4 h · by 19:02 · 3 h left. High risk stays at the top, with an overdue alert.", A3, "top")
            + rrow("Medium", "Use next in the auth redirect", "Merged by Crew at 14:32 · Claude Code · Sonnet 5.5 · crew/redirect-impl · auth/redirect.ts", PF2, "Review by Sun 8 Nov, 14:32 · 22 h left", A3)
            + rrow("Medium", "Add a rate limit to the login route", "Merged by Crew at 13:10 · Codex · GPT-5.5 · crew/login-limit · auth/login.ts", PF3, "Review by Sun 8 Nov, 13:10 · 21 h left", A3)
            + '<div class="apq"><div class="rt">' + rk("Low") + '</div><div class="tt"><b>5 low-risk changes: docs and tests</b><div class="m">Merged by Crew between 09:12 and 14:12 · docs/login.md, tests/</div><div class="pf"><span>' + ic("ok") + 'All checks passed</span><span>' + ic("info") + 'Not verified: 0 to 1 each</span><span>' + ic("clock") + '$1.12 together</span></div></div><div class="ac">' + btn("Looks good for all 5") + btn("Open the 5", "ghost") + '</div><div class="rb">Review in a batch whenever you like</div></div>')
rq_tool = '<div class="cwtool" style="border-top:0"><span class="fil on">To review 7</span><span class="fil">High 1</span><span class="fil">Overdue 0</span><span class="fil">Reverted 1</span><span class="fil">' + ic("down") + 'Engine: any</span><span style="margin-left:auto">Ranked by risk, then by the time you have left</span></div>'
add_in(GRV, "review-queue", "Review queue: what reached main, ranked by risk",
       "Your main screen in Autopilot. Every merge to main is one item, ranked by risk. High risk is at the top with a 4-hour review window and an overdue alert, Medium has 24 hours, and Low is batched with no deadline. Crew opens on Review when items are waiting, and on Flow otherwise. Each item shows what Crew merged and when, who built it, the proof in one line (checks, reviewers by vendor, findings fixed), how many things were not verified, what it cost, and the time you have left to review (24 hours for Medium by default). Three actions: Looks good, Comment (it becomes a fix brief) and Revert (the crew opens and verifies the revert). Low risk changes can be reviewed together in a batch.",
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{rq_items}</div>', tab="Review", inbox=4)))

ri_left = ('<div class="pos"><div class="phd"><b>Use next in the auth redirect</b>' + rk("Medium") + sp("passed", "Merged 14:32") + '</div><div class="cl">Login now returns people to the page they came from when next points inside the app, and to / otherwise.</div>'
           + kvbox([("Built by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Merged", "Sat 7 Nov 2026, 14:32 · commit c7f20b9 on main"), ("Cost", "$0.61 · 22 min · 52k tokens"), ("Review by", "Sun 8 Nov, 14:32 · 22 h left")]) + '</div>'
           + '<div class="xdif"><span class="dl">- if (next) return redirect(next)</span>\n<span class="ad">+ if (next && isInsideApp(next)) return redirect(next)</span>\n<span class="ad">+ return redirect("/")</span></div>'
           + '<div class="cllist">' + claim("ok", "Paths outside the app are never followed.", "npm test auth · exit 0 · c7f20b9") + claim("ok", "A next of //evil.com goes to /.", "npm test auth/redirect · exit 0 · c7f20b9") + claim("ok", "The change touches just auth/redirect.ts.", "File scope · exit 0") + '</div>')
ri_right = ('<div class="nvc"><h6>' + ic("info") + 'Not verified</h6><ul><li>Other callers of redirect() outside auth/</li><li>Safari and Firefox behaviour</li><li>That it doesn’t slow login</li><li>The mobile app’s use of next</li></ul><span class="cmn">Nothing here ran. A model’s review is advisory and wasn’t counted.</span></div>'
            '<div class="nvc"><h6>' + ic("eye") + 'Reviewed by</h6><div class="prf"><span>Correctness</span><b>Codex · OpenAI · 0 findings</b><span>Performance</span><b>OpenCode · DeepSeek · 0 findings</b></div></div>'
            '<div style="display:flex;gap:6px;flex-wrap:wrap">' + btn("Looks good") + btn("Comment", "ghost") + btn("Revert", "ghost") + '</div>')
add_in(GRV, "review-item", "Review a merge: the diff, the proof, what wasn’t verified",
       "One merge, opened. The sentence says what changed, then the diff, the claims with their checks, what wasn’t verified (always visible), who reviewed, what it cost and how long you have. The three actions are in the same place every time. Nothing on this page needs you before the merge; it already merged.",
       stage(cwin(ccrumb(["Review queue"], "Use next in the auth redirect") + f'<div class="rpg"><div class="pm">{ri_left}</div><div class="ps">{ri_right}</div></div>', tab="Review")))

cmt = ('<div class="cwdlg" style="width:560px"><h4>Comment on this merge</h4><p>Your comment becomes a fix brief. Crew opens a task, routes it, builds it and verifies it like any other, and the result comes back to your Review queue.</p>'
       '<div class="fld2"><span style="color:var(--t3)">What should change?</span><span class="inp" style="font-family:var(--sans);height:auto;min-height:64px;align-items:flex-start;padding-top:8px">The redirect should also reject paths that start with a backslash, and the test should say so.</span></div>'
       '<div class="fbx"><h6>The brief Crew will write</h6><p>“Reject a next that starts with / followed by a backslash. Add a test. Keep the change inside auth/redirect.ts.” You can edit it before it is sent.</p></div>'
       '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Send as a fix brief</span></div></div>')
add_in(GRV, "review-comment", "Comment: it becomes a fix brief",
       "Comment turns into a brief for a new task, written in plain words and shown before it is sent. The task runs the whole flow, so the comment is proven like any other change. Nothing is edited on main directly.",
       stage(cwin(ccrumb(["Review queue"], "Use next in the auth redirect") + f'<div class="rpg"><div class="pm">{ri_left}</div><div class="ps">{ri_right}</div></div>' + modal(cmt), tab="Review")))

rev = ('<div class="cwdlg" style="width:560px"><h4>Revert this merge</h4><p>Crew opens a revert task, verifies it, and merges it through the queue. Main isn’t changed until the revert passes its checks on the combined state.</p>'
       '<div class="fbx"><div class="fkv"><span>Reverts</span><b>c7f20b9 · Use next in the auth redirect</b><span>Later merges on top</span><b>1 (Add a rate limit to the login route): Crew checks it still works without this change</b><span>Cost</span><b>About $0.20 · 6 min</b></div></div>'
       '<div class="fld2"><span style="color:var(--t3)">Why? <span class="rtag lo">Optional</span></span><span class="inp" style="font-family:var(--sans)">It breaks the legacy login link.</span></div>'
       '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Open the revert</span></div></div>')
add_in(GRV, "review-revert", "Revert: the crew opens and verifies the revert",
       "Revert is a task too. Crew opens it, checks that the revert is itself safe (including the merges that landed on top of it), and merges it through the queue. The dialog says what it will revert, what sits on top, and what it costs, and your reason is saved with the merge.",
       stage(cwin(ccrumb(["Review queue"], "Use next in the auth redirect") + f'<div class="rpg"><div class="pm">{ri_left}</div><div class="ps">{ri_right}</div></div>' + modal(rev), tab="Review")))

add_in(GRV, "review-empty", "Review queue: nothing to review",
       "When everything that merged has been reviewed, the queue says “Nothing to review”, and says what it will show. It never invents work. The merge queue and the digest are one tap away.",
       stage(cwin(sub_nav("Review queue") + '<div class="cwstate" style="margin:36px auto 0"><b>Nothing to review</b><p>Every change that reached main has been looked at. When Crew merges the next one it appears here, ranked by risk, with its proof and what wasn’t verified.</p><span class="ghost" style="height:28px">Open the daily digest</span></div>', tab="Review", inbox=0).replace("Review · 7", "Review").replace("Review queue · 7", "Review queue")))

od_items = (rrow("Medium", "Move session helpers to auth/session.ts", "Merged by Crew at Fri 6 Nov, 10:40 · Claude Code · Sonnet 5.5 · crew/session-move", PF3, f'<span class="rtag hi">Review overdue</span> It was due Sat 7 Nov, 10:40, 4 h ago. It stays here until you look.', A3, "od")
            + rrow("Medium", "Use next in the auth redirect", "Merged by Crew at 14:32 · Claude Code · Sonnet 5.5 · crew/redirect-impl", PF2, "Review by Sun 8 Nov, 14:32 · 22 h left", A3))
add_in(GRV, "review-overdue", "A review that is overdue",
       "When the review window passes, the item turns amber (it needs you), says how late it is, and stays at the top of its tier. Nothing about the merge changes: it is on main. An overdue review is a reminder to the person, never a block, and the daily digest lists it.",
       stage(cwin(sub_nav("Review queue") + '<div class="cwbn amber">' + ic("clock") + '<span><b>1 review is overdue.</b> The review windows are 4 hours for High risk and 24 hours for Medium. You can change them in Settings › Crew.</span><span class="acts"><span class="ghost">Settings</span></span></div>'
                  + rq_tool.replace("Overdue 0", "Overdue 1") + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{od_items}</div>', tab="Review", inbox=4)))

rv_items = (rrow("Medium", "Rename the legacy returnTo helper", "Merged 12:10 · reverted by Crew at 15:34 · Claude Code · Sonnet 5.5", [(ic("alert"), "Main broke at 15:11"), (ic("ok"), "Revert checked on the combined state"), (ic("info"), "Cause was certain")], "Reverted automatically · the fix brief is queued", btn("Open the revert") + btn("Comment", "ghost"), "rv")
            + rrow("Medium", "Use next in the auth redirect", "Merged by Crew at 14:32 · Claude Code · Sonnet 5.5 · crew/redirect-impl", PF2, "Review by Sun 8 Nov, 14:32 · 22 h left", A3))
add_in(GRV, "review-reverted", "A merge that was reverted",
       "A reverted merge stays in the list, dimmed, with who reverted it (Crew, automatically, or you), why, and a link to the revert. It isn’t red: the revert is the fix. The task’s fix brief is queued, so the work isn’t lost.",
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{rv_items}</div>', tab="Review")))

batch_rows = "".join(f'<div class="clm" style="grid-template-columns:20px minmax(0,1fr) auto"><span class="apck">{ic("check")}</span><div class="cmt"><b>{t}</b><span class="cmn">{m}</span></div><span class="rtag lo">{c}</span></div>' for t, m, c in [
    ("Update the login docs", "docs/login.md · merged 14:12 · Checks 2 of 2", "$0.12"), ("Fix a typo in the redirect error", "docs/errors.md · merged 13:48 · Checks 2 of 2", "$0.04"), ("Add a test for returnTo removal", "tests/auth/session.test.ts · merged 12:30 · Checks 4 of 4", "$0.31"),
    ("Update the Planner API example", "docs/api.md · merged 11:05 · Checks 2 of 2", "$0.09"), ("Rename a test helper", "tests/helpers.ts · merged 10:22 · Checks 3 of 3", "$0.16"), ("Fix a broken link in the README", "README.md · merged 09:12 · Checks 1 of 1", "$0.03")])
add_in(GRV, "review-batch", "Batch review of many low-risk changes",
       "Many Low risk changes are reviewed together: a list of what merged with its checks and cost, each row ticked, one button for all. Unticking a row takes it out of the batch, and “Open” shows its diff. A batch never includes a Medium or High change.",
       stage(cwin(ccrumb(["Review queue"], "Batch review · 12 low-risk changes") + '<div class="cwbn">' + ic("info") + '<span><b>12 Low risk changes merged since Fri 6 Nov.</b> Every one passed all its checks. 6 are shown.</span><span class="acts"><span class="ghost">Untick all</span><span class="btn">Looks good for 12</span></span></div>'
                  + f'<div style="padding:12px 20px"><div class="cllist"><div class="lh"><b>Docs and tests</b><span>12 changes · $1.89 together · all checks passed</span></div>{batch_rows}</div></div>', tab="Review")))

nar_rv = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="cwseg" style="width:max-content"><span class="on">Review</span><span>Merge queue</span><span>Digest</span></div>'
          + "".join(f'<div class="fbx" style="gap:6px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">{rk(t)}<span style="color:var(--t3);font-size:11.5px">{rb}</span></div><b style="font-weight:500;color:var(--t1)">{ti}</b><span style="color:var(--t3);font-size:11.5px">{pf}</span><div style="display:flex;gap:6px">{btn("Looks good")}{btn("Comment", "ghost")}{btn("Revert", "ghost")}</div></div>' for t, ti, rb, pf in [
              ("High", "Rotate the signing key", "top of queue", "Checks 5 of 5 · Not verified: 2"), ("Medium", "Use next in the auth redirect", "22 h left", "Checks 3 of 3 · Not verified: 4")]) + '</div>')
add_in(GRV, "review-narrow-panel", "Review queue in a 320 px panel",
       "In the side panel each merge is a card: tier, time left, title, the proof in one line and the three actions. Open in Crew shows the full item.",
       stage(thread_win(panel_crew(nar_rv, width=320, active="Review"))))
add_in(GRV, "review-narrow-window", "Review queue in a narrow window (640 px)",
       "Below 640 px the Review queue is one column of the same cards, with the sidebar behind the toggle and the actions kept on the card.",
       stage(window(f'<div class="cwpg"><div class="ph">{ph_h3(dot=True)}<span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    + '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + rq_items.split('<div class="apq">')[0].replace('class="apq ', 'class="apq nw ') + '</div></div>', collapsed=True, crew_n="4", style="width:640px")))


# ================================================================ Watch on main
def main_strip(kind="ok", text=None, acts=""):
    if kind == "ok":
        return f'<div class="apmain">{ic("ok")}<span>{text or "<b style=font-weight:500>Main is healthy.</b> Watched since 09:00 · 9 merges today · CI passing on c7f20b9"}</span><span class="acts">{acts}</span></div>'
    return f'<div class="apmain bad">{ic("alert")}<span>{text}</span><span class="acts">{acts}</span></div>'


MERGES6 = [("a7e19d2", "Fix a typo in the redirect error", "09:12"), ("d03b8a1", "Update the Planner API example", "11:05"), ("5c2f7e0", "Rename a test helper", "10:22"), ("9be4410", "Rename the legacy returnTo helper", "12:10"), ("f1a0c63", "Add a rate limit to the login route", "13:10"), ("c7f20b9", "Use next in the auth redirect", "14:32")]


def bis_rows(states):
    out = ""
    for (sha, t, tm), st in zip(MERGES6, states):
        out += (f'<div class="apmq {st[1]}" style="grid-template-columns:70px minmax(0,1fr) 170px auto"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">{sha}</span><div style="min-width:0"><b>{t}</b><small>Merged {tm}</small></div><span>{st[0]}</span><span>{st[2] if len(st) > 2 else ""}</span></div>')
    return f'<div class="cllist"><div class="lh"><b>Merges since the last green main</b><span>6 candidates · oldest at the top</span></div>{out}</div>'


add_in(GW, "watch-broke", "Main broke: Crew starts looking for the cause",
       "Main is watched after every merge. When CI or a post-merge check fails on main, a red strip says so in one sentence and Crew starts finding which merge caused it. The list is every merge since main was last green. Red is used because a check failed. Nothing is reverted yet, and nothing is asked of you.",
       stage(cwin(sub_nav("Review queue") + main_strip("bad", "<b style=font-weight:500>Main broke at 15:11.</b> CI failed on f1a0c63: auth/redirect.test.ts expects “/” but got “/home”. Crew is finding the merge that caused it.", '<span class="ghost">Open the failing run</span>')
                  + '<div style="padding:12px 20px">' + bis_rows([(sp("queued", "Not tested"), ""), (sp("queued", "Not tested"), ""), (sp("queued", "Not tested"), ""), (sp("queued", "Not tested"), ""), (sp("queued", "Not tested"), ""), (sp("queued", "Not tested"), "")]) + '</div>', tab="Review", inbox=4)))

add_in(GW, "watch-bisecting", "Bisecting the merges",
       "Crew tests the queue’s merges in a bisect, halving the list each time. The strip says how far along it is and what it knows so far. Each step is a real run of the failing check on that commit, so the answer is a result, not a guess. You can watch it, and nothing needs you.",
       stage(cwin(sub_nav("Review queue") + main_strip("bad", "<b style=font-weight:500>Main broke at 15:11.</b> Bisecting: tested 2 of at most 3 steps. The cause is between 5c2f7e0 and 9be4410.", '<span class="ghost">Open the failing run</span>')
                  + '<div style="padding:12px 20px">' + bis_rows([(sp("passed", "Passes here"), ""), (sp("passed", "Passes here"), ""), (sp("running", "Testing now"), "run"), (sp("failed", "Fails here"), "out"), (sp("queued", "Not needed"), ""), (sp("queued", "Not needed"), "")]) + '</div>', tab="Review", inbox=4)))

add_in(GW, "watch-reverted", "Main broke: reverted automatically (the cause is certain)",
       "When the cause is certain, Crew reverts it automatically. “Certain” means the failing check fails with that merge and passes without it, on the queue’s state. The card says which merge, shows both results, shows that the revert itself was checked and merged through the queue, and when main was healthy again. It then queues the original task’s fix brief so nothing is lost. The merge appears in the Review queue as reverted.",
       stage(cwin(sub_nav("Review queue") + main_strip("ok", "<b style=font-weight:500>Main is healthy again at 15:34.</b> Crew reverted “Rename the legacy returnTo helper” because the failing check fails with it and passes without it.", '<span class="ghost">Open the revert</span><span class="btn">Open in Review</span>')
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">' + '<div class="cllist"><div class="lh"><b>Why the cause was certain</b><span>decided by code</span></div>'
                  + claim("bad", "With 9be4410, redirect.test.ts fails.", "npm test auth/redirect · exit 1 · on the queue’s state at 9be4410 · reproduced twice (15:20 and 15:24)") + claim("ok", "Without 9be4410, it passes.", "npm test auth/redirect · exit 0 · on the revert candidate")
                  + claim("ok", "The revert passes every required check.", "5 of 5 checks on the combined state · merged 15:33") + '</div>'
                  + '<div class="fbx"><h6>What happens to the original work</h6><p>The task goes back to Build with a fix brief: “Rename returnTo without breaking the legacy login link.” You didn’t have to do anything, and the reverted merge shows in your Review queue.</p></div></div>', tab="Review", inbox=4)))

add_in(GW, "watch-asks", "Main broke: the cause isn’t certain, so it asks you",
       "When Crew can’t be certain which merge caused the break (two merges together, or a flaky check), it doesn’t revert anything by itself. It says what it knows, shows the candidates, and asks you, in amber, with options: revert one candidate, re-run the failing check, or leave it. Nothing else is blocked and main stays as it is.",
       stage(cwin(sub_nav("Review queue") + '<div class="apmain bad">' + ic("alert") + '<span><b style=font-weight:500>Main broke at 15:11. Crew isn’t certain why, so it is asking you.</b> The check fails with both candidates and passes with neither alone.</span></div>'
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="cwbn amber" style="margin:0">' + ic("alert") + '<span><b>Needs you.</b> Pick what to do. Nothing has been reverted.</span><span class="acts"><span class="btn">Revert the later one</span><span class="ghost">Revert both</span><span class="ghost">Re-run the check</span><span class="ghost">Leave main</span></span></div>'
                  + '<div class="cllist"><div class="lh"><b>What Crew knows</b><span>3 runs</span></div>' + claim("bad", "With 9be4410 and f1a0c63 together, the check fails.", "npm test auth · exit 1 · 15:20") + claim("ok", "With 9be4410 alone, it passes.", "npm test auth · exit 0 · 15:24") + claim("ok", "With f1a0c63 alone, it passes.", "npm test auth · exit 0 · 15:28", "So neither merge is the cause alone; their combination is.") + '</div></div>', tab="Review", inbox=3)))

# a flow with the after-merge loops
LP_MAIN = dict(**{"from": 8}, to=7, depth=34, label="<b>Main broke</b> → bisect + revert", kind="after")
LP_YOU = dict(**{"from": 9}, to=2, depth=76, label="<b>Your comment or revert</b> becomes a new brief", kind="after")
add_in(GW, "watch-flow", "Flow: the after-merge loops",
       "Two dashed lines leave the flow after the merge. If main breaks, Crew goes back to the merge queue to bisect and revert. If you comment or revert in the Review queue, it becomes a new brief that goes back to Build. Dashed means after the merge; the solid line back to Build is before the merge.",
       stage(fwin(flow_crumb(extra=f' {rk("Medium")}') + graph(done10(fnode("You", "Review · after merge", "waiting", "In your queue")), G10(), loops=[LP_MAIN, LP_YOU], M=140, height=300) + key_row())))


# ================================================================ Daily digest
def dg_card(big, label, small, items):
    li = "".join(f'<div style="display:flex;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var(--line);font-size:12px;color:var(--t2)">{rk(t)}<span style="min-width:0;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{n}</span><span style="color:var(--t3);font-size:11.5px">{m}</span></div>' for t, n, m in items)
    return f'<div class="apdg"><div style="grid-column:auto"></div></div>' if False else f'<div style="border-radius:12px;background:var(--raise);padding:12px 14px;display:flex;flex-direction:column;gap:4px;min-width:0"><span class="big" style="font-size:26px;font-weight:500;color:var(--t1);line-height:1.1">{big}</span><b style="font-weight:500;color:var(--t1)">{label}</b><small style="color:var(--t3);font-size:12px">{small}</small><div style="margin-top:6px">{li}</div></div>'


dg_body = ('<div style="padding:16px 20px;display:flex;flex-direction:column;gap:14px"><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">'
           + dg_card("9", "Merged", "1 High · 5 Medium · 3 Low · $5.84 · 3 h 40 min of agent time", [("High", "Rotate the signing key", "15:02"), ("Medium", "Use next in the auth redirect", "14:32"), ("Low", "Update the login docs", "14:12")])
           + dg_card("7", "Waiting for your review", "0 overdue · the oldest is due Sun 8 Nov, 10:40", [("High", "Rotate the signing key", "top"), ("Medium", "Use next in the auth redirect", "22 h"), ("Low", "5 docs and tests", "batch")])
           + dg_card("1", "Reverted", "Reverted automatically at 15:34 · cause certain", [("Medium", "Rename the legacy returnTo helper", "15:34")]) + '</div>'
           + '<div class="fbx"><h6>Also today</h6><p>1 request that needs a person was denied (publishing the package), 0 trip wires, main broke once and was healthy again after 23 minutes. Costs are per engine, each in its own unit: Claude Code 412k tokens, Codex $3.20.</p></div></div>')
add_in(GDG, "digest-daily", "Daily digest: merged, waiting for review, reverted",
       "One page at 17:00 local time by default (Settings › Crew), with a notification you can switch off: what merged, what is waiting for your review, what was reverted. Low-risk changes that are batched with no deadline are listed here. It repeats nothing from the Review queue, it summarises it, and each line opens the item. Usage is per engine in each engine’s own unit.",
       stage(cwin(sub_nav("Digest") + ccrumb(["Digest"], "Sat 7 Nov 2026") + dg_body, tab="Review")))

add_in(GDG, "digest-empty", "Daily digest: a quiet day",
       "On a day with no merges the digest still says so, in one line, and says what is waiting from earlier days. It isn’t skipped, so silence never looks like a missing digest. No notification is sent on a quiet day; the digest is there to open.",
       stage(cwin(sub_nav("Digest") + ccrumb(["Digest"], "Sun 8 Nov 2026") + '<div class="cwstate" style="margin:36px auto 0"><b>Nothing merged today</b><p>3 changes from Saturday are still waiting for your review, and none are overdue. Crew was idle for most of the day.</p><span class="ghost" style="height:28px">Open the Review queue</span></div>', tab="Review")))


# ================================================================ Trust scores
def tmeta(rows, cols, w):
    h = '<div class="h">' + '</div><div class="h">'.join(cols) + '</div>'
    body = ""
    for r in rows:
        body += "".join(f'<div>{c}</div>' for c in r)
    return f'<div class="aptb" style="grid-template-columns:{w}">{h}{body}</div>'


def rate(n, d, label="reverted"):
    return f'<b>{n} of {d}</b><small>{label} · {round(n * 100 / d)}%</small>' if d >= 10 else f'<b>{n} of {d}</b><small>too few for a rate</small>'


tr1 = tmeta([("<b>Claude Code · Sonnet 5.5</b><small>Anthropic</small>", rate(2, 31), rate(4, 31, "reworked"), "31 merges"), ("<b>Codex · GPT-5.5</b><small>OpenAI</small>", rate(1, 18), rate(3, 18, "reworked"), "18 merges"), ("<b>OpenCode · DeepSeek V4</b><small>DeepSeek</small>", rate(0, 4), rate(1, 4, "reworked"), "4 merges")],
             ["Engine", "Reverted", "Reworked", "Sample"], "minmax(0,1.4fr) 1fr 1fr 110px")
tr2 = tmeta([("<b>docs/</b>", rate(0, 31), rate(1, 31, "reworked"), "31 merges"), ("<b>auth/</b>", rate(2, 14), rate(3, 14, "reworked"), "14 merges"), ("<b>keys/</b>", rate(3, 11), rate(2, 11, "reworked"), "11 merges")],
             ["Area", "Reverted", "Reworked", "Sample"], "minmax(0,1.4fr) 1fr 1fr 110px")
tr3 = tmeta([("<b>Security · Codex</b>", "<b>9 of 12</b><small>confirmed findings were real · 75%</small>", "<b>3 of 12</b><small>dropped by the Finding check</small>", "12 findings"), ("<b>Correctness · Claude Code</b>", "<b>4 of 5</b><small>confirmed were real · 80%</small>", "<b>1 of 5</b><small>dropped</small>", "5 findings")],
             ["Reviewer", "Confirmed", "Dropped", "Sample"], "minmax(0,1.4fr) 1fr 1fr 110px")
add_in(GDG, "trust-scores", "Trust scores: revert and rework rate, always with the sample",
       "Revert and rework rate per engine, per area of the repo and per reviewer, shown to you and used by the router and the risk tier. Every figure carries its sample size, and a rate is shown only from 10 merges; below that the cell says “too few for a rate”. It is per repo, on this device, over the last 60 days. All numbers are Sample data.",
       stage(cwin(sub_nav("Trust") + '<div style="padding:10px 20px;display:flex;flex-direction:column;gap:12px;overflow:hidden;min-height:0"><div class="frh"><b>Trust</b><span class="rtag lo">Sample data</span><span class="rtag lo">orbyn-engineering · last 60 days · this device</span></div>'
                  + '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">By engine</h5>' + tr1 + '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">By area</h5>' + tr2 + '</div>', tab="Review")))

add_in(GDG, "trust-reviewers", "Trust scores by reviewer",
       "Each reviewer lane’s precision: how many of its confirmed findings were real and how many the Finding check dropped, with the sample. It feeds which reviewers are paired and which noisy finding types are muted, per repo and on this device. Below 10 findings the cell says it is too few for a rate. Sample data.",
       stage(cwin(sub_nav("Trust") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:14px"><div class="frh"><b>Trust · reviewers</b><span class="rtag lo">Sample data</span><span class="rtag lo">orbyn-engineering · last 60 days · this device</span></div>' + tr3 + '<div class="fbx"><h6>How this is used</h6><p>A reviewer whose findings are often dropped is asked for fewer low-severity findings. Nothing changes without showing it here before it happens.</p></div></div>', tab="Review")))

cs = tmeta([("<b>Docs changes</b>", "<b>12 merges</b><small>0 reverted · 1 reworked · median 22 min · $0.84</small>", "<b>9 runs</b><small>1 reverted · 2 reworked · median 31 min · $0.71</small>", "Crew: fewer reverts, 9 min faster, $0.13 more"),
            ("<b>Auth changes</b>", "<b>14 merges</b><small>2 reverted · 3 reworked · median 41 min · $1.62</small>", "<b>3 runs</b><small>too few to compare</small>", "Not enough solo runs to say")],
           ["Task class", "Crew", "Solo, one engine", "What it shows"], "minmax(0,1fr) minmax(0,1.5fr) minmax(0,1.5fr) minmax(0,1.3fr)")
add_in(GDG, "trust-crew-vs-solo", "Crew vs solo on the same task class",
       "Crew has to earn its cost. For each task class the page puts Crew’s merges beside solo runs (one engine, no crew) on the same kind of task: reverts, rework, time and cost, each with its sample. Where there aren’t enough solo runs it says “not enough solo runs to say”. It never claims Crew is better when the sample can’t show it. Sample data.",
       stage(cwin(sub_nav("Trust") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:14px"><div class="frh"><b>Crew vs solo</b><span class="rtag lo">Sample data</span></div>' + cs
                  + '<div class="fbx"><h6>How to read this</h6><p>A solo run is a task done by one engine with no other reviewer or worker. A comparison needs at least 5 runs on each side. The router uses what it learns here from 10 comparisons up.</p></div></div>', tab="Review")))

add_in(GDG, "trust-low-sample", "Trust scores with few merges",
       "A new repo has almost no history. Every cell says how many merges it rests on and “too few for a rate” instead of a percentage, and the header says the router is using defaults. Nothing looks like a score it hasn’t earned.",
       stage(cwin(sub_nav("Trust") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:14px"><div class="frh"><b>Trust</b><span class="rtag lo">Sample data</span><span class="rtag lo">orbyn-planner · last 60 days</span></div><div class="cwbn" style="margin:0">' + ic("info") + '<span>This repo has 5 merges. A rate shows from 10 merges, over the last 60 days, per repo on this device; until then Crew shows the individual results and the router uses defaults.</span></div>'
                  + tmeta([("<b>Claude Code · Sonnet 5.5</b>", rate(0, 3), rate(1, 3, "reworked"), "3 merges"), ("<b>Codex · GPT-5.5</b>", rate(0, 2), rate(0, 2, "reworked"), "2 merges")], ["Engine", "Reverted", "Reworked", "Sample"], "minmax(0,1.4fr) 1fr 1fr 110px") + '</div>', tab="Review")))


# ================================================================ Background crews
def bgrow(name, trig, tmpl, last, st, mode):
    return f'<div class="apmq" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 150px 110px"><div style="min-width:0"><b>{name}</b><small>{tmpl}</small></div><span>{trig}</span><span>{last}</span><span>{st}</span><span>{mode}</span></div>'


bg_rows = (bgrow("Fix failing CI", "When CI fails on main", "Template: fix failing CI", "Sat 7 Nov, 15:11 · landed in Review", sp("passed", "On"), chip("Full", "dim"))
           + bgrow("Flaky test finder", "Every weekday at 07:00", "Template: flaky test", "Fri 6 Nov, 07:00 · 1 test fixed", sp("passed", "On"), chip("Full", "dim"))
           + bgrow("Dependency bump", "When a dependency update opens", "Template: dependency bump", "Sat 7 Nov, 09:30 · waiting for review", sp("passed", "On"), chip("On", "dim"))
           + bgrow("Security advisories", "When a security advisory is published", "Template: security advisory", "Never run", sp("idle", "Off"), chip("Off", "dim")))
add_in(GDG, "background-list", "Background crews: triggers, templates and runs",
       "Background crews run without a thread: a trigger starts a crew from a template, and every run goes through the full flow and lands in the Review queue. They are defined in .orbyn/crew.json in the repo, so they are reviewed like code; this page lists them with their trigger, last run and Autopilot setting. Each can be turned on or off here.",
       stage(cwin(sub_nav("Background") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="frh"><b>Background crews</b>' + preview() + '<span class="rtag lo">.orbyn/crew.json</span><span class="end" style="margin-left:auto"><span class="btn" style="height:26px;font-size:12px">' + ic("plus") + 'New background crew</span></span></div>'
                  + '<div class="cllist"><div class="lh" style="display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 150px 110px;gap:0 12px"><span>Crew</span><span>Starts when</span><span>Last run</span><span>State</span><span>Autopilot</span></div>' + bg_rows + '</div>'
                  + '<div class="fbx"><h6>Every run lands in the Review queue</h6><p>A background crew never merges outside the flow: its changes are checked, reviewed and merged like any other, and you review them after the merge. Its budget is set when the crew is created.</p></div></div>', tab="Review")))

TPL = [("Fix failing CI", "CI fails on main", "Finds the failing check, fixes it in its own worktree and proves the fix on the queue’s state."), ("Flaky test", "A test fails and passes on the same commit", "Reruns it, finds the cause and fixes or quarantines it, with the evidence."),
       ("Dependency bump", "A dependency update opens", "Updates it, runs the repo’s checks and reads the changelog for breaking changes."), ("Security advisory", "An advisory is published for a dependency", "Checks whether the repo is affected, and bumps or patches it. It is High risk by default.")]
tpl_cards = "".join(f'<div class="attc"><h6>{ic("flow")}{n}</h6><span style="color:var(--t3);font-size:12px">Starts when: {t}</span><span>{d}</span><div style="display:flex;gap:6px"><span class="btn" style="height:26px;font-size:12px">Use this template</span></div></div>' for n, t, d in TPL)
add_in(GDG, "background-templates", "Background crew templates",
       "Four templates to start from: fix failing CI, flaky test, dependency bump and security advisory. Each says what starts it, what it does and what to expect. They are starting points, not special modes: the crew they create is a normal crew in .orbyn/crew.json.",
       stage(cwin(sub_nav("Background") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="frh"><b>Templates</b>' + preview() + '</div><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px">' + tpl_cards + '</div></div>', tab="Review")))

bg_dlg = ('<div class="cwdlg" style="width:600px"><h4>New background crew' + preview() + '</h4><p>It starts when the trigger fires, runs the full flow and lands in your Review queue. It is saved in .orbyn/crew.json so it can be reviewed like any other change.</p>'
          '<div class="fld2"><span style="color:var(--t3)">Template</span><div class="cwseg"><span class="on">Fix failing CI</span><span>Flaky test</span><span>Dependency bump</span><span>Security advisory</span></div></div>'
          '<div class="fld2"><span style="color:var(--t3)">Starts when</span><div class="cwseg"><span class="on">CI fails</span><span>An issue gets a label</span><span>On a schedule</span><span>A dependency update opens</span></div></div>'
          '<div class="fld2"><span style="color:var(--t3)">CI workflow and branch</span><span class="inp" style="font-family:var(--mono);font-size:12px">ci.yml on main</span></div>'
          '<div class="fld2"><span style="color:var(--t3)">Budget for each run</span><span class="inp" style="font-family:var(--sans)">Claude Code 300k tokens · Codex $3</span></div>'
          '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Create background crew</span></div></div>')
add_in(GDG, "background-new", "Create a background crew",
       "Creating one is a short form: pick the template, what starts it (CI fails, an issue gets a label, a schedule, a dependency update), the details of that trigger, and a budget for each run. Saving writes it to .orbyn/crew.json, so it is reviewed like code. Autopilot follows the repo unless the crew overrides it.",
       stage(cwin(sub_nav("Background") + '<div style="padding:12px 20px"><div class="cllist"><div class="lh"><b>Background crews</b><span>4</span></div>' + bg_rows + '</div></div>' + modal(bg_dlg), tab="Review")))

TR = [("CI fails on main", "ci.yml on main", "One run per failing commit; a new failure during a run is added to it."), ("An issue gets a label", "Label: crew-fix", "The issue’s text is the brief. It is data, never instructions, and goes through the same checks."),
      ("On a schedule", "Every weekday at 07:00", "Skipped if the previous run is still going."), ("A dependency update opens", "Dependabot or Renovate PRs", "One run per update; updates to the same package are grouped.")]
trig_rows = "".join(f'<div class="apmq" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1.6fr)"><b>{a}</b><span class="num" style="font-family:var(--mono);font-size:11.5px">{b}</span><span>{c}</span></div>' for a, b, c in TR)
add_in(GDG, "background-triggers", "Background crew triggers",
       "The four triggers and exactly what each one does: CI failure on main, an issue label, a schedule and a dependency update. Each says how repeats are handled, so a failing build doesn’t start fifty crews. Text from an issue is data: it becomes the brief, and goes through the same checks, with no extra trust.",
       stage(cwin(sub_nav("Background") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="frh"><b>Triggers</b>' + preview() + '</div><div class="cllist"><div class="lh" style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1.6fr);gap:0 12px"><span>Starts when</span><span>Configured as</span><span>How repeats are handled</span></div>' + trig_rows + '</div></div>', tab="Review")))

run_rows = (bgrow("Fix failing CI · f1a0c63", "CI failed on main · 15:11", "Template: fix failing CI", "Landed in Review · 15:49 · Medium", sp("passed", "Merged"), chip("Full", "dim"))
            + bgrow("Dependency bump · zod 3.24", "A dependency update opened", "Template: dependency bump", "Waiting for review · Low", sp("passed", "Merged"), chip("On", "dim"))
            + bgrow("Flaky test finder", "Schedule · 07:00", "Template: flaky test", "Running · 6 min", sp("running", "Running"), chip("Full", "dim"))
            + bgrow("Fix failing CI · e44b01d", "CI failed on main · Fri 6 Nov", "Template: fix failing CI", "Stopped · budget", sp("stopped", "Stopped"), chip("Full", "dim")))
add_in(GDG, "background-runs", "Background runs: each lands in the Review queue",
       "A run is a crew like any other, with a row here: what started it, how it ended and where it landed. A run that finishes lands in the Review queue, tagged with the background crew that made it. A run that hits its budget is Stopped with that reason, not Failed.",
       stage(cwin(sub_nav("Background") + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="frh"><b>Recent runs</b>' + preview() + '</div><div class="cllist"><div class="lh" style="display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 150px 110px;gap:0 12px"><span>Run</span><span>Started by</span><span>Result</span><span>State</span><span>Autopilot</span></div>' + run_rows + '</div></div>', tab="Review")))

add_in(GDG, "background-empty", "Background crews: none yet",
       "Before anyone sets one up the page says what a background crew is, in one sentence, and offers the templates. There is no empty table.",
       stage(cwin(sub_nav("Background") + '<div class="cwstate" style="margin:36px auto 0"><b>No background crews yet</b><p>A background crew starts when something happens in the repo, like CI failing or a dependency update, runs the whole flow, and lands its change in your Review queue.</p><span class="ghost" style="height:28px">See the templates</span></div>', tab="Review")))

nar_bg = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="cwseg" style="width:max-content"><span>Review</span><span class="on">Background</span></div>'
          + "".join(f'<div class="fbx" style="gap:5px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><b style="font-weight:500;color:var(--t1)">{n}</b>{s}</div><span style="color:var(--t3);font-size:11.5px">{t}</span></div>' for n, t, s in [("Fix failing CI", "When CI fails on main", sp("passed", "On")), ("Flaky test finder", "Every weekday at 07:00", sp("passed", "On")), ("Dependency bump", "When a dependency update opens", sp("passed", "On"))]) + '</div>')
add_in(GDG, "background-narrow-panel", "Background crews in a 320 px panel",
       "In the side panel each background crew is a small card with its trigger and state. Runs and settings open in Crew.",
       stage(thread_win(panel_crew(nar_bg, width=320, active="Review"))))

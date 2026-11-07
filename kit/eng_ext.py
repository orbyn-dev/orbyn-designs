"""New Orbyn Engineering screens: Memory, Review gate, Diagrams, Security audit, Inspect, Skills library.
Writes out/eng_ext.json with {groups_html, toc_html, css, icons} for splicing into the existing design."""
from kit import *
import json

def eside(active=None):
    top = [("New thread","edit",None),("Pull requests","pr","2"),("Usage","chart",None),("Scheduled tasks","clock",None)]
    tools = [("Memory","brain","148"),("Review gate","gate",None),("Skills","book","39"),("Diagrams","flow",None),("Security audit","shield",None),("Inspect","cpu",None)]
    h = "".join(nav(l, i, on=(l==active), n=n) for l,i,n in top)
    h += '<div class="grp">Tools</div>' + "".join(nav(l, i, on=(l==active), n=n) for l,i,n in tools)
    h += '<div class="grp">Projects</div>' + nav("orbyn-engineering", sw="#3b82f6", n="1", amber=True) + nav("Fix login redirect", sub=True, n='<i class="spin" aria-label="Working"></i>') + nav("orbyn-planner", sw="#16a34a")
    return side([h], search="Search or ask", bottom=nav("Settings","gear"))

def ew(crumb, body, active=None, panel=None):
    if panel:
        body = f'<div style="display:grid;grid-template-columns:minmax(0,1fr) 340px;flex:1;min-height:0"><div style="display:flex;flex-direction:column;min-width:0;min-height:0">{body}</div><div class="panel" style="width:auto">{panel}</div></div>'
    return win(crumb, body, sidebar=eside(active))

# ---------- Memory ----------
mem_rows = [
 ("Run the cleanup report before creating a worktree", "orbyn-engineering · project", "Claude", "2 Nov", status("Approved","ok")),
 ("Public answers on GitHub are always in English", "Personal", "Codex", "28 Oct", status("Approved","ok")),
 ("Planner sync uses change tokens per zone, not timestamps", "orbyn-planner · project", "Claude", "Today", status("Needs you","warn")),
 ("Never empty the Trash; cleanup only moves files there", "orbyn-engineering · project", "You", "21 Oct", status("Approved","ok")),
 ("Effort capped at medium on Sonnet", "Personal", "Claude", "19 Oct", status("Stale","planned")),
]
def memtable():
    return '<div class="tbl" style="padding:0 28px">' + '<div class="mem" style="min-height:26px;color:var(--t4);font-size:11.5px;border-top:0"><span>Memory</span><span>Saved by</span><span>When</span><span></span></div>' + "".join(
        f'<div class="mem"><div><span class="t">{t}</span><small>{s}</small></div><span class="t3">{b}</span><span class="t3">{w}</span><span>{st}</span></div>' for t,s,b,w,st in mem_rows) + '</div>'

memory = ew("Memory", ph("Memory", "148 entries · synced on 2 machines", ghost("Export") + btn("Add memory","plus")) +
 '<div class="filters"><span class="segx"><span class="on">All</span><span>This project</span><span>Personal</span></span><span class="pill">Any agent</span><span class="pill" style="margin-left:auto">' + ic("search") + 'Search memory</span></div>' +
 f'<div style="padding:0 28px 10px"><div class="ask"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">Claude wants to save 1 lesson</span><span class="why">“Planner sync uses change tokens per zone, not timestamps”</span><div class="acts">{ghost("Discard", kind="ghost sm")}{btn("Save", kind="btn sm")}</div></div></div>' + memtable(), "Memory")

mem_detail = ew("Memory", ph("Run the cleanup report before creating a worktree", "orbyn-engineering", ghost("Edit","edit") + ghost("Forget","trash")) + f'''
<div class="cols"><div class="blk"><div class="bh"><b>Lesson</b></div><p class="t2" style="margin:0;line-height:1.7">Before creating a worktree, run the cleanup report and apply it when disk is low. It only moves finished worktrees to the Trash.</p>
<div class="bh" style="padding-top:16px"><b>Why</b></div><p class="t2" style="margin:0;line-height:1.7">Disk ran under 5% twice in October and builds failed mid-way.</p>
<div class="bh" style="padding-top:16px"><b>Found by</b><span>Last 30 days</span></div>{kv("Claude on MacBook Air","12 times")}{kv("Codex on Mac mini","4 times")}{kv("Claude Desktop through MCP","1 time")}</div>
<div class="blk"><div class="bh"><b>Details</b></div>{kv("Scope","Project")}{kv("Saved by","Claude, approved by you")}{kv("Saved","2 Nov 2026")}{kv("Checked against code","Today")}{kv("Sync","Encrypted · 2 machines")}
<div class="banner" style="margin-top:12px">{ic("lock")}The server stores this encrypted and can’t read it.</div></div></div>''', "Memory")

mem_forget = ew("Memory", ph("Memory", "148 entries") + memtable() + f'<div class="scrim"><div class="dlg" style="width:420px"><h4>Forget this memory?</h4><p>“Effort capped at medium on Sonnet” is removed from both machines. Agents won’t find it again. You can undo for 10 seconds.</p><div class="acts">{ghost("Cancel")}{btn("Forget", kind="danger")}</div></div></div>', "Memory")

mem_states = ew("Memory", f'''<div class="grid3" style="padding:28px;gap:16px;flex:1">
<div class="card" style="justify-content:center;gap:10px"><b style="font-weight:500;font-size:15px">No memories yet</b><span class="t3">When you tell an agent to remember something, or approve a lesson it suggests, it shows here. Nothing is saved without you.</span>{ghost("Add memory","plus")}</div>
<div class="card" style="justify-content:center;gap:10px">{ic("cloudoff")}<b style="font-weight:500">Not synced</b><span class="t3">This machine is offline. Memory works locally; 2 entries will sync later.</span>{status("Offline","neutral")}</div>
<div class="card" style="justify-content:center;gap:10px">{ic("plug")}<b style="font-weight:500">MCP server</b><span class="t3">Outside tools can read memory through <span class="code">orbyn-memory</span> when you grant them.</span>{kv("Status",status("Running","ok"))}{ghost("Manage grants")}</div></div>''', "Memory")

# ---------- Review gate ----------
gate_panel = f'''<div class="ptabs"><span class="ptab on">{ic("gate")}Review gate</span><span class="ptab">{ic("diff")}Diff</span></div><div class="pbody" style="padding:0 14px;gap:10px">
<div style="display:flex;gap:8px;align-items:center">{status("Changes requested","warn")}<span class="t3" style="font-size:12px">3 findings · 41s</span></div>
{''.join(f'<div class="card" style="gap:4px"><span class="sev {c}">{ic(i)}{s}</span><span style="color:var(--t1)">{t}</span><span class="mono t3">{f}</span></div>' for c,i,s,t,f in [
 ("high","alert","High","Redirect target is not checked against allowed hosts","web/src/auth/callback.ts:42"),
 ("med","info","Medium","Token is logged at debug level","web/src/auth/session.ts:118"),
 ("low","info","Low","Test name doesn’t match the behaviour","web/test/auth.test.ts:9")])}
<div style="display:flex;gap:6px">{ghost("Commit anyway")}{btn("Ask the agent to fix")}</div></div>'''
gate = ew("Fix login redirect", f'''<div class="hdr"><span class="ttl">Fix login redirect</span><span class="hm">{ic("branch")}fix/login-redirect</span><span class="status" style="margin-left:auto">{status("Reviewing","info")}</span></div>
<div class="tl"><div class="col"><div class="you">Commit this and open a PR.</div><div class="steps"><div class="step">{ic("check2")}Staged 4 files</div><div class="step">{ic("gate")}Review gate ran before the commit</div><div class="step" style="color:var(--amber)">{ic("alert")}3 findings, 1 high</div></div>
<div class="say">The gate found an open redirect in <span class="code">callback.ts</span>. I haven’t committed. Want me to fix it first?</div></div></div>
<div class="ecomp"><span class="phd">Reply</span></div>''', None, gate_panel)

gate_settings = ew("Settings", ph("Settings · Review gate", "Runs before every commit an agent makes") + '<div class="pad" style="max-width:720px">' +
 srow("Run before commits", "Agents can’t commit until the gate passes or you say so.", tgl(True)) +
 srow("Block on", "The lowest finding that stops a commit.", '<span class="segx"><span>Low</span><span>Medium</span><span class="on">High</span></span>') +
 srow("Reviewer", "Your own agent reviews; nothing leaves this machine.", '<span class="sel">Claude · Sonnet 5.5' + ic("down") + '</span>') +
 srow("Also as a CLI", "<span class='code'>grove review</span> runs the same gate in a terminal or CI.", ghost("Copy command","copy", kind="ghost sm")) +
 srow("Skip for", "Paths the gate never reviews.", '<span class="mono t3">docs/**, *.md</span>') + '</div>', "Review gate")

gate_states = ew("Review gate", ph("Review gate", "Last 7 days") + f'''<div class="pad"><div class="grid4">{''.join(f'<div class="stat"><small>{k}</small><b>{v}</b></div>' for k,v in [("Reviews","64"),("Passed","51"),("Blocked","9"),("Overridden","4")])}</div>
<div class="tbl">{''.join(f'<div class="tr" style="grid-template-columns:minmax(0,1fr) 160px 120px 110px"><span>{t}</span><span class="mono t3">{b}</span><span class="t3">{w}</span><span>{s}</span></div>' for t,b,w,s in [("Fix login redirect","fix/login-redirect","2 min ago",status("Blocked","warn")),("Project icon picker","feat/icon-picker","1 h ago",status("Passed","ok")),("Usage cost filters","feat/usage-filters","Yesterday",status("Overridden","neutral")),("Calendar feed token","fix/feed-token","Yesterday",status("Couldn’t run","err"))])}</div>
<div class="banner err">{ic("alert", style="color:var(--red)")}One review couldn’t run: the reviewer model was signed out. Sign in again in Providers.<div class="end">{ghost("Open Providers", kind="ghost sm")}</div></div></div>''', "Review gate")

# ---------- Skills ----------
skills = ew("Skills", ph("Skills", "39 built in · 2 from this project", ghost("Check for updates","refresh")) +
 '<div class="filters"><span class="pill on">All</span><span class="pill">Engineering</span><span class="pill">Design</span><span class="pill">Creative</span><span class="pill">Security</span><span class="pill">Project</span><span class="pill" style="margin-left:auto">' + ic("search") + 'Search skills</span></div>' +
 '<div class="pad" style="padding-top:0"><div class="skl">' + "".join(f'<div class="skc"><b>{n}</b><span>{d}</span><div style="margin-top:auto;display:flex;gap:6px">{s}</div></div>' for n,d,s in [
  ("orbyn-workflow","Routes work through investigation, design, build and checks.",status("Built in","neutral",False)),
  ("architect","Data shapes, interfaces, ownership and module boundaries.",status("Built in","neutral",False)),
  ("tdd","Focused contract tests and failing-first regressions.",status("Built in","neutral",False)),
  ("orbyn-security-audit","Threat model or local source audit, read-only.",status("Built in","neutral",False)),
  ("stack-diagram","Architecture diagrams from a described stack.",status("Built in","neutral",False)),
  ("reflect","Remember and forget approved engineering memory.",status("Built in","neutral",False)),
  ("orbyn-ui-design","Product UI and UX across web, desktop and phone.",status("Built in","neutral",False)),
  ("planner-release","This project’s release checklist.",status("Project","beta",False)),
  ("orbyn-upstream-review","Freshness of external code and skills.",status("Update ready","info"))]) + '</div></div>', "Skills")

skill_detail = ew("Skills", ph("tdd", "Built in · v2026.11 · MIT", ghost("Open folder") + btn("Use in a new thread")) + f'''<div class="cols"><div class="blk"><div class="bh"><b>What it does</b></div><p class="t2" style="margin:0;line-height:1.7">Designs focused contract tests and failing-before regressions. Used when you ask for TDD, model checking or verification drift.</p>
<div class="bh" style="padding-top:16px"><b>Used in</b><span>Last 30 days</span></div>{kv("Threads","23")}{kv("Most often with","architect, orbyn-workflow")}</div>
<div class="blk"><div class="bh"><b>Files</b></div><div class="tree"><div class="on">{ic("doc")}SKILL.md</div><div>{ic("folder")}references</div><div style="padding-left:20px">{ic("doc")}contract-tests.md</div><div style="padding-left:20px">{ic("doc")}model-checking.md</div><div>{ic("doc")}provenance.json</div></div></div></div>''', "Skills")

# ---------- Diagrams ----------
def dnode(x,y,t,s): return f'<div class="dn" style="left:{x}px;top:{y}px">{t}<small>{s}</small></div>'
dsvg = '<svg width="660" height="330" style="position:absolute;left:0;top:0" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.3" opacity=".45"><path d="M150 70 H250"/><path d="M380 70 H470"/><path d="M315 95 V190"/><path d="M380 215 H470" stroke-dasharray="4 4"/><path d="M150 215 H250"/></g></svg>'
diagram_canvas = f'<div class="dgm"><div style="position:relative;width:660px;height:330px;color:var(--t2)">{dsvg}<div class="dg" style="left:230px;top:20px;width:170px;height:260px">orbyn-engine</div>{dnode(20,48,"Planner web","Svelte")}{dnode(250,48,"Sync server","Rust · axum")}{dnode(470,48,"Postgres","zones, change tokens")}{dnode(250,190,"Keychain","WebAssembly")}{dnode(470,190,"Push relay","silent push")}{dnode(20,190,"Planner phone","Tauri")}</div></div>'
diagrams = ew("Diagrams", ph("Planner sync architecture", "From the code · orbyn-planner, orbyn-engine", ghost("Export SVG","download") + btn("Regenerate","refresh")) +
 '<div class="filters"><span class="segx"><span class="on">Architecture</span><span>Sequence</span><span>States</span></span><span class="pill">Calls</span><span class="pill">Data</span><span class="pill">Events</span></div>' + diagram_canvas +
 '<div class="ecomp" style="margin:0 28px 18px"><span class="phd">Describe a change, like “show what happens when a phone comes back online”</span></div>', "Diagrams")

diagrams_new = ew("Diagrams", ph("New diagram") + f'''<div class="pad" style="max-width:720px">
<div class="sugg"><span>{ic("flow")}From the code in this project</span><span>{ic("edit")}From a description</span><span>{ic("activity")}A sequence for one request</span><span>{ic("layers")}States of one record</span></div>
{field("Describe it", "How a lesson saved in Claude reaches Codex on another machine", state="focus")}
<div class="steps"><div class="step"><i class="spin"></i>Reading 14 files in orbyn-engine/memory</div><div class="step">{ic("check2")}Found 6 components and 9 calls</div></div>
<div class="banner">{ic("info")}Diagrams are drawn from the code each time. Edits you make to labels are kept when you regenerate.</div></div>''', "Diagrams")

# ---------- Security audit ----------
audit = ew("Security audit", ph("Security audit", "orbyn-planner · ran 12 min ago · read-only", ghost("Export report","download") + btn("Run again","refresh")) + f'''
<div class="grid4" style="padding:4px 28px 0">{''.join(f'<div class="stat"><small>{k}</small><b style="{c}">{v}</b></div>' for k,v,c in [("High","1","color:var(--red)"),("Medium","3",""),("Low","5",""),("Checked","412 files","")])}</div>
<div class="pad"><div class="tbl">
<div class="tr h" style="grid-template-columns:90px minmax(0,1fr) 230px 120px"><span>Severity</span><span>Finding</span><span>Where</span><span>Status</span></div>
{''.join(f'<div class="tr" style="grid-template-columns:90px minmax(0,1fr) 230px 120px"><span class="sev {c}">{s}</span><span>{t}</span><span class="mono t3">{w}</span><span>{st}</span></div>' for c,s,t,w,st in [
 ("high","High","Share link token is guessable (8 characters, no rate limit)","api/src/share.rs:57",status("Open","warn")),
 ("med","Medium","Calendar feed URL can be reused after revoke","api/src/feeds.rs:201",status("Fixing","info")),
 ("med","Medium","Session cookie missing SameSite","web/src/hooks.server.ts:12",status("Open","warn")),
 ("med","Medium","Dependency with a known advisory","Cargo.lock · time 0.3.20",status("Open","warn")),
 ("low","Low","Verbose error reveals table names","api/src/errors.rs:33",status("Accepted","neutral"))])}
</div></div>''', "Security audit")

audit_detail = ew("Security audit", ph("Share link token is guessable", "High · api/src/share.rs:57", ghost("Accept risk") + btn("Fix in a new thread")) + f'''<div class="cols"><div class="blk">
<div class="bh"><b>What’s wrong</b></div><p class="t2" style="margin:0;line-height:1.7">Share tokens are 8 random characters and the endpoint has no rate limit, so someone could try every token in about a day.</p>
<div class="hunk"><div class="hh">api/src/share.rs</div><div><span>56</span><span></span>let token = nanoid!(8);</div><div class="del"><span>57</span><span>−</span>let link = format!("/s/{{token}}");</div></div>
<div class="bh" style="padding-top:12px"><b>How to fix</b></div><p class="t2" style="margin:0;line-height:1.7">Use 22 characters from a secure source, and limit tries per IP.</p></div>
<div class="blk"><div class="bh"><b>Evidence</b></div>{kv("Found by","orbyn-security-audit")}{kv("Checked by","A second agent, independently")}{kv("Confidence","High")}{kv("First seen","Today")}<div class="banner" style="margin-top:12px">{ic("lock")}The audit only reads. It never runs your code or changes files.</div></div></div>''', "Security audit")

audit_run = ew("Security audit", f'''<div class="empty"><h4>Audit orbyn-planner</h4><p>A read-only review of this project, with a report you can keep. Nothing leaves this machine.</p>
<div style="display:flex;flex-direction:column;gap:8px;width:420px"><div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Threat model</b><small>What could go wrong, from the design. About 5 minutes.</small></div></div><div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Source audit</b><small>Every file, with line-level findings. About 20 minutes.</small></div></div></div>
<div style="display:flex;gap:8px;align-items:center">{btn("Start audit")}<span class="t3" style="font-size:12px">Runs on your Claude · uses about 2M tokens</span></div></div>''', "Security audit")

# ---------- Inspect ----------
inspect = ew("Inspect", ph("Inspect", "Orbyn Planner.app · 1.2.0 · arm64", ghost("Open another") + btn("Ask about it")) + f'''
<div class="tabsu"><span class="on">Overview</span><span>Strings</span><span>Symbols</span><span>Network</span><span>Hex</span></div>
<div class="cols"><div class="blk"><div class="bh"><b>What’s inside</b></div>{kv("Kind","Mach-O universal, signed")}{kv("Signed by","Developer ID · Orbyn")}{kv("Frameworks","Tauri 2.4 · WebKit")}{kv("Size","38.2 MB")}{kv("Entitlements","network, keychain")}
<div class="bh" style="padding-top:14px"><b>Agent notes</b></div><div class="say">The app talks to <span class="code">sync.orbyn.dev</span> only, and stores its keys in the macOS keychain. No analytics libraries were found.</div></div>
<div class="blk"><div class="bh"><b>Hex</b><span class="mono">0x0000</span></div><div class="hex"><b>0000</b>  cf fa ed fe 0c 00 00 01  ........
<b>0010</b>  00 00 00 00 02 00 00 00  ........
<b>0020</b>  58 00 00 00 85 00 20 00  X..... .
<b>0030</b>  5f 5f 50 41 47 45 5a 45  __PAGEZE
<b>0040</b>  52 4f 00 00 00 00 00 00  RO......</div></div></div>''', "Inspect")

inspect_empty = ew("Inspect", f'''<div class="empty"><h4>Look inside an app or binary</h4><p>Drop an app, package or binary. Inspect reads it locally and never runs it.</p>
<div class="card" style="width:460px;height:140px;align-items:center;justify-content:center;border:1.5px dashed var(--line2);background:transparent">{ic("download", sm=False)}<span class="t3">Drop a file here or choose one</span></div>
<div class="banner err" style="width:460px">{ic("alert", style="color:var(--red)")}Couldn’t read setup.exe. It’s packed with an unknown format.<div class="end">{ghost("Try raw view", kind="ghost sm")}</div></div></div>''', "Inspect")

# ---------- Phone ----------
mph = phones(
 phone("Memory", "1 needs you", f'<div class="ask" style="flex-direction:column;align-items:stretch;gap:8px"><span class="lab"><span class="dot amber"></span>Needs you</span><span class="q">Save “Planner sync uses change tokens per zone”?</span><span class="why">Suggested by Claude · orbyn-planner</span><div style="display:flex;gap:8px">{ghost("Discard", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Save", kind="btn lg", style="flex:1;justify-content:center")}</div></div>' + "".join(f'<div class="noteli"><b>{t}</b><small>{s}</small></div>' for t,s,*_ in mem_rows[:3])),
 phone("Review gate", "Fix login redirect", f'<div style="display:flex;flex-direction:column;gap:10px">{status("Changes requested","warn")}' + "".join(f'<div class="card" style="gap:4px"><span class="sev {c}">{s}</span><span style="color:var(--t1)">{t}</span></div>' for c,s,t in [("high","High","Redirect target is not checked"),("med","Medium","Token logged at debug level")]) + f'<div style="display:flex;gap:8px">{ghost("Commit anyway", kind="ghost lg", style="flex:1;justify-content:center")}{btn("Fix it", kind="btn lg", style="flex:1;justify-content:center")}</div></div>'),
)

groups = [("Tools", [
 ("t-memory", "Memory", "One memory for Claude, Codex and other agents. Lessons wait for approval; nothing is saved without you.", memory),
 ("t-memory-detail", "A memory in detail", "The lesson, why it exists, which agents found it, and proof the server can’t read it.", mem_detail),
 ("t-memory-forget", "Forget a memory", "Removed from every machine, with a short undo.", mem_forget),
 ("t-memory-states", "Memory: empty, offline and MCP", "Empty says how memories arrive. Offline still works. The MCP server shows its own status.", mem_states),
 ("t-gate", "Review gate in a thread", "The gate runs before an agent commits. Findings sit in the side panel, ranked.", gate),
 ("t-gate-log", "Review gate history", "Every review, its result and the one that couldn’t run.", gate_states),
 ("t-gate-settings", "Settings · Review gate", "What blocks a commit, which model reviews, and the same gate as a CLI.", gate_settings),
 ("t-skills", "Skills library", "The 39 built-in skills and this project’s own, with no setup.", skills),
 ("t-skill", "A skill in detail", "What it does, where it was used, and its files.", skill_detail),
 ("t-diagrams", "Diagrams", "Architecture, sequence and state diagrams drawn from the code. Flat boxes and lines only.", diagrams),
 ("t-diagrams-new", "New diagram", "From the code or a description; progress shows as a short trail.", diagrams_new),
 ("t-audit-start", "Start a security audit", "Threat model or source audit, read-only, with the cost up front.", audit_run),
 ("t-audit", "Security audit report", "Findings ranked by severity, each with where it is and its status.", audit),
 ("t-audit-finding", "A finding", "What’s wrong, the code, how to fix it, and who checked it.", audit_detail),
 ("t-inspect", "Inspect", "Look inside a shipped app or binary without running it.", inspect),
 ("t-inspect-empty", "Inspect: empty and error", "A drop zone, and an error that offers the raw view.", inspect_empty),
 ("t-phone", "Memory and review on a phone", "Approve a lesson or a commit from anywhere.", mph),
])]

body = "".join(f'<p class="group-h">{g}</p>' + "".join(section(*s) for s in secs) for g, secs in groups)
toc = "".join(f'<a href="#{s[0]}">{s[1]}</a>' for g, secs in groups for s in secs)
json.dump({"body": body, "toc": toc, "css": EXTRA_CSS, "icons": EXTRA_ICONS, "count": sum(len(s) for _, s in groups)},
          open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/eng_ext.json", "w"))
# standalone preview
open("/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad/out/eng_ext.html", "w").write(page("Engineering tools preview", "Preview of the new tools.", groups, "Preview only."))
print("ok", sum(len(s) for _, s in groups))

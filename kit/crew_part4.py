"""Orbyn Crew part 4: Settings › Crew, joining a remote agent, the Route card with no data, the task report
(claims with checks and evidence), contract facts, disagreement, the counterfactual fork, proof on the PR and the Auto picker.

Executed by crew.py (exec in its namespace, after crew_part3.py) so it reuses window(), page(), stage(), sp(), ic(), add_in(),
modal(), thread_win(), panel_crew(), drawer(), btn(), finding(), flow_crumb() and the CSS string.
Idempotent: crew.py rewrites the page. Colour rules: ink for the interface, amber only for needs-you, red only for failed or a
blocking finding, blue only while work runs. Copy: Preview where specified, no claim of "live" for an ACP engine, and no product line
that says "first" or "only". Example data is labelled Sample data.
"""

PART4_CSS = """
/* Crew part 4 (Preview): report, contracts, disagreement, fork, proof, Auto picker */
.clm{display:grid;grid-template-columns:24px minmax(0,1fr) auto 16px;gap:2px 10px;align-items:start;padding:11px 14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t2);min-width:0}
.clm:first-child{border-top:0}
.clm .cmi{width:20px;height:20px;border-radius:50%;display:grid;place-items:center;margin-top:1px}
.clm .cmi svg{width:12px;height:12px}
.clm .cmi.cok{background:var(--green-bg);color:var(--green)}
.clm .cmi.cbad{background:var(--red-bg);color:var(--red)}
.app:not([data-th="dark"]):not([data-th="dim"]) .clm.csel .st.ok{color:#065f46}
.clm .cmi.cold{background:var(--raise);color:var(--t2)}
.clm .cmi.cunv{box-shadow:inset 0 0 0 1.5px var(--t4);border:0;color:var(--t3);background:transparent}
.clm .cmi.crun{background:var(--blue-bg);color:var(--blue)}
.clm .cmt{display:flex;flex-direction:column;gap:3px;min-width:0}
.clm .cmt b{font-weight:500;color:var(--t1);line-height:1.4;font-size:13px}
.clm .cmt .cme{font-family:var(--mono);font-size:11.5px;color:var(--t3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.clm .cmt .cmn{color:var(--t3);font-size:12px;line-height:1.4}
.clm .cmt .cmn.am{color:var(--amber-text)}
.clm .cmt .cmn.rd{color:var(--red)}
.clm .cms{display:flex;align-items:center;gap:6px;white-space:nowrap}
.clm .cmp{color:var(--t3);margin-top:3px}
.clm.cbad{background:var(--red-bg)}
.clm.csel{background:var(--sel)}
.clm.cunv .cmt b{color:var(--t1)}
.cllist{border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);display:flex;flex-direction:column;min-width:0;overflow:hidden}
.cllist .lh{display:flex;align-items:center;gap:8px;padding:9px 14px;color:var(--t3);font-size:12px;border-bottom:1px solid var(--line);background:var(--raise)}
.cllist .lh b{font-weight:500;color:var(--t1)}
.cllist .lh .le{margin-left:auto;display:flex;gap:6px}
.nvc{border-radius:12px;background:var(--raise);padding:12px 14px;display:flex;flex-direction:column;gap:7px;min-width:0;font-size:12.5px;color:var(--t2)}
.nvc h6{margin:0;font-size:12.5px;font-weight:500;color:var(--t1);display:flex;align-items:center;gap:6px}
.nvc ul{margin:0;padding:0 0 0 16px;display:flex;flex-direction:column;gap:5px;color:var(--t2);line-height:1.4}
.nvc .cmn{color:var(--t3);font-size:12px;line-height:1.45}
.rpg{display:flex;gap:18px;padding:14px 20px;flex:1;min-height:0;min-width:0;overflow:hidden}
.rpg .pm{flex:1;min-width:0;display:flex;flex-direction:column;gap:12px}
.rpg .ps{width:300px;flex:none;display:flex;flex-direction:column;gap:12px;min-width:0}
.xshot{border-radius:9px;background:var(--raise);box-shadow:inset 0 0 0 1px var(--line2);height:96px;position:relative;overflow:hidden;color:var(--t3);font-size:11px}
.xshot i{position:absolute;left:10px;right:10px;height:7px;border-radius:3px;background:var(--line2)}
.xshot span{position:absolute;left:10px;bottom:6px}
.xdif{font-family:var(--mono);font-size:11.5px;line-height:1.55;border-radius:9px;background:var(--raise);padding:8px 10px;color:var(--t2);white-space:pre-wrap;overflow:hidden}
.xdif .ad{color:var(--green)}.xdif .dl{color:var(--red)}
.prf{display:grid;grid-template-columns:80px minmax(0,1fr);gap:6px 10px;font-size:12px;color:var(--t3)}
.prf b{font-weight:400;color:var(--t1);overflow-wrap:anywhere}
.pos{border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main);padding:12px 14px;display:flex;flex-direction:column;gap:9px;min-width:0;font-size:12.5px;color:var(--t2)}
.pos .phd{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.pos .phd b{font-weight:500;color:var(--t1)}
.pos .cl{color:var(--t1);line-height:1.45;font-size:13px}
.pos.win{box-shadow:inset 0 0 0 1.5px var(--t3)}
.pos ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:5px}
.pos li{display:flex;gap:7px;align-items:flex-start;line-height:1.4;color:var(--t2)}
.pos li svg{margin-top:2px;color:var(--t3);flex:none}
.vend{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 7px;border-radius:9px;font-size:11px;white-space:nowrap;background:var(--raise);color:var(--t2)}
.sbs{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;min-width:0}
.hist{display:flex;flex-direction:column;gap:0;font-size:12px;color:var(--t2)}
.hist>div{display:grid;grid-template-columns:54px 14px minmax(0,1fr);gap:8px;padding:6px 0;align-items:start}
.hist .ht{font-family:var(--mono);color:var(--t3);font-size:11.5px}
.hist .hdt{width:8px;height:8px;border-radius:50%;background:var(--t4);margin:5px 3px 0}
.hist .hdt.hn{background:var(--t1)}
.hist b{font-weight:500;color:var(--t1)}
.attc{border-radius:12px;background:var(--main);box-shadow:0 0 0 1px var(--line2);padding:12px 14px;display:flex;flex-direction:column;gap:9px;font-size:12.5px;color:var(--t2);min-width:0}
.attc h6{margin:0;font-size:13px;font-weight:500;color:var(--t1);display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.attc .rw{display:flex;align-items:center;gap:8px;min-width:0}
.attc .rw span.am{margin-left:auto;color:var(--t3);font-size:11.5px;white-space:nowrap}
.attc.old{background:var(--raise);box-shadow:none}
.cwck{display:inline-flex;align-items:center;gap:6px}
.auto{display:flex;align-items:flex-start;gap:9px;padding:8px 10px;margin:2px 4px;border-radius:9px;background:var(--raise);min-width:0}
.auto.on{box-shadow:inset 0 0 0 1.5px var(--t3);background:var(--main)}
.auto .mtx{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}
.auto .mtx b{font-weight:500;color:var(--t1);display:flex;align-items:center;gap:6px}
.auto .mtx small{color:var(--t3);font-size:11.5px;line-height:1.35}
.auto.off{opacity:.6}
.cwpg>.ph h3{flex:none;overflow:visible;text-overflow:clip;max-width:none}
.cwpg>.ph .sub{display:block;flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.setrow{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 18px;padding:12px 0;border-top:1px solid var(--line);align-items:center;font-size:12.5px;color:var(--t2)}
.setrow:first-child{border-top:0}
.setrow b{font-weight:500;color:var(--t1)}
.setrow small{display:block;color:var(--t3);font-size:12px;line-height:1.4;margin-top:2px}
.setrow .sv{font-family:var(--mono);font-size:12px;color:var(--t1);background:var(--raise);border-radius:8px;padding:4px 9px;white-space:nowrap}
.setrow .sv.ro{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t2)}
.cbox{width:15px;height:15px;border-radius:50%;box-shadow:inset 0 0 0 1.5px var(--t3);flex:none;margin-top:2px;display:grid;place-items:center}
.cbox.on{box-shadow:inset 0 0 0 1.5px var(--t1)}
.cbox.on::after{content:"";width:7px;height:7px;border-radius:50%;background:var(--t1)}
.cbox svg{width:11px;height:11px}
.ckind{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
.ckind>div{padding:6px 8px}
.ckind>div{display:flex;gap:8px;align-items:flex-start;padding:8px 10px;border-radius:9px;background:var(--raise);min-width:0}
.ckind>div.on{box-shadow:inset 0 0 0 1.5px var(--t3);background:var(--main)}
.ckind b{font-weight:500;color:var(--t1);display:block}
.ckind small{display:block;color:var(--t3);font-size:11.5px;line-height:1.35}
"""
CSS += PART4_CSS


# ================================================================ helpers
def tk(state):
    """The check/claim icon: ok, bad, old (stale), unv (unverified), run."""
    n = {"ok": "ok", "bad": "x", "old": "clock", "unv": "", "run": "refresh"}[state]
    return f'<span class="cmi c{state}">{ic(n) if n else ""}</span>'


def sdn(state):
    return {"ok": sp("passed", "Passed"), "bad": sp("failed", "Failed"), "old": sp("stale", "Stale"), "unv": '<span class="rtag lo">Unverified</span>', "run": sp("running", "Running")}[state]


def claim(state, text, ev="", note="", cls="", note_cls=""):
    evh = f'<span class="cme">{ev}</span>' if ev else ""
    nt = f'<span class="cmn {({"a": "am", "r": "rd"}).get(note_cls, "")}">{note}</span>' if note else ""
    pf = f'<span class="cmp">{ic("right")}</span>' if state != "unv" else '<span class="cmp"></span>'
    klass = " ".join(x for x in ["clm", cls, "cunv" if state == "unv" else ""] if x)
    return f'<div class="{klass}">{tk(state)}<div class="cmt"><b>{text}</b>{evh}{nt}</div><div class="cms">{sdn(state)}</div>{pf}</div>'


CL_REDIR = claim("ok", "Login sends people back to the page they came from when next points inside the app.", "npm test auth/redirect · exit 0 · 4.2 s · a41c9e2")
CL_EXT = claim("ok", "Login sends people to / when next points to another site.", "npm test auth/redirect · exit 0 · 4.2 s · a41c9e2")
CL_SCOPE = claim("ok", "The change touches just auth/redirect.ts and its tests.", "File scope · 2 files, all leased · a41c9e2")
CL_PREV = claim("old", "The login page still loads with no console errors.", "Preview check · ran on 8f31b07 · screenshot kept", "The branch is now at a41c9e2, so this result may no longer hold. Run it again.")
CL_SPEED = claim("unv", "The change doesn’t slow down login.", "", "No check backs this. It is a statement by the worker, not a result.")
CL_BAD = claim("bad", "A next value like //evil.com is rejected.", "npm test auth/redirect · exit 1 · 3.9 s · a41c9e2", "auth/redirect.test.ts: expected “/” but got “//evil.com”", "cbad", "r")
CL_RUN = claim("run", "The documentation build passes.", "npm run docs · running · started 14:52 on a41c9e2")

NV_MAIN = ('<div class="nvc"><h6>' + ic("info") + 'Not verified</h6><ul><li>The speed of the redirect (a claim with no check)</li><li>Safari and Firefox behaviour</li><li>The login page on a phone</li><li>A very long next value</li></ul>'
           '<span class="cmn">Nothing here ran or was checked. “Passed” means the checks listed on the left passed, and nothing else.</span></div>')
ADV_REV = ('<div class="nvc"><h6>' + ic("eye") + 'Model reviews <span class="rtag">Advisory</span></h6><div class="prf"><span>Codex</span><b>Correctness · 0 findings</b><span>OpenCode</span><b>Performance · 1 unconfirmed finding</b></div>'
           '<span class="cmn">A review by a model is a finding to look at. It never passes or fails a task: checks and your decision do.</span></div>')
def run_row(c="5 claims · 3 verified · 1 stale · 1 unverified"):
    return f'<div class="lh"><b>Claims</b><span>{c}</span><span class="le"><span class="ghost" style="height:26px;font-size:12px">{ic("refresh")}Run all again</span><span class="btn" style="height:26px;font-size:12px">{ic("plus")}Add a check</span></span></div>'


def rcrumb(last="Report"):
    return (f'<div class="flcr"><span style="color:var(--t3)">All tasks</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>{last}</b>'
            f'<span class="end"><span>Commit a41c9e2 · crew/redirect-impl</span></span></div>')


def rhead(state="passed", label=None, extra=""):
    return f'<div style="padding:12px 20px 0;flex:none"><div class="frh"><b>Use next in the auth redirect</b>{sp(state, label)}{extra}</div></div>'


def rwin(body, extra="", inbox=4, tab="Report", style="", inset=0):
    pg = page(tab, body, inbox=inbox, n_workers="3 workers")
    if inset:
        pg = f'<div style="display:flex;flex:1;min-width:0;min-height:0;margin-right:{inset}px">{pg}</div>'
    return window(pg + extra, collapsed=True, crew_n="4", style=style)


def rpage(rows, nv=NV_MAIN, adv=ADV_REV, head=None, banner="", side_extra="", counts="5 claims · 3 verified · 1 stale · 1 unverified", below=""):
    lst = f'<div class="cllist">{run_row(counts)}{rows}</div>{below}'
    return rcrumb() + (head or rhead()) + banner + f'<div class="rpg"><div class="pm">{lst}</div><div class="ps">{nv}{adv}{side_extra}</div></div>'


# ================================================================ Settings › Crew
def settings_win(body, height=700):
    nav = "".join(f'<div style="padding:6px 10px;border-radius:8px;{"background:var(--sel);color:var(--t1)" if n == "Crew" else "color:var(--t2)"}">{n}</div>' for n in ["General", "Threads", "Agents", "Tools and connectors", "Crew", "Usage", "Keybindings", "Maintenance", "About"])
    return window(f'<div style="display:grid;grid-template-columns:200px minmax(0,1fr);flex:1;min-height:0;padding-top:44px"><div style="padding:14px 10px;border-right:1px solid var(--line);display:flex;flex-direction:column;gap:2px;font-size:12.5px"><div class="srch" style="display:flex;gap:6px;align-items:center;height:28px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t3);margin-bottom:8px">{ic("search")}Find a setting</div>{nav}</div><div class="cwsheet" style="max-width:760px">{body}</div></div>', collapsed=True, crew_n="4", style=f"height:{height}px")


set_body = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew{preview()}</h3>'
            '<div class="cwdlgx"><div class="setrow"><div><b>Default budget for a new crew</b><small>Used when you start a crew without setting one. Each engine counts in its own unit, so there is no single percentage.</small></div><span class="sv">Claude Code 1M tokens · Codex $10</span></div>'
            '<div class="setrow"><div><b>Questions that can wait</b><small>Low-risk questions are batched and wait up to this long before they interrupt you. Irreversible, security, money and data-loss questions interrupt at once, whatever this says.</small></div><span class="sv">10 minutes</span></div>'
            '<div class="setrow"><div><b>Review on the same engine</b><small>When no engine but the author’s is signed in, Crew asks you first. This lets it go ahead without asking; the review is always labelled “Same engine as author”.</small></div><span class="sv">Ask me before it runs</span></div>'
            '<div class="setrow"><div><b>Review windows after a merge</b><small>How long you have to review what Crew merged under Autopilot. A High change sits at the top of the Review queue and raises an overdue alert when its window passes. Low changes are batched with no deadline and listed in the digest.</small></div><span class="sv">High 4 hours · Medium 24 hours · Low no deadline</span></div>'
            '<div class="setrow"><div><b>Daily digest</b><small>What merged, what is waiting for your review and what was reverted, sent once a day in your local time.</small></div><span class="sv">17:00</span></div>'
            '<div class="setrow"><div><b>Digest notification</b><small>A notification when the digest is ready. There is none on a day when nothing happened; the digest is still there to open.</small></div><span class="sv">On</span></div>'
            '<div class="setrow"><div><b>Default budget for background crews</b><small>Set when a background crew is created, in each engine’s own unit. A run that reaches it stops with the reason “budget” and lands in the Review queue with what it finished.</small></div><span class="sv">Claude Code 300k tokens · Codex $3</span></div>'
            '<div class="setrow"><div><b>Exchanges before the lead is told</b><small>How many messages two members may trade before the lead steps in. A repo rule can lower it.</small></div><span class="sv ro">3 · Default</span></div>'
            '<div class="setrow"><div><b>Posts per member in one run</b><small>A limit that stops a runaway conversation. A repo rule can lower it, never raise it.</small></div><span class="sv ro">30 · Default</span></div>'
            '<div class="setrow"><div><b>Engine tiers</b><small>The tier each engine fills when Crew routes work: Lead, Builder or Scout. Claude Code and Codex fill the tiers their own models give. For an engine that connects over ACP, you map the tier here. Crew never guesses a tier from a model name; an engine you haven’t mapped shows “Builder · not mapped” until you do.</small></div><span class="sv">3 engines</span></div>'
            '<div class="setrow sub"><div><b>OpenCode</b><small>Connects over ACP. Mapped by you.</small></div><span class="sv">Builder</span></div>'
            '<div class="setrow sub"><div><b>Cursor</b><small>Connects over ACP. Not mapped yet, so it is treated as Builder and marked “not mapped” wherever its tier shows.</small></div><span class="sv">Builder · not mapped <u>Map it</u></span></div>'
            '<div class="setrow sub"><div><b>Kimi CLI</b><small>Not installed.</small></div><span class="sv" style="color:var(--t3)">Not installed</span></div>'
            '<div class="setrow"><div><b>Repo rules</b><small>Rules live in .orbyn/crew.json in each repo and can add stages or tighten these limits. Personal defaults are on this page.</small></div><span class="ghost" style="height:26px;font-size:12px">Open in orbyn-engineering</span></div></div>')
add_in("10. Settings and joining", "settings-crew", "Settings › Crew",
       "One place for the person’s Crew defaults: the default budget (each engine in its own unit), how long low-risk questions may wait (up to 10 minutes; high-risk ones interrupt at once), and whether a same-engine review may go ahead without asking. The exchange limit (3 before the lead is told) and the post limit (30 per member per run) are read-only defaults; a repo rule can lower them, never raise them, and the rules themselves live in .orbyn/crew.json in the repo.",
       stage(settings_win(set_body, 1240)))

rem_dlg = ('<div class="cwdlg" style="width:580px"><h4>Invite a remote agent' + preview() + '</h4><p>A cloud or hosted agent joins over A2A with an agent card that includes the crew extension. It is an L0 member: Orbyn can’t start or stop it, its messages wait for its next call, and its reports are self-reported until a check verifies them.</p>'
           '<div class="fld2"><span style="color:var(--t3)">How does it connect?</span><div class="cwseg"><span>A harness in a terminal (MCP)</span><span class="on">A remote agent (A2A)</span></div></div>'
           '<div class="fld2"><span style="color:var(--t3)">Name</span><span class="inp" style="font-family:var(--sans)">Cloud accessibility agent</span></div>'
           '<div class="fld2"><span style="color:var(--t3)">Your HTTPS address for this crew</span><span class="inp" style="font-family:var(--mono);font-size:12px">https://crew.example.com/a2a</span><small style="color:var(--t3)">Orbyn opens no tunnel. You provide an HTTPS address, for example from your own tunnel or reverse proxy, that forwards to this crew’s local endpoint.</small></div>'
           '<div class="fld2"><span style="color:var(--t3)">Give the agent this invitation <span class="rtag">Example</span></span><div class="cwtok"><span class="t">https://crew.example.com/a2a</span><span class="ghost" style="height:24px;padding:0 9px;font-size:12px">' + ic("copy") + 'Copy</span></div>'
           '<div class="cwtok"><span class="t">ojt_••••••••••••••••••••3k7q</span></div>'
           '<small style="color:var(--t3)">The token is shown once; afterwards its last 4 characters. It works for 1 hour, once, and binds to the agent that joins with it.</small></div>'
           '<div class="fnogo n" style="color:var(--t2)">' + ic("alert") + '<span><b style="font-weight:500;color:var(--t1)">This address is reachable from outside your computer.</b> Anyone who has both the address and the token can post to this crew until the token is used or expires. Keep the token private, and revoke it if it leaks.</span></div>'
           '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Create invitation</span></div></div>')
add_in("10. Settings and joining", "join-remote", "Invite a remote agent",
       "Remote agents get their own path: “Invite remote agent”, separate from the harness-in-a-terminal path. The person gives an HTTPS address that forwards to the crew; Orbyn opens no tunnel, and says so. The invitation is that address plus a token shown once (afterwards its last 4 characters), valid for 1 hour and one use, and a warning in plain words that the address is reachable from outside the computer. The address and format are examples.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(rem_dlg), crew_n="4")))

used_dlg = ('<div class="cwdlg" style="width:500px"><h4>This join token was already used</h4><p>A harness tried to join at 14:19 with the token for “Aider in my terminal”, but that token was used at 14:02 and binds to the member that joined then. The harness was not added and nothing it sent was read.</p>'
            '<div class="fbx"><div class="fkv"><span>Token</span><b>ojt_••••3k7q · single use</b><span>Bound to</span><b>Aider in my terminal · joined 14:02</b><span>Tried by</span><b>An unknown client at 127.0.0.1 · 14:19</b></div></div>'
            '<div class="ra"><span class="ghost">Revoke the member</span><span class="btn">Create a new token</span></div></div>')
add_in("10. Settings and joining", "join-used", "A join token that was already used",
       "Each token works once and binds to the member that joins with it. A second harness that tries it is refused, and the person is told which member the token is bound to and when. Nothing the second harness sent was read. The actions are to create a new token or revoke the member, never to share the old one.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(used_dlg), crew_n="4")))

oth_dlg = ('<div class="cwdlg" style="width:620px"><h4>Copy this into the harness’s MCP settings</h4><p>For a harness that isn’t listed, paste the raw MCP configuration. The token is shown once and works for 1 hour, once. <span class="rtag">Example</span> The exact shape depends on the harness.</p>'
           '<div class="cwseg"><span>Claude Code</span><span>Codex</span><span>OpenCode</span><span class="on">Other</span></div>'
           '<div class="cwtok"><span class="t">ojt_8d41f0c27a96b53e0d1a4c7f9e2b3k7q</span><span class="ghost" style="height:24px;padding:0 9px;font-size:12px">' + ic("copy") + 'Copy token</span></div>'
           '<div class="cwcmd">{ "mcpServers": { "crew": {\n    "url": "http://127.0.0.1:&lt;port&gt;/crew/&lt;crew-id&gt;/mcp",\n    "headers": { "Authorization": "Bearer &lt;token&gt;" } } } }</div>'
           '<div class="ra" style="justify-content:space-between"><span style="color:var(--t3);font-size:12px">Expires today at 15:02 · Revoke it any time</span><span style="display:flex;gap:8px"><span class="ghost">' + ic("copy") + 'Copy configuration</span><span class="ghost" aria-disabled="true">Waiting for it to join…</span></span></div></div>')
add_in("10. Settings and joining", "join-command-other", "Join: raw MCP configuration (Other)",
       "The Other tab shows the raw MCP JSON for any harness that speaks MCP, with the local endpoint and the token as a Bearer header. It is marked Example.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(oth_dlg), crew_n="4")))

# ---- route card: no data yet
nd_left = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: Claude Code · Sonnet 5.5 · Medium ' + preview() + '</h6><p style="color:var(--t2)">No verified results yet · using defaults. Crew picked an engine that can do this kind of task here, from what it can see right now.</p></div>'
           '<div class="fbx"><h6>What Crew checked</h6><div class="fkv"><span>Installed</span><b>Yes</b><span>Signed in</span><b>Yes</b><span>Capability</span><b>Edits files, can be steered</b><span>Quota</span><b>Not reported</b></div></div></div>')
nd_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>'
            + rej("ok", "Claude Code · Sonnet 5.5", "Chosen. Installed, signed in, can edit files, can be steered. Quota not reported", True)
            + rej("x", "Codex · GPT-5.5", "Available, with 62% of its 5-hour window left. Not chosen because it is busy with the tests task")
            + rej("x", "OpenCode · DeepSeek V4", "Available. It can’t be steered mid-turn, and this task benefits from steering. Quota not reported")
            + rej("lock", "Cursor", "Not signed in. <u>Sign in</u>") + '</div>')
add_in("8. Conversation lanes and route", "route-nodata", "Route card: no verified results yet",
       "Until Orbyn has measured results for a repo, the Route card says “No verified results yet · using defaults” and gives the reasons it used: installed, signed in, capability and quota. No pass rate is shown. Once results exist a rate appears only with its sample size (“8 of 10 passed · last 30 days”). Numbers drawn on the other Route frames are Sample data.",
       stage(window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>Route</b></div><div style="padding:12px 20px 0"><div class="frh"><b>Why Claude Code was picked</b>{preview()}</div></div><div class="rtc">{nd_left}{nd_right}</div>{route_acts}</div>', collapsed=True, crew_n="4")))


# ================================================================ A. Task report
GR = "11. Task report"
add_in(GR, "report-main", "Task report: claims with their proof",
       "A report is a list of claims in plain sentences. Each claim shows the check behind it and its result (command, exit code, duration, commit), or says “Unverified” when no check backs it. The proof is one click away on every verified claim. A stale result is marked, and the Not verified list is always visible beside the claims, so “Passed” never implies more than was checked. Model reviews sit apart and are labelled Advisory: they never pass or fail the task.",
       stage(rwin(rpage(CL_REDIR + CL_EXT + CL_SCOPE + CL_PREV + CL_SPEED))))

proof_body = ('<div class="prf"><span>Check</span><b>Redirect tests · command</b><span>Command</span><b class="mono" style="font-family:var(--mono);font-size:11.5px">npm test -- auth/redirect</b><span>Result</span><b>Exit 0 · 4.2 s</b><span>Commit</span><b class="mono" style="font-family:var(--mono);font-size:11.5px">a41c9e2</b><span>Ran by</span><b>Orbyn’s code, not a model</b></div>'
              '<div class="fcol"><h5>Output</h5><div class="xdif">PASS auth/redirect.test.ts\n  <span class="ad">✓</span> keeps an in-app next (14 ms)\n  <span class="ad">✓</span> sends // to / (3 ms)\n  <span class="ad">✓</span> sends https://evil.example to / (2 ms)\n\nTests: 3 passed, 3 total</div><span class="ghost" style="height:26px;font-size:12px;width:max-content">Open the full log · sha256 9c1e…4b20</span></div>'
              '<div class="fcol"><h5>Artifacts</h5><div class="xshot"><i style="top:12px;width:55%"></i><i style="top:28px;width:80%"></i><i style="top:44px;width:40%"></i><span>diff-a41c9e2.patch · 2 files · +18 −4</span></div></div>'
              '<div class="fbx"><h6>What this proves, and what it doesn’t</h6><p>It proves the three redirect cases pass on commit a41c9e2. It doesn’t prove the login page works in a browser, or that no other code uses the old behaviour.</p></div>')
add_in(GR, "report-proof", "A claim’s proof, one click away",
       "Selecting a claim opens its proof: the exact check or command, its exit code, duration and the commit it ran on, an excerpt of the output with a link to the full log (and its hash), the artifacts it kept (screenshot, diff, report), and one line saying what it proves and what it doesn’t. Only Orbyn’s code writes this; a worker can’t.",
       stage(rwin(rpage(CL_REDIR.replace('class="clm"', 'class="clm csel"') + CL_EXT + CL_SCOPE + CL_PREV, counts="4 claims · 3 verified · 1 stale"), extra=drawer("Redirect tests", f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("passed", "Passed")}<span class="rtag">Command</span></div>', proof_body, btn(f"{ic('refresh')}Run it again") + btn("Copy the command", "ghost"), w=380), inset=380)))

add_in(GR, "report-stale", "A stale check, marked",
       "A check that ran on an older commit is marked Stale, in quiet ink, with the commit it ran on and the commit the branch is at now. The report header says “Passed on a41c9e2 · 1 check stale”. It is not amber: nothing is asked of the person until they want the result to be current, and one action runs it again.",
       stage(rwin(rpage(CL_REDIR + CL_EXT + CL_SCOPE + CL_PREV.replace('class="clm"', 'class="clm csel"') + CL_SPEED, head=rhead("passed", "Passed · 1 check stale"),
                        banner=f'<div class="cwbn" style="margin-bottom:0">{ic("clock")}<span><b>1 check ran on an older commit.</b> The Preview check ran on 8f31b07; the branch is at a41c9e2.</span><span class="acts"><span class="btn">Run it again</span></span></div>'))))

add_in(GR, "report-failed", "A failed check",
       "A failed claim is red and says what happened in one line, with the check, exit code and commit. The task isn’t Passed while a required claim fails; Flow sends it back to Build with the failure as the brief. Red appears only here and on the status, never on unverified or stale items.",
       stage(rwin(rpage(CL_REDIR + CL_BAD + CL_SCOPE + CL_PREV + CL_SPEED, head=rhead("failed", "Failed · 1 check failed"), counts="5 claims · 2 verified · 1 failed · 1 stale · 1 unverified"))))

UNV_NV = ('<div class="nvc"><h6>' + ic("info") + 'Not verified</h6><ul><li>The change doesn’t slow down login</li><li>The login page looks the same as before</li><li>Nothing else in auth/ depends on the old behaviour</li><li>Safari and Firefox behaviour</li></ul><span class="cmn">Nothing here ran or was checked. “Passed” means the checks listed on the left passed, and nothing else.</span></div>')
UACT = '<span class="ghost" style="height:22px;font-size:12px;padding:0 9px;margin-left:8px;display:inline-flex;align-items:center;vertical-align:middle">Add a check</span>'
add_in(GR, "report-unverified", "Unverified claims, and how to back them",
       "A statement with no check behind it is marked Unverified, and the report says so in the claim’s own row. The worker’s prose is never promoted to a result. Each unverified claim offers one action: add a check that would prove it. The Not verified list repeats them so nothing hides.",
       stage(rwin(rpage(CL_REDIR + claim("unv", "The change doesn’t slow down login.", "", "No check backs this. It is a statement by the worker, not a result." + UACT) + claim("unv", "The login page looks the same as before.", "", "No check backs this. A visual compare against the design frame would." + UACT) + claim("unv", "Nothing else in auth/ depends on the old behaviour.", "", "Nobody checked the callers." + UACT), nv=UNV_NV, counts="4 claims · 1 verified · 3 unverified", head=rhead("passed", "Passed · 3 claims unverified")))))

kinds = [("Command, test, lint or typecheck", "Run it in the worker’s worktree"), ("File scope", "Just the leased paths changed"), ("Diff size", "Stay under a limit"), ("Schema", "Match a contract fact"), ("HTTP probe", "A request returns what you expect"), ("Preview check", "A page loads with no console errors, with a screenshot"),
         ("Screenshot (no compare)", "Take a preview screenshot, no compare"), ("Visual compare", "Against a design frame in orbyn-designs"), ("Accessibility audit", "Automated audit of the page"), ("Performance budget", "A timing stays under a threshold"),
         ("Secret scan", "No keys or tokens in the diff"), ("Licence scan", "Added dependencies’ licences are allowed"), ("Repo-required checks", "Inherited from .orbyn/crew.json"), ("Custom script", "Covers any other kind"), ("Your own manual check", "A checkbox with a note")]
add_chk = ('<div class="cwdlg" style="width:800px"><h4>Add a check</h4><p>Checks run in the worker’s worktree. There is no limit on how many a task has, and you can add one after it passed. A claim with no check stays Unverified.</p>'
           '<div class="fld2"><span style="color:var(--t3)">What should it prove?</span><span class="inp" style="font-family:var(--sans)">The login page still loads with no console errors</span></div>'
           '<div class="fld2"><span style="color:var(--t3)">Kind</span><div class="ckind">' + "".join(f'<div class="{"on" if i == 5 else ""}"><span class="cbox{" on" if i == 5 else ""}"></span><div><b>{a}</b><small>{b}</small></div></div>' for i, (a, b) in enumerate(kinds)) + '</div></div>'
           '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Add and run it</span></div></div>')
add_in(GR, "report-add-check", "Add a check, any kind, any time",
       "Checks come in any number and kind: a command, test, lint or typecheck, a file-scope or diff-size rule, a schema, an HTTP probe, a preview check (a page loads with no console errors, with a screenshot), a screenshot only (no compare), a visual compare against a design frame, an accessibility audit, a performance budget (a timing under a threshold), a secret scan, a licence scan, the repo’s required checks, your own manual check, or a custom script, which covers any other kind. The person or the lead can add one before or after a pass.",
       stage(window(page("Report", rpage(CL_REDIR + CL_EXT + CL_SCOPE + CL_PREV + CL_SPEED), inbox=4, n_workers="3 workers") + modal(add_chk), collapsed=True, crew_n="4")))

add_in(GR, "report-rerun", "Run a check again",
       "Any check can run again at any time. While it runs the claim shows Running in blue with the commit it is running on; the old result stays visible under it until the new one lands, so nothing disappears. The loop guard limits workers’ retries, never verification.",
       stage(rwin(rpage(CL_REDIR + CL_EXT + CL_SCOPE + claim("run", "The login page still loads with no console errors.", "Preview check · running on a41c9e2 · started 14:56", "The previous result (ran on 8f31b07) stays here until this one finishes.") + CL_SPEED, head=rhead("verifying", "Verifying"), counts="5 claims · 3 verified · 1 running · 1 unverified"))))

add_in(GR, "report-after-pass", "A check added after a pass",
       "After a task passed, the lead or the person can add a check. The task stays Passed for what was checked, the new claim is Running, and the Not verified list shrinks when it lands. If the new check fails the task goes back to Build, and the report says it was added after the pass.",
       stage(rwin(rpage(CL_REDIR + CL_EXT + CL_SCOPE + claim("run", "The documentation build passes.", "npm run docs · running · started 14:52 on a41c9e2", "Added by you after the task passed (14:51).") + CL_SPEED, head=rhead("passed", "Passed · 1 added check running"), counts="5 claims · 3 verified · 1 running · 1 unverified"))))

man = claim("ok", "The new error copy reads well on a phone.", "Manual check · you · 14:49", "“Checked on my phone. The wrapping is fine.” This was checked by a person, not by code.", note_cls="")
add_in(GR, "report-manual", "A manual check",
       "Your own check is a checkbox with a note, and the report says it was checked by a person, with the time. It counts as a result like any other, labelled so nobody mistakes it for something that ran in code.",
       stage(rwin(rpage(CL_REDIR + CL_SCOPE + man + CL_SPEED, counts="4 claims · 3 verified · 1 unverified"))))

shot_ev = ('<div class="prf"><span>Check</span><b>Visual compare · login page · Preview</b><span>Against</span><b>orbyn-designs · login-sign-in (v69)</b><span>Result</span><b>0.4% of pixels differ · limit 1%</b><span>Commit</span><b class="mono" style="font-family:var(--mono);font-size:11.5px">a41c9e2</b></div>'
           '<div class="fcol"><h5>Screenshot and design frame</h5><div class="sbs"><div class="xshot"><i style="top:14px;width:50%"></i><i style="top:30px;width:75%"></i><i style="top:46px;width:35%"></i><span>Built page</span></div><div class="xshot"><i style="top:14px;width:50%"></i><i style="top:30px;width:75%"></i><i style="top:46px;width:35%"></i><span>Design frame</span></div></div></div>'
           '<div class="fbx"><h6>What this proves, and what it doesn’t</h6><p>It proves the page matches the frame within 1% at 1160 by 700 in Light. It doesn’t cover Dark, Dim, other widths or states.</p></div>')
add_in(GR, "report-preview-evidence", "Evidence from a preview or visual check",
       "A preview check keeps a screenshot and the console log; a visual compare shows the built page beside the design frame with the share of differing pixels and the limit. Each ends with the same line: what it proves and what it doesn’t, including the themes and widths it didn’t cover.",
       stage(rwin(rpage(CL_REDIR + CL_SCOPE + claim("ok", "The login page matches the design frame.", "Visual compare · 0.4% differ · limit 1% · a41c9e2", "", "csel") + CL_SPEED, counts="4 claims · 3 verified · 1 unverified"),
                  extra=drawer("Visual compare", f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("passed", "Passed")}<span class="rtag">Preview</span></div>', shot_ev, btn(f"{ic('refresh')}Run it again") + btn("Open the screenshot", "ghost"), w=420), inset=420)))

adv_find = ('<div class="nvc"><h6>' + ic("eye") + 'Model reviews <span class="rtag">Advisory</span></h6>'
            + finding("medium", "auth/redirect.ts:42", "next is accepted when it starts with //", "u", state_label="Unconfirmed · advisory") + finding("low", "docs/login.md:12", "The example still shows returnTo", "d", state_label="Dropped")
            + '<span class="cmn">Findings are shown, and a confirmed finding, one the Finding check reproduced, is what blocks a gate. A model’s opinion never passes or fails a task.</span></div>')
add_in(GR, "report-advisory", "Model reviews are advisory",
       "Reviews by another engine appear beside the claims as findings, marked Advisory. An unconfirmed finding doesn’t change the status. Only a finding the Finding check reproduced blocks, and then it appears as a failed claim with its own check. The status line never mentions a model’s opinion.",
       stage(rwin(rpage(CL_REDIR + CL_EXT + CL_SCOPE + CL_PREV + CL_SPEED, adv=ADV_REV, below=adv_find))))

add_in(GR, "report-empty", "Task report: nothing to show yet",
       "Before a worker reports there are no claims. The report says so and says what will appear: claims in plain sentences, each with its check. It never shows a pass for a task that has made no claim.",
       stage(rwin(rcrumb() + rhead("running", "Running") + '<div class="rpg"><div class="pm"><div class="cwstate" style="margin:30px auto 0"><b>No claims yet</b><p>The worker hasn’t reported. When it does, each claim it makes appears here with the check that proves it, or marked Unverified. You can add a check now.</p><span class="btn" style="height:28px">Add a check</span></div></div><div class="ps">' + '<div class="nvc"><h6>' + ic("info") + 'Not verified</h6><span class="cmn">Nothing is verified yet: no claim has been made, so no check has run. This list fills in as claims arrive.</span></div>' + '</div></div>')))

many_cl = "".join(claim("ok", t, f"npm test auth/{n} · exit 0 · {d} s · a41c9e2") for t, n, d in [("Sessions expire after 30 minutes of no activity.", "session", "1.8"), ("A refreshed session keeps its user.", "refresh", "2.1"), ("Logout clears the cookie.", "logout", "0.9"), ("Sign-in rejects a wrong password.", "signin", "1.4"), ("Sign-in rejects an unknown email without saying so.", "signin", "1.4"), ("Two-factor codes are single use.", "totp", "2.6")]) + CL_PREV + claim("old", "Sign-in works in the browser.", "Preview check · ran on 8f31b07", "Stale", note_cls="") + CL_SPEED + claim("unv", "The cookie is Secure and HttpOnly.", "", "No check backs this.")
many_head = (f'<div class="lh"><b>Claims</b><span>38 claims · 31 verified · 2 stale · 4 unverified · 1 failed</span><span class="le"><span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--sel);color:var(--t1)">All 38</span><span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise)">Failed or stale 3</span><span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise)">Unverified 4</span></span></div>')
many_nv = NV_MAIN.replace("<ul>", '<ul><li>Whether sessions survive a server restart</li>').replace("The speed of the redirect (a claim with no check)", "Behaviour under load")
add_in(GR, "report-many", "A report with many claims",
       "With dozens of claims the list groups by result, filters for failed or stale and unverified ones, and keeps counts in the header. The Not verified list stays on the right and scrolls on its own; “Passed” always sits beside it. The header says how many claims are verified, stale, unverified and failed.",
       stage(rwin(rcrumb() + rhead("failed", "Failed · 1 check failed") + f'<div class="rpg"><div class="pm"><div class="cllist">{many_head}{CL_BAD}{many_cl}</div></div><div class="ps">{many_nv}{ADV_REV}</div></div>')))

nar_rep = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">' + sp("passed", "Passed · 1 check stale") + '<span class="rtag">3 verified</span><span class="rtag lo">1 unverified</span></div>'
           '<div class="cllist">' + CL_REDIR + CL_PREV + CL_SPEED + '</div>'
           '<div class="nvc"><h6>' + ic("info") + 'Not verified · 4</h6><span class="cmn">The speed of the redirect, Safari and Firefox, a phone, a very long next value.</span></div></div>')
add_in(GR, "report-narrow-panel", "Task report in a 320 px panel",
       "In the side panel the claims stack with their result under the sentence, and the Not verified list collapses to one card that still shows its count. Selecting a claim opens its proof over the panel.",
       stage(thread_win(panel_crew(nar_rep, width=320, active="Report"))))

win_rep = (rcrumb() + rhead("passed", "Passed · 1 check stale") + f'<div style="padding:12px 14px;display:flex;flex-direction:column;gap:10px;min-width:0"><div class="cllist">{CL_REDIR}{CL_PREV}{CL_SPEED}</div>{NV_MAIN}</div>')
add_in(GR, "report-narrow-window", "Task report in a narrow window (640 px)",
       "Below 640 px the report is one column: claims first, then the Not verified list and the Advisory reviews. The sidebar is behind the toggle.",
       stage(window(page("Report", win_rep, inbox=4, n_workers="3 workers", dot=True), collapsed=True, crew_n="4", style="width:640px")))

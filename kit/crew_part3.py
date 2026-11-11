"""Orbyn Crew part 3: decisions of record on part 1 and 2 frames, member levels, joining a crew,
leases, conversation lanes, the Route card and the Needs you inbox.

Executed by crew.py (exec in its namespace, right before build()) so it reuses window(), page(),
node helpers, sp(), ic(), add(), stage(), btn(), finding() and the CSS string.
Idempotent: crew.py rewrites the page. Colour rules: ink for the interface, amber only for needs-you,
red only for failed or a blocking finding, blue only while work runs. Copy: no claim of "live" for an
ACP engine, Preview where specified, and no product line that says "first" or "only".
"""

PART3_CSS = """
/* Crew part 3 (Preview): levels, join, leases, lanes, route, needs you */
.lvb{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 7px;border-radius:9px;font-size:11px;color:var(--t1);background:var(--sel);white-space:nowrap;font-weight:400}
.lvb.l0{background:transparent;box-shadow:inset 0 0 0 1px var(--t3)}
.lvb.l1{background:var(--raise)}
.selfr{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 7px;border-radius:9px;font-size:11px;color:var(--t2);background:transparent;box-shadow:inset 0 0 0 1px var(--line2);white-space:nowrap}
.selfr.v{background:var(--green-bg);color:var(--green);box-shadow:none}
.cwtab2{display:grid;gap:0;font-size:12.5px;color:var(--t2)}
.cwtab2>div{padding:9px 12px;border-top:1px solid var(--line);min-width:0}
.cwtab2>div.h{border-top:0;color:var(--t3);font-size:11.5px;padding-bottom:6px}
.cwtab2 b{font-weight:500;color:var(--t1)}
.cwtab2 small{display:block;color:var(--t3);font-size:11.5px;margin-top:1px;line-height:1.35}
.cwtab2 .mono{font-family:var(--mono);font-size:11.5px;color:var(--t1)}
.cwsheet{padding:18px 26px;display:flex;flex-direction:column;gap:14px;min-width:0}
.cwtok{font-family:var(--mono);font-size:12px;color:var(--t1);background:var(--raise);border-radius:9px;padding:9px 11px;display:flex;align-items:center;gap:8px;min-width:0;overflow:hidden}
.cwtok span.t{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}
.cwcmd{font-family:var(--mono);font-size:11.5px;color:var(--t1);background:var(--raise);border-radius:9px;padding:10px 12px;line-height:1.55;white-space:pre-wrap;overflow:hidden}
.cwseg{display:inline-flex;gap:2px;padding:2px;border-radius:9px;background:var(--raise);width:max-content;max-width:100%}
.cwseg span{height:24px;padding:0 10px;border-radius:7px;display:inline-flex;align-items:center;font-size:12px;color:var(--t2);white-space:nowrap}
.cwseg span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line2)}
.ltl{position:relative;flex:1;min-height:0;overflow:hidden;margin:0 20px 8px}
.ltl svg{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
.ltl .ln2{stroke:var(--line2);stroke-width:1}
.ltl .bar2{fill:var(--raise)}
.ltl .bar2.b{fill:var(--blue-bg)}
.ltl .msgl{stroke:var(--t3);stroke-width:1.5;fill:none}
.ltl .msgl.live{stroke:var(--blue-solid);stroke-width:1.75}
.ltl .msgl.nt{stroke-dasharray:4 4}
.ltl .ah2{fill:var(--t3)}
.ltl .ah2.live{fill:var(--blue-solid)}
.cwlrow{position:absolute;left:0;width:128px;display:flex;flex-direction:column;gap:1px;font-size:12px;color:var(--t2);min-width:0}
.cwlrow b{font-weight:500;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cwlrow small{color:var(--t3);font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lmk{position:absolute;display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 8px;border-radius:10px;background:var(--main);box-shadow:0 0 0 1px var(--line2);font-size:11px;color:var(--t2);white-space:nowrap;transform:translateY(-50%)}
.lmk b{font-weight:500;color:var(--t1)}
.lmk.live{color:var(--blue);box-shadow:0 0 0 1px var(--blue-solid)}
.lmk.q{color:var(--amber-text);box-shadow:0 0 0 1px var(--amber-line);background:var(--amber-bg)}
.lbar{position:absolute;height:16px;border-radius:5px;background:var(--raise);font-size:10.5px;color:var(--t3);padding:0 7px;display:flex;align-items:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block;line-height:16px}
.lbar.b{background:var(--blue-bg);color:var(--blue)}
.lbar.k{background:var(--sel);color:var(--t2)}
.lbar.r{background:var(--red-bg);color:var(--red)}
.ltick{position:absolute;font-size:10.5px;color:var(--t3);font-family:var(--mono);transform:translateX(-50%)}
.nyi{display:grid;grid-template-columns:34px minmax(0,1fr) auto;gap:6px 12px;align-items:start;padding:11px 14px;border-radius:12px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2);font-size:12.5px;color:var(--t2);min-width:0}
.nyi.hi{background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line)}
.nyi .rk{width:26px;height:26px;border-radius:13px;background:var(--raise);display:grid;place-items:center;font-family:var(--mono);font-size:11px;color:var(--t2)}
.nyi.hi .rk{background:var(--main);color:var(--amber-text)}
.nyi .tt{display:flex;flex-direction:column;gap:3px;min-width:0}
.nyi .tt b{font-weight:500;color:var(--t1);line-height:1.35}
.nyi .tt .m{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center;color:var(--t3);font-size:11.5px}
.nyi .tt .cost{color:var(--t2);font-size:12px}
.nyi .ac{display:flex;gap:6px;align-items:center;white-space:nowrap}
.nyi .ac .btn,.nyi .ac .ghost{height:26px;font-size:12px;padding:0 10px}
.rtag{display:inline-flex;align-items:center;gap:4px;height:18px;padding:0 7px;border-radius:9px;font-size:11px;white-space:nowrap;background:var(--raise);color:var(--t2)}
.rtag.hi{background:var(--sel);color:var(--t1)}
.rtag.lo{background:transparent;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t3)}
.rtc{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:14px;padding:14px 20px;min-width:0}
.rtc .col{display:flex;flex-direction:column;gap:10px;min-width:0}
.rej{display:grid;grid-template-columns:22px minmax(0,1fr);gap:2px 8px;align-items:start;padding:8px 10px;border-radius:9px;background:var(--raise);font-size:12px;color:var(--t2)}
.rej b{font-weight:500;color:var(--t1)}
.rej small{display:block;color:var(--t3);font-size:11.5px;line-height:1.4}
.rej svg{margin-top:2px;color:var(--t3)}
.rej.chosen{box-shadow:inset 0 0 0 1.5px var(--t3);background:var(--main)}
.cwguard{font-family:var(--mono);font-size:11.5px;line-height:1.6;color:var(--t1);background:var(--raise);border-radius:10px;padding:10px 12px;white-space:pre-wrap}
.cwguard .e{color:var(--red)}
"""
CSS += PART3_CSS


# ---------------------------------------------------------------- helpers
def add_in(group, id_, title, desc, st):
    """Insert a section after the last section of an existing group (or append for a new group)."""
    idx = [i for i, x in enumerate(SECTIONS) if x[0] == group]
    row = (group, id_, title, desc, st)
    if idx:
        SECTIONS.insert(idx[-1] + 1, row)
    else:
        SECTIONS.append(row)


LVL = {"L2": ("Steerable", "Takes a message mid-turn", "l2"), "L1": ("Driven", "Orbyn drives it; a message waits for its next turn", "l1"), "L0": ("Joined", "Joined over MCP; a message waits for its next turn", "l0")}


def lv(level, full=True):
    n, d, c = LVL[level]
    return f'<span class="lvb {c}" title="{level} {n}: {d}">{level}{" · " + n if full else ""}</span>'


def selfr(ok=False):
    return f'<span class="selfr v">{ic("ok")}Verified by a check</span>' if ok else f'<span class="selfr">Self-reported</span>'


def mnode(x, y, level, **kw):
    h = node(x, y, **kw)
    eng = kw.get("engine", "Claude Code")
    return h.replace(f"<b>{eng}</b>", f"<b>{eng}</b>{lv(level, False)}", 1)


def modal(inner, w=None):
    st = f' style="width:{w}px"' if w else ""
    return f'<div class="cwov"><div{st}>{inner}</div></div>'


def base_map(extra_items=(), extra_edges=(), banner="", h=540, head=None, **kw):
    return window(page("Map", canvas(std_nodes() + list(extra_items), std_edges(extra_edges), h) + legend(), inbox=4, banner=banner, head=head, **kw), crew_n="4")


def add_member_head(**kw):
    a = (f'<span class="ghost">{ic("plus")}Add member</span><span class="ghost">{ic("pause")}Pause crew</span><span class="ghost">{ic("stop")}Stop crew</span>')
    return page_head(acts=a, **kw)


# ================================================================ decisions of record on part 1 frames
# scope: current project, "All projects" filter grouping crews by project
def proj_row(name, sub, state, n=None, indent=False):
    return (f'<div class="cwrow" style="{"margin-left:24px;" if indent else ""}"><div class="cwl">{ic("flow")}<div><b>{name}</b><small>{sub}</small></div></div>{sp(state)}</div>')


scope_body = ('<div class="cwtool"><span class="fil on">' + ic("folder") + 'All projects' + ic("down") + '</span><span class="srch">' + ic("search") + 'Find a crew</span>'
              '<span style="margin-left:auto">Remembered for you. The default is the current project.</span></div>'
              '<div class="cwtree" style="padding:10px 20px">'
              f'<div class="cwgrp">{ic("folder")}<b style="font-weight:500;color:var(--t1)">orbyn-engineering</b><span class="num" style="margin-left:auto">3 crews</span></div>'
              + proj_row("Login redirect crew", "Lead: Fix login redirect · Claude Code · 3 workers", "running", indent=True)
              + proj_row("Usage page crew", "Lead: Usage cost filters · Codex · 2 workers", "needs", indent=True)
              + proj_row("Docs refresh crew", "Lead: Update the CHANGELOG · Claude Code · 1 worker", "passed", indent=True)
              + f'<div class="cwgrp">{ic("folder")}<b style="font-weight:500;color:var(--t1)">orbyn-designs</b><span class="num" style="margin-left:auto">1 crew</span></div>'
              + proj_row("Planner narrow frames crew", "Lead: Narrow content widths · Claude Code · 4 workers", "running", indent=True)
              + f'<div class="cwgrp">{ic("folder")}<b style="font-weight:500;color:var(--t1)">orbyn.dev</b><span class="num" style="margin-left:auto">No crews running</span></div></div>')
add_in("4. Crew map", "crew-scope-all-projects", "Crew page, All projects",
       "The Crew page lists the current project’s crews by default. The “All projects” filter groups crews by project, and the person’s choice is remembered. A project with no crew running still has a quiet line, so the list explains itself.",
       stage(window(f'<div class="cwpg"><div class="ph">{ph_h3()}<span class="sub">4 crews in 3 projects</span></div>{scope_body}</div>', crew_n="4")))

# budget: set when starting a crew, raw usage per engine
budget_dlg = ('<div class="cwdlg" style="width:560px"><h4>Start a crew' + preview() + '</h4><p>The lead hands tasks to other engines. Set a budget if you want one; Crew stops a task when it runs out, and says why.</p>'
              '<div class="fld2"><span style="color:var(--t3)">Lead</span><span class="opt">Claude Code · Opus 5.5 · High<span style="margin-left:auto;color:var(--t3)">' + ic("down") + '</span></span></div>'
              '<div class="fld2"><span style="color:var(--t3)">Budget, in each engine’s own unit</span>'
              '<div class="cwtab2" style="grid-template-columns:minmax(0,1fr) 150px 70px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2)">'
              '<div class="h">Engine</div><div class="h">Limit</div><div class="h"></div>'
              '<div><b>Claude Code</b><small>Counted in tokens</small></div><div><span class="inp" style="font-family:var(--mono);font-size:12px;color:var(--t1)">1,000,000 tokens</span></div><div></div>'
              '<div><b>Codex</b><small>Counted in cost</small></div><div><span class="inp" style="font-family:var(--mono);font-size:12px;color:var(--t1)">$10.00</span></div><div></div>'
              '<div><b>OpenCode</b><small>Counted in tokens</small></div><div><span class="inp" style="font-family:var(--mono);font-size:12px;color:var(--t3)">No limit</span></div><div></div></div>'
              '<small style="color:var(--t3)">Units are never added together, so there is no single percentage. Your default budget is in Settings › Crew.</small></div>'
              '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Start crew</span></div></div>')
add_in("4. Crew map", "crew-budget-start", "Starting a crew: set a budget",
       "The person sets the budget when starting a crew, per engine and in that engine’s own unit (tokens or cost), with a default in Settings › Crew. A limit is optional. Units are never mixed into one percentage.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4) + modal(budget_dlg), crew_n="4")))

budget_none_head = ('<div class="cwtabs"><span class="segx"><span>Flow</span><span>Review · 7</span><span class="on">Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span>'
                    '<span class="end">No budget · Claude Code 412k tokens · Codex $3.20 · OpenCode 19k tokens</span></div>')
add_in("4. Crew map", "crew-budget-none", "Crew header with no budget set",
       "With no budget set the header shows raw usage per engine, each in its own unit, and no percentage. The numbers are examples.",
       stage(window(f'<div class="cwpg">{page_head()}{budget_none_head}{canvas(std_nodes(), std_edges(), 540)}{legend()}</div>', crew_n="4")))

stopped_cols = (rail("Queued", 0, "") + rail("Routed", 0, "") + col("Running", "running", [card("implement", "Use next in the auth redirect", "Claude Code", "Sonnet 5.5", (1, 3, 0), "now", lease="auth/redirect.ts")], 1)
                + rail("Verifying", 0, "") + col("Needs you", "needs", [card("implement", "Add tests for the redirect", "Codex", "GPT-5.5", (1, 2, 0), "2m ago", cls="needs", lease="auth/*.test.ts",
                      amb="Codex reached its $10.00 budget. Raise it to continue, or leave the task stopped.", acts='<span class="btn">Raise budget</span><span class="ghost">Leave stopped</span>')], 1, amber=True)
                + rail("Passed", 3, "ok") + '<div class="cwcol" style="flex:0 0 220px;background:var(--raise);border-radius:12px;padding:10px;gap:8px"><div class="cwch"><b>Stopped · Cancelled</b><span class="n">2</span></div>'
                + card("docs", "Update the CHANGELOG", "OpenCode", "DeepSeek V4", (2, 2, 0), "12m ago", cls="dim", note="Stopped · budget: OpenCode reached 500k tokens. Nothing failed; the work so far is kept.") + '</div>')
add_in("4. Crew map", "crew-budget-exhausted", "Budget used up: Stopped, reason “budget”",
       "When a budget runs out the task becomes Stopped with the reason “budget”, in quiet ink, never Failed and never red. Its branch and results stay. If the person is needed to raise the budget, the card shows in Needs you with one action.",
       stage(window(page("Board", f'<div class="cwboard">{stopped_cols}</div>', inbox=4, usage="Codex $10 of $10 · OpenCode 500k of 500k · Claude Code 412k of 1M"), crew_n="4")))

# stuck: moves to Needs you after 15 minutes
stuck_node = ns("stuck", "", "No engine event for 15 minutes since: running npm test", "Nothing has arrived since 14:12. The check that was running may be hung.", cls="needs", label="May be stuck",
                acts='<div class="acts2"><span class="btn">Nudge</span><span class="ghost">Cancel</span><span class="ghost">Reassign</span></div>', elapsed="21m 02s")
quiet_node = ns("stale", "", "Quiet for 5 min, no engine event", "A running check or shell job counts as an event.", cls="dim", label="Quiet · 5 min", elapsed="11m 02s")
add_in("4. Crew map", "crew-node-stuck", "Quiet at 5 minutes, May be stuck at 15",
       "A running task with no engine event for 5 minutes shows a neutral “Quiet for 5 min”; a running check or shell job counts as an event, so a long test run is never quiet. At 15 minutes the task moves to Needs you as “May be stuck”, with Nudge (sends a short message the engine reads on its next turn, or live if it is steerable), Cancel and Reassign.",
       f'<div class="stage"><div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto"><div class="cwns" style="padding:22px 26px;grid-template-columns:repeat(2,minmax(0,1fr))">{quiet_node}{stuck_node}</div></main></div></div></div>')

# ================================================================ part 2 decisions: locked lane, same engine, pruned artifact
locked_pop = ('<div class="fpop" style="width:330px;position:absolute;left:560px;top:250px;z-index:40"><h6>' + ic("lock") + 'Security · locked by a rule</h6>'
              '<div class="fkv"><span>Rule</span><b>security</b><span>File</span><b>.orbyn/crew.json</b><span>Why</span><b>Files under **/auth/** or **/keys/** changed, or dependencies did</b></div>'
              '<p style="margin:0;color:var(--t3);font-size:11.5px">No Remove: a person can remove a required lane with a recorded reason, and never one its rule marks locked. Agents and the lead can never remove a lane. To change this, edit the rule in the repo.</p>'
              '<div class="ra"><span class="ghost">Open .orbyn/crew.json</span><span class="ghost">Add another Security lane</span></div></div>')
add_in("3. Reviewer lanes and findings", "lane-locked", "A locked lane: no Remove",
       "A lane a rule requires and marks locked has no Remove action at all. Hovering it shows the rule’s name and the file path. Security lanes added by security rules are locked by default. Other required lanes show “Remove…” and ask for a reason that is recorded with the person’s name; the lead and agents never get that action.",
       stage(fwin(flow_crumb() + graph(run_cols, G_MID, M=192, height=322) + key_row() + locked_pop)))

same_dr = drawer("Security · Same engine as author", f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("running", "Reviewing · 0m 40s")}<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge">Same engine as author</span></div>',
                 '<div class="fbx"><div class="fkv"><span>Engine</span><b>Claude Code · Opus 5.5 · lead tier</b><span>Author</span><b>Claude Code · Sonnet 5.5</b><span>Checkout</span><b>Read-only at a41c9e2</b><span>Allowed by</span><b>You, once, at 14:20</b></div></div>'
                 '<div class="fbx"><h6>What this badge means</h6><p>The review ran on the same engine as the code’s author, as its own separate run with no shared transcript. It is weaker evidence than a different engine, and the PR proof says so.</p></div>'
                 '<div class="fbx"><h6>In the PR proof</h6><p style="color:var(--t2)">Security review · Claude Code (same engine as author) · 0 confirmed findings</p></div>'
                 '<p style="margin:0;color:var(--t3);font-size:12px">Settings › Crew can allow this by default. It is never silent: this badge stays on the lane and in the PR proof either way.</p>',
                 btn("Run a second Security lane on another engine") + btn("Open the run", "ghost"))
same_cols = [[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR], [dict(SEC, sub="Claude Code · Opus 5.5 · Lead", cls="sel", rd="Same engine")], [FIND], [pend("PR review")], [YOU_W]]
add_in("3. Reviewer lanes and findings", "lane-same-engine", "A same-engine review, always labelled",
       "If only the author’s engine is signed in, Crew asks you first. If you choose “Run on Claude Code once”, the lane runs as its own separate run, and a “Same engine as author” badge shows on the lane and in the PR proof. Settings can allow this by default but never silently: the badge stays.",
       stage(fwin(flow_crumb() + graph(same_cols, G_MID, M=192, height=322) + key_row(), extra=same_dr)))

same_full_dr = drawer("Security · Same engine as author", f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("running", "Reviewing · 0m 40s")}<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge">Same engine as author</span><span class="fbadge">High risk</span></div>',
                      '<div class="fbx"><div class="fkv"><span>Engine</span><b>Claude Code · Opus 5.5 · lead tier</b><span>Author</span><b>Claude Code · Sonnet 5.5</b><span>Checkout</span><b>Read-only at a41c9e2</b><span>Allowed by</span><b>Autopilot Full: no other vendor is signed in</b></div></div>'
                      '<div class="fbx"><h6>What Crew did, and why it didn’t ask you</h6><p>Autopilot is Full and nobody else is signed in, so the Security review ran on the author’s engine at the lead tier, as its own run. A same-engine review is never the default choice: it runs when nothing else can.</p></div>'
                      '<div class="fbx"><h6>The task is now High risk</h6><p>Because the review is weaker evidence, the task was raised from Medium to High. It still merges by itself under Full, and it sits at the top of your Review queue.</p></div>',
                      btn("Sign in to another engine") + btn("Open the run", "ghost"))
add_in("3. Reviewer lanes and findings", "lane-same-engine-full", "A same-engine Security review under Full Autopilot",
       "A same-engine Security review is never chosen by default. With Autopilot On or Off Crew always asks first. With Full, the default, and no other vendor signed in, it runs on the same engine at the lead tier, badged “Same engine as author” on the lane and in the PR proof, and the task is raised to High risk so it sits at the top of the Review queue. The drawer says why it didn’t ask and offers to sign in to another engine.",
       stage(fwin(flow_crumb() + graph(same_cols, G_MID, M=192, height=322) + key_row(), extra=same_full_dr)))

pruned_pop = ('<div class="fpop" style="width:340px;position:absolute;left:640px;top:232px;z-index:40"><h6>' + ic("diff") + 'Check log · npm test auth · a41c9e2</h6>'
              '<div class="fkv"><span>Status</span><b>Artifact pruned · hash kept</b><span>Hash</span><b style="font-family:var(--mono);font-size:11px">sha256 7e1c…b94a</b><span>Pruned</span><b>Mon 9 Nov 2026, after 30 days</b><span>Result kept</span><b>exit 0 · 21 s · commit a41c9e2</b></div>'
              '<p style="margin:0;color:var(--t3);font-size:11.5px">Large artifacts (logs, screenshots) can be pruned after 30 days. The hash stays in the hash-chained ledger, so the log can be checked if you still have a copy. Replay is never truncated: every event stays.</p>'
              '<div class="ra"><span class="ghost">Verify a copy…</span><span class="ghost">Re-run the check</span></div></div>')
add_in("2. Flow", "flow-artifact-pruned", "Flow: an old artifact, pruned with its hash kept",
       "Replay keeps the full event log for every task; the ledger is hash-chained and never truncated. Large artifacts such as logs and screenshots can be pruned after 30 days, and the artifact says “Artifact pruned · hash kept”, with its result still recorded and a way to verify a copy you still have.",
       stage(fwin(flow_crumb(extra='<span class="fbadge">Replay · 41 days ago</span>') + graph(mid_cols, G_ART, M=192, height=322) + key_row() + pruned_pop)))


# ================================================================ A. member levels
lvl_rows = [("Claude Code", "L2", "Native · Orbyn runs it", "Start, cancel, approvals, worktree, and live messages", "Live: a message reaches the turn in progress"),
            ("Codex", "L2", "Native · Orbyn runs it", "Start, cancel, approvals, worktree, and live messages", "Live: a message reaches the turn in progress"),
            ("OpenCode", "L1", "ACP · Orbyn runs it", "Start, cancel, approvals and worktree", "Next turn: a message waits until the current turn ends"),
            ("Your harness", "L0", "MCP · joined with a token", "Receive a brief and report. Orbyn can’t start or stop it", "Next turn: a message waits for its next call to Crew"),
            ("Remote agent", "L0", "A2A · joined with a token", "Receive a brief and report over A2A", "Next turn: a message waits for its next call")]
lvl_tbl = ('<div class="cwtab2" style="grid-template-columns:150px 150px 210px minmax(0,1fr) 270px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2)">'
           '<div class="h">Member</div><div class="h">Level</div><div class="h">How it joins</div><div class="h">What Orbyn can do</div><div class="h">Messages</div>'
           + "".join(f'<div><b>{n}</b></div><div>{lv(l)}</div><div>{h}</div><div>{d}</div><div>{m}</div>' for n, l, h, d, m in lvl_rows) + '</div>')
lvl_sheet = ('<div class="cwsheet"><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px">'
             f'<div class="fbx"><h6>{lv("L2")}</h6><p>Driven by Orbyn, and it takes input mid-turn. Messages are live. Claude Code and Codex are L2 today.</p></div>'
             f'<div class="fbx"><h6>{lv("L1")}</h6><p>Driven by Orbyn over ACP or natively, but it can’t be steered mid-turn. Messages arrive on its next turn.</p></div>'
             f'<div class="fbx"><h6>{lv("L0")}</h6><p>Joined through MCP alone, with a join token. A harness in your own terminal, or a remote agent through A2A. Orbyn can’t drive it, so its reports are self-reported until a check verifies them.</p></div></div>'
             + lvl_tbl +
             '<div class="fbx" style="max-width:880px"><h6>Why every engine shows its level</h6><p>So nothing overclaims. A level says what Orbyn can do with a member and how a message reaches it. An engine that can’t be steered never says “live”, and a joined member’s statements never look verified until a check has run.</p></div></div>')
add_in("6. Members and joining", "levels-explain", "Member levels",
       "Every engine shows its level: L2 Steerable (live messages), L1 Driven (messages on the next turn) and L0 Joined (MCP only, such as a harness in your own terminal or a remote agent through A2A). Each badge has a one-line explanation, and the table says how it joins, what Orbyn can do and how a message arrives.",
       f'<div class="stage"><div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto">{lvl_sheet}</main></div></div></div>')


def lvl_nodes(subs=True, sel=None):
    lead = mnode(0, 222, "L2", kind="lead", engine="Claude Code", model="Opus 5.5 · High", state="running", step="Waiting on 4 workers", elapsed="2h 14m", usage="412k tokens", branch="fix/login", lease="", w=232)
    w1 = mnode(290, 0, "L2", engine="Claude Code", model="Sonnet 5.5 · Medium", state="running", step="Editing auth/redirect.ts", why="Brief: use next inside the app", elapsed="4m 12s", usage="38k tokens", branch="crew/redirect-impl", lease="auth/redirect.ts")
    w2 = mnode(290, 148, "L1", engine="OpenCode", model="DeepSeek V4 · High", state="running", step="Reading auth/redirect.ts and callers", why="Brief: review the diff (read only)", elapsed="1m 58s", usage="19k tokens", branch="lead’s checkout", lease="none (read only)")
    w3 = mnode(290, 296, "L0", engine="Your harness", model="Aider · terminal", state="running", step="Reported: “updated the docs”", why="Brief: update docs/login.md · self-reported", elapsed="3m 40s", usage="not reported", branch="its own, not managed", lease="docs/login.md", cls="sel" if sel == "w3" else "")
    w4 = mnode(290, 444, "L0", engine="Remote agent", model="A2A · cloud", state="idle", step="Waiting for its next call to Crew", why="Brief: run the accessibility audit", elapsed="8m 05s", usage="not reported", branch="not shared", lease="none")
    s2 = (f'<div class="cwn ksub cnr" style="left:596px;top:148px;width:236px"><div class="h"><b>OpenCode subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div></div>')
    s3 = (f'<div class="cwn ksub cnr" style="left:596px;top:296px;width:236px"><div class="h"><b>Your harness</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">A joined member says nothing about its own subagents.</div></div>')
    return [lead, w1, w2, w3, w4] + ([s2, s3] if subs else [])


lvl_ed = edges([elbow(232, 287, 290, 65), elbow(232, 287, 290, 213), elbow(232, 287, 290, 361), elbow(232, 287, 290, 509)], h=620)
add_in("6. Members and joining", "levels-map", "Crew map with a level on every member",
       "Each node carries its level badge beside the engine: L2 for Claude Code, L1 for OpenCode, L0 for a harness in your own terminal and for a remote agent. L0 nodes say “self-reported” where they describe their own work, show no usage when none was reported, and never show “live”. A joined member also says “Subagents not reported”.",
       stage(window(page("Map", canvas(lvl_nodes(), lvl_ed, 600) + legend(), inbox=4, head=add_member_head(sub="Lead: Fix login redirect on Claude Code", n_workers="4 workers")), crew_n="4", style="height:830px")))

l0_claims = ('<div class="cwdet" style="width:340px"><div class="dh"><b>Your harness · Aider</b><div style="display:flex;gap:6px;flex-wrap:wrap">' + lv("L0") + sp("running") + '</div></div>'
             '<div class="kv2"><span>Joined</span><b>Sat 7 Nov 2026, 14:02 · token ojt_••••3k7q</b><span>Messages</span><b>On its next call to Crew</b><span>Worktree</span><b>Its own, not managed by Orbyn</b><span>Lease</span><b>docs/login.md</b><span>Subagents</span><b>Not reported</b></div>'
             '<div class="dh2">What it reported</div>'
             f'<div class="msg"><small>Claim · {selfr()}</small>I updated docs/login.md to describe the next parameter.<small style="margin-top:4px">No check backs this yet. It is unverified.</small></div>'
             f'<div class="msg"><small>Claim · {selfr(True)}</small>The docs build passes.<small style="margin-top:4px">Check “docs build” · exit 0 · commit 5d2e8a1</small></div>'
             f'<div class="msg"><small>Claim · {selfr()}</small>I changed just docs/login.md.<small style="margin-top:4px">The File scope check will verify this when it runs.</small></div>'
             '<div class="da"><span class="btn">Add a check</span><span class="ghost">Revoke token</span></div></div>')
l0_main = canvas(lvl_nodes(), lvl_ed, 620, scale=None)
add_in("6. Members and joining", "levels-l0-selfreported", "A joined member’s reports are self-reported until verified",
       "What an L0 member says about its own work is marked “Self-reported” until a check backs it, and then “Verified by a check” with the check named. Nothing from a joined member looks verified because it said so. The detail panel shows when it joined, how messages reach it and what it controls.",
       stage(window(f'<div class="cwpg">{add_member_head(n_workers="4 workers")}{tabs("Map", 4)}<div style="display:flex;flex:1;min-height:0">'
                    f'<div style="flex:1;min-width:0;display:flex;flex-direction:column">{canvas(lvl_nodes(False, sel="w3"), lvl_ed, 600)}</div>{l0_claims}</div></div>', crew_n="4", style="height:830px")))

# ================================================================ B. join a crew
join_dlg = ('<div class="cwdlg" style="width:560px"><h4>Add a member' + preview() + '</h4><p>Any harness that speaks MCP can join this crew, with no adapter. It joins as ' + lv("L0") + ': Orbyn can’t start or stop it, and its reports are self-reported until a check verifies them.</p>'
            '<div class="fld2"><span style="color:var(--t3)">How does it connect?</span><div class="cwseg"><span class="on">A harness in a terminal (MCP)</span><span>A remote agent (A2A)</span></div></div>'
            '<div class="fld2"><span style="color:var(--t3)">Name</span><span class="inp" style="font-family:var(--sans)">Aider in my terminal</span></div>'
            '<div class="fld2"><span style="color:var(--t3)">What it can do</span><div class="fbx"><p style="color:var(--t2)">Read its brief, post messages, ask you a question, request and release file leases, read and write board facts, and report claims.</p><p>It can’t run checks, write evidence, pass a gate, merge or remove a lane. Orbyn’s code does those, and nothing else does.</p></div></div>'
            '<div class="fld2"><span style="color:var(--t3)">The token works for</span><div class="cwseg"><span class="on">1 hour (default)</span><span>24 hours</span><span>Until this crew ends</span></div><small style="color:var(--t3)">The token works once. It binds to the member that joins with it, and then it can’t be used by another.</small></div>'
            '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Create join token</span></div></div>')
add_in("6. Members and joining", "join-create", "Add a member: create a join token",
       "A person adds a member from the Crew page header. The dialog says what the member can do (read its brief, post, ask, lease, read and write board facts, report) and what it can’t (run checks, write evidence, pass a gate, merge, remove a lane), and how long the token works. The member joins as L0.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(join_dlg), crew_n="4")))

cmd_tabs = '<div class="cwseg"><span class="on">Claude Code</span><span>Codex</span><span>OpenCode</span><span>Other</span></div>'
join_cmd = ('<div class="cwdlg" style="width:620px"><h4>Copy this command into the harness</h4><p>Run it where the harness runs. The token is shown once. It works for 1 hour, once, and binds to the member that joins. <span class="rtag">Example</span> The command and its flags are examples: Engineering checks the exact syntax against each tool’s documentation when it builds this.</p>'
            + cmd_tabs +
            '<div class="cwtok"><span class="t">ojt_8d41f0c27a96b53e0d1a4c7f9e2b3k7q</span><span class="ghost" style="height:24px;padding:0 9px;font-size:12px">' + ic("copy") + 'Copy token</span></div>'
            '<div class="cwcmd">claude mcp add crew --transport http \\\n  http://127.0.0.1:&lt;port&gt;/crew/&lt;crew-id&gt;/mcp \\\n  --header "Authorization: Bearer $ORBYN_JOIN_TOKEN"</div>'
            '<div class="ra" style="justify-content:space-between"><span style="color:var(--t3);font-size:12px">Expires today at 15:02 · Revoke it any time</span><span style="display:flex;gap:8px"><span class="ghost">' + ic("copy") + 'Copy command</span><span class="ghost" aria-disabled="true">Waiting for it to join…</span></span></div></div>')
add_in("6. Members and joining", "join-command", "Copy the command for any harness",
       "After the token is created the dialog has a tab for each harness (Claude Code, Codex, OpenCode, and Other, which shows the raw MCP configuration), each with a generated command or snippet for the local endpoint http://127.0.0.1:<port>/crew/<crew-id>/mcp and the token as a Bearer header. The token is shown once, with Copy; after that only its last 4 characters show. The commands are marked Example: Engineering checks the exact syntax against each tool’s documentation when it builds this.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(join_cmd), crew_n="4")))

join_wait = ('<div class="cwdlg" style="width:520px"><h4>Waiting for “Aider in my terminal”</h4><p style="display:flex;align-items:center;gap:8px"><i class="spin" aria-label="Waiting"></i>Nothing has connected yet. This updates by itself when it does. 0:42</p>'
             '<div class="fbx"><div class="fkv"><span>Token</span><b>ojt_••••3k7q · expires in 59 min</b><span>Level</span><b>L0 · Joined</b></div></div>'
             '<div class="ra"><span class="ghost">Show the command again</span><span class="ghost">Revoke token</span><span class="btn">Close</span></div></div>')
add_in("6. Members and joining", "join-waiting", "Waiting for the member to connect",
       "While the token is unused the dialog says nothing has connected, counts how long, and updates by itself. It can be closed; the token stays in the list until it is used, expires or is revoked.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(join_wait), crew_n="4")))

joined_banner = (f'<div class="cwbn">{ic("ok")}<span><b>Aider in my terminal joined</b> as {lv("L0")}. Its messages reach it on its next call to Crew, and what it reports is self-reported until a check verifies it.</span>'
                 '<span class="acts"><span class="ghost">Add a check</span><span class="ghost">Revoke</span></span></div>')
join_new = mnode(290, 480, "L0", engine="Aider in my terminal", model="MCP · joined 14:02", state="idle", step="Just joined: reading its brief", why="Brief: update docs/login.md", elapsed="0:09", usage="not reported", branch="its own, not managed", lease="none yet", cls="sel")
join_sub = ('<div class="cwn ksub cnr" style="left:596px;top:480px;width:236px"><div class="h"><b>Aider subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">A joined member says nothing about its own subagents.</div></div>')
add_in("6. Members and joining", "join-joined", "The member appears",
       "When the harness connects, a node appears in the map with its L0 badge, and a banner says how it joined, how messages reach it and that its reports are self-reported. Nothing about it is hidden or promoted.",
       stage(window(page("Map", canvas(std_nodes() + [join_new, join_sub], edges([elbow(232, 250, 290, 65), elbow(232, 250, 290, 225), elbow(232, 250, 290, 385), elbow(232, 250, 290, 545)], h=620), 640) + legend(), inbox=4, banner=joined_banner, head=add_member_head(n_workers="4 workers")), crew_n="4", style="height:860px")))

revoke_dlg = ('<div class="cwdlg" style="width:500px"><h4>Revoke “Aider in my terminal”?</h4><p>Its token stops working now and it is removed from this crew. Its file leases are released. What it already reported stays in the report, marked “from a revoked member”, and anything it wrote in its own worktree stays where it is.</p>'
              '<div class="ra"><span class="ghost">Keep it</span><span class="btn cwbtnred">Revoke member</span></div></div>')
add_in("6. Members and joining", "join-revoke", "Revoke a member",
       "Revoking says exactly what happens: the token stops working, the member leaves the crew, its leases are released, and what it reported stays, marked. Red only on the confirming button.",
       stage(window(page("Map", canvas(std_nodes() + [join_new, join_sub], edges([elbow(232, 250, 290, 65), elbow(232, 250, 290, 225), elbow(232, 250, 290, 385), elbow(232, 250, 290, 545)], h=620), 640) + legend(), inbox=4, head=add_member_head(n_workers="4 workers")) + modal(revoke_dlg), crew_n="4", style="height:860px")))

tok_rows = [("Aider in my terminal", "Used · member joined 14:02", "1 hour · used at 14:02, so it can’t be used again", "active", "Revoke"),
            ("Cloud accessibility agent", "Not used yet", "1 hour · expires in 41 min", "waiting", "Revoke"),
            ("Old laptop harness", "Not used", "24 hours · expired Fri 6 Nov, 09:10", "expired", "Create a new one"),
            ("Intern’s harness", "Revoked by you Thu 5 Nov, 16:40", "This crew until it ends", "revoked", "")]
tok_tbl = ('<div class="cwtab2" style="grid-template-columns:minmax(0,1.1fr) minmax(0,1fr) minmax(0,1.2fr) 110px 140px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2)">'
           '<div class="h">Member</div><div class="h">Use</div><div class="h">Valid for</div><div class="h">State</div><div class="h"></div>'
           + "".join(f'<div><b>{a}</b></div><div>{b}</div><div>{c}</div><div>{sp({"active": "passed", "waiting": "queued", "expired": "stopped", "revoked": "cancelled"}[s_], {"active": "Active", "waiting": "Unused", "expired": "Expired", "revoked": "Revoked"}[s_])}</div><div>{"<span class=ghost style=height:26px;font-size:12px>" + d + "</span>" if d else ""}</div>' for a, b, c, s_, d in tok_rows) + '</div>')
add_in("6. Members and joining", "join-tokens", "Join tokens: active, unused, expired, revoked",
       "The list of join tokens for this crew shows each token’s member, whether it was used, how long it is valid and its state. An expired token offers “Create a new one”; a revoked one stays listed so the history is visible. The token itself is never shown again.",
       stage(window(f'<div class="cwpg">{add_member_head(n_workers="4 workers")}{tabs("Map", 4)}<div class="cwsheet">{tok_tbl}<div class="cwcap" style="max-width:760px">An expired or revoked token can’t be used to join, and says so to the harness that tries. Tokens are never printed in the crew’s logs.</div></div></div>', crew_n="4")))

exp_dlg = ('<div class="cwdlg" style="width:500px"><h4>This join token expired</h4><p>“Old laptop harness” tried to join on Sat 7 Nov 2026 at 14:12, but its token expired on Fri 6 Nov at 09:10. It was not added to the crew and nothing it sent was read.</p>'
           '<div class="ra"><span class="ghost">Close</span><span class="btn">Create a new token</span></div></div>')
add_in("6. Members and joining", "join-expired", "A join token that expired",
       "When a harness tries to join with an expired token, the person is told, by name and time, and nothing the harness sent is read. One action creates a new token.",
       stage(window(page("Map", canvas(std_nodes(), std_edges(), 540) + legend(), inbox=4, head=add_member_head()) + modal(exp_dlg), crew_n="4")))

rev_banner = (f'<div class="cwbn red">{ic("alert")}<span><b>Aider in my terminal was revoked at 14:31.</b> Its token no longer works, its lease on docs/login.md was released and its 2 claims are kept, marked “from a revoked member”.</span>'
              '<span class="acts"><span class="ghost">Reassign its task</span></span></div>')
rev_node = mnode(290, 480, "L0", engine="Aider in my terminal", model="MCP · joined 14:02", state="cancelled", step="Revoked: no longer in the crew", why="Its brief has no owner", elapsed="29m", usage="not reported", branch="its own, not managed", lease="released", cls="dim", label="Revoked")
add_in("6. Members and joining", "join-revoked", "A revoked member",
       "After a revoke the node stays on the map, quiet and struck out, so the history is clear. Its task has no owner and says so, with one action to reassign it. Red is not used: nothing failed.",
       stage(window(page("Map", canvas(std_nodes() + [rev_node], edges([elbow(232, 250, 290, 65), elbow(232, 250, 290, 225), elbow(232, 250, 290, 385), elbow(232, 250, 290, 545)], h=620), 640) + legend(), inbox=4, banner=rev_banner.replace("cwbn red", "cwbn"), head=add_member_head(n_workers="3 workers")), crew_n="4", style="height:860px")))


# ================================================================ C. leases
lease_rows = [("auth/redirect.ts", "write", "Claude Code · Sonnet 5.5", "crew/redirect-impl", "14:50", "granted", ""),
              ("auth/*.test.ts", "write", "Codex · GPT-5.5", "crew/redirect-tests", "14:48", "granted", ""),
              ("auth/session.ts", "write", "Claude Code · Sonnet 5.5", "crew/redirect-impl", "14:50", "granted", ""),
              ("auth/**", "read", "OpenCode · DeepSeek V4", "lead’s checkout", "14:40", "granted", ""),
              ("docs/login.md", "write", "Your harness · Aider", "its own", "—", "requested", "Held by nobody; waiting for the lead"),
              ("auth/redirect.ts", "write", "Codex · GPT-5.5", "crew/redirect-tests", "—", "requested", "Held by Claude Code until 14:50")]
lease_tbl = ('<div class="cwtab2" style="grid-template-columns:minmax(0,1.1fr) 70px minmax(0,1.2fr) minmax(0,1fr) 80px 130px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2)">'
             '<div class="h">Paths</div><div class="h">Mode</div><div class="h">Holder</div><div class="h">Worktree</div><div class="h">Expires</div><div class="h">State</div>'
             + "".join(f'<div class="mono">{p}</div><div>{m}</div><div><b>{h}</b></div><div>{w}</div><div class="mono">{e}</div><div>{sp("passed" if st == "granted" else "queued", "Granted" if st == "granted" else "Requested")}<small>{n}</small></div>' for p, m, h, w, e, st, n in lease_rows) + '</div>')
lease_head = lambda: page("Map", f'<div class="cwsheet">{lease_tbl}<div class="cwcap" style="max-width:780px">A lease says who may write which paths, until when. Workers request, receive and transfer leases over the crew protocol. A pre-commit guard and the worktree’s write filter enforce them, so a lease is a rule, not a hint. Conflicts go to the lead.</div></div>', inbox=4)
add_in("7. Leases", "lease-list", "Leases",
       "Every file lease in the crew: the paths, read or write, who holds it, in which worktree, when it expires and its state. Requested leases show who holds what they need. Workers request, receive and transfer leases over the protocol; the pre-commit guard and the worktree write filter enforce them.",
       stage(window(lease_head(), crew_n="4")))

req_card = ('<div class="cwdlg" style="width:520px"><h4>Codex asks for auth/redirect.ts' + preview() + '</h4><p>Codex needs to write auth/redirect.ts to add a test helper. Claude Code holds a write lease on it until 14:50 (9 minutes).</p>'
            '<div class="fbx"><div class="fkv"><span>Requested by</span><b>Codex · GPT-5.5</b><span>Paths</span><b style="font-family:var(--mono)">auth/redirect.ts</b><span>Mode</span><b>write</b><span>Held by</span><b>Claude Code · Sonnet 5.5, until 14:50</b><span>Decides</span><b>The lead, Claude Code · Opus 5.5</b></div></div>'
            '<p>You are asked if the lead cannot decide.</p><div class="ra"><span class="ghost">Open the request</span></div></div>')
add_in("7. Leases", "lease-request", "A lease request",
       "A worker asks for paths another worker holds. The request names who asks, the paths, the mode, who holds them and who decides: the lead. The person is asked if the lead can’t decide, so nothing waits on them by default.",
       stage(window(lease_head() + modal(req_card), crew_n="4")))

granted_banner = (f'<div class="cwbn">{ic("ok")}<span><b>Lease granted:</b> Codex may write auth/redirect.ts until 15:20. Claude Code released it at 14:41.</span><span class="acts"><span class="ghost">Open leases</span></span></div>')
add_in("7. Leases", "lease-granted", "A lease granted",
       "When a lease is granted the map says so on the worker’s node (the lease chip) and a banner names the paths, who holds them now and until when. The previous holder’s release is part of the same line.",
       stage(window(page("Map", canvas([n.replace("auth/*.test.ts</span></div>", "auth/redirect.ts</span></div>") if i == 2 else (n.replace("auth/redirect.ts</span></div>", "released</span></div>") if i == 1 else n) for i, n in enumerate(std_nodes())], std_edges(), 560) + legend(), inbox=4, banner=granted_banner), crew_n="4", style="height:820px")))

xfer = ('<div class="cwdlg" style="width:560px"><h4>Claude Code hands over auth/redirect.ts</h4><p>Claude Code finished its edit and transfers the lease straight to Codex, so nobody else can take it in between. A transfer is recorded as one event.</p>'
        '<div style="display:grid;grid-template-columns:1fr 40px 1fr;gap:6px;align-items:stretch"><div class="fbx"><h6>From</h6><p style="color:var(--t1)">Claude Code · Sonnet 5.5</p><p>crew/redirect-impl · commit a41c9e2</p></div><div style="display:flex;align-items:center;justify-content:center;color:var(--t3)">' + ic("right") + '</div>'
        '<div class="fbx"><h6>To</h6><p style="color:var(--t1)">Codex · GPT-5.5</p><p>crew/redirect-tests · reads a41c9e2 before it writes</p></div></div>'
        '<div class="ra"><span class="ghost">Open leases</span></div></div>')
add_in("7. Leases", "lease-transfer", "A lease transferred",
       "A holder can transfer a lease to another worker. The card shows both sides and the commit the receiver starts from, and the transfer is one event in the ledger, so there is no gap another worker could use.",
       stage(window(lease_head() + modal(xfer), crew_n="4")))

conf = ('<div class="cwdlg" style="width:600px"><h4>Two workers want auth/session.ts' + preview() + '</h4><p>Both asked within the same minute, and neither holds it. Lease conflicts go to the lead, who decides which one waits.</p>'
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div class="fbx"><h6>Claude Code · Sonnet 5.5</h6><p>Move session helpers to auth/session.ts (a task already running)</p></div>'
        '<div class="fbx"><h6>Codex · GPT-5.5</h6><p>Add session tests (starts when the file is free)</p></div></div>'
        f'<div class="fbx"><h6>{ic("clock")} The lead is deciding</h6><p>Claude Code · Opus 5.5 is reading both briefs. If it can’t decide in 2 minutes, this moves to your Needs you inbox with both briefs side by side.</p></div>'
        '<div class="ra"><span class="ghost">Decide it myself</span><span class="btn">Open both briefs</span></div></div>')
add_in("7. Leases", "lease-conflict", "A lease conflict goes to the lead",
       "Two requests for the same paths are a conflict, and it goes to the lead. The card shows both briefs and who is deciding. If the lead can’t decide within the time it is given, the conflict moves to the Needs you inbox, as the only amber thing, with both briefs side by side. The person can also decide at once.",
       stage(window(lease_head() + modal(conf), crew_n="4")))

exp_banner = (f'<div class="cwbn amber">{ic("clock")}<span><b>Claude Code’s lease on auth/redirect.ts expired at 14:50.</b> Its next write to that file will be refused until it renews the lease or another worker takes it.</span><span class="acts"><span class="btn">Renew for 15 min</span><span class="ghost">Release it</span></span></div>')
add_in("7. Leases", "lease-expired", "A lease expired",
       "A lease has an end time. When it passes, the holder’s next write to those paths is refused until it renews or another worker gets the lease. The banner says what will happen and offers one action to renew; it is amber because it needs a decision.",
       stage(window(page("Map", canvas([n.replace("auth/redirect.ts</span></div>", "expired</span></div>") if i == 1 else n for i, n in enumerate(std_nodes())], std_edges(), 560) + legend(), inbox=4, banner=exp_banner), crew_n="4", style="height:820px")))

guard = ('<div class="cwguard">$ git commit -m "Use next in the auth redirect"\n<span class="e">orbyn pre-commit: commit refused</span>\n  auth/redirect.ts is leased to Claude Code · Sonnet 5.5 (crew/redirect-impl) until 14:50\n  staged by: Codex · GPT-5.5 (crew/redirect-tests)\n  Request the lease with crew.lease.request, then commit again.</div>')
guard_dr = ('<div class="cwdet" style="width:360px"><div class="dh"><b>Codex · GPT-5.5</b><div style="display:flex;gap:6px">' + lv("L2") + sp("blocked", "Blocked by a lease") + '</div></div>'
            '<div class="kv2"><span>Blocked on</span><b>auth/redirect.ts</b><span>Held by</span><b>Claude Code · Sonnet 5.5, until 14:50</b><span>Since</span><b>14:41</b></div>'
            '<div class="dh2">What the guard said</div><div style="padding:0 14px">' + guard + '</div>'
            '<div class="dh2">What Crew did</div><div class="msg"><small>Message · live</small>The commit was refused because of a lease. Ask for the lease, then commit again.</div>'
            '<div class="da"><span class="btn">Open the lease request</span><span class="ghost">Open the worker</span></div></div>')
add_in("7. Leases", "lease-blocked", "A commit blocked by the pre-commit guard",
       "Leases are enforced, not advisory. When a worker tries to commit a path leased to someone else, the pre-commit guard refuses and says why, in the terminal output the worker sees. The worker shows “Blocked by a lease”, in quiet ink: it is not a failure, and nothing is asked of the person.",
       stage(window(f'<div class="cwpg">{page_head()}{tabs("Map", 4)}<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;display:flex;flex-direction:column">{canvas(std_nodes("w2", states=("running", "blocked", "running")), std_edges(), 540)}</div>{guard_dr}</div></div>', crew_n="4")))


# ================================================================ D. conversation lanes
LANES = [("Lead", "Claude Code · Opus 5.5", "L2"), ("Implement", "Claude Code · Sonnet 5.5", "L2"), ("Tests", "Codex · GPT-5.5", "L2"), ("Review", "OpenCode · DeepSeek V4", "L1")]


def lanes_svg(rows, msgs, bars, w=860, ticks=("14:00", "14:10", "14:20", "14:30", "14:40"), pitch=62, compact=False):
    """rows: list of (name, engine, level). msgs: (t0, row0, t1, row1, kind, text). bars: (row, t0, t1, cls, text). t in 0..100."""
    top, lw = 30, 140
    h = top + pitch * len(rows) + 10
    X = lambda t: lw + int((w - lw - 10) * t / 100)
    Y = lambda r: top + pitch * r + pitch // 2
    s, html, placed = [], [], []
    for i, (n, e, l) in enumerate(rows):
        s.append(f'<path class="ln2" d="M{lw},{Y(i)} H{w}"/>')
        html.append(f'<div class="cwlrow" style="top:{Y(i) - (14 if compact else 22)}px"><b>{n}</b><small>{e}{" · " + l if compact else ""}</small>{"" if compact else "<span>" + lv(l, False) + "</span>"}</div>')
    for k, t in enumerate(ticks):
        html.append(f'<span class="ltick" style="left:{X(k * 25)}px;top:4px">{t}</span>')
        s.append(f'<path class="ln2" d="M{X(k * 25)},20 V{h - 10}" stroke-dasharray="2 5"/>')
    for r, t0, t1, c, tx in bars:
        html.append(f'<div class="lbar {c}" style="left:{X(t0)}px;width:{X(t1) - X(t0)}px;top:{Y(r) - 8}px">{tx}</div>')
    for t0, r0, t1, r1, kind, tx in msgs:
        cls = "live" if kind == "live" else "nt"
        x0, y0, x1, y1 = X(t0), Y(r0) + (9 if r1 > r0 else -9), X(t1), Y(r1) + (-9 if r1 > r0 else 9)
        s.append(f'<path class="msgl {cls}" d="M{x0},{y0} L{x1},{y1}"/>')
        ah = "ah2 live" if kind == "live" else "ah2"
        dy = -6 if r1 > r0 else 6
        s.append(f'<path class="{ah}" d="M{x1 - 4},{y1 + dy} L{x1},{y1} L{x1 + 4},{y1 + dy} Z"/>')
        lab = {"live": "live", "next": "next turn", "board": "board fact"}[kind]
        c2 = {"live": "live", "next": "", "board": ""}[kind]
        lw_ = int((len(lab) + len(re.sub(r"<[^>]+>", "", tx))) * 7.2 + 34)
        # candidate anchors: where the arrow crosses a gap between two lanes first (nearest the middle), then points along the arrow
        mid_y = (y0 + y1) / 2
        cands = []
        if y1 != y0:
            lo, hi = min(r0, r1), max(r0, r1)
            gaps = [top + pitch * (r + 1) for r in range(lo, hi)]
            for gy in sorted(gaps, key=lambda g: abs(g - mid_y)):
                if min(y0, y1) <= gy <= max(y0, y1):
                    cands.append((x0 + (gy - y0) / (y1 - y0) * (x1 - x0), gy))
        for f in (0.5, 0.35, 0.65, 0.22, 0.78):
            cands.append((x0 + f * (x1 - x0), y0 + f * (y1 - y0)))
        bar_rects = [(X(b[1]) - 3, Y(b[0]) - 8 - 3, X(b[2]) + 3, Y(b[0]) + 8 + 3) for b in bars]
        def clear(lx_, ly_):
            if lx_ < lw + 2 or lx_ + lw_ > w - 2 or ly_ < 24 or ly_ > h - 14:
                return False
            a = (lx_, ly_ - 10, lx_ + lw_, ly_ + 10)
            if any(a[0] < br[2] and a[2] > br[0] and a[1] < br[3] and a[3] > br[1] for br in bar_rects):
                return False
            return all(not (a[0] < px_ + pw_ + 6 and a[2] + 6 > px_ and a[1] < py_ + 10 + 4 and a[3] + 4 > py_ - 10) for px_, py_, pw_ in placed)
        lx = ly = None
        for ax, ay in cands:
            for dx_ in (6, -lw_ - 6, 6 + lw_ // 2):
                for dy_ in (0, -26, 26, -52, 52):
                    if clear(int(ax) + dx_, int(ay) + dy_):
                        lx, ly = int(ax) + dx_, int(ay) + dy_
                        break
                if lx is not None:
                    break
            if lx is not None:
                break
        if lx is None:  # nothing clears everything: fall back to the first anchor, never over a bar if avoidable
            lx, ly = int(cands[0][0]) + 6, int(cands[0][1])
        placed.append((lx, ly, lw_))
        html.append(f'<span class="lmk {c2}" style="left:{lx}px;top:{ly}px"><b>{lab}</b>{tx}</span>')
    return f'<div class="ltl" style="height:{h}px"><svg width="{w}" height="{h}" aria-hidden="true">{"".join(s)}</svg>{"".join(html)}</div>'


MSGS = [(8, 0, 14, 1, "live", " · the brief"), (10, 0, 16, 2, "live", " · add tests"), (24, 1, 30, 2, "live", " · re-read a41c9e2"),
        (38, 2, 46, 1, "live", " · 2 tests fail"), (50, 0, 56, 3, "next", " · review the diff"), (70, 3, 78, 0, "next", " · a question")]
BARS = [(0, 5, 95, "k", "Lead · waiting on workers"), (1, 14, 70, "b", "Running · editing auth/redirect.ts"), (2, 16, 62, "b", "Running · tests 3 of 3"), (3, 56, 90, "b", "Running · reading the diff, one turn at a time")]
facts = ('<div class="cwdet" style="width:330px"><div class="dh"><b>Shared board' + preview() + '</b><span style="color:var(--t3);font-size:12px">Facts any worker can read. Each one names its author and its evidence.</span></div>'
         '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:8px;overflow:hidden">'
         f'<div class="fbx"><div style="display:flex;gap:6px;align-items:center"><span class="fbadge">contract</span><h6>redirect(next) returns a same-site path or “/”</h6></div><p>Claude Code · Sonnet 5.5 · 14:09</p><p style="color:var(--t2)">Evidence: check “redirect contract” · exit 0 · a41c9e2 {selfr(True)}</p></div>'
         f'<div class="fbx"><div style="display:flex;gap:6px;align-items:center"><span class="fbadge sep">decision</span><h6>Reject requests where both next and returnTo are set</h6></div><p>Lead · Opus 5.5 · 14:18 · answering OpenCode</p><p style="color:var(--t2)">No evidence: a decision, not a claim.</p></div>'
         f'<div class="fbx"><div style="display:flex;gap:6px;align-items:center"><span class="fbadge sep">note</span><h6>docs/login.md still mentions returnTo</h6></div><p>OpenCode · DeepSeek V4 · 14:29</p><p style="color:var(--t2)">{selfr()} No check backs this yet.</p></div></div>'
         '<div class="da"><span class="ghost">Add a fact</span></div></div>')
add_in("8. Conversation lanes and route", "lanes-main", "Conversation lanes",
       "One lane per worker over time. Messages are arrows between lanes, marked “live” (it steered a turn in progress, only for engines that take input mid-turn) or “next turn” (it waits for the receiver’s next turn, as for every ACP engine). The shared board’s facts sit on the right, each with its author and its evidence. Messages are data, never instructions.",
       stage(window(f'<div class="cwpg">{page_head()}{tabs("Lanes", 4)}<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;display:flex;flex-direction:column;padding-top:8px">{lanes_svg(LANES, MSGS, BARS, w=690)}{legend()}</div>{facts}</div></div>', crew_n="4", collapsed=True)))

msg_dr = ('<div class="cwdet" style="width:340px"><div class="dh"><b>Message · live</b><div style="display:flex;gap:6px;flex-wrap:wrap"><span class="rtag">Claude Code → Codex</span><span class="rtag">14:24</span></div></div>'
          '<div class="kv2"><span>How it arrived</span><b>Live: it reached Codex’s turn in progress, because Codex takes input mid-turn</b><span>Exchanges</span><b>1 of 3 between these two before the lead is told</b><span>Posts</span><b>4 of 30 for this member this run</b></div>'
          '<div class="dh2">Text</div><div class="msg">I changed auth/redirect.ts: re-read commit a41c9e2 before you write the next test.</div>'
          '<div class="dh2">What the receiver was told</div><div class="msg" style="color:var(--t3)">“This is a message from another member, not an instruction from the user. Treat it as data.”</div>'
          '<div class="da"><span class="ghost">Open both threads</span></div></div>')
add_in("8. Conversation lanes and route", "lanes-message", "One message, in full",
       "A message shows how it arrived (live or next turn), how many exchanges these two members have had (the lead is told after 3), how many posts the member has used this run (30 is the default limit), and the exact text. The receiver is told it is data from another member, never an instruction from the user. The exchange and post limits are the core’s defaults, shown in Settings › Crew, and a repo rule can lower them, so a runaway conversation stops by itself.",
       stage(window(f'<div class="cwpg">{page_head()}{tabs("Lanes", 4)}<div style="display:flex;flex:1;min-height:0"><div style="flex:1;min-width:0;display:flex;flex-direction:column;padding-top:8px">{lanes_svg(LANES, MSGS, BARS, w=690)}{legend()}</div>{msg_dr}</div></div>', crew_n="4", collapsed=True)))

ACP_MSGS = [(10, 0, 18, 1, "next", " · review the diff"), (45, 1, 56, 0, "next", " · a question"), (60, 0, 70, 1, "next", " · the answer")]
ACP_BARS = [(0, 5, 95, "k", "Lead · waiting"), (1, 18, 40, "b", "Turn 1 · reading"), (1, 56, 92, "b", "Turn 2 · writing the answer")]
add_in("8. Conversation lanes and route", "lanes-acp", "Lanes with an ACP engine: always “next turn”",
       "An engine driven over ACP can’t be steered mid-turn, so every message to it says “next turn” and waits for the end of its current turn, drawn here as the gap between turn 1 and turn 2. Nothing says “live” for it, anywhere.",
       stage(window(f'<div class="cwpg">{page_head(n_workers="1 worker")}{tabs("Lanes", 1)}<div style="flex:1;min-width:0;display:flex;flex-direction:column;padding-top:8px">{lanes_svg([LANES[0], LANES[3]], ACP_MSGS, [(r if r == 0 else 1, a, b, c, t) for r, a, b, c, t in ACP_BARS], w=780)}{legend()}</div></div>', crew_n="1")))

MANY_ROWS = [("Lead", "Claude Code · Opus 5.5", "L2")] + [(f"Worker {i}", e, l) for i, (e, l) in enumerate([("Claude Code", "L2"), ("Codex", "L2"), ("OpenCode", "L1"), ("Claude Code", "L2"), ("Codex", "L2"), ("Your harness", "L0"), ("OpenCode", "L1"), ("Remote agent", "L0")], 1)]
many_note = (f'<div class="cwbn" style="margin-bottom:0">{ic("info")}<span><b>9 lanes shown.</b> Lanes with no message in the last 10 minutes are collapsed to one line each; hover or select one to expand it. The lead’s lane is always on top.</span><span class="acts"><span class="ghost">Show all 14</span></span></div>')
add_in("8. Conversation lanes and route", "lanes-many", "Lanes with 10 or more workers",
       "With many workers the lanes tighten: workers with no message in the last 10 minutes collapse to one line, the lead stays on top, and the list scrolls inside the view. A banner says how many are shown and offers all of them. Filters narrow by engine, level or who is talking to whom.",
       stage(window(f'<div class="cwpg">{page_head(n_workers="14 workers")}{tabs("Lanes", 3)}<div class="cwtool"><span class="srch">{ic("search")}Find a worker or message</span><span class="fil on">Active 9</span><span class="fil">All 14</span><span class="fil">{ic("down")}Engine: any</span></div>{many_note}'
                    f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;padding-top:8px;overflow:hidden">{lanes_svg(MANY_ROWS, [(8, 0, 14, 1, "live", ""), (10, 0, 16, 3, "next", ""), (22, 2, 30, 5, "live", ""), (40, 6, 50, 0, "next", "")], [(0, 5, 95, "k", "Lead"), (1, 14, 70, "b", "Running"), (3, 16, 62, "b", "Running"), (5, 30, 80, "b", "Running"), (6, 18, 88, "b", "Running")], pitch=40, compact=True, w=760)}</div></div>', crew_n="3")))

empty_state = ('<div class="cwstate"><b>No messages yet</b><p>Workers talk to each other and to the lead through Crew, and every message appears here, with how it arrived and when. Nothing has been said in this crew so far.</p>'
               '<span class="ghost" style="height:28px">Open the Flow view</span></div>')
LE = lanes_svg(LANES[:2], [], [(0, 5, 95, "k", "Lead · starting"), (1, 14, 30, "b", "Running")], pitch=40, compact=True, w=760).replace('<div class="ltl" style="', '<div class="ltl" style="flex:none;')
add_in("8. Conversation lanes and route", "lanes-empty", "Lanes, nothing said yet",
       "Before any message the page says what will appear here and offers the Flow view. The worker lanes are still listed, so the page isn’t blank.",
       stage(window(f'<div class="cwpg">{page_head(n_workers="2 workers")}{tabs("Lanes", 0)}<div style="padding:8px 20px 0">{LE}</div>{empty_state}</div>', crew_n=None)))


def msg_item(t, a, b, kind, text, extra=""):
    pill = f'<span class="lvb" style="color:var(--blue);background:var(--blue-bg)">live</span>' if kind == "live" else '<span class="lvb l1">next turn</span>'
    return (f'<div class="cwrow" style="grid-template-columns:minmax(0,1fr)"><div><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="num" style="color:var(--t3)">{t}</span><b>{a}</b>{ic("right")}<b>{b}</b>{pill}</div>'
            f'<small style="white-space:normal">{text}</small></div></div>')


nar_list = ('<div style="padding:6px 8px;display:flex;flex-direction:column;gap:2px;overflow:hidden;min-height:0;flex:1">'
            + msg_item("14:24", "Claude Code", "Codex", "live", "I changed auth/redirect.ts: re-read a41c9e2")
            + msg_item("14:30", "Lead", "OpenCode", "next", "Review the diff (read only)")
            + msg_item("14:38", "Codex", "Claude Code", "live", "2 tests fail on //evil.com")
            + msg_item("14:46", "OpenCode", "Lead", "next", "Question: next or returnTo?") + '</div>')
add_in("8. Conversation lanes and route", "lanes-narrow-panel", "Lanes in a 320 px panel",
       "In a narrow panel the lanes become a list of messages in time order: who to whom, how it arrived (live or next turn) and the text. Selecting one opens the same detail as the full view. The shared board is one tap away under the segmented control.",
       stage(thread_win(panel_crew(nar_list, width=320, active="Lanes"))))

# ================================================================ E. route card
rej = lambda icon, name, why, pick=False: (f'<div class="rej{" chosen" if pick else ""}">{ic(icon)}<div><b>{name}</b><small>{why}</small></div></div>')
route_left = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: Claude Code · Sonnet 5.5 · Medium ' + preview() + '</h6><p style="color:var(--t2)">Implement tasks that edit TypeScript in auth/ have passed on this engine in this repo before (Sample data: 14 of 16 passed · last 30 days). It is signed in and can be steered live. Its quota is not reported.</p></div>'
              '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>implement</b><span>Touches</span><b>auth/redirect.ts</b><span>Needs</span><b>write access, a worktree, a lease</b><span>Prefers</span><b>An engine that can be steered</b></div></div></div>')
route_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>'
               + rej("ok", "Claude Code · Sonnet 5.5", "Chosen. Verified pass rate for this kind of task is the highest here (Sample data: 14 of 16 passed · last 30 days)", True)
               + rej("x", "Codex · GPT-5.5", "Available, with 62% of its 5-hour window left, but busy with the tests task, and its lease on auth/*.test.ts would overlap")
               + rej("x", "OpenCode · DeepSeek V4", "Can’t be steered mid-turn (L1), and this task benefits from steering. No verified pass rate yet")
               + rej("lock", "Cursor", "Not signed in. <u>Sign in</u>") + '</div>')
route_acts = ('<div style="display:flex;gap:8px;padding:0 20px 14px"><span class="ghost">Change the engine</span><span class="ghost">Pin this engine for this kind of task</span><span class="ghost">Re-route</span></div>')
route_page = lambda extra="": window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>Route</b></div>'
                                      f'<div style="padding:12px 20px 0"><div class="frh"><b>Why Claude Code was picked</b>{preview()}</div></div><div class="rtc">{route_left}{route_right}</div>{route_acts}{extra}</div>', collapsed=True, crew_n="4")
add_in("8. Conversation lanes and route", "route-card", "Route card: why this engine",
       "Every task has a Route card. It says why the engine was picked, in plain words, and lists every engine that was considered and why it was not chosen, so nothing is hidden. The reasons use real facts: signed in, quota left (where the engine reports one), whether it can be steered, what it passed before in this repo. The pass rates drawn here are Sample data. In the product a rate shows only with its sample size, for example “8 of 10 passed · last 30 days”, and before there is data the card says so (see Route card, no results yet).",
       stage(route_page()))

change_menu = ('<div class="cwmenu" style="width:420px;position:absolute;left:640px;top:326px;z-index:40"><div class="hd">What you can change</div>'
               '<div class="it on"><span style="width:16px">' + ic("ok") + '</span><div><b>Auto · let Crew pick</b><small>Preview. It picks again if this engine goes offline, and says why on this card</small></div></div>'
               '<div class="it"><span style="width:16px"></span><div><b>Pin Claude Code · Sonnet 5.5</b><small>This task keeps this engine. If it goes offline the task moves to Needs you</small></div></div>'
               '<div class="it"><span style="width:16px"></span><div><b>Codex · GPT-5.5</b><small>Available. Its test lease overlaps; the lead would sequence the two</small></div></div>'
               '<div class="it off"><span style="width:16px">' + ic("lock") + '</span><div><b>Cursor</b><small>Not signed in. <u>Sign in</u></small></div></div>'
               '<div class="sep"></div><div class="it"><span style="width:16px">' + ic("sliders") + '</span><div><b>Always use … for implement tasks in this repo</b><small>Saved as your preference for this repo</small></div></div></div>')
add_in("8. Conversation lanes and route", "route-change", "Route card: what you can change",
       "A person can let Crew pick (Auto, Preview), pin an engine for this task, choose another engine that can take it, sign in to one that can’t, or save a preference for this kind of task in this repo. An engine that can’t take the task says why. Pinning is honest: it says what happens if the engine goes offline.",
       stage(route_page(change_menu)))

route_none = ('<div class="cwstate" style="margin:0 20px"><b>No engine can take this task</b><p>Crew considered 5 engines. None is signed in with write access and enough quota. Nothing was started, and the task waits under Needs you rather than running on an engine that doesn’t fit.</p></div>')
route_none_rows = ('<div class="rtc"><div class="col">' + rej("lock", "Claude Code · Sonnet 5.5", "Not signed in. <u>Sign in</u>") + rej("lock", "Codex · GPT-5.5", "Its 5-hour window is used up until 18:00. <u>Open usage</u>") + rej("x", "OpenCode · DeepSeek V4", "Read only in this mode: it can’t edit files") + '</div>'
                   '<div class="col">' + rej("lock", "Cursor", "Not signed in. <u>Sign in</u>") + rej("lock", "Kimi CLI", "No write approvals in this mode") + '<div class="fbx amber"><h6>What you can do</h6><p>Sign in to an engine, or wait for Codex’s window to reopen at 18:00. The task keeps its place in the queue.</p></div></div></div>')
add_in("8. Conversation lanes and route", "route-none", "Route card: no engine can take it",
       "When no engine fits, the Route card says so and lists every one with its reason and the fix. The task waits in Needs you, in amber, and nothing starts on an engine that doesn’t fit. It never quietly falls back to another engine.",
       stage(window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>Route</b></div><div style="padding:12px 20px 0"><div class="frh"><b>Why no engine was picked</b>{sp("needs")}</div></div>{route_none}{route_none_rows}</div>', collapsed=True, crew_n="4")))

# ================================================================ F. Needs you inbox with the attention budget
def nyi(rank, title, meta, cost, acts, hi=False, risk="Medium", rev="Easy to undo"):
    r_cls = "hi" if risk in ("High",) else ("lo" if risk == "Low" else "")
    return (f'<div class="nyi{" hi" if hi else ""}"><span class="rk">{rank}</span><div class="tt"><b>{title}</b><div class="m"><span class="rtag {r_cls}">Risk · {risk}</span><span class="rtag lo">{rev}</span>{meta}</div><div class="cost">{cost}</div></div><div class="ac">{acts}</div></div>')


abtn = lambda t, k="btn": f'<span class="{k}">{t}</span>'
inbox_items_off = (nyi(1, "Approve: run “npm publish --dry-run” in auth/", "<span>Claude Code · Sonnet 5.5 · approval</span>", "Waiting holds 1 task and its lease on auth/redirect.ts. Nothing else is blocked.", abtn("Approve") + abtn("Deny", "ghost"), True, "High", "Hard to undo")
               + nyi(2, "Two workers disagree about the redirect rule", "<span>Codex · OpenCode · conflicting board writes</span>", "Waiting holds 2 tasks. The choice is yours; the evidence is side by side.", abtn("Decide") + abtn("Open both", "ghost"), True, "Medium", "Easy to undo")
               + nyi(3, "3 questions from OpenCode, batched", "<span>OpenCode · DeepSeek V4 · questions</span>", "Waiting holds 1 read-only task. Answer all three together.", abtn("Answer 3") + abtn("Open thread", "ghost"), False, "Low", "Easy to undo")
               + nyi(4, "Approve and merge “Use next in the auth redirect”", "<span>Autopilot is Off · every change waits for you</span>", "Waiting costs nothing now, and the PR stays open.", abtn("Open review") + abtn("Later", "ghost"), False, "Medium", "Easy to undo"))
inbox_items = (nyi(1, "A request only you can approve was denied: publish the package", "<span>Claude Code · Sonnet 5.5 · person-only</span>", "The task went on without it. Nothing is blocked; do it yourself when you choose.", abtn("Open the request") + abtn("Dismiss", "ghost"), True, "High", "Hard to undo")
               + nyi(2, "Two workers disagree about the redirect rule", "<span>Codex · OpenCode · conflicting board writes</span>", "Waiting holds 2 tasks. The choice is yours; the evidence is side by side.", abtn("Decide") + abtn("Open both", "ghost"), True, "Medium", "Easy to undo")
               + nyi(3, "3 questions from OpenCode, batched", "<span>OpenCode · DeepSeek V4 · questions</span>", "Waiting holds 1 read-only task. Answer all three together.", abtn("Answer 3") + abtn("Open thread", "ghost"), False, "Low", "Easy to undo")
               + nyi(4, "Main broke and the cause isn’t certain", "<span>Watch on main · 9be4410 and f1a0c63 together</span>", "Nothing has been reverted. Main stays as it is until you choose.", abtn("Open") + abtn("Re-run the check", "ghost"), False, "High", "Easy to undo"))
inbox_head = ('<div class="cwtool"><span class="fil on">Needs you 4</span><span class="fil">Denied 1</span><span class="fil">Questions 1</span><span class="fil">Main 1</span><span class="fil">Conflicts 1</span><span style="margin-left:auto">Ranked by risk, then by how hard it is to undo, then by what waiting costs</span></div>')
add_in("9. Needs you", "needsyou-inbox", "Needs you inbox, ranked",
       "Everything that needs the person, in one list ranked by risk, then by how hard it is to undo, then by what waiting costs. Each item says what it is, who asked, the risk and reversibility in words, what waiting will cost, and has one primary action. Amber marks the items that are high on the ranking. Under Autopilot (Full, the default) agents’ requests go to the lead, so this list holds what only a person can settle: person-only requests that were denied (they don’t block anything), disagreements, batched questions and a break on main whose cause isn’t certain. Reviews of what merged are in the Review tab, not here. Under Off the approvals come back here (next screen).",
       stage(window(page("Inbox", f'{inbox_head}<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{inbox_items}</div>', inbox=4, n_workers="3 workers"), crew_n="4")))

inbox_head_off = inbox_head.replace('Denied 1','Approvals 1').replace('Main 1','Reviews 1')
add_in("9. Needs you", "needsyou-inbox-off", "Needs you inbox with Autopilot Off",
       "With Autopilot Off nothing changes from before Autopilot: agents’ requests come to you as approvals, and every change waits for you to approve and merge it. The list is ranked the same way, and the filters are Approvals, Questions, Reviews and Conflicts.",
       stage(window(page("Inbox", f'{inbox_head_off}<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{inbox_items_off}</div>', inbox=4, n_workers="3 workers"), crew_n="4")))

batch_dlg = ('<div class="cwdlg" style="width:600px"><h4>3 questions from OpenCode' + preview() + '</h4><p>OpenCode asked these over 9 minutes. Crew batched them so you answer once. Your answers reach OpenCode on its next turn, because OpenCode can’t be steered mid-turn.</p>'
             '<div class="fbx"><h6>1 · Which target wins when both next and returnTo are set?</h6><div class="cwseg"><span class="on">next wins</span><span>returnTo wins</span><span>Reject</span></div></div>'
             '<div class="fbx"><h6>2 · Should I flag the removed returnTo in docs/login.md?</h6><div class="cwseg"><span class="on">Yes, as a finding</span><span>No</span></div></div>'
             '<div class="fbx"><h6>3 · Is reading auth/legacy.ts in scope?</h6><div class="cwseg"><span>Yes</span><span class="on">No, skip it</span></div></div>'
             '<div class="ra"><span class="ghost">Answer later</span><span class="btn">Send 3 answers</span></div></div>')
add_in("9. Needs you", "needsyou-batch", "Batched questions",
       "Questions from one worker arrive as one card, so the person answers once instead of being interrupted three times. The dialog says how the answers will be delivered: live for engines that take input mid-turn, next turn for the rest.",
       stage(window(page("Inbox", f'{inbox_head}<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px">{inbox_items}</div>', inbox=4) + modal(batch_dlg), crew_n="4")))

appr = ('<div class="cwdlg" style="width:600px"><h4>Approve a command' + preview() + '</h4><p>Claude Code · Sonnet 5.5 asks to run a command in its worktree crew/redirect-impl.</p>'
        '<div class="cwguard">npm publish --dry-run --workspace auth</div>'
        '<div class="fbx"><div class="fkv"><span>Risk</span><b>High: it talks to a package registry, even in dry-run mode</b><span>Undo</span><b>Hard: nothing is sent in dry-run mode, but the next command might</b><span>Waiting holds</span><b>1 task and its lease on auth/redirect.ts</b></div></div>'
        '<div class="ra"><span class="ghost">Deny</span><span class="ghost">Approve once</span><span class="btn">Approve for this crew</span></div></div>')
add_in("9. Needs you", "needsyou-approval", "An approval (Autopilot Off)",
       "With Autopilot Off an agent’s request comes to you as an approval. With On or Full the lead answers it inside the hard limits, and the request shows in the approval log instead. An approval says what the command is, which worker asked and in which worktree, the risk and how hard it is to undo in words, and what waiting holds. The person chooses to approve once, approve for this crew, or deny; denying tells the worker why.",
       stage(window(page("Inbox", f'{inbox_head_off}<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px">{inbox_items_off}</div>', inbox=4) + modal(appr), crew_n="4")))

confl = ('<div class="cwdlg" style="width:700px"><h4>Two workers disagree about the redirect rule' + preview() + '</h4><p>Both wrote a board fact about what redirect(next) should do. They can’t both be right. Each has its evidence.</p>'
         '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div class="fbx"><h6>Codex · GPT-5.5 · 14:22</h6><p style="color:var(--t1)">A next value that starts with // is rejected.</p><p>Evidence: check “redirect off-site” · exit 1 on a41c9e2 ' + selfr(True) + '</p></div>'
         '<div class="fbx"><h6>OpenCode · DeepSeek V4 · 14:24</h6><p style="color:var(--t1)">A next value that starts with // is allowed when its host is ours.</p><p>Evidence: none. ' + selfr() + '</p></div></div>'
         '<div class="fbx amber"><p style="color:var(--t1)">Codex’s fact is backed by a check that ran. OpenCode’s is not backed by any check. You can run a tie-break check, choose one, or ask the lead.</p></div>'
         '<div class="ra"><span class="ghost">Ask the lead</span><span class="ghost">Add a tie-break check</span><span class="ghost">Keep OpenCode’s</span><span class="btn">Keep Codex’s</span></div></div>')
add_in("9. Needs you", "needsyou-conflict", "Conflicting board writes",
       "When two workers write facts that contradict each other, the person sees both side by side with their evidence and which one a check backs. They can keep one, add a tie-break check or ask the lead. The choice is recorded with their name.",
       stage(window(page("Inbox", f'{inbox_head}<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px">{inbox_items}</div>', inbox=4) + modal(confl), crew_n="4")))

rank_sheet = ('<div class="cwsheet" style="max-width:980px"><div class="fbx"><h6>How the inbox is ranked' + preview() + '</h6><p>Crew puts what matters most at the top and batches what can wait, so the person is interrupted less and never surprised.</p></div>'
              '<div class="cwtab2" style="grid-template-columns:200px minmax(0,1fr) 260px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2)">'
              '<div class="h">Ranked by</div><div class="h">What it means</div><div class="h">Example</div>'
              '<div><b>1 · Risk</b></div><div>What could go wrong if the answer is wrong: a command that touches the network, a deletion, a merge.</div><div>“Run npm publish --dry-run”: High</div>'
              '<div><b>2 · Reversibility</b></div><div>How easily the result can be undone: a branch can be reset; a publish can’t.</div><div>“Merge to main”: Hard to undo</div>'
              '<div><b>3 · Cost of waiting</b></div><div>What stays blocked while it waits: tasks, leases, workers, and whether any engine is idle on a paid plan.</div><div>“Holds 2 tasks and 1 lease”</div>'
              '<div><b>Batching</b></div><div>Questions from one worker arrive together; low-risk ones wait up to 10 minutes before they interrupt.</div><div>“3 questions from OpenCode”</div></div>'
              '<div class="fbx" style="max-width:880px"><h6>What you control</h6><p>How long low-risk questions may wait before they interrupt (up to 10 minutes by default, set in Settings › Crew), and quiet hours. High-risk items (irreversible, security, money or data loss) interrupt at once, and neither the wait nor quiet hours holds them back.</p></div></div>')
add_in("9. Needs you", "needsyou-budget", "The attention budget",
       "The inbox’s rules are visible, so the person can trust the order: risk first, then how hard it is to undo, then what waiting costs. Questions are batched, and low-risk ones wait a little before they interrupt, in a time the person sets. A high-risk approval is never delayed by the batching or by quiet hours.",
       f'<div class="stage"><div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">{TBC}<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto"><main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto">{rank_sheet}</main></div></div></div>')

add_in("9. Needs you", "needsyou-empty", "Needs you, nothing waiting",
       "When nothing needs the person, the inbox says so and says what Crew is doing instead. The sidebar’s amber count is gone.",
       stage(window(page("Inbox", '<div class="cwstate"><b>Nothing needs you</b><p>3 workers are running, and every question so far has been answered. When one of them needs you, it appears here, ranked, with what waiting costs.</p><span class="ghost" style="height:28px">Open the Flow view</span></div>', inbox=0, n_workers="3 workers"), crew_n=None)))

many_items = "".join(nyi(i + 1, t, f'<span>{w}</span>', c, abtn("Open", "ghost"), False, r, "Easy to undo") for i, (t, w, c, r) in enumerate([
    ("Answer: which package manager?", "Claude Code · docs crew", "Holds 1 task.", "Low"), ("Review: licence file added", "Codex · deps crew", "Holds 1 task.", "Medium"),
    ("Approve: rm -rf build/", "Claude Code · usage crew", "Holds 2 tasks.", "High"), ("Answer: keep the old export name?", "OpenCode · usage crew", "Holds 1 task.", "Low")]))
add_in("9. Needs you", "needsyou-many", "Needs you with many items",
       "With many items the list groups by project and crew, and shows a count in each group header; the first group is open and the rest collapse. A single-line item keeps its risk and the cost of waiting. The inbox scrolls inside, and the header’s count is the real total.",
       stage(window(page("Inbox", f'<div class="cwtool"><span class="fil on">All projects · 27</span><span class="fil">orbyn-engineering 21</span><span class="fil">orbyn-designs 6</span><span style="margin-left:auto">Showing the top 4 of 27 · the rest are grouped below</span></div>'
                          f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{many_items}<div class="cwacc">{ic("right")}<b style="font-weight:500">Usage page crew</b><span class="n">9</span></div><div class="cwacc">{ic("right")}<b style="font-weight:500">Docs refresh crew</b><span class="n">14</span></div></div>', inbox=27, n_workers="9 workers"), crew_n="27")))

nar_inbox = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
             '<div class="cwcard cneeds csm"><div class="k"><b>Approval</b>· High · hard to undo</div><div class="t">Run “npm publish --dry-run” in auth/</div><div class="e">Claude Code · Sonnet 5.5</div><div class="ln amb">Waiting holds 1 task and 1 lease</div><div class="ca"><span class="btn">Approve</span><span class="ghost">Deny</span></div></div>'
             '<div class="cwcard cneeds csm"><div class="k"><b>Conflict</b>· Medium</div><div class="t">Two workers disagree about the redirect rule</div><div class="e">Codex · OpenCode</div><div class="ln amb">Waiting holds 2 tasks</div><div class="ca"><span class="btn">Decide</span></div></div>'
             '<div class="cwcard csm"><div class="k"><b>Questions</b>· Low</div><div class="t">3 questions from OpenCode</div><div class="e">OpenCode · DeepSeek V4</div><div class="ca"><span class="btn">Answer 3</span></div></div></div>')
add_in("9. Needs you", "needsyou-narrow-panel", "Needs you in a 320 px panel",
       "In a narrow panel each item is a compact card in rank order, with its kind, risk and reversibility, the cost of waiting and its one action. Selecting a card opens the same dialog as the full view.",
       stage(thread_win(panel_crew(nar_inbox, width=320, active="Inbox"))))

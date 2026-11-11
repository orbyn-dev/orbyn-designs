"""Orbyn Crew part 4b: contract facts, disagreement, the counterfactual fork, proof on the PR and the Auto picker.
Executed by crew.py after crew_part4.py (same namespace)."""

# ================================================================ helpers
def kvx(rows):
    return '<div class="prf">' + "".join(f"<span>{a}</span><b>{b}</b>" for a, b in rows) + "</div>"


def mono(t):
    return f'<span style="font-family:var(--mono);font-size:11.5px">{t}</span>'


def cwin(body, tab="Lanes", extra="", style="", inbox=4, n="3 workers"):
    return window(page(tab, body, inbox=inbox, n_workers=n) + extra, collapsed=True, crew_n="4", style=style)


def ccrumb(parts, last):
    p = "".join(f'<span style="color:var(--t3)">{x}</span>{ic("right")}' for x in parts)
    return f'<div class="flcr">{p}<b>{last}</b></div>'


# ================================================================ B. Contract facts
GC = "12. Contract facts"
FACT = ('<div class="pos"><div class="phd"><b>POST /api/login · next</b><span class="rtag">Contract · v1</span></div>'
        '<div class="cl">The login request takes an optional <span class="code">next</span> that must be a path inside the app. Anything else is ignored and the person goes to /.</div>'
        + kvx([("Shape", mono("next?: string  // path starting with a single /")), ("Published by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Evidence", "Contract test · exit 0 · a41c9e2 · v1, Sat 7 Nov 2026, 14:32")]) + '</div>')
CONS = ('<div class="cllist"><div class="lh"><b>Who uses it</b><span>3 consumers · each got a check automatically</span></div>'
        + claim("ok", "Codex’s redirect tests send a valid next.", "Contract check · schema POST /api/login v1 · a41c9e2", "Generated for “Add tests for the redirect” when the fact was published.")
        + claim("ok", "The web client sends next as a path.", "Contract check · schema POST /api/login v1 · a41c9e2", "Generated for “Update the login form”.")
        + claim("run", "The docs example matches the contract.", "Contract check · running · 14:55", "Generated for “Update docs/login.md”.") + '</div>')
add_in(GC, "contract-publish", "A worker publishes a contract fact",
       "When a worker settles an API, a schema or a flag, it publishes it as a contract fact: a plain sentence, the shape, who published it, the check that backs it and its version. Every task that depends on it gets a check for it automatically, so consumers don’t have to be told one by one. Contract facts sit on the shared board with the other facts.",
       stage(cwin(ccrumb(["Board"], "Contract facts") + f'<div class="rpg"><div class="pm">{FACT}{CONS}</div><div class="ps"><div class="nvc"><h6>{ic("info")}How a contract becomes checks</h6><span class="cmn">A fact marked Contract is turned into a check for each consumer. When the contract changes, the consumers’ checks run again and their workers are told.</span></div></div></div>')))

CONS_FULL = CONS.replace("3 consumers · each got a check automatically", "4 consumers · 3 got a check automatically").replace('</div>', '</div>', 1)
CONS_FULL = CONS_FULL[:CONS_FULL.rindex("</div>")] + claim("unv", "The mobile app reads next from another field.", "", "No check was generated: nothing links it to this contract. It is listed so it isn’t assumed safe.") + "</div>"
add_in(GC, "contract-consumers", "Who uses a contract, and what it checks",
       "The contract’s page lists every consumer (a task, a worker, a repo check), the check generated for it, its result and when it last ran. Nothing is hidden: a consumer without a check is listed as Unverified, not left out.",
       stage(cwin(ccrumb(["Board", "Contract facts"], "POST /api/login · next") + f'<div class="rpg"><div class="pm">{FACT}{CONS_FULL}</div><div class="ps"><div class="nvc"><h6>{ic("info")}Not verified</h6><ul><li>The mobile app’s use of this contract</li></ul><span class="cmn">A consumer without a check is listed here and in the table, never left out.</span></div></div></div>')))

CHG = ('<div class="pos"><div class="phd"><b>POST /api/login · next</b><span class="rtag">Contract · v2</span><span class="rtag lo">Changed 14:51</span></div>'
       '<div class="cl">Values that start with // or /\\ are now rejected, not just ignored.</div>'
       '<div class="xdif"><span class="dl">- next?: string  // a path inside the app, anything else ignored</span>\n<span class="ad">+ next?: string  // a path starting with a single /, never // or /\\</span>\n<span class="ad">+ reject: 400 when next is not a path</span></div>'
       + kvx([("Changed by", "Claude Code · Sonnet 5.5 · because a review found //evil.com redirects")]) + '</div>')
AFF = ('<div class="cllist"><div class="lh"><b>Who is affected</b><span>3 consumers · told automatically at 14:51</span><span class="e"><span class="ghost" style="height:26px;font-size:12px">' + ic("refresh") + 'Run their checks again</span></span></div>'
       + claim("old", "Codex’s redirect tests send a valid next.", "Contract check · ran on v1 · now stale", "Codex was told at 14:51 and is re-reading the contract.")
       + claim("old", "The web client sends next as a path.", "Contract check · ran on v1 · now stale", "Claude Code (the client task) was told at 14:51.")
       + claim("unv", "The mobile app reads next from another field.", "", "Not covered by a check. It isn’t told, because nothing links it to this contract.") + '</div>')
add_in(GC, "contract-changed", "A contract changed: who is affected",
       "When a contract changes, Crew shows the change as a small diff, says why, and lists everyone who depends on it. The workers affected are told at once, and their contract checks become Stale until they run again. This is information, not an alarm: nothing is amber until a consumer’s check fails. Dependents Crew can’t see are listed too, as not covered.",
       stage(cwin(ccrumb(["Board", "Contract facts"], "POST /api/login · next") + f'<div style="padding:10px 20px 0"><div class="cwbn" style="margin:0">{ic("info")}<span><b>This contract changed to v2.</b> 2 workers were told, and their checks will run again.</span></div></div><div class="rpg"><div class="pm">{CHG}{AFF}</div></div>')))

BRK = ('<div class="cllist"><div class="lh"><b>Consumers</b><span>2 passed · 1 failed</span></div>'
       + claim("ok", "The web client sends next as a path.", "Contract check · schema POST /api/login v2 · a41c9e2")
       + claim("bad", "Codex’s redirect tests send a valid next.", "Contract check · schema POST /api/login v2 · exit 1", "tests/redirect.test.ts sends next=//cdn.example and expects 200, but v2 answers 400.", "bad", "r") + '</div>')
add_in(GC, "contract-breaks", "A consumer’s check fails after a change",
       "When the new contract breaks a consumer, its check fails in red with the exact reason. The lead briefs the worker without asking you; the brief is in the ledger and in Flow, with a “Step in” action. The task moves to Needs you only if the lead can’t resolve it. With Autopilot Off the lead asks you first (next screen).",
       stage(cwin(ccrumb(["Board", "Contract facts"], "POST /api/login · next") + f'<div style="padding:10px 20px 0"><div class="cwbn" style="margin:0">{ic("clock")}<span><b>Codex’s check failed against v2.</b> The lead sent it a fix brief at 14:53 without asking you. It is in the ledger and in Flow.</span><span class="acts"><span class="ghost">Open the brief</span><span class="btn">Step in</span></span></div></div><div class="rpg"><div class="pm">{CHG}{BRK}</div></div>')))


BRK_ASK = BRK
add_in(GC, "contract-breaks-ask", "A consumer’s check fails after a change (Autopilot Off)",
       "With Autopilot Off the lead doesn’t brief the worker by itself. The failed check turns into a Needs you item, in amber, saying what the lead would send; you decide whether to send it, edit it or leave it. Nothing else is blocked while it waits.",
       stage(cwin(ccrumb(["Board", "Contract facts"], "POST /api/login · next") + f'<div style="padding:10px 20px 0"><div class="cwbn" style="margin:0">{ic("alert")}<span><b>Codex’s check failed against v2.</b> Autopilot is Off, so the lead is asking you before it briefs the worker.</span><span class="acts"><span class="ghost">Edit the brief</span><span class="btn">Send the brief</span></span></div></div><div class="rpg"><div class="pm">{CHG}{BRK_ASK}</div></div>', inbox=3)))

n_aff = node(290, 160, "worker", "Codex", "GPT-5.5 · Medium", "stale", "Contract changed: re-reading login v2", "Its tests depend on this contract", "13m 02s", "52k tokens", "crew/redirect-tests", "auth/*.test.ts")
add_in(GC, "contract-node-alert", "On the Crew map: a worker told about a change",
       "On the map a worker affected by a contract change shows a small line in plain words (“Contract changed: re-reading POST /api/login v2”), and its node stays neutral. Selecting it opens the contract’s page. The lead briefs the affected worker without asking you, and the brief shows in the ledger and in Flow with “Step in”; with Autopilot Off it asks you first. Messages to it are data, never instructions.",
       stage(window(page("Map", canvas([n if "Codex" not in n else n_aff for n in std_nodes()], std_edges(), 540) + legend(), inbox=4), crew_n="4")))

add_in(GC, "contract-empty", "Contract facts: none yet",
       "Before a worker publishes a contract the page says what a contract fact is and how consumers get checks for it. There is no empty table.",
       stage(cwin(ccrumb(["Board"], "Contract facts") + '<div class="rpg"><div class="pm"><div class="cwstate" style="margin:30px auto 0"><b>No contract facts yet</b><p>When a worker publishes an API shape, a schema or a flag, it appears here. Every task that depends on it gets a check automatically, and everyone affected is told when it changes.</p></div></div></div>')))

nar_con = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">' + FACT.replace("pos", "pos", 1)
           + '<div class="cllist">' + claim("ok", "Codex’s redirect tests send a valid next.", "Contract check · v1 · a41c9e2") + claim("run", "The docs example matches the contract.", "Running · 14:55") + '</div></div>')
add_in(GC, "contract-narrow-panel", "Contract facts in a 320 px panel",
       "In the side panel a contract is one card with its sentence, its version and its evidence, and the consumers stack below with their results.",
       stage(thread_win(panel_crew(nar_con, width=320, active="Lanes"))))


# ================================================================ C. Disagreement
GD = "13. Disagreement"
POS_A = ('<div class="pos"><div class="phd"><b>Codex · GPT-5.5</b><span class="vend">OpenAI</span><span class="rtag">Correctness lane</span></div>'
         '<div class="cl">The redirect is safe. Values that start with // are already rejected by isInApp().</div>'
         '<ul><li>' + ic("ok") + 'Test “sends // to /” passes on a41c9e2</li><li>' + ic("doc") + 'auth/redirect.ts:21 · isInApp() checks the second character</li></ul></div>')
POS_B = ('<div class="pos"><div class="phd"><b>OpenCode · DeepSeek V4</b><span class="vend">DeepSeek</span><span class="rtag">Performance lane</span></div>'
         '<div class="cl">The redirect is not safe. A next value of /\\evil.com passes isInApp() and sends the person off the site.</div>'
         '<ul><li>' + ic("term") + 'Repro: POST /api/login next=/\\evil.com → 302 to //evil.com</li><li>' + ic("doc") + 'auth/redirect.ts:21 · // is rejected, / is not</li></ul></div>')


def dpage(body, state="needs", label="Reviewers disagree", plab=None):
    return ccrumb(["All tasks", "Use next in the auth redirect"], "Disagreement") + f'<div style="padding:12px 20px 0"><div class="frh"><b>{label}</b>{sp(state, plab)}<span class="vend">Different vendors</span></div></div>' + body


DIS_ACTS = ('<div style="display:flex;gap:8px;padding:0 20px 14px;flex-wrap:wrap"><span class="btn">' + ic("flask") + 'Run a tie-break check</span><span class="ghost">I’ll decide</span><span class="ghost">Ask a third reviewer</span></div>')
add_in(GD, "disagree-card", "Two reviewers disagree",
       "When reviewers on different vendors disagree, the disagreement is one item: both positions side by side with their evidence, and what would settle it. It is resolved by a tie-break check (code decides) or by you. Neither model’s opinion decides it. The gate stays where it is until it is resolved, and the task shows Needs you only if no tie-break check can be written.",
       stage(cwin(dpage(f'<div class="sbs" style="padding:12px 20px">{POS_A}{POS_B}</div>' + DIS_ACTS, "idle", "Reviewers disagree", "Open"), tab="Flow")))

tb = ('<div class="cllist" style="margin:0 20px"><div class="lh"><b>Tie-break check</b><span>Written by the lead · runs in code, not a model</span></div>'
      + claim("run", "A next value of /\\evil.com is sent to / and never off the site.", "npm test -- auth/redirect --tie-break · running · started 14:58", "Both positions agreed in advance that this would settle it.") + '</div>')
add_in(GD, "disagree-tiebreak", "A tie-break check is running",
       "A tie-break check is a normal check written from the disputed claim. The card says what it tests and that both sides agreed it would settle the matter, and shows it running. The disagreement stays open, in quiet ink, until the result lands.",
       stage(cwin(dpage(f'<div class="sbs" style="padding:12px 20px">{POS_A}{POS_B}</div>' + tb, "running", "Settling it with a check"), tab="Flow")))

TB_FAIL = claim("bad", "A next value of /\\evil.com is sent to / and never off the site.", "npm test -- auth/redirect --tie-break · exit 1 · 3.1 s · a41c9e2", "Got a redirect to //evil.com. The claim OpenCode made is reproduced.", "cbad", "r")
POS_B_WIN = POS_B.replace('class="pos"', 'class="pos win"').replace("Performance lane", "Performance lane · confirmed")
res_hist = ('<div class="hist"><div><span class="ht">14:41</span><i class="hdt"></i><span>Codex said the redirect is safe.</span></div><div><span class="ht">14:44</span><i class="hdt"></i><span>OpenCode reported /\\evil.com passes. The disagreement was opened.</span></div>'
            '<div><span class="ht">14:58</span><i class="hdt"></i><span>The lead wrote a tie-break check. Both sides agreed it settles this.</span></div><div><span class="ht">15:00</span><i class="hdt hn"></i><span><b>The check failed on a41c9e2: OpenCode’s claim is confirmed.</b> It is now a confirmed finding and blocks the gate. Decided by code.</span></div></div>')
add_in(GD, "disagree-resolved", "Resolved by a tie-break check",
       "When the check reproduces the problem, the disagreement is resolved by code: the position the check confirmed is marked, the claim becomes a confirmed finding that blocks the gate, and the history says who decided and how. The other reviewer isn’t marked wrong for having said so; it is recorded as the record shows.",
       stage(cwin(dpage(f'<div class="sbs" style="padding:12px 20px">{POS_A}{POS_B_WIN}</div><div class="cllist" style="margin:0 20px 12px">{TB_FAIL}</div><div style="padding:0 20px 14px"><div class="fbx"><h6>History</h6>{res_hist}</div></div>', "idle", "Resolved: OpenCode’s claim confirmed", "Resolved"), tab="Flow")))

you_dlg = ('<div class="cwdlg" style="width:560px"><h4>Decide between two reviewers</h4><p>No check can settle this, because it is a matter of what the product should say. Pick a position and give a reason. The reason is saved with the decision.</p>'
           '<div class="cwseg"><span class="on">Codex’s position</span><span>OpenCode’s position</span><span>Neither: write a note</span></div>'
           '<div class="fld2"><span style="color:var(--t3)">Your reason</span><span class="inp" style="font-family:var(--sans)">Keep the shorter error message. It matches the rest of the product.</span></div>'
           '<div class="ra"><span class="ghost">Not now</span><span class="btn">Record my decision</span></div></div>')
POS_C = ('<div class="pos"><div class="phd"><b>Codex · GPT-5.5</b><span class="vend">OpenAI</span><span class="rtag">Docs lane</span></div><div class="cl">The error should say “That link can’t be used.”</div><ul><li>' + ic("doc") + 'Matches docs/errors.md:44</li></ul></div>')
POS_D = ('<div class="pos"><div class="phd"><b>OpenCode · DeepSeek V4</b><span class="vend">DeepSeek</span><span class="rtag">Docs lane</span></div><div class="cl">The error should explain why: “Links to other sites aren’t allowed.”</div><ul><li>' + ic("doc") + 'Matches the guidance in orbyn-content-design</li></ul></div>')
add_in(GD, "disagree-you", "A disagreement only you can decide",
       "Some disagreements are judgments, not facts: no check can settle them. Then the task moves to Needs you, in amber, with both positions side by side. You pick one, or write a note, and the reason is saved with the decision and shown in the history.",
       stage(window(page("Flow", dpage(f'<div class="sbs" style="padding:12px 20px">{POS_C}{POS_D}</div><div style="display:flex;gap:8px;padding:0 20px 14px"><span class="btn">Decide</span><span class="ghost">Ask a third reviewer</span></div>', "needs", "Needs your decision"), inbox=3) + modal(you_dlg), collapsed=True, crew_n="3")))

hist_full = ('<div class="hist"><div><span class="ht">14:41</span><i class="hdt"></i><span>Codex (correctness) said the redirect is safe.</span></div><div><span class="ht">14:44</span><i class="hdt"></i><span>OpenCode (performance) reported /\\evil.com passes. <b>Disagreement 1 opened.</b></span></div>'
             '<div><span class="ht">15:00</span><i class="hdt hn"></i><span><b>Resolved by a check:</b> OpenCode’s claim confirmed. Decided by code.</span></div><div><span class="ht">15:06</span><i class="hdt"></i><span>The fix was built (round 2). Both reviewers ran again.</span></div>'
             '<div><span class="ht">15:18</span><i class="hdt"></i><span>Codex (docs) and OpenCode (docs) disagreed about the error text. <b>Disagreement 2 opened.</b></span></div><div><span class="ht">15:22</span><i class="hdt hn"></i><span><b>Resolved by you:</b> Codex’s position, with the reason “It matches the rest of the product.”</span></div></div>')
add_in(GD, "disagree-history", "Resolution history",
       "Every disagreement keeps its history: what each reviewer said and when, how it was resolved (a check, or you with your reason), and what changed afterwards. The history is part of the task’s record and the proof on the PR. How often vendors disagree feeds the router, per repo, on this device.",
       stage(cwin(ccrumb(["All tasks", "Use next in the auth redirect"], "Disagreements") + f'<div style="padding:12px 20px 0"><div class="frh"><b>2 disagreements</b>{sp("passed", "Both resolved")}</div></div><div style="padding:12px 20px"><div class="fbx">{hist_full}</div></div>', tab="Flow")))

nar_dis = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">' + sp("needs") + '<span class="vend">Different vendors</span></div>'
           + POS_A.replace("pos", "pos", 1) + POS_B + '<div style="display:flex;gap:6px"><span class="btn">Run a tie-break check</span><span class="ghost">I’ll decide</span></div></div>')
add_in(GD, "disagree-narrow-panel", "A disagreement in a 320 px panel",
       "In the side panel the two positions stack, each with its engine, vendor and evidence, and the two actions sit below.",
       stage(thread_win(panel_crew(nar_dis, width=320, active="Flow"))))


# ================================================================ D. Counterfactual fork
GF = "14. Try another engine"
fork_menu = ('<div class="cwmenu" style="width:440px;position:absolute;left:215px;top:412px;z-index:40"><div class="phd">Try the Build stage on another engine' + preview() + '</div>'
             '<div class="it"><span style="width:16px"></span><div><b>Codex · GPT-5.5 · Medium</b><small>Signed in · can be steered · starts from the same brief and commit</small></div></div>'
             '<div class="it"><span style="width:16px"></span><div><b>OpenCode · DeepSeek V4 · High</b><small>Signed in · can’t be steered mid-turn (L1)</small></div></div>'
             '<div class="it off"><span style="width:16px">' + ic("lock") + '</span><div><b>Cursor</b><small>Not signed in. <u>Sign in</u></small></div></div>'
             '<div class="sep"></div><div class="hd" style="text-transform:none">It runs in its own worktree. The original result is untouched, and both are checked the same way. It uses extra usage.</div></div>')
fk_base = [[BRIEF], [ROUTE], [dict(BUILD, cls="sel")], [CHECKS], [CR_CORR, CR_PERF, CR_DOCS], [SEC], [FIND], [pend("PR review", "Optional")], [YOU_W]]
add_in(GF, "fork-menu", "Try this stage on another engine",
       "Any stage can be re-run on another engine from the ledger, to compare verified outcomes. The menu lists the engines that can take it and why the others can’t (not signed in), and says plainly that it runs in its own worktree, leaves the original untouched, is checked the same way, and uses extra usage.",
       stage(fwin(flow_crumb() + graph(fk_base, G_MID, M=192, height=322) + NOW_MID, extra=fork_menu)))

FK_ROWS = [("Checks", "3 of 3 passed", "3 of 3 passed"), ("Findings", "0 confirmed · 0 unconfirmed", "0 confirmed · 1 unconfirmed"), ("Diff size", "2 files · +18 −4", "3 files · +31 −9"), ("Cost", "52k tokens", "$0.61"), ("Time", "4 min 12 s", "6 min 40 s"), ("Outcome", "Verified", "Verified")]
fk_tbl = ('<div class="cwtab2" style="grid-template-columns:150px minmax(0,1fr) minmax(0,1fr);border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2)">'
          '<div class="h"></div><div class="h"><b style="color:var(--t1)">Original</b><small>Claude Code · Sonnet 5.5 · crew/redirect-impl</small></div><div class="h"><b style="color:var(--t1)">Fork</b><small>Codex · GPT-5.5 · crew/redirect-impl-codex</small></div>'
          + "".join(f'<div><b>{a}</b></div><div>{b}</div><div>{c}</div>' for a, b, c in FK_ROWS) + '</div>')
fk_head = lambda lab, st="verifying": ccrumb(["All tasks", "Use next in the auth redirect"], "Compare engines") + f'<div style="padding:12px 20px 0"><div class="frh"><b>Build on Claude Code or on Codex?</b>{sp(st, lab)}{preview()}</div></div>'
fk_note = '<span style="color:var(--t3);font-size:12px">Both results were checked the same way, on their own commits. Cost units differ by engine and aren’t added together.</span>'
add_in(GF, "fork-compare", "Compare two verified outcomes",
       "The two results sit side by side: checks, findings, diff size, cost and time, each in its own unit, with the commit each ran on. Both were checked the same way. Nothing is scored by a model. The person picks one, and either result can be kept as a branch.",
       stage(cwin(fk_head("Both finished", "passed") + f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">{fk_tbl}{fk_note}<div style="display:flex;gap:8px"><span class="btn">Use the fork</span><span class="ghost">Keep the original</span><span class="ghost">Keep both as branches</span></div></div>', tab="Flow")))


fk_hist = ('<div class="cllist" style="max-width:760px"><div class="lh"><b>Build · Claude Code and Codex · this repo</b><span>3 comparisons · not enough for a trend</span></div>'
           + "".join(f'<div class="clm" style="grid-template-columns:70px minmax(0,1fr) auto"><span class="num">{d}</span><div class="cmt"><b>{a}</b><span class="cmn">{b}</span></div><span class="rtag lo">{c}</span></div>' for d, a, b, c in [
               ("Sat 7 Nov", "Use next in the auth redirect", "Both verified. Codex had 1 unconfirmed finding; the diff was larger.", "Original used"),
               ("Fri 6 Nov", "Rate limit on the login route", "Both verified. No clear difference.", "No pick"),
               ("Wed 4 Nov", "Move session helpers", "Codex failed 1 of 4 checks; the original passed all.", "Original used")]) + '</div>')
add_in(GF, "fork-few", "Few comparisons: results only, no rate",
       "Below 5 comparisons for a task class and engine pair, Crew shows each comparison as its own row and never a rate or a trend, and says “3 comparisons · not enough for a trend”. Nothing here reaches the router. The data is per repo and stays on this device.",
       stage(cwin(fk_head("History", "passed") + f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">{fk_hist}<span style="color:var(--t3);font-size:12px">The router starts using this at 10 comparisons. Sample data.</span></div>', tab="Flow")))

fk_rate = ('<div class="cllist" style="max-width:760px"><div class="lh"><b>Build · Claude Code and Codex · this repo</b><span>7 comparisons · last 60 days</span></div>'
           '<div class="clm" style="grid-template-columns:minmax(0,1fr) auto"><div class="cmt"><b>Codex passed more checks than Claude Code in 3 of 7 comparisons</b><span class="cmn">Claude Code passed more in 2 of 7; 2 had no clear difference. A rate with its sample size, not a promise about the next task.</span></div><span class="rtag">3 of 7</span></div></div>')
add_in(GF, "fork-rate", "Enough comparisons for a rate, not yet for routing",
       "From 5 comparisons per task class and engine pair, Crew shows a rate with its sample size. The router still doesn’t use it until 10; the card says so. The rate stays per repo and on this device, and can be deleted in Settings › Crew.",
       stage(cwin(fk_head("History", "passed") + f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">{fk_rate}<span class="fbx" style="max-width:760px"><p>The router uses this from 10 comparisons. It has 7. Sample data.</p></span></div>', tab="Flow")))


fk_run_cols = [[BRIEF], [ROUTE], [BUILD, fnode("Build · fork", "Codex · GPT-5.5", "running", "Running")], [CHECKS, fnode("Checks · fork", "Waits", "queued", "Queued")], [CR_CORR], [SEC], [FIND], [pend("PR review", "Optional")], [YOU_W]]
add_in(GF, "fork-running", "The fork is running",
       "While the fork runs it appears as its own row under the stage, labelled Fork, with its engine and a quiet Running. The original is unchanged and its gates are not touched. Cancelling the fork never affects the original.",
       stage(fwin(flow_crumb() + graph(fk_run_cols, G_MID, M=192, height=322) + NOW_MID)))

fk_pick_note = ('<div class="fbx" style="max-width:760px"><h6>' + ic("ok") + ' Used the fork’s result. Recorded for routing in this repo.</h6><p>Build on Claude Code or Codex in this repo: <b style="font-weight:500;color:var(--t1)">3 comparisons · not enough for a trend.</b> Below 5 comparisons Crew shows each result and no rate; from 5 it shows a rate with its sample size, and the router uses the data from 10. It stays on this device and is never sent anywhere. You can see and delete it in Settings › Crew.</p></div>')
add_in(GF, "fork-picked", "Picked: the result feeds the router",
       "When the person picks one, the choice and both verified outcomes are recorded for the router, per repo and on this device. The card says how many comparisons that rests on. Below 5 comparisons per task class and engine pair it shows individual results only, labelled “3 comparisons · not enough for a trend”; from 5 up it shows a rate with its sample size; the router uses the data only from 10 up. It is per repo, private, visible and deletable.",
       stage(cwin(fk_head("Fork chosen", "passed") + f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">{fk_tbl}{fk_pick_note}</div>', tab="Flow")))

fk_inc = ('<div class="fbx" style="max-width:760px"><h6>No clear difference</h6><p>Both passed all 3 checks with no findings, and the diffs are almost the same size. The fork cost a little more and took longer. Crew won’t pick for you, and won’t record this as a win for either engine.</p></div>')
FK_EQ = [("Checks", "3 of 3 passed", "3 of 3 passed"), ("Findings", "0 confirmed · 0 unconfirmed", "0 confirmed · 0 unconfirmed"), ("Diff size", "2 files · +18 −4", "2 files · +17 −4"), ("Cost", "52k tokens", "$0.64"), ("Time", "4 min 12 s", "5 min 30 s"), ("Outcome", "Verified", "Verified")]
fk_tbl_eq = fk_tbl.split("<div><b>Checks</b>")[0] + "".join(f'<div><b>{a}</b></div><div>{b}</div><div>{c}</div>' for a, b, c in FK_EQ) + "</div>"
add_in(GF, "fork-inconclusive", "Two results, no clear difference",
       "When the outcomes don’t differ in anything the checks measured, the card says so and doesn’t pick. Nothing is recorded as a win for either engine, so the router doesn’t learn from noise.",
       stage(cwin(fk_head("Both finished", "passed") + f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">{fk_tbl_eq}{fk_inc}<div style="display:flex;gap:8px"><span class="btn">Use the fork</span><span class="ghost">Keep the original</span></div></div>', tab="Flow")))

fk_off = ('<div class="cwdlg" style="width:500px"><h4>Codex isn’t signed in</h4><p>The fork can’t start on Codex, and nothing was started. Sign in to Codex, or pick another engine. The original is untouched.</p><div class="ra"><span class="ghost">Pick another engine</span><span class="btn">Sign in to Codex</span></div></div>')
add_in(GF, "fork-offline", "The engine for the fork isn’t available",
       "If the chosen engine is offline or not signed in, the fork doesn’t start and the card says so, with one action to sign in or pick another engine. Crew never quietly runs the fork on a different engine.",
       stage(window(page("Flow", flow_crumb() + graph(fk_base, G_MID, M=192, height=322) + NOW_MID, inbox=4, n_workers="5 runs", sub="Task: Use next in the auth redirect") + modal(fk_off), collapsed=True, crew_n="4")))

nar_fk = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="frh"><b>Original or fork?</b>' + sp("passed", "Both finished") + '</div>'
          '<div class="cwtab2" style="grid-template-columns:70px 1fr 1fr;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);font-size:12px"><div class="h"></div><div class="h">Claude</div><div class="h">Codex</div>'
          '<div>Checks</div><div>3 of 3</div><div>3 of 3</div><div>Findings</div><div>0</div><div>1 open</div><div>Diff</div><div>+18 −4</div><div>+31 −9</div><div>Time</div><div>4 min</div><div>7 min</div></div>'
          '<div style="display:flex;gap:6px"><span class="btn">Use the fork</span><span class="ghost">Keep original</span></div></div>')
add_in(GF, "fork-narrow-panel", "Compare engines in a 320 px panel",
       "In the side panel the comparison shrinks to the figures that differ, in a compact table, with the same two actions. Full detail opens in the Crew page.",
       stage(thread_win(panel_crew(nar_fk, width=320, active="Flow"))))


# ================================================================ E. Proof on the PR
GP = "15. Proof on the PR"


def pr_page(card, tabs_on="Summary", title="Return to the page people came from"):
    tabs = "".join(f'<span class="tab2{" on" if t == tabs_on else ""}">{t}</span>' for t in ["Summary", "Guide", "Timeline", "Code · 2 files"])
    return (f'<div class="ecol"><div class="ph"><h3>{title}</h3><span class="sub">#142 · orbyn-engineering</span><div class="acts"><span class="ghost">Open on GitHub</span></div></div><div class="tabs2">{tabs}</div>'
            f'<div class="cols"><div class="blk" style="gap:12px"><div class="card"><b style="font-weight:500">Summary</b><span class="t2">Login now returns people to the page they came from when <span class="code">next</span> points inside the app, and to <span class="code">/</span> otherwise.</span></div>{card}</div>'
            '<div class="blk"><div class="card" style="gap:2px"><div class="kv"><span>Status</span><b>Open</b></div><div class="kv"><span>Branch</span><b class="mono">fix/login → main</b></div><div class="kv"><span>Checks</span><b>Passed</b></div><div class="kv"><span>Thread</span><b>Fix login redirect</b></div></div>'
            '<div style="display:flex;gap:6px;margin-top:10px"><span class="sel">Squash and merge' + ic("down") + '</span><span class="btn">Merge</span></div></div></div></div>')


def proof_card(rows, head_extra="", foot="", cls=""):
    return (f'<div class="attc {cls}"><h6>{ic("shield")}Proof from Crew{preview()}{head_extra}</h6>{rows}{foot}</div>')


PR_ROWS = ('<div class="rw">' + ic("ok") + '<span>3 checks passed on a41c9e2</span><span class="am">Run by Orbyn’s code</span></div>'
           '<div class="rw">' + ic("eye") + '<span>Reviewed by 3 lanes on 2 vendors: Correctness (OpenAI), Security (OpenAI), Performance (DeepSeek)</span></div>'
           '<div class="rw">' + ic("bug") + '<span>1 finding confirmed and fixed · 0 open</span></div>'
           '<div class="rw">' + ic("info") + '<span>4 things were not verified</span><span class="am"><u>Show</u></span></div>'
           '<div class="rw">' + ic("lock") + '<span>Signed on this device · predicateType https://orbyn.dev/crew-result/v0</span></div>')
PR_FOOT = '<div style="display:flex;gap:6px"><span class="ghost" style="height:26px;font-size:12px">' + ic("check2") + 'How to verify this</span><span class="ghost" style="height:26px;font-size:12px">Open the full report</span></div><span style="color:var(--t3);font-size:12px">This is a summary of what Crew checked, not a review. It is a statement you can verify, and it says what it did not cover.</span>'
add_in(GP, "proof-pr", "Proof on the pull request",
       "The PR page carries a summary of the signed attestation Crew attached: the checks run and the commit they ran on, which reviewers looked at it (by vendor), the findings confirmed and fixed, what was not verified, and who signed it. A link says how to verify it. It is a statement of what was checked, in plain words, and doesn’t claim the code is correct.",
       stage(window(pr_page(proof_card(PR_ROWS, foot=PR_FOOT)), collapsed=True, crew_on=False)))

ver = ('<div class="cwdlg" style="width:660px"><h4>Verify this proof yourself</h4><p>Anyone with the PR can check the statement without trusting Orbyn’s screen. <span class="rtag">Example</span> The commands are examples; Engineering builds the real ones.</p>'
       '<div class="cwseg"><span class="on">From the PR</span><span>Verify from file</span></div>'
       '<div class="cwcmd">orbyn verify &lt;PR URL&gt;\n# for example\norbyn verify https://github.com/orbyn-dev/orbyn-engineering/pull/142</div>'
       '<p style="margin:0;color:var(--t3);font-size:12px">Offline? Use Verify from file: <span class="num">orbyn verify --file crew-result.json</span> checks the same things with no network.</p>'
       '<div class="cllist">' + claim("ok", "The signature is valid.", "Signed by this device’s Orbyn key · ends …3k7q") + claim("ok", "It covers the commit the PR is at.", "a41c9e2 = the head of fix/login") + claim("ok", "The ledger’s hash chain is intact.", "41 events · no gaps") + '</div>'
       '<div class="fbx"><h6>What it doesn’t tell you</h6><p>That the code is correct, or that the reviewers were right. The statement’s predicateType is https://orbyn.dev/crew-result/v0.</p></div>'
       '<div class="ra"><span class="ghost">Copy the command</span><span class="btn">Close</span></div></div>')
add_in(GP, "proof-verify", "How to verify the proof",
       "The proof says how to check it: a command anyone can run against the PR (orbyn verify with the PR URL) or, offline, against the attestation file (Verify from file), and what it confirms (the signature, that it covers the commit the PR is at, that the record’s hash chain is intact, and that the statement’s predicateType is https://orbyn.dev/crew-result/v0). It also says what verifying doesn’t tell you. The commands are examples, marked as such.",
       stage(window(pr_page(proof_card(PR_ROWS, foot=PR_FOOT)) + modal(ver), collapsed=True, crew_on=False)))

SAME_ROWS = PR_ROWS.replace('<div class="rw">' + ic("eye") + '<span>Reviewed by 3 lanes on 2 vendors: Correctness (OpenAI), Security (OpenAI), Performance (DeepSeek)</span></div>', '<div class="rw">' + ic("eye") + '<span>Correctness lane · Codex (OpenAI)</span></div><div class="rw">' + ic("eye") + '<span>Security lane · Claude Code (Anthropic)</span><span class="vend">Same engine as author</span></div><div class="rw">' + ic("alert") + '<span>Raised to High risk because the Security review ran on the author’s engine</span></div>')
add_in(GP, "proof-same-engine", "A same-engine review, labelled",
       "When a review ran on the same engine as the author, because no other engine was signed in (you allowed it once, or Autopilot is Full), the lane and the PR proof carry a “Same engine as author” badge, so a reader can weigh it. With Full the task was raised to High risk and says so. It is never hidden and never shown as an independent review.",
       stage(window(pr_page(proof_card(SAME_ROWS, foot=PR_FOOT)), collapsed=True, crew_on=False)))

add_in(GP, "proof-stale", "The PR moved on after the proof",
       "If the PR gets new commits after the proof was made, the card says which commit the proof covers and which the PR is at now, and offers to run the checks again. The old proof stays visible but is marked as covering an earlier commit.",
       stage(window(pr_page(proof_card(PR_ROWS.replace("3 checks passed on a41c9e2", "3 checks passed on a41c9e2 · the PR is now at c7f20b9"), '<span class="rtag">Covers an earlier commit</span>', '<div style="display:flex;gap:6px"><span class="btn" style="height:26px;font-size:12px">' + ic("refresh") + 'Check c7f20b9</span><span class="ghost" style="height:26px;font-size:12px">How to verify this</span></div>', "old")), collapsed=True, crew_on=False)))

bad_ver = (f'<div class="attc" style="box-shadow:inset 0 0 0 1px var(--red);background:var(--red-bg)"><h6>{ic("shield")}Proof from Crew{preview()}<span class="rtag" style="color:var(--red)">Couldn’t verify</span></h6>'
           '<div class="rw">' + ic("x", "ic sm", "color:var(--red)") + '<span>The signature doesn’t match the statement.</span></div><div class="rw">' + ic("info") + '<span>The attestation may have been changed after it was made, or it was signed by a key this device doesn’t know.</span></div>'
           '<span style="color:var(--t3);font-size:12px">Nothing in this proof can be relied on. The checks may still have passed, but this statement can’t show it.</span>'
           '<div style="display:flex;gap:6px"><span class="btn" style="height:26px;font-size:12px">Check again</span><span class="ghost" style="height:26px;font-size:12px">Copy details</span></div></div>')
add_in(GP, "proof-failed-verify", "A proof that can’t be verified",
       "If the signature doesn’t match the statement, the card is red and says so plainly: it was changed after it was made, or signed by an unknown key. It doesn’t show any of the claims. Red is used because the verification failed.",
       stage(window(pr_page(bad_ver), collapsed=True, crew_on=False)))

none_card = ('<div class="attc old"><h6>' + ic("shield") + 'No proof from Crew</h6><span style="color:var(--t3);font-size:12px">This pull request wasn’t made by a crew, so there is nothing to verify here. You can still run Crew’s checks on it.</span>'
             '<div style="display:flex;gap:6px"><span class="ghost" style="height:26px;font-size:12px">Run checks with Crew</span></div></div>')
add_in(GP, "proof-none", "A pull request with no Crew proof",
       "A PR that Crew didn’t make says so quietly and offers to run checks on it. There’s no empty proof, and no badge that suggests it was checked.",
       stage(window(pr_page(none_card), collapsed=True, crew_on=False)))

win_pr = (f'<div class="ecol"><div class="ph"><h3>Return to the page people came from</h3><span class="sub">#142</span></div><div style="padding:12px 14px;display:flex;flex-direction:column;gap:10px">{proof_card(PR_ROWS, foot=PR_FOOT)}</div></div>')
add_in(GP, "proof-narrow-window", "Proof on a PR in a narrow window (640 px)",
       "In a narrow window the proof card is one column above the side details, with the same rows and the same two actions.",
       stage(window(win_pr, collapsed=True, crew_on=False, style="width:640px")))


# ================================================================ F. Auto picker (Preview)
GA = "16. Auto picker"


CSS += '.auto.off{opacity:1}.auto.off .mtx b,.auto.off svg{opacity:.78}'

def pick_menu(w=380, off=False, on=True, narrow=False):
    auto = (f'<div class="auto{" on" if on and not off else ""}{" off" if off else ""}"><span style="width:16px;margin-top:2px">{ic("ok") if on and not off else ic("sparkle")}</span><div class="mtx"><b>Auto{preview()}</b>'
            + (f'<small>Needs two signed-in engines. Just Claude Code is signed in. <u>Sign in to Codex</u></small>' if off else '<small>Crew picks the engine for each task and says why on the Route card. You can change it any time.</small>')
            + '</div></div>')
    rows = lambda items: "".join(f'<div class="mpr" role="option"><span class="mtx"><b>{a}</b><small>{b}</small></span></div>' for a, b in items)
    return (f'<div class="menu mpick" role="dialog" aria-label="Choose an engine" style="width:{w}px;position:relative"><div class="mps">{ic("search")}<span>Search engines and models</span></div>'
            f'<div class="mpc{" fade" if narrow else ""}" role="tablist"><span class="mc on" role="tab">All</span><span class="mc" role="tab">Claude Code</span><span class="mc" role="tab">Codex</span><span class="mc" role="tab">OpenCode</span></div>'
            f'<div class="mpl top" role="listbox"><div class="mph">Let Crew choose</div>{auto}<div class="mph">Choose one yourself</div>'
            + '<div class="mpr on" role="option"><span class="mtx"><b>Opus 5.5</b><small>Claude Code · deepest reasoning</small></span>' + ic("check") + '</div>'
            + ("" if narrow else rows([("Sonnet 5.5", "Claude Code · balanced for everyday coding"), ("GPT-5.5", "Codex · strong at long edits across many files"), ("DeepSeek V4", "OpenCode · from your OpenCode setup")])) + '</div></div>')


def pstage(menu, cap):
    return f'<div class="stage"><div class="app tstage" style="min-height:430px"><div class="tcol"><div class="cap">{cap}</div>{menu}</div></div></div>'


add_in(GA, "picker-auto-menu", "Engine picker with Auto",
       "The engine picker gets an Auto option above the manual choices, labelled Preview. Auto means Crew picks the engine for each task and says why on the Route card; the person can change it any time. The manual engines and models stay exactly as before. A pick still means one engine; sending one draft to several models is not in the beta.",
       pstage(pick_menu(on=False).replace('<div class="mpr on" role="option">', '<div class="mpr on" role="option">'), "380 px"))

sel_pill = ('<div style="display:flex;flex-direction:column;gap:12px;padding:20px;max-width:520px"><div style="display:flex;gap:8px;align-items:center"><span class="pick">' + ic("sparkle") + 'Auto' + preview() + '</span><span class="pick">' + ic("sparkle") + 'High</span><span class="pick">' + ic("shield") + 'Supervised</span></div>'
            '<div class="fbx"><h6>Auto is on for this thread' + preview() + '</h6><p>Crew chooses an engine for each task from what is installed, signed in, able to do the task and, where the engine reports one, has quota left. The Route card of each task shows its reasons and the engines it didn’t pick. No results are measured yet, so it uses defaults, and says so.</p></div>'
            '<div style="display:flex;gap:6px"><span class="ghost" style="height:26px;font-size:12px">See a Route card</span><span class="ghost" style="height:26px;font-size:12px">Pick an engine myself</span></div></div>')
add_in(GA, "picker-auto-selected", "Auto selected",
       "With Auto chosen, the composer pill reads “Auto” with the Preview label, and a short note says what Auto does and that no results are measured yet. It never claims better outcomes. The Route card of each task shows the reasons.",
       f'<div class="stage"><div class="app tstage" style="min-height:300px"><div class="tcol"><div class="cap">Composer</div>{sel_pill}</div></div></div>')

add_in(GA, "picker-auto-unavailable", "Auto, with one engine signed in",
       "Auto needs at least two signed-in engines to choose between. With one, the Auto row is dimmed and says why, with a link to sign in to another engine. It isn’t hidden, so a person can see what it needs.",
       pstage(pick_menu(off=True), "380 px"))

add_in(GA, "picker-auto-narrow", "Engine picker with Auto, narrow window",
       "In a window 640 px wide or less the picker is 300 px wide, the chips scroll sideways, and Auto keeps its row at the top with its explanation shortened by an ellipsis if it doesn’t fit.",
       pstage(pick_menu(w=300, narrow=True), "300 px"))

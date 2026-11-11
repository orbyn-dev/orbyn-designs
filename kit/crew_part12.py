"""Orbyn Crew part 12 (slice 4i, U6): the blast-radius guard and data-class routing.

Executed by crew.py (exec in its namespace, after crew_part11b.py) so it reuses window(), stage(), sp(), ic(), add_in(), chip(), chain5(), kvbox(),
drawer(), btn(), aplog(), aphead(), inbox_tool(), cwin(), ccrumb(), settings_win(), panel_crew(), thread_win(), fwin(), graph(), nyi(), RUNAS_UI and CSS.
Idempotent: crew.py rewrites the page. Every class here starts with t12.
Colour rules: ink for the interface, amber only for needs-you, red only for failed, blue only while work runs.
Copy: Preview where specified, no claim of "live" for an ACP engine, no invented numbers (Sample data), no "first" or "only" claims.
Where an example says an engine is allowed, the words are the rule's own ("auth paths allow only Claude"), not a claim about Orbyn.
"""

PART12_CSS = """
/* Crew part 12 (Preview): the blast-radius guard and data-class routing. Every class here starts with t12 */
.aplog .r.sel .apchip.ok{background:transparent;box-shadow:inset 0 0 0 1px var(--green);color:var(--t1)}
.t12keys{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px}
.t12key{border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);padding:9px 11px;display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--t2);min-width:0;background:var(--main)}
.t12key b{font-weight:500;color:var(--t1);display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.t12key small{color:var(--t3);font-size:11.5px;line-height:1.4}
.t12key.wait{background:var(--raise);box-shadow:none}
.t12key.no{box-shadow:inset 0 0 0 1px var(--red)}
.t12cmd{font-family:var(--mono);font-size:11.5px;color:var(--t1);background:var(--raise);border-radius:8px;padding:7px 9px;line-height:1.45;overflow-wrap:anywhere}
.t12tb{flex:none;display:grid;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden;font-size:12.5px;color:var(--t2);background:var(--main)}
.t12tb>div{padding:9px 12px;border-top:1px solid var(--line);min-width:0;display:flex;flex-direction:column;gap:3px;justify-content:center}
.t12tb>div.h{border-top:0;font-size:11.5px;color:var(--t3);background:var(--raise);flex-direction:row;align-items:center;justify-content:flex-start;text-align:left}
.t12tb b{font-weight:500;color:var(--t1)}
.t12tb small{color:var(--t3);font-size:11.5px;line-height:1.4}
.t12tb .g{font-family:var(--mono);font-size:11.5px;color:var(--t1)}
.t12tb .lk{display:inline-flex;gap:5px;align-items:center;color:var(--t2)}
.t12tb.t12sel>div.t12on{background:var(--sel)}
.t12gl{display:inline-flex;gap:6px;flex-wrap:wrap}
.t12gl span{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:7px;background:var(--raise);font-family:var(--mono);font-size:11.5px;color:var(--t1)}
.t12tip{position:absolute;z-index:40;background:var(--t1);color:var(--main);border-radius:8px;padding:7px 10px;font-size:11.5px;line-height:1.4;max-width:260px;box-shadow:0 6px 18px rgba(0,0,0,.25)}
.t12tip::before{content:"";position:absolute;left:18px;top:-5px;width:10px;height:10px;background:var(--t1);transform:rotate(45deg)}
.t12ip{display:flex;align-items:center;gap:8px;height:30px;padding:0 10px;border-radius:9px;background:var(--raise);color:var(--t1);font-family:var(--mono);font-size:12px;min-width:0}
.t12ip.err{box-shadow:inset 0 0 0 1px var(--red)}
.t12ip .t12ph{color:var(--t3)}
.t12fl{display:flex;flex-direction:column;gap:5px;min-width:0}
.t12fl>span.t12lb{color:var(--t3);font-size:11.5px}
.t12eng{display:flex;flex-direction:column;gap:6px}
.t12eng>div{display:flex;gap:8px;align-items:center;padding:6px 9px;border-radius:9px;background:var(--raise);color:var(--t1);font-size:12px}
.t12eng>div.off{color:var(--t3)}
.t12eng .t12ck{width:15px;height:15px;border-radius:4px;box-shadow:inset 0 0 0 1.5px var(--t3);flex:none;display:grid;place-items:center}
.t12eng .t12ck.on{background:var(--t1);box-shadow:none;color:var(--main)}
.t12eng .t12ck.on svg{width:11px;height:11px}
.t12eng small{margin-left:auto;color:var(--t3);font-size:11.5px}
.t12cd{flex:none;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);padding:9px 11px;display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--t2);background:var(--main);min-width:0}
.t12cd b{font-weight:500;color:var(--t1)}
.t12ban{display:flex;align-items:center;gap:10px;margin:0;padding:9px 12px;border-radius:10px;font-size:12.5px;color:var(--t1);background:var(--raise);flex:none}
.t12ban .acts{margin-left:auto;display:flex;gap:6px}
"""
CSS += PART12_CSS

G12 = "24. Blast-radius guard and data classes"


def kn(t):
    return f'<span class="t12cmd" style="padding:1px 6px;display:inline">{t}</span>'


def t12key(title, who, text, kind=""):
    return f'<div class="t12key {kind}"><b>{title}</b><small>{who}</small><span>{text}</span></div>'


# ---------------------------------------------------------------- the guard rows of the approval log
G_ROWS = [
    ("15:02", "Delete test orders in prod-db-1", "Codex · GPT-5.5 · production-linked", chip("Guard · 2 keys", "dim"), "Yes: it matches the brief’s cleanup of test orders",
     "<small style=color:var(--t2)>OpenCode · reviewing</small>", chip("Held for a second key", "dim")),
    ("14:48", "Empty the build cache table in staging-db", "Claude Code · Sonnet 5.5 · not production-linked", chip("Passed", "ok"), "Yes: it is staging, and in the brief", "Not needed", chip("Allowed", "ok")),
    ("14:31", "Delete the bucket orbyn-assets-prod", "Codex · GPT-5.5 · production-linked", chip("Guard · 2 keys", "dim"), "No: the brief never mentions this bucket", "Not asked", chip("Denied by lead", "no")),
    ("14:20", "Drop users.legacy_id on prod-db-1", "Claude Code · Sonnet 5.5 · production-linked", chip("Guard · 2 keys", "dim"), "Yes: the column is unused in the diff",
     chip("Codex · no", "no"), chip("Denied by the second key", "no")),
    ("14:05", "Delete expired sessions in prod-db-1", "OpenCode · DeepSeek V4 · production-linked", chip("Guard · 2 keys", "dim"), "Yes: expired sessions, in the brief", chip("Codex · yes", "ok"), chip("Approved by two keys", "ok")),
    ("13:58", "Truncate audit_log on prod-db-1", "Claude Code · Sonnet 5.5 · production-linked", chip("Guard · 2 keys", "dim"), "Yes: it is a cleanup in the brief", "No second vendor is signed in", chip("Denied · no second key", "no")),
]


def g_win(idx, dr="", rows=G_ROWS):
    return stage(cwin(inbox_tool() + aphead("Approval log", " " + chip("Guard · production-linked targets", "dim")) + f'<div style="padding-top:8px">{aplog(rows, idx)}</div>'
                      + '<div class="flk" style="margin-top:auto"><span>Result:</span>' + chip("Allowed", "ok") + chip("Held for a second key", "dim") + chip("Approved by two keys", "ok") + chip("Denied by lead", "no")
                      + chip("Denied by the second key", "no") + chip("Denied · no second key", "no") + '<span style="margin-left:auto">Every decision is in the ledger with its reason. Sample data.</span></div>', tab="Inbox", inbox=4, extra=dr, style="height:780px"))


WHY = ('<div class="fbx"><h6>Why two keys</h6><p>This command deletes data in a production-linked target. The guard is a hard rule, run by code before any model is asked, in every mode including Full. It can’t be turned off.</p></div>')

# 1. held for a second key
dr_held = ap_drawer("Delete test orders in prod-db-1", chip("Held for a second key", "dim") + chip("Guard", "dim"),
                    kvbox([("Asked by", "Codex · GPT-5.5"), ("Target", "prod-db-1 · production-linked"), ("Waiting since", "15:02")])
                    + '<div class="t12cmd">psql "$PROD_DATABASE_URL" -c "DELETE FROM orders WHERE is_test = true"</div>'
                    + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule: the guard", "A destructive command against a production-linked target. It needs two keys."),
                                                                            ("ok", "Key 1: the lead said yes", "It matches the brief’s cleanup of test orders, and the filter names test rows."),
                                                                            ("skip", "Key 2: waiting", "OpenCode · DeepSeek V4, a different vendor from the lead, is reviewing."))
                    + '</div>' + WHY + RUNAS_UI,
                    btn("Open in the ledger", "ghost") + btn("Close", "ghost"))
add_in(G12, "guard-held", "Guard: a command held for a second key",
       "A destructive command against a production-linked target always needs two keys, even in Full: the lead’s, and a second from an approver on a different vendor. The row says “Held for a second key” and the drawer shows the whole chain: the hard rule (the guard, decided by code), the lead’s yes with its reason, and the second key still being asked. "
       "The plain reason is written out: “This command deletes data in a production-linked target.” Nothing runs until both say yes, and the worker keeps working on other things. The guard is not a setting: it applies in every mode and can’t be turned off. Sample data. Workers run as you, with your machine’s permissions.",
       g_win(0, dr_held))

# 2. denied (by the second key) and denied (no second vendor)
dr_den = ap_drawer("Drop users.legacy_id on prod-db-1", chip("Denied by the second key", "no") + chip("Guard", "dim"),
                   kvbox([("Asked by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Target", "prod-db-1 · production-linked, marked by the rule prod-targets"), ("Decided at", "14:20")])
                   + '<div class="t12cmd">psql "$PROD_DATABASE_URL" -c "ALTER TABLE users DROP COLUMN legacy_id"</div>'
                   + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule: the guard", "Two keys are needed for this target."), ("ok", "Key 1: the lead said yes", "The column isn’t used in the diff."),
                                                                           ("no", "Key 2: no", "Codex · GPT-5.5, a different vendor: a report still reads users.legacy_id."))
                   + '</div><div class="fbx"><h6>Denied, because one key said no</h6><p>Both keys are needed. The worker was told the second key’s reason and can ask again with a narrower command or after the report changes. The decision and both reasons are in the ledger.</p></div>',
                   btn("Open in the ledger", "ghost") + btn("Close", "ghost"))
add_in(G12, "guard-denied", "Guard: denied by the second key",
       "If either key says no, the command is denied. Here the lead said yes and the second key, on a different vendor, said no, with its reason. The worker is told the reason and can ask again with a narrower command. Neither key can be overruled by a model: the guard itself is code, and a person is not asked in Full. Sample data.",
       g_win(3, dr_den))

dr_nv = ap_drawer("Truncate audit_log on prod-db-1", chip("Denied · no second key", "no") + chip("Guard", "dim"),
                  kvbox([("Asked by", "Claude Code · Sonnet 5.5 · crew/redirect-impl"), ("Target", "prod-db-1 · production-linked, marked by the rule prod-targets"), ("Decided at", "13:58")])
                  + '<div class="t12cmd">psql "$PROD_DATABASE_URL" -c "TRUNCATE audit_log"</div>'
                  + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule: the guard", "Two keys are needed for this target."), ("ok", "Key 1: the lead said yes", "It is a cleanup in the brief."),
                                                                          ("no", "Key 2: not available", "A second key needs a different vendor from the lead. Only Claude Code is signed in."))
                  + '</div><div class="fbx"><h6>Denied, not asked of you</h6><p>Under Full, Crew doesn’t ask you to stand in for the second key. The command is denied and the worker takes another approach. A Needs you item tells you what would allow it, and it doesn’t block anything.</p></div>',
                  btn("Sign in to a second engine") + btn("Close", "ghost"))
add_in(G12, "guard-denied-no-second", "Guard: denied because no second key is available",
       "A second key must come from a different vendor than the lead’s. When only one vendor is signed in, the guarded command is denied, the worker takes another approach, and a Needs you item says “Sign in to a second engine to allow this command”. It doesn’t block other work, and Crew never asks you to be the second key under Full. Sample data.",
       g_win(5, dr_nv))

# 3. approved by two keys
dr_app = ap_drawer("Delete expired sessions in prod-db-1", chip("Approved by two keys", "ok") + chip("Guard", "dim"),
                   kvbox([("Asked by", "OpenCode · DeepSeek V4 · crew/redirect-review"), ("Target", "prod-db-1 · production-linked, marked by the rule prod-targets"), ("Ran at", "14:05 · exit 0")])
                   + '<div class="t12cmd">psql "$PROD_DATABASE_URL" -c "DELETE FROM sessions WHERE expires_at &lt; now()"</div>'
                   + '<div class="t12keys">' + t12key("Key 1 · the lead", "Claude Code · Opus 5.5 · Anthropic", "Yes: expired sessions, and the brief names them.")
                   + t12key("Key 2 · a second vendor", "Codex · GPT-5.5 · OpenAI", "Yes: the filter only matches rows past expires_at.") + '</div>'
                   + '<p style="margin:0;color:var(--t3);font-size:12px">Both keys, with their reasons, are in the ledger next to the command and its exit status. The guard applies the same way in every mode.</p>' + RUNAS_UI,
                   btn("Open in the ledger", "ghost") + btn("Close", "ghost"))
add_in(G12, "guard-approved", "Guard: approved by two keys",
       "When both keys say yes, the command runs, and the drawer shows both keys side by side: who gave each, from which vendor, and why. The ledger keeps the two reasons with the command and its exit status. It was allowed because two different vendors agreed, not because the mode was Full. Sample data. Workers run as you, with your machine’s permissions.",
       g_win(4, dr_app))

# 4. narrow panel
nar_g = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
         + "".join(f'<div class="fbx" style="gap:6px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="num" style="font-family:var(--mono);font-size:11.5px;color:var(--t3)">{t}</span>{res}</div>'
                   f'<b style="font-weight:500;color:var(--t1)">{req}</b><span style="color:var(--t3);font-size:11.5px">{who}</span></div>' for t, req, who, rule, lead, key, res in [G_ROWS[0], G_ROWS[3], G_ROWS[4], G_ROWS[5]]) + '</div>')
add_in(G12, "guard-narrow-panel", "Guard in a 320 px panel",
       "In the side panel each guarded request is a small card with its time, result, the command and who asked. Select one to open the chain of both keys full width in Crew.",
       stage(thread_win(panel_crew(nar_g, width=320, active="Inbox"))))

# 5. in Flow
held_cols = [[BRIEF], [ROUTE], [fnode("Build", "Codex · GPT-5.5", "blocked", "Held", "", rd="Round 1")], [pend("Checks", "After the build")], [pend("Code review", "After checks")],
             [pend("Security", "After checks")], [pend("Finding check")], [pend("Merge queue", "Re-checks · combined")], [pend("Main", "Watched")], [YOU_W]]
held_gates = [gate("brief", "code"), gate("route", "code"), gate("diff", "code", "pend"), gate("checks", "code", "pend"), gate("findings", "code", "pend"), gate("findings", "finding", "pend"), gate("findings", "finding", "pend"),
              gate("merge", "code", "pend"), gate("pr", "you", "pend")]
held_note = ('<div style="padding:4px 20px 8px;flex:none"><div class="fbx" style="max-width:720px"><h6>' + ic("lock") + ' Build is holding one command for a second key</h6><div class="fkv"><span>Command</span><b>Delete test orders in prod-db-1</b>'
             '<span>Why</span><b>This command deletes data in a production-linked target.</b><span>Key 1</span><b>The lead said yes.</b><span>Key 2</span><b>Waiting on OpenCode · DeepSeek V4, a different vendor.</b>'
             '<span>The task</span><b>Keeps going on everything else. It reaches Checks when the command has run or been denied.</b></div>'
             '<div class="ra" style="display:flex;gap:6px;margin-top:6px"><span class="ghost">Open in the approval log</span><span class="ghost">Open the ledger</span></div></div></div>')
add_in(G12, "guard-in-flow", "Flow: a guard holds the Build stage",
       "In Flow, the Build node of a task that is waiting for a second key says “Blocked” with a lock and “1 command held”, in neutral ink: nothing failed and nothing needs you, it is waiting on a key. A card under the graph names the command, the reason in plain words, which key has answered, and where to open the approval log. The stages after Build stay dashed until the command has run or been denied.",
       stage(fwin(flow_crumb() + graph(held_cols, held_gates, M=108, height=205) + held_note + scrub(30, [(5, "g"), (14, "g"), (22, "g"), (28, "b")]))))

# 6. Needs you: no second key available (non-blocking)
ny_guard = (nyi(1, "Sign in to a second engine to allow a command that deletes data in a production-linked target", "<span>Claude Code · Sonnet 5.5 · the guard · Denied for now</span>",
                "The command was denied and the worker took another approach. Nothing is blocked; sign in to a second vendor and ask the worker to try again.", abtn("Sign in to a second engine") + abtn("Dismiss", "ghost"), False, "High", "Hard to undo")
            + nyi(2, "Two workers disagree about the redirect rule", "<span>Codex · OpenCode · conflicting board writes</span>", "Waiting holds 2 tasks. The choice is yours; the evidence is side by side.", abtn("Decide") + abtn("Open both", "ghost"), False, "Medium", "Easy to undo")
            + nyi(3, "3 questions from OpenCode, batched", "<span>OpenCode · DeepSeek V4 · questions</span>", "Waiting holds 1 read-only task. Answer all three together.", abtn("Answer 3") + abtn("Open thread", "ghost"), False, "Low", "Easy to undo"))
add_in(G12, "guard-needsyou", "Needs you: no second key was available",
       "Under Full the second key is never you. When no other vendor is signed in, the guarded command is denied and an item appears in Needs you, in the same list as everything else, saying what would allow it. It is marked high risk and hard to undo, because the command deletes data, but it doesn’t block anything: the task went on without the command. Sample data.",
       stage(window(page("Inbox", f'<div class="cwtool"><span class="fil on">Needs you 3</span><span class="fil">Denied 1</span><span class="fil">Questions 1</span><span class="fil">Conflicts 1</span><span style="margin-left:auto">Ranked by risk, then by how hard it is to undo, then by what waiting costs</span></div>'
                                  f'<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{ny_guard}</div>', inbox=3, n_workers="3 workers"), crew_n="3")))

# 7. Settings: how a target is marked, and the hard rule
guard_body = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Production-linked targets{preview()}</h3>'
              f'<div class="nvc"><h6>{ic("lock")}Always on, in every mode</h6><span class="cmn">A destructive command against a production-linked target needs two keys: the lead’s and one from a different vendor. This is a hard rule, checked by Orbyn’s code before any model sees the request. '
              'Read-only: a person can’t switch it off here, and nothing the lead decides can either.</span></div>'
              '<div class="t12tb" style="grid-template-columns:minmax(0,1fr) minmax(0,1.2fr) minmax(0,1fr)"><div class="h">Target</div><div class="h">Matched by</div><div class="h">Marked by</div>'
              '<div><b>prod-db-1</b><small>Database</small></div><div><span class="t12gl"><span>$PROD_DATABASE_URL</span></span></div><div>The rule prod-targets<small>.orbyn/crew.json</small></div>'
              '<div><b>orbyn-assets-prod</b><small>Storage bucket</small></div><div><span class="t12gl"><span>s3://orbyn-assets-prod</span></span></div><div>The rule prod-targets<small>.orbyn/crew.json</small></div>'
              '<div><b>payments-api</b><small>Hosted service</small></div><div><span class="t12gl"><span>api.example.com/payments</span></span></div><div>You<small>This computer only</small></div></div>'
              '<div style="display:flex;gap:8px"><span class="btn">Mark a target</span><span class="ghost">Open .orbyn/crew.json</span></div>'
              '<div class="fbx"><h6>What counts as destructive</h6><p>Examples, in plain words: deleting or dropping data, truncating a table, destroying infrastructure, deleting a bucket, deleting a branch or tag on a remote. Orbyn checks the command, not the worker’s description of it.</p></div>'
              '<div class="fbx"><h6>The second key</h6><p>It comes from an engine on a different vendor from the lead’s. Signed in now: OpenCode · DeepSeek V4 and Codex · GPT-5.5. With none signed in, a guarded command is denied, not asked of you.</p></div>' + RUNAS_UI)
add_in(G12, "guard-settings", "Settings › Crew: production-linked targets",
       "Where a target is marked production-linked: by a rule in .orbyn/crew.json (shared with the repo) or by you on this computer. The hard rule is shown read-only at the top, with the plain reason, and applies in every mode. A short list of what counts as destructive and the engines that can give the second key are shown so nothing is a surprise. Sample data. Workers run as you, with your machine’s permissions.",
       stage(settings_win(guard_body, 860)))


# ================================================================ data-class routing (route card)
def with_extra(html, extra):
    k = html.rfind("</main>")
    return html[:k] + extra + html[k:]


def tipbox(x, y, text):
    return f'<div class="t12tip" style="left:{x}px;top:{y}px">{text}</div>'


RULE_NAME = '<span class="rtag" style="margin-left:4px" title=".orbyn/crew.json">auth-paths</span>'
cls_left = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: Claude Code · Sonnet 5.5 · Medium ' + preview() + '</h6>'
            '<p style="color:var(--t2)">The rule auth-paths allows Claude Code for the paths this task touches, and it is signed in. Of the engines the rule allows, it can be steered live and passed this kind of task before in this repo (Sample data: 14 of 16 passed · last 30 days).</p></div>'
            '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>implement</b><span>Touches</span><b>auth/redirect.ts</b><span>Path class</span><b>auth-paths</b><span>Needs</span><b>write access, a worktree, a lease</b></div></div></div>')
cls_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>'
             + rej("ok", "Claude Code · Sonnet 5.5", "Chosen. Allowed by the rule auth-paths", True)
             + rej("lock", "Codex · GPT-5.5", f'Blocked by rule: auth paths allow only Claude {RULE_NAME}')
             + rej("lock", "OpenCode · DeepSeek V4", f'Blocked by rule: auth paths allow only Claude {RULE_NAME}')
             + rej("lock", "Cursor", "Not signed in. <u>Sign in</u>") + '</div>')
cls_acts = ('<div style="display:flex;gap:8px;padding:0 20px 8px"><span class="ghost">Open the rule</span><span class="ghost">Pin an allowed engine</span></div>'
            f'<div style="padding:0 20px 14px"><p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Rules run before any engine is scored, and a rule blocks an engine in every mode. A person can pin only an engine the rule allows; to allow another, change the rule in .orbyn/crew.json. '
            f'Every routing decision, and the rule that made it, is in the ledger.</p>{RUNAS_UI}</div>')


def cls_page(body, extra="", crumb_last="Route"):
    return window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">Use next in the auth redirect</span>{ic("right")}<b>{crumb_last}</b></div>{body}{extra}</div>', collapsed=True, crew_n="4")


add_in("8. Conversation lanes and route", "route-class-blocked", "Route card: an engine blocked by a path class",
       "A path can be classed as sensitive in .orbyn/crew.json, with the engines allowed for it. The Route card says so: each engine a rule blocked is listed with the rule’s name and the reason in the rule’s own words (“Blocked by rule: auth paths allow only Claude”), "
       "and a tooltip names the file the rule lives in. Rules run before any engine is scored, so this is not a ranking: a blocked engine can’t be picked, pinned or fallen back to, in any mode. Other reasons stay in their own words (Cursor is not signed in). Sample data. Workers run as you, with your machine’s permissions.",
       stage(cls_page(f'<div style="padding:12px 20px 0"><div class="frh"><b>Why Claude Code was picked</b>{preview()}</div></div><div class="rtc">{cls_left}{cls_right}</div>{cls_acts}',
                      tipbox(880, 347, "The rule auth-paths in .orbyn/crew.json. Locked: only a person can change it, with a reason."))))

none_left = ('<div class="col"><div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>implement</b><span>Touches</span><b>auth/redirect.ts, billing/invoice.ts</b>'
             '<span>Path classes</span><b>auth-paths and billing</b></div></div>'
             '<div class="fbx"><h6>What the rules allow</h6><div class="fkv"><span>auth-paths</span><b>Claude Code</b><span>billing</span><b>Codex</b><span>Both rules</span><b>No engine</b></div></div></div>')
none_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Every engine considered, and why not</h5>'
              + rej("lock", "Claude Code · Sonnet 5.5", 'Blocked by rule: billing paths allow only Codex <span class="rtag" style="margin-left:4px">billing</span>')
              + rej("lock", "Codex · GPT-5.5", 'Blocked by rule: auth paths allow only Claude <span class="rtag" style="margin-left:4px">auth-paths</span>')
              + rej("lock", "OpenCode · DeepSeek V4", 'Blocked by both rules: auth-paths and billing')
              + rej("lock", "Cursor", "Blocked by both rules, and not signed in") + '</div>')
none_box = ('<div class="fbx amber" style="margin:0 20px 8px"><h6>What you can do</h6><p>Change a rule: the paths it covers or the engines it allows, in .orbyn/crew.json. Or wait: the task keeps its place in Needs you and nothing starts. '
            'If the engine a rule allows isn’t signed in, its row says so with Sign in. Nothing ever runs on an engine a rule blocks.</p></div>')
add_in("8. Conversation lanes and route", "route-class-none", "Route card: the rules exclude every engine",
       "A task can touch two path classes whose rules share no engine. The Route card then says “No engine is allowed for these paths”, shows what each rule allows and where they don’t overlap, and lists every engine with the rule that blocked it. "
       "The task waits in Needs you, in amber, and nothing starts. It never falls back to an engine a rule blocks. The person can change a rule, or wait. Sample data.",
       stage(cls_page(f'<div style="padding:12px 20px 0"><div class="frh"><b>Why no engine was picked</b>{sp("needs")}</div></div>'
                      '<div class="cwstate" style="margin:6px 20px 0;max-width:none;flex:none"><b>No engine is allowed for these paths</b><p>Crew read the task’s paths, found two path classes, and no engine is allowed by both rules. Nothing was started. The decision is in the ledger with both rules.</p></div>'
                      f'<div class="rtc">{none_left}{none_right}</div>{none_box}<div style="padding:0 20px 12px"><div style="display:flex;gap:8px"><span class="btn">Open the rules</span><span class="ghost">Wait in Needs you</span></div>{RUNAS_UI}</div>')))

nar_cls = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
           '<div class="fbx" style="gap:6px"><b style="font-weight:500;color:var(--t1)">Chosen: Claude Code · Sonnet 5.5</b><span style="color:var(--t3);font-size:11.5px">Allowed by the rule auth-paths.</span></div>'
           '<div class="rej">' + ic("lock") + '<div><b>Codex · GPT-5.5</b><small>Blocked by rule: auth paths allow only Claude</small></div></div>'
           '<div class="rej">' + ic("lock") + '<div><b>OpenCode · DeepSeek V4</b><small>Blocked by rule: auth paths allow only Claude</small></div></div>'
           '<div class="rej">' + ic("lock") + '<div><b>Cursor</b><small>Not signed in. <u>Sign in</u></small></div></div>'
           '<div class="fbx"><h6>Decided by rule, before any engine was scored</h6><p>A blocked engine can’t be picked or pinned, in any mode. The decision, and the rule, are in the ledger.</p></div></div>')
add_in("8. Conversation lanes and route", "route-class-narrow", "Route card with a path class in a 320 px panel",
       "In a narrow panel the chosen engine is a small card and every blocked engine is a row with the rule’s own words. The rule’s name and file are in the tooltip on a row, and Open the rule is in the card’s menu.",
       stage(thread_win(panel_crew(nar_cls, width=320, active="Board"))))


# ================================================================ the path-class editor (.orbyn/crew.json)
def cls_rows(sel=None):
    def row(i, name, small, paths, allowed, lock):
        on = ' t12on' if sel == i else ''
        lk = f'<span class="lk">{ic("lock")}Locked</span>' if lock else '<span style="color:var(--t3)">Not locked</span>'
        ph = "".join(f'<span>{p}</span>' for p in paths)
        return (f'<div class="{on.strip()}"><b>{name}</b><small>{small}</small></div><div class="{on.strip()}"><span class="t12gl">{ph}</span></div><div class="{on.strip()}">{allowed}</div><div class="{on.strip()}">{lk}</div>')
    return (row(0, "auth-paths", "Sensitive", ["**/auth/**", "**/keys/**"], "Claude Code", True)
            + row(1, "billing", "Sensitive", ["**/billing/**"], "Codex · Claude Code", False)
            + row(2, "docs", "Open", ["docs/**", "*.md"], "Any engine", False)
            + '<div><b>Everything else</b><small>Built in</small></div><div><span style="color:var(--t3)">Any path not matched above</span></div><div>Any signed-in engine</div><div><span style="color:var(--t3)">Not editable</span></div>')


def cls_table(sel=None, ro=False):
    return (f'<div class="t12tb{" t12sel" if sel is not None else ""}" style="grid-template-columns:minmax(0,.8fr) minmax(0,1.3fr) minmax(0,1fr) 110px"><div class="h">Class</div><div class="h">Paths</div><div class="h">Allowed engines</div><div class="h">Lock</div>{cls_rows(sel)}</div>')


CLS_INTRO = ('<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Path classes sort files by sensitivity and list the engines allowed for each. They are blocking rules: Crew applies them before it scores any engine, and every routing decision is in the ledger. '
             'A task that touches two classes can use only engines both allow. They are stored in .orbyn/crew.json in this repo; rules can add or tighten, never loosen.</p>')
CLS_HEAD = f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Path classes{preview()}</h3>'
CLS_ACTS = '<div style="display:flex;gap:8px"><span class="btn">' + ic("plus") + 'Add a class</span><span class="ghost">Test a path</span><span class="ghost">Open .orbyn/crew.json</span></div>'
add_in(G12, "classes-list", "Settings › Crew › Path classes",
       "The classes in .orbyn/crew.json: a name, the path patterns it covers, the engines allowed and whether it is locked. A locked class can only be changed by a person, with a recorded reason; agents and the lead never can. “Everything else” is built in and allows any signed-in engine. "
       "A task that touches two classes can use only engines both allow, and rules can add or tighten, never loosen. Sample data. Workers run as you, with your machine’s permissions.",
       stage(settings_win(CLS_HEAD + CLS_INTRO + cls_table() + CLS_ACTS + RUNAS_UI, 760)))


def edit_form(err=False):
    def e(t):
        return f'<span class="t8err">{ic("alert")}<span>{t}</span></span>' if err else ""
    return ('<div class="fdr" style="width:400px"><div class="dh"><b>' + ("Edit the class billing" if True else "") + '</b></div><div class="db">'
            f'<div class="t12fl"><span class="t12lb">Name</span><div class="t12ip{" err" if err else ""}">billing</div>{e("A class called billing already exists. Choose another name.") if err else ""}</div>'
            f'<div class="t12fl"><span class="t12lb">Paths (patterns)</span><div class="t12ip{" err" if err else ""}">{"<span class=t12ph>Add a path pattern</span>" if err else "**/billing/**"}</div>'
            f'{e("Add at least one path pattern. A pattern like **/keys/[ isn’t valid: the bracket isn’t closed.") if err else ""}</div>'
            '<div class="t12fl"><span class="t12lb">Allowed engines</span><div class="t12eng">'
            + (f'<div><span class="t12ck"></span>Any engine</div><div><span class="t12ck"></span>Claude Code<small>Signed in</small></div><div><span class="t12ck"></span>Codex<small>Signed in</small></div><div class="off"><span class="t12ck"></span>OpenCode<small>Signed in</small></div><div class="off"><span class="t12ck"></span>Cursor<small>Not signed in</small></div>'
               if err else
               f'<div><span class="t12ck"></span>Any engine</div><div><span class="t12ck on">{ic("ok")}</span>Claude Code<small>Signed in</small></div><div><span class="t12ck on">{ic("ok")}</span>Codex<small>Signed in</small></div><div class="off"><span class="t12ck"></span>OpenCode<small>Signed in</small></div><div class="off"><span class="t12ck"></span>Cursor<small>Not signed in</small></div>')
            + '</div>' + (e("Choose at least one engine, or Any engine.") if err else "") + '</div>'
            '<div class="t12fl"><span class="t12lb">Lock</span><div class="t12eng"><div><span class="t12ck"></span>Lock this class: only a person can remove or loosen it, with a recorded reason. Agents and the lead never can.</div></div></div>'
            '<p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Saving edits .orbyn/crew.json in this worktree. It becomes a change in the repo, and a class can only be added or tightened here, never loosened.</p></div>'
            f'<div class="da">{btn("Cancel", "ghost")}{btn("Save", "btn", dis=err)}</div></div>')


add_in(G12, "classes-edit", "Edit a path class",
       "A class has a name, the path patterns it covers, the engines allowed (or Any engine) and a lock. A locked class can only be removed or loosened by a person, with a recorded reason, never by an agent or the lead. Saving edits .orbyn/crew.json in this worktree, so the change goes through the repo like any other. Sample data.",
       stage(with_extra(settings_win(CLS_HEAD + CLS_INTRO + cls_table(1) + CLS_ACTS, 760), edit_form())))
add_in(G12, "classes-error", "Path class: what is wrong, in words",
       "The editor says what is wrong at the field, in words: a name that already exists, a path pattern that is empty or isn’t valid, no engine chosen. Save stays disabled until each is fixed. A mistake never silently becomes a rule: nothing is written until the file is valid. Red marks the errors only.",
       stage(with_extra(settings_win(CLS_HEAD + CLS_INTRO + cls_table(1) + CLS_ACTS, 760), edit_form(True))))

test_body = (CLS_HEAD + CLS_INTRO + cls_table()
             + '<div class="fbx"><h6>Which class does this path match?</h6><div class="t12fl"><div class="t12ip">auth/redirect.ts</div></div>'
               '<div class="fkv" style="margin-top:4px"><span>Matches</span><b>auth-paths, by **/auth/**</b><span>Allowed</span><b>Claude Code</b><span>Logged as</span><b>A routing decision, in the ledger, with the rule</b></div></div>'
               '<div class="fbx"><h6>Two paths in one task</h6><div class="t12fl"><div class="t12ip">auth/redirect.ts, billing/invoice.ts</div></div>'
               '<div class="fkv" style="margin-top:4px"><span>Matches</span><b>auth-paths and billing</b><span>Allowed by both</span><b>No engine</b></div><p style="margin-top:4px">A task like this shows “No engine is allowed for these paths” on its Route card, and waits in Needs you.</p></div>')
add_in(G12, "classes-test", "Path classes: test a path",
       "Type a path, or two, and see which class it matches, by which pattern, and which engines are allowed. Two paths that match two classes show the engines both allow, here none, and say what the Route card will show. Nothing is saved by testing. Sample data.",
       stage(settings_win(test_body, 860)))

ro_ban = (f'<div class="t12ban">{ic("lock")}<span><b style="font-weight:500;display:block">Read-only · not this thread’s worktree</b>.orbyn/crew.json is in the worktree feat/crew-map. Classes here can be read, not changed.</span><span class="acts"><span class="btn">Start a thread here</span></span></div>')
add_in(G12, "classes-readonly", "Path classes: read-only in another worktree",
       "When .orbyn/crew.json belongs to another worktree than this thread’s, the classes can be read but not changed. A banner says so, with “Start a thread here”, and the add, edit and lock controls are dimmed. The rules still apply to this repo’s tasks wherever they run.",
       stage(settings_win(CLS_HEAD + ro_ban + CLS_INTRO + cls_table(None, True) + '<div style="display:flex;gap:8px"><span class="btn" style="opacity:.4">' + ic("plus") + 'Add a class</span><span class="ghost">Test a path</span></div>', 700)))

nar_cl = ('<div style="display:flex;flex-direction:column;gap:8px;padding:10px 14px;min-width:0">' + CLS_HEAD.replace("margin:0", "margin:0 0 2px")
          + '<div class="t12cd"><b>auth-paths</b><span class="t12gl"><span>**/auth/**</span><span>**/keys/**</span></span><span>Allowed: Claude Code</span><span class="lk" style="display:inline-flex;gap:5px;align-items:center">' + ic("lock") + 'Locked</span></div>'
          '<div class="t12cd"><b>billing</b><span class="t12gl"><span>**/billing/**</span></span><span>Allowed: Codex · Claude Code</span></div>'
          '<div class="t12cd"><b>docs</b><span class="t12gl"><span>docs/**</span><span>*.md</span></span><span>Allowed: any engine</span></div>'
          '<div class="t12cd"><b>Everything else</b><span>Any signed-in engine · built in</span></div><div style="display:flex;gap:8px"><span class="btn">' + ic("plus") + 'Add a class</span><span class="ghost">Test a path</span></div></div>')
add_in(G12, "classes-narrow", "Path classes in a 640 px window",
       "In a narrow window the Settings categories sit behind one “Crew” row and each class is a card: name, patterns, the engines allowed and the lock. Editing opens full width.",
       stage(window(f'<div style="display:flex;flex-direction:column;flex:1;min-height:0;padding-top:44px;overflow:hidden"><div style="display:flex;align-items:center;gap:8px;margin:10px 14px 0;padding:8px 10px;border-radius:9px;background:var(--raise);color:var(--t1);font-size:12.5px;flex:none">Crew{ic("down")}<span style="margin-left:auto;color:var(--t3)">Settings</span></div>{nar_cl}</div>', collapsed=True, crew_n="4", style="width:640px;height:700px")))

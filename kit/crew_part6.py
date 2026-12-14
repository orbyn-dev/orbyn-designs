"""Orbyn Crew part 6: decisions of record for Autopilot (Products Research) that need their own frames.

Executed by crew.py (exec in its namespace, after crew_part5.py) so it reuses ap_drawer(), aplog(), AP_ROWS, chip(), btn(), kvbox(),
chain5(), cwin(), ccrumb(), sub_nav(), rrow(), rk(), rq_tool, claim(), ri_left, ri_right, modal() and add_in().
Idempotent: crew.py rewrites the page. Same rules as the other parts: amber only for needs-you, red only for failed, no "first"/"only" in copy.
"""

# ---- a medium-risk request with one vendor signed in, under Full: denied, not asked
rows1 = list(AP_ROWS)
t_, req_, who_, rule_, lead_, key_, res_ = rows1[1]
rows1[1] = (t_, req_, who_, rule_, lead_, "No second vendor signed in", chip("Denied · no second key", "no"))
dr_onev = ap_drawer("Install zod 3.24 as a dev dependency", chip("Denied · no second key", "no") + chip("Medium risk", "dim"),
                    kvbox([("Asked by", "Codex · GPT-5.5 · crew/redirect-tests"), ("For", "Add tests for the redirect"), ("Command", "npm install --save-dev zod@3.24.1")])
                    + '<div class="fcol"><h5>Decision chain</h5>' + chain5(("ok", "Hard rule", "Passed. Not a denied kind of action."), ("ok", "The lead said yes", "It’s pinned to one version and the brief asks for schema tests."),
                                                                        ("no", "Second key: not available", "Medium risk needs an approver on a different vendor, and no second vendor is signed in."))
                    + '</div><div class="fbx"><h6>Denied under Full, not asked</h6><p>Autopilot Full doesn’t stop to ask you. The worker is told to take another approach, and the rest of the crew carries on. Under On or Off, Crew would ask you instead.</p></div>'
                    '<div class="fbx amber"><h6>A Needs you item, not blocking anything</h6><p>“Sign in to a second engine to allow: install zod 3.24”. It stays in your Needs you list until you sign in or dismiss it.</p></div>',
                    btn("Sign in to a second engine") + btn("Dismiss", "ghost"))
add_in(GAPR, "approval-one-vendor", "Medium risk, one vendor signed in: denied under Full",
       "A medium-risk request needs a second key from a different vendor. With one vendor signed in there is no second key, so under Full the request is denied and the worker takes another approach, and the lead adds a Needs you item that blocks nothing: “Sign in to a second engine to allow X”. Under On or Off Crew asks you instead of denying.",
       stage(cwin(inbox_tool() + aphead("Approval log") + f'<div style="padding-top:8px">{aplog(rows1, 1)}</div>', tab="Inbox", inbox=4, extra=dr_onev)))

# ---- a revert that other merges depend on: ask, even under Full
rev_dep = ('<div class="cwdlg" style="width:580px"><h4>Another merge depends on this one</h4><p>“Add a rate limit to the login route” (13:10) calls the new check this merge added. Reverting this one alone would break it, so Crew asks you before it reverts anything, even under Full.</p>'
           '<div class="fbx"><div class="fkv"><span>Reverts</span><b>c7f20b9 · Use next in the auth redirect</b><span>Depends on it</span><b>f1a0c63 · Add a rate limit to the login route</b><span>Together</span><b>2 merges · Crew checks the combined revert on the queue’s state · about $0.35 · 9 min</b></div></div>'
           '<div class="ra"><span class="ghost">Cancel</span><span class="ghost">Revert this one alone</span><span class="btn">Revert both together</span></div></div>')
add_in(GRV, "review-revert-dependents", "Revert: later merges depend on it, so you are asked",
       "When a later merge on top of this one depends on it, Crew lists those merges and asks before it reverts them together. It asks even under Full, because it would undo work you haven’t looked at. Reverting this one alone is offered, with the warning that Crew has checked it would break the dependent merge.",
       stage(cwin(ccrumb(["Review queue"], "Use next in the auth redirect") + f'<div class="rpg"><div class="pm">{ri_left}</div><div class="ps">{ri_right}</div></div>' + modal(rev_dep), tab="Review")))

# ---- a High review that is overdue
od_hi = (rrow("High", "Rotate the signing key", "Merged by Crew at 15:02 · Claude Code · Opus 5.5 · crew/keys-rotate · keys/rotate.ts, auth/login.ts", PF1,
              '<span class="rtag hi">Review overdue</span> Its 4-hour window ended at 19:02, 1 h ago. It stays at the top until you look.', A3, "top od")
         + rrow("Medium", "Use next in the auth redirect", "Merged by Crew at 14:32 · Claude Code · Sonnet 5.5 · crew/redirect-impl", PF2, "Review by Sun 8 Nov, 14:32 · 19 h left", A3))
add_in(GRV, "review-overdue-high", "A High review that is overdue",
       "A High change has a 4-hour review window. When it passes, the item turns amber, a banner says how late it is, and an overdue alert is sent. The change is already on main; the alert is a reminder to you, never a block. It stays at the top of the queue until you review it.",
       stage(cwin(sub_nav("Review queue") + '<div class="cwbn amber">' + ic("clock") + '<span><b>1 High review is overdue.</b> It was due at 19:02. An overdue alert was sent at 19:02.</span><span class="acts"><span class="ghost">Settings</span></span></div>'
                  + rq_tool.replace("Overdue 0", "Overdue 1") + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{od_hi}</div>', tab="Review", inbox=4)))

# ---- main broke, but the failure did not reproduce twice: asks you
add_in(GW, "watch-flaky", "Main broke: the failure didn’t reproduce twice, so it asks you",
       "Crew reverts by itself only when the failing check fails with the merge, passes without it and reproduces twice. A failure that passes on the re-run is flaky or one-off, so Crew doesn’t revert. It says what it saw and asks you, in amber, with options: re-run the check, revert the candidate, or leave main as it is.",
       stage(cwin(sub_nav("Review queue") + '<div class="apmain bad">' + ic("alert") + '<span><b style=font-weight:500>Main broke at 15:11. The failure didn’t reproduce, so Crew isn’t certain it was the merge.</b></span></div>'
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="cwbn amber" style="margin:0">' + ic("alert") + '<span><b>Needs you.</b> Nothing has been reverted. Main is as it was.</span><span class="acts"><span class="btn">Re-run the check</span><span class="ghost">Revert 9be4410</span><span class="ghost">Leave main</span></span></div>'
                  + '<div class="cllist"><div class="lh"><b>What Crew saw</b><span>3 runs</span></div>' + claim("bad", "With 9be4410, the check failed once.", "npm test auth/redirect · exit 1 · 15:20")
                  + claim("ok", "With 9be4410, it passed on the re-run.", "npm test auth/redirect · exit 0 · 15:24") + claim("ok", "Without 9be4410, it passes.", "npm test auth/redirect · exit 0 · 15:28", "A failure that doesn’t reproduce could be a flaky test, so it is not treated as certain.") + '</div></div>', tab="Review", inbox=4)))

# ---- a background run that hit its budget: Stopped (budget), lands in the Review queue with what it finished
bud_item = rrow("Medium", "Fix failing CI · e44b01d · Stopped · budget", "Background crew · Fri 6 Nov · Claude Code · Sonnet 5.5 · crew/ci-fix · 2 of 3 changes finished",
                [(ic("ok"), "Checks 2 of 3"), (ic("info"), "Not verified: 3"), (ic("clock"), "$3.00 of $3.00")],
                '<span class="rtag">Stopped · budget</span> It reached its budget. What it finished is merged or ready; the rest is listed.', btn("Open what it finished") + btn("Raise the budget and continue", "ghost"), "")
add_in(GDG, "background-budget-stopped", "A background run that reached its budget",
       "A background crew’s budget is set when it is created, with a default in Settings › Crew. A run that reaches it is Stopped with the reason “budget”, not Failed, and it lands in the Review queue with what it finished and what it didn’t, like any other run.",
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{bud_item}</div>', tab="Review", inbox=4)))

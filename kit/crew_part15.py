"""Orbyn Crew part 15 (slice 4l, U3): review capacity, sampling and the review coverage map.

Executed by crew.py (exec in its namespace, after crew_part14.py) so it reuses settings_win(), stage(), cwin(), ccrumb(), window(), page(), tmeta(), chip(), rk(), rrow(), rq_tool, sub_nav(), dash_win(),
t10head(), t10tile(), modal(), ic(), preview(), btn(), srow(), mk(), thread_win(), panel_crew(), add_in(), patch(), card(), col(), dg_card(), RUNAS_UI and the part 14 helpers.
Idempotent: crew.py rewrites the page. Every class added here starts with t15.
Colour rules: ink for the interface, amber only for needs-you, red only for failed, blue only while work runs. A paused start and an over-the-limit queue are neutral: Crew is holding, nothing failed and nothing is
blocking the person.
Copy: Preview where specified, no invented numbers (everything here is Sample or Proposed), "Not measured" where nothing is measured, no "first" or "only" claims, no progress bars, no dollar figures.

What U3 is, as drawn here (the spec in plan.md is "You declare how much you can review. The crew applies backpressure, pausing new low-priority starts when the queue passes it, and samples low-risk merges for review by
a plan sized to the batch. A review coverage map shows which areas hold agent-written code no human has read, like test coverage but for understanding"; the brief adds the banner "New low-priority starts are paused:
your review queue is over its limit", paused states on cards, a sampling marker ("Sampled for review" or "Not sampled · listed in the digest") and the coverage map with its empty and low-data states):
  capacity   a number of changes, set by the person. Crew counts the High and Medium changes that merged and wait for the person's review (Low-risk changes are batched, have no deadline and don't count).
             Not set until the person sets it: with no limit Crew never pauses a start because of the review queue.
  pressure   while the count is over the limit, Crew doesn't begin new Low-priority tasks it started itself (background crews, cleanups, checks from escapes). Running work continues; tasks the person starts and
             High-priority work are never paused; starts resume when the count is back at the limit or under it. Nothing merged is touched and nothing is blocked from landing.
  sampling   off by default (the person reviews every low-risk batch, as the Review queue frames show). When on, a batch of low-risk merges is sampled by a plan sized to the batch: 1 in 4, rounded up. The others are
             "Not sampled" and listed in the digest; the person can pull any into the queue.
  coverage   agent-written lines on main, counted from per-hunk provenance recorded at merge, split into reviewed by a person, in the person's queue, and not reviewed and not in any queue. Merges from before
             provenance began, and merges whose note could not be written, are Not measured.
Story (all Sample): repo orbyn-engineering, 38 merges in 60 days (as in the dashboard and the escape log); provenance began Mon 12 Oct 2026 and covers 24 of them; 12 are older and 2 have no note.
"""

PART15_CSS = """
/* Crew part 15 (Preview): review capacity, sampling and coverage. Every class here starts with t15 */
.t15map{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;min-width:0}
.t15tile{display:flex;flex-direction:column;gap:4px;padding:12px 14px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main);min-width:0;font-size:12px;color:var(--t2)}
.t15tile b.n{font-size:20px;font-weight:500;color:var(--t1);font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.t15tile b.a{font-size:13px;font-weight:500;color:var(--t1)}
.t15tile small{color:var(--t3);font-size:11.5px;line-height:1.45}
.t15tile .sp3{display:flex;flex-direction:column;gap:2px;margin-top:4px;padding-top:6px;border-top:1px solid var(--line)}
.t15tile .sp3 span{display:flex;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums}
.t15tile .sp3 span i{font-style:normal;color:var(--t3)}
.t15hold{display:flex;gap:6px;align-items:center;color:var(--t3);font-size:11.5px;line-height:1.4}
.t15tag{display:inline-flex;align-items:center;gap:4px;padding:1px 7px;border-radius:999px;box-shadow:inset 0 0 0 1px var(--line2);font-size:11px;color:var(--t2);white-space:nowrap}
.t15lim{margin-left:auto;color:var(--t2);white-space:nowrap}
.t15plan{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1fr);gap:0;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);overflow:hidden;font-size:12px;min-width:0}
.t15plan>div{padding:7px 10px;border-top:1px solid var(--line);color:var(--t2);font-variant-numeric:tabular-nums}
.t15plan>div.h{border-top:0;background:var(--raise);color:var(--t2);font-size:11.5px}
.t15plan>div:nth-child(-n+3){border-top:0}
.t15row{display:grid;grid-template-columns:20px minmax(0,1fr) auto;gap:10px;align-items:center;padding:8px 12px;border-top:1px solid var(--line);min-width:0}
.t15row:first-child{border-top:0}
.t15row.t15nc{grid-template-columns:minmax(0,1fr) auto}
.t15row .m{display:flex;flex-direction:column;gap:2px;min-width:0}
.t15row .m b{font-weight:500;color:var(--t1);font-size:12.5px}
.t15row .m small{color:var(--t3);font-size:11.5px}
.t15row svg{color:var(--t3)}
.t15list{display:flex;flex-direction:column;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main);overflow:hidden;min-width:0}
.apck .ic{color:var(--main)}
.t15list>.hd{display:flex;gap:8px;align-items:center;justify-content:space-between;padding:8px 12px;background:var(--raise);font-size:12px;color:var(--t2);min-width:0}
"""
CSS += PART15_CSS

G15 = "27. Review capacity and coverage"
SAMPLE15 = ("Sample: engines, areas, merges, lines, dates and counts are examples. The limit, the sampling plan and the date provenance began are Proposed: Engineering sets the real ones.")
ASOF15 = "Sat 7 Nov 2026, 17:00"
PROV15 = "Mon 12 Oct 2026"
LIM15 = 8

# ---- the coverage numbers (Sample). Each row: agent-written, reviewed, in your queue, not reviewed and not in a queue
AREAS15 = [("auth/", 9, 1420, 910, 310, 200), ("docs/", 9, 1060, 120, 0, 940), ("web/", 6, 1180, 350, 80, 750)]
ENGS15 = [(CC, 2300, 880, 1420), (CX, 1030, 400, 630), ("OpenCode · DeepSeek V4", 330, 100, 230)]
for _a in AREAS15:
    assert _a[2] == _a[3] + _a[4] + _a[5], _a
TOT15 = [sum(a[i] for a in AREAS15) for i in (1, 2, 3, 4, 5)]          # merges, lines, reviewed, queue, not sampled
assert TOT15 == [24, 3660, 1380, 390, 1890], TOT15
assert sum(e[1] for e in ENGS15) == 3660 and sum(e[2] for e in ENGS15) == 1380 and sum(e[3] for e in ENGS15) == 2280


def n15(v):
    return f"{v:,}"


def pc15(a, b):
    return f"{round(a * 100 / b)}%"


def crumb15(last, parts=("Dashboard",)):
    return ccrumb(list(parts), last)


def cov_head(repo="orbyn-engineering", sample=True):
    seg = '<span class="cwseg"><span class="on">Since provenance began</span></span>'
    smp = '<span class="rtag lo">Sample data</span>' if sample else ""
    return (f'<div class="t10hd"><b>Review coverage</b>{smp}<span class="rtag lo">This device only</span>'
            f'<span class="t10sp"><span class="t10sel">{ic("folder")}{repo}{ic("down")}</span>{seg}</span></div>')


def lim_tool(waiting, high, limit=LIM15, rev=0, note="Ranked by risk, then by the time you have left"):
    t = (rq_tool.replace("To review 7", f"To review {waiting}").replace("High 1", f"High {high}").replace("Reverted 1", f"Reverted {rev}")
         .replace("Ranked by risk, then by the time you have left", note))
    return t.replace('<span style="margin-left:auto">', f'<span class="t15tag" style="margin-left:auto">Limit {limit}</span><span style="margin-left:12px">', 1) if limit else t


PF15A = [(ic("ok"), "Checks 5 of 5"), (ic("eye"), "Reviewed by 3 lanes · 2 vendors"), (ic("bug"), "0 open findings"), (ic("info"), "Not verified: 2"), (ic("clock"), "41 min")]
PF15B = [(ic("ok"), "Checks 4 of 4"), (ic("eye"), "Reviewed by 2 lanes · 2 vendors"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 3"), (ic("clock"), "33 min")]
PF15C = [(ic("ok"), "Checks 3 of 3"), (ic("eye"), "Reviewed by 2 lanes · 2 vendors"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 4"), (ic("clock"), "22 min")]
PF15D = [(ic("ok"), "Checks 4 of 4"), (ic("eye"), "Reviewed by 2 lanes · 1 vendor"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 1"), (ic("clock"), "14 min")]
PF15E = [(ic("ok"), "Checks 2 of 2"), (ic("eye"), "Reviewed by 2 lanes · 2 vendors"), (ic("bug"), "0 findings"), (ic("info"), "Not verified: 2"), (ic("clock"), "18 min")]

R15_HIGH1 = rrow("High", "Rotate the signing key", "Merged by Crew at 15:02 · Claude Code · Opus 5.5 · crew/keys-rotate · keys/rotate.ts, auth/login.ts", PF15A,
                 "Review within 4 h · by 19:02 · 2 h left. High risk stays at the top, with an overdue alert.", A3, "top")
R15_HIGH2 = rrow("High", "Revoke the old API tokens", "Merged by Crew at 15:20 · Codex · GPT-5.5 · crew/tokens-revoke · auth/tokens.ts", PF15D,
                 "Review within 4 h · by 19:20 · 2 h left", A3, "top")
R15_MED1 = rrow("Medium", "Use next in the auth redirect", "Merged by Crew at 14:32 · Claude Code · Sonnet 5.5 · crew/redirect-impl · auth/redirect.ts", PF15C, "Review by Sun 8 Nov, 14:32 · 21 h left", A3)
R15_MED2 = rrow("Medium", "Add a rate limit to the login route", "Merged by Crew at 14:50 · Codex · GPT-5.5 · crew/login-limit · auth/login.ts", PF15D, "Review by Sun 8 Nov, 14:50 · 21 h left", A3)
R15_MED3 = rrow("Medium", "Retry the feed sync on a timeout", "Merged by Crew at 16:05 · Claude Code · Sonnet 5.5 · crew/feed-retry · web/feed.ts", PF15E, "Review by Sun 8 Nov, 16:05 · 23 h left", A3)
MORE15 = ('<div class="apq"><div class="rt">' + rk("Medium") + '</div><div class="tt"><b>4 more Medium changes</b><div class="m">Merged by Crew between 09:40 and 13:55 · auth/, web/</div>'
          '</div><div class="ac">' + btn("Show all 9", "ghost") + '</div><div class="rb">Review by Sun 8 Nov · between 09:40 and 13:55</div></div>')


MORE15_2 = ('<div class="apq"><div class="rt">' + rk("Medium") + '</div><div class="tt"><b>2 more Medium changes</b><div class="m">Merged by Crew between 09:40 and 11:20 · auth/, web/</div>'
            '</div><div class="ac">' + btn("Show all 6", "ghost") + '</div><div class="rb">Review by Sun 8 Nov · between 09:40 and 11:20</div></div>')


def q_pad(inner):
    return f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{inner}</div>'


def bn15(icon, html, acts="", kind="", flush=False):
    return f'<div class="cwbn {kind}"{"" if flush else " style=margin:0"}>' + ic(icon) + f'<span>{html}</span>' + (f'<span class="acts">{acts}</span>' if acts else "") + '</div>'


# ---------------------------------------------------------------- 1. settings: the limit, what it does, sampling and coverage
SAMPLE_PLAN = ('<div class="t15plan"><div class="h">Changes in the batch</div><div class="h">Sampled for review</div><div class="h">Not sampled</div>'
               '<div>1 to 4</div><div>1</div><div>0 to 3</div><div>5 to 8</div><div>2</div><div>3 to 6</div><div>9 to 12</div><div>3</div><div>6 to 9</div><div>13 to 16</div><div>4</div><div>9 to 12</div></div>')
SET15 = (srow("How many changes you can review", "Crew counts the High and Medium changes that merged and are waiting for you. Low-risk changes are batched, have no deadline and don’t count. Set the number you are comfortable having waiting.", "8 changes · Proposed", ro=False)
         + srow("When the queue passes it", "Crew doesn’t begin new Low-priority tasks it started itself: background crews, cleanups and checks from escapes. Tasks you start, High-priority work and everything already running carry on. Paused starts begin by themselves when the queue is back at the limit or under it.", "Pause new Low-priority starts")
         + srow("Low-risk changes", "Review every low-risk batch (the default), or review a sample. A sample is sized to the batch (see the plan below). The changes not sampled are listed in the digest, and you can add any of them to your queue.", "Review a sample · Proposed", ro=False)
         + srow("Review coverage", "When Crew merges it records which lines an agent wrote as a git note on the merge commit, in a form tools that use Agent Trace can read. The map counts the lines no person has reviewed.", "Recorded at merge"))
SET15_BODY = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Review capacity{preview()}</h3>'
              '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Agents can merge faster than a person can read. Say how many changes you can review, and Crew slows the work it starts on its own before the queue gets ahead of you. '
              'It never stops a merge, and nothing here changes what you can review.</p>'
              f'<div class="cwdlgx">{SET15}</div>'
              '<div class="fbx"><h6>The sampling plan</h6><p>One in four, rounded up, of the low-risk merges in a batch. Which ones is decided after they merge and is not given to the worker.</p>' + SAMPLE_PLAN + '</div>'
              '<div class="fbx"><h6>What the limit does and doesn’t do</h6><div class="fkv"><span>Does</span><b>Pauses new Low-priority starts while the queue is over the limit, and says so on the Crew page</b>'
              '<span>Doesn’t</span><b>Stop running work, stop a merge, or pause a task you started or any High-priority task</b></div></div>'
              f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>' + RUNAS_UI)
add_in(G15, "capacity-settings", "Settings › Crew › Review capacity",
       "Where a person says how many changes they can review (8 here, Proposed), what Crew does when the queue passes it (pauses new Low-priority starts, and nothing else), whether low-risk batches are reviewed in full or sampled (1 in 4, rounded up, with the plan as a table), "
       "and that coverage is recorded at merge. It says what the limit does and doesn’t do: it never stops a merge, a running task, a task the person started or High-priority work. " + SAMPLE15,
       stage(settings_win(SET15_BODY, 985)))

# ---- not set
SET15U = (srow("How many changes you can review", "Not set. Until you set it, Crew never pauses a start because of your review queue. Crew counts the High and Medium changes that merged and are waiting for you; Low-risk changes don’t count.", "Not set", ro=False)
          + srow("When the queue passes it", "Crew doesn’t begin new Low-priority tasks it started itself. Tasks you start, High-priority work and everything already running carry on.", "Needs a limit")
          + srow("Low-risk changes", "Review every low-risk batch, or review a sample sized to the batch. The changes not sampled are listed in the digest.", "Review every batch · default", ro=False)
          + srow("Review coverage", "When Crew merges it records which lines an agent wrote as a git note on the merge commit. The map counts the lines no person has reviewed.", "Recorded at merge"))
SET15U_BODY = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Review capacity{preview()}</h3>'
               '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Agents can merge faster than a person can read. Say how many changes you can review, and Crew slows the work it starts on its own before the queue gets ahead of you.</p>'
               + bn15("info", "<b>No limit is set.</b> 3 High and Medium changes are waiting for your review now. Crew keeps starting work whatever the queue holds.", '<span class="btn">Set a limit</span>')
               + f'<div class="cwdlgx">{SET15U}</div>'
               f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>' + RUNAS_UI)
add_in(G15, "capacity-settings-unset", "Settings › Crew › Review capacity: no limit set",
       "Until the person sets a limit, Crew never pauses a start because of the review queue, and the page says so with how many changes are waiting now (3). Low-risk batches are reviewed in full by default. "
       "The page is reached from Settings › Crew, and from the Limit label in the Review queue. " + SAMPLE15,
       stage(settings_win(SET15U_BODY, 690)))

# ---------------------------------------------------------------- 2. the Review queue over the limit
OVER15 = bn15("info", "<b>New low-priority starts are paused: your review queue is over its limit.</b> 9 changes are waiting for your review and your limit is 8. Running work carries on, and tasks you start and High-priority work are not paused.",
              '<span class="ghost">Change the limit</span><span class="btn">Open the oldest</span>', flush=True)
add_in(G15, "capacity-over", "Review queue over its limit: starts paused",
       "When the High and Medium changes waiting for you pass the limit (9 against 8), the Review queue says so in one banner: new Low-priority starts are paused, what carries on (running work, tasks the person starts, High-priority work), and what to do (open the oldest, or change the limit). "
       "The count and the limit sit in the tool row. It is neutral: Crew is holding, nothing failed, and no merge is blocked. Review one change and the queue is back at the limit. " + SAMPLE15,
       stage(cwin(sub_nav("Review queue").replace("Review queue · 7", "Review queue · 9") + OVER15 + lim_tool(9, 2, note="Ranked by risk, then by time left")
                  + q_pad(R15_HIGH1 + R15_HIGH2 + R15_MED1 + R15_MED2 + R15_MED3 + MORE15), tab="Review", inbox=4, style="height:960px").replace("Review · 7", "Review · 9")))

# ---------------------------------------------------------------- 3. back under the limit
RESUMED15 = bn15("info", "<b>New low-priority starts have resumed.</b> 6 changes are waiting for your review, under your limit of 8. 2 paused tasks began at 16:48.", '<span class="ghost">Open the Board</span>', flush=True)
add_in(G15, "capacity-resumed", "Review queue back under its limit: starts resumed",
       "When the count is back at the limit or under it, the banner says the paused starts have resumed, how many began and when, and where to see them. Nothing needs the person: it is neutral and goes away when the person dismisses it or at the next pause. " + SAMPLE15,
       stage(cwin(sub_nav("Review queue").replace("Review queue · 7", "Review queue · 6") + RESUMED15 + lim_tool(6, 2, note="Ranked by risk, then by time left")
                  + q_pad(R15_HIGH1 + R15_HIGH2 + R15_MED1 + R15_MED2 + MORE15_2), tab="Review", inbox=4, style="height:850px").replace("Review · 7", "Review · 6")))

# ---------------------------------------------------------------- 4. the Taskboard with paused cards
PZ15 = ic("clock") + "Paused since 16:52 · review queue over its limit"


def paused_card(kind, title, why):
    return card(kind, title, "Not routed yet", why, None, "", lease="",
                extra=f'<div class="ln">{PZ15}</div>', acts='<div class="ca"><span class="ghost">Start it now</span><span class="ghost">Open</span></div>')


P15A = paused_card("research", "Map every use of returnTo in the app", "Low priority · cleanup")
P15B = paused_card("test", "Check from the escape: //evil.com", "Low priority")
board15 = (col("Queued", "queued", [c_q, P15A, P15B]) + col("Routed", "routed", [c_r]) + col("Running", "running", [c_run1, c_run2]) + col("Verifying", "verifying", [c_ver])
           + col("Needs you", "needs", [c_need], amber=True) + rail("Passed", 3, "ok") + rail("Stopped · Cancelled", 2, ""))
add_in(G15, "capacity-paused-board", "Taskboard: two Low-priority starts paused",
       "On the Taskboard a start that is being held stays in Queued with a neutral line, “Paused: your review queue is over its limit”, and says what started it (a cleanup, a check from an escape). The task started by the person, the running tasks and the Needs you card are untouched. "
       "The banner above the board is the same one as in the Review queue. Start it now is the person’s call and is logged. " + SAMPLE15,
       stage(window(page("Board", f'<div class="cwboard">{board15}</div>', inbox=4, banner=bn15("info", "<b>New low-priority starts are paused: your review queue is over its limit.</b> 9 changes are waiting; your limit is 8.", '<span class="ghost">Open the Review queue</span>', flush=True)),
                    crew_n="4", style="height:800px").replace("Review · 7", "Review · 9")))

dlg15 = ('<div class="cwdlg" style="width:600px"><h4>Paused: your review queue is over its limit</h4>'
         '<p>“Map every use of returnTo in the app” is a Low-priority task that Crew started itself, as a cleanup. New Low-priority starts wait while more changes are waiting for your review than your limit.</p>'
         '<div class="fbx"><div class="fkv"><span>Waiting for you</span><b>9 changes (2 High, 7 Medium) · your limit is 8</b><span>It starts when</span><b>The queue is at 8 or fewer: 1 change to review</b>'
         '<span>Paused since</span><b>16:52 · it was queued at 16:41</b><span>Still running</span><b>3 tasks, none affected</b></div></div>'
         '<p style="font-size:12px">Starting it now is your decision and is recorded in the ledger. It doesn’t change your limit, and the queue stays over it until you review.</p>'
         '<div class="ra"><span class="ghost">Cancel the task</span><span class="ghost">Start it now</span><span class="btn">Open the Review queue</span></div></div>')
add_in(G15, "capacity-paused-card", "A paused start: what is holding it and what releases it",
       "Opening a paused card says what it is, why it is held, what releases it (1 change to review, so the queue is at 8) and what the person can do: review, start it now (recorded in the ledger, and the limit is unchanged), or cancel it. It is a plain dialog, neutral, not a failure. " + SAMPLE15,
       stage(window(page("Board", f'<div class="cwboard">{board15}</div>' + modal(dlg15), inbox=4), crew_n="4", style="height:800px").replace("Review · 7", "Review · 9")))

# ---------------------------------------------------------------- 5. sampling a low-risk batch
SMP = chip("Sampled for review")
NSMP = '<span class="t15hold">' + ic("info") + 'Not sampled · listed in the digest</span>'


def srow15(title, meta, mark, tick):
    return (f'<div class="t15row"><span class="apck{"" if tick else " off"}">{ic("check2") if tick else ""}</span><div class="m"><b>{title}</b><small>{meta}</small></div><span>{mark}</span></div>')


SAMPLED15 = "".join([srow15("Fix a typo in the redirect error", "docs/errors.md · merged 13:48 · Checks 2 of 2", SMP, True),
                     srow15("Add a test for returnTo removal", "tests/auth/session.test.ts · merged 12:30 · Checks 4 of 4", SMP, True),
                     srow15("Update the Planner API example", "docs/api.md · merged 11:05 · Checks 2 of 2", SMP, True)])
UNSAMPLED15 = "".join([srow15("Update the login docs", "docs/login.md · merged 14:12 · Checks 2 of 2", NSMP, False),
                       srow15("Rename a test helper", "tests/helpers.ts · merged 10:22 · Checks 3 of 3", NSMP, False),
                       srow15("Fix a broken link in the README", "README.md · merged 09:12 · Checks 1 of 1", NSMP, False),
                       srow15("Update the docs index", "docs/index.md · merged Fri 6 Nov, 17:40 · Checks 2 of 2", NSMP, False),
                       srow15("Fix a typo in the feed docs", "docs/feed.md · merged Fri 6 Nov, 16:55 · Checks 2 of 2", NSMP, False),
                       srow15("Add a snapshot test for the feed", "tests/feed.test.ts · merged Fri 6 Nov, 15:20 · Checks 3 of 3", NSMP, False)])
add_in(G15, "capacity-sampling", "Batch review with sampling: 3 of 12 sampled",
       "With sampling on, a batch of 12 low-risk changes is sampled by the plan: 1 in 4, rounded up, so 3. The 3 are marked “Sampled for review” and are ticked for the person; the other 9 are marked “Not sampled · listed in the digest” and are not ticked. "
       "The person can review all 12 instead, or open any change. Every one passed all its checks, and a batch never contains a Medium or High change. " + SAMPLE15,
       stage(cwin(ccrumb(["Review queue"], "Batch review · 12 low-risk changes")
                  + bn15("info", "<b>Sampling is on for this repo: 3 of these 12 changes are sampled for your review.</b> The plan is 1 in 4, rounded up. The other 9 are listed in the digest, and you can review any of them.",
                         '<span class="ghost">Review all 12 instead</span><span class="btn">Looks good for the 3</span>', flush=True)
                  + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px"><div class="t15list"><div class="hd"><b>Sampled for review</b><span>3 changes · all checks passed</span></div>' + SAMPLED15 + '</div>'
                  + '<div class="t15list"><div class="hd"><b>Not sampled</b><span>9 changes · 6 shown · all checks passed</span></div>' + UNSAMPLED15 + '</div></div>', tab="Review", style="height:880px")))

# ---------------------------------------------------------------- 6. the digest lists what was not sampled
dg15 = ('<div style="padding:16px 20px;display:flex;flex-direction:column;gap:14px"><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px">'
        + dg_card("9", "Merged", "1 High · 5 Medium · 3 Low · 3 h 40 min of agent time", [("High", "Rotate the signing key", "15:02"), ("Medium", "Use next in the auth redirect", "14:32"), ("Low", "Update the login docs", "14:12")])
        + dg_card("4", "Waiting for your review", "0 overdue · the oldest is due Sat 7 Nov, 19:02 · limit 8", [("High", "Rotate the signing key", "top"), ("Medium", "Use next in the auth redirect", "22 h"), ("Low", "Fix a typo in the redirect error", "sampled")])
        + dg_card("2", "Not sampled", "Low-risk changes you didn’t have to review · all checks passed", [("Low", "Update the login docs", "14:12"), ("Low", "Rename a test helper", "10:22")]) + '</div>'
        + '<div class="fbx"><h6>Also today</h6><p>1 merge was reverted (Rename the legacy returnTo helper, 15:34). Sampling is on: 1 of 3 low-risk changes was sampled for you. The 2 not sampled are listed here, and you can add any of them to your Review queue. Main broke once and was healthy again after 23 minutes.</p></div></div>')
add_in(G15, "capacity-digest", "Daily digest: the low-risk changes that were not sampled",
       "With sampling on, the digest gets a third card, “Not sampled”, listing the low-risk changes that merged without being sampled for review (2 today, each with its time), so nothing is silent. Each line opens the change, where the person can add it to the Review queue. "
       "“Waiting for your review” shows the limit (4 against 8). " + SAMPLE15,
       stage(cwin(sub_nav("Digest").replace("Review queue · 7", "Review queue · 4") + ccrumb(["Digest"], "Sat 7 Nov 2026") + dg15, tab="Review", style="height:620px").replace("Review · 7", "Review · 4")))

# ---------------------------------------------------------------- 7. review coverage
def cov_tiles(areas, cols=None):
    out = ""
    for a, m, lines, r, q, ns in areas:
        out += (f'<div class="t15tile"><b class="a">{a}</b><b class="n">{n15(q + ns)} of {n15(lines)}</b><small>lines no person has reviewed · {pc15(q + ns, lines)}</small>'
                f'<div class="sp3"><span><i>Reviewed</i>{n15(r)}</span><span><i>In your queue</i>{n15(q)}</span><span><i>Not in a queue</i>{n15(ns)}</span></div><small>{m} merges</small></div>')
    st = f' style="grid-template-columns:{cols}"' if cols else ""
    return f'<div class="t15map"{st}>{out}</div>'


COV_AREA = tmeta([(f"<b>{a}</b><small>{m} merges</small>", f"<b>{n15(l)}</b>", f"<b>{n15(r)}</b>", f"<b>{n15(q)}</b>", f"<b>{n15(n)}</b>", f"<b>{n15(q + n)}</b><small>{pc15(q + n, l)}</small>") for a, m, l, r, q, n in AREAS15]
                 + [(f"<b>All areas</b><small>{TOT15[0]} merges</small>", f"<b>{n15(TOT15[1])}</b>", f"<b>{n15(TOT15[2])}</b>", f"<b>{n15(TOT15[3])}</b>", f"<b>{n15(TOT15[4])}</b>", f"<b>{n15(TOT15[3] + TOT15[4])}</b><small>{pc15(TOT15[3] + TOT15[4], TOT15[1])}</small>")],
                 ["Area", "Agent-written lines", "Reviewed", "In your queue", "Not in a queue", "No person has read"], "minmax(0,1.1fr) minmax(0,1.2fr) minmax(0,.9fr) minmax(0,.9fr) minmax(0,1fr) minmax(0,1.1fr)")
COV_ENG = tmeta([(f"<b>{e}</b>", f"<b>{n15(l)}</b>", f"<b>{n15(r)}</b>", f"<b>{n15(u)}</b><small>{pc15(u, l)}</small>") for e, l, r, u in ENGS15],
                ["Engine", "Agent-written lines", "Reviewed", "No person has read"], "minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) minmax(0,1.1fr)")
COV_NOTE = ('<div class="fbx"><h6>How to read this</h6><div class="fkv"><span>Agent-written</span><b>Lines on main today whose last change was merged by an agent, from the note Crew records at merge</b>'
            '<span>Reviewed</span><b>You pressed Looks good, commented or changed the line, on the change that wrote it</b>'
            '<span>In your queue</span><b>The change that wrote it is waiting for your review</b>'
            '<span>Not in a queue</span><b>A low-risk change that wasn’t sampled, or one that merged before you turned sampling on</b>'
            '<span>Shares</span><b>Exact counts of lines, so they show for every area. They cover only merges since ' + PROV15 + ': 14 earlier merges are Not measured</b></div></div>')
add_in(G15, "capacity-coverage", "Review coverage: which areas hold agent-written code no person has read",
       "Like test coverage, but for understanding. For every area, how many lines on main an agent wrote, how many a person reviewed, how many wait in the person’s queue and how many are in no queue (3,660 lines from 24 merges; 2,280 not read, 62%). A second table does the same by engine. "
       "It counts lines from the note Crew records at merge, so merges from before provenance began (" + PROV15 + ") are Not measured and the page says how many. Reached from the Dashboard. Neutral throughout: this is information, not a failure. " + SAMPLE15,
       stage(cwin(crumb15("Review coverage") + '<div class="t14pg">' + cov_head() + f'<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of {ASOF15} · 3,660 agent-written lines from 24 merges since {PROV15}</span>'
                      + cov_tiles(AREAS15) + '<h5 class="t10h5">By area<span class="t10r">Open an area for its files</span></h5>' + COV_AREA
                      + '<h5 class="t10h5">By engine</h5>' + COV_ENG + COV_NOTE + '</div>', tab="Review", style="height:1140px")))

# ---------------------------------------------------------------- 8. one area, file by file
FILES15 = [("auth/redirect.ts", 210, 120, 90, 0, "Use next in the auth redirect · Claude Code · Sonnet 5.5"),
           ("auth/login.ts", 360, 180, 140, 40, "Add a rate limit to the login route · Codex · GPT-5.5"),
           ("auth/session.ts", 320, 250, 0, 70, "Move session helpers · Codex · GPT-5.5"),
           ("auth/oauth.ts", 290, 230, 0, 60, "Handle the OAuth state mismatch · Claude Code · Sonnet 5.5"),
           ("auth/tokens.ts", 240, 130, 80, 30, "Revoke the old API tokens · Codex · GPT-5.5")]
assert [sum(f[i] for f in FILES15) for i in (1, 2, 3, 4)] == [1420, 910, 310, 200]
COV_FILES = tmeta([(f"<b>{f}</b><small>{w}</small>", f"<b>{n15(l)}</b>", f"<b>{n15(r)}</b>", f"<b>{n15(q)}</b>", f"<b>{n15(n)}</b>") for f, l, r, q, n, w in FILES15]
                  + [("<b>auth/</b><small>9 merges since " + PROV15 + "</small>", "<b>1,420</b>", "<b>910</b>", "<b>310</b>", "<b>200</b>")],
                  ["File", "Agent-written lines", "Reviewed", "In your queue", "Not in a queue"], "minmax(0,1.9fr) minmax(0,1fr) minmax(0,.8fr) minmax(0,.9fr) minmax(0,1fr)")
add_in(G15, "capacity-coverage-area", "Review coverage: one area, file by file",
       "Opening an area lists its files with the same four counts and the change that last wrote each file, so the person can see where the unread lines are (auth/login.ts: 40 lines in no queue). The 200 lines in no queue can be added to the Review queue in one action. "
       "The totals match the area row on the map. " + SAMPLE15,
       stage(cwin(crumb15("auth/", ("Dashboard", "Review coverage")) + '<div class="t14pg">' + f'<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of {ASOF15} · orbyn-engineering · 1,420 agent-written lines from 9 merges</span>'
                      + '<div style="display:flex;gap:8px;flex-wrap:wrap">' + btn("Add the 200 lines in no queue to my Review queue") + btn("Open the auth/ changes", "ghost") + '</div>'
                      + COV_FILES + '<div class="fbx"><h6>Adding to your queue</h6><p>The 200 lines are from low-risk changes that weren’t sampled. Adding them puts those changes in your Review queue like any other; it doesn’t change your limit, and it counts toward it only if the change is High or Medium.</p></div></div>'.replace("crumb15", ""), tab="Review", style="height:760px")))

# ---------------------------------------------------------------- 9. merges that are Not measured
add_in(G15, "capacity-coverage-gaps", "Review coverage: the merges that are Not measured",
       "The 14 merges with no record are listed, so a gap is never hidden: 12 are older than the provenance note (before " + PROV15 + ") and 2 had a note that Crew couldn’t write. For those 2 the page says why and offers Try again. "
       "Their lines are Not measured: they are not counted as reviewed or as unread. " + SAMPLE15,
       stage(cwin(crumb15("Not measured", ("Dashboard", "Review coverage")) + '<div class="t14pg">' + bn15("info", "<b>14 of 38 merges aren’t in the map.</b> 12 are from before " + PROV15 + " and 2 had no note written. Their lines are Not measured, not counted as read or unread.", '<span class="btn">Try the 2 again</span>')
                      + '<div class="t15list"><div class="hd"><b>Merges with no provenance note</b><span>2 merges</span></div>'
                      + '<div class="t15row t15nc"><div class="m"><b>Add a retry to the calendar feed</b><small>Merged Sat 31 Oct, 10:20 · Codex · GPT-5.5 · web/</small></div><span class="t15tag">The notes ref couldn’t be updated</span></div>'
                      + '<div class="t15row t15nc"><div class="m"><b>Update the login docs for returnTo</b><small>Merged Wed 4 Nov, 16:10 · Claude Code · Sonnet 5.5 · docs/</small></div><span class="t15tag">The notes ref couldn’t be updated</span></div></div>'
                      + '<div class="t15list"><div class="hd"><b>Before provenance began</b><span>12 merges · before ' + PROV15 + '</span></div>'
                      + '<div class="t15row t15nc"><div class="m"><b>Not measured</b><small>Crew started recording which lines an agent wrote on ' + PROV15 + '. Earlier merges have no record, and Crew doesn’t guess.</small></div><span class="t15tag">Not measured</span></div></div></div>', tab="Review", style="height:560px")))

# ---------------------------------------------------------------- 10. empty, low data, error
add_in(G15, "capacity-coverage-empty", "Review coverage: no agent-written lines recorded yet",
       "A repo whose merges have no note yet says so in one line, with what will appear and when Crew starts recording. It doesn’t draw zeros as a result. " + SAMPLE15,
       stage(cwin(crumb15("Review coverage") + '<div class="t14pg">' + cov_head("orbyn-docs") + f'<div class="cwstate" style="margin:48px auto 0"><b>No agent-written lines are recorded yet</b><p>Crew records which lines an agent wrote when it merges. Nothing has merged in orbyn-docs since recording began, so there is nothing to count. The map appears once a merge is recorded.</p><span class="ghost" style="height:28px">Open the Review queue</span></div></div>', tab="Review", style="height:560px")))

LOW15 = [("web/", 3, 410, 150, 60, 200)]
add_in(G15, "capacity-coverage-low", "Review coverage: a repo with a few merges",
       "A new repo has a small slice of history, so the map says what it rests on (3 merges, 410 lines since Wed 4 Nov) and that 14 earlier merges are Not measured. The counts are exact, so they are shown; the page doesn’t describe the repo as covered or uncovered from a slice this small. " + SAMPLE15,
       stage(cwin(crumb15("Review coverage") + '<div class="t14pg">' + cov_head("orbyn-planner") + bn15("info", "<b>This map rests on 3 merges.</b> Crew started recording on Wed 4 Nov, so 14 earlier merges are Not measured. The counts below are exact for those 3.")
                      + cov_tiles(LOW15, "1fr") + '</div>', tab="Review", style="height:520px")))

add_in(G15, "capacity-coverage-error", "Review coverage: couldn’t read the provenance notes",
       "If the notes can’t be read on this device the page says so in plain words, that nothing was changed, and offers Try again. The tiles stay empty rather than showing old counts. Red is only for the failure. " + SAMPLE15,
       stage(cwin(crumb15("Review coverage") + '<div class="t14pg">' + cov_head() + bn15("alert", "Couldn’t read the provenance notes on this device. Nothing was changed, and no line was counted or removed.", '<span class="ghost">Copy the error</span><span class="btn">Try again</span>', "red")
                      + '<div class="t15map">' + "".join(f'<div class="t15tile"><b class="a">{a}</b><b class="n">—</b><small>Not shown while the notes can’t be read</small></div>' for a in ("auth/", "docs/", "web/")) + '</div></div>', tab="Review", style="height:520px")))

# ---------------------------------------------------------------- 11. narrow: panel (320 px) and window (640 px)
def c15card(title, lines, chips=""):
    return f'<div class="t14card"><b>{title}</b>{f"<div class=t14r>{chips}</div>" if chips else ""}' + "".join(f"<small>{x}</small>" for x in lines) + '</div>'


NAR_Q = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="cwseg" style="width:max-content"><span class="on">Review</span><span>Merge queue</span><span>Digest</span></div>'
         + c15card("New low-priority starts are paused", ["Your review queue is over its limit: 9 changes are waiting, your limit is 8. Running work, tasks you start and High-priority work carry on."], chip("Paused", "dim"))
         + "".join(f'<div class="fbx" style="gap:6px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">{rk(t)}<span style="color:var(--t3);font-size:11.5px">{rb}</span></div><b style="font-weight:500;color:var(--t1)">{ti}</b><span style="color:var(--t3);font-size:11.5px">{pf}</span></div>'
                   for t, ti, rb, pf in [("High", "Rotate the signing key", "2 h left", "Checks 5 of 5 · Not verified: 2"), ("High", "Revoke the old API tokens", "2 h left", "Checks 4 of 4 · Not verified: 1")])
         + '<span style="color:var(--t3);font-size:11.5px">7 more Medium changes. Open in Crew shows the whole queue.</span></div>')
add_in(G15, "capacity-narrow-panel", "Review capacity in a 320 px panel",
       "In the side panel the pause is a card at the top (9 waiting, limit 8, what carries on), then the High changes as cards. The Medium changes and the limit settings are behind Open in Crew. Nothing scrolls sideways. " + SAMPLE15,
       stage(thread_win(panel_crew(NAR_Q, width=320, active="Review"))))

add_in(G15, "capacity-narrow-window", "Review capacity in a narrow window (640 px)",
       "Below 640 px the sidebar is behind the toggle and the Review queue is one column: the banner, the count against the limit, then one card per change. " + SAMPLE15,
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 9</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'
                    + bn15("info", "<b>New low-priority starts are paused: your review queue is over its limit.</b> 9 changes are waiting; your limit is 8.")
                    + '<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t15tag">To review 9</span><span class="t15tag">Limit 8</span><span class="t15tag">High 2</span><span class="t15tag">Overdue 0</span></div>'
                    + c15card("Rotate the signing key", ["Merged by Crew at 15:02 · Claude Code · Opus 5.5", "Checks 5 of 5 · Not verified: 2", "Review within 4 h · 2 h left"], rk("High"))
                    + c15card("Revoke the old API tokens", ["Merged by Crew at 15:20 · Codex · GPT-5.5", "Checks 4 of 4 · Not verified: 1", "Review within 4 h · 2 h left"], rk("High"))
                    + c15card("Use next in the auth redirect", ["Merged by Crew at 14:32 · Claude Code · Sonnet 5.5", "Checks 3 of 3 · Not verified: 4", "Review by Sun 8 Nov, 14:32 · 21 h left"], rk("Medium"))
                    + '<span style="color:var(--t3);font-size:11.5px">6 more Medium changes follow in this list.</span>'
                    + '</div></div>', collapsed=True, crew_n="4", style="width:640px;height:780px")))

NAR_C = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
         '<div class="t10hd"><b style="font-size:13px">Review coverage</b><span class="rtag lo">Sample data</span></div>'
         + c15card("3,660 agent-written lines · 62% not read", [f"2,280 of 3,660 lines no person has read. From 24 merges since {PROV15}; 14 earlier merges are Not measured."])
         + "".join(c15card(a, [f"{n15(q + n)} of {n15(l)} not read · {pc15(q + n, l)}", f"Reviewed {n15(r)} · In your queue {n15(q)} · Not in a queue {n15(n)}", f"{m} merges"]) for a, m, l, r, q, n in AREAS15) + '</div>')
add_in(G15, "capacity-coverage-narrow-panel", "Review coverage in a 320 px panel",
       "In the side panel the map is a card with the total and its sample, then one card per area with the three counts and its merges. The engine table and the file view are behind Open in Crew. " + SAMPLE15,
       stage(thread_win(panel_crew(NAR_C, width=320, active="Review"))))

add_in(G15, "capacity-coverage-narrow-window", "Review coverage in a narrow window (640 px)",
       "Below 640 px the tiles are stacked as cards, each with its counts, and the sidebar is behind the toggle. " + SAMPLE15,
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0"><div class="t10hd"><b>Review coverage</b><span class="rtag lo">Sample data</span></div>'
                    f'<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t10sel">{ic("folder")}orbyn-engineering{ic("down")}</span></div>'
                    + c15card("3,660 agent-written lines · 62% not read", [f"2,280 lines no person has read. From 24 merges since {PROV15}; 14 earlier merges are Not measured."])
                    + "".join(c15card(a, [f"{n15(q + n)} of {n15(l)} not read · {pc15(q + n, l)}", f"Reviewed {n15(r)} · In your queue {n15(q)} · Not in a queue {n15(n)}", f"{m} merges"]) for a, m, l, r, q, n in AREAS15)
                    + '</div></div>', collapsed=True, crew_n="4", style="width:640px;height:700px")))

# ---------------------------------------------------------------- existing frames: minimal corrections
patch("settings-crew", lambda s: s.replace('<div class="setrow"><div><b>Daily digest</b>',
                                          '<div class="setrow"><div><b>Review capacity</b><small>How many High and Medium changes you can have waiting before Crew pauses new Low-priority starts, and whether low-risk batches are sampled. Open Review capacity.</small></div><span class="sv">Not set</span></div>'
                                          '<div class="setrow"><div><b>Daily digest</b>', 1).replace('height:1240px', 'height:1330px', 1) if 'Daily digest</b>' in s else s,
      lambda d: d + " A Review capacity row opens Settings › Crew › Review capacity (Not set by default).")
patch("review-batch", None, lambda d: d + " With sampling on, only the sampled changes are in the batch for review: see “Batch review with sampling”.")

# ---- the tick in a batch row was drawn as a checkbox glyph inside a checkbox: use the plain check (also fixes the unreadable tick on dark fills)
_TICK_OLD = '<span class="apck"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></span>'
_TICK_NEW = '<span class="apck"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg></span>'
TICK15 = []
for _k, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    if _TICK_OLD in _s:
        SECTIONS[_k] = (_g, _id, _t, _d, _s.replace(_TICK_OLD, _TICK_NEW))
        TICK15.append(_id)

for _k, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    if _id.startswith("capacity-") and "Sample:" not in _d:
        SECTIONS[_k] = (_g, _id, _t, _d + " " + SAMPLE15, _s)

"""Orbyn Crew part 14 (slice 4k, U2): the escape flywheel.

Executed by crew.py (exec in its namespace, after crew_part13.py) so it reuses settings_win(), stage(), cwin(), ccrumb(), window(), page(), abtn(), tmeta(), chip(), rk(), sp(), rrow(), rq_tool, rv_items,
sub_nav(), dash_win(), t10head(), t10body(), t10tile(), t10bars(), WEEKS, modal(), ic(), preview(), btn(), srow(), mk(), thread_win(), panel_crew(), rej(), add_in(), patch() and RUNAS_UI.
Idempotent: crew.py rewrites the page. Every class added here starts with t14.
Colour rules: ink for the interface, amber only for needs-you, red only for failed, blue only while work runs.
Copy: Preview where specified, no invented numbers (everything here is Sample), "Not measured" where nothing is measured, no "first" or "only" claims, no progress bars.
Every figure carries its window and its sample size. A rate shows from 10 merges (as on the dashboard). The router rule and the window are Proposed: Engineering sets the real ones.

What an escape is, as drawn here (the spec in plan.md is "every revert or bug that escapes becomes a permanent check, is classified (a test gap, or a tooling gap where no cheap test
could exist), and counts against the engine, model and area that produced it; the router and U1 use those counts"):
  an escape is a merge that got past review and checks and then was reverted, or turned out to have a bug and was not reverted.
  Crew classifies it (test gap or tooling gap), writes a check that fails on the bad commit and passes without it, and counts the escape against the engine, model and area.
The story is the one Autopilot by area already tells (4j): auth/ has two reverts (Rename the legacy returnTo helper, Sat 7 Nov, by Crew; Move session helpers, Tue 3 Nov, by you) and one escape that was not reverted
(Use next in the auth redirect, found Sat 7 Nov, 15:02). 38 merges in 60 days, so 3 escapes: 2 on Claude Code · Sonnet 5.5 (of 21), 1 on Codex · GPT-5.5 (of 12), 0 on OpenCode (of 5).
"""

PART14_CSS = """
/* Crew part 14 (Preview): the escape flywheel. Every class here starts with t14 */
.t14pg{display:flex;flex-direction:column;gap:12px;padding:12px 20px 18px;min-width:0;overflow:hidden}
.t14pg>*{flex:none}
.t14two{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:12px;align-items:start;min-width:0}
.t14col{display:flex;flex-direction:column;gap:10px;min-width:0}
.t14tl{display:flex;flex-direction:column;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main);overflow:hidden;font-size:12.5px;color:var(--t2);min-width:0}
.t14tl>div{display:grid;grid-template-columns:104px 16px minmax(0,1fr);gap:8px;padding:9px 12px;border-top:1px solid var(--line);align-items:start;min-width:0}
.t14tl>div:first-child{border-top:0}
.t14tl>div.h{background:var(--raise);color:var(--t2);font-size:11.5px;display:flex;gap:8px;align-items:center}
.t14tl b{font-weight:500;color:var(--t1)}
.t14tl small{display:block;color:var(--t3);font-size:11.5px;line-height:1.4;margin-top:2px}
.t14tl .t{color:var(--t3);font-size:11.5px;font-variant-numeric:tabular-nums;line-height:1.5}
.t14tl svg{margin-top:2px;color:var(--t3)}
.t14tl>div.am svg{color:var(--amber-text)}
.t14opt{display:flex;gap:8px;align-items:flex-start;padding:8px 10px;border-radius:9px;background:var(--raise);color:var(--t1);min-width:0;font-size:12.5px}
.t14opt.on{box-shadow:inset 0 0 0 1.5px var(--t3);background:var(--main)}
.t14opt small{display:block;color:var(--t3);font-size:11.5px;line-height:1.4;margin-top:1px}
.t14opt svg{margin-top:2px;color:var(--t3);flex:none}
.t14code{font-family:var(--mono);font-size:11.5px;line-height:1.5;color:var(--t1);background:var(--raise);border-radius:9px;padding:8px 10px;white-space:pre-wrap;min-width:0}
.t14card{display:flex;flex-direction:column;gap:6px;padding:10px 12px;border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);background:var(--main);font-size:12px;color:var(--t2);min-width:0}
.t14card b{font-weight:500;color:var(--t1)}
.t14r{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.t14card small{color:var(--t3);font-size:11.5px;line-height:1.4}
"""
CSS += PART14_CSS

G14 = "26. Escape flywheel"
SAMPLE14 = "Sample: engines, areas, merges, dates and counts are examples. The window and the router rule are Proposed: Engineering sets the real ones."

CC = "Claude Code · Sonnet 5.5"
CX = "Codex · GPT-5.5"
WIN14 = "last 60 days"
ASOF14 = "Sat 7 Nov 2026, 17:00"
LOGW = "minmax(0,.9fr) minmax(0,1.5fr) minmax(0,.7fr) minmax(0,1.5fr) minmax(0,1fr)"
LOGC = ["When", "What escaped", "Gap", "The check it created", "Counts against"]


def e_row(when, how, title, what, gap, check, where, status, eng, area):
    return (f'<b>{when}</b><small>{how}</small>', f'<b>{title}</b><small>{what}</small>', chip(gap),
            f'<b>{check}</b><small>{where}</small><span style="display:inline-flex;margin-top:4px">{status}</span>', f'<b>{eng}</b><small>{area}</small>')


E1 = e_row("Sat 7 Nov, 15:34", "Reverted by Crew · merged 12:10", "Rename the legacy returnTo helper", "Old returnTo links stopped redirecting", "Test gap",
           "Legacy returnTo links still redirect", "tests/auth/return-to.test.ts", chip("Added Sat 7 Nov, 16:22", "ok"), CC, "auth/")
E3 = e_row("Sat 7 Nov, 15:02", "Found by you · not reverted · merged 14:32", "Use next in the auth redirect", "The legacy login route lost its rate limit", "Tooling gap",
           "Every login route is in the rate-limit inventory", "A repo rule · runs in CI", sp("running", "Being written"), CC, "auth/")
E2 = e_row("Tue 3 Nov, 13:15", "Reverted by you · merged 09:40", "Move session helpers to auth/session.ts", "People were asked to sign in again after a session refresh", "Test gap",
           "An expired session refreshes without a new sign-in", "tests/auth/session.test.ts", chip("Added Tue 3 Nov, 17:05", "ok"), CX, "auth/")


def log_table(rows):
    return tmeta(rows, LOGC, LOGW)


def e_head(repo="orbyn-engineering", period=60, note=True, title="Escape log"):
    return t10head(repo, period, note).replace("<b>Dashboard</b>", f"<b>{title}</b>", 1)


DEFN = ('<div class="fbx"><h6>What counts as an escape</h6><div class="fkv"><span>An escape</span><b>A merge that reached main and was reverted, or turned out to have a bug and was not reverted</b>'
        '<span>Not an escape</span><b>A revert you chose for another reason, such as a change of direction: mark it Not an escape and it isn’t counted</b>'
        '<span>A rate</span><b>Shown from 10 merges, with the merges under it. Below that Crew shows the escapes themselves</b></div></div>')
GAPS = ('<div class="fbx"><h6>The two kinds of gap</h6><div class="fkv"><span>Test gap</span><b>A test could have caught it. Crew writes the test</b>'
        '<span>Tooling gap</span><b>No cheap test could catch it, so Crew adds a repo rule or a tool step instead and lists it here</b></div></div>')


def crumb14(last, parts=("Dashboard", "Escape log")):
    return ccrumb(list(parts), last)


def e_win(body, tab="Review", **kw):
    return cwin(body, tab=tab, **kw)


# ---------------------------------------------------------------- 1. the escape log
BARS14 = t10bars([(3, 0), (5, 0), (4, 1), (6, 0), (5, 0), (4, 0), (7, 2), (4, 0)])
TILES14 = (t10tile("Escapes", "8%", "of merges got past review and checks", f"3 of 38 merges · {WIN14} · 2 reverted, 1 found after the merge. Bars: merges per week, filled = escaped", BARS14)
           + t10tile("Why it got through", "2 test gaps", "and 1 tooling gap", f"3 escapes · {WIN14}")
           + t10tile("Checks from escapes", "2 added", "and 1 being written", f"3 escapes · {WIN14}")
           + t10tile("Counted against", "Per engine", "escapes of the engine’s merges", f"Merges per engine · {WIN14}",
                     '<div class="t10e"><span><i>Claude Code</i><b>2 of 21</b></span><span><i>Codex</i><b>1 of 12</b></span><span><i>OpenCode</i><b>0 of 5</b></span></div>'))
add_in(G14, "escape-log", "Escape log: what got past review, and the check each one created",
       "Every revert, and every bug found after a merge that wasn’t reverted, is one row: when, what escaped, whether it was a test gap or a tooling gap, the check it created with its state, and the engine, model and area it counts against. "
       "The tiles carry the sample under every figure (3 of 38 merges, last 60 days), and a rate shows from 10 merges. It is reached from the Dashboard and from a reverted item in the Review queue. " + SAMPLE14,
       stage(e_win(crumb14("Escape log", ("Dashboard",)) + '<div class="t14pg">' + e_head() + f'<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of {ASOF14}</span>'
                   + f'<div class="t10g">{TILES14}</div><h5 class="t10h5">The escapes<span class="t10r">3 in {WIN14}</span></h5>' + log_table([E1, E3, E2]) + DEFN + '</div>', style="height:940px")))

# ---------------------------------------------------------------- 2. a possible escape Crew noticed
cand = ('<div class="cwbn" style="margin:0">' + ic("info") + '<span><b>1 later fix may be an escape.</b> It isn’t counted unless you confirm it.</span><span class="acts"><span class="ghost">Open the fix</span></span></div>'
        '<div class="fbx"><div class="t14r"><b style="font-weight:500;color:var(--t1)">Add a keyboard shortcut to the web client</b>' + chip("Possible escape", "dim") + '</div>'
        '<p>Merged Sat 31 Oct, 10:20 · Codex · GPT-5.5 · web/shortcuts.ts · crew/web-shortcut</p>'
        '<div class="fkv"><span>Why this one</span><b>A later commit by you, “Fix the shortcut opening twice” (Mon 2 Nov, 11:40), changes the same lines and names this merge</b>'
        '<span>If you confirm</span><b>It joins the log, Crew classifies it, writes a check, and counts it against Codex · GPT-5.5 · web/</b>'
        '<span>If you don’t</span><b>Nothing is counted and this isn’t offered again for that commit</b></div>'
        '<div class="t14r" style="margin-top:6px"><span class="btn">Mark as an escape</span><span class="ghost">Not an escape</span></div></div>')
add_in(G14, "escape-possible", "Escape log: a later fix that may be an escape",
       "Crew can notice that a later commit fixes an earlier merge and offers it as a possible escape. It is not counted until the person confirms: the card says why Crew thinks so, what happens if you confirm, and what happens if you don’t. "
       "The three counted escapes stay below. This is a question, not a failure, so it is neutral and waits for you without blocking anything. " + SAMPLE14,
       stage(e_win(crumb14("Escape log", ("Dashboard",)) + '<div class="t14pg">' + e_head() + cand
                   + f'<h5 class="t10h5">Counted escapes<span class="t10r">3 in {WIN14} · 38 merges</span></h5>' + log_table([E1, E3, E2]) + '</div>', style="height:850px")))

# ---------------------------------------------------------------- 3. Create a check from a revert (test gap)
RV14 = rv_items.replace(btn("Open the revert") + btn("Comment", "ghost"), btn("Open the revert") + btn("Create a check", "ghost") + btn("Comment", "ghost"), 1)
CLS_TEST = ('<div class="t14opt on">' + ic("ok") + '<div><b>Test gap</b><small>A test can catch this: it is a plain input and output. Suggested by Crew</small></div></div>'
            '<div class="t14opt"><span style="width:14px;flex:none"></span><div><b>Tooling gap</b><small>No cheap test could catch it, so Crew adds a repo rule or a tool step</small></div></div>')
dlg1 = ('<div class="cwdlg" style="width:600px"><h4>Create a check from this revert</h4>'
        '<p>“Rename the legacy returnTo helper” was reverted at 15:34 after main broke at 15:11. Crew can write a check that fails on that merge and passes without it, so the same change can’t reach main again.</p>'
        '<div class="fbx"><div class="fkv"><span>What escaped</span><b>Old returnTo links stopped redirecting</b><span>Merge</span><b>8d41b7c · Sat 7 Nov, 12:10 · ' + CC + '</b><span>Counts against</span><b>' + CC + ' · auth/</b></div></div>'
        '<div class="fld2"><span style="color:var(--t3)">What kind of gap was it?</span>' + CLS_TEST + '</div>'
        '<div class="fbx"><h6>The check</h6><div class="fkv"><span>Name</span><b>Legacy returnTo links still redirect</b><span>Where</span><b>tests/auth/return-to.test.ts</b>'
        '<span>Proof before it is added</span><b>It must fail on 8d41b7c and pass on the revert. If it doesn’t, Crew doesn’t add it and asks you</b></div></div>'
        '<p style="font-size:12px">The check is a normal task: it goes through review and the merge queue like any change. Until it merges, nothing about your tests changes.</p>'
        '<div class="ra"><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Create the check</span></div></div>')
add_in(G14, "escape-create-check", "Create a check from a revert: a test gap",
       "On a reverted item in the Review queue, “Create a check” opens this. It says what escaped, which merge and which engine, model and area it counts against, and what kind of gap Crew thinks it was (a test gap, with the reason). The check is named with where it will live, "
       "and the proof it must give before it is added: it fails on the bad commit and passes without it. It is a normal task, reviewed and merged like any change. Not an escape removes the revert from the count, for a revert made for another reason. " + SAMPLE14,
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{RV14}</div>' + modal(dlg1), tab="Review", style="height:860px")))

# ---------------------------------------------------------------- 4. the same for an escape that is a tooling gap
CLS_TOOL = ('<div class="t14opt"><span style="width:14px;flex:none"></span><div><b>Test gap</b><small>A test can catch this: it is a plain input and output</small></div></div>'
            '<div class="t14opt on">' + ic("ok") + '<div><b>Tooling gap</b><small>No cheap test could catch it: a missing limit shows up under real traffic. Suggested by Crew</small></div></div>')
dlg2 = ('<div class="cwdlg" style="width:600px"><h4>Create a check from this escape</h4>'
        '<p>“Use next in the auth redirect” stayed on main after you found that the legacy login route lost its rate limit. Crew can add a rule that fails when a login route has no limit, so the same gap can’t reach main again.</p>'
        '<div class="fbx"><div class="fkv"><span>What escaped</span><b>The legacy login route lost its rate limit</b><span>Merge</span><b>c7f20b9 · Sat 7 Nov, 14:32 · ' + CC + '</b><span>Counts against</span><b>' + CC + ' · auth/</b></div></div>'
        '<div class="fld2"><span style="color:var(--t3)">What kind of gap was it?</span>' + CLS_TOOL + '</div>'
        '<div class="fbx"><h6>The check, as a repo rule</h6><div class="fkv"><span>Name</span><b>Every login route is in the rate-limit inventory</b><span>Where</span><b>A rule in CI, for changes that touch auth/</b>'
        '<span>Proof before it is added</span><b>It must fail on c7f20b9 (the route is missing) and pass after “Add a rate limit to the login route”</b></div></div>'
        '<p style="font-size:12px">Tooling gaps are listed in the escape log so you can see where a test can’t help. The rule is a normal task: reviewed and merged like any change.</p>'
        '<div class="ra"><span class="ghost">Cancel</span><span class="ghost">Not an escape…</span><span class="btn">Create the check</span></div></div>')
add_in(G14, "escape-create-check-tooling", "Create a check from an escape: a tooling gap",
       "When no cheap test could have caught it, Crew says so and proposes a repo rule or a tool step instead, with the proof it must give. Here a route lost its rate limit, which shows up under real traffic, so the check is a rule that every login route is in the rate-limit inventory. "
       "The person can change the class. Tooling gaps are kept in the log so they can be seen. " + SAMPLE14,
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{rd_items}</div>' + modal(dlg2), tab="Review", style="height:860px")))

# ---------------------------------------------------------------- 5. mark a merge as an escape (found, not reverted)
FOUND = ('<div class="t14opt on">' + ic("ok") + '<div><b>Found by me</b><small>You saw it in a review or on main</small></div></div>'
         '<div class="t14opt"><span style="width:14px;flex:none"></span><div><b>Found by a later check or a scan</b><small>A check, a watcher or a reviewer lane saw it after the merge</small></div></div>'
         '<div class="t14opt"><span style="width:14px;flex:none"></span><div><b>Reported by someone else</b><small>A user, a teammate or an incident</small></div></div>')
dlg3 = ('<div class="cwdlg" style="width:600px"><h4>Mark this merge as an escape</h4>'
        '<p>Use this when a merge reached main and turned out to have a bug, and you are not reverting it. A revert already counts. Crew counts it against the engine, model and area, and offers to create a check.</p>'
        '<div class="fbx"><div class="fkv"><span>Merge</span><b>Use next in the auth redirect · c7f20b9 · Sat 7 Nov, 14:32</b><span>Counts against</span><b>' + CC + ' · auth/</b></div></div>'
        '<div class="fld2"><span style="color:var(--t3)">What went wrong</span><span class="inp" style="font-family:var(--sans)">The legacy login route lost its rate limit.</span></div>'
        '<div class="fld2"><span style="color:var(--t3)">How it was found</span>' + FOUND + '</div>'
        '<div class="fld2"><span style="color:var(--t3)">The fix <span class="rtag lo">Optional</span></span><span class="inp" style="font-family:var(--sans)">Add a rate limit to the login route · merged 16:10</span></div>'
        '<p style="font-size:12px">It starts counting at once, and shows in the escape log, the dashboard and Autopilot by area. You can remove it later with Not an escape.</p>'
        '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Mark as an escape</span></div></div>')
add_in(G14, "escape-report", "Mark a merge as an escape",
       "Not every escape is a revert. From a Review item’s menu, “Mark as an escape” records a merge that has a bug and stays on main: what went wrong, how it was found (by you, by a later check, reported by someone else) and the fix, if there is one. "
       "It counts at once, and the dialog says where it will show. Crew then offers to create a check, as for a revert. " + SAMPLE14,
       stage(cwin(sub_nav("Review queue") + rq_tool + f'<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">{rd_items}</div>' + modal(dlg3), tab="Review", style="height:880px")))


# ---------------------------------------------------------------- 6. an escape in detail (a test gap, check added)
def tl(rows, cls=""):
    out = ""
    for t, icon, title, small, am in rows:
        out += f'<div class="{"am" if am else ""}"><span class="t">{t}</span>{ic(icon)}<span><b>{title}</b><small>{small}</small></span></div>'
    return f'<div class="t14tl {cls}"><div class="h"><b style="color:var(--t1)">Timeline</b><span style="color:var(--t3)">Same day unless a date is shown</span></div>{out}</div>'


TL1 = tl([("Sat 7 Nov, 12:10", "git", "Merged to main", f"Rename the legacy returnTo helper · {CC} · Medium risk · reviewed by 2 lanes, 2 vendors · 8d41b7c", False),
          ("15:11", "alert", "Main broke", "Watch on main saw the login tests fail on this commit.", False),
          ("15:34", "restore", "Reverted by Crew", "The revert passed its checks on the combined state. The cause was certain.", False),
          ("15:41", "tree", "Classified: test gap", "A plain input and output that a test could have caught. Crew chose this. You can change it.", False),
          ("16:05", "check2", "Check written and proven", "It fails on 8d41b7c and passes on the revert, which is required before it is added.", False),
          ("16:22", "ok", "Check merged", "Through the merge queue, like any change. It runs on every change that touches auth/.", False)])
RIGHT1 = ('<div class="t14col"><div class="fbx"><h6>The check</h6><div class="fkv"><span>Name</span><b>Legacy returnTo links still redirect</b><span>Where</span><b>tests/auth/return-to.test.ts</b>'
          '<span>It asserts</span><b>A login request that carries the old returnTo parameter redirects to that path</b><span>It runs</span><b>On every change that touches auth/</b></div></div>'
          '<div class="fbx"><h6>Counted against</h6><div class="fkv"><span>Engine and model</span><b>' + CC + '</b><span>Area</span><b>auth/</b>'
          f'<span>This engine, {WIN14}</span><b>2 escapes in 21 merges · 10%</b><span>In auth/, by this engine</span><b>2 escapes in 9 merges · too few for a rate</b></div></div>'
          '<div class="fbx"><h6>Where the count is used</h6><p>The Route card, as a tie-break between engines that suit a task equally, and Autopilot by area, where auth/ is on On after 2 reverts in 14 days.</p>'
          '<div class="t13row" style="margin-top:4px"><span class="ghost">Open Autopilot by area</span><span class="ghost">Open the revert</span></div></div></div>')
DET_HEAD = lambda title, chips: f'<div class="t10hd"><b>{title}</b>{chips}<span class="t10sp"><span class="ghost">Change the class…</span><span class="ghost">Not an escape…</span></span></div>'
add_in(G14, "escape-detail", "An escape in detail: a test gap with its check added",
       "One escape from merge to check: when it merged, when main broke, who reverted it, how Crew classified it (a test gap, with the reason), the check it wrote and proved (it fails on the bad commit, passes without it), and when the check merged. "
       "Beside it: the check, what it counts against with the sample (2 escapes in 21 merges for this engine, 2 in 9 in auth/, too few for a rate), and where the count is used. The class can be changed and the escape can be marked Not an escape. " + SAMPLE14,
       stage(e_win(crumb14("Rename the legacy returnTo helper") + '<div class="t14pg">' + DET_HEAD("Rename the legacy returnTo helper", chip("Reverted by Crew") + chip("Test gap") + chip("Check added", "ok"))
                   + f'<div class="t14two">{TL1}{RIGHT1}</div></div>', style="height:720px")))

# ---------------------------------------------------------------- 7. an escape that is a tooling gap, check being written
TL3 = tl([("Sat 7 Nov, 14:32", "git", "Merged to main", f"Use next in the auth redirect · {CC} · Medium risk · reviewed by 2 lanes, 2 vendors · c7f20b9", False),
          ("15:02", "eye", "Found by you", "You commented on the review: the legacy login route has no rate limit now. It was not reverted.", False),
          ("15:20", "bug", "Marked as an escape", "From the item’s menu. It counted from this moment: auth/ then had 1 revert and 1 escape in 14 days.", False),
          ("15:36", "shield", "auth/ moved from Full to On", "The circuit breaker used the count. Low and Medium still merge by themselves.", False),
          ("15:48", "tree", "Classified: tooling gap", "A missing limit shows up under real traffic, so no cheap test could catch it. Crew chose this. You can change it.", False),
          ("16:10", "ok", "Fix merged", f"Add a rate limit to the login route · {CX} · through the merge queue.", False),
          ("16:30", "refresh", "Check being written", "A repo rule that every login route is in the rate-limit inventory. It must fail on c7f20b9 before it is added.", False)])
RIGHT3 = ('<div class="t14col"><div class="fbx"><h6>Why a test can’t help</h6><p>Whether a limit is missing shows up under real traffic, and a test that sends that traffic would be slow and flaky. '
          'Crew adds a rule instead, so the gap is closed in CI and listed here as a tooling gap.</p></div>'
          '<div class="fbx"><h6>The check, as a repo rule</h6><div class="fkv"><span>Name</span><b>Every login route is in the rate-limit inventory</b><span>Where</span><b>A rule in CI, for changes that touch auth/</b>'
          '<span>State</span><b>' + sp("running", "Being written") + '</b><span>Proof before it is added</span><b>It fails on c7f20b9 and passes after the fix</b></div></div>'
          '<div class="fbx"><h6>Counted against</h6><div class="fkv"><span>Engine and model</span><b>' + CC + '</b><span>Area</span><b>auth/</b>'
          f'<span>This engine, {WIN14}</span><b>2 escapes in 21 merges · 10%</b><span>In auth/, by this engine</span><b>2 escapes in 9 merges · too few for a rate</b></div></div></div>')
add_in(G14, "escape-detail-tooling", "An escape in detail: a tooling gap, the check being written",
       "An escape that wasn’t reverted: you found it, marked it, and it counted at once (and moved auth/ from Full to On, as Autopilot by area says). Crew classified it as a tooling gap and says why no cheap test could help. The check is a repo rule, shown being written (blue, because work is running), "
       "with the proof it must give before it is added. The fix and the escape are separate lines, so the record shows both. " + SAMPLE14,
       stage(e_win(crumb14("Use next in the auth redirect") + '<div class="t14pg">' + DET_HEAD("Use next in the auth redirect", chip("Found by you") + chip("Tooling gap") + sp("running", "Check being written"))
                   + f'<div class="t14two">{TL3}{RIGHT3}</div></div>', style="height:800px")))

# ---------------------------------------------------------------- 8. the check did not prove itself: needs you
TL2 = tl([("Tue 3 Nov, 09:40", "git", "Merged to main", f"Move session helpers to auth/session.ts · {CX} · Medium risk · 3be5a02", False),
          ("13:15", "restore", "Reverted by you", "People were asked to sign in again after a session refresh. The revert passed its checks.", False),
          ("13:40", "tree", "Classified: test gap", "A plain input and output that a test could have caught. Crew chose this.", False),
          ("14:50", "alert", "The check passes on the bad commit", "Crew wrote “An expired session refreshes without a new sign-in” and ran it on 3be5a02. It passed, so it would not have caught this. Crew did not add it.", True)])
RIGHT2 = ('<div class="t14col"><div class="fbx amber"><h6>' + 'The check did not prove itself</h6><p>A check is added when it fails on the bad commit and passes without it. This one passes on both, so adding it would give false comfort. Nothing was merged.</p>'
          '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px"><span class="btn">Edit the check</span><span class="ghost">Let Crew try again</span><span class="ghost">Mark as a tooling gap</span><span class="ghost">Not an escape…</span></div></div>'
          '<div class="fbx"><h6>What was tried</h6><div class="fkv"><span>Check</span><b>An expired session refreshes without a new sign-in</b><span>Where</span><b>tests/auth/session.test.ts</b>'
          '<span>On 3be5a02</span><b>Passed</b><span>On the revert</span><b>Passed</b></div></div>'
          '<div class="fbx"><h6>Still counted</h6><p>The escape counts against ' + CX + ' · auth/ while you decide: 1 escape in 12 merges for this engine, ' + WIN14 + '.</p></div></div>')
add_in(G14, "escape-check-invalid", "An escape whose check did not prove itself",
       "Crew adds a check that fails on the bad commit and passes without it. When the check Crew wrote passes on both, it says so, doesn’t add it and asks. It is amber because it needs the person: edit the check, let Crew try again, change the class to a tooling gap, or mark the escape as Not an escape. "
       "Nothing was merged, and the escape is still counted. The frame is drawn as of Tue 3 Nov, 15:00. " + SAMPLE14,
       stage(e_win(crumb14("Move session helpers to auth/session.ts") + '<div class="t14pg">' + DET_HEAD("Move session helpers to auth/session.ts", chip("Reverted by you") + chip("Test gap") + sp("needs"))
                   + f'<div class="t14two">{TL2}{RIGHT2}</div></div>', style="height:660px")))

# ---------------------------------------------------------------- 9. the dashboard: escapes by engine and area
BR_ESC_ENG = tmeta([(f"<b>{CC}</b>", "<b>2 of 21</b><small>escaped · 10%</small>", "<b>1 reverted · 1 not reverted</b><small>1 test gap, 1 tooling gap</small>", "<b>1 added</b><small>1 being written</small>"),
                    (f"<b>{CX}</b>", "<b>1 of 12</b><small>escaped · 8%</small>", "<b>1 reverted · 0 not reverted</b><small>1 test gap</small>", "<b>1 added</b><small>0 being written</small>"),
                    ("<b>OpenCode · DeepSeek V4</b>", "<b>0 of 5</b><small>too few for a rate</small>", "<b>None</b><small>Not measured</small>", "<b>None</b><small>Not measured</small>")],
                   ["Engine", "Escaped", "How", "Checks from them"], "minmax(0,1.3fr) minmax(0,1fr) minmax(0,1.4fr) minmax(0,1fr)")
BR_ESC_AREA = tmeta([("<b>auth/</b>", "<b>3 of 15</b><small>escaped · 20%</small>", "<b>2 reverted · 1 not reverted</b><small>2 test gaps, 1 tooling gap</small>", "<b>2 added</b><small>1 being written</small>"),
                     ("<b>docs/</b>", "<b>0 of 14</b><small>escaped · 0%</small>", "<b>None</b><small>14 merges</small>", "<b>None</b><small>nothing to add</small>"),
                     ("<b>web/</b>", "<b>0 of 9</b><small>too few for a rate</small>", "<b>None</b><small>Not measured</small>", "<b>None</b><small>Not measured</small>")],
                    ["Area", "Escaped", "How", "Checks from them"], "minmax(0,1.3fr) minmax(0,1fr) minmax(0,1.4fr) minmax(0,1fr)")
add_in(G14, "escape-dashboard", "Dashboard: escapes by engine and by area",
       "The Dashboard shows how often a merge got past review and checks, by engine and by area, each with its sample: 2 of 21 for Claude Code (10%), 1 of 12 for Codex (8%), 0 of 5 for OpenCode (too few for a rate). By area, auth/ is 3 of 15 (20%). "
       "“How” says how many were reverted and how many were not, and the gap kind; “Checks from them” says how many checks were added and how many are being written. The 38 merges add up across engines and across areas. Open the escape log lists each one. " + SAMPLE14,
       stage(dash_win('<div class="t14pg">' + t10head() + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)">'
                              + t10tile("Escapes by week", "3 in 60 days", "reverted or found after the merge", "Each bar is a week: its height and the figure under it are the merges that week; the filled part is the escapes (week 3: 1 of 4, week 7: 2 of 7). Weeks with fewer than 10 merges are not turned into percentages.", BARS14)
                              + t10tile("Escape rate", "8%", "3 of 38 merges", f"{WIN14} · 2 reverted, 1 not reverted · 2 checks added, 1 being written", '<span class="ghost" style="height:26px;align-self:flex-start;margin-top:6px">Open the escape log</span>') + '</div>'
                              + '<h5 class="t10h5">By engine<span class="t10r">Open the escape log</span></h5>' + BR_ESC_ENG
                              + '<h5 class="t10h5">By area<span class="t10r">Open the escape log</span></h5>' + BR_ESC_AREA
                              + '<div class="fbx"><h6>Why some rows have no percentage</h6><p>A rate on a handful of merges mostly says luck. Crew shows the escapes themselves until an engine or an area has 10 merges, over the period, for that repo on this device.</p></div></div>', style="height:1030px")))

# ---------------------------------------------------------------- 10. the route card uses the counts
def esc_route_page(task, body):
    return window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">{task}</span>{ic("right")}<b>Route</b></div>{body}</div>', collapsed=True, crew_n="4", style="height:580px")


R_LEFT1 = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: ' + CX + ' · Medium ' + preview() + '</h6>'
           '<p style="color:var(--t2)">It is signed in, the rules allow it, and it can be steered live. It passed this kind of task before in this repo (Sample data: 9 of 11 passed · last 30 days). Escape counts did not decide this: see the right column.</p></div>'
           '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>implement</b><span>Touches</span><b>web/shortcuts.ts</b><span>Area</span><b>web/</b><span>Needs</span><b>write access, a worktree, a lease</b></div></div></div>')
R_RIGHT1 = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Escape counts in web/ · ' + WIN14 + '</h5>'
            + rej("ok", CX, "0 escapes in 4 merges · too few for a rate", True) + rej("info", CC, "0 escapes in 5 merges · too few for a rate")
            + '<div class="fbx"><h6>How the router uses them</h6><p>Escape counts break a tie between engines that suit a task equally. They count when both engines have at least 10 merges in the area and one rate is at least double the other (Proposed). '
            'Here neither engine has 10, so the counts don’t change the choice.</p></div></div>')
R_ACTS = '<div style="display:flex;gap:8px;padding:0 20px 8px"><span class="ghost">Open the escape log</span><span class="ghost">Open the rule</span></div>'
add_in(G14, "escape-route-counts", "Route card: escape counts too small to change the choice",
       "The Route card shows the escape counts it looked at for the area, each with its sample: in web/ Codex has 0 escapes in 4 merges and Claude Code 0 in 5, so both are too few for a rate, and the card says the counts did not change the choice. "
       "The rule is stated in the card: counts break a tie between engines that suit the task equally, and when both have at least 10 merges in the area and one rate is at least double the other (Proposed). " + SAMPLE14,
       stage(esc_route_page("Add a keyboard shortcut to the web client", f'<div style="padding:12px 20px 0"><div class="frh"><b>Why {CX} was picked</b>{preview()}</div></div><div class="rtc">{R_LEFT1}{R_RIGHT1}</div>{R_ACTS}'
                            f'<div style="padding:0 20px 14px"><p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Rules run before any engine is scored. The escape counts are Crew’s own records on this device, and the decision is in the ledger.</p>{RUNAS_UI}</div>')))

R_LEFT2 = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: ' + CX + ' · Medium ' + preview() + '</h6>'
           '<p style="color:var(--t2)">Both engines suit the task equally, and the escape counts decided between them: in api/ Claude Code had 4 escapes in 12 merges and Codex had 1 in 14, both over 10 merges, and one rate is at least double the other (Sample data · ' + WIN14 + ').</p></div>'
           '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>implement</b><span>Touches</span><b>api/list.ts</b><span>Area</span><b>api/</b><span>Needs</span><b>write access, a worktree, a lease</b></div></div></div>')
R_RIGHT2 = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Escape counts in api/ · ' + WIN14 + '</h5>'
            + rej("ok", CX, "1 escape in 14 merges · 7%", True) + rej("info", CC, "4 escapes in 12 merges · 33%")
            + '<div class="fbx"><h6>What this changes</h6><p>It decides between equal engines. It doesn’t block Claude Code, doesn’t change the risk tier, and you can pin either engine. The counts are open in the escape log.</p></div></div>')
add_in(G14, "escape-route-shifted", "Route card: escape counts that decided between two engines",
       "When two engines suit a task equally and both have at least 10 merges in the area, a rate at least twice the other decides between them, and the card says so in plain words with both samples: in api/ Claude Code had 4 escapes in 12 merges (33%) and Codex 1 in 14 (7%). "
       "It decides between equal engines: it doesn’t block an engine, doesn’t change the tier, and either can be pinned. " + SAMPLE14,
       stage(esc_route_page("Add pagination to the list endpoint", f'<div style="padding:12px 20px 0"><div class="frh"><b>Why {CX} was picked</b>{preview()}</div></div><div class="rtc">{R_LEFT2}{R_RIGHT2}</div>{R_ACTS}'
                            f'<div style="padding:0 20px 14px"><p style="margin:0;color:var(--t3);font-size:12px;line-height:1.5">Rules run before any engine is scored. The escape counts are Crew’s own records on this device, and the decision is in the ledger.</p>{RUNAS_UI}</div>')))

# ---------------------------------------------------------------- 11. settings
SET14 = (srow("Create the check", "When a merge is reverted or marked as an escape, Crew proposes a check. This sets whether it opens the task itself.", "Ask me each time · default", ro=False)
         + srow("Kind of gap", "Crew suggests a test gap or a tooling gap. You can change it on the escape.", "Suggested by Crew")
         + srow("Proof before a check is added", "A check is added when it fails on the bad commit and passes without it. If it doesn’t, Crew asks you.", "Required")
         + srow("Counted against", "Each escape counts against the engine, model and area that wrote the merge. Autopilot by area and the Route card read the counts.", "Engine · model · area")
         + srow("Router tie-break", "Escape counts decide between equal engines when both have at least 10 merges in the area and one rate is at least double the other.", "10 merges · 2× · Proposed")
         + srow("Window", "How far back the log and the counts go.", "60 days · Proposed"))
SET14_BODY = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Escapes{preview()}</h3>'
              '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">Every revert, and every bug found after a merge that you don’t revert, can become a permanent check. Crew classifies it, writes the check, and counts the escape against the engine, model and area that produced it. '
              'The check is a normal task: it goes through review, the merge queue and your Autopilot mode like any change.</p>'
              f'<div class="cwdlgx">{SET14}</div>'
              '<div class="fbx"><h6>What counts</h6><div class="fkv"><span>A revert</span><b>A merge that Crew or you reverted, unless you mark it Not an escape</b><span>An escape not reverted</span><b>A bug that reached main and stays: found by a person, a later check or a report</b>'
              '<span>Cost</span><b>Not part of the record</b></div></div>'
              f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>' + RUNAS_UI)
add_in(G14, "escape-settings", "Settings › Crew › Escapes",
       "Where a person controls the flywheel: whether Crew opens the check’s task by itself or asks each time (the default), what is read-only (the class is suggested, the proof is required, what an escape counts against), and the two Proposed values: the router tie-break and the window. "
       "It says what counts as an escape and that the check is a normal task, reviewed and merged like any change. " + SAMPLE14,
       stage(settings_win(SET14_BODY, 860)))

# ---------------------------------------------------------------- 12. no escapes, too little data, error
add_in(G14, "escape-empty", "Escape log: no escapes",
       "With no escapes in the window the log says so in one line, with the merges it rests on, and says what will appear. It doesn’t show zeros as a result for a repo with no merges.",
       stage(e_win(crumb14("Escape log", ("Dashboard",)) + '<div class="t14pg">' + e_head("orbyn-designs")
                   + f'<div class="cwstate" style="margin:48px auto 0"><b>No escapes in the {WIN14}</b><p>14 merges, none reverted and none marked as an escape. When a merge is reverted, or you mark one as an escape, it appears here with its class and the check it created.</p>'
                   '<span class="ghost" style="height:28px">Open the Review queue</span></div></div>', style="height:560px")))

LOW14_TILES = (t10tile("Escapes", "1 of 5", "merges got past review and checks", "5 merges · too few for a rate")
               + t10tile("Why it got through", "1 test gap", "and 0 tooling gaps", "1 escape · last 60 days")
               + t10tile("Checks from escapes", "1 added", "and 0 being written", "1 escape · last 60 days")
               + t10tile("Counted against", "Per engine", "escapes of the engine’s merges", "Merges per engine · last 60 days", '<div class="t10e"><span><i>Claude Code</i><b>1 of 4</b></span><span><i>Codex</i><b>0 of 1</b></span></div>'))
E_LOW = e_row("Sat 7 Nov, 10:15", "Found by you · not reverted · merged Fri 6 Nov, 16:40", "Update the calendar feed token", "The old feed token still worked after it was replaced", "Test gap",
              "A replaced feed token is rejected", "tests/feed/token.test.ts", chip("Added Sat 7 Nov, 11:30", "ok"), CC, "feed/")
LOW14 = ('<div class="cwbn" style="margin:0">' + ic("info") + '<span>This repo has 5 merges in the last 60 days. A rate shows from 10 merges, so each tile says what it rests on and the escape is listed below.</span></div>')
add_in(G14, "escape-low-sample", "Escape log: a repo with few merges",
       "A new repo has almost no history, so one escape is a large share of it. Each tile says how many merges it rests on and “too few for a rate”, and the escape itself is listed with its check, so nothing is hidden. "
       "A rate shows from 10 merges. " + SAMPLE14,
       stage(e_win(crumb14("Escape log", ("Dashboard",)) + '<div class="t14pg">' + e_head("orbyn-planner") + LOW14 + f'<div class="t10g">{LOW14_TILES}</div><h5 class="t10h5">The escape<span class="t10r">1 in {WIN14}</span></h5>' + log_table([E_LOW]) + '</div>', style="height:640px")))

add_in(G14, "escape-error", "Escape log: couldn’t read the history",
       "If Crew’s records can’t be read on this device the page says so in plain words, that nothing was changed, and offers Try again. The tiles stay empty rather than showing old numbers, and no escape is counted or dropped. Red is only for the failure.",
       stage(e_win(crumb14("Escape log", ("Dashboard",)) + '<div class="t14pg">' + e_head()
                   + '<div class="cwbn red" style="margin:0">' + ic("alert") + '<span>Couldn’t read the run history on this device. Nothing was changed, and no escape was counted or removed.</span><span class="acts"><span class="ghost">Copy the error</span><span class="btn">Try again</span></span></div>'
                   + '<div class="t10g">' + "".join(f'<div class="t10c"><span class="t10l">{l}</span><span class="t10b">—</span><span class="t10f">Not shown while the history can’t be read</span></div>' for l in ("Escapes", "Why it got through", "Checks from escapes", "Counted against")) + '</div></div>', style="height:520px")))

# ---------------------------------------------------------------- 13. narrow
def card14(title, chips, when, check, eng):
    return (f'<div class="t14card"><b>{title}</b><div class="t14r">{chips}</div><small>{when}</small><small>Check: {check}</small><small>Counts against {eng}</small></div>')


NAR_E = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
         '<div class="t10hd"><b style="font-size:13px">Escape log</b><span class="rtag lo">Sample data</span></div>'
         f'<div class="t14card"><b>3 of 38 merges · 8%</b><small>Escaped in the {WIN14}: 2 reverted, 1 found after the merge. 2 checks added, 1 being written.</small></div>'
         + card14("Rename the legacy returnTo helper", chip("Reverted by Crew") + chip("Test gap"), "Sat 7 Nov, 15:34", "Added Sat 7 Nov, 16:22", f"{CC} · auth/")
         + card14("Use next in the auth redirect", chip("Found by you") + chip("Tooling gap"), "Sat 7 Nov, 15:02", "Being written", f"{CC} · auth/")
         + card14("Move session helpers to auth/session.ts", chip("Reverted by you") + chip("Test gap"), "Tue 3 Nov, 13:15", "Added Tue 3 Nov, 17:05", f"{CX} · auth/")
         + '</div>')
add_in(G14, "escape-narrow-panel", "Escape log in a 320 px panel",
       "In the side panel the log opens with the sample (3 of 38 merges, 8%), then one card per escape: what escaped, how, the gap, when, the state of its check and what it counts against. The tables and the timeline are behind Open in Crew. Nothing scrolls sideways. " + SAMPLE14,
       stage(thread_win(panel_crew(NAR_E, width=320, active="Review"))))

add_in(G14, "escape-narrow-window", "Escape log in a narrow window (640 px)",
       "Below 640 px the tiles are two across, then each escape is a card with the same facts; the sidebar is behind the toggle. " + SAMPLE14,
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span class="on">Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span>Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0"><div class="t10hd"><b>Escape log</b><span class="rtag lo">Sample data</span></div>'
                    f'<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t10sel">{ic("folder")}orbyn-engineering{ic("down")}</span><span class="cwseg"><span>30 days</span><span class="on">60 days</span><span>90 days</span></span></div>'
                    '<div class="t10g t10two">' + t10tile("Escapes", "8%", "got past review and checks", "3 of 38 merges · 60 days") + t10tile("Why it got through", "2 test gaps", "and 1 tooling gap", "3 escapes")
                    + '</div>'
                    + card14("Rename the legacy returnTo helper", chip("Reverted by Crew") + chip("Test gap"), "Sat 7 Nov, 15:34 · merged 12:10", "Added Sat 7 Nov, 16:22", f"{CC} · auth/")
                    + card14("Use next in the auth redirect", chip("Found by you") + chip("Tooling gap"), "Sat 7 Nov, 15:02 · merged 14:32", "Being written", f"{CC} · auth/")
                    + card14("Move session helpers to auth/session.ts", chip("Reverted by you") + chip("Test gap"), "Tue 3 Nov, 13:15 · merged 09:40", "Added Tue 3 Nov, 17:05", f"{CX} · auth/")
                    + '</div></div>', collapsed=True, crew_n="4", style="width:640px;height:830px")))

# ---------------------------------------------------------------- 14. the reverted item gets the "Create a check" moment
patch("review-reverted", lambda s: s.replace(btn("Open the revert") + btn("Comment", "ghost"), btn("Open the revert") + btn("Create a check", "ghost") + btn("Comment", "ghost"), 1),
      lambda d: d + " A reverted item also offers “Create a check”, which opens the dialog that turns the revert into a permanent check (Escape flywheel). Sample: counts are examples.")

# ---------------------------------------------------------------- every 4k frame carries the Sample label
for _k, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    if _id.startswith("escape-") and "Sample:" not in _d:
        SECTIONS[_k] = (_g, _id, _t, _d + " " + SAMPLE14, _s)

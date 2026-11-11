"""Crew Autopilot strict pass (2026-11-12): corrections found by opening every Autopilot frame (approval-*, risk-*, review-*,
mergequeue-*, watch-*, digest-*, background-*, trust-*, autopilot-first-run) in Light, Dark and Dim.

Executed by crew.py (exec in its namespace, after crew_part13.py) so it reuses SECTIONS and patch(). crew.py rewrites the page, so this is
idempotent: every edit asserts that the text it replaces is there. Frame ids are unchanged; nothing is added or removed.

What it fixes (frame ids in the comments):
- an empty decision-chain card (approval-person-only), times that run backwards in the long log (approval-many)
- risk wording that contradicted its own example (risk-reasons)
- the "In your queue" chip that was wider than its node (risk-popover, flow-you-ready, flow-you-rule, watch-flow)
- counts that did not add up (review-queue, digest-daily, digest-empty, mergequeue-empty, background-narrow-panel, trust-reviewers, trust-low-sample)
- one story with two clocks: the rate-limit merge is at 14:50, after the redirect merge it depends on; Rotate the signing key merged at 15:02
- a failed main said "Main is healthy" (watch-broke, watch-bisecting, watch-asks, watch-flaky); commit lists not in order
- a cut-off failure reason (mergequeue-removed), a dialog that cut the sub-navigation text (background-new)
- units and schedule: a Claude Code budget in dollars, a weekday schedule running on a Saturday (background-budget-stopped, background-runs)
- "1 merges", "0 / findings" wrapped over two lines, the 3-in-a-row and 20-per-run trip wire rules (approval-tripwire)
"""
import re


def _sec(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_autopilot_pass: no section " + id_)


def sub(id_, old, new, where="s", count=1):
    i = _sec(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    assert old in txt, (id_, where, old[:80])
    txt = txt.replace(old, new, count)
    SECTIONS[i] = (g, i_, t, d, txt) if where == "s" else (g, i_, t, txt, s)


def resub(id_, pattern, fn, where="s", flags=re.S):
    i = _sec(id_)
    g, i_, t, d, s = SECTIONS[i]
    txt = s if where == "s" else d
    new, n = re.subn(pattern, fn, txt, flags=flags)
    assert n, (id_, pattern[:80])
    SECTIONS[i] = (g, i_, t, d, new) if where == "s" else (g, i_, t, new, s)


# ---------------------------------------------------------------- approval log
# approval-person-only: the third card of the chain was empty
sub("approval-person-only", '<h6><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Not asked</h6><p></p>',
    '<h6><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Not asked</h6><p>A person-only action has no second key.</p>')


# approval-many: the list repeated the same six rows with times going back to 14:12; later rows now continue the day
def _plus(t, m):
    h, mi = int(t[:2]), int(t[3:])
    tot = h * 60 + mi + m
    return "%02d:%02d" % (tot // 60, tot % 60)


_seen = [0]


def _shift(m):
    k = _seen[0]
    _seen[0] += 1
    add = 0 if k < 6 else (50 if k < 12 else 100)
    return m.group(1) + _plus(m.group(2), add) + m.group(3)


resub("approval-many", r'(<span class="num" style="[^"]*">)(\d\d:\d\d)(</span>)', _shift)

# approval-tripwire: the app acts on 3 in a row; the 20-per-run limit is the second rule
sub("approval-tripwire", "Three denials in a row, or 20 in one run, stop the task with the reason “too many denials”, and so does text that looks like injected instructions.",
    "The app stops the task on 3 denials in a row, with the reason “too many denials”. The limit of 20 denials in one run is the second rule: it catches a task that is denied often without ever being denied three times in a row. Text that looks like injected instructions stops the task too.", where="d")
sub("approval-tripwire", "<p>3 denials in a row or 20 in a run stop the task with the reason “too many denials”, and text that looks like injected instructions stops it too. Stopping is not a failure of the task’s checks, so it isn’t red.</p>",
    "<p>The app stops the task on 3 denials in a row, with the reason “too many denials”. The second rule is 20 denials in one run. Text that looks like injected instructions stops it too. Stopping is not a failure of the task’s checks, so it isn’t red.</p>")

# ---------------------------------------------------------------- risk
# risk-reasons: the sentence said auth always counts as High, the Medium card is an auth path
sub("risk-reasons", "Auth, keys, crypto, migrations, CI, dependency changes and large diffs always count as High.",
    "Changes to login, sessions or permissions, keys, crypto, migrations, CI, dependency changes and large diffs always count as High. Any other file in an auth path only raises the score.")
sub("risk-reasons", "Each card also shows the area’s mode: the Medium card for auth/ says the area is on Full",
    "The Medium card also shows its area’s mode: auth/ is on Full", where="d")

# risk-high-on: "the only place" was a claim about the product, not a description of the frame
sub("risk-high-on", "This is the only place a High change blocks anything, and other tasks are unaffected.", "A High change waits here; other tasks are unaffected.", where="d")

# the You node: the chip "In your queue" was wider than the node
for _id in ("risk-popover", "flow-you-ready", "flow-you-rule", "watch-flow"):
    sub(_id, '<i class="sd"></i>In your queue</span>', '<i class="sd"></i>Your queue</span>')


# flow-you-rule: "Update the login docs" merged at 14:12 everywhere else (board card, digest, batch page)
sub("flow-you-rule", "Merged by Crew at 14:32 on Sat 7 Nov 2026", "Merged by Crew at 14:12 on Sat 7 Nov 2026")

# ---------------------------------------------------------------- review queue
# 1 High + 2 Medium + 4 Low = the 7 the tabs say; the four are the first four of the 12 in the batch page, $0.12 + $0.04 + $0.31 + $0.09
sub("review-queue", "<b>5 low-risk changes: docs and tests</b>", "<b>4 low-risk changes: docs and tests</b>")
sub("review-queue", "Merged by Crew between 09:12 and 14:12 ·", "Merged by Crew between 11:05 and 14:12 ·")
sub("review-queue", "$1.12 together", "$0.56 together")
sub("review-queue", "Looks good for all 5", "Looks good for all 4")
sub("review-queue", "Open the 5", "Open the 4")
sub("digest-daily", ">5 docs and tests<", ">4 docs and tests<")
sub("digest-daily", "the oldest is due Sun 8 Nov, 10:40", "the oldest is due Sat 7 Nov, 19:02")
# a Sunday digest cannot say "none are overdue" for work due on Saturday evening and Sunday afternoon: it says how many wait
sub("digest-empty", "3 changes from Saturday are still waiting for your review, and none are overdue.", "7 changes from Saturday are still waiting for your review.")

# the rate-limit merge happened at 14:50: it depends on the redirect merge (14:32), so it cannot be earlier
for _id in ("review-queue", "review-narrow-window"):
    sub(_id, "Merged by Crew at 13:10 · Codex", "Merged by Crew at 14:50 · Codex")
    sub(_id, "Review by Sun 8 Nov, 13:10 · 21 h left", "Review by Sun 8 Nov, 14:50 · 22 h left")
sub("review-revert-dependents", "“Add a rate limit to the login route” (13:10) calls", "“Add a rate limit to the login route” (14:50) calls")

# "OpenCode · DeepSeek · 0 / findings" broke after the 0
for _id in ("review-item", "review-comment", "review-revert", "review-revert-dependents"):
    sub(_id, "· 0 findings</b>", "· 0&nbsp;findings</b>", count=2)

# ---------------------------------------------------------------- merge queue
sub("mergequeue-forecast", "starts after 1 merges", "starts after 1 merge")
for _id in ("mergequeue-main", "mergequeue-removed", "mergequeue-narrow-panel"):
    sub(_id, "Merged 14:58", "Merged 15:02")      # review-queue and the task page say 15:02
sub("mergequeue-removed", "<small>Removed: its checks failed", '<small style="white-space:normal">Removed: its checks failed')
sub("mergequeue-empty", '<span class="on">Merge queue · 3</span>', '<span class="on">Merge queue</span>')

# ---------------------------------------------------------------- watch on main
_ROW = re.compile(r'(<div class="apmq[^"]*" style="grid-template-columns:70px[^"]*">)(<span class="num"[^>]*>)([0-9a-f]{7})(</span><div style="min-width:0"><b>)([^<]*)(</b><small>Merged )(\d\d:\d\d)(</small></div>)(.*?)(<span></span></div>)', re.S)


def _order(s):
    rows = list(_ROW.finditer(s))
    assert len(rows) == 6, len(rows)
    parts = [[m.group(k) for k in range(1, 11)] for m in rows]

    def swap(a, b):   # the commit (hash, title, time) moves; the state belongs to the position in the bisect
        for k in (2, 4, 6):
            parts[a][k], parts[b][k] = parts[b][k], parts[a][k]
    swap(1, 2)         # 10:22 before 11:05: the list says "oldest at the top"
    swap(4, 5)         # the redirect (14:32) before the rate limit (14:50)
    for p in parts:
        if p[2] == "f1a0c63":
            p[6] = "14:50"
    out, last = [], 0
    for m, p in zip(rows, parts):
        out.append(s[last:m.start()])
        out.append("".join(p))
        last = m.end()
    out.append(s[last:])
    return "".join(out)


for _id in ("watch-broke", "watch-bisecting"):
    i = _sec(_id)
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, t, d, _order(s))

# main is failing in these four frames: the status line said "Main is healthy"
for _id in ("watch-broke", "watch-bisecting", "watch-asks", "watch-flaky"):
    sub(_id, "Main is healthy · watched since 09:00", "Main failed at 15:11 · watched since 09:00")

# ---------------------------------------------------------------- background crews
sub("background-new", '<div class="cwdlg" style="width:600px">', '<div class="cwdlg" style="width:600px;margin-top:64px">')   # clear of the sub-navigation row
# a weekday schedule cannot be running on Saturday: the running example is a dependency run (event-triggered)
resub("background-runs",
      r'<b>Flaky test finder</b><small>Template: flaky test</small></div><span>Schedule · 07:00</span><span>Running · 6 min</span>(<span><span class="st info">.*?</span></span>)<span><span class="apchip dim">Full</span></span>',
      lambda m: '<b>Dependency bump · eslint 9</b><small>Template: dependency bump</small></div><span>A dependency update opened</span><span>Running · 6 min</span>' + m.group(1) + '<span><span class="apchip dim">On</span></span>')
# four crews, four cards
sub("background-narrow-panel",
    '<span style="color:var(--t3);font-size:11.5px">When a dependency update opens</span></div></div></aside>',
    '<span style="color:var(--t3);font-size:11.5px">When a dependency update opens</span></div>'
    '<div class="fbx" style="gap:5px"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><b style="font-weight:500;color:var(--t1)">Security advisories</b><span class="st neutral"><i class="sd"></i>Off</span></div>'
    '<span style="color:var(--t3);font-size:11.5px">When a security advisory is published</span></div></div></aside>')
# the budget of a Claude Code run is in tokens (the new-crew form says 300k tokens)
sub("background-budget-stopped", "$3.00 of $3.00", "300k of 300k tokens")

# ---------------------------------------------------------------- trust
sub("trust-reviewers", "<small>confirmed were real · 80%</small>", "<small>confirmed were real · too few for a rate</small>")   # 5 findings: a rate shows from 10
for _old in ("Review · 7</span>", "Review queue · 7</span>", "Inbox · 4</span>", "Merge queue · 3</span>"):   # a new repo with 5 merges has no queues to count
    sub("trust-low-sample", _old, _old.split(" · ")[0] + "</span>")

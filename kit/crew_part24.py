"""Orbyn Crew part 24: the Needs you inbox and the Flow frames follow what the code serves (Engineering 1, PRs #542 and #543, 2026-11-14).

Executed by crew.py (exec in its namespace) AFTER crew_part23.py and before build(), so it works on the final, patched SECTIONS. Idempotent: crew.py rewrites the page, and every edit
asserts that the text it replaces is there. No new CSS (the published page head is kept).

Decisions (the code wins):
NEEDS YOU: (1) a risk chip and a reversibility chip appear ONLY on rows whose data has them (a review item does); a held command, a stop, a background run, a board fact, a question and an area change carry none;
(2) the inbox is already the Needs you list: its rows are NOT amber (amber lives on the sidebar and tab counts); a chip turns amber only when its row is High risk or overdue (no sample row is);
(3) needsyou-empty has no "3 workers are running"; (4) needsyou-approval drops "Approve for this crew" (no route): Approve once opens the system dialog; (5) needsyou-many has no threshold;
(6) three new frames: needsyou-stop, needsyou-background, needsyou-source-error; (7) needsyou-batch and needsyou-conflict stay targets: no route yet.
FLOW: (a) flow-check-failed shows the failed check's name and that it failed, with no command and no output excerpt; (b) the PR parts are Planned; (c) "Approve and merge" becomes "Review";
(d) flow-replay is Planned; (e) flow-artifact-pruned is preview only; (f) where the store has no crew name or lead title the row shows the short crew id.
"""
import re, json

P24_LOG = []
_CHIP24 = re.compile(r'<span class="rtag[^"]*">(?:Risk · [A-Za-z]+|Easy to undo|Hard to undo)</span>')


def _p24_put_log(id_, where, old, new, verdict):
    P24_LOG.append((id_, where, _plain(old)[:300], _plain(new)[:300] or "(removed)", verdict))


def _p24(id_, old, new, where="s", verdict="reworded", count=1):
    i = _p23_idx(id_)
    txt = _p23_get(i, where)
    assert txt.count(old) >= 1, ("crew_part24", id_, where, old[:160])
    _p23_put(i, where, txt.replace(old, new, count))
    _p24_put_log(id_, where, old, new, verdict)


def _p24_rx(id_, rx, new, where="s", verdict="reworded", flags=re.S):
    i = _p23_idx(id_)
    txt = _p23_get(i, where)
    m = re.search(rx, txt, flags)
    assert m, ("crew_part24: no match", id_, where, rx[:160])
    _p23_put(i, where, txt[:m.start()] + m.expand(new) + txt[m.end():])
    _p24_put_log(id_, where, m.group(0), new, verdict)


def _p24_append_d(id_, sentence, verdict):
    i = _p23_idx(id_)
    d = _p23_get(i, "d")
    assert sentence not in d, ("crew_part24: already there", id_)
    _p23_put(i, "d", d.rstrip() + " " + sentence)
    _p24_put_log(id_, "d", "", sentence, verdict)


def _strip_rows24(id_, keep=()):
    """Rows of the inbox: no amber tint; risk and reversibility chips only on rows whose title contains one of `keep` (rows whose data has them)."""
    i = _p23_idx(id_)
    s = _p23_get(i, "s")
    parts = re.split(r'(?=<div class="nyi)', s)
    out = [parts[0]]
    n_chips = n_hi = 0
    for r in parts[1:]:
        if r.startswith('<div class="nyi hi"'):
            r = r.replace('<div class="nyi hi"', '<div class="nyi"', 1)
            n_hi += 1
        title = _plain(re.search(r"<b>(.*?)</b>", r, re.S).group(1))
        if not any(k in title for k in keep):
            n_chips += len(_CHIP24.findall(r))
            r = _CHIP24.sub("", r)
        out.append(r)
    _p23_put(i, "s", "".join(out))
    _p24_put_log(id_, "s", "%d rows tinted amber, %d risk/reversibility chips on rows without data" % (n_hi, n_chips), "no amber rows; chips only on rows whose data has them" + (" (" + ", ".join(keep) + ")" if keep else ""), "rows show only what the data says")


# ======================================================================= Needs you
_RANKNOTE24 = "Ranked by risk, then by how hard it is to undo, then by what waiting costs"
for _id in ["needsyou-inbox", "needsyou-inbox-off", "needsyou-demoted", "needsyou-batch", "needsyou-conflict", "needsyou-approval"]:
    _p24(_id, '<span style="margin-left:auto">' + _RANKNOTE24 + '</span>', '<span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span>', verdict="no ranking claim: the data of a held command, a question or a board fact carries no risk")

# the fourth row of the Autopilot Off inbox is a review item: it keeps its risk and reversibility
_p24("needsyou-inbox-off", "<b>Approve and merge “Use next in the auth redirect”</b>", "<b>Review “Use next in the auth redirect”</b>", verdict="“Approve and merge” has no route: merging stays a person’s action through the review routes")
for _id in ["needsyou-inbox", "needsyou-demoted", "needsyou-batch", "needsyou-conflict"]:
    _strip_rows24(_id)
_p24("needsyou-approval", "<b>Approve and merge “Use next in the auth redirect”</b>", "<b>Review “Use next in the auth redirect”</b>", verdict="“Approve and merge” has no route: merging stays a person’s action through the review routes")
for _id in ["needsyou-inbox-off", "needsyou-approval"]:
    _strip_rows24(_id, keep=("Review “Use next",))
_strip_rows24("needsyou-many", keep=("Review:",))

for _id in ["needsyou-inbox-off", "needsyou-approval"]:
    _p24(_id, "Waiting costs nothing now, and the PR stays open.", "Waiting costs nothing now, and the change stays as it is.", verdict="PR parts are Planned: no crew-to-PR link in v1")
_p24("needsyou-many", "Showing the top 4 of 27 · the rest are grouped below", "Showing 4 of 27 · the rest are grouped below", verdict="no ranking: there is no threshold")
for _c in ("cneeds csm",):
    _i = _p23_idx("needsyou-narrow-panel")
    _s = _p23_get(_i, "s")
    assert _s.count('class="cwcard cneeds csm"') == 2
    _p23_put(_i, "s", _s.replace('class="cwcard cneeds csm"', 'class="cwcard csm"'))
    _p24_put_log("needsyou-narrow-panel", "s", "2 cards tinted amber", "cards are not amber: the inbox is already the Needs you list", "rows are not amber by default")

# ---- needsyou-inbox: description and title
_p24_rx("needsyou-inbox", r"^Everything that needs the person.*?(?=Under Autopilot)",
        "Everything that needs the person, in one list. Each item says what it is, who asked, what waiting will cost and has one primary action. A risk chip and a reversibility chip appear only on a row whose data has them: a review item does; a held command, a stop, a background run, a board fact or a question does not. "
        "The inbox is already the Needs you list, so its rows are not amber: amber is on the sidebar and tab counts, and a chip turns amber only when its row is High risk or overdue. ",
        where="d", verdict="rows show only what the data says; no ranked-amber rows")
_p24("needsyou-inbox", "Needs you inbox, ranked", "Needs you inbox", where="t", verdict="no ranking claim")
_p24("needsyou-inbox-off", "The list is ranked the same way, and the filters are", "Review items carry a risk and a reversibility chip; the other rows carry none. The filters are", where="d", verdict="rows show only what the data says")
_p24("needsyou-inbox-off", "every change waits for you to approve and merge it", "every change waits for you to review and merge it", where="d", verdict="no “Approve and merge” route")

# ---- needsyou-many: no threshold; grouping only where the source gives names
_p24_rx("needsyou-many", r"^With many items the list groups by project and crew.*$",
        "With many items the inbox scrolls inside, and the header’s count is the real total; there is no threshold. Where the source gives project and crew names the list groups by them, with a count in each group header; where it does not, it is one flat list. "
        "A row keeps the cost of waiting; a review item also keeps its risk and reversibility, and the other rows (answers, approvals) carry none.", where="d", verdict="no threshold; grouping only where names exist; chips only where data exists")

# ---- needsyou-empty: only the line the live view can say
_p24_rx("needsyou-empty", r"3 workers are running, and every question so far has been answered\. When one of them needs you, it appears here, ranked, with what waiting costs\.", "When something needs you, it appears here.", verdict="“3 workers are running” has no data source")
_p24("needsyou-empty", "and says what Crew is doing instead", "and says so", where="d", verdict="no data source for what Crew is doing")

# ---- needsyou-approval: no "Approve for this crew"; Approve once opens the system dialog
_p24_rx("needsyou-approval", r'<span>Risk</span><b>High: it talks to a package registry, even in dry-run mode</b><span>Undo</span><b>Hard: nothing is sent in dry-run mode, but the next command might</b>', "",
        verdict="a held command carries no risk or reversibility in the data")
_p24("needsyou-approval", '<span class="ghost">Deny</span><span class="ghost">Approve once</span><span class="btn">Approve for this crew</span>', '<span class="ghost">Deny</span><span class="btn">Approve once</span>',
     verdict="“Approve for this crew” has no route: after the beta")
_p24("needsyou-approval", "the risk and how hard it is to undo in words, and what waiting holds. The person chooses to approve once, approve for this crew, or deny; denying tells the worker why.",
     "and what waiting holds; a held command carries no risk or reversibility, so none is shown. The person chooses to approve once or deny; denying tells the worker why. Approve once opens the system dialog in the desktop app (see approval-confirm); in a plain browser tab it is not offered (see approval-browser). “Approve for this crew” has no route yet and comes after the beta.",
     where="d", verdict="no “Approve for this crew”; Approve once is the native dialog")

# ---- needsyou-narrow-panel: compact cards without chips and without amber lines
for _old, _new in [('<div class="k"><b>Approval</b>· High · hard to undo</div>', '<div class="k"><b>Approval</b></div>'),
                   ('<div class="k"><b>Conflict</b>· Medium</div>', '<div class="k"><b>Conflict</b></div>'),
                   ('<div class="k"><b>Questions</b>· Low</div>', '<div class="k"><b>Questions</b></div>'),
                   ('<div class="ln amb">Waiting holds 1 task and 1 lease</div>', '<div class="ln">Waiting holds 1 task and 1 lease</div>'),
                   ('<div class="ln amb">Waiting holds 2 tasks</div>', '<div class="ln">Waiting holds 2 tasks</div>')]:
    _p24("needsyou-narrow-panel", _old, _new, verdict="no chip on a row whose data has none; the inbox rows are not amber")
_p24("needsyou-narrow-panel", "with its kind, risk and reversibility, the cost of waiting and its one action.", "with its kind, the cost of waiting and its one action; a risk or reversibility chip appears only when the item’s data has one.", where="d", verdict="rows show only what the data says")

# ---- needsyou-budget: static copy; the ranking applies only where the data exists
_p24_append_d("needsyou-budget", "Ranking by risk and reversibility applies to items that carry them (review items); held commands, stops, background runs, board facts and questions carry neither, so they show no chip. This frame is static copy.", "rows show only what the data says")

_p24("needsyou-budget", "“Run npm publish --dry-run”: High", "“A change waiting for your review”: High", verdict="a held command carries no risk in the data: the example is a review item")

# ---- needsyou-batch and needsyou-conflict stay targets
for _id in ["needsyou-batch", "needsyou-conflict"]:
    _p24_append_d(_id, "Target: no route yet (worker questions and board facts are not served in v1).", "no route in v1")

# ---- three new frames, from the inbox shell
_i = _p23_idx("needsyou-inbox")
_NY24_S = _p23_get(_i, "s")
_NY24_ROWS_START = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">'
assert _NY24_S.count(_NY24_ROWS_START) == 1
_NY24_TAIL = "</div></div></main>"
assert _NY24_S.rstrip().count(_NY24_TAIL) >= 1


def _nyrow24(n, title, src, cost, action, alert=False):
    rk = '<span class="rk"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg></span>' if alert else '<span class="rk">%d</span>' % n
    return ('<div class="nyi">%s<div class="tt"><b>%s</b><div class="m"><span>%s</span></div><div class="cost">%s</div></div><div class="ac"><span class="btn">%s</span></div></div>' % (rk, title, src, cost, action))


def _ny24(n, filters, rows, id_, title, desc):
    s = _NY24_S
    a = s.index(_NY24_ROWS_START) + len(_NY24_ROWS_START)
    b = s.rindex(_NY24_TAIL)
    s = s[:a] + rows + s[b:]
    s = s.replace('Crew<span class="cwpv">Preview</span><span class="n">4</span>', 'Crew<span class="cwpv">Preview</span><span class="n">%d</span>' % n, 1)
    assert 'Inbox · 4' in s
    s = s.replace("Inbox · 4", "Inbox · %d" % n, 1)
    s = re.sub(r'<div class="cwtool">.*?</div>', '<div class="cwtool">' + filters + '<span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span></div>', s, 1, flags=re.S)
    return (id_, title, desc, s)


_NYS24 = _ny24(2, '<span class="fil on">Needs you 2</span><span class="fil">Stops 2</span>',
               _nyrow24(1, "Stopped · too many denials", "Login redirect crew · Worker 2 · Claude Code · Sonnet 5.5", "3 denials in a row stopped the task. Nothing else is blocked; the other tasks keep going.", "Open")
               + _nyrow24(2, "Stopped · possible injected instructions", "Login redirect crew · Worker 1 · Claude Code · Sonnet 5.5", "A page the worker read contained text that looks like instructions. The task stopped before it ran anything the text asked for.", "Open"),
               "needsyou-stop", "Needs you: a stopped task",
               "A task that a trip wire stopped is a row in the inbox: “Stopped · too many denials” (3 denials in a row) or “Stopped · possible injected instructions”, with the reason in words and one action, Open, which opens the task. "
               "A stop carries no risk or reversibility chip, because its data has none; the row is not amber, and the counts in the sidebar, the tab and the filter agree (2). Sample: tasks, workers and counts are examples.")
_NYB24 = _ny24(2, '<span class="fil on">Needs you 2</span><span class="fil">Background 2</span>',
               _nyrow24(1, "Paused: budget reached", "Background crew · Check dependencies weekly · Claude Code", "The run stopped at its budget. Raise the budget, or leave it paused.", "Open")
               + _nyrow24(2, "Needs approval", "Background crew · Update the docs index · Sonnet 5.5", "A command is held for your approval before the run can go on.", "Open"),
               "needsyou-background", "Needs you: a background run",
               "A background run that waits on you is a row in the inbox: “Paused: budget reached” or “Needs approval”, with its source (the background crew and its engine) and one action, Open, which opens the run. "
               "Background crews are kept on this device; their triggers come after the beta. A background run carries no risk or reversibility chip; the row is not amber. The counts in the sidebar, the tab and the filter agree (2). Sample: crews, tasks and counts are examples.")
_NYE24 = _ny24(2, '<span class="fil on">Needs you 2</span>',
               '<div class="nyi"><span class="rk"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg></span><div class="tt"><b>Can’t read held commands. The rest is shown.</b><div class="m"><span>One source of the inbox did not answer</span></div></div><div class="ac"><span class="btn">Try again</span></div></div>'
               + _nyrow24(1, "3 questions from OpenCode, batched", "OpenCode · DeepSeek V4 · questions", "Waiting holds 1 read-only task. Answer all three together.", "Answer 3")
               + _nyrow24(2, "Main broke and the cause isn’t certain", "Watch on main · 9be4410 and f1a0c63 together", "Nothing has been reverted. Main stays as it is until you choose.", "Open"),
               "needsyou-source-error", "Needs you: a source can’t be read",
               "When one source of the inbox can’t be read, a row at the top says so in plain words, “Can’t read held commands. The rest is shown.”, with one action, Try again; the other rows stay and keep working. The row is neutral, not amber and not red: nothing the person must decide failed. "
               "The counts count the items shown (2), not the source that did not answer. Sample: sources and items are examples.")
_anchor24 = _p23_idx("needsyou-many")
for _k, (_id, _t, _d, _s) in enumerate([_NYS24, _NYB24, _NYE24]):
    SECTIONS.insert(_anchor24 + 1 + _k, ("9. Needs you", _id, _t, _d, _s))
    _p24_put_log(_id, "new", "", _t, "new frame")

# ======================================================================= Flow
_CREWID24 = "Where the store has no crew name or lead title, the crew row shows the short crew id."
for _id in ["flow-all", "flow-you-ready", "flow-you-rule", "flow-you-blocked", "flow-you-waiting-on", "flow-you-off", "flow-narrow-panel", "flow-narrow-window"]:
    _p24_append_d(_id, _CREWID24, "no crew name or lead title in the store")

# (a) a failed check: the name and that it failed, never the command or the output while the task runs
_p24("flow-check-failed", "goes back to Build with the exact reason, without any review being started.",
     "goes back to Build with the failed check’s name and the fact that it failed, without any review being started. The check’s command and its output are withheld from the worker while the task runs; the web may show the check commands once the task is final.", where="d",
     verdict="rule H1: the worker does not get the check’s command or output while the task runs")
_p24("flow-check-failed", '<h6>Check 3 of 3 failed: npm test auth</h6><div class="fkv"><span>Exit code</span><b>1</b><span>Why</span><b>auth/redirect.test.ts: expected “/” but got “//evil.com”</b><span>Sent to Build</span><b>The command, the output excerpt and the failing commit, as the retry reason. Nothing is reviewed until the checks pass.</b></div>',
     '<h6>Check 3 of 3 failed: Tests (auth)</h6><div class="fkv"><span>Result</span><b>Failed</b><span>Sent to Build</span><b>The failed check’s name and the failing commit, as the retry reason. The command and the output are not given to the worker while the task runs. Nothing is reviewed until the checks pass.</b></div>',
     verdict="no command and no output excerpt in the retry reason")

# (b) the PR parts are Planned: no crew-to-PR link in v1
_PLN24 = "The pull request parts (the PR card, the PR lanes, CI on the PR and Open the PR) are Planned: Crew has no link to a pull request in v1."
_PILL24 = '<span class="cwpv">Planned</span>'
for _id in ["flow-pr-review", "flow-artifacts", "flow-you-ready", "flow-you-rule", "flow-you-waiting-on", "flow-you-off"]:
    _p24_append_d(_id, _PLN24, "no crew-to-PR link in v1")
_p24("flow-pr-review", '<span class="fbadge">PR #482</span>', '<span class="fbadge">PR #482</span>' + _PILL24, verdict="Planned")
_p24("flow-artifacts", "PR · after the PR opens</h6>", "PR · after the PR opens" + _PILL24 + "</h6>", verdict="Planned")
for _id in ["flow-you-ready", "flow-you-waiting-on", "flow-you-off"]:
    _p24(_id, '<b style="font-weight:500;color:var(--t1)">CI on the PR</b><span style="color:var(--t3);margin-left:auto">2 of 2 required</span>',
         '<b style="font-weight:500;color:var(--t1)">CI on the PR</b><span style="margin-left:auto">' + _PILL24 + '</span>', verdict="Planned: no crew-to-PR link in v1, so no CI result is shown")
_p24("flow-you-rule", '<span class="btn">Open the PR</span>', '<span class="btn">Open the PR</span>' + _PILL24, verdict="Planned")

# (c) "Approve and merge" has no route: merging stays a person's action through the existing review routes
_p24("flow-you-waiting-on", '<span class="btn">Approve and merge</span><span class="ghost">Send back to Build</span>', '<span class="btn">Review</span><span class="ghost">Send back to Build</span>', verdict="“Approve and merge” has no route")
_p24("flow-you-waiting-on", "Switching the repo to Full is one button.", "Review opens the item in the Review queue; merging stays a person’s action through the existing review routes. Switching the repo to Full is one button.", where="d", verdict="no “Approve and merge” route")
_p24("flow-you-off", '<span class="btn">Approve and merge</span><span class="ghost">Approve, don’t merge</span>', '<span class="btn">Review</span><span class="ghost">Approve, don’t merge</span>', verdict="“Approve and merge” has no route")
_p24("flow-you-off", "and you approve and merge.", "and you review and merge. Review opens the item in the Review queue; merging stays a person’s action through the existing review routes.", where="d", verdict="no “Approve and merge” route")

for _id in ["flow-you-waiting-on", "flow-you-off"]:
    _p24(_id, '<span class="s">Approve</span><span class="s">and merge</span>', '<span class="s">Review</span><span class="s">before merge</span>', verdict="“Approve and merge” has no route: the You node says Review")
_p24("risk-high-on", '<span class="btn">Approve and merge</span>', '<span class="btn">Review</span>', verdict="“Approve and merge” has no route")

# (d) the replay needs stored timed state transitions: Planned
_p24_append_d("flow-replay", "Planned: the replay needs timed state transitions, which v1 does not store.", "Planned")
_p24("flow-replay", "Replay · 18:40 of 41:06", "Replay · 18:40 of 41:06" + _PILL24, verdict="Planned")

# (e) pruning has no retention window yet: preview only
_p24("flow-artifact-pruned", "can be pruned after 30 days, and the artifact says", "can be pruned once a retention window exists (v1 has none yet: the 30 days here is an example), and the artifact says", where="d", verdict="no retention window in v1")
_p24_append_d("flow-artifact-pruned", "Preview only: no retention window yet.", "preview only")
_p24("flow-artifact-pruned", "Artifact pruned · hash kept", "Artifact pruned · hash kept" + '<span class="cwpv">Preview only: no retention window yet</span>', verdict="preview only", count=1)

_p24("flow-artifact-pruned", "Large artifacts (logs, screenshots) can be pruned after 30 days. The hash stays", "Large artifacts (logs, screenshots) can be pruned once a retention window exists; v1 has none yet. The hash stays", verdict="no retention window in v1")
_p24("flow-artifact-pruned", "<b>Wed 28 Oct 2026, after 30 days</b>", "<b>Wed 28 Oct 2026 (example)</b>", verdict="the 30 days is an example: no retention window in v1")

# nothing may keep the retired wording
for _g, _id, _t, _d, _s in SECTIONS:
    if _id.startswith(("needsyou-", "flow-")):
        _all = _plain(_s)
        for _bad in ("Approve for this crew", "3 workers are running", "Approve and merge"):
            assert _bad not in _all, ("crew_part24: left", _id, _bad, _all[max(0, _all.find(_bad) - 120):_all.find(_bad) + 120])
for _g, _id, _t, _d, _s in SECTIONS:
    if _id.startswith("needsyou-") and _id not in ("needsyou-budget",):
        assert 'class="nyi hi"' not in _s and 'class="ln amb"' not in _s, ("crew_part24: amber row left", _id)

try:
    import os
    os.makedirs("/tmp/needsyou-flow", exist_ok=True)
    open("/tmp/needsyou-flow/changes.json", "w", encoding="utf-8").write(json.dumps(P24_LOG, ensure_ascii=False))
except OSError:
    pass

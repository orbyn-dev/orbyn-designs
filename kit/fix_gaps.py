"""Engineer Designs: the gaps the screens that use the new service data left open.
Orbyn Engineering 2, 2026-11-08.
1. Task page with no webhook address yet: s-x-task-webhook-none ('No webhook address yet.' + primary Create address).
2. Empty Runs list: s-x-task-history-empty ('No runs yet.' + 'Runs appear here after the task first runs.').
3. Providers: 'Review N' opens Agent history import; a lower-bound count reads 'Review 12+' (s-providers).
4. Worktree size as a lower bound: 'at least 310 MB' (s-x-maint-delete); count alone when no size is known (s-x-worktrees-cleanup).
5. Startup: startup-failed-other ('Orbyn couldn’t start', the service's reason, Show log / Try again / Quit).
6. Run notification toasts: s-x-task-notify ('Task “Nightly review” finished.' / 'failed.' with View).
7. Webhook delivery answers can only be '202 Accepted' or '200 <run status>'; the Runs tab keeps Refused/Skipped from run history.
Runs after fix_dialogs2, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _after, _ic, _p_append, _sec, _toc


def _match_end(s, start):
    """Index just after the </div> that closes the <div opening at s[start]."""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", s[start:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return start + m.end()
    raise ValueError("unbalanced div")


def _clone(e, base_id, new_id, h2, p):
    s = _sec(e, base_id).group(0)
    s = s.replace('<section id="%s">' % base_id, '<section id="%s">' % new_id, 1)
    s = re.sub(r"<h2>[^<]*</h2><p>[^<]*</p>", lambda k: "<h2>%s</h2><p>%s</p>" % (h2, p), s, count=1)
    return s


def _count_screens(e):
    cnt = e.count("<section id=")
    return re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % cnt, e)


def fix(e):
    # 1. No webhook address yet ---------------------------------------------------------------
    if 'id="s-x-task-webhook-none"' not in e:
        s = _clone(e, "s-x-task-webhook", "s-x-task-webhook-none", "Settings · Scheduled tasks: a task with no webhook address yet",
                   "Before an address exists the Webhook section says so and offers one primary button, Create address. After creating, the full address shows once with Copy "
                   "(see s-x-task-webhook-created); Regenerate address appears only when an address exists. With no address there can be no deliveries yet.")
        s, n = re.subn(r'<div class="srow"><div class="lab2"><b>Webhook address</b>.*?Regenerate address</span></div>',
                       '<div class="srow"><div class="lab2"><b>Webhook address</b><small>No webhook address yet.</small></div><span class="btn sm">Create address</span></div>',
                       s, count=1, flags=re.S)
        assert n == 1
        k = s.index('Webhook deliveries</div>')
        t0 = s.index('<div class="tbl">', k)
        t1 = _match_end(s, t0)
        s = (s[:t0] + '<div class="t3" style="font-size:12.5px;padding:6px 0">No deliveries yet.</div>' + s[t1:])
        e = _after(e, "s-x-task-webhook", s)
        e = _toc(e, "s-x-task-webhook", "s-x-task-webhook-none", "Task: no webhook address yet")

    # 2. Empty Runs list ----------------------------------------------------------------------
    if 'id="s-x-task-history-empty"' not in e:
        s = _clone(e, "s-x-task-history", "s-x-task-history-empty", "Settings · Scheduled tasks: a task, Runs tab with no runs",
                   "A task that has never run shows its Runs tab with one quiet empty state: “No runs yet.” and a muted line saying when runs appear. Run now starts the first one outside the schedule.")
        t0 = s.index('<div class="tbl">')
        t1 = _match_end(s, t0)
        s = (s[:t0] + '<div style="padding:26px 0;text-align:center"><b style="font-weight:500;color:var(--t1)">No runs yet.</b><br>'
             '<span class="t3" style="font-size:12.5px">Runs appear here after the task first runs.</span></div>' + s[t1:])
        s = s.replace('<div class="t3" style="font-size:12px;padding:8px 0 0">Last 50 runs</div>', "")
        e = _after(e, "s-x-task-history", s)
        e = _toc(e, "s-x-task-history", "s-x-task-history-empty", "Task: Runs tab, no runs")

    # 3. Providers: Review N and the lower bound ---------------------------------------------------
    e = e.replace('<span class="ghost sm">Review 18</span>', '<span class="ghost sm">Review 12+</span>')
    e = _p_append(e, "s-providers",
                  "Review N opens Agent history import. When the service could count the native sessions only in part, the count reads “Review 12+” (shown here); an exact count reads “Review 12”.")

    # 4. Worktree size as a lower bound --------------------------------------------------------------
    e = e.replace("<b>2 · 310 MB</b>", "<b>2 · at least 310 MB</b>")
    e = _p_append(e, "s-x-maint-delete",
                  "When the service measured a large worktree only in part, the size reads “at least 310 MB”; when no size is known the row shows the count alone.")
    m = _sec(e, "s-x-worktrees-cleanup")
    e = e[:m.start()] + m.group(0).replace('<span class="t3">1 · 0.7 GB</span>', '<span class="t3">1</span>', 1) + e[m.end():]
    e = _p_append(e, "s-x-worktrees-cleanup", "The settled-worktrees column shows the count and the size; when no size is known (the orbyn-planner row) it shows the count alone, and a size measured only in part reads “at least”.")

    # 5. Startup failure for any other reason -------------------------------------------------------
    if 'id="startup-failed-other"' not in e:
        s = _clone(e, "startup-failed", "startup-failed-other", "The service didn’t start",
                   "When the service fails to start for any reason other than “restarted once and stopped again”, the startup page says so and gives the reason the service reported, one muted line. "
                   "Show log opens the service log, Try again starts it once more, Quit closes the app. startup-failed is the special case after the one automatic restart.")
        s = s.replace("Orbyn restarted once and stopped again", "Orbyn couldn’t start", 1)
        s = s.replace("The service keeps stopping, so Orbyn can’t open.",
                      "The service didn’t start.</span><span class=\"t3\" style=\"font-size:12.5px\">Port 5173 is already in use.", 1)
        e = _after(e, "startup-failed", s)
        e = _toc(e, "startup-failed", "startup-failed-other", "Startup: the service didn’t start")

    # 6. Run notification toasts ------------------------------------------------------------------------
    if 'id="s-x-task-notify"' not in e:
        s = ('<section id="s-x-task-notify"><h2>Scheduled tasks: run notification</h2><p>With “Notify when a run finishes or fails” on, a finished or failed run shows a toast while the app is open, '
             'with a View action that opens the run; when the app is closed the same text arrives as an operating-system notification. A failure uses the failed mark, not a loud banner.</p>'
             '<div class="app" style="height:auto;grid-template-rows:auto;padding:28px;display:flex;gap:28px;justify-content:center"><div style="display:flex;flex-direction:column;gap:10px;width:420px">'
             '<div class="toast static"><svg class="ic sm"><use href="#i-check"/></svg><span>Task “Nightly review” finished.</span><span class="ghost sm" style="margin-left:auto">View</span></div>'
             '<div class="toast static"><span class="fail"><svg class="ic sm"><use href="#i-x"/></svg></span><span>Task “Nightly review” failed.</span><span class="ghost sm" style="margin-left:auto">View</span></div>'
             '</div></div></section>')
        e = _after(e, "toasts", s)
        e = _toc(e, "toasts", "s-x-task-notify", "Scheduled tasks: run notification")

    # 7. Webhook delivery answers ------------------------------------------------------------------------------
    for sid in ("s-x-task-history-deliveries", "s-x-task-webhook", "s-x-task-webhook-created", "s-x-task-webhook-none", "s-x-task-history"):
        m = _sec(e, sid)
        s = m.group(0).replace('<span class="pillx amber">429 Skipped</span>', '<span class="pillx ">200 Skipped</span>') \
                      .replace('<span class="pillx red">401 Refused</span>', '<span class="pillx red">200 Failed</span>')
        e = e[:m.start()] + s + e[m.end():]
    e = _p_append(e, "s-x-task-history-deliveries",
                  "A delivery’s answer is “202 Accepted” when the run starts, or “200” with the run’s status (for example “200 Skipped”). Refused and Skipped runs also appear in the Runs tab, from run history, which is separate.")

    e = _count_screens(e)
    return e

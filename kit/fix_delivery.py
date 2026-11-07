"""Engineer Designs: delivery outcome words, the tab bar on a task with no webhook address,
the cleanup preview that is not per project, and the closed-app notification (Planned).
Orbyn Engineering 2, 2026-11-08.
1. Webhook delivery answers: '202 Accepted' or '200 <outcome>', outcome = Bad signature, Filtered out,
   Duplicate, Stale, Disabled, Failed. Legend frame s-x-task-deliveries-outcomes.
2. s-x-task-webhook-none keeps the Runs and Webhook deliveries tabs; Create address stays the primary (filled) button.
3. s-x-worktrees-cleanup: no per-project settled column (the preview is one total).
4. s-x-task-notify, s-tasks: no notification while the app is closed (Planned).
Runs after fix_gaps, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _after, _sec, _toc
from fix_gaps import _clone, _count_screens, _match_end

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
OLD_COLS = "grid-template-columns:minmax(0,1fr) 300px 110px 100px"
NEW_COLS = "grid-template-columns:minmax(0,1fr) 250px 150px 100px"
OUTCOMES = [
    ("200 Bad signature", "", "The signature didn’t match. Nothing ran."),
    ("200 Filtered out", "", "The event didn’t match this task’s filter. Nothing ran."),
    ("200 Duplicate", "", "Already received. Nothing ran twice."),
    ("200 Stale", "", "Too old to run. Nothing ran."),
    ("200 Disabled", "", "The task or its webhook is off. Nothing ran."),
    ("200 Failed", "red", "Accepted, but the run failed."),
]


def _sub_sec(e, sid, fn):
    m = _sec(e, sid)
    return e[:m.start()] + fn(m.group(0)) + e[m.end():]


def fix(e):
    # 1. Delivery outcome words ---------------------------------------------------------------------
    for sid in ("s-x-task-history-deliveries", "s-x-task-webhook", "s-x-task-webhook-created"):
        e = _sub_sec(e, sid, lambda s: s.replace(OLD_COLS, NEW_COLS)
                     .replace('<span class="pillx ">200 Skipped</span>', '<span class="pillx ">200 Filtered out</span>'))
    e = _sub_sec(e, "s-x-task-history-deliveries", lambda s: s.replace(
        "or “200” with the run’s status (for example “200 Skipped”).",
        "or “200” with what happened: Bad signature, Filtered out, Duplicate, Stale, Disabled or Failed (see s-x-task-deliveries-outcomes)."))
    if 'id="s-x-task-deliveries-outcomes"' not in e:
        s = _clone(e, "s-x-task-webhook", "s-x-task-deliveries-outcomes", "Settings · Scheduled tasks: what a delivery’s answer means",
                   "The answer sent back to the sender is “202 Accepted” when the run starts, or “200” plus one of six outcomes. Failed uses the failed mark; the rest are neutral. "
                   "These are the webhook’s answers; run outcomes such as Refused and Skipped in the Runs tab come from run history and are separate.")
        a = s.index('<div class="grp" style="padding:8px 0 2px">Webhook</div>')
        b = _match_end(s, s.index('<div class="tbl">', a))
        cols = "grid-template-columns:190px minmax(0,1fr)"
        rows = '<div class="tr" style="%s"><span><span class="pillx ">202 Accepted</span></span><span class="t2">The run started.</span></div>' % cols
        for word, cls, meaning in OUTCOMES:
            rows += '<div class="tr" style="%s"><span><span class="pillx %s">%s</span></span><span class="t2">%s</span></div>' % (cols, cls, word, meaning)
        legend = ('<div class="grp" style="padding:8px 0 2px">Delivery answers</div><div class="tbl"><div class="tr h" style="%s"><span>Answer</span><span>Meaning</span></div>%s</div>'
                  % (cols, rows))
        s = s[:a] + legend + s[b:]
        e = _after(e, "s-x-task-history-deliveries", s)
        e = _toc(e, "s-x-task-history-deliveries", "s-x-task-deliveries-outcomes", "Task: delivery answers")

    # 2. No address yet keeps the tabs ---------------------------------------------------------------
    def none(s):
        if "Create an address to receive them." in s:
            return s
        old = '<div class="grp" style="padding:12px 0 6px">Webhook deliveries</div><div class="t3" style="font-size:12.5px;padding:6px 0">No deliveries yet.</div>'
        assert old in s
        new = ('<div style="padding:8px 0 10px"><span class="segx"><span>Runs</span><span class="on">Webhook deliveries</span></span></div>'
               '<div style="padding:6px 0"><span class="t3" style="font-size:12.5px">No deliveries yet.</span><br>'
               '<span class="t3" style="font-size:12px">Create an address to receive them.</span></div>')
        s = s.replace(old, new, 1)
        return re.sub(r"(<h2>[^<]*</h2><p>)([^<]*)(</p>)", lambda k: k.group(1) + k.group(2) +
                      " The Runs and Webhook deliveries tabs stay, so a manual Run now still shows in Runs. Create address is the primary (filled) button." + k.group(3), s, count=1)
    e = _sub_sec(e, "s-x-task-webhook-none", none)

    # 3. Cleanup preview is not per project -------------------------------------------------------------
    def cleanup(s):
        if "isn’t per project" in s:
            return s
        s = s.replace("<span>Settled worktrees</span>", "", 1)
        s = re.sub(r'(<span>orbyn-[a-z-]+</span>)<span><span class="t3">[^<]*</span></span>', r"\1", s)
        s = s.replace("grid-template-columns:minmax(0,1fr) 130px 230px", "grid-template-columns:minmax(0,1fr) 230px")
        s = re.sub(r" The settled-worktrees column shows the count and the size;[^<]*?reads “at least”\.", "", s)
        return re.sub(r"(<h2>[^<]*</h2><p>)([^<]*)(</p>)", lambda k: k.group(1) + k.group(2) +
                      " The preview isn’t per project: it shows one total in the Delete settled worktrees dialog (data-gated)." + k.group(3), s, count=1)
    e = _sub_sec(e, "s-x-worktrees-cleanup", cleanup)

    # 4. No notification while the app is closed (Planned) -------------------------------------------------
    sentence = (" While the app is closed there is no notification: " + PLANNED + " it needs a background runner in the desktop app. "
                "With the app open but not focused, the system notice uses the thread-notification path.")

    def notify(s):
        if "thread-notification path" in s:
            return s
        s = s.replace("; when the app is closed the same text arrives as an operating-system notification.", ".", 1)
        return re.sub(r"(<h2>[^<]*</h2><p>)([^<]*)(</p>)", lambda k: k.group(1) + k.group(2) + sentence + k.group(3), s, count=1)
    e = _sub_sec(e, "s-x-task-notify", notify)

    def tasks(s):
        if "thread-notification path" in s:
            return s
        dup = "Running tasks while the app is closed is Planned until the desktop app has a background runner, so it is not drawn."
        s = s.replace(dup + " " + dup, dup, 1)
        return re.sub(r"(<h2>[^<]*</h2><p>)([^<]*)(</p>)", lambda k: k.group(1) + k.group(2) +
                      " Notify when a run finishes or fails shows a toast while the app is open." + sentence + k.group(3), s, count=1)
    e = _sub_sec(e, "s-tasks", tasks)

    return _count_screens(e)

"""Engineer Designs: branch naming modes, per-process Stop and the combined task page, for Orbyn Engineering 2 (2026-11-07).
Runs after fix_welcome, on the final HTML. Idempotent: every step checks for its own marker first.
1. Worktrees: Branch naming has three modes (Static, From the thread, Custom); Branch name instructions shows only with Custom;
   Branch prefix drops the trailing '/' and says one is added.
2. Diagnostics: no service-wide Stop process. A Processes list (engines, dev servers) with a Stop on each row; the confirm is per row.
   New frame s-x-maint-processes-empty.
3. Scheduled tasks: a task opens ONE page (Run now, Edit, schedule, webhook, and Runs | Webhook deliveries tabs). No History button."""
import re


def _span(e, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), e, re.S)
    return (m.start(), m.end()) if m else None


def _sub(e, sid, fn):
    a, b = _span(e, sid)
    return e[:a] + fn(e[a:b]) + e[b:]


def _balanced(s, start, tag="div"):
    """end index (exclusive) of the <tag> element that opens at s[start]."""
    depth = 0
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    raise ValueError("unbalanced")


def _remove_srow(sec, label):
    i = sec.find('<div class="srow"><div class="lab2"><b>%s</b>' % label)
    if i < 0:
        return sec
    return sec[:i] + sec[_balanced(sec, i):]


def _note(sec, text, after=None):
    """append text to the section's first paragraph."""
    return re.sub(r'(<section id="[^"]+"><h2>[^<]*</h2><p>)([^<]*)(</p>)', lambda m: m.group(1) + m.group(2) + " " + text + m.group(3), sec, count=1)


# ---------------------------------------------------------------- 1. branch naming
_MODES = ["Static", "From the thread", "Custom"]
_DESC = {"Static": "The prefix plus a fixed name.", "From the thread": "Named from the thread automatically.", "Custom": "Named using your branch name instructions."}


def _seg(sel):
    return '<span class="segx">' + "".join('<span%s>%s</span>' % (' class="on"' if m == sel else "", m) for m in _MODES) + '</span>'


def _naming(sec, sel):
    if "Named from the thread automatically." in sec:
        return sec
    sec = re.sub(r'<span class="segx"><span class="on">From the thread title</span><span>Random</span></span>', _seg(sel), sec, count=1)
    sec = sec.replace('<div class="lab2"><b>Branch naming</b></div>', '<div class="lab2"><b>Branch naming</b><small>%s</small></div>' % _DESC[sel], 1)
    sec = sec.replace('<span class="tin mono" style="width:140px">feat/</span>', '<span class="tin mono" style="width:140px">orbyn</span>', 1)
    sec = sec.replace("<small>Added in front of every branch Orbyn creates</small>",
                      "<small>Added in front of every branch Orbyn creates. A / is added after the prefix, so orbyn gives orbyn/fix-login.</small>", 1)
    if sel != "Custom":
        sec = _remove_srow(sec, "Branch name instructions")
    return sec


_MODE_NOTE = ("Branch naming has three modes: Static (the prefix plus a fixed name), From the thread (named from the thread automatically) and Custom "
              "(named using your branch name instructions). Branch name instructions appears only when Custom is selected. %s "
              "Branch prefix has no trailing slash; a / is added after it.")


def _step_naming(e):
    e = _sub(e, "s-worktrees", lambda s: _note(_naming(s, "From the thread"), _MODE_NOTE % "This frame shows From the thread, so the instructions row is hidden.") if "Branch naming has three modes" not in s else s)
    e = _sub(e, "s-x-worktrees-new", lambda s: _note(_naming(s, "Custom"), _MODE_NOTE % "This frame shows Custom selected, with its instructions.") if "Branch naming has three modes" not in s else s)
    # the legend frame draws the prefix row as an example
    def legend(s):
        s = s.replace('<span class="tin mono" style="width:140px">feat/</span>', '<span class="tin mono" style="width:140px">orbyn</span>')
        return s
    e = _sub(e, "s-x-inherit", legend)
    return e


# ---------------------------------------------------------------- 2. processes
def _procs(rows):
    head = '<div class="grp" style="padding:8px 0 4px">Processes</div>'
    if not rows:
        return head + '<div class="card" style="gap:4px;margin-bottom:10px"><span class="t3">No running processes.</span></div>'
    cols = "minmax(0,1fr) 110px 100px 60px"
    body = "".join(
        '<div class="tr" style="grid-template-columns:%s"><span><b style="font-weight:500">%s</b> <span class="t3" style="font-size:12px">· %s</span></span>'
        '<span><span class="pillx">%s</span></span><span class="t3">%s</span><span><span class="ghost sm">Stop</span></span></div>' % ((cols,) + r) for r in rows)
    return head + '<div class="tbl" style="margin-bottom:6px">%s</div>' % body


_ROWS = [("Codex", "Fix login redirect", "Engine", "1 h 12 min"), ("localhost:5173", "orbyn-engineering", "Dev server", "38 min")]
_STOP_BTN = '<span class="ghost sm" style="color:var(--red)">Stop process</span>'
_ANCHOR = '<div class="srow"><div class="lab2"><b>Recent problems</b>'


def _diag(sec, rows):
    sec = sec.replace(_STOP_BTN, "")
    if "Processes</div>" not in sec and _ANCHOR in sec:
        sec = sec.replace(_ANCHOR, _procs(rows) + _ANCHOR, 1)
    return sec


def _step_processes(e):
    e = _sub(e, "s-x-maint-diagnostics", lambda s: _diag(s, _ROWS))
    e = _sub(e, "s-x-maint-repair-confirm", lambda s: _diag(s, _ROWS))
    e = _sub(e, "s-x-maint-stop-confirm", lambda s: _diag(s, _ROWS))
    e = _sub(e, "s-x-maint-diagnostics", lambda s: s.replace(
        "Repair database and Stop process are buttons in the card footer; each asks again in a dialog, and Stop process is red.",
        "Repair database is a button in the card footer and asks again in a dialog. Below the card, Processes lists the engines and dev servers the app started; each row has its own Stop, which asks first and uses the red button. The service can’t stop itself, so there is no service-wide stop."))
    e = _sub(e, "s-x-maint-stop-confirm", lambda s: s.replace("Stop process asks first and uses the red button. Cancel has focus.",
                                                          "Stop on a process row asks first and uses the red button. Cancel has focus. The text names the process and says what happens: it stops now, and threads that use it end their current turn.")
             .replace("<h4>Stop the Orbyn service?</h4><p>Running agents will be stopped. It restarts when you reopen Orbyn.</p>", "<h4>Stop Codex?</h4><p>It stops now. Threads that use it end their current turn.</p>")
             .replace('<span class="danger">Stop process</span>', '<span class="danger">Stop</span>'))
    if 'id="s-x-maint-processes-empty"' not in e:
        a, b = _span(e, "s-x-maint-diagnostics")
        sec = e[a:b]
        sec = sec.replace('<section id="s-x-maint-diagnostics">', '<section id="s-x-maint-processes-empty">', 1)
        sec = re.sub(r"<h2>[^<]*</h2><p>[^<]*</p>", "<h2>Settings · Maintenance: no running processes</h2><p>When the app has started nothing, the Processes list says “No running processes.” and nothing else.</p>", sec, count=1)
        i = sec.index('<div class="grp" style="padding:8px 0 4px">Processes</div>')
        j = sec.index(_ANCHOR)
        sec = sec[:i] + _procs([]) + sec[j:]
        c = _span(e, "s-x-maint-stop-confirm")[1]
        e = e[:c] + "\n" + sec + e[c:]
        k = e.index('<a href="#s-x-maint-stop-confirm">')
        k = e.index("</a>", k) + 4
        e = e[:k] + '<a href="#s-x-maint-processes-empty">Settings · Maintenance: no running processes</a>' + e[k:]
    return e


# ---------------------------------------------------------------- 3. the task page
def _task_pane(src_pane, tab):
    def tbl(h):
        i = h.index('<div class="tbl">')
        return h[i:_balanced(h, i)]
    runs = tbl(src_pane["runs"])
    deliv = tbl(src_pane["deliveries"])
    back = '<span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm"><use href="#i-left"/></svg>Scheduled tasks</span>'
    ph = ('<div class="ph">%s<h3 style="font-size:18px">Update dependencies</h3><div class="acts"><span class="ghost">Edit</span>'
          '<span class="btn"><svg class="ic sm"><use href="#i-play"/></svg>Run now</span></div></div>') % back
    card = ('<div class="card" style="gap:4px;margin-bottom:6px"><div class="kv"><span>When</span><b>Mondays at 07:00 · next Mon 9 Nov</b></div>'
            '<div class="kv"><span>Project</span><b>orbyn-planner</b></div>'
            '<div class="kv"><span>Prompt</span><b style="font-weight:400">Update dependencies, run the tests and open a pull request.</b></div></div>')
    hook = ('<div class="grp" style="padding:8px 0 2px">Webhook</div>'
            '<div class="srow"><div class="lab2"><b>Webhook address</b><small>Anyone with this address can start the task. Keep it private.</small></div>'
            '<span class="tin mono" style="width:250px">https://orbyn.local/hooks/ab12…f9</span><span class="ghost sm"><svg class="ic sm"><use href="#i-copy"/></svg>Copy</span><span class="ghost sm">Regenerate</span></div>'
            '<div class="srow"><div class="lab2"><b>From</b><small>Where calls are expected to come from</small></div><span class="tin mono" style="width:250px">github.com</span></div>')
    if tab == "runs":
        tail = '<div style="padding:8px 0 10px"><span class="segx"><span class="on">Runs</span><span>Webhook deliveries</span></span></div>' + runs
    elif tab == "deliveries":
        tail = '<div style="padding:8px 0 10px"><span class="segx"><span>Runs</span><span class="on">Webhook deliveries</span></span></div>' + deliv
    else:
        tail = '<div class="grp" style="padding:12px 0 6px">Webhook deliveries</div>' + deliv
    return '<div class="r">' + ph + '<div class="pad" style="gap:0px">' + card + hook + tail + '</div></div>'


def _replace_r(sec, pane):
    i = sec.index('<div class="r">')
    return sec[:i] + pane + sec[_balanced(sec, i):]


_TITLES = {
    "s-x-task-history": ("Settings · Scheduled tasks: run history", "Settings · Scheduled tasks: a task, Runs tab"),
    "s-x-task-history-deliveries": ("Settings · Scheduled tasks: history, webhook deliveries", "Settings · Scheduled tasks: a task, Webhook deliveries tab"),
    "s-x-task-webhook": ("Settings · Scheduled tasks: webhook", "Settings · Scheduled tasks: a task, as it ships today"),
}
_NOTES = {
    "s-x-task-history": "A task opens one page, reached by clicking its row in Scheduled tasks: Run now and Edit in the header, the schedule and prompt, the webhook address, and below them two tabs, Runs and Webhook deliveries. This frame shows the Runs tab: every run newest first, how long it took and how it ended; a run opens the thread it made. Run now starts one outside the schedule. Build note: until the service has run history, Runs is hidden (data-gated) and the page shows the webhook deliveries as a plain list with no tabs (see the last frame of this group). There is no separate History button.",
    "s-x-task-history-deliveries": "The Webhook deliveries tab of the task page: what arrived at the task’s webhook address, with the answer sent back, and Open thread when it started a run. Runs is added next to it when the service has run history.",
    "s-x-task-webhook": "The task page as it ships today, before the service has run history: the same header, schedule and webhook sections, and Webhook deliveries as a plain list with no tabs. The webhook address is secret: Copy copies it, Regenerate makes a new one and the old one stops working. The From field is hidden until the service provides it (data-gated). A task is reached by clicking its row in Scheduled tasks; there is no separate History button.",
}


def _step_tasks(e):
    if "a task, as it ships today" in e:
        return e
    src = {}
    for k, key in (("s-x-task-history", "runs"), ("s-x-task-history-deliveries", "deliveries")):
        a, b = _span(e, k)
        src[key] = e[a:b]
    pane_src = {"runs": src["runs"][src["runs"].index('<div class="r">'):], "deliveries": src["deliveries"][src["deliveries"].index('<div class="r">'):]}
    for sid, tab in (("s-x-task-history", "runs"), ("s-x-task-history-deliveries", "deliveries"), ("s-x-task-webhook", "today")):
        def fn(sec, sid=sid, tab=tab):
            sec = _replace_r(sec, _task_pane(pane_src, tab))
            old, new = _TITLES[sid]
            sec = sec.replace("<h2>%s</h2>" % old, "<h2>%s</h2>" % new, 1)
            sec = re.sub(r'(<section id="%s"><h2>[^<]*</h2><p>)[^<]*(</p>)' % re.escape(sid), lambda m: m.group(1) + _NOTES[sid] + m.group(2), sec, count=1)
            return sec
        e = _sub(e, sid, fn)
        old, new = _TITLES[sid]
        e = e.replace('<a href="#%s">%s</a>' % (sid, old), '<a href="#%s">%s</a>' % (sid, new), 1)
    # the task list: a row opens the task page; no History button
    e = e.replace('<span class="ghost sm">History</span>', "")
    e = _sub(e, "s-x-tasks-list", lambda s: s.replace("History opens the run history; Edit opens the task.", "Clicking a row opens the task page (Run now, the webhook address, what ran); Edit opens the edit dialog."))
    return e


def fix(e):
    e = _step_naming(e)
    e = _step_processes(e)
    e = _step_tasks(e)
    n = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % n, e)
    return e, {"sections": n}

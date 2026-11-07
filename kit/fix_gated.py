"""Post-build step: data-gated settings are real, webhook address, From on deliveries, task defaults,
run outcomes, archive tooltip, desktop startup states. Idempotent; patches artifacts/engineer-designs.html."""
import re, sys, pathlib

def sec_span(s, i):
    a = s.find('<section id="%s"' % i)
    if a < 0:
        raise SystemExit('missing section ' + i)
    b = s.find('</section>', a) + len('</section>')
    return a, b

def edit(s, i, fn):
    a, b = sec_span(s, i)
    return s[:a] + fn(s[a:b]) + s[b:]

def must(t, old, new, count=1):
    if old not in t:
        raise SystemExit('pattern not found: ' + old[:80])
    return t.replace(old, new, count)

def maybe(t, old, new):
    return t.replace(old, new) if old in t else t

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36 build-bot'
UA80 = UA[:80].rstrip() + '…'

def from_cell(who, tip=False):
    t = '<span class="t3" title="As reported by the sender">From %s</span>' % who
    if tip:
        t += '<br><span class="tipx" style="margin-top:4px">As reported by the sender</span>'
    return '<span>' + t + '</span>'

def webhook(t):
    t = maybe(t, '<span class="tin mono" style="width:250px">https://orbyn.local/hooks/ab12…f9</span><span class="ghost sm"><svg class="ic sm"><use href="#i-copy"/></svg>Copy</span><span class="ghost sm">Regenerate</span>',
              '<span class="tin mono" style="width:250px">Configured · /hooks/ab12…</span><span class="ghost sm">Regenerate address</span>')
    t = re.sub(r'<div class="srow"><div class="lab2"><b>From</b><small>Where calls are expected to come from</small></div><span class="tin mono" style="width:250px">github.com</span></div>', '', t)
    t = t.replace('minmax(0,1fr) 120px 110px 100px', 'minmax(0,1fr) 300px 110px 100px')
    t = maybe(t, '<span>Received</span><span>From</span>', '<span>Received</span><span>Sent by</span>')
    rows = t.split('<div class="tr" style="grid-template-columns:minmax(0,1fr) 300px 110px 100px">')
    if len(rows) > 1 and 'As reported by the sender' not in t:
        out = [rows[0]]
        names = ['GitHub', 'GitLab', None]
        for n, r in enumerate(rows[1:]):
            r = re.sub(r'<span><span class="t3">(github\.com|unknown)</span></span>',
                       lambda m: from_cell(names[n] if names[n] else UA80, tip=(n == 0)), r, count=1)
            out.append(r)
        t = '<div class="tr" style="grid-template-columns:minmax(0,1fr) 300px 110px 100px">'.join(out)
    return t

def notes_webhook(t):
    t = re.sub(r'The webhook address is secret: Copy copies it, Regenerate makes a new one and the old one stops working\. The From field is hidden until the service provides it \(data-gated\)\.',
               'The stored address is never shown again: the page says “Configured” with the start of the address, and Regenerate address makes a new one (the old one stops working). Copy exists only at the moment of creation (see s-x-task-webhook-created). Each delivery shows “From …” as muted text with the tooltip “As reported by the sender”: it is what the sender claims, not proof.', t)
    t = t.replace('the webhook address, and below them', 'the webhook address, and below them')
    return t

def history(t):
    t = webhook(t)
    t = re.sub(r'<div class="grp" style="padding:8px 0 2px">Webhook</div><div class="srow"><div class="lab2"><b>Webhook address</b>.*?Regenerate address</span></div>', '', t, count=1, flags=re.S)
    t = t.replace('the schedule and prompt, the webhook address, and below them', 'the schedule and prompt, the webhook section (collapsed in this frame so all eight outcomes fit; see s-x-task-webhook), and below them')
    t = re.sub(r' Build note: until the service has run history, Runs is hidden \(data-gated\) and the page shows the webhook deliveries as a plain list with no tabs \(see the last frame of this group\)\.', ' Run history is kept for the last 50 runs.', t)
    return t

def deliveries(t):
    t = webhook(t)
    t = t.replace(' Runs is added next to it when the service has run history.', ' Each row’s From line is what the sender claims, not proof; the tooltip says “As reported by the sender”. For a sender it does not recognise, the sender’s user agent is shown cut to 80 characters with an ellipsis.')
    return t

RUNS = [
 ('Mon 9 Nov 07:00', '—', 'Queued', '', ''),
 ('Mon 2 Nov 07:00', '6 min', 'Running', 'blue', 'spin'),
 ('Mon 26 Oct 07:00', '9 min', 'Completed', '', 'check'),
 ('Mon 19 Oct 07:00', '4 min', 'Failed', 'red', ''),
 ('Mon 12 Oct 07:00', '2 min', 'Cancelled', '', ''),
 ('Mon 5 Oct 07:00', '11 min', 'Interrupted', 'amber', ''),
 ('Mon 28 Sep 07:00', '—', 'Refused', '', 'Refused: webhook answer 401'),
 ('Mon 21 Sep 07:00', '—', 'Skipped', '', 'Skipped: limit window 92% used'),
]

def runs_rows():
    cols = 'minmax(0,1fr) 100px 250px 120px'
    h = '<div class="tr h" style="grid-template-columns:%s"><span>Started</span><span>Took</span><span>Result</span><span></span></div>' % cols
    rows = []
    for st, took, res, cls, extra in RUNS:
        icon = '<svg class="ic sm"><use href="#i-check"/></svg>' if extra == 'check' else ('<i class="spin"></i>' if extra == 'spin' else '')
        reason = ''
        if extra.startswith(('Refused:', 'Skipped:')):
            reason = ' <span class="t3" style="font-size:12px">· %s</span>' % extra.split(': ', 1)[1]
        pill = '<span class="pillx %s">%s%s</span>%s' % (cls, icon, res, reason)
        act = '<span class="ghost sm">Open thread</span>' if res in ('Completed', 'Failed', 'Cancelled', 'Interrupted', 'Running') else ''
        rows.append('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span><span class="t3">%s</span></span><span>%s</span><span>%s</span></div>' % (cols, st, took, pill, act))
    foot = '<div class="t3" style="font-size:12px;padding:8px 0 0">Last 50 runs</div>'
    return '<div class="tbl">' + h + ''.join(rows) + '</div>' + foot

def runs_table(t):
    a = t.find('<div class="tbl"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 110px 100px 130px"><span>Started</span>')
    if a < 0:
        return t
    # table ends at the closing of the .tbl: find the end by matching the Failed row's last cell
    b = t.find('</div></div></div></div></div></div></div></main>', a)
    # the .tbl block ends right before the page's closing divs
    end = t.rfind('</div></div>', a, b) if b > 0 else -1
    tbl_end = t.find('Failed</span></span><span><span class="ghost sm">Open thread</span></span></div></div>', a)
    if tbl_end < 0:
        raise SystemExit('runs table end not found')
    tbl_end += len('Failed</span></span><span><span class="ghost sm">Open thread</span></span></div></div>')
    return t[:a] + runs_rows() + t[tbl_end:]

def tasks_list(t):
    t = re.sub(r'<div class="srow"><div class="lab2"><b>Run tasks while the app is closed</b><small>orbynd keeps running in the background</small></div><span class="tgl on"></span></div>', '', t)
    t = t.replace('<div class="lab2"><b>Skip a run when a limit is near</b></div>',
                  '<div class="lab2"><b>Skip a run when a limit is near</b><small>Waits until a limit window has room (90% used or more). Applies to scheduled and follow-up runs.</small></div>')
    t = t.replace('<div class="lab2"><b>Notify me</b></div><span class="sel">Only when a task needs me<svg class="ic sm"><use href="#i-down"/></svg></span>',
                  '<div class="lab2"><b>Notify when a run finishes or fails</b></div><span class="tgl on"></span>')
    t = t.replace('Defaults for scheduled tasks; the tasks themselves live on their own page.', 'Defaults for scheduled tasks; the tasks themselves live on their own page. Running tasks while the app is closed is Planned until the desktop app has a background runner, so it is not drawn.')
    t = t.replace('New task and the defaults above it share this page.', 'New task and the defaults above it share this page. Running tasks while the app is closed is Planned until the desktop app has a background runner, so it is not drawn.')
    return t

def theme(t):
    t = re.sub(r'<div class="srow" style="margin-bottom:6px"><div class="lab2"><b>Theme file</b></div><span class="tin mono" style="width:400px">[^<]*</span></div>', '', t)
    t = t.replace('Edit a theme as a file or token by token.', 'Edit a theme token by token, or import a theme file. Custom colours are kept in the app’s settings, not in a file on disk.')
    return t

def archive(t):
    n = [0]
    def rep(m):
        n[0] += 1
        tip = '<br><span class="tipx" style="margin-top:4px">Add the project back to unarchive</span>' if n[0] == 1 else ''
        return '<span style="display:flex;gap:6px;flex-wrap:wrap"><span class="ghost sm dis" aria-disabled="true">Unarchive</span><span class="ghost sm" style="color:var(--red)">Delete</span></span>' + tip
    a = t.find('<span class="pillx ">Removed</span>')
    if a < 0 or 'Add the project back to unarchive' in t:
        return t
    head, tail = t[:a], t[a:]
    tail = re.sub(r'<span style="display:flex;gap:6px"><span class="ghost sm">Unarchive</span><span class="ghost sm" style="color:var\(--red\)">Delete</span></span>', rep, tail, count=2)
    return head + tail

def gated_conn(t):
    return t.replace(' Hidden in the app until the service reports it (data-gated).', '')

def maint_delete(t):
    t = t.replace('Would delete 3 browser artifacts and 1 log', 'Would delete 3 browser artifacts (48 MB) and 1 log (2 MB)')
    t = t.replace('<div class="kv"><span>Browser artifacts older than 14 days</span><b>3</b></div>', '<div class="kv"><span>Browser artifacts older than 14 days</span><b>3 · 48 MB</b></div>')
    t = t.replace('<div class="kv"><span>Rotated logs older than 7 days</span><b>1</b></div>', '<div class="kv"><span>Rotated logs older than 7 days</span><b>1 · 2 MB</b></div>')
    t = t.replace('<div class="kv"><span>Settled worktrees</span><b>2</b></div>', '<div class="kv"><span>Settled worktrees</span><b>2 · 310 MB</b></div>')
    t = t.replace('Counts come first; sizes are data-gated and are added when the service reports them.', 'Each row shows the count and the size the service reports.')
    t = re.sub(r' Build note: sizes \(for example “Would free 640 MB”\) are data-gated: until the service reports them, the line gives counts only\.', ' The line and the dialog show counts with sizes from the dry run.', t)
    return t

def retention(t):
    t = t.replace('Would delete 3 browser artifacts and 1 log', 'Would delete 3 browser artifacts (48 MB) and 1 log (2 MB)')
    t = re.sub(r' Build note: sizes \(for example “Would free 640 MB”\) are data-gated: until the service reports them, the line gives counts only\.', ' The preview line shows counts and sizes from the dry run.', t)
    return t

def startup_section(i, title, note, body):
    chrome = '<div class="tb"><div class="lights"><i></i><i></i><i></i></div></div>'
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app uni">%s'
            '<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain" style="display:flex;align-items:center;justify-content:center">'
            '<div class="doc" style="max-width:420px;align-items:center;text-align:center;gap:12px">%s</div></main></div></div></div></section>') % (i, title, note, chrome, body)

STARTUP = [
 ('startup-starting', 'Starting Orbyn',
  'The desktop window while the Orbyn service starts. The web page does not exist yet, so this is a plain window with a still ring (a still ring with reduced motion).',
  '<i class="spin" style="width:22px;height:22px"></i><b style="font-weight:500;font-size:18px;color:var(--t1)">Starting Orbyn…</b>'),
 ('startup-restarting', 'Restarting the service at startup',
  'After a crash the desktop app restarts the service once on its own. The window shows this until the service answers, then opens the app where it was.',
  '<i class="spin" style="width:22px;height:22px"></i><b style="font-weight:500;font-size:18px;color:var(--t1)">Restarting the service…</b><span class="t3" style="font-size:13px">Orbyn restarts the service once on its own.</span>'),
 ('startup-failed', 'The service stopped again',
  'After the one automatic restart the service stopped again. Show log opens the service log, Try again starts it once more, Quit closes the app.',
  '<b style="font-weight:500;font-size:18px;color:var(--t1)">Orbyn restarted once and stopped again</b><span class="t3" style="font-size:13px">The service keeps stopping, so Orbyn can’t open.</span><div style="display:flex;gap:8px;margin-top:6px"><span class="ghost">Show log</span><span class="btn">Try again</span><span class="ghost">Quit</span></div>'),
]

def fix(s):
    s = edit(s, 's-x-task-webhook', lambda t: notes_webhook(webhook(t)))
    s = edit(s, 's-x-task-history', lambda t: notes_webhook(runs_table(history(t))))
    s = edit(s, 's-x-task-history-deliveries', lambda t: notes_webhook(deliveries(t)))
    for i in ('s-x-tasks-list', 's-tasks', 's-x-task-edit', 's-x-task-edit-error'):
        s = edit(s, i, tasks_list)
    for i in ('s-x-theme-editor', 's-x-theme-editor-error'):
        s = edit(s, i, theme)
    for i in ('s-archive', 's-x-archive-delete'):
        s = edit(s, i, archive)
    for i in ('conn-compare', 'conn-service-down', 'conn-service-down-files', 'conn-service-down-activity', 'conn-service-down-side', 'conn-service-down-browser', 'conn-service-restart'):
        s = edit(s, i, gated_conn)
    s = edit(s, 's-x-maint-delete', maint_delete)
    s = edit(s, 's-x-maint-retention', retention)
    # new frames
    if 'id="s-x-task-webhook-created"' not in s:
        a, b = sec_span(s, 's-x-task-webhook')
        t = s[a:b]
        c = t.replace('id="s-x-task-webhook"', 'id="s-x-task-webhook-created"', 1)
        c = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Settings · Scheduled tasks: webhook address just created</h2><p>The moment right after creating or regenerating the address: the full address with Copy, and the line “Copy it now. It isn’t shown again.” After this the page shows “Configured · /hooks/<id>…” only.</p>', c, count=1, flags=re.S)
        c = c.replace('<span class="tin mono" style="width:250px">Configured · /hooks/ab12…</span><span class="ghost sm">Regenerate address</span>',
                      '<span class="tin mono" style="width:250px">https://orbyn.local/hooks/ab12…f9</span><span class="ghost sm"><svg class="ic sm"><use href="#i-copy"/></svg>Copy</span>')
        c = c.replace('Anyone with this address can start the task. Keep it private.', 'Copy it now. It isn’t shown again.')
        s = s[:b] + c + s[b:]
    if 'id="startup-starting"' not in s:
        a, b = sec_span(s, 'conn-service-restart')
        s = s[:b] + ''.join(startup_section(*x) for x in STARTUP) + s[b:]
    # contents list and screen count
    def toc(after_id, new):
        nonlocal s
        m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after_id), s)
        links = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in new if 'href="#%s"' % i not in s)
        if m and links:
            s = s[:m.end()] + links + s[m.end():]
    toc('conn-service-restart', [('startup-starting', 'Starting Orbyn'), ('startup-restarting', 'Restarting the service at startup'), ('startup-failed', 'The service stopped again')])
    toc('s-x-task-webhook', [('s-x-task-webhook-created', 'Webhook address just created')])
    n = len(re.findall(r'<section id=', s))
    s = re.sub(r'\b\d{3} screens, each drawn at 1160 by 700', '%d screens, each drawn at 1160 by 700' % n, s, count=1)
    return s

def main(path):
    pathlib.Path(path).write_text(fix(pathlib.Path(path).read_text()))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html')

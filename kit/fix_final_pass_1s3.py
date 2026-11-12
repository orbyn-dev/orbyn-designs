"""Final visual pass, Settings navigation slice 1S3 (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

Defects found by the strict by-eye pass of the 49 frames of slice 1S3:
  D1  s-providers and the four Providers dialogs: a "Limit 86%" amber chip on a Claude Code account (only Codex
      reports a window; amber is Needs you only), and Codex 0.98 where every other frame says 0.166.0.
  D2  s-search: the query "the" listed Code font and Diff view, which do not contain it.
  D3  s-tasks, s-x-tasks-list, s-x-task-edit, s-x-task-edit-error: "a limit window" named no engine; only Codex has one.
  D4  s-x-about, s-x-about-triage-error: no app mark, no Third-party notices or orbyn.dev rows, Agent CLIs different
      from s-about; the triage error frame showed a trimmed page and an in-flow toast.
  D5  s-x-chat-steer: the Send shortcut row was missing between Chat width and While a turn runs.
  D6  s-archive, s-x-archive-delete: the archived threads were two threads that are active in the sidebar; the open
      delete dialog also drew a hover tooltip above its scrim.
  D7  s-x-general-desktop: Screen Recording "Not granted" in amber (nothing is waiting on an answer).
  D8  s-x-general-lists, s-x-general-rows: "details card" (it is the Details popover now); the Rows menu said
      "Open in editor" where the popover row says "Open in an outside editor".
  D9  s-x-history-import: an imported session named like a thread that is already open.
  D10 s-x-instance-editor-args: "Edit Gemini CLI · Work" while the list shows the plain Gemini CLI row.
  D11 s-x-instance-editor-error: the dialog had only two of the four fields of the editor it errors in.
  D12 s-x-keys-issues, s-x-keys-when: no Toggle Changes (diff.toggle) or Toggle Browser (preview.toggle) row.
  D13 s-x-maint-delete: 2 settled worktrees where the Worktrees frames name 4.
  D14 s-x-maint-diagnostics, -diag-copied, -repair-confirm, -stop-confirm, -processes-empty: "2 threads running" with
      one engine process and one running thread in the sidebar; the empty-process frame still said threads run.
  D15 s-x-projects-fallback-other: model id claude-fable-5-1 (current is claude-fable-5-2).
  D16 s-x-projects-remove: 12 threads in the dialog; the project shows 4 threads and 2 archived.
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:90])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


READY = '<span class="pillx "><svg class="ic sm"><use href="#i-check"/></svg>Ready</span>'

# D1 providers: no window on a Claude Code account; one Codex version everywhere
for i in ('s-providers', 's-x-instance-editor', 's-x-instance-editor-args', 's-x-instance-editor-error',
          's-x-provider-add'):
    sub(i, '<span class="pillx amber">Limit 86%</span>', READY)
    sub(i, '<span class="t3">0.98</span>', '<span class="t3">0.166.0</span>')
sub('s-x-provider-add', 'Found at /opt/homebrew/bin/codex · 0.98', 'Found at /opt/homebrew/bin/codex · 0.166.0')

# D2 search results match the query
sub('s-search',
    '<div class="mh2">Settings</div><div class="mi on">Theme<span class="k">Appearance</span></div>'
    '<div class="mi">Code font<span class="k">Appearance</span></div><div class="mi">Diff view<span class="k">Diffs</span></div>'
    '<div class="mh2">Sections</div><div class="mi">Appearance</div>',
    '<div class="mh2">Settings</div><div class="mi on">Theme<span class="k">Appearance</span></div>'
    '<div class="mi">Light theme<span class="k">Appearance</span></div><div class="mi">Dark theme<span class="k">Appearance</span></div>')

# D3 the limit window belongs to Codex
for i in ('s-tasks', 's-x-tasks-list', 's-x-task-edit', 's-x-task-edit-error'):
    sub(i, 'Waits until a limit window has room (90% used or more). Applies to scheduled and follow-up runs.',
        'Waits until Codex’s limit window has room (90% used or more). Engines that report no window are never held. '
        'Applies to scheduled and follow-up runs.')

# D4 About: one page, two states
ABOUT_CARD = ('<div class="card" style="flex-direction:row;align-items:center;gap:14px;margin-bottom:10px">'
              '<span class="mkt" style="width:40px;height:40px;border-radius:9px"><svg class="mk" width="28" height="28" '
              'aria-hidden="true"><use href="#m-eng"/></svg></span><div style="flex:1;min-width:0;display:flex;'
              'flex-direction:column;gap:4px"><div class="kv"><span>Version</span><b>0.42.1</b></div>'
              '<div class="kv"><span>Platform</span><b>macOS 15.2 · Apple silicon</b></div></div></div>')
OLD_CARD = ('<div class="card" style="gap:4px;margin-bottom:10px"><div class="kv"><span>Version</span><b>0.42.1</b></div>'
            '<div class="kv"><span>Platform</span><b>macOS 15.2 · Apple silicon</b></div></div>')
ROW_UPD = ('<div class="srow"><div class="lab2"><b>Check for updates automatically</b><small>Same setting as Background '
           'checks in Maintenance</small></div><span class="tgl on"></span></div>')
ROW_TRIAGE = ('<div class="srow"><div class="lab2"><b>Triage a problem</b><small>Starts a thread with a support playbook '
              'for this version. Nothing is sent until you send it.</small></div><span class="ghost sm">Start triage</span></div>')
ROW_CLI_OLD = ('<div class="srow"><div class="lab2"><b>Agent CLIs</b><small>Versions Orbyn found</small></div>'
               '<span class="ghost sm">Show</span></div>')
ROW_CLI = ('<div class="srow"><div class="lab2"><b>Agent CLIs</b><small>Claude Code 2.1.318 · Codex 0.166.0</small></div>'
           '<span class="ghost sm">Check</span></div>')
ROW_LIC = ('<div class="srow"><div class="lab2"><b>Open-source licences</b><small>The app and the service</small></div>'
           '<span class="ghost sm">View lists</span></div>')
ROW_NOTICES = ('<div class="srow"><div class="lab2"><b>Third-party notices</b><small>Terminal completions use open command '
               'specs (MIT).</small></div><span class="ghost sm">View</span></div>')
ROW_SITE = ('<div class="srow"><div class="lab2"><b>orbyn.dev</b><small>Website, documentation and release notes</small></div>'
            '<span class="ghost sm">Open</span></div>')

sub('s-x-about', OLD_CARD, ABOUT_CARD)
sub('s-x-about', ROW_CLI_OLD, ROW_CLI)
if ROW_NOTICES not in h[span('s-x-about')[0]:span('s-x-about')[1]]:
    sub('s-x-about', ROW_LIC, ROW_LIC + ROW_NOTICES + ROW_SITE)

TOAST_OLD = ('<div class="toast static" role="status" style="margin-top:14px"><svg class="ic sm"><use href="#i-alert"/></svg>'
             'Couldn’t start triage: the service didn’t answer.</div>')
TOAST_NEW = ('<div class="toast" role="status"><svg class="ic sm"><use href="#i-alert"/></svg>'
             'Couldn’t start triage: the service didn’t answer.</div>')
if TOAST_OLD in h[span('s-x-about-triage-error')[0]:span('s-x-about-triage-error')[1]]:
    sub('s-x-about-triage-error', OLD_CARD + ROW_TRIAGE + TOAST_OLD,
        ABOUT_CARD + ROW_UPD + ROW_TRIAGE + ROW_CLI + ROW_LIC + ROW_NOTICES + ROW_SITE + TOAST_NEW)

# D5 chat: the Send shortcut row sits between Chat width and While a turn runs
SEND_ROW = ('<div class="srow"><div class="lab2"><b>Send shortcut</b><small>What sends a message</small></div>'
            '<span class="sel" style="min-width:250px;justify-content:space-between">Enter<svg class="ic sm"><use href="#i-down"/>'
            '</svg></span></div>')
STEER_ROW = '<div class="srow" style="position:relative;z-index:3"><div class="lab2"><b>While a turn runs, Enter</b>'
if SEND_ROW not in h[span('s-x-chat-steer')[0]:span('s-x-chat-steer')[1]]:
    sub('s-x-chat-steer', STEER_ROW, SEND_ROW + STEER_ROW)

# D6 archive: archived threads are not the open ones
for i in ('s-archive', 's-x-archive-delete'):
    sub(i, '<span>Usage cost filters</span><span><span class="t3">6 Nov</span>',
        '<span>Rename project dialog</span><span><span class="t3">6 Nov</span>')
    sub(i, '<span>Settings scoped rows</span><span><span class="t3">2 Nov</span>',
        '<span>Fix dark theme flicker</span><span><span class="t3">2 Nov</span>')
sub('s-x-archive-delete', 'Delete “Usage cost filters”?', 'Delete “Rename project dialog”?')
sub('s-x-archive-delete', '<br><span class="tipx" style="margin-top:4px">Add the project back to unarchive</span>', '')

# D7 Screen Recording not granted: a status, not a question waiting for the person
sub('s-x-general-desktop', '<span class="pillx amber">Not granted</span>', '<span class="pillx ">Not granted</span>')

# D8 Details is a popover now
for i in ('s-x-general-lists', 's-x-general-rows'):
    sub(i, 'Choose what the details card shows. You can also right-click the card.',
        'Choose what the Details popover shows. You can also right-click it.')
sub('s-x-general-rows', 'the same menu opens from a right-click on the card.',
    'the same menu opens from a right-click on the popover.')
sub('s-x-general-rows', 'style="height:32px;justify-content:space-between">Open in editor<svg',
    'style="height:32px;justify-content:space-between">Open in an outside editor<svg')

# D9 history import
sub('s-x-history-import', '<span>Fix login redirect</span>', '<span>Draft the release notes</span>')

# D10 Gemini CLI instance
sub('s-x-instance-editor-args', '<h4>Edit Gemini CLI · Work</h4>', '<h4>Edit Gemini CLI</h4>')
sub('s-x-instance-editor-args', '<div class="fld"><label>Display name</label><div class="inp"><span class="v">Work</span></div></div>',
    '<div class="fld"><label>Display name</label><div class="inp"><span class="v">Gemini CLI</span></div></div>')

# D11 error state: the same four fields as the editor
ERR_OLD = ('<div class="fld error"><label>Binary path</label><div class="inp"><span class="v mono">/opt/homebrew/bin/claud</span>'
           '</div><small class="err">No file at this path.</small></div>')
ERR_NEW = ('<div class="fld"><label>Colour</label><div style="display:flex;gap:8px"><span class="swc" style="width:24px;height:24px;'
           'border-radius:50%;background:#ef4444"></span><span class="swc" style="width:24px;height:24px;border-radius:50%;'
           'background:#f59e0b"></span><span class="swc" style="width:24px;height:24px;border-radius:50%;background:var(--c2)">'
           '</span><span class="swc" style="width:24px;height:24px;border-radius:50%;background:var(--c1); box-shadow:0 0 0 2px '
           'var(--main),0 0 0 4px var(--t1)"></span><span class="swc" style="width:24px;height:24px;border-radius:50%;'
           'background:var(--c3)"></span><span class="swc" style="width:24px;height:24px;border-radius:50%;background:#64748b">'
           '</span></div></div>' + ERR_OLD +
           '<div class="fld"><label>Auto-compact window</label><div class="inp"><span class="ph">Default</span></div>'
           '<small class="hint">100,000 to 1,000,000 tokens. Empty uses Claude’s default.</small></div>')
if '<label>Auto-compact window</label>' not in h[span('s-x-instance-editor-error')[0]:span('s-x-instance-editor-error')[1]]:
    sub('s-x-instance-editor-error', ERR_OLD, ERR_NEW)

# D12 keybindings: the two panel toggles the app already binds
FIND_ROW = ('<div class="tr" style="grid-template-columns:minmax(0,1fr) 190px 150px 40px"><span>Find in thread</span><span>'
            '<span class="t3">A thread is open</span></span><span><span class="kc">⌘</span> <span class="kc">F</span></span>'
            '<span><span class="t3"><svg class="ic sm"><use href="#i-edit"/></svg></span></span></div>')


def key_row(name, keys):
    return ('<div class="tr" style="grid-template-columns:minmax(0,1fr) 190px 150px 40px"><span>%s</span><span>'
            '<span class="t3">A thread is open</span></span><span>%s</span>'
            '<span><span class="t3"><svg class="ic sm"><use href="#i-edit"/></svg></span></span></div>' % (name, keys))


CHANGES_ROW = key_row('Toggle Changes', '<span class="kc">⌘</span> <span class="kc">D</span>')
BROWSER_ROW = key_row('Toggle Browser', '<span class="kc">⌘</span> <span class="kc">⇧</span> <span class="kc">J</span>')
for i in ('s-x-keys-issues', 's-x-keys-when'):
    if CHANGES_ROW not in h[span(i)[0]:span(i)[1]]:
        sub(i, FIND_ROW, FIND_ROW + CHANGES_ROW + BROWSER_ROW)

# D13 settled worktrees: the same four the Worktrees frames name
sub('s-x-maint-delete', '<b>2 · at least 310 MB</b>', '<b>4 · at least 310 MB</b>')

# D14 diagnostics: one running thread, as the sidebar and the process list show
for i in ('s-x-maint-diagnostics', 's-x-maint-diag-copied', 's-x-maint-repair-confirm', 's-x-maint-stop-confirm'):
    sub(i, '<b>2 threads running · 1 waiting</b>', '<b>1 thread running · 1 waiting</b>')
sub('s-x-maint-processes-empty', '<b>2 threads running · 1 waiting</b>', '<b>No thread running · 1 waiting</b>')

# D15 current model id
sub('s-x-projects-fallback-other', 'claude-fable-5-1', 'claude-fable-5-2')

# D16 project removal: 4 open and 2 archived threads
sub('s-x-projects-remove', '<b>12 · stay in Archive</b>', '<b>6 · stay in Archive</b>')

open(P, 'w', encoding='utf-8').write(h)
print('ok')

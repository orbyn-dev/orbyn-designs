"""Keybindings from the app's real defaults, About rows, and "Synced now" only where sync is working (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

A  s-x-keys-when, s-x-keys-issues, s-keys: the When column and labels follow the app (default list of 70 on main):
     "Anywhere" without a condition, otherwise "When " + phrases joined with " and "; Toggle Changes (⌘D),
     Toggle Browser (⌘⇧J), Go to thread N, Show usage by day. A clash does not block saving: one amber banner per
     clash above the table ("A and B both use KEYS when PHRASE."), the clashing key caps turn amber, no "Show both",
     no "Change one before saving". File problems: one red banner, each skipped rule listed as "Rule N was skipped."
B  s-about gains the shipped "Triage a problem" row; s-x-about and s-x-about-triage-error: Platform is the OS id the
     service gives (no chip), no "Same setting as ..." line, no "The app and the service" / "View lists".
C  "Synced now" on This device only where sync works: paused, error, offline, syncing, sign-out sync failed and the
     not-yet-connected workspace dialog say the true state; signout-failed says nothing about sync.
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
    t = t.replace(old, new) if count == 0 else t.replace(old, new, count)
    h = h[:s] + t + h[e:]


def balanced_end(t, start):
    """Index just after the </div> that closes the <div> opening at t[start]."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0).startswith('<div') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


# ---------------------------------------------------------------- A: keybindings
AMBER_CAP = 'box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text)'


def caps(keys, clash=False):
    style = ' style="%s"' % AMBER_CAP if clash else ''
    return ' '.join('<span class="kc"%s>%s</span>' % (style, k) for k in keys)


EDIT = '<span><span class="t3"><svg class="ic sm"><use href="#i-edit"/></svg></span></span>'
WHEN_COLS = 'minmax(0,1fr) 300px 120px 40px'

# action, keys, when text, clash
ROWS = {
    'sidebar': ('Toggle sidebar', '⌘B', 'Anywhere', False),
    'sidepanel': ('Toggle side panel', '⌘⇧B', 'When the terminal isn’t focused', False),
    'changes': ('Toggle Changes', '⌘D', 'When the terminal isn’t focused', False),
    'splitterm': ('Split terminal', '⌘D', 'When the terminal is focused', False),
    'browser': ('Toggle Browser', '⌘⇧J', 'Anywhere', False),
    'refresh': ('Refresh preview', '⌘R', 'When the preview is focused', False),
    'newtab': ('New right panel tab', '⌘T', 'When the right panel is open and the terminal isn’t focused', False),
    'find': ('Find in thread', '⌘F', 'When the terminal isn’t focused and the preview isn’t focused', False),
    'find_clash': ('Find in thread', '⌘⇧F', 'When the terminal isn’t focused and the preview isn’t focused', True),
    'search_clash': ('Search projects', '⌘⇧F', 'When the terminal isn’t focused', True),
    'bg': ('Send in the background', '⌘↵', 'When the composer is focused and a new thread is being drafted', False),
    'newthread': ('Send and start a new thread', '⌘⌥↵', 'When the composer is focused and a thread is open', False),
    'usageday': ('Show usage by day', '⌘⇧1', 'When the Usage page is open', False),
    'jump1': ('Go to thread 1', '⌘1', 'When the terminal isn’t focused', False),
}


def table(keys, cols=WHEN_COLS):
    out = ['<div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span>Action</span><span>When</span>'
           '<span>Shortcut</span><span></span></div>' % cols]
    for k in keys:
        a, kk, w, clash = ROWS[k]
        out.append('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span><span class="t3">%s</span>'
                   '</span><span>%s</span>%s</div>' % (cols, a, w, caps(kk, clash), EDIT))
    out.append('</div>')
    return ''.join(out)


CLASH_BANNER = ('<div class="banner warn" style="margin:10px 0"><svg class="ic sm"><use href="#i-alert"/></svg>'
                '<div>Find in thread and Search projects both use ⌘⇧F when the terminal isn’t focused.</div></div>')

WHEN_KEYS = ['sidebar', 'sidepanel', 'changes', 'splitterm', 'browser', 'refresh', 'newtab', 'find_clash',
             'search_clash', 'bg', 'newthread', 'usageday']
ISSUE_KEYS = ['sidebar', 'sidepanel', 'changes', 'splitterm', 'browser', 'refresh', 'newtab', 'find', 'jump1']

# s-x-keys-when
s, e = span('s-x-keys-when')
t = h[s:e]
if 'both use ⌘⇧F' not in t:
    a = t.index('<div class="banner warn"')
    b = t.index('<div style="display:flex;gap:10px;align-items:center;padding-top:12px">', a)
    t = t[:a] + CLASH_BANNER + table(WHEN_KEYS) + t[b:]
    t = t.replace('<div class="app uni has-side" style="height:784px">',
                  '<div class="app uni has-side" style="height:900px">', 1)
    t = t.replace(
        'The When column says where a shortcut works, so the same keys can do different things in different '
        'places. A clash is flagged on both rows before it saves. The config path opens the file Keybindings is '
        'stored in. Reserved keys belong to macOS and can’t be reassigned.',
        'The When column says where a shortcut works, so the same keys can do different things in different '
        'places: “Anywhere” when there is no condition, otherwise “When” and the conditions joined with “and”. A '
        'clash does not block saving: the shortcut saves right away, one amber banner per clash appears above the '
        'table and the key caps of both rows turn amber. The config path opens the file Keybindings is stored in. '
        'Reserved keys belong to macOS and can’t be reassigned.')
    h = h[:s] + t + h[e:]

# s-x-keys-issues
s, e = span('s-x-keys-issues')
t = h[s:e]
if 'Rule 2 was skipped' not in t:
    a = t.index('<div class="card" style="gap:6px;margin-bottom:10px">')
    a2 = balanced_end(t, a)
    card = ('<div class="card" style="gap:6px;margin-bottom:10px"><div class="kv"><b>Rule 2 was skipped.</b></div>'
            '<div class="kv"><b>Rule 5 was skipped.</b></div></div>')
    t = t[:a] + card + t[a2:]
    a = t.index('<div class="tbl">')
    b = t.index('<div style="display:flex;gap:10px;align-items:center;padding-top:12px">', a)
    t = t[:a] + table(ISSUE_KEYS) + t[b:]
    t = t.replace(
        'When keybindings.json has problems the page lists each one by line, keeps every shortcut that is valid '
        'and says what it skipped. Fixing the file clears the banner by itself.',
        'When keybindings.json has problems one red banner counts them and the page lists each skipped rule as '
        '“Rule N was skipped.” (no line numbers). Every valid shortcut keeps working. Fixing the file clears the '
        'banner by itself.')
    h = h[:s] + t + h[e:]

# s-keys (three columns: action, keys, edit or clash note)
s, e = span('s-keys')
t = h[s:e]
if 'both use ⌘⇧F' not in t:
    cols = 'minmax(0,1fr) 180px 200px'
    keys = [('Toggle sidebar', '⌘B', None), ('Command palette', '⌘K', None), ('Toggle side panel', '⌘⇧B', None),
            ('Toggle terminal', '⌘J', None), ('Toggle Changes', '⌘D', None), ('Toggle Browser', '⌘⇧J', None),
            ('Find in thread', '⌘⇧F', 'Clashes with Search projects'),
            ('Search projects', '⌘⇧F', 'Clashes with Find in thread')]
    rows = []
    for a_, k_, note in keys:
        right = (EDIT if note is None else
                 '<span style="color:var(--amber-text);font-size:12px;white-space:nowrap">%s</span>' % note)
        rows.append('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s</span>%s</div>'
                    % (cols, a_, caps(k_, note is not None), right))
    tbl = '<div class="tbl">' + ''.join(rows) + '</div>'
    a = t.index('<div class="tbl">')
    a2 = balanced_end(t, a)
    t = t[:a] + CLASH_BANNER + tbl + t[a2:]
    t = t.replace(
        'Every action with its shortcut; click a row to record a new one. Conflicts are flagged before they save.',
        'Every action with its shortcut; click a row to record a new one. A clash does not block saving: the '
        'shortcut saves right away, one amber banner per clash appears above the table and both key caps turn '
        'amber.')
    h = h[:s] + t + h[e:]

# ---------------------------------------------------------------- B: About
TRIAGE_ROW = ('<div class="srow"><div class="lab2"><b>Triage a problem</b><small>Starts a thread with a support '
              'playbook for this version. Nothing is sent until you send it.</small></div>'
              '<span class="ghost">Start triage</span></div>')
AUTO = '<div class="srow"><div class="lab2"><b>Check for updates automatically</b></div><span class="tgl on"></span></div>'
s, e = span('s-about')
t = h[s:e]
if 'Triage a problem' not in t:
    assert AUTO in t
    t = t.replace(AUTO, AUTO + TRIAGE_ROW, 1)
    t = t.replace(
        'Version, updates, licences, third-party notices and the orbyn.dev link. An update downloads in the '
        'background and asks only to restart.',
        'Version, updates, a way to start triage, licences, third-party notices and the orbyn.dev link. An update '
        'downloads in the background and asks only to restart. Triage a problem starts a thread with a support '
        'playbook for this version; nothing is sent until you send it.')
    h = h[:s] + t + h[e:]

for i in ('s-x-about', 's-x-about-triage-error'):
    # same button size as s-about
    sub(i, '<span class="ghost sm">', '<span class="ghost">', 0)
    sub(i, '<b>macOS 15.2 · Apple silicon</b>', '<b>macOS 15.2</b>')
    sub(i, '<b>Check for updates automatically</b><small>Same setting as Background checks in Maintenance</small>',
        '<b>Check for updates automatically</b>')
    sub(i, '<b>Open-source licences</b><small>The app and the service</small></div><span class="ghost">View lists</span>',
        '<b>Open-source licences</b></div><span class="ghost">View</span>')
sub('s-x-about',
    'Platform names the operating system and chip. Triage a problem starts a thread with a support playbook for '
    'this version; nothing is sent until you send it. Open-source licences opens a list for the app and one for '
    'the service.',
    'Platform names the operating system as the service reports it (no chip unless the service gives it). Triage '
    'a problem starts a thread with a support playbook for this version; nothing is sent until you send it. '
    'Open-source licences opens the list.')

# ---------------------------------------------------------------- C: Synced now only where sync works
OLD = '4 months ago · Synced now</small>'
for i, new in (('acct-settings-paused', 'Paused'), ('acct-settings-error', 'Couldn’t sync'),
               ('acct-settings-offline', 'Offline'), ('acct-connect-progress', 'Syncing…'),
               ('signout-syncing', 'Syncing…'), ('signout-sync-failed', 'Couldn’t sync'),
               ('acct-connect-workspace', 'Not connected')):
    sub(i, OLD, '4 months ago · %s</small>' % new)
sub('signout-failed', OLD, '4 months ago</small>')

# acct-connect-workspace: the page behind the first-connect dialog is not connected yet (Settings sync row, footer)
def sync_row(sec_id):
    s_, e_ = span(sec_id)
    t_ = h[s_:e_]
    k = t_.index('<b>Settings sync</b>')
    a = t_.rindex('<div class="srow">', 0, k)
    return s_ + a, s_ + balanced_end(t_, a)


a1, b1 = sync_row('acct-settings-not-connected')
NC_ROW = h[a1:b1]
a2, b2 = sync_row('acct-connect-workspace')
if h[a2:b2] != NC_ROW:
    h = h[:a2] + NC_ROW + h[b2:]
sub('acct-connect-workspace', 'aria-label="Account and sync: Synced"', 'aria-label="Account and sync: Not connected"')
sub('acct-connect-workspace',
    '<span class="ac-st "><svg class="ic xs" aria-hidden="true"><use href="#i-check2"/></svg>Synced</span>',
    '<span class="ac-st ">Not connected</span>')

# signout-sync-failed: the page behind the dialog says Couldn't sync too (row text and footer, as in acct-settings-error)
def foot_me(sec_id):
    s_, e_ = span(sec_id)
    t_ = h[s_:e_]
    a = t_.index('<div class="ac-me"')
    return s_ + a, s_ + balanced_end(t_, a)


a1, b1 = foot_me('acct-settings-error')
ERR_FOOT = h[a1:b1]
a2, b2 = foot_me('signout-sync-failed')
if h[a2:b2] != ERR_FOOT:
    h = h[:a2] + ERR_FOOT + h[b2:]
sub('signout-sync-failed', '<small>Syncing · 3 changes waiting</small>', '<small>Couldn’t sync · 3 changes waiting</small>')

open(P, 'w', encoding='utf-8').write(h)
print('ok', len(h))

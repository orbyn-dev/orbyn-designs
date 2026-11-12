"""Final visual pass, Settings navigation slice 1S4 (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

Defects found by the strict by-eye pass of the 47 frames of slice 1S4 (plus a few text-only twins outside it):
  D1  s-x-tasks-list, s-x-task-edit, s-x-task-edit-error: the task column was about 50 px wide (fixed columns of
      520 px in a 619 px table), so task names wrapped to three lines and "Update dependencies" and "Changelog
      draft" ran into the When column; s-x-tasks-list also had one description sentence twice.
  D2  s-x-task-history: "Interrupted" in amber (amber is Needs you only; nothing waits on an answer).
  D3  s-x-task-webhook-created: the address host was orbyn.local; our one domain is orbyn.dev.
  D4  s-x-theme-editor, s-x-theme-editor-error: swatches of the Light theme's black tokens vanished on the Dark
      and Dim pages (ring too faint).
  D5  s-x-source-more, host-picker-menu: "Not signed in" in an amber pill (nothing waits on an answer); the
      Providers list already shows it as neutral text.
  D6  s-worktrees, s-x-worktrees-cleanup, s-x-worktrees-delete: "Removes 4 finished worktrees ... One has
      uncommitted changes and is kept." read as 4 removed in total with 1 kept; the dialog removes 4 and keeps a
      fifth. s-x-worktrees-delete also drew a per-project "Settled worktrees" column that the description says
      does not exist (the preview is one total in the dialog).
  D7  scopes-request: "Guarded" in amber, neutral in scopes-editor.
  D8  signout-offline: the dialog's bottom edge cut the first line of the note behind it.
  D9  sync-first-sync, signout-offline, signout-with-unsynced: the This device row said "Synced now" while the
      same frame says Syncing / Offline with 3 changes waiting.
  D10 snapshot-settings-conflict: the row showed the refused shortcut while the description says the old one stays.
  D11 update-tracks, -back, -nightly, -switch (and -narrow): app version 0.1.0 (1) where every other frame says
      0.42.1; a Nightly build must say Nightly; in -switch the Nightly row behind the dialog was still marked
      Planned although the dialog offers the switch.
  D12 updateall-offline: Update all with one engine row (it appears from two engines).
  D13 s-x-task-edit, s-x-task-edit-error: the prompt in the dialog differed from the prompt on the task page.
  D14 connect-agent, connect-agent-ready: Codex 0.98 (0.166.0 everywhere else).
"""
P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i (count=0: all); no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:90])
        return
    t = t.replace(old, new) if count == 0 else t.replace(old, new, count)
    h = h[:s] + t + h[e:]


# D1 the task list columns
GRID_OLD = 'minmax(0,1fr) 190px 150px 50px 130px'
GRID_NEW = 'minmax(0,1fr) 150px 120px 44px 56px'
for i in ('s-x-tasks-list', 's-x-task-edit', 's-x-task-edit-error'):
    sub(i, GRID_OLD, GRID_NEW, 0)
DUP = ('Running tasks while the app is closed is Planned until the desktop app has a background runner, '
       'so it is not drawn. ')
sub('s-x-tasks-list', DUP + DUP, DUP)

# D2 Interrupted is not a Needs you state
sub('s-x-task-history', '<span class="pillx amber">Interrupted</span>', '<span class="pillx">Interrupted</span>')

# D3 one domain
sub('s-x-task-webhook-created', 'https://orbyn.local/hooks/ab12…f9', 'https://orbyn.dev/hooks/ab12…f9')

# D4 swatch ring that reads on every page theme
SWC = '.swc{display:inline-block;width:18px;height:18px;border-radius:5px;box-shadow:inset 0 0 0 1px var(--line2);flex:none}'
SWC_RING = '.tokg .swc{box-shadow:inset 0 0 0 1px rgba(128,128,128,.65)}'
if SWC_RING not in h:
    assert SWC in h
    h = h.replace(SWC, SWC + SWC_RING, 1)

# D5 Not signed in is neutral
for i in ('s-x-source-more', 'host-picker-menu'):
    sub(i, '<span class="pillx amber">Not signed in</span>', '<span class="pillx">Not signed in</span>', 0)

# D6 worktrees: one meaning, one total
WT_OLD = 'Removes 4 finished worktrees (2.1 GB) from disk. One has uncommitted changes and is kept.'
WT_NEW = 'Removes 4 settled worktrees (2.1 GB) from disk. 1 more has uncommitted changes and is kept.'
for i in ('s-worktrees', 's-x-worktrees-cleanup', 's-x-worktrees-delete'):
    sub(i, WT_OLD, WT_NEW)
sub('s-x-worktrees-delete', 'grid-template-columns:minmax(0,1fr) 130px 230px', 'grid-template-columns:minmax(0,1fr) 230px', 0)
sub('s-x-worktrees-delete', '<span>Settled worktrees</span>', '')
sub('s-x-worktrees-delete', '<span><span class="t3">3 · 1.4 GB</span></span>', '')
sub('s-x-worktrees-delete', '<span><span class="t3">1 · 0.7 GB</span></span>', '')
sub('s-x-worktrees-delete', '<span><span class="t3">0</span></span>', '')

# D7 Guarded is neutral in the request too
sub('scopes-request', '<span class="pillx amber">Guarded</span>', '<span class="st "><i class="sd"></i>Guarded</span>', 0)

# D8 the offline dialog sits clear of the note behind it
sub('signout-offline', 'aria-label="Sign out while offline?" style="width:500px"',
    'aria-label="Sign out while offline?" style="width:500px;margin-bottom:40px"')

# D9 no "Synced now" while syncing or offline
SYNCNOW = 'Trusted since 12 Jul 2026 · 4 months ago · Synced now'
for i in ('sync-first-sync', 'signout-offline', 'signout-with-unsynced'):
    sub(i, SYNCNOW, 'Trusted since 12 Jul 2026 · 4 months ago')

# D10 the refused shortcut is not the shortcut
sub('snapshot-settings-conflict', '<kbd>⌘</kbd><kbd>⇧</kbd><kbd>4</kbd>', '<kbd>⇧</kbd><kbd>⇧</kbd>')
sub('snapshot-settings-conflict', '⌘⇧4 is already used by macOS for screenshots. Choose another shortcut.',
    '⌘⇧4 is already used by macOS for screenshots. Your shortcut stays ⇧ ⇧ until you choose another.')

# D11 versions and the Nightly row
V_OLD = '<small>0.1.0 (1) · up to date</small>'
for i in ('update-tracks', 'update-tracks-switch', 'update-tracks-narrow'):
    sub(i, V_OLD, '<small>0.42.1 · up to date</small>')
sub('update-tracks-nightly', V_OLD, '<small>0.43.0 Nightly · up to date</small>')
sub('update-tracks-back', V_OLD, '<small>0.43.0 Nightly</small>')
sub('update-tracks-switch',
    '<b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div><span style="margin-left:auto">'
    '<span class="st planned"><i class="sd"></i>Planned</span></span>',
    '<b>Nightly</b><small>A build every night. Newer, and sometimes broken.</small></div><span style="margin-left:auto"></span>')

# D12 Update all needs two engines
CLAUDE_ROW = ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" '
              'style="background:var(--sel);color:var(--t1)">C</span></span><span><b style="font-weight:400;'
              'color:var(--t1)">Claude Code · Personal</b><br><small class="t3" style="font-size:12px">2.1.318 · '
              '2.1.319 was available at 09:12</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;'
              'justify-content:flex-end"><span class="st info"><i class="sd"></i>Update available</span></span>'
              '<span></span></div>')
s0, e0 = span('updateall-offline')
if CLAUDE_ROW not in h[s0:e0]:
    sub('updateall-offline', '<div class="tbl"><div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto">',
        '<div class="tbl">' + CLAUDE_ROW + '<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto">')

# D13 one prompt
for i in ('s-x-task-edit', 's-x-task-edit-error'):
    sub(i, 'Check for outdated dependencies, update the safe ones and open one pull request.',
        'Update dependencies, run the tests and open a pull request.')

# D14 one Codex version
for i in ('connect-agent', 'connect-agent-ready'):
    sub(i, '0.98 · installed', '0.166.0 · installed')

open(P, 'w', encoding='utf-8').write(h)
print('ok')

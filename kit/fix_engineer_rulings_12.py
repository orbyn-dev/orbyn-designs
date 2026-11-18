#!/usr/bin/env python3
"""Engineer rulings 12 (2026-11-18): the queued Products Research rulings. Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main 5d52eb55:
web/src/features/panels/diff/ChangesHeader.tsx, DiffPanel.tsx, web/src/ui/Menu.tsx, web/src/features/settings/providers/ProviderTable.tsx,
web/src/features/thread/SideChatPanel.tsx, web/src/features/thread/LedgerPin.tsx).

R1 shell-ledger, thread-details-ledger: the three numbered run rows (3 / 2 / 1 with a result and an elapsed time) have no code counterpart: LedgerPin is the only ledger piece and the
   transcript is the ordinary one. They are replaced by the ordinary tool-call rows (Read 6 files, Edited ProjectIconPicker.tsx), as redact-ledger draws them.
R3 changes-scope-menu: the menu is the code's: Working tree, Turn, Thread, Branch, Commit (DIFF_SOURCES), flat, no check, no submenu chevron, the current scope in the stronger ink,
   160 px (min-width), aria-label "Scope"; the button reads "Working tree" (aria-label "Scope: Working tree"). The description lost the invented Changes / Uncommitted / Latest turn
   scopes and the Tool call scope (the code has neither).
   changes-empty: the code draws "No changes in Working tree.", "Everything is committed." (Working tree only) and the link "Show Branch changes" (NEAREST: worktree -> branch).
   provider rows: the status cell shows one thing, Signed out, else Update <latest>, else Ready (ProviderTable.tsx Status); provider-list, provider-list-narrow, updateall-confirm and
   updateall-narrow drew Ready and Update side by side on two rows each (8 rows): Ready is gone from those rows; the two list descriptions say it.
   panel-side: Bring back draws the CornerUpLeft icon and Delete the Trash2 icon (lucide, 14 px, as the code), before their labels.

Idempotent: python3 kit/fix_engineer_rulings_12.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted; text that is already new is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    if new not in sec:
        sys.exit('neither old nor new text found: %r' % old[:70])
    return sec


# ---------------------------------------------------------------- R1 numbered run rows
STEPS = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 6 files</div>'
         '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="mono" style="font-size:11.5px">ProjectIconPicker.tsx</span></div></div>')


def runs(sec):
    start = '<div class="col"><div><div class="run">'
    if start not in sec:
        if STEPS in sec:
            return sec
        sys.exit('run rows not found')
    a = sec.index(start) + len('<div class="col">')
    b = sec.index('<div class="say"', a)
    block = sec[a:b]
    if block.count('<div class="run">') != 3 or not block.startswith('<div><div class="run">') or not block.endswith('</span></div></div>'):
        sys.exit('unexpected run block')
    return sec[:a] + STEPS + sec[b:]


for sid in ('shell-ledger', 'thread-details-ledger'):
    edit('R1 numbered run rows replaced by tool-call rows', sid, runs)

# ---------------------------------------------------------------- R3 changes-scope-menu
BTN_OLD = 'aria-label="Diff scope: Uncommitted">Uncommitted<svg class="ic xs">'
BTN_NEW = 'aria-label="Scope: Working tree">Working tree<svg class="ic xs">'


def mi(label, on=False):
    if on:
        return '<div class="mi on" role="menuitem" aria-current="true" tabindex="0" style="background:none;color:var(--t1)">%s</div>' % label
    return '<div class="mi" role="menuitem" tabindex="0">%s</div>' % label


MENU_NEW = ('<div class="menu" role="menu" aria-label="Scope" style="left:566px;top:116px;width:160px">'
            + mi('Working tree', True) + mi('Turn') + mi('Thread') + mi('Branch') + mi('Commit') + '</div>')


def scope_menu(sec):
    sec = rep(sec, BTN_OLD, BTN_NEW)
    a = sec.find('<div class="menu" role="menu" aria-label="Diff scope"')
    if a >= 0:
        b = sec.index('</div></main>', a)
        old = sec[a:b + len('</div>')]
        if old.count('role="menuitem') != 5:
            sys.exit('unexpected scope menu')
        sec = sec[:a] + MENU_NEW + sec[b + len('</div>'):]
    d0 = sec.index('<p>') + 3
    d1 = sec.index('</p>')
    desc = ('The scope menu has the code’s five scopes in the code’s order: Working tree, Turn, Thread, Branch and Commit. It is a plain list: no check, no submenu. The current scope '
            'is in the stronger ink and named on the button, here Working tree. Turn and Commit open a list of turns or commits to pick from; Branch lets the Compare button pick a base. '
            'An empty scope is still listed; choosing it shows the empty state.')
    return sec[:d0] + desc + sec[d1:]


edit('R3 changes-scope-menu follows the code', 'changes-scope-menu', scope_menu)


def empty(sec):
    sec = rep(sec, 'aria-label="Scope: Uncommitted">Uncommitted<svg class="ic xs">', BTN_NEW.replace('Scope: Working tree', 'Scope: Working tree'))
    sec = rep(sec, '<h4>No uncommitted changes</h4><span>Everything is committed.</span><span class="link" role="link" tabindex="0">Changes</span>',
              '<h4>No changes in Working tree.</h4><span>Everything is committed.</span><span class="link" role="button" tabindex="0">Show Branch changes</span>')
    d0 = sec.index('<p>') + 3
    d1 = sec.index('</p>')
    desc = ('A scope with no changes says so in one line (“No changes in {scope}.”, here “No changes in Working tree.”), adds “Everything is committed.” for Working tree only, and offers '
            'the nearest scope that is likelier to have something as a link: for Working tree, “Show Branch changes”. It is not an error.')
    return sec[:d0] + desc + sec[d1:]


edit('R3 changes-empty follows the code', 'changes-empty', empty)

# ---------------------------------------------------------------- R3 provider rows: one state
READY_UPDATE = re.compile(r'<span class="st ok"><i class="sd"></i>Ready</span>(<span class="st info"><i class="sd"></i>Update [\d.]+</span>)')
for sid in ('provider-list', 'provider-list-narrow', 'updateall-confirm', 'updateall-narrow'):
    def one_state(sec):
        n = len(READY_UPDATE.findall(sec))
        if n not in (0, 2):
            sys.exit('%s: expected 2 rows, found %d' % (sid, n))
        return READY_UPDATE.sub(r'\1', sec)
    edit('R3 Ready and Update on one row: Update only', sid, one_state)

NOTE = ' A row shows one state: Signed out, else Update with the newer version, else Ready; a row with an update available does not also say Ready.'
for sid, anchor in (('provider-list', 'so no row promises a feature it has not shown.'),
                    ('provider-list-narrow', 'names wrap, labels never truncate.')):
    edit('R3 provider rows description', sid, lambda sec, anchor=anchor: rep(sec, anchor, anchor + NOTE) if NOTE not in sec else sec)

# ---------------------------------------------------------------- R3 side chat icons
BRING_ICON = ('<svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 14 4 9l5-5"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/></svg>')
TRASH_ICON = ('<svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/>'
              '<path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>')


def side(sec):
    sec = rep(sec, 'title="Available when the thread is idle">Bring back</span>', 'title="Available when the thread is idle">' + BRING_ICON + 'Bring back</span>')
    sec = rep(sec, 'font-size:12px">Delete</span>', 'font-size:12px">' + TRASH_ICON + 'Delete</span>')
    return sec


edit('R3 side chat Bring back and Delete icons', 'panel-side', side)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-52s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 8 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))

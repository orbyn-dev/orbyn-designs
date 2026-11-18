#!/usr/bin/env python3
"""Engineer pass 13b (2026-11-18): by-eye pass over the next 40 frames of the worst-first ranking (rank-engineer-10), Light, Dark and Dim.
Compared with the real app (read only, orbyn-engineering origin/main 497e0ca0: DiffPatch.tsx, ChangesHeader.tsx, BrowserPanel.tsx, SidebarChrome.tsx,
shell.css, base.css, SignedInPage.tsx, DeviceRows.tsx, ConnectDialogs.tsx, SignOutDialogs.tsx, syncCopy.ts, deviceCopy.ts).

A  comment-thread: the description named a Review tab that the app does not have. In the app a sent comment is a chip under its line ("You" and the text, then "Sent to
   the agent"); the agent's reply, Reply and Resolve are Planned.
B  Preview more menu (preview-more-menu, -appearance, -zoom, -narrow): Clear cookies and Clear cache are destructive items in BrowserPanel.tsx, drawn in the danger colour
   by base.css (.popup-menu button[data-destructive]); the frames drew them in plain ink.
C  thread-menu: the Undo notice was a card outside the app window (it was a child of the stage, not of the app) with the thread name. The app draws a plain row at the foot
   of the sidebar above Settings: "Archived," and Undo (SidebarChrome.tsx UndoNotice).
D  Account page (SignedInPage.tsx draws DeviceRows without onRemove): the device rows have no "..." menu on the Account page; only the Manage devices page has the
   per-device menu with Remove. The empty cell the current device already had is used for the others.
E  acct-connect-progress: the Settings sync row said "Syncing..." and still offered Sync now; while a sync runs the app offers only Pause (isSyncing in syncCopy.ts).
F  acct-settings-paused: the current device line ended "· Paused"; deviceLine() adds only "Synced ..." and only while everything is synced.
G  signout-confirm: the dialog follows SignOutDialog: lead "Signing out deletes this device's keys and its sealed sync copy from this computer. ...", the last Stops line
   "This device's keys and its sealed sync copy, deleted from this computer" and a danger Sign out button (tone="danger").

Idempotent: python3 kit/fix_engineer_pass_13a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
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
    return sec


# ---------------------------------------------------------------- A comment-thread
def comment_thread(sec):
    return rep(sec,
               'A comment stays under its line as a thread, with the agent’s reply. Resolve folds it to a one-line marker in the gutter (a small dot) that opens it again; '
               'resolved threads are listed in the Review tab.',
               'In the app today a sent comment shows under its line as “You”, the text and “Sent to the agent”. The agent’s reply under it, Reply and Resolve '
               'are Planned: a comment is meant to stay under its line as a thread, and Resolve folds it to a one-line marker in the gutter (a small dot) that opens it again. '
               'The app has no Review tab.')


edit('A comment-thread description', 'comment-thread', comment_thread)

# ---------------------------------------------------------------- B destructive items in the Preview more menu
MI = '<div class="mi" role="menuitem" tabindex="0">%s<span class="k"></span></div>'
for sid in ('preview-more-menu', 'preview-more-appearance', 'preview-more-zoom', 'preview-more-narrow'):
    def destructive(sec):
        for name in ('Clear cookies', 'Clear cache'):
            sec = rep(sec, MI % name, MI.replace('class="mi"', 'class="mi red"') % name)
        return sec
    edit('B Clear cookies and Clear cache are red', sid, destructive)

edit('B Clear cookies and Clear cache are red', 'preview-more-menu',
     lambda sec: rep(sec, 'Clear cookies and Clear cache are the menu’s items (H35); the app draws them without icons or key hints.',
                     'Clear cookies and Clear cache are the menu’s items (H35); the app draws them without icons or key hints, and the last two in the danger colour.'))

# ---------------------------------------------------------------- C thread-menu Undo notice
TOAST_OLD = ('<div class="card" style="position:absolute;left:10px;bottom:52px;width:204px;flex-direction:row;align-items:center;gap:8px;padding:9px 10px;z-index:3;background:var(--main);'
             'box-shadow:0 0 0 1px var(--line2)"><svg class="ic sm"><use href="#i-archive"/></svg><span style="flex:1;min-width:0;font-size:12px;overflow:hidden;'
             'text-overflow:ellipsis;white-space:nowrap">Archived “Usage cost filters”</span><span class="t1" style="font-size:12px;font-weight:500">Undo</span></div>')
TOAST_NEW = ('<div class="undo-notice" role="status" style="position:absolute;left:10px;bottom:40px;height:28px;display:flex;align-items:center;gap:4px;padding:0 8px;z-index:3;'
             'font-size:12px;color:var(--t3);white-space:nowrap"><span>Archived,</span><span style="color:var(--t1)">Undo</span></div>')


def thread_menu(sec):
    if TOAST_OLD in sec:
        # the notice was closed out of the app window: put it inside, as the last child of the app
        sec = rep(sec, '</div></div></div>' + TOAST_OLD + '</div></div></section>', '</div></div>' + TOAST_NEW + '</div></div></div></section>')
    return sec


edit('C thread-menu Undo notice inside the app, as the code draws it', 'thread-menu', thread_menu)

# ---------------------------------------------------------------- D Account page device rows have no menu
DEV_MENU = '<span class="icb" role="button" aria-label="Device menu" title="Device menu"><svg class="ic" aria-hidden="true"><use href="#i-more"/></svg></span>'


def no_row_menu(sec):
    if 'Manage devices' not in sec or DEV_MENU not in sec:
        return sec
    return rep(sec, DEV_MENU, '<span></span>', count=sec.count(DEV_MENU))


for m in re.finditer(r'<section id="([\w-]+)"', src):
    sid = m.group(1)
    a, b = span(sid)
    if DEV_MENU in src[a:b] and 'Manage devices' in src[a:b]:
        edit('D Account page: no menu on the device rows', sid, no_row_menu)

edit('D Account page: no menu on the device rows', 'acct-settings-narrow',
     lambda sec: rep(sec, 'Device rows keep the name, app label and the menu; the trust age wraps under the name.',
                     'Device rows keep the name and app label; the trust age wraps under the name. The row menu (Remove) is on the Manage devices page.'))

# ---------------------------------------------------------------- E first sync in progress
edit('E Syncing row offers only Pause', 'acct-connect-progress',
     lambda sec: rep(sec, '<small>Syncing…</small></div><span class="ghost">Sync now</span><span class="ghost">Pause</span>',
                     '<small>Syncing…</small></div><span class="ghost">Pause</span>'))

# ---------------------------------------------------------------- F paused device line
edit('F device line has no Paused', 'acct-settings-paused',
     lambda sec: rep(sec, 'Trusted since 12 Jul 2026 · 4 months ago · Paused</small>', 'Trusted since 12 Jul 2026 · 4 months ago</small>'))

# ---------------------------------------------------------------- G sign out of this computer


def signout(sec):
    sec = rep(sec, 'Signing out removes this device’s keys from the Keychain. Orbyn keeps working here without an account. Other devices stay signed in.',
              'Signing out deletes this device’s keys and its sealed sync copy from this computer. Orbyn keeps working here without an account. Other devices stay signed in.')
    sec = rep(sec, '<li>This device’s keys, removed from the macOS Keychain</li>', '<li>This device’s keys and its sealed sync copy, deleted from this computer</li>')
    sec = rep(sec, '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Sign out</span></div>', '<div class="acts"><span class="ghost">Cancel</span><span class="danger">Sign out</span></div>')
    sec = rep(sec, 'and what it removes: settings sync, account access and this device’s keys, which are deleted from the macOS Keychain.',
              'and what it stops: settings sync, account access and this device’s keys with its sealed sync copy, which are deleted from this computer.')
    return sec


edit('G sign out of this computer follows SignOutDialog', 'signout-confirm', signout)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-62s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 6 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
print('ALL', ' '.join(changed_all))

#!/usr/bin/env python3
"""Engineer rulings 14 (2026-11-18): Products Research rulings 1 and 4. Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main 634a9a80):
web/src/features/account/SignOutDialogs.tsx (the sign-out copy), web/src/features/account/syncCopy.ts (syncRowText, isSyncing), web/src/features/account/account.test.tsx
("syncing: the row says Syncing... with no count, offers Pause and no Sync now"), web/src/features/crew/settings/crew.tsx, explorer-default (the current Changes header).

1  profile-duplicate: no execution-profile code exists. The row keeps the design's default (Use for new threads on, "This is the Default profile.") and is marked Planned;
   the "off" reading added in #319 is reverted and the description no longer claims it as the app's behaviour.
4a signout-with-unsynced, signout-syncing, signout-failed: the Account page behind the dialog says "Syncing…" with Pause only (the app: "Syncing…" with no count and no Sync now).
4b signout-with-unsynced, signout-offline: no Keychain wording. The app says what the sign-out deletes: "this device's keys and its sealed sync copy ... from this computer".
2  profile-list, profile-none, profile-invalid, profile-in-use: the exchange, post and Repo rules rows say what crew.tsx says (a repo rule can lower the limits, never raise them).
4c dialog-switch-branch, palette, shell-project-controls: the Changes panel behind the dialog gets the scope header of the current Changes frames (scope reads Working tree,
   pair head main to the thread branch, +4 -3 like the two files drawn).

Idempotent: python3 kit/fix_engineer_rulings_14.py edits artifacts/engineer-designs.html in place; a second run changes nothing. With --ids it merges the ids into
audit/fix-pr-ids-14.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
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


def desc_add(sec, note):
    if note in sec:
        return sec
    d1 = sec.index('</p>')
    return sec[:d1] + note + sec[d1:]


# ---------------------------------------------------------------- 1 profile-duplicate
DUP_OFF = '<div class="srow"><div class="lab2"><b>Use for new threads</b><small>New threads keep using Careful, the Default profile.</small></div><span class="tgl" role="switch" aria-checked="false"></span></div>'
DUP_PL = ('<span class="st planned" style="margin-left:8px" title="Planned: the app has no execution profiles, so no code sets this default"><i class="sd"></i>Planned</span>')
DUP_ON = ('<div class="srow"><div class="lab2"><b>Use for new threads' + DUP_PL + '</b><small>This is the Default profile.</small></div>'
          '<span class="tgl on" role="switch" aria-checked="true"></span></div>')
DUP_NOTE_OLD = (' A new profile starts with Use for new threads off: the Default profile already exists and stays the Default until a person turns this on. '
                'The app has no profiles yet, so there is no code default to read.')
DUP_NOTE = (' The Use for new threads row keeps the design’s default (on, “This is the Default profile.”) and is Planned: the app has no execution profiles, '
            'so no code sets or reads this default.')


def dup(sec):
    sec = rep(sec, DUP_OFF, DUP_ON)
    sec = rep(sec, DUP_NOTE_OLD, DUP_NOTE)
    return sec


edit('1 profile-duplicate: Use for new threads is the design default again, marked Planned', 'profile-duplicate', dup)

# ---------------------------------------------------------------- 4a/4b sign-out frames
SYNC_OLD = ('<div class="srow"><div class="lab2"><b>Settings sync</b><small>Syncing · 3 changes waiting</small></div><span class="ghost">Sync now</span><span class="ghost">Pause</span></div>')
SYNC_NEW = ('<div class="srow"><div class="lab2"><b>Settings sync</b><small>Syncing…</small></div><span class="ghost">Pause</span></div>')
SYNC_NOTE = (' The Account page behind the dialog says Syncing… with no count and offers Pause only, as the app does: the service does not report how many changes are waiting while it syncs, and Sync now is not offered then.')


def sync_row(sec):
    sec = rep(sec, SYNC_OLD, SYNC_NEW)
    return desc_add(sec, SYNC_NOTE)


for sid in ('signout-with-unsynced', 'signout-syncing', 'signout-failed'):
    edit('4a Settings sync row: Syncing… with Pause only', sid, sync_row)

KEY_OLD = 'Choose what happens to them. Signing out also removes this device’s keys from the Keychain.'
KEY_NEW = 'Choose what happens to them. Signing out also deletes this device’s keys and its sealed sync copy from this computer.'
DESC_U_OLD = 'Signing out removes this device’s keys from the Keychain either way.'
DESC_U_NEW = 'Signing out deletes this device’s keys and its sealed sync copy from this computer either way.'


def unsynced_keychain(sec):
    sec = rep(sec, KEY_OLD, KEY_NEW)
    return rep(sec, DESC_U_OLD, DESC_U_NEW)


edit('4b no Keychain wording', 'signout-with-unsynced', unsynced_keychain)

OFF_LI_OLD = '<li>This device’s keys, removed from the macOS Keychain</li>'
OFF_LI_NEW = '<li>This device’s keys and its sealed sync copy, deleted from this computer</li>'
DESC_O_OLD = 'this device’s keys are removed from the Keychain and the account is forgotten here'
DESC_O_NEW = 'this device’s keys and its sealed sync copy are deleted from this computer and the account is forgotten here'


def offline_keychain(sec):
    sec = rep(sec, OFF_LI_OLD, OFF_LI_NEW)
    return rep(sec, DESC_O_OLD, DESC_O_NEW)


edit('4b no Keychain wording', 'signout-offline', offline_keychain)

# ---------------------------------------------------------------- 4c Changes panel behind dialogs: the scope header
SCOPE_HEAD = ('<div class="ch2"><div class="chrow"><span class="scope" role="button" aria-haspopup="menu" aria-label="Scope: Working tree">Working tree<svg class="ic xs"><use href="#i-down"/></svg></span>'
              '<span class="num x2n">+4 <span class="r">−3</span></span><span class="x2sp"></span>'
              '<span class="icb" role="button" aria-haspopup="menu" aria-label="View options" title="View options"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg></span>'
              '<span class="icb" role="button" aria-label="Refresh" title="Refresh"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg></span></div>'
              '<div class="chrow"><span class="pair" role="button" aria-haspopup="menu" aria-label="Compare main to fix/login"><span class="mono">main</span>'
              '<svg class="ic xs" aria-hidden="true"><use href="#i-right"/></svg><span class="mono">fix/login</span><svg class="ic xs"><use href="#i-down"/></svg></span></div></div>')
PB_OLD = '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0"><div class="file on">'
PB_NEW = '<div class="pbody">' + SCOPE_HEAD + '<div style="display:flex;flex-direction:column;padding-top:6px;min-height:0"><div class="file on">'
SCOPE_NOTE = (' The Changes panel behind it has the scope header of the Changes frames: the scope reads Working tree and the pair head shows main to the thread’s branch, fix/login.')


def changes_head(sec):
    if SCOPE_HEAD in sec:
        return sec
    sec = rep(sec, PB_OLD, PB_NEW)
    return desc_add(sec, SCOPE_NOTE)


for sid in ('dialog-switch-branch', 'palette', 'shell-project-controls'):
    edit('4c Changes panel behind the dialog has the scope header', sid, changes_head)

# ---------------------------------------------------------------- 2 the flat Crew settings rows of the profile frames follow crew.tsx (a repo rule can lower the limits, never raise them)
EX_OLD = '<small>How many messages two members may trade before the lead steps in.</small>'
EX_NEW = '<small>How many messages two members may trade before the lead steps in. A repo rule can lower it.</small>'
PO_OLD = '<small>A limit that stops a runaway conversation.</small>'
PO_NEW = '<small>A limit that stops a runaway conversation. A repo rule can lower it, never raise it.</small>'
RR_OLD = ('<small>Each repo’s .orbyn/crew.json holds review lanes (add or tighten, never remove), allowed hosts, the repository’s own checks and path classes. Orbyn only reads it. '
          'Personal defaults are on this page.</small>')
RR_NEW = ('<small>Rules live in .orbyn/crew.json in each repo and can add stages or tighten these limits, never raise them. Orbyn reads the file for class rules and never writes it. '
          'Personal defaults are on this page.</small>')


def limits(sec):
    sec = rep(sec, EX_OLD, EX_NEW)
    sec = rep(sec, PO_OLD, PO_NEW)
    return rep(sec, RR_OLD, RR_NEW, count=1)


for sid in ('profile-list', 'profile-none', 'profile-invalid', 'profile-in-use'):
    edit('2 Crew settings rows: a repo rule can lower the limits, never raise them', sid, limits)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-70s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))

ALL_IDS = ['profile-list', 'profile-none', 'profile-invalid', 'profile-in-use', 'profile-duplicate', 'signout-with-unsynced', 'signout-syncing', 'signout-failed', 'signout-offline', 'dialog-switch-branch', 'palette', 'shell-project-controls']
if '--ids' in sys.argv:
    f = os.path.join(ROOT, 'audit', 'fix-pr-ids-14.json')
    data = json.load(open(f)) if os.path.exists(f) else {}
    cur = data.get('engineer-designs', [])
    for i in ALL_IDS:
        if i not in cur:
            cur.append(i)
    data['engineer-designs'] = cur
    json.dump(data, open(f, 'w'), indent=1)

#!/usr/bin/env python3
"""Engineer frames follow the app work merged since the pause (2026-11-16). Compared with the real app (orbyn-dev/orbyn-engineering origin/main, read only):
web/src/product/composer/access.ts (#588), web/src/features/thread/ApprovalCard.tsx (the card of #292), docs/crew.md "Worker approvals" (#588).

A  "Allow once" is "Allow" in the code's approval card: tc-denied, tc-side-needs-you and tc-phone-needs-you (text, aria-labels, descriptions). Not changed on purpose:
   mcpaccess-* (the MCP access dialog) and device-agent-permission (the Planned Device permission) really offer Allow once.
B  #588: the Full access row of the access menu reads "Allow commands and edits without prompts in this thread. Crew mode decides for crew workers."
   (composer-menus, composer-menus-engine, welcome-access, which draw the same ACCESS descriptions the app uses in the composer menu and the welcome step).
   In the two composer menus the row is two lines (the menu is 599 px wide, the widest its frame allows, and the row wraps).
C  The Engineer `phone` frame drew big Deny and Allow buttons; its approval is now the app's card (same markup as kit/fix_engineer_approval_card.py, #292) at phone width,
   with the action line wrapping.
Nothing else in the Engineer artifact shows #582 (Taskboard), #587 (the start answer's route), #585 or #586 (tool and ledger messages), and no frame says a worker's approval
expires after about a minute.

Idempotent: python3 kit/fix_engineer_merged_work.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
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
    """One exact replacement, asserted; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copies of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec


# A: Allow once -> Allow
for sid in ('tc-denied', 'tc-side-needs-you', 'tc-phone-needs-you'):
    edit('A allow', sid, lambda sec: sec.replace('Allow once', 'Allow'))
    a, b = span(sid)
    if 'Allow once' in src[a:b]:
        sys.exit('Allow once left in ' + sid)

# B: Full access row
FA_OLD = 'Allow commands and edits without prompts.'
FA_NEW = 'Allow commands and edits without prompts in this thread. Crew mode decides for crew workers.'
for sid in ('composer-menus', 'composer-menus-engine', 'welcome-access'):
    edit('B full access', sid, lambda sec: rep(sec, FA_OLD, FA_NEW, 1 if sec.count(FA_OLD) == 1 else 2))
D_NOTE = ' Full access allows commands and edits without prompts in this thread only; for crew workers, Crew mode decides.'
edit('B full access', 'composer-menus', lambda sec: sec if D_NOTE in sec else rep(
    sec, 'The access mode menu explains each mode in a few words.', 'The access mode menu explains each mode in a few words.' + D_NOTE))
edit('B full access', 'welcome-access', lambda sec: sec if D_NOTE in sec else rep(
    sec, 'The four access modes, each with the short description the composer menu shows.', 'The four access modes, each with the short description the composer menu shows.' + D_NOTE))

# B2: the longer Full access description does not fit one line of the 476 px menu: the menu is as wide as its frame allows (599 px) and that row wraps to two lines
ROW_OLD = '<div class="mi "><svg class="ic sm"><use href="#i-bolt"/></svg>Full access<span class="k">' + FA_NEW + '</span></div>'
ROW_NEW = ('<div class="mi " style="height:auto;min-height:38px;padding:6px 9px"><svg class="ic sm"><use href="#i-bolt"/></svg>Full access'
           '<span class="k" style="white-space:normal;text-align:right;min-width:0">' + FA_NEW + '</span></div>')
for sid in ('composer-menus', 'composer-menus-engine'):
    edit('B2 wrap', sid, lambda sec: rep(sec, ROW_OLD, ROW_NEW))
    edit('B2 wrap', sid, lambda sec: rep(sec, '<div class="menu" style="left:324px;bottom:62px;width:476px">', '<div class="menu" style="left:324px;bottom:62px;width:599px">'))

# C: phone approval card (markup of kit/fix_engineer_approval_card.py)
PH_OLD = ('<div class="ask" style="flex-direction:column;align-items:stretch"><span class="lab"><span class="dot amber"></span>Needs you</span>'
          '<span class="q"><span class="code">npm install browser-image-compression</span></span><span class="why">Adds 1 package (48 kB)</span>'
          '<div style="display:flex;gap:8px"><span class="ghost" style="flex:1;justify-content:center;height:40px">Deny</span>'
          '<span class="btn" style="flex:1;justify-content:center;height:40px">Allow</span></div></div>')
PH_NEW = ('<div class="ask apr" role="group" aria-label="Approval needed">'
          '<div class="apr-top"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span class="apr-wait">Waiting for approval</span></div>'
          '<div class="apr-tg"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg><span class="apr-c">npm install browser-image-compression</span></div>'
          '<div class="apr-kv"><span>Why</span><b>Adds 1 package (48 kB)</b></div>'
          '<div class="apr-line"><span class="ghost" role="button" aria-haspopup="menu">More</span>'
          '<span class="ghost apr-al" role="button">Always allow this command</span>'
          '<span class="ghost" role="button">Deny</span><span class="btn" role="button">Allow</span></div></div>')
edit('C phone card', 'phone', lambda sec: rep(sec, PH_OLD, PH_NEW))
P_OLD = 'opens a thread with Deny and Allow on an approval.'
P_NEW = ('opens a thread with the approval card on an approval: the command, Why, and More, Always allow this command, Deny and Allow, '
         'which wrap onto a second line at phone width.')
edit('C phone card', 'phone', lambda sec: rep(sec, P_OLD, P_NEW))

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
for k, v in sorted(CHANGED.items()):
    print('%-14s %s' % (k, ', '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(set().union(*CHANGED.values())) if CHANGED else 0, N_SECTIONS))

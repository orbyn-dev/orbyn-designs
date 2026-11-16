#!/usr/bin/env python3
"""Engineer frames tc-denied and tc-side-needs-you follow the app for a pending approval (2026-11-16). Read only comparison with orbyn-dev/orbyn-engineering origin/main:
web/src/features/thread/ApprovalCard.tsx ("Needs you · command" left, "Waiting for approval" right), web/src/features/thread/trail/blocks/CommandBlock.tsx
(the footer is exit code, duration and folder; a command that has not run has no exit and no duration), web/src/features/thread/ThreadView.tsx (the thread status for
awaiting_approval draws no timer) and web/src/product/runs/stateLabels.ts (awaiting_approval: "Waiting for you", already the thread header and the group label).

A  Footers: "Supervised · waiting 1m · ~/orbyn-engineering" (tc-denied) and "Waiting 1m" (tc-side-needs-you) become the folder only, "~/orbyn-engineering".
B  The amber block's top line is the card's: "Needs you · command" left, "Waiting for approval" right (class apr-top and apr-wait, as kit/fix_engineer_approval_card.py). The block is a column, full width: it drew as one cramped row of text, so the top line wrapped to three lines.
C  Descriptions of both frames say so. tc-phone-needs-you has no timer and no footer; it is unchanged.

Idempotent: python3 kit/fix_engineer_tc_footers.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
CHANGED = {}


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, pairs):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = sec
    for old, repl in pairs:
        if repl in new:
            continue
        if old in new:
            if new.count(old) != 1:
                sys.exit('%s: %d copies of %r' % (sid, new.count(old), old[:50]))
            new = new.replace(old, repl)
        else:
            sys.exit('%s: neither old nor new text for %r' % (sid, old[:50]))
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, []).append(sid)


LAB_OLD = '<div class="wn"><span class="lab"><span class="dot amber"></span>Needs you · command</span>'
LAB_NEW = ('<div class="wn" style="flex-direction:column;align-items:stretch"><div class="apr-top" style="display:flex;align-items:center;flex-wrap:wrap;gap:2px 10px"><span class="lab" style="white-space:nowrap"><span class="dot amber"></span>Needs you · command</span>'
           '<span class="apr-wait" style="margin-left:auto;color:var(--t3);font-size:12px;text-align:right;white-space:nowrap">Waiting for approval</span></div>')
D_OLD = ' While the request waits, the thread header says Waiting for you'
D_NEW = (' The card says Needs you · command and Waiting for approval, with no timer, and the footer shows the folder only, as the app does for a command that has not run. '
         'While the request waits, the thread header says Waiting for you')
S_OLD = 'The side chat answers itself; the main turn is not affected.'
S_NEW = 'The side chat answers itself; the main turn is not affected. The card says Needs you · command and Waiting for approval, with no timer, and the footer shows the folder only.'

edit('A footer', 'tc-denied', [('<span class="tfm">Supervised · waiting 1m <span class="t4">·</span> ~/orbyn-engineering</span>', '<span class="tfm">~/orbyn-engineering</span>')])
edit('A footer', 'tc-side-needs-you', [('<span class="tfm">Waiting 1m</span>', '<span class="tfm">~/orbyn-engineering</span>')])
edit('B top line', 'tc-denied', [(LAB_OLD, LAB_NEW)])
edit('B top line', 'tc-side-needs-you', [(LAB_OLD, LAB_NEW)])
edit('C description', 'tc-denied', [(D_OLD, D_NEW)])
edit('C description', 'tc-side-needs-you', [(S_OLD, S_NEW)])

for sid in ('tc-denied', 'tc-side-needs-you', 'tc-phone-needs-you'):
    a, b = span(sid)
    if 'waiting 1m' in src[a:b].lower():
        sys.exit('timer left in ' + sid)

open(PATH, 'w', encoding='utf-8').write(src)
for k in sorted(CHANGED):
    print(k, CHANGED[k])
print('sections', src.count('<section id="'))

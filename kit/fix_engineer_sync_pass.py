#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 1: the 16 sync-* frames.

Every sync-* section was last changed by #237 (label and sentence only), which is not a full pass, so all 16 are in
scope. They stay target design ("After the beta", "Target design: the account is off in this beta build.").
Defects found in the look, fixed in the frame (no CSS or anything outside the 16 sections is touched):
  - "end-to-end test" in the chat reply of 12 frames (the claims list) -> "One test still expects the old page."
  - absolute claims we cannot back: "Nothing is lost", "Nothing was lost", "the same on every signed-in computer"
  - amber on a status that does not need the person (sync-line, sync-conflict): neutral dot instead; amber is only Needs you
  - sync-line legend: the Couldn't sync icon is red, as its text says (red is only for failed)
  - sync-conflict-resolved: the description said nothing needs undoing while the frame has an Undo button, and the
    footer reads Synced while the second row was not reviewed
  - "Phase 1" in a visible description; "never blocks work" -> "does not block work"
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_sync_pass.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['sync-line', 'sync-popover', 'sync-popover-offline', 'sync-popover-failed', 'sync-popover-not-connected',
       'sync-popover-sample-later', 'sync-paused', 'sync-paused-reason', 'sync-paused-reason-deletion',
       'sync-paused-reason-protection', 'sync-paused-reason-keybindings', 'sync-paused-reason-unknown',
       'sync-conflict', 'sync-conflict-resolved', 'sync-first-sync', 'sync-line-narrow']
src = open(PATH, encoding='utf-8').read()

NEUTRAL_DOT = '<i class="ac-d" aria-hidden="true" style="background:var(--t2)"></i>'
# (sections or None for all, old, new, exact number of sections where it must apply)
RULES = [
    (None, 'One end-to-end test still expects the old page.', 'One test still expects the old page.', 12),
    (['sync-line'], 'Review changes (amber, because it asks you to look)',
     'Review changes (neutral: Orbyn already kept the newer change)', 1),
    (['sync-line'], 'Phase 1 syncs personal settings only; the status never mentions threads.',
     'Sync covers personal settings only; the status does not mention threads.', 1),
    (['sync-line', 'sync-conflict'], '<i class="ac-d amber" aria-hidden="true"></i>', NEUTRAL_DOT, 2),
    (['sync-conflict'], '<i class="ac-d amber"></i>', '<i class="ac-d" style="background:var(--t2)"></i>', 1),
    (['sync-line'], '<svg class="ic xs" aria-hidden="true"><use href="#i-alert"/></svg>Couldn’t sync',
     '<svg class="ic xs" aria-hidden="true" style="color:var(--red)"><use href="#i-alert"/></svg>Couldn’t sync', 1),
    (['sync-popover', 'sync-line-narrow'], 'Your settings are the same on every signed-in computer.',
     'Your settings sync to your other signed-in computers.', 2),
    (['sync-popover-offline'], 'Nothing is lost; the changes sit on this computer.',
     'The changes are kept on this computer.', 1),
    (['sync-popover-failed'], 'Nothing was lost; it is kept here.', 'It is kept here.', 1),
    (['sync-conflict'], 'Amber marks it as something to look at; nothing is blocked and nothing is lost.',
     'The status is neutral, not amber, because nothing is blocked and nothing needs you.', 1),
    (['sync-conflict-resolved'], 'Nothing here needs undoing; changing it again is a normal setting change that syncs.',
     'Undo puts the other value back. The second row is unchanged: Orbyn had already kept its newer change, so '
     'nothing is waiting and the footer reads Synced. Changing a value again is a normal setting change that syncs.', 1),
    (['sync-first-sync'], 'and it never blocks work.', 'and it does not block work.', 1),
]


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


for ids, old, new, expect in RULES:
    hit = 0
    for sid in (ids or IDS):
        a, b = span(sid)
        sec = src[a:b]
        if old in sec:
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
        elif new in sec:
            hit += 1
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))
open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d sync frames checked' % len(IDS))

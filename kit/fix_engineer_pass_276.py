#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 276: crew-budget-exhausted draws the line the app draws.

The stage's Board card drew "Stopped · budget: opencode reached 500k tokens.
Nothing failed; the work so far is kept." The app never draws that. A stopped
card draws one muted sentence with no label in front: the card's own `reason`
if present, else for stop_reason "budget" STOP_SENTENCE
"The task used up its budget, so the worker stopped."
(web/src/features/crew/board/model.ts stopLine; BoardView.tsx draws it as a
bd-ln line; web/src/features/crew/board/board.test.tsx "draws each stopped
card's sentence for its stop reason ..." asserts it for the Budget task).
The stage line reuses the markup kc8-stopped-reasons draws. Only
artifacts/crew-designs.html is written. A missing exact string prints the
caption and exits 1 with nothing written; a second run prints "already
applied" and writes nothing. --dry-run writes nothing.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')
SID = 'crew-budget-exhausted'
PIN = 'Pass 276 (app origin/main b571977a6)'
PIN_SENTENCE = ' ' + PIN + '.'
DRY = '--dry-run' in sys.argv

SENTENCE = 'The task used up its budget, so the worker stopped.'
OLD_LINE = ('<div class="ln t9q">Stopped · budget: opencode reached 500k tokens. '
            'Nothing failed; the work so far is kept.</div>')
NEW_LINE = '<div class="ln" style="display:block;line-height:1.4">%s</div>' % SENTENCE

OLD_CAP = (' with the reason in words and no button, and the stopped task is also')
NEW_CAP = (
    ' and draws one muted sentence with no label in front of it and no button: '
    'the service’s budget sentence, “%s” '
    '(web/src/features/crew/board/model.ts STOP_SENTENCE and stopLine, drawn by '
    'BoardView.tsx; web/src/features/crew/board/board.test.tsx “draws each '
    'stopped card\'s sentence for its stop reason, the service\'s own first, and '
    'nothing for a cancelled card or an unknown reason” asserts it for the '
    'Budget task, and that a card with its own sentence draws that one instead). '
    'The budget limit (turns, minutes or tokens) is not on the card, and the '
    'column already says Stopped, so the card says no more than that sentence. '
    'The stopped task is also' % SENTENCE
)


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def fail(cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (SID, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def strip(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def main():
    text = read(CREW)
    before = len(text.encode('utf-8'))
    if text.count('<section id="%s">' % SID) != 1:
        print('section %s not found exactly once' % SID)
        sys.exit(1)
    a = text.index('<section id="%s">' % SID)
    b = text.index('</section>', a) + len('</section>')
    sec = text[a:b]
    ca = sec.index('</h2><p>') + len('</h2><p>')
    cap = sec[ca:sec.index('</p><div class="stage">')]
    if PIN in cap:
        assert text.count(PIN) == 1 and sec.count(NEW_LINE) == 1
        assert OLD_LINE not in sec
        print('Pass 276: already applied (crew-designs.html %d bytes)' % before)
        return
    if cap.count(OLD_CAP) != 1:
        fail(cap, 'caption stopped-card sentence', OLD_CAP, cap.count(OLD_CAP))
    if sec.count(OLD_LINE) != 1:
        fail(cap, 'stage line', OLD_LINE, sec.count(OLD_LINE))
    new_cap = cap.replace(OLD_CAP, NEW_CAP, 1) + PIN_SENTENCE
    new_sec = sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    new_sec = new_sec.replace(OLD_LINE, NEW_LINE, 1)
    for gone in ('500k tokens', 'Stopped · budget', 'reason in words'):
        assert gone not in new_sec.split('<div class="stage">')[0].replace(
            'Stopped · Cancelled', '') or gone not in ('500k tokens',), gone
    assert '500k tokens' not in new_sec and 'Stopped · budget' not in new_sec
    out = text[:a] + new_sec + text[b:]
    assert out.count(PIN) == 1 and out.count('<section') == text.count('<section')
    after = len(out.encode('utf-8'))
    if DRY:
        print('Pass 276: dry run. crew-designs.html %d -> %d bytes, nothing written' % (before, after))
    else:
        with open(CREW, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        print('Pass 276: applied. crew-designs.html %d -> %d bytes' % (before, after))
    print('old caption: %s' % strip(cap))
    print('new caption: %s' % strip(new_cap))
    print('stage before: %s' % OLD_LINE)
    print('stage after: %s' % NEW_LINE)


main()

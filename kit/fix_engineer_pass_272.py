#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 272: kc10-notify-task-stopped goes from Planned to Beta.

App pull request #2182 (merge d8e1a4261) made a task the service stopped for
"budget" or "repeated_failure" a tripwire_stop Needs you item with no autopilot
tripwire event (needs_you.rs self_stop, SELF_STOP_DAYS = 7; tests in
crates/orbyn-core/src/crew/tests/self_stops.rs). lead_stopped and engine_error
stay unlisted; an older stop is not a new wait. Only artifacts/crew-designs.html
is written. A missing exact string prints the caption and exits 1 with nothing
written; a second run prints "already applied" and writes nothing.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')
SID = 'kc10-notify-task-stopped'
PIN = 'Pass 272 (app origin/main d8e1a4261)'
PIN_SENTENCE = ' ' + PIN + '.'

OLD_H2 = 'Device notification: a task stopped for its budget (Planned)'
NEW_H2 = 'Device notification: a task stopped for its budget'
TOC_OLD = '<a href="#%s">%s</a>' % (SID, OLD_H2)
TOC_NEW = '<a href="#%s">%s</a>' % (SID, NEW_H2)

OPEN_START = 'Planned, because the words are built (app pull request #2171, '
OPEN_END = ' When the item exists, the service words a trip-wire stop by its stop reason'
NEW_OPEN = (
    'Beta (service tests: crates/orbyn-core/src/crew/tests/self_stops.rs '
    'a_budget_stop_is_listed_with_its_sentence_and_can_be_dismissed, '
    'a_repeated_failure_stop_is_listed_with_its_sentence, '
    'a_stop_the_lead_asked_for_is_not_listed and an_old_stop_is_not_a_new_wait; '
    'words: crates/orbyn-core/src/crew/tests/needs_you.rs '
    'a_trip_wire_stop_says_why_in_the_words_the_board_uses; web: '
    'web/src/features/crew/notify/text.test.ts ‘says a stop was a budget only '
    'when its reason says budget’; app pull requests #2171 and #2182). '
    'The service lists a task it stopped itself for “budget” or '
    '“repeated_failure” as a Needs you item (kind tripwire_stop, dismissible) '
    'with no autopilot trip-wire event: the stored stop reason is the record '
    '(self_stop in crates/orbyn-core/src/crew/needs_you.rs). It is listed for '
    '7 days after the stop (SELF_STOP_DAYS); an older stop is not a new wait, '
    'so an upgrade raises no burst of old notifications. A stop the lead asked '
    'for (lead_stopped, “The lead stopped this task.”) and an engine error '
    '(engine_error, “The worker’s engine stopped with an error.”) are '
    'deliberately not listed, so they never raise a device notification.'
)
CAP_EDITS = [
    ('stop-words lead-in',
     ' When the item exists, the service words a trip-wire stop by its stop reason',
     ' The service words a trip-wire stop by its stop reason'),
    ('stays Planned',
     ', and the frame stays Planned.',
     '.'),
]
SIBLINGS = [
    ('crew-budget-exhausted',
     'a budget stop is not an inbox row: only a trip-wire stop (too many denials, possible injected instructions) is one.',
     'the stopped task is also a Needs you item in the inbox, not a board card (since app pull request #2182 a budget stop, or a repeated-failure stop, within 7 days is listed with its own sentence and can be dismissed; the Board’s Needs you column stays for tasks that wait for an answer).'),
    ('kc8-resumed-stopped-again',
     'Unlike a budget stop, this stop is also a Needs you row,',
     'Like a budget stop (since app pull request #2182), this stop is also a Needs you row,'),
]
POST_TEXT = ('Beta (service tests: crates/orbyn-core/src/crew/tests/self_stops.rs')

PILL_RE = re.compile(
    r'<span class="cwpv" title="Planned: a budget stop reaching the Needs you '
    r'list is not confirmed[^"]*" style="[^"]*">Planned</span>')


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def section_of(text):
    a = text.index('<section id="%s">' % SID)
    b = text.index('</section>', a) + len('</section>')
    return a, b


def fail(cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (SID, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def caption_of(sec):
    a = sec.index('</h2><p>') + len('</h2><p>')
    return sec[a:sec.index('</p><div class="stage">')]


def main():
    text = read(CREW)
    before = len(text.encode('utf-8'))
    if SID not in text:
        print('section %s not found' % SID)
        sys.exit(1)
    a, b = section_of(text)
    sec = text[a:b]
    cap = caption_of(sec)
    if PIN in cap:
        assert text.count(PIN) == 3 and PIN_SENTENCE in cap
        assert text.count(TOC_NEW) == 1 and text.count(TOC_OLD) == 0
        print('Pass 272: already applied (crew-designs.html %d bytes)' % before)
        return
    if not cap.startswith(OPEN_START):
        fail(cap, 'caption opening', OPEN_START, cap[:80])
    if cap.count(OPEN_END) != 1:
        fail(cap, 'end of the unconfirmed sentences', OPEN_END, cap.count(OPEN_END))
    new_cap = NEW_OPEN + cap[cap.index(OPEN_END):]
    for what, old, new in CAP_EDITS:
        if new_cap.count(old) != 1:
            fail(cap, what, old, new_cap.count(old))
        new_cap = new_cap.replace(old, new, 1)
    for gone in ('is not confirmed', 'crew_tasks_with_autopilot_event',
                 'writes the event by hand', 'not an inbox row', 'stays Planned'):
        assert gone not in new_cap, gone
    new_cap += PIN_SENTENCE
    if sec.count('<h2>%s</h2>' % OLD_H2) != 1:
        fail(cap, 'old h2', OLD_H2, sec.count('<h2>%s</h2>' % OLD_H2))
    if text.count(TOC_OLD) != 1:
        fail(cap, 'old toc link', TOC_OLD, text.count(TOC_OLD))
    if len(PILL_RE.findall(sec)) != 1:
        fail(cap, 'stage Planned pill', PILL_RE.pattern, len(PILL_RE.findall(sec)))
    new_sec = sec.replace('<h2>%s</h2>' % OLD_H2, '<h2>%s</h2>' % NEW_H2, 1)
    new_sec = new_sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    # No frame on the crew page draws a Beta pill in its stage, so the pill goes.
    new_sec = PILL_RE.sub('', new_sec, count=1)
    assert 'Planned' not in new_sec[new_sec.index('<div class="stage">'):]
    out = text[:a] + new_sec + text[b:]
    out = out.replace(TOC_OLD, TOC_NEW, 1)
    # Two other captions said a budget stop is not a Needs you row; since #2182 it is.
    for sid, old, new in SIBLINGS:
        sa = out.index('<section id="%s">' % sid)
        sb = out.index('</section>', sa)
        if out[sa:sb].count(old) != 1:
            fail(cap, 'sibling %s' % sid, old, out[sa:sb].count(old))
        out = out[:sa] + out[sa:sb].replace(old, new, 1) + out[sb:]
        pa = out.index('</p>', sa)
        out = out[:pa] + PIN_SENTENCE + out[pa:]
    assert out.count(PIN) == 3 and out.count('<section id=') == text.count('<section id=')
    assert out.count('<section') == text.count('<section')
    with open(CREW, 'w', encoding='utf-8', newline='') as f:
        f.write(out)
    after = len(out.encode('utf-8'))
    print('Pass 272: applied. crew-designs.html %d -> %d bytes' % (before, after))
    print('old caption: %s' % re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', cap)))
    print('new caption: %s' % re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', new_cap)))


main()

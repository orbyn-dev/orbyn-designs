#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 275: the Custom marker after Undo or Reset on a Not set row.

App pull request #2195 (merge 607136b23; Keybindings.tsx, Keybindings.test.tsx
and web/e2e/real/keybinding-remove.spec.ts, read at 3dd2f4251): the real
service lists a rule saved back on its built-in key (Undo of Remove shortcut,
or Reset to default on a Not set row) as custom: true, and the page hides the
Custom marker, and keeps Reset to default off, whenever the key equals the
built-in one (isCustom in Keybindings.tsx). Remove shortcut is then offered.

Only artifacts/engineer-designs-2.html is written; page 1 and the crew page are
read for the size guard and the section counts. Captions changed (pin
"Pass 275 (app origin/main 3dd2f4251)" appended once each):
  s-x-keys-remove-menu, s-x-keys-remove-done, s-x-keys-remove-unbound-menu,
  s-x-keys-remove-narrow (a sentence saying why it stays Planned).
s-x-keys-remove-refused is not touched (nothing in #2195 concerns it). No
stage, h2 or table-of-contents link changes: the stages draw the Not set row
and the enabled Reset to default, which is what the built page draws.

--out-page1 PATH, --out-page2 PATH, --out-crew PATH read (page 2 also writes)
those working copies instead of the artifacts. --dry-run exercises every
assertion and writes nothing. A second run prints "already applied". A missing
exact string prints the caption and exits 1 with nothing written.
Page 1 size guard: fail at >= 16,600,000 bytes, warn above 16,500,000.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
PAGE1 = os.path.join(ARTIFACTS, 'engineer-designs.html')
PAGE2 = os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.join(ARTIFACTS, 'crew-designs.html')

PIN = 'Pass 275 (app origin/main 3dd2f4251)'
PIN_SENTENCE = ' ' + PIN + '.'
PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

TEST = ('‘does not call a rule custom when it sits on its own built-in key, '
        'as after Undo, and offers no Reset for it’')
REAL = 'web/e2e/real/keybinding-remove.spec.ts'

# (sid, what, old, new); every old must occur exactly once in its caption.
EDITS = [
    ('s-x-keys-remove-menu', 'custom row definition',
     'a row the person moved or added (custom) keeps Reset to default only,',
     'a row the person moved or added (custom, on a key other than its built-in one) keeps Reset to default only,'),
    ('s-x-keys-remove-menu', 'restored row sentence',
     'as in s-x-keys-reset-menu-default. Choosing Remove shortcut saves at once',
     'as in s-x-keys-reset-menu-default. The menu is the same on a row put back on its built-in key by Undo, or by Reset to default on a Not set row: '
     'the real service lists that rule as custom: true, but the page counts a rule on its own built-in key as not custom (isCustom in Keybindings.tsx), '
     'so Remove shortcut is offered and Reset to default is off (test ' + TEST + ', app pull request #2195). '
     'Choosing Remove shortcut saves at once'),
    ('s-x-keys-remove-done', 'custom marker sentence',
     'The Custom marker follows the service’s custom flag: the mock restores the default key as a non-custom rule, so no marker shows there; '
     'whether the real service flags the restored rule custom is unconfirmed (not drawn).',
     'After Undo the real service lists the restored rule as custom: true even on its built-in key (' + REAL + ', app pull request #2195), '
     'but the page hides the Custom marker whenever the key equals the built-in one (isCustom in Keybindings.tsx): the restored Toggle terminal row shows its ⌘J key caps with no Custom marker '
     '(not drawn; the frame shows the Not set row). Its menu then offers Remove shortcut and a disabled Reset to default (“Already the default”), '
     'because Reset to default is enabled only while the key differs from the built-in one (test ' + TEST + ').'),
    ('s-x-keys-remove-done', 'service memory sentence',
     'and the row is then not listed until its key is saved back.',
     'and the row is then not listed until its key is saved back; the real spec asserts that the service stops listing the removed rule and lists it again after Undo.'),
    ('s-x-keys-remove-unbound-menu', 'unbound memory sentence',
     'The row is the page’s own memory: once the page is left, the service does not list it.',
     'The row is the page’s own memory: once the page is left, the service does not list it. '
     'After Reset the service lists the saved-back rule as custom: true on its built-in key (' + REAL + ' ‘Reset to default on a Not set row saves the built-in key back through the same route’, app pull request #2195), '
     'and the page hides the Custom marker there: the restored row shows ⌘J with no Custom marker, and its menu offers Remove shortcut with Reset to default off (test ' + TEST + ').'),
    ('s-x-keys-remove-narrow', 'narrow reason',
     'so it is not confirmed from the source.',
     'so it is not confirmed from the source; app pull request #2195 (read at 3dd2f4251) changes the Custom marker and the real Remove spec only, no layout or CSS, so the frame stays Planned.'),
]
PLANNED_AFTER = {'s-x-keys-remove-narrow'}
BETA_AFTER = {'s-x-keys-remove-menu', 's-x-keys-remove-done',
              's-x-keys-remove-unbound-menu', 's-x-keys-remove-refused'}
CHANGED = ['s-x-keys-remove-menu', 's-x-keys-remove-done',
           's-x-keys-remove-unbound-menu', 's-x-keys-remove-narrow']
OLD_GONE = ('unconfirmed', 'non-custom rule', 'follows the service’s custom flag')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else PAGE1
READ2 = os.path.abspath(arg('--out-page2')) if arg('--out-page2') else PAGE2
READC = os.path.abspath(arg('--out-crew')) if arg('--out-crew') else CREW


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def blen(text):
    return len(text.encode('utf-8'))


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in re.findall(r'\bid="([^"]+)"', text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def section_span(text, sid):
    marker = '<section id="%s">' % sid
    assert text.count(marker) == 1, (sid, text.count(marker))
    a = text.index(marker)
    return a, text.index('</section>', a) + len('</section>')


def caption_of(sec):
    a = sec.index('</h2><p>') + len('</h2><p>')
    return sec[a:sec.index('</p><div class="stage">')]


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line' % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


def main():
    page1 = read_text(READ1)
    page2 = read_text(READ2)
    crew = read_text(READC)
    n1, n2 = blen(page1), blen(page2)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    size_guard(n1, 'input (read only, never written)')
    assert imbalance(page2) == (0, 0), imbalance(page2)
    assert duplicate_ids(page2) == {}, duplicate_ids(page2)
    sections = page2.count('<section id=')
    assert sections == page2.count('</section>'), 'section count'
    for sid in CHANGED + ['s-x-keys-remove-refused']:
        assert page1.count('<section id="%s">' % sid) == 0 and crew.count('<section id="%s">' % sid) == 0, sid

    applied = [caption_of(page2[slice(*section_span(page2, sid))]).count(PIN) for sid in CHANGED]
    if all(applied):
        assert page2.count(PIN) == len(CHANGED) and all(n == 1 for n in applied)
        print('Pass 275: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    assert not any(applied), 'pass 275 half applied: %r' % applied
    assert page2.count(PIN) == 0

    planned_before, beta_before = page2.count(LABEL_PLANNED), page2.count(LABEL_BETA)
    out = page2
    report = []
    for sid in CHANGED:
        a, b = section_span(out, sid)
        sec = out[a:b]
        cap = caption_of(sec)
        new_cap = cap
        for esid, what, old, new in EDITS:
            if esid != sid:
                continue
            if new_cap.count(old) != 1:
                missing(sid, cap, what, old, new_cap.count(old))
            new_cap = new_cap.replace(old, new, 1)
        for gone in OLD_GONE:
            assert gone not in new_cap, (sid, gone)
        new_cap += PIN_SENTENCE
        assert new_cap.count(PIN) == 1
        assert sec.count('<p>%s</p>' % cap) == 1, sid
        new_sec = sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
        assert imbalance(new_sec) == (0, 0), sid
        out = out[:a] + new_sec + out[b:]
        report.append((sid, cap, new_cap))

    # The refused frame is untouched, and the labels do not move.
    ra, rb = section_span(out, 's-x-keys-remove-refused')
    assert PIN not in out[ra:rb]
    assert out.count(PIN) == len(CHANGED) == 4
    assert out.count(LABEL_PLANNED) == planned_before and out.count(LABEL_BETA) == beta_before
    for sid in PLANNED_AFTER:
        s = out[slice(*section_span(out, sid))]
        assert LABEL_PLANNED in s.split('</h2>')[0] or caption_of(s).startswith('Planned'), sid
        assert caption_of(s).startswith('Planned'), sid
    for sid in BETA_AFTER:
        assert caption_of(out[slice(*section_span(out, sid))]).startswith('Beta'), sid
    assert out.count('<section id=') == sections == out.count('</section>')
    assert imbalance(out) == (0, 0) and duplicate_ids(out) == {}
    assert re.findall(r'<section id="([^"]+)">', out) == re.findall(r'<section id="([^"]+)">', page2)
    n2_after = blen(out)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    size_guard(n1, 'output (unchanged)')
    print('Pass 275: %s. engineer-designs-2.html %d -> %d bytes'
          % ('dry run, nothing written' if DRY else 'applied', n2, n2_after))
    print('counts asserted: sections %d, pins %d, Planned labels %d, Beta labels %d, edits %d'
          % (sections, len(CHANGED), planned_before, beta_before, len(EDITS)))
    for sid, old, new in report:
        print('--- %s' % sid)
        print('old caption: %s' % strip_tags(old))
        print('new caption: %s' % strip_tags(new))


main()

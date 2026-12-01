#!/usr/bin/env python3
"""Crew pass 256: two built frames flip Planned -> Beta on the Crew page.

App origin/main is ad0229f5d. The pin "Pass 256 (app origin/main ad0229f5d)" is appended once to
each changed caption. The frames carry no label span, so the caption's first word is the status.

  dash-right-now-idle
      Caption opening "Planned. When the service says the crew is idle" becomes "Beta. Built in
      the app (rightNow.test.tsx “says Idle in the heading when the whole crew is idle”). When
      the service says the crew is idle". The rest of the caption and every picture byte stay.

  guard-held-second-key
      Caption opening "Planned: the ledger has no “second key still reviewing” state, so the app
      draws no such row." becomes "Beta. The Held for a second key row and its decision chain
      are built in the app (guard.test.tsx “holds a command for a second key and shows the whole
      chain”)." The rest of the caption and every picture byte stay.

Every other pill and caption sentence is left alone: the stage's own Planned pills are untouched
and their counts are asserted before and after. The two h2 titles are not listed edits and stay
byte-identical. Only the two captions change, plus their pins.

The page has 660 sections. The two section deltas are +132 and +104 bytes, so the page grows by 236
bytes net, inside 3,000. The target sections are balanced HTML before and after; the page's
whole-document imbalance (existing markup above these sections) is asserted unchanged.

--out PATH reads and writes that copy instead of artifacts/crew-designs.html. --dry-run exercises
every assertion and writes nothing. A second run prints "already applied" and writes nothing. If
an exact string is missing, the caption is printed and the script exits 1 without writing.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

_PIN256 = 'Pass 256 (app origin/main ad0229f5d)'
_PIN_SENTENCE256 = ' ' + _PIN256 + '.'

_DASH256 = 'dash-right-now-idle'
_GUARD256 = 'guard-held-second-key'
_IDS256 = (_DASH256, _GUARD256)

_DASH_TITLE256 = 'Dashboard: Right now, idle (Planned)'
_GUARD_TITLE256 = 'Guard under Full: held for a second vendor (Planned)'

_DASH_OLD256 = 'Planned. When the service says the crew is idle'
_DASH_NEW256 = (
    'Beta. Built in the app (rightNow.test.tsx \u201csays Idle in the heading '
    'when the whole crew is idle\u201d). When the service says the crew is idle'
)
_GUARD_OLD256 = (
    'Planned: the ledger has no \u201csecond key still reviewing\u201d state, so '
    'the app draws no such row.'
)
_GUARD_NEW256 = (
    'Beta. The Held for a second key row and its decision chain are built in '
    'the app (guard.test.tsx \u201cholds a command for a second key and shows '
    'the whole chain\u201d).'
)

_EXPECTED_SECTIONS256 = 660
_EXPECTED_SECTION_TAGS256 = 678
_SECTION_DELTAS256 = {_DASH256: 132, _GUARD256: 104}
_PAGE_DELTA256 = sum(_SECTION_DELTAS256.values())
_GROWTH_LIMIT256 = 3_000
_PAGE_LIMIT256 = 8_000_000

# Sanity checks on the strings and counts built above.
assert _PIN256 == 'Pass 256 (app origin/main ad0229f5d)'
assert _PIN256.count('ad0229f5d') == 1 and _PIN256.endswith(')')
assert not _PIN256.endswith('.') and _PIN256.count('Pass') == 1
assert len(_PIN256.encode('utf-8')) == 36, len(_PIN256.encode('utf-8'))
assert _PIN_SENTENCE256 == ' ' + _PIN256 + '.'
assert _PIN_SENTENCE256.endswith(_PIN256 + '.')
assert len(_PIN_SENTENCE256.encode('utf-8')) == 38

assert _DASH256 == 'dash-right-now-idle'
assert _GUARD256 == 'guard-held-second-key'
assert _IDS256 == (_DASH256, _GUARD256)
assert _DASH_TITLE256 == 'Dashboard: Right now, idle (Planned)'
assert _GUARD_TITLE256 == 'Guard under Full: held for a second vendor (Planned)'
assert _DASH_TITLE256.endswith(' (Planned)')
assert _GUARD_TITLE256.endswith(' (Planned)')

assert _DASH_OLD256 == 'Planned. When the service says the crew is idle'
assert _DASH_OLD256.startswith('Planned. ')
assert _DASH_OLD256.count('Planned') == 1
assert len(_DASH_OLD256.encode('utf-8')) == 47
assert _DASH_NEW256.startswith('Beta. Built in the app (rightNow.test.tsx \u201c')
assert _DASH_NEW256.endswith('When the service says the crew is idle')
assert _DASH_NEW256.count('\u201c') == 1 and _DASH_NEW256.count('\u201d') == 1
assert '"' not in _DASH_NEW256 and _DASH_NEW256.count('Planned') == 0
assert 'says Idle in the heading when the whole crew is idle' in _DASH_NEW256
assert len(_DASH_NEW256.encode('utf-8')) == 141
assert len(_DASH_NEW256.encode('utf-8')) - len(
    _DASH_OLD256.encode('utf-8')) == 94

assert _GUARD_OLD256.startswith('Planned: the ledger has no \u201csecond key')
assert _GUARD_OLD256.endswith('so the app draws no such row.')
assert _GUARD_OLD256.count('\u201c') == 1 and _GUARD_OLD256.count('\u201d') == 1
assert _GUARD_OLD256.count('Planned') == 1
assert len(_GUARD_OLD256.encode('utf-8')) == 96
assert _GUARD_NEW256.startswith('Beta. The Held for a second key row')
assert _GUARD_NEW256.endswith('the whole chain\u201d).')
assert _GUARD_NEW256.count('\u201c') == 1 and _GUARD_NEW256.count('\u201d') == 1
assert '"' not in _GUARD_NEW256 and _GUARD_NEW256.count('Planned') == 0
assert 'holds a command for a second key and shows the whole chain' in _GUARD_NEW256
assert len(_GUARD_NEW256.encode('utf-8')) == 162
assert len(_GUARD_NEW256.encode('utf-8')) - len(
    _GUARD_OLD256.encode('utf-8')) == 66

assert len(_DASH_NEW256.encode('utf-8')) + len(
    _PIN_SENTENCE256.encode('utf-8')) - len(_DASH_OLD256.encode('utf-8')) == 132
assert len(_GUARD_NEW256.encode('utf-8')) + len(
    _PIN_SENTENCE256.encode('utf-8')) - len(_GUARD_OLD256.encode('utf-8')) == 104
assert _SECTION_DELTAS256 == {_DASH256: 132, _GUARD256: 104}
assert _PAGE_DELTA256 == 236, _PAGE_DELTA256
assert _PAGE_DELTA256 < _GROWTH_LIMIT256
assert _EXPECTED_SECTIONS256 == 660
assert _EXPECTED_SECTION_TAGS256 == 678


def _arg256(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


_OUT256 = _arg256('--out')
_DRY256 = '--dry-run' in sys.argv
_READ256 = os.path.abspath(_OUT256) if _OUT256 else PAGE
assert os.path.exists(_READ256), _READ256
_WRITE256 = None if _DRY256 else _READ256


def _read_text256(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def _write_text256(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (
        path, os.path.getsize(path), len(data))


def _sha256256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def _blen256(text):
    return len(text.encode('utf-8'))


def _sub256(s, old, new, what=''):
    n = s.count(old)
    assert n == 1, ('pass256: replace count', n, what or old[:110])
    return s.replace(old, new, 1)


class _Bal256(HTMLParser):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle',
            'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad += 1


def _balance256(html):
    p = _Bal256()
    p.feed(html)
    return p.bad, len(p.stack)


def _section_ids256(text):
    return re.findall(r'<section id="([^"]+)">', text)


def _read_section256(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, ('pass256: section marker count', sid, n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, ('pass256: nested section', sid)
    assert sec.count('</section>') == 1, ('pass256: nested section close', sid)
    return sec


def _h2_of256(sec, sid):
    n = sec.count('<h2>')
    assert n == 1, ('pass256: h2 count', sid, n)
    assert sec.count('</h2>') == 1, ('pass256: h2 close', sid)
    start = sec.index('<h2>') + len('<h2>')
    end = sec.index('</h2>')
    title = sec[start:end]
    assert title and '<' not in title and '>' not in title, (sid, 'h2 text')
    return title


def _caption_of256(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, ('pass256: empty caption', sid)
    assert '<' not in cap and '>' not in cap, ('pass256: caption has markup', sid)
    return h2_end, p_end, cap


def _set_caption256(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    n = sec.count(old)
    assert n == 1, ('pass256: old caption count', sid, n)
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, ('pass256: new caption', sid)
    assert out.count(old) == 0, ('pass256: old caption remains', sid)
    return out


def _outside_chunks256(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        n = text.count(piece)
        assert n == 1, ('pass256: outside piece count', label, n)
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, ('pass256: overlapping allowed spans', label)
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def _missing256(sid, cap, what, wanted, found):
    print('page: missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def _title256(sid):
    if sid == _DASH256:
        return _DASH_TITLE256
    if sid == _GUARD256:
        return _GUARD_TITLE256
    raise AssertionError(sid)


def _old256(sid):
    if sid == _DASH256:
        return _DASH_OLD256
    if sid == _GUARD256:
        return _GUARD_OLD256
    raise AssertionError(sid)


def _new256(sid):
    if sid == _DASH256:
        return _DASH_NEW256
    if sid == _GUARD256:
        return _GUARD_NEW256
    raise AssertionError(sid)


def _before256(sid):
    if sid == _DASH256:
        planned, cwpv = 4, 2
    elif sid == _GUARD256:
        planned, cwpv = 6, 3
    else:
        raise AssertionError(sid)
    return {
        'planned': planned,
        'old_open': 1,
        'new_open': 0,
        'pin': 0,
        'cwpv': cwpv,
        'st_planned': 0,
    }


def _after256(sid):
    if sid == _DASH256:
        planned, cwpv = 3, 2
    elif sid == _GUARD256:
        planned, cwpv = 5, 3
    else:
        raise AssertionError(sid)
    return {
        'planned': planned,
        'old_open': 0,
        'new_open': 1,
        'pin': 1,
        'cwpv': cwpv,
        'st_planned': 0,
    }


def _counts256(sec, sid):
    cap = _caption_of256(sec, sid)[2]
    return {
        'planned': sec.count('Planned'),
        'old_open': cap.count(_old256(sid)),
        'new_open': cap.count(_new256(sid)),
        'pin': sec.count(_PIN256),
        'cwpv': sec.count('<span class="cwpv"'),
        'st_planned': sec.count('<span class="st planned"'),
    }


def _build_caption256(cap, sid):
    old, new = _old256(sid), _new256(sid)
    out = _sub256(cap, old, new, 'pass256: caption opening ' + sid)
    assert out.startswith(new), sid
    assert out.count(_PIN256) == 0, sid
    out = out.rstrip(' ') + _PIN_SENTENCE256
    assert out.count(_PIN256) == 1 and out.endswith(_PIN_SENTENCE256), sid
    return out


def _preflight256(sec, sid):
    """Print the caption and stop before any write if an exact string is missing."""
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, ('pass256: nested section', sid)
    assert sec.count('</section>') == 1, ('pass256: nested section close', sid)
    _, _, cap = _caption_of256(sec, sid)

    title = _h2_of256(sec, sid)
    if title != _title256(sid):
        _missing256(sid, cap, 'h2 title (left unchanged by this pass)',
                    _title256(sid), title)
    old = _old256(sid)
    if not cap.startswith(old) or cap.count(old) != 1:
        _missing256(sid, cap, 'caption opening', old, cap.count(old))
    if cap.count(_new256(sid)) != 0:
        _missing256(sid, cap, 'new caption opening before the edit', 0,
                    cap.count(_new256(sid)))
    if sec.count(_PIN256) != 0 or cap.count(_PIN256) != 0:
        _missing256(sid, cap, 'pin before the edit', 0, sec.count(_PIN256))
    if not cap.rstrip(' ').endswith('.') or cap.endswith('  '):
        _missing256(sid, cap, 'caption ending',
                    'a caption ending in "." with at most one trailing space',
                    cap[-20:])

    counts = _counts256(sec, sid)
    assert counts == _before256(sid), (sid, counts, _before256(sid))
    assert _balance256(sec) == (0, 0), (sid, 'section is unbalanced',
                                       _balance256(sec))
    return cap, _build_caption256(cap, sid)


def _verify256(sec, sid, cap_new=None):
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, ('pass256: nested section', sid)
    assert sec.count('</section>') == 1, ('pass256: nested section close', sid)
    assert _h2_of256(sec, sid) == _title256(sid), (sid, 'h2 title changed')
    _, _, cap = _caption_of256(sec, sid)
    if cap_new is not None:
        assert cap == cap_new, (sid, 'caption is not the computed one')
    assert cap.startswith(_new256(sid)), (sid, 'caption opening')
    assert cap.count(_old256(sid)) == 0, (sid, 'old opening remains')
    assert cap.count(_new256(sid)) == 1, (sid, 'new opening',
                                         cap.count(_new256(sid)))
    assert cap.count(_PIN256) == 1, (sid, 'pin', cap.count(_PIN256))
    assert cap.count(_PIN_SENTENCE256) == 1, (sid, 'pin sentence',
                                             cap.count(_PIN_SENTENCE256))
    assert cap.endswith(_PIN_SENTENCE256), (sid, 'caption does not end with the pin')
    assert sec.count(_PIN256) == 1, (sid, 'pin in the section', sec.count(_PIN256))
    counts = _counts256(sec, sid)
    assert counts == _after256(sid), (sid, counts, _after256(sid))
    assert _balance256(sec) == (0, 0), (sid, 'section is unbalanced',
                                       _balance256(sec))


def _edit256(sec, sid):
    cap, cap_new = _preflight256(sec, sid)
    out = _set_caption256(sec, sid, cap, cap_new)
    _verify256(out, sid, cap_new)
    rev = _sub256(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
                  'pass256: reverse caption ' + sid)
    assert rev == sec, (sid, 'section changed beyond the caption')
    return out, cap, cap_new


def _state256(sec, sid):
    cap = _caption_of256(sec, sid)[2]
    if (cap.startswith(_new256(sid)) and cap.count(_PIN256) == 1
            and cap.endswith(_PIN_SENTENCE256)):
        return 'new'
    if cap.startswith(_old256(sid)) and cap.count(_PIN256) == 0:
        return 'old'
    _missing256(sid, cap, 'section state',
                'a fully planned or a fully applied caption',
                'neither (pin %d)' % cap.count(_PIN256))


# ------------------------------------------------------------------------------------------------ read the page
page_before = _read_text256(_READ256)
page_bytes = page_before.encode('utf-8')
with open(_READ256, 'rb') as f:
    assert f.read() == page_bytes, 'page did not read back byte for byte'
page_sha = _sha256256(page_bytes)
page_len = len(page_bytes)

assert page_before.startswith('<title>Orbyn Crew Designs</title>'), 'not the Crew page'
assert not page_before.startswith('<!doctype html>'), 'the Crew page has no skeleton'
ids_before = _section_ids256(page_before)
assert len(ids_before) == _EXPECTED_SECTIONS256, len(ids_before)
assert len(set(ids_before)) == _EXPECTED_SECTIONS256, 'section ids are not unique'
assert page_before.count('<section id=') == _EXPECTED_SECTIONS256
assert page_before.count('<section') == _EXPECTED_SECTION_TAGS256
assert page_before.count('</section>') == _EXPECTED_SECTION_TAGS256
for _sid in _IDS256:
    assert ids_before.count(_sid) == 1, _sid
assert ids_before.index(_DASH256) < ids_before.index(_GUARD256)
assert page_before.count('Pass 256') in (0, 2), page_before.count('Pass 256')
assert page_before.count(_PIN256) in (0, 2), page_before.count(_PIN256)
assert page_before.count(_DASH_TITLE256) == 2
assert page_before.count(_GUARD_TITLE256) == 2
assert page_len < _PAGE_LIMIT256, (page_len, _PAGE_LIMIT256)
page_balance_before = _balance256(page_before)

old = {sid: _read_section256(page_before, sid) for sid in _IDS256}
for sid in _IDS256:
    assert _balance256(old[sid]) == (0, 0), (sid, 'section is unbalanced before',
                                           _balance256(old[sid]))

states = {sid: _state256(old[sid], sid) for sid in _IDS256}
old_count = sum(1 for state in states.values() if state == 'old')
new_count = sum(1 for state in states.values() if state == 'new')
assert old_count + new_count == 2, states
if old_count not in (0, 2):
    _sid = _DASH256
    _cap = _caption_of256(old[_sid], _sid)[2]
    _missing256(_sid, _cap, 'both sections old or both applied',
                '2 old or 2 new sections', old_count)
APPLIED = old_count == 0
assert APPLIED == (new_count == 2)

if APPLIED:
    assert page_before.count('Pass 256') == 2, page_before.count('Pass 256')
    assert page_before.count(_PIN256) == 2, page_before.count(_PIN256)
    assert page_before.count('Planned') == 3810, page_before.count('Planned')
    assert page_before.count('<span class="cwpv"') == 2077
    assert page_before.count('<span class="st planned"') == 87
    counts_before = {sid: _before256(sid) for sid in _IDS256}
    counts_after = {sid: _after256(sid) for sid in _IDS256}
    assert _balance256(page_before) == page_balance_before
    page_after = page_before
    page_after_bytes = page_bytes
    page_after_len = page_len
    page_after_sha = page_sha
    page_delta = 0
    for sid in _IDS256:
        _verify256(old[sid], sid)
else:
    assert page_before.count('Pass 256') == 0, page_before.count('Pass 256')
    assert page_before.count(_PIN256) == 0, page_before.count(_PIN256)
    assert page_before.count('Planned') == 3812, page_before.count('Planned')
    assert page_before.count('<span class="cwpv"') == 2077
    assert page_before.count('<span class="st planned"') == 87
    counts_before = {}
    for sid in _IDS256:
        pre = _preflight256(old[sid], sid)
        counts_before[sid] = _counts256(old[sid], sid)
        assert counts_before[sid] == _before256(sid), (sid, counts_before[sid])
    counts_after = {sid: _after256(sid) for sid in _IDS256}

# ------------------------------------------------------------------------------------------------ already applied
if APPLIED:
    with open(_READ256, 'rb') as f:
        assert f.read() == page_bytes, 'page changed on a re-run'
    assert os.path.getsize(_READ256) == page_len, 'page size changed on a re-run'
    assert len(_section_ids256(page_before)) == _EXPECTED_SECTIONS256
    print('already applied')
    page_delta = 0
else:
    new = {}
    for sid in _IDS256:
        new[sid] = _edit256(old[sid], sid)[0]

    page_after = page_before
    for sid in _IDS256:
        page_after = _sub256(page_after, old[sid], new[sid],
                             'pass256: page ' + sid)
    assert page_after != page_before
    assert _section_ids256(page_after) == ids_before, 'section ids or order changed'
    assert page_after.count('<section id=') == _EXPECTED_SECTIONS256
    assert page_after.count('<section') == _EXPECTED_SECTION_TAGS256
    assert page_after.count('</section>') == _EXPECTED_SECTION_TAGS256
    assert page_after.count(_PIN256) == 2, page_after.count(_PIN256)
    assert page_after.count(_PIN_SENTENCE256) == 2, page_after.count(
        _PIN_SENTENCE256)
    assert page_after.count('Planned') == page_before.count('Planned') - 2, (
        page_after.count('Planned'), page_before.count('Planned'))
    assert page_after.count('<span class="cwpv"') == page_before.count(
        '<span class="cwpv"'), 'Preview pills changed'
    assert page_after.count('<span class="st planned"') == page_before.count(
        '<span class="st planned"'), 'stage Planned pills changed'
    assert page_after.count(_DASH_TITLE256) == 2
    assert page_after.count(_GUARD_TITLE256) == 2

    _old_pieces = [('page ' + sid, old[sid]) for sid in _IDS256]
    _new_pieces = [('page ' + sid, new[sid]) for sid in _IDS256]
    assert _outside_chunks256(page_after, _new_pieces) == _outside_chunks256(
        page_before, _old_pieces), (
        'bytes outside the two sections changed')
    reverted = page_after
    for sid in reversed(_IDS256):
        reverted = _sub256(reverted, new[sid], old[sid],
                           'pass256: reverse page ' + sid)
    assert reverted == page_before, 'page changed outside the two sections'
    assert page_before.count('\n') == page_after.count('\n'), (
        'newline count changed')
    assert page_before.count('\r') == page_after.count('\r'), (
        'carriage-return count changed')
    assert page_before.endswith('\n') == page_after.endswith('\n'), (
        'trailing newline changed')

    page_after_bytes = page_after.encode('utf-8')
    page_after_len = len(page_after_bytes)
    page_delta = page_after_len - page_len
    actual_deltas = {sid: _blen256(new[sid]) - _blen256(old[sid])
                     for sid in _IDS256}
    assert actual_deltas == _SECTION_DELTAS256, actual_deltas
    assert page_delta == _PAGE_DELTA256, (page_delta, _PAGE_DELTA256)
    assert abs(page_delta) < _GROWTH_LIMIT256, (page_delta, _GROWTH_LIMIT256)
    assert page_after_len < _PAGE_LIMIT256, (page_after_len, _PAGE_LIMIT256)
    assert page_after_len < page_len + _GROWTH_LIMIT256, (
        page_after_len, page_len, _GROWTH_LIMIT256)
    page_after_sha = _sha256256(page_after_bytes)
    assert _balance256(page_after) == page_balance_before, (
        'whole-document imbalance changed', _balance256(page_after),
        page_balance_before)
    for sid in _IDS256:
        _verify256(new[sid], sid)
        assert _counts256(new[sid], sid) == _after256(sid), sid


# ------------------------------------------------------------------------------------------------ reports
def _report256(already, before_len, after_len, before_sha, after_sha):
    print('page sections: %d%s'
          % (_EXPECTED_SECTIONS256, ' (unchanged)' if already else ''))
    for sid in _IDS256:
        b, a = counts_before[sid], counts_after[sid]
        print('page %s caption status: Planned -> Beta' % sid)
        print('page %s Planned words: %d -> %d' % (sid, b['planned'], a['planned']))
        print('page %s caption opening: old %d -> %d, new %d -> %d'
              % (sid, b['old_open'], a['old_open'],
                 b['new_open'], a['new_open']))
        print('page %s pin in the section: %d -> %d'
              % (sid, b['pin'], a['pin']))
        print('page %s Preview pills: %d -> %d (unchanged)'
              % (sid, b['cwpv'], a['cwpv']))
        print('page %s stage Planned pills: %d -> %d (unchanged)'
              % (sid, b['st_planned'], a['st_planned']))
        print('page %s h2 title: %s (unchanged)'
              % (sid, _title256(sid)))
    print('page target section bytes delta: %+d' % _PAGE_DELTA256)
    print('page bytes before: %d' % before_len)
    print('page bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page bytes delta: %+d' % (after_len - before_len))
    print('page growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (_GROWTH_LIMIT256, abs(after_len - before_len) < _GROWTH_LIMIT256,
             before_len + _GROWTH_LIMIT256 - after_len))
    print('page bytes outside the two sections: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page target sections balanced HTML: yes')
    print('page whole-document imbalance: %d bad, %d open (%s)'
          % (page_balance_before[0], page_balance_before[1],
             'unchanged' if _balance256(page_after) == page_balance_before
             else 'changed'))
    print('page sha256 before: %s' % before_sha)
    print('page sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ write
if APPLIED:
    print('already applied: nothing written')
elif _DRY256:
    print('dry run: nothing written')
else:
    _write_text256(_WRITE256, page_after)
    print('page updated: %s' % _WRITE256)

if APPLIED:
    with open(_READ256, 'rb') as f:
        assert f.read() == page_bytes, 'page changed on a re-run'
elif _DRY256:
    with open(_READ256, 'rb') as f:
        assert f.read() == page_bytes, 'page changed on a dry run'
else:
    with open(_WRITE256, 'rb') as f:
        assert f.read() == page_after_bytes, 'page did not write back byte for byte'
    assert _sha256256(open(_WRITE256, 'rb').read()) == page_after_sha
    assert os.path.getsize(_WRITE256) == page_after_len

_report256(APPLIED, page_len, page_after_len, page_sha, page_after_sha)
print('outside the two target sections: byte-identical')
print('page bytes: %d -> %d (%+d)'
      % (page_len, page_after_len, page_after_len - page_len))
print('page sha256: %s' % page_after_sha)
if APPLIED:
    print('second run: page byte-identical (nothing written)')

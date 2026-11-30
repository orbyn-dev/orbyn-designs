#!/usr/bin/env python3
"""Crew, pass 239 (b): the dashboard's project menu drops orbyn-engine's zero count and
adds one muted line under the list saying counts are shown for some projects only.

Only artifacts/crew-designs.html, inside the section id="dash-filters", is changed:

  dash-filters  the project row for orbyn-engine loses its "0 merges" span (the app
                draws no count for a project the count read has no row for). Directly
                after the All projects row and before the project menu's closing </div>,
                one note is inserted: "Counts are shown for some projects only." The
                caption's project-menu sentence gains that note and the truncated-answer
                picture (orbyn-engine has no count and the note sits under the list).
                The caption's trailing pass pin sentence is kept and " Pass 239 (b)."
                is appended after it.

Every change is an exact string replacement inside the section: all bytes outside it,
every newline and all whitespace elsewhere stay unchanged. The file is asserted to grow
by less than 900 bytes. A second run prints "already applied" and writes nothing.

--out-crew PATH reads and writes that copy instead of the artifact. --dry-run exercises
every assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

DASH = 'dash-filters'
PASS_PIN = 'Pass 239 (b)'
PASS_SENTENCE = PASS_PIN + '.'
EXPECTED_SECTIONS = 660
GROWTH_LIMIT = 900
CREW_LIMIT = 8_388_608

PROJECT_OLD = ('<div class="t10o">orbyn-engine<span class="t10n">0 merges</span>'
               '</div>')
PROJECT_NEW = '<div class="t10o">orbyn-engine</div>'
ALL_ROW = ('<div class="t10o"><svg class="ic sm" aria-hidden="true">'
           '<use href="#i-grid"/></svg>All projects</div>')
NOTE_TEXT = 'Counts are shown for some projects only.'
NOTE_TEMPLATE = ('<div class="t10nt" style="padding:6px 10px 2px;font-size:11.5px;'
                 'color:var(%s);line-height:1.4">' + NOTE_TEXT + '</div>')

CAP_OLD = ('(a project the count read has no row for shows no count, All projects shows '
           'none, a count that fails to load draws no count and no error, and a truncated '
           'answer adds one muted line under the list; built, pull request #2022)')
CAP_NEW = ('(a project the count read has no row for shows no count, All projects shows '
           'none, a count that fails to load draws no count and no error, and a truncated '
           'answer adds one muted line, “' + NOTE_TEXT + '”, under the list; built, pull '
           'request #2022). This picture is drawn for a truncated answer: orbyn-engine has '
           'no count and the note sits under the list')

# A trailing pass pin sentence, e.g. "Pass 239 (app origin/main bf6c67c97).".
PASS_END_RE = re.compile(r'(?:^| )Pass \d+(?: \([^)]*\))?\.$')
T2_RE = re.compile(r'(?<![\w-])--t2\s*:')
T10N_RULE_RE = re.compile(r'\.t10pop \.t10o \.t10n\{[^}]*color:var\(--([\w-]+)\)')
T10NT_RULE_RE = re.compile(r'\.t10nt\b[^{]*\{[^}]*\}')

assert '\n' not in ''.join(str(x) for x in (
    PASS_PIN, PASS_SENTENCE, PROJECT_OLD, PROJECT_NEW, ALL_ROW, NOTE_TEXT,
    NOTE_TEMPLATE, CAP_OLD, CAP_NEW))
assert '\r' not in ''.join(str(x) for x in (
    PASS_PIN, PASS_SENTENCE, PROJECT_OLD, PROJECT_NEW, ALL_ROW, NOTE_TEXT,
    NOTE_TEMPLATE, CAP_OLD, CAP_NEW))
assert NOTE_TEMPLATE.count('%s') == 1
assert PROJECT_OLD != PROJECT_NEW and '0 merges' in PROJECT_OLD
assert PROJECT_OLD not in PROJECT_NEW and PROJECT_NEW not in PROJECT_OLD
assert ALL_ROW.endswith('All projects</div>')
assert CAP_NEW.startswith(CAP_OLD.split(' one muted line under the list')[0])
assert CAP_NEW.endswith('This picture is drawn for a truncated answer: orbyn-engine '
                        'has no count and the note sits under the list')
assert '“' + NOTE_TEXT + '”' in CAP_NEW
assert '#2022' in CAP_OLD and '#2022' in CAP_NEW
assert PASS_END_RE.search('Pass 239 (app origin/main bf6c67c97).')
assert not PASS_END_RE.search('Pass 239 (app origin/main bf6c67c97)')
assert PASS_END_RE.search('x Pass 239 (b).')
assert T10N_RULE_RE.search('.t10pop .t10o .t10n{margin-left:auto;color:var(--t3);font-size:11.5px}').group(1) == 't3'


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUTC = arg('--out-crew')
DRY = '--dry-run' in sys.argv
READC = os.path.abspath(OUTC) if OUTC else CREW
WRITEC = os.path.abspath(OUTC) if OUTC else CREW
assert os.path.exists(READC), READC


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what or old[:120], n)
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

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


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def outside_chunks(text, sec):
    assert text.count(sec) == 1, ('section count outside check', text.count(sec))
    start = text.index(sec)
    return text[:start], text[start + len(sec):]


def muted_variable(text):
    if T2_RE.search(text):
        return '--t2'
    m = T10N_RULE_RE.search(text)
    assert m, 'no --t2 variable and no muted colour in the .t10n rule'
    return '--' + m.group(1)


def note_for(text):
    return NOTE_TEMPLATE % muted_variable(text)


def measure(text, note):
    sec = read_section(text, DASH)
    cap = caption_of(sec, DASH)[2]
    return {
        'sections': len(section_ids(text)),
        'dash_sections': text.count('<section id="%s">' % DASH),
        'project_menu': sec.count('class="t10pop"'),
        'count_spans': sec.count('<span class="t10n">'),
        'engine_old': sec.count(PROJECT_OLD),
        'engine_new': sec.count(PROJECT_NEW),
        'all_row': sec.count(ALL_ROW),
        'note': sec.count(note),
        'note_after_all': sec.count(ALL_ROW + note + '</div>'),
        'caption_old': cap.count(CAP_OLD),
        'caption_new': cap.count(CAP_NEW),
        'pass_pin': sec.count(PASS_SENTENCE),
        'stage': sec.count('<div class="stage">'),
    }


def verify_applied(sec, note):
    assert sec.count(PROJECT_OLD) == 0, (DASH, 'old orbyn-engine row remains')
    assert sec.count(PROJECT_NEW) == 1, (DASH, 'new orbyn-engine row')
    assert sec.count(ALL_ROW) == 1, (DASH, 'All projects row')
    assert sec.count(note) == 1, (DASH, 'note count', sec.count(note))
    assert sec.count(ALL_ROW + note + '</div>') == 1, (
        DASH, 'note is not directly under All projects')
    cap = caption_of(sec, DASH)[2]
    assert cap.count(CAP_OLD) == 0, (DASH, 'old caption phrase remains')
    assert cap.count(CAP_NEW) == 1, (DASH, 'new caption phrase')
    pins = cap.count(PASS_SENTENCE)
    assert pins in (0, 1), (DASH, 'pass 239 (b) pin count', pins)
    if pins:
        assert cap.endswith(PASS_SENTENCE), (DASH, 'pass 239 (b) pin is not at the end')
    assert sec.count(PASS_SENTENCE) == pins, (DASH, 'pin outside the caption')
    assert imbalance(sec) == (0, 0), (DASH, 'section is unbalanced', imbalance(sec))


def edit_dash(sec, note):
    _, _, cap = caption_of(sec, DASH)
    assert sec.count(PROJECT_OLD) == 1, (DASH, 'old orbyn-engine row')
    assert sec.count(ALL_ROW + '</div>') == 1, (DASH, 'All projects row and menu close')
    assert sec.count(note) == 0, (DASH, 'note without applying')
    assert cap.count(CAP_OLD) == 1, (DASH, 'old caption phrase')
    assert sec.count(PASS_SENTENCE) == 0, (DASH, 'pass 239 (b) pin without applying')

    out = sub1(sec, PROJECT_OLD, PROJECT_NEW, 'orbyn-engine project row')
    out = sub1(out, ALL_ROW + '</div>', ALL_ROW + note + '</div>',
               'note after All projects')
    _, _, cap_now = caption_of(out, DASH)
    assert cap_now == cap, (DASH, 'caption changed by the menu edits')
    cap_new = sub1(cap_now, CAP_OLD, CAP_NEW, 'caption project-menu sentence')
    appended = bool(PASS_END_RE.search(cap_now))
    if appended:
        cap_new = cap_new + ' ' + PASS_SENTENCE
    out = set_caption(out, DASH, cap_now, cap_new)
    verify_applied(out, note)
    return out, cap, cap_new, appended


def report(before, after, already, before_len, after_len, before_sha, after_sha):
    print('crew sections edited (1): %s' % DASH)
    print('crew sections: %d -> %d'
          % (before['sections'], after['sections']))
    print('crew dash-filters sections: %d -> %d'
          % (before['dash_sections'], after['dash_sections']))
    print('crew project menus (.t10pop): %d -> %d'
          % (before['project_menu'], after['project_menu']))
    print('crew count spans (.t10n): %d -> %d'
          % (before['count_spans'], after['count_spans']))
    print('crew orbyn-engine rows with 0 merges: %d -> %d'
          % (before['engine_old'], after['engine_old']))
    print('crew orbyn-engine rows without a count: %d -> %d'
          % (before['engine_new'], after['engine_new']))
    print('crew All projects rows: %d -> %d'
          % (before['all_row'], after['all_row']))
    print('crew notes under All projects: %d -> %d'
          % (before['note'], after['note']))
    print('crew caption old project-menu sentence: %d -> %d'
          % (before['caption_old'], after['caption_old']))
    print('crew caption new project-menu sentence: %d -> %d'
          % (before['caption_new'], after['caption_new']))
    print('crew pass 239 (b) sentences: %d -> %d'
          % (before['pass_pin'], after['pass_pin']))
    print('crew stage markup: unchanged')
    print('crew bytes before: %d' % before_len)
    print('crew bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('crew bytes delta: %+d' % (after_len - before_len))
    print('crew growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('crew sections outside the edit: %d byte-identical%s'
          % (EXPECTED_SECTIONS - 1, ' (unchanged)' if already else ''))
    print('crew sha256 before: %s' % before_sha)
    print('crew sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ read
crew_before = read_text(READC)
crew_bytes = crew_before.encode('utf-8')
with open(READC, 'rb') as f:
    assert f.read() == crew_bytes, 'crew did not read back byte for byte'
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

assert crew_before.startswith('<title>Orbyn Crew Designs</title>'), 'not crew-designs'
ids_before = section_ids(crew_before)
assert len(ids_before) == EXPECTED_SECTIONS, len(ids_before)
assert len(set(ids_before)) == EXPECTED_SECTIONS, 'crew section ids not unique'
assert ids_before.count(DASH) == 1, DASH
assert crew_before.count('<section id="%s">' % DASH) == 1, DASH
assert crew_len < CREW_LIMIT, (crew_len, CREW_LIMIT)

old_sec = read_section(crew_before, DASH)
NOTE = note_for(crew_before)
MUTED = muted_variable(crew_before)
assert NOTE_TEXT in NOTE
assert NOTE.endswith('</div>')
assert ('color:var(%s)' % MUTED) in NOTE
assert '----' not in NOTE
assert '\n' not in NOTE and '\r' not in NOTE

print('CSS .t10nt rule: %s'
      % ('present' if T10NT_RULE_RE.search(crew_before)
         else 'absent (inline style carries it)'))
print('CSS muted colour: var(%s)' % MUTED)

BEFORE_COUNTS = {
    'sections': EXPECTED_SECTIONS,
    'dash_sections': 1,
    'project_menu': 1,
    'count_spans': 4,
    'engine_old': 1,
    'engine_new': 0,
    'all_row': 1,
    'note': 0,
    'note_after_all': 0,
    'caption_old': 1,
    'caption_new': 0,
    'pass_pin': 0,
    'stage': 1,
}
AFTER_COUNTS = dict(
    BEFORE_COUNTS,
    count_spans=3,
    engine_old=0,
    engine_new=1,
    note=1,
    note_after_all=1,
    caption_old=0,
    caption_new=1,
    pass_pin=1,
)

# ------------------------------------------------------------------------------------------------ already applied
_, _, cap_before = caption_of(old_sec, DASH)
CAP_HAS_PASS_PIN = bool(PASS_END_RE.search(cap_before))
APPLIED = PASS_SENTENCE in old_sec or (
    old_sec.count(PROJECT_OLD) == 0
    and old_sec.count(PROJECT_NEW) == 1
    and old_sec.count(NOTE) == 1
    and old_sec.count(ALL_ROW + NOTE + '</div>') == 1
    and cap_before.count(CAP_OLD) == 0
    and cap_before.count(CAP_NEW) == 1
)

if APPLIED:
    verify_applied(old_sec, NOTE)
    with open(READC, 'rb') as f:
        assert f.read() == crew_bytes, 'crew changed on a re-run'
    assert os.path.getsize(READC) == crew_len, 'crew size changed on a re-run'
    print('already applied')
    counts = measure(crew_before, NOTE)
    expected = dict(AFTER_COUNTS)
    if not CAP_HAS_PASS_PIN:
        expected['pass_pin'] = 0
    assert counts == expected, counts
    report(counts, counts, True, crew_len, crew_len, crew_sha, crew_sha)
    print('second run: crew-designs byte-identical (nothing written)')
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ edit
counts_before = measure(crew_before, NOTE)
assert counts_before == BEFORE_COUNTS, counts_before
assert PASS_SENTENCE not in old_sec, 'pass 239 (b) pin without applying'

new_sec, cap_old, cap_new, appended = edit_dash(old_sec, NOTE)
assert cap_old == cap_before
assert appended == CAP_HAS_PASS_PIN, (DASH, 'pass pin test changed')
if appended:
    assert cap_new.endswith(PASS_SENTENCE)
    assert cap_new.count(PASS_SENTENCE) == 1
else:
    assert PASS_SENTENCE not in cap_new
assert cap_new.count(CAP_NEW) == 1
assert cap_new.count(CAP_OLD) == 0
expected_after_counts = dict(AFTER_COUNTS)
if not appended:
    expected_after_counts['pass_pin'] = 0

# Each exact replacement reverses: nothing else inside the section moved.
rev = sub1(new_sec, PROJECT_NEW, PROJECT_OLD, 'reverse orbyn-engine project row')
rev = sub1(rev, ALL_ROW + NOTE + '</div>', ALL_ROW + '</div>', 'reverse note')
rev = sub1(rev, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap_old, 'reverse caption')
assert rev == old_sec, (DASH, 'section changed beyond the exact replacements')

crew_after = sub1(crew_before, old_sec, new_sec, 'crew ' + DASH)
assert crew_after != crew_before
assert section_ids(crew_after) == ids_before, 'crew section ids or order changed'
assert crew_after.count('<section id="%s">' % DASH) == 1, DASH
assert crew_after.count(NOTE) == 1
assert crew_after.count(PASS_SENTENCE) == (1 if appended else 0)
assert crew_after.count(PROJECT_OLD) == 0
assert crew_after.count(PROJECT_NEW) == 1

# Nothing outside dash-filters moved: the outside chunks are equal and reversing the
# section replacement restores the input byte for byte.
assert outside_chunks(crew_after, new_sec) == outside_chunks(crew_before, old_sec), (
    'crew bytes outside dash-filters changed')
reverted = sub1(crew_after, new_sec, old_sec, 'reverse crew section')
assert reverted == crew_before, 'crew changed outside dash-filters'
assert crew_before.count('\n') == crew_after.count('\n'), 'crew newline count changed'
assert crew_before.count('\r') == crew_after.count('\r'), (
    'crew carriage-return count changed')
assert crew_before.endswith('\n') == crew_after.endswith('\n'), (
    'crew trailing newline changed')

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
before_start = crew_before.index(old_sec)
after_start = crew_after.index(new_sec)
assert crew_after[:after_start].encode('utf-8') == (
    crew_before[:before_start].encode('utf-8')), (
    'crew prefix bytes outside the section changed')
assert crew_after[after_start + len(new_sec):].encode('utf-8') == (
    crew_before[before_start + len(old_sec):].encode('utf-8')), (
    'crew suffix bytes outside the section changed')
crew_delta = crew_after_len - crew_len
expected_delta = len(new_sec.encode('utf-8')) - len(old_sec.encode('utf-8'))
assert crew_delta == expected_delta, (crew_delta, expected_delta)
assert crew_after_len < crew_len + GROWTH_LIMIT, (
    'growth is not under %d bytes' % GROWTH_LIMIT, crew_after_len, crew_len,
    crew_delta)
assert crew_after_len < CREW_LIMIT, (crew_after_len, CREW_LIMIT)
counts_after = measure(crew_after, NOTE)
assert counts_after == expected_after_counts, counts_after
crew_after_sha = sha256(crew_after_bytes)

# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
else:
    write_text(WRITEC, crew_after)
    print('crew-designs updated: %s' % WRITEC)

if DRY:
    with open(READC, 'rb') as f:
        assert f.read() == crew_bytes, 'crew changed on a dry run'
else:
    with open(WRITEC, 'rb') as f:
        assert f.read() == crew_after_bytes, 'crew did not write back byte for byte'
    assert sha256(open(WRITEC, 'rb').read()) == crew_after_sha
    assert os.path.getsize(WRITEC) == crew_after_len

report(counts_before, counts_after, False, crew_len, crew_after_len,
       crew_sha, crew_after_sha)
print('outside section %s: crew-designs byte-identical' % DASH)
print('crew sha256: %s' % crew_after_sha)

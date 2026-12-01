#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crew page, pass 264: live check of the three kc8 task-zoom frames.

Every changed caption takes the pin "Pass 264 (live check on app fe0cf70fb)",
appended once at the end (after the pass-261 pin). Every target frame is read
before it is touched; a missing exact string prints the caption and exits 1,
and nothing is written.

The Designer checked the real service (app fe0cf70fb build, Light, Dark and Dim,
640 px window, a task stopped after a second restart). The Restart history box
matches in colour and size. Two differences are fixed here:

  1. The time is 12px in the app (.fv-muted); the frames' <time> inherited
     12.5px. kc8-resumed-timeline and kc8-resumed-stopped-again-timeline get
     font-size:12px appended to the <time> inline style (4 rows in all).
  2. The task zoom header has three buttons the three kc8 frames did not draw:
     Artifacts, Gates and Run page, before Cancel and Re-run checks. The app
     header at 640 px is a wrapping row: "All tasks", the title and the badges
     on the first row; Artifacts, Gates, Run page, Cancel and Re-run checks on
     a second row, left aligned, 8px apart. The button group span (class end)
     loses margin-left:auto and gets flex-basis:100%, so it always wraps to
     its own row, left aligned. The three buttons use the same ghost markup as
     Cancel (class ghost, height:26px, padding:0 10px, no icon). No frame on
     the page drew these buttons before this pass (the Designer's brief named
     flow-lanes-many and three others; none of them draws the buttons, only
     captions name the Run page), so the markup is Cancel's, the app widths
     (66, 52 and 72 px) fitting a 12.5px label with 10px side padding. Cancel
     and Re-run checks are not touched (the stopped frame keeps both disabled;
     the resumed frame keeps Cancel enabled and Re-run checks disabled).

Stage height: unchanged. The old header already wrapped to two 26 px rows in
the pass-261 computation (8 + 26 + 8 + 26); the new group is one 26 px row of
five buttons (about 372 px, inside the 612 px content width), so the header
stays two rows and the content stays 975.2 px in the two timeline stages
(height 1000 px) and 873.55 px in kc8-resumed-detail (height 1260 px). No
browser is used.

Captions: kc8-resumed-stopped-again-timeline and kc8-resumed-timeline gain the
live-check sentence; kc8-resumed-detail gains a sentence that its header also
draws Artifacts, Gates and Run page. Labels are unchanged (the timelines stay
Beta, kc8-resumed-detail keeps its label).

The crew page is written; artifacts/engineer-designs.html and
artifacts/engineer-designs-2.html are read and checked but never written, so
they stay byte-identical (sizes and sha256 are printed). --out-crew PATH reads
and writes that copy instead of the crew artifact. --out-page1 PATH and
--out-page2 PATH read those copies instead of the engineer artifacts for the
byte-identical check. --dry-run exercises every assertion and writes nothing.
A second run prints "already applied" and writes nothing. If an exact string
is missing, the caption is printed and the exit status is 1.

Checks: page 1 and page 2 keep their bytes; the crew page's whole-document
balance is asserted unchanged; section ids keep their order; no duplicate id is
introduced; each edited section is balanced; the bytes outside the edited
sections are proved unchanged by reverting the replacements in memory.
After the edit the script lists (read only) the task-zoom frames whose header
lacks Artifacts, Gates and Run page.
"""
import hashlib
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

PIN = 'Pass 264 (live check on app fe0cf70fb)'
PIN_SENTENCE = ' ' + PIN + '.'
OLD_PIN_END = 'Pass 261 (app origin/main fe0cf70fb).'
EXPECTED_CREW_SECTIONS = 660

RESUMED_ID = 'kc8-resumed-timeline'
STOPPED_ID = 'kc8-resumed-stopped-again-timeline'
DETAIL_ID = 'kc8-resumed-detail'
TIMELINE_IDS = (RESUMED_ID, STOPPED_ID)
CHANGED_IDS = (RESUMED_ID, STOPPED_ID, DETAIL_ID)

SENT_STOPPED = (
    'Live check (the real service with a fake worker, a task stopped after a '
    'second restart, app fe0cf70fb): the box and the rows match in Light, '
    'Dark and Dim at 640 px; the resumed-again state has no live data.')
SENT_RESUMED = (
    'Colours and sizes of the box were measured on the stopped-again task '
    '(same box); this resumed state itself has no live data.')
SENT_DETAIL = (
    'The header also draws Artifacts, Gates and Run page, ghost buttons '
    'before Cancel and Re-run checks: at 640 px the header wraps and the five '
    'buttons sit on a second row, left aligned (live check on app '
    'fe0cf70fb).')
SENTENCES = {RESUMED_ID: SENT_RESUMED, STOPPED_ID: SENT_STOPPED,
             DETAIL_ID: SENT_DETAIL}

TIME_OLD = ('<time style="flex:none;min-width:38px;color:var(--t3);'
            'font-variant-numeric:tabular-nums">')
TIME_NEW = ('<time style="flex:none;min-width:38px;color:var(--t3);'
            'font-variant-numeric:tabular-nums;font-size:12px">')

GHOST = '<span class="ghost" style="height:26px;padding:0 10px">%s</span>'
NEW_BUTTONS = ''.join(GHOST % w for w in ('Artifacts', 'Gates', 'Run page'))
END_OLD = '<span class="end" style="margin-left:auto;display:flex;gap:8px">'
END_NEW = ('<span class="end" style="flex-basis:100%;display:flex;gap:8px">'
           + NEW_BUTTONS)
CANCEL_ENABLED = GHOST % 'Cancel'
CANCEL_DISABLED = (
    '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 '
    '10px;color:var(--t3)">Cancel</span>')
RERUN_DISABLED = (
    '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 '
    '10px;color:var(--t3)">Re-run checks</span>')
HEADER_OPEN = (
    '<div style="padding:8px 14px 0;display:flex;flex-wrap:wrap;gap:8px;'
    'align-items:center;flex:none"><span class="ghost" style="height:26px;'
    'padding:0 10px">All tasks</span>')
HEADER_CLOSE_RESUMED = CANCEL_ENABLED + RERUN_DISABLED + '</span></div>'
HEADER_CLOSE_STOPPED = CANCEL_DISABLED + RERUN_DISABLED + '</span></div>'
CLOSE = {RESUMED_ID: HEADER_CLOSE_RESUMED, DETAIL_ID: HEADER_CLOSE_RESUMED,
         STOPPED_ID: HEADER_CLOSE_STOPPED}

STAGE_HEIGHT = {RESUMED_ID: 1000, STOPPED_ID: 1000, DETAIL_ID: 1260}
LINE = 1.45
CONTENT_DETAIL = (44 + (50 + 22 * LINE + 6) + (8 + 28 + 8 + 1)
                  + (8 + 26 + 8 + 26)
                  + (10 + 10 + 12.5 * LINE + 10 + 12.5 * LINE)
                  + (8 + 12 + 10 * (22 + 12) + 9 * 4)
                  + (12 + 16 + (20 + 12 * LINE + 6 + 5 * (12 * LINE) + 2 * 4)))
CONTENT_TIMELINE = CONTENT_DETAIL + (
    20 + 12 * LINE + 6 + 6 + 2 * (12.5 * LINE) + 4) + 12
assert abs(CONTENT_TIMELINE - 975.2) < 0.001, CONTENT_TIMELINE
assert CONTENT_TIMELINE <= STAGE_HEIGHT[RESUMED_ID]
assert CONTENT_DETAIL <= STAGE_HEIGHT[DETAIL_ID]
assert PIN.count('Pass') == 1 and PIN_SENTENCE.endswith('.')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW, OUT1, OUT2 = arg('--out-crew'), arg('--out-page1'), arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
_paths = [os.path.realpath(p) for p in (READ_CREW, READ1, READ2)]
assert len(set(_paths)) == 3, 'crew, page 1 and page 2 must be distinct'
for _p in (READ_CREW, READ1, READ2):
    assert os.path.exists(_p), _p


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    assert read_bytes(path) == data, ('write did not round-trip', path)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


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


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    assert text.count(marker) == 1, (sid, text.count(marker))
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            return text[start:start + m.end()]
    raise AssertionError((sid, 'unclosed section'))


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption not first paragraph')
    p_end = sec.index('</p>', h2_end)
    return sec[h2_end + 3:p_end]


def missing(sid, cap, what, wanted, found):
    print('crew: missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def require(sec, old, sid, cap, what, count=1):
    n = sec.count(old)
    if n != count:
        missing(sid, cap, what, old, n)


def stripped_header(sec):
    i = sec.index(HEADER_OPEN)
    j = sec.index('</div>', sec.index('Re-run checks</span>', i)) + 6
    return re.sub(r'<[^>]+>', ' ', sec[i:j]).replace('  ', ' ').strip()


def header_words(sec):
    i = sec.index(HEADER_OPEN)
    j = sec.index('</div>', sec.index('Re-run checks</span>', i)) + 6
    return ' | '.join(w.strip() for w in re.split(r'<[^>]+>', sec[i:j])
                      if w.strip())


def transform(sid, sec, cap):
    """Return the new section for one frame (the old state is required)."""
    require(sec, HEADER_OPEN, sid, cap, 'zoom header open')
    require(sec, END_OLD + CLOSE[sid], sid, cap,
            'header button group (Cancel, Re-run checks)')
    require(sec, END_NEW, sid, cap, 'new group markup absent', 0)
    if cap.endswith(OLD_PIN_END) is False:
        missing(sid, cap, 'caption ends with the pass-261 pin', OLD_PIN_END, 0)
    out = sec.replace(END_OLD, END_NEW, 1)
    if sid in TIMELINE_IDS:
        require(sec, TIME_OLD, sid, cap, 'time inline style', 2)
        out = out.replace(TIME_OLD, TIME_NEW)
        assert out.count(TIME_NEW) == 2 and out.count(TIME_OLD) == 0, sid
    new_cap = cap + ' ' + SENTENCES[sid] + PIN_SENTENCE
    assert new_cap.count(PIN) == 1 and new_cap.endswith(PIN_SENTENCE)
    old_p, new_p = '<p>%s</p>' % cap, '<p>%s</p>' % new_cap
    assert out.count(old_p) == 1, sid
    out = out.replace(old_p, new_p, 1)
    assert imbalance(out) == (0, 0), (sid, imbalance(out))
    assert out.count('<div') == out.count('</div>'), sid
    return out


crew_bytes = read_bytes(READ_CREW)
crew_before = read_text(READ_CREW)
page1_bytes, page2_bytes = read_bytes(READ1), read_bytes(READ2)
page1_text, page2_text = read_text(READ1), read_text(READ2)
crew_len = len(crew_bytes)
page1_sha, page2_sha = sha256(page1_bytes), sha256(page2_bytes)
crew_sha = sha256(crew_bytes)
ids_before = section_ids(crew_before)
attrs_before = id_attributes(crew_before)
imb_before = imbalance(crew_before)
dups1, dups2 = duplicate_ids(page1_text), duplicate_ids(page2_text)
assert len(ids_before) == EXPECTED_CREW_SECTIONS, len(ids_before)
assert duplicate_ids(crew_before) == {}, duplicate_ids(crew_before)
assert crew_before.count(PIN) in (0, len(CHANGED_IDS)), crew_before.count(PIN)
for _t in (page1_text, page2_text):
    assert _t.count(PIN) == 0

old_crew = {sid: read_section(crew_before, sid) for sid in CHANGED_IDS}
old_caps = {sid: caption_of(old_crew[sid], sid) for sid in CHANGED_IDS}
pinned = {sid: old_caps[sid].count(PIN) for sid in CHANGED_IDS}

if all(pinned.values()):
    for sid in CHANGED_IDS:
        sec, cap = old_crew[sid], old_caps[sid]
        assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), sid
        assert SENTENCES[sid] in cap, sid
        assert sec.count(END_NEW + CLOSE[sid]) == 1, sid
        assert sec.count(END_OLD) == 0, sid
        if sid in TIMELINE_IDS:
            assert sec.count(TIME_NEW) == 2 and sec.count(TIME_OLD) == 0, sid
        assert imbalance(sec) == (0, 0), sid
    assert crew_before.count(PIN) == 3
    assert duplicate_ids(crew_before) == {}
    assert sha256(page1_bytes) == page1_sha and sha256(page2_bytes) == page2_sha
    print('already applied: crew page carries the pass-264 edits; nothing '
          'written')
    print('crew bytes: %d (unchanged); page 1 bytes: %d; page 2 bytes: %d '
          '(both unchanged)' % (crew_len, len(page1_bytes), len(page2_bytes)))
    sys.exit(0)
if any(pinned.values()):
    _sid = next(s for s in CHANGED_IDS if pinned[s])
    missing(_sid, old_caps[_sid], 'all three frames old or all applied',
            'fully old or fully applied', pinned)

new_crew = {sid: transform(sid, old_crew[sid], old_caps[sid])
            for sid in CHANGED_IDS}
crew_after = crew_before
for sid in CHANGED_IDS:
    assert crew_after.count(old_crew[sid]) == 1, sid
    crew_after = crew_after.replace(old_crew[sid], new_crew[sid], 1)
assert section_ids(crew_after) == ids_before, 'section ids or order changed'
assert id_attributes(crew_after) == attrs_before, 'id attributes changed'
assert duplicate_ids(crew_after) == {}
assert imbalance(crew_after) == imb_before, (imb_before, imbalance(crew_after))
assert crew_after.count('<section') == crew_after.count('</section>')
_rev = crew_after
for sid in reversed(CHANGED_IDS):
    assert _rev.count(new_crew[sid]) == 1, sid
    _rev = _rev.replace(new_crew[sid], old_crew[sid], 1)
assert _rev == crew_before, 'bytes outside the three sections changed'
assert crew_after.count(PIN) == 3 and crew_after.count(PIN_SENTENCE) == 3
assert crew_after.count(END_NEW) == 3 and crew_after.count(TIME_NEW) == 4
assert crew_after.count('>Artifacts</span>') == 3
assert crew_after.count('>Gates</span>') == 3
assert crew_after.count('>Run page</span>') == 3
assert crew_before.count('\n') == crew_after.count('\n')
for sid in CHANGED_IDS:
    sec = read_section(crew_after, sid)
    assert imbalance(sec) == (0, 0)
    assert 'height:%dpx">' % STAGE_HEIGHT[sid] in sec
    assert stripped_header(sec).find('Artifacts') < stripped_header(
        sec).find('Cancel')
assert read_section(crew_after, DETAIL_ID).count(TIME_OLD) == 0
assert sha256(page1_bytes) == page1_sha and sha256(page2_bytes) == page2_sha
assert duplicate_ids(page1_text) == dups1 and duplicate_ids(page2_text) == dups2

crew_after_bytes = crew_after.encode('utf-8')
print('pass 264: %d bytes -> %d (%+d)' % (
    crew_len, len(crew_after_bytes), len(crew_after_bytes) - crew_len))
for sid in CHANGED_IDS:
    print('%s: %d -> %d bytes; stage height %d px (unchanged)'
          % (sid, blen(old_crew[sid]), blen(new_crew[sid]),
             STAGE_HEIGHT[sid]))
    print('  header before: %s' % header_words(old_crew[sid]))
    print('  header after:  %s' % header_words(new_crew[sid]))
    print('  caption sentence added: %s' % SENTENCES[sid])
print('computed content: timelines %.2f px in 1000; detail %.2f px in 1260 '
      '(header stays two rows, so no extra height)'
      % (CONTENT_TIMELINE, CONTENT_DETAIL))
print('page 1 bytes: %d (unchanged; sha256 %s)' % (len(page1_bytes), page1_sha))
print('page 2 bytes: %d (unchanged; sha256 %s)' % (len(page2_bytes), page2_sha))
print('crew sha256: %s -> %s' % (crew_sha, sha256(crew_after_bytes)))
print('counts asserted: crew sections %d; changed ids 3; pins 3; new button '
      'groups 3 (9 buttons); time styles 4; duplicate ids page 1 %s, page 2 '
      '%s, crew %s' % (EXPECTED_CREW_SECTIONS, dups1, dups2,
                       duplicate_ids(crew_after)))
print('unmatched exact strings: none')


def zoom_header_frames(text):
    """Frames whose header has the ghost All tasks button (the app's zoom)."""
    out = []
    for sid in section_ids(text):
        sec = read_section(text, sid)
        if '<span class="ghost" style="height:26px;padding:0 10px">All '\
                'tasks</span>' in sec:
            out.append(sid)
    return out


_zoom = zoom_header_frames(crew_after)
_lacking = [s for s in _zoom if not all(
    ('>%s</span>' % w) in read_section(crew_after, s)[
        read_section(crew_after, s).index('>All tasks</span>'):][:6000]
    for w in ('Artifacts', 'Gates', 'Run page'))]
print('zoom frames with the ghost All tasks header: %d; lacking Artifacts, '
      'Gates and Run page: %d' % (len(_zoom), len(_lacking)))
print('lacking: %s' % ', '.join(_lacking))

if DRY:
    print('dry run: nothing written')
else:
    write_text(READ_CREW, crew_after)
    print('written: %s' % READ_CREW)

#!/usr/bin/env python3
"""Engineer and Crew, pass 259: narrow-window frames and issue reactions.

Every changed caption takes the pin "Pass 259 (app origin/main f1cf0e1f1)",
appended once at the end. The pin is appended after the new sentences, and a
trailing space left by an older pass is trimmed first so the pin sits after the
full stop. Every target frame is read before it is touched; a missing exact
string prints the caption and exits 1, and nothing is written.

Engineer page 1 (artifacts/engineer-designs.html):

  textgen-narrow and update-tracks-narrow go Planned -> Beta. Their captions
  take the shared measured opening

    "Beta (measured in the app on main 44ae6a2bb at 640, 520 and 320 px: no
    sideways overflow; tested in jsdom by
    web/src/features/settings/narrowFrames.test.tsx, which reads the CSS rules
    because jsdom has no layout):"

  textgen-narrow's caption opened "Planned, not built:" and then said the web
  page did not exist. That whole old status/not-built sentence is replaced by
  the measured opening, so the caption no longer contradicts Beta. Its h2
  title carried the redundant "(Planned)" before the label span; both the title
  suffix and the label are made consistent with Beta. Its caption gains
  "Measured: the three Text generators controls are 104 px wide ...".

  update-tracks-narrow's caption had no "Planned" or "Planned:" opening at all:
  it opened "In a 560 px window ...". The requested measured opening is
  inserted at the start of that caption rather than guessed into a replacement,
  and the original 560 px sentence is kept. The caption gains "Measured: the
  settings side navigation is one horizontal scrolling row ...".

  textgen-project-own-narrow stays Planned and its h2 is untouched. Its stale
  opening is replaced: the frame now says the layout is Planned while the Text
  generators group and the set-for-this-project row are built (see textgen and
  textgen-project-own). The page-question sentence "whether it becomes a page of
  its own is a question for Eng 1." is removed and the preceding semicolon is
  closed to a full stop. "Engine names, models and the choice are samples; the
  sentences on each row are proposed copy." keeps the samples clause only, and
  "New strings are proposals: as in textgen-project-own." is deleted. The
  #2134 sentence stays at the end and the pin follows it. The whole replaced
  clause is printed before and after, and the final caption is printed in full.

  issue-write-reactions goes Planned -> Beta. Its opening "Planned design; the
  web reaction control is not built." becomes the built-in-the-web sentence;
  "The service side is built: ..." is kept. The new paragraph describes the
  displayed counts, the Add reaction menu, the refusal, the browser-tab and
  no-such-route hiding, and the freshness limit of a plain detail read. The
  older "and a reload loses it - a read field is the fix" clause is kept: it
  still holds (a plain detail read carries no counts), and the new text says
  the same thing.

Crew page (artifacts/crew-designs.html):

  A crew h2 has no label span; the status is the first word of the caption.
  kc4-low-disk-floor-narrow and watch-setup-narrow both opened "Planned"; both
  first words become Beta. kc4's h2 title suffix "(Planned)" is removed, while
  watch-setup-narrow has no title suffix. kc4's caption gains the measured
  320 px sentence; watch-setup-narrow's caption gains the measured 588/478/282
  px dialog sentence.

  Seven frames keep Planned and are not flipped: kc9-skills-added-group-narrow,
  kc10-notify-settings-denied-narrow, escape-detail-narrow, lessons-list-narrow,
  lessons-edit-narrow, kc8-resumed-card-narrow and kc8-resumed-inbox-narrow.
  Each one that exists (all seven do) gains once: the app pull request #2134
  width-test sentence, the state was not on screen in the live copy, so the
  frame stays Planned until it is measured.

  The script prints every crew target id and the file it was found in.

--out-page1 PATH / --out-page2 PATH / --out-crew PATH read those copies instead
of the artifacts. Page 1 and the crew page are written back to the same paths;
page 2 is read and checked but has no pass-259 edit, so it is never written.
--dry-run exercises every assertion and writes nothing at all. A second run
prints "already applied" and writes nothing. If an exact string is missing, the
caption is printed and the script exits 1 without writing.

Size guard: after page 1 is written (artifacts/engineer-designs.html, or the
--out-page1 copy), its byte size must be < 16,600,000 or the script exits 1. A
size above 16,500,000 prints a warning. The size is printed in every path,
including a dry run and the already-applied second run.

Checks: page 1 and page 2 are balanced; the crew page carries a pre-existing
whole-document imbalance, which is asserted unchanged, and each edited crew
section is balanced. Their section ids are unique and keep their order, and no
new duplicate id attribute is introduced (page 1 carries the pre-existing
merge-strip-hint and pf-plan duplicates, which are counted and left
byte-identical). Page 2 is balanced and duplicate-free. The bytes outside the
target sections are proved unchanged by reverting the replacements in memory.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

PIN = 'Pass 259 (app origin/main f1cf0e1f1)'
PIN_SENTENCE = ' ' + PIN + '.'
APP_MAIN = '44ae6a2bb'
MID = '\u00b7'
ANGLE = '\u203a'
LDQUO = '\u201c'
RDQUO = '\u201d'
APOS = '\u2019'
EMDASH = '\u2014'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660

BETA_OPEN = (
    'Beta (measured in the app on main ' + APP_MAIN + ' at 640, 520 and '
    '320 px: no sideways overflow; tested in jsdom by '
    'web/src/features/settings/narrowFrames.test.tsx, which reads the CSS '
    'rules because jsdom has no layout):'
)
TEXTGEN_OLD_OPEN = 'Planned, not built:'
TEXTGEN_OLD_SENTENCE = (
    'Planned, not built: the route is in (Eng 4), the web page is not (Eng 1 '
    'builds it after this frame): no client, page or Settings entry for it '
    'exists in web/src today, and the Settings list in SettingsPage.tsx has no '
    'Text generators entry.'
)
TEXTGEN_MEASURED = (
    'Measured: the three Text generators controls are 104 px wide and inside '
    'the window at every width (640 px: right of the text; 320 px: under it, '
    'left edge 16 px).'
)
UPDATE_MEASURED = (
    'Measured: the settings side navigation is one horizontal scrolling row '
    'above the page at 520 and 320 px; the track cards wrap their text inside '
    'their column.'
)
UPDATE_OLD_PREFIX = 'In a 560 px window'
PROJECT_ADD = (
    'A project' + APOS + 's own trigger was not reproduced in the live copy; '
    'the rule is read from the stylesheet by settings/narrowFrames.test.tsx '
    '(app pull request #2134), so it stays Planned.'
)
PROJECT_OPEN_OLD = TEXTGEN_OLD_SENTENCE + ' So no nav entry is drawn:'
PROJECT_OPEN_NEW = (
    'Planned for the layout; the Text generators group and the '
    'set-for-this-project row are built (see textgen and '
    'textgen-project-own). No nav entry is drawn:'
)
PROJECT_PAGE_CLAUSE_OLD = (
    '(a choice per engine, then Title model, then the engine' + APOS + 's '
    'small model, then the thread' + APOS + 's model); whether it becomes a '
    'page of its own is a question for Eng 1.'
)
PROJECT_PAGE_CLAUSE_NEW = (
    '(a choice per engine, then Title model, then the engine' + APOS + 's '
    'small model, then the thread' + APOS + 's model).'
)
PROJECT_SAMPLES_OLD = (
    'Engine names, models and the choice are samples; the sentences on each '
    'row are proposed copy.'
)
PROJECT_SAMPLES_NEW = 'Engine names, models and the choice are samples.'
PROJECT_NEW_STRINGS = 'New strings are proposals: as in textgen-project-own.'
PROJECT_NEW_STRINGS_REMOVE = ' ' + PROJECT_NEW_STRINGS
ISSUE_OPEN_OLD = 'Planned design; the web reaction control is not built.'
ISSUE_OPEN_NEW = (
    'Beta. Built in the web (web/src/features/issues/IssueReactions.tsx, '
    'tested in IssueReactions.test.tsx).'
)
ISSUE_SERVICE = 'The service side is built:'
ISSUE_KEEP = 'and a reload loses it ' + EMDASH + ' a read field is the fix'
ISSUE_ADD = (
    'The bar under the description shows the counts the tracker reported as '
    'words with counts and one Add reaction button that opens the menu of the '
    'eight values; add only. A refusal says ' + LDQUO + 'Couldn' + APOS +
    't add the reaction. Nothing changed.' + RDQUO + ' followed by the reason '
    'and changes nothing. The control is hidden in a browser tab (the route is '
    'Person-class) and for the life of the client after a first no-such-route '
    'answer. A plain detail read carries no counts, so the bar is only as '
    'fresh as the last write.'
)

KC4_ADD = (
    'Beta (measured in the app on main ' + APP_MAIN + '; tested in jsdom by '
    'web/src/features/crew/narrowFrames.test.tsx, which reads the CSS rules). '
    'Measured at 320 px: the row is 284 px wide, the 178 px field and Save sit '
    'on one line under the text, no sideways overflow.'
)
WATCH_ADD = (
    'Measured on main ' + APP_MAIN + ' after Use this template: the dialog is '
    '588, 478 and 282 px wide at 640, 520 and 320 px, inside the window; the '
    'segmented control wraps (app pull request #2134, narrowFrames.test.tsx).'
)
STAYS_ADD = (
    'App pull request #2134 added the width test (narrowFrames.test.tsx / '
    'narrowPages.test.tsx, jsdom, which reads the CSS rules); the state was '
    'not on screen in the live copy, so this frame stays Planned until it is '
    'measured.'
)

TG_H2_OLD = (
    '<h2>Settings ' + MID + ' Threads: text generators in a narrow window '
    '(Planned)<span class="sbb-label">Planned</span></h2>'
)
TG_H2_NEW = (
    '<h2>Settings ' + MID + ' Threads: text generators in a narrow window'
    '<span class="sbb-label">Beta</span></h2>'
)
UPDATE_H2_OLD = (
    '<h2>Settings ' + MID + ' Maintenance: update tracks, narrow window'
    '<span class="sbb-label">Planned</span></h2>'
)
UPDATE_H2_NEW = (
    '<h2>Settings ' + MID + ' Maintenance: update tracks, narrow window'
    '<span class="sbb-label">Beta</span></h2>'
)
PROJECT_H2_OLD = (
    '<h2>Settings ' + MID + ' Threads: set for this project in a narrow '
    'window (Planned)<span class="sbb-label">Planned</span></h2>'
)
ISSUE_H2_OLD = (
    '<h2>Issue: reactions<span class="sbb-label">Planned</span></h2>'
)
ISSUE_H2_NEW = (
    '<h2>Issue: reactions<span class="sbb-label">Beta</span></h2>'
)
KC4_H2_OLD = (
    '<h2>Settings ' + ANGLE + ' Crew: the floor in a narrow window (640 px) '
    '(Planned)</h2>'
)
KC4_H2_NEW = (
    '<h2>Settings ' + ANGLE + ' Crew: the floor in a narrow window (640 px)'
    '</h2>'
)
WATCH_H2_OLD = '<h2>Create a watch in a 520 px window</h2>'

P1_IDS = (
    'textgen-narrow',
    'update-tracks-narrow',
    'textgen-project-own-narrow',
    'issue-write-reactions',
)
P1_FLIP_LABEL_IDS = (
    'textgen-narrow',
    'update-tracks-narrow',
    'issue-write-reactions',
)
CREW_FLIP_IDS = (
    'kc4-low-disk-floor-narrow',
    'watch-setup-narrow',
)
CREW_STAY_IDS = (
    'kc9-skills-added-group-narrow',
    'kc10-notify-settings-denied-narrow',
    'escape-detail-narrow',
    'lessons-list-narrow',
    'lessons-edit-narrow',
    'kc8-resumed-card-narrow',
    'kc8-resumed-inbox-narrow',
)
CREW_IDS = CREW_FLIP_IDS + CREW_STAY_IDS

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 259 (app origin/main f1cf0e1f1)'
assert PIN.count('Pass') == 1 and PIN.count('app origin/main') == 1
assert PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.count(PIN) == 1 and PIN_SENTENCE.endswith('.')
assert BETA_OPEN.startswith('Beta (measured in the app on main ' + APP_MAIN)
assert BETA_OPEN.endswith('because jsdom has no layout):')
assert BETA_OPEN.count('640, 520 and 320 px') == 1
assert BETA_OPEN.count('web/src/features/settings/narrowFrames.test.tsx') == 1
assert BETA_OPEN.count('Planned') == 0
assert APP_MAIN not in PIN  # the measurement main and the pin main differ
assert TEXTGEN_OLD_OPEN == 'Planned, not built:'
assert TEXTGEN_OLD_SENTENCE.startswith(TEXTGEN_OLD_OPEN + ' the route is in ')
assert TEXTGEN_OLD_SENTENCE.endswith('has no Text generators entry.')
assert TEXTGEN_MEASURED.startswith('Measured: the three Text generators')
assert TEXTGEN_MEASURED.endswith('left edge 16 px).')
assert UPDATE_MEASURED.startswith('Measured: the settings side navigation')
assert UPDATE_MEASURED.endswith('inside their column.')
assert PROJECT_ADD.startswith('A project' + APOS + 's own trigger')
assert PROJECT_ADD.endswith('so it stays Planned.')
assert PROJECT_ADD.count('#2134') == 1
assert PROJECT_OPEN_OLD.startswith('Planned, not built: the route is in (Eng 4)')
assert PROJECT_OPEN_OLD.endswith('So no nav entry is drawn:')
assert PROJECT_OPEN_NEW.startswith('Planned for the layout; the Text generators group')
assert PROJECT_OPEN_NEW.endswith('No nav entry is drawn:')
assert PROJECT_OPEN_NEW.count('set-for-this-project') == 1
assert PROJECT_OPEN_NEW.count('textgen-project-own') == 1
assert PROJECT_PAGE_CLAUSE_OLD.endswith(
    'whether it becomes a page of its own is a question for Eng 1.')
assert PROJECT_PAGE_CLAUSE_NEW.endswith('the thread' + APOS + 's model).')
assert PROJECT_PAGE_CLAUSE_OLD.count('; whether it becomes a page') == 1
assert PROJECT_PAGE_CLAUSE_NEW.count('; whether') == 0
assert PROJECT_SAMPLES_OLD.endswith('the sentences on each row are proposed copy.')
assert PROJECT_SAMPLES_NEW == 'Engine names, models and the choice are samples.'
assert PROJECT_NEW_STRINGS == 'New strings are proposals: as in textgen-project-own.'
assert PROJECT_NEW_STRINGS_REMOVE == ' ' + PROJECT_NEW_STRINGS
assert ISSUE_OPEN_NEW.startswith('Beta. Built in the web (')
assert ISSUE_OPEN_NEW.endswith('IssueReactions.test.tsx).')
assert ISSUE_OPEN_NEW.count('IssueReactions.tsx') == 1
assert ISSUE_ADD.startswith('The bar under the description')
assert ISSUE_ADD.endswith('as the last write.')
assert ISSUE_ADD.count(LDQUO) == 1 and ISSUE_ADD.count(RDQUO) == 1
assert ISSUE_ADD.count('one Add reaction button') == 1
assert 'add the reaction. Nothing changed.' in ISSUE_ADD
assert ISSUE_ADD.count('Person-class') == 1
assert ISSUE_ADD.count('no-such-route') == 1
assert KC4_ADD.startswith('Beta (measured in the app on main ' + APP_MAIN)
assert KC4_ADD.endswith('no sideways overflow.')
assert WATCH_ADD.startswith('Measured on main ' + APP_MAIN)
assert WATCH_ADD.endswith('narrowFrames.test.tsx).')
assert STAYS_ADD.startswith('App pull request #2134')
assert STAYS_ADD.endswith('until it is measured.')
assert STAYS_ADD.count('stays Planned') == 1
assert len(P1_IDS) == 4 and len(set(P1_IDS)) == 4
assert len(CREW_IDS) == 9 and len(set(CREW_IDS)) == 9
assert len(CREW_FLIP_IDS) == 2 and len(CREW_STAY_IDS) == 7
assert not set(P1_IDS) & set(CREW_IDS)
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert len(PIN_SENTENCE.encode('utf-8')) == 38, len(PIN_SENTENCE.encode('utf-8'))


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
OUT3 = arg('--out-crew')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
READ3 = os.path.abspath(OUT3) if OUT3 else CREW
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(READ3), (
    'page 1 and crew are the same path')
assert os.path.realpath(READ2) != os.path.realpath(READ3), (
    'page 2 and crew are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
assert os.path.exists(READ3), READ3
if DRY:
    WRITE1 = WRITE3 = None
else:
    WRITE1 = READ1
    WRITE3 = READ3
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE3 is None or os.path.realpath(WRITE3) == os.path.realpath(READ3)


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (
        path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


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
    assert sec[h2_end:h2_end + 3] == '<p>', (
        sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    assert not cap.endswith(' '), (sid, 'caption still ends with a space')
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1, sid
    assert out.endswith(PIN_SENTENCE), sid
    return out


def add_sentence(cap, sentence, sid):
    assert sentence and sentence.endswith('.'), sentence
    assert cap.count(sentence) == 0, (sid, 'sentence already present')
    if cap.endswith(' '):
        cap = cap[:-1]
    assert not cap.endswith(' '), (sid, 'caption ends with a space')
    out = cap + ' ' + sentence
    assert out.count(sentence) == 1, sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def flip_status_word(cap, sid):
    word = first_word(cap)
    if word == 'Beta':
        return cap
    assert word == 'Planned', (sid, 'caption first word', word)
    out = 'Beta' + cap[len('Planned'):]
    assert first_word(out) == 'Beta', sid
    assert out.count('Planned') == cap.count('Planned') - 1, (
        sid, 'first-word flip changed another Planned')
    return out


def p1_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def h2_of(sec):
    start = sec.index('<h2>')
    end = sec.index('</h2>') + len('</h2>')
    return sec[start:end]


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found if isinstance(found, int) else 'found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def require(text, old, page, sid, cap, what):
    n = text.count(old)
    if n != 1:
        missing(page, sid, cap, what, old, n)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def page1_size_guard(size, where):
    """Print the page-1 byte size; warning above 16.5 MB, exit 1 at 16.6 MB."""
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line (%d bytes)'
              % (PAGE1_SIZE_WARN, size))
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes, hard limit is < %d bytes'
              % (size, PAGE1_SIZE_LIMIT))
        sys.exit(1)


# ---------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

crew_before = read_text(READ3)
crew_bytes = crew_before.encode('utf-8')
with open(READ3, 'rb') as f:
    assert f.read() == crew_bytes, 'crew page did not read back byte for byte'
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), (
    'page 1 must not carry a skeleton')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<!doctype html>') or crew_before.startswith(
    '<title>'), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, (
    'page 1 section ids are not unique')
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, (
    'page 2 section ids are not unique')
assert len(ids_crew_before) == EXPECTED_CREW_SECTIONS, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECTED_CREW_SECTIONS, (
    'crew section ids are not unique')
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), (
    'page 1 is unbalanced before the edit', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), (
    'page 2 is unbalanced before the edit', imbalance(page2_before))
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal text and existing markup): '
      '%r; the edited sections are checked balanced' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

ids1_attrs_before = id_attributes(page1_before)
ids2_attrs_before = id_attributes(page2_before)
ids_crew_attrs_before = id_attributes(crew_before)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == {'merge-strip-hint': 11, 'pf-plan': 12}, dups1_before
assert duplicate_ids(page2_before) == {}, duplicate_ids(page2_before)
assert duplicate_ids(crew_before) == {}, duplicate_ids(crew_before)
assert ids2_attrs_before == list(dict.fromkeys(ids2_attrs_before)), (
    'page 2 has a duplicate id before the edit')
assert ids_crew_attrs_before == list(dict.fromkeys(ids_crew_attrs_before)), (
    'crew page has a duplicate id before the edit')

for _sid in P1_IDS:
    assert ids1_before.count(_sid) == 1, _sid
    assert page1_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in CREW_IDS:
    assert ids_crew_before.count(_sid) == 1, _sid
    assert crew_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')

old1 = {sid: read_section(page1_before, sid) for sid in P1_IDS}
old_crew = {sid: read_section(crew_before, sid) for sid in CREW_IDS}
old_caps1 = {sid: caption_of(old1[sid], sid)[2] for sid in P1_IDS}
old_caps_crew = {sid: caption_of(old_crew[sid], sid)[2] for sid in CREW_IDS}

print('page 1 target frames found in engineer-designs.html: %s'
      % ', '.join(P1_IDS))
for _sid in CREW_IDS:
    print('crew target frame found in crew-designs.html: %s' % _sid)

# State detection: all old, or all already applied. A partial page is refused
# before any write, so a second run is a clean no-op and cannot double a pin.
def p1_frame_done(sid):
    sec = old1[sid]
    cap = old_caps1[sid]
    if cap.count(PIN) != 1 or not cap.endswith(PIN_SENTENCE):
        return False
    if sec.count(PIN) != 1:
        return False
    if sid == 'textgen-narrow':
        return (p1_label(sec, sid) == 'Beta'
                and ' (Planned)<span class="sbb-label">' not in sec
                and BETA_OPEN in cap
                and TEXTGEN_MEASURED in cap
                and TEXTGEN_OLD_SENTENCE not in cap)
    if sid == 'update-tracks-narrow':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(BETA_OPEN)
                and UPDATE_MEASURED in cap)
    if sid == 'textgen-project-own-narrow':
        return (p1_label(sec, sid) == 'Planned'
                and ' (Planned)<span class="sbb-label">' in sec
                and cap.startswith(PROJECT_OPEN_NEW)
                and PROJECT_OPEN_OLD not in cap
                and PROJECT_PAGE_CLAUSE_OLD not in cap
                and PROJECT_PAGE_CLAUSE_NEW in cap
                and PROJECT_SAMPLES_OLD not in cap
                and PROJECT_SAMPLES_NEW in cap
                and PROJECT_NEW_STRINGS not in cap
                and PROJECT_ADD in cap)
    if sid == 'issue-write-reactions':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(ISSUE_OPEN_NEW)
                and ISSUE_ADD in cap
                and ISSUE_OPEN_OLD not in cap)
    raise AssertionError(sid)


def crew_frame_done(sid):
    sec = old_crew[sid]
    cap = old_caps_crew[sid]
    if cap.count(PIN) != 1 or not cap.endswith(PIN_SENTENCE):
        return False
    if sec.count(PIN) != 1:
        return False
    if sid == 'kc4-low-disk-floor-narrow':
        return (first_word(cap) == 'Beta'
                and ' (Planned)</h2>' not in sec
                and KC4_ADD in cap)
    if sid == 'watch-setup-narrow':
        return first_word(cap) == 'Beta' and WATCH_ADD in cap
    if sid in CREW_STAY_IDS:
        return (first_word(cap) == 'Planned'
                and '(Planned)' in h2_of(sec)
                and STAYS_ADD in cap)
    raise AssertionError(sid)


p1_done_flags = {sid: p1_frame_done(sid) for sid in P1_IDS}
crew_done_flags = {sid: crew_frame_done(sid) for sid in CREW_IDS}
p1_any = any(p1_done_flags.values())
crew_any = any(crew_done_flags.values())
p1_done = all(p1_done_flags.values())
crew_done = all(crew_done_flags.values())
APPLIED = p1_done and crew_done

print('Pass 259 state: page 1 %d/%d applied, crew %d/%d applied'
      % (sum(p1_done_flags.values()), len(P1_IDS),
         sum(crew_done_flags.values()), len(CREW_IDS)))

if (p1_any or crew_any) and not APPLIED:
    _sid = (next((s for s in P1_IDS if not p1_done_flags[s]), None)
            or next((s for s in CREW_IDS if not crew_done_flags[s]), None))
    _cap = old_caps1.get(_sid) or old_caps_crew.get(_sid) or ''
    missing('page 1/crew', _sid, _cap,
            'all pages old or all already applied',
            'fully old or fully applied', 0)

if APPLIED:
    assert page1_before.count(PIN) == len(P1_IDS), page1_before.count(PIN)
    assert page1_before.count(PIN_SENTENCE) == len(P1_IDS)
    assert crew_before.count(PIN) == len(CREW_IDS), crew_before.count(PIN)
    assert crew_before.count(PIN_SENTENCE) == len(CREW_IDS)
    assert page2_before.count(PIN) == 0
    for _sid in P1_FLIP_LABEL_IDS:
        assert p1_label(read_section(page1_before, _sid), _sid) == 'Beta', _sid
    assert p1_label(read_section(
        page1_before, 'textgen-project-own-narrow'),
        'textgen-project-own-narrow') == 'Planned'
    assert page1_before.count(' (Planned)<span class="sbb-label">') == 24
    assert crew_before.count(' (Planned)</h2>') == 77
    for _sid in CREW_STAY_IDS:
        assert first_word(old_caps_crew[_sid]) == 'Planned', _sid
    assert first_word(old_caps_crew['kc4-low-disk-floor-narrow']) == 'Beta'
    assert first_word(old_caps_crew['watch-setup-narrow']) == 'Beta'
    assert page1_before.count(BETA_OPEN) == 2, page1_before.count(BETA_OPEN)
    assert page1_before.count(TEXTGEN_MEASURED) == 1
    assert page1_before.count(UPDATE_MEASURED) == 1
    assert page1_before.count(PROJECT_ADD) == 1
    assert page1_before.count(TEXTGEN_OLD_SENTENCE) == 0
    assert page1_before.count(PROJECT_OPEN_OLD) == 0
    assert page1_before.count(PROJECT_OPEN_NEW) == 1
    assert page1_before.count(PROJECT_PAGE_CLAUSE_NEW) == 1
    assert page1_before.count(PROJECT_SAMPLES_NEW) == 1
    assert page1_before.count(PROJECT_NEW_STRINGS) == 0
    _textgen_applied_cap = old_caps1['textgen-narrow']
    assert _textgen_applied_cap.count(PROJECT_PAGE_CLAUSE_OLD) == 1
    assert _textgen_applied_cap.count(PROJECT_SAMPLES_OLD) == 1
    _project_applied_cap = old_caps1['textgen-project-own-narrow']
    assert _project_applied_cap.startswith(PROJECT_OPEN_NEW)
    assert _project_applied_cap.count(PROJECT_PAGE_CLAUSE_OLD) == 0
    assert _project_applied_cap.count(PROJECT_PAGE_CLAUSE_NEW) == 1
    assert _project_applied_cap.count(PROJECT_SAMPLES_OLD) == 0
    assert _project_applied_cap.count(PROJECT_SAMPLES_NEW) == 1
    assert _project_applied_cap.count(PROJECT_NEW_STRINGS) == 0
    assert page1_before.count(ISSUE_ADD) == 1
    assert page1_before.count(ISSUE_KEEP) == 1
    assert page1_before.count(ISSUE_OPEN_OLD) == 0
    assert crew_before.count(KC4_ADD) == 1
    assert crew_before.count(WATCH_ADD) == 1
    assert crew_before.count(STAYS_ADD) == len(CREW_STAY_IDS)
    assert duplicate_ids(page1_before) == dups1_before
    assert duplicate_ids(page2_before) == {}
    assert duplicate_ids(crew_before) == {}
    print('already applied: page 1 and the crew page carry the pass-259 '
          'edits; nothing written')
    print('changed page 1 ids already present: %s' % ', '.join(P1_IDS))
    print('changed crew ids already present: %s' % ', '.join(CREW_IDS))
    print('pin counts already present: page 1 %d, crew %d, total %d'
          % (len(P1_IDS), len(CREW_IDS), len(P1_IDS) + len(CREW_IDS)))
    print('page 2 bytes: %d (unchanged; no pass-259 edit)'
          % page2_len)
    print('crew bytes: %d' % crew_len)
    print('page 1 sha256: %s' % sha256(page1_before))
    print('page 2 sha256: %s' % sha256(page2_before))
    print('crew sha256: %s' % sha256(crew_before))
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

# ---------------------------------------------------------------------------
# Old state: exact preflight. Every target frame is read above; these checks
# print the caption and exit 1 if any exact string is not where it is expected.
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert crew_before.count(PIN) == 0, crew_before.count(PIN)


def preflight_p1(sid):
    sec = old1[sid]
    cap = old_caps1[sid]
    if sid == 'textgen-narrow':
        require(sec, TG_H2_OLD, 'page 1', sid, cap, 'old h2 with Planned title '
                'suffix and label')
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        require(cap, TEXTGEN_OLD_SENTENCE, 'page 1', sid, cap,
                'old caption opening and its not-built sentence')
        if cap.count(BETA_OPEN):
            missing('page 1', sid, cap, 'measured opening before the edit', 0,
                    cap.count(BETA_OPEN))
        if cap.count(TEXTGEN_MEASURED):
            missing('page 1', sid, cap, 'measured sentence before the edit', 0,
                    cap.count(TEXTGEN_MEASURED))
        if sec.count(' (Planned)<span class="sbb-label">') != 1:
            missing('page 1', sid, cap, 'h2 title (Planned) suffix', 1,
                    sec.count(' (Planned)<span class="sbb-label">'))
        if not cap.endswith(' '):
            missing('page 1', sid, cap, 'trailing caption space from the old '
                    'pass', 'one trailing space', 0)
    elif sid == 'update-tracks-narrow':
        require(sec, UPDATE_H2_OLD, 'page 1', sid, cap,
                'old h2 with Planned label')
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith(UPDATE_OLD_PREFIX):
            missing('page 1', sid, cap, 'known caption opening',
                    UPDATE_OLD_PREFIX, cap[:60])
        print('update-tracks-narrow caption opening before the edit: %r '
              '(no Planned/Planned: status word; the measured opening is '
              'inserted)' % cap[:60])
        if cap.count(BETA_OPEN):
            missing('page 1', sid, cap, 'measured opening before the edit', 0,
                    cap.count(BETA_OPEN))
        if cap.count(UPDATE_MEASURED):
            missing('page 1', sid, cap, 'measured sentence before the edit', 0,
                    cap.count(UPDATE_MEASURED))
    elif sid == 'textgen-project-own-narrow':
        require(sec, PROJECT_H2_OLD, 'page 1', sid, cap,
                'old h2 (must stay Planned and untouched)')
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith(PROJECT_OPEN_OLD):
            missing('page 1', sid, cap, 'known stale caption opening',
                    PROJECT_OPEN_OLD, cap[:120])
        require(cap, PROJECT_OPEN_OLD, 'page 1', sid, cap,
                'stale Planned/not-built opening')
        require(cap, PROJECT_PAGE_CLAUSE_OLD, 'page 1', sid, cap,
                'page-question clause')
        require(cap, PROJECT_SAMPLES_OLD, 'page 1', sid, cap,
                'proposed-copy samples sentence')
        require(cap, PROJECT_NEW_STRINGS_REMOVE, 'page 1', sid, cap,
                'New strings proposals sentence')
        for _new, _label in (
                (PROJECT_OPEN_NEW, 'new opening'),
                (PROJECT_PAGE_CLAUSE_NEW, 'new page clause'),
                (PROJECT_SAMPLES_NEW, 'new samples sentence')):
            if cap.count(_new):
                missing('page 1', sid, cap, _label + ' before the edit', 0,
                        cap.count(_new))
        if cap.count(PROJECT_ADD):
            missing('page 1', sid, cap, 'project-own sentence before the edit',
                    0, cap.count(PROJECT_ADD))
        if not cap.endswith(' '):
            missing('page 1', sid, cap, 'trailing caption space from the old '
                    'pass', 'one trailing space', 0)
    elif sid == 'issue-write-reactions':
        require(sec, ISSUE_H2_OLD, 'page 1', sid, cap,
                'old h2 with Planned label')
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith(ISSUE_OPEN_OLD):
            missing('page 1', sid, cap, 'old caption opening', ISSUE_OPEN_OLD,
                    cap[:80])
        require(cap, ISSUE_SERVICE, 'page 1', sid, cap,
                'service-side sentence')
        require(cap, ISSUE_KEEP, 'page 1', sid, cap,
                'reload/read-field clause (kept)')
        if cap.count(ISSUE_ADD):
            missing('page 1', sid, cap, 'reactions sentence before the edit', 0,
                    cap.count(ISSUE_ADD))
    else:
        raise AssertionError(sid)
    if cap.count(PIN) or sec.count(PIN):
        missing('page 1', sid, cap, 'pass-259 pin before the edit', 0,
                sec.count(PIN))
    return cap


def preflight_crew(sid):
    sec = old_crew[sid]
    cap = old_caps_crew[sid]
    if sid == 'kc4-low-disk-floor-narrow':
        require(sec, KC4_H2_OLD, 'crew', sid, cap,
                'old h2 with Planned title suffix')
        if first_word(cap) != 'Planned':
            missing('crew', sid, cap, 'caption first word', 'Planned',
                    first_word(cap))
        if cap.count(KC4_ADD):
            missing('crew', sid, cap, 'measured sentence before the edit', 0,
                    cap.count(KC4_ADD))
        if sec.count(' (Planned)</h2>') != 1:
            missing('crew', sid, cap, 'h2 title (Planned) suffix', 1,
                    sec.count(' (Planned)</h2>'))
    elif sid == 'watch-setup-narrow':
        require(sec, WATCH_H2_OLD, 'crew', sid, cap, 'known h2')
        _word = first_word(cap)
        print('crew watch-setup-narrow caption first word before the edit: %r'
              % _word)
        if _word == 'Beta':
            print('crew watch-setup-narrow already reads Beta; kept')
        elif _word != 'Planned':
            missing('crew', sid, cap, 'caption first word', 'Planned or Beta',
                    _word)
        if cap.count(WATCH_ADD):
            missing('crew', sid, cap, 'measured sentence before the edit', 0,
                    cap.count(WATCH_ADD))
    elif sid in CREW_STAY_IDS:
        if first_word(cap) != 'Planned':
            missing('crew', sid, cap, 'caption first word (must stay Planned)',
                    'Planned', first_word(cap))
        if '(Planned)' not in h2_of(sec):
            missing('crew', sid, cap, 'h2 (Planned) title text (must stay)',
                    '(Planned) in h2', h2_of(sec))
        if cap.count(STAYS_ADD):
            missing('crew', sid, cap, 'stays-Planned sentence before the edit',
                    0, cap.count(STAYS_ADD))
    else:
        raise AssertionError(sid)
    if cap.count(PIN) or sec.count(PIN):
        missing('crew', sid, cap, 'pass-259 pin before the edit', 0,
                sec.count(PIN))
    return cap


for _sid in P1_IDS:
    preflight_p1(_sid)
for _sid in CREW_IDS:
    preflight_crew(_sid)

# ---------------------------------------------------------------------------
# Page 1 edits.
new1 = {}
for _sid in P1_IDS:
    _sec = old1[_sid]
    _cap = old_caps1[_sid]
    if _sid == 'textgen-narrow':
        _new_sec = sub1(_sec, TG_H2_OLD, TG_H2_NEW,
                        'textgen-narrow h2 title suffix and label')
        _new_cap = sub1(_cap, TEXTGEN_OLD_SENTENCE, BETA_OPEN,
                        'textgen-narrow caption opening and not-built '
                        'sentence')
        _new_cap = add_sentence(_new_cap, TEXTGEN_MEASURED, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    elif _sid == 'update-tracks-narrow':
        _new_sec = sub1(_sec, UPDATE_H2_OLD, UPDATE_H2_NEW,
                        'update-tracks-narrow h2 label')
        _new_cap = BETA_OPEN + ' ' + _cap
        assert _new_cap.startswith(BETA_OPEN), _sid
        _new_cap = add_sentence(_new_cap, UPDATE_MEASURED, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    elif _sid == 'textgen-project-own-narrow':
        _new_sec = _sec
        _new_cap = sub1(_cap, PROJECT_OPEN_OLD, PROJECT_OPEN_NEW,
                        'textgen-project-own-narrow stale opening')
        print('textgen-project-own-narrow clause before: %s'
              % PROJECT_PAGE_CLAUSE_OLD)
        print('textgen-project-own-narrow clause after:  %s'
              % PROJECT_PAGE_CLAUSE_NEW)
        _new_cap = sub1(_new_cap, PROJECT_PAGE_CLAUSE_OLD,
                        PROJECT_PAGE_CLAUSE_NEW,
                        'textgen-project-own-narrow page-question clause')
        _new_cap = sub1(_new_cap, PROJECT_SAMPLES_OLD, PROJECT_SAMPLES_NEW,
                        'textgen-project-own-narrow proposed-copy clause')
        _new_cap = sub1(_new_cap, PROJECT_NEW_STRINGS_REMOVE, '',
                        'textgen-project-own-narrow New strings sentence')
        _new_cap = add_sentence(_new_cap, PROJECT_ADD, _sid)
        _new_cap = add_pin(_new_cap, _sid)
        print('textgen-project-own-narrow final caption: %s' % _new_cap)
    elif _sid == 'issue-write-reactions':
        _new_sec = sub1(_sec, ISSUE_H2_OLD, ISSUE_H2_NEW,
                        'issue-write-reactions h2 label')
        _new_cap = sub1(_cap, ISSUE_OPEN_OLD, ISSUE_OPEN_NEW,
                        'issue-write-reactions caption opening')
        _new_cap = add_sentence(_new_cap, ISSUE_ADD, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    else:
        raise AssertionError(_sid)
    _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    assert imbalance(_new_sec) == (0, 0), (
        _sid, 'edited page-1 section is unbalanced', imbalance(_new_sec))
    assert _new_sec.count(PIN) == 1, (_sid, 'pin count')
    assert _new_cap.endswith(PIN_SENTENCE), _sid
    new1[_sid] = _new_sec
    print('page 1 %s: %d -> %d bytes (pin appended)' % (
        _sid, blen(old1[_sid]), blen(_new_sec)))

# ---------------------------------------------------------------------------
# Crew edits.
new_crew = {}
for _sid in CREW_IDS:
    _sec = old_crew[_sid]
    _cap = old_caps_crew[_sid]
    if _sid == 'kc4-low-disk-floor-narrow':
        _new_sec = sub1(_sec, KC4_H2_OLD, KC4_H2_NEW,
                        'kc4-low-disk-floor-narrow h2 title suffix')
        _new_cap = flip_status_word(_cap, _sid)
        _new_cap = add_sentence(_new_cap, KC4_ADD, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    elif _sid == 'watch-setup-narrow':
        _new_sec = _sec
        _new_cap = flip_status_word(_cap, _sid)
        _new_cap = add_sentence(_new_cap, WATCH_ADD, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    elif _sid in CREW_STAY_IDS:
        _new_sec = _sec
        _new_cap = add_sentence(_cap, STAYS_ADD, _sid)
        _new_cap = add_pin(_new_cap, _sid)
    else:
        raise AssertionError(_sid)
    _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    assert imbalance(_new_sec) == (0, 0), (
        _sid, 'edited crew section is unbalanced', imbalance(_new_sec))
    assert _new_sec.count(PIN) == 1, (_sid, 'pin count')
    assert _new_cap.endswith(PIN_SENTENCE), _sid
    new_crew[_sid] = _new_sec
    print('crew %s: %d -> %d bytes (pin appended)' % (
        _sid, blen(old_crew[_sid]), blen(_new_sec)))

# ---------------------------------------------------------------------------
# Assemble and verify the two edited pages.
page1_after = page1_before
for _sid in P1_IDS:
    page1_after = sub1(page1_after, old1[_sid], new1[_sid],
                       'page 1 ' + _sid)
assert page1_after != page1_before
assert section_ids(page1_after) == ids1_before, (
    'page 1 section ids or order changed')
assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert id_attributes(page1_after) == ids1_attrs_before, (
    'page 1 id attributes changed or duplicated')
assert duplicate_ids(page1_after) == dups1_before, (
    'page 1 duplicate id attributes changed')
assert imbalance(page1_after) == (0, 0), (
    'page 1 is unbalanced after the edit', imbalance(page1_after))

_p1_pieces = [('page 1 ' + sid, new1[sid]) for sid in P1_IDS]
_p1_old_pieces = [('page 1 ' + sid, old1[sid]) for sid in P1_IDS]
assert outside_chunks(page1_after, _p1_pieces) == outside_chunks(
    page1_before, _p1_old_pieces), (
    'page 1 bytes outside the target sections changed')
_reverted1 = page1_after
for _sid in reversed(P1_IDS):
    _reverted1 = sub1(_reverted1, new1[_sid], old1[_sid],
                      'reverse page 1 ' + _sid)
assert _reverted1 == page1_before, (
    'page 1 changed outside the target sections')
assert page1_before.count('\n') == page1_after.count('\n'), (
    'page 1 newline count changed')
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')

crew_after = crew_before
for _sid in CREW_IDS:
    crew_after = sub1(crew_after, old_crew[_sid], new_crew[_sid],
                      'crew ' + _sid)
assert crew_after != crew_before
assert section_ids(crew_after) == ids_crew_before, (
    'crew section ids or order changed')
assert crew_after.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_after.count('<section') == crew_after.count('</section>')
assert id_attributes(crew_after) == ids_crew_attrs_before, (
    'crew id attributes changed or duplicated')
assert duplicate_ids(crew_after) == {}, duplicate_ids(crew_after)
assert imbalance(crew_after) == crew_imbalance_before, (
    'crew page balance changed', crew_imbalance_before, imbalance(crew_after))

_crew_pieces = [('crew ' + sid, new_crew[sid]) for sid in CREW_IDS]
_crew_old_pieces = [('crew ' + sid, old_crew[sid]) for sid in CREW_IDS]
assert outside_chunks(crew_after, _crew_pieces) == outside_chunks(
    crew_before, _crew_old_pieces), (
    'crew bytes outside the target sections changed')
_reverted_crew = crew_after
for _sid in reversed(CREW_IDS):
    _reverted_crew = sub1(_reverted_crew, new_crew[_sid], old_crew[_sid],
                          'reverse crew ' + _sid)
assert _reverted_crew == crew_before, (
    'crew changed outside the target sections')
assert crew_before.count('\n') == crew_after.count('\n'), (
    'crew newline count changed')
assert crew_before.count('\r') == crew_after.count('\r'), (
    'crew carriage-return count changed')
assert crew_before.endswith('\n') == crew_after.endswith('\n'), (
    'crew trailing newline changed')

# ---------------------------------------------------------------------------
# Exact content counts after the edits.
assert page1_after.count(PIN) == len(P1_IDS), page1_after.count(PIN)
assert page1_after.count(PIN_SENTENCE) == len(P1_IDS)
assert crew_after.count(PIN) == len(CREW_IDS), crew_after.count(PIN)
assert crew_after.count(PIN_SENTENCE) == len(CREW_IDS)
assert page2_before.count(PIN) == 0
assert page1_after.count(BETA_OPEN) == 2, page1_after.count(BETA_OPEN)
assert page1_after.count(TEXTGEN_OLD_SENTENCE) == 0, (
    page1_after.count(TEXTGEN_OLD_SENTENCE))
assert caption_of(read_section(
    page1_after, 'textgen-narrow'), 'textgen-narrow')[2].count(
        TEXTGEN_OLD_SENTENCE) == 0
_project_cap = caption_of(read_section(
    page1_after, 'textgen-project-own-narrow'),
    'textgen-project-own-narrow')[2]
assert _project_cap.count(TEXTGEN_OLD_SENTENCE) == 0
assert _project_cap.startswith(PROJECT_OPEN_NEW)
assert _project_cap.count(PROJECT_OPEN_OLD) == 0
assert _project_cap.count(PROJECT_OPEN_NEW) == 1
assert _project_cap.count(PROJECT_PAGE_CLAUSE_OLD) == 0
assert _project_cap.count(PROJECT_PAGE_CLAUSE_NEW) == 1
assert _project_cap.count(PROJECT_SAMPLES_OLD) == 0
assert _project_cap.count(PROJECT_SAMPLES_NEW) == 1
assert _project_cap.count(PROJECT_NEW_STRINGS) == 0
assert page1_after.count(PROJECT_OPEN_OLD) == 0
assert page1_after.count(PROJECT_OPEN_NEW) == 1
assert page1_after.count(PROJECT_PAGE_CLAUSE_NEW) == 1
assert page1_after.count(PROJECT_SAMPLES_NEW) == 1
assert page1_after.count(PROJECT_NEW_STRINGS) == 0
assert page1_after.count(TEXTGEN_MEASURED) == 1
assert page1_after.count(UPDATE_MEASURED) == 1
assert page1_after.count(PROJECT_ADD) == 1
assert page1_after.count(ISSUE_OPEN_OLD) == 0
assert page1_after.count(ISSUE_OPEN_NEW) == 1
assert page1_after.count(ISSUE_ADD) == 1
assert page1_after.count(ISSUE_KEEP) == 1
assert page1_after.count(TG_H2_OLD) == 0
assert page1_after.count(TG_H2_NEW) == 1
assert page1_after.count(UPDATE_H2_OLD) == 0
assert page1_after.count(UPDATE_H2_NEW) == 1
assert page1_after.count(PROJECT_H2_OLD) == 1
assert page1_after.count(ISSUE_H2_OLD) == 0
assert page1_after.count(ISSUE_H2_NEW) == 1
assert page1_after.count(' (Planned)<span class="sbb-label">') == 24
assert page1_after.count('<span class="sbb-label">Planned</span>') == (
    page1_before.count('<span class="sbb-label">Planned</span>') - 3)
assert page1_after.count('<span class="sbb-label">Beta</span>') == (
    page1_before.count('<span class="sbb-label">Beta</span>') + 3)
assert page1_after.count(' (Planned)</h2>') == page1_before.count(
    ' (Planned)</h2>'), 'a page-1 h2 title changed that was not target text'

assert crew_after.count(KC4_H2_OLD) == 0
assert crew_after.count(KC4_H2_NEW) == 1
assert crew_after.count(WATCH_H2_OLD) == 1
assert crew_after.count(KC4_ADD) == 1
assert crew_after.count(WATCH_ADD) == 1
assert crew_after.count(STAYS_ADD) == len(CREW_STAY_IDS)
assert crew_after.count(' (Planned)</h2>') == 77, (
    crew_after.count(' (Planned)</h2>'))
for _sid in CREW_FLIP_IDS:
    _cap = caption_of(read_section(crew_after, _sid), _sid)[2]
    assert first_word(_cap) == 'Beta', _sid
    assert _cap.count('Planned') == old_caps_crew[_sid].count('Planned') - 1
for _sid in CREW_STAY_IDS:
    _cap = caption_of(read_section(crew_after, _sid), _sid)[2]
    assert first_word(_cap) == 'Planned', _sid
    assert '(Planned)' in h2_of(read_section(crew_after, _sid))

for _sid in P1_IDS:
    _sec = read_section(page1_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    assert _cap.count(PIN) == 1, _sid
    assert _cap.endswith(PIN_SENTENCE), _sid
for _sid in CREW_IDS:
    _sec = read_section(crew_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    assert _cap.count(PIN) == 1, _sid
    assert _cap.endswith(PIN_SENTENCE), _sid

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
assert page1_delta == sum(
    blen(new1[_sid]) - blen(old1[_sid]) for _sid in P1_IDS), page1_delta
page1_size_guard(page1_after_len, 'in memory before write')
page1_after_sha = sha256(page1_after_bytes)

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
crew_delta = crew_after_len - crew_len
assert crew_delta == sum(
    blen(new_crew[_sid]) - blen(old_crew[_sid]) for _sid in CREW_IDS), (
    crew_delta)
crew_after_sha = sha256(crew_after_bytes)

# ---------------------------------------------------------------------------
# Report before writing (the dry run uses the same numbers).
print()
print('changed page 1 frames: %s' % ', '.join(P1_IDS))
print('changed crew frames: %s' % ', '.join(CREW_IDS))
print('labels flipped: page 1 %s; crew %s; stayed Planned: page 1 '
      'textgen-project-own-narrow, crew %s'
      % (', '.join(P1_FLIP_LABEL_IDS), ', '.join(CREW_FLIP_IDS),
         ', '.join(CREW_STAY_IDS)))
print('h2 "(Planned)" title text removed: 2 (textgen-narrow, '
      'kc4-low-disk-floor-narrow); kept on textgen-project-own-narrow and the '
      'seven crew frames that stay Planned')
print('caption openings: textgen-narrow replaced; update-tracks-narrow had no '
      'Planned/Planned: opening, so the measured opening was inserted before '
      'its 560 px sentence; issue-write-reactions replaced; '
      'textgen-project-own-narrow stale opening replaced (it stays Planned)')
print('textgen-project-own-narrow edits: page-question clause deleted '
      '(semicolon closed to a full stop), proposed-copy clause shortened, '
      '"New strings" sentence deleted, #2134 sentence kept')
print('pass-259 pins: page 1 %d, crew %d, total %d'
      % (len(P1_IDS), len(CREW_IDS), len(P1_IDS) + len(CREW_IDS)))
print('page 1 target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (_sid, blen(old1[_sid]),
                                   blen(new1[_sid])) for _sid in P1_IDS))
print('crew target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (_sid, blen(old_crew[_sid]),
                                   blen(new_crew[_sid])) for _sid in CREW_IDS))
print('page 1 bytes: %d -> %d (%+d), hard limit %d, warning above %d'
      % (page1_len, page1_after_len, page1_delta, PAGE1_SIZE_LIMIT,
         PAGE1_SIZE_WARN))
print('page 2 bytes: %d (unchanged; no pass-259 edit)' % page2_len)
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('page 1 sha256: %s -> %s' % (page1_sha, page1_after_sha))
print('page 2 sha256: %s (unchanged)' % page2_sha)
print('crew sha256: %s -> %s' % (crew_sha, crew_after_sha))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; page 1 target frames %d; crew target frames %d; label flips %d + '
      '%d; stays-Planned sentences %d; pins %d + %d; duplicate ids page 1 %s, '
      'page 2 %s, crew %s'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS,
         EXPECTED_CREW_SECTIONS, len(P1_IDS), len(CREW_IDS),
         len(P1_FLIP_LABEL_IDS), len(CREW_FLIP_IDS), len(CREW_STAY_IDS),
         len(P1_IDS), len(CREW_IDS), dups1_before,
         duplicate_ids(page2_before), duplicate_ids(crew_before)))
print('textgen-project-own-narrow exact replacements asserted: opening 1; '
      'page-question clause 1; samples sentence 1; New strings sentence 1; '
      '#2134 sentence 1; pin 1')

# ---------------------------------------------------------------------------
# Write, or prove nothing moved on a dry run.
if DRY:
    print('dry run: nothing written')
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
    with open(READ3, 'rb') as f:
        assert f.read() == crew_bytes, 'crew page changed on a dry run'
    page1_size_guard(page1_after_len, 'dry run (not written)')
else:
    write_text(WRITE1, page1_after)
    _written_size = os.path.getsize(WRITE1)
    assert _written_size == page1_after_len, (
        _written_size, page1_after_len)
    page1_size_guard(_written_size, 'after write')
    write_text(WRITE3, crew_after)
    print('page 1 updated: %s' % WRITE1)
    print('crew updated: %s' % WRITE3)
    print('page 2 not written: %s' % READ2)
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed although not edited'
    with open(WRITE3, 'rb') as f:
        assert f.read() == crew_after_bytes, 'crew page did not write back'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(READ2, 'rb').read()) == page2_sha
    assert sha256(open(WRITE3, 'rb').read()) == crew_after_sha
    assert os.path.getsize(WRITE3) == crew_after_len
    print('page 1 size on disk: %d bytes' % os.path.getsize(WRITE1))
    print('page 2 size on disk: %d bytes' % os.path.getsize(READ2))
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE3))
    print('second run: all three files will print "already applied" and write '
          'nothing')

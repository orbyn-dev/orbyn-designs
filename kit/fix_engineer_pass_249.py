#!/usr/bin/env python3
"""Engineer, pass 249: Issues list when a tracker did not answer.

Page 1 (artifacts/engineer-designs.html), inside the five failed-strip sections:

  issues-list-failed-github, issues-list-failed-gitlab,
  issues-list-failed-azure, issues-list-failed-forgejo,
  issues-list-failed-linear
                      each strip "<Tracker> can’t be reached: <message>" gains a
                      ghost Retry button with the refresh icon at its right end.
                      The strip row is made an explicit flex row with
                      space-between (it was already display:flex). Each caption
                      gains one sentence and the pass pin. Nothing else on page 1
                      changes.

Page 2 (artifacts/engineer-designs-2.html), four new Planned sections cloned
from page 1's t3gap-issues-error stage (its sidebar, Issues header and toolbar),
in a new group "Issues" after the last existing page-2 section:

  issues-list-failed-all
                      the full-page Can’t reach block with the service's message:
                      red x, "GitHub can’t be reached", "GitHub did not answer.
                      Your issues are not changed.", Retry and Copy details. The
                      header has Open · – and Closed · – and no Updated line.

  issues-list-failed-all-several
                      the same block, titled "Can’t reach 2 trackers", with one
                      line for GitHub and one for Linear and a closing "Your
                      issues are not changed." line. The selector reads All
                      trackers.

  issues-list-failed-filtered
                      the same block with the search box reading "login", All
                      trackers, and the active Filters · 1 selector. The block
                      is still the failed block, never "No issue matches".

  issues-list-failed-narrow
                      a 390 px phone frame with the failed block and Retry and
                      Copy details stacked full width, Retry first.

The pin "Pass 249 (app origin/main 981f6414)" is once in each of the five
changed page-1 captions and once in each of the four new page-2 captions. A second run
prints "already applied" and writes nothing. Every exact source string is
checked; a missing one prints its caption and exits 1. Every icon symbol id used
by the new stages must exist once on page 2 (a missing one is copied from page 1
or the script exits 1). Page 1 grows by less than 3,000 bytes, page 2 by less
than 30,000 bytes. No section id is duplicated and both pages stay balanced HTML.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 249 (app origin/main 981f6414)'
P1_SIDS = (
    'issues-list-failed-github',
    'issues-list-failed-gitlab',
    'issues-list-failed-azure',
    'issues-list-failed-forgejo',
    'issues-list-failed-linear',
)
P1_TRACKERS = ('GitHub', 'GitLab', 'Azure DevOps', 'Forgejo', 'Linear')
P1_EXTRAS = (
    ('A rate-limited tracker is not a screen of its own: its failed row carries '
     'the retry time in the sentence, as the service gives it (GitHub’s own words)'),
    ('GitLab’s reader is not merged, so the words are a sample of the shape '
     '(the service writes “X did not answer.”)'),
    ('Azure DevOps’s reader is not merged, so the words are a sample of the shape '
     '(the service writes “X refused access to this repository.” for GitHub)'),
    ('Forgejo’s reader is not merged, so the words are a sample of the shape'),
    ('Linear’s reader is not merged: the retry time in the sentence is a sample '
     'of a rate-limited failure'),
)
P1_OLD_CAPS = {}
for _sid, _tracker, _extra in zip(P1_SIDS, P1_TRACKERS, P1_EXTRAS):
    _cap = (
        'Planned. The service answers the list with IssueList.failed = '
        '[{tracker, message}] when one tracker fails while others answer, with '
        'its own message. The app ignores it and draws only the trackers that '
        'answered; this is the row it should draw: '
        '“%s can’t be reached: followed by the service’s message”, above the '
        'issues the other tracker returned, instead of a list that is silently '
        'short. ' % _tracker
    ) + _extra + (
        '. The page’s whole-read failure (nothing answered) is the existing '
        'Can’t reach block (t3gap-issues-error). Read against the app code (read '
        'only, app main f8ca450e4): web features/issues, docs/issues.md, '
        'orbyn-contracts issues.rs, orbyn-core issues. Every name, number and '
        'label in the frame is a sample.'
    )
    P1_OLD_CAPS[_sid] = _cap
P1_SENTENCE = ' Each strip has its own Retry; it reloads the whole list.'
P1_NEW_CAPS = {sid: cap + P1_SENTENCE + ' ' + PIN + '.'
               for sid, cap in P1_OLD_CAPS.items()}

BANNER_OPEN = ('<div class="banner" style="margin:10px 0 4px;border-radius:10px" '
               'role="status">')
BANNER_OPEN_NEW = BANNER_OPEN.replace(
    'style="', 'style="display:flex;justify-content:space-between;', 1)
BANNER_TAIL = ('</div><span class="st planned" style="margin-left:0">'
               '<i class="sd"></i>Planned</span></div>')
RETRY_GHOST = ('<span class="ghost"><svg class="ic sm" aria-hidden="true">'
               '<use href="#i-refresh"/></svg>Retry</span>')
BANNER_TAIL_NEW = BANNER_TAIL[:-len('</div>')] + RETRY_GHOST + '</div>'

SOURCE_SID = 't3gap-issues-error'
SOURCE_TITLE = 'Issues: trackers unreachable'
SOURCE_UPDATE = '<span class="upd">Updated 2 min ago</span>'
SOURCE_HEADER = (
    '<div class="ph bar"><h3>Issues</h3><span class="sub"><span class="st beta">'
    '<i class="sd"></i>Beta</span></span><div class="acts">'
    '<span class="upd">Updated 2 min ago</span><span class="icb" role="button" '
    'aria-label="Refresh"><svg class="ic sm" aria-hidden="true">'
    '<use href="#i-refresh"/></svg></span></div></div>'
)
SOURCE_TOOLBAR = (
    '<div class="tbx"><div class="tbp"><span class="pill on">Open · –</span>'
    '<span class="pill">Closed · –</span><span class="pill">All</span></div>'
    '<div class="tbr"><div class="fld sr"><div class="inp">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>'
    '<span class="fph">Search issues</span><kbd>/</kbd></div></div>'
    '<span class="sel" aria-haspopup="menu" aria-label="Filter by tracker">'
    '<span class="pl" style="background:var(--sel);color:var(--t1)">·</span>'
    '&nbsp;All trackers<svg class="ic sm" aria-hidden="true">'
    '<use href="#i-down"/></svg></span><span class="sel">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>Filters'
    '</span><span class="sel">Sort: Updated<svg class="ic sm" aria-hidden="true">'
    '<use href="#i-down"/></svg></span><span class="st planned">'
    '<i class="sd"></i>Planned</span></div></div>'
)
BLOCK = (
    '<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;'
    'justify-content:center;gap:8px;padding:0 28px 80px">'
    '<span style="color:var(--red)"><svg class="ic" aria-hidden="true">'
    '<use href="#i-x"/></svg></span><b style="font-weight:500;font-size:15px;'
    'color:var(--t1)">Can’t reach the tracker</b><span class="t3" '
    'style="max-width:460px">The tracker did not answer. Your issues are not '
    'changed. Orbyn tries again when you press Retry.</span>'
    '<div style="display:flex;gap:6px;margin-top:6px">'
    '<span class="btn"><svg class="ic sm" aria-hidden="true">'
    '<use href="#i-refresh"/></svg>Retry</span><span class="ghost">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>'
    'Copy details</span></div></div>'
)
BLOCK_TITLE = ('<b style="font-weight:500;font-size:15px;color:var(--t1)">'
               'Can’t reach the tracker</b>')
BLOCK_BODY = ('<span class="t3" style="max-width:460px">The tracker did not '
              'answer. Your issues are not changed. Orbyn tries again when you '
              'press Retry.</span>')
BLOCK_TITLE_ALL = ('<b style="font-weight:500;font-size:15px;color:var(--t1)">'
                   'GitHub can’t be reached</b>')
BLOCK_BODY_ALL = ('<span class="t3" style="max-width:460px">GitHub did not '
                  'answer. Your issues are not changed.</span>')
BLOCK_TITLE_SEVERAL = ('<b style="font-weight:500;font-size:15px;color:var(--t1)">'
                       'Can’t reach 2 trackers</b>')
BLOCK_BODY_SEVERAL = (
    '<span class="t3" style="max-width:460px;display:flex;flex-direction:column;'
    'gap:2px"><span>GitHub: GitHub asked us to slow down. Try again in a minute.'
    '</span><span>Linear: Linear did not answer.</span>'
    '<span>Your issues are not changed.</span></span>'
)
SEARCH_PH = '<span class="fph">Search issues</span>'
SEARCH_TYPED = '<span class="v">login</span>'
FILTERS = ('<span class="sel"><svg class="ic sm" aria-hidden="true">'
           '<use href="#i-sliders"/></svg>Filters</span>')
FILTERS_ACTIVE = ('<span class="sel"><svg class="ic sm" aria-hidden="true">'
                  '<use href="#i-sliders"/></svg>Filters · 1</span>')
NARROW_PAD_OLD = 'padding:0 28px 80px'
NARROW_PAD_NEW = 'padding:0 20px 80px'
NARROW_BUTTONS_OLD = '<div style="display:flex;gap:6px;margin-top:6px">'
NARROW_BUTTONS_NEW = ('<div style="display:flex;flex-direction:column;gap:6px;'
                      'margin-top:6px;width:100%">')
NARROW_BTN_OLD = '<span class="btn">'
NARROW_BTN_NEW = '<span class="btn" style="width:100%;justify-content:center">'
NARROW_GHOST_OLD = '<span class="ghost">'
NARROW_GHOST_NEW = ('<span class="ghost" style="width:100%;'
                    'justify-content:center">')

PHONE_SOURCE_SID = 't3gap-issues-phone'
PHONE_HEAD = (
    '<div class="stage"><div class="phonepair"><div class="phone app">'
    '<div class="top"><span>9:41</span><span>●●●</span></div>'
    '<div class="ttl" style="font-size:19px">Issues</div>'
)
PHONE_PILLS = (
    '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">'
    '<span class="pill on">Open · –</span><span class="pill">Closed · –</span>'
    '<span class="pill">All</span></div>'
)
PHONE_TAIL = '</div></div></div>'

GROUP = 'Issues'
GROUP_H = '<p class="group-h">%s</p>' % GROUP
GROUP_ADD = GROUP_H + '\n  '
LABEL = 'Planned'
LABEL_SPAN = '<span class="sbb-label">%s</span>' % LABEL

P2_SPECS = (
    {
        'sid': 'issues-list-failed-all',
        'title': 'Issues: every tracker failed',
        'caption': (
            "Planned. When every selected tracker answers with a failure and no "
            "issues came back, the page draws this block instead of 'No open "
            "issues'. It is the Can't reach block (t3gap-issues-error) with the "
            "service's own message in place of 'The tracker did not answer.'. "
            "The message is shown verbatim; 'Your issues are not changed.' is "
            "Orbyn's. Retry reloads the whole list; Copy details copies the "
            "tracker and message lines. " + PIN + "."
        ),
    },
    {
        'sid': 'issues-list-failed-all-several',
        'title': 'Issues: several trackers failed',
        'caption': (
            "Planned. Several failures list one line per tracker, the service "
            "message verbatim, each line naming its tracker. The title counts "
            "the trackers that did not answer. 'Your issues are not changed.' "
            "is Orbyn's, after the last line. Retry reloads the whole list; "
            "Copy details copies every line. " + PIN + "."
        ),
    },
    {
        'sid': 'issues-list-failed-filtered',
        'title': 'Issues: failed with a filter active',
        'caption': (
            "Planned. Failure wins over a filter: the search and filters stay "
            "visible so they can be cleared, and the page never says 'No issue "
            "matches' when the list could not be read. If only some trackers "
            "failed and the filter leaves no rows, the strips stay above 'No "
            "issue matches' (issues-list-failed-github). " + PIN + "."
        ),
    },
    {
        'sid': 'issues-list-failed-narrow',
        'title': 'Issues: failed, narrow',
        'caption': (
            "Planned. The 390 px frame shows the failed block with Retry and "
            "Copy details stacked full width, Retry first. Below 480 px the "
            "strip variant wraps its text and moves Retry under it, left "
            "aligned, so the tracker and message stay readable. " + PIN + "."
        ),
    },
)
P2_ORDER = tuple(spec['sid'] for spec in P2_SPECS)
P2_TITLES = {spec['sid']: spec['title'] for spec in P2_SPECS}
P2_LINKS = {spec['sid']: '<a href="#%s">%s</a>' % (spec['sid'], spec['title'])
            for spec in P2_SPECS}

EXISTING_P2 = [
    's-x-maint-requests',
    's-x-maint-requests-empty',
    's-x-maint-requests-error',
    's-x-maint-process-paused',
    's-x-maint-pause-failed',
    'editor-comment-peek',
    'editor-comment-peek-stale',
    'editor-comment-peek-flip',
    'editor-comment-peek-narrow',
    'add-project-new-options',
    'add-project-new-publish',
    'add-project-new-no-host',
    't3gap-issue-detail-reopened',
    'device-input-android-touch',
    'device-input-android-type',
    'device-input-android-type-refused',
    'device-setup-node-missing',
    'device-tools-appearance-android',
    'new-thread-naming-branch',
    'multirepo-pr-watch-read-failed',
    'host-picker-sign-out',
]
EXISTING_GROUPS = [
    'Settings · Maintenance (continued)',
    'Editor: the comment peek card',
    'Add a project: icon and publish at creation',
    'Issues (continued)',
    'Devices (continued)',
    'New thread (continued)',
    'Multiple repositories',
    'Settings',
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 21
P2_SECTIONS_AFTER = 25
P2_GROUPS_BEFORE = 8
P2_GROUPS_AFTER = 9
P1_GROWTH_LIMIT = 3_000
P2_GROWTH_LIMIT = 30_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000
NOTE_OPEN = '<p class="note">'

# ------------------------------------------------------------------------------------------------ constants
assert PIN == 'Pass 249 (app origin/main 981f6414)'
assert PIN.count('981f6414') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert PIN.count('Pass') == 1

assert len(P1_SIDS) == 5 and len(set(P1_SIDS)) == 5
assert len(P1_TRACKERS) == 5 and len(P1_EXTRAS) == 5
assert P1_SIDS[0] == 'issues-list-failed-github'
assert P1_SIDS[-1] == 'issues-list-failed-linear'
assert all(sid.startswith('issues-list-failed-') for sid in P1_SIDS)
assert len(P1_OLD_CAPS) == 5 and len(P1_NEW_CAPS) == 5
assert all(cap.count(PIN) == 0 for cap in P1_OLD_CAPS.values())
for _sid, _cap in P1_NEW_CAPS.items():
    assert _cap == P1_OLD_CAPS[_sid] + P1_SENTENCE + ' ' + PIN + '.'
    assert _cap.count(PIN) == 1, _sid
    assert _cap.endswith(' ' + PIN + '.'), _sid
    assert _cap.count(P1_SENTENCE) == 1, _sid
    assert '\n' not in _cap and '\r' not in _cap, _sid
    assert '<' not in _cap and '>' not in _cap, _sid
assert P1_SENTENCE == ' Each strip has its own Retry; it reloads the whole list.'
assert P1_SENTENCE.count('Retry') == 1
assert P1_OLD_CAPS['issues-list-failed-github'].count('GitHub can’t be reached') == 1
assert P1_OLD_CAPS['issues-list-failed-gitlab'].count('GitLab can’t be reached') == 1
assert P1_OLD_CAPS['issues-list-failed-azure'].count(
    'Azure DevOps can’t be reached') == 1
assert P1_OLD_CAPS['issues-list-failed-forgejo'].count(
    'Forgejo can’t be reached') == 1
assert P1_OLD_CAPS['issues-list-failed-linear'].count(
    'Linear can’t be reached') == 1

assert BANNER_OPEN.count('style="') == 1
assert BANNER_OPEN_NEW == BANNER_OPEN.replace(
    'style="', 'style="display:flex;justify-content:space-between;', 1)
assert 'display:flex;justify-content:space-between;' in BANNER_OPEN_NEW
assert BANNER_TAIL.count('<span class="st planned"') == 1
assert BANNER_TAIL.endswith('</div>')
assert BANNER_TAIL_NEW == BANNER_TAIL[:-len('</div>')] + RETRY_GHOST + '</div>'
assert BANNER_TAIL_NEW.count(RETRY_GHOST) == 1
assert RETRY_GHOST.count('class="ghost"') == 1
assert RETRY_GHOST.count('href="#i-refresh"') == 1
assert RETRY_GHOST.endswith('>Retry</span>')
assert BANNER_TAIL_NEW.count('class="ghost"') == 1

assert SOURCE_SID == 't3gap-issues-error'
assert SOURCE_TITLE == 'Issues: trackers unreachable'
assert SOURCE_UPDATE in SOURCE_HEADER
assert SOURCE_HEADER.count('>Issues<') == 1
assert SOURCE_TOOLBAR.count('<span class="pill on">Open · –</span>') == 1
assert SOURCE_TOOLBAR.count('<span class="pill">Closed · –</span>') == 1
assert SOURCE_TOOLBAR.count('All trackers') == 1
assert SOURCE_TOOLBAR.count('>Filters<') == 1
assert SOURCE_TOOLBAR.count(SEARCH_PH) == 1
assert FILTERS in SOURCE_TOOLBAR
assert SOURCE_TOOLBAR.count('Sort: Updated') == 1
assert BLOCK.count(BLOCK_TITLE) == 1
assert BLOCK.count(BLOCK_BODY) == 1
assert BLOCK.count('<span class="btn">') == 1
assert BLOCK.count('<span class="ghost">') == 1
assert BLOCK.count('href="#i-x"') == 1
assert BLOCK.count('href="#i-refresh"') == 1
assert BLOCK.count('href="#i-copy"') == 1
assert BLOCK_TITLE_ALL.count('GitHub can’t be reached') == 1
assert BLOCK_BODY_ALL.count('GitHub did not answer. Your issues are not changed.') == 1
assert BLOCK_TITLE_SEVERAL.count('Can’t reach 2 trackers') == 1
assert BLOCK_BODY_SEVERAL.count('GitHub: GitHub asked us to slow down.') == 1
assert BLOCK_BODY_SEVERAL.count('Linear: Linear did not answer.') == 1
assert BLOCK_BODY_SEVERAL.count('Your issues are not changed.') == 1
assert BLOCK_BODY_SEVERAL.index('GitHub:') < BLOCK_BODY_SEVERAL.index('Linear:')
assert BLOCK_BODY_SEVERAL.index('Linear:') < BLOCK_BODY_SEVERAL.index(
    'Your issues are not changed.')
assert SEARCH_PH != SEARCH_TYPED and 'login' in SEARCH_TYPED
assert FILTERS_ACTIVE.count('Filters · 1') == 1
assert FILTERS_ACTIVE.count('i-sliders') == 1
assert NARROW_BUTTONS_OLD in BLOCK
assert NARROW_PAD_OLD in BLOCK
assert NARROW_BTN_OLD in BLOCK and NARROW_GHOST_OLD in BLOCK

assert PHONE_SOURCE_SID == 't3gap-issues-phone'
assert PHONE_HEAD.startswith('<div class="stage"><div class="phonepair">')
assert PHONE_HEAD.count('<div class="phone app">') == 1
assert PHONE_HEAD.endswith('>Issues</div>')
assert PHONE_PILLS.count('Open · –') == 1 and PHONE_PILLS.count('Closed · –') == 1
assert PHONE_TAIL == '</div></div></div>'

assert len(EXISTING_P2) == P2_SECTIONS_BEFORE
assert len(set(EXISTING_P2)) == P2_SECTIONS_BEFORE
assert len(EXISTING_GROUPS) == P2_GROUPS_BEFORE
assert EXISTING_GROUPS[-1] == 'Settings'
assert GROUP == 'Issues' and GROUP not in EXISTING_GROUPS
assert GROUP_ADD == '<p class="group-h">Issues</p>\n  '
assert len(P2_ORDER) == 4 and len(set(P2_ORDER)) == 4
assert not set(P2_ORDER) & set(EXISTING_P2)
assert P2_SECTIONS_AFTER == P2_SECTIONS_BEFORE + 4
assert P2_GROUPS_AFTER == P2_GROUPS_BEFORE + 1
for _spec in P2_SPECS:
    assert _spec['title'] == P2_TITLES[_spec['sid']]
    assert '<' not in _spec['title'] and '>' not in _spec['title']
    assert _spec['caption'].startswith('Planned.'), _spec['sid']
    assert _spec['caption'].endswith(' ' + PIN + '.'), _spec['sid']
    assert _spec['caption'].count(PIN) == 1, _spec['sid']
    assert '\n' not in _spec['caption'] and '\r' not in _spec['caption']
    assert '<' not in _spec['caption'] and '>' not in _spec['caption']
    assert P2_LINKS[_spec['sid']].count(PIN) == 0
assert 'Planned' not in P2_LINKS['issues-list-failed-all']
assert P1_GROWTH_LIMIT == 3_000 and P2_GROWTH_LIMIT == 30_000

# ------------------------------------------------------------------------------------------------ arguments
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')


def arg(name):
    if name not in sys.argv:
        return None
    at = sys.argv.index(name)
    assert at + 1 < len(sys.argv), name
    return sys.argv[at + 1]


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert READ1 != READ2, 'page 1 and page 2 are the same path'
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
    assert WRITE1 != WRITE2, 'page 1 and page 2 are the same output path'


# ------------------------------------------------------------------------------------------------ helpers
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


def blen(s):
    return len(s.encode('utf-8'))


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


def caption_of(sec):
    m = re.search(r'<h2>.*?</h2><p>(.*?)</p>', sec, re.S)
    assert m, 'caption not found'
    cap = m.group(1)
    assert cap and '<' not in cap and '>' not in cap
    return cap


def missing(page, sid, cap, what, wanted, found, want=1):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted (%d): %s' % (want, wanted))
    print('found: %d' % found)
    if cap:
        print('caption: %s' % cap)
    sys.exit(1)


def need(s, old, what, page, sid, cap=None, want=1):
    found = s.count(old)
    if found != want:
        missing(page, sid, cap, what, old, found, want)
    return found


def source_stage(sec, sid, cap):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    need(sec, '<div class="stage">', 'stage opening', 'page 1', sid, cap)
    at = sec.index('<div class="stage">')
    stage = sec[at:sec.rindex('</section>')]
    if not (stage.startswith('<div class="stage">') and stage.endswith('</div>')):
        missing('page 1', sid, cap, 'stage bounds', '', 0)
    if stage.count('<div class="stage">') != 1:
        missing('page 1', sid, cap, 'one stage', '<div class="stage">',
                stage.count('<div class="stage">'))
    if stage.count(' id="') != 0:
        missing('page 1', sid, cap, 'stage has no id', ' id="', 0)
    if '<section' in stage:
        missing('page 1', sid, cap, 'stage has no section', '<section', 0)
    assert imbalance(stage) == (0, 0), (sid, imbalance(stage))
    return stage


def outside_chunks(text, sections):
    spans = []
    for sid, sec in sections.items():
        assert text.count(sec) == 1, (sid, 'outside check section count',
                                      text.count(sec))
        start = text.index(sec)
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


# ------------------------------------------------------------------------------------------------ page 1, read
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
page1_ids = section_ids(page1_before)
assert len(page1_ids) == P1_SECTIONS, (len(page1_ids), P1_SECTIONS)
assert len(set(page1_ids)) == P1_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
assert page1_len < PAGE1_LIMIT, page1_len
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
P1 = page2.read_sections(page1_before)
assert list(P1) == page1_ids, 'page 1 sections are not in document order'
for sid in P1_SIDS:
    assert sid in P1, sid
    assert page1_ids.count(sid) == 1, sid
assert SOURCE_SID in P1, SOURCE_SID
assert PHONE_SOURCE_SID in P1, PHONE_SOURCE_SID

SOURCE_SEC = P1[SOURCE_SID]
SOURCE_CAP = caption_of(SOURCE_SEC)
assert SOURCE_CAP.startswith('Beta. '), SOURCE_CAP[:40]
SOURCE_STAGE = source_stage(SOURCE_SEC, SOURCE_SID, SOURCE_CAP)
need(SOURCE_SEC, '<h2>%s<span class="sbb-label">Beta</span></h2>'
     % SOURCE_TITLE, 'source h2', 'page 1', SOURCE_SID, SOURCE_CAP)

PHONE_SEC = P1[PHONE_SOURCE_SID]
PHONE_CAP = caption_of(PHONE_SEC)
PHONE_STAGE = source_stage(PHONE_SEC, PHONE_SOURCE_SID, PHONE_CAP)
need(PHONE_STAGE, PHONE_HEAD, 'phone shell head', 'page 1',
     PHONE_SOURCE_SID, PHONE_CAP)
need(PHONE_STAGE, '<span class="pill on">Open · 6</span>', 'phone open pill',
     'page 1', PHONE_SOURCE_SID, PHONE_CAP)
need(PHONE_STAGE, '<span class="pill">Closed · 14</span>', 'phone closed pill',
     'page 1', PHONE_SOURCE_SID, PHONE_CAP)
assert '.phone{width:390px' in page1_before

# ------------------------------------------------------------------------------------------------ page 1, edit
def p1_reverse(sid, sec):
    new_cap = P1_NEW_CAPS[sid]
    old_cap = P1_OLD_CAPS[sid]
    rev = sub1(sec, '<p>%s</p>' % new_cap, '<p>%s</p>' % old_cap,
               'reverse page 1 %s caption' % sid)
    rev = sub1(rev, BANNER_OPEN_NEW, BANNER_OPEN,
               'reverse page 1 %s banner open' % sid)
    rev = sub1(rev, BANNER_TAIL_NEW, BANNER_TAIL,
               'reverse page 1 %s banner tail' % sid)
    return rev


def p1_verify(sid, sec):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1 and sec.count('</section>') == 1, sid
    assert sec.count(' id="') == 1, (sid, 'section ids', sec.count(' id="'))
    assert sec.count('<span class="sbb-label">Planned</span>') == 1, sid
    assert sec.count(PIN) == 1, (sid, 'pin count', sec.count(PIN))
    assert caption_of(sec) == P1_NEW_CAPS[sid], (sid, 'caption')
    assert sec.count(BANNER_OPEN_NEW) == 1, (sid, 'new banner open')
    assert sec.count(BANNER_TAIL_NEW) == 1, (sid, 'new banner tail')
    assert sec.count(RETRY_GHOST) == 1, (sid, 'Retry ghost')
    assert sec.count(BANNER_OPEN) == 0, (sid, 'old banner open')
    assert sec.count(BANNER_TAIL) == 0, (sid, 'old banner tail')
    assert sec.count('class="ghost"') == 1, (sid, 'ghost count')
    assert sec.count('href="#i-refresh"') == 2, (sid, 'refresh icons')
    assert sec.count('>Retry<') == 1, (sid, 'Retry text')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    assert p1_reverse(sid, sec) != sec


def p1_edit(sid, sec):
    cap = caption_of(sec)
    old_cap = P1_OLD_CAPS[sid]
    new_cap = P1_NEW_CAPS[sid]
    if cap != old_cap:
        missing('page 1', sid, cap, 'whole old caption', old_cap,
                sec.count('<p>%s</p>' % old_cap))
    need(sec, BANNER_OPEN, 'strip banner open', 'page 1', sid, cap)
    need(sec, BANNER_TAIL, 'strip banner tail', 'page 1', sid, cap)
    need(sec, '<span class="st planned" style="margin-left:0">'
         '<i class="sd"></i>Planned</span>', 'strip Planned chip',
         'page 1', sid, cap)
    for bad, what in ((BANNER_OPEN_NEW, 'new banner open before edit'),
                      (BANNER_TAIL_NEW, 'new banner tail before edit'),
                      (RETRY_GHOST, 'Retry before edit')):
        n = sec.count(bad)
        if n != 0:
            missing('page 1', sid, cap, what, '0', n)
    if PIN in sec:
        missing('page 1', sid, cap, 'pin before edit', '0', sec.count(PIN))

    out = sub1(sec, BANNER_OPEN, BANNER_OPEN_NEW,
               'page 1 %s banner open' % sid)
    out = sub1(out, BANNER_TAIL, BANNER_TAIL_NEW,
               'page 1 %s banner tail' % sid)
    out = sub1(out, '<p>%s</p>' % cap, '<p>%s</p>' % new_cap,
               'page 1 %s caption' % sid)
    p1_verify(sid, out)
    assert p1_reverse(sid, out) == sec, (
        sid, 'section changed beyond the strip Retry and caption')
    return out


P1_APPLIED = {}
P1_CHANGED = {}
page1_after = page1_before
for _sid in P1_SIDS:
    _sec = P1[_sid]
    assert _sec.startswith('<section id="%s">' % _sid), _sid
    if PIN in _sec:
        p1_verify(_sid, _sec)
        assert p1_edit(_sid, p1_reverse(_sid, _sec)) == _sec, (
            _sid, 'the applied section is not the exact edit of the original')
        P1_APPLIED[_sid] = True
    else:
        _new = p1_edit(_sid, _sec)
        P1_CHANGED[_sid] = (_sec, _new)
        page1_after = sub1(page1_after, _sec, _new, 'page 1 %s' % _sid)
        P1_APPLIED[_sid] = False

assert page1_before.count(PIN) == sum(P1_APPLIED.values()), (
    page1_before.count(PIN), P1_APPLIED)
assert page1_after.count(PIN) == 5, page1_after.count(PIN)
assert section_ids(page1_after) == page1_ids, 'page 1 section ids or order changed'
assert page1_after.count('<section id=') == P1_SECTIONS
assert page1_after.count('</section>') == P1_SECTIONS
assert page1_after.count('<a href="#') == page1_before.count('<a href="#')
assert page1_after.count('<p class="note">') == page1_before.count('<p class="note">')
assert page1_before.count('\n') == page1_after.count('\n'), (
    'page 1 newline count changed')
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)

if P1_CHANGED:
    new_secs = {sid: page2.read_sections(page1_after)[sid] for sid in P1_SIDS}
    reverted = page1_after
    for sid, (old_sec, new_sec) in P1_CHANGED.items():
        reverted = sub1(reverted, new_sec, old_sec, 'reverse page 1 ' + sid)
    assert reverted == page1_before, (
        'page 1 changed outside the five failed strips')
    old_secs = {sid: P1[sid] for sid in P1_SIDS}
    assert outside_chunks(page1_after, new_secs) == outside_chunks(
        page1_before, old_secs), 'page 1 bytes outside the five sections changed'

for _sid in P1_SIDS:
    assert page1_after.count('href="#%s"' % _sid) == page1_before.count(
        'href="#%s"' % _sid)

P1_NET = sum(blen(P1_NEW_CAPS[sid]) - blen(P1_OLD_CAPS[sid])
             + blen(BANNER_OPEN_NEW) - blen(BANNER_OPEN)
             + blen(BANNER_TAIL_NEW) - blen(BANNER_TAIL)
             for sid in P1_SIDS)
assert P1_NET == 1185, P1_NET
page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
assert page1_delta == sum(blen(new) - blen(old)
                          for old, new in P1_CHANGED.values()), (
    page1_delta, P1_CHANGED.keys())
assert 0 <= page1_delta < P1_GROWTH_LIMIT, page1_delta
assert page1_after_len < PAGE1_LIMIT, page1_after_len
page1_after_sha = sha256(page1_after_bytes)

# ------------------------------------------------------------------------------------------------ page 2 stages
def build_stages(src_stage, phone_stage):
    need(src_stage, SOURCE_UPDATE, 'source Updated line', 'page 1', SOURCE_SID,
         SOURCE_CAP)
    need(src_stage, SOURCE_HEADER, 'source header', 'page 1', SOURCE_SID,
         SOURCE_CAP)
    need(src_stage, SOURCE_TOOLBAR, 'source toolbar', 'page 1', SOURCE_SID,
         SOURCE_CAP)
    need(src_stage, BLOCK, 'source Can’t reach block', 'page 1', SOURCE_SID,
         SOURCE_CAP)
    need(src_stage, '<aside class="side">', 'source sidebar', 'page 1',
         SOURCE_SID, SOURCE_CAP)
    need(src_stage, '<h3>Issues</h3>', 'source Issues header', 'page 1',
         SOURCE_SID, SOURCE_CAP)
    need(src_stage, '<div class="tbx">', 'source toolbar wrapper', 'page 1',
         SOURCE_SID, SOURCE_CAP)
    assert src_stage.count(' id="') == 0
    assert src_stage.count('<section') == 0
    assert imbalance(src_stage) == (0, 0), imbalance(src_stage)

    base = sub1(src_stage, SOURCE_UPDATE, '', 'remove the Updated line')
    assert base == src_stage.replace(SOURCE_UPDATE, '', 1)
    assert SOURCE_UPDATE not in base
    assert base.count(SOURCE_HEADER.replace(SOURCE_UPDATE, '')) == 1
    assert base.count(SOURCE_TOOLBAR) == 1
    assert base.count(BLOCK) == 1
    assert imbalance(base) == (0, 0), imbalance(base)

    block_all = sub1(BLOCK, BLOCK_TITLE, BLOCK_TITLE_ALL, 'failed-all title')
    block_all = sub1(block_all, BLOCK_BODY, BLOCK_BODY_ALL, 'failed-all body')
    assert block_all.count(BLOCK_TITLE_ALL) == 1
    assert block_all.count(BLOCK_BODY_ALL) == 1
    assert block_all.count('GitHub did not answer. Your issues are not changed.') == 1
    assert block_all.count('<span class="btn">') == 1
    assert block_all.count('<span class="ghost">') == 1
    assert imbalance(block_all) == (0, 0), imbalance(block_all)

    block_several = sub1(BLOCK, BLOCK_TITLE, BLOCK_TITLE_SEVERAL,
                         'failed-several title')
    block_several = sub1(block_several, BLOCK_BODY, BLOCK_BODY_SEVERAL,
                         'failed-several body')
    assert block_several.count(BLOCK_TITLE_SEVERAL) == 1
    assert block_several.count(BLOCK_BODY_SEVERAL) == 1
    assert block_several.count('GitHub: GitHub asked us to slow down.') == 1
    assert block_several.count('Linear: Linear did not answer.') == 1
    assert block_several.count('Your issues are not changed.') == 1
    assert block_several.index('GitHub:') < block_several.index('Linear:')
    assert block_several.index('Linear:') < block_several.index(
        'Your issues are not changed.')
    assert imbalance(block_several) == (0, 0), imbalance(block_several)

    stage_all = sub1(base, BLOCK, block_all, 'failed-all block')
    assert stage_all.count(block_all) == 1
    assert stage_all.count(SOURCE_UPDATE) == 0
    assert stage_all.count('Updated 2 min ago') == 0
    assert stage_all.count('Sort: Updated') == 1
    assert stage_all.count('<span class="pill on">Open · –</span>') == 1
    assert stage_all.count('<span class="pill">Closed · –</span>') == 1
    assert stage_all.count('All trackers') == 1
    assert stage_all.count(' href="#i-copy"') == 1
    assert stage_all.count(' href="#i-refresh"') >= 2
    assert stage_all.count(' href="#i-x"') == 1
    assert stage_all.count(BLOCK) == 0
    assert stage_all.count(' id="') == 0
    assert imbalance(stage_all) == (0, 0), imbalance(stage_all)

    stage_several = sub1(base, BLOCK, block_several, 'failed-several block')
    assert stage_several.count(block_several) == 1
    assert stage_several.count('Can’t reach 2 trackers') == 1
    assert stage_several.count('GitHub: GitHub asked us to slow down.') == 1
    assert stage_several.count('Linear: Linear did not answer.') == 1
    assert stage_several.count('Your issues are not changed.') == 1
    assert stage_several.count('All trackers') == 1
    assert stage_several.count(SOURCE_UPDATE) == 0
    assert stage_several.count('Updated 2 min ago') == 0
    assert stage_several.count(' id="') == 0
    assert imbalance(stage_several) == (0, 0), imbalance(stage_several)

    stage_filtered = sub1(stage_all, SEARCH_PH, SEARCH_TYPED,
                          'filtered search text')
    stage_filtered = sub1(stage_filtered, FILTERS, FILTERS_ACTIVE,
                          'filtered Filters count')
    assert stage_filtered.count(SEARCH_TYPED) == 1
    assert stage_filtered.count(SEARCH_PH) == 0
    assert stage_filtered.count(FILTERS_ACTIVE) == 1
    assert stage_filtered.count('>Filters<') == 0
    assert stage_filtered.count('All trackers') == 1
    assert stage_filtered.count(block_all) == 1
    assert stage_filtered.count('GitHub can’t be reached') == 1
    assert 'No issue matches' not in stage_filtered
    assert stage_filtered.count(' id="') == 0
    assert imbalance(stage_filtered) == (0, 0), imbalance(stage_filtered)

    need(phone_stage, PHONE_HEAD, 'phone shell head', 'page 1',
         PHONE_SOURCE_SID, PHONE_CAP)
    block_narrow = sub1(block_all, NARROW_PAD_OLD, NARROW_PAD_NEW,
                        'narrow block padding')
    block_narrow = sub1(block_narrow, NARROW_BUTTONS_OLD, NARROW_BUTTONS_NEW,
                        'narrow stacked buttons')
    block_narrow = sub1(block_narrow, NARROW_BTN_OLD, NARROW_BTN_NEW,
                        'narrow Retry full width')
    block_narrow = sub1(block_narrow, NARROW_GHOST_OLD, NARROW_GHOST_NEW,
                        'narrow Copy details full width')
    assert block_narrow.count(NARROW_BUTTONS_NEW) == 1
    assert block_narrow.count(NARROW_BTN_NEW) == 1
    assert block_narrow.count(NARROW_GHOST_NEW) == 1
    assert block_narrow.index('>Retry</span>') < block_narrow.index(
        '>Copy details</span>')
    assert block_narrow.count('flex-direction:column') >= 1
    assert imbalance(block_narrow) == (0, 0), imbalance(block_narrow)
    stage_narrow = PHONE_HEAD + PHONE_PILLS + block_narrow + PHONE_TAIL
    assert stage_narrow.startswith('<div class="stage"><div class="phonepair">')
    assert stage_narrow.endswith('</div></div></div>')
    assert stage_narrow.count('<div class="stage">') == 1
    assert stage_narrow.count('<div class="phone app">') == 1
    assert stage_narrow.count('<div class="phonepair">') == 1
    assert stage_narrow.count('Open · –') == 1
    assert stage_narrow.count('Closed · –') == 1
    assert stage_narrow.count('GitHub can’t be reached') == 1
    assert stage_narrow.count('GitHub did not answer. Your issues are not changed.') == 1
    assert stage_narrow.count('>Retry</span>') == 1
    assert stage_narrow.count('>Copy details</span>') == 1
    assert stage_narrow.count(' id="') == 0
    assert imbalance(stage_narrow) == (0, 0), imbalance(stage_narrow)

    return {
        'issues-list-failed-all': stage_all,
        'issues-list-failed-all-several': stage_several,
        'issues-list-failed-filtered': stage_filtered,
        'issues-list-failed-narrow': stage_narrow,
    }


STAGES = build_stages(SOURCE_STAGE, PHONE_STAGE)


def build_section(spec, stage):
    sid = spec['sid']
    section = ('<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>'
               % (sid, spec['title'], LABEL_SPAN, spec['caption'], stage))
    assert section.startswith('<section id="%s"><h2>%s%s</h2><p>'
                              % (sid, spec['title'], LABEL_SPAN))
    assert section.endswith('</section>')
    assert section.count('<section') == 1 and section.count('</section>') == 1
    assert section.count(' id="') == 1
    assert re.findall(r'sbb-label">([^<]*)</span>', section) == [LABEL]
    assert section.count(PIN) == 1, (sid, section.count(PIN))
    assert section.count(spec['caption']) == 1
    assert section.index(stage) == section.index('</p>') + len('</p>')
    assert imbalance(section) == (0, 0), (sid, imbalance(section))
    assert section.count(' id="%s"' % sid) == 1
    return section


NEW_SECTIONS = {spec['sid']: build_section(spec, STAGES[spec['sid']])
                for spec in P2_SPECS}
NEW_IDS = {sid: re.findall(r'\bid="([^"]+)"', sec)
           for sid, sec in NEW_SECTIONS.items()}
for _sid, _ids in NEW_IDS.items():
    assert _ids == [_sid], (_sid, _ids)
assert len(set(P2_ORDER)) == 4

# ------------------------------------------------------------------------------------------------ icon symbols
USED_ICONS = sorted({ref for sid in P2_ORDER
                     for ref in re.findall(r'href="#(i-[^"]+)"',
                                           NEW_SECTIONS[sid])})
assert USED_ICONS, 'the new sections use no icons'
assert 'i-refresh' in USED_ICONS and 'i-copy' in USED_ICONS
assert 'i-x' in USED_ICONS


def ensure_icons(text, page1, refs):
    defined = set(re.findall(r'<symbol[^>]*\bid="(i-[^"]+)"', text))
    missing = [ref for ref in refs if ref not in defined]
    added = []
    if missing:
        add = ''
        for ref in missing:
            m = re.search(r'<symbol id="%s".*?</symbol>' % re.escape(ref),
                          page1, re.S)
            assert m, 'page 1 has no icon symbol #%s' % ref
            add += m.group(0)
            added.append(ref)
        at = text.rindex('</symbol>')
        close = text.index('</svg>', at)
        text = text[:close] + add + text[close:]
    for ref in refs:
        n = text.count('id="%s"' % ref)
        if n != 1:
            print('page 2 icon symbol #%s is defined %d times' % (ref, n))
            sys.exit(1)
    return text, added


page2_original = read_text(READ2)
page2_original_bytes = page2_original.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_original_bytes, 'page 2 did not read back byte for byte'
page2_sha_original = sha256(page2_original_bytes)
page2_len_original = len(page2_original_bytes)
assert page2_original.startswith(page2.SKELETON_HEAD), (
    'page 2 does not start with the skeleton')
assert page2_original.endswith(page2.SKELETON_TAIL), (
    'page 2 does not end with the skeleton')
assert not page2_original.endswith('\n'), 'page 2 has a trailing newline after </html>'
assert page2_original.count('<!doctype html>') == 1
assert page2_original.count('</body></html>') == 1
assert imbalance(page2_original) == (0, 0), imbalance(page2_original)
assert page2_len_original < PAGE2_LIMIT, page2_len_original

page2_before, ICONS_ADDED = ensure_icons(page2_original, page1_before,
                                         USED_ICONS)
page2_bytes = page2_before.encode('utf-8')
page2_len = len(page2_bytes)
ICON_BYTES = page2_len - page2_len_original
assert ICON_BYTES >= 0
if ICONS_ADDED:
    print('page 2 icon symbols copied from page 1: %s'
          % ', '.join('#' + ref for ref in ICONS_ADDED))
assert page2_before.startswith(page2.SKELETON_HEAD)
assert page2_before.endswith(page2.SKELETON_TAIL)
assert not page2_before.endswith('\n')
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('</body></html>') == 1
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)

page2_ids_before = section_ids(page2_before)
P2_PRESENT = [sid for sid in P2_ORDER if sid in page2_ids_before]
if P2_PRESENT and len(P2_PRESENT) != 4:
    print('page 2: partial pass-249 state (%s)' % ', '.join(P2_PRESENT))
    sys.exit(1)
P2_APPLIED = len(P2_PRESENT) == 4
if P2_APPLIED:
    assert len(page2_ids_before) == P2_SECTIONS_AFTER, len(page2_ids_before)
    assert page2_ids_before == EXISTING_P2 + list(P2_ORDER), page2_ids_before
    assert page2_before.count(PIN) == 4, page2_before.count(PIN)
else:
    assert len(page2_ids_before) == P2_SECTIONS_BEFORE, len(page2_ids_before)
    assert page2_ids_before == EXISTING_P2, page2_ids_before
    assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert len(set(page2_ids_before)) == len(page2_ids_before), (
    'page 2 section ids are not unique')
assert page2_before.count('<section id=') == len(page2_ids_before)
assert page2_before.count('</section>') == len(page2_ids_before)
assert page2_before.count('<a href="#') == len(page2_ids_before)
assert page2_before.count('<p class="note">') == 1

GROUPS_BEFORE = re.findall(r'<p class="group-h">(.*?)</p>', page2_before)
if P2_APPLIED:
    assert GROUPS_BEFORE == EXISTING_GROUPS + [GROUP], GROUPS_BEFORE
    assert page2_before.count(GROUP_H) == 1
    assert page2_before.count(GROUP_ADD) == 1
    for sid in P2_ORDER:
        assert page2_before.count(P2_LINKS[sid]) == 1, sid
    for sid in EXISTING_P2:
        assert page2_before.count('id="%s"' % sid) == 1, sid
else:
    assert GROUPS_BEFORE == EXISTING_GROUPS, GROUPS_BEFORE
    assert page2_before.count(GROUP_H) == 0
    assert page2_before.count(GROUP_ADD) == 0
    for sid in P2_ORDER:
        assert page2_before.count(P2_LINKS[sid]) == 0, sid

for ref in USED_ICONS:
    assert page2_before.count('id="%s"' % ref) == 1, ref
print('page 2 icons used by the new sections: %d, all present'
      % len(USED_ICONS))
print('page 2 icons used by the new sections: %s'
      % ', '.join('#' + ref for ref in USED_ICONS))

P2_BEFORE = page2.read_sections(page2_before)
if P2_APPLIED:
    for spec in P2_SPECS:
        sid = spec['sid']
        assert P2_BEFORE[sid] == NEW_SECTIONS[sid], (
            sid, 'the applied section is not the built section')
        assert P2_BEFORE[sid].count(PIN) == 1, sid
        assert re.findall(r'sbb-label">([^<]*)</span>', P2_BEFORE[sid]) == [LABEL]
    for sid in EXISTING_P2:
        assert sid in P2_BEFORE, sid
        assert P2_BEFORE[sid].count(PIN) == 0, sid
    NAV_BEFORE = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
    for sid in P2_ORDER:
        assert NAV_BEFORE.count(P2_LINKS[sid]) == 1, sid
    assert (page2_before.index(P2_BEFORE[EXISTING_P2[-1]])
            < page2_before.index(GROUP_H)
            < page2_before.index(P2_BEFORE[P2_ORDER[0]]))
else:
    for sid in EXISTING_P2:
        assert sid in P2_BEFORE, sid
    assert page2_before.count('href="#%s"' % P2_ORDER[0]) == 0

# ------------------------------------------------------------------------------------------------ already applied
P1_ALL_APPLIED = all(P1_APPLIED.values())
if P1_ALL_APPLIED and P2_APPLIED and not ICONS_ADDED:
    assert page1_after == page1_before, 'page 1 changed on a re-run'
    assert page2_before == page2_original, 'page 2 changed on a re-run'
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_original_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len_original, (
        'page 2 size changed on a re-run')
    assert page1_before.count(PIN) == 5, page1_before.count(PIN)
    assert page2_before.count(PIN) == 4, page2_before.count(PIN)
    print('already applied')
    print('page 1 sections: %d (unchanged)' % len(page1_ids))
    print('page 1 changed captions and strips (5): %s' % ', '.join(P1_SIDS))
    print('page 1 pin count: %d (unchanged)' % page1_before.count(PIN))
    print('page 1 bytes: %d (unchanged)' % page1_len)
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(open(READ1, 'rb').read())))
    print('page 2 existing sections: %d (byte-identical)' % len(EXISTING_P2))
    print('page 2 sections: %d (unchanged)' % len(page2_ids_before))
    print('page 2 group: %s (count 1, unchanged)' % GROUP)
    print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
    print('page 2 pin count: %d (unchanged)' % page2_before.count(PIN))
    print('page 2 bytes: %d (unchanged)' % page2_len_original)
    print('page 2 sha256 before/after: %s / %s'
          % (page2_sha_original, sha256(open(READ2, 'rb').read())))
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ page 2, apply
if P2_APPLIED:
    page2_after = page2_before
    p2_changed = False
else:
    page2_after = page2.add_group(GROUP, page2_before)
    assert page2_after != page2_before
    assert page2_after.count(GROUP_ADD) == 1
    assert page2_after.count(GROUP_H) == 1
    assert page2_after.count('href="#%s"' % P2_ORDER[0]) == 0
    for spec in P2_SPECS:
        page2_after = page2.insert_section(
            page2_after, NEW_SECTIONS[spec['sid']], None, spec['title'])
    p2_changed = True

assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
P2_AFTER = page2.read_sections(page2_after)
assert len(P2_AFTER) == P2_SECTIONS_AFTER, len(P2_AFTER)
assert list(P2_AFTER) == EXISTING_P2 + list(P2_ORDER), list(P2_AFTER)
assert len(set(P2_AFTER)) == P2_SECTIONS_AFTER, 'page 2 section ids are not unique'
if p2_changed:
    assert set(P2_AFTER) - set(P2_BEFORE) == set(P2_ORDER)
else:
    assert set(P2_AFTER) == set(P2_BEFORE)
assert not set(P2_AFTER) & set(page1_ids), 'an id is on both pages'
for spec in P2_SPECS:
    sid = spec['sid']
    assert P2_AFTER[sid] == NEW_SECTIONS[sid], sid
    assert P2_AFTER[sid].count(PIN) == 1, sid
    assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[sid]) == [LABEL]
    assert P2_AFTER[sid].count(' id="%s"' % sid) == 1
for sid in EXISTING_P2:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
    assert P2_AFTER[sid].count(PIN) == 0, sid
assert page2_after.count(GROUP_ADD) == 1, page2_after.count(GROUP_ADD)
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count('<section id=') == P2_SECTIONS_AFTER
assert page2_after.count('</section>') == P2_SECTIONS_AFTER
assert page2_after.count(PIN) == 4, page2_after.count(PIN)
assert page2_after.count('<p class="note">') == 1

GROUPS_AFTER = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
assert GROUPS_AFTER == EXISTING_GROUPS + [GROUP], GROUPS_AFTER
assert page2_after.count('<p class="group-h">') == P2_GROUPS_AFTER

NAV_BEFORE = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
NAV_AFTER = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
LINKS = ''.join(P2_LINKS[sid] for sid in P2_ORDER)
if p2_changed:
    assert NAV_AFTER == NAV_BEFORE[:NAV_BEFORE.rindex('</nav>')] + LINKS + '</nav>', (
        'the page 2 TOC changed beyond the four new links')
else:
    assert NAV_AFTER == NAV_BEFORE, 'the page 2 TOC changed without the sections'
assert NAV_AFTER.count('<a href="#') == P2_SECTIONS_AFTER
for sid in P2_ORDER:
    assert page2_after.count(P2_LINKS[sid]) == 1, sid
    assert page2_after.count('href="#%s"' % sid) == 1, sid
    assert page2_after.count('id="%s"' % sid) == 1, sid

assert (page2_after.index(P2_AFTER[EXISTING_P2[-1]])
        < page2_after.index(GROUP_H)
        < page2_after.index(P2_AFTER[P2_ORDER[0]]))
assert page2_after.index(P2_AFTER[P2_ORDER[0]]) + len(
    P2_AFTER[P2_ORDER[0]]) == page2_after.index(P2_AFTER[P2_ORDER[1]])
for i in range(1, len(P2_ORDER)):
    prev = P2_AFTER[P2_ORDER[i - 1]]
    at = page2_after.index(prev) + len(prev)
    assert page2_after[at:at + len(P2_AFTER[P2_ORDER[i]])] == P2_AFTER[P2_ORDER[i]]
assert page2_after.index(P2_AFTER[P2_ORDER[-1]]) + len(
    P2_AFTER[P2_ORDER[-1]]) == page2_after.index(NOTE_OPEN)

if p2_changed:
    stripped = page2_after
    for piece in [NEW_SECTIONS[sid] for sid in P2_ORDER] + [GROUP_ADD, LINKS]:
        assert stripped.count(piece) == 1, piece[:80]
        stripped = stripped.replace(piece, '', 1)
    assert stripped == page2_before, (
        'page 2 changed beyond the group, four sections and four links')
    assert page2_after.startswith(
        page2_before[:page2_before.index('<nav class="toc"')]), 'page 2 head changed'
    assert page2_after.endswith(
        page2_before[page2_before.index(NOTE_OPEN):]), 'page 2 footer changed'

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
page2_delta = page2_after_len - page2_len_original
if p2_changed:
    P2_EXPECTED_DELTA = (sum(blen(NEW_SECTIONS[sid]) for sid in P2_ORDER)
                         + blen(LINKS) + blen(GROUP_ADD) + ICON_BYTES)
else:
    P2_EXPECTED_DELTA = ICON_BYTES
assert page2_delta == P2_EXPECTED_DELTA, (page2_delta, P2_EXPECTED_DELTA)
assert 0 <= page2_delta < P2_GROWTH_LIMIT, page2_delta
assert page2_after_len < PAGE2_LIMIT, page2_after_len
page2_after_sha = sha256(page2_after_bytes)

# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
else:
    if P1_CHANGED:
        write_text(WRITE1, page1_after)
        print('page 1 updated: %s' % WRITE1)
    else:
        print('page 1 already applied: nothing written')
    if p2_changed or ICONS_ADDED:
        write_text(WRITE2, page2_after)
        print('page 2 updated: %s' % WRITE2)
    else:
        print('page 2 already applied: nothing written')

if DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_original_bytes, 'page 2 changed on a dry run'
else:
    if P1_CHANGED:
        with open(WRITE1, 'rb') as f:
            assert f.read() == page1_after_bytes, (
                'page 1 did not write back byte for byte')
    else:
        with open(READ1, 'rb') as f:
            assert f.read() == page1_bytes, 'page 1 changed without being written'
    if p2_changed or ICONS_ADDED:
        with open(WRITE2, 'rb') as f:
            assert f.read() == page2_after_bytes, (
                'page 2 did not write back byte for byte')
    else:
        with open(READ2, 'rb') as f:
            assert f.read() == page2_original_bytes, (
                'page 2 changed without being written')

if DRY:
    assert sha256(open(READ1, 'rb').read()) == page1_sha
    assert sha256(open(READ2, 'rb').read()) == page2_sha_original
else:
    if P1_CHANGED:
        assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
        assert os.path.getsize(WRITE1) == page1_after_len
    else:
        assert sha256(open(READ1, 'rb').read()) == page1_sha
    if p2_changed or ICONS_ADDED:
        assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
        assert os.path.getsize(WRITE2) == page2_after_len
    else:
        assert sha256(open(READ2, 'rb').read()) == page2_sha_original

# ------------------------------------------------------------------------------------------------ report
print('page 1 sections: %d (unchanged)' % len(page1_ids))
print('page 1 changed sections (%d): %s'
      % (len(P1_CHANGED),
         ', '.join(sorted(P1_CHANGED)) if P1_CHANGED else 'none'))
print('page 1 failed strips with a ghost Retry: %d'
      % sum(1 for sid in P1_SIDS
            if RETRY_GHOST in page2.read_sections(page1_after)[sid]))
print('page 1 pin count: %d -> %d (one per changed caption)'
      % (page1_before.count(PIN), page1_after.count(PIN)))
print('page 1 bytes before: %d' % page1_len)
print('page 1 bytes after: %d' % page1_after_len)
print('page 1 bytes delta: %+d (limit < +%d)'
      % (page1_delta, P1_GROWTH_LIMIT))
print('page 1 growth headroom: %d bytes' % (P1_GROWTH_LIMIT - page1_delta))
print('page 1 hard limit: after < %d: %s' % (PAGE1_LIMIT, page1_after_len < PAGE1_LIMIT))
print('page 1 sha256 before: %s' % page1_sha)
print('page 1 sha256 after:  %s' % page1_after_sha)
print('page 2 existing sections: %d (byte-identical)' % len(EXISTING_P2))
print('page 2 sections: %d -> %d (added %d: %s)'
      % (len(page2_ids_before), len(P2_AFTER),
         len(P2_AFTER) - len(page2_ids_before), ', '.join(P2_ORDER)))
print('page 2 group: %s (headings %d -> %d)'
      % (GROUP, len(GROUPS_BEFORE), len(GROUPS_AFTER)))
print('page 2 toc links: %d -> %d (added %d)'
      % (page2_before.count('<a href="#'), page2_after.count('<a href="#'),
         page2_after.count('<a href="#') - page2_before.count('<a href="#')))
print('page 2 pin count: %d -> %d'
      % (page2_before.count(PIN), page2_after.count(PIN)))
print('page 2 duplicated ids from the new sections: 0 (introduced: %s)'
      % ', '.join(P2_ORDER))
print('page 2 icons used by the new sections: %d, all present' % len(USED_ICONS))
print('page 2 bytes before: %d' % page2_len_original)
print('page 2 bytes after: %d' % page2_after_len)
print('page 2 bytes delta: %+d (limit < +%d)'
      % (page2_delta, P2_GROWTH_LIMIT))
print('page 2 growth headroom: %d bytes' % (P2_GROWTH_LIMIT - page2_delta))
print('page 2 hard limit: after < %d: %s' % (PAGE2_LIMIT, page2_after_len < PAGE2_LIMIT))
print('page 2 sha256 before: %s' % page2_sha_original)
print('page 2 sha256 after:  %s' % page2_after_sha)
print('page 2 new sections: %s' % ', '.join(P2_ORDER))
print('page 2 new group and links: %s, one TOC link per section' % GROUP)

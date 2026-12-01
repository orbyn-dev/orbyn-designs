#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 273: the four page-check kind frames draw the row the web now builds.

App pull request #2199 (merge 3dd2f4251, PR commit 5fdcb1f4b "draw what a page
check observed on the Run page row") draws what a page check observed as a list
under its Run page row: web/src/features/crew/runpage/pageEvidence.ts, called by
runExport.ts checkOf() for a finished task only, drawn by RunPage.tsx as a
<ul aria-label="What the page check saw">. Tests: pageEvidence.test.ts (every
line of the four kinds), RunPage.test.tsx "draws a page check's evidence on its
row, an error row as the service wrote it, and nothing for older evidence" and
runExport.test.ts "a page check's evidence in the saved page". The read
(FlowRunCheck.page, PageDetail) has no address, no image and no baseline or
current picture to draw, so the stages drop the address, the screenshot, the
Open image button and the baseline/current pictures.

Frames on artifacts/crew-designs.html (only this file is written):
  pagecheck-preview, pagecheck-a11y, pagecheck-performance, pagecheck-visual:
      Planned -> Beta. Each stage is redrawn as four runs of one check (passed,
      failed, skipped, error) on the pagecheck-skipped row shell, with the lines
      the web draws. Caption rewritten; h2 and table-of-contents link lose
      "(Planned)".
  pagecheck-narrow-window: stays Planned (no test or CSS rule for 640 px); the
      cards are redrawn likewise and the caption says why it stays Planned.
  pagecheck-skipped: Beta, one sentence that is now wrong is replaced.

Every changed caption takes the pin "Pass 273 (app origin/main 3dd2f4251)",
appended once. Every target is read before it is touched; a missing exact string
prints the caption and exits 1 with nothing written. Pages 1 and 2
(artifacts/engineer-designs.html and engineer-designs-2.html) are only read and
must stay byte-identical.

--out-crew PATH, --out-page1 PATH and --out-page2 PATH read (and, for the crew
page, write) those working copies instead of the artifacts. --dry-run exercises
every assertion and writes nothing. A second run prints "already applied" and
writes nothing.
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

PIN = 'Pass 273 (app origin/main 3dd2f4251)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ, RSQ, LDQ, RDQ = '‘', '’', '“', '”'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 39
EXPECTED_CREW_SECTIONS = 663
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}

assert PIN == 'Pass 273 (app origin/main 3dd2f4251)'

# The line the old captions of the five frames start and end with.
OLD_OPEN = 'Planned. The service is built and tested only for the skipped state of this kind'
OLD_OPEN_NARROW = 'Planned. The four new page kinds in a narrow window (640 px'
OLD_END = 'its pictures and skipped sentences are not changed. Pass 267 (app origin/main 481eb4a9a).'
OLD_NOTE = ('Sample data. Three runs of one check, stacked to compare. Each card '
            'is the Checks section of one run page.')
OLD_NOTE_NARROW = 'Sample data. Each card is the Checks section of one run page.'
NEW_NOTE = ('Sample data. Four runs of one check, stacked to compare: passed, '
            'failed, skipped and error. Each card is the Checks and Not '
            'verified sections of one finished run page.')
NEW_NOTE_NARROW = ('Sample data. Each card is the Checks and Not verified '
                   'sections of one finished run page.')
STAGE_TAIL = '</div></div></main></div></div></div>'

# The skipped sentences are the service's own, as pagecheck-skipped draws them.
SKIPPED = {
    'preview': (
        "preview: not run by this version. A preview needs the desktop app's "
        "browser engine, and this device offers none. The decision is made: "
        "the key's serve command serves the page, and an error-level"),
    'accessibility_audit': (
        "accessibility_audit: not run by this version. An accessibility audit "
        "needs the desktop app's browser engine and a rendered page. The "
        "decision is made: our own probe set, no axe, no third-party script."),
    'performance_budget': (
        "performance_budget: not run by this version. A performance budget "
        "needs the desktop app's browser engine, and this device offers none. "
        "The decision is made: the key names the metric and its maximum."),
    'visual_compare': (
        "visual_compare: not run by this version. A visual compare needs the "
        "desktop app's browser engine, and this device offers none. The "
        "decision is made: a protected baseline, 0.1% of pixels, images kept"),
}
LOAD = 'The browser could not load the page.'
TIME = 'The browser ran out of time and was stopped.'

MONO = ('font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;'
        'overflow-wrap:anywhere')


def li_list(lines):
    if not lines:
        return ''
    return ('<ul aria-label="What the page check saw" style="margin:2px 0 0;'
            'padding-left:18px;display:flex;flex-direction:column;gap:3px;'
            'color:var(--t3);font-size:12.5px;line-height:1.45">'
            + ''.join('<li>%s</li>' % x for x in lines) + '</ul>')


ICONS = {
    'pass': '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>',
    'fail': '<svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-x"/></svg>',
    'skipped': '<svg class="ic sm" aria-hidden="true"><use href="#i-minus"/></svg>',
    'error': '<svg class="ic sm" aria-hidden="true" style="color:var(--amber)"><use href="#i-info"/></svg>',
}


def row(outcome, label, seconds, proves, lines=()):
    dur = '0 ms' if outcome == 'skipped' else '%d s' % seconds
    return (
        '<div class="pf-chk">%s<div><b>%s</b> <small style="display:inline">'
        '<span style="%s">%s</span></small><small>no exit code · %s · commit '
        'a41c9e2</small><div class="pf-p"><i>Proves:</i> %s</div>%s</div></div>'
        % (ICONS[outcome], outcome, MONO, label, dur, proves, li_list(lines)))


def card(count, rowhtml, not_verified=None):
    nv = ''
    if not_verified:
        nv = ('<div style="border-top:1px solid var(--line);padding-top:8px;'
              'display:flex;flex-direction:column;gap:4px"><b style="font-weight:'
              '500;color:var(--t1);font-size:13px">Not verified</b><span style='
              '"font-size:12.5px;color:var(--t2);overflow-wrap:anywhere">%s</span></div>'
              % not_verified)
    return ('<div class="pf-sec"><div class="pf-sh"><b>Checks</b><span class='
            '"pf-n">%s</span></div>%s%s</div>' % (count, rowhtml, nv))


def run_cards(kind, proves, check_id, secs, lines_pass, lines_fail, err):
    """Four runs of one check: passed, failed, skipped, error."""
    label = '%s: %s' % (kind, check_id)
    errlabel = '%s: %s' % (kind, err)
    return (
        card('1 of 1 passed', row('pass', label, secs[0], proves, lines_pass))
        + card('0 of 1 passed', row('fail', label, secs[1], proves, lines_fail))
        + card('0 of 1 passed', row('skipped', SKIPPED[kind], 0, proves),
               SKIPPED[kind])
        + card('0 of 1 passed', row('error', errlabel, secs[2], proves), errlabel))


# Frame data: id, old h2, new h2, the kind, heights, the four runs.
PRE_FAIL = ['The page answered 200.', '2 console errors.',
            'Console: Uncaught TypeError: Cannot read properties of undefined '
            '(reading ' + LSQ + 'map' + RSQ + ')',
            'Console: Failed to load resource: the server responded with a '
            'status of 404']
FRAMES = {
    'pagecheck-preview': dict(
        old_h2='Run page: Preview check, passed, failed, skipped and error (Planned)',
        new_h2='Run page: Preview check, passed, failed, skipped and error',
        kind='preview', height=1000, secs=(6, 9, 3),
        proves='The login page loads with no console errors.', cid='chk-preview',
        lines_pass=['The page answered 200.', 'No console errors.'],
        lines_fail=PRE_FAIL, err=LOAD),
    'pagecheck-a11y': dict(
        old_h2='Run page: Accessibility audit check, passed, failed, skipped and error (Planned)',
        new_h2='Run page: Accessibility audit check, passed, failed, skipped and error',
        kind='accessibility_audit', height=960, secs=(7, 8, 3),
        proves='The login page has no accessibility violations.', cid='chk-a11y',
        lines_pass=['No violations.'],
        lines_fail=['3 violations.', 'Serious 2 · Moderate 1',
                    'Rules: img-alt, form-control-name, heading-order'],
        err=LOAD),
    'pagecheck-performance': dict(
        old_h2='Run page: Performance budget check, passed, failed, skipped and error (Planned)',
        new_h2='Run page: Performance budget check, passed, failed, skipped and error',
        kind='performance_budget', height=920, secs=(11, 11, 3),
        proves='The login page' + RSQ + 's largest paint stays under the limit.',
        cid='chk-perf',
        lines_pass=['lcp_ms: 1,840 ms against a limit of 2,500 ms.'],
        lines_fail=['lcp_ms: 3,180 ms against a limit of 2,500 ms.'], err=TIME),
    'pagecheck-visual': dict(
        old_h2='Run page: Visual compare check, passed, failed, skipped and error (Planned)',
        new_h2='Run page: Visual compare check, passed, failed, skipped and error',
        kind='visual_compare', height=960, secs=(8, 8, 3),
        proves='The login page matches the design frame login-page.',
        cid='chk-visual',
        lines_pass=['612 of 1,024,000 pixels differ.',
                    'The limit is 1,000 per million pixels.'],
        lines_fail=['4,200 of 1,024,000 pixels differ.',
                    'The limit is 1,000 per million pixels.'], err=LOAD),
}
NARROW = 'pagecheck-narrow-window'
OLD_MARKS = {'pagecheck-performance': ('lcp_ms',), 'pagecheck-visual': ('Open image', 'Baseline · login-page')}
NARROW_H2 = 'Run page: page checks in a narrow window (640 px) (Planned)'
NARROW_HEIGHT = 1140
SKIPPED_ID = 'pagecheck-skipped'
FLIPPED = list(FRAMES)
TARGETS = FLIPPED + [NARROW, SKIPPED_ID]
H2_NOTE = {sid: FRAMES[sid]['old_h2'] for sid in FLIPPED}


def narrow_cards():
    pre, a11y, perf, vis = (FRAMES['pagecheck-preview'], FRAMES['pagecheck-a11y'],
                            FRAMES['pagecheck-performance'], FRAMES['pagecheck-visual'])

    def lab(f):
        return '%s: %s' % (f['kind'], f['cid'])
    errlabel = 'preview: ' + LOAD
    return (
        card('0 of 1 passed', row('skipped', SKIPPED['preview'], 0, pre['proves']),
             SKIPPED['preview'])
        + card('0 of 1 passed', row('fail', lab(a11y), 8, a11y['proves'], a11y['lines_fail']))
        + card('0 of 1 passed', row('fail', lab(perf), 11, perf['proves'], perf['lines_fail']))
        + card('0 of 1 passed', row('fail', lab(vis), 8, vis['proves'], vis['lines_fail']))
        + card('0 of 1 passed', row('error', errlabel, 3, pre['proves']), errlabel))


# --------------------------------------------------------------------------
# Captions.
TESTS = ('web/src/features/crew/runpage/pageEvidence.test.ts ' + LSQ + '%s'
         + RSQ + ' and RunPage.test.tsx ' + LSQ + 'draws a page check' + RSQ
         + 's evidence on its row, an error row as the service wrote it, and '
         'nothing for older evidence' + RSQ)
BUILT = (
    'This draws the Checks and Not verified sections of one finished task'
    + RSQ + 's Run page, as RunPage.tsx draws them, with four runs of one '
    '%s check stacked to compare: passed, failed, skipped and error. Each row '
    'is the outcome word, the label (' + LDQ + '%s: &lt;check id&gt;' + RDQ
    + '), “no exit code”, the duration, the commit and the check' + RSQ + 's '
    + LDQ + 'Proves:' + RDQ + ' sentence, and under it, when the read carries '
    'what the check observed, a short list (aria-label ' + LDQ + 'What the '
    'page check saw' + RDQ + ') drawn from FlowRunCheck.page by pageEvidence.ts: ')
TAIL_LINES = (
    ' When the service cut the list to fit, the last line is ' + LDQ
    + 'The service cut this list to fit.' + RDQ + '. The web cleans every text '
    'again (control characters, key-shaped words and anything past 160 '
    'characters), and a number that is not a whole non-negative number is left '
    'out. The lines are drawn only once the task is final (runExport.ts '
    'checkOf, drawn from the run read'
    + RSQ + 's finished flag), and only for a row whose evidence the service '
    'stored: a row stored before this existed, a task still running and every '
    'other kind of check show their row with no list (the test asserts two '
    'lists for four checks, one of them a plain command check), and the saved '
    'run page carries the same lines escaped (runExport.test.ts ' + LSQ
    + 'carries the evidence lines escaped, and none for a check without '
    'detail' + RSQ + ').')
ERROR_ROW = (
    ' The error row arrives as the service wrote it: the outcome is '
    + LDQ + 'error' + RDQ + ', the label is the sentence (' + LDQ + '%s: %s'
    + RDQ + '), the same line is listed under Not verified, and the row has no '
    'lines of its own (the test asserts the sentence twice, and no Open image '
    'button). The web draws it from the label, so the row is not a fail and not '
    'a pass; the host' + RSQ + 's own detail goes to the log and is not shown. '
    'Wording agreed with Eng 2 on 30 Nov 2026.')
SKIPPED_ROW = (
    ' The skipped row is the service' + RSQ + 's recorded limit, word for '
    'word as pagecheck-skipped draws it (cut by the service at 200 characters), '
    'listed again under Not verified, with no list under it.')
NO_PICTURE = (
    ' The read carries no page address, no image and no baseline or current '
    'picture, so the card draws no address, no screenshot, no Open image '
    'button and no pictures; the image of a capture stays in the run' + RSQ
    + 's evidence folder on this device for the person, and no route serves it '
    '(crates/orbyn-core/src/crew/browser.rs, docs/crew.md).')
HOST = (
    ' Where it runs: the service reads these values only through the desktop '
    'app' + RSQ + 's browser host (checks.rs run_check_with; crates/orbynd/src/'
    'main.rs registers it in the desktop build), so on a headless service, in CI '
    'or on Linux every page kind is skipped, as pagecheck-skipped draws. %s '
    'Not run: a real Crew run through the app and the packaged app, so no row '
    'here has been seen end to end. Sample data: the page, the numbers and the '
    'times are examples.')
HOST_CONSOLE = (
    'The host serves the page' + RSQ + 's console, measures and a probe (app '
    'pull requests #2175, #2193 and #2194; docs/crew.md ' + LSQ + 'Page checks '
    'with a desktop browser' + RSQ + ', commit e320e5179, pull request #2200): '
    'run by hand on macOS on a real WKWebView (a plain job, the console, '
    'the measures and a probe, 1 Dec 2026), built and not observed on Windows '
    '(WebView2).')
HOST_IMAGE = (
    'The host captures the page at 1280x800 (app pull requests #2175, #2193 '
    'and #2194; docs/crew.md ' + LSQ + 'Page checks with a desktop browser'
    + RSQ + ', commit e320e5179, pull request #2200): a capture was run by hand '
    'on a real WKWebView on macOS (30 Nov and 1 Dec 2026), built and not '
    'observed on Windows (WebView2).')

CAPS = {}
CAPS['pagecheck-preview'] = (
    'Beta (jsdom-tested; app pull request #2199, merge 3dd2f4251; '
    + TESTS % 'says how a preview answered, its console errors and the first of them'
    + '). ' + BUILT % ('preview', 'preview')
    + LDQ + 'The page answered 200.' + RDQ + ' (when the host reported a '
    'status), ' + LDQ + 'No console errors.' + RDQ + ' or ' + LDQ
    + 'N console errors.' + RDQ + ', and up to three ' + LDQ + 'Console: '
    '&lt;text&gt;' + RDQ + ' lines, the first errors the page logged.'
    + TAIL_LINES + NO_PICTURE + ERROR_ROW % ('preview', LOAD) + SKIPPED_ROW
    + HOST % HOST_CONSOLE)
CAPS['pagecheck-a11y'] = (
    'Beta (jsdom-tested; app pull request #2199, merge 3dd2f4251; '
    + TESTS % 'counts accessibility violations by impact and names the rules'
    + '). ' + BUILT % ('accessibility audit', 'accessibility_audit')
    + LDQ + 'N violations.' + RDQ + ' or ' + LDQ + 'No violations.' + RDQ
    + ', then the impacts that are not zero, in the order Critical, Serious, '
    'Moderate, Minor (' + LDQ + 'Serious 2 · Moderate 1' + RDQ + '), then '
    + LDQ + 'Rules: &lt;rule ids&gt;' + RDQ + ' (up to ten). The service '
    'counts one violation per rule it found and writes only Serious and '
    'Moderate (crates/orbyn-core/src/crew/accessibility.rs page_detail), so '
    'Critical and Minor never appear in this sample; the rule ids are the '
    'service' + RSQ + 's fixed ones (img-alt, form-control-name, '
    'heading-order, and so on; colour contrast is not checked).'
    + TAIL_LINES + NO_PICTURE + ERROR_ROW % ('accessibility_audit', LOAD)
    + SKIPPED_ROW + HOST % HOST_CONSOLE)
CAPS['pagecheck-performance'] = (
    'Beta (jsdom-tested; app pull request #2199, merge 3dd2f4251; '
    + TESTS % 'puts a performance measure beside its limit with the unit'
    + '). ' + BUILT % ('performance budget', 'performance_budget')
    + 'one line, ' + LDQ + '&lt;metric&gt;: 3,180 ms against a limit of 2,500 '
    'ms.' + RDQ + ' The metric is the service' + RSQ + 's own name (lcp_ms, '
    'total_bytes, js_bytes or dom_nodes, with the unit ms, bytes or nodes, '
    'crates/orbyn-core/src/crew/budget.rs), and the limit is the one the value '
    'was judged against: for lcp_ms it includes the 20% noise margin. There is '
    'no bar and no gap in words; the web draws the one line.'
    + TAIL_LINES + NO_PICTURE + ERROR_ROW % ('performance_budget', TIME)
    + SKIPPED_ROW + HOST % HOST_CONSOLE)
CAPS['pagecheck-visual'] = (
    'Beta (jsdom-tested; app pull request #2199, merge 3dd2f4251; '
    + TESTS % 'puts the differing pixels of a visual compare beside the limit'
    + '). ' + BUILT % ('visual compare', 'visual_compare')
    + LDQ + 'N of T pixels differ.' + RDQ + ' and ' + LDQ + 'The limit is L per '
    'million pixels.' + RDQ + ' (a ratio is stored as parts per million: the '
    'default 0.1% is 1,000). The read also carries the baseline' + RSQ
    + 's hash, which the web does not draw. A capture of another size than the '
    'baseline, or a missing baseline, is not drawn in this frame.'
    + TAIL_LINES
    + ' The read carries no baseline and no current image, so the card draws '
    'no pictures, no address, no screenshot and no Open image button; the '
    'capture and a diff image stay in the run' + RSQ + 's evidence for the '
    'person and no route serves them (docs/crew.md).'
    + ERROR_ROW % ('visual_compare', LOAD) + SKIPPED_ROW + HOST % HOST_IMAGE)
CAPS[NARROW] = (
    'Planned. The page checks of the four kinds on the Run page in a narrow '
    'window (640 px, the width of the runpage-narrow frame of the Engineer '
    'designs): one column, each Checks card full width, one state each '
    '(Preview skipped, Accessibility audit failed, Performance budget failed, '
    'Visual compare failed) and a Preview error. The rows and the lines under '
    'them are the built ones, as pagecheck-preview, pagecheck-a11y, '
    'pagecheck-performance and pagecheck-visual draw them (app pull request '
    '#2199, merge 3dd2f4251; pageEvidence.test.ts and RunPage.test.tsx), so '
    'the old screenshot, address, Open image button and pictures are gone. '
    'The frame stays Planned because the 640 px layout is not confirmed: no web '
    'test mounts the Run page at a width, and runpage.css has one width rule, '
    'at 480 px (the page padding goes from 16 to 12 px and the Commit and pull '
    'request list becomes one column). At 640 px the Checks section is the '
    'same plain column as at any wider width, with long words wrapping '
    '(overflow-wrap: anywhere), so nothing in the code says what the pull '
    'request page around it (the header, the tab bar and the Open button) does '
    'at 640 px; that is what this frame draws. Where the page checks run: only '
    'through the desktop app' + RSQ + 's browser host, run by hand on macOS on '
    'a real WKWebView, built and not observed on Windows (docs/crew.md); '
    'elsewhere every page kind is skipped. Sample data: the page, the numbers '
    'and the times are examples.')

OLD_SKIP_SENTENCE = (
    'The passed, failed and error states of these kinds and their evidence '
    '(the page address and answer, the console, the screenshot, the violation '
    'list, the measurement, the compare images) are Planned: FlowRunCheck '
    'carries only label, outcome, exit_code, duration_ms, proves, commit, kind '
    'and limit, and no web test mounts one (pagecheck-preview, pagecheck-a11y, '
    'pagecheck-performance and pagecheck-visual).')
NEW_SKIP_SENTENCE = (
    'The passed, failed and error states of these kinds are drawn in '
    'pagecheck-preview, pagecheck-a11y, pagecheck-performance and '
    'pagecheck-visual: since app pull request #2199 FlowRunCheck also carries '
    'page, what the page check observed, and RunPage.tsx draws it as a list '
    'under the row of a finished task; a skipped row carries none and draws '
    'none, and the read has no address, screenshot or picture to draw.')


# --------------------------------------------------------------------------
def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW, OUT1, OUT2 = arg('--out-crew'), arg('--out-page1'), arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
for _a, _b in ((READ_CREW, READ1), (READ_CREW, READ2), (READ1, READ2)):
    assert os.path.realpath(_a) != os.path.realpath(_b), 'two pages share a path'
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path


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
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(s):
    return len(s.encode('utf-8'))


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
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            sec = text[start:start + m.end()]
            assert sec.startswith(marker) and sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def h2_of(sec):
    return re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first')
    cap = sec[h2_end + 3:sec.index('</p>', h2_end)]
    assert cap, (sid, 'empty caption')
    return cap


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line' % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


def toc_of(text):
    start = text.index('<nav class="toc"')
    return text[start:text.index('</nav>', start)]


def toc_link(sid, h2):
    return '<a href="#%s">%s</a>' % (sid, h2)


def new_h2_of(sid):
    return FRAMES[sid]['new_h2'] if sid in FRAMES else None


def split_stage(sec, sid, cap):
    """Returns (before cards, cards, after cards) of the stage of one frame."""
    s = sec.index('<div class="stage">')
    stage = sec[s:]
    if not stage.endswith('</section>'):
        missing(sid, cap, 'section end', '</section>', stage[-40:])
    body = stage[:-len('</section>')]
    if not body.endswith(STAGE_TAIL):
        missing(sid, cap, 'stage tail', STAGE_TAIL, body[-60:])
    first = body.index('<div class="pf-sec">')
    last = len(body) - len(STAGE_TAIL)
    return sec[:s] + body[:first], body[first:last], STAGE_TAIL + '</section>'


# --------------------------------------------------------------------------
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
page2_sha = sha256(page2_bytes)
crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>'), 'not the crew page'
ids1, ids2, ids_crew = (section_ids(page1_before), section_ids(page2_before),
                        section_ids(crew_before))
assert len(ids1) == len(set(ids1)) == EXPECTED_P1_SECTIONS, len(ids1)
assert len(ids2) == len(set(ids2)) == EXPECTED_P2_SECTIONS, len(ids2)
assert len(ids_crew) == len(set(ids_crew)) == EXPECTED_CREW_SECTIONS, len(ids_crew)
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance: %r (the edited sections are checked '
      'against their own balance)' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert duplicate_ids(page1_before) == PAGE1_DUP_IDS, duplicate_ids(page1_before)
assert duplicate_ids(page2_before) == {} and duplicate_ids(crew_before) == {}
for _sid in TARGETS:
    assert ids_crew.count(_sid) == 1 and ids1.count(_sid) == 0 and ids2.count(_sid) == 0
toc_before = toc_of(crew_before)
assert toc_before.count('<a ') == EXPECTED_CREW_SECTIONS
assert re.findall(r'<a href="#([^"]+)">', toc_before) == ids_crew, 'crew toc order'
IDS_BEFORE = id_attributes(crew_before)

TOC_OLD = {sid: toc_link(sid, FRAMES[sid]['old_h2']) for sid in FLIPPED}
TOC_NEW = {sid: toc_link(sid, FRAMES[sid]['new_h2']) for sid in FLIPPED}


def expected_section(sid, sec):
    """The new section for one target, built from the old one (asserting the old)."""
    cap = caption_of(sec, sid)
    if sid == SKIPPED_ID:
        if cap.count(OLD_SKIP_SENTENCE) != 1:
            missing(sid, cap, 'now-wrong sentence', OLD_SKIP_SENTENCE,
                    cap.count(OLD_SKIP_SENTENCE))
        assert first_word(cap) == 'Beta' and PIN not in cap
        new_cap = cap.replace(OLD_SKIP_SENTENCE, NEW_SKIP_SENTENCE, 1) + PIN_SENTENCE
        return sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1), cap, new_cap
    narrow = sid == NARROW
    want_h2 = NARROW_H2 if narrow else FRAMES[sid]['old_h2']
    if h2_of(sec) != want_h2:
        missing(sid, cap, 'old h2', want_h2, h2_of(sec))
    opening = OLD_OPEN_NARROW if narrow else OLD_OPEN
    if not cap.startswith(opening):
        missing(sid, cap, 'caption opening', opening, cap[:90])
    if not cap.endswith(OLD_END):
        missing(sid, cap, 'caption end', OLD_END, cap[-120:])
    note = OLD_NOTE_NARROW if narrow else OLD_NOTE
    if sec.count(note) != 1:
        missing(sid, cap, 'sample note', note, sec.count(note))
    want_cards = 5 if narrow else 4
    if sec.count('<div class="pf-sec">') != want_cards:
        missing(sid, cap, 'card count', want_cards, sec.count('<div class="pf-sec">'))
    for mark in OLD_MARKS.get(sid, ('Open image', 'Screenshot')):
        if mark not in sec:
            missing(sid, cap, 'old stage marker', mark, 'absent')
    head, cards, tail = split_stage(sec, sid, cap)
    if imbalance(cards) != (0, 0):
        missing(sid, cap, 'balanced old cards', (0, 0), imbalance(cards))
    height = NARROW_HEIGHT if narrow else FRAMES[sid]['height']
    if narrow:
        old_app = 'class="app uni has-side collapsed pf-nar" style="width:640px;height:1782px"'
        new_app = ('class="app uni has-side collapsed pf-nar" style="width:640px;height:%dpx"'
                   % height)
    else:
        m = re.search(r'class="app uni has-side collapsed" style="height:(\d+)px"', head)
        if not m:
            missing(sid, cap, 'app height', 'class="app uni ... height:Npx"', 'absent')
        old_app, new_app = m.group(0), m.group(0).replace(
            'height:%spx' % m.group(1), 'height:%dpx' % height)
    if head.count(old_app) != 1:
        missing(sid, cap, 'app frame', old_app, head.count(old_app))
    head = head.replace(old_app, new_app, 1)
    head = head.replace(note, NEW_NOTE_NARROW if narrow else NEW_NOTE, 1)
    if narrow:
        new_cards = narrow_cards()
        new_h2 = NARROW_H2
        new_cap = CAPS[sid] + PIN_SENTENCE
    else:
        f = FRAMES[sid]
        new_cards = run_cards(f['kind'], f['proves'], f['cid'], f['secs'],
                              f['lines_pass'], f['lines_fail'], f['err'])
        new_h2 = f['new_h2']
        new_cap = CAPS[sid] + PIN_SENTENCE
    assert imbalance(new_cards) == (0, 0), (sid, 'new cards unbalanced')
    out = head + new_cards + tail
    out = out.replace('<h2>%s</h2>' % want_h2, '<h2>%s</h2>' % new_h2, 1)
    out = out.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    assert out.count(PIN) == 1 and new_cap.endswith(PIN_SENTENCE)
    return out, cap, new_cap


def stage_of(sec):
    return sec[sec.index('<div class="stage">'):]


def final_checks(crew):
    ids = section_ids(crew)
    assert ids == ids_crew, 'section ids or their order changed'
    assert crew.count('<section id=') == EXPECTED_CREW_SECTIONS
    assert crew.count('<section') == crew.count('</section>')
    assert duplicate_ids(crew) == {}, duplicate_ids(crew)
    assert id_attributes(crew) == IDS_BEFORE
    assert imbalance(crew) == crew_imbalance_before, (imbalance(crew), crew_imbalance_before)
    assert crew.count(PIN) == len(TARGETS), crew.count(PIN)
    toc = toc_of(crew)
    assert re.findall(r'<a href="#([^"]+)">', toc) == ids_crew
    for sid in FLIPPED:
        sec = read_section(crew, sid)
        cap = caption_of(sec, sid)
        assert first_word(cap) == 'Beta' and cap.endswith(PIN_SENTENCE) and cap.count(PIN) == 1, sid
        assert h2_of(sec) == FRAMES[sid]['new_h2'] and '(Planned)' not in h2_of(sec), sid
        assert toc.count(TOC_NEW[sid]) == 1 and toc.count(TOC_OLD[sid]) == 0, sid
        assert imbalance(sec) == (0, 0), (sid, imbalance(sec))
        st = stage_of(sec)
        assert st.count('<div class="pf-sec">') == 4, sid
        assert st.count('class="st planned"') == 0 and 'Planned' not in st, sid
        for gone in ('Open image', 'Screenshot', 'http://127.0.0.1', 'Kept on this device', 'Baseline ·',
                     'pf-chip2', 'in 6 elements', 'per mille'):
            assert gone not in st, (sid, gone)
        for word in ('>pass<', '>fail<', '>skipped<', '>error<'):
            assert st.count('<b>' + word[1:-1] + '</b>') == 1, (sid, word)
        assert st.count('aria-label="What the page check saw"') == 2, sid
        for gone in ('service is built and tested only for the skipped state',
                     'pass and fail states are not built anywhere',
                     'stays Planned', 'Pass 267', 'set_browser_host has no caller',
                     'carries no page address, console, screenshot or measurement'):
            assert gone not in cap, (sid, gone)
        assert 'RunPage.test.tsx' in cap and 'pageEvidence.test.ts' in cap, sid
        assert 'macOS' in cap and 'Windows' in cap and 'not observed' in cap, sid
    for sid, lines in (('pagecheck-preview', ('The page answered 200.', 'No console errors.', '2 console errors.')),
                       ('pagecheck-a11y', ('No violations.', '3 violations.', 'Serious 2 · Moderate 1')),
                       ('pagecheck-performance', ('lcp_ms: 1,840 ms against a limit of 2,500 ms.',
                                                  'lcp_ms: 3,180 ms against a limit of 2,500 ms.')),
                       ('pagecheck-visual', ('612 of 1,024,000 pixels differ.',
                                             '4,200 of 1,024,000 pixels differ.',
                                             'The limit is 1,000 per million pixels.'))):
        st = stage_of(read_section(crew, sid))
        for line in lines:
            assert '<li>%s</li>' % line in st, (sid, line)
        kind = FRAMES[sid]['kind']
        assert st.count(SKIPPED[kind]) == 2, (sid, 'skipped sentence twice')
        assert st.count(kind + ': ' + (TIME if kind == 'performance_budget' else LOAD)) == 2, sid
    nar = read_section(crew, NARROW)
    ncap = caption_of(nar, NARROW)
    assert first_word(ncap) == 'Planned' and ncap.endswith(PIN_SENTENCE) and ncap.count(PIN) == 1
    assert h2_of(nar) == NARROW_H2 and toc.count(toc_link(NARROW, NARROW_H2)) == 1
    nst = stage_of(nar)
    assert nst.count('<div class="pf-sec">') == 5 and imbalance(nar) == (0, 0)
    assert 'Open image' not in nst and 'Screenshot' not in nst and 'per mille' not in nst
    assert nst.count('aria-label="What the page check saw"') == 3
    assert 'width:640px' in nst
    sk = read_section(crew, SKIPPED_ID)
    scap = caption_of(sk, SKIPPED_ID)
    assert first_word(scap) == 'Beta' and scap.endswith(PIN_SENTENCE) and scap.count(PIN) == 1
    assert OLD_SKIP_SENTENCE not in scap and NEW_SKIP_SENTENCE in scap
    assert toc.count(toc_link(SKIPPED_ID, h2_of(sk))) == 1
    for sid in ('crew-board-reassign-menu', 'crew-board-drag', 'crew-map-list'):
        assert PIN not in read_section(crew, sid), sid
    assert read_bytes(READ1) == page1_bytes, 'page 1 changed'
    assert read_bytes(READ2) == page2_bytes, 'page 2 changed'
    page1_size_guard(len(page1_bytes), 'final check')


def print_report(crew):
    for sid in TARGETS:
        sec = read_section(crew, sid)
        print('%s final h2: %s' % (sid, strip_tags(h2_of(sec))))
        print('%s final label: %s' % (sid, first_word(caption_of(sec, sid))))
        print('%s final caption: %s' % (sid, strip_tags(caption_of(sec, sid))))


# --------------------------------------------------------------------------
if crew_before.count(PIN) != 0:
    assert crew_before.count(PIN) == len(TARGETS), crew_before.count(PIN)
    final_checks(crew_before)
    print('Pass 273: already applied: the crew page carries the pass-273 edits; nothing written')
    print('changed ids already present: %s' % ', '.join(TARGETS))
    print('pins already present: crew %d, page 1 0, page 2 0' % crew_before.count(PIN))
    print('crew bytes: %d (unchanged)' % crew_len)
    print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
    page1_size_guard(page1_len, 'already applied')
    print_report(crew_before)
    sys.exit(0)

assert page1_before.count(PIN) == 0 and page2_before.count(PIN) == 0
old_sec, new_sec, old_cap, new_cap = {}, {}, {}, {}
for sid in TARGETS:
    old_sec[sid] = read_section(crew_before, sid)
    new_sec[sid], old_cap[sid], new_cap[sid] = expected_section(sid, old_sec[sid])
for sid in FLIPPED:
    if crew_before.count(TOC_OLD[sid]) != 1:
        missing(sid, old_cap[sid], 'old toc link', TOC_OLD[sid], crew_before.count(TOC_OLD[sid]))

print()
print('--- before (captions, stripped, first 160 characters) ---')
for sid in TARGETS:
    print('%s before: %s ...' % (sid, strip_tags(old_cap[sid])[:160]))

crew_after = crew_before
for sid in TARGETS:
    assert crew_after.count(old_sec[sid]) == 1, sid
    crew_after = crew_after.replace(old_sec[sid], new_sec[sid], 1)
for sid in FLIPPED:
    assert crew_after.count(TOC_OLD[sid]) == 1, sid
    crew_after = crew_after.replace(TOC_OLD[sid], TOC_NEW[sid], 1)
assert crew_after != crew_before

# Revert in memory: only the targets and toc links differ.
_rev = crew_after
for sid in FLIPPED:
    assert _rev.count(TOC_NEW[sid]) == 1
    _rev = _rev.replace(TOC_NEW[sid], TOC_OLD[sid], 1)
for sid in TARGETS:
    assert _rev.count(new_sec[sid]) == 1
    _rev = _rev.replace(new_sec[sid], old_sec[sid], 1)
assert _rev == crew_before, 'crew changed outside the target sections'
assert crew_before.count('\r') == crew_after.count('\r')
assert crew_before.endswith('\n') == crew_after.endswith('\n')
final_checks(crew_after)

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
assert crew_after_len - crew_len == sum(blen(new_sec[s]) - blen(old_sec[s]) for s in TARGETS) + sum(
    blen(TOC_NEW[s]) - blen(TOC_OLD[s]) for s in FLIPPED)

print()
print('--- after ---')
print('changed crew ids: %s' % ', '.join(TARGETS))
print('toc edits: %s' % ', '.join(FLIPPED))
for sid in TARGETS:
    print('%s: %d -> %d bytes' % (sid, blen(old_sec[sid]), blen(new_sec[sid])))
print('pins: crew %d, page 1 0, page 2 0' % crew_after.count(PIN))
print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
print('page 2 bytes: %d (unchanged)' % len(page2_bytes))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_after_len - crew_len))
print('crew sha256: %s -> %s' % (crew_sha, sha256(crew_after_bytes)))
print('label changes: %s Planned -> Beta (caption opening, no sbb-label on the '
      'crew page); %s stays Planned; %s stays Beta' % (', '.join(FLIPPED), NARROW, SKIPPED_ID))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; changed crew ids %d; pins %d; toc links changed %d; cards per kind '
      'frame 4, in the narrow frame 5; evidence lists per kind frame 2, narrow 3; '
      'duplicate ids page 1 %s, page 2 {}, crew {}'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(TARGETS), len(TARGETS), len(FLIPPED), PAGE1_DUP_IDS))
print('unmatched exact strings: none')
print()
print_report(crew_after)

if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes and read_bytes(READ1) == page1_bytes
    page1_size_guard(page1_len, 'dry run (not written)')
else:
    page1_size_guard(page1_len, 'before write')
    write_text(READ_CREW, crew_after)
    assert sha256(read_bytes(READ1)) == page1_sha and read_bytes(READ2) == page2_bytes
    print('crew page updated: %s' % READ_CREW)
    print('crew size on disk: %d bytes' % os.path.getsize(READ_CREW))
    print('page 1 not written: %s (%d bytes)' % (READ1, os.path.getsize(READ1)))
    page1_size_guard(os.path.getsize(READ1), 'after write')
    print('second run: prints "already applied" and writes nothing')

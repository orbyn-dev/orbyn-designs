#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crew page, pass 267: the skipped page-check row is Beta; the budget-stop card is redrawn and stays Planned.

Every changed or added caption takes the pin "Pass 267 (app origin/main
481eb4a9a)", appended once at the end. Every target frame is read before it is
touched; a missing exact string prints the caption and exits 1, and nothing is
written. Only artifacts/crew-designs.html is written.

A. pagecheck-skipped (new, Beta), right after pagecheck-visual.
   App pull requests #2169 (FlowRunCheck.kind and .limit; crates/orbyn-core/src/
   crew/flow/run_page.rs, tests/unrun_kinds.rs) and #2170 (RunPage.test.tsx
   "draws a skipped page check as the service wrote it, in the row and under Not
   verified"). The built RunPage.tsx draws a check as one row (outcome word, the
   label, "no exit code" or "exit N", the duration, the commit, then "Proves:")
   and a Not verified section that lists the service's lines. A skipped page
   check's label is "<kind>: not run by this version. <limit>", and the same text
   is the Not verified line, so the page says it twice. The frame draws the Checks
   and Not verified sections of one run page with four skipped rows, one per kind
   the web names (preview, accessibility_audit, performance_budget,
   visual_compare), with the limit sentences of ACCEPTED_LIMITS in
   crates/orbyn-core/src/crew/checks.rs (the same sentences docs/crew.md records
   and the_documented_limits_are_the_ones_a_skip_reports compares). The service
   cuts a label at 200 characters at a word boundary (check_text and cut_safely;
   the Not verified line is cut the same way), so three of the four labels are
   drawn cut, computed here with the same rule. The stage is copied from the
   pagecheck-preview stage (its chrome and its pf-* styles), trimmed to the
   skipped part: no evidence pictures, no run chip and no Planned mark, because
   RunPage.tsx draws no Planned mark on a Checks section that has a run read.

   The four existing frames pagecheck-preview, -a11y, -performance and -visual
   stay Planned. Their stale sentence "the web does not draw it yet, so it is
   Planned" is replaced by one that says the skipped row is built and drawn in
   pagecheck-skipped and the other states and their evidence are not built in the
   web. At origin/main 481eb4a9a the service also runs every page kind through the
   desktop browser host (run_check_with in checks.rs) and skips only without one,
   and crates/orbynd/src/main.rs registers that host in the desktop build, so each
   of the five captions also gets a "Pass 267 note." that says which of its older
   sentences this supersedes. pagecheck-narrow-window gets the same light edit.

B. kc10-notify-task-stopped stays Planned. App pull request #2171: a trip-wire
   stop's reason is worded by its stop reason (stop_words in
   crates/orbyn-core/src/crew/needs_you.rs; test crates/orbyn-core/src/crew/
   tests/needs_you.rs a_trip_wire_stop_says_why_in_the_words_the_board_uses). The
   web builds "Stopped · budget" when the reason says budget (text.ts
   budgetStop). The stage is redrawn as the app words it: title "Stopped ·
   budget", body "The task used up its budget, so the worker stopped."; the line
   about 500k tokens is removed. The frame stays Planned because the Needs you
   list builds a trip-wire item only for a task with an autopilot "tripwire"
   event, which the app records only for the denial and injection trip wires
   (autopilot/review.rs), so a budget stop reaching the list is not confirmed.
   The caption opening is rewritten, the Planned pill stays with a new title, and
   the h2 and the table-of-contents link keep "(Planned)".

The table of contents (the nav.toc at the top of the crew page) lists every
frame by its h2; the new frame is added after pagecheck-visual in the same
style; the kc10 entry is not touched. The page keeps no frame count;
only this script's own section count goes from 660 to 661.

artifacts/engineer-designs.html and artifacts/engineer-designs-2.html are read
and checked but never written, so they stay byte-identical (sizes and sha256 are
printed). --out-crew PATH reads and writes that copy instead of the crew
artifact. --out-page1 PATH and --out-page2 PATH read those copies instead of the
engineer artifacts for the byte-identical check (a copy must match its
artifact). --dry-run exercises every assertion and writes nothing. A second run
prints "already applied" and writes nothing. If an exact string is missing, the
caption is printed and the exit status is 1.

Checks: page 1 and page 2 are balanced, duplicate-id-free except page 1's
pre-existing merge-strip-hint and pf-plan duplicates (asserted unchanged), and
keep their exact bytes. The crew page's pre-existing whole-document imbalance is
asserted unchanged; its section ids are unique and keep their order plus the one
new id; no duplicate id is introduced; each edited or added section is balanced.
The bytes outside the edited sections, the table of contents and the added
section are proved unchanged by reverting the replacements in memory.
"""
import glob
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

PIN = 'Pass 267 (app origin/main 481eb4a9a)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '‘'
RSQ = '’'
LDQ = '“'
RDQ = '”'
MID = '·'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}

NEW_ID = 'pagecheck-skipped'
AFTER_ID = 'pagecheck-visual'
FOUR_IDS = ('pagecheck-preview', 'pagecheck-a11y', 'pagecheck-performance',
            'pagecheck-visual')
NARROW_ID = 'pagecheck-narrow-window'
KC10_ID = 'kc10-notify-task-stopped'
OLD_IDS = FOUR_IDS + (NARROW_ID, KC10_ID)

NEW_H2 = ('Run page: a page check that this version does not run (skipped)')
OLD_KC10_H2 = ('Device notification: a task stopped for its budget (Planned)')
NEW_KC10_H2 = 'Device notification: a task stopped for its budget'

STAGE_HEIGHT = 1040          # computed from the page CSS, not rendered (no browser)

# --------------------------------------------------------------------------
# The service's words (crates/orbyn-core/src/crew/checks.rs ACCEPTED_LIMITS;
# docs/crew.md "Check kinds this version does not run"; kind names are the wire
# names the label starts with, as FlowRunCheck.kind lists them).
LIMITS = (
    ('preview',
     "A preview needs the desktop app's browser engine, and this device offers "
     "none. The decision is made: the key's serve command serves the page, and "
     "an error-level console message fails it.",
     'The login page loads with no console errors.'),
    ('accessibility_audit',
     "An accessibility audit needs the desktop app's browser engine and a "
     "rendered page. The decision is made: our own probe set, no axe, no "
     "third-party script. Colour contrast is not checked.",
     'The login page has no accessibility violations.'),
    ('performance_budget',
     "A performance budget needs the desktop app's browser engine, and this "
     "device offers none. The decision is made: the key names the metric and "
     "its maximum.",
     'The login page' + RSQ + 's largest paint stays under the limit.'),
    ('visual_compare',
     "A visual compare needs the desktop app's browser engine, and this device "
     "offers none. The decision is made: a protected baseline, 0.1% of pixels, "
     "images kept in the run's evidence.",
     'The login page matches the design frame login-page.'),
)
LABEL_MAX = 200


def cut_safely(text, mx):
    """crates/orbyn-core/src/redaction/redactor.rs cut_safely, without a marker."""
    if len(text) <= mx:
        return text
    head = text[:mx]
    inside_run = (not head[-1:].isspace()) and (not text[mx:mx + 1].isspace())
    if inside_run:
        at = max((i for i, c in enumerate(head) if c.isspace()), default=-1)
        head = head[:at + 1] if at >= 0 else ''
    return head.rstrip()


def label_of(kind, limit):
    return cut_safely('%s: not run by this version. %s' % (kind, limit),
                      LABEL_MAX)


LABELS = [label_of(k, lim) for k, lim, _ in LIMITS]
FULL = ['%s: not run by this version. %s' % (k, lim) for k, lim, _ in LIMITS]
CUT = [len(f) > LABEL_MAX for f in FULL]
assert [len(f) for f in FULL] == [220, 232, 198, 221], [len(f) for f in FULL]
assert CUT == [True, True, False, True], CUT
for _l, _f, _c in zip(LABELS, FULL, CUT):
    assert len(_l) <= LABEL_MAX and _f.startswith(_l)
    assert (_l != _f) == _c
    assert _l == _l.rstrip() and _l.count(': not run by this version. ') == 1
assert LABELS[2] == FULL[2]
assert all(LABELS[i].endswith(('.', ',')) or not LABELS[i].endswith(' ')
           for i in range(4))
assert len(set(LABELS)) == 4

# --------------------------------------------------------------------------
# Captions.
TEST_WEB = (
    'RunPage.test.tsx ' + LSQ + 'draws a skipped page check as the service '
    'wrote it, in the row and under Not verified' + RSQ)
BETA_NEW = (
    'Beta (jsdom-tested; app pull requests #2169 and #2170, ' + TEST_WEB
    + '; the service is crates/orbyn-core/src/crew/checks.rs skipped() and '
    'ACCEPTED_LIMITS, read back by crates/orbyn-core/src/crew/flow/run_page.rs, '
    'with its tests in crates/orbyn-core/src/crew/tests/unrun_kinds.rs).')
DRAWS = (
    'This draws the Checks and Not verified sections of one finished task' + RSQ
    + 's Run page, as RunPage.tsx draws them, with four skipped page checks, one '
    'per kind the web names (preview, accessibility_audit, performance_budget, '
    'visual_compare). Each row is the word “skipped”, the label '
    '(' + LDQ + '&lt;kind&gt;: not run by this version. &lt;limit&gt;' + RDQ + '), '
    + LDQ + 'no exit code' + RDQ + ', the duration (0 ms) and the commit, then '
    'the check' + RSQ + 's “Proves:” sentence; and the same label is listed again '
    'under Not verified, so each one is on the page twice. The limit sentences '
    'are the service' + RSQ + 's own, word for word (checks.rs ACCEPTED_LIMITS, '
    'which docs/crew.md records and unrun_kinds.rs '
    'the_documented_limits_are_the_ones_a_skip_reports compares; the test '
    'every_kind_without_its_host_or_decision_records_the_limit_it_waits_on asserts '
    'that the reason, the log and the Not verified line carry it). The service '
    'cuts a label at 200 characters at a word boundary (check_text and '
    'cut_safely in run_page.rs and redactor.rs; the Not verified line is cut the '
    'same way), so the preview, accessibility_audit and visual_compare labels '
    'are drawn cut, here by the same rule, and performance_budget (198 '
    'characters) is whole. The card has no run chip, no evidence picture and no '
    'Planned mark, because RunPage.tsx draws none on a Checks section that has a '
    'run read.')
WHEN = (
    'When a page check is skipped: run_check_with (checks.rs) runs preview, '
    'visual_compare, performance_budget, accessibility_audit and screenshot_only '
    'through the desktop browser host and sends each to skipped when there is '
    'none; crates/orbynd/src/main.rs registers that host in the desktop build '
    'only, so the same checks are skipped on any other target. Nothing here '
    'claims that no runner exists. The web reads nothing of the kind or the '
    'limit: FlowRunCheck.kind and .limit (web/src/generated/FlowRunCheck.ts) '
    'are carried but RunPage.tsx draws only the label, which already holds '
    'both.')
STATES = (
    'The passed, failed and error states of these kinds and their evidence (the '
    'page address and answer, the console, the screenshot, the violation list, '
    'the measurement, the compare images) are Planned: FlowRunCheck carries only '
    'label, outcome, exit_code, duration_ms, proves, commit, kind and limit, and '
    'no web test mounts one (pagecheck-preview, pagecheck-a11y, '
    'pagecheck-performance and pagecheck-visual).')
LIMIT_NEW = (
    'Limit: RunPage.test.tsx mounts one skipped row, the preview kind, and '
    'asserts the word skipped, the label twice, “no exit code” and the proves '
    'sentence, with the older preview sentence as test data; it does not assert '
    'the 0 ms, the commit or the other three kinds, which the same component '
    'draws from the same list. The count line and the commit are samples, and '
    'the web draws the count line from the Flow row, which was not re-read '
    'here.')
SAMPLE_NEW = (
    'Sample data: the task, the page, the commit and the count line are '
    'examples; the labels and the limit sentences are the service' + RSQ
    + 's.')
CAP_NEW = ' '.join((BETA_NEW, DRAWS, WHEN, STATES, LIMIT_NEW, SAMPLE_NEW))

STALE_FOUR = ('; the web does not draw it yet, so it is Planned. The pass and '
              'fail states are not built anywhere:')
NEW_FOUR = ('; the skipped row is built and drawn in pagecheck-skipped; the '
            'passed, failed and error states and their evidence are not built '
            'in the web, so this frame stays Planned. Older than this pass, see '
            'the Pass 267 note below: the pass and fail states are not built '
            'anywhere:')
STALE_NARROW = ('the web draws only the row at the top of each card, and the '
                'evidence is Planned.')
NEW_NARROW = ('the web draws only the skipped row, drawn in pagecheck-skipped, '
              'and the evidence is Planned, so this frame stays Planned.')
NOTE_267 = (
    'Pass 267 note. At origin/main 481eb4a9a the service is no longer skipped '
    'only: run_check_with (crates/orbyn-core/src/crew/checks.rs) runs every '
    'page kind through the desktop browser host (preview.rs, visual.rs, '
    'budget.rs, accessibility.rs, browser.rs) and skips only when there is no '
    'host, and crates/orbynd/src/main.rs registers the host in the desktop '
    'build. The older sentences above that say the service is built only for '
    'the skipped state, that a kind has no runner and that nothing registers a '
    'host, and the four skipped sentences drawn in this frame, are therefore '
    'older than this pass: ACCEPTED_LIMITS now holds new sentences, drawn in '
    'pagecheck-skipped, and the test is named '
    'every_kind_without_its_host_or_decision_records_the_limit_it_waits_on. '
    'The frame stays Planned because the web draws none of the evidence '
    '(FlowRunCheck carries no page address, console, screenshot or '
    'measurement); its pictures and skipped sentences are not changed.')

# kc10.
KC10_OLD_OPEN = (
    'Planned, not built: the budget words of this card. The web builds the '
    'title ' + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ' only when the '
    'item' + RSQ + 's reason says budget (text.test.ts ' + LDQ + 'says a stop '
    'was a budget only when its reason says budget' + RDQ + '), but the '
    'service' + RSQ + 's reason for a trip-wire stop is always ' + LDQ + 'A trip '
    'wire stopped the task.' + RDQ + ' (needs_you.rs, kind tripwire_stop), so a '
    'real card says ' + LDQ + 'Stopped' + RDQ + ' and that line, and the drawn '
    'line about 500k tokens is design only; it carries the Planned pill. The '
    'card, its gates and its click are built: notify.test.tsx ' + LDQ + 'raises '
    'two single cards for two items' + RDQ + ' asserts the title ' + LDQ
    + 'Stopped' + RDQ + ' and its tag orbyn-crew:tripwire_stop:task-stopped, and '
    'text.test.ts ' + LDQ + 'says a stop was a budget only when its reason says '
    'budget' + RDQ + ' asserts the target. Nothing in it but the budget words is '
    'Planned.')
KC10_NEW_OPEN = (
    'Planned, because the words are built (app pull request #2171, '
    'crates/orbyn-core/src/crew/tests/needs_you.rs '
    'a_trip_wire_stop_says_why_in_the_words_the_board_uses; '
    'web/src/features/crew/notify/text.test.ts ' + LSQ + 'says a stop was a '
    'budget only when its reason says budget' + RSQ + ') but a budget stop '
    'reaching the Needs you list is not confirmed: the list builds a trip-wire '
    'item only for a task that has an autopilot ' + LDQ + 'tripwire' + RDQ
    + ' event (crew_tasks_with_autopilot_event in '
    'crates/orbyn-core/src/crew/needs_you.rs), the app records that event only '
    'for the denial and injection trip wires '
    '(crates/orbyn-core/src/crew/autopilot/review.rs), and the service test '
    'writes the event by hand (crew-budget-exhausted says a budget stop is not '
    'an inbox row). When the item exists, the service words a trip-wire stop '
    'by its stop reason (stop_words in needs_you.rs): budget gives ' + LDQ
    + 'The task used up its budget, so the worker stopped.' + RDQ + '. Other '
    'trip-wire stops keep their own words: repeated_failure ' + LDQ + 'The same '
    'check kept failing, so the worker stopped.' + RDQ + '; too_many_denials '
    + LDQ + 'Too many of the worker' + RSQ + 's actions were turned down, so it '
    'stopped.' + RDQ + '; injection_suspected ' + LDQ + 'The worker stopped '
    'because something it read looked like instructions it should not follow.'
    + RDQ + '; lead_stopped ' + LDQ + 'The lead stopped this task.' + RDQ + '; '
    'engine_error ' + LDQ + 'The worker' + RSQ + 's engine stopped with an '
    'error.' + RDQ + '; and any other reason keeps ' + LDQ + 'A trip wire '
    'stopped the task.' + RDQ + '. The web (text.ts, budgetStop) builds the '
    'title ' + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ' when the item' + RSQ
    + 's reason matches budget, case-insensitively, and the line is the reason '
    '(cut at 120 characters); none of the other sentences says budget, so they '
    'read ' + LDQ + 'Stopped' + RDQ + ' with their own line. The card here '
    'draws that: the title and the service' + RSQ + 's budget sentence, '
    'nothing else. No web test feeds the service' + RSQ + 's budget sentence '
    'into the title logic: notify.test.tsx asserts the title ' + LDQ + 'Stopped'
    + RDQ + ' and the tag orbyn-crew:tripwire_stop:task-stopped for the mock '
    'reason ' + LDQ + 'A trip wire stopped the task.' + RDQ + ', and '
    'text.test.ts asserts ' + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ' for a '
    'made-up reason (' + LDQ + 'opencode reached its budget.' + RDQ + ').')
KC10_OLD_B = (
    'the title is the stop' + RSQ + 's own words from the board and the inbox, '
    + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ', the one line says which '
    'engine reached what (each engine in its own unit) and that nothing failed '
    'and the work so far is kept (the existing stop text).')
KC10_NEW_B = (
    'the title is ' + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ' and the one '
    'line is the service' + RSQ + 's sentence, ' + LDQ + 'The task used up its '
    'budget, so the worker stopped.' + RDQ)
KC10_OLD_C = 'Sample data: tasks, engines, times and counts are examples.'
KC10_NEW_C = 'Sample data: the date and the time are examples.'
KC10_OLD_D = (
    'Pass 190 note. Re-read at origin/main 8eff3a58b: still Planned. text.ts '
    'builds ' + LDQ + 'Stopped ' + MID + ' budget' + RDQ + ' only when the '
    'item' + RSQ + 's reason says budget, and crates/orbyn-core/src/crew/'
    'needs_you.rs gives a trip-wire stop the fixed reason ' + LDQ + 'A trip wire '
    'stopped the task.' + RDQ + ' for every item (fixed_reason, TripwireStop), so '
    'a real card says ' + LDQ + 'Stopped' + RDQ + ' and that line. The drawn '
    'line about 500k tokens is design only.')
KC10_NEW_D = (
    'Pass 190 note. Pass 267 redraws the card after app pull request #2171: '
    'the line about 500k tokens, which the service never sent, is replaced by '
    'the service' + RSQ + 's budget sentence, and the frame stays Planned. '
    'Re-read at origin/main 481eb4a9a (git show only, the app checkout never '
    'moved; tests read, not run).')
KC10_OLD_LINE = (
    'opencode reached 500k tokens. Nothing failed; the work so far is kept.')
KC10_NEW_LINE = 'The task used up its budget, so the worker stopped.'
KC10_PILL_OLD = (
    '<span class="cwpv" title="Planned: the service never says budget for a '
    'trip-wire stop, so a real card says Stopped and ' + LDQ + 'A trip wire '
    'stopped the task.' + RDQ + '" style="margin-left:0;flex:none;'
    'white-space:nowrap">Planned</span>')

KC10_PILL = (
    '<span class="cwpv" title="Planned: a budget stop reaching the Needs you '
    'list is not confirmed (the item exists only for a task with a tripwire '
    'event)" style="margin-left:0;flex:none;white-space:nowrap">Planned'
    '</span>')

# --------------------------------------------------------------------------
# Sanity checks on the strings built above.
assert PIN == 'Pass 267 (app origin/main 481eb4a9a)'
assert PIN.count('Pass') == 1 and PIN.count('app origin/main') == 1
assert PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.count(PIN) == 1 and PIN_SENTENCE.endswith('.')
assert len(OLD_IDS) == 6 and len(set(OLD_IDS + (NEW_ID,))) == 7
assert CAP_NEW.startswith('Beta (') and PIN not in CAP_NEW
assert 'Planned' in CAP_NEW and CAP_NEW.count('(Planned)') == 0
assert KC10_NEW_OPEN.startswith('Planned, because the words are built')
assert 'always ' + LDQ + 'A trip wire stopped the task' not in KC10_NEW_OPEN
assert KC10_NEW_OPEN.count(LDQ) == KC10_NEW_OPEN.count(RDQ)
assert 'Other trip-wire stops keep their own words' in KC10_NEW_OPEN
assert '500k' not in KC10_NEW_OPEN + KC10_NEW_B
assert STALE_FOUR.endswith('are not built anywhere:')
assert NEW_FOUR.startswith('; the skipped row is built')
assert NOTE_267.startswith('Pass 267 note.')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW = arg('--out-crew')
OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ_CREW) != os.path.realpath(READ1), (
    'crew and page 1 are the same path')
assert os.path.realpath(READ_CREW) != os.path.realpath(READ2), (
    'crew and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path
WRITE_CREW = None if DRY else READ_CREW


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
    assert os.path.getsize(path) == len(data), path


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
    """A top-level section, with its nested style-only <section> boxes."""
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            sec = text[start:start + m.end()]
            assert sec.startswith(marker) and sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + 3:p_end]
    assert cap, (sid, 'empty caption')
    return cap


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
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1 and out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(sid, cap, what, wanted, found):
    print('crew: missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def require(text, old, sid, cap, what):
    n = text.count(old)
    if n != 1:
        missing(sid, cap, what, old, n)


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


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def stage_html(sec):
    return sec[sec.index('<div class="stage">'):sec.rindex('</section>')]


def stage_text(sec):
    p = PadText()
    p.feed(stage_html(sec))
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line' % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


def iter_sections(text):
    starts = [m.start() for m in re.finditer(r'<section id="[^"]+">', text)]
    ids = section_ids(text)
    assert len(starts) == len(ids), (len(starts), len(ids))
    ends = starts[1:] + [len(text)]
    for sid, start, end in zip(ids, starts, ends):
        yield sid, text[start:end]


def normalize(text):
    text = text.lower()
    text = text.replace(LDQ, '"').replace(RDQ, '"')
    text = text.replace(LSQ, "'").replace(RSQ, "'")
    return re.sub(r'\s+', ' ', text)


STALE_SCAN = (
    'reason for a trip-wire stop is always',
    'fixed reason “a trip wire stopped the task.” for every item',
    'fixed reason "a trip wire stopped the task." for every item',
    'service never says budget for a trip-wire stop',
    'the web does not draw it yet, so it is planned',
)


def scan_other_frames(text, page, exclude):
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        low = normalize(sec)
        found = [pat for pat in STALE_SCAN if normalize(pat) in low]
        if found:
            hits.append((sid, found))
    if not hits:
        print('%s: no other frame says a trip-wire stop is always "A trip wire '
              'stopped the task." or that the skipped row is not drawn'
              % page)
        return
    for sid, found in hits:
        print('%s: other frame %s still says %s; printed, not edited'
              % (page, sid, '; '.join(found)))


# --------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
assert read_bytes(READ1) == page1_bytes
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
assert read_bytes(READ2) == page2_bytes
page2_sha, page2_len = sha256(page2_bytes), len(page2_bytes)
crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
assert read_bytes(READ_CREW) == crew_bytes
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)

if READ1 != os.path.abspath(PAGE1):
    assert read_bytes(READ1) == read_bytes(PAGE1), '--out-page1 is not a copy'
if READ2 != os.path.abspath(PAGE2):
    assert read_bytes(READ2) == read_bytes(PAGE2), '--out-page2 is not a copy'

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), (
    'not page 1')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>') or (
    crew_before.startswith('<!doctype html>')), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
APPLIED = NEW_ID in ids_crew_before
EXPECT_CREW_BEFORE = EXPECTED_CREW_SECTIONS + (1 if APPLIED else 0)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS
assert len(ids_crew_before) == EXPECT_CREW_BEFORE, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECT_CREW_BEFORE
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECT_CREW_BEFORE
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal text and existing markup): '
      '%r; the edited sections are checked balanced' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

ids_crew_attrs_before = id_attributes(crew_before)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == PAGE1_DUP_IDS, dups1_before
assert duplicate_ids(page2_before) == {}
assert duplicate_ids(crew_before) == {}
for _sid in OLD_IDS:
    assert ids_crew_before.count(_sid) == 1, _sid
    assert crew_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in OLD_IDS + (NEW_ID,):
    assert ids1_before.count(_sid) == 0, (_sid, 'target on page 1')
    assert ids2_before.count(_sid) == 0, (_sid, 'target on page 2')

old_crew = {sid: read_section(crew_before, sid) for sid in OLD_IDS}
old_caps = {sid: caption_of(old_crew[sid], sid) for sid in OLD_IDS}

# The toc: one link per section, in section order.
toc_start = crew_before.index('<nav class="toc"')
toc_end = crew_before.index('</nav>', toc_start)
toc = crew_before[toc_start:toc_end]
assert toc.count('<a ') == EXPECT_CREW_BEFORE, (toc.count('<a '),)
assert re.findall(r'<a href="#([^"]+)">', toc) == ids_crew_before, (
    'the toc does not list the sections in order')


def toc_link(sid, h2):
    return '<a href="#%s">%s</a>' % (sid, h2)


TOC_VISUAL_H2 = 'Run page: Visual compare check, passed, failed, skipped and error (Planned)'
TOC_OLD_KC10 = toc_link(KC10_ID, OLD_KC10_H2)
TOC_NEW_KC10 = toc_link(KC10_ID, NEW_KC10_H2)
TOC_VISUAL = toc_link(AFTER_ID, TOC_VISUAL_H2)
TOC_NEW = toc_link(NEW_ID, NEW_H2)

# --------------------------------------------------------------------------
# The new section: the preview stage's chrome, trimmed to the skipped part.
preview_stage = stage_html(old_crew['pagecheck-preview'])
NOTE_OLD = ('<span>Sample data. Three runs of one check, stacked to compare. '
            'Each card is the Checks section of one run page.</span>')
NOTE_NEW = ('<span>Sample data. The Checks and Not verified sections of one '
            'run page whose four page checks were skipped.</span>')
cut = preview_stage.index('<div class="pf-sec">')
STAGE_HEAD = preview_stage[:cut]
STAGE_TAIL = '</div></div></main></div></div></div>'
assert preview_stage.endswith(STAGE_TAIL), preview_stage[-60:]
assert STAGE_HEAD.count(NOTE_OLD) == 1 and 'Planned' not in STAGE_HEAD
assert STAGE_HEAD.count('style="height:1460px"') == 1
STAGE_HEAD = STAGE_HEAD.replace(NOTE_OLD, NOTE_NEW)
STAGE_HEAD = STAGE_HEAD.replace('style="height:1460px"',
                                'style="height:%dpx"' % STAGE_HEIGHT)
assert STAGE_HEAD.endswith('</div>') and '<div class="pf-note">' in STAGE_HEAD

MONO = ('font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;'
        'overflow-wrap:anywhere')
LINE_STYLE = 'font-size:12.5px;color:var(--t2);overflow-wrap:anywhere'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def row(label, proves):
    return (
        '<div class="pf-chk"><svg class="ic sm" aria-hidden="true"><use '
        'href="#i-minus"/></svg><div><b>skipped</b> <small '
        'style="display:inline"><span style="%s">%s</span></small><small>no '
        'exit code · 0 ms · commit a41c9e2</small><div class="pf-p"><i>Proves:'
        '</i> %s</div></div></div>' % (MONO, esc(label), esc(proves)))


def new_stage():
    checks = (
        '<div class="pf-sec"><div class="pf-sh"><b>Checks</b><span '
        'class="pf-n">0 of 4 passed</span></div>'
        + ''.join(row(l, p) for l, (_, _, p) in zip(LABELS, LIMITS))
        + '</div>')
    unverified = (
        '<div class="pf-sec"><div class="pf-sh"><b>Not verified</b></div>'
        '<div style="display:flex;flex-direction:column;gap:4px">'
        + ''.join('<span style="%s">%s</span>' % (LINE_STYLE, esc(l))
                  for l in LABELS)
        + '</div></div>')
    out = STAGE_HEAD + checks + unverified + STAGE_TAIL
    assert out.count('<div') == out.count('</div>')
    assert imbalance(out) == (0, 0), imbalance(out)
    assert out.count('<b>skipped</b>') == 4
    assert out.count('no exit code · 0 ms · commit a41c9e2') == 4
    assert out.count('Proves:') == 4
    assert 'Planned' not in out and 'class="st planned"' not in out
    assert 'pf-chip2' not in out and 'role="img"' not in out
    for label in LABELS:
        assert out.count(esc(label)) == 2, label[:40]
    return out


NEW_STAGE = new_stage()


def build_section(sid, h2, cap, stage):
    out = ('<section id="%s"><h2>%s</h2><p>%s</p>%s</section>'
           % (sid, h2, cap, stage))
    assert out.count('<section id="%s">' % sid) == 1
    assert out.count('id="%s"' % sid) == 1
    assert out.count(PIN) == 1, (sid, out.count(PIN))
    assert out.count('</h2>') == 1 and out.count('</p>') == 1
    assert imbalance(out) == (0, 0), (sid, imbalance(out))
    return out


NEW_SECTION = build_section(NEW_ID, NEW_H2, add_pin(CAP_NEW, NEW_ID),
                            NEW_STAGE)
assert first_word(caption_of(NEW_SECTION, NEW_ID)) == 'Beta'
assert '(Planned)' not in NEW_H2


# --------------------------------------------------------------------------
# Expected old frames (a pure function of the current text).
def expected_four(sid, sec):
    cap = old_caps[sid]
    if PIN in cap:
        return sec, cap
    cap = sub1(cap, STALE_FOUR, NEW_FOUR, sid + ' stale web sentence')
    cap = cap + ' ' + NOTE_267
    cap = add_pin(cap, sid)
    return set_caption(sec, sid, old_caps[sid], cap), cap


def expected_narrow(sec):
    cap = old_caps[NARROW_ID]
    if PIN in cap:
        return sec, cap
    cap = sub1(cap, STALE_NARROW, NEW_NARROW, NARROW_ID + ' stale sentence')
    cap = cap + ' ' + NOTE_267
    cap = add_pin(cap, NARROW_ID)
    return set_caption(sec, NARROW_ID, old_caps[NARROW_ID], cap), cap


def expected_kc10(sec):
    cap = old_caps[KC10_ID]
    if PIN in cap:
        return sec, cap
    cap = sub1(cap, KC10_OLD_OPEN, KC10_NEW_OPEN, 'kc10 opening')
    cap = sub1(cap, KC10_OLD_B, KC10_NEW_B, 'kc10 title sentence')
    cap = sub1(cap, KC10_OLD_C, KC10_NEW_C, 'kc10 sample sentence')
    cap = sub1(cap, KC10_OLD_D, KC10_NEW_D, 'kc10 tail')
    cap = add_pin(cap, KC10_ID)
    out = set_caption(sec, KC10_ID, old_caps[KC10_ID], cap)
    out = sub1(out, KC10_OLD_LINE, KC10_NEW_LINE, 'kc10 body line')
    out = sub1(out, KC10_PILL_OLD, KC10_PILL, 'kc10 Planned pill')
    assert imbalance(out) == imbalance(sec), (imbalance(out), imbalance(sec))
    return out, cap


EXPECTED = {}
EXPECTED_CAPS = {}
for _sid in FOUR_IDS:
    EXPECTED[_sid], EXPECTED_CAPS[_sid] = expected_four(_sid, old_crew[_sid])
EXPECTED[NARROW_ID], EXPECTED_CAPS[NARROW_ID] = expected_narrow(
    old_crew[NARROW_ID])
EXPECTED[KC10_ID], EXPECTED_CAPS[KC10_ID] = expected_kc10(old_crew[KC10_ID])
EXPECTED[NEW_ID] = NEW_SECTION
EXPECTED_CAPS[NEW_ID] = caption_of(NEW_SECTION, NEW_ID)

applied = {sid: (old_crew[sid] == EXPECTED[sid]) for sid in OLD_IDS}
new_applied = APPLIED and read_section(crew_before, NEW_ID) == NEW_SECTION
toc_applied = TOC_NEW in toc
print('Pass 267 state: %d/%d existing frames applied; new frame %s; toc %s'
      % (sum(applied.values()), len(OLD_IDS),
         'applied' if new_applied else ('present but different' if APPLIED
                                        else 'absent'),
         'applied' if toc_applied else 'old'))
ALL = all(applied.values()) and new_applied and toc_applied
ANY = any(applied.values()) or APPLIED or toc_applied
if ANY and not ALL:
    _sid = next((s for s in OLD_IDS if not applied[s]), NEW_ID)
    missing(_sid, old_caps.get(_sid, ''),
            'all frames old or all already applied', 'fully old or fully applied',
            0)


def final_checks(crew, ids_before_with_new):
    """Everything that must hold once the pass is in."""
    assert crew.count(PIN) == len(OLD_IDS) + 1, crew.count(PIN)
    assert crew.count(PIN_SENTENCE) == len(OLD_IDS) + 1
    assert page1_before.count(PIN) == 0 and page2_before.count(PIN) == 0
    assert section_ids(crew) == ids_before_with_new
    assert crew.count('<section id=') == EXPECTED_CREW_SECTIONS + 1
    assert crew.count('<section') == crew.count('</section>')
    assert duplicate_ids(crew) == {}, duplicate_ids(crew)
    assert imbalance(crew) == crew_imbalance_before
    for sid in OLD_IDS + (NEW_ID,):
        sec = read_section(crew, sid)
        cap = caption_of(sec, sid)
        assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), sid
        assert imbalance(sec) == (0, 0) or sid in OLD_IDS, (sid, imbalance(sec))
        assert sec == EXPECTED[sid], sid
        assert cap == EXPECTED_CAPS[sid], sid
    # first words
    for sid in FOUR_IDS + (NARROW_ID,):
        assert first_word(caption_of(read_section(crew, sid), sid)) == 'Planned'
        assert 'the web does not draw it yet' not in caption_of(
            read_section(crew, sid), sid)
        assert '(Planned)</h2>' in read_section(crew, sid)
    assert first_word(caption_of(read_section(crew, NEW_ID), NEW_ID)) == 'Beta'
    assert first_word(caption_of(read_section(crew, KC10_ID), KC10_ID)) == (
        'Planned')
    assert '<h2>%s</h2>' % OLD_KC10_H2 in read_section(crew, KC10_ID)
    # kc10 stage
    kc = read_section(crew, KC10_ID)
    assert kc.count('Stopped ' + MID + ' budget</div>') == 1
    assert kc.count('>' + KC10_NEW_LINE + '</div>') == 1
    _kst = stage_html(kc)
    assert '500k' not in _kst and _kst.count('>Planned</span>') == 1
    assert 'always ' + LDQ + 'A trip wire' not in kc
    assert 'Planned, not built' not in kc
    # new frame sits right after pagecheck-visual
    ids = section_ids(crew)
    assert ids[ids.index(AFTER_ID) + 1] == NEW_ID
    assert ids[ids.index(NEW_ID) + 1] == NARROW_ID
    nav = crew[crew.index('<nav class="toc"'):crew.index('</nav>',
                                                          crew.index('<nav class="toc"'))]
    assert nav.count('<a ') == EXPECTED_CREW_SECTIONS + 1
    assert re.findall(r'<a href="#([^"]+)">', nav) == ids
    assert nav.count(TOC_NEW) == 1 and nav.count(TOC_OLD_KC10) == 1
    assert nav.index(TOC_VISUAL) + len(TOC_VISUAL) == nav.index(TOC_NEW)
    assert nav.index(TOC_NEW) + len(TOC_NEW) == nav.index(
        toc_link(NARROW_ID, 'Run page: page checks in a narrow window (640 px) (Planned)'))


if ALL:
    final_checks(crew_before, section_ids(crew_before))
    assert sha256(page1_bytes) == page1_sha and sha256(page2_bytes) == page2_sha
    print('already applied: crew page carries the pass-267 edits; nothing '
          'written')
    print('changed crew ids already present: %s; added: %s'
          % (', '.join(OLD_IDS), NEW_ID))
    print('pins already present: crew %d, page 1 0, page 2 0' % (
        len(OLD_IDS) + 1))
    print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
    print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
    print('crew bytes: %d (unchanged)' % crew_len)
    print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
          'sections %d; changed ids %d; added ids 1; skipped rows 4 (labels '
          'twice each); duplicate ids page 1 %s, page 2 %s, crew %s'
          % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS,
             EXPECTED_CREW_SECTIONS + 1, len(OLD_IDS), dups1_before, {},
             duplicate_ids(crew_before)))
    page1_size_guard(page1_len, 'already applied')
    for _sid in (NEW_ID, KC10_ID):
        print('%s final caption: %s'
              % (_sid, caption_of(read_section(crew_before, _sid), _sid)))
        print('%s final stage text: %s'
              % (_sid, stage_text(read_section(crew_before, _sid))))
    scan_other_frames(crew_before, 'crew-designs.html',
                      set(OLD_IDS) | {NEW_ID})
    for _path in sorted(glob.glob(os.path.join(ARTIFACTS,
                                               'engineer-designs*.html'))):
        scan_other_frames(read_text(_path), os.path.basename(_path), set())
    sys.exit(0)

# --------------------------------------------------------------------------
# Old state: exact preflight. Every target frame is read; a missing string
# prints that frame's caption and exits 1 without writing.
assert crew_before.count(PIN) == 0 and page1_before.count(PIN) == 0 and (
    page2_before.count(PIN) == 0)
for _sid in OLD_IDS:
    _cap = old_caps[_sid]
    if PIN in _cap or PIN in old_crew[_sid]:
        missing(_sid, _cap, 'pass-267 pin before the edit', 0,
                old_crew[_sid].count(PIN))
for _sid in FOUR_IDS + (NARROW_ID,):
    if first_word(old_caps[_sid]) != 'Planned':
        missing(_sid, old_caps[_sid], 'Planned caption first word', 'Planned',
                first_word(old_caps[_sid]))
    require(old_caps[_sid], 'Pass 223 note.', _sid, old_caps[_sid],
            'Pass 223 note')
for _sid in FOUR_IDS:
    require(old_caps[_sid], STALE_FOUR, _sid, old_caps[_sid],
            'stale web-does-not-draw sentence')
require(old_caps[NARROW_ID], STALE_NARROW, NARROW_ID, old_caps[NARROW_ID],
        'stale row-at-the-top sentence')
if first_word(old_caps[KC10_ID]) != 'Planned':
    missing(KC10_ID, old_caps[KC10_ID], 'Planned caption first word',
            'Planned', first_word(old_caps[KC10_ID]))
for _old, _what in ((KC10_OLD_OPEN, 'stale budget-words opening'),
                    (KC10_OLD_B, 'stale engine-line sentence'),
                    (KC10_OLD_C, 'sample-data sentence'),
                    (KC10_OLD_D, 'stale re-read tail')):
    require(old_caps[KC10_ID], _old, KC10_ID, old_caps[KC10_ID], _what)
require(old_crew[KC10_ID], '<h2>%s</h2>' % OLD_KC10_H2, KC10_ID,
        old_caps[KC10_ID], 'old h2')
require(old_crew[KC10_ID], KC10_OLD_LINE, KC10_ID, old_caps[KC10_ID],
        '500k tokens line')
require(old_crew[KC10_ID], KC10_PILL_OLD, KC10_ID, old_caps[KC10_ID],
        'Planned pill')
require(toc, TOC_VISUAL, AFTER_ID, old_caps[AFTER_ID], 'pagecheck-visual toc link')
assert crew_before.count('id="%s"' % NEW_ID) == 0

# --------------------------------------------------------------------------
# Edits.
crew_after = crew_before
for _sid in OLD_IDS:
    crew_after = sub1(crew_after, old_crew[_sid], EXPECTED[_sid],
                      'crew ' + _sid)
crew_after = sub1(crew_after, EXPECTED[AFTER_ID],
                  EXPECTED[AFTER_ID] + EXPECTED[NEW_ID], 'insert new frame')
crew_after = sub1(crew_after, TOC_VISUAL, TOC_VISUAL + TOC_NEW, 'toc new')
assert crew_after != crew_before

ids_after = section_ids(crew_after)
_expect_ids = list(ids_crew_before)
_expect_ids.insert(_expect_ids.index(AFTER_ID) + 1, NEW_ID)
assert ids_after == _expect_ids, 'crew section ids or order changed'
_attrs_expect = list(ids_crew_attrs_before)
_attrs_expect.insert(_attrs_expect.index(AFTER_ID) + 1, NEW_ID)
assert id_attributes(crew_after) == _attrs_expect, (
    'crew id attributes changed or duplicated')
assert duplicate_ids(crew_after) == {}, duplicate_ids(crew_after)

_pieces_new = [('crew ' + s, EXPECTED[s]) for s in OLD_IDS]
_pieces_new.append(('crew new', EXPECTED[NEW_ID]))
_pieces_new += [('toc new', TOC_NEW)]
_pieces_old = [('crew ' + s, old_crew[s]) for s in OLD_IDS]

# The new section and its toc link are insertions; revert them, then compare.
_reverted = crew_after
_reverted = sub1(_reverted, EXPECTED[AFTER_ID] + EXPECTED[NEW_ID],
                 EXPECTED[AFTER_ID], 'reverse new frame')
_reverted = sub1(_reverted, TOC_VISUAL + TOC_NEW, TOC_VISUAL, 'reverse toc new')
for _sid in reversed(OLD_IDS):
    _reverted = sub1(_reverted, EXPECTED[_sid], old_crew[_sid],
                     'reverse crew ' + _sid)
assert _reverted == crew_before, 'crew changed outside the target sections'
assert crew_before.count('\r') == crew_after.count('\r')
assert crew_before.endswith('\n') == crew_after.endswith('\n')
assert imbalance(crew_after) == crew_imbalance_before, (
    'crew page balance changed', crew_imbalance_before, imbalance(crew_after))

# Page 1 and page 2 are not edited: prove them byte for byte.
assert sha256(page1_bytes) == page1_sha and sha256(page2_bytes) == page2_sha
assert duplicate_ids(page1_before) == dups1_before
assert duplicate_ids(page2_before) == {}

final_checks(crew_after, ids_after)

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
crew_delta = crew_after_len - crew_len
assert crew_delta == (
    sum(blen(EXPECTED[s]) - blen(old_crew[s]) for s in OLD_IDS)
    + blen(EXPECTED[NEW_ID])
    + blen(TOC_NEW)), crew_delta
crew_after_sha = sha256(crew_after_bytes)

# --------------------------------------------------------------------------
print()
print('changed crew ids: %s' % ', '.join(OLD_IDS))
print('added crew id: %s (after %s)' % (NEW_ID, AFTER_ID))
print('toc edits: added link %s; the %s link keeps "(Planned)"'
      % (NEW_ID, KC10_ID))
for _sid in OLD_IDS:
    print('crew %s: %d -> %d bytes' % (_sid, blen(old_crew[_sid]),
                                       blen(EXPECTED[_sid])))
print('crew %s: new, %d bytes (stage height %d px)'
      % (NEW_ID, blen(EXPECTED[NEW_ID]), STAGE_HEIGHT))
for _l, _f, _c in zip(LABELS, FULL, CUT):
    print('label %d chars%s: %s' % (len(_l), ' (cut from %d)' % len(_f)
                                    if _c else '', _l))
print('pins: crew %d, page 1 0, page 2 0' % (len(OLD_IDS) + 1))
print('page 1 bytes: %d (unchanged; sha256 %s)' % (page1_len, page1_sha))
print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('crew sha256: %s -> %s' % (crew_sha, crew_after_sha))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d -> %d; changed ids %d; added ids 1; pins %d; skipped rows 4 with '
      'their labels twice each; toc links %d; duplicate ids page 1 %s, page 2 '
      '{}, crew %s'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         EXPECTED_CREW_SECTIONS + 1, len(OLD_IDS), len(OLD_IDS) + 1,
         EXPECTED_CREW_SECTIONS + 1, dups1_before, duplicate_ids(crew_after)))
print('unmatched exact strings: none')

scan_other_frames(crew_after, 'crew-designs.html', set(OLD_IDS) | {NEW_ID})
for _path in sorted(glob.glob(os.path.join(ARTIFACTS,
                                           'engineer-designs*.html'))):
    scan_other_frames(read_text(_path), os.path.basename(_path), set())

for _sid in (NEW_ID, KC10_ID):
    _sec = read_section(crew_after, _sid)
    print('%s final caption: %s' % (_sid, caption_of(_sec, _sid)))
    print('%s final stage text: %s' % (_sid, stage_text(_sec)))
for _sid in FOUR_IDS + (NARROW_ID,):
    print('%s final caption: %s'
          % (_sid, caption_of(read_section(crew_after, _sid), _sid)))

if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes, 'crew page changed on a dry run'
    assert read_bytes(READ1) == page1_bytes and read_bytes(READ2) == page2_bytes
    page1_size_guard(page1_len, 'dry run (not written)')
else:
    write_text(WRITE_CREW, crew_after)
    assert os.path.getsize(WRITE_CREW) == crew_after_len
    page1_size_guard(page1_len, 'after write (page 1 not written)')
    print('crew page updated: %s' % WRITE_CREW)
    print('page 1 not written: %s' % READ1)
    print('page 2 not written: %s' % READ2)
    assert read_bytes(WRITE_CREW) == crew_after_bytes
    assert read_bytes(READ1) == page1_bytes and read_bytes(READ2) == page2_bytes
    assert sha256(read_bytes(READ1)) == page1_sha
    assert sha256(read_bytes(READ2)) == page2_sha
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE_CREW))
    print('page 1 size on disk: %d bytes (unchanged)' % os.path.getsize(READ1))
    print('page 2 size on disk: %d bytes (unchanged)' % os.path.getsize(READ2))
    print('second run: prints "already applied" and writes nothing')

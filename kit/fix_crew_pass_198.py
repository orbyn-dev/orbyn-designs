"""Crew pass 198: the sidebar count is neutral, the narrow Needs you frames get their filter chips, the unknown-kind notification, and a stale-caption sweep.

App read at origin/main d912c99c5 (git show only, the app checkout never moved; tests read, not run).

Part 1 (lead ruling): the Crew count in the sidebar is NEUTRAL. Amber is for blocked or failing; the count is attention.
  crew-sidebar-row, needsyou-inbox, needsyou-empty  captions said amber. The pictures already draw it neutral (checked: 148 Crew rows, none amber).
Part 2: kc4-low-disk-floor-narrow was already re-judged to Planned for the layout in pass 185; nothing to change (see the audit note).
Part 3: gaps pass 191 skipped.
  needsyou-narrow-panel, needsyou-could-not-start-narrow, needsyou-daily-budget-stop-narrow, kc4-low-disk-task-row-narrow  gain the filter chips (NeedsYouInbox.tsx draws NeedsBar at any width).
     needsyou-narrow-panel also gets its sidebar count 3 (it drew 4 beside three cards, against the one-field rule).
  kc10-notify-unknown-kind  new, after kc10-notify-task-lost: the generic card for a kind this web has no words for (A7).
  kc9 pictures  "and N more" is plain text after the id link, not underlined (7 frames).
Part 4: stale captions re-judged against origin/main (see audit/pass-198-crew-gaps.md): artifacts route, Artifacts view, pull request link, Proof card premise,
  Coverage link and its way back, per-area escape counts, reviewer-backtest start-view page.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 198 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_198.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP198

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK198 = 'Pass 198 note.'
_SHA198 = 'd912c99c5'
_PRE198 = list(SECTIONS)
_IDS198 = [s[1] for s in _PRE198]


class _Bal198(_HP198):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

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


def _balance198(html):
    p = _Bal198()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx198(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass198: frame not found once', i, len(hits))
    return hits[0]


def _sub198(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass198: replace count', n, count, old[:110])
    return s.replace(old, new)


# ---------------------------------------------------------------- Part 1: the sidebar count is neutral
_NEUTRAL198 = ('The sidebar’s Crew count is neutral, not amber (lead ruling, pass 198): amber is for blocked or failing, and this count only says something waits. '
               'The colour is on the Needs you column and in the Inbox. The count is still Planned (CrewNavRow.tsx draws none today).')

_EDITS198 = {}   # id -> (list of (old, new, count) caption substitutions, note, picture function or None)


def _edit198(i, subs, note, pic=None):
    assert i not in _EDITS198
    _EDITS198[i] = (subs, note, pic)


_edit198('crew-sidebar-row',
         [('with a count only when something needs you (amber).', 'with a count only when something needs you (neutral, not amber).', 1)],
         'The words “(amber)” are corrected: ' + _NEUTRAL198 + ' The picture already draws the count neutral. The amber dot on a thread row (a worker asks the person something) is another element and stays amber.')
_edit198('needsyou-inbox',
         [('amber is on the sidebar and tab counts, and a chip turns amber only when its row is High risk or overdue',
           'the sidebar’s Crew count is neutral (amber is for blocked or failing), and a chip turns amber only when its row is High risk or overdue', 1)],
         'The sentence that put amber on the sidebar count is corrected. ' + _NEUTRAL198)
_edit198('needsyou-empty',
         [('The sidebar’s amber count is gone.', 'The sidebar’s Crew count is hidden at zero, and neutral when it shows.', 1)],
         'The word “amber” is dropped from the count. ' + _NEUTRAL198)

# ---------------------------------------------------------------- Part 3a: the filter chips on the narrow Needs you frames
_ROW198 = '<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1"><div class="cwcard csm">'
_RULE198 = 'Risk and reversibility only where the item’s data has them'


def _chips198(chips, sidebar=None):
    strip = ('<div class="cwtool" style="flex-wrap:wrap;padding:8px 20px">'
             + ''.join('<span class="fil%s">%s %d</span>' % (' on' if k == 0 else '', label, n) for k, (label, n) in enumerate(chips))
             + '<span style="margin-left:auto">%s</span></div>' % _RULE198)

    def f(s):
        out = _sub198(s, _ROW198, strip + _ROW198)
        if sidebar is not None:
            old = 'Crew<span class="cwpv">Preview</span><span class="n">'
            assert out.count(old) == 1
            out = _re.sub(r'(Crew<span class="cwpv">Preview</span><span class="n">)\d+(</span>)', lambda m: m.group(1) + str(sidebar) + m.group(2), out, count=1)
        return out
    return f


_CHIPS198 = ('The filter chip strip is added above the cards. NeedsYouInbox.tsx draws NeedsBar above the list at any width, so the 320 px panel has it too (web/src/features/crew/needsyou/NeedsYouInbox.tsx, NeedsYou.tsx): '
             '“Needs you” with the total first, then one chip for each kind that has an item, in the order and with the words of model.ts (KIND_FILTER, NEEDS_KINDS) and the counts of assemble.ts viewOf, then the one rule sentence (CHIP_NOTE). '
             'Tests on the wide inbox: inbox.test.tsx “lists held commands, the break on main and a background run, ranked, with the one count over all of them” and “a filter shows one kind and says which is pressed”. '
             'The 320 px test, panel.test.tsx “draws one card per item in a narrow panel, with the kind first and no rank”, asserts the cards of another scenario and not the strip, so the strip at this width is read from the code and not asserted: '
             'that part is Planned for the layout. The cards are unchanged.')

_edit198('needsyou-narrow-panel',
         [],
         _CHIPS198 + ' Here the chips are Needs you 3, Approvals 1, Questions 1 and Conflicts 1; Questions and Conflicts have no route behind them (LIVE_KINDS in model.ts), so those two chips are Planned with their cards. '
         'The sidebar’s Crew count drew 4 beside three cards; it reads the same field as the Inbox, so it is 3 now (a neutral count, Planned).',
         _chips198([('Needs you', 3), ('Approvals', 1), ('Questions', 1), ('Conflicts', 1)], sidebar=3))
_edit198('needsyou-could-not-start-narrow',
         [],
         _CHIPS198 + ' Here: Needs you 2 and Could not start 2. The sidebar’s 2 is the same field’s count (neutral).',
         _chips198([('Needs you', 2), ('Could not start', 2)]))
_edit198('needsyou-daily-budget-stop-narrow',
         [('Built: orbyn-engineering #856 (NeedsCard); nothing on it is Planned.',
           'Built: orbyn-engineering #856 (NeedsCard); nothing on the cards is Planned (the chip strip added in pass 198 is Planned for the layout, see the note at the end).', 1)],
         _CHIPS198 + ' Here: Needs you 2 and Background 2. The sidebar’s 2 is the same field’s count (neutral).',
         _chips198([('Needs you', 2), ('Background', 2)]))
_edit198('kc4-low-disk-task-row-narrow',
         [],
         _CHIPS198 + ' Here: Needs you 2 and Could not start 2, with the Planned pills the two cards already carry. The sidebar’s 2 is the same field’s count (neutral).',
         _chips198([('Needs you', 2), ('Could not start', 2)]))

# ---------------------------------------------------------------- Part 3b: "and N more" is plain text after the id link
_U198 = _re.compile(r'(<u [^>]*>Task [0-9a-f]+)( and \d+ more)(</u>)')
_KC9_198 = ['kc9-skill-proposal-review', 'kc9-skill-proposal-review-narrow', 'kc9-skill-proposal-review-refused', 'kc9-skill-proposal-approving',
            'kc9-skill-proposal-approve-failed', 'kc9-skill-proposal-review-stale', 'kc9-skill-proposal-skill-added']


def _underline198(s):
    out = _U198.sub(lambda m: m.group(1) + m.group(3) + m.group(2), s)
    assert out != s
    return out


for _i in _KC9_198:
    _edit198(_i, [], 'In the Based on row, “ and N more” is plain text after the id link, as BasedOn draws it (web/src/features/crew/lessons/proposals/SkillProposalPage.tsx: EvidenceId, then the text); '
                     'the earlier picture underlined it with the id. Only the underline changed.', _underline198)

# ---------------------------------------------------------------- Part 4: stale captions
_RUNLINK198 = ('GET /api/crew/flow/run-link (crates/orbyn-core/src/crew/flow/run_page.rs crew_run_link; crates/orbyn-core/src/crew/tests/run_link.rs)')
_TASKART198 = ('the artifacts route is built (GET /api/crew/flow/tasks/{id}/artifacts, crates/orbynd/src/routes/crew_tasks.rs; crew_tasks_tests.rs the_artifacts_read_answers_one_task_and_keeps_the_key_out) '
               'and the web’s Artifacts view reads it, naming each check by its kind and id and never by its own text, with its outcome (web/src/features/crew/flow/live/TaskArtifacts.tsx, opened from the task zoom; '
               'TaskArtifacts.test.tsx “draws the checks, the artifacts they named and the diff pinned to the commit the task started from”), so a check’s name and result are built, and the graph and popovers drawn here are still the design’s;')
_NOTE_ART198 = ('The sentence “the artifacts route is not built” is corrected: the route is built and the web’s Artifacts view reads it (see the sentence above). '
                'Still Planned there (the view says so itself): the brief, the findings, the pull request, the author, branch and lease, and a pruned mark. The Gates view (TaskGates.tsx; TaskGates.test.tsx) is built the same way.')

for _i in ['flow-check-failed', 'flow-artifacts', 'flow-gates', 'flow-artifact-pruned', 'lane-anatomy', 'lane-security', 'lane-finding']:
    _subs = [('A check’s name and result are Planned (the artifacts route is not built);', 'A check’s name and result: ' + _TASKART198, 1)]
    if _i == 'flow-artifacts':
        _subs.append(('Re-run all (Re-run a check) is Planned: the app has no artifact view to run it from.',
                      'Re-run all (Re-run a check) is Planned: the app’s Artifacts view (TaskArtifacts.tsx) is read only, so it has no re-run to run it from.', 1))
    if _i == 'flow-artifact-pruned':
        _subs.append(('Re-run the check is Planned here: the app has no artifact view to run it from.',
                      'Re-run the check is Planned here: the app’s Artifacts view (TaskArtifacts.tsx) is read only and has no re-run.', 1))
    _edit198(_i, _subs, _NOTE_ART198 + (' The Artifacts view exists, so “no artifact view” is corrected to “read only”.' if _i in ('flow-artifacts', 'flow-artifact-pruned') else ''))

_PRFLOW198 = ('Crew has no link to a pull request in v1.',
              'The Flow zoom draws none of them (no PR card, PR lanes or CI on the PR: git grep finds none under web/src/features/crew/flow/live). '
              'The link from a pull request to the task that made it does exist since the Run page: a pull request page draws a Run tab from ' + _RUNLINK198 + ', and the Run page carries the pull request’s number, branch and commit '
              '(web/src/features/pulls/detail/PullDetail.tsx; PullDetail.test.tsx “the Run tab”), so “no link in v1” no longer holds; that tab is the Run page, not the PR parts drawn here.')
for _i in ['flow-task', 'flow-artifact-diff', 'flow-artifacts', 'flow-lanes-many', 'flow-skipped', 'flow-offline', 'flow-pr-review', 'flow-you-ready', 'flow-you-rule', 'flow-you-waiting-on', 'flow-you-off', 'flow-artifact-pruned']:
    _prev = _EDITS198.get(_i)
    if _prev is None:
        _edit198(_i, [(_PRFLOW198[0], _PRFLOW198[1], 1)],
                 'The sentence “Crew has no link to a pull request in v1” is corrected: a pull request page now draws a Run tab from the run link (see the sentence above). The PR card, the PR lanes and CI on the PR stay Planned.')
    else:
        _EDITS198[_i] = (_prev[0] + [(_PRFLOW198[0], _PRFLOW198[1], 1)], _prev[1] + ' The sentence “Crew has no link to a pull request in v1” is corrected too: a pull request page now draws a Run tab from the run link. The PR card, the PR lanes and CI on the PR stay Planned.', _prev[2])

_PROOF_OLD198 = 'Planned: Crew has no crew-to-PR link in v1 (no table, no route), so the Proof from Crew card on a pull request page is not built.'
_PROOF_NEW198 = ('Planned: the Proof from Crew card on a pull request page is not built (the web draws no such card: git grep finds no “Proof from Crew” under web/src). '
                 'The old reason, that Crew has no crew-to-PR link (no table, no route), no longer holds: the service answers which task made a pull request (' + _RUNLINK198 + '), and a pull request page draws a Run tab from it '
                 '(PullDetail.tsx; PullDetail.test.tsx “the Run tab”). That tab is the task’s Run page (the runpage frames of the Engineer designs), not this card; the signed proof, its Verify step and the stale-head check stay Planned '
                 '(docs/crew-run-page.md: the pull request URL and head are not recorded, so the page cannot say a proof is stale).')
for _i in ['proof-pr', 'proof-verify', 'proof-same-engine', 'proof-stale', 'proof-failed-verify', 'proof-none', 'proof-narrow-window']:
    _edit198(_i, [(_PROOF_OLD198, _PROOF_NEW198, 1)], 'The reason “no crew-to-PR link (no table, no route)” is corrected; the card stays Planned. Label unchanged.')

_EDGE198 = 'The web’s Coverage link and its way back are built; the narrow arrangement is not measured by a test (the web tests run without layout), so a narrow frame’s layout is Planned for the layout.'
for _i in ['entry-crew-coverage-link-capacity', 'entry-crew-coverage-link-capacity-narrow']:
    _edit198(_i, [
        ('it reads GET /api/crew/capacity/coverage and has no entry in the app today (it opens only by its Preview hash).',
         'it reads GET /api/crew/capacity/coverage and has an entry in the app: this link on the Review coverage row (web/src/features/crew/capacity/live/CoverageLink.tsx, drawn by LiveSettings.tsx; '
         'web/src/features/crew/entry.test.tsx “the Review coverage row has a Coverage link beside its value that opens the coverage map for the project”).', 1),
        ('the app has no back control today, so Engineering builds it. Not built: this link, which Engineering builds.',
         'the app draws that back link (LiveCoverage.tsx; entry.test.tsx “opened from the Review capacity sheet, offers Back to Review capacity, which returns to that sheet for the project”). Built: this link and its way back.', 1),
    ], 'The “not built” sentences are corrected. ' + _EDGE198)
for _i in ['entry-crew-coverage-link-log', 'entry-crew-coverage-link-log-narrow-window', 'entry-crew-coverage-link-log-narrow-panel']:
    _edit198(_i, [
        ('Not built: this link, which Engineering builds; the log itself is built.',
         'Built: this link (web/src/features/crew/escape/live/LogHead.tsx draws CoverageLink for the log; head.test.tsx “sits after Coverage and before the project chip, and the possible list has it too”; '
         'entry.test.tsx “opens the live escape log by its address, with a Coverage link before the project chip for the same project”), and the log itself is built. '
         'head.test.tsx “opens the escape settings, and draws at the full width, in a 640 px window and in the 320 px panel” asserts the Coverage link only in the panel; none asserts where it sits at 640 px.', 1),
    ], 'The “not built” sentence is corrected. ' + _EDGE198)
for _i in ['entry-crew-coverage-back-capacity', 'entry-crew-coverage-back-capacity-narrow-window', 'entry-crew-coverage-back-capacity-narrow-panel',
           'entry-crew-coverage-back-log', 'entry-crew-coverage-back-log-narrow-window', 'entry-crew-coverage-back-log-narrow-panel']:
    _which = ('opened from the Review capacity sheet, offers Back to Review capacity, which returns to that sheet for the project' if 'capacity' in _i
              else 'opened from the escape log, offers Back to escapes, which returns to the log for the project')
    _edit198(_i, [
        ('The app has no back control on the coverage page today (read from the code), so Engineering builds it;',
         'The app draws this back control (web/src/features/crew/capacity/live/LiveCoverage.tsx; web/src/features/crew/entry.test.tsx “' + _which + '”, “the way back is the first thing on the page, above the title”);', 1),
    ], 'The sentence “the app has no back control” is corrected. ' + _EDGE198)

_COUNTS198 = ('crates/orbynd/src/routes/crew_escapes.rs and crew_escapes_tests.rs counts_answer_one_areas_engines_and_bad_input_is_refused')
_edit198('escape-route-counts',
         [('The per-area counts route (GET /api/crew/escapes/counts) is not built, so these are Planned,',
           'Service built and tested (' + _COUNTS198 + '): the per-area counts route (GET /api/crew/escapes/counts) answers one area’s merges and escapes per engine. The web does not read it (git grep finds it only under crates), so these are Planned,', 1)],
         'The sentence “the per-area counts route is not built” is corrected: the service has it, the web does not draw it. Label unchanged (Planned).')
_edit198('escape-route-shifted',
         [('and the per-area counts route is not built.',
           'and the per-area counts route is built in the service (' + _COUNTS198 + ') but nothing in the web reads it.', 1)],
         'The sentence “the per-area counts route is not built” is corrected: the service has it, the web does not draw it. Label unchanged (Planned).')

_SV198_OLD = 'Not built, and what Engineering builds from this frame: the page reading start-view (the web page reads the estimate only today and still prints Not shown for these rows).'
_SV198 = {
    'entry-crew-backtest-page': ('entry.test.tsx “shows the not-approved line first, then the rows from the estimate and the last run’s lanes and budgets”', 'start-view.test.tsx “draws Not set and None yet without inventing a lane when the project never ran a backtest”'),
    'entry-crew-backtest-page-not-measured': ('entry.test.tsx “says Not measured when the escape log cannot say (-not-measured)”',),
    'entry-crew-backtest-page-no-history': ('entry.test.tsx “with no pull request old enough, says none yet and disables Open the estimate with its reason (-no-history)”',),
    'entry-crew-backtest-page-running': ('entry.test.tsx “a run in progress replaces the not-approved line with a banner that opens its report (-running)”',),
    'entry-crew-backtest-page-last-finished': ('start-view.test.tsx “reads the last run’s lanes, kinds and per-engine budgets” (no test names the finished state by itself)',),
    'entry-crew-backtest-page-last-stopped': ('start-view.test.tsx “reads the last run’s lanes, kinds and per-engine budgets” (no test names the stopped state by itself)',),
    'entry-crew-backtest-page-loading': ('entry.test.tsx “draws the title, intro and not-approved line while the estimate is read, with the status read out (-loading)”',),
    'entry-crew-backtest-page-error': ('entry.test.tsx “fails closed when the estimate can’t be read: one red banner, no rows, and Try again reads again (-error)”',),
    'entry-crew-backtest-page-narrow-window': ('start-view.test.tsx “marks the sheet narrow at 640 px and keeps each lane and budget on one line”',),
    'backtest-lanes-reading': ('start-view.test.tsx “reads the lanes and budgets quietly while they load”',),
    'backtest-lanes-error': ('start-view.test.tsx “fails closed in one quiet notice, keeps the estimate rows, and Try again reads only the start view”',),
    'backtest-lanes-kind-not-recorded': ('start-view.test.tsx “shows Kind not recorded for a lane whose kind is null, never Review”',),
    'backtest-lanes-budget-not-set': ('start-view.test.tsx “lists one budget per engine and never sums them, and an engine without one reads Not set”',),
    'backtest-lanes-last-failed': ('start-view.test.tsx “names a failed last run and opens its report, with no list of past backtests”',),
    'backtest-lanes-narrow-window': ('start-view.test.tsx “marks the sheet narrow at 640 px and keeps each lane and budget on one line”',),
    'backtest-lanes-data-map': ('start-view.test.tsx “reads the last run’s lanes, kinds and per-engine budgets”',),
}
for _i, _tests in _SV198.items():
    _edit198(_i, [(_SV198_OLD,
                   'Built since this was written: the page reads start-view and draws the last run’s lanes, kinds and per-engine budgets (web/src/features/crew/backtest/live/, web/src/features/crew/entry.test.tsx, start-view.test.tsx). '
                   'Tests that name this frame’s state: ' + ' and '.join(_tests) + '. The page still draws no Start and no Stop (entry.test.tsx “draws no start and no stop, and opening it sends only the two reads”).', 1)],
             'The sentence “Not built … the web page reads the estimate only today” is corrected: the page reads start-view. The other claims of this caption were not re-judged here.')

_ALL198 = set(_EDITS198)


# ---------------------------------------------------------------- Part 3c: the unknown-kind notification (A7)
_SIB198 = 'kc10-notify-start-refused'
_AFTER198 = 'kc10-notify-task-lost'
_NEW198 = 'kc10-notify-unknown-kind'

_DESC_UNKNOWN198 = (
    'Beta for the words, with the limits below. When the service sends a Needs you item of a kind this web has no words for, the card is generic: the title “Crew needs you”, one line from the item’s own reason '
    '(cut at 120 characters like every line, and no line at all when the service sent no reason), and a click opens the Needs you inbox. This is the default branch of noticeOf in web/src/features/crew/notify/text.ts. '
    'Test: text.test.ts “draws a task whose worker could not be stopped and a manual check” asserts it for a made-up kind: the title “Crew needs you”, the line “Look at this.” and the target, the inbox. '
    'In a group of three or more, a kind the web does not know is counted under “items” (text.test.ts “adds the kinds that share a noun and puts unknown kinds under items”). '
    'Today this is a safety net and not a state a person reaches: the service sends only the twelve kinds the web names (NOUNS in text.ts), so the card appears only when a newer service adds a kind before this web learns its words. '
    'Limits: the hook that raises every card (useCrewNotifications.ts) is tested for other kinds (notify.test.tsx “raises two single cards for two items”) and no test raises a card for an unknown kind; the click target is asserted in text.test.ts, not by clicking. '
    'The inbox builds its rows from its own sources, so a row for this kind is not promised, and the picture says so. The gates are the other kc10 cards’: raised only while Thread notifications in Settings › General is on, the window is in the background and the permission already reads granted; '
    'Crew never asks for the permission; the service is asked first, so another window never repeats it. The card is drawn here in our neutral style to show the words; macOS and Windows draw their own, with the app’s name and icon, and the click is all the card offers. '
    'Sample data: the line and the time are examples. App read at origin/main ' + _SHA198 + ' (git show only; tests read, not run). ' + _MARK198)


def _unknown_pic198(s):
    s = _sub198(s, '<div class="pe-ot" style="overflow-wrap:anywhere">Could not start</div>', '<div class="pe-ot" style="overflow-wrap:anywhere">Crew needs you</div>')
    s = _sub198(s, '<div style="overflow-wrap:anywhere">Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.</div>', '<div style="overflow-wrap:anywhere">Something new is waiting for a person.</div>')
    s = _sub198(s, ' the Needs you inbox, where its “Could not start” row has Dismiss.', ' the Needs you inbox. The inbox builds its rows from its own sources, so a row for this kind is not promised.')
    return s


# ---------------------------------------------------------------- apply
def _apply198():
    for i in _ALL198 | {_AFTER198, _SIB198}:
        assert _MARK198 not in SECTIONS[_idx198(i)][3]
    changed = 0
    pics = 0
    for i, (subs, note, pfn) in _EDITS198.items():
        k = _idx198(i)
        g, kid, t, d, s = SECTIONS[k]
        for old, new, n in subs:
            d = _sub198(d, old, new, n)
        d = d + ' ' + _MARK198 + ' ' + note
        pic = s
        if pfn is not None:
            pic = pfn(s)
            assert pic != s, ('pass198: picture unchanged', i)
            assert _balance198(pic) == _balance198(s), ('pass198: html.parser balance differs', i)
            pics += 1
        SECTIONS[k] = (g, kid, t, d, pic)
        changed += 1
    sib = SECTIONS[_idx198(_SIB198)]
    npic = _unknown_pic198(sib[4])
    assert _balance198(npic) == _balance198(sib[4])
    assert _NEW198 not in _IDS198
    at = _idx198(_AFTER198) + 1
    SECTIONS.insert(at, (sib[0], _NEW198, 'Device notification: a kind this web has no words for', _DESC_UNKNOWN198, npic))
    # asserts
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS198[:at] + [_NEW198] + _IDS198[at:] and len(SECTIONS) == len(_PRE198) + 1
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE198:
        n = by[old[1]]
        if old[1] in _ALL198:
            assert n[3].count(_MARK198) == 1 and old[0] == n[0] and old[2] == n[2], ('pass198: mark, group or title', old[1])
            assert '—' not in n[3][len(old[3]):], ('pass198: em dash in the added caption text', old[1])
        else:
            assert n == old, ('pass198: another section changed', old[1])
    assert by[_NEW198][3].count(_MARK198) == 1 and by[_NEW198][3].startswith('Beta')
    assert '<' not in by[_NEW198][3] and '>' not in by[_NEW198][3] and '—' not in by[_NEW198][3]
    for i in _ALL198:
        added = by[i][3][len(dict((s[1], s[3]) for s in _PRE198)[i]):]
        assert '<' not in added and '>' not in added, ('pass198: angle bracket in the added caption text', i)
    print('crew pass 198: %d frames edited (%d pictures), %s added; %d screens, ids stable' % (changed, pics, _NEW198, len(SECTIONS)))


if any(_MARK198 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 198: already applied, nothing to do')
else:
    _apply198()

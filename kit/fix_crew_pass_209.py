"""Crew pass 209: re-judge the Planned Crew frames whose app half has been built since their captions were written.

App read at origin/main b253ab1e7 (after orbyn-engineering #1918; git show only, the app checkout never moved; tests read, not run).
Evidence per frame: audit/pass-209-crew-rejudge.md. The list of candidates came from audit/buildable-now-2026-11-29.md.

What this pass changes (no frame is added or removed; ids stay):
  kc8-stopped-reasons                      Planned -> Beta. #1913 draws the sentence per stop reason. Picture redrawn: the app draws the sentence alone (no bold "Stopped" and dot in front).
  kc8-resumed-stopped-again                Planned -> Beta. Same #1913 (the engine-error pair). Picture redrawn: the sentence alone, no "Stopped . engine error:" prefix.
  kc8-stopped-could-not-start-dismissed    Planned -> Beta. board.test.tsx names both cards.
  needs-one-source-idle                    Planned -> Beta for the Map header word (#1915). Picture redrawn: "... 0 need you . Idle" under the crew chip as the app draws it; the crew chip and its Planned mark are gone (no web screen draws a crew-level chip).
  capacity-settings-editor, -error         Planned -> Beta (LiveSettings.tsx, live.test.tsx). Footer Planned mark removed.
  capacity-settings-editor-narrow          stays Planned for its layout only (built, no test asserts the stacking); its mark now says so.
  capacity-settings, -unset, -saved-off, -paused-banner, -no-plan, entry-crew-coverage-link-capacity(-narrow)
                                           the Planned mark on Change the limit / Set a limit is removed (both open the editor); captions corrected.
  classes-pinned-ref-blocked               Planned -> Beta (PathClasses.tsx, PathClassesPinned.test.tsx). Mark removed.
  crew-sidebar-row, needsyou-inbox, needsyou-empty, needs-one-source-board, -board-narrow-panel, -working-board, -cleared, -review-queue, -inbox, kc8-*
                                           the sidebar Crew count sentences: built (#1914, CrewNavRow.tsx, flow.test.tsx).
  needs-one-source-inbox                   the "Tell Eng 1: read this wait once" request is answered (the Inbox never reads command_approval from the field). Row 4 and the Merges chip re-verified, unchanged.
  pagecheck-*                              stay Planned; captions say what #1911 did and did not change, and that nothing registers a browser host yet.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 209 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_209.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP209

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK209 = 'Pass 209 note.'
_PRE209 = list(SECTIONS)
_IDS209 = [s[1] for s in _PRE209]


class _Bal209(_HP209):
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


def _balance209(html):
    p = _Bal209()
    p.feed(html)
    return p.bad, len(p.stack)


_APP209 = 'origin/main b253ab1e7'
_READ209 = 'Re-read at ' + _APP209 + ' (git show only, the app checkout never moved; tests read, not run).'

# ---------------------------------------------------------------- shared pieces
_HEADPILL209 = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_CAPPILL209 = ('<span class="cwpv" style="height:16px" title="Planned: the app draws no editor for the limit, the sampling or the pause switch; '
               'nothing here is sent">Planned</span>')
_CLASSPILL209 = '<span class="cwpv" title="Planned: the panel does not draw the default-branch block yet">Planned</span>'
_NARROWPILL209 = ('<span class="cwpv" style="height:16px" title="Planned: built (LiveSettings.tsx stacks the sheet under 640 px, measured on the sheet) '
                  'but no test asserts the stacking">Planned</span>')

_NAV_TEST209 = 'web/src/features/crew/flow/live/flow.test.tsx “counts what waits for the person, the Inbox\'s own number, and draws no count at zero”'
_NAV_BUILT209 = ('It is built (pass 209): CrewNavRow.tsx draws it in the muted ink after the Preview label, from the Inbox\'s own read, and draws nothing at zero or '
                 'while the read is not known (orbyn-engineering #1914; ' + _NAV_TEST209 + ').')
_NAV_OLD209 = ('It is Planned: the app draws none today (web/src/features/crew/flow/live/CrewNavRow.tsx draws the icon, “Crew” and the Preview label only), '
               'so it is no part of a Beta claim.')

_SB_BLOCK209 = [(_NAV_OLD209, _NAV_BUILT209)]

_CAPEDIT_OLD209 = ('Planned: the editor (every control on this page) and its Save and Cancel; the app has no control that writes these settings. '
                   'Its client already sends {project, limit, sampling, pause_enabled} to the Person-only settings route, and a load, a refresh or a Try again of a read never sends it. '
                   'The pause switch is off until a person turns it on. Built: the page, its rows and their wording.')
_CAPEDIT_HEAD209 = ('Built and tested (pass 209): the editor and its Save and Cancel (web/src/features/crew/capacity/live/LiveSettings.tsx). Save sends '
                    '{project, limit, sampling, pause_enabled} to the Person-only settings route once, and a load, a refresh or a Try again of a read never sends it. ')
_CAPEDIT_PAUSE209 = 'The pause switch is off until a person turns it on. Built: the page, its rows and their wording.'
_LIVETEST209 = 'web/src/features/crew/capacity/live/live.test.tsx'

_CAP707_OLD209 = ('draws this page read only on a Preview build (hash #/preview/crew/capacity-live-settings and #/preview/crew/capacity-live-coverage, only while Crew Preview is on); '
                  'nothing on it sends a write.')
_CAP707_NEW209 = ('draws this page on a Preview build (hash #/preview/crew/capacity-live-settings and #/preview/crew/capacity-live-coverage, only while Crew Preview is on); '
                  'it is read only until a person opens the editor, and only Save writes (LiveSettings.tsx; ' + _LIVETEST209 + ').')


def _note209(text):
    return ' Pass 209 note. ' + text + ' ' + _READ209


# ---------------------------------------------------------------- per-frame edits: id -> dict(title=bool, d=[(old,new)], s=[(old,new,count)], note=str)
_EDITS209 = {}

# 1. the words on a stopped card (#1913)
_EDITS209['kc8-stopped-reasons'] = dict(
    title=True,
    d=[
        ('Planned: the words for each reason a task stops.',
         'Beta: built in the web and tested (orbyn-engineering #1913, c306381d6; pass 209). The words for each reason a task stops.'),
        (', but the web draws no stop sentence on a stopped card (BoardView.tsx reads no stop reason and no stop detail), so the card shows none of the five lines below today. '
         'Eng 1 asked for the words; the wording here is the Designer’s proposal sent to Eng 1, and it stays Planned until the web draws it and a test names it.',
         ', and the web draws the line (web/src/features/crew/board/model.ts STOP_SENTENCE and stopLine, drawn by BoardView.tsx on a card that is not a refused start). '
         'The five sentences are the ones this frame proposed, word for word. The test is web/src/features/crew/board/board.test.tsx “draws each stopped card\'s sentence for its stop reason, '
         'the service\'s own first, and nothing for a cancelled card or an unknown reason”: it asserts each of the five sentences, the engine-error pair, the service\'s own sentence winning, '
         'and no line, no amber and no raw code on a cancelled card or an unknown reason.'),
        ('“Stopped · ” then the sentence, in the muted colour like any other card line',
         'the sentence alone (the app draws no “Stopped · ” in front of it, because the column already says Stopped; the picture is redrawn to match), in the muted colour like any other card line'),
    ],
    s=[(_HEADPILL209, '', 1),
       ('<b style="font-weight:500;color:var(--t2)">Stopped</b> · ', '', 5)],
    note=('Re-judged after #1913: Beta; the earlier lines of this caption that say the web draws no stop sentence are superseded. The picture is redrawn: the app draws the sentence alone (BoardView.tsx draws stopLine(card) in a muted line; nothing in front), '
          'so the bold “Stopped” and the dot are removed from the five cards, and the Planned mark on the page header is removed. '
          'Limit: board.test.tsx runs the real board on the mock service in jsdom, so the muted colour and the wrapping are not asserted.'),
)

# 2. a task that died again after resuming (#1913, the engine-error pair)
_EDITS209['kc8-resumed-stopped-again'] = dict(
    title=True,
    d=[
        ('Planned in part: the stop sentence on the card.',
         'Beta (pass 209): the stop sentence on the card is built (orbyn-engineering #1913, c306381d6).'),
        ('but BoardView.tsx draws no stop sentence on a stopped card and reads no stop detail, so the card in the Stopped · Cancelled column shows neither sentence.',
         'and since #1913 BoardView.tsx draws the stop sentence on the stopped card too (web/src/features/crew/board/model.ts stopLine: the engine-error sentence, and with the stop detail worker_stopped_twice the second sentence after it; '
         'board.test.tsx “draws each stopped card\'s sentence for its stop reason, the service\'s own first, and nothing for a cancelled card or an unknown reason” asserts both, the “Engine task” and the “Twice task”).'),
        ('the second sentence is Planned.',
         'the second sentence follows it when the task read carries the stop detail worker_stopped_twice (stopLine), and the card draws the two as one muted line with no label in front.'),
        ('(Planned: CrewNavRow.tsx draws no count today)', '(built: CrewNavRow.tsx draws it, flow.test.tsx)'),
    ] + _SB_BLOCK209,
    s=[(_HEADPILL209, '', 1),
       ('<div class="ln t9q">Stopped · engine error: The worker’s engine stopped with an error. It had already resumed once, so it did not resume again.</div>',
        '<div class="ln t9q">The worker’s engine stopped with an error. It had already resumed once, so it did not resume again.</div>', 1)],
    note=('Re-judged after #1913: Beta. The picture is redrawn: the app draws the two sentences alone (no “Stopped · engine error:” in front of them), and the Planned mark on the page header is removed. '
          'The inbox row of the second death was already Beta (kc8-resumed-inbox).'),
)

# 3. a dismissed could-not-start card on the Stopped rail
_EDITS209['kc8-stopped-could-not-start-dismissed'] = dict(
    title=True,
    d=[
        ('Planned: a dismissed could-not-start card on the Stopped rail.',
         'Beta (pass 209): built in the web and tested (orbyn-engineering ed4b40769, in #1900). A dismissed could-not-start card on the Stopped rail.'),
        ('instead of the web’s fallback “The worker never ran.”',
         'instead of the fallback “The worker never ran.” the web drew before'),
        ('Only the plain “Stopped” line is new, so the frame is Planned.',
         'The plain “Stopped” line is built too: BoardView.tsx draws it when the service sends no sentence, and web/src/features/crew/board/board.test.tsx '
         '“draws a dismissed could-not-start card in Stopped with the task\'s own sentence, muted, or plainly Stopped without one” asserts both cards (the sentence, no amber, no Needs you mark, no “The worker never ran”, and plain Stopped).'),
        ('(Planned; CrewNavRow.tsx draws none today)', '(built: CrewNavRow.tsx hides it at zero, flow.test.tsx)'),
    ],
    s=[(_HEADPILL209, '', 1)],
    note='Re-judged: Beta. The picture already drew what the app draws (“Could not start · ” with the sentence, plain “Stopped” without one); only the Planned mark on the page header is removed.',
)

# 4. the Map header word Idle (#1915)
_IDLE_OLD_HEAD209 = ('<div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span>'
                     '<span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'
                     'Login redirect crew · 3 workers · 0 working · 0 need you</span><span class="st">Idle</span>'
                     '<span class="cwpv" title="Planned: Idle is a state of the whole crew (it has had a task, none owns live work, the field names nothing); core derives it first (Eng 2), then the web (Eng 1)" '
                     'style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>')
_IDLE_NEW_HEAD209 = ('<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span>'
                     '<span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'
                     'Login redirect crew</span></div>'
                     '<p style="margin:0;color:var(--t3);font-size:12px">3 workers · 0 working · 0 need you · <b style="font-weight:500;color:var(--t1)">Idle</b></p>'
                     '<div style="display:flex;flex-wrap:wrap;gap:4px 14px;color:var(--t3);font-size:12px"><span>claude · Ready</span><span>codex · Ready</span></div></div>')
_EDITS209['needs-one-source-idle'] = dict(
    title=True,
    d=[
        ('Planned: the service is built and the web does not draw it.',
         'Beta for the Map header word (pass 209): built in the service and in the web, and tested. The crew-level word anywhere else is not drawn and stays Planned (see the end of this caption).'),
        ('No web module reads it (git grep finds idle under web/src/features/crew/map and dashboard only in test fixtures and a comment), so the header word and the crew’s Idle chip stay Planned for Eng 1.',
         'The Map reads it (orbyn-engineering #1915, 48de9048e): web/src/features/crew/map/MapView.tsx draws “ · Idle” after the summary when the read says idle, and web/src/features/crew/map/kc3.test.tsx '
         '“says Idle for the whole crew when the service says it is idle, and for no worker” asserts “2 workers · 0 working · 0 need you · Idle”, one Idle on the page, and Passed on the finished workers. '
         'No crew list screen exists in the web and the dashboard’s live row does not read the flag (git grep idle under web/src/features/crew/dashboard finds test fixtures only), so a crew-level Idle chip outside the Map header is drawn nowhere and stays Planned; this picture no longer draws one.'),
        ('the header reads “0 working · 0 need you” and the crew carries the word Idle (Planned),',
         'the Map header reads “0 working · 0 need you · Idle”,'),
        ('the service sends no count of idle workers, only the crew-level idle flag, which no page draws).',
         'the service sends no count of idle workers, only the crew-level idle flag, which only the Map header draws).'),
        ('The crew-level word is Planned: core derives it once on the service (built, see above), and the Map and the header do not draw it yet (Eng 1).',
         'The crew-level word is built on the Map header: core derives it once on the service (see above) and the Map draws it after the summary, in the plain ink, never on a worker.'),
        ('the sidebar part is Planned until Eng 1 draws the count.',
         'the sidebar part is built since #1914 (CrewNavRow.tsx hides its count at zero).'),
    ],
    s=[(_IDLE_OLD_HEAD209, _IDLE_NEW_HEAD209, 1)],
    note=('Re-judged after #1915: Beta for the Map header. The picture is redrawn: the app puts the summary under the crew chip and ends it with a bold “Idle” (mp-idle), and draws the engines line; '
          'the picture’s crew chip with “Idle” and its Planned mark are removed because no web screen draws a crew-level chip. The caption keeps the dashboard and crew-list word Planned. '
          'Limit: the crew list chip is not drawn by any screen on main, which is how it was checked (git grep).'),
)

# 5. the capacity editor and its save-failed banner
_EDITS209['capacity-settings-editor'] = dict(
    title=True,
    d=[(_CAPEDIT_OLD209,
        _CAPEDIT_HEAD209 + 'Tests (' + _LIVETEST209 + '): “opens the editor from Change the limit with the stored limit, sampling and pause switch, and sends nothing”, '
        '“a stepper, a switch and a radio change only what is drawn until Save is pressed”, “sends the person\'s save once, with the limit, sampling and pause as entered, and the rows return to the stored values” and '
        '“Cancel closes the editor, keeps the stored values and sends nothing”. ' + _CAPEDIT_PAUSE209)],
    s=[(_CAPPILL209, '', 1)],
    note='Re-judged: Beta. The picture already drew the editor as the app does (stepper with “changes”, the Pause new Low-priority starts switch, Review every batch and Review a sample, the hint and Cancel and Save); only the Planned mark in the footer is removed. The stepper goes down to 0 in the app and the service refuses a limit under 1 in its own words (live.test.tsx “shows the service\'s own refusal for a limit it will not take, instead of inventing a rule”); the picture draws only the 8.',
)
_EDITS209['capacity-settings-editor-error'] = dict(
    title=True,
    d=[(_CAPEDIT_OLD209,
        _CAPEDIT_HEAD209 + 'Tests (' + _LIVETEST209 + '): “a failed save keeps what the person entered, says why in one banner, and Try again sends the same values once more”, '
        '“shows the service\'s own refusal for a limit it will not take, instead of inventing a rule” and “says the service can’t be reached in words when the save\'s network is gone, and nothing was saved”. ' + _CAPEDIT_PAUSE209)],
    s=[(_CAPPILL209, '', 1)],
    note='Re-judged: Beta. The picture already drew the banner as the app does (Can’t save review capacity, the network sentence, Try again); only the Planned mark in the footer is removed.',
)
_EDITS209['capacity-settings-editor-narrow'] = dict(
    title=False,
    d=[(_CAPEDIT_OLD209,
        'Built in the web (pass 209): LiveSettings.tsx draws the editor and its Save and Cancel and stacks the sheet under 640 px, measured on the sheet itself (useNarrow). '
        'The editor is tested as in capacity-settings-editor (' + _LIVETEST209 + '), but no test asserts the stacking, because the web tests run without layout; so this frame stays Planned for its layout only. '
        + _CAPEDIT_PAUSE209)],
    s=[(_CAPPILL209, _NARROWPILL209, 1)],
    note='Re-judged: stays Planned for the layout only. The Planned mark now says why (built, the stacking is not asserted).',
)

# 6. the saved-limit family: the button that opens the editor is built
_BTN_OLD209 = 'The app draws it disabled, beside the Planned pill, and it opens nothing.'
_EDITS209['capacity-settings'] = dict(
    title=False,
    d=[('The limit row has a Change the limit button, which is Planned (the Planned pill): the app draws it disabled, beside the Planned pill, and it opens nothing.',
        'The limit row has a Change the limit button, which opens the editor (capacity-settings-editor).'),
       (_CAP707_OLD209, _CAP707_NEW209),
       ('Planned: the Change the limit button and the editor behind it (capacity-settings-editor).',
        'Built: the Change the limit button and the editor behind it (capacity-settings-editor; ' + _LIVETEST209 + ' “opens the editor from Change the limit with the stored limit, sampling and pause switch, and sends nothing”).')],
    s=[(_CAPPILL209, '', 1)],
    note='Re-judged: the Planned mark beside Change the limit is removed; the app draws the button active and it opens the editor.',
)
_EDITS209['capacity-settings-unset'] = dict(
    title=False,
    d=[(_CAP707_OLD209, _CAP707_NEW209),
       ('Planned: the Set a limit button in the banner and the editor behind it (capacity-settings-editor). The app draws it disabled, beside the Planned pill, and it opens nothing. This frame draws it as an active button.',
        'Built: the Set a limit button in the banner and the editor behind it (capacity-settings-editor; ' + _LIVETEST209 + ' “with no limit saved the banner\'s Set a limit opens the editor on the default 8, pausing off and every batch”). The app draws it as an active button, as this frame does.')],
    s=[(_CAPPILL209, '', 1)],
    note='Re-judged: the Planned mark beside Set a limit is removed.',
)
_EDITS209['capacity-settings-saved-off'] = dict(
    title=False,
    d=[(_CAP707_OLD209, _CAP707_NEW209),
       ('Planned: the Change the limit button and the editor behind it. ' + _BTN_OLD209,
        'Built: the Change the limit button and the editor behind it (capacity-settings-editor); the app draws the button active.')],
    s=[(_CAPPILL209, '', 1)],
    note='Re-judged: the Planned mark beside Change the limit is removed.',
)
for _k_ in ('capacity-settings-paused-banner', 'capacity-settings-no-plan'):
    _EDITS209[_k_] = dict(
        title=False,
        d=[(_CAP707_OLD209, _CAP707_NEW209),
           ('Planned: the Change the limit button. ' + _BTN_OLD209,
            'Built: the Change the limit button, which opens the editor (capacity-settings-editor).')],
        s=[(_CAPPILL209, '', 1)],
        note='Re-judged: the Planned mark beside Change the limit is removed.',
    )
for _k_ in ('entry-crew-coverage-link-capacity', 'entry-crew-coverage-link-capacity-narrow'):
    _EDITS209[_k_] = dict(
        title=False,
        d=[],
        s=[(_CAPPILL209, '', 1)],
        note='Re-judged: the Planned mark beside Change the limit is removed; the button opens the editor (capacity-settings-editor), tested in ' + _LIVETEST209 + '.',
    )

# 7. the default-branch block on the Classes panel
_EDITS209['classes-pinned-ref-blocked'] = dict(
    title=True,
    d=[('Planned, proposed for #604: the panel draws no block, no refs and no action today (it reads no notes and calls no pinned-ref route yet). When it does, the Classes panel shows the Core reason and the remembered and current refs with their full commit IDs.',
        'Beta (pass 209), proposed for #604: the Classes panel shows the Core reason and the remembered and current refs with their full commit IDs. '
        'Built: web/src/features/crew/autopilot/approvals/PathClasses.tsx draws the block (data-frame classes-pinned-ref-blocked), reads the pinned-ref route and calls confirm and reset. '
        'Tests in web/src/features/crew/autopilot/approvals/PathClassesPinned.test.tsx: “shows the authoritative block and confirms the entire displayed commit” (the block, the full commit, the confirm request with that commit), '
        '“hides actions from remote viewers” (the person-only sentence, no Forget it), “offers reset alone when no current ref exists” (No default-branch ref, Forget it alone, the HEAD sentence), '
        '“requires a fresh read after a failed write before allowing another” (the refusal and Check again), “withholds writes when the class and pin observations disagree” (Couldn’t check the remembered default branch.), '
        '“keeps recovery busy until the successful reset has been read back” (Remembered default branch forgotten.) and “retains a pending write across remount and requires a new read after it settles” (Forgetting…). '
        'Built, and no test names it: the local-branch candidate excerpt (it takes the first excerpt’s path), the Confirming… label and the Default branch confirmed. line.')],
    s=[(_CLASSPILL209, '', 1)],
    note='Re-judged: Beta. The picture already drew the block, the four facts, the actions and the sentences the app draws (checked against PathClasses.tsx); only the Planned mark is removed.',
)

# 8. sidebar count sentences in frames otherwise unchanged
_EDITS209['crew-sidebar-row'] = dict(
    title=False,
    d=_SB_BLOCK209 + [('The count is still Planned (CrewNavRow.tsx draws none today).',
                       'The count is built: CrewNavRow.tsx draws it, muted, and hides it at zero (' + _NAV_TEST209 + ').')],
    s=[], note='Only the sidebar count sentences change. The other Planned marks of this frame (per-worker tokens, the branch and the subagent rows) are not touched: no Map read carries them.',
)
for _k_ in ('needsyou-inbox', 'needsyou-empty'):
    _EDITS209[_k_] = dict(
        title=False,
        d=[('The count is still Planned (CrewNavRow.tsx draws none today).',
            'The count is built: CrewNavRow.tsx draws it, muted, and hides it at zero (' + _NAV_TEST209 + ').')],
        s=[], note='Only the sidebar count sentence changes.',
    )
_EDITS209['needs-one-source-board'] = dict(
    title=False,
    d=[('(Planned: CrewNavRow.tsx draws no count today)', '(built: CrewNavRow.tsx draws it, flow.test.tsx)')] + _SB_BLOCK209,
    s=[], note='Only the sidebar count sentences change.',
)
_EDITS209['needs-one-source-board-narrow-panel'] = dict(
    title=False,
    d=[('that count is Planned (CrewNavRow.tsx draws none today).', 'that count is built (CrewNavRow.tsx draws the Inbox’s own number, and the Inbox lists what its read holds).')] + _SB_BLOCK209,
    s=[], note='Only the sidebar count sentences change.',
)
_EDITS209['needs-one-source-working-board'] = dict(
    title=False,
    d=[('the sidebar’s Crew count is Planned (CrewNavRow.tsx draws none today; at zero it is hidden, so nothing is drawn in the picture)',
        'the sidebar’s Crew count is built (CrewNavRow.tsx; flow.test.tsx asserts it at one and at zero; at zero it is hidden, so nothing is drawn in the picture)')] + _SB_BLOCK209,
    s=[], note='Only the sidebar count sentences change. The #1904 sentence about “and the sidebar” is history: the count now exists (#1914) and the board’s own empty line is unchanged.',
)
_EDITS209['needs-one-source-cleared'] = dict(
    title=False,
    d=[('The sidebar’s Crew count (Planned; CrewNavRow.tsx draws none today) drops with the item and is hidden at zero.',
        'The sidebar’s Crew count (built: CrewNavRow.tsx) drops with the item and is hidden at zero.')],
    s=[], note='Only the sidebar count sentence changes. The dismissal half stays Planned: the web never calls POST /api/crew/needs-you/dismiss and keeps a dismissal in this browser.',
)
_EDITS209['needs-one-source-review-queue'] = dict(
    title=False,
    d=[('(Planned; CrewNavRow.tsx draws none today)', '(built: CrewNavRow.tsx draws it)')],
    s=[], note='Only the sidebar count sentence changes. The “N more wait for you in the Inbox” line stays Planned (no web module outside generated/ reads waiting_elsewhere), and its “Tell Eng 1” request stays open.',
)
_EDITS209['needs-one-source-inbox'] = dict(
    title=False,
    d=[('Tell Eng 1: when the Inbox reads the field, read this wait once, not from both.',
        'The Inbox reads this wait once, from the Approvals ledger: sharedWaiting in web/src/features/crew/needsyou/api.ts does not read the field’s command_approval kind '
        '(it takes the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds), so the held command is not listed twice.'),
       ('(Planned: the app draws no count there today)',
        '(built: CrewNavRow.tsx draws the Inbox’s own number; the question and merge_waiting rows are Planned, so until the Inbox lists them the app’s number does not include them)')] + _SB_BLOCK209,
    s=[], note=('The Merges row (row 4) and the Merges chip are verified again and unchanged: assemble.ts mergeGateItems, read by api.ts sharedWaiting and drawn by NeedsYouInbox.tsx; '
                'mergeGate.test.tsx “is a Merges row with the task, the service\'s sentence and Open the merge alone, not dismissible”, “counts in the Merges chip and the inbox total” and '
                '“Open the merge goes to the task\'s Flow line and sends nothing”. The question row, the merge_waiting row and the Questions chip stay Planned (LIVE_KINDS in needsyou/model.ts leaves them out).'),
)

# 9. the four new page checks stay Planned
_PC_OLD209 = '(only screenshot_only has a runner behind the browser host: crates/orbyn-core/src/crew/browser.rs, tests/page_host.rs)'
_PC_NEW209 = ('(since orbyn-engineering #1911 only screenshot_only has a runner behind the browser host: crates/orbyn-core/src/crew/browser.rs; tests/page_host.rs '
              'a_captured_image_passes_and_is_kept_for_the_person, a_page_that_answers_with_an_error_status_fails, a_host_that_cannot_answer_or_sends_no_png_is_an_error_not_a_pass and '
              'without_a_host_the_check_is_skipped_with_its_limit; and nothing on main registers a browser host, set_browser_host has no caller, so no shipped build runs even that kind and every page kind skips)')
_PC_NOTE209 = ('Re-checked after #1911 (6ca0ac906): checks.rs run_check_with sends every page kind except screenshot_only to skipped, with or without a host; '
               'the four skipped sentences in ACCEPTED_LIMITS are word for word the ones this frame draws; screenshot_only now runs when a host is passed in and its own limit sentence changed '
               '(it now says this device offers none and that the image stays in the run’s evidence), which no frame here draws. The web is unchanged: FlowRunCheck still carries no page evidence and no web test names a skipped row or a page kind. '
               'Pictures unchanged; the frame stays Planned.')
for _k_ in ('pagecheck-preview', 'pagecheck-a11y', 'pagecheck-performance', 'pagecheck-visual'):
    _EDITS209[_k_] = dict(title=False, d=[(_PC_OLD209, _PC_NEW209)], s=[], note=_PC_NOTE209)
_EDITS209['pagecheck-narrow-window'] = dict(title=False, d=[], s=[], note=_PC_NOTE209)


# ---------------------------------------------------------------- apply
def _apply209():
    assert len(_IDS209) == len(set(_IDS209)), 'pass209: duplicate ids before'
    for fid in _EDITS209:
        assert _IDS209.count(fid) == 1, ('pass209: frame not found once', fid)
    changed = 0
    pics = 0
    for k, (g, kid, t, d, s) in enumerate(list(SECTIONS)):
        e = _EDITS209.get(kid)
        if e is None:
            continue
        if e['title']:
            assert t.endswith(' (Planned)'), ('pass209: title does not end with (Planned)', kid, t)
            t = t[:-len(' (Planned)')]
        for old, new in e['d']:
            assert d.count(old) == 1, ('pass209: caption sentence count', kid, d.count(old), old[:70])
            d = d.replace(old, new)
        s0 = s
        for old, new, n in e['s']:
            assert s.count(old) == n, ('pass209: picture piece count', kid, s.count(old), n, old[:70])
            s = s.replace(old, new)
        if s != s0:
            pics += 1
            assert _balance209(s) == (0, 0), ('pass209: html.parser balance', kid, _balance209(s))
        d = d + _note209(e['note'])
        assert '<' not in d and '>' not in d and '—' not in d, ('pass209: caption text', kid)
        assert d.count(_MARK209) == 1, ('pass209: mark', kid)
        SECTIONS[k] = (g, kid, t, d, s)
        changed += 1
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS209 and len(SECTIONS) == len(_PRE209), 'pass209: ids or order'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE209:
        if old[1] not in _EDITS209:
            assert by[old[1]] == old, ('pass209: another section changed', old[1])
    assert changed == len(_EDITS209), ('pass209: edit count', changed, len(_EDITS209))
    print('crew pass 209: %d frames re-judged (%d pictures redrawn or marks removed); %d screens, ids stable' % (changed, pics, len(SECTIONS)))


if any(_MARK209 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 209: already applied, nothing to do')
else:
    _apply209()

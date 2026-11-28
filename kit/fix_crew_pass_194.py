"""Crew pass 194: parity row M23 (one needs-you field), the six frames that still stood Planned (app origin/main 4d1a4c0ba, git show only, the app checkout never moved; tests read, not run).

  needs-one-source-board-narrow-panel   Planned -> Beta for the 320 px arrangement: the built panel opens Needs you and Running, collapses the rest behind counts,
                                        and draws a question, a merge that waits and a manual check (layout.test.tsx measures it). The count the sidebar's Crew row never draws is gone.
  needs-one-source-idle                 stays Planned, caption "Needs core: the member list (Eng 2), then web (Eng 1)"; a strip shows the same moment in the built words of the Board, Inbox and dashboard.
  needs-one-source-cleared              the full picture per surface: Taskboard, Map, dashboard built; Inbox, Review queue, sidebar Planned; the dismissal row says the web never calls the service's dismiss.
  needs-one-source-review-queue         waiting_elsewhere: service built and tested, the web does not read it, so Planned; the line names kinds it can really count (never a command or a merge).
  needs-one-source-inbox                the field's kinds against what the Inbox draws: question, merge that waits and merge held at the gate are Planned rows; the command row is the Inbox's own Approvals row.
  needs-one-source-merge-gate-waiting   NEW, the 12th kind (merge_gate_waiting), its words from the service, and where it shows. Planned.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 194 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_194.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP194

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK194 = 'Pass 194 note.'
_SHA194 = '4d1a4c0ba'
_PRE194 = list(SECTIONS)
_IDS194 = [s[1] for s in _PRE194]
_NEWID194 = 'needs-one-source-merge-gate-waiting'
_SIB194 = 'needs-one-source-review-queue'
_EDIT194 = ['needs-one-source-board-narrow-panel', 'needs-one-source-idle', 'needs-one-source-cleared', 'needs-one-source-review-queue', 'needs-one-source-inbox']


class _Bal194(_HP194):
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


def _balance194(html):
    p = _Bal194()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx194(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass194: frame not found once', i, len(hits))
    return hits[0]


def _sub194(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass194: replace count', n, count, old[:110])
    return s.replace(old, new)


def _span194(s, start, end):
    """Index range [a, b): start occurs once; end is the first occurrence after it (end itself is kept out of the range)."""
    assert s.count(start) == 1, ('pass194: start', start[:80], s.count(start))
    a = s.index(start)
    assert end in s[a + len(start):], ('pass194: end', end[:80])
    return a, s.index(end, a + len(start))


# ---------------------------------------------------------------- shared pieces
def _pill194(why, flow=True):
    return ('<span class="cwpv" title="%s" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>' % why)


_RAISE194 = 'padding:10px 14px;border-radius:12px;background:var(--raise);color:var(--t2);font-size:12.5px;display:flex;gap:10px;align-items:center;flex-wrap:wrap'
_B194 = 'font-weight:500;color:var(--t1)'
_ENG194 = '<div class="e"><b style="font-weight:500;color:var(--t1)">%s</b><span class="mdl">%s</span></div>'
_LOCK194 = '<div class="ln"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>%s</div>'


def _card194(kind, ago, title, eng, mdl, amber=None, lock=None, needs=False, sm=True):
    return ('<div class="cwcard %s%s"><div class="k" style="flex-wrap:wrap"><b>%s</b><span>%s</span></div><div class="t">%s</div>%s%s%s</div>'
            % ('csm ' if sm else '', 'cneeds' if needs else '', kind, ago, title, _ENG194 % (eng, mdl),
               (_LOCK194 % lock) if lock else '', ('<div class="ln amb">%s</div>' % amber) if amber else ''))


def _grp194(open_, st, label, n, cards='', spin=False, amber=False):
    chev = 'i-down' if open_ else 'i-right'
    mark = '<i class="spin" aria-label="Working"></i>' if spin else '<i class="sd"></i>'
    out = ('<div class="cwacc%s"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg><span class="st %s">%s%s</span><span class="n">%d</span></div>'
           % (' amber' if amber else '', chev, st, mark, label, n))
    if open_:
        out += '<div style="display:flex;flex-direction:column;gap:6px;padding:0 0 6px 8px">%s</div>' % cards
    return out



def _nocount194(s):
    """The app's Crew row in the sidebar draws no count (CrewNavRow.tsx), so a picture of this page draws none either."""
    return _re.sub(r'(Crew<span class="cwpv">Preview</span>)<span class="n">\d+</span>', r'\1', s)


def _tall194(s, old_style, px):
    old = '<div class="app uni has-side"%s>' % old_style
    return _sub194(s, old, '<div class="app uni has-side" style="height:%dpx">' % px)


# ---------------------------------------------------------------- A. the 320 px panel
_T_NARROW = 'Taskboard in a 320 px panel: what waits for you, from one field'
_D_NARROW = (
    'Beta for the 320 px arrangement: built in the web and the service, and tested (read at origin/main ' + _SHA194 + '). In a narrow panel the Board is a list of the seven state groups in the board’s column order '
    '(Queued, Routed, Running, Verifying, Needs you, Passed, Stopped · Cancelled). Needs you and Running are open and the other five are collapsed behind their counts '
    '(web/src/features/crew/board/layout.test.tsx, “measures the 320 px panel: Needs you and Running open, and the rest behind their counts”; it runs in jsdom with a ResizeObserver that reports 320, so no pixel is measured). '
    'Needs you lists the cards the one field names, here a question, a merge that waits and a manual check, each with its kind, its title, the engine and one amber sentence '
    '(same file, “measures the 320 px panel: the Needs you group keeps the one field’s words, kind, title and engine”, which asserts “Asked you a question · ” with the question inside the one amber line, “The merge waits for you” '
    'and the manual check’s own reason). That reason is the card’s reason, and the service’s sentence for that kind is “A check only a person can make is waiting.” (waitingLine in web/src/features/crew/board/model.ts; kc3.test.tsx). '
    'The command that waits for approval in the thread behind the panel is in the field too (kind command_approval, “A command waits for your approval.”), but the service gives the board no card for it: its item is the hold’s, not a task’s '
    '(crates/orbyn-core/src/crew/needs_you.rs; crates/orbyn-core/src/crew/tests/needs_you.rs: a_held_command_is_its_own_wait_and_a_decision_drops_it). It is answered in the Approvals tab, so the panel shows three cards and not four. '
    'The Crew row in the sidebar draws no count in the app (web/src/features/crew/flow/live/CrewNavRow.tsx), so none is drawn here; a count there is Planned. '
    'Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen. Nothing scrolls sideways. Counts and tasks are sample data. '
    + _MARK194 + ' This caption replaces the earlier Planned one (passes 182 and 185, a four-card list with only Needs you open): layout.test.tsx now measures the panel, and the list is redrawn to the arrangement it asserts. '
    'App read at origin/main ' + _SHA194 + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23).')


def _pic_narrow194(s):
    s = _sub194(s, 'Crew<span class="cwpv">Preview</span><span class="n">4</span></div>', 'Crew<span class="cwpv">Preview</span></div>')
    a, b = _span194(s, '<div class="cwlist">', '</div></aside>')
    cards = (
        _card194('research', 'updated 1m ago', 'Which target wins when both next and returnTo are set?', 'opencode', 'DeepSeek V4',
                 amber='Asked you a question · Ignore a next outside the app, or refuse it?', needs=True)
        + _card194('implement', 'updated 4m ago', 'Rotate the signing key', 'claude', 'Opus 5.5', amber='The merge waits for you', needs=True)
        + _card194('test', 'updated 9m ago', 'Check the redirect by hand on staging', 'claude', 'Sonnet 5.5',
                   amber='A check only a person can make is waiting.', needs=True))
    running = _card194('implement', 'updated now', 'Use next in the auth redirect when it points inside the app', 'claude', 'Sonnet 5.5')
    lst = ('<div class="cwlist">' + _grp194(False, 'neutral', 'Queued', 1) + _grp194(False, 'neutral', 'Routed', 0)
           + _grp194(True, 'info', 'Running', 1, running, spin=True) + _grp194(False, 'info', 'Verifying', 1, spin=True)
           + _grp194(True, 'warn', 'Needs you', 3, cards, amber=True) + _grp194(False, 'ok', 'Passed', 2) + _grp194(False, 'neutral', 'Stopped · Cancelled', 2))
    return s[:a] + lst + s[b:]


# ---------------------------------------------------------------- B. Idle
_D_IDLE = (
    'Planned. Needs core: the member list (Eng 2), then web (Eng 1). When the one field says nothing waits and no worker owns live work, the page says so in every place at once: the header reads “0 working · 0 need you”, '
    'the Board’s Needs you column is empty and so are the Inbox and the dashboard’s Needs you tile; the strip under the list shows those three in the app’s own words, which are built. '
    'The two finished workers read Passed, not Idle (their work is done). The joined member that holds no task reads Idle, and that word is Planned: the store keeps no crew member that holds no task, so the service has nothing to send for it '
    '(CrewDashboard.live serves no Idle; web/src/features/crew/map/model.ts crewSummary counts workers, those working and those that need you, never idle; map/kc3.test.tsx asserts no “Idle” on the page). '
    'Core adds the crew member list first (Eng 2); the Map then draws the word (Eng 1), and whether the summary counts an idle member is open and is not drawn here. '
    'Idle exists today for a background crew only, derived once on the service (crates/orbyn-core/src/crew/background.rs background_wire: nothing running and nothing waiting for the person; '
    'web/src/features/crew/autopilot/approvals/backgroundModel.ts crewStatus); the Map has no Idle word for a worker. '
    'Built beside it: a worker that owns live work reads Working (needs-one-source-working-not-idle). '
    + _MARK194 + ' Adds the lead’s ruling (the Idle state is drawn here and waits on core) and replaces the passes 182 and 185 notes. App read at origin/main ' + _SHA194
    + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23). Sample data.')


def _pic_idle194(s):
    s = _sub194(s, 'title="Planned: the service has no Idle for a worker"', 'title="Planned: needs core to keep the crew member list (Eng 2), then the web (Eng 1)"')
    strip = ('<div style="%s;flex-direction:column;align-items:stretch;gap:6px"><b style="%s">The same moment in the other places, in the app’s own words</b>'
             '<span><b style="%s">Taskboard, Needs you</b> · “Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.”</span>'
             '<span><b style="%s">Inbox</b> · “Nothing needs you” · “When something needs you, it appears here.”</span>'
             '<span><b style="%s">Dashboard, Right now</b> · “Nothing waits for you.” and “Nothing is running.”</span></div>') % (_RAISE194, _B194, _B194, _B194, _B194)
    anchor = '<span>idle 2h</span></span></div></div></div>'
    return _tall194(_sub194(s, anchor, anchor + strip), ' style="height:680px"', 780)


# ---------------------------------------------------------------- C. cleared
_D_CLEARED = (
    'Planned for the whole picture; two surfaces are built and one is not. The person answers a question once. The field changes once, and each place that reads it drops the wait; none keeps a copy. '
    'Built, as states (the sample is a field of four waits: a question, a merge that waits, a held command and a failing watch): the Taskboard’s Needs you column and Working line from the board route '
    '(web/src/features/crew/board/kc3.test.tsx; crates/orbyn-core/src/crew/tests/flow_board.rs the_needs_you_column_is_the_one_field_and_a_live_card_is_working), the Map’s Working word and summary (web/src/features/crew/map/kc3.test.tsx) '
    'and the dashboard’s Right now row (web/src/features/crew/dashboard/rightNow.test.tsx; crates/orbyn-core/src/crew/tests/dashboard.rs the_live_row_reads_the_one_needs_you_field_and_the_one_working_function). No test follows one answer from the first state to the second. '
    'Not built: the Inbox draws no question or merge row, because its shared read serves the watch, could-not-stop and stopped-twice kinds only (web/src/features/crew/needsyou/api.ts sharedWaiting), and the Review queue’s “more wait for you in the Inbox” line is not read by the web '
    '(needs-one-source-review-queue). The Crew row in the sidebar draws no count (CrewNavRow.tsx), so there is nothing there to clear. '
    'Dismissing is the second case: the service hides a dismissed wait everywhere (crates/orbyn-core/src/crew/tests/flow_board.rs a_dismissed_could_not_start_card_leaves_needs_you_with_the_field: the card leaves Needs you and sits on the Stopped rail with the task’s own refusal sentence; '
    'the Inbox and the dashboard drop it), but the web never calls the service’s dismiss: the Inbox keeps its dismissals in this browser (useNeedsYou.ts DISMISSED_KEY) and re-reads its routes every 30 s (NEEDS_REFRESH_MS). '
    'The answer is typed in the existing thread; the Inbox row’s action only opens that thread, so there is no Answer screen to build. Sample data. '
    + _MARK194 + ' Replaces the passes 182 and 185 notes; the Review queue row is corrected (a question is counted there as a wait elsewhere) and the sidebar row no longer claims a count. '
    'App read at origin/main ' + _SHA194 + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23).')


def _pic_cleared194(s):
    a, b = _span194(s, '<div class="cwtool">', '</main>')
    P = _pill194
    tool = '<div class="cwtool"><span class="fil on">Needs you 4 → 3</span><span class="fil">Approvals 1</span><span class="fil">Questions 1 → 0</span><span class="fil">Merges 1</span></div>'
    note = ('<div style="%s"><b style="%s">You answered: Which target wins when both next and returnTo are set?</b><span>One write changed the field. Each place below reads it again.</span>%s</div>'
            % (_RAISE194, _B194, P('Planned: the Inbox does not read the field for a question, and the Review queue’s line is not read by the web')))
    rows = [
        ('Taskboard', 'Needs you 2: the question and the merge that waits. A held command and a watch have no task card', 'Needs you 1. The question’s card is in Running and says “Working”',
         'Built: the column and the Working line come from the board route (kc3.test.tsx draws both states). No test follows one answer from one to the other'),
        ('Map', '“3 workers · 1 working · 1 need you”; the worker that asked reads Needs you', '“3 workers · 2 working · 0 need you”; it reads Working',
         'Built: map/kc3.test.tsx draws both words and the summary; same limit'),
        ('Dashboard', 'Right now · Needs you 4: Asked a question 1 · A merge that waits 1 · A command to approve 1 · A watch that is failing 1', 'Needs you 3, with no “Asked a question” row',
         'Built: rows by kind (rightNow.test.tsx, words in dashboard/model.ts). “This repository only. The Inbox may list more.”'),
        ('Inbox', 'Needs you 4; the question is row 1', 'Needs you 3; the row is gone',
         'Planned for the question and the merge: the shared read serves watch, could-not-stop and stopped-twice only. The command row is the Inbox’s own Approvals row, not the field’s'),
        ('Review queue', 'To review 1 (the merge that waits). “2 more wait for you in the Inbox”: the question and the watch', 'To review 1. “1 more waits for you in the Inbox”',
         'Planned: the service counts it (waiting_elsewhere, never a held command, a merge gate or a review this queue owns) and the web does not read it'),
        ('Sidebar', 'The Crew row, no count', 'The Crew row, no count', 'Nothing to clear: the app’s Crew row draws no count. A count there is Planned'),
        ('Dismiss a stop or a refused start', 'Hidden on this device only, in the Inbox', 'Planned: hidden in every place, as the service already does',
         'Service built and tested (flow_board.rs, named above); the web keeps its own browser-stored dismissals and never calls the service’s dismiss'),
    ]
    cells = ''.join('<div><b>%s</b></div><div>%s</div><div>%s</div><div>%s</div>' % r for r in rows)
    tbl = ('<div class="cwtbl" style="grid-template-columns:120px minmax(0,1fr) minmax(0,1fr) minmax(0,1.5fr)"><div class="h">Where</div><div class="h">Before you answered</div><div class="h">After</div><div class="h">In the app today</div>'
           + cells + '</div>')
    mid = tool + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px;overflow:hidden;min-height:0">' + note + tbl + '</div></div>'
    return _tall194(_nocount194(s[:a] + mid + s[b:]), ' style="height:640px"', 980)


# ---------------------------------------------------------------- D. Review queue
_D_RQ = (
    'Planned: service built and tested, the web does not draw it yet. The Review queue lists the merged changes whose review waits for the person, and the service now also sends what else waits for them: waiting_elsewhere, a count per kind read from the one needs-you field '
    '(crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; test crates/orbyn-core/src/crew/tests/background_review.rs what_waits_elsewhere_is_the_one_needs_you_field, which asserts one refused start counted and a dismissal dropping it; crates/orbynd/src/routes/crew_tests.rs the_review_queue_and_the_log_page reads the empty list over HTTP). '
    'No web module draws it: nothing outside web/src/generated reads waiting_elsewhere (web/src/features/crew/needsyou/api.ts reviewQueue reads items only), so the line is Planned. '
    'The contract’s own words are “N more wait for you in the Inbox” (crates/orbyn-contracts/src/autopilot.rs AutopilotReviewQueue). Which kinds it can name: the field’s, except the four this queue or another tab answers, '
    'which the code leaves out (a merge that waits and a background run’s review are this queue’s own list; a held command is answered in Approvals; a merge held at the gate is released by the person elsewhere). No test names those exclusions, so this reading is from the code only. '
    'The line here is therefore a question, a refused start and a watch, never “a command to approve and a merge”, which the earlier picture said. The nouns after the count are the notification text’s (web/src/features/crew/notify/text.ts NOUNS); the wording of the line is a sample. '
    'The row says “The review waits for you” as the queue’s own row does. The Medium chip is on web/nav/redirect.ts, a path the risk rules score Medium (crates/orbyn-core/src/crew/autopilot/merge/risk.rs `score`, lines 334-338). '
    'The review is decided here with the queue’s own actions (Looks good, Comment, Revert), which exist today in web/src/features/crew/autopilot/review/ReviewQueue.tsx; the Review tab itself is Planned in this app. '
    'The sidebar’s Crew row draws no count in the app, so the count the earlier line named is gone. Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen. Sample data. '
    + _MARK194 + ' Replaces the passes 182 and 185 notes and corrects the line. Tell Eng 1 when it draws waiting_elsewhere: the Inbox’s count of the same field includes the merge that waits and the held command, so the two numbers differ on purpose. '
    'App read at origin/main ' + _SHA194 + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23).')


def _pic_rq194(s):
    a, b = _span194(s, '<div style="padding:10px 14px;border-radius:12px;background:var(--raise);color:var(--t2);font-size:12.5px;display:flex;gap:10px;align-items:center;flex-wrap:wrap"><b style="font-weight:500;color:var(--t1)">3 more wait for you in the Inbox</b>', '</div></div></main>')
    new = ('<div style="%s"><b style="%s">3 more wait for you in the Inbox</b><span>1 refused start · 1 question · 1 watch</span>%s</div>'
           % (_RAISE194, _B194, _pill194('Planned: the service sends waiting_elsewhere; the web does not read it')))
    return s[:a] + new + s[b:]


# ---------------------------------------------------------------- E. Inbox
_D_INBOX = (
    'Planned for the rows it adds; the Inbox’s other kinds are built. The Inbox lists what the one needs-you field says waits for the person. Today its shared read of the field serves the watch, could-not-stop and stopped-twice kinds only '
    '(web/src/features/crew/needsyou/api.ts sharedWaiting; tests web/src/features/crew/needsyou/couldNotStop.test.tsx, workerStoppedTwice.test.tsx and inbox.test.tsx “lists a failing watch and one whose checks could not run beside a background run”), '
    'and the rows for those are drawn in watch-needsyou, kc2-close-lead-could-not-stop-board and kc8-resumed-inbox. A refused start comes from the board route (needsyou-could-not-start). This frame draws the field’s other kinds. '
    'Row 1, a question (task_needs_person): the service carries it (crates/orbyn-core/src/crew/needs_you.rs, the question at most 600 characters); the Inbox draws no question row (LIVE_KINDS in needsyou/model.ts leaves questions out), so the row and the Questions chip are Planned. Its action Open thread to answer goes to the thread where the worker asked. '
    'Row 2, a held command, is built and is the Inbox’s own Approvals row: it is read from the Approvals ledger (heldItems in needsyou/assemble.ts), carries the command and no sentence of waiting, and has Approve (which opens the Approvals tab) and Deny (inbox.test.tsx “Deny sends the existing deny route and nothing else, and the item leaves the list”, “Approve opens the Approvals tab where the approve-once flow runs”). '
    'The field names the same wait as command_approval (“A command waits for your approval.”; its id is the hold’s). Tell Eng 1: when the Inbox reads the field, read this wait once, not from both. '
    'Row 3, a merge that waits (merge_waiting): a merged change whose review waits; the Review queue answers it, so its action is Open in the Review queue, Planned like the tab. '
    'Row 4, a merge held at the gate (merge_gate_waiting, the field’s twelfth kind): see needs-one-source-merge-gate-waiting; the Inbox draws no row for it today (web/src/features/crew/notify/text.ts says so), so the row is Planned. '
    'Merges is a new filter chip, Planned. The field’s other kinds are drawn elsewhere: a manual check and a background run’s review have no row here that this frame claims. There is no new Answer screen. '
    'The Crew row in the sidebar draws no count in the app, so none is drawn. Today the Inbox builds its rows in the browser from separate routes (useNeedsYou.ts, assemble.ts, api.ts) and keeps a dismissed stop in this browser only. Sample data. '
    + _MARK194 + ' Replaces the passes 182 and 185 notes and the earlier claim that the field has no kind for a held command or a merge held at the gate (it has both, crates/orbyn-contracts/src/crew/needs_you.rs). '
    'App read at origin/main ' + _SHA194 + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23).')


def _pic_inbox194(s):
    a, b = _span194(s, '<div class="cwtool">', '</main>')
    P = _pill194

    def row(n, title, meta, cost, acts, pill=None):
        return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>%s</b><div class="m"><span>%s</span>%s</div>%s</div><div class="ac">%s</div></div>'
                % (n, title, meta, P(pill) if pill else '', ('<div class="cost">%s</div>' % cost) if cost else '', acts))
    rows = (
        row(1, 'Which target wins when both next and returnTo are set?', 'opencode · DeepSeek V4 · research · waiting 1 min', 'Asked you a question',
            '<span class="btn">Open thread to answer</span>', 'Planned: the Inbox draws no question row; the field carries it')
        + row(2, 'git push origin fix/login', 'Task 4f2a91', None, '<span class="btn">Approve</span><span class="ghost">Deny</span>')
        + row(3, 'Use next in the auth redirect when it points inside the app', 'claude · Sonnet 5.5 · Medium risk · web/nav/redirect.ts · waiting 4 min', 'The merge waits for you',
              '<span class="btn">Open in the Review queue</span>', 'Planned: the Inbox draws no merge row; the Review tab is Planned')
        + row(4, 'Rotate the signing key', 'claude · Opus 5.5 · High risk · keys/rotate.ts · waiting 6 min', 'A merge waits for your release',
              '<span class="btn">Open the merge</span><span class="ghost">Open thread</span>', 'Planned: the Inbox draws no row for a merge held at the gate'))
    tool = ('<div class="cwtool"><span class="fil on">Needs you 4</span><span class="fil">Approvals 1</span><span class="fil">Questions 1</span><span class="fil">Merges 2</span>'
            '<span style="margin-left:auto">Each wait is answered where it already is answered</span></div>')
    mid = tool + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + rows + '</div></div>'
    return _nocount194(s[:a] + mid + s[b:])


# ---------------------------------------------------------------- F. the new frame: merge_gate_waiting
_T_GATE = 'Merge held at the gate: a merge waits for your release (Planned)'
_D_GATE = (
    'Planned: the service names this wait and the web draws only part of it. merge_gate_waiting is the 12th kind of the one needs-you field: a merge the queue holds for the person before it lands, which the person releases or turns down. '
    'It is not the review wait of a merge that already landed (that is merge_waiting, “The merge waits for you”, answered in the Review queue). The service’s own sentence is “A merge waits for your release.”, one redacted line, and the item is not dismissible: '
    'the merge queue answers it, not the Inbox (crates/orbyn-core/src/crew/needs_you.rs; crates/orbyn-core/src/crew/tests/needs_you.rs a_merge_held_at_the_gate_is_its_own_wait_and_a_release_drops_it asserts the sentence, that it is not dismissible, that it is not a merge_waiting item and that a release drops it). '
    'The item’s id is the task’s, so the task is a card in the Taskboard’s Needs you column: the service gives it a card from the field (crates/orbyn-core/src/crew/flow/board.rs). The page draws the card’s reason as the amber line for any kind it has no sentence for (kc3.test.tsx “falls back to the card’s reason for a kind it does not know and for no kind”), '
    'but no web test names this kind, so the card is Planned. The table says where else it shows and what the web does today. Built and tested in the web: the notification, which says “A merge waits for your release” and opens the task on the Flow line, not the Inbox '
    '(web/src/features/crew/notify/text.test.ts “says what each other kind waits on”), and the dashboard’s word for it, “A merge to release” (web/src/features/crew/dashboard/model.test.ts, waitingKindLabel). '
    'On the Flow line the task’s Merge cell reads Needs you while the queue holds the merge (crates/orbyn-core/src/crew/flow/cells.rs merge; the cell’s word is the web’s STATE_WORD in flow/live/model.ts; no test of this cell was found in this read). '
    'The Inbox draws no row (needs-one-source-inbox) and the Review queue does not count it among the waits elsewhere (review_queue.rs). The answering Merge queue tab is Planned: text.ts says no live tab exists yet, and the service’s release is the Person API. '
    'Tell Eng 1: the amber line is the service’s sentence with its full stop; the notification’s title is the same words without it. Sample data: tasks, engines and times are examples. '
    + _MARK194 + ' New frame: the field had twelve kinds and this one had none. App read at origin/main ' + _SHA194 + ' (git show only, the app checkout never moved; tests read, not run). Source: plan row KC3 (parity row M23).')


def _pic_gate194(s):
    a, b = _span194(s, '<div class="cwtool">', '</main>')
    head = _sub194(s[:a], '<span class="on">Inbox</span><span class="">Flow</span><span class="">Board</span>', '<span class="">Inbox</span><span class="">Flow</span><span class="on">Board</span>')
    P = _pill194
    rail = lambda n, label: '<div class="cwcol crail"><span class="num">%d</span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span class="nmv">%s</span></div>' % (n, label)
    gate = ('<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>implement</b><span>updated 6m ago</span></div><div class="t">Rotate the signing key</div>' + _ENG194 % ('claude', 'Opus 5.5 · High')
            + _LOCK194 % 'keys/rotate.ts' + '<div class="ln amb">A merge waits for your release. ' + P('Planned: no web test names this kind; the page draws the card’s reason') + '</div></div>')
    run = ('<div class="cwcard "><div class="k" style="flex-wrap:wrap"><b>ui</b><span>updated now</span></div><div class="t">Redirect screen copy</div>' + _ENG194 % ('claude', 'Sonnet 5.5 · Low') + _LOCK194 % 'docs/copy.md' + '</div>')
    board = ('<div class="cwboard" style="flex:none;height:270px"><div class="cwcol "><div class="cwch"><span class="st info"><i class="spin" aria-label="Working"></i>Running</span><span class="n">1</span></div><div class="cwcards">' + run + '</div></div>'
             '<div class="cwcol "><div class="cwch amber"><span class="st warn"><i class="sd"></i>Needs you</span><span class="n">1</span></div><div class="cwcards">' + gate + '</div></div>' + rail(2, 'Passed') + rail(0, 'Stopped · Cancelled') + '</div>')
    rows = [
        ('Taskboard', 'Needs you card: “A merge waits for your release.”', 'Planned for the card. The service puts the task in Needs you; the page draws the reason for any kind, and no web test names this one'),
        ('Flow line', 'The task’s Merge cell reads “Needs you”', 'Service built (cells.rs, from the merge entry that waits). The web words the cell; no test of this cell found'),
        ('Dashboard', 'Right now · Needs you: “A merge to release” 1', 'Built: the word is tested (dashboard/model.test.ts); the row’s test uses other kinds'),
        ('Notification', '“A merge waits for your release”, opens the task on the Flow line', 'Built and tested (notify/text.test.ts)'),
        ('Inbox', 'No row', 'Planned (needs-one-source-inbox)'),
        ('Review queue', 'Not counted among “more wait for you in the Inbox”', 'Service only (review_queue.rs leaves it out); the web does not read that line'),
        ('Release the merge', 'A Merge queue tab with Release and Turn the task down', 'Planned: no live Merge queue tab exists; the service’s release is the Person API'),
    ]
    cells = ''.join('<div><b>%s</b></div><div>%s</div><div>%s</div>' % r for r in rows)
    tbl = ('<div class="cwtbl" style="grid-template-columns:130px minmax(0,1fr) minmax(0,1.5fr)"><div class="h">Where</div><div class="h">What it says</div><div class="h">In the app today</div>' + cells + '</div>')
    mid = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px;overflow:hidden;min-height:0">' + board + tbl + '</div></div>'
    return _tall194(_nocount194(head + mid + s[b:]), '', 860)


# ---------------------------------------------------------------- apply
def _apply194():
    for k, i in enumerate(_EDIT194):
        g, kid, t, d, s = SECTIONS[_idx194(i)]
        assert _MARK194 not in d
    newt = {
        'needs-one-source-board-narrow-panel': (_T_NARROW, _D_NARROW, _pic_narrow194),
        'needs-one-source-idle': (None, _D_IDLE, _pic_idle194),
        'needs-one-source-cleared': (None, _D_CLEARED, _pic_cleared194),
        'needs-one-source-review-queue': (None, _D_RQ, _pic_rq194),
        'needs-one-source-inbox': (None, _D_INBOX, _pic_inbox194),
    }
    for i, (title, desc, draw) in newt.items():
        k = _idx194(i)
        g, kid, t, d, s = SECTIONS[k]
        pic = draw(s)
        assert pic != s, ('pass194: picture unchanged', i)
        assert _balance194(pic) == _balance194(s), ('pass194: html.parser balance differs', i, _balance194(pic), _balance194(s))
        SECTIONS[k] = (g, kid, title or t, desc, pic)
    # the new frame, cut from the Review queue frame (same shell and Crew page head)
    k = _idx194(_SIB194)
    g, kid, t, d, s = SECTIONS[k]
    assert SECTIONS[_idx194('needs-one-source-inbox')][0] == g
    ref = _PRE194[_idx194('needs-one-source-inbox')][4]
    pic = _pic_gate194(ref)
    assert _balance194(pic) == _balance194(ref), ('pass194: gate frame balance', _balance194(pic), _balance194(ref))
    assert _NEWID194 not in _IDS194
    SECTIONS.insert(k + 1, (g, _NEWID194, _T_GATE, _D_GATE, pic))
    # guards: ids stable, only the named sections changed
    ids = [s[1] for s in SECTIONS]
    assert len(ids) == len(set(ids)) and len(SECTIONS) == len(_PRE194) + 1
    assert [i for i in ids if i != _NEWID194] == _IDS194
    assert ids.index(_NEWID194) == ids.index(_SIB194) + 1
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE194:
        if old[1] in _EDIT194:
            assert by[old[1]][3].count(_MARK194) == 1 and old[0] == by[old[1]][0], ('pass194: mark or group', old[1])
        else:
            assert by[old[1]] == old, ('pass194: another section changed', old[1])
    assert by['needs-one-source-board-narrow-panel'][2] == _T_NARROW and '(Planned)' not in by['needs-one-source-board-narrow-panel'][2]
    for i in ('needs-one-source-idle', 'needs-one-source-cleared', 'needs-one-source-review-queue', 'needs-one-source-inbox', _NEWID194):
        assert by[i][2].endswith('(Planned)'), ('pass194: Planned label lost', i)
    print('crew pass 194: %d frames edited, %s added; %d screens, ids stable' % (len(_EDIT194), _NEWID194, len(SECTIONS)))


if any(_MARK194 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 194: already applied, nothing to do')
else:
    _apply194()

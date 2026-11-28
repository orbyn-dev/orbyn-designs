"""Crew pass 195: the held-command and sidebar-count claims in the needs-one-source frames (app origin/main 7ee25e61f, git show only, the app checkout never moved; tests read, not run).

  needs-one-source-board        Beta stays. The card for a held command (its Planned pill said the field has no kind for it) and the card "The review waits for you" are removed:
                                command_approval is a kind of the field (12 kinds), but its id is the hold's and the board draws a card only for a task's wait; a review that waits is
                                merge_waiting, already drawn. The built manual check is drawn instead. Needs you counts three; the sidebar's Crew count is gone (CrewNavRow.tsx draws none).
  needs-one-source-dashboard    Beta stays, picture unchanged. Caption: command_approval and merge_gate_waiting exist and are worded ("A command to approve", "A merge to release"),
                                asserted only by model.test.ts; no rightNow test sends them, so the picture draws only the tested rows.
  needs-one-source-working-board  caption only: the "same 0" sentence no longer says the Inbox, the Review queue and the sidebar all read the one field.
  kc8-resumed-stopped-again     caption and picture: the sidebar count is not the field's row; the count is removed.

  needs-one-source-review-queue  waiting_elsewhere is design: it counts waits that have an Inbox row besides the queue's own lists. The line is drawn for the final state (a held command and a
                                merge held at the gate counted once the Inbox has rows for them, M23 a and b; that part carries its own Planned pill). Still Planned for the web.
  needs-one-source-cleared / -merge-gate-waiting  the same framing in their Review queue cells.
  needs-one-source-idle         Idle is a crew-level state only (the crew has had a task, none owns live work, the field names nothing); the per-member Idle row is gone.
  levels-map, levels-l0-selfreported, join-joined  the joined member's Idle chip is gone (no per-worker Idle). needs-one-source-dashboard and -working-board: captions say no Idle count.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 195 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_195.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP195

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK195 = 'Pass 195 note.'
_SHA195 = '7ee25e61f'
_PRE195 = list(SECTIONS)
_IDS195 = [s[1] for s in _PRE195]
_EDIT195 = ['needs-one-source-board', 'needs-one-source-dashboard', 'needs-one-source-working-board', 'kc8-resumed-stopped-again', 'needs-one-source-review-queue',
            'needs-one-source-cleared', 'needs-one-source-merge-gate-waiting', 'needs-one-source-idle', 'levels-map', 'levels-l0-selfreported', 'join-joined']


class _Bal195(_HP195):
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


def _balance195(html):
    p = _Bal195()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx195(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass195: frame not found once', i, len(hits))
    return hits[0]


def _sub195(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass195: replace count', n, count, old[:110])
    return s.replace(old, new)


def _cut195(s, start, end, new):
    """Replace [start .. end] (both inclusive, each found exactly once, start before end) with new."""
    assert s.count(start) == 1 and s.count(end) == 1, ('pass195: cut anchors', start[:60], end[:60])
    a = s.index(start)
    b = s.index(end) + len(end)
    assert a < b
    return s[:a] + new + s[b:]


_NOCOUNT195 = r'(Crew<span class="cwpv">Preview</span>)<span class="n">\d+</span>'


def _nocount195(s):
    """The app's Crew row in the sidebar draws no count (CrewNavRow.tsx)."""
    out, n = _re.subn(_NOCOUNT195, r'\1', s)
    assert n == 1, ('pass195: sidebar count', n)
    return out


# ---------------------------------------------------------------- board
_KINDS195 = ('task_needs_person, could_not_start, manual_check, merge_waiting, merge_gate_waiting, command_approval, background_review, watch_failing, '
             'watch_could_not_run, tripwire_stop, worker_stopped_twice and could_not_stop')

_NEW_BOARD195 = (
    'The field has twelve kinds (' + _KINDS195 + '; crates/orbyn-contracts/src/crew/needs_you.rs). The board draws a card only for a wait whose id is a task’s '
    '(crates/orbyn-core/src/crew/flow/board.rs matches the field’s items to tasks by id). A command held for approval is command_approval and its id is the hold’s, so it has no card on this board: '
    'it is answered in the Approvals tab. The card the earlier picture drew for it, with a Planned pill that said the field has no such kind, is removed. '
    'The other earlier Planned card, “The review waits for you”, is removed too: a merge whose review waits is merge_waiting, the “The merge waits for you” card already drawn, and a background run’s review has no task and no card. '
    'A merge held at the gate (merge_gate_waiting) is a task’s wait and gets a card in the service, but no web test names its sentence, so it is not drawn (needs-one-source-merge-gate-waiting). '
    'The manual check, which the earlier picture left out to keep four cards, is drawn now with the card’s own reason (“A check only a person can make is waiting.”). '
    'The Crew row in the sidebar draws no count in the app (web/src/features/crew/flow/live/CrewNavRow.tsx), so none is drawn, and Needs you counts three. The counts here are sample data.')

_END_BOARD195 = (' ' + _MARK195 + ' The held-command and review-waits cards and the sidebar count are gone; the label stays Beta because every card now drawn is one the web draws and a named test covers '
                 '(question and merge that waits: kc3.test.tsx “draws the sentence each needs-you kind gives, with the question in its line”; manual check: “falls back to the card’s reason for a kind it does not know and for no kind”). '
                 'Re-read at origin/main ' + _SHA195 + ' (git show only; tests read, not run). See audit/pass-195-crew-heldcmd.md.')


def _desc_board195(d):
    d = _sub195(d, 'a_dismissed_could_not_start_card_keeps_its_place_without_a_sentence', 'a_dismissed_could_not_start_card_leaves_needs_you_with_the_field')
    d = _cut195(d, 'Two cards here carry a Planned pill because the field has no such kind', 'The counts here, and the sidebar’s 4, are sample data.', _NEW_BOARD195)
    d = _sub195(d, 'read at origin/main 2d54657a7', 'read at origin/main ' + _SHA195, 2)
    anchor = 'Sample data: tasks, engines, counts and times are examples.'
    assert d.endswith(anchor), 'pass195: board caption end'
    return d[:-len(anchor)] + anchor.rstrip() + _END_BOARD195


def _card195(kind, ago, title, eng, mdl, ln, amber):
    return ('<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>%s</b><span>%s</span></div><div class="t">%s</div>'
            '<div class="e"><b style="font-weight:500;color:var(--t1)">%s</b><span class="mdl">%s</span></div><div class="ln">%s</div><div class="ln amb">%s</div></div>'
            % (kind, ago, title, eng, mdl, ln, amber))


def _pic_board195(s):
    s = _nocount195(s)
    # Needs you: question, merge that waits, manual check (the held-command card and the review-waits card go)
    s = _cut195(s, '<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>implement</b><span>updated 2m ago</span></div><div class="t">Rename returnTo to next in the session code</div>',
                'The review waits for you <span class="cwpv" title="Planned: a review that waits is not a kind of the needs-you field; the Review queue owns it (waiting_elsewhere never counts it)" style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div></div>',
                '@@GAP@@')
    # the merge-that-waits card sat between the two removed cards: put it back, then the manual check
    merge = _card195('implement', 'updated 4m ago', 'Rotate the signing key', 'claude', 'Opus 5.5 · High', 'keys/rotate.ts', 'The merge waits for you')
    check = _card195('test', 'updated 9m ago', 'Check the redirect by hand on staging', 'claude', 'Sonnet 5.5 · Medium', 'staging', 'A check only a person can make is waiting.')
    s = _sub195(s, '@@GAP@@', merge + check)
    s = _sub195(s, '<span class="st warn"><i class="sd"></i>Needs you</span><span class="n">4</span>', '<span class="st warn"><i class="sd"></i>Needs you</span><span class="n">3</span>')
    s = _sub195(s, '<div class="app uni has-side" style="height:1060px">', '<div class="app uni has-side" style="height:800px">')
    return s


# ---------------------------------------------------------------- dashboard
_NEW_DASH195 = (
    'The earlier picture’s Idle tile is removed because Idle is not served. Its “A command to approve” and “A review that waits” rows are not drawn either, but not because the field lacks the kinds: '
    'it has command_approval and merge_gate_waiting, and the page words them “A command to approve” and “A merge to release” (waitingKindLabel in web/src/features/crew/dashboard/model.ts). '
    'The only test that asserts either word is model.test.ts (“gives every wait and reason its own words, and an unknown one its raw word”); no rightNow.test.tsx case sends them, because its sample field holds a question and a merge that waits. '
    'The page draws a row for any kind with a live count, so a held command would show as “A command to approve”, but the picture draws only the rows a dashboard test draws. '
    '“A review that waits” is not a kind: a merge whose review waits is “A merge that waits”, and a background run’s review reads “A background run to review”.')


def _desc_dash195(d):
    d = _cut195(d, 'The earlier picture’s Idle tile and its “A command to approve”', 'the page draws no row without a live count.', _NEW_DASH195)
    d = _sub195(d, 'Needs you is the field the Board and the Inbox read, not necessarily the same count:',
                'Needs you is the field the Board reads, and the Inbox lists the same waits from separate routes today, so not necessarily the same count:')
    d = _sub195(d, 'There is no Idle tile: Idle is not served (the store keeps no crew member that holds no task) and the page draws no such tile',
                'There is no Idle tile and no Idle count: Idle is a state of the whole crew (needs-one-source-idle), never of a worker, and a member is minted per task, so a count of idle workers would count every finished task. The page draws no such tile')
    d = _sub195(d, 'read at origin/main 2d54657a7', 'read at origin/main ' + _SHA195, 2)
    anchor = 'Sample data: tasks, engines, counts and times are examples.'
    assert d.endswith(anchor), 'pass195: dashboard caption end'
    return d[:-len(anchor)] + anchor.rstrip() + ' ' + _MARK195 + ' The row’s “A merge to release” word is asserted only by model.test.ts (waitingKindLabel); the live row’s own test uses other kinds. Re-read at origin/main ' + _SHA195 + '. See audit/pass-195-crew-heldcmd.md.'


# ---------------------------------------------------------------- working board and resumed
def _desc_working195(d):
    d = _sub195(d, 'That is the same 0 as the Inbox, the Review queue and the sidebar (no count), because all of them read the one field and a worker that owns live work is neither waiting nor idle.',
                'That sentence is the app’s wording. The Crew row in the sidebar draws no count (web/src/features/crew/flow/live/CrewNavRow.tsx), the Inbox builds its rows from separate routes, and the web does not read the Review queue’s count of the field, '
                'so no test follows the zero across those surfaces. What the field gives is 0 here, because a worker that owns live work is Working and not waiting. There is no per-worker Idle (needs-one-source-idle).')
    return d + ' ' + _MARK195 + ' See audit/pass-195-crew-heldcmd.md.'


def _desc_resumed195(d):
    d = _sub195(d, 'the sidebar’s 1 is that row (kc8-resumed-inbox), not a board card.',
                'the field names that row (its Inbox frame is kc8-resumed-inbox), not a board card; the Crew row in the sidebar draws no count (CrewNavRow.tsx), so none is drawn.')
    return d + ' ' + _MARK195



_PILL195 = '<span class="cwpv" title="%s" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'


def _desc_rq195(d):
    d = _cut195(d, 'Which kinds it can name: the field’s, except the four', 'which the earlier picture said.',
                'waiting_elsewhere is by design the waits that have an Inbox row besides this queue’s own lists. It skips merge_waiting and background_review, which this queue lists itself, and command_approval and merge_gate_waiting, '
                'which have no Inbox row yet (crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; no test names these skips, so this reading is from the code only). Once the Inbox has rows for a held command and a merge held at the gate '
                '(M23 items a and b, Eng 1), the core counts them too. The line here is drawn for that final state: a question, a refused start and a watch are counted by the service today; “1 command · 1 merge” carries its own Planned pill because it is counted only after those two Inbox rows exist. '
                'The web reads none of it, so the whole line stays Planned. The earlier note called the skips a gap and said a command and a merge “could never be sent”; that framing was wrong, they are the design.')
    return d + ' ' + _MARK195 + ' The line is redrawn for the final state (see audit/pass-195-crew-heldcmd.md).'


def _pic_rq195(s):
    s = _sub195(s, '<b style="font-weight:500;color:var(--t1)">3 more wait for you in the Inbox</b><span>1 refused start · 1 question · 1 watch</span>',
                '<b style="font-weight:500;color:var(--t1)">5 more wait for you in the Inbox</b><span>1 refused start · 1 question · 1 watch</span><span>1 command · 1 merge</span>'
                + _PILL195 % 'Planned: the core counts these two only once the Inbox has rows for a held command and a merge held at the gate (M23 items a and b)')
    return s


def _desc_append195(extra=''):
    return lambda d: d + ' ' + _MARK195 + extra


def _pic_cleared195(s):
    return _sub195(s, 'Planned: the service counts it (waiting_elsewhere, never a held command, a merge gate or a review this queue owns) and the web does not read it',
                   'Planned: the service counts the waits that have an Inbox row besides this queue’s own lists (waiting_elsewhere); a held command and a merge held at the gate join once the Inbox has rows for them. The web does not read it')


def _pic_gate195(s):
    return _sub195(s, 'Not counted among “more wait for you in the Inbox”</div><div>Service only (review_queue.rs leaves it out); the web does not read that line',
                   'Counted among “more wait for you in the Inbox” once the Inbox has a row for it</div><div>Planned: the service skips it until then (review_queue.rs, M23 item b); the web does not read that line')


def _desc_idle195(d):
    d = _sub195(d, 'Planned. Needs core: the member list (Eng 2), then web (Eng 1). When the one field says nothing waits and no worker owns live work, the page says so',
                'Planned. Needs core: the crew-level state (Eng 2), then web (Eng 1). Idle is a state of the whole crew and never of a worker: the crew has had a task, no worker owns live work and the needs-you field names nothing. '
                'A crew that never ran stays “no workers yet”. When that holds, the page says so')
    d = _sub195(d, 'the header reads “0 working · 0 need you”,', 'the header reads “0 working · 0 need you” and the crew carries the word Idle (Planned),')
    d = _cut195(d, 'The joined member that holds no task reads Idle, and that word is Planned:', 'whether the summary counts an idle member is open and is not drawn here.',
                'There is no per-worker Idle. A member is minted per task, so a finished task’s member would read Idle forever; no member row, Map card or dashboard tile draws or counts it, and the summary counts workers, those working and those that need you, never idle '
                '(web/src/features/crew/map/model.ts crewSummary; map/kc3.test.tsx asserts no “Idle” on the page; CrewDashboard.live serves no Idle and rightNow.test.tsx asserts no “Idle” on the dashboard). '
                'The crew-level word is Planned: core derives it once on the service (Eng 2), then the Map and the header draw it (Eng 1).')
    return d + ' ' + _MARK195 + ' The earlier picture’s joined member reading Idle (“Holds no task”, “idle 2h”) is removed, per the lead’s ruling (Eng 2).'


def _pic_idle195(s):
    s = _sub195(s, '0 working · 0 need you</span><span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>',
                '0 working · 0 need you</span><span class="st">Idle</span>' + _PILL195 % 'Planned: Idle is a state of the whole crew (it has had a task, none owns live work, the field names nothing); core derives it first (Eng 2), then the web (Eng 1)')
    a = s.index('>opencode</b>')
    a = s.rindex('<div style="margin-left:18px">', 0, a)
    end = 'idle 2h</span></span></div></div>'
    assert s.count(end) == 1
    b = s.index(end) + len(end)
    assert a < b
    return s[:a] + s[b:]


_CHIP195 = '<span class="st neutral"><i class="sd"></i>Idle</span>'


def _pic_chip195(s):
    return _sub195(s, _CHIP195, '')


_CHIPNOTE195 = ' The joined member draws no Idle chip: Idle is a state of the whole crew, not of a worker (needs-one-source-idle).'


def _apply195():
    for i in _EDIT195:
        assert _MARK195 not in SECTIONS[_idx195(i)][3]
    plan = {
        'needs-one-source-board': (_desc_board195, _pic_board195),
        'needs-one-source-dashboard': (_desc_dash195, None),
        'needs-one-source-working-board': (_desc_working195, None),
        'kc8-resumed-stopped-again': (_desc_resumed195, _nocount195),
        'needs-one-source-review-queue': (_desc_rq195, _pic_rq195),
        'needs-one-source-cleared': (_desc_append195(), _pic_cleared195),
        'needs-one-source-merge-gate-waiting': (_desc_append195(), _pic_gate195),
        'needs-one-source-idle': (_desc_idle195, _pic_idle195),
        'levels-map': (_desc_append195(_CHIPNOTE195), _pic_chip195),
        'levels-l0-selfreported': (_desc_append195(_CHIPNOTE195), _pic_chip195),
        'join-joined': (_desc_append195(_CHIPNOTE195), _pic_chip195),
    }
    for i, (dfn, pfn) in plan.items():
        k = _idx195(i)
        g, kid, t, d, s = SECTIONS[k]
        pic = pfn(s) if pfn else s
        if pfn:
            assert pic != s, ('pass195: picture unchanged', i)
            assert _balance195(pic) == _balance195(s), ('pass195: html.parser balance differs', i, _balance195(pic), _balance195(s))
        SECTIONS[k] = (g, kid, t, dfn(d), pic)
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS195 and len(SECTIONS) == len(_PRE195)
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE195:
        if old[1] in _EDIT195:
            n = by[old[1]]
            assert n[3].count(_MARK195) == 1 and old[0] == n[0] and old[2] == n[2], ('pass195: mark, group or title', old[1])
        else:
            assert by[old[1]] == old, ('pass195: another section changed', old[1])
    b = by['needs-one-source-board'][4]
    assert 'has no kind for a held command' not in b and 'review waits for you' not in b and '>Planned<' not in b
    for i in _EDIT195:
        assert 'no kind for a held command' not in by[i][3].replace('earlier claim', '') or 'earlier' in by[i][3]
    print('crew pass 195: %d frames edited; %d screens, ids stable' % (len(_EDIT195), len(SECTIONS)))


if any(_MARK195 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 195: already applied, nothing to do')
else:
    _apply195()

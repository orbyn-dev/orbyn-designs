"""Crew pass 204: the Review coverage frames re-read, and the remaining "not built" / Planned captions judged frame by frame against origin/main 9938b23bb.

App read at origin/main 9938b23bb (git show only, the app checkout never moved; tests read, not run). See audit/pass-204-coverage-sweep.md for every frame checked, with its verdict.

What this pass changes (each frame listed in the audit note):
  - Map tree: the web draws the Crew map as a tree (from 640 px up, up to eight workers) and the lanes as swim lanes; the old sentence "the drawn tree is Planned: the beta Map is the nested list
    at every width" and its Planned bar are replaced in 36 frames, the swim lanes sentence and bar in 5 lanes frames and the Map or list ruling in crew-decisions
  - Review coverage: the live page labels the count "Agent or unconfirmed" (the old picture said "Agent-written"), four pictures redrawn; a test title quoted wrongly
  - entry-crew-escape-tab-states (+narrow-panel): the Possible tab strip is built and tested, flipped to Beta
  - crew-map-engine-states: the app words the broken and unconfirmed engines "codex: Broken" and "codex: Sign-in unconfirmed"
  - orbyn-engineering bdb5fd4c6 (29 Nov): the final-Undo toast, the failed digest save, a proposal that is no longer open and the projects error have the app's own words now
  - kc9: native discovery of an approved local skill is built for Claude Code runs (4c7b03977), 21 captions said it was not built
  - mergequeue-forecast: the service has a dry-run conflict forecast of queued merges, the web does not draw it

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 204 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_204.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP204

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK204 = 'Pass 204 note.'
_SHA204 = '9938b23bb'
_PRE204 = list(SECTIONS)
_APPLIED204 = any(_MARK204 in _s_[3] for _s_ in SECTIONS)
_IDS204 = [s[1] for s in _PRE204]


class _Bal204(_HP204):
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


def _balance204(html):
    p = _Bal204()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx204(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass204: frame not found once', i, len(hits))
    return hits[0]


def _sub204(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass204: replace count', n, count, old[:110])
    return s.replace(old, new)


_EDITS204 = {}   # id -> [caption subs, notes, picture functions]


def _edit204(i, subs, note, pic=None):
    e = _EDITS204.setdefault(i, [[], [], []])
    e[0].extend(subs)
    e[1].append(note)
    if pic is not None:
        e[2].append(pic)


_RE204 = 'Re-read at origin/main ' + _SHA204 + ' (git show only; tests read, not run).'
_MAPTEST = 'web/src/features/crew/map/map.test.tsx'

# ================================================================ 1. The Map tree and the swim lanes are built
_TREE_OLD = 'The drawn tree is Planned: the beta Map is the nested list of crew-map-list, at every width, so the tree carries a Planned pill.'
_TREE_SHORT = ('The drawn tree is Beta, not Planned: the web draws it from 640 px up with up to eight workers, and the nested list of crew-map-list below 640 px or past eight workers '
               '(' + _MAPTEST + ' describe “the wide Map tree from the map route”, “is the drawn tree in a wide panel with a few workers”, “is a list past eight workers even in a wide panel (crew-map-many)”). '
               'The branch, per-worker tokens and the subagent rows stay Planned (crew-map has the tests).')
_TREE_LONG = ('The drawn tree is Beta, not Planned: the web draws it from 640 px up with up to eight workers, and the nested list of crew-map-list below 640 px or past eight workers (MapView.tsx; ' + _MAPTEST + '): '
              '“puts the lead in the first column and a card per worker in the second, with a solid line for who started whom”, '
              '“draws each message as a dashed line between its members, with the message’s own label and how it arrived”, '
              '“draws the design’s legend for what the lines mean, and its words for how a message arrives”, '
              '“is the drawn tree in a wide panel with a few workers” and “is a list past eight workers even in a wide panel (crew-map-many)”. '
              'Still Planned, each with a pill: the branch and per-worker tokens (“keeps per-worker tokens and the branch Planned, naming the reads the map does not carry”) and the subagent rows (“draws one subagent report beside each worker: '
              'reported without inventing the rows, not reported as not an empty tree”: the app says whether an engine reports its subagents, not which). The tests run in jsdom with a stubbed width, so the 640 px switch is asserted, the layout is not measured.')
_TREE_NOTE = ('The sentence “the drawn tree is Planned: the beta Map is the nested list at every width” is corrected: MapView.tsx draws the tree wide (up to eight workers) since orbyn-engineering bb462bad8 and b814d0ce8 (20 and 21 Nov) and the old '
              'whole-tree Planned bar of the picture is removed or narrowed to what is still Planned (the branch and the subagent rows). ' + _RE204)

_TREE_BAR204 = _re.compile(r'<div style="(position:absolute;(?:right|left):16px;bottom:10px;z-index:5;display:flex;[^"]*)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
                           r'title="Planned: the drawn tree is not built; the beta Map is the nested list">Planned</span><span>The beta Map is the nested list, at every width\.</span></div>')


def _tree_pic204(s):
    task = 'Task agent' in s
    branch = bool(_re.search(r'crew/redirect-impl|fix/login|lead’s checkout', s))
    if task and branch:
        title, text = 'Planned: no Map read carries the branch or the names of a worker’s subagents', 'The branch and the subagent rows are Planned: no Map read carries them.'
    elif task:
        title, text = 'Planned: no Map read names a worker’s subagents', 'The subagent rows are Planned: the Map says whether an engine reports them, not which.'
    elif branch:
        title, text = 'Planned: no Map read reports a branch', 'The branch is Planned: no Map read carries it.'
    else:
        title = text = None

    def rep(m):
        if title is None:
            return ''
        return ('<div style="%s"><span class="cwpv" style="height:16px;margin-left:0;flex:none" title="%s">Planned</span><span>%s</span></div>' % (m.group(1), title, text))
    out, n = _TREE_BAR204.subn(rep, s)
    assert n == 1, ('pass204: tree bar count', n)
    assert 'Planned: the drawn tree is not built' not in out
    return out


def _tree_node_states_pic204(s):
    old = ('<span class="cwpv" style="height:16px;margin-left:0;flex:none" title="Planned: the drawn tree is not built; the beta Map is the nested list">Planned</span>'
           '<span>These are the nodes of the drawn tree. The beta Map draws the same states as the rows of the nested list.</span>')
    new = '<span>These are the nodes of the drawn tree, which the web draws from 640 px up. Below that, or past eight workers, the nested list draws the same states as its rows.</span>'
    return _sub204(s, old, new)


# every frame that carries the old sentence
_TREE_FRAMES = [s[1] for s in _PRE204 if _TREE_OLD in s[3]]
assert _APPLIED204 or len(_TREE_FRAMES) == 35, (len(_TREE_FRAMES), _TREE_FRAMES)
for _i in _TREE_FRAMES:
    _edit204(_i, [(_TREE_OLD, _TREE_LONG if _i == 'crew-map' else _TREE_SHORT, 1)], _TREE_NOTE, _tree_pic204 if _i != 'crew-node-states' else None)

_TREE_PIC_ONLY = [s[1] for s in _PRE204 if 'Planned: the drawn tree is not built' in s[4] and s[1] not in _TREE_FRAMES]
assert _APPLIED204 or _TREE_PIC_ONLY == ['crew-node-states'], _TREE_PIC_ONLY

_edit204('crew-node-states', [
    ('The nodes are those of the drawn tree, which is Planned: the beta Map is the nested list of crew-map-list, and its rows say the same states in the same words (a failed row says Failed; the reason is Planned).',
     'The nodes are those of the drawn tree, which the web draws from 640 px up with up to eight workers (Beta, see crew-map); below that, or past eight workers, the nested list of crew-map-list says the same states in the same words (a failed row says Failed; the reason is Planned).', 1),
], 'The sentence “the drawn tree is Planned: the beta Map is the nested list” is corrected (see crew-map); the picture’s Planned pill on the header line is removed. The Subagent card at the foot (Task agent · explorer) is Planned: the app draws no subagent row (see crew-map). ' + _RE204, _tree_node_states_pic204)

_edit204('crew-map', [
    ('The map draws the subagents that claude and codex report, one level deep; ACP, AG-UI, terminal and every other engine say “Subagents not reported”.',
     'The map draws a subagent card beside each worker that says whether the engine reports its subagents (claude and codex do; ACP, AG-UI, terminal and every other engine say “Subagents not reported”); the rows naming each subagent are Planned, because no Map read names them.', 1),
], 'The sentence “the map draws the subagents that claude and codex report, one level deep” is narrowed: the app draws the card and the word, not the rows (MapView.tsx Sub, “A read that names them is not built.”); the picture’s Task agent rows keep their Planned note. ' + _RE204)

_edit204('crew-map-list', [
    ('The Map of the beta is a nested list, at every width: the lead, then each worker under it, one level.',
     'The Map of the beta is a nested list below 640 px and past eight workers: the lead, then each worker under it, one level (wide, with up to eight workers it is the drawn tree of crew-map).', 1),
    ('The drawn tree (crew-map) is Planned.', 'The drawn tree (crew-map) is Beta.', 1),
], 'Two sentences are corrected: “at every width” and “the drawn tree is Planned” (the web draws the tree wide, ' + _MAPTEST + ' “is the drawn tree in a wide panel with a few workers”, “draws the lead, then each worker under it, with the outcome, state, unread and the subagents word, when the panel is narrow”). ' + _RE204)

_edit204('crew-map-many', [
    ('The beta Map is one nested list of every worker under the lead at any count (crew-map-list); it has no grouping, search, filters, toggle or subagent rows.',
     'The beta Map does switch by itself past eight workers, to one nested list of every worker under the lead (crew-map-list; Beta: ' + _MAPTEST + ' “is a list past eight workers even in a wide panel (crew-map-many)”); '
     'that list has no grouping, search, filters, toggle or subagent rows.', 1),
], 'The sentence “one nested list at any count” is corrected: up to eight workers wide the beta draws the tree; the switch past eight is built, the grouping, search, filters and toggle are not. ' + _RE204)

_edit204('crew-decisions', [
    ('The decision of record “Map or list” is Planned: the beta Map is one nested list at every size, with no grouping and no Map/List toggle.',
     'The decision of record “Map or list” is built in part: the beta Map is the drawn tree up to eight workers and from 640 px up, and the nested list below 640 px or past eight workers; grouping, search, filters and the Map/List toggle are Planned '
     '(' + _MAPTEST + ' “is a list past eight workers even in a wide panel (crew-map-many)”).', 1),
], 'The sentence “one nested list at every size” is corrected. ' + _RE204)

_edit204('crew-map-narrow-panel', [
    ('Open in Crew shows the same list on the Crew page; the drawn tree is Planned.',
     'Open in Crew shows the Crew page, which draws the tree when it is wide and the crew has up to eight workers (crew-map) and the same list below 640 px or past eight workers.', 1),
], 'The sentence “the drawn tree is Planned” is corrected (see crew-map). The panel itself is always the list: ' + _MAPTEST + ' “draws the lead, then each worker under it, with the outcome, state, unread and the subagents word, when the panel is narrow”. ' + _RE204)

# ---------------------------------------------------------------- lanes: the swim lanes
_SWIM_OLD = ('The swim lanes with arrows between them are Planned: the beta Lanes tab is the lanes listed beside a list of messages and the shared board’s facts, at every width (lanes-messages, lanes-board-facts).')
_SWIM_NEW = ('The swim lanes with arrows between them are Beta, not Planned: the web draws them from 640 px up, over a time axis taken from the messages, and the lanes listed (lanes-messages) below that '
             '(' + _MAPTEST + ' describe “the conversation lanes’ swim lanes”: “draws one lane per member, the lead first, with the engine and model the map route carries”, '
             '“draws each message as an arrow between its lanes, labelled with how it arrived and its kind”, “draws the live legend with the waiting crew_ask call”, '
             '“draws the worker’s outcome as a bar over its run, and no crew label the map does not carry”, and “draws the swim lanes and not the list when the panel is wide”). '
             'A lane’s level is Planned: no read reports it (“takes its time axis from the messages and marks the lane level it cannot read Planned”). The facts beside them are as lanes-board-facts says.')
_SWIM_NOTE = ('The sentence “the swim lanes with arrows are Planned: the beta Lanes tab is the lanes listed beside a list of messages, at every width” is corrected: LanesView.tsx draws the swim lanes wide (swimLayout) and the list only when narrow. '
              'The picture’s whole-lanes Planned bar is removed or narrowed to the lane level. ' + _RE204)
_LANE_BAR = _re.compile(r'<div style="(position:absolute;right:14px;bottom:8px;z-index:5;display:flex;[^"]*)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
                        r'title="Planned: the swim lanes with arrows are not built; the beta Lanes tab is a message list">Planned</span><span>The beta Lanes tab is a list of messages \(lanes-messages\)\.</span></div>')


def _lanes_pic204(s):
    level = bool(_re.search(r'>L[0-2]<', s))

    def rep(m):
        if not level:
            return ''
        return ('<div style="%s"><span class="cwpv" style="height:16px;margin-left:0;flex:none" title="Planned: no route reports a lane’s level">Planned</span>'
                '<span>A lane’s level is Planned: no Map read carries it.</span></div>' % m.group(1))
    out, n = _LANE_BAR.subn(rep, s)
    assert n == 1, ('pass204: lane bar count', n)
    return out


_SWIM_FRAMES = [s[1] for s in _PRE204 if _SWIM_OLD in s[3]]
assert _APPLIED204 or sorted(_SWIM_FRAMES) == sorted(['lanes-main', 'lanes-message', 'lanes-acp', 'lanes-many', 'lanes-empty']), _SWIM_FRAMES
for _i in _SWIM_FRAMES:
    _edit204(_i, [(_SWIM_OLD, _SWIM_NEW, 1)], _SWIM_NOTE, _lanes_pic204)

_edit204('lanes-main', [
], 'The lane levels (L1, L2) the picture draws are Planned: the app draws a Planned chip where it has no level. ' + _RE204)

_edit204('lanes-messages', [
    ('beside a list of messages in time order, at every width.', 'beside a list of messages in time order below 640 px and in the 320 px panel; wide, the lanes are the swim lanes of lanes-main.', 1),
    ('The swim lanes with arrows (lanes-main) are Planned.',
     'The swim lanes with arrows (lanes-main) are Beta from 640 px up (' + _MAPTEST + ' “draws the swim lanes and not the list when the panel is wide”, “draws the lanes as the list of members, with no swim lanes, when the panel is narrow”).', 1),
], 'Two sentences are corrected: “at every width” and “the swim lanes are Planned”. ' + _RE204)

_edit204('lanes-narrow-panel', [
    ('The Lanes tab is the same at every width: the lanes listed, a member filter, then the messages in time order, one line each',
     'In the 320 px panel and below 640 px the Lanes tab is the lanes listed, a member filter, then the messages in time order, one line each', 1),
], 'The sentence “the same at every width” is corrected: wide, the lanes are drawn as swim lanes (lanes-main); the member filter and the message lines are the same at every width. ' + _RE204)

# ================================================================ 2. Review coverage: the label the live page draws
_LEG_OLD = ('<span>Agent-written</span><b>Lines the merges wrote, counted per merge from the note Crew records at merge. Not the lines still on main today</b>')
_LEG_NEW = ('<span>Agent or unconfirmed</span><b>Lines the merges wrote that no person is recorded as writing, counted per merge from the note Crew records at merge. Not the lines still on main today</b>')
_LEG_PLANNED = ('<span>Agent or unconfirmed</span><b><span class="cwpv" style="height:16px;margin-right:6px;vertical-align:middle" title="Planned: the app draws no authorship count today">Planned</span>'
                'Where authorship appears later: lines an agent wrote, and lines no one has confirmed as a person’s. Lines Crew cannot confirm count here. No count is drawn yet</b>')


def _label_pic204(s):
    s = _sub204(s, 'agent-written lines from', 'agent or unconfirmed lines from', 1)
    if 'How to read this' in s:
        s = _sub204(s, '>Agent-written lines<', '>Agent or unconfirmed lines<', 2)
        s = _sub204(s, _LEG_OLD, _LEG_NEW, 1)
        s = _sub204(s, _LEG_PLANNED, '', 1)
    return s


_LABEL_NOTE = ('The live page labels its count “Agent or unconfirmed” (LiveCoverage.tsx: the as-of line “… agent or unconfirmed lines from N merges since …”, both table headers “Agent or unconfirmed lines” and the “How to read this” row; '
               'orbyn-engineering a92d3cc94, 19 Nov, before the earlier re-pin), not “Agent-written”: the picture said “Agent-written”, so the as-of line, the two headers and the first row of How to read this are redrawn to the app’s words, '
               'and the Planned row of the same name is gone because the label is built. No test asserts the label. “Person” stays Planned (no count, no row in the app). ' + _RE204)
_edit204('capacity-coverage', [
    ('Planned: who wrote a line. The app draws no agent or person count by authorship today, and the wording above is what it draws. Where authorship appears later, the page shows a person count and Agent or unconfirmed (an agent’s lines, and any line Crew cannot confirm as a person’s); both are drawn as Planned in “How to read this”, with no numbers, and nothing here says a person wrote the lines that are not agent’s.',
     'Built, but asserted by no test: the count is labelled “Agent or unconfirmed” (the lines an agent wrote plus any line no person is recorded as writing). Planned: a person count, that is who wrote a line: the app draws none, “Person” in “How to read this” is a Planned row with no number, and nothing here says a person wrote the lines that are not agent’s.', 1),
], _LABEL_NOTE, _label_pic204)
for _i in ['capacity-coverage-picker', 'entry-crew-coverage-back-capacity', 'entry-crew-coverage-back-log']:
    _edit204(_i, [], _LABEL_NOTE, _label_pic204)

_edit204('capacity-coverage-no-project', [
    ('live.test.tsx “says only No project to show when the service lists none (settings, coverage)”',
     'live.test.tsx “says only No project to show when the service lists none (%s), with no header, map or zero” (run for settings and for coverage)', 1),
], 'The quoted test title is corrected to the title the test has. ' + _RE204)

# ================================================================ 3. Possible tab strip: Beta
_HEAD204 = 'web/src/features/crew/escape/live/head.test.tsx'
_TAB_NEW = ('Beta: built in the web and tested (' + _RE204[:-1] + '). LogHead.tsx draws the tab strip, All escapes and Possible N, on the escape log and on the possible list, with the count from the same read as the log’s Possible tile. '
            'Tests (' + _HEAD204 + '): “shows the count the log reads, with All escapes selected on the log and each tab opening its page for the project” (some waiting), '
            '“keeps the tab with 0 when none waits, and draws the count in full with its separator when many do” (none, many), “reads out an ellipsis as a status while the log is read, and the list still opens” (reading), '
            '“says can’t read, with a dash and never a zero, when the log can’t be read” (not readable) and “selects Possible on the possible list, whose count is the log’s, never the sum with the confirmed ones”.')
_edit204('entry-crew-escape-tab-states', [
    ('Not built: the tab strip, which Engineering builds.', _TAB_NEW + ' The strip at the picture’s width is covered by the same tests; the picture’s Review tab and its Planned pill are not part of this claim.', 1),
], 'The sentence “Not built: the tab strip” is wrong: the strip is built and tested (escape-log and escape-empty already said so). Flipped to Beta. ' + _RE204)
_edit204('entry-crew-escape-tab-states-narrow-panel', [
    ('Not built: the tab strip, which Engineering builds.',
     _TAB_NEW + ' In the 320 px panel: ' + _HEAD204 + ' “draws the same strip in a 640 px window and in the 320 px panel” (the width is stubbed, the layout is not measured).', 1),
], 'The sentence “Not built: the tab strip” is wrong (see entry-crew-escape-tab-states). Flipped to Beta. ' + _RE204)

# ================================================================ 4. The engine words of the Map
_edit204('crew-map-engine-states', [
    ('(“codex isn’t running.”, “codex isn’t signed in.”, “Sign-in to codex isn’t confirmed.”, “codex can’t start.”)',
     '(“codex isn’t running.” and “codex isn’t signed in.”; for the other two the line is the engine and the registry’s own word, “codex: Sign-in unconfirmed” and “codex: Broken”)', 1),
], 'Beta: built in the web and tested. The last two lines are redrawn to the app’s words (map/model.ts engineProblem: the two states with no frame say the registry’s word; ' + _MAPTEST + ' describe “all five registry states” '
   '“draws each engine’s registry word in the list, on its row and, for the four that cannot take work, in a banner”; map/model.test.ts “words the engine registry’s five states, with no offline value”). The line reads “{engine} · {status}” in the list and on each row, as drawn. '
   'The wire values in mono beside each card are a design note, not drawn by the app. ' + _RE204,
   lambda s: _sub204(_sub204(s, 'Sign-in to codex isn’t confirmed.', 'codex: Sign-in unconfirmed', 1), 'codex can’t start.', 'codex: Broken', 1))

# ================================================================ 5. bdb5fd4c6 (29 Nov): the app's own words
_B204 = 'orbyn-engineering bdb5fd4c6 (29 Nov 02:25, after the earlier read)'
_edit204('lessons-delete-final', [
    ('the Undo toast closes and a plain toast shows the service’s own message.', 'the Undo toast closes and a plain toast says “That delete is final now.”', 1),
    ('Code: UndoToast.tsx closes the Undo on a 404 and pushes the message through the shared toast;', 'Code: UndoToast.tsx closes the Undo on a 404 and pushes its own sentence, “That delete is final now.”;', 1),
    ('the service’s message is the one toast pushed and the Undo is closed. The test stubs the service with its own sentence, “That delete is final now.”; the real service answers 404 not_found for an Undo it no longer takes, and its message is the error type’s own, “lesson not found” (crates/orbyn-core/src/error.rs, NotFound, and public_message; crates/orbyn-core/src/crew/tests/lessons_person.rs asserts the 404 and the code, not the message). The picture draws that message, because it is what the app would show; the app has no sentence of its own for this case (see the pass 191 audit note).',
     'the toast “That delete is final now.” is pushed, the service’s own “lesson not found” is not (the test answers 404 with that message and asserts both), and the Undo is closed. The service answers 404 not_found with “lesson not found” (crates/orbyn-core/src/crew/tests/lessons_person.rs asserts the 404 and the code); the app now has its own sentence for this case and the picture draws it.', 1),
], 'The picture’s toast said “lesson not found” and the caption said the app has no sentence of its own: since ' + _B204 + ' it has (UndoToast.tsx), so the toast is redrawn to “That delete is final now.” and the caption corrected. ' + _RE204,
   lambda s: _sub204(_sub204(s, 'aria-label="lesson not found"', 'aria-label="That delete is final now."', 1), '<span>lesson not found</span>', '<span>That delete is final now.</span>', 1))

_edit204('settings-crew-digest-save-failed', [
    ('which is the dev mock’s message for a failed write (web/mock/crew.ts, crew-digest-save-fail); the row prints whatever message the service sends, and the service’s message for a store failure is “Orbyn hit an internal error. Check the service log.” (crates/orbyn-core/src/error.rs public_message).',
     'which is the row’s own sentence for any failed save (DigestTime.tsx, since ' + _B204 + '): the service’s message is not shown, so a store failure (“Orbyn hit an internal error. Check the service log.”, crates/orbyn-core/src/error.rs public_message) reads the same line.', 1),
    ('an alert with that sentence, and the field still reading 17:00.', 'an alert with that sentence, no text of the service’s “internal error”, and the field still reading 17:00.', 1),
], 'The sentence “the row prints whatever message the service sends” is corrected: it prints its own words now. The picture is unchanged (it already drew that line). ' + _RE204)

_edit204('lessons-projects-error', [
    ('The form is not drawn, because no project is known yet;', 'Above the block the way back is drawn, Back to Lessons, a link to the Lessons list for the address’s repository (since ' + _B204 + '; web/src/features/crew/lessons/states.test.tsx “says Can’t read the projects, and its Retry reads the projects again” asserts the link). The form is not drawn, because no project is known yet;', 1),
], 'The picture had no way back above the error; the app draws Back to Lessons there (LessonAddPage.tsx and LessonCardPage.tsx), so the link is added. ' + _RE204,
   lambda s: _sub204(s, '<div class="cwsheet" style="max-width:760px;margin-top:44px"><div role="alert"',
                     '<div class="cwsheet" style="max-width:760px;margin-top:44px"><div style="display:flex"><span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="Back to Lessons">'
                     '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg><span style="text-decoration:underline;text-underline-offset:2px">Back to Lessons</span></span></div><div role="alert"', 1))

_REV204 = 'web/src/features/crew/lessons/proposals/review.test.tsx'
_edit204('kc9-skill-proposal-approve-unknown', [
    ('After the second read, a proposal that is no longer open makes the page draw nothing (code, not asserted).',
     'After the second read, a proposal that is no longer open sends the person back to the Lessons page (since ' + _B204 + '): an approved one is marked added there with no toast (' + _REV204 + ' “goes back to the Lessons page with the skill marked added when the read after an unknown outcome finds it approved”), '
     'any other one with the toast “This proposal is not open any more.” (“goes back to the Lessons page, telling why, when the read finds the proposal no longer open”). Neither is drawn by a frame.', 1),
], 'The sentence “the page draws nothing” is corrected: the page goes back to Lessons. ' + _RE204)
_edit204('kc9-skill-proposal-approve-moved-on', [
    ('SkillProposalPage.tsx takes the same branch for not_open, where the list read again no longer holds an open card; no web test names not_open, so it has no frame.',
     'SkillProposalPage.tsx takes the same branch for the not_open answer (no web test names not_open, so it has no frame of its own). Since ' + _B204 + ' a read that no longer holds the proposal open also sends the person back, with the plain toast “This proposal is not open any more.” '
     '(' + _REV204 + ' “goes back to the Lessons page, telling why, when the read finds the proposal no longer open”); no frame draws that toast.', 1),
], 'A second way to this page is built and tested; the frame’s own toast (the service’s sentence for stale) is unchanged. ' + _RE204)

# ================================================================ 6. kc9: native discovery of an approved local skill is built for Claude Code
_NAT_OLD1 = '); native discovery of a local skill is not built, so no other path is claimed.'
_NAT_OLD2 = '); native discovery of a local skill is not built.'
_NAT_NEW = ('); since orbyn-engineering 4c7b03977 (24 Nov) a Claude Code run on the Default profile also discovers an approved local skill natively: the run gets a private read-only copy laid out as a .claude/skills folder, added with --add-dir '
            '(crates/orbyn-core/src/conversation/runs/turn.rs local_view; crates/orbyn-core/src/agents/driver/claude/tests.rs “a_local_skill_view_is_added_after_the_existing_add_dir_entries”; crates/orbyn-core/src/crew/tests/proposals.rs '
            '“an_approved_skill_reaches_a_native_run_through_its_read_only_copy”; crates/orbyn-core/src/tools/skills.rs “a_non_native_or_limited_route_gets_no_local_view”); the other engines still reach it only through the skills tools, and the picture’s sentence (the app’s own words) names the tools only.')
_NAT_NOTE = ('The caption said a local skill has no native discovery: it has one for Claude Code runs since 4c7b03977, service only and with no web part (nothing in the web draws it). The picture’s sentence stays as the app words it and is true, but not the whole path. ' + _RE204)
_NAT_FRAMES = [s[1] for s in _PRE204 if _NAT_OLD2 in s[3]]
assert _APPLIED204 or len(_NAT_FRAMES) == 21, len(_NAT_FRAMES)
for _i in _NAT_FRAMES:
    _n1 = [s[3].count(_NAT_OLD1) for s in _PRE204 if s[1] == _i][0]
    _n2 = [s[3].count(_NAT_OLD2) for s in _PRE204 if s[1] == _i][0]
    _subs = []
    if _n1:
        _subs.append((_NAT_OLD1, _NAT_NEW, _n1))
    if _n2:
        _subs.append((_NAT_OLD2, _NAT_NEW, _n2))
    # the two sentences share a prefix: do the longer one first, then the plain one (the plain one no longer matches inside the longer after replacement)
    _edit204(_i, _subs, _NAT_NOTE)

# ================================================================ 7. merge queue: the service forecasts queued conflicts
_edit204('mergequeue-forecast', [
    ('The forecast is Planned: the service finds a conflict when a merge is tried and has no forecast from the dependency graph yet, so this page and the router’s ordering by it are a target, not built.',
     'The forecast from the dependency graph is Planned: the router has no task graph to forecast from, so this page and the router’s ordering by it are a target, not built. '
     'Service built and tested (crates/orbyn-core/src/crew/tests/autopilot_forecast.rs “queued_candidates_that_would_conflict_are_forecast”, “clean_queued_candidates_are_not_forecast_as_conflicting” and “a_repository_with_a_merge_driver_is_not_dry_run”; the merge queue read carries it as forecast.conflict_forecast and forecast.conflicts): '
     'a different forecast, a dry-run git merge-tree of the queued candidates onto the branch, reported before the queue reaches them. The web does not draw it (the merge queue page is a preview on sample data), so it is Planned.', 1),
], 'The sentence “the service finds a conflict when a merge is tried” is narrowed: since e3b15a39e (20 Nov) the service also forecasts conflicts of queued merges by a dry run. The frame’s own forecast (from the dependency graph, with the router ordering the tasks) is still not built. ' + _RE204)

# ---------------------------------------------------------------- the coverage frames' limits are in the audit note, not repeated here
_ALL204 = set(_EDITS204)


# ---------------------------------------------------------------- apply
def _apply204():
    for i in _ALL204:
        assert _MARK204 not in SECTIONS[_idx204(i)][3], i
    changed = 0
    pics = 0
    for i, (subs, notes, pfns) in _EDITS204.items():
        k = _idx204(i)
        g, kid, t, d, s = SECTIONS[k]
        for old, new, n in subs:
            d = _sub204(d, old, new, n)
        d = d + ' ' + _MARK204 + ' ' + ' '.join(notes)
        pic = s
        for pfn in pfns:
            before = pic
            pic = pfn(pic)
            assert pic != before, ('pass204: picture unchanged', i)
        if pfns:
            assert _balance204(pic) == _balance204(s), ('pass204: html.parser balance differs', i)
            pics += 1
        SECTIONS[k] = (g, kid, t, d, pic)
        changed += 1
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS204 and len(SECTIONS) == len(_PRE204), 'pass204: ids or count changed'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE204:
        n = by[old[1]]
        if old[1] in _ALL204:
            assert n[3].count(_MARK204) == 1 and old[0] == n[0] and old[2] == n[2], ('pass204: mark, group or title', old[1])
            added = ' '.join([x[1] for x in _EDITS204[old[1]][0]] + _EDITS204[old[1]][1])
            assert '—' not in added, ('pass204: em dash in the added caption text', old[1])
            assert '<' not in added and '>' not in added, ('pass204: angle bracket in the added caption text', old[1])
        else:
            assert n == old, ('pass204: another section changed', old[1])
    # the claims this pass corrects are gone from every caption
    for s in SECTIONS:
        for stale in ('The drawn tree is Planned', 'the beta Map is the nested list of crew-map-list, at every width', 'native discovery of a local skill is not built',
                      'Not built: the tab strip, which Engineering builds', 'swim lanes with arrows between them are Planned'):
            assert stale not in s[3], ('pass204: stale sentence left', s[1], stale)
        assert 'Planned: the drawn tree is not built' not in s[4], ('pass204: stale tree pill left', s[1])
        assert 'Planned: the swim lanes with arrows are not built' not in s[4], ('pass204: stale lanes pill left', s[1])
    print('crew pass 204: %d frames edited (%d pictures); %d screens, ids stable' % (changed, pics, len(SECTIONS)))


if _APPLIED204:
    print('crew pass 204: already applied, nothing to do')
else:
    _apply204()

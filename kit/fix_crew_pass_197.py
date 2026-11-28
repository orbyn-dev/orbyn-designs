"""Crew pass 197: the Crew sidebar count is design again, and the words on a Stopped card (app origin/main f85ad3cbe, git show only, the app checkout never moved; tests read, not run).

Part A (lead ruling): the count on the Crew row of the sidebar is INTENDED design (Eng 1 builds it): it reads the one needs-you field, the same number as the Inbox, hidden at zero.
  Pass 195 removed it from the pictures and said the sidebar draws none. The app still draws none (CrewNavRow.tsx), so the count stays Planned, a caption note and not part of any Beta claim.
  crew-sidebar-row                 the dedicated sidebar frame: one line says where the count comes from.
  needs-one-source-board           count 3 drawn (the field holds the three cards); caption: Planned, outside the Beta claim.
  needs-one-source-board-narrow-panel  count 4 drawn (the field holds the held command too; the panel draws three cards); caption.
  needs-one-source-inbox           count 4 drawn (the four rows); caption.
  kc8-resumed-stopped-again        count 1 drawn (the stopped-twice row of the field); caption.
  needs-one-source-working-board   wording restored: the same 0 as the Inbox, the Review queue and the sidebar (Planned for the sidebar, hidden at zero).
  needs-one-source-review-queue, needs-one-source-cleared  captions only: the sentence "draws no count / nothing to clear" is replaced.

Part B: Eng 1 asked for the words per stop reason on the Board's Stopped card. Two new frames right after kc8-resumed-stopped-again (Planned):
  kc8-stopped-reasons                    the muted second line for repeated_failure, budget, too_many_denials, injection_suspected, lead_stopped; a Cancelled card with no reason says nothing.
  kc8-stopped-could-not-start-dismissed  a dismissed could-not-start card on the Stopped rail: "Could not start · <the service's sentence>", plain "Stopped" without one.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 197 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_197.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP197

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK197 = 'Pass 197 note.'
_SHA197 = 'f85ad3cbe'
_PRE197 = list(SECTIONS)
_IDS197 = [s[1] for s in _PRE197]
_EDIT197 = ['crew-sidebar-row', 'needs-one-source-board', 'needs-one-source-board-narrow-panel', 'needs-one-source-inbox', 'kc8-resumed-stopped-again',
            'needs-one-source-working-board', 'needs-one-source-review-queue', 'needs-one-source-cleared']
_NEW197 = ['kc8-stopped-reasons', 'kc8-stopped-could-not-start-dismissed']


class _Bal197(_HP197):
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


def _balance197(html):
    p = _Bal197()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx197(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass197: frame not found once', i, len(hits))
    return hits[0]


def _sub197(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass197: replace count', n, count, old[:110])
    return s.replace(old, new)


# ---------------------------------------------------------------- the sidebar count
_ROW197 = 'Crew<span class="cwpv">Preview</span></div>'


def _count197(n):
    """The Crew row of the sidebar with its count (the first Crew row of the picture: the sidebar's, the other is the page header)."""
    def f(s):
        old = '<use href="#i-flow"/></svg>' + _ROW197
        assert s.count(old) == 1, ('pass197: sidebar Crew row', s.count(old))
        return s.replace(old, '<use href="#i-flow"/></svg>Crew<span class="cwpv">Preview</span><span class="n">%d</span></div>' % n)
    return f


_RULE197 = ('The sidebar’s Crew count is design (lead ruling): it reads the one needs-you field, the same number as the Inbox, and is hidden at zero. '
            'It is Planned: the app draws none today (web/src/features/crew/flow/live/CrewNavRow.tsx draws the icon, “Crew” and the Preview label only), so it is no part of a Beta claim.')


def _desc_sidebar_row197(d):
    return d + ' ' + _MARK197 + ' ' + _RULE197


def _desc_board197(d):
    d = _sub197(d, 'The Crew row in the sidebar draws no count in the app (web/src/features/crew/flow/live/CrewNavRow.tsx), so none is drawn, and Needs you counts three. The counts here are sample data.',
                'The Crew row in the sidebar reads the one field, so it counts the same three as Needs you (Planned: CrewNavRow.tsx draws no count today). The counts here are sample data.')
    return d + ' ' + _MARK197 + ' The sidebar’s 3 is drawn again (pass 195 had removed it): ' + _RULE197 + ' The Beta label above rests on the cards and the column, not on that count.'


def _desc_narrow197(d):
    d = _sub197(d, 'The Crew row in the sidebar draws no count in the app (web/src/features/crew/flow/live/CrewNavRow.tsx), so none is drawn here; a count there is Planned.',
                'The Crew row in the sidebar reads the field, so it counts four here (the three cards and the held command) while the panel draws three cards; that count is Planned (CrewNavRow.tsx draws none today).')
    return d + ' ' + _MARK197 + ' The sidebar’s 4 is drawn again. ' + _RULE197 + ' The Beta label above is for the panel’s arrangement, not for that count.'


def _desc_inbox197(d):
    d = _sub197(d, 'The Crew row in the sidebar draws no count in the app, so none is drawn.',
                'The Crew row in the sidebar reads the same field, so it counts the same four as the Needs you filter (Planned: the app draws no count there today).')
    return d + ' ' + _MARK197 + ' The sidebar’s 4 is drawn again. ' + _RULE197


def _desc_kc8197(d):
    d = _sub197(d, 'the field names that row (its Inbox frame is kc8-resumed-inbox), not a board card; the Crew row in the sidebar draws no count (CrewNavRow.tsx), so none is drawn.',
                'the field names that row (its Inbox frame is kc8-resumed-inbox), not a board card; the sidebar’s Crew count reads the same field, so it is 1 here, the Inbox’s 1 (Planned: CrewNavRow.tsx draws no count today).')
    return d + ' ' + _MARK197 + ' The sidebar’s 1 is drawn again. ' + _RULE197 + ' The words for the other stop reasons are in kc8-stopped-reasons.'


def _desc_working197(d):
    d = _sub197(d, 'That sentence is the app’s wording. The Crew row in the sidebar draws no count (web/src/features/crew/flow/live/CrewNavRow.tsx), the Inbox builds its rows from separate routes, and the web does not read the Review queue’s count of the field, so no test follows the zero across those surfaces. What the field gives is 0 here,',
                'That sentence is the app’s wording, and the zero is the same on the Inbox, the Review queue and the sidebar: they all read the one field. Only the board’s own sentence is tested; the Inbox builds its rows from separate routes today, the web does not read the Review queue’s count, '
                'and the sidebar’s Crew count is Planned (CrewNavRow.tsx draws none today; at zero it is hidden, so nothing is drawn in the picture), so no test follows the zero across those surfaces. What the field gives is 0 here,')
    return d + ' ' + _MARK197 + ' The wording that the sidebar says the same is restored (pass 195 had dropped it). ' + _RULE197 + ' The Beta label is for the board’s sentence and cards, not for the sidebar.'


def _desc_rq197(d):
    d = _sub197(d, 'The sidebar’s Crew row draws no count in the app, so the count the earlier line named is gone.',
                'The sidebar’s Crew count is not this line: it reads the one field, the same number as the Inbox (Planned; CrewNavRow.tsx draws none today).')
    return d + ' ' + _MARK197


def _desc_cleared197(d):
    d = _sub197(d, 'The Crew row in the sidebar draws no count (CrewNavRow.tsx), so there is nothing there to clear.',
                'The sidebar’s Crew count (Planned; CrewNavRow.tsx draws none today) drops with the item and is hidden at zero.')
    return d + ' ' + _MARK197


# ---------------------------------------------------------------- Part B: the Stopped card's words
_BASE197 = 'kc8-resumed-stopped-again'
_COL197 = '<div class="cwcol" style="flex:0 0 220px;background:var(--raise);border-radius:12px;padding:10px;gap:8px">'
_E197 = '<b style="font-weight:500;color:var(--t1)">%s</b><span class="mdl">%s</span>'


def _card197(kind, ago, title, eng, mdl, line):
    """A stopped card (the same markup as the one in kc8-resumed-stopped-again). line = html of the muted line, or '' for none."""
    return ('<div class="cwcard cdim"><div class="k" style="flex-wrap:wrap"><b>%s</b><span>%s</span></div><div class="t">%s</div><div class="e">%s</div>%s</div>'
            % (kind, ago, title, _E197 % (eng, mdl), line))


def _ln197(label, sentence=''):
    tail = (' · ' + sentence) if sentence else ''
    return '<div class="ln" style="display:block;line-height:1.4"><b style="font-weight:500;color:var(--t2)">%s</b>%s</div>' % (label, tail)


def _stopped_pic197(base, cards, count, width, height):
    """kc8's picture with its Stopped column replaced: no sidebar count (nothing waits), the Needs you rail reads 0."""
    assert base.count(_COL197) == 1
    a = base.index(_COL197)
    end = '</div></div></div></div></main>'
    assert base.endswith('</div></div></div>') and end in base[a:] and base[a:].count('</main>') == 1
    b = base.index('</main>', a)
    col = ('<div class="cwcol" style="flex:0 0 %dpx;background:var(--raise);border-radius:12px;padding:10px;gap:8px"><div class="cwch"><b>Stopped · Cancelled</b><span class="n">%d</span></div>%s</div>'
           % (width, count, ''.join(cards)))
    out = base[:a] + col + '</div></div>' + base[b:]
    out = _sub197(out, '<div class="app uni has-side">', '<div class="app uni has-side" style="height:%dpx">' % height)
    return out


_REASONS197 = [
    ('repeated_failure', 'implement', 'Use next in the auth redirect', 'claude', 'Sonnet 5.5 · Medium', 'The same check kept failing, so the worker stopped.'),
    ('budget', 'test', 'Add tests for the redirect, including //evil.com', 'codex', 'GPT-5.5 · Medium', 'The task used up its budget, so the worker stopped.'),
    ('too_many_denials', 'implement', 'Rotate the signing key', 'claude', 'Opus 5.5 · High', 'Too many of the worker’s actions were turned down, so it stopped.'),
    ('injection_suspected', 'research', 'Read the vendor’s migration notes', 'opencode', 'DeepSeek V4 · Medium', 'The worker stopped because something it read looked like instructions it should not follow.'),
    ('lead_stopped', 'docs', 'Update the login docs for the new redirect rule', 'claude', 'Sonnet 5.5 · Low', 'The lead stopped this task.'),
]

_DESC_REASONS197 = (
    'Planned: the words for each reason a task stops. The service already stops a task with one of these reasons (crates/orbyn-core/src/crew/settle.rs writes repeated_failure, budget, too_many_denials, injection_suspected and lead_stopped; '
    'crew/flow/board.rs puts every stopped task in the Stopped · Cancelled column), but the web draws no stop sentence on a stopped card (BoardView.tsx reads no stop reason and no stop detail), so the card shows none of the five lines below today. '
    'Eng 1 asked for the words; the wording here is the Designer’s proposal sent to Eng 1, and it stays Planned until the web draws it and a test names it. '
    'Each card carries one muted second line, “Stopped · ” then the sentence, in the muted colour like any other card line: no amber (a stop is not a wait), no button, no raw code. The reason codes are not shown to the person. '
    'Rules for the line: (1) A task in the Cancelled state with no stop_reason says nothing, the sixth card (a person’s cancel has no sentence to give). (2) An unknown or missing reason says nothing and is never drawn as the raw code. '
    '(3) When the service sends its own sentence for the stop, that sentence wins over these words. (4) engine_error and worker_stopped_twice are already drawn, with their own sentences, in kc8-resumed-stopped-again. '
    'The sidebar’s Crew count is hidden here because none of these stops is a Needs you row (the Needs you rail reads 0); the counts and tasks are sample data. '
    'Source: Eng 1’s request for the words per stop reason; app read at origin/main ' + _SHA197 + ' (git show only, the app checkout never moved; tests read, not run). ' + _MARK197)

_DESC_DISMISSED197 = (
    'Planned: a dismissed could-not-start card on the Stopped rail. A task whose start was refused is a Needs you row until the person dismisses it; once dismissed it leaves the one needs-you field, so the card leaves the Needs you column and sits on the Stopped · Cancelled rail with no field kind '
    '(crates/orbyn-core/src/crew/tests/flow_board.rs a_dismissed_could_not_start_card_leaves_needs_you_with_the_field: the card is in Stopped · Cancelled, needs_you is none, could_not_start stays true, and it keeps the task’s refusal sentence). '
    'The web already draws “Could not start · ” and the refusal on a card that was refused at its start (BoardView.tsx; board.test.tsx “draws a task refused at its start as Could not start, not as one that waits for a decision”), and the card has no kind that makes it amber. '
    'The design on this rail (lead ruling): one muted line, “Could not start · ” then the service’s own sentence (the first card), and plain “Stopped” when the service sends no sentence (the second card), instead of the web’s fallback “The worker never ran.” '
    'No amber and no button on either, because the person has already dismissed it. The sidebar’s Crew count is hidden: dismissing took it out of the one field, so Needs you reads 0 and the count is hidden at zero (Planned; CrewNavRow.tsx draws none today). '
    'Only the plain “Stopped” line is new, so the frame is Planned. The counts, tasks and the refusal sentence (the one board.test.tsx uses) are sample data. App read at origin/main ' + _SHA197 + ' (git show only; tests read, not run). ' + _MARK197)


def _new_frames197(base):
    g = base[0]
    cards = [_card197(k, 'updated %s' % ago, t, e, m, _ln197('Stopped', s))
             for (code, k, t, e, m, s), ago in zip(_REASONS197, ['now', '2m ago', '5m ago', '9m ago', '14m ago'])]
    cards.append(_card197('docs', 'updated 1h ago', 'Tidy the changelog', 'claude', 'Sonnet 5.5 · Low', ''))
    f1 = (g, 'kc8-stopped-reasons', 'Taskboard: the words on a stopped card, one for each reason (Planned)', _DESC_REASONS197, _stopped_pic197(base[4], cards, len(cards), 330, 1000))
    c1 = _card197('implement', 'updated 3m ago', 'Switch the redirect to the new router', 'codex', 'GPT-5.5 · Medium', _ln197('Could not start', 'Crew workers on Codex are not available yet.'))
    c2 = _card197('docs', 'updated 12m ago', 'Update the login docs', 'Not routed yet.', '', _ln197('Stopped'))
    f2 = (g, 'kc8-stopped-could-not-start-dismissed', 'Taskboard: a dismissed could-not-start card on the Stopped rail (Planned)', _DESC_DISMISSED197, _stopped_pic197(base[4], [c1, c2], 2, 330, 700))
    return f1, f2


def _apply197():
    for i in _EDIT197:
        assert _MARK197 not in SECTIONS[_idx197(i)][3]
    base = SECTIONS[_idx197(_BASE197)]
    f1, f2 = _new_frames197(base)
    plan = {
        'crew-sidebar-row': (_desc_sidebar_row197, None),
        'needs-one-source-board': (_desc_board197, _count197(3)),
        'needs-one-source-board-narrow-panel': (_desc_narrow197, _count197(4)),
        'needs-one-source-inbox': (_desc_inbox197, _count197(4)),
        _BASE197: (_desc_kc8197, _count197(1)),
        'needs-one-source-working-board': (_desc_working197, None),
        'needs-one-source-review-queue': (_desc_rq197, None),
        'needs-one-source-cleared': (_desc_cleared197, None),
    }
    for i, (dfn, pfn) in plan.items():
        k = _idx197(i)
        g, kid, t, d, s = SECTIONS[k]
        pic = pfn(s) if pfn else s
        if pfn:
            assert pic != s, ('pass197: picture unchanged', i)
            assert _balance197(pic) == _balance197(s), ('pass197: html.parser balance differs', i)
        SECTIONS[k] = (g, kid, t, dfn(d), pic)
    for f in (f1, f2):
        assert f[1] not in _IDS197
        assert _balance197(f[4]) == _balance197(base[4]), ('pass197: new frame balance', f[1])
    at = _idx197(_BASE197) + 1
    SECTIONS[at:at] = [f1, f2]
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS197[:at] + _NEW197 + _IDS197[at:] and len(SECTIONS) == len(_PRE197) + 2
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE197:
        n = by[old[1]]
        if old[1] in _EDIT197:
            assert n[3].count(_MARK197) == 1 and old[0] == n[0] and old[2] == n[2], ('pass197: mark, group or title', old[1])
        else:
            assert n == old, ('pass197: another section changed', old[1])
    for i in _NEW197:
        assert by[i][3].count(_MARK197) == 1
    print('crew pass 197: %d frames edited, %d added; %d screens, ids stable' % (len(_EDIT197), len(_NEW197), len(SECTIONS)))


if any(_MARK197 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 197: already applied, nothing to do')
else:
    _apply197()

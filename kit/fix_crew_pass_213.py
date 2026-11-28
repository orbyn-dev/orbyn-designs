"""Crew pass 213: re-judge the frames Eng 1 shipped after pass 209 (orbyn-engineering #1922 and #1923), and confirm #1913, #1914, #1915 did not move.

App read at origin/main a2e0b21df (git show only, the app checkout never moved; tests read, not run). Evidence per frame: audit/pass-213-crew-rejudge-2.md.

What this pass changes (existing ids stay; one frame is added):
  dash-empty                    the app draws the Right now row ABOVE "No merges yet" (Dashboard.tsx ProjectView: model.merges === 0 returns RightNow then Empty;
                                #1923, 869654c66; rightNow.test.tsx "still draws Right now for a repository with no merges, beside No merges yet"). Picture redrawn:
                                the zero row (as the app's own Preview frame sends it) above the empty state, and the Planned mark the app draws beside "Open the Review queue".
  dash-default, dash-filters, dash-low-sample, dash-narrow-window
                                the same row, which the app draws above the tiles of every non-compact page that has a live block (mock/crewDashboard.ts sends one).
                                Pictures redrawn (row added; stage heights grown by the row).
  needsyou-reading (NEW, Beta)  the Inbox while a source is still reading: "Reading what needs you" and the skeleton, never "Nothing needs you" (#1923).
  needsyou-empty                caption: "Nothing needs you" now waits for every source (#1923).
  crew-sidebar-row, kc8-resumed-stopped-again, needs-one-source-board, -board-narrow-panel, -inbox, -working-board
                                caption: the sidebar count and the Inbox share ONE read since #1922 (the pass 209 sentence said "the Inbox's own read").
  needsyou-inbox                caption note: same, one read.
  needs-one-source-dashboard    caption: the idle flag is carried by the dashboard model since cf5c5fe03 (it said no web module reads it); the tile stays its own read.
  needs-one-source-cleared      caption note: the Inbox and sidebar half of one answer now has a test (sharedCount.test.tsx); stays Planned.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 213 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_213.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP213

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK213 = 'Pass 213 note.'
_PRE213 = list(SECTIONS)
_IDS213 = [s[1] for s in _PRE213]


class _Bal213(_HP213):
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


def _balance213(html):
    p = _Bal213()
    p.feed(html)
    return p.bad, len(p.stack)


_APP213 = 'origin/main a2e0b21df'
_READ213 = 'Re-read at ' + _APP213 + ' (git show only, the app checkout never moved; tests read, not run).'
_BY = {s[1]: s for s in SECTIONS}

# ---------------------------------------------------------------- the Right now row
_DASH213 = _BY['needs-one-source-dashboard'][4]
_RN_START = _DASH213.index('<h5 class="t10h5">Right now')
_RN_END = _DASH213.index('<div class="t10g"><div class="t10c"><span class="t10l">Autonomy</span>')
_ROW_FULL213 = _DASH213[_RN_START:_RN_END]
assert _ROW_FULL213.count('Needs you') == 1 and _ROW_FULL213.count('Working') == 1 and _balance213(_ROW_FULL213) == (0, 0), 'pass213: row extract'
_HEAD213 = _ROW_FULL213[:_ROW_FULL213.index('<div class="t10g"')]
_ROW_ZERO213 = (_HEAD213 + '<div class="t10g" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
                '<div class="t10c"><span class="t10l">Needs you</span><span class="t10b">0</span><span class="t10s">waiting for you now</span><span class="t10f">Nothing waits for you.</span></div>'
                '<div class="t10c"><span class="t10l">Working</span><span class="t10b">0</span><span class="t10s">no worker owns live work</span><span class="t10f">Nothing is running.</span></div></div>')
assert _balance213(_ROW_ZERO213) == (0, 0), 'pass213: zero row'

_PLANNED_QUEUE213 = ('<span class="cwpv" style="height:16px" title="Planned: the Review queue is not in the beta, so there is no button to open it">Planned</span>')
_AUTONOMY4 = '<div class="t10g"><div class="t10c"><span class="t10l">Autonomy</span>'

# ---------------------------------------------------------------- sentences
_SHARED_OLD213 = "from the Inbox's own read, and draws nothing at zero or while the read is not known (orbyn-engineering #1914;"
_SHARED_NEW213 = ("from the one Needs you read it shares with the Inbox (orbyn-engineering #1922, c5fdb03ea: Shell.tsx mounts NeedsYouShared once and CrewNavRow and the Inbox both take "
                  "their state from it; web/src/features/crew/needsyou/sharedCount.test.tsx “show one number from one read, and both change at once when a row is dismissed”), "
                  "and draws nothing at zero or while the read is not known (orbyn-engineering #1914;")

_SHARED_FACT213 = ('Since orbyn-engineering #1922 (c5fdb03ea) the Inbox and the sidebar’s Crew count are one read: Shell.tsx mounts NeedsYouShared once (needsyou/NeedsYouShared.tsx), '
                   'CrewNavRow.tsx and NeedsYouInbox.tsx both take their state from it, and the number and the list can no longer differ or cost two reads. '
                   'web/src/features/crew/needsyou/sharedCount.test.tsx “show one number from one read, and both change at once when a row is dismissed” asserts that the count equals the list, '
                   'that the pair sends no more reads than the Inbox alone, and that dismissing a row drops the count and shows “Nothing needs you” together. '
                   'Where Crew Preview is off nothing is mounted, and the Preview route reads for itself.')

_FIRST213 = ('Since orbyn-engineering #1923 (869654c66) the Inbox says “Nothing needs you” only after every source has answered: useNeedsYou.ts holds the loading state while any source is still reading '
             'and nothing is listed yet (web/src/features/crew/needsyou/firstLoad.test.tsx “never says Nothing needs you while the shared read is still on its way, then lists what it holds”). '
             'While it waits the Inbox draws “Reading what needs you” (inbox.test.tsx “announces the wait while the sources are read”), and the skeleton only after 400 ms (product/ui/states.test.tsx).')

# stage growth in px for the row drawn in full (two waits, two workers) and in its zero state; measured in headless Chrome, see the audit note
_HF213 = 213  # full row: 197 px of row plus the 12 px page gap, plus the 4 px of air the frame had
_HZ213 = 152  # dash-empty: zero row, and the empty card moves up 16 px
_HLOW213 = 161  # dash-low-sample: zero row plus the page gap
_HNARROW213 = 204  # dash-narrow-window
_EDITS213 = {}

# 1. the dashboard: Right now above No merges yet (#1923)
_RN_NOTE213 = ('The app draws the Right now row above the page body of every non-compact dashboard that has a live block, and since #1923 (869654c66) also above “No merges yet”: '
               'Dashboard.tsx ProjectView returns the row and then the empty state when a repository has no merges (the row ignores the window). '
               'Order is by the JSX only: web/src/features/crew/dashboard/rightNow.test.tsx “still draws Right now for a repository with no merges, beside No merges yet” asserts that both are on the page, '
               'the one wait it sends and that the four history tiles are absent, and no test asserts which comes first. The 320 px panel draws no row (compact).')

_EDITS213['dash-empty'] = dict(
    title=False,
    d=[],
    s=[('<div class="cwstate" style="margin:48px auto 0;align-items:center;text-align:center">',
        _ROW_ZERO213 + '<div class="cwstate" style="margin:32px auto 0;align-items:center;text-align:center">', 1),
       ('<span class="ghost" style="height:28px">Open the Review queue</span>',
        '<span style="display:flex;align-items:center;justify-content:center;gap:6px">' + _PLANNED_QUEUE213 + '<span class="ghost" style="height:28px">Open the Review queue</span></span>', 1)],
    note=(_RN_NOTE213 + ' The picture is redrawn: the row, with the zeroes the app’s own Preview frame sends for this repository (“Nothing waits for you.”, “Nothing is running.”), sits above “No merges yet”. '
          'The button is drawn with the Planned mark the app puts beside it (parts.tsx WHY.queue: the Review queue is not in the beta, so there is no button to open it); it is disabled in the app.'),
    h=_HZ213,
)
_ROWNOTE213 = ('The app draws a “Right now” row above the tiles (Dashboard.tsx ProjectView; drawn in needs-one-source-dashboard). This picture had no row; it is added, '
               'with the sample the app’s Preview frame sends for this repository (web/mock/crewDashboard.ts).')
_EDITS213['dash-default'] = dict(
    title=False, d=[],
    s=[(_AUTONOMY4, _ROW_FULL213 + _AUTONOMY4, 1)],
    note=_ROWNOTE213 + ' Stage taller by the row.', h=_HF213)
_EDITS213['dash-filters'] = dict(
    title=False, d=[],
    s=[(_AUTONOMY4, _ROW_FULL213 + _AUTONOMY4, 1)],
    note=_ROWNOTE213 + ' Stage taller by the row.', h=_HF213)
_EDITS213['dash-low-sample'] = dict(
    title=False, d=[],
    s=[(_AUTONOMY4, _ROW_ZERO213 + _AUTONOMY4, 1)],
    note=('The app draws the row under the “few merges” note and above the tiles (ProjectView), here with its zero state, which is what the Preview frame sends for this repository '
          '(rightNow.test.tsx “draws zeroes with no rows and its own lines when nothing waits and no worker works”). The row is added to the picture. Stage taller by the row.'),
    h=_HLOW213)
_EDITS213['dash-narrow-window'] = dict(
    title=False, d=[],
    s=[('<div class="t10g t10two"><div class="t10c"><span class="t10l">Autonomy</span>', _ROW_FULL213 + '<div class="t10g t10two"><div class="t10c"><span class="t10l">Autonomy</span>', 1)],
    note=('At 640 px the app is not compact, so it draws the Right now row above the tiles (compact is the side panel only). The row is added to the picture. Stage taller by the row.'),
    h=_HNARROW213)

# 2. the Inbox on its first read (#1923): a new frame, and the empty frame's caption
_EDITS213['needsyou-empty'] = dict(
    title=False,
    d=[('When nothing needs the person, the inbox says so and says so.',
        'When nothing needs the person, the inbox says so and says so, once every source it reads has answered (needsyou-reading draws the wait before that).')],
    s=[],
    note=(_FIRST213 + ' The picture is unchanged: it is the state after every read has answered. ' + _SHARED_FACT213), h=0)
_EDITS213['needsyou-inbox'] = dict(title=False, d=[], s=[], note=_SHARED_FACT213 + ' The picture is unchanged.', h=0)

# 3. the shared read (#1922) in the frames that said "the Inbox's own read"
for _k_ in ('crew-sidebar-row', 'kc8-resumed-stopped-again', 'needs-one-source-board', 'needs-one-source-board-narrow-panel', 'needs-one-source-inbox', 'needs-one-source-working-board'):
    _EDITS213[_k_] = dict(
        title=False,
        d=[(_SHARED_OLD213, _SHARED_NEW213)],
        s=[],
        note=('Only the sentence about where the sidebar count comes from changes: since #1922 it is one read shared with the Inbox, not the Inbox’s own read. The picture is unchanged.'),
        h=0)
_EDITS213['needs-one-source-inbox']['note'] += ' The notification comment this caption calls stale was corrected in the same change (notify/text.ts now says the Inbox draws a Merges row for merge_gate_waiting).'
_EDITS213['needs-one-source-board']['note'] += ' The Board’s column still reads the board route and the dashboard tile its own route: only the Inbox and the sidebar share a read.'

# 4. the dashboard tile and the idle flag
_EDITS213['needs-one-source-dashboard'] = dict(
    title=False,
    d=[('which no web module reads (needs-one-source-idle)',
        'which the dashboard model now carries (web/src/features/crew/dashboard/model.ts DashLive.idle, orbyn-engineering cf5c5fe03, whose comment says “Carried, not drawn: the page has no Idle tile”) and no screen draws (needs-one-source-idle)')],
    s=[],
    note=(_RN_NOTE213 + ' The tile is still its own read (the dashboard route), not the Inbox’s shared one, which is why its line says the Inbox may list more. '
          'The picture is unchanged: it already draws the row above the tiles.'),
    h=0)
_EDITS213['needs-one-source-cleared'] = dict(
    title=False, d=[], s=[],
    note=('Stays Planned. One half now has a test: the Inbox and the sidebar are one read, and sharedCount.test.tsx dismisses a row and sees both drop at once. '
          'Still not covered: one answer followed to the Board, the dashboard and the Review queue, which each read their own route, and the service-side dismiss (the Inbox keeps its dismissals in this browser). The picture is unchanged.'),
    h=0)

# ---------------------------------------------------------------- the new frame
_NEW_ID213 = 'needsyou-reading'
_EMPTY_SEC213 = _BY['needsyou-empty']
_EMPTY_CARD213 = '<div class="cwstate"><b>Nothing needs you</b><p>When something needs you, it appears here.</p><span class="ghost" style="height:28px">Open the Flow view</span></div>'
_SKEL213 = ('<div role="status" aria-label="Reading what needs you" style="display:flex;flex-direction:column;gap:8px;padding:4px 0">'
            + ''.join('<div aria-hidden="true" style="height:14px;border-radius:6px;background:var(--raise);width:%s"></div>' % w for w in ('62%', '88%', '62%', '62%')) + '</div>')
assert _EMPTY_SEC213[4].count(_EMPTY_CARD213) == 1, 'pass213: empty card'
_NEW_PIC213 = _EMPTY_SEC213[4].replace(_EMPTY_CARD213, _SKEL213)
assert _balance213(_NEW_PIC213) == (0, 0), 'pass213: new picture balance'
_NEW213 = (_EMPTY_SEC213[0], _NEW_ID213, 'Needs you: still reading',
           'Beta: built in the web and tested (orbyn-engineering #1923, 869654c66; pass 213). While any source the inbox reads has not answered, the inbox does not say “Nothing needs you”: '
           'it announces “Reading what needs you” to a screen reader (the app draws that line for assistive technology only, so the picture, which cannot show it, carries it as the status label) and, if the wait outlasts 400 ms, draws four quiet bars where the rows will be. The header, the tabs and the sidebar stay; the sidebar’s Crew count draws nothing until the read is known. '
           + _FIRST213 + ' The same read feeds the sidebar count (#1922), so the count and the list appear together. '
           'Sample data. ' + _MARK213 + ' New frame. ' + _READ213,
           _NEW_PIC213)
assert '<' not in _NEW213[3] and '>' not in _NEW213[3] and '—' not in _NEW213[3], 'pass213: new caption'


# ---------------------------------------------------------------- apply
def _apply213():
    assert len(_IDS213) == len(set(_IDS213)), 'pass213: duplicate ids before'
    for fid in _EDITS213:
        assert _IDS213.count(fid) == 1, ('pass213: frame not found once', fid)
    assert _NEW_ID213 not in _IDS213, 'pass213: new id exists'
    changed = 0
    pics = 0
    for k, (g, kid, t, d, s) in enumerate(list(SECTIONS)):
        e = _EDITS213.get(kid)
        if e is None:
            continue
        for old, new in e['d']:
            assert d.count(old) == 1, ('pass213: caption sentence count', kid, d.count(old), old[:70])
            d = d.replace(old, new)
        s0 = s
        for old, new, n in e['s']:
            assert s.count(old) == n, ('pass213: picture piece count', kid, s.count(old), n, old[:70])
            s = s.replace(old, new)
        if e['h']:
            _px = e['h']
            hs = _re.findall(r'class="app[^"]*" style="([^"]*)"', s)
            assert len(hs) >= 1, ('pass213: no app style', kid)
            m = _re.search(r'(class="app[^"]*" style="[^"]*?)height:(\d+)px', s)
            assert m, ('pass213: no stage height', kid)
            s = s[:m.start()] + m.group(1) + 'height:%dpx' % (int(m.group(2)) + _px) + s[m.end():]
        if s != s0:
            pics += 1
            assert _balance213(s) == (0, 0), ('pass213: html.parser balance', kid, _balance213(s))
        d = d + ' ' + _MARK213 + ' ' + e['note'] + ' ' + _READ213
        assert '<' not in d and '>' not in d and '—' not in d, ('pass213: caption text', kid)
        assert d.count(_MARK213) == 1, ('pass213: mark', kid)
        SECTIONS[k] = (g, kid, t, d, s)
        changed += 1
    assert changed == len(_EDITS213), ('pass213: edit count', changed, len(_EDITS213))
    at = _IDS213.index('needsyou-empty') + 1
    SECTIONS.insert(at, _NEW213)
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS213[:at] + [_NEW_ID213] + _IDS213[at:] and len(SECTIONS) == len(_PRE213) + 1, 'pass213: ids or order'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE213:
        if old[1] not in _EDITS213:
            assert by[old[1]] == old, ('pass213: another section changed', old[1])
    print('crew pass 213: %d frames re-judged (%d pictures redrawn), 1 frame added; %d screens, existing ids stable' % (changed, pics, len(SECTIONS)))


if any(_MARK213 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 213: already applied, nothing to do')
else:
    _apply213()

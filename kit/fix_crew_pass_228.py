"""Crew pass 228: three needs-you frames re-judged against #1988 and #1931.

The Inbox question row and the Questions chip are built (orbyn-engineering #1988, merge
7bc0331ec3f28ad57a1ed6a8c02b4b623efb3623): web/src/features/crew/needsyou/assemble.ts questionItems
draws “Asked you a question”, “Task” and the task id, the service’s question line as plain text, and
Open thread only where the task has a lead thread; there is no Answer, no Dismiss and no chip. The
merge_waiting row is still not drawn, so needs-one-source-inbox stays Planned for that row. The
sidebar’s Crew count is built (CrewNavRow.tsx, sharedCount.test.tsx, #1914 #1922). The Review tab
reads waiting_elsewhere (#1931, ReviewTab.test.tsx) and is already Beta.

What this pass changes (no frame is added or removed; ids stay):
  needs-one-source-inbox
      Picture: row 1 is the row the app draws. Title “Asked you a question”, the from-line
      “Task task-7f3a”, the question line as the body, Open thread, and no Planned pill on the row or
      its action. The engine/model/waiting line and both Planned marks are gone; the row keeps its
      position and number 1. The “Questions 1” filter chip is unchanged. Caption: the first sentence
      says Beta for row 1, the Questions chip, row 4 and the Merges chip; Planned for row 3; the
      sidebar count is built. The old shared-read sentence loses its “only” and names the question
      kind, and the parenthetical that lists the kinds sharedWaiting takes names questions too. The
      Row 1 paragraph is replaced with what #1988 draws, the sidebar sentence says only merge_waiting
      is not listed, and the pass note is appended.
  needs-one-source-cleared
      Picture: the Inbox, Review queue and Sidebar cells say what is built; the Sidebar Before and
      After cells read count 3 and count 2; the banner’s Planned pill is retitled to the one reason
      the whole picture is still Planned. No Planned pill is in those table cells, so none is removed.
      Caption: the Inbox question row, the Review tab line and the sidebar count are corrected, the
      whole-picture Planned reason is kept, and the pass note is appended. Stays Planned: no test
      follows one answer across the surfaces.
  needs-one-source-review-queue
      Caption only: the one sentence in the pass note. Beta stays; the picture is byte-identical.

Executed by crew.py (exec in its namespace, LAST, after pass 226). Idempotent: a second exec finds
the mark “Pass 228 note.” on the three captions and changes nothing.
Alone: python3 kit/fix_crew_pass_228.py
"""
import os as _os
from html.parser import HTMLParser as _HP228

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK228 = 'Pass 228 note.'
_PRE228 = list(SECTIONS)
_IDS228 = [s[1] for s in _PRE228]
_EDIT228 = ('needs-one-source-inbox', 'needs-one-source-cleared', 'needs-one-source-review-queue')


class _Bal228(_HP228):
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


def _balance228(html):
    p = _Bal228()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx228(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass228: frame not found once', i, len(hits))
    return hits[0]


def _rep228(text, old, new, label):
    """Replace one exact occurrence and prove the replacement is the only change."""
    assert old and text.count(old) == 1, ('pass228: text before', label, text.count(old))
    out = text.replace(old, new, 1)
    assert out != text and out.count(new) >= 1, ('pass228: text after', label)
    assert out.replace(new, old, 1) == text, ('pass228: text inverse', label)
    return out


# ---------------------------------------------------------------- needs-one-source-inbox
_INBOX_OPEN_OLD228 = (
    'Planned for the question row, the merge-that-waits row and the sidebar count; Beta for row 4 '
    '(a merge held at the gate) and the Merges chip, which the web draws and mergeGate.test.tsx covers.'
)
_INBOX_OPEN_NEW228 = (
    'Beta for the question row (row 1), the Questions chip, row 4 (a merge held at the gate) and the '
    'Merges chip, which the web draws and mergeGate.test.tsx covers; Planned for row 3 (a merge that '
    'waits); the sidebar count is built (CrewNavRow.tsx) and is not Planned.'
)

_ROW1_OLD228 = (
    '<div class="nyi"><span class="rk">1</span><div class="tt"><b>Which target wins when both next and returnTo are set?</b>'
    '<div class="m"><span>opencode · DeepSeek V4 · research · waiting 1 min</span>'
    '<span class="cwpv" title="Planned: the Inbox draws no question row; the field carries it" style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>'
    '<div class="cost">Asked you a question</div></div><div class="ac"><span class="btn">Open thread</span>'
    '<span class="cwpv" title="Planned: the question item carries no thread id yet (core, Eng 2)">Planned</span></div></div>'
)
_ROW1_NEW228 = (
    '<div class="nyi"><span class="rk">1</span><div class="tt"><b>Asked you a question</b>'
    '<div class="m"><span>Task task-7f3a</span></div>'
    '<div class="cost">Which target wins when both next and returnTo are set?</div></div>'
    '<div class="ac"><span class="btn">Open thread</span></div></div>'
)

_QUESTION228 = 'Which target wins when both next and returnTo are set?'
assert '<' not in _QUESTION228 and '>' not in _QUESTION228, 'pass228: question text'
assert 'Asked you a question' in _ROW1_NEW228 and 'Task task-7f3a' in _ROW1_NEW228 and _QUESTION228 in _ROW1_NEW228, 'pass228: row text'
assert 'opencode' not in _ROW1_NEW228 and 'waiting 1 min' not in _ROW1_NEW228, 'pass228: no engine or waiting line'
assert 'Open thread' in _ROW1_NEW228 and 'Answer' not in _ROW1_NEW228 and 'Dismiss' not in _ROW1_NEW228, 'pass228: open thread only'
assert 'cwpv' not in _ROW1_NEW228 and 'Planned' not in _ROW1_NEW228, 'pass228: row has no Planned mark'

_SHARED_OLD228 = (
    'Today its shared read of the field serves the watch, could-not-stop, stopped-twice and '
    'merge-held-at-the-gate kinds only'
)
_SHARED_NEW228 = (
    'Today its shared read of the field serves the watch, could-not-stop, stopped-twice, '
    'merge-held-at-the-gate and question kinds'
)
_SHARED_ROWS_OLD228 = (
    'and the rows for those are drawn in watch-needsyou, kc2-close-lead-could-not-stop-board and '
    'kc8-resumed-inbox.'
)
_SHARED_ROWS_NEW228 = (
    'and the rows for the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds are drawn '
    'in watch-needsyou, kc2-close-lead-could-not-stop-board and kc8-resumed-inbox; the question rows are '
    'drawn in this frame and needsyou-inbox-question.'
)
_TAKES_OLD228 = '(it takes the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds)'
_TAKES_NEW228 = '(it takes the question, watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds)'

_ROW1_CAPTION_OLD228 = (
    'Row 1, a question (task_needs_person): the service carries it (crates/orbyn-core/src/crew/needs_you.rs, '
    'the question at most 600 characters); the Inbox draws no question row (LIVE_KINDS in needsyou/model.ts '
    'leaves questions out), so the row and the Questions chip are Planned. Its action is Open thread, the '
    'app’s own word for it: it goes to the thread where the worker asked.'
)
_ROW1_CAPTION_NEW228 = (
    'Row 1, a question (task_needs_person), is Beta since orbyn-engineering #1988: the Inbox draws one row '
    'per task with the service\'s own question line as plain text, “Asked you a question” and “Task” with the '
    'task id, and Open thread (it opens the lead thread the question was asked in and writes nothing) only '
    'where the task has a lead thread; no Answer, no Dismiss and no chips (assemble.ts questionItems; '
    'questions.test.tsx “draws both questions with the service\'s reason, the task and Open thread only where '
    'there is a thread”, “Open thread opens the lead thread the question was asked in and writes nothing”). '
    'The needsyou-inbox-question frame draws it on its own.'
)

_SIDEBAR_SENTENCE_OLD228 = (
    'the question and merge_waiting rows are Planned, so until the Inbox lists them the app’s number does not include them'
)
_SIDEBAR_SENTENCE_NEW228 = (
    'only the merge_waiting row is not listed, so the app’s number does not include a merge that waits; '
    'the question rows are counted'
)

_NOTE_INBOX228 = (
    ' Pass 228 note. The question row and the Questions chip are Beta since #1988 (7bc0331ec); the '
    'merge_waiting row stays Planned. App read at origin/main 7bc0331ec (git show only; tests read, not run).'
)


# ---------------------------------------------------------------- needs-one-source-cleared
_CLEARED_OPEN_OLD228 = 'Planned for the whole picture; two surfaces are built and one is not.'
_CLEARED_OPEN_NEW228 = (
    'Planned for the whole picture; the Inbox question row, the Review tab line and the sidebar count are '
    'built, but no test follows one answer across the surfaces.'
)

_NOT_BUILT_OLD228 = (
    'Not built: the Inbox draws no question row and no row for a merge whose review waits (merge_waiting), '
    'because its shared read serves the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds '
    'only (web/src/features/crew/needsyou/api.ts sharedWaiting; a merge held at the gate has a built Merges '
    'row, mergeGate.test.tsx, but none is in this sample), and the Review queue’s “more wait for you in the '
    'Inbox” line is not read by the web (needs-one-source-review-queue).'
)
_NOT_BUILT_NEW228 = (
    'Not built: the Inbox draws no row for a merge whose review waits (merge_waiting). The Inbox’s shared '
    'read now serves the question kind as well as the watch, could-not-stop, stopped-twice and '
    'merge-held-at-the-gate kinds (web/src/features/crew/needsyou/model.ts LIVE_KINDS; api.ts sharedWaiting; '
    'questions.test.tsx), so the question row and the Questions chip are drawn (needs-one-source-inbox). '
    'A merge held at the gate has a built Merges row (mergeGate.test.tsx; none is in this sample). The Review '
    'queue’s “more wait for you in the Inbox” line is read by the Review tab from waiting_elsewhere '
    '(ReviewTab.test.tsx, #1931; needs-one-source-review-queue).'
)

_INBOX_CELL_OLD228 = (
    'Planned for the question and the merge that waits: the shared read serves watch, could-not-stop, '
    'stopped-twice and merge-held-at-the-gate only (a merge held at the gate has a built Merges row, '
    'mergeGate.test.tsx; none is in this sample). The command row is the Inbox’s own Approvals row, not the field’s'
)
_INBOX_CELL_NEW228 = (
    'Built for the question: the Inbox lists a question row and the Questions chip counts it '
    '(questions.test.tsx). Planned for the merge that waits (no row). The command row is the Inbox’s own '
    'Approvals row, not the field’s. No test follows one answer from one state to the other.'
)

_REVIEW_CELL_OLD228 = (
    'Planned: the service counts the waits that have an Inbox row besides this queue’s own lists '
    '(waiting_elsewhere); a held command and a merge held at the gate are counted since #1908 (needs_you.rs: '
    'the review queue counts a held command and a merge-gate wait as elsewhere). The web does not read it'
)
_REVIEW_CELL_NEW228 = (
    'Built: the Review tab says “N more wait for you in the Inbox” from waiting_elsewhere, with a link '
    '(ReviewTab.test.tsx, #1931). The service counts a held command and a merge held at the gate since #1908. '
    'No test follows one answer.'
)

_SIDEBAR_ROW_OLD228 = (
    '<div><b>Sidebar</b></div><div>The Crew row, no count</div><div>The Crew row, no count</div>'
    '<div>Nothing to clear: the app’s Crew row draws no count. A count there is Planned</div>'
)
_SIDEBAR_ROW_NEW228 = (
    '<div><b>Sidebar</b></div><div>The Crew row, count 3</div><div>The Crew row, count 2</div>'
    '<div>Built: the Crew row draws the Inbox’s own number from the one shared read, muted, hidden at zero '
    '(CrewNavRow.tsx; sharedCount.test.tsx “show one number from one read, and both change at once when a row '
    'is dismissed”). It does not include a merge that waits, which the Inbox does not list.</div>'
)

_BANNER_PILL_OLD228 = (
    'Planned: the Inbox does not read the field for a question, and the Review queue’s line is not read by the web'
)
_BANNER_PILL_NEW228 = (
    'Planned: no test follows one answer across the Board, the Map, the dashboard, the Inbox and the Review queue'
)

_LABEL_OLD228 = (
    'Label unchanged (Planned): no test follows one answer across the surfaces, the Inbox draws no question '
    'or merge-that-waits row, the web does not read the Review queue count and the sidebar count is not drawn.'
)
_LABEL_NEW228 = (
    'Label unchanged (Planned): no test follows one answer across the surfaces, the Inbox draws no '
    'merge-that-waits row, the Review tab reads the Review queue count from waiting_elsewhere '
    '(ReviewTab.test.tsx, #1931) and the sidebar count is drawn (CrewNavRow.tsx).'
)

_NOTE_CLEARED228 = (
    ' Pass 228 note. Re-judged against #1988: the Inbox question row is built, the Review tab\'s line is '
    'built (#1931) and the sidebar count is built; still Planned for the whole picture (no test follows one '
    'answer across the Board, the Map, the dashboard, the Inbox and the Review queue), and the dismissal half '
    'is unchanged (the web keeps dismissals in this browser and never calls the service\'s dismiss). App read '
    'at origin/main 7bc0331ec (git show only; tests read, not run).'
)

# The whole picture stays Planned; none of its table cells carries a Planned pill today. The one banner
# pill keeps its label and gets the reason that is still true after #1988 and #1931.
assert '<span class="cwpv"' not in _INBOX_CELL_OLD228, 'pass228: no Inbox cell pill'
assert '<span class="cwpv"' not in _REVIEW_CELL_OLD228, 'pass228: no Review cell pill'
assert '<span class="cwpv"' not in _SIDEBAR_ROW_OLD228, 'pass228: no Sidebar cell pill'


# ---------------------------------------------------------------- needs-one-source-review-queue
_NOTE_REVIEW228 = (
    ' Re-read at origin/main 7bc0331ec: unchanged; the Inbox it links to now lists question rows (#1988), so '
    '“N more wait for you in the Inbox” can be followed to them. Pass 228 note.'
)


# ---------------------------------------------------------------- apply
def _apply228():
    assert len(_IDS228) == len(set(_IDS228)), 'pass228: duplicate ids before'
    for fid in _EDIT228:
        assert _IDS228.count(fid) == 1, ('pass228: frame not found once', fid)
    by = {s[1]: s for s in _PRE228}
    assert len(by) == len(_PRE228), 'pass228: duplicate ids'

    # A. the inbox: row 1 is the app's question row; the caption's first sentence, Row 1 and sidebar
    # sentence are corrected, then the mark.
    ag, aid, at, ad, apic = by['needs-one-source-inbox']
    assert at.endswith(' (Planned)'), 'pass228: inbox title must stay Planned'
    assert ad.count(_MARK228) == 0, 'pass228: inbox already marked'
    ad2 = _rep228(ad, _INBOX_OPEN_OLD228, _INBOX_OPEN_NEW228, 'inbox first sentence')
    ad2 = _rep228(ad2, _SHARED_OLD228, _SHARED_NEW228, 'inbox shared read')
    ad2 = _rep228(ad2, _SHARED_ROWS_OLD228, _SHARED_ROWS_NEW228, 'inbox shared-read rows')
    ad2 = _rep228(ad2, _TAKES_OLD228, _TAKES_NEW228, 'inbox shared read kinds')
    ad2 = _rep228(ad2, _ROW1_CAPTION_OLD228, _ROW1_CAPTION_NEW228, 'inbox Row 1 paragraph')
    ad2 = _rep228(ad2, _SIDEBAR_SENTENCE_OLD228, _SIDEBAR_SENTENCE_NEW228, 'inbox sidebar sentence')
    ad2 += _NOTE_INBOX228
    assert ad2.count(_MARK228) == 1, 'pass228: inbox mark'
    apic2 = _rep228(apic, _ROW1_OLD228, _ROW1_NEW228, 'inbox row 1')
    assert apic2.count('<div class="nyi">') == apic.count('<div class="nyi">') == 4, 'pass228: four rows kept'
    assert apic2.index(_ROW1_NEW228) == apic.index(_ROW1_OLD228), 'pass228: row 1 position'
    assert apic2.count('<span class="rk">1</span>') == 1 and apic2.count('<span class="rk">2</span>') == 1, 'pass228: row numbers'
    assert '<span class="fil on">Needs you 4</span>' in apic2 and '<span class="fil">Questions 1</span>' in apic2, 'pass228: filter row kept'
    assert 'opencode · DeepSeek V4 · research · waiting 1 min' not in apic2, 'pass228: engine line removed'
    assert apic2.count('>Planned<') == apic.count('>Planned<') - 2, ('pass228: two row marks removed', apic.count('>Planned<'))
    assert apic2.count('class="btn"') == apic.count('class="btn"'), 'pass228: no action removed'
    assert _balance228(apic2) == (0, 0), ('pass228: html.parser balance', 'needs-one-source-inbox', _balance228(apic2))

    # B. the cleared picture: the Inbox, Review queue and Sidebar cells say what is built; the banner
    # pill keeps its Planned label with the one reason left. Caption: the three claims are corrected
    # and the whole-picture reason is kept.
    bg, bid, bt, bd, bpic = by['needs-one-source-cleared']
    assert bt.endswith(' (Planned)'), 'pass228: cleared title must stay Planned'
    assert bd.count(_MARK228) == 0, 'pass228: cleared already marked'
    bd2 = _rep228(bd, _CLEARED_OPEN_OLD228, _CLEARED_OPEN_NEW228, 'cleared opening')
    bd2 = _rep228(bd2, _NOT_BUILT_OLD228, _NOT_BUILT_NEW228, 'cleared not-built paragraph')
    bd2 = _rep228(bd2, _LABEL_OLD228, _LABEL_NEW228, 'cleared label sentence')
    bd2 += _NOTE_CLEARED228
    assert bd2.count(_MARK228) == 1, 'pass228: cleared mark'

    bpic2 = _rep228(bpic, _INBOX_CELL_OLD228, _INBOX_CELL_NEW228, 'cleared Inbox cell')
    bpic2 = _rep228(bpic2, _REVIEW_CELL_OLD228, _REVIEW_CELL_NEW228, 'cleared Review queue cell')
    bpic2 = _rep228(bpic2, _SIDEBAR_ROW_OLD228, _SIDEBAR_ROW_NEW228, 'cleared Sidebar row')
    bpic2 = _rep228(bpic2, _BANNER_PILL_OLD228, _BANNER_PILL_NEW228, 'cleared banner pill')
    assert bpic2.count('<div>The Crew row, count 3</div>') == 1 and bpic2.count('<div>The Crew row, count 2</div>') == 1, 'pass228: sidebar counts'
    assert 'The Crew row, no count' not in bpic2 and 'Nothing to clear' not in bpic2, 'pass228: old sidebar cells removed'
    assert '>Planned<' in bpic2 and bpic2.count('class="cwpv"') == bpic.count('class="cwpv"'), 'pass228: whole-picture Planned pill kept'
    assert 'Planned: the Inbox does not read the field for a question' not in bpic2, 'pass228: old banner reason removed'
    assert _balance228(bpic2) == (0, 0), ('pass228: html.parser balance', 'needs-one-source-cleared', _balance228(bpic2))

    # C. the review queue: the caption's one sentence and the mark; the picture is byte-identical.
    rg, rid, rt, rd, rpic = by['needs-one-source-review-queue']
    assert rd.count(_MARK228) == 0, 'pass228: review queue already marked'
    rd2 = rd + _NOTE_REVIEW228
    assert rd2.count(_MARK228) == 1 and rd2.startswith(rd), 'pass228: review queue caption'
    assert rpic == by['needs-one-source-review-queue'][4], 'pass228: review queue picture must not change'
    assert _balance228(rpic) == (0, 0), ('pass228: html.parser balance', 'needs-one-source-review-queue')

    new_sections = {
        'needs-one-source-inbox': (ag, aid, at, ad2, apic2),
        'needs-one-source-cleared': (bg, bid, bt, bd2, bpic2),
        'needs-one-source-review-queue': (rg, rid, rt, rd2, rpic),
    }
    for sid, sec in new_sections.items():
        old = by[sid]
        assert sec[0] == old[0] and sec[1] == old[1] and sec[2] == old[2], ('pass228: group, id or title changed', sid)
        assert sec[3].count(_MARK228) == 1, ('pass228: mark', sid)
        assert '<' not in sec[3] and '>' not in sec[3] and '—' not in sec[3], ('pass228: caption text', sid)
    for note in (_NOTE_INBOX228, _NOTE_CLEARED228, _NOTE_REVIEW228):
        assert '<' not in note and '>' not in note and '—' not in note, 'pass228: note text'

    for sid, sec in new_sections.items():
        SECTIONS[_idx228(sid)] = sec

    assert [s[1] for s in SECTIONS] == _IDS228, 'pass228: ids or order'
    assert len(SECTIONS) == len(_PRE228), 'pass228: section count'
    for old in _PRE228:
        if old[1] in new_sections:
            assert SECTIONS[_idx228(old[1])] == new_sections[old[1]], ('pass228: changed section', old[1])
        else:
            assert SECTIONS[_idx228(old[1])] == old, ('pass228: another section changed', old[1])
    print('crew pass 228: 3 frames edited (needs-one-source-inbox picture and caption, needs-one-source-cleared picture and caption, needs-one-source-review-queue caption); %d screens, ids stable' % len(SECTIONS))


if any(_MARK228 in _s_[3] for _s_ in SECTIONS):
    assert sum(_MARK228 in _s_[3] for _s_ in SECTIONS) == 3, 'pass228: mark on some frames only'
    assert all(_MARK228 in _s_[3] for _s_ in SECTIONS if _s_[1] in _EDIT228), 'pass228: mark missing'
    print('crew pass 228: already applied, nothing to do')
else:
    _apply228()

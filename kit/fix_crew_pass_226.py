"""Crew pass 226: the Inbox draws the question rows the app draws, and two captions are corrected.

What this pass changes (one frame added; its existing neighbours keep their order):
  needsyou-inbox-question (NEW, Beta)
      Directly after needsyou-inbox, in the same group. The same window, header, tabs and filter row
      as needsyou-inbox. The chips read "Needs you 2" and "Questions 2", with Questions selected.
      The list holds two task_needs_person rows, each with the service's own line as plain text:
        Task task-7f3a  4m   "Which target wins when both next and returnTo are set?"  Open thread
        Task task-91c2  12m  "The worker is waiting for your answer."                 no action
      No risk chip, no reversibility chip, no amber, no Answer, no Dismiss.
  capacity-resumed
      Picture: a ghost Dismiss after Open the Board in the banner's action area, nothing else.
      Caption: one sentence on what Dismiss does, then the mark.
  background-narrow-panel
      Caption only: the sentence that said no screen mounts BackgroundCards is replaced with the
      corrected one (the right panel has no Crew tab yet; when it is built it is an icon-only tab
      after Side chat, with Background as its first live segment). Picture unchanged; Planned kept.

Executed by crew.py (exec in its namespace, LAST, after pass 223). Idempotent: a second exec finds
the mark "Pass 226 note." on the new frame and on the two corrected captions and changes nothing.
Alone: python3 kit/fix_crew_pass_226.py
"""
import os as _os
from html.parser import HTMLParser as _HP226

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK226 = 'Pass 226 note.'
_PRE226 = list(SECTIONS)
_IDS226 = [s[1] for s in _PRE226]
_ANCHOR226 = 'needsyou-inbox'
_NEW_ID226 = 'needsyou-inbox-question'
_EDITED226 = ('capacity-resumed', 'background-narrow-panel')


class _Bal226(_HP226):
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


def _balance226(html):
    p = _Bal226()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx226(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass226: frame not found once', i, len(hits))
    return hits[0]


# ---------------------------------------------------------------- the new frame
# The title carries the Beta suffix the artifact uses on a Beta frame's title, and the caption opens
# with "Beta.": there is no Beta chip in this artifact, so none is drawn.
_TITLE226 = 'Needs you inbox: questions as the app draws them (Beta)'

_DESC226 = (
    "Beta. A question a worker asked the person, one row per task (kind task_needs_person; web/src/features/crew/needsyou/assemble.ts questionItems, "
    "merged in orbyn-engineering #1988, merge commit 7bc0331ec3f28ad57a1ed6a8c02b4b623efb3623). The row says “Asked you a question”, who asked (“Task” and the task id), "
    "and the question line the service sends, redacted and cut at 160 characters, drawn as plain text; when the service sends no line the row says “The worker is waiting for your answer.” "
    "The one action is Open thread, which opens the lead thread the question was asked in and writes nothing. A task with no lead thread has no thread to open, so its row has no button, "
    "not a disabled one. There is no Answer button, because nothing in the app answers from the Inbox, and no Dismiss: the service clears the item when the question is answered. "
    "A question carries no risk or reversibility chip. The Questions chip counts these rows and filters to them. The batched row (“3 questions from opencode”, Answer 3) in needsyou-inbox stays Planned. "
    "Tests: web/src/features/crew/needsyou/questions.test.tsx “draws both questions with the service's reason, the task and Open thread only where there is a thread”, "
    "“draws the Questions chip with count 2 and filters to the two rows”, “Open thread opens the lead thread the question was asked in and writes nothing”, "
    "“draws no Open thread button when the task has no lead thread”, “draws the service's reason as plain text, never as an element”. "
    "Sample data: ids, questions and times are examples. Pass 226 note."
)

# The filter row of needsyou-inbox, with the two counts this list gives. "on" is the selected style
# the Needs you chip uses today; no new class is introduced.
_CHIPS_OLD226 = (
    '<div class="cwtool"><span class="fil on">Needs you 4</span><span class="fil">Denied 1</span>'
    '<span class="fil">Questions 1</span><span class="fil">Main 1</span><span class="fil">Conflicts 1</span>'
    '<span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span></div>'
)
_CHIPS_NEW226 = (
    '<div class="cwtool"><span class="fil">Needs you 2</span><span class="fil on">Questions 2</span>'
    '<span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span></div>'
)

_LIST_OPEN226 = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">'
_QUESTION226 = 'Which target wins when both next and returnTo are set?'
_QUESTION_NONE226 = 'The worker is waiting for your answer.'


def _row226(rank, task, cost, since, action):
    acts = '<div class="ac"><span class="btn">Open thread</span></div>' if action else ''
    return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>Asked you a question</b>'
            '<div class="m"><span>Task %s</span><span>%s</span></div><div class="cost">%s</div></div>%s</div>'
            % (rank, task, since, cost, acts))


_ROWS226 = (_row226(1, 'task-7f3a', _QUESTION226, '4m', True)
            + _row226(2, 'task-91c2', _QUESTION_NONE226, '12m', False))
assert '<' not in _QUESTION226 and '>' not in _QUESTION226, 'pass226: question text'
assert '<' not in _QUESTION_NONE226 and '>' not in _QUESTION_NONE226, 'pass226: waiting line'
assert _ROWS226.count('<div class="nyi">') == 2 and '<div class="nyi hi"' not in _ROWS226, 'pass226: rows'
assert _ROWS226.count('<div class="ac">') == 1 and _ROWS226.count('class="btn"') == 1, 'pass226: one action'
assert 'Open thread' in _ROWS226 and 'Answer' not in _ROWS226 and 'Dismiss' not in _ROWS226, 'pass226: row actions'
assert 'rtag' not in _ROWS226 and 'amber' not in _ROWS226 and 'cwpv' not in _ROWS226, 'pass226: no chip'


def _new_pic226(base):
    assert base.count(_CHIPS_OLD226) == 1, 'pass226: filter row before'
    pic = base.replace(_CHIPS_OLD226, _CHIPS_NEW226, 1)
    assert pic.count(_LIST_OPEN226) == 1, 'pass226: list before'
    i0 = pic.index(_LIST_OPEN226) + len(_LIST_OPEN226)
    i1 = pic.index('</div></div></main>', i0)
    old_rows = pic[i0:i1]
    assert old_rows.count('<div class="nyi">') == 4, 'pass226: four rows before'
    new_pic = pic[:i0] + _ROWS226 + pic[i1:]
    assert new_pic.count('<div class="nyi">') == 2, 'pass226: two rows after'
    assert new_pic.count('<span class="fil') == 2, 'pass226: two filter chips'
    assert '<span class="fil on">Questions 2</span>' in new_pic and '<span class="fil">Needs you 2</span>' in new_pic, 'pass226: chips'
    assert 'Needs you 4' not in new_pic and 'Questions 1' not in new_pic, 'pass226: old counts'
    assert 'Asked you a question' in new_pic and _QUESTION226 in new_pic and 'Task task-7f3a' in new_pic and '4m' in new_pic, 'pass226: row one'
    assert _QUESTION_NONE226 in new_pic and 'Task task-91c2' in new_pic and '12m' in new_pic, 'pass226: row two'
    assert 'rtag' not in new_pic and 'class="nyi hi"' not in new_pic, 'pass226: no risk, reversibility or amber rows'
    assert 'Answer' not in new_pic and 'Dismiss' not in new_pic and 'Planned' not in new_pic, 'pass226: Beta has no Answer, Dismiss or Planned mark'
    assert new_pic.count('<span class="cwpv">Preview</span>') == 2, 'pass226: Preview chips kept (sidebar and header)'
    # only the filter row and the list change: putting both back gives the neighbour byte for byte
    back = new_pic.replace(_CHIPS_NEW226, _CHIPS_OLD226, 1)
    j0 = back.index(_LIST_OPEN226) + len(_LIST_OPEN226)
    j1 = back.index('</div></div></main>', j0)
    assert back[j0:j1] == _ROWS226, 'pass226: list inverse'
    back = back[:j0] + old_rows + back[j1:]
    assert back == base, 'pass226: another part of the new frame changed'
    return new_pic, old_rows


# ---------------------------------------------------------------- capacity-resumed
_B_OLD226 = '<span class="acts"><span class="ghost">Open the Board</span></span>'
_B_NEW226 = '<span class="acts"><span class="ghost">Open the Board</span><span class="ghost">Dismiss</span></span>'
_DISMISS226 = (
    " Dismiss: a ghost button beside Open the Board. The banner stays until the person dismisses it or the next pause turns the over-the-limit banner back on; "
    "it has no timer. Dismissing is remembered on this device for that one resume only, so a later pause and resume shows the banner again. "
    "Planned like the rest of this screen (agreed with Eng 1, 30 Nov 2026)."
)


# ---------------------------------------------------------------- background-narrow-panel
_BG_OLD226 = (
    "This panel view is Planned: BackgroundCards is exported (index.ts) and unit-tested "
    "(pages.test.tsx “is a small card per crew in the 320 px panel”), but no screen mounts it "
    "at origin/main 83b5c345e (git grep, pass 165), so the panel does not draw it."
)
_BG_NEW226 = (
    "Planned. BackgroundCards is exported and unit-tested (pages.test.tsx “is a small card per crew in the 320 px panel”), but the live app has no Crew tab in the right panel yet "
    "(its tabs are Changes, Browser, Activity, Side chat, Tools, Linked threads, Review and comments, Devices and Library; the Crew views item in the launcher is Planned and opens nothing; "
    "CrewPanel is sample data), so nothing mounts BackgroundCards. When the tab is built (lead ruling 30 Nov 2026) it is an icon-only Crew tab after Side chat, shown only while Crew Preview is on, "
    "and Background is its first live segment; the segmented control shows only the views that work."
)


# ---------------------------------------------------------------- apply
def _apply226():
    assert len(_IDS226) == len(set(_IDS226)), 'pass226: duplicate ids before'
    assert _NEW_ID226 not in _IDS226, 'pass226: new id exists'
    for fid in (_ANCHOR226,) + _EDITED226:
        assert _IDS226.count(fid) == 1, ('pass226: frame not found once', fid)
    by = {s[1]: s for s in _PRE226}

    # A. the new frame
    g, aid, at, ad, apic = by[_ANCHOR226]
    assert aid == _ANCHOR226 and ad == by[_ANCHOR226][3], 'pass226: anchor'
    new_pic, old_rows = _new_pic226(apic)
    assert _balance226(new_pic) == (0, 0), ('pass226: html.parser balance', _NEW_ID226, _balance226(new_pic))

    # B. capacity-resumed: one ghost button, and the new caption sentences before the mark
    bg, bid, bt, bd, bpic = by['capacity-resumed']
    assert bpic.count(_B_OLD226) == 1, 'pass226: banner action before'
    bpic2 = bpic.replace(_B_OLD226, _B_NEW226, 1)
    assert bpic2 != bpic and _balance226(bpic2) == (0, 0), ('pass226: html.parser balance', 'capacity-resumed')
    assert bpic2.replace(_B_NEW226, _B_OLD226, 1) == bpic, 'pass226: capacity picture changed elsewhere'
    assert bpic2.count('>Dismiss<') == 1 and bpic2.count('<span class="ghost">Open the Board</span>') == 1, 'pass226: Dismiss button'
    bd2 = bd + _DISMISS226 + ' ' + _MARK226
    assert bd2.count(_MARK226) == 1, 'pass226: capacity mark'

    # C. background-narrow-panel: caption only
    cg, cid, ct, cd, cpic = by['background-narrow-panel']
    assert cd.count(_BG_OLD226) == 1, 'pass226: background sentence before'
    cd2 = cd.replace(_BG_OLD226, _BG_NEW226, 1) + ' ' + _MARK226
    assert cd2.count(_MARK226) == 1, 'pass226: background mark'
    assert cpic == by['background-narrow-panel'][4], 'pass226: background picture must not change'
    assert _balance226(cpic) == (0, 0), ('pass226: html.parser balance', 'background-narrow-panel')
    assert ct.endswith(' (Planned)') and '>Planned<' in cpic, 'pass226: background stays Planned'

    new_sections = {
        'capacity-resumed': (bg, bid, bt, bd2, bpic2),
        'background-narrow-panel': (cg, cid, ct, cd2, cpic),
    }
    for sid, sec in new_sections.items():
        assert sec[0] == by[sid][0] and sec[1] == by[sid][1] and sec[2] == by[sid][2], ('pass226: group, id or title changed', sid)
        assert sec[3].count(_MARK226) == 1, ('pass226: mark', sid)
        assert '<' not in sec[3] and '>' not in sec[3] and '—' not in sec[3], ('pass226: caption text', sid)
    assert '<' not in _DESC226 and '>' not in _DESC226 and '—' not in _DESC226, 'pass226: new caption text'
    assert _DESC226.count(_MARK226) == 1, 'pass226: new caption mark'

    # replace the two captions/pictures in place, then insert the new frame directly after needsyou-inbox
    for sid, sec in new_sections.items():
        SECTIONS[_idx226(sid)] = sec
    at_i = _idx226(_ANCHOR226)
    SECTIONS.insert(at_i + 1, (g, _NEW_ID226, _TITLE226, _DESC226, new_pic))

    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS226[:at_i + 1] + [_NEW_ID226] + _IDS226[at_i + 1:], 'pass226: ids or order'
    assert len(SECTIONS) == len(_PRE226) + 1, 'pass226: section count'
    for old in _PRE226:
        if old[1] in new_sections:
            assert SECTIONS[_idx226(old[1])] == new_sections[old[1]], ('pass226: changed section', old[1])
        else:
            assert SECTIONS[_idx226(old[1])] == old, ('pass226: another section changed', old[1])
    assert SECTIONS[_idx226(_NEW_ID226)][2] == _TITLE226 and SECTIONS[_idx226(_NEW_ID226)][3] == _DESC226, 'pass226: new frame'
    print('crew pass 226: 1 frame added (needsyou-inbox-question, Beta, two question rows), 2 frames edited (capacity-resumed picture and caption, background-narrow-panel caption); %d screens, ids stable' % len(SECTIONS))


if any(_MARK226 in _s_[3] for _s_ in SECTIONS):
    assert sum(_MARK226 in _s_[3] for _s_ in SECTIONS) == 3, 'pass226: mark on some frames only'
    assert _IDS226.count(_NEW_ID226) == 1, 'pass226: new frame missing'
    print('crew pass 226: already applied, nothing to do')
else:
    _apply226()

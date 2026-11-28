"""Crew pass 214: "Open" on a question row opens the THREAD where the question was asked (lead ruling), and the test name for the Right now order.

App read at origin/main a744c7b50 (git grep and git show only, the app checkout never moved; tests read, not run). Evidence per frame: audit/pass-214-question-open.md.

What this pass changes (existing ids and order stay; no frame is added):
  needsyou-inbox, needsyou-inbox-off, needsyou-batch, needsyou-approval, needsyou-conflict, guard-needsyou, needsyou-demoted
                      the question row draws "Answer 3" and "Open thread"; the Planned mark now sits beside Open thread too (it was only beside Answer 3),
                      and the caption says where Open goes: to the thread where the question was asked, needing the thread id on the question item (core, Eng 2).
  needs-one-source-inbox
                      row 1 (the question): the button reads "Open thread" (the app's own word for it, needsyou/samples.ts), with its own Planned mark;
                      the caption sentence says it goes to the thread where the question was asked and needs the thread id.
  crew-card-answer    caption only: the dialog's Open thread goes to the same thread; same dependency.
  dash-empty, needs-one-source-dashboard
                      caption: the order of Right now and No merges yet rests on the JSX of Dashboard.tsx ProjectView; the named test asserts both are drawn, not their order.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 214 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_214.py
"""
import os as _os
from html.parser import HTMLParser as _HP214

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK214 = 'Pass 214 note.'
_PRE214 = list(SECTIONS)
_IDS214 = [s[1] for s in _PRE214]


class _Bal214(_HP214):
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


def _balance214(html):
    p = _Bal214()
    p.feed(html)
    return p.bad, len(p.stack)


_APP214 = 'origin/main a744c7b50'
_READ214 = 'Re-read at ' + _APP214 + ' (git grep and git show only, the app checkout never moved; tests read, not run).'

_CLAUSE214 = 'Open goes to the thread where the question was asked; needs the thread id on the question item (core, Eng 2).'
_WHY214 = ('Planned until that field lands: the service’s needs-you item carries no thread id today (crates/orbyn-contracts/src/crew/needs_you.rs: “no path and no thread id”), '
           'the Inbox lists no question row (LIVE_KINDS in web/src/features/crew/needsyou/model.ts leaves questions out), and the app’s Preview frame draws an Open thread button on this row '
           '(needsyou/samples.ts, key open-thread) that nothing handles: NeedsYouInbox.tsx has no open-thread branch. There is no separate Questions list to open; the target is the thread.')

_PILL214 = '<span class="cwpv" title="Planned: the question item carries no thread id yet (core, Eng 2)">Planned</span>'
_OLDROW214 = '<span class="ghost">Open thread</span></div></div><div class="nyi"><span class="rk">4</span>'
_NEWROW214 = '<span class="ghost">Open thread</span>' + _PILL214 + '</div></div><div class="nyi"><span class="rk">4</span>'

_EDITS214 = {}
for _k_ in ('needsyou-inbox', 'needsyou-inbox-off', 'needsyou-batch', 'needsyou-approval', 'needsyou-conflict', 'guard-needsyou', 'needsyou-demoted'):
    _EDITS214[_k_] = dict(
        d=[],
        s=[(_OLDROW214, _NEWROW214, 1)],
        note=('The question row (row 3, “3 questions from ...”): ' + _CLAUSE214 + ' ' + _WHY214 + ' The picture changes in one place: Open thread now carries its own Planned mark beside the one Answer 3 had.'))

_EDITS214['needs-one-source-inbox'] = dict(
    d=[('Its action Open thread to answer goes to the thread where the worker asked.',
        'Its action is Open thread, the app’s own word for it: it goes to the thread where the worker asked.')],
    s=[('<span class="btn">Open thread to answer</span>', '<span class="btn">Open thread</span>' + _PILL214, 1)],
    note=('The question row (row 1): ' + _CLAUSE214 + ' ' + _WHY214 + ' The picture changes in one place: the button read “Open thread to answer”; it reads Open thread and carries its own Planned mark. '
          'The row’s other Planned mark stays.'))

_EDITS214['crew-card-answer'] = dict(
    d=[], s=[],
    note=('The dialog’s Open thread is the same action as on the Inbox row: ' + _CLAUSE214 + ' The whole frame stays Planned. The picture is unchanged.'))

_ORDER214 = ('Order rests on the JSX in Dashboard.tsx ProjectView; rightNow.test.tsx “still draws Right now for a repository with no merges, beside No merges yet” asserts both are drawn, not their order. '
             'Checked again at ' + _APP214 + ': Dashboard.tsx line 203 returns the row and then the empty state; the test is unchanged.')
for _k_ in ('dash-empty', 'needs-one-source-dashboard'):
    _EDITS214[_k_] = dict(d=[], s=[], note=_ORDER214 + ' The picture is unchanged.')


def _apply214():
    assert len(_IDS214) == len(set(_IDS214)), 'pass214: duplicate ids before'
    assert len(_EDITS214) == 11, 'pass214: edit table'
    for fid in _EDITS214:
        assert _IDS214.count(fid) == 1, ('pass214: frame not found once', fid)
    changed = 0
    pics = 0
    for k, (g, kid, t, d, s) in enumerate(list(SECTIONS)):
        e = _EDITS214.get(kid)
        if e is None:
            continue
        for old, new in e['d']:
            assert d.count(old) == 1, ('pass214: caption sentence count', kid, d.count(old), old[:70])
            d = d.replace(old, new)
        s0 = s
        for old, new, n in e['s']:
            assert s.count(old) == n, ('pass214: picture piece count', kid, s.count(old), n, old[:70])
            s = s.replace(old, new)
        if s != s0:
            pics += 1
            assert _balance214(s) == (0, 0), ('pass214: html.parser balance', kid, _balance214(s))
        d = d + ' ' + _MARK214 + ' ' + e['note'] + ' ' + _READ214
        assert '<' not in d and '>' not in d and '—' not in d, ('pass214: caption text', kid)
        assert d.count(_MARK214) == 1, ('pass214: mark', kid)
        SECTIONS[k] = (g, kid, t, d, s)
        changed += 1
    assert changed == len(_EDITS214) and pics == 8, ('pass214: edit count', changed, pics)
    assert [s[1] for s in SECTIONS] == _IDS214 and len(SECTIONS) == len(_PRE214), 'pass214: ids or order'
    by = {s[1]: s for s in SECTIONS}
    for old in _PRE214:
        if old[1] not in _EDITS214:
            assert by[old[1]] == old, ('pass214: another section changed', old[1])
    print('crew pass 214: %d frames edited (%d pictures), %d screens, existing ids stable' % (changed, pics, len(SECTIONS)))


if any(_MARK214 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 214: already applied, nothing to do')
else:
    _apply214()

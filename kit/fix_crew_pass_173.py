"""Crew pass 173: a background run’s own page, and a watch’s seven refused-start sentences.
Two frames are added, both in group "22. Digest, trust and background crews":
  - background-run-detail, right after background-runs: one background run’s own page. Eight fact rows and nothing else
    (no log, no tail, no actions), Planned until the service PR merges.
  - watch-could-not-start-reasons, right after watch-failing-template: the seven fixed sentences a refused watch start
    can carry, newest first, then one “How to read this” box.
One existing frame changes: watch-failing-template. The Fri 6 Nov, 09:02 change row now reads “Could not start Fix
failing CI: No engine is set up for this template. Choose one in Settings.” with the muted line that the Needs you row
stays raised, and a Planned pill; its description gets the matching clause and note.

Executed by crew.py (exec in its namespace, LAST, after pass 171).
Idempotent: if a new id is already in SECTIONS it is not added again; the watch-failing-template replacement is guarded
by the mark “Pass 173:” in its desc, so a second exec changes nothing. Every replacement asserts its occurrence count
first, and the end asserts that ids are stable (only the two ids are added, none removed or reordered) and that no
other section’s text changed.
Alone: python3 kit/fix_crew_pass_173.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK173 = 'Pass 173:'
_GROUP173 = '22. Digest, trust and background crews'
_ID_W173 = 'watch-failing-template'
_ID_A173 = 'background-run-detail'
_ID_B173 = 'watch-could-not-start-reasons'
_NEW173 = (_ID_A173, _ID_B173)
_PAD173 = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">'
_END173 = '</div></div></main></div></div></div>'
_BACK173 = ('<span style="color:var(--t3);font-size:12px;display:inline-flex;align-items:center;gap:4px">'
            '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>%s</span>')
_PILL173 = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">Planned</span>'


def _idx173(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass173: frame not found once', i, len(hits))
    return hits[0]


def _sub173(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass173: replace count', n, count, old[:120])
    return s.replace(old, new)


# ---------------------------------------------------------------- frame A: one background run’s own page
_A_DESC173 = ('Planned until the service PR merges (Eng 2): the run read, GET /api/crew/background/runs/{run_id}, and this page are not built, and the app draws no Open the run button yet. '
              'The page is one background run’s own page, in Background › Recent runs, reached by “Open the run” on a watch’s banner (ruled in pass 151; the button returns when the route exists). '
              'It draws only what the read returns: the state, when it started (the read’s started_at, drawn as Ran at), when it ended, the stop reason, the turns and minutes spent against the budget, '
              'whether a review waits, the crew’s id, and the watch’s name and its template. Nothing else: no log, no tail, no actions. '
              'The chip and the “40 of 40 turns · 31 of 60 min” result use the same words as the Recent runs table (background-runs). '
              'A run that never started has no stop reason; its read carries a reason_code instead, and the State row would use the table’s “Not started” words with it. That case is not drawn here. '
              'Sample data: names, times and counts are examples. App read at origin/main 280b55cf7: web/src/features/crew/autopilot/approvals/backgroundModel.ts (runRow, the state and reason words) '
              'and Background.tsx (Runs), WatchPanel.tsx (the page style).')
_A_ROWS173 = (
    ('Watch', 'Main build'),
    ('Template', 'Fix failing CI'),
    ('Ran at', 'Sat 7 Nov, 14:02'),
    ('Ended', 'Sat 7 Nov, 14:48'),
    ('State', 'Stopped · Budget'),
    ('Spent', '40 of 40 turns · 31 of 60 min'),
    ('Review waiting', 'Yes'),
)
assert len(_A_ROWS173) == 7
_A_CONTENT173 = (
    '<div class="frh">' + _BACK173 % 'Recent runs' + '<b>Main build</b><span class="cwpv">Preview</span>'
    + _PILL173 % 'Planned: the run page and its read are not built until the service PR merges'
    + '<span class="end" style="margin-left:auto"><span class="st warn">Stopped · Budget</span></span></div>'
    + '<div class="fbx"><div class="fkv" style="grid-template-columns:150px minmax(0,1fr)">'
    + ''.join('<span>%s</span><b>%s</b>' % _r for _r in _A_ROWS173)
    + '<span>Crew</span><b><span style="font-family:var(--mono)">bg-7f3a21</span></b></div></div>'
)
for _label in ('Watch', 'Template', 'Ran at', 'Ended', 'State', 'Spent', 'Review waiting', 'Crew'):
    assert _A_CONTENT173.count('<span>%s</span>' % _label) == 1, ('pass173: fact row', _label)
for _bad in ('Open the run', 'class="btn', 'class="ghost', 'class="cost', '>Engine<', '>Log<', '>Tail<'):
    assert _bad not in _A_CONTENT173, ('pass173: a run page draws only its facts', _bad)

# ---------------------------------------------------------------- frame B: the seven refused-start sentences
# The two placeholders are escaped in the desc: written raw, <template> and <sentence> would parse as tags and <template>
# would swallow the rest of the page. The words drawn on the page are still “<template>: <sentence>”.
_B_DESC173 = ('Planned: the change row is not built yet (Eng 2’s service PR). Today a refused start is written as “Raised in Needs you.” with no reason. '
              'When a watch’s change should start its crew template and the start is refused, the change row is meant to read “Could not start &lt;template&gt;: &lt;sentence&gt;” and the Needs you row stays raised. '
              'There are seven fixed sentences, owned by core and chosen by the refusal’s code, in this order: disk_low (“Not started: {free} free, Crew needs {floor}. Free space and try again.”; '
              '{free} is in GB with one decimal, rounded down, and in whole MB below 1 GB), no_engine, folder_untrusted, run_in_progress, not_allowed, crew_gone, and refused, the catch-all, '
              'which also covers a full review queue and the daily budget. The sentences are words, not a layout: the page adds none of its own. Sample data: names, times and sizes are examples. '
              'App read at origin/main 280b55cf7: web/src/features/crew/autopilot/approvals/watchModel.ts and WatchPanel.tsx (the change rows as built), backgroundModel.ts '
              '(the disk sentence’s “Not started · Disk” word) and crates/orbyn-core/src/crew/background_listeners.rs (the refused-start writer).')
_B_ROWS173 = (
    ('Sat 7 Nov, 14:02', 'Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.'),
    ('Fri 6 Nov, 14:02', 'No engine is set up for this template. Choose one in Settings.'),
    ('Thu 5 Nov, 14:02', 'This folder is not trusted yet. Trust it in Settings.'),
    ('Wed 4 Nov, 14:02', 'A run of this crew is already running.'),
    ('Tue 3 Nov, 14:02', 'Your settings do not allow this start.'),
    ('Mon 2 Nov, 14:02', 'This watch no longer exists.'),
    ('Sun 1 Nov, 14:02', 'The start was refused. Open the run list for details.'),
)
assert len(_B_ROWS173) == 7
_HEADROW173 = ('<div class="lh" style="display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) 60px minmax(0,1.7fr);gap:0 12px">'
               '<span>When</span><span>Change</span><span>Exit</span><span>What it did</span></div>')
_ROW173 = ('<div class="apmq" style="grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) 60px minmax(0,1.7fr)">'
           '<span>%s</span><span>Passing → Failing</span><span style="font-family:var(--mono)">1</span>'
           '<span>Could not start Fix failing CI: %s</span></div>')
_B_CONTENT173 = (
    '<div class="frh">' + _BACK173 % 'Background crews' + '<b>Main build</b><span class="cwpv">Watch</span><span class="cwpv">Preview</span>'
    + _PILL173 % 'Planned: the change row “Could not start” is not built yet (the service PR)' + '</div>'
    + '<div class="frh"><b style="font-size:13px">Changes</b><span style="color:var(--t3);font-size:12px">Only a change of result is listed.</span></div>'
    + '<div class="cllist">' + _HEADROW173
    + ''.join(_ROW173 % _r for _r in _B_ROWS173)
    + '</div>'
    + '<div class="fbx"><h6>How to read this</h6><p>Seven refusals are drawn one under another so the sentences can be compared. '
      'A real watch lists only the ones it has met, each after a Passing again. In every case the run list holds the details and the Needs you row stays raised until a check passes.</p></div>'
)
assert _B_CONTENT173.count('class="apmq"') == 7, 'pass173: seven rows'
assert _B_CONTENT173.count('<div class="frh">') == 2 and _B_CONTENT173.count('<div class="cllist">') == 1 and _B_CONTENT173.count('<div class="fbx">') == 1
_B_LAST173 = -1
for _when, _sentence in _B_ROWS173:
    _at = _B_CONTENT173.index('<span>Could not start Fix failing CI: ' + _sentence + '</span>')
    assert _at > _B_LAST173, ('pass173: rows newest first', _when)
    _B_LAST173 = _at

# ---------------------------------------------------------------- apply
_PRE173 = list(SECTIONS)
_IDS173 = [s[1] for s in SECTIONS]
_kW = _idx173(_ID_W173)
_gW, _iW, _tW, _dW, _sW = SECTIONS[_kW]

if _MARK173 in _dW:
    assert all(any(s[1] == i for s in SECTIONS) for i in _NEW173), ('pass173: the mark is present but a frame is missing',)
    print('crew pass 173: already applied, nothing to do')
else:
    # ---- B1: the Fri 6 Nov, 09:02 change row and its caption
    _ROW_W173 = ('<div class="apmq" style="grid-template-columns:minmax(0,1fr) minmax(0,1.25fr) 60px minmax(0,1.7fr)">'
                 '<span>Fri 6 Nov, 09:02</span><span>Passing → Failing</span><span style="font-family:var(--mono)">1</span>'
                 '<span>Raised in Needs you.</span></div>')
    assert _sW.count(_ROW_W173) == 1, ('pass173: the Fri 6 Nov row', _sW.count(_ROW_W173))
    assert _sW.count('<span>Raised in Needs you.</span>') == 1, ('pass173: the row text', _sW.count('<span>Raised in Needs you.</span>'))
    _CELL173 = ('<span>Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.'
                + _PILL173 % 'Planned: the change row “Could not start” is not built yet (the service PR)'
                + '<small style="display:block;color:var(--t3);margin-top:2px;white-space:normal;overflow:visible;text-overflow:clip">'
                'The Needs you row stays raised until a check passes.</small></span>')
    _sW2 = _sub173(_sW, '<span>Raised in Needs you.</span>', _CELL173)
    assert _sW2.count('Could not start Fix failing CI: No engine is set up for this template.') == 1
    assert _sW2.count(_ROW_W173) == 0
    # nothing else in the stage moved: putting the old cell back gives the old stage, byte for byte
    assert _sub173(_sW2, _CELL173, '<span>Raised in Needs you.</span>') == _sW, 'pass173: another change-row text changed'

    _OLD_CLAUSE173 = 'Gone because the app draws neither: the sentence about the run’s state and the row “Could not start Fix failing CI: …”.'
    _NEW_CLAUSE173 = 'Gone because the app draws neither: the sentence about the run’s state. The row “Could not start Fix failing CI: …” is back as Planned (pass 173), see below.'
    _NOTE173 = (' Pass 173: the earlier change, Fri 6 Nov at 09:02, now reads “Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.” '
                'with a Planned pill: Planned, the change row is not built yet (Eng 2’s service PR); today the app writes “Raised in Needs you.” with no reason. '
                'The Needs you row stays raised until a check passes, as before. The sentence is one of seven fixed ones, owned by core, picked by the refusal’s code; all seven are in watch-could-not-start-reasons.')
    assert _dW.count(_OLD_CLAUSE173) == 1, ('pass173: the old clause', _dW.count(_OLD_CLAUSE173))
    _dW2 = _sub173(_dW, _OLD_CLAUSE173, _NEW_CLAUSE173) + _NOTE173
    assert _dW2.count(_MARK173) == 1
    SECTIONS[_kW] = (_gW, _iW, _tW, _dW2, _sW2)

    # ---- the two new frames reuse W’s page shell
    assert _sW2.count(_PAD173) == 1, ('pass173: the padding div', _sW2.count(_PAD173))
    assert _sW2.endswith(_END173), 'pass173: W does not end with the page’s closing tags'
    _PREFIX173 = _sW2[:_sW2.index(_PAD173) + len(_PAD173)]
    assert _PREFIX173.endswith(_PAD173) and _PREFIX173.count('style="height:870px"') == 1, 'pass173: W’s app height'
    assert _sW2.count(_END173) == 1, 'pass173: the closing tags occur once'

    def _stage173(content, height):
        pre = _sub173(_PREFIX173, 'style="height:870px"', 'style="height:%dpx"' % height)
        assert pre.count('style="height:%dpx"' % height) == 1
        return pre + content + _END173

    _FRAMES173 = (
        (_GROUP173, _ID_A173, 'A background run’s own page (Planned)', _A_DESC173, _stage173(_A_CONTENT173, 500), 'background-runs'),
        (_GROUP173, _ID_B173, 'A watch’s refused starts: the seven sentences (Planned)', _B_DESC173, _stage173(_B_CONTENT173, 760), _ID_W173),
    )
    _added173 = []
    for _g, _id, _t, _d, _st, _anchor in _FRAMES173:
        if any(s[1] == _id for s in SECTIONS):
            continue
        _pos = _idx173(_anchor) + 1
        SECTIONS.insert(_pos, (_g, _id, _t, _d, _st))
        _added173.append(_id)
    assert _added173 == [_ID_A173, _ID_B173], ('pass173: frames added', _added173)

    # ---- ids stable: no existing id removed or reordered, only the two ids added
    assert len(SECTIONS) == len(_PRE173) + 2, ('pass173: count', len(SECTIONS), len(_PRE173))
    _ids173 = [s[1] for s in SECTIONS]
    assert len(_ids173) == len(set(_ids173)), 'pass173: duplicate id'
    assert [i for i in _ids173 if i not in set(_NEW173)] == _IDS173, 'pass173: an existing id moved or went missing'
    assert set(_ids173) - set(_IDS173) == set(_NEW173), 'pass173: ids other than the two new ones'

    # ---- no other section’s text changed
    _by173 = {s[1]: s for s in SECTIONS}
    for _old in _PRE173:
        _new = _by173[_old[1]]
        if _old[1] == _ID_W173:
            assert _new[0] == _old[0] and _new[2] == _old[2], 'pass173: watch-failing-template group or title changed'
            assert _new[3] == _dW2 and _new[4] == _sW2, 'pass173: watch-failing-template not as written'
        else:
            assert _new == _old, ('pass173: another section changed', _old[1])

    _A = [s for s in SECTIONS if s[1] == _ID_A173][0]
    _B = [s for s in SECTIONS if s[1] == _ID_B173][0]
    assert _A[0] == _GROUP173 and _B[0] == _GROUP173
    assert _A[2] == 'A background run’s own page (Planned)' and _B[2] == 'A watch’s refused starts: the seven sentences (Planned)'
    assert _A[4].count('style="height:500px"') == 1 and _B[4].count('style="height:760px"') == 1
    assert _ids173.index(_ID_A173) == _ids173.index('background-runs') + 1 and _ids173.index(_ID_A173) < _ids173.index('kc4-low-disk-background-run')
    assert _ids173.index(_ID_B173) == _ids173.index(_ID_W173) + 1
    print('crew pass 173: 2 frames added (background-run-detail, watch-could-not-start-reasons); watch-failing-template row and caption updated; %d screens, ids stable, nothing removed' % len(SECTIONS))

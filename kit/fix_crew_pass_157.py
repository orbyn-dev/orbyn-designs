"""Crew pass 157: the "Not built yet" chip is gone from the web, so the frames drop it (lead ruling, 2026-11-24).
Executed by crew.py (exec in its namespace, LAST, after pass 153). It CHANGES existing sections only and adds and removes none.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 6ec23a831; HEAD never moved):
- BackgroundCreate.tsx: the label is `<label>Starts when</label>` with no chip; the title chip is Preview only; the five choices are
  CI fails, An issue gets a label, On a schedule, A dependency update opens and Watch.
- Background.tsx: the page header draws Preview and This device; Triggers header draws Preview only; the empty state has no trigger sentence;
  the grep for "not built" finds nothing in the Background* files. pages.test.tsx and background.test.tsx and watch.test.tsx assert
  queryByText("Not built yet") and queryByText("Triggers not built yet") are null ("went when the watch kind landed, the Designer's ruling").
- crates/orbyn-core/src/crew/background_listeners.rs: schedule timer, CI watch, watch timer and issue-label listener start runs; the
  dependency_update tick has the same path but fires nothing yet (no reader reports a dependency update, follow-up #1360). The app draws no
  label for that, so no frame draws one.

(1) PICTURE: the chip is dropped from 23 frames: "Starts when" in background-new, -new-label, -new-schedule, the 11 background-create-daily-* frames and watch-setup, -template, -error, -refused, -narrow; the "Triggers not built yet" chip in
    background-list and -templates; the "Not built yet" chip on the Triggers header in background-triggers; the sentence "Triggers are not
    built yet." in background-empty.
(2) CAPTION: the sentence "Triggers are not built yet; they are Planned (4h) ..." in 10 background frames; the source line and two chip
    sentences in the watch frames. The Settings link / tab strip / Escapes row / Reviewer backtest row sentences "Not built yet, and what
    Engineering builds" (settings-crew, 8 escape-*, 3 entry-crew-coverage-link-log*) are not a chip: they say the Settings entries are not built,
    and the app has them (CrewEntries.tsx, entry.test.tsx), so they are rewritten as built.
The Planned labels of the watch frames ("Planned, not built: the `watch` kind", the "Watch is Planned" pill, "Watches are Planned") are NOT changed here.

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids, groups, titles and order are
asserted stable. Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_157.py
"""
import os as _os
from html.parser import HTMLParser as _HP157

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CHIP = '<span class="cwpv">Not built yet</span>'
_SW_OLD = 'Starts when ' + _CHIP
_SW_NEW = 'Starts when'
_APP157 = 'origin/main 6ec23a831'

_FOOT_OLD = 'Triggers are not built yet; they are Planned (4h), and until then only the stored state exists.'
_FOOT_NEW = ('The page no longer says triggers are not built (' + _APP157 + ': Background.tsx and BackgroundCreate.tsx draw no “Not built yet” chip and no “Triggers not built yet” line; '
             'pages.test.tsx, background.test.tsx and watch.test.tsx assert none). The service starts runs from the schedule timer, the CI watch, the issue-label listener and the watch timer '
             '(crates/orbyn-core/src/crew/background_listeners.rs, behind Crew Preview); the dependency-update tick fires nothing yet because no reader reports one (follow-up #1360), and the app draws no label for that.')

_SRC_OLD = (' Label read at origin/main 88ef30b57: BackgroundCreate.tsx draws “Starts when” with a “Not built yet” chip and Background.tsx draws the “Not built yet” chip on the Triggers header, '
            'so a watch is one more choice in that picker, not a “Kind” picker.')
_SRC_NEW = (' Label read at ' + _APP157 + ': BackgroundCreate.tsx draws “Starts when” with no chip and Background.tsx draws no “Not built yet” chip on the Triggers header (both went when the watch kind landed; '
            'the tests assert none), so a watch is one more choice in that picker, not a “Kind” picker.')

_SET_OLD = ' Not built yet, and what Engineering builds: the Settings link and the tab strip; the log, the list and the settings page are built or drawn already. The Settings › Crew › Escapes row opens this log.'
_SET_NEW = (' Built in the app: the Settings link and the “All escapes / Possible N” tab strip (entry.test.tsx “the log’s Settings link opens the escape settings in the app” and “the Possible tab opens the possible list”, '
            'commit 5200a4996, read at ' + _APP157 + '), and the log, the list and the settings page. The Settings › Crew › Escapes row opens this log.')

_P157_SW = ['background-new', 'background-new-label', 'background-new-schedule', 'background-create-daily-max', 'background-create-daily-min',
            'background-create-daily-invalid', 'background-create-daily-range-per-run', 'background-create-daily-range-empty',
            'background-create-daily-range-hours', 'background-create-daily-range-name-label', 'background-create-daily-range-narrow',
            'background-create-daily-refused-runs', 'background-create-daily-refused-turns', 'background-create-daily-narrow',
            'watch-setup', 'watch-setup-template', 'watch-setup-error', 'watch-setup-refused', 'watch-setup-narrow']
_P157_FOOT = ['background-list', 'background-templates', 'background-new', 'background-new-label', 'background-new-schedule', 'background-triggers',
              'background-runs', 'background-empty', 'background-narrow-panel', 'background-budget-stopped']
_P157_ESC = ['escape-possible', 'escape-empty', 'escape-low-sample', 'escape-error', 'escape-limit', 'escape-narrow-panel', 'escape-narrow-window',
             'entry-crew-coverage-link-log', 'entry-crew-coverage-link-log-narrow-window', 'entry-crew-coverage-link-log-narrow-panel']
_P157_WATCH = [s[1] for s in SECTIONS if s[1].startswith('watch-') and _SRC_OLD in s[3]]
_P157_MARK = 'The page no longer says triggers are not built (' + _APP157

if any(_P157_MARK in s[3] for s in SECTIONS):
    print('crew pass 157: already applied, nothing to do')
else:
    _P157_BEFORE = list(SECTIONS)
    _p157_changed = {}

    def _p157_rep(s, old, new, n=1):
        assert s.count(old) == n, ('pass157 rep', s.count(old), n, old[:90])
        return s.replace(old, new)

    assert len(_P157_SW) == 19
    assert len(_P157_WATCH) == 20, ('pass157 watch frames', len(_P157_WATCH))
    for _k, (_g, _id, _title, _cap, _pic) in enumerate(SECTIONS):
        _o = (_cap, _pic)
        if _id in ('background-list', 'background-templates'):
            _pic = _p157_rep(_pic, '<span class="cwpv">Triggers not built yet</span>', '')
        if _id == 'background-triggers':
            _pic = _p157_rep(_pic, '<span class="cwpv">Preview</span>' + _CHIP, '<span class="cwpv">Preview</span>')
        if _id == 'background-empty':
            _pic = _p157_rep(_pic, ' Triggers are not built yet.</p>', '</p>')
        if _id in _P157_SW:
            _pic = _p157_rep(_pic, _SW_OLD, _SW_NEW)
        if _id in _P157_FOOT:
            _cap = _p157_rep(_cap, _FOOT_OLD, _FOOT_NEW)
        if _id in _P157_WATCH:
            _cap = _p157_rep(_cap, _SRC_OLD, _SRC_NEW)
        if _id == 'watch-setup':
            _cap = _p157_rep(_cap, 'and the app still draws its “Not built yet” chip on that label, so the frame does too)',
                             'and the app draws that label with no chip, so the frame does not either)')
        if _id == 'watch-setup-template':
            _cap = _p157_rep(_cap, 'The label is “Starts when” and carries the app’s “Not built yet” chip.', 'The label is “Starts when”, with no chip, as in the app.')
        if _id in _P157_ESC:
            _cap = _p157_rep(_cap, _SET_OLD, _SET_NEW)
        if _id == 'escape-settings':
            _cap = _p157_rep(_cap, 'Not built yet: the Settings link, which Engineering builds.',
                             'Built in the app: the Settings link (entry.test.tsx “the log’s Settings link opens the escape settings in the app”, commit 5200a4996, read at ' + _APP157 + ').')
        if _id == 'settings-crew':
            _cap = _p157_rep(_cap, 'Not built yet, and what Engineering builds from the entry-crew-* frames: the Escapes row and the Reviewer backtest row and its page;',
                             'Built in the app from the entry-crew-* frames (CrewEntries.tsx, commit b1c0b019f, read at ' + _APP157 + '): the Escapes row and the Reviewer backtest row and its page;')
        if (_cap, _pic) != _o:
            _p157_changed[_id] = (_cap != _o[0], _pic != _o[1])
            SECTIONS[_k] = (_g, _id, _title, _cap, _pic)

    # ---- checks
    assert [s[1] for s in SECTIONS] == [s[1] for s in _P157_BEFORE] and len(SECTIONS) == len(_P157_BEFORE)
    for _a, _b in zip(_P157_BEFORE, SECTIONS):
        assert _a[:3] == _b[:3], ('pass157: group, id or title changed', _a[1])
        if _a[1] not in _p157_changed:
            assert _a == _b, ('pass157: an unlisted section changed', _a[1])
    _pics = sorted(i for i, (c, p) in _p157_changed.items() if p)
    assert len(_pics) == 23, ('pass157 picture count', len(_pics), _pics)
    for _s in SECTIONS:
        assert _CHIP not in _s[4], ('pass157: chip still in picture', _s[1])
        assert 'Triggers not built yet' not in _s[4] and 'Triggers are not built yet' not in _s[4], _s[1]

    class _Bal157(_HP157):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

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

    for _i in _p157_changed:
        _html = next(s[4] for s in SECTIONS if s[1] == _i)
        _b = _Bal157()
        _b.feed(_html)
        assert _b.bad == 0 and not _b.stack, ('pass157: unbalanced', _i, _b.bad, _b.stack[:3])
    print('crew pass 157: changed %d sections (%d pictures: %s), added 0; screens %d' % (len(_p157_changed), len(_pics), ', '.join(_pics), len(SECTIONS)))

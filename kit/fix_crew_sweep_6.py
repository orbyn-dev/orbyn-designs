"""Crew page: sweep 6 (2026-11-22). The lead's ruling after sweep 5: a Medium chip or row never sits on a path that risk.rs scores High.
risk.rs (crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), origin/main f5f046fa7) makes a diff High when a path has an auth, login, key, crypto, session, token ... word, or is CI, a migration, a dependency file or under .orbyn/.
Checked by compiling risk.rs unchanged in a scratch crate (is_ci copied from tier.rs): web/nav/redirect.ts, web/server/rate-limit.ts, web/feed.ts, web/app/shortcuts.ts and web/nav/links.ts score Medium, "ordinary feature work"; auth/login.ts, auth/session.ts, web/auth/login.ts and web/app/session.ts score High.
(1) the Medium rate-limit rows on auth/login.ts (web/auth/login.ts in the demoted-area frames) move to web/server/rate-limit.ts; the demoted area that shares the row moves with it (web/auth to web/server) in the two frames that carry the area marker on that row (risk-demoted, review-demoted) and in the two escape dialogs behind a Review queue (escape-create-check-tooling, escape-report);
(2) "N more Medium changes · auth/, web/" becomes "web/, api/" (the counts do not change);
(3) the overdue Medium row "Move session helpers to auth/session.ts" becomes "Move link helpers to web/nav/links.ts"; the four escape frames that show the other "Move session helpers to auth/session.ts" merge (a codex merge of 3 Nov, 3be5a02) as "Medium risk" now say "High risk": the path is the story of the escape log and stays, so the tier is what changes.
Executed by crew.py (exec in its namespace, last, after fix_crew_sweep_5.py), so it edits SECTIONS: the caption (field 'd') and/or the stage (field 's') of the sections below. crew.py rebuilds the page from its sources on every run, so this is idempotent by
construction; every edit asserts how many places it changes, and the section ids (in order), every group, every title, every field that is not edited and the section count are asserted unchanged.
Run alone: python3 kit/fix_crew_sweep_6.py
"""
import os as _s6_os

if 'SECTIONS' not in globals():
    import runpy as _s6_runpy
    _s6_runpy.run_path(_s6_os.path.join(_s6_os.path.dirname(_s6_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_S6_RISK = 'crates/orbyn-core/src/crew/autopilot/merge/risk.rs'
_S6_LIMIT = ('The rate-limit row changes web/server/rate-limit.ts, a plain source path: ' + _S6_RISK + ' score() has no rule that fires for it (no sensitive word in the path, 2 files and 31 lines are not large, no hot revert rate), so it is Medium, '
             '“ordinary feature work” (lines 334-338); the old path auth/login.ts would have been High (“it touches auth, keys or crypto”).')
_S6_OVERDUE = ('The overdue Medium row changes web/nav/links.ts, a plain source path that score() does not raise (' + _S6_RISK + ' lines 334-338, ordinary feature work); the old title named auth/session.ts, which would have been High.')
_S6_ESCAPE = ('The merge under the escape is High risk, not Medium: it changes auth/session.ts, and ' + _S6_RISK + ' score() makes a path with an auth or session word High (“it touches auth, keys or crypto”). '
              'Under Full a High change merges by itself, so the story holds.')
_S6_AREA = ' The area of the Medium row is web/server, the first two folders of its path (area_of in risk.rs); web/auth cannot hold a Medium row, because every path under it has an auth word.'

_S6_OLD_LIMIT = 'crew/login-limit · auth/login.ts'
_S6_NEW_LIMIT = 'crew/login-limit · web/server/rate-limit.ts'
_S6_OLD_LIMIT_W = 'crew/login-limit · web/auth/login.ts'
_S6_NEW_LIMIT_W = 'crew/login-limit · web/server/rate-limit.ts'

_S6_EDITS = []


def _s6(sid, fld, old, new, count=1):
    _S6_EDITS.append((sid, fld, old, new, count))


# ======================================================================================================== (1) the rate-limit rows
for _sid in ('review-queue', 'review-narrow-window', 'capacity-over', 'capacity-resumed'):
    _s6(_sid, 's', _S6_OLD_LIMIT, _S6_NEW_LIMIT)
_s6('review-queue', 'd', 'would have been High (“it touches auth, keys or crypto”).', 'would have been High (“it touches auth, keys or crypto”). ' + _S6_LIMIT)
_s6('review-narrow-window', 'd', 'the actions kept on the card.', 'the actions kept on the card. ' + _S6_LIMIT)
_s6('capacity-over', 'd', 'is not connected to this app yet”).', 'is not connected to this app yet”). ' + _S6_LIMIT)
_s6('capacity-resumed', 'd', 'nothing on it is measured or stored.', 'nothing on it is measured or stored. ' + _S6_LIMIT)

# the demoted-area frames: the row and its area marker move together
_s6('risk-demoted', 's', '<span>web/auth/login.ts (an auth path)</span><span class="rtag">Raises risk</span>', '<span>web/server/rate-limit.ts</span><span class="rtag lo">No effect</span>')
_s6('risk-demoted', 's', 'web/auth', 'web/server', 4)
_s6('risk-demoted', 'd', 'web/auth', 'web/server', 2)
_s6('review-demoted', 's', _S6_OLD_LIMIT_W, _S6_NEW_LIMIT_W)
_s6('review-demoted', 's', 'web/auth', 'web/server', 3)
_s6('review-demoted', 'd', 'web/auth', 'web/server', 1)
for _sid in ('escape-create-check-tooling', 'escape-report'):
    _s6(_sid, 's', _S6_OLD_LIMIT_W, _S6_NEW_LIMIT_W)
    _s6(_sid, 's', 'web/auth is on On', 'web/server is on On')
    _s6(_sid, 'd', 'are examples.', 'are examples. ' + _S6_LIMIT + _S6_AREA)
_s6('risk-demoted', 'd', 'counted from 10 merges).', 'counted from 10 merges). ' + _S6_LIMIT + _S6_AREA)
_s6('review-demoted', 'd', 'Engineering sets.', 'Engineering sets. ' + _S6_LIMIT + _S6_AREA + ' The other Autopilot-by-area frames keep web/auth as the sample demoted area: they speak of High diffs, which that area does hold.')

# ======================================================================================================== (2) the "N more Medium changes" lines
_s6('capacity-over', 's', 'between 09:40 and 13:55 · auth/, web/', 'between 09:40 and 13:55 · web/, api/')
_s6('capacity-resumed', 's', 'between 09:40 and 11:20 · auth/, web/', 'between 09:40 and 11:20 · web/, api/')

# ======================================================================================================== (3) other Medium on a sensitive path
_s6('review-overdue', 's', 'Move session helpers to auth/session.ts', 'Move link helpers to web/nav/links.ts')
_s6('review-overdue', 's', 'crew/session-move', 'crew/links-move')
_s6('review-overdue', 'd', 'and the daily digest lists it.', 'and the daily digest lists it. ' + _S6_OVERDUE)
for _sid in ('escape-confirmed', 'escape-gap', 'escape-check-retry', 'escape-check-invalid'):
    _s6(_sid, 's', 'codex · Medium risk · 3be5a02', 'codex · High risk · 3be5a02')
_s6('escape-confirmed', 'd', 'Drawn as of Tue 3 Nov, 13:30.', 'Drawn as of Tue 3 Nov, 13:30. ' + _S6_ESCAPE)
_s6('escape-gap', 'd', 'Drawn on the confirmed escape of Tue 3 Nov, 13:30.', 'Drawn on the confirmed escape of Tue 3 Nov, 13:30. ' + _S6_ESCAPE)
_s6('escape-check-retry', 'd', 'Drawn over the failed check of Tue 3 Nov, 15:00.', 'Drawn over the failed check of Tue 3 Nov, 15:00. ' + _S6_ESCAPE)
_s6('escape-check-invalid', 'd', 'The frame is drawn as of Tue 3 Nov, 15:00.', 'The frame is drawn as of Tue 3 Nov, 15:00. ' + _S6_ESCAPE)

# ======================================================================================================== apply
_S6_EDITS = [e for e in _S6_EDITS if e is not None]
_S6_BEFORE = list(SECTIONS)
_S6_IDS = [r[1] for r in SECTIONS]
_S6_POS = {i: n for n, i in enumerate(_S6_IDS)}
assert len(_S6_IDS) == len(set(_S6_IDS)), 'duplicate section ids'
_S6_FIELD = {'d': 3, 's': 4}
_S6_DONE = {}
for _sid, _fld, _old, _new, _count in _S6_EDITS:
    assert _sid in _S6_POS, ('no section', _sid)
    _row = list(SECTIONS[_S6_POS[_sid]])
    _k = _S6_FIELD[_fld]
    _text = _row[_k]
    assert _text.count(_old) == _count, ('sweep 6', _sid, _fld, _text.count(_old), _old[:90])
    _row[_k] = _text.replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
        assert _row[_k].count('<span') == _row[_k].count('</span>'), _sid
    SECTIONS[_S6_POS[_sid]] = tuple(_row)
    _S6_DONE[(_sid, _fld)] = _S6_DONE.get((_sid, _fld), 0) + _count

_S6_EDITED = {(e[0], e[1]) for e in _S6_EDITS}
assert [r[1] for r in SECTIONS] == _S6_IDS and len(SECTIONS) == len(_S6_BEFORE)
for _a, _b in zip(_S6_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _S6_FIELD.items():
        if (_a[1], _fld) in _S6_EDITED:
            assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
# the retired claims are gone from the frames this pass owns
_S6_OWNED = {e[0] for e in _S6_EDITS}
for _r in SECTIONS:
    if _r[1] in _S6_OWNED:
        assert 'login-limit · auth/login.ts' not in _r[4] and 'login-limit · web/auth/login.ts' not in _r[4], ('old rate-limit path left', _r[1])
        assert 'Medium risk · 3be5a02' not in _r[4] and 'auth/, web/' not in _r[4] and 'session-move' not in _r[4], ('old sample left', _r[1])
assert 'web/auth' not in SECTIONS[_S6_POS['risk-demoted']][4] and 'web/auth' not in SECTIONS[_S6_POS['review-demoted']][4], 'web/auth left in a demoted-area frame'
print('crew sweep 6: changed %d fields in %d sections (%d stages)' % (len(_S6_DONE), len({s for s, f in _S6_DONE}), len({s for s, f in _S6_DONE if f == 's'})))

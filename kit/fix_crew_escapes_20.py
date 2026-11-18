"""Escape frames follow the built backend (Products Research, 2026-11-19; beta item 4k; read-only against orbyn-dev/orbyn-engineering origin/main).
Executed by crew.py (exec in its namespace, after fix_crew_built_17.py, before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the page
from its sources, every replacement asserts what it replaces and how many copies there are, and a frame already in SECTIONS is not added twice. Run `python3 kit/crew.py`,
or alone `python3 kit/fix_crew_escapes_20.py` (it then execs crew.py's namespace itself; a second run is a no-op).

Code read:
  docs/crew/escapes.md "As built" (PR 1 store and revert log, PR 2 person acts, PR 3 possible-escape scan, PR 4 create a check; decisions 1 to 4),
  crates/orbyn-contracts/src/crew_escapes.rs (EscapeRow, EscapeLog, EscapePossible, EscapeDetail, EscapeCheckRow, EscapeCheckProof, EscapeThresholds, the act bodies),
  crates/orbynd/src/routes/crew_escapes.rs (the routes: GET log, thresholds, possible, detail; POST mark, confirm, dismiss, gap, check, accept, retry, approve, withdraw),
  web/src/features/crew/escape (display-only Preview frames on sample data: not wired to the routes yet).

Built: states possible / confirmed / dismissed (the last two final, no undo), the four sources, the log with counts per engine (no rate), the possible list, the person's confirm / dismiss / mark / gap,
the check from propose to merged (propose, accept, approve the proof, retry, withdraw), the 5,000 / 20,000 limits (refused, pruning not built) and the unreadable error.
Planned (a pill, or a line saying so): the report (per week, engine, area, lane, rates, gap and check counts), the per-area counts route, editing the constants, a check for a tooling gap,
how found / the fix on a mark, the model and lane on a row, forge CI status, the Router and breaker reading escapes (decided: not in v1).
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_E20 = {}
_EIDS = ['escape-log', 'escape-possible', 'escape-create-check', 'escape-create-check-tooling', 'escape-report', 'escape-detail', 'escape-detail-tooling', 'escape-check-invalid',
         'escape-dashboard', 'escape-route-counts', 'escape-route-shifted', 'escape-settings', 'escape-empty', 'escape-low-sample', 'escape-error', 'escape-narrow-panel', 'escape-narrow-window']
assert [_s[1] for _s in SECTIONS if _s[1].startswith('escape-')] == _EIDS, [_s[1] for _s in SECTIONS if _s[1].startswith('escape-')]


def _e_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_escapes_20: no section', id_))


def _e_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


def _e_orig(id_):
    return SECTIONS[_e_idx(id_)][4]


def _e_sub(id_, old, new, count=1, where='s'):
    txt = _tb_get(id_, where)
    assert txt.count(old) == count, ('fix_crew_escapes_20', id_, where, old[:120], txt.count(old))
    _tb_put(id_, where, txt.replace(old, new))


# ---------------------------------------------------------------- what the original frames hold (read before any change)
_O_DETAIL = _e_orig('escape-detail')
_O_LOG = _e_orig('escape-log')
_O_PRE = _O_DETAIL[:_O_DETAIL.index('<div class="flcr"')]                       # stage, app, title bar, Crew page head and tabs
assert _O_PRE.count('<div class="cwpg"') == 1 and _O_PRE.endswith('</div>')
_O_APP = _re.search(r'<div class="app uni has-side collapsed" style="height:\d+px">', _O_PRE).group(0)
_O_FLCR = _re.search(r'<div class="flcr"[^>]*>', _O_DETAIL).group(0)
_O_T14PG = _re.search(r'<div class="t14pg"[^>]*>', _O_DETAIL).group(0)
_O_T14TWO = _re.search(r'<div class="t14two"[^>]*>', _O_DETAIL).group(0)
_O_T14TL = _re.search(r'<div class="t14tl[^"]*"[^>]*>', _O_DETAIL).group(0)
_O_T14COL = _re.search(r'<div class="t14col"[^>]*>', _O_DETAIL).group(0)
_O_TLH = _re.search(r'<div class="h"><b[^>]*>Timeline</b>.*?</div>', _O_DETAIL, _re.S).group(0)
_O_T10HD = _re.search(r'<div class="t10hd">.*?</div>(?=<span class="t10f")', _O_LOG, _re.S).group(0)          # the log's head: title, tags, project, window
assert _O_T10HD.count('orbyn-engineering') == 1
_O_ASOF = _re.search(r'<span class="t10f"[^>]*>As of Sat 7 Nov 2026, 17:00</span>', _O_LOG).group(0)
_O_APTB = _re.search(r'<div class="aptb"[^>]*>', _O_LOG).group(0)
_O_CHIP_END = '</div></main></div></div></div>'
_RIGHT = '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>'
_E_STAGE_END = '</div></main></div></div></div>'
_O_OV = _re.search(r'<div class="cwov"[^>]*>', _e_orig('escape-create-check')).group(0)
_O_OVIN = _re.search(r'<div class="cwov"[^>]*>(<div[^>]*>)<div class="cwdlg"[^>]*>', _e_orig('escape-create-check'))
_O_OV_OPEN = _O_OVIN.group(0)[:-len(_re.search(r'<div class="cwdlg"[^>]*>', _O_OVIN.group(0)).group(0))]
_O_DLG = _re.search(r'<div class="cwdlg"[^>]*>', _e_orig('escape-create-check')).group(0)
_O_DLGRA = _re.search(r'<div class="ra"[^>]*>', _e_orig('escape-create-check')).group(0)
_O_FKV = _re.search(r'<div class="fkv"[^>]*>', _O_LOG).group(0)
_O_FBX = _re.search(r'<div class="fbx"[^>]*>', _O_LOG).group(0)
_O_H5 = _re.search(r'<h5 class="t10h5"[^>]*>', _O_LOG).group(0)

# ---------------------------------------------------------------- small pieces
_PL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">%s</span>')


def _pill(why, label='Planned'):
    return _PL % (why, label)


_P_REPORT = _pill('Planned: GET /api/crew/escapes/report (per week, engine, area and lane, rates, gap and check counts) is not built')
_P_COUNTS = _pill('Planned: GET /api/crew/escapes/counts (per engine for a task’s area) is not built')
_P_THRESH = _pill('Planned: the constants are read from this device; changing them (PUT /api/crew/escapes/thresholds) is not built')
_P_TOOLING = _pill('Planned: a created check only adds test files in v1; a tooling gap is logged with no proposal')
_P_FORGE = _pill('Planned: v1 reads this device’s own repository checks only; a forge’s CI status is not read')
_P_UNDO = _pill('Planned: there is no undo in v1; confirmed and dismissed are final')
_P_PRUNE = _pill('Planned: pruning the oldest dismissed and possible escapes is not built; the writer refuses instead')
_P_MODEL = _pill('Planned: the merge does not record a model or a lane yet, so a row names the engine and the area only')
_P_MODEL_L = _pill('Planned: the merge does not record a model or a lane yet, so a row names the engine and the area only', 'Model: Planned')
_P_FOUND = _pill('Planned: a mark keeps one reason of at most 200 characters, not this field')


def _chip(txt, kind=''):
    return '<span class="apchip %s">%s</span>' % (kind, txt)


def _c_possible():
    return _chip('Possible escape')


def _c_confirmed():
    return _chip('Confirmed escape', 'no')


def _c_dismissed():
    return _chip('Dismissed')


def _c_gap(g):
    return _chip({'test': 'Test gap', 'tooling': 'Tooling gap', None: 'Gap not set'}[g])


def _st(kind, txt, spin=False):
    return '<span class="st %s">%s%s</span>' % (kind, '<i class="spin" aria-label="Working"></i>' if spin else ('<i class="sd"></i>' if kind != 'ok' else ''), txt)


def _kv(rows):
    return _O_FKV + ''.join('<span>%s</span><b>%s</b>' % (k, v) for k, v in rows) + '</div>'


def _fbx(h6, inner, cls=''):
    return (_O_FBX.replace('class="fbx"', 'class="fbx %s"' % cls) if cls else _O_FBX) + ('<h6>%s</h6>' % h6 if h6 else '') + inner + '</div>'


def _tl(items):
    out = _O_T14TL + _O_TLH
    for t, ic, ti, sm, am in items:
        out += '<div class="%s"><span class="t">%s</span><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><span><b>%s</b><small>%s</small></span></div>' % ('am' if am else '', t, ic, ti, sm)
    return out + '</div>'


def _app_h(s, h):
    assert s.count(_O_APP) == 1
    return s.replace(_O_APP, '<div class="app uni has-side collapsed" style="height:%dpx">' % h)


def _page(body, h, crumb=None):
    """the Crew page with its tabs, then Dashboard > Escape log (> crumb), then `body` (a t14pg block)"""
    cr = _O_FLCR + '<span>Dashboard</span>' + _RIGHT
    cr += ('<span>Escape log</span>' + _RIGHT + '<b>%s</b>' % crumb) if crumb else '<b>Escape log</b>'
    cr += '</div>'
    return _app_h(_O_PRE, h) + cr + body + '</div>' + _E_STAGE_END


def _dlg(inner, ra):
    return _O_OV_OPEN + _O_DLG + inner + _O_DLGRA + ra + '</div></div></div></div>'


# ---------------------------------------------------------------- the sample escapes (one story across the frames)
# E1 Rename the legacy returnTo helper   9be4410  Sat 7 Nov 12:10  claude  web/auth   revert (Crew)   confirmed, test gap, check merged
# E2 Use next in the auth redirect       c7f20b9  Sat 7 Nov 14:32  claude  web/auth   marked by you   confirmed, tooling gap, no check (v1)
# E3 Move session helpers to auth/...    3be5a02  Tue 3 Nov 09:40  codex   web/auth   revert (you)    confirmed, test gap, check failed (passes on both)
# E4 Add a keyboard shortcut ...         d41a7c2  Sat 31 Oct 10:20 codex   web/app    follow-up fix   possible
# E5 Update the login docs               5a90e1b  Sat 7 Nov 14:12  claude  docs/guides post-merge check dismissed
# E6 Rename the session cookie constant  b72f3d0  Mon 2 Nov 16:05  claude  web/auth   post-merge check possible
# Log window 60 days: 38 merges; 3 confirmed, 2 possible, 1 dismissed. claude 21 merges: 2 / 1 / 1. codex 12: 1 / 1 / 0. opencode 5: 0 / 0 / 0 (low sample).
_ROWS = {
    'E1': ('Sat 7 Nov, 15:34', 'Reverted by Crew · merged 12:10', 'Rename the legacy returnTo helper', 'Old returnTo links stopped redirecting', 'confirmed', 'Confirmed by you, 15:40', 'test', 'claude', 'web/auth'),
    'E2': ('Sat 7 Nov, 15:20', 'Marked by you · not reverted · merged 14:32', 'Use next in the auth redirect', 'The legacy login route lost its rate limit', 'confirmed', 'Confirmed by your mark', 'tooling', 'claude', 'web/auth'),
    'E5': ('Sat 7 Nov, 14:50', 'Check failed after the merge · merged 14:12', 'Update the login docs', 'A repository check failed on this device; the merge was not reverted', 'dismissed', 'Dismissed by you, 15:50', None, 'claude', 'docs/guides'),
    'E3': ('Tue 3 Nov, 13:15', 'Reverted by you · merged 09:40', 'Move session helpers to auth/session.ts', 'People were asked to sign in again after a session refresh', 'confirmed', 'Confirmed by you, 13:20', 'test', 'codex', 'web/auth'),
    'E6': ('Mon 2 Nov, 16:40', 'Check failed after the merge · merged 16:05', 'Rename the session cookie constant', 'A repository check failed on this device; the merge was not reverted', 'possible', 'Waiting for you', None, 'claude', 'web/auth'),
    'E4': ('Mon 2 Nov, 11:55', 'Later fix on the same lines · merged Sat 31 Oct, 10:20', 'Add a keyboard shortcut to the web client', 'A later commit, “Fix the shortcut opening twice”, changes a line this merge added', 'possible', 'Waiting for you', None, 'codex', 'web/app'),
}
_CHIPF = {'possible': _c_possible, 'confirmed': _c_confirmed, 'dismissed': _c_dismissed}
_COLS = 'grid-template-columns:minmax(0,.9fr) minmax(0,1.7fr) minmax(0,1.1fr) minmax(0,.7fr) minmax(0,1fr)'


def _table(keys):
    out = _O_APTB.replace(_re.search(r'grid-template-columns:[^"]*', _O_APTB).group(0), _COLS)
    out += ''.join('<div class="h">%s</div>' % h for h in ('When found', 'What escaped', 'State', 'Gap', 'Counts against'))
    for k in keys:
        when, src, title, why, state, dec, gap, eng, area = _ROWS[k]
        out += ('<div><b>%s</b><small>%s</small></div><div><b>%s</b><small>%s</small></div><div>%s<small>%s</small></div><div>%s</div><div><b>%s</b><small>%s</small></div>'
                % (when, src, title, why, _CHIPF[state](), dec, _c_gap(gap) if gap else '<small>Not set</small>', eng, area))
    return out + '</div>'


def _tiles(conf, pos, dis, merges, engines, low=False):
    t = '<div class="t10g">'
    t += ('<div class="t10c"><span class="t10l">Escapes</span><span class="t10b">%s<small>confirmed</small></span><span class="t10s">%s possible · %s dismissed, counted apart and never added</span>'
          '<span class="t10f">of %s merges · last 60 days%s · Rate: Not measured%s</span></div>' % (conf, pos, dis, merges, ' · low sample' if low else '', _P_REPORT))
    t += ('<div class="t10c"><span class="t10l">Why it got through</span><span class="t10b">Not measured</span><span class="t10s">test gaps and tooling gaps%s</span>'
          '<span class="t10f">The counts come with the report. Each escape’s own gap is in the table.</span></div>' % _P_REPORT)
    t += ('<div class="t10c"><span class="t10l">Checks from escapes</span><span class="t10b">Not measured</span><span class="t10s">checks added, being written and failed%s</span>'
          '<span class="t10f">The counts come with the report. A check’s state is on the escape.</span></div>' % _P_REPORT)
    t += '<div class="t10c"><span class="t10l">Counted against</span><span class="t10b">Per engine</span><span class="t10s">confirmed · possible · dismissed, of the engine’s merges</span><div class="t10e">'
    for e, c, p, d, m in engines:
        t += '<span><i>%s</i><b>%s · %s · %s of %s%s</b></span>' % (e, c, p, d, '{:,}'.format(m), ' · low sample' if m < 10 else '')
    t += '</div><span class="t10f">Last 60 days · a rate needs 10 merges</span></div></div>'
    return t


_ENG = [('claude', 2, 1, 1, 21), ('codex', 1, 1, 0, 12), ('opencode', 0, 0, 0, 5)]
_WHAT_COUNTS = _fbx('What counts as an escape', _kv([
    ('A possible escape', 'Found by Crew and never confirmed by itself: a revert (at once), a later fix on a line the merge added, or a repository check that failed on this device after the merge. A forge’s CI status is not read%s. It is not counted until you confirm it' % _P_FORGE),
    ('A confirmed escape', 'You confirmed a possible escape, or you marked the merge. It is final: there is no undo in v1%s' % _P_UNDO),
    ('Dismissed', 'You said it is not an escape. It is not counted and not offered again. It is final too'),
    ('A rate', 'None in v1: the log counts. A rate comes with the report%s, from 10 merges, and counts confirmed escapes only; possible ones stay apart' % _P_REPORT),
    ('What it feeds', 'Nothing yet: confirmed escapes feed neither the circuit breaker nor the Router'),
]))


def _log_page(project, body_mid, h, banner='', asof=True, cnt_note=''):
    head = _O_T10HD.replace('orbyn-engineering', project)
    b = _O_T14PG + head + (_O_ASOF if asof else '') + banner + body_mid + '</div>'
    return _page(b, h)


def _banner(kind, ic, txt, acts=''):
    return '<div class="cwbn %s"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><span>%s</span>%s</div>' % (kind, ic, txt, ('<span class="acts">%s</span>' % acts) if acts else '')


def _set(id_, title, desc, s):
    _tb_put(id_, 't', title)
    _tb_put(id_, 'd', desc)
    _tb_put(id_, 's', s)
    _E20.setdefault('changed', []).append(id_)


def _new_after(anchor, id_, title, desc, s):
    if _e_has(id_):
        return
    k = _e_idx(anchor) + 1
    SECTIONS.insert(k, ('26. Escape flywheel', id_, title, desc, s))
    _E20.setdefault('new', []).append(id_)


# ======================================================================= escape-log
_LOG_ROWS = ['E1', 'E2', 'E5', 'E3', 'E6', 'E4']
_set('escape-log', 'Escape log: what got past review, and what Crew is not sure of',
     'The log reads GET /api/crew/escapes. Every row is one escape of one merge, with its state: Possible escape (found, not counted), Confirmed escape (you confirmed it or marked the merge) or Dismissed (not an escape). '
     'The tiles count them separately and never add them: here 3 confirmed, 2 possible and 1 dismissed, of 38 merges in the window (30, 60 or 90 days). Per engine it shows the same three counts and the merges they rest on; an engine under 10 merges says low sample. '
     'There is no rate: the log carries none. The rate, the gap counts, the check counts and the weekly bars come with the report, which is Planned (a pill on each). A row says where it was found (a revert, your mark, a later fix on the same lines, a repository check that failed after the merge) and is not about a check: the check is read on the escape’s own page. '
     'The model is not drawn: the merge does not record one yet. The log is read only here; the person’s acts are on the escape and on the Review queue. Built: the log and its counts. Planned: the report figures. '
     'Backtest and rate count confirmed escapes only; possible ones are shown apart. Sample data: engines, areas, merges, dates and counts are examples.',
     _log_page('orbyn-engineering', _tiles(3, 2, 1, 38, _ENG) + _O_H5 + 'The escapes<span class="t10r">6 in the last 60 days</span></h5>' + _table(_LOG_ROWS) + _WHAT_COUNTS, 1170))

# ======================================================================= escape-possible
def _poss_card(title, state_chip, srcchip, meta, why, ifyes, ifno):
    return (_O_FBX + '<div class="t14r"><b>%s</b>%s%s</div><p>%s</p>' % (title, _c_possible(), srcchip, meta)
            + _kv([('Why this one', why), ('If you confirm', ifyes), ('If you dismiss', ifno)])
            + '<div class="t14r"><span class="btn">Confirm</span><span class="ghost">Dismiss</span><span class="ghost">Open the merge</span></div></div>')


_poss_body = (_O_T14PG + _O_T10HD + '<div class="cwbn"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span><b>2 possible escapes.</b> Crew is not sure. They aren’t counted unless you confirm them.</span></div>'
              + _poss_card('Add a keyboard shortcut to the web client', None, _chip('Later fix on the same lines'),
                           'Merged Sat 31 Oct, 10:20 · codex · web/app · found Mon 2 Nov, 11:55',
                           'A later commit, “Fix the shortcut opening twice” (Mon 2 Nov, 11:40), changes a line this merge added. Crew reads this from git on this device. It may be ordinary follow-up work',
                           'It becomes a confirmed escape and counts against codex · web/app. You can then set its gap and ask Crew to propose a check',
                           'Nothing is counted and this merge is not offered again. There is no undo in v1')
              + _poss_card('Rename the session cookie constant', None, _chip('Check failed after the merge'),
                           'Merged Mon 2 Nov, 16:05 · claude · web/auth · found Mon 2 Nov, 16:40',
                           'A repository check failed on this device after the merge, and the merge was not reverted. A flaky check, a later merge’s failure or a broken environment can cause this. A forge’s CI status is not read%s' % _P_FORGE,
                           'It becomes a confirmed escape and counts against claude · web/auth',
                           'Nothing is counted and this merge is not offered again')
              + _O_H5 + 'Confirmed escapes<span class="t10r">3 in the last 60 days</span></h5>' + _table(['E1', 'E2', 'E3']) + '</div>')
_set('escape-possible', 'Escape log: later changes that may be escapes',
     'GET /api/crew/escapes/possible lists what Crew’s scan found and nobody has decided, newest first. Each card says why in one sentence and offers two acts: Confirm (it becomes a confirmed escape and is counted) and Dismiss (it is not counted and the merge is not offered again). '
     'Both are final in v1 and ask for no reason (a short note, at most 200 characters, is kept in the audit row). This is a question, not a failure, so it is neutral and blocks nothing. '
     'The scan looks for three signals: a revert made outside the crew, a later “fix” commit on a line the merge added (within 14 days), and a repository check that failed on this device after the merge (a forge’s CI status is Planned). A GET never runs the scan and never writes. '
     'Two cards are drawn: a later fix, and a failed check. The confirmed escapes stay below. Built: the list, Confirm and Dismiss. Sample data: engines, areas, merges, dates and counts are examples.',
     _page(_poss_body, 940))


# ======================================================================= helpers for the escape page and its check
_ROWS['E7'] = ('Sat 7 Nov, 10:15', 'Marked by you · not reverted · merged Fri 6 Nov, 16:40', 'Update the calendar feed token', 'The old feed token still worked after it was replaced', 'confirmed', 'Confirmed by your mark', 'test', 'claude', 'web/feed')
_HEX40 = '4f1c9a07d3be5a6c218e0b97f5d2a43c6e81b09d'
_HEX64 = 'b3a7f0c95e1d482a6f07c3d9e8b15a4720c6d8f3e91b5a07c4d2f86e30a1b97c'
assert len(_HEX40) == 40 and len(_HEX64) == 64 and _re.fullmatch(r'[0-9a-f]+', _HEX40 + _HEX64)
_MONO = '<span style="font-family:var(--mono);font-size:11px;word-break:break-all;line-height:1.5">%s</span>'
_E1_PATH = 'tests/auth/return-to.test.ts'
_E1_ASSERTS = 'An old returnTo link still redirects to its path'
_E1_RUN = 'npm test -- tests/auth/return-to.test.ts'
_E3_PATH = 'tests/auth/session.test.ts'
_E3_ASSERTS = 'An expired session refreshes without a new sign-in'
_E3_RUN = 'npm test -- tests/auth/session.test.ts'


def _resize(s, h):
    return _re.sub(r'(<div class="app uni has-side collapsed" style="height:)\d+(px">)', lambda m: m.group(1) + str(h) + m.group(2), s, count=1)


def _detail(title, chips, acts, tl, cols, h, dlg='', as_of=''):
    body = (_O_T14PG + '<div class="t10hd"><b>%s</b>%s<span class="t10sp">%s</span></div>' % (title, chips, acts)
            + (('<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">%s</span>' % as_of) if as_of else '')
            + _O_T14TWO + _tl(tl) + _O_T14COL + cols + '</div></div></div>')
    return _page(body + dlg, h, crumb=title)


def _against(eng, area, line, model=True):
    return _fbx('Counted against', _kv([
        ('Engine', eng), ('Model', 'Not recorded' + _P_MODEL), ('Area', area), ('This engine, last 60 days', line),
        ('In %s, by this engine' % area, 'Not measured' + _P_COUNTS)]))


def _used():
    return _fbx('Where the count is used', '<p>Nowhere in v1: confirmed escapes feed neither the circuit breaker nor the Router. Autopilot by area counts merges and reverts, not escapes.</p>'
                '<div class="t13row" style="margin-top:8px"><span class="ghost">Open Autopilot by area</span></div>')


_AG_CL = '2 confirmed · 1 possible · 1 dismissed, of 21 merges'
_AG_CX = '1 confirmed · 1 possible · 0 dismissed, of 12 merges'


def _check_kv(state, path, asserts, run, fix, extra=()):
    return _kv([('State', state), ('New test file', path), ('It asserts', asserts), ('How it runs', _MONO % run), ('Must pass on', fix)] + list(extra))


_FIX1 = 'e41a9c0, the revert Crew recorded'
_PROOF_RULE = 'It must fail on 9be4410 (the escaped merge) and pass on e41a9c0. If it passes on both, the check is marked failed and you decide'
_TL_E1 = [
    ('Sat 7 Nov, 12:10', 'git', 'Merged to main', 'Rename the legacy returnTo helper · claude · Medium risk · reviewed by 2 lanes, 2 vendors · 9be4410', False),
    ('15:34', 'restore', 'Detected: a revert', 'Crew reverted this merge after main broke (cause revert:e41a9c0). It is a possible escape at once and is not counted yet.', False),
    ('15:40', 'ok', 'Confirmed by you', 'It now counts as a confirmed escape against claude · web/auth. Final: there is no undo in v1.', False),
    ('15:41', 'tree', 'Gap set: test gap', 'You set it. A plain input and output that a test could have caught.', False),
]
_TL_E1_PROPOSED = _TL_E1 + [('15:50', 'check2', 'Check proposed', 'You asked for %s. Nothing runs until you accept it.' % _E1_PATH, False)]
_TL_E1_PROVEN = _TL_E1_PROPOSED + [('16:05', 'check2', 'Check proven', 'It fails on 9be4410 and passes on e41a9c0. It went to the merge queue like any change.', False)]
_TL_E1_MERGED = _TL_E1_PROVEN + [('16:22', 'ok', 'Check merged', 'You reviewed and merged the pull request through the merge queue (cause core:task 5d1c). It runs before every merge.', False)]
_C_E1 = _c_confirmed() + _chip('Reverted by Crew') + _c_gap('test')
_C_E3 = _c_confirmed() + _chip('Reverted by you') + _c_gap('test')
_ACT_GAP = '<span class="ghost">Set the gap…</span>'
_FALLBACK = ''

# ======================================================================= escape-detail (merged check)
_set('escape-detail', 'An escape in detail: confirmed, a test gap, its check merged',
     'GET /api/crew/escapes/{id} gives the escape, its trail (at most 100 rows, oldest first, with a truncated flag) and its check. The header names the state (Confirmed escape), where it came from and the gap. '
     'The timeline is the trail: Detected (a revert, by Crew), Confirmed (by you), the gap you set, Check proposed, Check proven and Check merged. Merged is final. The check box shows what was added: one new test file, what it asserts, the command that ran it, the commit it had to pass on and the proof (two commits, two answers: it failed on the escaped merge, it passed on the fix). '
     'Only “Set the gap…” is offered here: a confirmed escape cannot be dismissed or un-confirmed in v1%s. The counts against: the engine and the area; the model is not recorded yet%s; the per-area count is Planned%s. '
     'Built: the whole page. Sample data: engines, areas, merges, dates and counts are examples.' % (_P_UNDO, _P_MODEL, _P_COUNTS),
     _detail('Rename the legacy returnTo helper', _C_E1 + _chip('Check merged', 'ok'), _ACT_GAP, _TL_E1_MERGED,
             _fbx('The check', _check_kv(_chip('Merged', 'ok'), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1,
                                         [('Proof', 'Fails on 9be4410: yes · Passes on e41a9c0: yes'), ('Attempts', '1')]))
             + _against('claude', 'web/auth', _AG_CL) + _used(), 740))

# ======================================================================= escape-detail-tooling (marked by you, tooling gap, no check)
_TL_E2 = [
    ('Sat 7 Nov, 14:32', 'git', 'Merged to main', 'Use next in the auth redirect · claude · Medium risk · reviewed by 2 lanes, 2 vendors · c7f20b9', False),
    ('15:20', 'eye', 'Detected: you marked it', 'From the merge’s menu in the Review queue. The escape was not reverted.', False),
    ('15:20', 'ok', 'Confirmed by your mark', 'Your mark is the confirm: it was confirmed at once and counts against claude · web/auth.', False),
    ('15:48', 'tree', 'Gap set: tooling gap', 'You set it. A missing limit shows up under real traffic, so no cheap test could catch it.', False),
]
_set('escape-detail-tooling', 'An escape in detail: marked by you, a tooling gap, no check',
     'An escape you marked on a merge that was not reverted. The mark is the confirm, so it is confirmed at once (Detected and Confirmed share one minute). The gap is a tooling gap: no cheap test could catch it. '
     'In v1 a created check only adds test files, so Crew proposes no check for a tooling gap: the escape stays in the log as a tooling gap and the repo rule is yours to add. A check for a tooling gap is Planned. '
     'The old frame showed such a check “being proposed”; the code refuses it, so it is gone. If you set the gap to test gap, the check box offers “Propose a check”. Counts and where they are used are as on the other escape pages. '
     'Built: the page and its trail. Planned: a check for a tooling gap. Sample data: engines, areas, merges, dates and counts are examples.',
     _detail('Use next in the auth redirect', _c_confirmed() + _chip('Marked by you · not reverted') + _c_gap('tooling'), _ACT_GAP, _TL_E2,
             _fbx('Why a test can’t help', '<p>Whether a limit is missing shows up under real traffic, and a test that sends that traffic would be slow and flaky. In v1 a created check only adds test files, so no check is proposed for a tooling gap. It is listed here so you can see where a test can’t help.</p>')
             + _fbx('The check' + _P_TOOLING, _kv([('State', 'None'), ('What it would be', 'Every login route is in the rate-limit inventory: a repo rule or tool step'),
                                                  ('Not built', 'A created check never edits .orbyn/crew.json or any policy file. Add the rule yourself.')]))
             + _against('claude', 'web/auth', _AG_CL) + _used(), 790))

# ======================================================================= escape-check-invalid (failed: passes on both)
_TL_E3 = [
    ('Tue 3 Nov, 09:40', 'git', 'Merged to main', 'Move session helpers to auth/session.ts · codex · Medium risk · 3be5a02', False),
    ('13:15', 'restore', 'Detected: a revert', 'You reverted this merge (cause revert:8e21d47). It is a possible escape at once and is not counted yet.', False),
    ('13:20', 'ok', 'Confirmed by you', 'It now counts as a confirmed escape against codex · web/auth.', False),
    ('13:40', 'tree', 'Gap set: test gap', 'You set it. A plain input and output that a test could have caught.', False),
    ('14:20', 'check2', 'Check proposed', 'You asked for %s and accepted it: a worker wrote it.' % _E3_PATH, False),
]
_TL_E3_FAILED = _TL_E3 + [('14:50', 'alert', 'Check failed', 'The proof ran it on 3be5a02 and on 8e21d47. It passed on both, so it would not have caught this.', True)]
_E3_FAILED_BOX = _fbx('The check did not prove itself',
                      '<p>A check is added only when it fails on the escaped merge and passes on the fix. This one passes on the escaped merge too, so it is marked failed: adding it would give false comfort. Nothing was merged.</p>'
                      '<div><span class="btn">Retry</span><span class="ghost">Withdraw</span></div>'
                      '<p style="margin-top:8px">Retry sends it back to Proposed for a new round and starts nothing: you accept again. Withdraw ends it; you can propose again later.</p>', 'amber')
_E3_TRIED = _fbx('What was tried', _kv([('New test file', _E3_PATH), ('How it ran', _MONO % _E3_RUN), ('On 3be5a02 (escaped merge)', 'Passed · it had to fail'), ('On 8e21d47 (the revert)', 'Passed'), ('Proof', 'Fails on the escape: no · Passes on the fix: yes'), ('Attempts', '1')]))
_E3_STILL = _fbx('Still recorded', '<p>The escape stays confirmed, against codex · web/auth, while you decide. A failed check changes no count.</p>')
_set('escape-check-invalid', 'An escape whose check failed: it passes on the escaped merge too',
     'A check must fail on the escaped merge and pass on the fix. When the test the worker wrote passes on both, the proof says so and the check goes to failed; it is never added. The amber box asks what you want: Retry (back to Proposed for a new round; it starts nothing, you accept again) or Withdraw. '
     'The same state covers a worker that stopped, a diff that was not exactly the one proposed test file, a proof that did not hold the other way round, and a command that could not run. The proof stores two commits and two answers, never output. '
     'The escape itself stays confirmed. “Set the gap…” is still there: you may call it a tooling gap, which has no proposal in v1%s. Built: the page, Retry and Withdraw. '
     'Sample data: engines, areas, merges, dates and counts are examples. The frame is drawn as of Tue 3 Nov, 15:00.' % _P_TOOLING,
     _detail('Move session helpers to auth/session.ts', _C_E3 + _st('warn', 'Check failed'), _ACT_GAP, _TL_E3_FAILED, _E3_FAILED_BOX + _E3_TRIED + _E3_STILL, 750, as_of='As of Tue 3 Nov 2026, 15:00'))

# ======================================================================= new: escape-confirmed (no check yet) and escape-dismissed
_TL_E3_CONF = _TL_E3[:3]
_new_after('escape-possible', 'escape-confirmed', 'A confirmed escape: no check yet, the gap not set',
           'Straight after you confirm a possible escape: state Confirmed escape, gap not set. Crew has not asked anything; the page offers the two things the code has: “Set the gap…” (test gap or tooling gap) and “Propose a check” (allowed for a confirmed escape with a test gap or no gap yet). '
           'The escape is counted now, against codex · web/auth, and counts apart from possible ones. Confirmed is final: nothing here un-confirms it%s. A possible escape would show Confirm and Dismiss in the same place. '
           'Built: the page, Set the gap and Propose a check. Sample data: engines, areas, merges, dates and counts are examples. Drawn as of Tue 3 Nov, 13:30.' % _P_UNDO,
           _detail('Move session helpers to auth/session.ts', _c_confirmed() + _chip('Reverted by you') + _c_gap(None), _ACT_GAP, _TL_E3_CONF,
                   _fbx('The check', _kv([('State', 'None yet'), ('Allowed when', 'The escape is confirmed and its gap is a test gap, or not set yet'), ('What it adds', 'One new test file. Never a policy file or .orbyn/crew.json')])
                        + '<div class="t13row" style="margin-top:8px"><span class="btn">Propose a check</span></div>')
                   + _against('codex', 'web/auth', _AG_CX) + _used(), 730, as_of='As of Tue 3 Nov 2026, 13:30'))

_TL_E5 = [
    ('Sat 7 Nov, 14:12', 'git', 'Merged to main', 'Update the login docs · claude · Low risk · reviewed by 2 lanes, 1 vendor · 5a90e1b', False),
    ('14:50', 'eye', 'Detected: a check failed after the merge', 'A repository check failed on this device and the merge was not reverted (cause post_merge_check:5a90e1b). It was a possible escape.', False),
    ('15:50', 'x', 'Dismissed by you', 'Not an escape. Your note: flaky link check. Final: there is no undo in v1.', False),
]
_new_after('escape-confirmed', 'escape-dismissed', 'A dismissed escape: not counted, not offered again',
           'A possible escape you dismissed. The chip says Dismissed and no act is offered: a dismissed escape is final in v1%s, its gap cannot be set, it is not counted and the merge is never offered again (the scan skips any merge that has an escape in any state). '
           'The trail keeps who dismissed it and the note you gave (at most 200 characters, kept in the audit row). Why Crew thought so is kept too: a failed repository check on this device after the merge. A forge’s CI status is Planned%s. '
           'Built: the page. Sample data: engines, areas, merges, dates and counts are examples.' % (_P_UNDO, _P_FORGE),
           _detail('Update the login docs', _c_dismissed() + _chip('Check failed after the merge'), '', _TL_E5,
                   _fbx('Why Crew thought so', '<p>A repository check failed on this device after the merge, and the merge was not reverted. A flaky check, a later merge’s failure or a broken environment can cause this. A forge’s CI status is not read%s.</p>' % _P_FORGE)
                   + _fbx('Dismissed', _kv([('Counted', 'No: a dismissed escape is not an escape'), ('Offered again', 'No'), ('Gap', 'Can’t be set on a dismissed escape'), ('Undo', 'None in v1%s' % _P_UNDO)]))
                   + _fbx('Counted against', _kv([('Engine', 'claude'), ('Area', 'docs/guides'), ('Counts', 'None: this engine’s dismissed count is shown apart (1 of 21 merges)')])), 640))

# ======================================================================= new: escape-gap (dialog on the confirmed escape)
_GAP_DLG = _dlg('<h4>Set the gap</h4><p>What kind of gap was it? You can set it on a possible or a confirmed escape; Crew only suggests it. Not on a dismissed one.</p>'
                '<div class="fld2"><span>Kind of gap</span><div class="t14opt on"><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg><div><b>Test gap</b><small>A test can catch this: it is a plain input and output. Suggested by Crew. Allows a proposed check</small></div></div>'
                '<div class="t14opt"><span></span><div><b>Tooling gap</b><small>No cheap test could catch it. It is logged with no proposal in v1%s</small></div></div></div>'
                '<p>The change is recorded as “reclassified” in the trail with who set it. If the escape changed since you opened it (another window), Crew refuses and asks you to look again.</p>' % _P_TOOLING,
                '<span class="ghost">Cancel</span><span class="btn">Set the gap</span>')
_new_after('escape-dismissed', 'escape-gap', 'Set the gap on an escape: test gap or tooling gap',
           'The gap act on a confirmed (or possible) escape: two choices, Test gap (suggested) and Tooling gap. It writes the gap with “by you” and one “reclassified” row in the trail. A mismatch with what you saw is refused as stale; a dismissed escape refuses it. '
           'A tooling gap has no proposed check in v1%s. Built: the choice and its record. Sample data: engines, areas, merges, dates and counts are examples. Drawn on the confirmed escape of Tue 3 Nov, 13:30.' % _P_TOOLING,
           _detail('Move session helpers to auth/session.ts', _c_confirmed() + _chip('Reverted by you') + _c_gap(None), _ACT_GAP, _TL_E3_CONF,
                   _fbx('The check', _kv([('State', 'None yet')])) + _against('codex', 'web/auth', _AG_CX), 760, dlg=_GAP_DLG, as_of='As of Tue 3 Nov 2026, 13:30'))

# ======================================================================= new: the check, state by state
def _chk_page(title_chip_extra, tl, boxes, h, dlg='', as_of=''):
    return _detail('Rename the legacy returnTo helper', _C_E1 + title_chip_extra, _ACT_GAP, tl, boxes, h, dlg=dlg, as_of=as_of)


_BOX_AGAINST = _against('claude', 'web/auth', _AG_CL)
_ACC = '<div class="t13row" style="margin-top:8px"><span class="btn">Accept: start a worker</span><span class="ghost">Withdraw</span></div>'
_new_after('escape-detail-tooling', 'escape-check-proposed', 'A check proposed: waiting for you to accept',
           'After “Propose the check” the proposal is only a row: one new test file, what it asserts, the command that runs it and the commit it must pass on. Nothing has run and no task exists. '
           'Accept is the only act that starts a worker; it goes through the router like any crew task and no lane is removed or changed. Withdraw ends it. The proposal is read again when you accept: if the path, the assertion, the command or the commit changed meanwhile, Crew refuses as stale. '
           'Built: the proposal, Accept and Withdraw. Sample data: engines, areas, merges, dates and counts are examples. Drawn as of Sat 7 Nov, 15:51.',
           _chk_page(_chip('Check proposed'), _TL_E1_PROPOSED,
                     _fbx('The check', _check_kv(_chip('Proposed'), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1, [('Proof before it is added', _PROOF_RULE)]) + _ACC
                          + '<p style="margin-top:8px">Only a confirmed escape with a test gap can have a check. A tooling gap has no proposal%s.</p>' % _P_TOOLING) + _BOX_AGAINST, 740, as_of='As of Sat 7 Nov 2026, 15:51'))

_WRITE_ACT = '<div class="t13row" style="margin-top:8px"><span class="ghost">Withdraw</span></div>'
_new_after('escape-check-proposed', 'escape-check-writing', 'A check being written: a worker is on it',
           'After you accept, the check is Writing: a crew task (an ordinary worker, started like any other) writes the one test file. The page shows the task and the one act left, Withdraw, which cancels the worker. '
           'When the worker is done, Crew reads its committed change from git and the change must be exactly one added file, the proposed path; a second file, a modified one or a different path makes the check failed and the proof never runs. '
           'On a Mac the proof then runs under the worker’s sandbox profile with no network and writes only to its own scratch folder: no approval is needed. Anywhere the machine cannot confine it, the proof waits for your approval (next frame). '
           'Built. Sample data: engines, areas, merges, dates and counts are examples. Drawn as of Sat 7 Nov, 15:58.',
           _chk_page(_st('info', 'Check being written', spin=True), _TL_E1_PROPOSED,
                     _fbx('The check', _check_kv(_st('info', 'Writing', spin=True), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1,
                                                 [('Worker', 'Task 5d1c · codex · writing the test file'), ('Proof', 'Runs when the worker’s change is read: once on 9be4410, once on e41a9c0'),
                                                  ('Where it runs', 'On this Mac, in a sandbox: no network, writes only to its own scratch folder. No approval needed'), ('Attempts', '1')]) + _WRITE_ACT)
                     + _BOX_AGAINST, 810, as_of='As of Sat 7 Nov 2026, 15:58'))

_APPROVE_BOX = _fbx('Approve the proof',
                    '<p>This computer can’t confine the proof, so it would run with your own access. It runs only if you approve exactly this change. This is shown only where the proof can’t be confined.</p>'
                    + _kv([('Adds', '1 file: %s' % _E1_PATH), ('Commit', _MONO % _HEX40), ('Hash (SHA-256)', _MONO % _HEX64),
                           ('Then it runs', _MONO % _E1_RUN), ('On', '9be4410 (must fail) and e41a9c0 (must pass), each in a fresh scratch folder'),
                           ('With', 'Your own access: no sandbox, no network limit')])
                    + '<div class="t13row" style="margin-top:8px"><span class="btn">Approve this change</span><span class="ghost">Withdraw</span></div>'
                    + '<p style="margin-top:8px">The approval names this commit and this hash. If the worker changes the file again, the approval is dropped and you approve the new one.</p>', 'amber')
_new_after('escape-check-writing', 'escape-check-approve', 'Approve the proof: the exact commit and hash, where it can’t be confined',
           'Where the machine cannot confine the proof (Linux, Windows, or a Mac without its sandbox), the check stays Writing after the worker is done and waits for you. The page shows exactly what will run: the one added file, the commit and the SHA-256 over its paths and bytes, in full, and what the proof runs and with what access. '
           'Approve sends the commit and the hash back; a different commit or hash is refused as stale, so you cannot approve something you did not see. Withdraw is still there. Where the proof can be confined (a Mac) this box is never drawn and no approval is needed. '
           'There is no new state: it is Writing, waiting for your approval. Built. Sample data: the commit, the hash, engines, areas, merges and dates are examples. Drawn as of Sat 7 Nov, 16:00.',
           _chk_page(_st('warn', 'Needs your approval'), _TL_E1_PROPOSED,
                     _APPROVE_BOX + _fbx('The check', _check_kv(_st('warn', 'Writing · waiting for your approval'), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1)) + _BOX_AGAINST, 975, as_of='As of Sat 7 Nov 2026, 16:00'))

_PROVEN_BOX = _fbx('The check', _check_kv(_chip('Proven', 'ok'), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1,
                                          [('Proof', 'Fails on 9be4410: yes · Passes on e41a9c0: yes'), ('Merge', 'Queued like any change, with its own risk tier (Low), holds and required checks'), ('Attempts', '1')])
                   + '<div class="t13row" style="margin-top:8px"><span class="ghost">Open the merge queue</span><span class="ghost">Withdraw</span></div>'
                   + '<p style="margin-top:8px">A proof is evidence, not a verdict: one run on each commit can’t tell a test that fails because of the bug from one that fails by luck. Read the test before it merges.</p>')
_new_after('escape-check-approve', 'escape-check-proven', 'A check proven: it failed on the escape and passed on the fix',
           'The proof ran the command twice, on the escaped merge (it must fail) and on the fix or revert (it must pass), and both held. The check is Proven and Crew queued it through the Review queue’s own merge entry, so its risk tier, holds, owed lanes and your required CI apply. If the queue refuses (no CI names set, no remote) it stays Proven with the reason and you queue it yourself. '
           'Nothing here merges by itself or authorises a merge. A check’s task can be queued only while its check is Proven. The page says plainly that a proof is evidence, not a verdict. Withdraw turns down the queued merge; it is refused while the merge is landing. '
           'Built. Sample data: engines, areas, merges, dates and counts are examples. Drawn as of Sat 7 Nov, 16:06.',
           _chk_page(_chip('Check proven', 'ok'), _TL_E1_PROVEN, _PROVEN_BOX + _BOX_AGAINST, 790, as_of='As of Sat 7 Nov 2026, 16:06'))

_RETRY_DLG = _dlg('<h4>Retry this check?</h4><p>It goes back to Proposed for a new round. Retry starts nothing: no worker runs until you accept again. The failed round stays in the trail.</p>'
                  + _fbx('', _kv([('New test file', _E3_PATH), ('Attempts so far', '1'), ('Last result', 'Passed on the escaped merge too')])),
                  '<span class="ghost">Cancel</span><span class="btn">Retry</span>')
_new_after('escape-check-proven', 'escape-check-retry', 'Retry a failed check: back to Proposed, starts nothing',
           'Retry on a failed check asks first and says what it does: the check goes back to Proposed for a new round (Check proposed is written to the trail again) and no worker starts until you accept. '
           'The same act on a check already Proposed changes nothing. Built. Sample data: engines, areas, merges, dates and counts are examples. Drawn over the failed check of Tue 3 Nov, 15:00.',
           _detail('Move session helpers to auth/session.ts', _C_E3 + _st('warn', 'Check failed'), _ACT_GAP, _TL_E3_FAILED, _E3_FAILED_BOX + _E3_TRIED, 700, dlg=_RETRY_DLG, as_of='As of Tue 3 Nov 2026, 15:00'))

_WD_DLG = _dlg('<h4>Withdraw this check?</h4><p>This stops it: a worker still writing is cancelled, a proof still running is stopped and a queued merge of it is turned down. A withdrawn check can be proposed again.</p>'
               + _fbx('', _kv([('Now', 'Proven · queued to merge'), ('If the merge is landing', 'Crew refuses: “the merge is landing; withdraw after it ends”'), ('If it already merged', 'The answer says: “Already merged: the merge could not be stopped”')])),
               '<span class="ghost">Cancel</span><span class="btn">Withdraw the check</span>')
_new_after('escape-check-retry', 'escape-check-withdraw', 'Withdraw a check: what it stops, and when Crew refuses',
           'Withdraw works on a Proposed, Writing, Failed or Proven check and asks first. It cancels a worker still writing, stops a proof still running and turns down a queued merge of the check. '
           'It is refused, with no change, while the check’s merge is landing (the queue entry is merging, or the forge intent is requested or merged); once the merge has happened the answer says it could not be stopped. Merged and Withdrawn are final. '
           'Built. Sample data: engines, areas, merges, dates and counts are examples. Drawn over the proven check of Sat 7 Nov, 16:06.',
           _chk_page(_chip('Check proven', 'ok'), _TL_E1_PROVEN, _PROVEN_BOX + _BOX_AGAINST, 800, dlg=_WD_DLG, as_of='As of Sat 7 Nov 2026, 16:06'))

_TL_E1_WD = _TL_E1_PROPOSED + [('16:10', 'x', 'Check withdrawn', 'You withdrew it. The worker was cancelled and no merge was queued.', False)]
_new_after('escape-check-withdraw', 'escape-check-withdrawn', 'A withdrawn check: final, but you can propose again',
           'After Withdraw the check is Withdrawn, which is final for that check; the escape stays confirmed and counted. A withdrawn check may be proposed again: that replaces the row and starts from Proposed. '
           'Any task an earlier accept created stays on record, and the merge queue refuses it unless the escape’s current check names it and is Proven. Built. Sample data: engines, areas, merges, dates and counts are examples. Drawn as of Sat 7 Nov, 16:12.',
           _chk_page(_chip('Check withdrawn'), _TL_E1_WD,
                     _fbx('The check', _check_kv(_chip('Withdrawn'), _E1_PATH, _E1_ASSERTS, _E1_RUN, _FIX1) + '<div class="t13row" style="margin-top:8px"><span class="btn">Propose a check</span></div>'
                          + '<p style="margin-top:8px">The escape is still confirmed. A new proposal replaces this one.</p>') + _BOX_AGAINST, 700, as_of='As of Sat 7 Nov 2026, 16:12'))


# ======================================================================= the three Review-queue dialogs
def _swap_dialog(id_, dlg, h):
    s = _tb_get(id_, 's')
    i = s.index('<div class="cwov"')
    assert s.count('<div class="cwov"') == 1 and s.endswith(_E_STAGE_END)
    _tb_put(id_, 's', _resize(s[:i] + dlg + _E_STAGE_END, h))


_CC_GAPS = ('<div class="fld2"><span>What kind of gap was it?</span><div class="t14opt%s"><span%s></span><div><b>Test gap</b><small>A test can catch this: it is a plain input and output. Suggested by Crew</small></div></div>'
            '<div class="t14opt%s"><span%s></span><div><b>Tooling gap</b><small>No cheap test could catch it. No check is proposed for it in v1%s</small></div></div></div>')
_ICON_OK = '<svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg>'


def _cc_gaps(tooling_on):
    t_on, g_on = (' on', '') if not tooling_on else ('', ' on')
    s = _CC_GAPS % (t_on, '', g_on, '', _P_TOOLING)
    if not tooling_on:
        s = s.replace('<div class="t14opt on"><span></span>', '<div class="t14opt on">' + _ICON_OK, 1)
    else:
        s = s.replace('<div class="t14opt on"><span></span>', '<div class="t14opt on">' + _ICON_OK, 1)
    return s


_CC1 = _dlg('<h4>Propose a check from this escape</h4>'
            '<p>“Rename the legacy returnTo helper” was reverted at 15:34 after main broke at 15:11, and you confirmed it as an escape. You propose one new test file that fails on that merge and passes on the revert, so the same change can’t reach main again. Nothing runs until you accept the proposal.</p>'
            + _fbx('', _kv([('What escaped', 'Old returnTo links stopped redirecting'), ('Merge', '9be4410 · Sat 7 Nov, 12:10 · claude'), ('Counts against', 'claude · web/auth' + _P_MODEL_L)]))
            + _cc_gaps(False)
            + '<div class="fld2"><span>New test file</span><span class="inp">%s</span></div><div class="fld2"><span>What it asserts</span><span class="inp">%s</span></div><div class="fld2"><span>How it runs</span><span class="inp">%s</span></div>' % (_E1_PATH, _E1_ASSERTS, _E1_RUN)
            + _fbx('Proof before it is added', _kv([('Must pass on', 'e41a9c0, the revert Crew recorded (name a commit yourself if there is none)'), ('The rule', _PROOF_RULE)]))
            + '<p>One new file in a tests folder, never a config, manifest or policy file and never .orbyn/crew.json; Crew refuses anything else. Proposing writes no task: accepting starts the worker, and the check then merges through the merge queue like any change.</p>',
            '<span class="ghost">Cancel</span><span class="btn">Propose the check</span>')
_swap_dialog('escape-create-check', _CC1, 1010)
_tb_put('escape-create-check', 't', 'Propose a check from a confirmed escape: a test gap')
_tb_put('escape-create-check', 'd',
        'On a reverted item in the Review queue, “Propose a check” opens this. It is offered for a confirmed escape with a test gap (or no gap yet): a revert is a possible escape until you confirm it, so confirm first. '
        'The dialog says what escaped, which merge and what it counts against (the engine and area; no model, the merge does not record one%s), and the gap Crew suggests. You give the one new test file, what it asserts and the command that runs it (the repository has no test selector Crew can trust), and the commit it must pass on: the revert Crew recorded, or one you name. '
        'The proof rule is stated: it must fail on the escaped merge and pass on the fix; if it passes on both the check is marked failed and you decide. A created check only adds test files and never edits .orbyn/crew.json or a policy file. '
        'The button proposes: it writes no task and starts nothing; accepting does (see the check frames). Built. “Not an escape” and “Open in editor” are gone: a confirmed escape can’t be dismissed in v1, and the editor link is not in the code. Sample data: engines, areas, merges, dates and counts are examples.' % _P_MODEL)

_CC2 = _dlg('<h4>A check for a tooling gap</h4>'
            '<p>“Use next in the auth redirect” stayed on main after you found that the legacy login route lost its rate limit. Crew suggested a tooling gap: no cheap test could catch a missing limit under real traffic. A check for a tooling gap is Planned: in v1 a created check only adds test files, so nothing is proposed.</p>'
            + _fbx('', _kv([('What escaped', 'The legacy login route lost its rate limit'), ('Merge', 'c7f20b9 · Sat 7 Nov, 14:32 · claude'), ('Counts against', 'claude · web/auth' + _P_MODEL_L)]))
            + _cc_gaps(True)
            + _fbx('What stays', _kv([('In the log', 'The escape stays, as a tooling gap, so you can see where a test can’t help'), ('The repo rule', 'Yours to add: “Every login route is in the rate-limit inventory”'),
                                     ('A check for it' + _P_TOOLING, 'Not built: a created check never edits .orbyn/crew.json, a manifest or any policy file')]))
            + '<p>Choose Test gap if a plain input and output would have caught it, and a check can be proposed.</p>',
            '<span class="ghost">Cancel</span><span class="btn dis">Propose the check</span>')
_swap_dialog('escape-create-check-tooling', _CC2, 960)
_tb_put('escape-create-check-tooling', 't', 'Propose a check from an escape: a tooling gap has no proposal')
_tb_put('escape-create-check-tooling', 'd',
        'When Crew suggests a tooling gap, the dialog says so and that no check is proposed: in v1 a created check only adds test files, never a policy file or .orbyn/crew.json, and the core refuses a tooling gap with no proposal and no row. '
        'The button is off. The escape stays in the log as a tooling gap and the repo rule is the person’s to add. Changing the gap to Test gap makes the button available. '
        'A check for a tooling gap is Planned (pill). The old dialog proposed “Every login route is in the rate-limit inventory” with a proof; the code does not do that, so it is gone. Sample data: engines, areas, merges, dates and counts are examples.')

# ---- mark dialog
_s = _tb_get('escape-report', 's')
_dlg_i = _s.index('<div class="cwov"')
_rep = _dlg('<h4>Mark this merge as an escape</h4>'
            '<p>Use this when a merge reached main and turned out to have a bug, and you are not reverting it. Your mark is the confirm: the escape is confirmed at once and counts against the engine and the area. A revert is already in the log as a possible escape.</p>'
            + _fbx('', _kv([('Merge', 'Use next in the auth redirect · c7f20b9 · Sat 7 Nov, 14:32'), ('Counts against', 'claude · web/auth' + _P_MODEL_L)]))
            + '<div class="fld2"><span>What went wrong <span class="rtag lo">Optional</span></span><span class="inp">The legacy login route lost its rate limit.</span></div>'
            + '<div class="fld2"><span>How it was found%s</span><div class="t14opt on">%s<div><b>Found by me</b><small>You saw it in a review or on main</small></div></div>' % (_P_FOUND, _ICON_OK)
            + '<div class="t14opt"><span></span><div><b>Found by a later check or a scan</b><small>A check, a watcher or a reviewer lane saw it after the merge</small></div></div>'
            + '<div class="t14opt"><span></span><div><b>Reported by someone else</b><small>A user, a teammate or an incident</small></div></div></div>'
            + '<div class="fld2"><span>The fix <span class="rtag lo">Optional</span>%s</span><span class="inp">Restore the rate limit on the legacy login route · merged 16:10</span></div>' % _P_FOUND
            + '<p>The note is the escape’s reason: at most 200 characters, with secrets removed. If this merge already has a possible escape, your mark confirms it and its source stays. If it is already confirmed nothing changes. If you dismissed it before, the mark is refused. There is no undo in v1.</p>',
            '<span class="ghost">Cancel</span><span class="btn">Mark as an escape</span>')
_tb_put('escape-report', 's', _resize(_s[:_dlg_i] + _rep + _E_STAGE_END, 1010))
_tb_put('escape-report', 't', 'Mark a merge as an escape: confirmed at once')
_tb_put('escape-report', 'd',
        'Not every escape is a revert. From a Review item’s menu, “Mark as an escape” records a merge that has a bug and stays on main. Your mark is the confirm: it is confirmed at once (source: marked by you) and counted against the engine and the area, with no second step. '
        'The only field the code keeps is the note, an optional reason of at most 200 characters, redacted. How it was found (you, a later check or a scan, someone else) and the fix are Planned (pills). '
        'A merge that already has a possible escape is confirmed by the mark and keeps its source; one already confirmed comes back unchanged; one you dismissed refuses the mark. It cannot be undone in v1: the old line “You can remove it later with Not an escape” was wrong and is gone. '
        'Built: the mark and its note. Sample data: engines, areas, merges, dates and counts are examples.')
for _id in ('escape-create-check', 'escape-create-check-tooling', 'escape-report'):
    _E20.setdefault('changed', []).append(_id)

# ======================================================================= dashboard and the two Route cards (the report and the counts route are Planned)
_e_sub('escape-dashboard', 'No escape log is kept in v1, so nothing is counted.', 'The weekly figures come with the report%s. The escape log already counts them, apart from each other.' % _P_REPORT)
_e_sub('escape-dashboard', 'There is no escape log in v1, so Crew counts no escapes and shows no rate. When it exists, a rate will show from 10 merges, because a rate on a handful of merges mostly says luck.',
       'No rate is shown in v1: the log counts escapes, and the rate comes with the report%s. When it exists, a rate will show from 10 merges and count confirmed escapes only (possible ones stay apart), because a rate on a handful of merges mostly says luck.' % _P_REPORT)
_tb_put('escape-dashboard', 't', 'Dashboard: escapes by engine and by area (the report is Planned)')
_tb_put('escape-dashboard', 'd',
        'The Dashboard would show, by week, engine and area, how often a merge got past review and checks. That comes from GET /api/crew/escapes/report, which is not built: every figure here reads Not measured, never a zero and never a rate. '
        'The escape log already counts confirmed, possible and dismissed escapes per engine for the window (see the log frame); the Dashboard does not read it yet. Areas are the first two folders of a path (web/auth, docs/guides, web/app). “Open the escape log” opens the built log. '
        'Planned: the report (per week, engine, area and lane; rates; gap and check counts). Sample data: engines, areas, merges, dates and counts are examples.')
_tb_put('escape-dashboard', 's', _resize(_tb_get('escape-dashboard', 's'), 890))
_E20.setdefault('changed', []).append('escape-dashboard')
_e_sub('escape-route-shifted', 'The escape log is Planned.', 'The escape counts route is Planned.')
_tb_put('escape-route-counts', 't', 'Route card: escape counts Not measured, so they don’t change the choice (Planned)')
_tb_put('escape-route-counts', 'd',
        'The Route card would show the escape counts it looked at for the task’s area; here codex and claude both read Not measured, so the card says the counts did not change the choice. The per-area counts route (GET /api/crew/escapes/counts) is not built, so these are Planned, and the Router does not read escapes at all in v1: confirmed escapes feed neither the Router nor the circuit breaker (owner’s decision). '
        'A tie-break between equal engines (both with at least 10 merges in the area, one rate at least double the other) is Planned and uses confirmed escapes only. The log’s own per-engine counts are built but are not read by the Router. Sample data: engines, areas, merges, dates and counts are examples.')
_tb_put('escape-route-shifted', 't', 'Route card: a tie between two engines, escape counts Not measured (Planned)')
_tb_put('escape-route-shifted', 'd',
        'When two engines suit a task equally and both have at least 10 merges in the area, a rate at least twice the other would decide between them once the Router uses escape counts. That is Planned and unused in v1: confirmed escapes do not feed the Router (owner’s decision), and the per-area counts route is not built. '
        'So the card shows Not measured for both engines and they decide nothing. The tie-break would decide between equal engines only: it doesn’t block an engine, doesn’t change the tier, and either can be pinned. Sample data: engines, areas, merges, dates and counts are examples.')
_E20.setdefault('changed', []).extend(['escape-route-counts', 'escape-route-shifted'])

# ======================================================================= settings: the constants are read from the device; editing is Planned
_set_id = 'escape-settings'
_e_sub(_set_id, '<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h3>', '<span class="cwpv">Preview</span></h3>')
_e_sub(_set_id, 'title="Planned: a choice to open it by itself is not in the first backend">Planned</span>', 'title="Planned: a choice to open it by itself is not built">Open by itself: Planned</span>')
_e_sub(_set_id, 'Every revert, and every bug found after a merge that you don’t revert, can become a permanent check. Crew classifies it, proposes the check, and counts a confirmed escape against the engine, model and area that produced it. The proposal is a normal task whose result is a pull request: it goes through review, the merge queue and your Autopilot mode like any change, and only you can merge it to the file.',
       'Every revert, and every bug found after a merge that you don’t revert, is a possible escape. You confirm it, and from a confirmed escape you can ask Crew to propose a check: one new test file, never a policy file. The check is a normal task: it goes through review and the merge queue like any change, and nothing reaches your repo before it merges.')
_e_sub(_set_id, 'When a merge is reverted or marked as an escape, Crew proposes a check. Crew asks each time, under every mode including Full. “Open it by itself” is Planned.',
       'On a confirmed escape you can ask Crew to propose a check. Nothing runs until you accept it, under every mode including Full: that is fixed in v1. “Open it by itself” is Planned.')
_e_sub(_set_id, 'Crew suggests a test gap or a tooling gap. You can change it on the escape.', 'Crew suggests a test gap or a tooling gap. You set it on a possible or confirmed escape. A check is proposed for a test gap only; a tooling gap is logged with no proposal.')
_e_sub(_set_id, 'A check is proposed only when it fails on the bad commit and passes without it. If it doesn’t, Crew asks you.',
       'A check is added only when it fails on the escaped merge and passes on the fix or revert. If it passes on both it is marked failed and you decide. Where this machine can’t confine the proof, it waits for your approval of the exact change.')
_e_sub(_set_id, 'Each escape counts against the engine, model and area (the first two folders of a path) that wrote the merge. Escape counts are Not measured, and nothing reads them yet.',
       'Each escape counts against the engine and the area (the first two folders of a path) of the merge, and the model once the merge records one. Display only: nothing reads the counts.')
_e_sub(_set_id, '<span class="sv ro">Engine · model · area</span>', '<span class="sv ro">Engine · area · model when recorded</span>')
_s = _tb_get(_set_id, 's')
_m = _re.search(r'<div class="setrow"[^>]*><div><b>Window</b>.*?</span></div>', _s, _re.S)
assert _m and _s.count('<b>Window</b>') == 1
_row = lambda t, sm, v: '<div class="setrow"><div><b>%s</b><small>%s</small></div><span class="sv ro">%s</span></div>' % (t, sm, v)
_new_rows = (_row('Window', 'How far back the log and the counts go. Read from this device: these are the defaults, nobody stored other values.', '60 days · default')
             + _row('Later fix', 'How long after a merge a “fix” commit counts as a possible escape.', '14 days · default')
             + _row('Merges before a rate', 'A group needs this many merges before a rate is shown. No rate is shown in v1%s.' % _P_REPORT, '10 merges · default')
             + _row('Rate multiple%s' % _P_THRESH, 'How many times the baseline a rate must be to be called out. Changing any of these is Planned.', '2× · default'))
_tb_put(_set_id, 's', _s[:_m.start()] + _new_rows + _s[_m.end():])
_s = _tb_get(_set_id, 's')
_m = _re.search(r'<h6>What counts</h6><div class="fkv"[^>]*>.*?</b></div>', _s, _re.S)
assert _m and _s.count('<h6>What counts</h6>') == 1
_tb_put(_set_id, 's', _s[:_m.start()] + '<h6>What counts</h6>' + _kv([
    ('A possible escape', 'A revert, at once; a later fix on a line the merge added; or a repository check that failed on this device after the merge. Crew finds it, you decide. Counted apart'),
    ('A confirmed escape', 'You confirmed it, or you marked the merge. Final: no undo in v1'),
    ('Checks', 'This device’s own repository checks; a forge’s CI status is Planned'), ('Cost', 'Not part of the record')]) + _s[_m.end():])
_e_sub(_set_id, '<span class="t13mk">Proposed: Engineering sets the real values</span>', '<span class="t13mk">Defaults: changing them is Planned</span>')
_tb_put(_set_id, 's', _resize(_tb_get(_set_id, 's'), 1170))
_tb_put(_set_id, 't', 'Settings › Crew › Escapes: the constants, read-only')
_tb_put(_set_id, 'd',
        'Where a person sees how the flywheel is set: whether Crew asks each time (fixed in v1, under every Autopilot mode including Full; opening the task by itself is Planned), what is read-only (the gap is suggested, the proof is required, what an escape counts against) and the four constants the log reads, '
        'read from this device by GET /api/crew/escapes/thresholds: the window (60 days), the later-fix window (14 days), the merges before a rate (10) and the rate multiple (2). “default” means nobody stored other values. Changing them (PUT) is Planned (pill), as is the Router tie-break. '
        'It says what counts as an escape and that the check is a normal task. Built: the reading of the constants. Sample data: values are the defaults.')
_E20.setdefault('changed', []).append(_set_id)

# ======================================================================= empty, low sample, error, limit
def _no_planned_crumb(id_):
    _e_sub(id_, '<b>Escape log</b><span class="cwpv">Planned</span></div>', '<b>Escape log</b></div>')


_no_planned_crumb('escape-empty')
_E20.setdefault('changed', []).append('escape-empty')
_e_sub('escape-empty', '14 merges, none reverted and none marked as an escape. When a merge is reverted, or you mark one as an escape, it appears here with its class and the check proposed from it.',
       '14 merges, and no possible, confirmed or dismissed escape. A revert appears here at once as a possible escape; so can a later fix or a failed check Crew notices. A merge you mark is confirmed at once.')
_tb_put('escape-empty', 't', 'Escape log: no escapes')
_tb_put('escape-empty', 'd',
        'With no escapes in the window the log says so in one line, with the merges it rests on (14), and says what will appear and how. The counts are real zeros here: the log measured them. It does not draw tiles or a rate for a repo with nothing to count. '
        'Built: the log. Sample data: the repo and the 14 merges are examples.')

_LOW_BANNER = _banner('', 'info', 'Fewer than 10 merges in the last 60 days (6). The log counts what is there; a rate would mostly say luck, and none is shown in v1 anyway%s.' % _P_REPORT)
_LOW_ENG = [('claude', 1, 0, 0, 4), ('codex', 0, 0, 0, 2)]
_set('escape-low-sample', 'Escape log: a repo with few merges',
     'A new repo has almost no history. The window holds 6 merges, under the 10 a rate needs, so the page says so and every engine is flagged low sample; the log is flagged low sample as a whole (the contract’s low_sample). The counts are shown as they are (1 confirmed, 0 possible, 0 dismissed): they are measured, and there is no rate to hide. '
     'The escape is listed with its state and its gap. The gap and check tiles are Planned (the report). Built: the log. Sample data: the repo, engines, merges, dates and counts are examples.',
     _log_page('orbyn-planner', _tiles(1, 0, 0, 6, _LOW_ENG, low=True) + _O_H5 + 'The escape<span class="t10r">1 in the last 60 days</span></h5>' + _table(['E7']), 700, banner=_LOW_BANNER))

_ERR_BANNER = _banner('red', 'alert', 'Can’t read escapes. The escape log on this device can’t be read, so nothing is shown. Nothing was changed, and no escape was counted or removed.',
                      '<span class="ghost">Copy the error</span><span class="btn">Try again</span>')
for _t in ('Not shown while the history can’t be read',):
    _e_sub('escape-error', _t, 'Not shown while the log can’t be read', count=4)
_e_sub('escape-error', 'Couldn’t read the run history on this device. Nothing was changed, and no escape was counted or removed.', 'Can’t read escapes. The escape log on this device can’t be read, so nothing is shown. Nothing was changed, and no escape was counted or removed.')
_no_planned_crumb('escape-error')
_tb_put('escape-error', 't', 'Escape log: can’t read escapes')
_tb_put('escape-error', 'd',
        'If the escape log can’t be read on this device the service answers 500 “unreadable” and the page says “Can’t read escapes”, in plain words, with what did not happen: nothing was changed, nothing counted or removed. It fails closed: no half-read list and no old numbers, so the tiles stay empty (a dash, not a zero). '
        'The same error covers a damaged row, a constant that can’t be parsed (never the defaults) and, for a backtest, more than 5,000 escapes in the window. Red is only for the failure. Copy the error and Try again are the page’s two actions. Built. Sample data: the repo is an example.')
_E20.setdefault('changed', []).append('escape-error')

_LIM_BANNER = _banner('amber', 'alert', 'This project has reached the 5,000-escape limit. A new escape is not recorded, and Mark as an escape is refused, until room is made. The same holds at 20,000 audit events. Confirmed escapes are never dropped.',
                      _P_PRUNE)
_LIM_ENG = [('claude', '640', '2,100', '310', 6200), ('codex', '564', '1,210', '176', 3670)]
_new_after('escape-error', 'escape-limit', 'Escape log: the 5,000-escape limit is reached',
           'A project holds at most 5,000 escapes and 20,000 events. At the limit the scan reports the batch as refused and logs a plain sentence, and “Mark as an escape” (or any act that would pass 20,000 events) is refused: nothing is half written. The page says so and what is kept: confirmed escapes are never dropped. '
           'Removing the oldest dismissed and possible escapes by itself is Planned%s: it is not built, so the room has to come from you. The counts that are shown are still measured. A read of more than 5,000 escapes for a backtest is the unreadable error, never a shortened list. '
           'Built: the refusal. Planned: the pruning. Sample data: the repo and the counts are examples.' % _P_PRUNE,
           _log_page('monorepo-legacy', _tiles('1,204', '3,310', 486, '9,870', _LIM_ENG) + _O_H5 + 'The escapes<span class="t10r">Newest 3 of 5,000</span></h5>' + _table(['E1', 'E6', 'E4']), 840, banner=_LIM_BANNER))


# ======================================================================= the two narrow frames
def _card(k):
    when, src, title, why, state, dec, gap, eng, area = _ROWS[k]
    return ('<div class="t14card"><b>%s</b><div class="t14r">%s%s</div><small>%s</small><small>%s</small><small>Counts against %s · %s</small></div>'
            % (title, _CHIPF[state](), _c_gap(gap) if gap else '', when, src, eng, area))


_NP_TOP = ('<div class="t14card"><b>3 confirmed</b><small>2 possible · 1 dismissed, counted apart. Of 38 merges · last 60 days. No rate: Not measured%s</small></div>' % _P_REPORT)
_s = _tb_get('escape-narrow-panel', 's')
_i = _s.index('<div class="t10hd"><b style="font-size:13px">Escape log</b>')
_j = _s.index('</div></aside>', _i)
assert _s.count('<div class="t10hd"><b style="font-size:13px">Escape log</b>') == 1 and _s.count('</div></aside>', _i) == 1
_s = _s.replace('<div class="app uni has-side" style="">', '<div class="app uni has-side" style="height:900px">'); assert 'height:900px' in _s
_i = _s.index('<div class="t10hd"><b style="font-size:13px">Escape log</b>'); _j = _s.index('</div></aside>', _i)
_tb_put('escape-narrow-panel', 's', _s[:_i] + '<div class="t10hd"><b style="font-size:13px">Escape log</b><span class="rtag lo">Sample data</span></div>' + _NP_TOP
        + ''.join(_card(k) for k in ('E1', 'E2', 'E3', 'E4')) + '<small style="color:var(--t3);font-size:11.5px">Showing 4 of 6. The table, the timeline of an escape and its check are behind Open in Crew.</small>' + _s[_j:])
_tb_put('escape-narrow-panel', 't', 'Escape log in a 320 px panel')
_tb_put('escape-narrow-panel', 'd',
        'In the side panel the log opens with one card of counts (3 confirmed, then 2 possible and 1 dismissed apart, the merges they rest on, no rate), then one card per escape: what escaped, its state, its gap, how it was found, when, and what it counts against. '
        'The check is not on a card: it is read on the escape. The first four of six are shown, and the line says so. The tables and the timeline are behind Open in Crew. Nothing scrolls sideways. Built: the log. Planned: the rate and the report figures. Sample data: engines, areas, merges, dates and counts are examples.')

_s = _tb_get('escape-narrow-window', 's')
_i = _s.index('<div class="t10hd"><b>Escape log</b><span class="cwpv">Planned</span><span class="rtag lo">Sample data</span></div>')
_sel = _re.search(r'<div style="display:flex;gap:6px;flex-wrap:wrap">.*?</div>', _s[_i:], _re.S).group(0)
_j = _s.rindex('</div></div></main>')
assert _s.count('<span class="rtag lo">Sample data</span></div>') == 1
_two = ('<div class="t10g t10two"><div class="t10c"><span class="t10l">Escapes</span><span class="t10b">3<small>confirmed</small></span><span class="t10s">2 possible · 1 dismissed, apart</span><span class="t10f">Of 38 merges · last 60 days</span></div>'
        '<div class="t10c"><span class="t10l">Rate</span><span class="t10b">Not measured</span><span class="t10s">None in v1%s</span><span class="t10f">Last 60 days</span></div></div>' % _P_REPORT)
_s = _s.replace('style="width:640px;height:830px"', 'style="width:640px;height:960px"'); assert 'height:960px' in _s
_i = _s.index('<div class="t10hd"><b>Escape log</b><span class="cwpv">Planned</span><span class="rtag lo">Sample data</span></div>'); _j = _s.rindex('</div></div></main>')
_tb_put('escape-narrow-window', 's', _s[:_i] + '<div class="t10hd"><b>Escape log</b><span class="rtag lo">Sample data</span></div>' + _sel + _two
        + ''.join(_card(k) for k in ('E1', 'E2', 'E3', 'E4')) + '<small style="color:var(--t3);font-size:11.5px">Showing 4 of 6 · newest found first</small>' + _s[_j:])
_tb_put('escape-narrow-window', 't', 'Escape log in a narrow window (640 px)')
_tb_put('escape-narrow-window', 'd',
        'Below 640 px the tiles are two across (the confirmed count with the others apart, and the rate, which reads Not measured because the log carries none), then each escape is a card with the same facts as the table: state, gap, how it was found, when, what it counts against. '
        'The sidebar is behind the toggle. Built: the log. Planned: the rate and report figures. Sample data: engines, areas, merges, dates and counts are examples.')
_E20.setdefault('changed', []).extend(['escape-narrow-panel', 'escape-narrow-window'])

# ======================================================================= every frame: the page-level Planned pill on the log crumb goes; counts of changed and new
for _id in _EIDS:
    _s = _tb_get(_id, 's')
    if _id in ('escape-dashboard', 'escape-route-counts', 'escape-route-shifted', 'escape-settings'):
        continue
    assert '<b>Escape log</b><span class="cwpv">Planned</span>' not in _s or _id in ('escape-narrow-panel',), _id
    _s2 = _s.replace('<span>Escape log</span><span class="cwpv">Planned</span>', '<span>Escape log</span>')
    _tb_put(_id, 's', _s2)

_chg = sorted(set(_E20.get('changed', [])), key=_EIDS.index)
assert _chg == _EIDS, (_chg, _EIDS)
_new = _E20.get('new', [])
print('crew escapes 20: changed %d: %s' % (len(_chg), ', '.join(_chg)))
print('crew escapes 20: new %d: %s' % (len(_new), ', '.join(_new)))

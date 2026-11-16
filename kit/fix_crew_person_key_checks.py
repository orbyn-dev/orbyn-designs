"""Crew frames match the person-key, escape, capacity and backtest code (2026-11-17). Executed by crew.py (exec in its namespace, after fix_crew_join_tag_route.py,
before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the page from its sources; every edit asserts the text it replaces, and text that
is already new is skipped. Run `python3 kit/crew.py`, or alone `python3 kit/fix_crew_person_key_checks.py` (it then execs crew.py's namespace itself and rewrites
artifacts/crew-designs.html; a second run is a no-op).

Read only comparison with orbyn-dev/orbyn-engineering origin/main (c6cd2bd5):

A  Person key and person-only approval.
   Code: web/src/features/crew/autopilot/approvals/HeldCard.tsx, DecisionDrawer.tsx, YouPanel.tsx, held.ts, copy.ts (HELD), web/src/features/crew/needsyou/NeedsYouInbox.tsx,
   assemble.ts; crates/orbynd/src/routes/crew.rs and crates/orbyn-core/src/crew/autopilot/held.rs (approve once needs the desktop shell's grant, 403 desktop_required for a
   service without a shell, deny and dismiss are `local_caller` rows, `actor` is `user` or `local_caller`); docs/worker-token-isolation.md and PRs #533, #520, #586, #614, #616
   (the person key is a class table only so far: nothing is enforced and no screen reads it; browser mode will lose Person routes).
   A1 approval-confirm, -browser, -refused-presence, -expired, -decided: a held command's card and its ledger row carry no asker. The service names the command and the task
      (HeldBody: "Task <id>", Target, Autopilot, Waiting since; heldRow: asker null, the lead cell is the service's reason, the second key says "The decision is yours" /
      "Nobody answered" / "You · once"). These five frames still showed "Asked by codex" and a lead's "Yes: ..." sentence; they now use guard-held's rows and card.
   A2 approval-decided: the Decided fact says "Approved by you" (decidedLine adds "on this device" only to a denial or a dismissal this window sent); the second-key cell of
      an approved hold says "You · once", not "Answered by you" (that is for a denial). A denial another window sent reads plainly "Denied".
   A3 needsyou-approval, -inbox-off, -many, -narrow-panel: the inbox's Approve opens the Approvals tab, where Approve once lives; the inbox has no approve flow of its own, and a
      browser tab does not offer Approve once there. Deny goes through the held-command client. Said in the descriptions.
   A4 approval-browser: a window that reaches the app from another computer shows Approve once off with "Do this from the computer the app runs on." (HELD.remote). Said in the description.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    # standalone: run the whole crew build, which execs this file in its own namespace
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_PK = {}


def _pk_log(item, i):
    _PK.setdefault(item, [])
    if i not in _PK[item]:
        _PK[item].append(i)


def _pk_sub(id_, where, old, new, count=1):
    txt = _tb_get(id_, where)
    if new in txt:
        return False
    assert txt.count(old) == count, ('fix_crew_person_key_checks', id_, where, txt.count(old), old[:100])
    _tb_put(id_, where, txt.replace(old, new))
    return True


# ---------------------------------------------------------------- A1, A2
_GH = _tb_get('guard-held', 's')
_LOG_A = _GH.index('<div class="r sel"')
_LOG_B = _GH.index('2 more below</div>') + len('2 more below</div>')
_GH_LOG = _GH[_LOG_A:_LOG_B]
_GH_FIRST_END = _GH_LOG.index('<div class="r"', 10)
assert _GH_LOG.count('<div class="r sel"') == 1
_HELD_YOURS = '<small style=color:var(--t3)>The decision is yours</small>'
_HELD_CHIP = '<span class="apchip am">Held for you</span>'
assert _GH_LOG[:_GH_FIRST_END].count(_HELD_YOURS) == 1 and _GH_LOG[:_GH_FIRST_END].count(_HELD_CHIP) == 1

_STATE = {
    'approval-confirm': (_HELD_YOURS, _HELD_CHIP),
    'approval-browser': (_HELD_YOURS, _HELD_CHIP),
    'approval-refused-presence': (_HELD_YOURS, _HELD_CHIP),
    'approval-expired': ('<small style=color:var(--t3)>Nobody answered</small>', '<span class="apchip dim">Expired</span>'),
    'approval-decided': ('<span class="apchip ok">You · once</span>', '<span class="apchip ok">Approved by you</span>'),
}
_CMD = 'psql "$PROD_DATABASE_URL" -c "DELETE FROM orders WHERE is_test = true"'
_WHY_OLD = 'This command deletes data in a production-linked target. Under On and Off a guarded command waits for you, and nothing runs until you approve it.'
_WHY_NEW = 'This command can destroy data on a production-linked target. Autopilot does not approve it in this mode; it is held for you. Nothing runs until you approve it.'
_ASK_OLD = '<div class="fbx"><div class="fkv"><span>Asked by</span><b>codex · GPT-5.5</b><span>Target</span>'
_ASK_NEW = ('<p style="margin:0;color:var(--t3);font-size:12.5px">Task <b style="font-weight:500;color:var(--t1)">task-redirect</b></p>'
            '<div class="fbx"><div class="fkv"><span>Target</span>')
_HEAD_OLD = '<div class="dh"><b>Delete test orders in prod-db-1</b>'
_HEAD_NEW = '<div class="dh"><b>%s</b>' % _CMD

for _id, (_second, _result) in _STATE.items():
    s = _tb_get(_id, 's')
    if 'Asked by' not in s:
        continue
    row_a = s.index('<div class="r sel"')
    row_b = s.index('2 more below</div>') + len('2 more below</div>')
    first = _GH_LOG[:_GH_FIRST_END].replace(_HELD_YOURS, _second).replace(_HELD_CHIP, _result)
    # the first row's second-key cell is a chip for an approved hold, a small note otherwise
    s = s[:row_a] + first + _GH_LOG[_GH_FIRST_END:] + s[row_b:]
    assert s.count(_ASK_OLD) == 1 and s.count(_HEAD_OLD) == 1, (_id, s.count(_ASK_OLD), s.count(_HEAD_OLD))
    s = s.replace(_ASK_OLD, _ASK_NEW).replace(_HEAD_OLD, _HEAD_NEW)
    if _WHY_OLD in s:
        s = s.replace(_WHY_OLD, _WHY_NEW)
    assert 'Asked by' not in s and 'cleanup of test orders' not in s, _id
    _tb_put(_id, 's', s)
    _pk_log('A1 a held command carries a task, not an asker; its row follows the service data', _id)

if _pk_sub('approval-decided', 's', '<b>15:20 · Approved by you on this device</b>', '<b>15:20 · Approved by you</b>'):
    _pk_log('A2 Decided fact says "Approved by you"; the second key says "You · once"', 'approval-decided')
_D = _tb_get('approval-decided', 'd')
_D_OLD = 'The other outcome reads the same way, for example “Denied by you on this device at 15:20.”'
_D_NEW = ('A denial this window sent reads “Denied by you on this device at 15:20.”; a denial another window sent reads plainly “Denied.”, because the list does not say who denied. '
          'A dismissal this window sent reads “Dismissed by you on this device”.')
if _D_NEW not in _D:
    assert _D.count(_D_OLD) == 1, _D[:200]
    _tb_put('approval-decided', 'd', _D.replace(_D_OLD, _D_NEW))

# ---------------------------------------------------------------- A3, A4
_INBOX_NOTE = (' In the app the inbox’s Approve opens the Approvals tab, where Approve once lives (the inbox has no approve flow of its own); Deny answers the hold. '
               'A plain browser tab does not offer Approve once there.')
for _id in ('needsyou-approval', 'needsyou-inbox-off', 'needsyou-many', 'needsyou-narrow-panel'):
    _d = _tb_get(_id, 'd')
    if _INBOX_NOTE not in _d:
        _tb_put(_id, 'd', _d + _INBOX_NOTE)
        _pk_log('A3 inbox Approve opens the Approvals tab', _id)

_BR = _tb_get('approval-browser', 'd')
_BR_NEW = (' A window that reaches the app from another computer shows Approve once off, with “Do this from the computer the app runs on.”, and Deny and Dismiss off too: the person at that computer answers.')
if _BR_NEW not in _BR:
    _tb_put('approval-browser', 'd', _BR + _BR_NEW)
    _pk_log('A4 a remote window says to answer at the app’s computer', 'approval-browser')


# ---------------------------------------------------------------- B: escape flywheel
# Code and plan: docs/crew/escapes.md (open PR #627, the backend plan; docs only), web/src/features/crew/escape/* (display-only Preview screens, every button disabled), the core
# measures no escapes (`escapes` is null everywhere). Rulings from Engineering 2 via Products Research (2026-11-17): a revert is a POSSIBLE escape at once and a CONFIRMED
# escape only after a person confirms, the two counts shown separately; in v1 confirmed escapes feed neither the 4j circuit breaker nor the Router; a check's proof fails only
# from this device's repository checks (a forge's CI status is Planned); a created check only adds test files and never edits .orbyn/crew.json.
_PLN = '<span class="cwpv" style="height:16px;margin-left:6px" title="Planned: %s">Planned</span>'


def _pk_append(id_, text):
    d = _tb_get(id_, 'd')
    if text not in d:
        _tb_put(id_, 'd', d + ' ' + text)
        return True
    return False


_B_RULES = ('A revert is a possible escape at once and a confirmed escape only after you confirm it; the two are counted separately. In v1 confirmed escapes feed neither the circuit breaker '
            'nor the Router.')
_B_PROOF = ('The proof runs from this device’s repository checks; a forge’s CI status is Planned. A created check only adds test files and never edits .orbyn/crew.json.')
_B_SIGNALS = ('Crew looks for three signals, each a possible escape that waits for you: a revert made outside the crew, a later fix to the same files, and a repository check that fails after the merge '
              '(run on this device; a forge’s CI status is Planned). Only the later fix is drawn here.')
for _id, _txt in (('escape-log', _B_RULES), ('escape-possible', _B_SIGNALS + ' ' + _B_RULES), ('escape-create-check', _B_PROOF), ('escape-create-check-tooling', _B_PROOF),
                  ('escape-detail', _B_RULES), ('escape-detail-tooling', _B_PROOF)):
    if _pk_append(_id, _txt):
        _pk_log('B rulings and plan stated in the description', _id)

# the log's rule box and its first tile
_pk_sub('escape-log', 's',
        '<span>An escape</span><b>A merge that reached main and was reverted, or turned out to have a bug and was not reverted</b>',
        '<span>A possible escape</span><b>A merge that was reverted (at once), or that Crew noticed: a revert made outside the crew, a later fix to the same files, a failing repository check on this device</b>'
        '<span>A confirmed escape</span><b>A possible escape you confirm, or a merge you mark as an escape yourself. Possible and confirmed escapes are counted separately</b>')
_pk_sub('escape-log', 's', 'No escape log is kept in v1, so nothing is counted.',
        'No escape log is kept in v1, so nothing is counted: not the possible escapes (every revert) and not the confirmed ones, which are counted separately.')
_pk_sub('escape-log', 's', '<b>Shown from 10 merges, with the merges under it. Below that Crew shows the escapes themselves</b>'.replace('<b>', '').replace('</b>', ''),
        'Shown from 10 merges, with the merges under it. Below that Crew shows the escapes themselves. Confirmed escapes feed neither the circuit breaker nor the Router in v1')

# tooling gap: a created check adds test files only
for _id in ('escape-log', 'escape-possible'):
    _pk_sub(_id, 's', 'A proposed check · a command in the repo’s checks', 'A proposed check · a new test file')
_pk_sub('escape-create-check-tooling', 's', 'A command in the repo’s own checks, run before every merge',
        'A new test file, run with the repo’s tests before every merge. A check only adds test files; it never edits .orbyn/crew.json')
_pk_sub('escape-detail-tooling', 's', 'A command in the repo’s own checks, run before every merge',
        'A new test file, run with the repo’s tests before every merge. A check only adds test files; it never edits .orbyn/crew.json')
_pk_sub('escape-detail-tooling', 'd', 'a command in the repo’s own checks, shown', 'a new test file, shown')
_pk_sub('escape-create-check', 's', 'so a worker proposes a check or a tool step', 'so a worker proposes a test file that reads the repo instead of running it')
_pk_sub('escape-create-check-tooling', 'd', 'a worker proposes a check or a tool step instead', 'a worker proposes a test file instead')
_pk_sub('escape-create-check-tooling', 'd', 'so the check is a rule that every login route is in the rate-limit inventory',
        'so the check is a test that every login route is in the rate-limit inventory')
_pk_sub('escape-detail-tooling', 's', 'A worker proposes a check or a tool step instead', 'A worker proposes a test that reads the rate-limit inventory instead')
for _id in ('escape-create-check', 'escape-create-check-tooling', 'escape-detail-tooling'):
    _pk_log('B a created check adds test files only', _id)

# the mark dialog: the plan stores one short reason, not how it was found nor the fix
_P_FIELD = _PLN % 'the first backend keeps one reason of at most 200 characters, not this field'
_pk_sub('escape-report', 's', '<span style="color:var(--t3)">How it was found</span>', '<span style="color:var(--t3)">How it was found%s</span>' % _P_FIELD)
_pk_sub('escape-report', 's', '<span style="color:var(--t3)">The fix <span class="rtag lo">Optional</span></span>',
        '<span style="color:var(--t3)">The fix <span class="rtag lo">Optional</span>%s</span>' % _P_FIELD)
_pk_append('escape-report', 'What went wrong is the one reason the backend plan keeps (at most 200 characters, redacted); how it was found and the fix are Planned. '
           'A merge you mark yourself is confirmed at once, because it is your act.')
_pk_log('B mark dialog: how it was found and the fix are Planned', 'escape-report')

# router tie-break: confirmed escapes do not feed the Router in v1
_RT_OLD = 'Escape counts will decide between equal engines when both have at least 10 merges in the area and one rate is at least double the other.'
_RT_NEW = ('In v1 escape counts decide nothing: confirmed escapes do not feed the Router. A tie-break between equal engines (both with at least 10 merges in the area, one rate at least double '
           'the other) is Proposed and Planned.')
_pk_sub('escape-settings', 's', '<b>Router tie-break</b><small>' + _RT_OLD, '<b>Router tie-break' + (_PLN % 'confirmed escapes do not feed the Router in v1') + '</b><small>' + _RT_NEW)
_pk_sub('escape-settings', 's', '<span class="sv ro">10 merges · 2× · Proposed</span>', '<span class="sv ro">Not used in v1 · 10 merges · 2× · Proposed</span>')
_pk_sub('escape-settings', 's', 'This sets whether it opens the task itself. “Open it by itself” is a choice here and is off until you turn it on, under Full as well.',
        'Crew asks each time, under every mode including Full: nothing opens until you accept it, and no worker starts before that. “Open it by itself” is Planned: the first backend has no such setting.')
_pk_sub('escape-settings', 's', '<b>Propose the check</b>', '<b>Propose the check%s</b>' % (_PLN % 'a choice to open it by itself is not in the first backend'))
_pk_sub('escape-settings', 's', '<span>A revert</span><b>A merge that Crew or you reverted, unless you mark it Not an escape</b>',
        '<span>A possible escape</span><b>A merge that Crew or you reverted is one at once, unless you mark it Not an escape. It becomes a confirmed escape when you confirm it; the two are counted separately</b>')
_pk_sub('escape-settings', 's', '<span>An escape not reverted</span><b>A bug that reached main and stays: found by a person, a later check or a report</b>',
        '<span>An escape not reverted</span><b>A bug that reached main and stays: you mark it (confirmed at once), or Crew notices it and you confirm it. A failing check means this device’s repository checks; a forge’s CI status is Planned</b>')
_pk_sub('escape-settings', 'd', 'and the two Proposed values: the router tie-break and the window.',
        'and the Proposed window. The router tie-break is Planned and unused in v1: confirmed escapes feed neither the Router nor the circuit breaker.')
_pk_sub('escape-settings', 's', 'and counts the escape against the engine, model and area that produced it.', 'and counts a confirmed escape against the engine, model and area that produced it.')
_pk_append('escape-settings', 'A created check only adds test files and never edits .orbyn/crew.json; the proof runs from this device’s repository checks.')
_pk_log('B settings: tie-break and open-by-itself are Planned; possible versus confirmed', 'escape-settings')

# route cards
_pk_sub('escape-route-counts', 's',
        'Escape counts will break a tie between engines that suit a task equally, when both engines have at least 10 merges in the area and one rate is at least double the other (Proposed). In v1 they are Not measured, so they don’t change the choice.',
        'In v1 escape counts decide nothing: confirmed escapes do not feed the Router. A tie-break between engines that suit a task equally (both with at least 10 merges in the area, one rate at least double the other) is Proposed and Planned.')
_pk_sub('escape-route-counts', 'd', 'The rule is stated in the card: counts will break a tie between engines',
        'The rule is stated in the card as Planned, and confirmed escapes do not feed the Router in v1: a tie-break would break a tie between engines')
_pk_sub('escape-route-shifted', 's', 'Once counts exist, it will decide between equal engines.', 'In v1 it decides nothing: confirmed escapes do not feed the Router. A tie-break between equal engines is Planned.')
_pk_sub('escape-route-shifted', 'd', 'a rate at least twice the other will decide between them, and the card will say so in plain words with both samples.',
        'a rate at least twice the other would decide between them once the Router uses escape counts (Planned; not in v1), and the card would say so in plain words with both samples.')
for _id in ('escape-route-counts', 'escape-route-shifted'):
    _pk_log('B the Router does not use escape counts in v1', _id)


# the shared sentence on every escape frame: the router rule is not used in v1
_RR_OLD = 'The window and the router rule are Proposed: Engineering sets the real ones.'
_RR_NEW = 'The window is Proposed: Engineering sets the real one. The router rule is Planned and unused in v1: confirmed escapes do not feed the Router.'
for _g, _i, _t, _d, _s in list(SECTIONS):
    if _i.startswith('escape-') and _RR_OLD in _d:
        _tb_put(_i, 'd', _d.replace(_RR_OLD, _RR_NEW))
        _pk_log('B shared sentence: the router rule is Planned', _i)


# ---------------------------------------------------------------- C: review capacity (4l), coverage and reviewer backtest (4n)
# Code: web/src/features/crew/{capacity,backtest}/* are display-only Preview screens (every button disabled with "Crew is not connected to this app yet"); docs/crew.md "As built
# (slice 4f, UI part C and D)" says the capacity backend is a separate slice, and crates/orbyn-core/src/crew has no capacity limit, pause, sampling, coverage or backtest code (only
# the risk score, which says test coverage is not measured). Nothing in the app stores a limit, counts a queue, pauses a start, samples a batch, records a provenance note or runs
# a backtest, so these frames carry the same "(Planned)" mark and pill as the escape frames. What they draw is unchanged. The backtest's rules (last 180 days, PRs 30 days old or more,
# a rate from 5 escapes and from 10 findings, budgets per engine in its own unit, Not an escape counts as none) equal the screens' own tests (backtest/rules.test.ts).
_CAP_NOTE = ('Planned: review capacity is not built in v1. The app draws this screen on sample data with every button disabled (“Crew is not connected to this app yet”); '
             'it has no review limit, queue count, pause, sampling or coverage backend, so nothing here is measured or stored.')
_BT_NOTE = ('Planned: the reviewer backtest is not built in v1. The app draws this screen on sample data with every button disabled (“Crew is not connected to this app yet”); '
            'it has no run, budget, replay or report backend, so nothing here is measured or stored.')
_PILL_C = '<span class="cwpv" style="margin-left:6px;height:16px" title="Planned: %s">Planned</span>'
_ANCHOR = {
    'capacity-settings': 'Crew › Review capacity<span class="cwpv">Preview</span>',
    'capacity-settings-unset': 'Crew › Review capacity<span class="cwpv">Preview</span>',
    'backtest-settings': 'Crew › Reviewer backtest<span class="cwpv">Preview</span>',
    'backtest-settings-unset': 'Crew › Reviewer backtest<span class="cwpv">Preview</span>',
    'capacity-over': 'New low-priority starts are paused: your review queue is over its limit.',
    'capacity-paused-board': 'New low-priority starts are paused: your review queue is over its limit.',
    'capacity-narrow-window': 'New low-priority starts are paused: your review queue is over its limit.',
    'capacity-narrow-panel': 'New low-priority starts are paused',
    'capacity-resumed': 'New low-priority starts have resumed.',
    'capacity-paused-card': 'Paused: your review queue is over its limit',
    'capacity-sampling': 'Sampling is on for this repo: 3 of these 12 changes are sampled for your review.',
    'capacity-digest': 'Sat 7 Nov 2026',
    'capacity-coverage-gaps': '14 of 38 merges aren’t in the map.',
    'capacity-coverage-area': '<b>web/auth</b>',
    'backtest-narrow-panel': '<b style="font-size:13px">Reviewer backtest</b>',
    'capacity-coverage-narrow-panel': '<b style="font-size:13px">Review coverage</b>',
}
for _g, _i, _t, _d, _s in list(SECTIONS):
    if not (_i.startswith('capacity-') or _i.startswith('backtest-')):
        continue
    note = _BT_NOTE if _i.startswith('backtest-') else _CAP_NOTE
    if not _t.endswith('(Planned)'):
        _tb_put(_i, 't', _t + ' (Planned)')
    if note not in _d:
        _tb_put(_i, 'd', _d + ' ' + note)
    _s = _tb_get(_i, 's')
    if 'title="Planned: review capacity' in _s or 'title="Planned: the reviewer backtest' in _s:
        continue
    pill = _PILL_C % ('review capacity is not built in v1' if _i.startswith('capacity-') else 'the reviewer backtest is not built in v1')
    if _i in _ANCHOR:
        a = _ANCHOR[_i]
        assert _s.count(a) >= 1, ('anchor', _i, a)
        k = _s.index(a)
        if a.startswith('<b>') or a.startswith('<b '):
            end = k + len(a) - len('</b>')
        elif a.endswith('</span>'):
            end = k + len(a)
        else:
            end = k + len(a)
        _s = _s[:end] + pill + _s[end:]
    elif _i == 'backtest-lane-picker':
        pass
    else:
        for a in ('<b>Review coverage</b>', '<b>Reviewer backtest</b>'):
            if a in _s:
                k = _s.index(a) + len(a) - len('</b>')
                _s = _s[:k] + pill + _s[k:]
                break
        else:
            raise AssertionError(('no anchor', _i))
    _tb_put(_i, 's', _s)
    _pk_log('C Planned mark: not built in v1', _i)

for _k in sorted(_PK):
    print('crew person key and final checks: %s: %s' % (_k, ', '.join(_PK[_k])))

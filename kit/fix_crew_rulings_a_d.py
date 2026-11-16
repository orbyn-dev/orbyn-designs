"""Crew rulings (a) and (b) (2026-11-17). Executed by crew.py (exec in its namespace, after fix_crew_pass_9.py, before build()), so it reuses _tb_get / _tb_put and
SECTIONS. Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces. Run `python3 kit/crew.py`, or alone
`python3 kit/fix_crew_rulings_a_d.py` (it then runs crew.py's namespace itself and rewrites artifacts/crew-designs.html; a second run is a no-op).

(a) Backtest counts CONFIRMED escapes only (docs/crew/escapes.md: every revert is a POSSIBLE escape at once, a CONFIRMED escape only after a person confirms;
    `GET /escapes/report` counts them separately and a rate uses confirmed escapes only). Every backtest-* frame says "confirmed escapes" where it counted
    "escapes", and says that a revert or a fix nobody confirmed is a possible escape that is not counted. The sample numbers are the ones already drawn, relabelled:
    the 9 are 9 confirmed escapes (6 reverted, 3 fixed, each confirmed by a person). 55 + 9 = 64, so the sample holds no unconfirmed possible escape and the
    frames draw no "N possible" count (that would be an invented number); the report says in one small line where possible escapes are.
(b) The Needs you rows are drawn as web/src/features/crew/needsyou/NeedsYou.tsx draws a live item (assemble.ts): a held command is the title, "Task <id>" and its
    actions, with no cost line (heldItems: cost null); a break on main is one commit (`merge_commit.slice(0, 7)`) and Open only; a stop and a background run keep the
    sentence their source states. The cost-of-waiting prose ("Waiting holds N tasks and a lease") is carried by no live item and is removed. Conflicts, questions,
    reviews, autonomy and a person-only denial have no route yet (model.ts LIVE_KINDS: approval, denied (a second-engine notice), stopped, main, background): their
    rows stay as designed and carry a small Planned pill. Ranking by reversibility and by the cost of waiting is ranked by no source today: Planned in the budget frame.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_RAD = {"backtest": [], "needsyou": []}


def _rad_sub(item, id_, where, old, new, count=None):
    """replace old by new in one field of one section; `count` copies are asserted (None: at least one)"""
    txt = _tb_get(id_, where)
    if new in txt and old not in txt:
        return
    n = txt.count(old)
    assert n >= 1 and (count is None or n == count), ('fix_crew_rulings_a_d', id_, where, n, old[:100])
    _tb_put(id_, where, txt.replace(old, new))
    _RAD[item].append(id_)


# ================================================================ (a) backtest: confirmed escapes only
_BT_ALL = [i for _g, i, _t, _d, _s in SECTIONS if i.startswith('backtest-')]
assert len(_BT_ALL) == 16, _BT_ALL
for _i in _BT_ALL:   # the thresholds sentence every description carries
    _rad_sub('backtest', _i, 'd', 'a recall rate from 5 escapes, a precision rate from 10 findings', 'a recall rate from 5 confirmed escapes, a precision rate from 10 findings', 1)

_BT_NOTE = ('Escapes in these numbers are confirmed escapes only: a revert is a possible escape at once and a confirmed escape only after a person confirms it, '
            'the two are counted separately, and a possible escape is not in these counts.')
for _i in ['backtest-settings-unset', 'backtest-settings', 'backtest-estimate', 'backtest-stopped', 'backtest-report', 'backtest-vendors', 'backtest-escapes',
           'backtest-unmatched', 'backtest-lane-failed', 'backtest-low-history', 'backtest-lane-picker', 'backtest-narrow-panel', 'backtest-narrow-window']:
    _d = _tb_get(_i, 'd')
    if _BT_NOTE not in _d:
        _tb_put(_i, 'd', _d + ' ' + _BT_NOTE)
        _RAD['backtest'].append(_i)

# settings (both states): what counts as escaped
_RULE_OLD = 'A PR escaped if it was reverted, or you marked its merge as an escape in the escape log. A merge you marked Not an escape counts as no escape.'
_RULE_NEW = ('A PR counts as escaped only when its escape is confirmed; a revert alone is a possible escape and is not counted. '
             'A merge you marked Not an escape counts as no escape.')
for _i in ('backtest-settings-unset', 'backtest-settings'):
    _rad_sub('backtest', _i, 's', _RULE_OLD, _RULE_NEW, 1)
_rad_sub('backtest', 'backtest-settings', 's', 'Sat 7 Nov, 64 PRs, 9 escapes', 'Sat 7 Nov, 64 PRs, 9 confirmed escapes')
_rad_sub('backtest', 'backtest-settings', 'd', 'Sat 7 Nov, 64 PRs, 9 escapes', 'Sat 7 Nov, 64 PRs, 9 confirmed escapes', 1)

# estimate
_rad_sub('backtest', 'backtest-estimate', 's', '9 of them were reverted or fixed.', '9 of them have a confirmed escape.', 1)

# stopped (partial)
_rad_sub('backtest', 'backtest-stopped', 'd', '4 escapes among them', '4 confirmed escapes among them', 1)
_rad_sub('backtest', 'backtest-stopped', 'd', '(a rate needs 5 escapes)', '(a rate needs 5 confirmed escapes)', 1)
_rad_sub('backtest', 'backtest-stopped', 's', '(of the 4 in these)', '(of the 4 confirmed in these)', 1)
_rad_sub('backtest', 'backtest-stopped', 's', 'A recall rate needs 5 escapes, and the 40 pull requests replayed hold 4.', 'A recall rate needs 5 confirmed escapes, and the 40 pull requests replayed hold 4.', 1)

# report
_rad_sub('backtest', 'backtest-report', 'd', '55 had no revert or fix and 9 escaped (6 reverted, 3 fixed within 30 days)',
         '55 had no revert or fix and 9 had a confirmed escape (6 reverted, 3 fixed within 30 days, each confirmed by a person)', 1)
_rad_sub('backtest', 'backtest-report', 'd', 'how many of the 9 escapes it would have caught', 'how many of the 9 confirmed escapes it would have caught', 1)
_rad_sub('backtest', 'backtest-report', 'd', 'from 5 escapes for recall', 'from 5 confirmed escapes for recall', 1)
_rad_sub('backtest', 'backtest-report', 'd', 'Together, 8 of the 9 escapes were caught', 'Together, 8 of the 9 confirmed escapes were caught', 1)
_rad_sub('backtest', 'backtest-report', 's', '9 escaped: 6 reverted, 3 fixed within 30 days', '9 confirmed escapes: 6 reverted, 3 fixed within 30 days', 1)
_rad_sub('backtest', 'backtest-report', 's', 'Escapes caught by at least one lane or the checks', 'Confirmed escapes caught by at least one lane or the checks', 1)
_rad_sub('backtest', 'backtest-report', 's', 'Counts alone: 9 escapes is a small sample</span>',
         'Counts alone: 9 confirmed escapes is a small sample</span><span class="t10f">Possible escapes (not confirmed) are in the escape log and are not counted here</span>', 1)
_rad_sub('backtest', 'backtest-report', 's', 'of the 9 pull requests that escaped, how many this lane flagged when replayed. A rate shows from 5 escapes.',
         'of the 9 pull requests with a confirmed escape, how many this lane flagged when replayed. A rate shows from 5 confirmed escapes.', 1)
_rad_sub('backtest', 'backtest-report', 's', 'pointed at a change that was later reverted or fixed', 'pointed at a change whose escape was later confirmed', 1)

# vendors
_rad_sub('backtest', 'backtest-vendors', 'd', 'caught 6 of 9 escapes and the same vendor caught 5 of 9', 'caught 6 of 9 confirmed escapes and the same vendor caught 5 of 9', 1)
_rad_sub('backtest', 'backtest-vendors', 'd', 'Each cell rests on 3 or 6 escapes', 'Each cell rests on 3 or 6 confirmed escapes', 1)
_rad_sub('backtest', 'backtest-vendors', 's', 'escapes caught, across both correctness lanes', 'confirmed escapes caught, across both correctness lanes', 2)
_rad_sub('backtest', 'backtest-vendors', 's', '6 of the escapes were built by codex', '6 of the confirmed escapes were built by codex', 1)

# escapes
_rad_sub('backtest', 'backtest-escapes', 't', 'which reviewer would have caught which escape', 'which reviewer would have caught which confirmed escape', 1)
_rad_sub('backtest', 'backtest-escapes', 'd', 'The 9 pull requests that escaped, one row each', 'The 9 pull requests with a confirmed escape, one row each', 1)
_rad_sub('backtest', 'backtest-escapes', 's', '<b>8 of 9 escapes</b>', '<b>8 of 9 confirmed escapes</b>', 1)
_rad_sub('backtest', 'backtest-escapes', 's', 'no escape depended on a single reviewer or check</b></div>',
         'no escape depended on a single reviewer or check</b></div><small style="display:block;margin-top:8px;color:var(--t3);font-size:12px">'
         'A revert or a fix nobody has confirmed is a possible escape. It is not a row here and not in these counts.</small>', 1)

# unmatched
_rad_sub('backtest', 'backtest-unmatched', 'd', 'when a later revert or fix points at the same change', 'when a later confirmed escape (a revert or a fix a person confirmed) points at the same change', 1)

# lane failed, low history, lane picker, narrow panels
_rad_sub('backtest', 'backtest-lane-failed', 's', 'of the escapes in these', 'of the confirmed escapes in these')
_rad_sub('backtest', 'backtest-low-history', 'd', 'and 2 escapes can run a backtest', 'and 2 confirmed escapes can run a backtest', 1)
_rad_sub('backtest', 'backtest-low-history', 's', 'and 2 escapes.', 'and 2 confirmed escapes.', 1)
_rad_sub('backtest', 'backtest-low-history', 's', 'A recall rate shows from 5 escapes', 'A recall rate shows from 5 confirmed escapes', 1)
_rad_sub('backtest', 'backtest-low-history', 's', 'The two escapes', 'The two confirmed escapes')
_rad_sub('backtest', 'backtest-lane-picker', 's', 'past escapes', 'past confirmed escapes')
_rad_sub('backtest', 'backtest-lane-picker', 's', 'with 9 escapes, one escape more or less', 'with 9 confirmed escapes, one escape more or less', 1)
_rad_sub('backtest', 'backtest-narrow-panel', 's', '9 escaped: 6 reverted, 3 fixed within 30 days', '9 confirmed escapes: 6 reverted, 3 fixed within 30 days', 1)
_rad_sub('backtest', 'backtest-narrow-window', 's', 'last 180 days · 9 escaped', 'last 180 days · 9 confirmed escapes', 1)
_rad_sub('backtest', 'backtest-narrow-window', 's', '3 of which escaped', '3 of which had a confirmed escape', 1)


# ================================================================ (b) Needs you rows as the live item draws them
_PL = '<span class="cwpv" style="margin-left:0">Planned</span>'
_TASK = {'npm publish --dry-run': 'Task 7e3a0c4', 'rm -rf build/': 'Task 2f9b6d1'}
_NY_IDS = [i for _g, i, _t, _d, _s in SECTIONS if 'class="nyi' in _s or 'class="cwcard csm"' in _s]
assert _NY_IDS == ['needsyou-inbox', 'needsyou-inbox-off', 'needsyou-batch', 'needsyou-approval', 'needsyou-conflict', 'needsyou-many', 'needsyou-stop',
                   'needsyou-background', 'needsyou-source-error', 'needsyou-narrow-panel', 'guard-needsyou', 'needsyou-demoted'], _NY_IDS
_NON_LIVE = ('A request only you can approve was denied', 'Two workers disagree', 'Answer: ', 'Review', 'web/auth moved')


def _rad_row(blk):
    """one `<div class="nyi">` block: the live fields only; a kind with no route gets a Planned pill"""
    t = _re.search(r'<b>([^<]*)</b>', blk).group(1)
    if t.startswith('Approve: '):   # heldItems: title, "Task <id>", Approve and Deny; cost null
        cmd = [c for c in _TASK if c in t][0]
        blk = _re.sub(r'<div class="m"><span>[^<]*</span></div>', '<div class="m"><span>%s</span></div>' % _TASK[cmd], blk, count=1)
        blk = _re.sub(r'<div class="cost">[^<]*</div>', '', blk, count=1)
    elif t.startswith('Main broke'):   # mainItems: `Watch on main · <merge_commit.slice(0, 7)>`, one action (Open)
        blk = blk.replace('Watch on main · 9be4410 and f1a0c63 together', 'Watch on main · 9be4410')
    elif t.startswith(_NON_LIVE) or 'questions from' in t:   # no route behind it: Planned, and no cost-of-waiting prose
        blk = blk.replace('Waiting holds 2 tasks. The choice', 'The choice').replace('Waiting holds 1 read-only task. Answer all', 'Answer all')
        blk = _re.sub(r'<div class="cost">(?:Waiting costs nothing now[^<]*|Holds \d tasks?\.)</div>', '', blk)
        if _PL not in blk:
            blk = _re.sub(r'(<div class="m">.*?)</div>', lambda m: m.group(1) + _PL + '</div>', blk, count=1, flags=_re.S)
    return blk


def _rad_rows(html):
    """apply _rad_row to every nyi row, found by matching its closing div"""
    out, at = [], 0
    for m in _re.finditer(r'<div class="nyi">', html):
        if m.start() < at:
            continue
        depth, end = 0, None
        for d in _re.finditer(r'<div\b|</div>', html[m.start():]):
            depth += 1 if d.group(0) != '</div>' else -1
            if depth == 0:
                end = m.start() + d.end()
                break
        out.append(html[at:m.start()])
        out.append(_rad_row(html[m.start():end]))
        at = end
    out.append(html[at:])
    return ''.join(out)


for _i in _NY_IDS:
    if _i == 'needsyou-narrow-panel':
        continue
    _s = _tb_get(_i, 's')
    _new = _rad_rows(_s)
    if _new != _s:
        _tb_put(_i, 's', _new)
        _RAD['needsyou'].append(_i)

# the approval dialog: HeldBody states the task and "Waiting since"; no asker, no worktree, no "Waiting holds"
_rad_sub('needsyou', 'needsyou-approval', 's', '<p>claude · Sonnet 5.5 asks to run a command in its worktree crew/redirect-impl.</p>', '<p>Held for your approval. Task 7e3a0c4.</p>', 1)
_rad_sub('needsyou', 'needsyou-approval', 's', '<span>Waiting holds</span><b>1 task and its lease on auth/redirect.ts</b>', '<span>Waiting since</span><b>15:02</b>', 1)

# the 320 px panel: the live card is kind, title, "Task <id>" (engine ?? from), a reason only where a source states one, and the actions
_rad_sub('needsyou', 'needsyou-narrow-panel', 's', '<div class="e">claude · Sonnet 5.5</div><div class="ln">Waiting holds 1 task and 1 lease</div>', '<div class="e">Task 7e3a0c4</div>', 1)
_rad_sub('needsyou', 'needsyou-narrow-panel', 's', '<div class="k"><b>Conflict</b></div>', '<div class="k"><b>Conflict</b>' + _PL + '</div>', 1)
_rad_sub('needsyou', 'needsyou-narrow-panel', 's', '<div class="e">codex · opencode</div><div class="ln">Waiting holds 2 tasks</div>', '<div class="e">codex · opencode</div>', 1)
_rad_sub('needsyou', 'needsyou-narrow-panel', 's', '<div class="k"><b>Questions</b></div>', '<div class="k"><b>Questions</b>' + _PL + '</div>', 1)

# the many frame: the grouped list and its "Showing 4 of 27" line have no code behind them (NeedsList is one flat list)
_rad_sub('needsyou', 'needsyou-many', 's', 'Showing 4 of 27 · the rest are grouped below</span>', 'Showing 4 of 27 · the rest are grouped below</span><span class="cwpv">Planned</span>', 1)

# the budget frame: rank is risk, then the oldest first (rank() in assemble.ts); reversibility and the cost of waiting are ranked by no source
_rad_sub('needsyou', 'needsyou-budget', 's', '<b>2 · Reversibility</b>', '<b>2 · Reversibility</b><span class="cwpv">Planned</span>', 1)
_rad_sub('needsyou', 'needsyou-budget', 's', '<b>3 · Cost of waiting</b>', '<b>3 · Cost of waiting</b><span class="cwpv">Planned</span>', 1)

# descriptions
_rad_sub('needsyou', 'needsyou-inbox', 'd', 'Each item says what it is, who asked, what waiting will cost and has one primary action.',
         'Each item says what it is and who asked (a held command, a stop or a background run: its task or crew), has its actions, and carries a reason line only where its source states one (a stop, a background run, a break on main); a held command carries none, and what waiting costs is Planned. The conflict, question and person-only denial rows have no route yet (Planned).', 1)
_rad_sub('needsyou', 'needsyou-approval', 'd', 'An approval says what the command is, which worker asked and in which worktree, and what waiting holds; a held command carries no risk or reversibility, so none is shown.',
         'An approval row says what the command is and its task, and has Approve and Deny; the held command carries no risk, no reversibility and no cost of waiting, so none is shown (the cost of waiting is Planned). The dialog shows the task and when it began waiting, as the app’s held card does.', 1)
_rad_sub('needsyou', 'needsyou-many', 'd', 'A row keeps the cost of waiting; a review item also keeps its risk and reversibility, and the other rows (answers, approvals) carry none.',
         'A row carries no cost-of-waiting line (the cost of waiting is Planned); a review item keeps its risk and reversibility, and the other rows (answers, approvals) carry none. The grouping and the count line have no code behind them yet (Planned).', 1)
_rad_sub('needsyou', 'needsyou-narrow-panel', 'd', 'each item is a compact card in rank order, with its kind, the cost of waiting and its one action;',
         'each item is a compact card in rank order, with its kind, its task or crew and its actions (a reason line only where the source states one; the cost of waiting is Planned);', 1)
_rad_sub('needsyou', 'needsyou-budget', 'd', 'risk first, then how hard it is to undo, then what waiting costs.',
         'risk first, then how hard it is to undo, then what waiting costs. Today the order is risk where the source states one, then the oldest first; ranking by reversibility and by the cost of waiting is Planned.', 1)

print('fix_crew_rulings_a_d: backtest frames', len(set(_RAD['backtest'])), '; needsyou frames', sorted(set(_RAD['needsyou'])))

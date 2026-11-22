"""Crew page: claims sweep 2 (2026-11-22). Same rule and same list as kit/fix_engineer_claims_sweep_2.py: no absolute promise (secure, safe, first, only,
end-to-end, never, always, guaranteed, private, automatically, instant, zero, 100%) unless the app code enforces it and a test proves it.

Executed by crew.py (exec in its namespace, after fix_crew_escape_entries.py) so it edits SECTIONS (titles, descriptions and frames); the table of contents follows the
titles. crew.py rewrites the page from the sources, so this is idempotent: every replacement asserts how many places it changes. The table (frame id, old text, new
text or kept + reason, evidence path:line) is audit/claims-sweep-2.md. Kept on purpose: the Cursor strings that mirror the app (cursor-thread-*), exact app quotes with a
test, code samples, paths, commands, labels the app has, ordinals, numbers and display rules.
"""
import re as _cs2_re

# (old text, new text, how many places it is on the page when its turn comes, in SECTIONS)
_CS2_PLAN = [
    ('A Security review is always its own run and lane with its own engine badge, so it can never be mistaken for something inside claude or codex.', 'A Security review is its own run and lane with its own engine badge, so it is not taken for something inside claude or codex.', 1),
    ('The hash stays in the hash-chained ledger, so the log can be checked if you still have a copy. Replay is never truncated: every event stays.', 'The hash is kept in the ledger, so the log can be checked if you still have a copy. Replay keeps every event.', 1),
    ('An engine that can’t be steered never says “live”, and a joined member’s statements never look verified until a check has run.', 'An engine that can’t be steered does not say “live”, and a joined member’s statements do not look verified until a check has run.', 1),
    ('Bots and agents never merge in the skills library; no rule can change that, so there it always waits for a person.', 'In the skills library, merging is left to a person, whatever the rules say.', 1),
    ('Every task that depends on it gets a check for it automatically, so consumers don’t have to be told one by one.', 'Tasks that depend on it get a check for it, so consumers don’t have to be told one by one.', 1),
    ('Reveal exists only where a value was shown on your own computer, in the terminal block, and it is local only.', 'Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local.', 2),
    ('Every task that depends on it gets a check automatically, and everyone affected is told when it changes.', 'Tasks that depend on it get a check, and the people affected are told when it changes.', 1),
    ('Repo rules add lanes automatically: a change under **/auth/** or **/keys/** always gets a Security lane.', 'Repo rules add lanes: a change under **/auth/** or **/keys/** gets a Security lane.', 1),
    ('the Security review is skipped automatically (“skipped: docs only”, the automatic skip for Security)', 'the Security review is skipped (“skipped: docs only”, the skip rule for Security)', 1),
    ('Each review sees the diff and the checks as they were at merge time, never the later revert or fix.', 'Each review sees the diff and the checks as they were at merge time, not the later revert or fix.', 1),
    ('a person can remove a required lane with a recorded reason, and never one its rule marks locked', 'a person can remove a required lane with a recorded reason, but not one its rule marks locked', 1),
    ('Replay keeps the full event log for every task; the ledger is hash-chained and never truncated.', 'Replay keeps the full event log for every task; a hash-chained ledger is Planned.', 1),
    ('in the repo · lanes can only be added or tightened, never removed · Orbyn only reads it', 'in the repo · a rule can add or tighten a lane · Orbyn reads it', 1),
    ('Bots and agents never merge in the skills library: there, merging stays a person’s.', 'In the skills library, merging is left to a person.', 1),
    ('It is never silent: this badge stays on the lane and in the PR proof either way.', 'The badge stays on the lane and in the PR proof either way.', 1),
    ('A same-engine review is never the default choice: it runs when nothing else can.', 'A same-engine review is not the default choice: it runs when nothing else can.', 1),
    ('On this Mac, in a sandbox: no network, writes only to its own scratch folder.', 'On this Mac, in a sandbox: no network, writes only to its own scratch folder. The sandbox limits the proof; it is not a security boundary.', 1),
    ('It can never be mistaken for something that happened inside claude or codex.', 'It is not taken for something that happened inside claude or codex.', 1),
    ('Without one the backtest doesn’t start, and Crew never goes past a budget.', 'Without one the backtest doesn’t start, and Crew stops at the budget.', 1),
    ('Security and the Finding check run at the lead tier, never a cheaper one.', 'Security and the Finding check run at the lead tier.', 1),
    ('Orbyn never writes the file, and a mistake never silently becomes a rule.', 'Orbyn does not write the file, and a mistake is shown, not turned silently into a rule.', 1),
    ('Until you set it, Crew never pauses a start because of your review queue.', 'Until you set it, Crew does not pause a start because of your review queue.', 1),
    ('It never stops a merge, and nothing here changes what you can review.', 'It does not stop a merge, and nothing here changes what you can review.', 12),
    ('The Security lane: its own run, never inside the author’s engine', 'The Security lane: its own run, outside the author’s engine', 1),
    ('Crew never falls back to the author’s engine without asking you.', 'Crew does not fall back to the author’s engine without asking you.', 1),
    ('It never passes or fails a task: checks and your decision do.', 'It does not pass or fail a task: checks and your decision do.', 13),
    ('A tier is never hidden, and you can see why it is what it is.', 'A tier comes with its reasons.', 1),
    ('Trust scores: revert and rework rate, always with the sample', 'Trust scores: revert and rework rate, with the sample', 1),
    ('The builder is never given the key, as in every Crew task.', 'The builder is not given the key, as in every Crew task.', 1),
    ('Security is skipped automatically for a docs-only diff', 'Security is skipped for a docs-only diff', 1),
    ('Crew never pauses a start because of the review queue', 'Crew does not pause a start because of the review queue', 1),
    ('the review is always labelled “Same engine as author”', 'the review is labelled “Same engine as author”', 8),
    ('(never for an engine that can’t be steered mid-turn)', '(not for an engine that can’t be steered mid-turn)', 35),
    ('It stays on this device and is never sent anywhere.', 'It stays on this device.', 1),
    ('It never guesses and never falls back to an engine.', 'It does not guess and does not fall back to an engine.', 1),
    ('You can always approve the command yourself, once', 'You can approve the command yourself, once', 1),
    ('Settings can allow it by default, never silently', 'Settings can allow it by default, with the badge shown', 1),
    ('A model’s opinion never passes or fails a task.', 'A model’s opinion does not pass or fail a task.', 1),
    ('It is per repo, private, visible and deletable.', 'It is per repo, kept on this device, visible and deletable.', 1),
    ('The ledger is hash-chained and never truncated.', 'The ledger keeps every event.', 2),
    ('You can always approve a command yourself, once', 'You can approve a command yourself, once', 1),
    ('a person can always approve alone, in any mode.', 'a person can approve alone, in any mode.', 1),
    ('the ledger is hash-chained and never truncated', 'the ledger keeps every event', 1),
    ('Crew never guesses a tier from the model name.', 'Crew does not guess a tier from the model name.', 1),
    ('Crew never reads a tier from the model’s name.', 'Crew does not read a tier from the model’s name.', 1),
    ('Lanes with an ACP engine: always “next turn”', 'Lanes with an ACP engine: “next turn”', 1),
    ('Tokens are never printed in the crew’s logs.', 'Orbyn does not print tokens in the crew’s logs.', 1),
    ('It never un-hides anything in a Crew object.', 'It does not un-hide anything in a Crew object.', 1),
    ('Found by Crew and never confirmed by itself:', 'Found by Crew and left for you to confirm:', 2),
    ('3 consumers · each got a check automatically', '3 consumers · each got a check', 1),
    ('Agents and the lead can never remove a lane.', 'Agents and the lead have no Remove action for a lane.', 3),
    ('The queue never merges on a model’s say-so.', 'The queue does not merge on a model’s say-so.', 1),
    ('Crew never guesses a tier from a model name', 'Crew does not guess a tier from a model name', 10),
    ('A person can always approve alone instead.', 'A person can approve alone instead.', 1),
    ('Orbyn reads this file and never writes it.', 'Orbyn reads this file and does not write it.', 1),
    ('Orbyn reads the file and never writes it.', 'Orbyn reads the file and does not write it.', 1),
    ('4 consumers · 3 got a check automatically', '4 consumers · 3 got a check', 1),
    ('4 consumers · told automatically at 14:51', '4 consumers · told at 14:51', 1),
    ('The token itself is never shown again.', 'The token itself is not shown again.', 1),
    ('It is listed so it isn’t assumed safe.', 'It is listed so a missing check is visible.', 1),
    ('A same-engine review, always labelled', 'A same-engine review, labelled', 1),
    ('so the list says “Lead tier, always”', 'so the list says “Lead tier”', 1),
    ('Orbyn never writes .orbyn/crew.json', 'Orbyn does not write .orbyn/crew.json', 1),
    ('Orbyn reads it and never writes it', 'Orbyn reads it and does not write it', 8),
    ('Secret values never appear in it.', 'Secret values are hidden in it.', 2),
    ('It never passes or fails a gate.', 'It does not pass or fail a gate.', 1),
    ('prod_targets are always guarded.', 'prod_targets are guarded.', 1),
    ('The builder never saw the key.', 'The builder did not see the key.', 1),
    ('You are always the last stage.', 'You are the last stage.', 1),
    ('Lead tier, always its own run', 'Lead tier, its own run', 1),
    ('Orbyn never writes the file.', 'Orbyn does not write the file.', 1),
    ('never raw page or tool text.', 'not raw page or tool text.', 1),
    ('It never decides a gate.', 'It does not decide a gate.', 1),
    ('Always on, in every mode', 'On in every mode', 1),
    ('Lead tier, always', 'Lead tier', 1),
    ('always says why.', 'says why.', 1),
]


def _cs2_pattern(old, new):
    if new.startswith(old):  # the new text still contains the old one: do not touch what is already done
        return _cs2_re.compile(_cs2_re.escape(old) + '(?!' + _cs2_re.escape(new[len(old):]) + ')')
    return _cs2_re.compile(_cs2_re.escape(old))


_cs2_total = 0
for _cs2_old, _cs2_new, _cs2_count in _CS2_PLAN:
    _cs2_pat = _cs2_pattern(_cs2_old, _cs2_new)
    _cs2_found = 0
    for _cs2_i, (_g, _i, _t, _d, _s) in enumerate(SECTIONS):
        _cs2_nt, _cs2_nd, _cs2_ns = (_cs2_pat.subn(lambda m: _cs2_new, x) for x in (_t, _d, _s))
        _cs2_found += _cs2_nt[1] + _cs2_nd[1] + _cs2_ns[1]
        if _cs2_nt[1] + _cs2_nd[1] + _cs2_ns[1]:
            SECTIONS[_cs2_i] = (_g, _i, _cs2_nt[0], _cs2_nd[0], _cs2_ns[0])
    assert _cs2_found == _cs2_count, ("claims sweep 2: %d found, %s expected: %s" % (_cs2_found, _cs2_count, _cs2_old[:80]))
    _cs2_total += _cs2_found
print("claims sweep 2: %d replacements in %d entries" % (_cs2_total, len(_CS2_PLAN)))

"""Crew page: absolute words checked against the app, and the Planned mark on the Review-queue actions (2026-11-22).
Source of the rulings: audit/byeye-crew-batch-1.md, "Needs lead ruling" 1 to 8 and 10. Evidence and the Light contrast proposal: audit/pass-112-crew-absolutes.md.
App read through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main f669ad5); every file:line in a caption is a line of that tree.

Executed by crew.py (exec in its namespace, last, after fix_crew_byeye_batch1.py), so it edits SECTIONS: the caption (desc) and/or the stage of the sections named below. crew.py rebuilds
the page from its sources on every run, so this is idempotent by construction; each edit asserts how many places it changes, a section that already carries the new text is left alone,
and the section ids (in order), every title, every group, every other description and stage, and the section count are asserted unchanged.
Run alone: python3 kit/fix_crew_absolutes.py
"""
import os as _ab_os

if 'SECTIONS' not in globals():
    import runpy as _ab_runpy
    _ab_runpy.run_path(_ab_os.path.join(_ab_os.path.dirname(_ab_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_AB_PILL = '<span class="cwpv">Planned</span>'
_AB_CORE = 'crates/orbyn-core/src/crew/'
_AB_TESTS = _AB_CORE + 'tests/'

# (section id, 'd' caption or 's' stage, old text, new text, how many places)
_AB_EDITS = [
    # ---- ruling 1: flow-lanes-many. The app caps a task at 64 lanes (LANES_MAX) and says so.
    ('flow-lanes-many', 'd',
     'There is no cap on lanes. With more than four in a stage',
     'A task shows at most 64 lanes: the app is built to cut the list there and say so (' + _AB_CORE + 'flow/mod.rs:36 and :286-289, the note at web/src/features/crew/flow/live/FlowZoom.tsx:91; no test of the limit). With more than four in a stage', 1),
    ('flow-lanes-many', 'd',
     'and the count in the header is the real total.',
     'and the count in the header is the number of lanes shown.', 1),

    # ---- ruling 4: flow-offline
    ('flow-offline', 'd',
     'The lane never falls back to the author’s engine by itself. Its run says why and asks you first, with three choices:',
     'Apart from one case (a Security review under Full, see lane-same-engine-full), the lane does not fall back to the author’s engine by itself. Its run says why and asks you first, with three choices:', 1),
    ('flow-offline', 'd',
     'sign in to another engine, or wait. Settings can allow a same-engine review by default, never silently.',
     'sign in to another engine, or wait (code ' + _AB_CORE + 'review/controls.rs:266-387; test ' + _AB_TESTS + 'review_controls.rs:33-106). '
     'Settings are meant to be able to allow a same-engine review by default, with the badge kept; the app does not have that yet (its Settings row is fixed at “Ask me before it runs”, web/src/features/crew/settings/crew.tsx:35).', 1),

    # ---- ruling 4: lane-same-engine
    ('lane-same-engine', 'd',
     'If only the author’s engine is signed in, Crew asks you first.',
     'If only the author’s engine is signed in, Crew asks you first (a Security review under Full is the one case that does not, see lane-same-engine-full; code ' + _AB_CORE + 'review/controls.rs:266-387, test ' + _AB_TESTS + 'review_controls.rs:33-106).', 1),
    ('lane-same-engine', 'd',
     'Settings can allow this by default but never silently: the badge stays.',
     'Settings are meant to be able to allow this by default, with the badge kept; the app does not have that yet (web/src/features/crew/settings/crew.tsx:35).', 1),

    # ---- ruling 4 and the risk: lane-same-engine-full. Code: a same-engine Security review raises the task to High (human policy, controls.rs:389).
    ('lane-same-engine-full', 'd',
     'A same-engine Security review is never chosen by default. With Autopilot On or Off Crew always asks first. With Full, the default, and no other vendor signed in, it runs on the same engine at the lead tier, '
     'badged “Same engine as author” on the lane and in the PR proof; the badge never changes the task’s risk.',
     'A same-engine Security review is not the default choice: it runs when no other vendor is signed in. With Autopilot On or Off Crew asks first (code ' + _AB_CORE + 'review/controls.rs:274-364; test ' + _AB_TESTS + 'review_controls.rs:232-244). '
     'With Full, the default, and no other vendor signed in, it runs on the same engine at the lead tier, badged “Same engine as author” on the lane and in the PR proof (test ' + _AB_TESTS + 'review_controls.rs:134-166). '
     'The badge is not neutral: a same-engine Security review raises the task to High risk (code ' + _AB_CORE + 'review/controls.rs:389-424 and ' + _AB_CORE + 'flow/mod.rs:283-285 and :386-392; test ' + _AB_TESTS + 'review_controls.rs:143 and :169-229).', 1),
    ('lane-same-engine-full', 's',
     '<h6>The badge does not change the risk</h6><p>The review is weaker evidence than a different vendor’s, so the lane carries the badge. The task’s risk tier is unchanged: it comes only from the paths, the size and the revert rate.</p>',
     '<h6>The badge raises the risk to High</h6><p>The review is weaker evidence than a different vendor’s, so the lane carries the badge and the task is treated as High risk. Without it the tier comes from the paths, the size and the revert rate.</p>', 1),

    # ---- ruling 5: lane-rules
    ('lane-rules', 'd',
     'A rule in the file can only add a lane or tighten one, never remove one;',
     'A rule in the file is built to only add a lane or tighten one: the rules file has no field that removes a lane (' + _AB_CORE + 'review/rules.rs:1-2 and :25-32; no test asserts that a removal is impossible);', 1),

    # ---- ruling 6: crew-map-acp. The code can record "live" for the reply to a waiting crew_ask, whatever the engine.
    ('crew-map-acp', 'd',
     'The map says “Subagents not reported” instead of drawing nothing, and every message to this worker says “next turn”. The word “live” never appears for it.',
     'The map says “Subagents not reported” instead of drawing nothing (web/src/features/crew/map/map.test.tsx:154). A message to this worker is recorded as held and then “next turn”, not “live”, because the engine takes no input mid-turn '
     '(code ' + _AB_CORE + 'bus/deliver.rs:137-165; test ' + _AB_TESTS + 'bus.rs:21-23 and :89-99, with a fake engine that takes none). '
     'The code has one exception: the reply to a crew_ask this worker is waiting on is recorded as “live” whatever the engine (' + _AB_CORE + 'bus/post.rs:299-310), so “live” can show for it in that case; the picture shows the ordinary case.', 1),

    # ---- ruling 7: crew-node-stuck (caption and picture)
    ('crew-node-stuck', 'd',
     'with no engine event for 5 minutes shows a neutral “Quiet for 5 min”; a running check or shell job counts as an event, so a long test run is never quiet. At 15 minutes',
     'with no event in its thread for 5 minutes shows a neutral “Quiet for 5 min” (code ' + _AB_CORE + 'flow/map.rs:22-32; its unit test in the same file, :289-305). A task that is Verifying is never shown as Quiet, since its check is running (same test). '
     'A check or shell job inside a worker’s turn is meant to count as an event, but the app only reads the time of the thread’s newest event (crates/orbyn-core/src/store/crew_flow.rs:151-157), so a long job that prints nothing could still read as Quiet. At 15 minutes', 1),
    ('crew-node-stuck', 's',
     'A running check or shell job counts as an event.',
     'A running check or shell job is meant to count as an event.', 1),

    # ---- ruling 2: flow-task, flow-task-loop, flow-long-loop
    ('flow-task', 'd',
     'The Security lane is its own run on codex at the lead tier, never part of the author’s thread.',
     'The Security lane is its own run on codex at the lead tier, never part of the author’s thread (a reviewer is started as its own task with its own worker thread: ' + _AB_TESTS + 'review.rs:33-50 and review_controls.rs:134-146; the lead tier for Security: ' + _AB_CORE + 'review/lanes.rs:8 and :35-50).', 1),
    ('flow-task-loop', 'd',
     'An unconfirmed finding never starts a loop.',
     'An unconfirmed finding does not start a loop: it blocks nothing (' + _AB_TESTS + 'review.rs:19-56), and a fix brief follows a confirmed finding (' + _AB_CORE + 'review/README.md:46-58; test ' + _AB_TESTS + 'review_fix.rs:189-235).', 1),
    ('flow-long-loop', 'd',
     'Only confirmed findings sent the task back; the loop guard limits how often a worker retries after a failed check, never how many reviews run.',
     'Only confirmed findings sent the task back. The loop guard is meant to limit how often a worker retries after a failed check, not how many reviews run. '
     'In the app one reviewed task gets at most 3 fix briefs, then the loop stops and a person decides (' + _AB_CORE + 'review/README.md:57-58; test ' + _AB_TESTS + 'review_fix.rs:189-235), so the 7 rounds drawn here go past that limit.', 1),

    # ---- ruling 3: lane-finding-states. Proven by code and tests; the caption now uses the picture's words and cites them.
    ('lane-finding-states', 'd',
     'Model review is advisory: it produces findings and never a pass or fail.',
     'Model review is advisory: it produces findings and does not decide a gate, never a pass or fail (' + _AB_CORE + 'review/README.md:45; the fake engines of ' + _AB_TESTS + 'review_gates.rs:1 report findings only).', 1),

    # ---- ruling 10: crew-decisions (caption cites what the code proves; the sentences it does not prove are softened or corrected)
    ('crew-decisions', 'd',
     'The decision of record “Map or list” is Planned:',
     'Code checked for the absolute words that stay: “never an empty tree” (' + _AB_CORE + 'flow/map.rs:39, web/src/features/crew/map/map.test.tsx:154); “never raise them” (' + _AB_CORE + 'bus/config.rs:28-31 and bus/README.md:59-61, test ' + _AB_TESTS + 'bus_rules.rs:285-301); '
     '“always show their sample” (web/src/features/crew/autopilot/approvals/Trust.tsx:27-33, test web/src/features/crew/autopilot/approvals/pages.test.tsx:181-206). '
     'The decision of record “Map or list” is Planned:', 1),
    ('crew-decisions', 's',
     '<li>Nothing says “live” for an ACP engine. Its messages say “next turn”.</li>',
     '<li>A message to an ACP engine is recorded as held and then “next turn”, not “live”, because it takes no input mid-turn. The one exception in the code: the reply to a crew_ask it is waiting on is recorded as “live” (crew-map-acp).</li>', 1),
    ('crew-decisions', 's',
     'a person can cancel or reassign a card and never move it between states by hand.',
     'a person can cancel or reassign a card; a card’s state is meant to follow the work, not to be set by hand.', 1),
    ('crew-decisions', 's',
     'and Crew never falls back to another engine silently.',
     'and Crew does not swap engines by itself: a same-engine review asks first, and the one case that does not ask, a Security review under Full, is badged (lane-same-engine-full).', 1),
    ('crew-decisions', 's',
     'a repo rule can add a lane or tighten one, never remove one)',
     'a repo rule is built to only add a lane or tighten one: the rules file has no field that removes one)', 1),
    ('crew-decisions', 's',
     'L0 members always show “Subagents not reported” and a “Self-reported” tag.',
     'L0 members show “Subagents not reported” and are meant to carry a “Self-reported” tag (the app does not draw that tag yet).', 1),
    ('crew-decisions', 's',
     'the badge says the evidence is weaker and never changes the task’s risk.',
     'the badge says the evidence is weaker, and a same-engine Security review also raises the task to High risk (lane-same-engine-full).', 1),

    ('crew-decisions', 's',
     'a running check or shell job counts as an event. At 15 minutes the task',
     'a running check or shell job is meant to count as an event (crew-node-stuck). At 15 minutes the task', 1),
    ('crew-decisions', 's',
     'No limit on lanes. You can add one at any time,',
     'A task shows at most 64 lanes (flow-lanes-many). You can add one at any time,', 1),
    ('crew-decisions', 's',
     'Settings can allow it by default, with the badge shown.',
     'Settings are meant to be able to allow it by default, with the badge shown; the app does not have that yet (lane-same-engine).', 1),

    # ---- Task B: the Review-queue actions of the You panel carry the Planned mark (the app draws only an inert Review button)
    ('flow-you-ready', 's',
     '<div class="acts3"><span class="btn">Looks good</span><span class="ghost">Comment</span><span class="ghost">Revert</span></div>',
     '<div class="acts3"><span class="btn">Looks good</span><span class="cwpv" style="align-self:center">Planned</span><span class="ghost">Comment' + _AB_PILL + '</span><span class="ghost">Revert' + _AB_PILL + '</span></div>', 1),
    ('flow-you-ready', 'd',
     'and Revert (the crew opens and verifies the revert).',
     'and Revert (the crew opens and verifies the revert). Looks good, Comment and Revert are Planned: the app has no Review queue to act from, so it draws none of them.', 1),
    ('flow-you-off', 's',
     '<span class="ghost">Approve, don’t merge</span>',
     '<span class="ghost">Approve, don’t merge' + _AB_PILL + '</span>', 1),
    ('flow-you-off', 'd',
     'merging stays a person’s action through the existing review routes.',
     'merging stays a person’s action through the existing review routes. Approve, don’t merge is Planned: the app draws only the inert Review button.', 1),
]

_AB_BEFORE = list(SECTIONS)
_AB_IDS = [r[1] for r in SECTIONS]
_AB_INDEX = {i: n for n, i in enumerate(_AB_IDS)}
assert len(_AB_IDS) == len(set(_AB_IDS)), 'duplicate section ids'
_AB_FIELD = {'d': 3, 's': 4}
_AB_TOUCHED = {}   # id -> set of fields really changed in this run
for _sid, _f, _old, _new, _count in _AB_EDITS:
    assert _sid in _AB_INDEX, ('no section', _sid)
    _row = list(SECTIONS[_AB_INDEX[_sid]])
    _txt = _row[_AB_FIELD[_f]]
    if _new in _txt and _old not in _txt.replace(_new, ''):
        continue  # already applied
    assert _txt.count(_old) == _count, ('absolutes', _sid, _f, _txt.count(_old), _old[:80])
    _row[_AB_FIELD[_f]] = _txt.replace(_old, _new)
    if _f == 's':
        assert _row[4].count('<div') == _row[4].count('</div>'), _sid
    SECTIONS[_AB_INDEX[_sid]] = tuple(_row)
    _AB_TOUCHED.setdefault(_sid, set()).add(_f)

# ids (in order), titles, groups, section count; every other caption and stage untouched
assert [r[1] for r in SECTIONS] == _AB_IDS and len(SECTIONS) == len(_AB_BEFORE)
for _a, _b in zip(_AB_BEFORE, SECTIONS):
    assert _a[:3] == _b[:3], ('group, id or title changed', _a[1])
    for _f, _k in _AB_FIELD.items():
        if _f in _AB_TOUCHED.get(_a[1], set()):
            assert _a[_k] != _b[_k], ('did not change', _a[1], _f)
        else:
            assert _a[_k] == _b[_k], ('changed outside the edit list', _a[1], _f)
print('crew absolutes: changed %d sections%s' % (len(_AB_TOUCHED), (': ' + ', '.join(sorted(_AB_TOUCHED))) if _AB_TOUCHED else ' (already applied)'))

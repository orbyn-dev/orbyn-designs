#!/usr/bin/env python3
"""Engineer page, pass 128 (2026-11-23; evidence per id in audit/pass-128-codemode-claims.md). Code Mode claims sweep.

App read only with `git show origin/main:<path>` (clone HEAD never moved; origin/main c4794475e). Every test cited below was grepped on origin/main first.
Absolutes stay only where a named test backs them (the test is cited as file::test); the rest is "is built to" or says what is not pinned.
1. Approval frames (8): "the card's buttons and rules are not meant to read via" -> a rule and a decision never read via (governance/approvals.rs test).
2. codemode-run-running: "A run has no cancel of its own in v1" -> the service cancels a live run (POST /api/code-runs/{id}/cancel, person only, no tool or script; a cancelled run is never resumed or replayed);
   the web has no Cancel run button, the picture draws none. Pill stays Beta: the frame draws no button.
3. codemode-run-error-syntax / -limit, codemode-runs-list, -paused-resumed, -paused-lost, -paused-lost-changed, -paused-lost-inflight, -setting-off/-on/-not-offered: tested absolutes cited, untested ones softened.
4. codemode-worker-*: worker captions cite tests; pictures redrawn to the app: worker-search empty list says "No tool matches that." (LookupBlocks.tsx);
   worker-refused call row says Failed (the service records `failed`, CALL_WORDS has no refused word, CallList.tsx draws "Failed" in red), gains the empty Logs section the app draws,
   loses the "Error code" line (RunBlock.tsx draws only kind, line and message). All four worker frames stay Planned (decision in the audit note).
Idempotent: a second run prints "already applied". `--out PATH` writes to PATH and leaves the artifact alone.
Asserts: per-edit counts; section ids in order and count; whole TOC part identical (no pill changes, so no ' (Planned)' suffix moves); stage of every caption-only section byte-identical;
stage of the two redrawn sections equals the old stage with exactly the listed replacements; bytes outside the edited sections identical; heading and pill of every section unchanged;
html.parser balance of each edited section 0 before and after.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# (section id, old, new, expected count, in_stage)
EDITS = []


def cap_edit(sid, old, new):
    EDITS.append((sid, old, new, 1, False))


def stage_edit(sid, old, new):
    EDITS.append((sid, old, new, 1, True))


CRW = 'crates/orbyn-core/src/crew/tests/code_mode.rs'
SW = 'crates/orbynd/tests/code_mode_switch.rs'

# 1. approval frames: via
VIA_OLD = 'The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.'
VIA_NEW = ('The decision never carries via (Approval.test.tsx, “the decision never carries via”), and no rule or decision reads it: a deny rule still denies a call that carries one '
           '(crates/orbyn-core/src/governance/approvals.rs, tests::a_rule_and_a_decision_never_read_via).')
for sid in ('codemode-approval', 'codemode-approval-script', 'codemode-approval-several', 'codemode-approval-expired', 'codemode-approval-narrow',
            'codemode-approval-script-narrow', 'codemode-paused', 'codemode-paused-narrow'):
    cap_edit(sid, VIA_OLD, VIA_NEW)

# 2. cancel
cap_edit('codemode-run-running',
         ' A run has no cancel of its own in v1.',
         ' The service can cancel a live run (POST /api/code-runs/{id}/cancel): only the person reaches it and no tool or script does (' + CRW + '::no_tool_or_script_can_cancel_a_run), '
         'and a cancelled run is never resumed or replayed, even after a restart (::a_cancelled_run_cannot_be_resumed_or_replayed_even_after_a_restart). '
         'The web has no Cancel run button yet, so the picture draws none; the button is Planned, the rest of this frame is built, which is why the pill stays Beta.')

# 3. other Code Mode frames
cap_edit('codemode-run-error-syntax',
         'TypeScript type errors are not meant to stop a run; only code that does not parse does (tests.rs: a_syntax_error_is_refused_before_any_run_exists).',
         'A TypeScript type error is built not to stop a run: the script is parsed, not type-checked (docs/code-mode.md; no test pins this). '
         'Code that does not parse is refused before any run exists (crates/orbyn-core/src/tools/mcp/code/tests.rs::a_syntax_error_is_refused_before_any_run_exists).')
cap_edit('codemode-run-error-limit',
         'Nothing hangs; the sandbox is gone the moment the run ends.',
         'The sandbox is built to end with the run, so nothing is meant to hang (no test pins either).')
cap_edit('codemode-runs-list',
         'There is no Stop: a paused run ends when its pending approval is declined. The list reads GET /api/threads/{id}/code-runs (newest first, at most 100) and opening a run reads GET /api/code-runs/{id}; '
         'both are built in the service, and with Code Mode off they answer 404 and the list draws nothing.',
         'The list has no Stop: the service can cancel a live run (POST /api/code-runs/{id}/cancel, the person only) and a cancelled run ends as error: cancelled, but the web has no Cancel run button yet. '
         'The list reads GET /api/threads/{id}/code-runs (newest first, at most 100) and opening a run reads GET /api/code-runs/{id}; both are built in the service. '
         'With Code Mode off every client route answers 404 “code mode not found” and the list draws nothing (' + SW + '::with_code_mode_off_every_client_route_is_not_offered). '
         'A thread with no runs and an unknown thread both answer an empty list (::a_thread_with_no_runs_and_an_unknown_thread_both_answer_an_empty_list), '
         'an unknown or malformed run id answers 404 and not 500 (::unknown_and_malformed_run_ids_are_404_not_500), '
         'and a real run is listed and read in the contract shape (::a_real_run_is_listed_and_read_with_the_contract_shape).')
cap_edit('codemode-paused-resumed',
         'One run can span several engine calls; the log keeps them as one block.',
         'One run can span several engine calls; the log keeps them as one block. Only the thread that started a run can resume it: another thread asking for the same run id is told error: lost '
         'and never gets the run, finished or not (' + CRW + '::a_run_is_resumed_by_its_thread_only).')
cap_edit('codemode-paused-lost',
         'Calls that finished do not run again, so no side effect repeats.',
         'Calls that finished are answered from the record and do not run again, so a replay never repeats an effect (' + CRW + '::a_lost_run_replays_its_recorded_calls_without_running_them_again). '
         'A run the person cancelled is never replayed, even after a restart: it answers “The run was cancelled.” and not lost (::a_cancelled_run_cannot_be_resumed_or_replayed_even_after_a_restart).')
cap_edit('codemode-paused-lost-changed',
         'so the first mismatch ends the replay as error: lost, with the core’s message as is. Nothing was repeated; the recorded calls stay in the list.',
         'so the first mismatch ends the replay as error: lost, with the core’s message as is (' + CRW + '::a_replay_with_other_code_or_another_call_ends_as_lost). '
         'Nothing is repeated: nothing runs after the mismatch, and a replay never runs a recorded call again (::a_lost_run_replays_its_recorded_calls_without_running_them_again); the recorded calls stay in the list.')
cap_edit('codemode-paused-lost-inflight',
         'The call stays marked, and it is not run again.',
         'The call stays marked, and the replay runs nothing after it (' + CRW + '::a_call_with_an_effect_in_flight_at_the_restart_ends_the_replay_as_lost). '
         'A read that was in flight is simply run again; this frame is about a call that could change something.')
cap_edit('codemode-setting-off',
         'Off is the default. While it is off the engine is not shown the three Code Mode tools and cannot start a script.',
         'Off is the default, for a known engine and for an unknown engine id alike (' + SW + '::the_switch_is_off_by_default_for_a_known_engine_and_an_unknown_one). '
         'While it is off the engine is built not to be shown the three Code Mode tools and not to start a script: the service checks the switch when it lists them and when it runs them (tools/mcp/mod.rs), '
         'and the test pins the setting itself, not the list (' + CRW + '::code_mode_is_listed_only_for_an_engine_whose_switch_is_on). '
         'A write the service refuses stores nothing: without the person’s key it answers person_required (code_mode_switch.rs::a_refused_switch_write_is_not_stored), '
         'and a service with no desktop shell answers desktop_required (::a_shell_less_service_answers_desktop_required_and_writes_nothing).')
cap_edit('codemode-setting-on',
         'The engine decides when a script is worth writing; there is no per-task switch.',
         'The engine decides when a script is worth writing; there is no per-task switch. The setting is stored, not held in memory, and survives a restart of the service '
         '(' + SW + '::the_switch_writes_what_it_stored_and_survives_a_restart).')
cap_edit('codemode-setting-not-offered',
         'both routes answer 404 and the app reads that as “not offered”',
         'every client route (the setting, a thread’s runs and a run) answers 404 “code mode not found” and the app reads that as “not offered” '
         '(' + SW + '::with_code_mode_off_every_client_route_is_not_offered)')

# 4. worker frames
cap_edit('codemode-worker-tools',
         'but only the person reaches it, no script or Crew worker does, and the web has no Cancel run button (docs/code-mode.md, Cancel).',
         'but only the person reaches it: no tool or script does (' + CRW + '::no_tool_or_script_can_cancel_a_run) and no Crew worker does (docs/code-mode.md, Cancel); the web has no Cancel run button yet.')
cap_edit('codemode-worker-search',
         'Asking for “send a message to a thread” finds nothing the worker may call. The picture says “Nothing this worker may call matches.”; the app’s own lookup block says “No tool matches that.” for an empty list (LookupBlocks.tsx), '
         'so the picture’s wording is the design and is not redrawn. ',
         'Asking for “send a message to a thread” finds none in the picture, and an empty list draws “No tool matches that.” as the app’s lookup block does (LookupBlocks.tsx; the picture is redrawn to that wording). '
         'The test pins that nothing listed is a tool the worker may not call; it does not pin that this exact query is empty. ')
cap_edit('codemode-worker-search',
         'Planned here is the worker’s part only.',
         'Planned here is the worker’s part only, and the frame stays Planned: no web test in features/codemode draws a Crew worker’s block.')
cap_edit('codemode-worker-refused',
         'The picture’s call row says Refused; the service records a refused inner call as failed and the web has no refused word on the wire (CallList.tsx, model.ts), so the app today would say Failed on that row. The picture shows the design and is not redrawn.',
         'The call row says Failed, as the app draws it: the service records a refused inner call as failed (the test’s record reads ok, ok, failed, failed), the web has no refused word on the wire (model.ts, CALL_WORDS), '
         'and CallList.tsx draws failed as “Failed” in red. The picture is redrawn to that: the row word is Failed, the block gains the empty Logs section the app draws (“No output.”), '
         'and the “Error code” line is gone, because the run’s error block shows only kind, line and message (RunBlock.tsx). The error text in the picture is the refusal’s message; the exact text of an uncaught one is not pinned by a test, '
         'and the frame stays Planned for that and because no web test in features/codemode draws a Crew worker’s block.')
stage_edit('codemode-worker-search',
           '<div class="co mute">Nothing this worker may call matches.</div>',
           '<div class="co mute">No tool matches that.</div>')
stage_edit('codemode-worker-refused',
           '<span class="cr">Refused</span>',
           '<span class="cr">Failed</span>')
stage_edit('codemode-worker-refused',
           '<div class="cm-sec cm-err"><div class="cm-h">Error · <span class="mono">runtime</span> · line 2</div>',
           '<div class="cm-sec"><div class="cm-h">Logs · 0</div><div class="co"><span class="t3">No output.</span></div></div><div class="cm-sec cm-err"><div class="cm-h">Error · <span class="mono">runtime</span> · line 2</div>')
stage_edit('codemode-worker-refused',
           '<div class="cm-note" style="padding-top:0">Error code: invalid</div>',
           '')

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')


class Bal(HTMLParser):
    VOID = {'meta', 'br', 'img', 'input', 'hr', 'link', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'stop', 'use'}

    def __init__(self):
        super().__init__()
        self.stack, self.bad = [], 0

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


def balance(text):
    b = Bal()
    b.feed(text)
    b.close()
    return b.bad + len(b.stack)


def stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    return p[k:]


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for e in EDITS:
    assert e[0] in index, 'no section ' + e[0]


def applied(e):
    sid, old, new, count, in_stage = e
    p = parts[index[sid]]
    k = p.find('<div class="stage"')
    p = p[k:] if in_stage else p[:k]
    return new in p and (old not in p or old in new)


flags = [applied(e) for e in EDITS]
if all(flags):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(flags), 'half applied'

out_parts = list(parts)
expected_stage = {}
for sid, old, new, count, in_stage in EDITS:
    p = out_parts[index[sid]]
    if in_stage:
        k = p.find('<div class="stage"')
        head, st = p[:k], p[k:]
        assert st.count(old) == count, 'stage: %d found, %d expected in %s: %s' % (st.count(old), count, sid, old[:70])
        assert old not in head
        out_parts[index[sid]] = head + st.replace(old, new)
    else:
        k = p.find('<div class="stage"')
        head, st = p[:k], p[k:]
        assert head.count(old) == count, 'caption: %d found, %d expected in %s: %s' % (head.count(old), count, sid, old[:70])
        out_parts[index[sid]] = head.replace(old, new) + st
out = ''.join(out_parts)

changed = sorted({e[0] for e in EDITS})
stage_changed = {e[0] for e in EDITS if e[4]}
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0], 'TOC part changed'
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if n == 0:
        continue
    sid = ids[n - 1]
    if sid in changed:
        assert a != b
        if sid in stage_changed:
            exp = stage(a)
            for e in EDITS:
                if e[0] == sid and e[4]:
                    exp = exp.replace(e[1], e[2])
            assert stage(b) == exp
            assert stage(a) != stage(b)
        else:
            assert stage(a) == stage(b), 'stage changed in ' + sid
        assert balance(a) == balance(b) == 0, 'balance ' + sid
        assert b.count('<section id="') == 1
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert out.count('<section id="') == src.count('<section id="') == len(ids)
PILL = re.compile(r'<h2>.*?</h2>', re.S)
for sid in changed:
    assert PILL.search(parts[index[sid]]).group(0) == PILL.search(new_parts[index[sid]]).group(0), 'heading or pill changed in ' + sid
for gone in ('A run has no cancel of its own in v1', 'Nothing hangs; the sandbox', 'not meant to read it.'):
    assert gone not in out, 'left: ' + gone
for sid, gone in (('codemode-worker-search', 'Nothing this worker may call matches'), ('codemode-worker-refused', 'Error code: invalid'), ('codemode-worker-refused', '>Refused</span>')):
    assert gone not in new_parts[index[sid]], 'left in ' + sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

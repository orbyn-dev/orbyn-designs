#!/usr/bin/env python3
"""Engineer page, pass 127 (2026-11-23; evidence per id in audit/pass-127-account-session-codemode.md). Captions only: every stage is asserted byte-identical.

App read only with `git show origin/main:<path>` (clone HEAD never moved).
1. Account session: the app does not restore an account session at startup (docs/account.md, Account trait: "A signed-in session is not restored at startup: a restart signs
   the person out ... so a Pause sync choice does not survive one and a fresh sign-in starts sync again"; crates/orbyn-core/src/account/flow.rs: `paused` is in the in-memory
   state and a new session sets `paused = false`). sync-paused, sync-popover, acct-settings-paused, acct-password-other-device, acct-settings-signed-in say so.
2. Code Mode worker frames (Eng 4, #1290): crew/workers.rs ALLOWED now carries the three Code Mode tools; the four frames drop "Today the worker allow list does not include Code Mode"
   and use the tested wording. They stay Planned (the Tools tab has no worker list; the picture words differ from the app's).
Idempotent: a second run prints "already applied". `--out PATH` writes to PATH and leaves the artifact alone.
Asserts: per-edit counts; section ids in order and count; whole TOC part identical; stage of every edited section byte-identical; bytes outside the edited sections identical;
html.parser balance of each edited section; no section pill changed.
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


# 1. account session
cap_edit('sync-paused',
         'The app keeps the pause in memory only (account::flow), so it does not survive a restart today; surviving one is the design intent.',
         'The pause is held in memory only (account::flow) and the app does not restore an account session at startup: a restart signs the person out, so the pause ends with it and a fresh sign-in starts sync again (docs/account.md, “A signed-in session is not restored at startup”). Keeping a person signed in, or a pause, across a restart is not built.')
cap_edit('sync-popover',
         'Pause sync stops it until Resume.',
         'Pause sync stops it until Resume or until a restart, which signs the person out (docs/account.md).')
cap_edit('acct-settings-paused',
         'Nothing else on the page changes.',
         'Nothing else on the page changes. The pause lasts until Resume sync or a restart: the app does not restore an account session at startup, so a restart signs the person out and a fresh sign-in starts sync again (docs/account.md).')
cap_edit('acct-password-other-device',
         'The next time one opens Orbyn it shows the sign-in card with a quiet line saying why.',
         'The next time one opens Orbyn it is meant to show the sign-in card with a quiet line saying why. A restart already signs a device out today, because the app does not restore an account session at startup (docs/account.md), so the quiet line is the design and not something a restart keeps.')
cap_edit('acct-settings-signed-in',
         'Delete account follows the Account Designs flow.',
         'Delete account follows the Account Designs flow. Signed in lasts until sign-out or a restart: the app does not restore an account session at startup (docs/account.md), so after a restart the person signs in again.')

# 2. Code Mode worker frames
cap_edit('codemode-worker-tools',
         'The three Code Mode tools are meant to be added to it on purpose, one by one. A script in a worker is built to hold to the same list on every call: a name not on it is refused. '
         'Today the worker allow list does not include Code Mode, so a worker is refused before reaching these (crew/tests/code_mode.rs). The list is what the Tools tab would read for a worker thread; today the tab does not mark a worker’s list, so this is Planned.',
         'The three Code Mode tools are on it on purpose, one entry each and never a prefix rule (crates/orbyn-core/src/crew/workers.rs, ALLOWED). A script in a worker is held to the same list on every call: '
         'a name not on the worker list is refused on every call, even one the script was never shown (crew/tests/code_mode.rs::a_workers_script_is_held_to_the_allow_list_on_every_call: call 3, a never-listed name, and a replay). '
         'Crew workers together share a cap of 8 of the core’s 16 live runs, so they cannot take the lead’s last slots (tools/mcp/code/tests.rs::crew_workers_together_are_capped_and_leave_room_for_the_lead). '
         'The list is what the Tools tab would read for a worker thread; today the tab does not mark a worker’s list (web/src/features/tools/ToolsTab.tsx has no worker case), so this is Planned.')
cap_edit('codemode-worker-tools',
         ' A Crew worker cannot call the three tools yet: they are not on its allow list and the core refuses the call (crew/tests/code_mode.rs).',
         ' A Crew worker can call the three tools when the flag and its engine’s switch are on. Cancel run is not drawn: the service can cancel a run (POST /api/code-runs/{id}/cancel) but only the person reaches it, '
         'no script or Crew worker does, and the web has no Cancel run button (docs/code-mode.md, Cancel).')
cap_edit('codemode-worker-tools-narrow',
         'Planned: a Crew worker cannot call the three Code Mode tools yet (crew/tests/code_mode.rs).',
         'Planned: the Tools tab does not mark a worker’s list yet (ToolsTab.tsx has no worker case). The worker list itself carries the three Code Mode tools (crew/workers.rs), and a name not on it is refused on every call, '
         'even one the script was never shown (crew/tests/code_mode.rs::a_workers_script_is_held_to_the_allow_list_on_every_call).')
cap_edit('codemode-worker-search',
         'orbyn_code_search and orbyn_code_describe are built to list only tools the worker may call, so a worker is not meant to read the name of a tool it cannot use. '
         'Asking for “send a message to a thread” finds nothing that is allowed, and says so. ',
         'search and describe list only tools the worker may call (crew/tests/code_mode.rs::a_workers_search_lists_only_tools_it_may_call and ::a_workers_describe_declares_only_tools_it_may_call). '
         'That is the lookup claim only: the engine’s own tool list is separate and unchanged, so this does not say a worker never sees a tool name anywhere. '
         'Asking for “send a message to a thread” finds nothing the worker may call. The picture says “Nothing this worker may call matches.”; the app’s own lookup block says “No tool matches that.” for an empty list (LookupBlocks.tsx), so the picture’s wording is the design and is not redrawn. ')
cap_edit('codemode-worker-search',
         'Today the worker allow list does not include Code Mode, so a worker is refused before reaching these (crew/tests/code_mode.rs). Planned here is the worker’s part only.',
         'Planned here is the worker’s part only.')
cap_edit('codemode-worker-search',
         ' A Crew worker cannot call the three tools yet.',
         ' A Crew worker can call the three tools when the flag and its engine’s switch are on (crew/workers.rs).')
cap_edit('codemode-worker-refused',
         'is built to be refused before the approval gate: no card appears, because there is nothing to ask a person about. The call shows as Refused with the app’s own message, and its error code is invalid (a person’s decline is denied). '
         'The script did not catch it, so the run ends with a runtime error. The worker is not meant to widen its reach by writing a script. '
         'Today a worker cannot start a script at all (the three tools are not on its allow list and the core refuses the call, crew/tests/code_mode.rs), so this picture shows the design and not a run that can happen yet.',
         'is refused before the approval gate on every call: no card appears and nothing waits on the gate, because there is nothing to ask a person about; a name not on the worker list is refused on every call, even one the script was never shown, '
         'and a replay answers the recorded refusals without running them (crew/tests/code_mode.rs::a_workers_script_is_held_to_the_allow_list_on_every_call). The refusal carries the code invalid (a person’s decline is denied) and the message “A crew worker cannot use …”. '
         'In the picture the script does not catch it, so the run ends with a runtime error; the test’s script catches its refusals, so how an uncaught one ends is not covered. '
         'The picture’s call row says Refused; the service records a refused inner call as failed and the web has no refused word on the wire (CallList.tsx, model.ts), so the app today would say Failed on that row. The picture shows the design and is not redrawn.')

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
assert 'Today the worker allow list does not include Code Mode' not in out
assert 'cannot call the three tools yet' not in out and 'cannot call the three Code Mode tools yet' not in out
for sid in changed:
    assert 'restart' not in stage(new_parts[index[sid]]) or stage(new_parts[index[sid]]) == stage(parts[index[sid]])

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

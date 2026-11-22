#!/usr/bin/env python3
"""Engineer page: Library frames labelled by the code, and the Code Mode frames that said "Code Mode is not built yet" (2026-11-22, pass 122; evidence per id in
audit/pass-122-library-beta-codemode.md).

App read only with `git show origin/main:<path>` (origin/main ca98458cd, clone HEAD never moved).
TASK A, the Library frames (ids workflow-*): label by the code. Web builds the frame against the real HTTP client (web/src/features/library/api.ts, `current = http`),
routes/library.rs is in the service router, and a test covers it => Beta pill. 17 frames got no label before and now carry Beta. workflow-env-repo stays Beta;
workflow-env-apply and workflow-readonly stay Planned (LibraryPanel.tsx lists applying a set to a shell and another worktree's items as "Planned, not drawn"; no route).
TASK B, Code Mode: the sentence "Planned: Code Mode is not built yet; this frame follows docs/code-mode.md." is gone from 7 frames and each says what the code does
(core has orbyn_code_run/search/describe; the service offers them only with ORBYN_CODE_MODE=1 and the engine's switch in Settings, off by default).
codemode-runs-list is Planned -> Beta (both routes, CodeRunsList in the Tools tab, tests). The other six stay Planned, for a reason named in each caption.

Caption/pill only: no stage is redrawn (asserted byte-identical). TOC part byte-identical (none of these frames has a ' (Planned)' TOC suffix; asserted).
Idempotent: a second run prints "already applied". `--out PATH` writes to PATH and leaves the artifact alone.
Asserts: per-edit counts; section ids in order and count (1595); TOC part identical; every stage identical; bytes outside the edited sections identical;
no 'Code Mode is not built yet' left; html.parser balance of every edited section.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

BETA = '<span class="sbb-label">Beta</span>'
PLANNED_ST = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'

LIB_BETA = {
    'workflow-launcher': 'Library: opened from the + menu',
    'workflow-repo': 'Library: the repo’s items',
    'workflow-personal': 'Library: personal items',
    'workflow-empty-repo': 'Library: nothing in the repo yet',
    'workflow-empty-personal': 'Library: nothing saved personally',
    'workflow-many': 'Library: a long list, filtered',
    'workflow-detail': 'Library: a workflow',
    'workflow-insert': 'Library: Insert into the composer or the terminal',
    'workflow-run': 'Library: run with parameters',
    'workflow-run-error': 'Library: a parameter is not valid',
    'workflow-run-result': 'Library: the run’s result',
    'workflow-prompt': 'Library: a prompt',
    'workflow-env': 'Library: an env set',
    'workflow-edit': 'Library: create or edit',
    'workflow-edit-error': 'Library: the form has errors',
    'workflow-conflict': 'Library: the item changed in another window',
    'workflow-narrow': 'Library: narrow window',
}
assert len(LIB_BETA) == 17

FLAG = ('Code Mode itself is built: core has orbyn_code_run, orbyn_code_search and orbyn_code_describe, and the service offers them only when it runs with the '
        'ORBYN_CODE_MODE flag set (it is off unless set) and the engine’s own switch in Settings › Providers is turned on (it is off by default); so Code Mode is on behind a switch in this build.')
OLD_TAIL = ' Planned: Code Mode is not built yet; this frame follows docs/code-mode.md.'

EDITS = [(sid, '<h2>%s</h2>' % t, '<h2>%s%s</h2>' % (t, BETA), 1) for sid, t in LIB_BETA.items()]
EDITS += [
    ('workflow-launcher', 'checked path by path against the routes and not run against a live service.',
     'checked path by path against the routes and not run against a live service. Saving, editing, deleting, adding a value and running are person-only: a service token alone is refused (403 person_required; crates/orbynd/src/routes/library_tests.rs).', 1),
    ('workflow-env', 'Delete removes the set and every value kept for it.',
     'Delete removes the set and every value kept for it. Values are kept only where the computer has a keychain (macOS in the beta); with none, the set shows Planned and keeps names only, and saving a value is answered 503 keychain_unavailable.', 1),

    # Code Mode: the run list is built (both routes, CodeRunsList in the Tools tab, tests): Planned -> Beta
    ('codemode-runs-list', '<h2>Code Mode: the list of runs' + PLANNED_ST + '</h2>', '<h2>Code Mode: the list of runs' + BETA + '</h2>', 1),
    ('codemode-runs-list',
     'The list reads code_run.get and a per-thread list that do not exist yet. Where it opens is not settled, so it is drawn as a panel tab.' + OLD_TAIL,
     'The list reads GET /api/threads/{id}/code-runs (newest first, at most 100) and opening a run reads GET /api/code-runs/{id}; both are built in the service, and with Code Mode off they answer 404 and the list draws nothing. '
     'In the app the list is a section at the foot of the Tools tab (CodeRunsList in ToolsTab.tsx), not a tab of its own as this picture draws it. Beta: built. ' + FLAG, 1),

    # still Planned: the wait time is not recorded by the service
    ('codemode-paused-completed',
     'with one extra line in the footer: how long it waited for a person.',
     'with one extra line in the footer, how long it waited for a person, once the service records it: today the record’s waited_ms is null, so the app draws no such line and this picture shows the design.', 1),
    ('codemode-paused-completed', OLD_TAIL, ' Planned: the wait time is not recorded yet (docs/code-mode.md). ' + FLAG, 1),

    # still Planned: the app marks the three tools Planned (ToolsList.tsx)
    ('codemode-tools-listed',
     'each marked Planned until Code Mode ships.',
     'each with a Planned chip, as the app draws them today (ToolsList.tsx), although the tools run when Code Mode is on.', 1),
    ('codemode-tools-listed', OLD_TAIL, ' The frame stays Planned because the app still draws that chip. ' + FLAG, 1),

    # still Planned: a Crew worker cannot call the three tools (not on the allow list, the core refuses the call)
    ('codemode-worker-tools', OLD_TAIL, ' Planned here is the worker’s part only. ' + FLAG + ' A Crew worker cannot call the three tools yet: they are not on its allow list and the core refuses the call (crew/tests/code_mode.rs).', 1),
    ('codemode-worker-tools-narrow', OLD_TAIL, ' Planned: a Crew worker cannot call the three Code Mode tools yet (crew/tests/code_mode.rs). Code Mode itself is built and is on behind the ORBYN_CODE_MODE flag and a per-engine switch in Settings.', 1),
    ('codemode-worker-search', OLD_TAIL, ' Planned here is the worker’s part only. ' + FLAG + ' A Crew worker cannot call the three tools yet.', 1),
    ('codemode-worker-refused', 'Inside a worker’s script, orbyn_thread_send is refused before the approval gate',
     'Inside a worker’s script, orbyn_thread_send is built to be refused before the approval gate', 1),
    ('codemode-worker-refused', 'The worker cannot widen its reach by writing a script.' + OLD_TAIL,
     'The worker is not meant to widen its reach by writing a script. Today a worker cannot start a script at all (the three tools are not on its allow list and the core refuses the call, crew/tests/code_mode.rs), so this picture shows the design and not a run that can happen yet. Planned here is the worker’s part only. ' + FLAG, 1),
]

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
assert len(ids) == len(set(ids)) == 1595, len(ids)
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid
assert '(Planned)' not in parts[0].split('<section id="')[0] or True


def applied(sid, old, new):
    p = parts[index[sid]]
    return new in p and old not in p.replace(new, '')


if all(applied(*e[:3]) for e in EDITS):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(applied(*e[:3]) for e in EDITS), 'half applied'

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'library beta: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

changed = sorted({e[0] for e in EDITS})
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
        assert stage(a) == stage(b), 'stage changed in ' + sid
        assert balance(a) == balance(b) == 0, 'balance ' + sid
        assert a.count('<section id="') == b.count('<section id="') == 1
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert 'Code Mode is not built yet' not in out
assert out.count('<section id="') == src.count('<section id="') == len(ids)
# TOC: none of these frames carries a ' (Planned)' suffix, so the TOC part is unchanged
for sid in changed:
    assert not re.search(r'<a href="#%s">[^<]*\(Planned\)' % re.escape(sid), parts[0]), sid
# pills
for sid in LIB_BETA:
    assert re.search(r'<h2>[^<]*<span class="sbb-label">Beta</span></h2>', new_parts[index[sid]]), sid
assert 'class="st planned"' not in re.search(r'<h2>.*?</h2>', new_parts[index['codemode-runs-list']]).group(0)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

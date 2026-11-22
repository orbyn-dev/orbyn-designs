#!/usr/bin/env python3
"""Engineer page: small fixes 8 (2026-11-22, pass 121; before/after sentences in audit/pass-121-small-fixes-8.md).

Caption-only. (1) The five device-agent-permission* / device-agent-off frames: "Production today: three buttons disabled with a Planned pill." was wrong
(AgentPermissionCard is mounted only by the dev-only DevicesToolsPreview), now says production draws no agent card. (2) workflow-env: the value mask is one
fixed eight-dot mask on the page, and a terminal block's mask has one dot per hidden character (it shows the length); the caption said "never its length".
(3) Library frames: the two-column rule is the panel's own width (container query, tested), not the window's; env values are masked when they match exactly
(a transformed value is not caught); the run confirm sheet; the Library is built in the service and the web client. (4) codemode-worker-tools / -search:
unbacked absolutes softened; Code Mode is not on the worker allow list today.

Each edit is (section id, old, new, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Asserts: bytes outside the changed sections identical; section ids (in order) and count; the whole TOC part identical;
the stage of every edited section byte for byte. `--out PATH` writes to PATH and leaves the artifact alone.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

CAP_AGENT_OLD = 'Production today: three buttons disabled with a Planned pill.'
CAP_AGENT_NEW = 'Production today draws no agent card; only the dev preview shows it.'

LAY_OLD = 'side by side from 700 px of window (the list on the left, the page on the right; drawn here with the panel maximised), one below the other in a narrower window.'
LAY_NEW = ('side by side from a 700 px panel (the panel’s own width, not the window’s: a narrow panel in a wide window stays one column, and a test holds this; '
           'the list on the left, the page on the right; drawn here with the panel maximised), one below the other in a narrower panel.')
LAY_SECTIONS = ['workflow-detail', 'workflow-insert', 'workflow-run', 'workflow-run-error', 'workflow-prompt', 'workflow-env',
                'workflow-env-repo', 'workflow-env-apply', 'workflow-edit', 'workflow-conflict', 'workflow-readonly']

EDITS = [(sid, CAP_AGENT_OLD, CAP_AGENT_NEW, 1) for sid in
         ['device-agent-permission', 'device-agent-permission-lead', 'device-agent-permission-granted', 'device-agent-permission-revoked', 'device-agent-off']]
EDITS += [(sid, LAY_OLD, LAY_NEW, 1) for sid in LAY_SECTIONS]
EDITS += [
    ('workflow-run-result', 'side by side from 700 px of window, one below the other in a narrower window.',
     'side by side from a 700 px panel (the panel’s own width, not the window’s), one below the other in a narrower panel.', 1),
    ('workflow-repo', 'beside the list from 700 px of window and below it in a narrower one',
     'beside the list from a 700 px panel (the panel’s own width, not the window’s) and below it in a narrower one', 1),
    ('workflow-narrow', 'Below 700 px of window the Library has one scroll', 'Below a 700 px panel the Library has one scroll', 1),
    ('workflow-narrow', 'This window is 690 px wide, just under the 700 px rule (an 800 px window is side by side, as in the frames above).',
     'The rule is the panel’s own width, not the window’s, so a narrow panel in a wide window is one column too; this picture’s window is 690 px wide, so its panel is under the rule (a panel of 700 px or more is side by side, as in the frames above).', 1),

    # the Library is built in the service and the web client (docs/execution-profiles-and-library.md Part 2, routes/library.rs, web/src/features/library/api.ts)
    ('workflow-launcher', 'This is W9.',
     'This is W9. Built: the service has the /api/library routes and the web client calls them; the Library stays hidden until GET /api/library answers, and the client’s own comment says it was checked path by path against the routes and not run against a live service.', 1),
    ('workflow-run',
     'any environment sets the item lists are applied by the run and their values stay hidden.',
     'any environment sets the item lists are applied by the run, and their values are masked in the output when they match exactly (a value that has been transformed, such as base64 or a slice, is not caught). When the service says the run needs the person’s confirmation, a sheet lists what it needs and the key names of the env sets, and offers Cancel or Run anyway.', 1),

    # workflow-env: the page mask is fixed; a block's mask has one dot per hidden character
    ('workflow-env',
     'a set value is shown as the same fixed grey mask as in terminal blocks (never its length, never its text)',
     'a set value is shown as one fixed grey mask of eight dots, the same for every value, because the service says only that a value is set and not how long it is (a terminal block’s mask is different: it has one dot per hidden character, so it does show the length)', 1),
    ('workflow-env', 'keeps the value in this computer’s keychain and never shows it again.', 'keeps the value in this computer’s keychain and does not show it again.', 1),
    ('workflow-env', 'gets its values when it runs (its Environment line), and they are hidden in the output.',
     'gets its values when it runs (its Environment line), and they are masked in the output when they match exactly (a transformed value is not caught).', 1),
    ('workflow-env-repo', 'gets its values when it runs, and they are hidden in the output.',
     'gets its values when it runs, and they are masked in the output when they match exactly (a transformed value is not caught).', 1),
    ('workflow-env-apply', 'and values stay hidden in blocks.', 'and values are meant to stay hidden in blocks.', 1),

    # Code Mode in a Crew worker (crew/workers.rs allowed; crew/tests/code_mode.rs)
    ('codemode-worker-tools',
     'The three Code Mode tools are added to it on purpose, one by one. A script in a worker holds to the same list on every call: a name that is not on it is refused even if the script was never shown it.',
     'The three Code Mode tools are meant to be added to it on purpose, one by one. A script in a worker is built to hold to the same list on every call: a name not on it is refused. Today the worker allow list does not include Code Mode, so a worker is refused before reaching these (crew/tests/code_mode.rs).', 1),
    ('codemode-worker-search',
     'In a worker thread, orbyn_code_search and orbyn_code_describe list only tools the worker may call, so a worker never reads the name of a tool it cannot use. Asking for “send a message to a thread” finds nothing that is allowed, and says so; describe lists the same name under Not available.',
     'In a worker thread, orbyn_code_search and orbyn_code_describe are built to list only tools the worker may call, so a worker is not meant to read the name of a tool it cannot use. Asking for “send a message to a thread” finds nothing that is allowed, and says so. If the caller passes a tool name to describe that it may not call, describe gives that name back under Not available (unknown in the answer); it echoes only names the caller itself passed and adds none. Today the worker allow list does not include Code Mode, so a worker is refused before reaching these (crew/tests/code_mode.rs).', 1),
]

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')


def stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    depth = 0
    for m in re.finditer(r'<(/?)div\b', p[k:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return p[k:k + p[k:].index('>', m.start()) + 1]
    raise AssertionError('unbalanced stage')


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid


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
    assert found == count, 'small fixes 8: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

changed = sorted({sid for sid, o, n, c in EDITS})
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
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert out.count('<section id="') == src.count('<section id="') == len(ids)
for sid in LAY_SECTIONS:
    assert '700 px of window' not in new_parts[index[sid]], sid
for sid in ids:
    if sid.startswith('device-agent'):
        assert 'three buttons disabled with a Planned pill' not in new_parts[index[sid]], sid
assert 'never its length' not in new_parts[index['workflow-env']]

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

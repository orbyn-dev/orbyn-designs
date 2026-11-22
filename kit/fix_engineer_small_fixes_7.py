#!/usr/bin/env python3
"""Engineer page: small fixes 7 (2026-11-22, pass 118; list and before/after sentences in audit/pass-118-small-fixes-7.md).

(1) Devices: three Planned claims the code does not back are softened to design intent. (2) The five device-agent-permission* frames no longer say
"no request, chip or driving agent can appear" next to "three buttons disabled". (3) workflow-run-result, workflow-run and tc-terminal no longer call a
command Orbyn runs a command block (docs/command-blocks.md decision 7); the two pictures that drew one now draw plain terminal output. (4) redact-chip is
labelled Planned (h2 label, TOC suffix, caption sentence): it hangs on Send to agent, which is not built.

Each edit is (section id, old text, new text, places) and runs only inside that section; section id '__toc__' is the part before the first section (the TOC).
Counts are asserted. Idempotent: does nothing once every new text is present and no old text is left. Asserts: bytes outside the changed sections identical,
section ids (in order), section count, the TOC identical except the ' (Planned)' suffix of redact-chip. Sections in PICTURE change their stage (must differ);
every other edited section keeps its stage byte for byte. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_small_fixes_7.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

PICTURE = {'workflow-run-result', 'tc-terminal'}
TOC = '__toc__'

CAP_AGENT_OLD = 'so agent access always resolves off and no request, chip or driving agent can appear until the agent-device CLI is integrated (H42).'
CAP_AGENT_NEW = 'so agent access always resolves off until the agent-device CLI is integrated (H42).'

WRR_OLD = (
    '<div class="pd-blks"><div class="pd-blk" role="group" aria-label="Command npm test -- auth"><div class="pd-bh"><span class="pd-mk"><svg class="ic xs" aria-hidden="true"><use href="#i-check"/></svg></span>'
    '<span class="pd-cmd">npm test -- auth</span><span class="pd-meta">exit 0 · 1.8 s</span></div><div class="pd-out"> <span class="ok">✓</span> auth/redirect.test.ts (6)\n'
    ' <span class="ok">✓</span> auth/session.test.ts (11)\n\n Tests  <span class="ok">17 passed</span> (17)</div><div class="pd-bf"><span class="t3"><svg class="ic xs" aria-hidden="true"><use href="#i-bolt"/></svg>'
    'Run from the Library · Test one package</span><span class="ghost sm" style="margin-left:auto"><svg class="ic xs" aria-hidden="true"><use href="#i-refresh"/></svg>Run again</span></div></div></div>')
WRR_NEW = (
    '<div class="term" style="flex:1;min-height:0;padding:10px 14px"><span class="p">$</span> npm test -- auth\n'
    ' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n\n Tests  <span class="ok">17 passed</span> (17)</div>')

TCT_OLD = (
    '<div class="pd-blks"><div class="pd-blk pd-fail" role="group" aria-label="Command npm test -- --reporter=dot"><div class="pd-bh"><span class="pd-mk er"><svg class="ic xs" aria-hidden="true"><use href="#i-x"/></svg></span>'
    '<span class="pd-cmd">npm test -- --reporter=dot</span><span class="pd-meta er">exit 1</span></div><div class="pd-out"> <span class="ok">✓</span> auth/redirect.test.ts (6)\n'
    ' <span class="ok">✓</span> auth/session.test.ts (11)\n <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n'
    '   <span class="er">Expected "/settings", received "/home"</span>\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)</div></div></div>')
TCT_NEW = (
    '<div class="term" style="flex:1;min-height:0;padding:10px 14px"><span class="p">$</span> npm test -- --reporter=dot\n'
    ' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n'
    '   <span class="er">Expected "/settings", received "/home"</span>\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)</div>')

EDITS = [
    # ---- (1) Devices: unverified Planned claims softened to design intent ----
    ('device-tools-push-android',
     'the push test goes through the iOS Simulator’s own tool.',
     'the push test is meant to go through the iOS Simulator’s own tool, and no Android route is designed.', 1),
    ('device-input-touch',
     'Orbyn adds none of the Simulator’s own shortcuts.',
     'Orbyn is not meant to add any of the Simulator’s own shortcuts.', 1),
    # the agent's last line is the preview's stand-in text; AgentAccessSetting is built but no screen mounts it
    ('device-agent-permission-revoked',
     'The device itself keeps running for the person. The agent has finished its turn,',
     'The device itself keeps running for the person. The agent’s last line, “Turn access on in the Device tab”, is the preview’s stand-in text: the app has an Agent access setting but no screen shows it yet, so where it will live is not settled. The agent has finished its turn,', 1),

    # ---- (2) the five agent-permission frames: drop the sentence that contradicts "three buttons disabled" ----
    ('device-agent-permission', CAP_AGENT_OLD, CAP_AGENT_NEW, 1),
    ('device-agent-permission-lead', CAP_AGENT_OLD, CAP_AGENT_NEW, 1),
    ('device-agent-permission-granted', CAP_AGENT_OLD, CAP_AGENT_NEW, 1),
    ('device-agent-permission-revoked', CAP_AGENT_OLD, CAP_AGENT_NEW, 1),
    ('device-agent-off', CAP_AGENT_OLD, CAP_AGENT_NEW, 1),

    # ---- (3) a command Orbyn itself runs is not a command block (docs/command-blocks.md, decision 7) ----
    ('workflow-run-result', WRR_OLD, WRR_NEW, 1),
    ('workflow-run-result',
     'A workflow run is an ordinary terminal block: command, exit code and time, the output, and Run again. The terminal tab is named after the item that ran it; a block for a command Orbyn runs has no prompt line. A line under the output says it came from the Library and which item, so the run can be traced.',
     'A workflow run shows in the terminal as the shell prints it: the command and its output. A command Orbyn itself runs is not a command block yet (blocks come only from the shell’s own marks, docs/command-blocks.md), so there is no header with an exit code and time and no Run again here. The terminal tab is named after the item that ran it. A line under the output saying it came from the Library and which item is meant to come once such a run is a block; until then the tab name is the only trace.', 1),
    ('workflow-run-result',
     'Output that holds a secret is masked as in a block.',
     'Output that holds a secret is masked on the terminal’s output stream, and the service keeps no blocks for a terminal that carries a run’s secrets.', 1),
    ('workflow-run',
     'A failed run is an ordinary failed block.',
     'A failed run shows as the shell printed it; a command Orbyn itself runs is not a command block yet (docs/command-blocks.md).', 1),
    ('tc-terminal', TCT_OLD, TCT_NEW, 1),
    ('tc-terminal',
     'Planned: Open in terminal needs an interactive terminal; the beta shows blocks for commands Orbyn itself runs, as drawn here.',
     'Planned: Open in terminal needs an interactive terminal. The tab shows plain terminal output: a command Orbyn itself runs is not a command block yet (blocks come only from the shell’s own marks, docs/command-blocks.md).', 1),

    # ---- (4) redact-chip hangs on Send to agent (block-send-chip, Planned) ----
    ('redact-chip', '<h2>Secrets: a context chip with hidden values</h2>', '<h2>Secrets: a context chip with hidden values<span class="sbb-label">Planned</span></h2>', 1),
    ('redact-chip',
     'which is a visible, deliberate step.</p>',
     'which is a visible, deliberate step. Planned: the chip in the picture is what Send to agent (block-send-chip) would put in the composer from a block, and that button is not built, so nothing in the app makes such a chip yet.</p>', 1),
    (TOC, '>Secrets: a context chip with hidden values</a>', '>Secrets: a context chip with hidden values (Planned)</a>', 1),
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
index[TOC] = 0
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
    assert found == count, 'small fixes 7: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

changed = sorted({sid for sid, o, n, c in EDITS if sid != TOC})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
# before the first section: only the TOC entry of redact-chip changes
assert new_parts[0].replace(' (Planned)</a>', '</a>') == parts[0].replace(' (Planned)</a>', '</a>')
assert new_parts[0].count(' (Planned)</a>') == parts[0].count(' (Planned)</a>') + 1
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if n == 0:
        continue
    sid = ids[n - 1]
    if sid in changed:
        assert a != b
        if sid in PICTURE:
            assert stage(a) != stage(b), 'stage did not change in ' + sid
        else:
            assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert PICTURE <= set(changed)
assert out.count('<section id="') == src.count('<section id="') == len(ids)
# the two pictures no longer draw a command block for an Orbyn-run command
for sid in PICTURE:
    p = new_parts[index[sid]]
    assert 'pd-blk' not in p and 'pd-bh' not in p, 'block left in ' + sid
for sid in ('workflow-run-result', 'workflow-run', 'tc-terminal'):
    p = new_parts[index[sid]]
    for bad in ('ordinary terminal block', 'ordinary failed block', 'the beta shows blocks for commands Orbyn', 'a block for a command Orbyn runs'):
        assert bad not in p, bad
assert new_parts[index['redact-chip']].count('sbb-label">Planned') == 1

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

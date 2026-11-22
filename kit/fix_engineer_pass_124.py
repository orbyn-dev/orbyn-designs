#!/usr/bin/env python3
"""Engineer page, pass 124 (2026-11-22; evidence per id in audit/pass-124-engineer-batch.md).

App read only with `git show origin/main:<path>` (clone HEAD never moved).
1. Library pictures: workflow-run, workflow-run-error (dialog), workflow-env, workflow-env-repo, workflow-env-apply (page) promised that values "stay hidden" /
   "are hidden in its output". The code masks a value in output only on an exact match (docs/execution-profiles-and-library.md, redaction rule 3), so the picture text
   now says so; each of the five captions says the app's own text still has the old wording.
2. block-fullscreen (Planned, kept): caption only (strip, trigger, command, 2 s caveat).
3. redact-pattern-menu: the menu rows had pencil and bin icons; SecretsSection.tsx passes none (Remove is `destructive`, drawn in the danger colour): picture redrawn.
   redact-off-project: caption cites the code for "Terminal blocks and Crew objects are not affected" (verified true).
Idempotent: a second run prints "already applied". `--out PATH` writes to PATH and leaves the artifact alone.
Asserts: per-edit counts; section ids in order and count; TOC part identical; caption-only sections have the stage byte-identical, picture sections have the stage equal to
the old stage with only the listed stage edits applied; bytes outside the edited sections identical; html.parser balance of each edited section.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

CAP_END = '</p>'

# (section id, old, new, expected count, in_stage)
EDITS = []


def stage_edit(sid, old, new):
    EDITS.append((sid, old, new, 1, True))


def cap_edit(sid, old, new):
    EDITS.append((sid, old, new, 1, False))


# 1. pictures
RUN = 'Any environment sets it lists are applied by the run, and their values stay hidden.'
RUN_NEW = 'Any environment sets it lists are applied by the run, and their values are masked in the output when they match exactly.'
ENV = 'A workflow that lists this set gets them when it runs, and they are hidden in its output.'
ENV_NEW = 'A workflow that lists this set gets them when it runs, and they are masked in its output when they match exactly.'
for sid in ('workflow-run', 'workflow-run-error'):
    stage_edit(sid, RUN, RUN_NEW)
    cap_edit(sid, CAP_END, ' The picture’s sentence about the values is worded to match: the app’s own text (UseDialog.tsx) still says they “stay hidden”.' + CAP_END)
for sid in ('workflow-env', 'workflow-env-repo', 'workflow-env-apply'):
    stage_edit(sid, ENV, ENV_NEW)
    cap_edit(sid, CAP_END, ' The picture’s sentence about the output is worded to match: the app’s own text (Pages.tsx) still says the values are “hidden in its output”.' + CAP_END)
stage_edit('workflow-env-apply', 'Values are not written to disk, and they stay hidden in blocks.',
           'Values are not written to disk, and they are masked in blocks when they match exactly.')

cap_edit('workflow-env-apply', 'values are meant to stay hidden in blocks.', 'values are meant to be masked in blocks when they match exactly.')

# 2. block-fullscreen, caption only
cap_edit('block-fullscreen',
         'the drawer would say so, show the program as it is and give it the keyboard. ',
         'the drawer would say so, show the program as it is and give it the keyboard. The blocks above the strip stay visible as they are (they are not drawn in this frame). '
         'The strip has no Stop and no Copy: Ctrl-C works in the program. ')
cap_edit('block-fullscreen',
         'Orbyn tells such a program apart by the terminal’s alternate-screen switch, not by the command’s name. ',
         'Orbyn tells such a program apart by the terminal’s alternate-screen switch, not by the command’s name or text: the trigger is a running block that the service reports with fullscreen=true. '
         'The command in the strip is the block’s own (redacted) command, as plain text; when it is null the strip drops the “ · …” part. '
         'Caveat: the service sets fullscreen when it sees the switch, and the web reads the blocks every 2 s while one runs, so for about 2 s after the program starts the block can still read as a normal running block. ')

# 3. redact-pattern-menu, redact-off-project
OLD_MENU = ('role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edit<span class="k"></span></div>'
            '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Remove<span class="k"></span></div>')
NEW_MENU = ('role="menuitem" tabindex="0">Edit<span class="k"></span></div>'
            '<div class="mi red" role="menuitem" tabindex="0">Remove<span class="k"></span></div>')
stage_edit('redact-pattern-menu', OLD_MENU, NEW_MENU)
cap_edit('redact-pattern-menu', 'The ⋯ on a pattern row opens a menu with Edit and Remove. ',
         'The ⋯ on a pattern row opens a menu with Edit and Remove: two text rows with no icons (the app passes none), Remove in the danger colour (SecretsSection.tsx). ')
cap_edit('redact-off-project', 'Terminal blocks and Crew objects are not affected: the ledger and Crew objects stay locked on.',
         'Terminal blocks and Crew objects are not affected: the terminal’s redactor reads no project (it is one set for every project), and the ledger and Crew objects use a locked redactor that no setting reaches (crates/orbyn-core/src/redaction/api.rs).')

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
    return p.count(new) >= 1 and (old not in p.replace(new, ''))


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
assert 'use href="#i-trash"' not in stage(new_parts[index['redact-pattern-menu']])
for sid in ('workflow-run', 'workflow-run-error', 'workflow-env', 'workflow-env-repo', 'workflow-env-apply'):
    assert 'stay hidden' not in stage(new_parts[index[sid]]) and 'are hidden in its output' not in stage(new_parts[index[sid]]), sid
# no workflow-* picture still promises hidden values
for sid in ids:
    if sid.startswith('workflow-'):
        assert not re.search(r'>[^<>]*(stay hidden|are hidden in)[^<>]*<', stage(new_parts[index[sid]])), sid

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))

#!/usr/bin/env python3
"""Crew Motion page, pass 155: the spec labels of the 23 demo sections (Trigger, What moves, Duration, Easing, Reduced motion, Notes, in
`.cmspec dt`) and the two column labels above every pair (Full motion, Reduced motion, `.mlabel`) were var(--ink3): 3.10:1 (Light), 4.19:1
(Dark and Dim), measured from rendered pixels in pass 152. Designer ruling: they take var(--ink2), the colour the spec table's own cells
(`.cmspec dd`, `.mspec`, `.mtok td`) already use, so they read >= 4.5 in all three themes. It is page chrome, not an app surface: no app token
changes. Idempotent; `--out PATH` writes elsewhere. Asserts: each old rule occurs once, and the only difference is the two colours."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'crew-motion.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
EDITS = [
    ('.cmspec dt{color:var(--ink3)}', '.cmspec dt{color:var(--ink2)}'),
    ('.mlabel{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--ink3)}',
     '.mlabel{font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--ink2)}'),
]
if all(new in src and old not in src for old, new in EDITS):
    print('already applied: nothing to do')
    sys.exit(0)
out = src
for old, new in EDITS:
    assert out.count(old) == 1, (old, out.count(old))
    out = out.replace(old, new)
assert len(out) == len(src) and out.count('\n') == src.count('\n')
back = out
for old, new in EDITS:
    back = back.replace(new, old)
assert back == src
open(OUT or PATH, 'w', encoding='utf-8').write(out)
print('wrote %s' % (OUT or PATH))

#!/usr/bin/env python3
"""Crew Motion page, pass 152: the header row of the two tables in "Rules these demos follow" read 3.42:1 (Light) and 3.85:1 (Dark, Dim),
measured from rendered pixels (11 px, uppercase, var(--ink3) on var(--chip)). It is the page's own spec table, not an app surface, so the
page rule `.mtok th` takes var(--ink2), the colour the cells of the same table already use (>= 4.5 in all three themes). No app token changes.
Idempotent; `--out PATH` writes elsewhere. Asserts: the old rule occurs once, nothing else differs."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'crew-motion.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
OLD = '.mtok th{font-weight:400;text-align:left;font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--ink3);padding:8px 8px 6px 0}'
NEW = OLD.replace('color:var(--ink3)', 'color:var(--ink2)')
if NEW in src and OLD not in src:
    print('already applied: nothing to do')
    sys.exit(0)
assert src.count(OLD) == 1, src.count(OLD)
out = src.replace(OLD, NEW)
assert len(out) == len(src) and out.count('\n') == src.count('\n')
assert out.replace(NEW, OLD) == src
open(OUT or PATH, 'w', encoding='utf-8').write(out)
print('wrote %s' % (OUT or PATH))

#!/usr/bin/env python3
"""Run page small text (size note, mini-page label) was 4.3:1 in Light; use t2 (idempotent)."""
import pathlib
p = pathlib.Path(__file__).resolve().parent.parent / 'artifacts' / 'engineer-designs.html'
s = p.read_text(encoding='utf-8')
a = '.pf-opt .pf-sz{color:var(--t3);font-size:11.5px'
b = '.pf-mini .pf-mp{font-size:10.5px;color:var(--t3)}'
n = s.count(a) + s.count(b)
s = s.replace(a, a.replace('--t3', '--t2')).replace(b, b.replace('--t3', '--t2'))
p.write_text(s, encoding='utf-8')
print('replaced', n)

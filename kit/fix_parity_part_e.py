"""Engineer Designs, Part E (Warp-inspired features W2, W3, W9, W10): smart terminal input (input-*), plain English in the terminal (english-*),
the Library of workflows, prompts and env sets (workflow-*) and CLI-agent attention (attention-*). Idempotent: does nothing once input-single exists.
Run from the repo root. python3 kit/fix_parity_part_e.py [--out PATH] writes to another file instead (used for preview builds)."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_e_lib  # noqa: E402
import parity_e_term  # noqa: E402
import parity_e_work  # noqa: E402
import parity_e_attn  # noqa: E402
from parity_b_lib import Base  # noqa: E402

P = 'artifacts/engineer-designs.html'
OUT = P
if '--out' in sys.argv:
    OUT = sys.argv[sys.argv.index('--out') + 1]
s = open(P).read()
if 'id="input-single"' in s:
    sys.exit(0)

s = s.replace('</style>', parity_e_lib.PE_CSS + '</style>', 1)
B = Base(s)
fr_term = parity_e_term.build(B, s)
fr_work = parity_e_work.build(B, s)
fr_attn = parity_e_attn.build(B, s)
allf = fr_term + fr_work + fr_attn
ids = [i for i, _, _ in allf]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
for i in ids:
    assert 'id="%s"' % i not in s, i


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


def insert_after(s, anchor_id, items):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    s = s[:b] + ''.join(h for _, _, h in items) + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (i, h2(h)) for i, _, h in items)
    return s[:m.end()] + links + s[m.end():]


s = insert_after(s, 'block-narrow', fr_term)
s = insert_after(s, 'panel-launcher-crew', fr_work)
s = insert_after(s, 'x-term-agent', [x for x in fr_attn if not x[0].startswith('attention-settings')])
st = [x for x in fr_attn if x[0].startswith('attention-settings')]
if st:
    s = insert_after(s, 's-general', st)
n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(OUT, 'w').write(s)
print('sections', n, 'new', len(ids))

"""Engineer Designs, Part C PR 2: Usage (environment, Claude windows, other providers), Welcome (computers, agents), host picker, scoped access,
Claude task lists, rich questions, update tracks and the native spec sheets. Idempotent: does nothing if usage-env-filter exists. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_c  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="usage-env-filter"' in s:
    sys.exit(0)

s = s.replace('</style>', parity_c.PC_CSS + '</style>', 1)
fr = parity_c.frames(s)


def sid(h):
    return re.search(r'<section id="([^"]+)"', h).group(1)


def title(h):
    return re.search(r'<h2>(.*?)</h2>', h, re.S).group(1)


allids = [sid(h) for g in fr.values() for h in g]
assert len(allids) == len(set(allids)), [i for i in allids if allids.count(i) > 1]
for i in allids:
    assert 'id="%s"' % i not in s, i


def insert_after(s, anchor_id, htmls):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    return s[:b] + ''.join(htmls) + s[b:]


def nav_after(s, anchor_id, htmls):
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (sid(h), title(h)) for h in htmls)
    return s[:m.end()] + links + s[m.end():]


PLACE = [('usage', 'usage-limits'), ('welcome', 'welcome-access'), ('host', 's-x-source-states'), ('scopes', 's-x-maint-diag-states'),
         ('tasklist', 'tc-plan'), ('question', 'question'), ('tracks', 's-x-maint-updates-states'), ('spec', 'update-notes-library')]
for g, anchor in PLACE:
    s = insert_after(s, anchor, fr[g])
    s = nav_after(s, anchor, fr[g])

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new', len(allids))

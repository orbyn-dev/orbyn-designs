"""Engineer Designs, Part D (Warp-inspired features W1, W4, W5, W6, W7, W8): command blocks (block-*), secret redaction (redact-*), code editor tab (editor-*),
Changes hunk actions (hunk-*), batched review feedback (review-comments-send-*), execution profiles (profile-*). Adds Crew and Secrets to the Settings categories of every
Settings frame. Idempotent: does nothing once block-default exists. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_d_lib  # noqa: E402
import parity_d_settings  # noqa: E402
import parity_d_term  # noqa: E402
import parity_d_edit  # noqa: E402
from parity_b_lib import Base  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="block-default"' in s:
    sys.exit(0)

# ---- Settings categories (Crew, Secrets) in every Settings frame
s, nav_n = parity_d_settings.add_nav(s)
assert nav_n > 100, nav_n

s = s.replace('</style>', parity_d_lib.PD_CSS + '</style>', 1)
B = Base(s)
fr_term = parity_d_term.build(B, s)
fr_edit = parity_d_edit.build(B, s)
fr_set = parity_d_settings.build(B, s)
allf = fr_term + fr_edit + fr_set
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


term_items = [x for x in fr_term]
edit_items = [x for x in fr_edit if x[0].startswith('editor-')]
hunk_items = [x for x in fr_edit if x[0].startswith('hunk-')]
rev_items = [x for x in fr_edit if x[0].startswith('review-comments-')]
set_items = fr_set
s = insert_after(s, 'x-term-empty', term_items)
s = insert_after(s, 'explorer-file-tab', edit_items)
s = insert_after(s, 'comment-crew-menu', hunk_items)
s = insert_after(s, 'review-comments-narrow', rev_items)
s = insert_after(s, 'snapshot-settings-linux', set_items)

# ---- the older file tab frame now shows the editor
a = s.index('<section id="explorer-file-tab"')
b = s.index('</section>', a) + 10
sec = s[a:b]
i = sec.index('<aside class="panel">')
j = sec.index('</aside>', i) + 8
sec = sec[:i] + parity_d_edit.file_tab_panel() + sec[j:]
sec = sec.replace('and the file opens read-only with Open in editor.', 'and the file opens in the editor (see Editor: a file opened from the left bar).')
s = s[:a] + sec + s[b:]

s, fit_n = parity_d_settings.fit_nav_heights(s)
n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new', len(ids), 'settings frames with the new categories', nav_n, 'taller', fit_n)

#!/usr/bin/env python3
"""A comment whose lines changed is Out of date (Engineer Designs), pass 40c (2026-11-21), run after kit/fix_engineer_warp_beta_b.py.

Source (orbyn-engineering web #901, parity D19; read only): web/src/product/composer/annotationRemap.ts (a comment follows its lines only when every line is still
there, unchanged and in one block; otherwise it is stale, keeps its old position and excerpt, and is never moved to different text; a stale comment stays stale)
and web/src/features/panels/files/FileComments.tsx (the list shows the comment's label, then the words "Out of date: the file was edited", the comment, and Remove comment).
New: editor-comment-out-of-date (after editor-comment, one TOC link, screen count +1). The editor has no narrow comment frame, so none is added.
Idempotent: nothing to do once the frame exists. Counts asserted.
"""
import os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
if '<section id="editor-comment-out-of-date">' in src:
    print('out-of-date comment frame already present: nothing to do'); sys.exit(0)
a = src.index('<section id="editor-comment">'); b = src.index('</section>', a) + len('</section>')
t = src[a:b]
new = t.replace('<section id="editor-comment">', '<section id="editor-comment-out-of-date">', 1)
new = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Editor: a comment that is out of date</h2><p>When the lines a comment points at are edited, deleted or split by an insert, the comment is out of date. '
  'It stays where it was, keeps its text and the line it was written on, and says “Out of date: the file was edited”. It is never moved to other lines, and an edit made later does not bring it back. '
  'Remove comment is the one act: the comment cannot be answered or resolved against lines that are no longer there. A comment whose lines are all still there, unchanged and in one block, follows them to their new numbers instead.</p>', new, count=1, flags=re.S)
old_line = re.search(r'<div class="pd-l pd-cur pd-dot"><i>16</i><code>.*?</code></div>', new, re.S).group(0)
new_line = '<div class="pd-l pd-cur pd-dot"><i>16</i><code>  <span class="pd-k">return</span> <span class="pd-f">inside</span>(next) ? next : <span class="pd-f">homePath</span>(req)</code></div>'
assert new.count(old_line) == 1
new = new.replace(old_line, new_line)
m = re.search(r'<div class="cmt2">.*?</div></div>', new, re.S)
assert m and new.count('<div class="cmt2">') == 1
card = ('<div class="cmt2"><span><b>You</b> · Also allow relative paths like <span class="mono" style="font-size:11.5px">./settings</span>.</span>'
        '<span class="t3" style="display:flex;align-items:center;gap:6px"><svg class="ic xs" aria-hidden="true"><use href="#i-alert"/></svg>Out of date: the file was edited</span>'
        '<span class="t3 mono" style="font-size:11.5px">Was: return inside(next) ? next : &quot;/&quot;</span>'
        '<div class="row"><span class="ghost" style="height:24px">Remove comment</span></div></div>')
new = new[:m.start()] + card + new[m.end():]
src = src[:b] + new + src[b:]
toc = re.search(r'<a href="#editor-comment">([^<]*)</a>', src)
assert toc and src.count(toc.group(0)) == 1
src = src.replace(toc.group(0), toc.group(0) + '<a href="#editor-comment-out-of-date">Editor: a comment that is out of date</a>')
m2 = re.search(r'(\d+) screens, each drawn', src); src = src.replace(m2.group(0), '%d screens, each drawn' % (int(m2.group(1)) + 1), 1)
class D(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=False); s.d = 0; s.low = 0
    def handle_starttag(s, tag, at):
        if tag == 'div': s.d += 1
    def handle_endtag(s, tag):
        if tag == 'div': s.d -= 1; s.low = min(s.low, s.d)
p = D(); p.feed(new); assert (p.d, p.low) == (0, 0), (p.d, p.low)
open(PATH, 'w', encoding='utf-8').write(src)
print('out-of-date comment frame added')

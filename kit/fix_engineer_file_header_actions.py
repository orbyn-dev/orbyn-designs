#!/usr/bin/env python3
"""Engineer pass 22 (2026-11-19): the Actions menu on every Changes file header (sweep of the one drawn for changes-default and changes-narrow in kit/fix_engineer_found_18.py).
Compared with the real app (read only, orbyn-engineering origin/main): web/src/features/panels/diff/FileView.tsx is the only place that draws a Changes file header (class fh2, used once
from DiffPanel.tsx). Its header is always: change letter, path, [Rendered/Source for a Markdown file], +N -N (or "conflict", nothing for a binary file), an Open in editor button
(named "Open" for a binary file), then a MenuButton whose IconButton is `aria-label="Actions for <file.path>"`, className fmore, a MoreHorizontal (14) icon, menu items Open in editor and
Copy path. Nothing hides or disables it: there is no condition on binary, deleted, conflicted, renamed, added, markdown, or the scope (Working tree, Turn, Commit, Compare). So every fh2 gets it.

Four frames already drew the button but named it "File actions" (the app names it "Actions for <path>"): renamed here, and the open menu of changes-file-menu with them.

Idempotent: python3 kit/fix_engineer_file_header_actions.py edits artifacts/engineer-designs.html in place; a second run changes nothing. Every edit is inside a file header (or the one
menu label of changes-file-menu), so every byte outside the changed sections stays as it was.
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

HEAD = re.compile(r'<div class="fh2">(.*?)</div>(?=<)', re.S)
NAME = re.compile(r'<span class="nm">(.*?)</span>')


def button(path):
    lab = html.escape(path, quote=True)
    return ('<span class="icb" role="button" aria-haspopup="menu" aria-label="Actions for %s" title="Actions for %s">'
            '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>' % (lab, lab))


STATS = {'headers': 0, 'frames': set(), 'added': [], 'renamed': [], 'already': []}
current = [None]


def fix_header(m):
    inner = m.group(1)
    sid = current[0]
    STATS['headers'] += 1
    STATS['frames'].add(sid)
    nm = NAME.findall(inner)
    if len(nm) != 1:
        sys.exit('%s: expected one name in a file header, found %d' % (sid, len(nm)))
    path = html.unescape(nm[0])
    lab = html.escape(path, quote=True)
    if 'aria-haspopup="menu"' in inner:
        if 'aria-label="File actions" title="File actions"' in inner:
            inner = inner.replace('aria-label="File actions" title="File actions"', 'aria-label="Actions for %s" title="Actions for %s"' % (lab, lab))
            STATS['renamed'].append(sid)
        else:
            if 'aria-label="Actions for %s"' % lab not in inner:
                sys.exit('%s: a menu button that is neither File actions nor Actions for the path' % sid)
            STATS['already'].append(sid)
    else:
        if inner.count('role="button"') != 1:
            sys.exit('%s: expected exactly one button (Open in editor / Open) before adding Actions' % sid)
        inner += button(path)
        STATS['added'].append(sid)
    return '<div class="fh2">%s</div>' % inner


out = []
pos = 0
secs = [(m.group(1), m.start()) for m in re.finditer(r'<section id="([^"]+)"', src)]
for sid, a in secs:
    b = src.index('</section>', a) + len('</section>')
    sec = src[a:b]
    if '<div class="fh2">' not in sec:
        continue
    current[0] = sid
    new = HEAD.sub(fix_header, sec)
    if sid == 'changes-file-menu':
        old_menu = '<div class="menu" role="menu" aria-label="File actions"'
        new_menu = '<div class="menu" role="menu" aria-label="Actions for auth/redirect.ts"'
        if old_menu in new:
            if new.count(old_menu) != 1:
                sys.exit('menu label found %d times' % new.count(old_menu))
            new = new.replace(old_menu, new_menu)
        elif new_menu not in new:
            sys.exit('changes-file-menu: no menu label found')
    out.append((a, b, new))

for a, b, new in reversed(out):
    src = src[:a] + new + src[b:]

assert STATS['headers'] == 109 and len(STATS['frames']) == 109, (STATS['headers'], len(STATS['frames']))
assert len(STATS['added']) + len(STATS['renamed']) + len(STATS['already']) == 109
assert (len(STATS['added']), len(STATS['renamed']), len(STATS['already'])) in ((103, 4, 2), (0, 0, 109)), \
    (len(STATS['added']), len(STATS['renamed']), len(STATS['already']))
assert src.count('aria-haspopup="menu" aria-label="Actions for ') >= 109
# The two Explorer file-list menus (left:2px) are a different menu and keep their name.
assert src.count('aria-label="File actions"') == 2 and 'aria-haspopup="menu" aria-label="File actions"' not in src
open(PATH, 'w', encoding='utf-8').write(src)
print('file headers: %d in %d frames; Actions added %d, renamed from File actions %d, already right %d'
      % (STATS['headers'], len(STATS['frames']), len(STATS['added']), len(STATS['renamed']), len(STATS['already'])))

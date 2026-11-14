#!/usr/bin/env python3
"""Engineer Designs: two follow-ups to #247 (Products Research rulings).

1. explorer-threads-files-pair: the description now says the New file (+) tool is Planned (the glyph stays drawn).
   (explorer-switch-narrow already says it in its description; the card sentence of the pair frame was done in #247.)
2. New frame explorer-other-worktree-file-menu, placed after explorer-file-menu, with its entry in the contents list:
   the short file menu for a file of ANOTHER worktree in the left-bar Files view. Labels, order and shortcuts are the
   code's (orbyn-dev/orbyn-engineering main b5d3f182, web/src/features/workspace/explorer/Explorer.tsx openMenu):
   Open (shortcut ↵), a separator, Copy path, Copy relative path. Open in an outside editor, Add to this thread and
   Reveal in Finder are only built for a file inside the open thread's own folder, so they are not in this menu.

Idempotent: run from the repository root, twice gives identical output.
  python3 kit/fix_explorer_extras.py
Only artifacts/engineer-designs.html changes: the pair description, the new section and one contents entry.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

NEW_ID = 'explorer-other-worktree-file-menu'
NEW_TITLE = 'Left bar: file menu of another worktree'
PILL = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


# ---- 1. pair: the description says New file (+) is Planned
a, b = span('explorer-threads-files-pair')
sec = src[a:b]
OLD1 = 'The last view is remembered for each person, and opening a file from Files opens it as an editor tab.'
NEW1 = ('The last view is remembered for each person, and opening a file from Files opens it as an editor tab. '
        'The tools at the right of the switch in the Files view are Collapse all and Refresh; the New file (+) button drawn between them is ' + PILL + ': the app has no New file button there today.')
if NEW1 in sec:
    pass
elif sec.count(OLD1) == 1:
    src = src[:a] + sec.replace(OLD1, NEW1) + src[b:]
else:
    sys.exit('pair description sentence not found')

# ---- 2. the new frame, built from explorer-file-menu (same window, chrome, thread, Changes panel)
if '<section id="%s"' % NEW_ID not in src:
    a, b = span('explorer-file-menu')
    base = src[a:b]

    def rep(s, old, new):
        if s.count(old) != 1:
            sys.exit('not found exactly once: %r' % old[:70])
        return s.replace(old, new)

    DOC = '<svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg>'
    CHV_D = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
    CHV_R = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
    FOLDER = '<svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>'
    BRANCH = '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>'

    def row(depth, inner, cls=''):
        return '<div class="x2r%s" role="treeitem" style="--d:%d">%s</div>' % (' ' + cls if cls else '', depth, inner)

    def file_row(name, cls=''):
        return row(4, DOC + '<span class="nm">%s</span>' % name, cls)

    # the tree: main (another worktree of the same project, Read-only) unfolded with auth/ open; the thread's own worktree folded
    i = base.index('<div class="x2r" role="treeitem" style="--d:2">' + CHV_R + BRANCH + '<span class="nm">main</span></div>')
    j = base.index('<div class="x2r" role="treeitem" style="--d:2">' + CHV_R + BRANCH + '<span class="nm">feat/crew-map</span></div>')
    new_rows = (
        row(2, CHV_D + BRANCH + '<span class="nm">main</span><span class="n t3" style="font-size:11px">Read-only</span>')
        + row(3, CHV_D + FOLDER + '<span class="nm">auth</span>')
        + file_row('redirect.ts')
        + file_row('redirect.test.ts', 'mopen')
        + file_row('session.ts')
        + row(3, CHV_R + FOLDER + '<span class="nm">web</span>')
        + row(2, CHV_R + BRANCH + '<span class="nm">fix/login</span><span class="xdot" role="img" aria-label="Current worktree" title="Current worktree"></span>', 'cur')
    )
    sec = base[:i] + new_rows + base[j:]

    # the menu: the code's menu for a file of another worktree (Explorer.tsx openMenu: owned is false)
    m0 = sec.index('<div class="menu" role="menu" aria-label="File actions"')
    m1 = sec.index('</div></div></main>', m0) + len('</div></div>')
    MI = '<div class="mi" role="menuitem" tabindex="0">'
    COPY = '<svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>'
    menu = ('<div class="menu" role="menu" aria-label="File actions" style="left:2px;top:%(top)dpx;width:%(w)dpx">'
            + MI + DOC + 'Open<span class="k">↵</span></div>'
            + '<div class="msep"></div>'
            + MI + COPY + 'Copy path<span class="k"></span></div>'
            + MI + COPY + 'Copy relative path<span class="k"></span></div></div>') % {'top': 704, 'w': 200}
    sec = sec[:m0] + menu + sec[m1:]
    if not sec.endswith('</main></div></div></div></section>'):
        sys.exit('tail of the new section changed')

    sec = rep(sec, '<section id="explorer-file-menu"><h2>Left bar: file menu</h2>',
              '<section id="%s"><h2>%s</h2>' % (NEW_ID, NEW_TITLE))
    p0 = sec.index('<p>')
    p1 = sec.index('</p>', p0) + 4
    desc = ('<p>Right click on a file of another worktree, here a file in main while the open thread runs in fix/login. '
            'The menu is shorter than the one for the thread’s own files because another worktree is read-only: Open opens the file in a read-only editor tab, '
            'and Copy path and Copy relative path copy the file’s full path and its path inside that worktree. '
            'Open in an outside editor, Add to this thread and Reveal in Finder are left out, because they are for a file inside the open thread’s own folder. '
            'The menu for the thread’s own files is on the previous frame.</p>')
    sec = sec[:p0] + desc + sec[p1:]
    a, b = span('explorer-file-menu')
    src = src[:b] + sec + src[b:]

    m = re.search(r'<a href="#explorer-file-menu">.*?</a>', src)
    src = src[:m.end()] + '<a href="#%s">%s</a>' % (NEW_ID, NEW_TITLE) + src[m.end():]

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')

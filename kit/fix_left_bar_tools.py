"""Engineer Designs: the Files view of the left bar keeps the nav rows exactly like the Threads view.

Decision of record (Products Research): the nav rows stay visible in both views in the same order, so the Tools group is
expanded in Files too (it was a folded "Tools 6" row). In every explorer-* frame the folded row is replaced by the same
Tools block the Threads view draws (group label plus the six tool rows), so the rows below sit at the same heights in both
views. The tree sits below the nav rows and keeps its bottom fade (the sidebar scrolls). Windows of explorer-* frames get
TOOLS_DELTA px more height so the tree keeps the room it had; nothing else changes size. Also:
  - explorer-worktree-menu: the worktree row the menu opened from is marked (.mopen).
  - the menus of explorer-worktree-menu / explorer-file-menu move down by the same delta.
  - descriptions that said "folds into one row" are corrected; Components left-bar-switch / explorer-tree say it too.
Idempotent. Run from the repo root after fix_left_bar_switch.py:  python3 kit/fix_left_bar_tools.py [artifact ...]"""
import re
import sys

TOOLS_DELTA = 164  # px; measured: the expanded block is 193 px, the folded row it replaces 29 px
CSS = """
/* left bar: the row a menu opened from (lbt-) */
.x2r.mopen{background:var(--raise);box-shadow:inset 0 0 0 1px var(--line)}
"""
MARK = 'lbtools-v1'


def tools_block(s):
    """The Tools group of the Threads view, copied from the shell-console frame so both views draw the same rows."""
    k = s.find('<section id="shell-console"')
    a = s.find('<div class="grp" style="padding:10px 8px 3px">Tools</div>', k)
    b = s.find('<div class="grp pg">', a)
    blk = s[a:b]
    assert blk.count('nav tool') == 6, blk.count('nav tool')
    return blk


def fix_engineer(s):
    if MARK in s:
        return s, 0
    tb = tools_block(s)
    n = 0
    out, pos = [], 0
    for m in re.finditer(r'<section id="(explorer-[^"]+)"[^>]*>.*?</section>', s, re.S):
        sid, sec = m.group(1), m.group(0)
        new = re.sub(r'<div class="nav x2tools">.*?</div>', lambda _: tb, sec, flags=re.S)
        if new == sec:
            continue
        new = new.replace('<div class="app uni has-side">',
                          '<div class="app uni has-side" style="height:%dpx">' % (700 + TOOLS_DELTA), 1)
        new = new.replace('Tools (the six tool pages) folds into one row.',
                          'The nav rows, Tools included, look the same in Threads and in Files, so the rows below them sit at the same heights; the tree sits below and the bar scrolls.')
        new = new.replace('The builder tools are a folded row in Files to leave room for the tree',
                          'The builder tools stay expanded in both views, and the tree scrolls below them')
        if sid == 'explorer-worktree-menu':
            new = new.replace('<div class="x2r cur" role="treeitem" style="--d:2">', '<div class="x2r cur mopen" role="treeitem" style="--d:2" aria-haspopup="menu" aria-expanded="true">', 1)
            new = new.replace('left:2px;top:492px;width:210px', 'left:2px;top:%dpx;width:210px' % (492 + TOOLS_DELTA))
        if sid == 'explorer-switch-narrow':  # same middle ellipsis as explorer-narrow at 180 px
            new = new.replace('>redirect.ts<', '>re…ect.ts<').replace('>redirect.test.ts<', '>re…test.ts<')
        if sid == 'explorer-file-menu':
            new = new.replace('left:2px;top:448px;width:220px', 'left:2px;top:%dpx;width:220px' % (448 + TOOLS_DELTA))
        out.append((m.start(), m.end(), new))
        n += 1
    for a, b, new in reversed(out):
        s = s[:a] + new + s[b:]
    s = s.replace('</style>', CSS.replace('(lbt-)', '(%s)' % MARK) + '</style>', 1)
    return s, n


def fix_components(s):
    if 'lbtools-note' in s:
        return s, 0
    note = ('<div class="lbtools-note" style="max-width:720px;margin:14px 0 0;color:var(--t2);font-size:13px;line-height:1.5">'
            'The nav rows stay in both views in the same order, Tools expanded in both, so the switch and the rows below it never move when you change view. %s</div>')
    n = 0
    for sid, txt in (('left-bar-switch', 'Only what is under the switch changes: the thread list in Threads, the file tree in Files.'),
                     ('explorer-tree', 'The tree sits under the nav rows and the switch; the bar scrolls, and the tree fades at the bottom edge.')):
        k = s.find('<section id="%s"' % sid)
        if k < 0:
            continue
        e = s.find('</section>', k)
        s = s[:e] + note % txt + s[e:]
        n += 1
    return s, n


def main(paths):
    for p in paths:
        s = open(p, encoding='utf-8').read()
        if p.endswith('engineer-designs.html'):
            s, n = fix_engineer(s)
        elif p.endswith('components.html'):
            s, n = fix_components(s)
        else:
            continue
        open(p, 'w', encoding='utf-8').write(s)
        print(p, n)


if __name__ == '__main__':
    main(sys.argv[1:] or ['artifacts/engineer-designs.html', 'artifacts/components.html'])

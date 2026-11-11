"""Engineer Designs: the left bar gets a Threads | Files switch (decision of record, Products Research).

The explorer is a second view in the same left bar, not a replacement. The switch replaces the "Projects" label in the
section header row (no extra height, the first control still starts 56 px from the top). Threads is the default and shows the
classic project and thread list; Files shows the explorer. The nav rows stay in both views in the same order, with Crew
directly after Pull requests. Below ~204 px of sidebar the switch collapses to two icons. Applied to every <aside class="side">
of the artifact(s) given on the command line (default: engineer-designs.html and components.html); pass artifacts/crew-designs.html
later to bring the Crew page along. Adds two frames (explorer-threads-files-pair, explorer-switch-narrow) and a Components section
(left-bar-switch). Idempotent. Run from the repo root:  python3 kit/fix_left_bar_switch.py [artifact ...]"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_b_lib import Base, section_of  # noqa: E402
from shell2_lib import left_bar, project_tree, files_rows, svg  # noqa: E402

CSS = """
/* left bar switch: Threads | Files (lb-) */
.grp.pg .lbsw{display:inline-flex;align-items:center;gap:1px;height:22px;padding:1px;border-radius:8px;background:var(--sel);text-transform:none;letter-spacing:0;font-size:12px;font-weight:500;line-height:1;flex:none}
.lbsw .lbt{display:inline-flex;align-items:center;justify-content:center;height:20px;padding:0 9px;border-radius:7px;color:var(--t2);white-space:nowrap}
.lbsw .lbt.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.lbsw .lbt .ic{width:14px;height:14px}
.lbsw .lbt.hov:not(.on){color:var(--t1);background:var(--raise)}
.lbsw .lbt.pr{background:var(--line);color:var(--t1)}
.lbsw .lbt.kf{outline:2px solid var(--t1);outline-offset:1px}
.lbsw.n .lbt{padding:0;width:26px}
.side .nav.pr .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.lbp{padding:60px 28px 28px;display:flex;flex-direction:column;gap:14px;color:var(--t2);font-size:13px;line-height:1.55;min-width:0}
.lbp h3{margin:0;font-size:14px;font-weight:600;color:var(--t1)}
.lbp .lbc{border-radius:12px;background:var(--raise);padding:14px 16px;display:flex;flex-direction:column;gap:6px}
.lbp .lbc b{color:var(--t1);font-weight:600}
.lbp .lbc span{color:var(--t2)}
.lbp .lbc .st{align-self:flex-start}
.lb-stt{display:flex;flex-direction:column;gap:6px}
.lb-stt .cap{font-size:12px;color:var(--t3)}
.lb-box{width:224px;border:1px solid var(--line);border-radius:10px;background:var(--side,var(--raise));padding:6px 10px}
.lb-box.w{width:180px}
"""

CREW = re.compile(r'<div class="nav[^"]*"><svg class="ic[^"]*"[^>]*><use href="#i-users"/></svg>Crew(?:<span class="n[^"]*">[^<]*</span>)?</div>')
PR = re.compile(r'<div class="nav[^"]*"><svg class="ic[^"]*"[^>]*><use href="#i-pr"/></svg>Pull requests(?:<span class="n[^"]*">[^<]*</span>)?</div>')
PG = re.compile(r'<div class="grp pg"><span>Projects</span><span class="pgi">(.*?)</span></div>', re.S)
ASIDE = re.compile(r'<aside class="(side[^"]*)">(.*?)</aside>', re.S)
COLS = re.compile(r'grid-template-columns:(\d+)px')


def side_width(text, pos):
    """Width in px of the sidebar that starts at pos: the column of the nearest ebody grid before it (the Nth column for the Nth sidebar of that grid)."""
    e = text.rfind('<div class="ebody"', 0, pos)
    if e < 0:
        return 999
    cols = re.match(r'<div class="ebody" style="grid-template-columns:([^";]+)', text[e:e + 200])
    if not cols:
        return 999
    tracks = cols.group(1).split()
    idx = len(re.findall(r'<aside class="side', text[e:pos]))
    if idx >= len(tracks):
        return 999
    px = re.match(r'(\d+)px$', tracks[idx])
    return int(px.group(1)) if px else 999


def tab(label, icon, on, narrow, cls=''):
    inner = svg(icon, 'ic') if narrow else label
    return ('<span class="lbt%s%s" role="tab" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
            % (' on' if on else '', (' ' + cls) if cls else '', 'true' if on else 'false', label, label, inner))


def switch(files, narrow, states=None):
    states = states or {}
    return ('<span class="lbsw%s" role="tablist" aria-label="Left bar view">%s%s</span>'
            % (' n' if narrow else '', tab('Threads', 'i-chat', not files, narrow, states.get('Threads', '')),
               tab('Files', 'i-folder', files, narrow, states.get('Files', ''))))


def files_icons():
    return ''.join('<i role="button" aria-label="%s" title="%s">%s</i>' % (a, a, svg('i-' + i, 'ic sm'))
                   for a, i in (('Collapse all', 'minus'), ('New file', 'plus'), ('Refresh', 'refresh')))


def transform(s):
    """Crew after Pull requests and the Threads | Files switch in every left bar. Returns (html, asides changed)."""
    n = [0]

    def one(m):
        cls, inner = m.group(1), m.group(2)
        new = inner
        pm, cm = PR.search(new), CREW.search(new)
        if pm and cm and cm.start() != pm.end() and not (cm.start() < pm.start()):
            crew = cm.group(0)
            new = new[:cm.start()] + new[cm.end():]
            pm = PR.search(new)
            new = new[:pm.end()] + crew + new[pm.end():]
        if 'lbsw' not in new:
            files = 'x2side' in cls and 'lbthreads' not in cls
            narrow = side_width(m.string, m.start()) <= 204

            def pg(g):
                icons = files_icons() if files else g.group(1)
                return '<div class="grp pg">%s<span class="pgi">%s</span></div>' % (switch(files, narrow), icons)
            new = PG.sub(pg, new, count=1)
            if 'lbsw' not in new and 'Needs you</span>' in new and '<div class="search">' in new:
                # the ledger layout groups threads by state instead of by project: the switch sits under the search
                sm = re.search(r'<div class="search">.*?</div>', new, re.S)
                row = '<div class="grp pg" style="padding-top:8px">%s<span class="pgi"></span></div>' % switch(files, narrow)
                new = new[:sm.end()] + row + new[sm.end():]
        if new != inner:
            n[0] += 1
        return '<aside class="%s">%s</aside>' % (cls, new)
    return ASIDE.sub(one, s), n[0]


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


def insert_after(s, anchor_id, sid, html):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    s = s[:b] + html + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    return s[:m.end()] + '<a href="#%s">%s</a>' % (sid, h2(html)) + s[m.end():]


def pair_frames(s):
    B = Base(s)
    threads = ASIDE.search(section_of(s, 'shell-console')).group(0).replace('<aside class="side">', '<aside class="side x2side lbthreads">', 1)
    threads = re.sub(r'<div class="nav sub"><span class="nm">Settings scoped rows</span>.*?</div>', '', threads, flags=re.S)
    threads = re.sub(r'<div class="nav pr">(?:(?!<div).)*?orbyn-engine<span class="pa".*?</span></div>', '', threads, flags=re.S)
    threads = re.sub(r'(<svg class="ic pi"[^>]*>.*?</svg>|<span class="sw"[^>]*></span>)([^<]+)(<span class="n|<span class="pa")', r'\1<span class="nm">\2</span>\3', threads, flags=re.S)
    files = left_bar(project_tree(files_rows()))
    desc = ('The left bar has two views behind one switch at the top of the Projects section: <b>Threads</b> (the default, the classic project and thread list) and <b>Files</b> '
            '(the explorer: project → worktrees and branches → file tree). The nav rows (New thread, Pull requests, Crew, Usage, Scheduled tasks and the tools) stay in both views, in the same order, '
            'with Crew directly after Pull requests. The last view is remembered for each person, and opening a file from Files opens it as an editor tab. '
            'On the left the Threads view, on the right the Files view of the same window.')
    side_w = ('Below about 204 px of sidebar the switch collapses to two icons (Threads, Files) with the same two states. The file-tree actions at the right of the Projects row '
              '(Collapse all, New file, Refresh) replace the project actions (Search, Filter, Add project) in the Files view.')
    ph = ('<main class="emain"><div class="lbp"><h3>%s</h3><div class="lbc"><b>Threads (default)</b><span>The classic list: each project with its threads, their state and age. New thread, Pull requests, Crew, Usage and Scheduled tasks above, the builder tools below them.</span></div>'
          '<div class="lbc"><b>Files</b><span>One tree for every project and worktree: Threads and Worktrees as groups, the files of the worktree this thread runs in unfolded, other worktrees folded. Other worktrees open read-only.</span></div>'
          '<div class="lbc"><b>Same bar</b><span>The nav rows keep their order in both views, with Crew directly after Pull requests, and Settings stays at the bottom. The builder tools are a folded row in Files to leave room for the tree.</span></div></div></main>')
    pair = ('<section id="explorer-threads-files-pair"><h2>Left bar: Threads and Files side by side</h2><p>%s</p><div class="stage"><div class="app uni has-side">%s'
            '<div class="ebody" style="grid-template-columns:224px 224px minmax(0,1fr)">%s%s%s</div></div></div></section>'
            % (desc, B.tb, threads, files, ph % 'One window, two views'))
    narrow = ('<section id="explorer-switch-narrow"><h2>Left bar: the switch at the minimum width</h2><p>%s</p><div class="stage"><div class="app uni has-side">%s'
              '<div class="ebody" style="grid-template-columns:180px 180px minmax(0,1fr)">%s%s%s</div></div></div></section>'
              % (side_w, B.tb, threads, files, ph % 'Two icons instead of two words'))
    return pair, narrow


def components_block(s):
    def box(files, narrow, cap, states=None, w=False):
        icons = files_icons() if files else ''.join(
            '<i role="button" aria-label="%s">%s</i>' % (a, svg('i-' + i, 'ic sm')) for a, i in (('Search projects', 'search'), ('Filter projects', 'sliders'), ('Add project', 'plus')))
        return ('<div class="lb-stt"><span class="cap">%s</span><div class="lb-box%s"><div class="grp pg">%s<span class="pgi">%s</span></div></div></div>'
                % (cap, ' w' if w else '', switch(files, narrow, states), icons))
    demos = ''.join([
        box(False, False, 'Threads · rest (default)'), box(True, False, 'Files · rest'),
        box(False, False, 'Hover on Files', {'Files': 'hov'}), box(True, False, 'Keyboard focus on Threads', {'Threads': 'kf'}),
        box(False, False, 'Pressed on Files', {'Files': 'pr'}),
        box(False, True, 'Narrow · Threads', w=True), box(True, True, 'Narrow · Files', w=True)])
    return ('<section id="left-bar-switch"><h2>Left bar switch: Threads | Files</h2><p>One segmented control in the Projects section header, replacing the “Projects” label: two segments in a --sel track, '
            '22 px high (1 px track padding, 20 px segments, 7 px radius), 12 px type, 9 px side padding; the selected segment is the sheet colour (--main) with a 1 px --line edge and --t1 text, '
            'the other is --t2. Hover raises the unselected segment (--raise, --t1), pressed uses --line, keyboard focus is a 2 px --t1 ring with 1 px offset. It is a tablist: arrow keys move '
            'between the two, Enter or Space selects. Threads is the default and shows the classic project and thread list; Files shows the explorer. The last view is remembered for each person. '
            'The icons at the right of the row follow the view: Threads has Search, Filter and Add project; Files has Collapse all, New file and Refresh. Below about 204 px of sidebar the labels '
            'become icons (Threads, Files; 26 px segments) with the same states and tooltips. The row does not change height, so the first control stays 56 px from the top.</p>'
            '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light"><div class="stgrid">%s</div></div></div></div></section>' % demos)


def main(paths):
    for P in paths:
        s = open(P).read()
        if 'id="left-bar-switch"' in s or ('lbsw' in s and 'id="explorer-threads-files-pair"' in s):
            print(P, 'already applied')
            continue
        eng = P.endswith('engineer-designs.html')
        comp = P.endswith('components.html')
        if CSS.strip() not in s:
            s = s.replace('</style>', CSS + '</style>', 1)
        if eng:
            pair, narrow = pair_frames(s)
            s = insert_after(s, 'explorer-default', 'explorer-threads-files-pair', pair)
            s = insert_after(s, 'explorer-narrow', 'explorer-switch-narrow', narrow)
            s = s.replace('<section id="explorer-default"><h2>Left bar: projects, worktrees and files</h2><p>',
                          '<section id="explorer-default"><h2>Left bar: projects, worktrees and files</h2><p>This is the <b>Files</b> view of the left bar (the Threads | Files switch is in the Projects row; see Left bar: Threads and Files side by side). ', 1)
        s, n = transform(s)
        if comp:
            a = s.index('<section id="explorer-tree"')
            b = s.index('</section>', a) + 10
            s = s[:b] + components_block(s) + s[b:]
            m = re.search(r'<a href="#explorer-tree">.*?</a>', s)
            if m:
                s = s[:m.end()] + '<a href="#left-bar-switch">Left bar switch: Threads | Files</a>' + s[m.end():]
            s = s.replace('The same rows are used for every project and worktree; browsing another project looks the same.',
                          'The same rows are used for every project and worktree; browsing another project looks the same. This tree is the Files view of the left bar; the Threads | Files switch is specified under Left bar switch.', 1)
        if eng:
            cnt = s.count('<section id=')
            s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % cnt, s)
        open(P, 'w').write(s)
        print(P, 'asides changed', n)


if __name__ == '__main__':
    main(sys.argv[1:] or ['artifacts/engineer-designs.html', 'artifacts/components.html'])

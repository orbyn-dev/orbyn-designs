"""Components: the shared pieces of the workspace shell redesign.
1 Side panel tab strip: no Files or Details tab, Diff is Changes, the panel starts empty, + launcher, file tabs.
2 New sections: explorer-tree (left bar rows), details-popover (the one Details card), changes-diff (header, file rows, gutter, line comments).
Idempotent: does nothing once explorer-tree exists. Run from the repo root, after fix_workspace_shell.py."""
import re
import sys

sys.path.insert(0, 'kit')
from shell2_lib import *          # noqa: E402,F403
from shell2_css import CSS        # noqa: E402

P = 'artifacts/components.html'
E = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="explorer-tree"' in s:
    sys.exit(0)
eng = open(E).read()

# ---- sprite: Maximise / Restore were used by the tab strip but not defined here
add_sym = ''
for sid in ('i-max', 'i-restore'):
    if 'id="%s"' % sid not in s:
        m = re.search(r'<symbol id="%s".*?</symbol>' % sid, eng, re.S)
        add_sym += m.group(0)
if add_sym:
    i = s.index('</defs>') if '</defs>' in s else s.index('</svg>')
    s = s[:i] + add_sym + s[i:]

# ---- CSS: engineer rules for the Details card and popover, plus the shell redesign rules
est = re.search(r'<style[^>]*>(.*?)</style>', eng, re.S).group(1)
rules = []
for blk in est.split('}'):
    sel = blk.split('{')[0]
    if re.search(r'\.dcard|\.drow|\.dwrap|\.prpop|\.mh2|\.msep|\.tmore|\.xs\b', sel) and '{' in blk:
        rules.append(blk + '}')
extra_css = '\n/* workspace shell redesign */\n' + '\n'.join(rules) + CSS
i = s.index('</style>')
s = s[:i] + extra_css + s[i:]

# ---- 1. panel tab strip
m = re.search(r'<section id="panel-tab-strip">.*?</section>', s, re.S)
ICONS = [('Changes', 'i-diff'), ('Browser', 'i-globe'), ('Activity', 'i-activity'), ('Side chat', 'i-side'), ('Review', 'i-chat'), ('Tools', 'i-plug'), ('redirect.ts', 'i-doc')]
demo = ('<div class="cmp-demo"><div class="app" data-th="light"><div class="tpanel" style="width:380px">' + strip(ICONS, 'Changes')
        + phd('Changes') + '<div class="tbody"><div class="file on">%s<span class="nm">auth/redirect.ts</span></div><div class="file">%s<span class="nm">auth/redirect.test.ts</span></div></div></div></div>'
        '<div class="app" data-th="light"><div class="tpanel" style="width:380px;height:150px">%s<div class="x2empty">%s<h4>Nothing open</h4><span>Add a tab with +, or open a file from the left bar.</span></div></div></div></div>'
        % (svg('i-diff'), svg('i-diff'), strip([], None), svg('i-panel', 'ic big')))
new = ('<section id="panel-tab-strip"><h2>Side panel tab strip</h2><p>The one strip every app uses for a side panel with several views: icon-only tabs in fixed 32 px slots, so icons never move when a tab is activated; the active slot is filled with an underline; the line under the strip names the tab and holds its ⋯ menu. '
       'The panel starts with no tabs; + lists what can be opened (Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, Open file…), and a file opened from the left bar is a tab too. Details and Files are not tabs: Details is the popover from the thread header and files live in the left bar. '
       'Tabs close, reorder by dragging, and are remembered per thread. Used by Engineering and Studio; single-purpose panels use the panel header instead.</p><div class="stage">' + demo + '</div>'
       '<div class="cmp-spec"><b>Slot</b><span>32 × 32 px, 8 px radius, 2 px gap, icon 16 px</span><b>Strip</b><span>8 px side padding, 4 px top and bottom, border below</span><b>Name line</b><span>36 px, 12.5 px semibold name, actions at the right</span>'
       '<b>Start</b><span>no tabs; the empty state offers Changes, Browser and Tools</span><b>Opened with +</b><span>Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, Open file…</span>'
       '<b>Overflow</b><span>⋯ appears only when open tabs exceed the slots that fit; the active tab stays visible</span><b>Minimum width</b><span>320 px</span></div></section>')
s = s[:m.start()] + new + s[m.end():]

# ---- 2. new sections
tree = (ex(0, 'orbyn-engineering', 'proj', True, extra='<span class="n amber">1</span>') + ex(1, 'Worktrees', 'grp', True) + ex(2, 'main', 'wt', False)
        + ex(2, 'fix/login', 'wt', True, mark='●', cls='cur') + ex(3, 'auth', 'dir', True) + ex(4, 'redirect.ts', 'file', None, 'M', on=True)
        + ex(4, 'redirect.test.ts', 'file', None, 'M') + ex(4, 'session.ts', 'file', None, '') + ex(3, 'web', 'dir', False))
tree_sec = ('<section id="explorer-tree"><h2>Left bar explorer rows</h2><p>The left bar is one tree: project → Threads and Worktrees → the worktree’s files. Rows are 24 px, indented 13 px per level; a chevron opens a folder or group, and the letter at the right is the file’s change (M modified, A added, D deleted, R renamed, U untracked). '
            'The worktree the open thread runs in has a dot. States: rest, hover (raise), selected (the open file, --sel), keyboard focus (2 px ring in --t1 inside the row). The same rows are used for every project and worktree; browsing another project looks the same.</p>'
            '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light"><div class="tpanel" style="width:240px;height:auto;padding:8px"><div class="x2tree" role="tree" style="display:flex;flex-direction:column;gap:1px">' + tree + '</div></div></div></div></div>'
            '<div class="cmp-spec"><b>Row</b><span>24 px, 12.5 px, radius 7, gap 5</span><b>Indent</b><span>13 px per level, stops growing after 8 levels</span><b>Change letter</b><span>mono 10.5 px, --t2; D uses --t3</span><b>Current worktree</b><span>6 px dot, name in --t1 medium</span><b>Filter</b><span>match highlighted with --sel; Esc restores the tree</span></div></section>')
card = details_card(card_rows())
pop_sec = ('<section id="details-popover"><h2>Details popover</h2><p>The one place a thread’s facts are shown: a popover from the thread header’s Details button (the button is pressed while it is open). Branch and path, Changes, Pull requests, Automations, Tools, Local servers, Scripts, then Open in editor. '
           'Rows that open something have a chevron; a row with nothing says so in muted words and is never hidden. It is 392 px wide (320 px in a narrow window) and closes with Esc or a click outside.</p>'
           '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light" style="width:392px">' + card + '</div></div></div>'
           '<div class="cmp-spec"><b>Width</b><span>392 px; 320 px narrow; a bottom sheet under 600 px</span><b>Row</b><span>36 px, label left, value right, optional second line in 11 px --t3</span><b>Open</b><span>chevron at the right means the row opens a list, tab or page</span></div></section>')
diff_demo = ('<div class="app" data-th="light" style="width:380px"><div class="tpanel" style="width:380px;height:auto">'
             + ch_header(narrow=True) + file_list([('auth/redirect.ts', 'M', '+2 −1'), ('auth/redirect.test.ts', 'M', '+2 −2')], 0)
             + fhead('auth/redirect.ts', 'M', '+2', '−1') + diff_block(hov=16) + '</div></div>')
sel_demo = ('<div class="app" data-th="light" style="width:380px"><div class="tpanel" style="width:380px;height:auto">'
            + diff_block(sel=(15, 16), composer=(16, '<div class="cmt2"><span class="t3">Comment on lines 15–16</span><div class="ta">Does inside() reject //evil.com</div><div class="row"><span class="t3" style="flex:1">Sent to the agent with the lines</span><span class="ghost" style="height:26px">Cancel</span><span class="btn" style="height:26px">Comment</span></div></div>'))
            + '</div></div>')
chg_sec = ('<section id="changes-diff"><h2>Changes: header, files and line comments</h2><p>One header: the scope menu (Working tree, Turn, Thread, Branch, Commit), the total, the compare pair and one View options button (Unified or Split, whitespace and the other switches). Below it the file list with a filter, then each file with its letter, name, +/−, and Open in editor. '
           'Lines carry their number in a gutter at the left, long lines wrap, and there is no raw git header and no numbered pills at the right. Hovering a line number shows “+”; click it or drag down the gutter to comment. In a crew the Comment button also offers Brief a worker and Finding for a reviewer lane.</p>'
           '<div class="stage"><div class="cmp-demo">' + diff_demo + sel_demo + '</div></div>'
           '<div class="cmp-spec"><b>Header</b><span>two rows at 380 px (scope, total, options; then the pair), one row when wide</span><b>Gutter</b><span>44 px number column, 14 px sign; hover turns the number into a 16 px “+”</span><b>Selection</b><span>--sel fill and a 2 px bar in --t1 at the left</span><b>Lines</b><span>mono 11.5 px, 19 px line height, wrapped</span></div></section>')
i = s.index('<section id="panel-header">')
s = s[:i] + tree_sec + pop_sec + chg_sec + s[i:]
s = s.replace('<a href="#panel-tab-strip">Side panel tab strip</a>', '<a href="#panel-tab-strip">Side panel tab strip</a><a href="#explorer-tree">Left bar explorer rows</a><a href="#details-popover">Details popover</a><a href="#changes-diff">Changes: header, files and line comments</a>', 1)
open(P, 'w').write(s)
print('components updated')

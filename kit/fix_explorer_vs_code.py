#!/usr/bin/env python3
"""Engineer Designs: the 16 explorer-* frames compared with the real left-bar Files view of the Orbyn app
(orbyn-dev/orbyn-engineering main 0c238992: web/src/features/workspace/explorer/Explorer.tsx, ExplorerRow.tsx,
ChangeLetter.tsx, LeftBarSwitch.tsx, model.ts, store.ts, startThread.ts; web/src/styles/explorer.css;
web/src/features/panels/files/FileTab.tsx, PanelHost.tsx, editor/EditorSurface.tsx, EditorTitleExtras.tsx,
useFileTabMenu.tsx; PRs #467 and #484).

Only differences from the code are fixed, and only in the 16 explorer-* sections named in IDS. What the code
does not have stays drawn and carries a small "Planned" pill on that element (the same pill the other frames use):
the Crew row and its list in the left bar, the filter field and quick open, the worktree menu's Open in editor,
Reveal in Finder and Remove worktree, the gutter bar on changed lines, typing to filter, Show ignored files and the
New file (+) tool. What the code has differently is redrawn to match: Threads group rows, worktree menu items,
loading placeholder (two bars), error row (no icon, no border, its indent), read-only file panel (title line,
Read-only pill, folders line, banner under it, status bar, no Open in editor button), middle-ellipsis names
(last 7 characters stay), key hints, and the descriptions that named behaviour the code does not have.

Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_explorer_vs_code.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['explorer-threads-files-pair', 'explorer-crew', 'explorer-collapsed', 'explorer-many', 'explorer-filter',
       'explorer-loading', 'explorer-empty', 'explorer-error', 'explorer-worktree-menu', 'explorer-file-menu',
       'explorer-other-project', 'explorer-readonly-worktree', 'explorer-narrow', 'explorer-switch-narrow',
       'explorer-keyboard', 'explorer-file-tab']
src = open(PATH, encoding='utf-8').read()


def pill(style='', text='Planned'):
    return '<span class="st planned" style="%s"><i class="sd"></i>%s</span>' % (style, text)


INLINE = pill('vertical-align:middle;margin:0 2px')
SMALL = 'height:18px;padding:0 7px;font-size:10.5px;'
LI = '<svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>'
XS = '<svg class="ic xs" aria-hidden="true"><use href="#%s"/></svg>'

WT_ROW = ('<div class="x2r" role="treeitem" style="--d:1"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
          '<span class="nm">Worktrees</span></div>')
TH_ROW = ('<div class="x2r" role="treeitem" style="--d:1"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
          '<span class="nm">Threads</span></div>')

# (sections, old, new, exact number of sections where it must apply)
RULES = []


def rule(ids, old, new, expect):
    RULES.append((ids, old, new, expect))


# ---- Crew: the left bar has no Crew row in the app (navRows: New thread, Pull requests, Usage, Scheduled tasks, Tools)
rule(['explorer-crew'], 'Crew<span class="n">Preview</span></div><div class="x2r" role="treeitem" style="--d:1"><svg class="ic sm" aria-hidden="true" style="visibility:hidden">',
     'Crew' + pill('margin-left:0;height:18px;padding:0 6px;font-size:10.5px;') + '<span class="n">Preview</span></div><div class="x2r" role="treeitem" style="--d:1"><svg class="ic sm" aria-hidden="true" style="visibility:hidden">', 1)
rule(['explorer-crew'], '<p>Crew is one row with a Preview label.',
     '<p>The Crew row and the list under it are ' + INLINE + ': the app’s left bar has no Crew row today. Crew is one row with a Preview label.', 1)

# ---- pair and switch-narrow: Crew order sentence, tools of the Files view (Collapse all and Refresh only)
rule(['explorer-threads-files-pair'], 'The nav rows (New thread, Pull requests, Crew, Usage, Scheduled tasks and the tools) stay in both views, in the same order, with Crew directly after Pull requests.',
     'The nav rows (New thread, Pull requests, Crew ' + INLINE + ', Usage, Scheduled tasks and the tools) stay in both views, in the same order, with Crew directly after Pull requests; the app has no Crew row in the left bar today.', 1)
rule(['explorer-threads-files-pair', 'explorer-switch-narrow'], 'with Crew directly after Pull requests, and Settings stays at the bottom.',
     'with Crew (' + INLINE + ') directly after Pull requests, and Settings stays at the bottom.', 2)
rule(['explorer-threads-files-pair', 'explorer-switch-narrow'], 'Other worktrees open read-only.',
     'Other worktrees open read-only. The tools at the right of the switch are Collapse all and Refresh; New file (+) is ' + INLINE + '.', 2)
rule(['explorer-switch-narrow'], '(Collapse all, New file, Refresh) replace', '(Collapse all and Refresh; New file ' + INLINE + ') replace', 1)

# ---- collapsed: the default is the open thread's project unfolded
rule(['explorer-collapsed'], 'The default when a project has just been opened: only the project rows and the open thread’s Threads. Worktrees and Files stay folded until a person opens them, so the bar is as short as today’s sidebar. A chevron at the left of every row opens or closes it; the state is remembered per project on this device.',
     'What the bar looks like after the person folds Worktrees: the project’s Threads stay open and Worktrees is one row. By default the open thread’s project is unfolded, with its Threads and Worktrees open, the thread’s own worktree open and its files listed (see the previous frames); the other projects start folded. Collapse all folds every row. A chevron at the left of a project, group, worktree or folder row opens or closes it, and what was opened is remembered on this device.', 1)

# ---- Threads group rows: a project with threads always lists its Threads group (open or folded)
# many, filter, readonly-worktree and other-project (both projects) drew Worktrees with no Threads row above it
THREAD_FRAMES = ['explorer-many', 'explorer-filter', 'explorer-readonly-worktree', 'explorer-other-project']

# ---- many: a list of 150 rows or more draws the rows on screen and 8 above and below (VIRTUAL_FROM, OVERSCAN)
rule(['explorer-many'], 'Only the rows on screen are drawn, so a large tree can scroll,', 'A long list draws the rows on screen and a few around them, so a large tree can scroll,', 1)
rule(['explorer-many'], 'Ignored files (the ones in .gitignore) are hidden; “Show ignored files” is in the bar’s ⋯ menu.',
     'Ignored files (the ones in .gitignore) are hidden. A way to show them (“Show ignored files” in a ⋯ menu of the bar) is ' + INLINE + '.', 1)

# ---- filter: the app's Files view has no filter field and no quick open
rule(['explorer-filter'], '<p>Filter files in this worktree (⌘P opens the same list as a quick-open palette).',
     '<p>The filter and quick open are ' + INLINE + ': the app’s Files view has no filter field and no ⌘P list today. Filter files in this worktree (⌘P opens the same list as a quick-open palette).', 1)
rule(['explorer-filter'], '<div style="margin:4px 8px 6px 32px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);',
     '<div style="margin:4px 8px 0 32px">' + pill(SMALL) + '</div><div style="margin:4px 8px 6px 32px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);', 1)

# ---- loading: the app draws two placeholder bars per loading row, full width, no indent, 7 px apart (the margins of siblings collapse)
LOAD_OLD = ('<div class="x2sk" style="width:90px;margin-left:47px"></div><div class="x2sk" style="width:120px;margin-left:60px"></div>'
            '<div class="x2sk" style="width:96px;margin-left:60px"></div><div class="x2sk" style="width:80px;margin-left:47px"></div>'
            '<div class="x2sk" style="width:110px;margin-left:47px"></div><div class="x2sk" style="width:70px;margin-left:47px"></div>')
rule(['explorer-loading'], LOAD_OLD, '<div class="x2sk"></div><div class="x2sk" style="margin-top:0"></div>', 1)
rule(['explorer-loading'], 'the file area shows quiet placeholder rows only after 400 ms;', 'the file area shows two quiet placeholder bars once the read has taken 400 ms;', 1)

# ---- error: the app's row has no icon and no border; its indent is that of the files it stands for (depth 3)
rule(['explorer-error'], '<div class="x2banner err" role="alert" style="font-size:12px;flex-direction:column;align-items:flex-start;gap:4px"><span class="berr"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Couldn’t read this folder.</span>',
     '<div class="x2banner err" role="alert" style="font-size:12px;flex-direction:column;align-items:flex-start;gap:4px;border:0;margin:2px 8px 4px 62px"><span class="berr">Couldn’t read this folder.</span>', 1)
rule(['explorer-error'], 'The reason (permission, folder gone) is in the row’s tooltip.', 'The reason the service gives is in the row’s tooltip.', 1)

# ---- worktree menu: the app's menu is New thread here and Copy path
MI = '<div class="mi" role="menuitem" tabindex="0">'
rule(['explorer-worktree-menu'], 'aria-label="Worktree actions" style="left:2px;top:656px;width:210px"', 'aria-label="Worktree actions" style="left:2px;top:656px;width:272px"', 1)
rule(['explorer-worktree-menu'], MI + LI % 'i-edit' + 'Open in editor<span class="k">⌘O</span></div>',
     MI + LI % 'i-edit' + 'Open in editor' + pill('margin-left:auto;' + SMALL) + '</div>', 1)
rule(['explorer-worktree-menu'], MI + LI % 'i-folder' + 'Reveal in Finder<span class="k"></span></div>',
     MI + LI % 'i-folder' + 'Reveal in Finder' + pill('margin-left:auto;' + SMALL) + '</div>', 1)
rule(['explorer-worktree-menu'], '<div class="mi" role="menuitem" tabindex="0" aria-disabled="true" style="opacity:.45">' + LI % 'i-trash' + 'Remove worktree…<span class="k"></span></div>',
     MI + LI % 'i-trash' + 'Remove worktree…' + pill('margin-left:auto;' + SMALL) + '</div>', 1)
rule(['explorer-worktree-menu'], 'Right click, or the ⋯ that appears on hover, on a worktree row. Remove worktree… opens the same confirmation as Settings › Worktrees and is disabled for the checkout a thread is running in.',
     'Right click, or the ⋯ that appears on hover, on a worktree row. In the app today the menu is New thread here (on the primary checkout, and on a linked worktree Orbyn made) and Copy path. Open in editor, Reveal in Finder and Remove worktree… are ' + INLINE + '; Remove worktree… would open the same confirmation as Settings › Worktrees and be disabled for the checkout a thread is running in.', 1)

# ---- file menu
rule(['explorer-file-menu'], 'Right click on a file. Add to this thread attaches the file to the composer as a chip, the same as typing @ and its name. Open in an outside editor uses the favourite editor picker (the editor chosen in Settings › General), and sits in the same three places everywhere: here, the editor tab’s ⋯ menu and the Details popover. Open opens the file in Orbyn’s own editor tab.',
     'Right click on a file. Open opens the file in Orbyn’s own editor tab. For a file inside the open thread’s own folder the menu also has Open in an outside editor, which opens the favourite editor chosen in Settings › General, Add to this thread, which attaches the file to the composer as a chip (the same as pressing @ on the row), and Reveal in Finder. Copy path and Copy relative path are there for every file. A file of another worktree or project has Open and the two copies. The editor tab’s ⋯ menu has the outside-editor item with a picker of the installed editors.', 1)

# ---- narrow and switch-narrow: the last 7 characters of a file name stay
rule(['explorer-narrow', 'explorer-switch-narrow'], 're…ect.ts', 're…rect.ts', 2)
rule(['explorer-narrow'], '(“re…ect.ts”, “re…test.ts”)', '(“re…rect.ts”, “re…test.ts”)', 1)
rule(['explorer-narrow'], 'so the ending that tells two files apart stays visible', 'so the last seven characters, the ending that tells two files apart, stay visible', 1)

# ---- keyboard
rule(['explorer-keyboard'], '↵ opens the file as a tab, ⌥↵ opens it in the editor, Space previews it without taking focus, and typing starts the filter.',
     '↵ opens the file as a tab and moves focus to it, Space opens it and keeps focus in the tree, ⌥↵ opens a file of the open thread’s own folder in the favourite outside editor, and @ adds it to the thread’s message. The Menu key or Shift F10 opens the row’s menu. Typing to start a filter is ' + INLINE + '.', 1)
rule(['explorer-keyboard'], '<span><kbd>⌥↵</kbd> open in editor</span><span><kbd>Space</kbd> preview</span>',
     '<span><kbd>Space</kbd> open, keep focus</span><span><kbd>⌥↵</kbd> outside editor</span><span><kbd>@</kbd> add to thread</span><span>typing filters ' + pill('vertical-align:middle;' + SMALL) + '</span>', 1)

# ---- file tab: the code has no bar on changed lines in the gutter
GUT = '<div class="pd-l pd-chg"><b style="position:absolute;left:6px;top:0;bottom:0;width:2px;background:var(--t2)"></b><i>15</i>'
rule(['explorer-file-tab'], GUT, GUT + pill('position:absolute;right:10px;top:1px;height:17px;padding:0 7px;font-size:10.5px;'), 1)
rule(['explorer-file-tab'], 'Changed lines carry a bar in the gutter, and the file opens in the editor',
     'Changed lines carry a bar in the gutter (' + INLINE + ': the editor draws no such bar today), and the file opens in the editor', 1)
rule(['explorer-file-tab'], 'Images, PDFs and zip files preview here as before.',
     'Images, PDFs and zip files of the open thread’s own folder preview here as before; a file of another worktree that is not text says so, with its size.', 1)


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


for ids, old, new, expect in RULES:
    hit = 0
    for sid in ids:
        a, b = span(sid)
        sec = src[a:b]
        if new in sec:
            hit += 1
        elif old in sec:
            if sec.count(old) != 1 and not (sid == 'explorer-narrow' and old == 're…ect.ts'):
                sys.exit('rule %r applies %d times in %s' % (old[:50], sec.count(old), sid))
            src = src[:a] + sec.replace(old, new) + src[b:]
            hit += 1
    if hit != expect:
        sys.exit('rule %r applies to %d sections, expected %d' % (old[:50], hit, expect))

# Threads group rows
for sid in THREAD_FRAMES:
    a, b = span(sid)
    sec = src[a:b]
    want = sec.count(WT_ROW) if TH_ROW + WT_ROW not in sec else sec.count(TH_ROW + WT_ROW)
    expect = 2 if sid == 'explorer-other-project' else 1
    if want != expect:
        sys.exit('%s: %d Worktrees group rows, expected %d' % (sid, want, expect))
    sec = sec.replace(TH_ROW + WT_ROW, WT_ROW).replace(WT_ROW, TH_ROW + WT_ROW)
    src = src[:a] + sec + src[b:]

# planner's main is not the worktree the thread runs in: no bold current mark
a, b = span('explorer-other-project')
sec = src[a:b]
CUR = ('<div class="x2r cur" role="treeitem" style="--d:2"><svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
       '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg><span class="nm">main</span></div>')
if CUR in sec:
    if sec.count(CUR) != 1:
        sys.exit('planner main row found %d times' % sec.count(CUR))
    sec = sec.replace(CUR, CUR.replace('x2r cur', 'x2r'))
    src = src[:a] + sec + src[b:]
elif CUR.replace('x2r cur', 'x2r') not in sec:
    sys.exit('planner main row not found')


# ---- the read-only file panel, in the order the editor draws it:
# title line (name, worktree, Read-only pill, tab menu), folders line with Find and Go to line, the banner, the code, the status bar
def panel(name, sub, folder, where, lines, language):
    code = ''.join('<div class="pd-l"><i>%d</i><code>%s</code></div>' % (n, t) for n, t in lines)
    ro = ('<span style="margin-left:8px;display:inline-flex;align-items:center;gap:4px;height:20px;padding:0 7px;border-radius:999px;'
          'background:var(--raise);font-size:11.5px;color:var(--t2)">' + XS % 'i-lock' + 'Read-only</span>')
    return (
        '<div class="phd2"><b>%s</b><span class="t3" style="margin-left:8px;white-space:nowrap">%s</span>%s'
        '<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>'
        '<div class="pbody x2-pbody"><div class="pd-ed"><div class="x2crumb">%s<span>%s</span>%s<b style="color:var(--t1);font-weight:500">%s</b><span class="x2sp"></span>'
        '<span class="icb" role="button" aria-label="Find ⌘F" title="Find ⌘F">%s</span>'
        '<span class="icb" role="button" aria-label="Go to line ⌘G" title="Go to line ⌘G">%s</span></div>'
        '<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px">%s<span><b style="font-weight:600">Read-only · not this thread’s worktree.</b> This file is in %s.</span>'
        '<span class="sp"></span><span class="ghost" style="height:24px;padding:0 8px;font-size:11.5px">Start a thread here</span></div>'
        '<div class="pd-code">%s</div>'
        '<div class="pd-es"><span>Ln 1, Col 1</span><span>%s · UTF-8 · LF · 2 spaces</span><span class="end">%s Read-only</span></div></div></div>'
    ) % (name, sub, ro, LI % 'i-more', LI % 'i-folder', folder, XS % 'i-right', name, LI % 'i-search', LI % 'i-hash', LI % 'i-lock', where, code, language, XS % 'i-lock')


PANELS = {
    'explorer-readonly-worktree': panel('redirect.ts', 'main', 'auth', 'main', [
        (12, '<span class="pd-k">import</span> { inside } <span class="pd-k">from</span> <span class="pd-s">&quot;./paths&quot;</span>'),
        (13, ''),
        (14, '<span class="pd-k">export</span> <span class="pd-k">function</span> <span class="pd-f">after</span>(req) {'),
        (15, '  <span class="pd-k">return</span> <span class="pd-s">&quot;/home&quot;</span>'),
        (16, '}')], 'TypeScript'),
    'explorer-other-project': panel('App.tsx', 'orbyn-planner · main', 'src', 'main', [
        (12, '<span class="pd-k">import</span> { Today } <span class="pd-k">from</span> <span class="pd-s">&quot;./views/Today&quot;</span>'),
        (13, ''),
        (14, '<span class="pd-k">export</span> <span class="pd-k">function</span> <span class="pd-f">App</span>() {'),
        (15, '  <span class="pd-k">const</span> view = <span class="pd-f">useRoute</span>()'),
        (16, '  <span class="pd-k">return</span> &lt;Screen view={view} /&gt;'),
        (17, '}')], 'TypeScript React'),
}
for sid, new in PANELS.items():
    a, b = span(sid)
    sec = src[a:b]
    if new in sec:
        continue
    i = sec.index('<div class="phd2">')
    j = sec.index('</aside>', i)
    src = src[:a] + sec[:i] + new + sec[j:] + src[b:]

# readonly and other-project descriptions: the header and the banner as the app draws them
rule_hits = 0
for sid, old, new in [
    ('explorer-readonly-worktree', 'the tab carries the banner “Read-only · not this thread’s worktree” with Start a thread here, which opens a new thread in that worktree, and the worktree row says Read-only.',
     'the tab’s header line names the worktree (main) with a Read-only pill, the banner “Read-only · not this thread’s worktree.” sits under the folders line and says which worktree the file is in, with Start a thread here, which opens a new thread in that worktree, and the worktree row says Read-only.'),
    ('explorer-other-project', 'It is read-only unless the open thread runs in that worktree.',
     'It is read-only unless the open thread runs in that worktree: the header line carries a Read-only pill and the banner says which worktree the file is in.'),
]:
    a, b = span(sid)
    sec = src[a:b]
    if new in sec:
        continue
    if sec.count(old) != 1:
        sys.exit('description of %s not found' % sid)
    src = src[:a] + sec.replace(old, new) + src[b:]

open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d frames checked' % len(IDS))

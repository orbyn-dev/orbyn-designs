"""New frames for the workspace shell redesign. build(tpl) -> list of (id, nav label, html)."""
from shell2_lib import *

FILES2 = [('auth/redirect.ts', 'M', '+2 −1'), ('auth/redirect.test.ts', 'M', '+2 −2')]
FILES_MD = [('issue-body.md', 'A', '+26 −0'), ('auth/redirect.ts', 'M', '+2 −1'), ('docs/login.md', 'M', '+3 −1'), ('old-notes.md', 'D', '+0 −12')]

MD_LINES = [
    ('add', 1, '## Bug'), ('add', 2, ''),
    ('add', 3, 'In `web/src/features/thread/ThreadAutomations.tsx`, the `toggle` function clears its optimistic `pending` state in the `finally` block, even when the POST succeeded but the subsequent `reload()` failed.'),
    ('add', 4, ''), ('add', 5, '### Scenario'), ('add', 6, '1. User toggles pause/resume switch'),
    ('add', 7, '2. POST to `/api/tasks/:id/enabled` **succeeds**: server has new state'),
    ('add', 8, '3. `reload()` **fails** (network error, etc.)'),
]


def esc(x):
    return x.replace('"', '&quot;')


def body_changes(scope='Working tree', on=0, hov=None, sel=(), comment=None, composer=None, narrow=True,
                 view_on=False, scope_on=False, footer=True, plus='+4', minus='−3', files=FILES2, name='auth/redirect.ts'):
    h = ch_header(scope, plus, minus, narrow=narrow, view_on=view_on, scope_on=scope_on)
    h += file_list(files, on)
    h += fhead(name, 'M', '+2', '−1')
    h += diff_block(hov, sel, comment, composer)
    if footer:
        h += '<div class="x2foot"><span class="ghost">%sCreate pull request</span></div>' % svg('i-pr')
    return h


def body_wide(md_mode='source', scope='Branch', view_on=False, split=False, lines=MD_LINES, files=FILES_MD, name='issue-body.md', hov=None, sel=()):
    h = ch_header(scope, '+4' if split else '+31', '−3' if split else '−13', view_on=view_on)
    main = fhead(name, 'M' if split else 'A', '+2' if split else '+26', '−1' if split else '−0', md=not split, md_mode=md_mode)
    if md_mode == 'rendered':
        main += ('<div class="md2"><h2>Bug</h2><p>In <code>web/src/features/thread/ThreadAutomations.tsx</code>, the <code>toggle</code> function clears its optimistic '
                 '<code>pending</code> state in the <code>finally</code> block, even when the POST succeeded but the subsequent <code>reload()</code> failed.</p>'
                 '<h3>Scenario</h3><ol><li>User toggles pause/resume switch</li><li>POST to <code>/api/tasks/:id/enabled</code> <b>succeeds</b>: server has new state</li>'
                 '<li><code>reload()</code> <b>fails</b> (network error, etc.)</li></ol></div>')
    elif split:
        main += ('<div class="d2"><div class="hh2">@@ after(req)</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:0">'
                 '<div style="border-right:1px solid var(--line)">%s%s%s</div><div>%s%s%s</div></div></div>'
                 % (ln(14, '', 'export function after(req) {'), ln(15, 'del', '  return &quot;/home&quot;'), ln(17, '', '}'),
                    ln(14, '', 'export function after(req) {'), ln(15, 'add', '  const next = req.query.next'), ln(16, 'add', '  return inside(next) ? next : &quot;/&quot;')))
    else:
        main += '<div class="d2"><div class="hh2">@@ -0,0 +1,26 @@</div>' + ''.join(
            ln(n, k, esc(c), hov=(hov == n), sel=(n in sel)) for k, n, c in lines) + '</div>'
    return h + '<div class="x2cols"><div class="x2main">%s</div>%s</div>' % (main, file_list(files, 0))


def body_file(name='redirect.ts', mark_lines=(15, 16)):
    code = [(12, 'import { inside } from "./paths"'), (13, ''), (14, 'export function after(req) {'),
            (15, '  const next = req.query.next'), (16, '  return inside(next) ? next : "/"'), (17, '}')]
    h = '<div class="x2crumb">%s<span>auth</span>%s<b style="color:var(--t1);font-weight:500">%s</b><span class="x2sp"></span><span class="ghost" style="height:26px">%sOpen in editor</span></div>' % (
        svg('i-folder'), svg('i-right', 'ic xs'), name, svg('i-edit'))
    h += '<div class="x2code">' + ''.join(
        '<div class="l%s"><i>%d</i><code>%s</code></div>' % (' chg' if n in mark_lines else '', n, esc(c)) for n, c in code) + '</div>'
    return h


def empty_panel_body():
    return ('<div class="x2empty">%s<h4>Nothing open</h4><span>Add a tab with +, or open a file from the left bar.</span>'
            '<div class="x2chips"><span class="ghost">%sChanges</span><span class="ghost">%sBrowser</span><span class="ghost">%sTools</span></div></div>'
            % (svg('i-panel', 'ic big'), svg('i-diff'), svg('i-globe'), svg('i-plug')))


LAUNCH = [('i-diff', 'Changes', '', '⌘⇧G'), ('i-globe', 'Browser', '', '⌘⇧B'), ('i-activity', 'Activity', '', ''),
          ('i-side', 'Side chat', '', ''), ('i-chat', 'Review and comments', '', ''), ('i-plug', 'Tools', '', ''), ('i-users', 'Crew views', '', '›'),
          '-', ('i-doc', 'Open file…', '', '⌘P')]


def build(tpl, details_fn=None):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    CHG = [('Changes', 'i-diff'), ('Browser', 'i-globe'), ('Tools', 'i-plug')]

    # ------------------------------------------------------------ left bar
    tree = project_tree(files_rows(), True)
    pChanges = panel(strip(CHG, 'Changes'), body_changes(), phd('Changes'))
    add('explorer-default', 'Left bar: projects, worktrees and files', frame(
        tpl, 'explorer-default', 'Left bar: projects, worktrees and files',
        'The left bar is one explorer: project → Threads and Worktrees → the worktree’s files, with the Crew entries above Projects. It replaces the Files tab, so files no longer live in the side panel. '
        'Threads keep their place under their project, so the thread list is the same one every other frame draws; the other frames show the bar with Worktrees and Files folded, which is how it opens until a person unfolds them. '
        'The worktree this thread runs in (fix/login) is marked with a dot and its files are open. A letter at the right of a file is its change: M modified, A added, D deleted, R renamed, U untracked; a folder with changes shows no letter. '
        'Click a file to open it as a tab in the side panel; double click opens it in the editor. Any project and any worktree can be unfolded, not only the open thread’s. Tools (the six tool pages) folds into one row. '
        'The bar is the same resizable sidebar as before: 180 to 420 px, 224 by default.',
        left_bar(tree, crew_sub=CREW_SUB), pChanges))

    add('explorer-crew', 'Left bar: Crew entries', frame(
        tpl, 'explorer-crew', 'Left bar: Crew entries',
        'Crew is one row with a Preview label. Unfolded it lists the crews that are running or waiting for this project, each with its state dot (amber only when it needs you), and the three Crew views below them: Flow, Crew map and Taskboard. '
        'Choosing a crew opens its Flow in the main area; choosing a view opens it as a tab in the side panel (see the Crew launcher). Crew is not repeated anywhere else in the left bar: the same views are reached from the side panel’s + only for the open thread’s crew.',
        left_bar(project_tree('', False, True), crew_sub=CREW_SUB + ex(1, 'Flow', 'file').replace('i-doc', 'i-flow') + ex(1, 'Crew map', 'file').replace('i-doc', 'i-users') + ex(1, 'Taskboard', 'file').replace('i-doc', 'i-table'), crew_on=True),
        pChanges))

    add('explorer-collapsed', 'Left bar: folded', frame(
        tpl, 'explorer-collapsed', 'Left bar: folded',
        'The default when a project has just been opened: only the project rows and the open thread’s Threads. Worktrees and Files stay folded until a person opens them, so the bar is as short as today’s sidebar. '
        'A chevron at the left of every row opens or closes it; the state is remembered per project on this device.',
        left_bar(ex(0, 'orbyn-engineering', 'proj', True, extra='<span class="n amber">1</span>') + ex(1, 'Threads', 'grp', True)
                 + '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
                 + '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>'
                 + ex(1, 'Worktrees', 'grp', False) + ex(0, 'orbyn-planner', 'proj', False) + ex(0, 'orbyn-engine', 'proj', False)),
        pChanges))

    many = ''.join(ex(5, n, 'file', None, m) for n, m in (('index.ts', ''), ('login.ts', ''), ('oauth.ts', 'M'), ('redirect.ts', 'M'))) + '<div class="x2r" style="--d:5"><span class="nm t3">Show 312 more</span></div>'
    add('explorer-many', 'Left bar: a large project', frame(
        tpl, 'explorer-many', 'Left bar: a large project',
        'A project with 1,248 files. Folders list first, then files, both in name order. Only the rows on screen are drawn, so scrolling stays smooth, and a thin scroll thumb appears on hover. '
        'A folder with more than 200 children shows its first 200 and a row “Show 312 more”. Ignored files (the ones in .gitignore) are hidden; “Show ignored files” is in the bar’s ⋯ menu.',
        left_bar(project_tree(ex(3, 'src', 'dir', True) + ex(4, 'auth', 'dir', True) + many + ex(4, 'billing', 'dir', False) + ex(4, 'calendar', 'dir', False) + ex(4, 'components', 'dir', False) + ex(3, 'node_modules', 'dir', False)  + ex(3, 'package.json', 'file'), True, False)),
        pChanges))

    flt = ex(3, 'auth', 'dir', True) + ex(4, '<mark>redir</mark>ect.ts', 'file', None, 'M', on=True) + ex(4, '<mark>redir</mark>ect.test.ts', 'file', None, 'M') + ex(3, 'web/pages', 'dir', True) + ex(4, '<mark>redir</mark>ectNotice.tsx', 'file')
    add('explorer-filter', 'Left bar: filter', frame(
        tpl, 'explorer-filter', 'Left bar: filter',
        'Filter files in this worktree (⌘P opens the same list as a quick-open palette). The field sits under the worktree row; typing keeps only matching rows and their folders open, with the match highlighted. '
        'Esc clears the filter and restores the tree as it was. With no match the tree says “No files match “redirx”” with Clear.',
        left_bar(project_tree('<div class="x2r" style="--d:3"><span class="nm" style="color:var(--t1)">redir<span style="display:inline-block;width:1px;height:13px;background:var(--t1);vertical-align:-2px"></span></span><span class="t3" style="font-size:11px">3</span></div>' + flt, True, False)),
        pChanges))

    sk = ''.join('<div class="x2sk" style="width:%dpx;margin-left:%dpx"></div>' % (w, 8 + 13 * d) for w, d in ((90, 3), (120, 4), (96, 4), (80, 3), (110, 3), (70, 3)))
    add('explorer-loading', 'Left bar: loading files', frame(
        tpl, 'explorer-loading', 'Left bar: loading files',
        'Reading a worktree’s files can take a moment. Rows stay in place and the file area shows quiet placeholder rows only after 400 ms; nothing animates for a read that finishes sooner. The projects and threads above are already usable.',
        left_bar(project_tree(sk, True)), pChanges))

    add('explorer-empty', 'Left bar: empty project', frame(
        tpl, 'explorer-empty', 'Left bar: empty project',
        'A worktree with no files yet. One line says so and offers the next step; it is not an error. A project with no worktree at all says “No worktree yet” with Create worktree, which opens the same dialog as Settings › Worktrees.',
        left_bar(project_tree('<div class="x2r" style="--d:3"><span class="nm t3">This folder is empty.</span></div>', True)
                 .replace(ex(2, 'main', 'wt', False), ex(2, 'main', 'wt', False) + '<div class="x2r" style="--d:3"><span class="nm t3">No worktree yet</span><span class="ghost" style="height:22px;padding:0 8px;font-size:11.5px">Create</span></div>')),
        pChanges))

    add('explorer-error', 'Left bar: couldn’t read files', frame(
        tpl, 'explorer-error', 'Left bar: couldn’t read files',
        'When a folder can’t be read, one compact error row sits where its files would be: “Couldn’t read this folder.” with Try again. Nothing else in the bar changes, and the rows above it stay usable. The reason (permission, folder gone) is in the row’s tooltip.',
        left_bar(project_tree('<div class="x2banner err" style="margin:4px 8px 4px 40px;padding:6px 8px;font-size:12px"><span>Couldn’t read this folder.</span><span class="sp"></span><span class="ghost" style="height:22px;padding:0 8px;font-size:11.5px">Try again</span></div>', True)),
        pChanges))

    wt_menu = menu([('i-edit', 'New thread here', '', ''), ('i-edit', 'Open in editor', '', '⌘O'), ('i-copy', 'Copy path', '', ''), ('i-folder', 'Reveal in Finder', '', ''), '-', ('i-trash', 'Remove worktree…', '', '')],
                   'left:140px;top:300px;width:210px', 'Worktree actions')
    add('explorer-worktree-menu', 'Left bar: worktree menu', frame(
        tpl, 'explorer-worktree-menu', 'Left bar: worktree menu',
        'Right click, or the ⋯ that appears on hover, on a worktree row. Remove worktree… opens the same confirmation as Settings › Worktrees and is disabled for the checkout a thread is running in.',
        left_bar(project_tree(files_rows(), True)), pChanges, wt_menu))

    file_menu = menu([('i-doc', 'Open', '', '↵'), ('i-edit', 'Open in editor', '', '⌥↵'), ('i-clip', 'Add to this thread', '', '@'), '-', ('i-copy', 'Copy path', '', ''), ('i-copy', 'Copy relative path', '', ''), ('i-folder', 'Reveal in Finder', '', '')],
                      'left:150px;top:385px;width:220px', 'File actions')
    add('explorer-file-menu', 'Left bar: file menu', frame(
        tpl, 'explorer-file-menu', 'Left bar: file menu',
        'Right click on a file. Add to this thread attaches the file to the composer as a chip, the same as typing @ and its name.',
        left_bar(project_tree(files_rows(), True)), pChanges, file_menu))

    pl = ex(0, 'orbyn-planner', 'proj', True) + ex(1, 'Worktrees', 'grp', True) + ex(2, 'main', 'wt', True, cls='cur') + \
        ex(3, 'src', 'dir', True) + ex(4, 'App.tsx', 'file', None, '', on=True) + ex(4, 'store.ts', 'file') + ex(3, 'README.md', 'file') + ex(2, 'feat/calendar-feed', 'wt', False)
    pf = panel(strip([('App.tsx', 'i-doc'), 'Changes'], 'App.tsx'), body_file('App.tsx', ()).replace('<span>auth</span>', '<span>src</span>'),
               phd('App.tsx', '<span class="t3" style="margin-left:8px">orbyn-planner · main</span>'))
    add('explorer-other-project', 'Left bar: browsing another project', frame(
        tpl, 'explorer-other-project', 'Left bar: browsing another project',
        'Any project and any of its worktrees can be browsed from the same bar, without leaving this thread. A file from another project opens as a tab like any other; its header line names the project and worktree (“orbyn-planner · main”) and its tooltip repeats them. '
        'It is read-only unless the open thread runs in that worktree. Closing the tab does not close the unfolded rows.',
        left_bar(project_tree('', False, False).replace(ex(0, 'orbyn-planner', 'proj', False), pl)), pf))

    add('explorer-narrow', 'Left bar: at the minimum width', frame(
        tpl, 'explorer-narrow', 'Left bar: at the minimum width',
        'At the 180 px minimum names truncate with an ellipsis and the change letters stay at the right edge; the row’s tooltip shows the full name. Indentation is 13 px per level, so a deep folder never pushes a name out of sight: below 8 levels the indent stops growing and a breadcrumb in the tooltip names the folder.',
        left_bar(project_tree(files_rows(), True)), pChanges, cols=180))

    kb = frame(tpl, 'explorer-keyboard', 'Left bar: keyboard',
               'The tree is one tab stop. ↑ and ↓ move, → opens a folder (or moves into it), ← closes it (or moves to its parent), Home and End jump, ↵ opens the file as a tab, ⌥↵ opens it in the editor, Space previews it without taking focus, and typing starts the filter. '
               'The focused row gets a 2 px ring in --t1 inside its edges, the same as the other lists.',
               left_bar(project_tree(files_rows().replace('x2r on', 'x2r on foc', 1), True)), pChanges)
    kb = kb.replace('<div class="stage">', '<div class="x2kb"><span><kbd>↑</kbd><kbd>↓</kbd> move</span><span><kbd>→</kbd><kbd>←</kbd> open or close</span><span><kbd>↵</kbd> open as tab</span><span><kbd>⌥↵</kbd> open in editor</span><span><kbd>Space</kbd> preview</span></div><div class="stage">', 1)
    add('explorer-keyboard', 'Left bar: keyboard', kb)

    pfile = panel(strip([('redirect.ts', 'i-doc'), 'Changes', 'Browser'], 'redirect.ts'), body_file(), phd('redirect.ts', '<span class="t3" style="margin-left:8px">fix/login</span>'))
    add('explorer-file-tab', 'A file opened as a tab', frame(
        tpl, 'explorer-file-tab', 'A file opened as a tab',
        'Opening a file from the left bar adds a tab to the side panel. File tabs are icon-only like every other tab; the line under the strip names the file and its worktree. Changed lines carry a bar in the gutter, and the file opens read-only with Open in editor. '
        'A file tab can be closed, reordered and maximised like any other tab, and is remembered per thread. Files that changed in this thread also appear in Changes; this tab shows the whole file. Images, PDFs and zip files preview here as before.',
        left_bar(project_tree(files_rows(), True)), pfile))

    # ------------------------------------------------------------ side panel
    add('panel-empty', 'Side panel: no tabs', frame(
        tpl, 'panel-empty', 'Side panel: no tabs',
        'The side panel starts with no tabs. Opening it shows only the + button and an empty state with the three most used choices; nothing is open until the person picks it. Closing the last tab returns here. '
        'The thread’s open tabs are remembered, so reopening a thread that had Changes and Browser open brings them back (see Remembered per thread).',
        left_bar(project_tree('', False, True)), panel(strip([], None), empty_panel_body(), '')))

    launch = menu(LAUNCH, 'right:12px;top:94px;width:230px', 'Open a tab')
    add('panel-launcher-menu', 'Side panel: the + launcher', frame(
        tpl, 'panel-launcher-menu', 'Side panel: the + launcher',
        'The + button opens one list of what can be opened: Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, and Open file… (⌘P). Changes and Tools are single tabs: choosing one that is already open focuses it. Browser opens a new tab each time. '
        'Crew views opens the submenu on the next frame. Terminal is not here: it is the thread header’s button and opens the drawer. Details is not here either: it is the popover from the thread header.',
        left_bar(project_tree('', False, True)), panel(strip([('Changes', 'i-diff')], 'Changes', plus_on=True), body_changes(), phd('Changes')), launch))

    crew_menu = menu([('i-flow', 'Flow', '', ''), ('i-users', 'Crew map', '', ''), ('i-table', 'Taskboard', '', ''), '-', ('i-chat', 'Conversation lanes', '', ''), ('i-bell', 'Needs you', '', ''), ('i-check', 'Task report', '', '')],
                     'right:250px;top:206px;width:200px', 'Crew views')
    add('panel-launcher-crew', 'Side panel: Crew views submenu', frame(
        tpl, 'panel-launcher-crew', 'Side panel: Crew views submenu',
        'Crew views opens for the open thread’s crew. A thread with no crew shows the submenu with one line, “This thread has no crew. Start one from the engine picker.”, and nothing else. Each view opens as a tab named for it.',
        left_bar(project_tree('', False, True)), panel(strip([('Changes', 'i-diff')], 'Changes', plus_on=True), body_changes(), phd('Changes')),
        menu(LAUNCH, 'right:12px;top:94px;width:230px', 'Open a tab').replace('<div class="mi" role="menuitem" tabindex="0">' + svg('i-users') + 'Crew views', '<div class="mi on" role="menuitem" tabindex="0">' + svg('i-users') + 'Crew views') + crew_menu))

    ds = strip(['Changes', 'Browser', 'Tools'], 'Changes', drag='Browser')
    ds = ds.replace('<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"', '<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"', 1)
    ds = ds.replace('<span class="ptab x2-drag"', '<span class="x2ins"></span><span class="ptab x2-drag"', 1)
    add('panel-tabs-drag', 'Side panel: reordering tabs', frame(
        tpl, 'panel-tabs-drag', 'Side panel: reordering tabs',
        'Tabs are browser-style: drag one to reorder it. The dragged tab lifts with a soft shadow and a 2 px line shows where it will land; the other slots slide aside in 150 ms and settle on the 32 px grid. Esc cancels the drag. '
        'The order is kept per thread, and “Reset tab order” in the + menu appears only after it has been changed.',
        left_bar(project_tree('', False, True)), panel(ds, body_changes(), phd('Changes'))))

    tm = menu([('i-x', 'Close tab', '', '⌘W'), ('i-x', 'Close other tabs', '', ''), ('i-x', 'Close all tabs', '', ''), '-', ('i-copy', 'Duplicate tab', '', ''), ('i-max', 'Maximise panel', '', '')],
              'right:14px;top:130px;width:200px', 'Tab menu')
    add('panel-tab-menu', 'Side panel: tab menu', frame(
        tpl, 'panel-tab-menu', 'Side panel: tab menu',
        'The ⋯ on the line under the strip belongs to the active tab. Close all tabs returns the panel to its empty state. Duplicate tab is available for Browser and file tabs only. With one tab open the menu shows Close tab and Maximise only (see Side panel tabs: one tab).',
        left_bar(project_tree('', False, True)), panel(strip(['Changes', 'Browser', 'Tools'], 'Changes'), body_changes(), phd('Changes')), tm))

    def mini(title, tabs, act, cap):
        return ('<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:320px;height:150px">%s%s'
                '<div class="x2note">%s</div></div></div>' % (title, strip(tabs, act), phd(act), cap))
    add('panel-tabs-per-thread', 'Side panel: remembered per thread', (
        '<section id="panel-tabs-per-thread"><h2>Side panel: remembered per thread</h2><p>Each thread remembers its own tabs, their order, the active tab and the panel width. Opening another thread swaps the panel to that thread’s tabs; a thread that has never had a panel opens it empty. '
        'File tabs are remembered by path, so a file that no longer exists shows its tab with “This file is gone” and a Close button, not an error.</p><div class="stage"><div class="app tstage">'
        + mini('Fix login redirect', [('Changes', 'i-diff'), ('redirect.ts', 'i-doc'), 'Browser'], 'Changes', 'Changes, a file and Browser were open here.')
        + mini('Calendar feed token', ['Tools'], 'Tools', 'Only Tools was open here.')
        + mini('Project icon picker', [], 'Nothing open', 'Never opened: the panel starts empty.').replace(phd('Nothing open'), '')
        + '</div></div></section>'))

    # ------------------------------------------------------------ details popover
    def dpop(card, **kw):
        return popover(card, **kw)
    base_side = left_bar(project_tree('', False, True))
    pEmpty = panel(strip([], None), empty_panel_body(), '')

    def dframe(sid, title, desc, card, **kw):
        return frame(tpl, sid, title, desc, base_side, pChanges, dpop(card, **kw), ph=ph_variant(tpl.ph, True, True))

    add('details-popover', 'Details popover', dframe(
        'details-popover', 'Details: the one place',
        'Details is one popover from the thread header’s Details button and nowhere else: the card at the top of the side panel and the Details tab are gone, so the same facts are never shown twice. It lists, in this order: Branch and path, Changes, Pull requests, Automations, Tools, Local servers and Scripts, then Open in editor. '
        'Rows that open something have a chevron: Changes opens the Changes tab, Pull requests opens the pull request, Automations and Tools open their lists, Local servers opens the address. The button is pressed while the popover is open; Esc or a click outside closes it and focus returns to the button. '
        'Each row shows only what the engine and the project can say; the values here are samples.',
        details_card(card_rows())))
    add('details-popover-loading', 'Details popover: loading', dframe(
        'details-popover-loading', 'Details: loading',
        'Labels stay and values load. The placeholders appear only after 400 ms; a card that fills sooner never shows them. Rows that depend on the network (Pull requests) fill last and do not hold up the others.',
        details_card(skeleton=True)))
    add('details-popover-empty', 'Details popover: empty rows', dframe(
        'details-popover-empty', 'Details: rows with nothing to show',
        'A row with nothing to show says so in muted words and has no chevron: “No pull request yet” with its two actions, “None on this thread”, “None running”, “None in this project”. The row is never hidden, so a person can tell “nothing” from “not loaded”.',
        details_card(card_rows(pr=False, automations=False, servers=0, scripts=False, tools=('<span class="t3">Reported at the first run</span>', 'Claude Code')))))
    add('details-popover-error', 'Details popover: couldn’t read', dframe(
        'details-popover-error', 'Details: couldn’t read',
        'When the details can’t be read, the card keeps its title and shows one compact error row, “Couldn’t read the details.”, with Try again. Rows that were already loaded stay as they were; only the failed ones are replaced.',
        details_card(drow('i-branch', 'Branch', MONO % 'fix/login', '~/orbyn-engineering') + '<div class="x2banner err" style="margin:6px 10px"><span>Couldn’t read the details.</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 9px">Try again</span></div>')))
    add('details-popover-many-servers', 'Details popover: many servers', dframe(
        'details-popover-many-servers', 'Details: many local servers',
        'With more than three servers the row shows the count and the first three addresses, then “+N more”. The chevron opens the full list in a submenu where each address has Open, Copy and Stop.',
        details_card(card_rows(servers=7))))
    add('details-popover-tools-not-reported', 'Details popover: tools not reported', dframe(
        'details-popover-tools-not-reported', 'Details: Tools not reported by the engine',
        'One honest state per engine, never two. An engine that does not list its tools shows “Not reported by OpenCode” on the Tools row and the Tools tab says the same thing; there is no “Not reported yet” beside it and no error. '
        'An engine that is expected to report but failed shows the error state instead (see Tools tab: couldn’t read). Before the first run of an engine that reports, the row says “Reported at the first run”.',
        details_card(card_rows(tools=('<span class="t3">Not reported by OpenCode</span>', '')))))
    add('details-popover-narrow', 'Details popover: narrow window', frame(
        tpl, 'details-popover-narrow', 'Details: narrow window',
        'In a narrow window (the 640 px layout) the popover is 320 px wide and anchors to the button’s right edge; long paths and branch names truncate with an ellipsis and show in full in a tooltip. Below 600 px it becomes a sheet from the bottom with a grabber, like the phone layout.',
        base_side, '', popover(details_card(card_rows()), right=12, top=50, width=320), ph=ph_variant(tpl.ph, True, False), cols=180, width=700))

    # ------------------------------------------------------------ Changes
    P = lambda body, tabs=('Changes', 'Browser', 'Tools'), w=None, hdr=None: panel(strip([(t, ICON[t]) if t in ICON else t for t in tabs], 'Changes'), body, hdr if hdr is not None else phd('Changes'), width=w)
    sb = base_side
    add('changes-default', 'Changes', frame(
        tpl, 'changes-default', 'Changes',
        'Changes replaces Diff, with one header. The scope menu says what is being compared (Working tree, Turn, Thread, Branch or Commit) and the pair beside it says against what (“main → origin/main”); +4 −3 is the total for that scope. At the right, one View options button holds Unified or Split, whitespace and the other switches. '
        'Below it a file list with a filter, then each file: its change letter, name, +/−, Open in editor and (for Markdown) a Rendered/Source toggle. Lines have their number in a gutter on the left, long lines wrap, and the raw git header (diff --git, index, ---/+++) is not shown. '
        'There are no numbered pills on the right: the gutter is the only place line numbers appear.',
        sb, P(body_changes())))
    add('changes-wide', 'Changes: wide, with a Markdown file', frame(
        tpl, 'changes-wide', 'Changes: wide, with a Markdown file',
        'Maximised (Restore returns the thread beside it), the file list moves to the right so the diff gets the width: a filter at its top, then every changed file with its letter and +/−. Wrapped lines keep one number, at the first row of the line. '
        'A Markdown file shows a Rendered/Source toggle (Source here). The header is the same single row as in the narrow panel.',
        sb, panel(strip([('Changes','i-diff'),('Browser','i-globe'),('Tools','i-plug')],'Changes',restore=True), body_wide(), phd('Changes'), width='auto'), maximised=True))
    add('changes-markdown-rendered', 'Changes: Markdown, rendered', frame(
        tpl, 'changes-markdown-rendered', 'Changes: Markdown, rendered',
        'The Rendered toggle shows the file as the reader will see it; comments are off in this mode and the toggle says why in its tooltip (“Switch to Source to comment on lines”). The choice is remembered per file type.',
        sb, panel(strip([('Changes','i-diff'),('Browser','i-globe'),('Tools','i-plug')],'Changes',restore=True), body_wide(md_mode='rendered'), phd('Changes'), width='auto'), maximised=True))
    add('changes-split', 'Changes: split view', frame(
        tpl, 'changes-split', 'Changes: split view',
        'Split puts the old file on the left and the new one on the right, each with its own numbers. It is chosen in View options and needs about 640 px; narrower than that the panel stays Unified and the Split item is disabled with its reason.',
        sb, panel(strip([('Changes','i-diff'),('Browser','i-globe'),('Tools','i-plug')],'Changes',restore=True), body_wide(split=True, scope='Working tree', files=FILES2, name='auth/redirect.ts'), phd('Changes'), width='auto'), maximised=True))

    scope_menu = menu(['#Compare', ('i-edit', 'Working tree', 'on', 'uncommitted'), ('i-refresh', 'Turn', '', 'Turn 2 of 2 ›'), ('i-chat', 'Thread', '', 'everything this thread changed'),
                       ('i-branch', 'Branch', '', 'against main'), ('i-git', 'Commit', '', 'pick a commit ›')], 'right:20px;top:112px;width:290px', 'Scope')
    add('changes-scope-menu', 'Changes: scope menu', frame(
        tpl, 'changes-scope-menu', 'Changes: scope menu',
        'Five scopes in one menu, with what each means in plain words. Turn and Commit open a second list to pick which one. The current scope is marked and named on the button. A scope with nothing in it is still listed; choosing it shows the empty state.',
        sb, P(body_changes(scope_on=True)), scope_menu))
    pair_menu = menu(['#Base', ('i-branch', 'main', 'on', ''), ('i-branch', 'develop', '', ''), ('i-branch', 'release/0.9', '', ''), '-', '#Compare with', ('i-branch', 'origin/main', 'on', ''), ('i-branch', 'fix/login', '', 'this branch'), ('i-git', 'Merge base', '', '')],
                     'right:20px;top:112px;width:260px', 'Compare')
    add('changes-compare-menu', 'Changes: compare pair', frame(
        tpl, 'changes-compare-menu', 'Changes: compare pair',
        'The pair “main → origin/main” is a button: it picks the base and the branch compared with it. It matters for Branch and Commit scopes; for Working tree the pair is shown as context and the menu is disabled.',
        sb, P(body_changes(scope='Branch')), pair_menu))
    view_menu = menu([('', 'Unified', 'on', ''), ('', 'Split', '', ''), '-', ('', 'Ignore whitespace', '', ''), ('', 'Hide test files', '', ''), ('', 'Collapse all files', '', ''), ('', 'Wrap long lines', 'on', '')],
                     'right:20px;top:112px;width:220px', 'View options')
    add('changes-view-menu', 'Changes: view options', frame(
        tpl, 'changes-view-menu', 'Changes: view options',
        'One menu for how the diff is drawn: Unified or Split, Ignore whitespace, Hide test files, Collapse all files and Wrap long lines. The settings are remembered on this device and the defaults come from Settings › Diffs & pull requests. The button is highlighted when anything differs from the defaults.',
        sb, P(body_changes(view_on=True)), view_menu))

    skl = ''.join('<div class="x2sk" style="width:%d%%"></div>' % w for w in (60, 90, 75, 85, 50, 80, 70))
    add('changes-loading', 'Changes: loading', frame(
        tpl, 'changes-loading', 'Changes: loading',
        'The header and scope menu are usable at once; the file list and diff show placeholder rows after 400 ms.',
        sb, P(ch_header() + skl)))
    add('changes-empty', 'Changes: empty', frame(
        tpl, 'changes-empty', 'Changes: empty',
        'A scope with no changes says so in one line and offers the nearest useful scope: “No changes in Working tree. Show Branch changes”. It is not an error.',
        sb, P(ch_header(plus='+0', minus='−0') + '<div class="x2empty">%s<h4>No changes in Working tree</h4><span>Everything is committed.</span><span class="ghost">Show Branch changes</span></div>' % svg('i-diff', 'ic big'))))
    add('changes-huge', 'Changes: very large diff', frame(
        tpl, 'changes-huge', 'Changes: very large diff',
        'A diff over 2,000 lines is cut after the first screen so the panel stays fast. The row says how much is hidden and Show anyway draws the rest. Large generated files (lock files, build output) start collapsed with the same row.',
        sb, P(ch_header(plus='+4,812', minus='−120') + file_list([('package-lock.json', 'M', '+4,790 −118'), ('auth/redirect.ts', 'M', '+2 −1')], 0)
              + fhead('package-lock.json', 'M', '+4,790', '−118') + '<div class="x2banner"><span>Large diff: 4,908 lines not shown.</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 9px">Show anyway</span></div>')))
    add('changes-binary', 'Changes: binary file', frame(
        tpl, 'changes-binary', 'Changes: binary file',
        'A binary file shows its size before and after instead of lines, with Open to preview it when the type is known (images, PDFs).',
        sb, P(ch_header(plus='+0', minus='−0') + file_list([('assets/logo.png', 'M', '214 KB → 236 KB')], 0) + fhead('assets/logo.png', 'M', '214 KB', '→ 236 KB').replace('<span class="icb" role="button" aria-label="Open in editor" title="Open in editor">', '<span class="icb" role="button" aria-label="Open" title="Open">')
              + '<div class="x2banner"><span>Binary file changed.</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 9px">Open</span></div>')))
    add('changes-rename', 'Changes: renamed file', frame(
        tpl, 'changes-rename', 'Changes: renamed file',
        'A rename shows the old and new path on one row with “R” and the similarity; the diff shows only lines that changed in the move. A pure rename with no edits says “Renamed, no changes to the lines”.',
        sb, P(ch_header(plus='+1', minus='−1') + file_list([('auth/next.ts ← auth/redirect.ts', 'R', '94%')], 0) + fhead('auth/next.ts', 'R', '+1', '−1').replace('<span class="nm">auth/next.ts</span>', '<span class="nm">auth/next.ts <span class="t3">from auth/redirect.ts · 94% similar</span></span>')
              + diff_block(None, (), None, None, lines=[('', 14, 'export function after(req) {'), ('del', 15, '  return &quot;/home&quot;'), ('add', 15, '  return &quot;/&quot;'), ('', 16, '}')]))))
    conf = ('<div class="x2banner"><span>Merge conflict in 2 files. Resolve them in the editor, then refresh.</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 9px">Open in editor</span></div>')
    add('changes-conflict', 'Changes: conflict', frame(
        tpl, 'changes-conflict', 'Changes: conflict',
        'Conflicted files are listed first with a “U” and the conflict markers are shown as they are in the file. Orbyn does not resolve them here: one banner says how many files and opens the editor. Amber is not used, because nothing is waiting on an answer from the person.',
        sb, P(ch_header(plus='2 conflicts', minus='', narrow=True) + conf + file_list([('auth/redirect.ts', 'U', 'conflict'), ('auth/session.ts', 'U', 'conflict')], 0)
              + fhead('auth/redirect.ts', 'U', 'conflict', '') + diff_block(None, (), None, None, lines=[('', 14, '&lt;&lt;&lt;&lt;&lt;&lt;&lt; HEAD'), ('add', 15, '  return &quot;/&quot;'), ('', 16, '======='), ('del', 17, '  return &quot;/home&quot;'), ('', 18, '&gt;&gt;&gt;&gt;&gt;&gt;&gt; main')]))))
    add('changes-error', 'Changes: couldn’t read', frame(
        tpl, 'changes-error', 'Changes: couldn’t read',
        'When the changes can’t be read, the header stays and one compact error row replaces the list: “Couldn’t read the changes.” with Try again and the reason in its tooltip. The last diff is not kept on screen, so nothing out of date is mistaken for current.',
        sb, P(ch_header() + '<div class="x2banner err"><span>Couldn’t read the changes.</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 9px">Try again</span></div>')))
    add('changes-narrow', 'Changes: narrow panel', frame(
        tpl, 'changes-narrow', 'Changes: narrow panel',
        'At the 320 px minimum the header wraps to two rows: scope, total and options on the first, the compare pair on the second. The file list stays above the diff, long file names truncate in the middle, and lines wrap so there is never sideways scrolling.',
        sb, P(body_changes(narrow=True), w=320)))

    # ------------------------------------------------------------ line comments
    add('comment-hover', 'Comments: gutter +', frame(
        tpl, 'comment-hover', 'Comments: gutter +',
        'There are no number pills on the right edge any more. Hovering a line’s number in the gutter turns it into a “+”; keyboard focus on a line does the same (↑ and ↓ move, C comments). Click the + to comment on that line, or drag down the gutter to select several lines.',
        sb, P(body_changes(hov=16))))
    comp = ('<div class="cmt2"><span class="t3">Comment on lines 15–16</span><div class="ta">Does inside() reject //evil.com<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span></div>'
            '<div class="row"><span class="t3" style="flex:1">Sent to the agent with the lines</span><span class="ghost" style="height:26px">Cancel</span><span class="btn" style="height:26px">Comment</span></div></div>')
    add('comment-select', 'Comments: selected lines', frame(
        tpl, 'comment-select', 'Comments: selected lines',
        'Dragging down the gutter (or Shift+click) selects lines; they get a soft fill and a bar at the left, and the comment box opens under the last one. Comment sends it to the agent with the file and line range, using the same comment threads as before. ⌘↵ sends, Esc cancels.',
        sb, P(body_changes(sel=(15, 16), composer=(16, comp)))))
    thread = ('<div class="cmt2"><span><b>You</b> · Also allow relative paths like <span class="code">./settings</span>. <span class="t3">Sent to the agent</span></span>'
              '<span><b>Agent</b> · Done: <span class="code">inside()</span> now accepts <span class="code">./</span> paths.</span><div class="row"><span class="ghost" style="height:24px">Reply</span><span class="ghost" style="height:24px">Resolve</span></div></div>')
    add('comment-thread', 'Comments: a thread', frame(
        tpl, 'comment-thread', 'Comments: a thread',
        'A comment stays under its line as a thread, with the agent’s reply. Resolve folds it to a one-line marker in the gutter (a small dot) that opens it again; resolved threads are listed in the Review tab.',
        sb, P(body_changes(comment=(15, thread)))))
    cmenu = menu([('i-chat', 'Comment', 'on', '⌘↵'), '-', ('i-users', 'Brief a worker…', '', ''), ('i-check', 'Finding for a reviewer lane…', '', '')], 'right:30px;top:420px;width:260px', 'Send as')
    add('comment-crew-menu', 'Comments: in a Crew', frame(
        tpl, 'comment-crew-menu', 'Comments: in a Crew',
        'In a thread that has a crew the Comment button has a small menu: Comment (to the agent, as before), Brief a worker… (turns the lines and text into a task brief for a crew worker, opening the brief form pre-filled), and Finding for a reviewer lane… (files it as an unconfirmed finding with the path and line, for a chosen reviewer lane). Outside a crew the menu is not shown.',
        sb, P(body_changes(sel=(15, 16), composer=(16, comp.replace('<span class="btn" style="height:26px">Comment</span>', '<span class="btn" style="height:26px">Comment %s</span>' % svg('i-down', 'ic xs')))), ), cmenu))

    # ------------------------------------------------------------ Tools tab
    nr = ('<div class="x2empty">%s<h4>Not reported by OpenCode</h4><span>OpenCode doesn’t list its tools to Orbyn, so there is nothing to show here. Orbyn’s own skills are still available.</span>'
          '<div style="display:flex;gap:8px;align-items:center;margin-top:6px;color:var(--t2)">%s<span>Skills</span><span class="t3">39</span><span class="ghost" style="height:24px">Open Skills</span></div></div>' % (svg('i-plug', 'ic big'), svg('i-book')))
    tp = lambda body: panel(strip(['Changes', 'Tools'] if False else [('Changes', 'i-diff'), ('Tools', 'i-plug')], 'Tools'), body, phd('Tools'))
    add('tools-not-reported', 'Tools tab: not reported by the engine', frame(
        tpl, 'tools-not-reported', 'Tools tab: not reported by the engine',
        'An engine that does not list its tools gets one plain state: “Not reported by {Engine}.” It is not an error, so it has no red and no Try again. The Details popover’s Tools row says the same words, and the two never disagree. Orbyn’s own skills library is still shown, because Orbyn knows it without asking the engine.',
        sb, tp(nr), popover(details_card(card_rows(tools=('<span class="t3">Not reported by OpenCode</span>', ''))), right=96, top=50, width=392) if False else '', ph=ph_variant(tpl.ph, False, True)))
    er = ('<div class="x2banner err" style="margin-top:14px"><span><b style="font-weight:600">Couldn’t read the tools.</b><br>OpenCode didn’t answer in 10 seconds.</span><span class="sp"></span><span class="ghost" style="height:26px;padding:0 10px">Try again</span></div>'
          '<div class="x2note">The list below is from 14:02 and may be out of date.</div>')
    add('tools-error', 'Tools tab: couldn’t read', frame(
        tpl, 'tools-error', 'Tools tab: couldn’t read',
        'An engine that should report but did not shows one error with its reason and Try again. It never appears together with “Not reported”: the Details popover’s Tools row says “Couldn’t read” in the same words. When an earlier list exists it stays below, dimmed, with its time, so nothing the person knew disappears.',
        sb, tp(er), '', ph=ph_variant(tpl.ph, False, True)))

    return out

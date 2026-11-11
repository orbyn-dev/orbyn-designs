"""Explorer gap frames and usage corrections (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only.

New frames (after explorer-file-tab): explorer-conflict-states, explorer-readonly-locked, explorer-truncated,
explorer-non-git, explorer-no-thread.
Corrections (ids unchanged): changes-conflict (conflicted letter is "!"), usage-limits ("Pooled" -> "Engines"),
usage-providers-error (no last read), usage-providers and usage-providers-narrow (names are examples).
"""
import re

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()


def span(i):
    a = s.index('<section id="%s"' % i)
    return a, s.index('</section>', a) + 10


def sec(i):
    a, b = span(i)
    return s[a:b]


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global s
    a, b = span(i)
    t = s[a:b]
    if old in new:  # new extends old: done when new is already there
        if new in t:
            return
    elif old not in t:
        assert new in t, (i, old[:70])
        return
    assert old in t, (i, old[:70])
    s = s[:a] + t.replace(old, new, count) + s[b:]


# ---------------------------------------------------------------- CSS
CSS = """
/* Explorer gap frames (2026-11-12): conflicted letter, deleted rows, truncated folders, no-thread state. */
.xm.xg-bang{color:var(--t1);font-weight:700}
.x2r.xg-c{background:linear-gradient(var(--t2),var(--t2)) left center/2px 100% no-repeat,var(--raise)}
.x2r.xg-c .nm{color:var(--t1)}
.x2r.xg-c.on{background:linear-gradient(var(--t2),var(--t2)) left center/2px 100% no-repeat,var(--sel)}
.x2r.xg-d .nm{color:var(--t3);text-decoration:line-through}
.x2r.xg-miss .nm{color:var(--t3)}
.x2r.xg-miss .ic.sm{color:var(--t3)}
.x2r.xg-cap{color:var(--t3);font-size:12px;height:auto;flex-direction:column;align-items:flex-start;gap:1px;padding-top:3px;padding-bottom:5px}
.x2r.xg-cap .nm{flex:none;max-width:100%}
.x2r.xg-cap .xg-hint{display:inline-flex;align-items:center;gap:4px;color:var(--t3);font-size:11.5px}
.x2r.xg-gap{color:var(--t3);height:16px;font-size:12px;letter-spacing:2px}
.xg-cap-label{font-size:12px;color:var(--t2);padding:0 4px 8px;line-height:1.4}
.xg-empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:24px;text-align:center;color:var(--t3);font-size:12.5px;min-height:420px}
.xg-empty h4{margin:0;font-size:14px;font-weight:600;color:var(--t1)}
.xg-empty .ic.big{width:22px;height:22px;color:var(--t3)}
.xg-note{font-size:12px;color:var(--t3);margin-top:6px}
.xg-nogit{font-size:12px;color:var(--t3);margin-top:6px}
"""
if 'Explorer gap frames (2026-11-12)' not in s:
    s = s.replace('</style>', CSS + '</style>', 1)

# ---------------------------------------------------------------- pieces from explorer-default
base = sec('explorer-default')
ST = base.index('<div class="stage">')
TS = base.index('<div class="x2tree"')
Q = base.rindex('<div class="nav" style="margin-top:auto">')
MS = base.index('<main class="emain">')
PRE = base[ST:TS]
MID = base[Q:MS]
ECOL = base[base.index('<div class="ecol">'):base.index('<aside class="panel">')]
PANEL_DEFAULT = base[base.index('<aside class="panel">'):base.index('</aside></main>') + 8]
END = '</main></div></div></div>'

CHV_D = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-down"/></svg>'
CHV_R = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-right"/></svg>'
ICO_DOC = '<svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg>'
ICO_FOLDER = '<svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>'
ICO_BRANCH = '<svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>'


def row(d, name, kind='file', open_=False, letter=None, cls='', extra='', xdot=False):
    chv = (CHV_D if open_ else CHV_R) if kind in ('folder', 'branch', 'proj') else ''
    ico = {'file': ICO_DOC, 'folder': ICO_FOLDER, 'branch': ICO_BRANCH, 'proj': ''}[kind]
    let = ''
    if letter:
        c = {'M': 'm', 'A': 'a', 'D': 'd', 'R': 'r', 'U': 'u', '!': 'xg-bang'}[letter]
        let = '<span class="xm %s" aria-label="%s">%s</span>' % (c, {'M': 'Modified', 'A': 'Added', 'D': 'Deleted', 'R': 'Renamed', 'U': 'Untracked', '!': 'Conflicted'}[letter], letter)
    dot = '<span class="xdot" role="img" aria-label="Current worktree" title="Current worktree"></span>' if xdot else ''
    return '<div class="x2r%s" role="treeitem" style="--d:%d">%s%s<span class="nm">%s</span>%s%s%s</div>' % (
        (' ' + cls) if cls else '', d, chv, ico, name, let, dot, extra)


def thread_rows(selected=True):
    return ('<div class="nav sub%s"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>' % (' on' if selected else '')
            + '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>'
            + '<div class="nav sub"><span class="nm">Usage cost filters</span><span class="n">1d</span></div>')


def tree(rows):
    return '<div class="x2tree" role="tree" aria-label="Projects, worktrees and files">%s</div>' % ''.join(rows)


def window(tr, ecol, panel, extra='', h=864):
    return PRE.replace('height:864px', 'height:%dpx' % h, 1) + tr + MID + '<main class="emain">' + ecol + panel + extra + END


def frame(fid, title, desc, body):
    return '<section id="%s"><h2>%s</h2><p>%s</p>%s</section>' % (fid, title, desc, body)


PROJ = row(0, 'orbyn-engineering', 'proj', True, extra='<span class="n amber">1</span>')
THREADS = row(1, 'Threads', 'proj', True) + thread_rows()
THREADS_F = row(1, 'Threads', 'proj')
TAIL = row(0, 'orbyn-planner', 'proj') + row(0, 'orbyn-engine', 'proj')
CREW = row(2, 'feat/crew-map', 'branch')

# ---------------------------------------------------------------- 1 conflict states
cc = sec('changes-conflict')
CP = cc[cc.index('<aside class="panel">'):cc.index('</aside></main>') + 8]
fl_a = CP.index('<div class="fl2">')
fl_b = CP.index('<div class="fh2">')


def fli(letter, name, num, on=False):
    c = {'M': 'm', 'A': 'a', 'D': 'd', 'R': 'r', 'U': 'u', '!': 'xg-bang'}[letter]
    return '<div class="fli%s"><span class="xm %s">%s</span><span class="nm">%s</span><span class="num">%s</span></div>' % (' on' if on else '', c, letter, name, num)


FL = ('<div class="fl2"><div class="flf"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span class="t3">Filter files</span></div>'
      + fli('!', 'auth/redirect.ts', 'conflict', True) + fli('!', 'auth/session.ts', 'conflict')
      + fli('M', 'auth/redirect.test.ts', '+2 −2') + fli('A', 'auth/token.ts', 'new file')
      + fli('R', 'auth/login.ts', 'renamed') + fli('D', 'auth/legacy.ts', '+0 −12') + fli('U', 'scratch.md', 'not tracked') + '</div>')
CP1 = CP[:fl_a] + FL + CP[fl_b:]
CP1 = CP1.replace('<span class="xm u">U</span><span class="nm">auth/redirect.ts</span><span class="num">conflict <span class="r"></span></span>',
                  '<span class="xm xg-bang">!</span><span class="nm">auth/redirect.ts</span><span class="num">conflict <span class="r"></span></span>')
rows1 = [PROJ, THREADS_F,
         row(1, 'Worktrees', 'proj', True),
         row(2, 'main', 'branch'),
         row(2, 'fix/login', 'branch', True, cls='cur', xdot=True),
         row(3, 'auth', 'folder', True),
         row(4, 'redirect.ts', letter='!', cls='xg-c on'),
         row(4, 'session.ts', letter='!', cls='xg-c'),
         row(4, 'redirect.test.ts', letter='M'),
         row(4, 'token.ts', letter='A'),
         row(4, 'login.ts', letter='R'),
         row(4, 'legacy.ts', letter='D', cls='xg-d'),
         row(3, 'scratch.md', letter='U'),
         row(3, 'AGENTS.md'),
         CREW, TAIL]
F1 = frame(
    'explorer-conflict-states', 'Left bar: change letters, deleted and conflicted files',
    'A letter at the right of a file is its change: M modified, A added, D deleted, R renamed, U untracked and ! conflicted. '
    'A deleted file keeps its name in muted text with a line through it, so it reads as gone but can still be found. '
    'A conflicted file (it holds merge conflict markers) has its name in full ink, a bold ! and a light row tint with a left edge, so it stands out from the plain M, A, R and U rows. '
    'The ! is neutral ink, not amber and not red: amber is Needs you and red is failed, and nothing is waiting on an answer from the person (see Changes: conflict). '
    'A folder that holds changes shows no letter, as before. The panel lists the same files with the same letters, conflicted files at the top; the Changes list uses ! for a conflict, not U.',
    window(tree(rows1), ECOL, CP1, h=960))

# ---------------------------------------------------------------- 2 locked / missing worktree
ro = sec('explorer-readonly-worktree')
RP = ro[ro.index('<aside class="panel">'):ro.index('</aside></main>') + 8]
BANNER_OLD = ('<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
              '<span>Read-only · not this thread’s worktree</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 8px;font-size:11.5px">Start a thread here</span></div>')
assert BANNER_OLD in RP
BANNER_LOCKED = ('<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
                 '<span>This worktree is locked. Files open read-only.</span></div>')
RP_LOCKED = RP.replace(BANNER_OLD, BANNER_LOCKED)
# Locked: only the file tab (no Changes tab of another worktree)
rows2a = [PROJ, THREADS, row(1, 'Worktrees', 'proj', True),
          row(2, 'main', 'branch', True, extra='<span class="n t3" style="font-size:11px">Locked</span>'),
          row(3, 'auth', 'folder', True),
          row(4, 'redirect.ts', cls='on'),
          row(4, 'redirect.test.ts'),
          row(4, 'session.ts'),
          row(2, 'fix/login', 'branch', cls='cur', xdot=True),
          CREW, TAIL]
A2 = window(tree(rows2a), ECOL, RP_LOCKED)

rows2b = [PROJ, THREADS, row(1, 'Worktrees', 'proj', True),
          row(2, 'main', 'branch'),
          row(2, 'fix/login', 'branch', cls='cur', xdot=True),
          '<div class="x2r xg-miss on" role="treeitem" style="--d:2" aria-label="feat/crew-map, missing from disk">%s<span class="nm">feat/crew-map</span><span class="n t3" style="font-size:11px">Missing</span></div>' % ICO_BRANCH,
          TAIL]
pe = sec('panel-empty')
PE = pe[pe.index('<aside class="panel">'):pe.index('</aside></main>') + 8]
MISSING_BODY = ('<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
                '<span>This worktree is missing from disk.</span></div>'
                '<div class="pbody x2-pbody"><div class="x2empty"><svg class="ic big" aria-hidden="true"><use href="#i-folder"/></svg><h4>Nothing to browse</h4>'
                '<span>Its folder was moved or deleted. Restore the folder and refresh, or remove the worktree from the list.</span>'
                '<div class="x2chips"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Refresh</span>'
                '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Remove worktree…</span></div></div></div></aside>')
PB = PE[:PE.index('<div class="pbody x2-pbody">')] + MISSING_BODY
B2 = window(tree(rows2b), ECOL, PB)
F2 = frame(
    'explorer-readonly-locked', 'Left bar: a locked or missing worktree',
    'Two more cases beside the read-only worktree frame. A locked worktree is kept as it is: its row says Locked, its files can be browsed and opened but never edited, and the tab carries the banner “This worktree is locked.” '
    'Start a thread here is not offered, which is the difference from another worktree that is simply not this thread’s. '
    'A worktree whose folder is missing from disk has nothing to browse: its row is muted, has no chevron and says Missing; selecting it opens the banner “This worktree is missing from disk.” in the panel with Refresh and Remove worktree…, the same confirmation as the worktree menu. '
    'Both frames use the style of the read-only banner. Top: locked. Bottom: missing.',
    '<div class="xg-cap-label">Locked: the files open, read-only, with no thread button.</div>' + A2
    + '<div class="xg-cap-label" style="padding-top:20px">Missing from disk: nothing to browse, so the panel says so.</div>' + B2)

# ---------------------------------------------------------------- 3 truncated folder
HINT = ('<span class="xg-hint"><svg class="ic xs" aria-hidden="true"><use href="#i-search"/></svg>Filter to narrow</span>')
rows3 = [PROJ, THREADS_F, row(1, 'Worktrees', 'proj', True),
         row(2, 'main', 'branch'),
         row(2, 'fix/login', 'branch', True, cls='cur', xdot=True),
         row(3, 'auth', 'folder'),
         row(3, 'docs', 'folder'),
         row(3, 'renders', 'folder', True),
         row(4, 'frame-0001.png'), row(4, 'frame-0002.png'), row(4, 'frame-0003.png'),
         '<div class="x2r xg-gap" role="presentation" aria-hidden="true" style="--d:4"><span class="nm">⋯</span></div>',
         row(4, 'frame-0998.png'), row(4, 'frame-0999.png'), row(4, 'frame-1000.png'),
         '<div class="x2r xg-cap" role="treeitem" style="--d:4" aria-label="1,000 of 3,482 entries shown. Filter to narrow."><span class="nm">1,000 of 3,482 shown</span>%s</div>' % HINT,
         CREW, TAIL]
F3 = frame(
    'explorer-truncated', 'Left bar: a folder with more than 1,000 entries',
    'A folder lists its first 1,000 entries in the usual order. When it holds more, one quiet row closes the list: “1,000 of 3,482 shown”, with a “Filter to narrow” hint that points to the filter field under the worktree row (see Left bar: filter). '
    'It is a count of what is listed, not progress: there is no bar, no spinner and nothing is waiting, and the row is plain muted text. 3,482 is the number of entries the folder holds when it is read. '
    'In this frame the middle of the list is cut with ⋯ to fit the window; in the app the list scrolls. The thread and panel behind are unchanged.',
    window(tree(rows3), ECOL, PANEL_DEFAULT, h=1000))

# ---------------------------------------------------------------- 4 non-git project
ecol4 = ('<div class="ecol"><div class="ph bar"><h3>Rename the draft files</h3><span class="sub"><span class="hm"><svg class="ic sm"><use href="#i-folder"/></svg>notes-archive</span></span>'
         '<div class="acts"><span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</span>'
         '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>'
         '<span class="icb on" role="button" aria-label="Show side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span></div></div>'
         '<div class="tl"><div class="col"><div class="you">Put the date at the start of each file name in drafts/.</div>'
         '<div class="say">Each file in <code>drafts/</code> now starts with its date. <code>ideas.md</code> has no date in it, so I left it as it is.</div>'
         '<div class="steps"><div class="step"><svg class="ic sm"><use href="#i-eye"/></svg>Read 3 files</div>'
         '<div class="step"><svg class="ic sm"><use href="#i-edit"/></svg>Renamed 2 files</div></div></div></div>'
         + ECOL[ECOL.index('<div class="ecomp">'):])
rows4 = [row(0, 'notes-archive', 'proj', True),
         row(1, 'Threads', 'proj', True),
         '<div class="nav sub on"><span class="nm">Rename the draft files</span><span class="n">2m</span></div>'
         '<div class="nav sub"><span class="nm">Tidy the reading list</span><span class="n">1d</span></div>',
         row(1, 'drafts', 'folder', True),
         row(2, '2026-11-04-intro.md', cls='on'),
         row(2, '2026-11-06-plan.md'),
         row(2, 'ideas.md'),
         row(1, 'reading-list.md'),
         row(1, 'README.md'),
         row(0, 'orbyn-planner', 'proj'), row(0, 'orbyn-engine', 'proj')]
LAUNCH = sec('panel-launcher-menu')
MENU = LAUNCH[LAUNCH.index('<div class="menu" role="menu" aria-label="Open a tab"'):LAUNCH.index('</main></div></div></div>')]
MENU4 = MENU.replace('<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes<span class="k">⌘D</span></div>',
                     '<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.45"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes<span class="k"></span></div>')
assert MENU4 != MENU
P4 = PE.replace('<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes</span>',
                '<span class="ghost" aria-disabled="true" style="opacity:.45"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Changes</span>')
P4 = P4.replace('</div></div></div></aside>', '</div><div class="xg-nogit">Not a Git repository.</div></div></div></aside>')
assert 'xg-nogit' in P4
P4 = P4.replace('<span class="padd" role="button"', '<span class="padd on" role="button"', 1)
F4 = frame(
    'explorer-non-git', 'Left bar: a project that is not a Git repository',
    'A folder that is not a Git repository is one project with its files: no worktree list, no branch chip and no change letters, because there is nothing to compare with. '
    'Threads still run in the folder, and the thread header names the folder where a branch would be. '
    'In the + launcher Changes is greyed out, and the empty panel says “Not a Git repository.” in muted text; the other entries work as before.',
    window(tree(rows4), ecol4, P4, MENU4))

# ---------------------------------------------------------------- 5 no thread open
ecol5 = ('<div class="ecol"><div class="ph bar"><h3>No thread open</h3><span class="sub"></span>'
         '<div class="acts"><span class="icb on" role="button" aria-label="Show side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span></div></div>'
         '<div class="xg-empty"><svg class="ic big" aria-hidden="true"><use href="#i-edit"/></svg><h4>Choose a thread</h4>'
         '<span>Pick one in the left bar, or start a new one in orbyn-engineering.</span>'
         '<div class="x2chips"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>New thread</span></div>'
         '<div class="xg-note">Opening a file does not start a thread.</div></div></div>')
rows5 = [PROJ.replace('<span class="n amber">1</span>', '<span class="n amber">1</span>'),
         row(1, 'Threads', 'proj', True) + thread_rows(False),
         row(1, 'Worktrees', 'proj', True),
         row(2, 'main', 'branch', True),
         row(3, 'auth', 'folder', True),
         row(4, 'redirect.ts', cls='on'),
         row(4, 'redirect.test.ts'),
         row(4, 'session.ts'),
         row(2, 'fix/login', 'branch'),
         CREW, TAIL]
BANNER5 = BANNER_OLD.replace('Read-only · not this thread’s worktree', 'Read-only · no thread is open')
RP5 = RP.replace(BANNER_OLD, BANNER5)
# remove the Changes tab: there is no thread to take changes from
a = RP5.index('<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes"')
b = RP5.index('<span class="padd"')
RP5 = RP5[:a] + RP5[b:]
F5 = frame(
    'explorer-no-thread', 'Left bar: opening a file with no thread open',
    'Clicking a file when no thread is open opens it as a tab in the side panel, read-only, because no thread owns a worktree: the banner says “Read-only · no thread is open” and Start a thread here opens a new thread in that worktree. '
    'The thread area shows an empty state under the header “No thread open” and has no composer. Opening a file does not start a thread and nothing is sent. '
    'No worktree in the tree is marked as the current one, and the panel has no Changes tab.',
    window(tree(rows5), ecol5, RP5))

NEW = [('explorer-conflict-states', F1, 'Left bar: change letters, deleted and conflicted files'),
       ('explorer-readonly-locked', F2, 'Left bar: a locked or missing worktree'),
       ('explorer-truncated', F3, 'Left bar: a folder with more than 1,000 entries'),
       ('explorer-non-git', F4, 'Left bar: a project that is not a Git repository'),
       ('explorer-no-thread', F5, 'Left bar: opening a file with no thread open')]

anchor = 'explorer-file-tab'
for fid, html, title in NEW:
    if '<section id="%s"' % fid in s:
        continue
    a, b = span(anchor)
    s = s[:b] + html + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    s = s[:m.end()] + '<a href="#%s">%s</a>' % (fid, title) + s[m.end():]
    anchor = fid

# ---------------------------------------------------------------- corrections
# changes-conflict: a conflicted file is "!", not "U" (U is untracked)
sub('changes-conflict', 'Conflicted files are listed first with a “U”', 'Conflicted files are listed at the top with a “!”')
sub('changes-conflict', '<span class="xm u">U</span>', '<span class="xm xg-bang">!</span>', 3)

# usage-limits: one group, "Engines"
sub('usage-limits', 'The first group label, “Pooled”, sits 16 px below the tab divider and never touches it; later group labels keep the same space above them.',
    'The group label, “Engines”, sits 16 px below the tab divider and never touches it; a later group label would keep the same space above it.')
sub('usage-limits', '<div class="grp" style="padding:16px 0 4px">Pooled</div>', '<div class="grp" style="padding:16px 0 4px">Engines</div>')

# usage-providers-error: no earlier figure is kept
sub('usage-providers-error',
    'If an engine’s own call fails, its row says it couldn’t read the limit and keeps the last figure dimmed with its time; the other providers are unaffected.',
    'If an engine’s own call fails, its row says it couldn’t read the limit and offers Try again; no earlier figure is kept, so the row shows no bar and no time. The other providers are unaffected.')
sub('usage-providers-error', 'Couldn’t read the limit. Last read 13:41.', 'Couldn’t read the limit.')
sub('usage-providers-error', '<span class="pc-bar pc-dim" style="min-width:90px"><i style="width:62%"></i></span><span class="ghost sm">Try again</span>', '<span class="ghost sm">Try again</span>')

# usage-providers (+ narrow): the names are examples
sub('usage-providers', 'Antigravity, OpenCode Go, Cursor and Grok each get a row.',
    'Each provider the person has set up gets a row, named as in the registry; Antigravity, OpenCode Go, Cursor and Grok are shown here as examples.')
sub('usage-providers-narrow', 'and nothing is cut off or scrolls sideways.', 'and nothing is cut off or scrolls sideways. Provider names are examples; rows use the registry’s display names.')

# screen count in the page intro
cnt = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % cnt, s)

open(P, 'w', encoding='utf-8').write(s)
print('ok, sections:', cnt)

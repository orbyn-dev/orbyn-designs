"""Engineer Designs + Components: fixes for the shell QA slices A and B (qa-shell-a.md, qa-shell-b.md),
plus the Review and comments frames, the read-only worktree frame and the explorer default.
Idempotent: every edit is skipped when its result is already present. Run from the repo root."""
import re
import sys

P = 'artifacts/engineer-designs.html'
C = 'artifacts/components.html'
s = open(P).read()
c = open(C).read()
CHANGED = []


def span(doc, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), doc, re.S)
    assert m, sid
    return m


def edit(sid, old, new, doc='e', count=1):
    """Replace old by new inside frame sid; skip when new is already there."""
    global s, c
    d = s if doc == 'e' else c
    m = span(d, sid)
    t = m.group(0)
    if new and new in t and (old not in t or old in new):
        return
    if not new and old not in t:
        return
    assert old in t, (sid, old[:80])
    t2 = t.replace(old, new, count)
    d = d[:m.start()] + t2 + d[m.end():]
    if doc == 'e':
        s = d
    else:
        c = d
    if sid not in CHANGED:
        CHANGED.append(sid)


def sec_replace(sid, fn, doc='e'):
    """Apply fn(text)->text to the whole frame."""
    global s, c
    d = s if doc == 'e' else c
    m = span(d, sid)
    t = m.group(0)
    t2 = fn(t)
    if t2 == t:
        return
    d = d[:m.start()] + t2 + d[m.end():]
    if doc == 'e':
        s = d
    else:
        c = d
    if sid not in CHANGED:
        CHANGED.append(sid)


# ===================================================================== A: menus anchored to what opens them
edit('explorer-worktree-menu', 'style="left:140px;top:300px;width:210px"', 'style="left:2px;top:492px;width:210px"')
edit('explorer-file-menu', 'style="left:150px;top:385px;width:220px"', 'style="left:2px;top:448px;width:220px"')
edit('panel-launcher-menu', 'style="right:12px;top:94px;width:230px"', 'style="left:604px;top:38px;width:230px"')
edit('panel-launcher-crew', 'style="right:12px;top:94px;width:230px"', 'style="left:604px;top:38px;width:230px"')
edit('panel-launcher-crew', 'style="right:250px;top:206px;width:200px"', 'style="right:336px;top:236px;width:200px"')
edit('panel-tab-menu', 'style="right:14px;top:130px;width:200px"', 'style="right:14px;top:66px;width:200px"')


def no_duplicate(t):
    return re.sub(r'<div class="mi"[^>]*>(?:(?!</div>).)*Duplicate tab.*?</div>', '', t, count=1, flags=re.S) if 'Duplicate tab' in t else t


# written out at the end

edit('panel-tab-menu', '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-copy"/></svg>Duplicate tab<span class="k"></span></div>', '')

# explorer-empty: one state per frame
edit('explorer-empty', '<div class="x2r" style="--d:3"><span class="nm t3">No worktree yet</span><span class="ghost" style="height:22px;padding:0 8px;font-size:11.5px">Create</span></div>', '')
sec_replace('explorer-empty', lambda t: t.replace('A project with no worktree at all says “No worktree yet” with Create worktree, which opens the same dialog as Settings › Worktrees.', 'A project with no worktree at all is its own frame (Left bar: project with no worktree).'))

# explorer-crew: one selected row, one indent for crews and views
edit('explorer-crew', '<div class="nav on"><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>', '<div class="nav "><svg class="ic" aria-hidden="true"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>')
SPACER = '<svg class="ic sm" aria-hidden="true" style="visibility:hidden"><use href="#i-users"/></svg>'
edit('explorer-crew', '<div class="nav sub"><span class="nm">Login redirect fix</span>', '<div class="x2r" role="treeitem" style="--d:1">%s<span class="nm">Login redirect fix</span>' % SPACER)
edit('explorer-crew', '<div class="nav sub"><span class="nm">Calendar feed token</span>', '<div class="x2r" role="treeitem" style="--d:1">%s<span class="nm">Calendar feed token</span>' % SPACER)

# details-popover-narrow: no clipped status; the spinner stands for it
edit('details-popover-narrow', '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span>', '<span class="status"><i class="spin" aria-label="Working · 42s"></i></span>')

# panel-tabs-drag: draw the lifted tab
edit('panel-tabs-drag', '<span class="ptab x2-drag" role="tab"', '<span class="ptab x2-drag" style="position:relative;z-index:3;transform:translate(34px,7px);opacity:.88;background:var(--card);box-shadow:0 8px 18px rgba(0,0,0,.28);border-radius:8px" role="tab"')


# ===================================================================== A minors: copy
edit('panel-tabs-per-thread', 'Only Tools was open here.', 'Tools was the open tab here.')
EMPTY_STATE = '<div class="x2empty"><svg class="ic" aria-hidden="true"><use href="#i-panel"/></svg><h4>Nothing open</h4><span>Add a tab with +.</span></div>'
edit('panel-tabs-per-thread', '<div class="x2note">Never opened: the panel starts empty.</div>', EMPTY_STATE)
for fid in ('details-popover-empty', 'details-popover-tools-not-reported'):
    sec_replace(fid, lambda t: t.replace('Reported at the first run', 'Shown once this engine has run').replace('Before the first run of an engine that reports, the row says', 'Before an engine that reports has run, the row says'))
edit('details-popover-many-servers', 'localhost:5173 · :3000 · :8080 · +4 more', 'localhost:5173 · :3000 · +5 more')
edit('explorer-many', 'A folder with more than 200 children shows its first 200 and a row “Show 312 more”.', 'A folder with more than 200 children shows its first 200 and a row “Show 312 more”; the frame folds that folder to five rows to fit.')
edit('explorer-many', '<div class="x2r" style="--d:5"><span class="nm t3">Show 312 more</span></div>', '<div class="x2r" style="--d:5"><span class="nm t3">Show 307 more</span></div>')
# explorer-error: stacked error row
edit('explorer-error', '<div class="x2banner err" style="margin:4px 8px 4px 40px;padding:6px 8px;font-size:12px"><span>Couldn’t read this folder.</span><span class="sp"></span><span class="ghost" style="height:22px;padding:0 8px;font-size:11.5px">Try again</span></div>',
     '<div class="x2banner err" style="margin:4px 8px 4px 40px;padding:6px 8px;font-size:12px;flex-direction:column;align-items:flex-start;gap:4px"><span>Couldn’t read this folder.</span><span class="ghost" style="height:22px;padding:0 8px;font-size:11.5px">Try again</span></div>')
# explorer-filter: a real field with a clear control and a count
edit('explorer-filter', '<div class="x2r" style="--d:3"><span class="nm" style="color:var(--t1)">redir<span style="display:inline-block;width:1px;height:13px;background:var(--t1);vertical-align:-2px"></span></span><span class="t3" style="font-size:11px">3</span></div>',
     '<div style="margin:4px 8px 6px 32px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:8px;padding:0 8px;height:28px;background:var(--card)"><span style="color:var(--t1);font-size:12.5px">redir<span style="display:inline-block;width:1px;height:13px;background:var(--t1);vertical-align:-2px"></span></span><span style="flex:1"></span><span class="t3" style="font-size:11px">3 matches</span><svg class="ic xs" aria-hidden="true" style="color:var(--t3)"><use href="#i-x"/></svg></div>')


# ===================================================================== B systematic: one Changes header layout (pair on its own row)
PAIR = re.compile(r'(<div class="ch2"><div class="chrow">.*?)(<span class="pair".*?</svg></span>)(.*?</div>)(</div>)', re.S)


def pair_row(t):
    def f(m):
        if m.group(0).count('class="chrow"') != 1:
            return m.group(0)
        return m.group(1) + m.group(3) + '<div class="chrow">' + m.group(2) + '</div>' + m.group(4)
    return PAIR.sub(f, t, count=1)


for fid in ('changes-loading', 'changes-empty', 'changes-huge', 'changes-binary', 'changes-rename', 'changes-staged', 'changes-find'):
    sec_replace(fid, pair_row)
# the error state keeps no stale numbers and no compare pair
NUM_COUNTS = '<span class="num x2n">+4 <span class="r">−3</span></span>'


def error_header(t):
    t = t.replace(NUM_COUNTS, '')
    return re.sub(r'<span class="pair".*?</svg></span>', '', t, count=1, flags=re.S)


sec_replace('changes-error', error_header)
# loading: placeholders instead of numbers
edit('changes-loading', NUM_COUNTS, '<span class="num x2n"><i style="display:inline-block;width:46px;height:10px;border-radius:5px;background:var(--sel)"></i></span>')
# red only for failed or removed lines
edit('changes-empty', '<span class="num x2n">+0 <span class="r">−0</span></span>', '<span class="num x2n">+0 −0</span>')
edit('changes-binary', '<span class="num">214 KB <span class="r">→ 236 KB</span></span>', '<span class="num">214 KB → 236 KB</span>')
edit('changes-rename', '<span class="nm">auth/next.ts <span class="t3">from auth/redirect.ts · 94% similar</span></span>', '<span class="nm">auth/next.ts</span>')
# view options: check marks for state, one hover row
VIEW_CHECK = '<svg class="ic xs" aria-hidden="true" style="width:14px"><use href="#i-check"/></svg>'


def view_menu(t):
    t = t.replace('<div class="mi on" role="menuitem" tabindex="0"><span style="width:14px"></span>Unified', '<div class="mi" role="menuitem" tabindex="0">%sUnified' % VIEW_CHECK)
    t = t.replace('<div class="mi on" role="menuitem" tabindex="0"><span style="width:14px"></span>Wrap long lines', '<div class="mi" role="menuitem" tabindex="0">%sWrap long lines' % VIEW_CHECK)
    t = t.replace('<div class="mi" role="menuitem" tabindex="0"><span style="width:14px"></span>Ignore whitespace', '<div class="mi on" role="menuitem" tabindex="0"><span style="width:14px"></span>Ignore whitespace')
    return t


sec_replace('changes-view-menu', view_menu)
# scope and compare menus open under their buttons
edit('changes-scope-menu', 'style="right:20px;top:112px;width:290px"', 'style="left:566px;top:100px;width:290px"')
edit('changes-compare-menu', 'style="right:20px;top:112px;width:260px"', 'style="left:566px;top:128px;width:260px"')


def find_state(t):
    if 'class="flf"' not in t:
        return t
    t = re.sub(r'<div class="flf">.*?</div>', '', t, count=1, flags=re.S)
    b = re.search(r'<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px">.*?</div>(?=<div class="fl2">)', t, re.S)
    banner = b.group(0)
    t = t.replace(banner, '')
    banner = banner.replace('>redirect<', '>next<').replace('>2 of 5<', '>2 of 4<').replace('margin:8px 12px 0', 'margin:6px 12px 6px')
    t = t.replace('<div class="d2">', banner + '<div class="d2">', 1)
    hl = '<span style="background:var(--sel);box-shadow:0 0 0 1px var(--t3);border-radius:2px">next</span>'
    d = t.find('<div class="d2">')
    body = t[d:]
    body = re.sub(r'(<code>[^<]*?)\bnext\b', lambda m: m.group(1) + hl, body)
    body = re.sub(r'(<code>.*?)(?<!>)\bnext\b(?!<)', lambda m: m.group(1) + hl, body) if False else body
    return t[:d] + body


sec_replace('changes-find', find_state)


# ===================================================================== B: banners, comments, tools, logos
def gedit(old, new):
    global s
    if new in s and old not in s:
        return
    assert old in s, old[:60]
    s = s.replace(old, new, 1)


gedit('.x2banner.err{background:var(--red-bg);color:var(--red)}', '.x2banner.err{background:var(--red-bg);color:var(--t1);box-shadow:inset 3px 0 0 var(--red)}')
DIM_LIST = ('<div style="margin:12px 12px 0;opacity:.55"><div class="t3" style="font-size:11.5px;margin-bottom:6px">Last read 14:02</div>'
            + ''.join('<div style="display:flex;gap:10px;padding:7px 0;border-top:1px solid var(--line);font-size:12.5px"><span>%s</span><span class="t3" style="margin-left:auto">%s</span></div>' % r for r in (('Orbyn tools', '6 ready'), ('MCP servers', '2 ready'), ('Plugins', '1 ready')))
            + '</div>')
edit('tools-error', '<div class="x2note">The list below is from 14:02 and may be out of date.</div>', DIM_LIST)
edit('comment-thread', '</div></div><div class="l add"><i>15</i><b>+</b><code>  const next = req.query.next</code></div><div class="cmt2"><span><b>You</b> · Also allow relative paths like <span class="code">./settings</span>. <span class="t3">Sent to the agent</span></span><span><b>Agent</b> · Done: <span class="code">inside()</span> now accepts <span class="code">./</span> paths.</span><div class="row"><span class="ghost" style="height:24px">Reply</span><span class="ghost" style="height:24px">Resolve</span></div></div>', '</div></div><div class="l add"><i>15</i><b>+</b><code>  const next = req.query.next</code></div>')
for fid in ('comment-select', 'comment-crew-menu'):
    sec_replace(fid, lambda t: t.replace('Sent to the agent with the lines', 'Sent to the agent'))
edit('comment-crew-menu', 'style="right:30px;top:420px;width:260px"', 'style="right:30px;top:522px;width:260px"')
edit('logo-about', '<span style="font-size:12px;color:var(--t3);margin-top:8px">Agents that work in your projects</span><span style="font-size:12px;color:var(--t3)">while you stay in control.</span><span style="font-size:12px;color:var(--t3);margin-top:12px">© 2026 Anh Dang</span>', '<span style="font-size:12px;color:var(--t3);margin-top:10px">© 2026 Anh Dang</span>')
sec_replace('logo-small-sizes', lambda t: t.replace('<span>Fix login redirect</span>', '<span>Update available</span>'))
edit('logo-settings-about', '<div class="srow"><div class="lab2"><b>Open-source licences</b></div><span class="ghost">View</span></div>', '<div class="srow"><div class="lab2"><b>Open-source licences</b></div><span class="ghost">View</span></div><div class="srow"><div class="lab2"><b>orbyn.dev</b><small>Website, documentation and release notes</small></div><span class="ghost">Open</span></div>')


# ===================================================================== small fixes carried over from the audit
sec_replace('shell-thread-row-actions', lambda t: t.replace('<span class="n"><span class="dot amber"></span></span><span class="ra">', '<span class="n" style="visibility:hidden"><span class="dot amber"></span></span><span class="ra">'))
sec_replace('shell-thread-row-actions', lambda t: re.sub(r'(aria-label="Settle" title="Settle"><svg class="ic sm" aria-hidden="true"><use href=")#i-[a-z]+', r'\1#i-check', t))
sec_replace('thread-tools', lambda t: t.replace('<h2>Details popover, Tools row and the Tools tab (Claude Code)</h2>', '<h2>Tools tab (Claude Code)</h2>'))
edit('explorer-other-project', '<span class="nm">orbyn-planner</span>', '<span class="nm">orbyn-planner</span><span class="n t3" style="font-size:11px">Read-only</span>')
sec_replace('explorer-default', lambda t: t.replace('the other frames show the bar with Worktrees and Files folded, which is how it opens until a person unfolds them.', 'it opens with the current project and the worktree this thread runs in unfolded; other worktrees and other projects start folded, and what a person unfolds is remembered for them (the other frames fold Worktrees and Files to save room).'))
sec_replace('changes-staged', lambda t: t if 'There are no stage buttons' in t else t.replace('Stage and unstage are not done here:', 'There are no stage buttons. The split appears only when something is staged. Stage and unstage are not done here:'))

# ===================================================================== read-only worktree (decision of record)
LOCK_BANNER = ('<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'
               '<span>Read-only · not this thread’s worktree</span><span class="sp"></span><span class="ghost" style="height:24px;padding:0 8px;font-size:11.5px">Start a thread here</span></div>')


def add_banner(t):
    if LOCK_BANNER in t:
        return t
    i = t.find('<div class="pbody x2-pbody">')
    return t[:i] + LOCK_BANNER + t[i:]


sec_replace('explorer-other-project', add_banner)


def balanced_div(t, start):
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0:
            return t[start:start + m.end()]
    raise ValueError


def new_after(after_id, new_id, build, link_label, doc='e'):
    """Insert a new frame after after_id (and its nav link). Skips when it exists."""
    global s
    if 'id="%s"' % new_id in s:
        return
    html = build()
    m = span(s, after_id)
    s = s[:m.end()] + html + s[m.end():]
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after_id), s)
    assert link, after_id
    s = s[:link.end()] + '<a href="#%s">%s</a>' % (new_id, link_label) + s[link.end():]
    CHANGED.append(new_id + ' (new)')


def clone_readonly():
    t = span(s, 'explorer-other-project').group(0)
    t = t.replace('id="explorer-other-project"', 'id="explorer-readonly-worktree"')
    t = re.sub(r'<h2>.*?</h2>', '<h2>Left bar: another worktree is read-only</h2>', t, count=1)
    t = re.sub(r'<p>.*?</p>', '<p>A worktree the open thread does not run in can be browsed and its files opened, but never edited: its file tab carries the banner “Read-only · not this thread’s worktree” with Start a thread here, which opens a new thread in that worktree. The same holds for another project, as here. Nothing in the tree changes except a small Read-only label on the row.</p>', t, count=1)
    return t


new_after('explorer-other-project', 'explorer-readonly-worktree', clone_readonly, 'Left bar: another worktree is read-only')

# ===================================================================== Review and comments tab (decision of record)
IC = lambda n, cls='sm': '<svg class="ic %s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)
FILTER = ('<div style="margin:10px 12px 4px;display:flex;align-items:center;gap:6px;border:1px solid var(--line);border-radius:8px;padding:0 8px;height:28px;background:var(--card)">'
          + IC('search') + '<span class="t3" style="font-size:12.5px">Filter by file</span></div>')


def head(title, count, action='', chev='down'):
    return ('<div style="display:flex;align-items:center;gap:8px;margin:12px 12px 4px;font-size:11.5px;font-weight:600;color:var(--t2)">%s<span>%s · %d</span><span style="flex:1"></span>%s</div>' % (IC(chev, 'xs'), title, count, action))


def item(loc, text, meta='', chips='', state=''):
    return ('<div style="margin:2px 8px;padding:8px 10px;border-radius:8px;%s"><div style="display:flex;align-items:center;gap:8px;font-size:11.5px"><span class="mono" style="color:var(--t2)">%s</span>%s<span style="flex:1"></span><span class="t3">%s</span></div>'
            '<div style="font-size:12.5px;margin-top:3px;line-height:1.4">%s</div></div>') % (state, loc, chips, meta, text)


def chip(label):
    return '<span style="font-size:10.5px;padding:1px 6px;border-radius:6px;background:var(--sel);color:var(--t2)">%s</span>' % label


SEND = '<span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send all to engine</span>'
DRAFTS = head('Drafts', 2, SEND) + item('auth/redirect.ts:15', 'Does inside() reject //evil.com?', 'Draft', chip('Not sent')) + item('auth/redirect.test.ts:8', 'Add a case for ./settings.', 'Draft', chip('Not sent'))
OPEN = head('Open', 2) + item('auth/redirect.ts:16', 'Also allow relative paths like ./settings.', 'Sent 14:02', chip('Waiting for the agent')) + item('auth/session.ts:41', 'This still reads the old cookie name.', 'Sent 13:40')
CREWLINK = item('auth/redirect.ts:22', 'Token is compared with ==.<div style="margin-top:5px;display:flex;gap:6px">' + chip('Brief for worker · Flow') + chip('Owned by Flow') + '</div>', 'Sent 13:12')
RESOLVED = head('Resolved', 4, '', 'right')
PRC = (head('Pull request #142', 2) + item('auth/redirect.ts:15', 'Should this return to the page they were on?', '@maya · 13:05', chip('GitHub'))
       + item('README.md:3', 'Typo: “redirct”.', '@priya · 12:48', chip('GitHub')))


def rpanel(width, cap, body, height=600):
    def tab(label, icon, on):
        return '<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>' % (' on' if on else '', 'true' if on else 'false', label, label, IC(icon))
    strip = ('<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">' + tab('Changes', 'diff', False) + tab('Review and comments', 'chat', True)
             + '<span class="padd" role="button" aria-haspopup="menu" aria-label="Open a tab" title="Open a tab">' + IC('plus') + '</span>'
             '<span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="Maximise panel">' + IC('max') + '</span><span class="icb" role="button" aria-label="Close side panel">' + IC('x') + '</span></span></div>')
    hd = '<div class="phd2"><b>Review and comments</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">' + IC('more') + '</span></span></div>'
    return '<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx;height:%dpx">%s%s<div class="tbody" style="padding-bottom:12px;overflow:auto">%s</div></div></div>' % (cap, width, height, strip, hd, body)


def frame(fid, title, desc, panels):
    return '<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app tstage">%s</div></div></section>' % (fid, title, desc, panels)


EMPTYBODY = '<div class="x2empty" style="margin-top:36px">' + IC('chat', '') + '<h4>No comments yet</h4><span>Hover a line number in Changes and press + to comment.</span></div>'
D_ALL = 'Every line comment on this thread’s changes, grouped as Drafts (not sent yet, with Send all to engine), Open and Resolved (folded). Each item jumps to its file and line in Changes. A filter narrows the list by file.'

new_after('comment-crew-menu', 'review-comments-empty', lambda: frame('review-comments-empty', 'Review and comments: empty', 'A thread with no line comments. One line says how to start; nothing else is drawn.', rpanel(380, '380 px', EMPTYBODY, 300)), 'Review and comments: empty')
new_after('review-comments-empty', 'review-comments-drafts', lambda: frame('review-comments-drafts', 'Review and comments: drafts', D_ALL + ' Here two drafts wait: nothing reaches the agent until Send all to engine.', rpanel(380, '380 px · drafts', FILTER + DRAFTS, 330)), 'Review and comments: drafts')
new_after('review-comments-drafts', 'review-comments-mixed', lambda: frame('review-comments-mixed', 'Review and comments: mixed', D_ALL + ' A comment turned into a Crew brief or finding shows that link but stays owned by Flow.', rpanel(380, '380 px · mixed', FILTER + DRAFTS + OPEN + CREWLINK + RESOLVED, 700)), 'Review and comments: mixed')
new_after('review-comments-mixed', 'review-comments-pr', lambda: frame('review-comments-pr', 'Review and comments: pull request comments', 'When the thread has a linked pull request, its review comments from the forge appear in their own group, marked with their source (GitHub here) and author. They are read here and answered on the forge.', rpanel(380, '380 px · linked PR', FILTER + OPEN + PRC + RESOLVED, 560)), 'Review and comments: pull request')
new_after('review-comments-pr', 'review-comments-narrow', lambda: frame('review-comments-narrow', 'Review and comments: narrow panel', 'At the 320 px minimum the actions wrap under the text, the file path shortens from the left with an ellipsis, and Send all to engine moves to its own row.', rpanel(320, '320 px', FILTER + head('Drafts', 2) + '<div style="margin:2px 12px 6px">' + SEND + '</div>' + item('…/redirect.ts:15', 'Does inside() reject //evil.com?', 'Draft') + OPEN, 560)), 'Review and comments: narrow panel')


# ===================================================================== panels, header menu, picker
CREW_ITEM_OLD = "CREWLINK = item('auth/redirect.ts:22', 'Token is compared with ==.', 'Sent 13:12', chip('Brief for worker · Flow') + chip('Owned by Flow'))"
BROWSER_BODY = ('<div class="tbody"><div class="t2" style="margin:10px 12px;display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:8px;height:28px;padding:0 10px;font-size:12px">localhost:5173/login</div>'
                '<div style="margin:0 12px;height:96px;border-radius:8px;background:var(--raise)"></div></div>')
edit('panel-tabs-overflow', '<div class="tbody"><div class="file on"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">auth/redirect.ts</span></div><div class="file"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">auth/redirect.test.ts</span></div><div class="file"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span class="nm">README.md</span></div></div><div class="menu"', BROWSER_BODY + '<div class="menu"') if False else None


def overflow_body(t):
    if 'localhost:5173/login' in t:
        return t
    i = t.find('<div class="phd2"><b>Browser 2</b>')
    j = t.find('<div class="tbody">', i)
    k = t.find('<div class="menu"', j)
    return t[:j] + BROWSER_BODY + t[k:]


sec_replace('panel-tabs-overflow', overflow_body)


def narrow_review(t):
    i = t.find('<div class="phd2"><b>Review</b>')
    if i < 0 or 'Does inside() reject' in t[i:i + 3000]:
        return t
    j = t.find('<div class="tbody">', i)
    k = t.find('</div></div></div>', j)
    # the tbody holds three .file rows: replace them with two comment rows
    body = ('<div class="tbody">' + item('auth/redirect.ts:15', 'Does inside() reject //evil.com?', 'Draft') + item('auth/session.ts:41', 'This still reads the old cookie name.', 'Open'))
    end = t.find('</div></div>', j)
    # tbody closes after the third file row: find its end by counting
    d = 0
    for m in re.finditer(r'<div\b|</div>', t[j:]):
        d += 1 if m.group(0) == '<div' else -1
        if d == 0:
            end = j + m.end()
            break
    return t[:j] + body + '</div>' + t[end:]


sec_replace('panel-tabs-narrow', narrow_review)
sec_replace('thread-header-menu', lambda t: re.sub(r'Done · 1m(?! 16s)', 'Done · 1m 16s', t))
edit('model-picker', 'style="width:380px;left:152px;bottom:100px"', 'style="width:380px;left:96px;bottom:100px"')
sec_replace('model-picker-narrow', lambda t: t.replace('the last chip is cut by the fade rather than wrapping', 'the last chip is cut at the edge rather than wrapping'))

edit('changes-binary', '<span class="num x2n">+0 <span class="r">−0</span></span>', '<span class="num x2n">+0 −0</span>')

# ---- END ----
open(P, 'w').write(s)
open(C, 'w').write(c)
print('changed frames:', len(CHANGED))
for x in CHANGED:
    print(' ', x)

"""Engineer Designs: workspace shell redesign (ships with Crew).
REVERSES earlier decisions: Details is no longer a card above the strip, and Files is no longer a side-panel tab.
1 left bar: explorer (project -> worktrees -> files) plus Crew entries; files leave the side panel.
2 Details: one popover from the thread header; the docked card and the Details tab are removed everywhere.
3 side panel: starts with no tabs, + launcher, browser-style tabs remembered per thread; Diff becomes Changes.
4 Changes: one header (scope + compare pair), file list, gutter line numbers, no raw git header, one view menu.
5 line comments: gutter +, no number pills; Crew comments can brief a worker or file a finding.
6 Tools: one honest state per engine.
Idempotent: does nothing once explorer-default exists. Run from the repo root."""
import re
import sys

sys.path.insert(0, 'kit')
from shell2_lib import *            # noqa: E402,F403
from shell2_css import CSS          # noqa: E402
from shell2_frames import build, body_changes, body_file, FILES2  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="explorer-default"' in s:
    sys.exit(0)

SEC = re.compile(r'<section id="([^"]+)">.*?</section>', re.S)


def section(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    return m


tpl = Tpl(section('panel-diff').group(0))

# ---------------------------------------------------------------- remove frames replaced by new ones
REMOVE = ['panel-diff', 'panel-files', 'x-diff-empty', 'x-diff-loading', 'x-diff-error', 'x-diff-binary', 'x-diff-huge', 'x-diff-conflict',
          'x-diff-staged', 'x-diff-comment', 'x-diff-search', 'x-diff-menu', 'x-diff-split', 'x-files-empty', 'x-files-loading',
          'x-files-error', 'x-files-search', 'x-files-menu', 'x-files-large', 'x-panel-plus-menu', 'x-panel-plus-menu-empty', 'thread-details-popover', 'thread-details-collapsed']
for sid in REMOVE:
    m = section(sid)
    assert m, sid
    s = s[:m.start()] + s[m.end():]
    s = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(sid), '', s)

# ---------------------------------------------------------------- file tabs: Files tab -> a file tab
FILE_LABEL = {'x-files-edit': 'redirect.ts', 'x-files-readonly': 'pnpm-lock.yaml', 'conn-service-down-files': 'redirect.ts'}
FILES_TAB = re.compile(r'<span class="ptab( on)?" role="tab" tabindex="0" aria-selected="(true|false)" aria-label="Files" title="Files"><svg class="ic sm" aria-hidden="true"><use href="#i-files"/></svg></span>')
for sid, lab in FILE_LABEL.items():
    m = section(sid)
    t = m.group(0)
    t = FILES_TAB.sub(lambda k: '<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg></span>' % (k.group(1) or '', k.group(2), lab, lab), t)
    t = t.replace('<div class="phd2"><b>Files</b>', '<div class="phd2"><b>%s</b>' % lab)
    # the file tree leaves the panel (it is the left bar now): keep only the file preview
    ti = t.find('<div class="tree"')
    if ti >= 0:
        tree = balanced(t, ti)
        t = t.replace(tree, '', 1)
        t = t.replace('grid-template-rows:auto minmax(0,1fr)', 'grid-template-rows:minmax(0,1fr)').replace('border-top:1px solid var(--line);display:flex;flex-direction:column;min-height:0', 'display:flex;flex-direction:column;min-height:0', 1)
    t = t.replace('<h2>Files: unsaved edit</h2>', '<h2>File tab: unsaved edit</h2>').replace('<h2>Files: read-only file</h2>', '<h2>File tab: read-only file</h2>').replace('<h2>Service unreachable: Files</h2>', '<h2>Service unreachable: file tab</h2>')
    s = s[:m.start()] + t + s[m.end():]

# ---------------------------------------------------------------- Details card: remove from the panel
def strip_dwrap(t):
    i = t.find('<div class="dwrap">')
    if i < 0:
        return t, None
    block = balanced(t, i)
    card_i = re.search(r'<div class="dcard[^"]*"', block).start()
    card = balanced(block, card_i)
    # a popover has no collapse chevron on its title
    card = re.sub(r'<div class="dh"[^>]*>Details<svg.*?</svg></div>', '<div class="dh">Details</div>', card, count=1, flags=re.S)
    card = card.replace('class="dcard collapsed"', 'class="dcard"')
    return t[:i] + t[i + len(block):], card


SENT_DROP = re.compile(r'dock|sits at the top|above its tabs|above the strip|top of the side panel|details rail|Placement|card sits|Details button in the thread header, beside', re.I)
done_popover, done_removed = [], []
for m in list(SEC.finditer(s))[::-1]:
    sid = m.group(1)
    t = m.group(0)
    if 'class="dwrap"' not in t:
        continue
    t2, card = strip_dwrap(t)
    assert card, sid
    if sid.startswith('thread-details') and '</main>' in t2:
        pop = popover(card)
        t2 = t2.replace('</main>', pop + '</main>', 1)
        # pressed Details button
        if 'class="dbtn on"' not in t2:
            t2 = t2.replace('class="dbtn"', 'class="dbtn on"', 1).replace('aria-pressed="false" aria-label="Details"', 'aria-pressed="true" aria-label="Details"', 1)
        pm = re.search(r'<p>(.*?)</p>', t2, re.S)
        sents = [x for x in re.split(r'(?<=[.])\s+', pm.group(1)) if not SENT_DROP.search(x)]
        lead = 'Shell redesign: Details is the popover from the thread header’s Details button, shown here open; it no longer sits in the side panel and Details is not a tab. '
        t2 = t2.replace(pm.group(0), '<p>' + lead + ' '.join(sents) + '</p>', 1)
        done_popover.append(sid)
    else:
        # thread-tools*, layouts and others: the card is gone from the panel; Details button is plain
        t2 = t2.replace('class="dbtn on"', 'class="dbtn"').replace('aria-pressed="true" aria-label="Details"', 'aria-pressed="false" aria-label="Details"')
        pm = re.search(r'<p>(.*?)</p>', t2, re.S)
        sents = [x for x in re.split(r'(?<=[.])\s+', pm.group(1)) if not SENT_DROP.search(x)]
        t2 = t2.replace(pm.group(0), '<p>' + ' '.join(sents) + '</p>', 1)
        done_removed.append(sid)
    s = s[:m.start()] + t2 + s[m.end():]
print('popover:', len(done_popover), 'removed from panel:', done_removed)

# ---------------------------------------------------------------- strips: Files tab removed, Diff -> Changes
s, nfiles = FILES_TAB.subn('', s)
s = s.replace('aria-label="Diff" title="Diff"', 'aria-label="Changes" title="Changes"')
s = s.replace('<div class="phd2"><b>Diff</b>', '<div class="phd2"><b>Changes</b>')
s = s.replace('aria-label="Show Diff panel"', 'aria-label="Show Changes panel"')
s = s.replace('Open in Diff', 'Open in Changes')
print('Files tabs removed:', nfiles)

# ---------------------------------------------------------------- Crew entry in every sidebar
CREW = '<div class="nav"><svg class="ic"><use href="#i-users"/></svg>Crew<span class="n">Preview</span></div>'
ANCH = '<use href="#i-clock"/></svg>Scheduled tasks</div>'
nn = s.count(ANCH)
s = s.replace(ANCH, ANCH + CREW)
print('Crew nav added:', nn)

# ---------------------------------------------------------------- targeted prose
def edit_p(sid, fn):
    m = section(sid)
    assert m, sid
    t = m.group(0)
    pm = re.search(r'<p>(.*?)</p>', t, re.S)
    new = fn(pm.group(1))
    t = t.replace(pm.group(0), '<p>' + new + '</p>', 1)
    global s
    s = s[:m.start()] + t + s[m.end():]


edit_p('shell-console', lambda p: re.sub(r'reopened from \+: Diff, Files, Browser, Activity, Side chat and Tools\. Details is the card above the strip, not a tab\.',
                                         'opened from +: Changes, Browser, Activity, Side chat, Review, Tools and Crew views. The panel starts with no tabs. Details is not in the panel: it is the popover from the thread header’s Details button. Files are not in the panel either: they are in the left bar’s explorer (see Left bar: projects, worktrees and files), and a file opens as a tab. The other frames draw the left bar with Worktrees and Files folded, which is how it opens.', p))
edit_p('tc-read', lambda p: p.replace('in Files.', 'in its file tab.'))
edit_p('tc-edit', lambda p: p.replace('the Diff tab', 'the Changes tab'))
edit_p('tc-list', lambda p: p.replace('the Files tab', 'the left bar’s file tree'))
edit_p('thread-details-focus', lambda p: p.replace('Changes opens the Diff tab', 'Changes opens the Changes tab'))
edit_p('layout-phone', lambda p: p.replace('Diff, Files, Browser, Activity and Side chat', 'Changes, Browser, Activity, Review and Tools'))
edit_p('conn-service-down-files', lambda p: p.replace('The Files tab uses the same title as Diff, with its own line: files open again', 'A file tab uses the same banner as Changes, with its own line: files open again'))

# ---------------------------------------------------------------- wording: the card is now the Details popover
def reword(m):
    t = m.group(0)
    for a, b in (('Thread details card', 'Details popover'), ('thread details card', 'Details popover'), ('details card', 'Details popover'), ('Details card', 'Details popover')):
        t = t.replace(a, b)
    return t


def reword_sections():
    global s
    def fix(m):
        t = m.group(0)
        t = re.sub(r'<h2>.*?</h2>', reword, t, count=1, flags=re.S)
        t = re.sub(r'<p>.*?</p>', reword, t, count=1, flags=re.S)
        return t
    s = SEC.sub(fix, s)


reword_sections()
edit_p('thread-header-menu', lambda p: p.replace('The Details popover holds only its nine rows;', 'The Details popover, from its own button beside this menu, holds the thread’s facts;'))
edit_p('x-panel-offline', lambda p: p.replace('Diff, Files and Activity keep working', 'Changes, file tabs and Activity keep working'))
edit_p('x-phone-panel', lambda p: p.replace('Diff reads one file at a time', 'Changes reads one file at a time. Files are in the left bar’s sheet, and a file opens as a tab here'))
for sid in ('layout-phone', 'x-phone-panel'):
    m = section(sid)
    t = m.group(0)
    t = t.replace('<span class="pill on">Diff</span><span class="pill">Files</span>', '<span class="pill on">Changes</span><span class="pill">redirect.ts</span>')
    t = t.replace('<span class="pill">Diff</span><span class="pill on">Files</span>', '<span class="pill">Changes</span><span class="pill on">redirect.ts</span>')
    s = s[:m.start()] + t + s[m.end():]
m = section('x-phone-panel'); t = m.group(0).replace('Phone: Diff and checks', 'Phone: Changes and checks'); s = s[:m.start()] + t + s[m.end():]

# ---------------------------------------------------------------- the three panel-tabs frames, redrawn for the new tab set
def mini(width, strip_html, name, extra='', cap=''):
    body = ('<div class="tbody"><div class="file on">%s<span class="nm">auth/redirect.ts</span></div><div class="file">%s<span class="nm">auth/redirect.test.ts</span></div>'
            '<div class="file">%s<span class="nm">README.md</span></div></div>' % (svg('i-diff'), svg('i-diff'), svg('i-doc')))
    return '<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx">%s%s%s%s</div></div>' % (cap, width, strip_html, phd(name), body, extra)


DEFAULT = [('Changes', 'i-diff'), ('Browser', 'i-globe'), ('Activity', 'i-activity'), ('Review', 'i-chat'), ('Tools', 'i-plug'), ('Flow', 'i-flow')]
narrow = ('<section id="panel-tabs-narrow"><h2>Side panel tabs: icon slots at every width</h2>'
          '<p>Every tab is an icon in a fixed 32 px slot, at every width. Activating a tab never moves the icons: the active one gets a filled slot and an underline, and its name is on the line under the strip, with a ⋯ menu for Close tab. '
          'Hover or keyboard focus on a slot shows its name (the tooltip below). The panel starts with no tabs and the + opens what the person picks: Changes, Browser, Activity, Side chat, Review and comments, Tools and the Crew views; a file opened from the left bar is a tab too. '
          'Details and Files are not tabs any more. The panel is never narrower than 320 px (the app’s minimum). At 380 px and at 320 px the six tabs drawn here and + fit, so there is no ⋯ in either example. '
          'The ⋯ only appears when a thread has more open tabs than fit (for example several files or Browser tabs): see the next frame. Offline: a tab slot never shows a dot or badge; the panel body shows the offline banner.</p>'
          '<div class="stage"><div class="app tstage">'
          + mini(380, strip(DEFAULT, 'Changes'), 'Changes', cap='380 px · six tabs fit')
          + mini(320, strip(DEFAULT, 'Review'), 'Review', '<span class="ttip" style="left:112px;top:44px">Review and comments</span>', cap='320 px (the minimum) · six tabs fit · hover shows the name')
          + '</div></div></section>')
OPEN = [('Changes', 'i-diff'), ('README.md', 'i-doc'), ('redirect.ts', 'i-doc'), ('Browser', 'i-globe'), ('Browser 2', 'i-globe'), ('Activity', 'i-activity'), ('Review', 'i-chat'), ('Tools', 'i-plug'), ('Flow', 'i-flow')]
hidden = menu([(ic, lab, '', '') for lab, ic in OPEN[5:]], 'right:16px;top:70px;width:180px', 'More tabs')
overflow = ('<section id="panel-tabs-overflow"><h2>Side panel tabs: the ⋯ menu</h2>'
            '<p class="ptabs-capacity-rule">Overflow only happens when a thread has more open tabs than fit. Slots = floor((panel width − 2 px border − 16 px padding − 58 px end buttons) ÷ 34 px), where 34 px is a 32 px slot plus its 2 px gap: 7 slots at 320 px and 8 at 380 px. '
            'Tabs shown = slots − 1 for the + slot, or slots − 2 when the ⋯ slot is also needed. The ⋯ appears only when the open tabs exceed that capacity, and then it lists the tabs that do not fit, by name with their icon, in their original order. '
            'The active tab is always visible: choosing a hidden tab puts it in the last visible slot and moves that slot’s tab into the menu, the one time a slot changes. '
            'Here a thread has nine open tabs (Changes, two files, two Browser tabs, Activity, Review, Tools and Flow) at 320 px: the strip shows the first five, Browser 2 is active and named on the line under the strip, and the other four are in the menu. Esc closes the menu and returns focus to ⋯.</p>'
            '<div class="stage"><div class="app tstage">'
            + mini(320, strip(OPEN[:5], 'Browser 2', more=True), 'Browser 2', hidden, cap='320 px · nine open tabs · five shown, four in ⋯')
            + '</div></div></section>')
single = ('<section id="panel-tabs-single"><h2>Side panel tabs: one tab</h2>'
          '<p>With one tab open the ⋯ menu on the name line has only Maximise panel: Close tab is hidden, because closing the last tab is closing the panel, and the × at the end of the strip does that. Closing the panel does not forget the tab; reopening the panel brings it back. '
          'Close all tabs (from a menu with more than one tab) returns the panel to its empty state instead.</p><div class="stage"><div class="app tstage">'
          + mini(380, strip([('Changes', 'i-diff')], 'Changes'), 'Changes', cap='380 px · one tab').replace(phd('Changes'), phd('Changes').replace(svg('i-more'), svg('i-max')))
          + '</div></div></section>')
for sid, new in (('panel-tabs-narrow', narrow), ('panel-tabs-overflow', overflow), ('panel-tabs-single', single)):
    m = section(sid)
    s = s[:m.start()] + new + s[m.end():]

# ---------------------------------------------------------------- new frames
frames = build(tpl)
extra = {}
# Staged / unstaged and find: two Changes states that replace the old Diff frames
sb = left_bar(project_tree('', False, True))
stg = ('<div class="fl2"><div class="flf">%s<span class="t3">Filter files</span></div><div class="mh2" style="padding:4px 8px;font-size:11px;color:var(--t3)">Staged · 1</div>'
       '<div class="fli on"><span class="xm m">M</span><span class="nm">auth/redirect.ts</span><span class="num">+2 −1</span></div>'
       '<div class="mh2" style="padding:8px 8px 4px;font-size:11px;color:var(--t3)">Unstaged · 1</div><div class="fli"><span class="xm m">M</span><span class="nm">auth/redirect.test.ts</span><span class="num">+2 −2</span></div></div>' % svg('i-search'))
pstg = panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe'), ('Tools', 'i-plug')], 'Changes'), ch_header() + stg + fhead('auth/redirect.ts', 'M', '+2', '−1') + diff_block(), phd('Changes'))
frames.append(('changes-staged', 'Changes: staged and unstaged', frame(
    tpl, 'changes-staged', 'Changes: staged and unstaged',
    'In the Working tree scope the file list is grouped into Staged and Unstaged, each with its count. Stage and unstage are not done here: Orbyn shows the state and the git tools in the thread do the staging. Other scopes show one list.', sb, pstg)))
find = ('<div class="x2banner" style="margin:8px 12px 0;padding:6px 10px">%s<span style="color:var(--t1)">redirect</span><span class="sp"></span><span class="t3">2 of 5</span>%s%s</div>'
        % (svg('i-search'), svg('i-up'), svg('i-down')))
pfind = panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe'), ('Tools', 'i-plug')], 'Changes'), ch_header() + find + file_list(FILES2, 0) + fhead('auth/redirect.ts', 'M', '+2', '−1') + diff_block(), phd('Changes'))
frames.append(('changes-find', 'Changes: find', frame(
    tpl, 'changes-find', 'Changes: find',
    '⌘F opens a find bar over the diff (it replaces the old always-visible “Find in diff” field, so the header stays one row). It highlights matches, shows “2 of 5” and ↑ ↓ steps through them, across all files in the scope. Esc closes it.', sb, pfind)))

html = ''.join(h for _, _, h in frames)
m = section('shell-project-controls')
s = s[:m.end()] + html + s[m.end():]
links = ''.join('<a href="#%s">%s</a>' % (sid, label) for sid, label, _ in frames)
s = s.replace('<a href="#shell-project-controls">Sidebar project controls</a>', '<a href="#shell-project-controls">Sidebar project controls</a>' + links, 1)

# ---------------------------------------------------------------- CSS and count
i = s.index('</style>')
s = s[:i] + CSS + s[i:]
total = len(SEC.findall(s))
s = re.sub(r'\b\d{3} screens, each drawn', '%d screens, each drawn' % total, s, count=1)
open(P, 'w').write(s)
print('frames added:', len(frames), 'total screens:', total)

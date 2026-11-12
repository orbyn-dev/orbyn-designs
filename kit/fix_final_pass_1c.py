"""Final visual pass, shell slice 1C (2026-11-12): block-*, editor-*, hunk-*, review-comments-* (44 frames).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only."""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:70])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


def sec_apply(i, fn):
    global h
    s, e = span(i)
    h = h[:s] + fn(h[s:e]) + h[e:]


# ---------------------------------------------------------------- D1 block header: meta text 5 px from the block border
BLOCKS = ['block-default', 'block-running', 'block-failed', 'block-actions', 'block-menu', 'block-filter', 'block-find',
          'block-collapsed', 'block-long', 'block-fullscreen-ended', 'block-send-chip', 'block-ask-crew', 'block-start-crew', 'block-narrow']
rule = ','.join('#%s .pd-bh .pd-meta:last-child' % b for b in BLOCKS) + '{margin-right:8px}'
anchor = '.pd-meta.er{color:var(--red)}'
if rule not in h:
    assert h.count(anchor) >= 1
    h = h.replace(anchor, anchor + '\n' + rule, 1)

# ---------------------------------------------------------------- D1b the older block recedes by colour, not by opacity (.55 opacity put its text at 2.2 to 4.2:1)
DIMMED = ['block-failed', 'block-filter', 'block-find', 'block-long', 'block-send-chip', 'block-ask-crew', 'block-start-crew', 'block-narrow']
dim_rule = (','.join('#%s .pd-dim' % b for b in DIMMED) + '{opacity:1}\n'
            + ','.join('#%s .pd-dim .pd-cmd' % b for b in DIMMED) + '{color:var(--t2)}\n'
            + ','.join('#%s .pd-dim .pd-out' % b for b in DIMMED) + '{color:var(--t3)}')
if dim_rule not in h:
    assert rule in h
    h = h.replace(rule, rule + '\n' + dim_rule, 1)

# ---------------------------------------------------------------- D4b block-long: the fade sits under the last line, not over it (it put the 6th line at 3.8:1)
fade_rule = '#block-long .pd-fade{padding-bottom:12px}\n#block-long .pd-fade::after{height:12px}'
if fade_rule not in h:
    assert dim_rule in h
    h = h.replace(dim_rule, dim_rule + '\n' + fade_rule, 1)

# ---------------------------------------------------------------- D2 block-filter: "fail" keeps the one line that contains it
sub('block-filter', '<span>2 of 7 lines</span>', '<span>1 of 7 lines</span>')
sec_apply('block-filter', lambda t: re.sub(
    r'<div class="pd-out"> <span class="er">✗</span> e2e/login\.spec\.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span></div>',
    '<div class="pd-out"> Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)</div>', t, count=1))
sub('block-filter', '(2 of 7)', '(1 of 7)')

# ---------------------------------------------------------------- D3 vim ruler: cursor on the empty line 5 is column 1
sub('block-fullscreen', '-- INSERT --                                              5,3', '-- INSERT --                                              5,1')

# ---------------------------------------------------------------- D4 block-long: a 38.6 s build logs within seconds
for old, new in [('14:00', '14:02:33'), ('14:01', '14:02:34'), ('14:02', '14:02:35'), ('14:03', '14:02:36'), ('14:04', '14:02:37'), ('14:05', '14:02:38')]:
    sub('block-long', '<span class="p" style="color:var(--t3)">%s</span> compiled' % old, '<span class="p" style="color:var(--t3)">%s</span> compiled' % new)

# ---------------------------------------------------------------- D5 / D14 descriptions follow the drawing
sub('block-default', 'A failed block gets a red bar on its left edge and nothing else turns red.',
    'A failed block gets a red outline, a red exit mark and a red exit code. Nothing else on the block turns red, apart from the failing lines the program itself prints.')
sub('block-collapsed', 'A failed one keeps its red bar, so a failure', 'A failed one keeps its red outline, so a failure')
sub('block-actions', 'Filter and Find are pressed here to show their state; each opens a bar under the header (next frames).',
    'Filter is pressed here to show the pressed state; Filter and Find each open a bar under the header (next frames).')

# ---------------------------------------------------------------- D6 no dollar figures
sub('block-start-crew', '1M tokens or $10', '1M tokens')

# ---------------------------------------------------------------- D7 the explorer shows the file the editor has open
def row(d, name, kind, open_=None, on=False, extra='', cur=False):
    cls = 'x2r' + (' on' if on else '') + (' cur' if cur else '')
    chv = ''
    if open_ is not None:
        chv = '<svg class="ic xs chv2" aria-hidden="true"><use href="#i-%s"/></svg>' % ('down' if open_ else 'right')
    ico = {'dir': 'folder', 'wt': 'branch', 'file': 'doc', 'grp': None}[kind]
    icon = '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % ico if ico else ''
    return '<div class="%s" role="treeitem" style="--d:%d">%s%s<span class="nm">%s</span>%s</div>' % (cls, d, chv, icon, name, extra)


REDIRECT_ON = row(4, 'redirect.ts', 'file', on=True, extra='<span class="xm m">M</span>')
REDIRECT_OFF = row(4, 'redirect.ts', 'file', extra='<span class="xm m">M</span>')
WEB_ROW = row(3, 'web', 'dir', False)


def other_file(folder, fname):
    def fn(t):
        if '<span class="nm">%s</span>' % fname in t.split('class="x2tree"', 1)[1].split('orbyn-planner', 1)[0]:
            return t
        assert REDIRECT_ON in t
        t = t.replace(REDIRECT_ON, REDIRECT_OFF, 1)
        assert WEB_ROW in t
        return t.replace(WEB_ROW, row(3, folder, 'dir', True) + row(4, fname, 'file', on=True) + WEB_ROW, 1)
    return fn


sec_apply('editor-binary', other_file('assets', 'logo.icns'))
sec_apply('editor-large', other_file('data', 'export.csv'))


def readonly_tree(t):
    a = t.index('class="x2tree"')
    # rows between the Worktrees group row and the orbyn-planner project row are replaced
    wt_row = row(1, 'Worktrees', 'grp', True)
    ws = t.index(wt_row, a) + len(wt_row)
    plan = row(0, 'orbyn-planner', 'grp', False)
    we = t.index(plan, ws)
    new = (row(2, 'main', 'wt', False)
           + row(2, 'fix/login', 'wt', False, cur=True, extra='<span class="xdot"></span>')
           + row(2, 'feat/crew-map', 'wt', True, extra='<span class="n t3" style="font-size:11px">Read-only</span>')
           + row(3, 'auth', 'dir', True)
           + row(4, 'redirect.ts', 'file', on=True)
           + row(4, 'redirect.test.ts', 'file')
           + row(4, 'session.ts', 'file'))
    if t[ws:we] == new:
        return t
    return t[:ws] + new + t[we:]


sec_apply('editor-readonly', readonly_tree)

# ---------------------------------------------------------------- D8 a binary file has no text to find or go to a line in
FIND_ICB = '<span class="icb" role="button" aria-label="Find ⌘F" title="Find ⌘F">'
GOTO_ICB = '<span class="icb" role="button" aria-label="Go to line ⌘G" title="Go to line ⌘G">'
sub('editor-binary', FIND_ICB, FIND_ICB.replace('<span class="icb"', '<span class="icb" style="opacity:.4" aria-disabled="true"'))
sub('editor-binary', GOTO_ICB, GOTO_ICB.replace('<span class="icb"', '<span class="icb" style="opacity:.4" aria-disabled="true"'))

# ---------------------------------------------------------------- D9 the agent has not changed inside() yet
sub('editor-comment',
    '<span><b>Agent</b> · Done: <span class="mono" style="font-size:11.5px">inside()</span> now accepts <span class="mono" style="font-size:11.5px">./</span> paths.</span>',
    '<span><b>Agent</b> · On it: <span class="mono" style="font-size:11.5px">inside()</span> will accept <span class="mono" style="font-size:11.5px">./</span> paths.</span>')

# ---------------------------------------------------------------- D10 the open bar's button is shown pressed
sub('editor-find', FIND_ICB, FIND_ICB.replace('class="icb"', 'class="icb on"'))
sub('editor-goto', GOTO_ICB, GOTO_ICB.replace('class="icb"', 'class="icb on"'))

# ---------------------------------------------------------------- D11 Close tab carries no key (⌘W stays rightPanel.close)
for i in ('editor-tab-menu', 'editor-open-outside'):
    sub(i, 'Close tab<span class="k">⌘W</span>', 'Close tab<span class="k"></span>')

# ---------------------------------------------------------------- D12 the edit the chat reports is the whole change, +3 −2
OLD_EDIT = 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.ts</span> <span class="num">+2 <span class="r">−1</span></span></div></div><div class="say"><code>inside()</code> now rejects'
NEW_EDIT = 'Edited <span class="mono" style="font-size:11.5px">auth/redirect.ts</span> <span class="num">+3 <span class="r">−2</span></span></div></div><div class="say"><code>inside()</code> now rejects'
EDITORS = [i for i in re.findall(r'<section id="((?:editor|hunk)-[a-z-]+|review-comments-send-confirm(?:-message)?)"', h)]
for i in EDITORS:
    s, e = span(i)
    if OLD_EDIT in h[s:e]:
        sub(i, OLD_EDIT, NEW_EDIT)

# ---------------------------------------------------------------- D13 the inline edit box is inset on both sides
h = h.replace('margin:1px 6px 1px 0;position:relative}', 'margin:1px 6px;position:relative}', 1) if '.pd-ledit{display:grid' in h and 'margin:1px 6px 1px 0;position:relative}' in h else h

# ---------------------------------------------------------------- D15 Files mode lists the Threads group first, as explorer-default does
WT_ROW = row(1, 'Worktrees', 'grp', True)
s, e = span('explorer-default')
src = h[s:e]
ta = src.index(row(1, 'Threads', 'grp', True))
tb = src.index(WT_ROW)
THREADS_GROUP = src[ta:tb]
assert 'Fix login redirect' in THREADS_GROUP and 'Usage cost filters' in THREADS_GROUP
FILES_FRAMES = [i for i in re.findall(r'<section id="((?:editor|hunk)-[a-z-]+|review-comments-[a-z-]+)"', h)]
for i in FILES_FRAMES:
    s, e = span(i)
    t = h[s:e]
    if 'class="app uni has-side" style="height:924px;">' not in t:
        continue
    if 'nm">Threads</span>' in t.split('class="x2tree"', 1)[1].split('orbyn-planner', 1)[0]:
        continue
    assert t.count(WT_ROW) == 1, i
    t = t.replace(WT_ROW, THREADS_GROUP + WT_ROW, 1)
    t = t.replace('class="app uni has-side" style="height:924px;">', 'class="app uni has-side" style="height:1024px;">', 1)
    h = h[:s] + t + h[e:]

open(P, 'w', encoding='utf-8').write(h)
print('ok')
